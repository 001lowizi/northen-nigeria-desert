"""
Phase 04 - query 48b: put the condition-change zonal means on the same
population as every other Phase 04 number.

Query 48 computed its STUDY_AREA mean over the bounding rectangle, which is 51 %
inside the seven states and includes parts of Niger, Benin, Cameroon and Chad.
The Phase 03 seasonal cache, the rainfall analysis and the Harmattan test all use
the union of the seven states, so the rectangle mean is not comparable with them
(the difference was not small: wet NDVI change +0.0168 on the rectangle against
+0.0352 on the states).

The change images themselves are unchanged. This script recomputes only the
study-area reductions over the state union, writes them into
`_condition_change.json` as the authoritative values, and keeps the rectangle
mean as `bbox_mean` so the correction is visible rather than silent.

Output: data/_condition_change.json (zonal, persistence study-area row,
index_agreement updated in place).
"""

import time

import ee

from p04_common import DATA, load_json, p3, save_json, states

OUT = DATA / "_condition_change.json"
DEADBAND = 0.02
YEARS = (2020, 2025)

ee.data.setDeadline(900000)
ee.data.setMaxRetries(2)

results = load_json(OUT)
if not results:
    raise SystemExit("run 48_condition_change.py first")

UNION = states.geometry()
_COMPOSITES = {}


def composite(year, season):
    key = (year, season)
    if key not in _COMPOSITES:
        start, end = p3.WINDOWS[f"{season}{year}"]
        med = p3.masked_collection(start, end).select(p3.BANDS).median()
        _COMPOSITES[key] = p3.indices(med)
    return _COMPOSITES[key]


def change(index, season):
    return (composite(YEARS[1], season).select(index)
            .subtract(composite(YEARS[0], season).select(index)))


def union_mean(img, scale=1000):
    band = img.bandNames().get(0).getInfo()
    v = img.reduceRegion(ee.Reducer.mean(), UNION, scale, maxPixels=1e9,
                         tileScale=8, bestEffort=True).getInfo() or {}
    val = v.get(band)
    return None if val is None else round(float(val), 4)


def main():
    log = results.setdefault("_call_log", [])
    for season in ("dry", "wet"):
        for index in ("NDVI", "EVI"):
            key = f"{season}_{index}"
            t0 = time.time()
            v = union_mean(change(index, season))
            z = results["zonal"].setdefault(key, {})
            z["bbox_mean"] = z.get("STUDY_AREA")
            z["STUDY_AREA"] = v
            log.append({"op": f"union mean {key}", "value": v,
                        "seconds": round(time.time() - t0, 1)})
            print(f"   {key:9} union {v:+.4f}  (rectangle {z['bbox_mean']:+.4f})",
                  flush=True)
            save_json(OUT, results)

    # persistence screen over the same population
    d = change("NDVI", "dry")
    w = change("NDVI", "wet")
    both_down = d.lt(-DEADBAND).And(w.lt(-DEADBAND))
    both_up = d.gt(DEADBAND).And(w.gt(DEADBAND))
    cls = ee.Image(2).where(both_down, 1).where(both_up, 3).rename("persist").toByte()
    names = {1: "decline in both seasons", 2: "mixed or within dead band",
             3: "increase in both seasons"}
    frac = {}
    geoms = [("STUDY_AREA_union", UNION)]
    geoms += [(s, states.filter(ee.Filter.eq("GAUL1_NAME", s)).geometry())
              for s in results["zonal"]["dry_NDVI"] if s != "STUDY_AREA"]
    for name, geom in geoms:
        t0 = time.time()
        hist = (cls.reduceRegion(ee.Reducer.frequencyHistogram(), geom, 1000,
                                 maxPixels=1e9, tileScale=8, bestEffort=True)
                .get("persist").getInfo() or {})
        counts = {int(float(k)): float(v) for k, v in hist.items()}
        tot = sum(counts.values()) or 1.0
        frac[name] = {names[k]: round(counts.get(k, 0.0) / tot, 4) for k in names}
        log.append({"op": f"persistence histogram {name}", "value": frac[name],
                    "seconds": round(time.time() - t0, 1)})
        print(f"   persistence {name:17} {frac[name]}", flush=True)
        save_json(OUT, results)
    results["persistence"] = {
        "dead_band": DEADBAND,
        "fractions": frac,
        "populations": {"STUDY_AREA_union": "union of the seven GAUL states",
                        "states": "each GAUL state"},
        "map_omitted": ("the 760 px persistence tile render timed out on every "
                        "tile; the numeric screen is complete and the change "
                        "maps carry the spatial pattern")}
    results.setdefault("_call_log", log)

    rows = {}
    for season in ("dry", "wet"):
        nd = results["zonal"].get(f"{season}_NDVI", {}).get("STUDY_AREA")
        ev = results["zonal"].get(f"{season}_EVI", {}).get("STUDY_AREA")
        rows[season] = {"ndvi_change": nd, "evi_change": ev,
                        "same_sign": (None if None in (nd, ev)
                                      else bool((nd > 0) == (ev > 0)))}
    results["index_agreement"] = rows
    results["method"]["study_area_population"] = (
        "union of the seven GAUL 2025 states (query 48b); the earlier "
        "bounding-rectangle mean is kept as bbox_mean")
    results["method"]["payload_version"] = 2
    save_json(OUT, results)
    print("done", rows, flush=True)


if __name__ == "__main__":
    main()
