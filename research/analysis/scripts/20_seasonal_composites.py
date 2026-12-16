"""
Phase 03 - query 20: seasonal composites, indices and zonal summaries.

Twelve observation windows (6 wet, 6 dry) over the seven-state study area.

Method is exactly the one validated in Phase 02:
  * Sentinel-2 SR Harmonized, Cloud Score+ inner join on system:index
  * mask cs_cdf >= 0.60 (single mask, no QA60, no SCL)
  * per-band median composite
  * >= 3 clear observations required (reported, not applied here because the
    summaries are means and the coverage is reported alongside)

Indices computed FROM the median composite (not per scene):
  NDVI, EVI, SAVI, BSI, MNDWI.

Summaries: area-weighted means per state (1 km) and per rainfall stratum
(2 km, masked by the CHIRPS 2016-2025 MAP re-used from Phase 02).

Cost control:
  * collections are filtered by BOUNDING BOX (Phase 01 lesson: filterBounds on
    the dissolved 7-state polygon is pathologically slow)
  * statistics are requested on the state geometries, so Earth Engine only
    evaluates tiles inside them - the bbox never costs anything
  * ONE getInfo per window; results saved after each window; completed windows
    are skipped on re-run.

Usage:
  python 20_seasonal_composites.py            # all missing windows
  python 20_seasonal_composites.py wet2020    # one window (pilot)
"""

import json
import sys
import time
from pathlib import Path

import ee

from _ee_batch import batched

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
DATA.mkdir(parents=True, exist_ok=True)
OUT = DATA / "_seasonal_composites.json"

PROJECT = "dazzling-sector-517617-i1"

STATE_NAMES = ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]

# [minLon, minLat, maxLon, maxLat] from Phase 01 query 01
BBOX = [3.4711, 10.0222, 14.6781, 13.9010]

# Temporal convention (Phase 02, approved):
#   wet Y  = 1 Jun Y  -> 1 Oct Y
#   dry Y  = 1 Nov Y  -> 1 Mar Y+1   (labelled by START year; "dry 2025"
#            therefore contains Jan-Feb 2026 imagery)
WINDOWS = {}
for y in range(2020, 2026):
    WINDOWS[f"wet{y}"] = (f"{y}-06-01", f"{y}-10-01")
    WINDOWS[f"dry{y}"] = (f"{y}-11-01", f"{y + 1}-03-01")

WINDOW_ORDER = []
for y in range(2020, 2026):
    WINDOW_ORDER.append(f"wet{y}")
    WINDOW_ORDER.append(f"dry{y}")

BANDS = ["B2", "B3", "B4", "B8", "B8A", "B11", "B12"]
INDEX_NAMES = ["NDVI", "EVI", "SAVI", "BSI", "MNDWI"]

METHOD = {
    "collection": "COPERNICUS/S2_SR_HARMONIZED",
    "cloud_mask": "GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED, cs_cdf >= 0.60, inner join on system:index",
    "compositor": "per-band median",
    "min_clear_obs": 3,
    "bands": BANDS,
    "indices": INDEX_NAMES,
    "temporal_convention": "wet Y = 1 Jun - 30 Sep Y; dry Y = 1 Nov Y - 28/29 Feb Y+1 (labelled by start year)",
    "zonal_scale_m": 1000,
    "stratum_scale_m": 2000,
    "payload_version": 2,
}

ee.Initialize(project=PROJECT)

bbox = ee.Geometry.Rectangle(BBOX, None, False)
states = (
    ee.FeatureCollection("FAO/GAUL/2025/level1")
    .filter(ee.Filter.eq("ISO3_CODE", "NGA"))
    .filter(ee.Filter.inList("GAUL1_NAME", STATE_NAMES))
)
union = states.geometry()

s2 = ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
cs = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")


# ------------------------------------------------------------------ rainfall strata
def _annual_total(y):
    return (
        ee.ImageCollection("UCSB-CHG/CHIRPS/DAILY")
        .filterDate(f"{y}-01-01", f"{y + 1}-01-01")
        .sum()
        .rename("precipitation")
    )


mapr = (
    ee.ImageCollection([_annual_total(y) for y in range(2016, 2026)])
    .mean()
    .rename("MAP")
)
STRATA = {
    "S1_core_sahel": mapr.lt(500),
    "S2_transition": mapr.gte(500).And(mapr.lt(700)),
    "S3_sudanian": mapr.gte(700),
}


# ------------------------------------------------------------------ compositing
def add_cs(img):
    idx = img.get("system:index")
    cs_img = cs.filter(ee.Filter.eq("system:index", idx)).first()
    return img.addBands(ee.Image(cs_img).select(["cs_cdf"]))


def mask_cs(img):
    return img.updateMask(img.select("cs_cdf").gte(0.60))


def window_collection(start, end):
    """S2 scenes for the window that also have a Cloud Score+ counterpart."""
    cs_ids = cs.filterDate(start, end).filterBounds(bbox).aggregate_array("system:index")
    return (
        s2.filterDate(start, end)
        .filterBounds(bbox)
        .filter(ee.Filter.inList("system:index", cs_ids))
        .map(add_cs)
        .map(mask_cs)
    )


