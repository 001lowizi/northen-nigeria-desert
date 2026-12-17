"""
Phase 04 - query 48: condition change, and what "change" is allowed to mean.

Two dates cannot show permanence, so this script builds the evidence that
separates four things the change report must not merge:

  * a shift that appears in the wet season AND the dry season  -> candidate
    persistent condition change
  * a shift that appears in one season only                     -> seasonal or
    phenological, not a land-cover change
  * a shift of index level without a shift of class             -> condition,
    not cover
  * a shift of class without a shift of index                   -> likely a
    classification boundary effect

Products
--------
* Four whole-area change maps: dry NDVI, wet NDVI, dry EVI, wet EVI, each
  2025 minus 2020, rendered at the same extent as the LULC maps.
* A persistence screen: sign agreement of the dry and wet NDVI change, with a
  dead band of +/-0.02 NDVI so sub-noise differences are not counted as change.
* Per-state mean change and per-state share of the area in each persistence
  class, for the table. State-by-state, not whole-area, for the usual reason.

No rainfall adjustment is applied to the maps: rainfall is a scalar per state
per year, so subtracting it would only shift each state's map by a constant and
would imply a correction the design cannot support. Query 45 sizes the rainfall
contribution instead.

Output: data/_condition_change.json, figures/cc_*.png
"""

import time
import urllib.request

import numpy as np
from PIL import Image

from p04_common import (BBOX, DATA, FIGS, STATE_NAMES, canon, ee, load_json,
                        p3, save_json, states)

OUT = DATA / "_condition_change.json"
THUMBS = FIGS
DEADBAND = 0.02
YEARS = (2020, 2025)
WINDOW_PX = 760          # per tile; stitched figure is 3 x 2 tiles

DIVERGING = ["#a50026", "#d73027", "#f46d43", "#fdae61", "#ffffbf",
             "#a6d96a", "#66bd63", "#1a9850", "#006837"]
VIS_CHANGE = {"min": -0.12, "max": 0.12, "palette": DIVERGING}
VIS_PERSIST = {"min": 1, "max": 3, "palette": ["#a50026", "#ffffbf", "#1a9850"]}
PERSIST = {1: "decline in both seasons", 2: "mixed or within dead band",
           3: "increase in both seasons"}

METHOD = {
    "index_source": "per-window median composite (Phase 03 method, cs_cdf >= 0.60)",
    "windows": {"dry": "1 Nov - 28/29 Feb", "wet": "1 Jun - 30 Sep"},
    "dead_band_ndvi": DEADBAND,
    "change": "2025 minus 2020",
    "thumbnail_px": WINDOW_PX,
    "payload_version": 1,
}

ee.data.setDeadline(900000)
results = load_json(OUT, default=None) or {}
if canon(results.get("method")) != canon(METHOD):
    results = {"query": "48_condition_change", "method": METHOD, "windows": {},
               "change": {}, "zonal": {}, "thumbnails": {}, "_call_log": []}


def save():
    save_json(OUT, results)


_COMPOSITES = {}


def composite(year, season):
    key = (year, season)
    if key not in _COMPOSITES:
        start, end = p3.WINDOWS[f"{season}{year}"]
        med = p3.masked_collection(start, end).select(p3.BANDS).median()
        _COMPOSITES[key] = p3.indices(med)
    return _COMPOSITES[key]


def change_image(index, season):
    a = composite(YEARS[0], season).select(index)
    b = composite(YEARS[1], season).select(index)
    return b.subtract(a).rename(f"{season}_{index}_change")


def zonal_mean(img, scale=1000):
    out = {}
    band = img.bandNames().get(0).getInfo()
    for name in ["STUDY_AREA"] + STATE_NAMES:
        geom = (ee.Geometry.Rectangle(BBOX, None, False) if name == "STUDY_AREA"
                else states.filter(ee.Filter.eq("GAUL1_NAME", name)).geometry())
        v = img.reduceRegion(ee.Reducer.mean(), geom, scale, maxPixels=1e9,
                             tileScale=8, bestEffort=True).getInfo() or {}
        val = v.get(band)
        out[name] = None if val is None else round(float(val), 4)
    return out


