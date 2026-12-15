"""
Phase 02 - query 10 (v2): finalize the boundary with a CHIRPS rainfall stratum.

v1 ran calls 1-3 successfully (saved to _rainfall_strata.json) and then failed
client-side: a FeatureCollection.getInfo() returns a {'type','features'} dict,
not a list, so the mean-per-state dictionary could not be built. v2:
  * resumes from the saved JSON and skips completed calls
  * parses FeatureCollection payloads correctly
  * completes the ecoregion cross-check (call 4)

Design decision (recorded): the baseline is the recent decade 2016-2025, which
contains the study window, rather than a 1991-2020 normal (that would require
~11,000 daily CHIRPS images). Sensitivity of the strata to the baseline and to
the threshold choice is quantified in study_area_finalization.md.

All operations are coarse climate zonation (5.6 km native CHIRPS grid, 1 km
area accounting). No imagery is downloaded; no 10 m pixel work; no export.
"""

import json
from pathlib import Path

import ee

HERE = Path(__file__).resolve().parent
PROJECT = "dazzling-sector-517617-i1"
STATE_NAMES = ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]
OUT = HERE / "_rainfall_strata.json"

ee.Initialize(project=PROJECT)

states = (
    ee.FeatureCollection("FAO/GAUL/2025/level1")
    .filter(ee.Filter.eq("ISO3_CODE", "NGA"))
    .filter(ee.Filter.inList("GAUL1_NAME", STATE_NAMES))
)
union = states.geometry()

if OUT.exists():
    with open(OUT, encoding="utf-8") as fh:
        results = json.load(fh)
else:
    results = {
        "query": "10_rainfall_strata",
        "source": "UCSB-CHG/CHIRPS/DAILY",
        "baseline_years": "2016-2025",
        "spatial_filter": "FAO/GAUL/2025/level1, ISO3_CODE=NGA, 7 study states (union)",
        "_call_log": [],
    }
results.setdefault("_call_log", [])
call_log = results["_call_log"]


def save():
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, default=str)


def ask(label, obj, key=None):
    if key and results.get(key) is not None:
        print(f"  skip : {label}", flush=True)
        return results[key]
    val = obj.getInfo()
    call_log.append({"label": label, "status": "ok"})
    print(f"  ok   : {label}", flush=True)
    if key:
        results[key] = val
    save()
    return val


def feat_props(val):
    """FeatureCollection getInfo -> list of property dicts."""
    if isinstance(val, dict) and "features" in val:
        return [f.get("properties", {}) for f in val["features"]]
    return []


# ---------------------------------------------------------------- CHIRPS mean
chirps = ee.ImageCollection("UCSB-CHG/CHIRPS/DAILY")
YEARS = list(range(2016, 2026))


def annual_total(y):
    return (
        chirps.filterDate(f"{y}-01-01", f"{y + 1}-01-01")
        .sum()
        .rename("precipitation")
        .set("year", y)
    )


mapr = ee.ImageCollection([annual_total(y) for y in YEARS]).mean().rename("map_mm")

# 1) MAP distribution (already saved by v1)
print("Question 1/4: MAP distribution", flush=True)
stats_payload = ee.Dictionary({
    "map_stats_mm": mapr.reduceRegion(
        reducer=ee.Reducer.minMax()
        .combine(ee.Reducer.mean(), sharedInputs=True)
        .combine(ee.Reducer.percentile([5, 25, 50, 75, 95]), sharedInputs=True),
        geometry=union, scale=5566, maxPixels=1e8, bestEffort=True,
    ),
    "map_histogram": mapr.reduceRegion(
        reducer=ee.Reducer.histogram(140, 50, 1450),
        geometry=union, scale=5566, maxPixels=1e8, bestEffort=True,
    ),
})
ask("MAP stats + histogram (5.6 km)", stats_payload, "map_distribution")

# 2) Per-state areas under candidate thresholds (1 km) - saved by v1
print("Question 2/4: per-state threshold areas", flush=True)


def strip(f):
    return ee.Feature(None, ee.Feature(f).toDictionary())


thresholds = [400, 500, 600, 700, 750, 800]
band_imgs = [
    ee.Image.pixelArea().divide(1e6).updateMask(mapr.lt(t)).rename(f"below_{t}")
    for t in thresholds
]
area_stack = ee.Image.cat(band_imgs)
area_payload = area_stack.reduceRegions(
    collection=states, reducer=ee.Reducer.sum(), scale=1000, tileScale=4
).map(strip)
ask("threshold areas per state (1 km)", area_payload, "threshold_areas_by_state")

# 3) Total areas - saved by v1
print("Question 3/4: total threshold areas", flush=True)
total_payload = area_stack.reduceRegion(
    reducer=ee.Reducer.sum(), geometry=union, scale=1000, maxPixels=1e8, tileScale=4
)
ask("threshold areas total (1 km)", total_payload, "threshold_areas_total")