def index_stack(img):
    """NDVI, EVI, SAVI, BSI, MNDWI from a reflectance composite (DN scale)."""
    f = img.divide(10000.0)
    nir, red, blue, green, swir = (
        f.select("B8"), f.select("B4"), f.select("B2"), f.select("B3"), f.select("B11")
    )

    ndvi = img.normalizedDifference(["B8", "B4"]).rename("NDVI")
    mndwi = img.normalizedDifference(["B3", "B11"]).rename("MNDWI")

    # EVI: 2.5*(NIR-Red)/(NIR+6*Red-7.5*Blue+1)
    denom = nir.add(red.multiply(6)).subtract(blue.multiply(7.5)).add(1.0)
    evi = nir.subtract(red).multiply(2.5).divide(denom).rename("EVI").clamp(-1.5, 1.5)

    # SAVI with L = 0.5
    savi = (
        nir.subtract(red).divide(nir.add(red).add(0.5)).multiply(1.5).rename("SAVI")
    )

    # BSI: ((SWIR+Red) - (NIR+Blue)) / ((SWIR+Red) + (NIR+Blue))
    bsi = (
        img.select("B11").add(img.select("B4"))
        .subtract(img.select("B8").add(img.select("B2")))
        .divide(
            img.select("B11").add(img.select("B4"))
            .add(img.select("B8").add(img.select("B2")))
        )
        .rename("BSI")
    )
    return ee.Image.cat([ndvi, evi, savi, bsi, mndwi])


# ------------------------------------------------------------------ payload
results = {"query": "20_seasonal_composites", "method": METHOD, "windows": {}, "_call_log": []}
if OUT.exists():
    with open(OUT, encoding="utf-8") as fh:
        prev = json.load(fh)
    if prev.get("method") == METHOD:
        results = prev
        results.setdefault("_call_log", [])
        print(f"resuming: {len(results['windows'])} windows already saved", flush=True)
    else:
        print("method changed -> discarding cached windows", flush=True)


def save():
    results["windows"] = {k: results["windows"][k] for k in WINDOW_ORDER if k in results["windows"]}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, default=str)


# One geometry per state, resolved once. reduceRegion per state is used instead
# of reduceRegions+map(strip) because the strip trick returned empty features
# after a getInfo round-trip (properties lost); a plain dictionary of small
# reductions is both simpler and payload-safe.
STATE_GEOMS = {s: states.filter(ee.Filter.eq("GAUL1_NAME", s)).first().geometry()
               for s in STATE_NAMES}


def run_window(w):
    """One window, evaluated in four small batches.

    A single 13-key payload failed every window with "Too many concurrent
    aggregations"; the project limit is lower than the pilot suggested. So the
    window is evaluated in stages of <= 5 aggregations. The composite graph is
    walked once per stage, which is cheap (a few seconds) and quota-free.
    """
    start, end = WINDOWS[w]
    t0 = time.time()
    print(f"\n[{w}] {start} -> {end}", flush=True)

    col = window_collection(start, end)
    med = col.select(BANDS).median()
    idx = index_stack(med)
    valid = col.select("B8").count()

    # stage 1 - scene supply and valid-pixel coverage
    val = batched({
        "scenes_total": s2.filterDate(start, end).filterBounds(bbox).size(),
        "scenes_cs": col.size(),
        "mean_valid_obs": valid.reduceRegion(
            ee.Reducer.mean(), union, METHOD["zonal_scale_m"], maxPixels=1e9, tileScale=8
        ).get("B8"),
        "frac_ge3": valid.gte(3).reduceRegion(
            ee.Reducer.mean(), union, METHOD["zonal_scale_m"], maxPixels=1e9, tileScale=8
        ).get("B8"),
    }, size=4)

    # stage 2 - study-area mean and the three rainfall strata
    strata = {
        name: idx.updateMask(mask).reduceRegion(
            ee.Reducer.mean(), union, METHOD["stratum_scale_m"],
            maxPixels=1e9, tileScale=8,
        )
        for name, mask in STRATA.items()
    }
    val.update(batched({
        "overall": idx.reduceRegion(
            ee.Reducer.mean(), union, METHOD["zonal_scale_m"], maxPixels=1e9, tileScale=8
        ),
        "by_stratum": ee.Dictionary(strata),
    }, size=2))

    # stage 3 - per state (split so no request carries more than 4 states)
    per_state = {}
    names = list(STATE_GEOMS)
    for i in range(0, len(names), 4):
        chunk = names[i:i + 4]
        per_state.update(batched({
            s: idx.reduceRegion(
                ee.Reducer.mean(), STATE_GEOMS[s], METHOD["zonal_scale_m"],
                maxPixels=1e9, tileScale=8,
            )
            for s in chunk
        }, size=4))
    val["by_state"] = per_state

    val["start"], val["end"] = start, end
    val["elapsed_s"] = round(time.time() - t0, 1)

    results["windows"][w] = val
    results["_call_log"].append({"window": w, "status": "ok", "elapsed_s": val["elapsed_s"]})
    save()
    print(f"   ok  ({val['elapsed_s']} s)  scenes={val['scenes_cs']}  "
          f"obs/pixel={val['mean_valid_obs']:.1f}  NDVI={val['overall'].get('NDVI'):.3f}",
          flush=True)


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else None
    todo = [which] if which else [w for w in WINDOW_ORDER if w not in results["windows"]]
    if which and which not in WINDOWS:
        raise SystemExit(f"unknown window {which}; choose from {WINDOW_ORDER}")
    if not todo:
        print("nothing to do - all windows present")
        return
    for w in todo:
        if w in results["windows"] and not which:
            continue
        try:
            run_window(w)
        except Exception as exc:  # noqa: BLE001
            msg = str(exc)[:400]
            print(f"   FAILED {w}: {msg}", flush=True)
            results["_call_log"].append({"window": w, "status": "failed", "error": msg})
            save()
    print("\ndone")


if __name__ == "__main__":
    main()
