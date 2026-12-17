"""
Phase 04 - query 44c: put the Harmattan study-area means on the state union.

Query 44 reduced the study-area row over the bounding rectangle while every
state row used the GAUL geometry. The rectangle is only 51 % inside the seven
states, so its dry NDVI (0.2418 in 2020) is not comparable with the Phase 03
seasonal composite (0.2444) or with query 48b. The mask comparison itself - does
a stricter cloud threshold move the indices, and does the state pattern survive -
is unaffected because it is computed from the seven states.

This script recomputes the study-area rows over the union of the seven states,
keeps the rectangle row as `bbox_mean`, and refreshes the two change values and
the study-area observation retention that depended on it.

Output: data/_harmattan.json (mask_comparison, pattern_check updated in place).
"""

import time

import ee

from p04_common import DATA, load_json, p3, save_json, states

OUT = DATA / "_harmattan.json"
WINDOWS = {"dry2020": ("2020-11-01", "2021-03-01"),
           "dry2025": ("2025-11-01", "2026-03-01")}
THRESHOLDS = (0.60, 0.80)
BANDS = ["NDVI", "EVI", "SAVI", "BSI", "MNDWI", "n"]

ee.data.setDeadline(900000)
ee.data.setMaxRetries(2)

results = load_json(OUT)
if not results:
    raise SystemExit("run 44_harmattan.py first")
UNION = states.geometry()


def dry_indices(start, end, thr):
    med = p3.masked_collection(start, end, thr).select(p3.BANDS).median()
    return p3.indices(med)


def valid_obs(start, end, thr):
    return p3.masked_collection(start, end, thr).select("B8").count().rename("n")


def union_mean(img, scale=1000):
    v = (img.select(BANDS).reduceRegion(
        ee.Reducer.mean(), UNION, scale, maxPixels=1e9, tileScale=8,
        bestEffort=True).getInfo() or {})
    return {b: (None if v.get(b) is None else round(float(v[b]), 4))
            for b in BANDS}


def main():
    log = results.setdefault("_call_log", [])
    for win, (start, end) in WINDOWS.items():
        for thr in THRESHOLDS:
            key = f"{thr:.2f}"
            t0 = time.time()
            img = dry_indices(start, end, thr).addBands(valid_obs(start, end, thr))
            vals = union_mean(img)
            block = results["mask_comparison"][win][key]["by_state"]
            block["bbox_mean"] = block.get("STUDY_AREA")
            block["STUDY_AREA"] = vals
            log.append({"op": f"union mean {win}@{key}", "value": vals,
                        "seconds": round(time.time() - t0, 1)})
            print(f"   {win} @{key}: union NDVI {vals.get('NDVI')} "
                  f"(rectangle {block['bbox_mean'].get('NDVI')})", flush=True)
            save_json(OUT, results)

    pc = results.get("pattern_check", {})
    for index in ("NDVI", "BSI"):
        for thr in ("0.60", "0.80"):
            d = (results["mask_comparison"]["dry2025"][thr]["by_state"]
                 ["STUDY_AREA"][index]
                 - results["mask_comparison"]["dry2020"][thr]["by_state"]
                 ["STUDY_AREA"][index])
            pc[f"change_{index}_{thr}"] = round(float(d), 4)
    for win in WINDOWS:
        n60 = results["mask_comparison"][win]["0.60"]["by_state"]["STUDY_AREA"].get("n")
        n80 = results["mask_comparison"][win]["0.80"]["by_state"]["STUDY_AREA"].get("n")
        pc.setdefault(f"obs_retention_{win}", {})["STUDY_AREA"] = (
            None if not n60 else round(n80 / n60, 3))
    results["method"]["study_area_population"] = (
        "union of the seven GAUL 2025 states (query 44c); the earlier "
        "bounding-rectangle row is kept as bbox_mean")
    results["method"]["payload_version"] = 3
    results["pattern_check"] = pc
    save_json(OUT, results)
    print("done", {k: pc[k] for k in pc if k.startswith("change_")}, flush=True)


if __name__ == "__main__":
    main()
