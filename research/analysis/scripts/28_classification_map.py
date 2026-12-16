"""
Phase 03 - query 28: preliminary classified maps, class areas, change matrix.

This is a PRELIMINARY spatial product, not a change-detection result. The
blocked validation in query 26 is below the 80 % target, so:

  * the area table is reported with its accuracy attached, not on its own;
  * the 2020 -> 2025 matrix is labelled "apparent" and no net-change claim is
    made; a class that is only 60 % correct can produce large apparent flows
    from classification noise alone;
  * the water layer stays separate (query 22); class 7 here is the median
    composite's water/wetland class and is NOT the surface-water product.

Pilot: `python 28_classification_map.py pilot` renders Yobe only.
"""

import importlib.util
import json
import sys
import time
import urllib.request
from pathlib import Path

import ee

from _ee_batch import batched

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
FIGS = HERE.parent / "figures"
OUT = DATA / "_classification_maps.json"

spec = importlib.util.spec_from_file_location("cls", HERE / "26_classification.py")
cls = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cls)

CLASS_NAMES = cls.CLASSES
PALETTE = {1: "#1a5e20", 2: "#7bb661", 3: "#d9d26a", 4: "#e08e0b",
           5: "#c8b49a", 6: "#8b1a1a", 7: "#2e6f95"}
# Must match the classifier that was validated in query 26 - 100 trees, not 150.
# A map produced by a different model than the one whose accuracy is quoted
# would not be covered by that accuracy.
RF_PARAMS = dict(numberOfTrees=100, minLeafPopulation=3, bagFraction=0.6, seed=7)

STATE_NAMES = cls.STATE_NAMES


def trained(year_key):
    fc = cls.pop_samples(year_key)
    return ee.Classifier.smileRandomForest(**RF_PARAMS).train(fc, "lulc", cls.FEATURES_FULL)


def class_area(cls_img, region, scale=250):
    """Class areas on the 250 m grid.

    Not 100 m: the whole-area classification at 100 m does not complete - it
    hangs without error. 250 m matches the change-matrix grid, so all
    classification accounting shares one basis. The table is explicitly not a
    land-cover statistic (balanced training inflates rare classes), so the
    coarser grid costs nothing that was ever being claimed.
    """
    hist = cls_img.reduceRegion(
        ee.Reducer.frequencyHistogram(), region, scale,
        maxPixels=1e9, tileScale=16).get("lulc_map").getInfo()
    px_km2 = (scale / 1000.0) ** 2
    return {int(k): round(v * px_km2, 1) for k, v in (hist or {}).items()}


AREA_SCALE = 250


def class_area_by_state(cls_img, scale=AREA_SCALE, retries=2, region=None):
    """Class areas, reduced one state at a time.

    The whole-area reduction of a 13-band classification (including a 10 m
    texture term) repeatedly stalls - it returns neither a result nor an error.
    Reducing each state separately keeps every request inside the limit and, as
    a side effect, produces the per-state table that the study needs anyway.
    A state that stalls is retried, and if it still fails it is recorded as
    missing rather than being silently omitted from the total.
    """
    if region is not None:            # pilot mode: a single region
        targets = [("ALL", region)]
    else:
        targets = [(st, cls.states.filter(ee.Filter.eq("GAUL1_NAME", st)).geometry())
                   for st in cls.STATE_NAMES]
    per_state, failed = {}, []
    px_km2 = (scale / 1000.0) ** 2
    for name, geom in targets:
        for attempt in range(retries + 1):
            try:
                hist = cls_img.reduceRegion(
                    ee.Reducer.frequencyHistogram(), geom, scale,
                    maxPixels=1e9, tileScale=16).get("lulc_map").getInfo() or {}
                per_state[name] = {int(k): round(v * px_km2, 1) for k, v in hist.items()}
                print(f"      {name:8} done ({sum(per_state[name].values()):,.0f} km2)", flush=True)
                break
            except Exception as exc:  # noqa: BLE001
                print(f"      {name:8} attempt {attempt + 1} failed: {str(exc)[:90]}", flush=True)
        else:
            failed.append(name)

    total = {}
    for areas in per_state.values():
        for k, v in areas.items():
            total[k] = round(total.get(k, 0.0) + v, 1)
    return total, per_state, failed


