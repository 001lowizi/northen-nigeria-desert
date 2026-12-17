"""
Phase 04 - query 44: is the dry-season signal sensitive to the cloud mask?

The dry window (Nov-Feb) is the Harmattan season: mineral dust is lifted from the
Sahel and carried south. The aerosol layer adds path radiance that a
surface-reflectance product does not remove. Cloud Score+ masks clouds, cloud
shadow and some haze, but it is not an aerosol retrieval, and its 0.60 threshold
was chosen in Phase 02 on observation depth, not on dust.

Two things are done here:

1. STRICTER MASK. The dry composite for the two mapped years (dry2020, dry2025)
   is rebuilt at cs_cdf >= 0.80 as well as the adopted 0.60, and NDVI, EVI, SAVI,
   BSI, MNDWI and clear-observation count are compared per state and overall.
   All twelve windows are deliberately NOT rebuilt: if the two mapped years are
   insensitive, the others are not needed for the LULC work.

2. PATTERN CONSISTENCY. A mask change that removes dust should change absolute
   values but preserve spatial ranking if the pattern is real. State rankings
   under the two thresholds are compared with Pearson and Spearman, and the sign
   of the 2020->2025 change is compared under both masks. A pattern that exists
   at one threshold only is reported as threshold-dependent, not as a finding.

Deliberately NOT done: screening by reflectance. Rejecting bright pixels would
delete bare ground and sand - the very surfaces this study maps - so any
reflectance-based screen would be circular. That limitation is stated in the
report rather than engineered around.

Dust context (Sentinel-5P AER_AI) is in query 44b, which computes statistics that
survive a cloudy seasonal mean.

Cost control: zonal statistics go through reduceRegions over the seven-state
feature collection (one request per image, not one per state) because the strict
composite is expensive and must not be rebuilt eight times.

Output: data/_harmattan.json
"""

import time

import numpy as np

from p04_common import (BBOX, DATA, STATE_NAMES, bbox, canon, ee, load_json,
                        pearson, p3, save_json, spearman, states)

OUT = DATA / "_harmattan.json"
WINDOWS = {"dry2020": ("2020-11-01", "2021-03-01"),
           "dry2025": ("2025-11-01", "2026-03-01")}
THRESHOLDS = [0.60, 0.80]
BANDS = ["NDVI", "EVI", "SAVI", "BSI", "MNDWI", "n"]

METHOD = {
    "masks": "Cloud Score+ cs_cdf >= 0.60 (adopted) vs >= 0.80 (strict)",
    "windows": WINDOWS,
    "zonal": "reduceRegions over GAUL 2025 states + study area, 1 km",
    "payload_version": 2,
}

ee.data.setDeadline(900000)
results = load_json(OUT, default=None) or {}
if canon(results.get("method")) != canon(METHOD):
    results = {"query": "44_harmattan", "method": METHOD,
               "mask_comparison": {}, "pattern_check": {}, "_call_log": []}


def save():
    save_json(OUT, results)


def dry_indices(start, end, thr):
    med = p3.masked_collection(start, end, thr).select(p3.BANDS).median()
    return p3.indices(med)


def valid_obs(start, end, thr):
    return p3.masked_collection(start, end, thr).select("B8").count().rename("n")


def zonal(img, bands=BANDS, scale=1000):
    """One request for the seven states, one for the state union.

    The study-area row is the union of the seven GAUL states, not the bounding
    box: the box is only 51 % inside the states and would not be comparable with
    the Phase 03 seasonal composites. Both rows are kept.
    """
    out = {}
    red = img.select(bands).reduceRegions(
        collection=states, reducer=ee.Reducer.mean(), scale=scale, tileScale=8)
    for f in red.getInfo()["features"]:
        name = f["properties"].get("GAUL1_NAME")
        out[name] = {b: (None if f["properties"].get(b) is None
                         else round(float(f["properties"][b]), 4)) for b in bands}
    union = img.select(bands).reduceRegion(
        ee.Reducer.mean(), states.geometry(), scale,
        maxPixels=1e9, tileScale=8, bestEffort=True).getInfo() or {}
    out["STUDY_AREA"] = {b: (None if union.get(b) is None
                             else round(float(union[b]), 4)) for b in bands}
    box = img.select(bands).reduceRegion(
        ee.Reducer.mean(), ee.Geometry.Rectangle(BBOX, None, False), scale,
        maxPixels=1e9, tileScale=8, bestEffort=True).getInfo() or {}
    out["bbox_mean"] = {b: (None if box.get(b) is None
                            else round(float(box[b]), 4)) for b in bands}
    return out


def mask_comparison():
    for win, (start, end) in WINDOWS.items():
        block = results["mask_comparison"].setdefault(win, {})
        for thr in THRESHOLDS:
            key = f"{thr:.2f}"
            if block.get(key, {}).get("by_state"):
                print(f"   {win} @{key}: cached", flush=True)
                continue
            t0 = time.time()
            img = dry_indices(start, end, thr).addBands(valid_obs(start, end, thr))
            vals = zonal(img)
            block[key] = {"by_state": vals, "seconds": round(time.time() - t0, 1)}
            save()
            sa = vals["STUDY_AREA"]
            print(f"   {win} @{key}: NDVI {sa.get('NDVI')} BSI {sa.get('BSI')} "
                  f"obs {sa.get('n')} ({block[key]['seconds']} s)", flush=True)


def compare_patterns():
    out = {}
    for win in WINDOWS:
        a = results["mask_comparison"][win]["0.60"]["by_state"]
        b = results["mask_comparison"][win]["0.80"]["by_state"]
        for index in ("NDVI", "BSI", "EVI"):
            pairs = [(a[s][index], b[s][index]) for s in STATE_NAMES
                     if a[s].get(index) is not None and b[s].get(index) is not None]
            if len(pairs) < 3:
                continue
            x = [p[0] for p in pairs]
            y = [p[1] for p in pairs]
            out[f"{win}_{index}"] = {
                "pearson_r_state_means": round(pearson(x, y), 4),
                "spearman_rho_state_ranks": round(spearman(x, y), 4),
                "n_states": len(x),
                "delta_mean": round(float(np.mean(np.array(y) - np.array(x))), 4)}
    for index in ("NDVI", "BSI"):
        for thr in ("0.60", "0.80"):
            d = (results["mask_comparison"]["dry2025"][thr]["by_state"]["STUDY_AREA"][index]
                 - results["mask_comparison"]["dry2020"][thr]["by_state"]["STUDY_AREA"][index])
            out[f"change_{index}_{thr}"] = round(float(d), 4)
    for win in WINDOWS:
        n60 = results["mask_comparison"][win]["0.60"]["by_state"]
        n80 = results["mask_comparison"][win]["0.80"]["by_state"]
        out[f"obs_retention_{win}"] = {
            s: (None if not n60[s].get("n") else round(n80[s]["n"] / n60[s]["n"], 3))
            for s in STATE_NAMES + ["STUDY_AREA"] if n60[s].get("n")}
    results["pattern_check"] = out
    save()


def main():
    print("strict-mask composites", flush=True)
    mask_comparison()
    print("\npattern consistency", flush=True)
    compare_patterns()
    for k, v in results.get("pattern_check", {}).items():
        print(f"   {k}: {v}")
    print("\ndone")


if __name__ == "__main__":
    main()