# 3b) Mean MAP per state - v1 got the value but failed while building the dict
print("Question 3b/4: mean MAP per state", flush=True)
state_mean_payload = mapr.reduceRegions(
    collection=states, reducer=ee.Reducer.mean(), scale=5566, tileScale=4
).map(strip)
rows = ask("MAP mean per state", state_mean_payload, "map_mean_by_state_raw")
results["map_mean_by_state"] = {
    p.get("GAUL1_NAME"): p.get("mean") for p in feat_props(rows)
}
save()

# 4) Independent cross-check: MAP inside the RESOLVE ecoregion polygons
print("Question 4/4: MAP inside RESOLVE ecoregions", flush=True)
eco = ee.FeatureCollection("RESOLVE/ECOREGIONS/2017")


def eco_geom(name):
    return (
        eco.filter(ee.Filter.eq("ECO_NAME", name)).first().geometry()
        .intersection(union, ee.ErrorMargin(1000))
    )


sahel_geom = eco_geom("Sahelian Acacia savanna")
sudan_geom = eco_geom("West Sudanian savanna")

cross_payload = ee.Dictionary({
    "sahelian_acacia": ee.Dictionary({
        "area_km2": sahel_geom.area().divide(1e6),
        "map_mean_mm": mapr.reduceRegion(
            ee.Reducer.mean(), sahel_geom, 5566, maxPixels=1e8).get("map_mm"),
    }),
    "west_sudanian": ee.Dictionary({
        "area_km2": sudan_geom.area().divide(1e6),
        "map_mean_mm": mapr.reduceRegion(
            ee.Reducer.mean(), sudan_geom, 5566, maxPixels=1e8).get("map_mm"),
    }),
})
ask("MAP inside Sahelian / Sudanian ecoregions", cross_payload, "ecoregion_crosscheck")

# ------------------------------------------------------------ client-side report
print()
print("=" * 74)
dist = results.get("map_distribution") or {}
stats = (dist.get("map_stats_mm") or {}) if isinstance(dist, dict) else {}
print("MAP (mm/yr, 2016-2025):")
for k in ["map_mm_min", "map_mm_p5", "map_mm_p25", "map_mm_p50",
          "map_mm_mean", "map_mm_p75", "map_mm_p95", "map_mm_max"]:
    if k in stats:
        print(f"  {k:<14}: {stats[k]:8.1f}")

total = results.get("threshold_areas_total") or {}
TOTAL = 267583.0
print("\nArea below each threshold (km^2, share of the seven states):")
for t in thresholds:
    v = total.get(f"below_{t}")
    if isinstance(v, (int, float)):
        print(f"  <{t:>4} mm : {v:>9,.0f}  ({100*v/TOTAL:5.1f} %)")

print("\nStrata with a 500/700 split (km^2):")
try:
    a500, a700 = total["below_500"], total["below_700"]
    print(f"  core Sahel   (<500) : {a500:>9,.0f}  ({100*a500/TOTAL:5.1f} %)")
    print(f"  transition (500-700): {a700-a500:>9,.0f}  ({100*(a700-a500)/TOTAL:5.1f} %)")
    print(f"  Sudanian     (>700) : {TOTAL-a700:>9,.0f}  ({100*(TOTAL-a700)/TOTAL:5.1f} %)")
except KeyError:
    print("  (unavailable)")

print("\nStrata with a 600/800 split (sensitivity, km^2):")
try:
    a600, a800 = total["below_600"], total["below_800"]
    print(f"  core Sahel   (<600) : {a600:>9,.0f}  ({100*a600/TOTAL:5.1f} %)")
    print(f"  transition (600-800): {a800-a600:>9,.0f}  ({100*(a800-a600)/TOTAL:5.1f} %)")
    print(f"  Sudanian     (>800) : {TOTAL-a800:>9,.0f}  ({100*(TOTAL-a800)/TOTAL:5.1f} %)")
except KeyError:
    print("  (unavailable)")

print("\nPer state: area below 500 / 700 mm (km^2) and MAP mean (mm/yr):")
means = results.get("map_mean_by_state") or {}
for p in feat_props(results.get("threshold_areas_by_state")):
    name = p.get("GAUL1_NAME")
    print(f"  {name:>8}: <500 {p.get('below_500', 0):>7,.0f}   "
          f"<700 {p.get('below_700', 0):>7,.0f}   MAP {means.get(name, float('nan')):6.0f}")

print("\nRESOLVE ecoregion cross-check:")
print(json.dumps(results.get("ecoregion_crosscheck"), indent=2))
print(f"\nSaved -> {OUT}")