def main():
    pilot = len(sys.argv) > 1 and sys.argv[1] == "pilot"
    tag = "pilot_yobe" if pilot else "full"
    region = (cls.states.filter(ee.Filter.eq("GAUL1_NAME", "Yobe")).geometry()
              if pilot else cls.union)

    results = {"query": "28_classification_map", "scope": tag, "classes": CLASS_NAMES,
               "rf": RF_PARAMS, "area_scale_m": AREA_SCALE, "years": {}, "_call_log": []}
    if OUT.exists():
        with open(OUT, encoding="utf-8") as fh:
            prev = json.load(fh)
        if prev.get("scope") == tag:
            results = prev
            # A cached result is only reusable if it came from the same model on
            # the same grid.
            if results.get("rf") != RF_PARAMS or results.get("area_scale_m") != AREA_SCALE:
                print("rf params or area grid changed - recomputing areas", flush=True)
                results["years"] = {}
                results.pop("change", None)
                results["rf"] = RF_PARAMS
                results["area_scale_m"] = AREA_SCALE

    def save():
        with open(OUT, "w", encoding="utf-8") as fh:
            json.dump(results, fh, indent=2, default=str)

    maps = {}
    for year in (2025, 2020):
        key = f"{year}_{tag}"
        t0 = time.time()
        print(f"\n[{year}] training + classifying", flush=True)
        rf = trained(key)
        stack = cls.season_stack(year)
        mapped = stack.classify(rf, "lulc_map").toByte()
        maps[year] = mapped

        if results["years"].get(str(year)):
            print("   already saved", flush=True)
            continue

        print(f"   computing areas at {AREA_SCALE} m, state by state", flush=True)
        areas, by_state, failed = class_area_by_state(mapped, region=region if pilot else None)
        results["years"][str(year)] = {
            "areas_km2": areas, "by_state_km2": by_state,
            "failed_states": failed,
            "total_km2": round(sum(areas.values()), 1),
            "elapsed_s": round(time.time() - t0, 1),
        }
        save()
        print("   areas km2:", {CLASS_NAMES[k]: v for k, v in sorted(areas.items())},
              flush=True)

    # Apparent change matrix. Evaluated at 250 m, not 100 m: the joint
    # classification of two years at 100 m exceeds the computation limit. The
    # matrix is illustrative of classifier instability anyway (see report), so
    # the coarser grid costs nothing that matters, and the resolution is stated.
    if len(maps) == 2 and "change" not in results:
        print("\nchange matrix 2020 -> 2025 (250 m)", flush=True)
        scale = 250
        try:
            joint = maps[2020].multiply(10).add(maps[2025]).rename("pair")
            pairs = {}
            for st in cls.STATE_NAMES:
                geom = cls.states.filter(ee.Filter.eq("GAUL1_NAME", st)).geometry()
                hist = joint.reduceRegion(ee.Reducer.frequencyHistogram(), geom, scale,
                                          maxPixels=1e9, tileScale=16).get("pair").getInfo() or {}
                for k, v in hist.items():
                    code = int(float(k))
                    key = f"{code // 10}->{code % 10}"
                    pairs[key] = round(pairs.get(key, 0.0) + v * (scale / 1000.0) ** 2, 1)
                print(f"      {st:8} pairs done", flush=True)
            results["change"] = {"pairs_km2": pairs, "scale_m": scale,
                                 "note": "apparent transitions; classifier instability, not change"}
            print(f"   {len(pairs)} class pairs", flush=True)
        except Exception as exc:  # noqa: BLE001
            results["change"] = {"error": str(exc)[:200], "scale_m": scale}
            print(f"   FAILED change matrix: {str(exc)[:160]}", flush=True)
        save()

    # Thumbnails. Rendered over two sub-regions, not the full study area: the
    # 10 m texture term in the model makes a whole-area thumbnail exceed the
    # Earth Engine memory limit at any usable resolution. The class areas are
    # computed server-side and are unaffected; only the *view* is partial, and
    # the figure states which windows it shows.
    vis = {"min": 1, "max": 7, "palette": [PALETTE[c] for c in sorted(PALETTE)]}
    THUMBS = DATA / "thumbnails"
    THUMBS.mkdir(parents=True, exist_ok=True)
    VIEWS = {
        "yobe": (ee.Geometry.Rectangle([9.5, 10.9, 12.8, 13.05]), (1000, 806)),
        "katsina": (ee.Geometry.Rectangle([7.2, 11.7, 9.2, 13.1]), (900, 630)),
    }
    thumbs = results.get("thumbnails") or {}
    for year, img in maps.items():
        for view, (geom, (w0, h0)) in VIEWS.items():
            path = THUMBS / f"lulc_{year}_{view}.png"
            if path.exists() and path.stat().st_size > 1000:
                thumbs[f"{year}_{view}"] = str(path)
                continue
            # Two attempts, then a smaller output size. `getThumbURL` is a
            # blocking server call that does not return until the sub-region has
            # been computed, which for a 13-band classification takes minutes;
            # the deadline for it is set to 900 s in query 26. A 400 means the
            # graph is too heavy at this size and a retry at the same size
            # cannot help.
            done = False
            for scale in (1.0, 0.7):
                dims = f"{int(w0 * scale)}x{int(h0 * scale)}"
                for attempt in range(2):
                    try:
                        url = img.visualize(**vis).getThumbURL({
                            "region": geom, "dimensions": dims,
                            "crs": "EPSG:4326", "format": "png"})
                        # Explicit timeout: urlretrieve waits forever on a stalled
                        # CDN connection and hung this run with no error at all.
                        with urllib.request.urlopen(url, timeout=600) as resp:
                            path.write_bytes(resp.read())
                        print(f"   thumb {path.name} @{dims}: "
                              f"{path.stat().st_size / 1024:.0f} KB", flush=True)
                        done = True
                        break
                    except Exception as exc:  # noqa: BLE001
                        code = getattr(exc, "code", None)
                        print(f"   thumb {path.name} @{dims} attempt {attempt + 1} "
                              f"failed: {type(exc).__name__} {code or ''}", flush=True)
                        if code == 400:
                            break
                if done:
                    break
            if done:
                thumbs[f"{year}_{view}"] = str(path)
            else:
                print(f"   thumb {path.name} FAILED at every size", flush=True)
    results["thumbnails"] = thumbs
    save()
    print("\ndone")


if __name__ == "__main__":
    main()