def thumb(img, vis, path, width=WINDOW_PX, timeout=240):
    """Render a change image as six tiles and stitch them locally.

    A single 1200 px whole-area render of a two-composite difference sat on the
    server without returning for over fifteen minutes, the same failure mode the
    classification maps hit. Six 760 px tiles are cheap and each one returns or
    fails on its own, so the figure cannot take the run down with it.
    """
    if path.exists() and path.stat().st_size > 5000:
        return True
    x0, y0, x1, y1 = BBOX
    cols, rows = 3, 2
    dw, dh = (x1 - x0) / cols, (y1 - y0) / rows
    canvas = Image.new("RGB", (cols * width, rows * int(round(width * dh / dw))),
                       "white")
    height = int(round(width * dh / dw))
    ok = 0
    for r in range(rows):
        for c in range(cols):
            tile = path.with_name(f"{path.stem}_r{r}c{c}.png")
            geom = ee.Geometry.Rectangle(
                [x0 + c * dw, y1 - (r + 1) * dh, x0 + (c + 1) * dw, y1 - r * dh],
                None, False)
            if not (tile.exists() and tile.stat().st_size > 500):
                for attempt in range(2):
                    try:
                        url = img.visualize(**vis).getThumbURL(
                            {"region": geom, "dimensions": f"{width}x{height}",
                             "crs": "EPSG:4326", "format": "png"})
                        with urllib.request.urlopen(url, timeout=timeout) as resp:
                            tile.write_bytes(resp.read())
                        break
                    except Exception as exc:  # noqa: BLE001
                        print(f"   {tile.name} attempt {attempt + 1}: "
                              f"{type(exc).__name__} "
                              f"{getattr(exc, 'code', '')}", flush=True)
            if tile.exists() and tile.stat().st_size > 500:
                canvas.paste(Image.open(tile).convert("RGB"),
                             (c * width, r * height))
                ok += 1
    if ok < cols * rows:
        print(f"   {path.name}: only {ok}/{cols * rows} tiles", flush=True)
        return False
    canvas.save(path)
    print(f"   {path.name} {path.stat().st_size // 1024} KB", flush=True)
    return True


def main():
    changes = {}
    for season in ("dry", "wet"):
        for index in ("NDVI", "EVI"):
            key = f"{season}_{index}"
            if key in results["change"]:
                print(f"[{key}] cached", flush=True)
                continue
            t0 = time.time()
            print(f"[{key}] composite + change", flush=True)
            img = change_image(index, season)
            ok = thumb(img, VIS_CHANGE, THUMBS / f"cc_{key.lower()}.png")
            z = zonal_mean(img)
            changes[key] = img
            results["change"][key] = {"thumb": ok, "seconds": round(time.time() - t0, 1)}
            results["zonal"][key] = z
            save()
            print(f"   study area {z['STUDY_AREA']:+.4f}, "
                  f"{results['change'][key]['seconds']} s", flush=True)

    # persistence screen on NDVI
    if "persistence" not in results:
        print("[persistence] dry x wet NDVI sign agreement", flush=True)
        d = change_image("NDVI", "dry")
        w = change_image("NDVI", "wet")
        both_down = d.lt(-DEADBAND).And(w.lt(-DEADBAND))
        both_up = d.gt(DEADBAND).And(w.gt(DEADBAND))
        cls = (ee.Image(2).where(both_down, 1).where(both_up, 3)
               .rename("persist").toByte())
        ok = thumb(cls, VIS_PERSIST, THUMBS / "cc_persist.png")
        frac = {}
        total = 0
        px_km2 = 1.0
        for name in ["STUDY_AREA"] + STATE_NAMES:
            geom = (ee.Geometry.Rectangle(BBOX, None, False) if name == "STUDY_AREA"
                    else states.filter(ee.Filter.eq("GAUL1_NAME", name)).geometry())
            hist = cls.reduceRegion(ee.Reducer.frequencyHistogram(), geom, 1000,
                                    maxPixels=1e9, tileScale=8,
                                    bestEffort=True).get("persist").getInfo() or {}
            counts = {int(float(k)): float(v) for k, v in hist.items()}
            tot = sum(counts.values()) or 1.0
            frac[name] = {PERSIST[k]: round(counts.get(k, 0.0) / tot, 4)
                          for k in PERSIST}
            print(f"   {name:11} {frac[name]}", flush=True)
        results["persistence"] = {"thumb": ok, "fractions": frac,
                                  "dead_band": DEADBAND}
        save()

    # EVI/NDVI disagreement: condition change without a matching EVI move
    if "index_agreement" not in results:
        rows = {}
        for season in ("dry", "wet"):
            nd = results["zonal"].get(f"{season}_NDVI", {}).get("STUDY_AREA")
            ev = results["zonal"].get(f"{season}_EVI", {}).get("STUDY_AREA")
            rows[season] = {"ndvi_change": nd, "evi_change": ev,
                            "same_sign": (None if None in (nd, ev) else
                                          bool(np.sign(nd) == np.sign(ev)))}
        results["index_agreement"] = rows
        save()

    print("\ndone")
    for k, v in results["zonal"].items():
        print(f"  {k:9} study area {v['STUDY_AREA']:+.4f}")


if __name__ == "__main__":
    main()
