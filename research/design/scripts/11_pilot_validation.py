"""
Phase 02 - query 11: pilot validation (2020 and 2025, one area, four composites).

Single-run design so that no composite is ever computed twice:
  A. pilot metadata + local CHIRPS MAP (locates the pilot in a stratum)
  B. four composites (dry 2020 / wet 2020 / dry 2025 / wet 2025) with the
     Cloud Score+ mask, plus coverage statistics
  C. cloud-mask comparison: Cloud Score+ vs s2cloudless (clear-observation
     fraction, and over-masking test on bright classes)
  D. WorldCover 2020 class proportions in the pilot
  E. stratified spectral sampling (200 points per WorldCover class) from a
     44-band stack -> separability evidence, computed locally in-process
  F. true-colour and NDVI thumbnails (640 px previews, not analysis rasters)

All pixel work is confined to a ~33 x 33 km pilot box. Nothing is exported,
no classifier is trained on the study area, and no full-resolution reduction
is run outside the pilot.

Outputs:
  research/design/scripts/_pilot_validation.json
  research/design/figures/pilot_<season>_<year>_rgb.png / _ndvi.png
"""

import json
import urllib.request
from pathlib import Path

import ee

HERE = Path(__file__).resolve().parent
FIG = HERE.parent / "figures"
OUT = HERE / "_pilot_validation.json"
FIG.mkdir(parents=True, exist_ok=True)

PROJECT = "dazzling-sector-517617-i1"
STATE_NAMES = ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]

# Hadejia-Nguru wetland / irrigated-farmland mosaic, Jigawa-Yobe.
# [minLon, minLat, maxLon, maxLat] ~33 x 33 km
PILOT = [10.15, 12.45, 10.45, 12.75]

WINDOWS = {
    "dry2020": ("2020-11-01", "2021-03-01"),
    "wet2020": ("2020-06-01", "2020-10-01"),
    "dry2025": ("2025-11-01", "2026-03-01"),
    "wet2025": ("2025-06-01", "2025-10-01"),
}

# Guard against the exact bug that produced a 16-month "wet 2025" window
# (2025-06-01 -> 2026-10-01, i.e. two wet seasons and 292 scenes): no single
# seasonal window may exceed 130 days.
from datetime import date as _date  # noqa: E402


def _span(start, end):
    return (_date.fromisoformat(end) - _date.fromisoformat(start)).days


for _w, (_s, _e) in WINDOWS.items():
    if _span(_s, _e) > 130:
        raise SystemExit(f"window {_w} spans {_span(_s, _e)} days - fix WINDOWS")

BANDS = ["B2", "B3", "B4", "B8", "B8A", "B11", "B12"]

# WorldCover 2020 code -> (project class name, sample label)
WC_CLASSES = {
    10: "dense_woody",
    20: "open_shrub",
    30: "grassland",
    40: "cropland",
    50: "built",
    60: "bare",
    80: "water",
    90: "wetland",
}

ee.Initialize(project=PROJECT)
pilot = ee.Geometry.Rectangle(PILOT, None, False)

states = (
    ee.FeatureCollection("FAO/GAUL/2025/level1")
    .filter(ee.Filter.eq("ISO3_CODE", "NGA"))
    .filter(ee.Filter.inList("GAUL1_NAME", STATE_NAMES))
)

s2 = ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
cs = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")
prob = ee.ImageCollection("COPERNICUS/S2_CLOUD_PROBABILITY")
wc = ee.ImageCollection("ESA/WorldCover/v100").first()

results = {"query": "11_pilot_validation", "pilot_bbox": PILOT, "_call_log": []}

WINDOW_SPEC = "|".join(f"{k}:{v[0]}..{v[1]}" for k, v in WINDOWS.items())

# Resume from the artefact ONLY if it was produced from the same window
# definitions. The first full run used a 16-month wet-2025 window
# (2025-06-01 -> 2026-10-01); anything cached under a different spec must be
# discarded rather than silently mixed with corrected results.
if OUT.exists():
    with open(OUT, encoding="utf-8") as fh:
        prev = json.load(fh)
    if prev.get("window_spec") == WINDOW_SPEC:
        results = prev
        results.setdefault("_call_log", [])
        print("resuming from existing artefact (window spec matches)", flush=True)
    else:
        print("window spec changed -> cached results discarded", flush=True)
        for stale in FIG.glob("pilot_wet2025_*.png"):
            stale.unlink()
            print(f"   removed stale {stale.name}", flush=True)
results["window_spec"] = WINDOW_SPEC


def save():
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, default=str)


def ask(label, obj, key=None):
    if key and results.get(key) is not None:
        print(f"  skip : {label}", flush=True)
        return results[key]
    val = obj.getInfo()
    results["_call_log"].append({"label": label, "status": "ok"})
    print(f"  ok   : {label}", flush=True)
    if key:
        results[key] = val
    save()
    return val


# ---------------------------------------------------------------- A. metadata
print("A: pilot metadata and local rainfall", flush=True)
chirps = ee.ImageCollection("UCSB-CHG/CHIRPS/DAILY")


def annual_total(y):
    return chirps.filterDate(f"{y}-01-01", f"{y + 1}-01-01").sum().rename("precipitation")


pilot_mapr = ee.ImageCollection(
    [annual_total(y) for y in range(2016, 2026)]
).mean().rename("map_mm")

meta_payload = ee.Dictionary({
    "pilot_area_km2": pilot.area(1000).divide(1e6),
    "states_intersected": states.filterBounds(pilot).aggregate_array("GAUL1_NAME"),
    "map_mm_mean": pilot_mapr.reduceRegion(
        ee.Reducer.mean(), pilot, 5566, maxPixels=1e8).get("map_mm"),
    "s2_scenes_all_windows": {
        w: s2.filterDate(r[0], r[1]).filterBounds(pilot).size()
        for w, r in WINDOWS.items()
    },
})
ask("pilot metadata + CHIRPS MAP + scene counts", meta_payload, "pilot_meta")


# ------------------------------------------------------------- B/C. composites
def add_cs(img):
    idx = img.get("system:index")
    cs_img = cs.filter(ee.Filter.eq("system:index", idx)).first()
    # NOTE: Cloud Score+ exposes only 'cs' and 'cs_cdf' for part of the archive
    # (older scenes); the full 8-band product (incl. 'shadow') starts later.
    # A uniform 2020-2025 method therefore cannot rely on the shadow band.
    return img.addBands(ee.Image(cs_img).select(["cs_cdf"]))


def mask_cs(img):
    # cs_cdf is the calibrated clear-sky probability (cloud + shadow aware).
    return img.updateMask(img.select("cs_cdf").gte(0.60))


def indices(img):
    ndvi = img.normalizedDifference(["B8", "B4"]).rename("NDVI")
    ndmi = img.normalizedDifference(["B8", "B11"]).rename("NDMI")
    mndwi = img.normalizedDifference(["B3", "B11"]).rename("MNDWI")
    bsi = (
        img.select("B11").add(img.select("B4"))
        .subtract(img.select("B8").add(img.select("B2")))
        .divide(
            img.select("B11").add(img.select("B4"))
            .add(img.select("B8").add(img.select("B2")))
        ).rename("BSI")
    )
    return img.addBands([ndvi, ndmi, mndwi, bsi])


def window_collection(w):
    start, end = WINDOWS[w]
    # Only keep scenes that have a Cloud Score+ counterpart: CS+ is missing for
    # a small number of scenes (checked per window and reported), and a blind
    # .first() join fails on those.
    cs_ids = cs.filterDate(start, end).filterBounds(pilot) \
        .aggregate_array("system:index")
    return (
        s2.filterDate(start, end).filterBounds(pilot)
        .filter(ee.Filter.inList("system:index", cs_ids))
        .map(add_cs).map(mask_cs)
    )


composites = {}
valid_cs_by_window = {}
valid_sc_by_window = {}
scenes_by_window = {}

for w in WINDOWS:
    print(f"B: composite {w}", flush=True)
    col = window_collection(w)
    med = indices(col.select(BANDS).median()).select(
        BANDS + ["NDVI", "NDMI", "MNDWI", "BSI"]
    )
    composites[w] = med

    # per-pixel count of clear observations (CS+)
    valid_cs = col.select("B8").count()
    valid_cs_by_window[w] = valid_cs
    scenes_by_window[w] = col.size()

    # s2cloudless: clear-observation count directly from the probability collection
    start, end = WINDOWS[w]
    prob_col = prob.filterDate(start, end).filterBounds(pilot)
    valid_sc = prob_col.map(lambda p: p.select("probability").lt(40)).sum()
    valid_sc_by_window[w] = valid_sc

    payload = ee.Dictionary({
        "scenes_total": s2.filterDate(start, end).filterBounds(pilot).size(),
        "scenes_s2": col.size(),
        "scenes_sc": prob_col.size(),
        "mean_valid_obs_cs": valid_cs.reduceRegion(
            ee.Reducer.mean(), pilot, 30, maxPixels=1e8).get("B8"),
        "frac_ge3_obs_cs": valid_cs.gte(3).reduceRegion(
            ee.Reducer.mean(), pilot, 30, maxPixels=1e8).get("B8"),
        "mean_valid_obs_sc": valid_sc.reduceRegion(
            ee.Reducer.mean(), pilot, 30, maxPixels=1e8).get("probability"),
        "ndvi_mean": med.select("NDVI").reduceRegion(
            ee.Reducer.mean(), pilot, 30, maxPixels=1e8).get("NDVI"),
        "bare_blue_red_mean": (
            med.select("B2").divide(med.select("B4"))
            .updateMask(wc.eq(60))
            .reduceRegion(ee.Reducer.mean(), pilot, 30, maxPixels=1e8).get("B2")
        ),
        "bare_ndvi_mean": (
            med.select("NDVI").updateMask(wc.eq(60))
            .reduceRegion(ee.Reducer.mean(), pilot, 30, maxPixels=1e8).get("NDVI")
        ),
    })
    ask(f"{w} coverage / mask stats", payload, w)

# over-masking test: fraction of clear observations inside bright classes
print("C: over-masking test on bright classes", flush=True)
overmask = {}
for w in ["dry2025", "wet2025"]:
    valid_cs = valid_cs_by_window[w]
    valid_sc = valid_sc_by_window[w]
    overmask[w] = ee.Dictionary({
        "scenes": scenes_by_window[w],
        "bare_clear_cs": valid_cs.updateMask(wc.eq(60)).reduceRegion(
            ee.Reducer.mean(), pilot, 30, maxPixels=1e8).get("B8"),
        "bare_clear_sc": valid_sc.updateMask(wc.eq(60)).reduceRegion(
            ee.Reducer.mean(), pilot, 30, maxPixels=1e8).get("probability"),
        "tree_clear_cs": valid_cs.updateMask(wc.eq(10)).reduceRegion(
            ee.Reducer.mean(), pilot, 30, maxPixels=1e8).get("B8"),
        "tree_clear_sc": valid_sc.updateMask(wc.eq(10)).reduceRegion(
            ee.Reducer.mean(), pilot, 30, maxPixels=1e8).get("probability"),
        "crop_clear_cs": valid_cs.updateMask(wc.eq(40)).reduceRegion(
            ee.Reducer.mean(), pilot, 30, maxPixels=1e8).get("B8"),
        "crop_clear_sc": valid_sc.updateMask(wc.eq(40)).reduceRegion(
            ee.Reducer.mean(), pilot, 30, maxPixels=1e8).get("probability"),
    })
ask("over-masking: clear fraction by class, both methods", ee.Dictionary(overmask),
    "overmasking")

# --------------------------------------------------- D. WorldCover proportions
print("D: WorldCover proportions", flush=True)
wc_hist = ee.Dictionary({
    "hist": wc.reduceRegion(
        ee.Reducer.frequencyHistogram(), pilot, 30, maxPixels=1e8).get("Map")
})
ask("WorldCover class histogram in pilot", wc_hist, "worldcover_histogram")

# ------------------------------------------------------- E. stratified sampling
print("E: stratified spectral sampling (200 points per WorldCover class)", flush=True)

FEATURES = BANDS + ["NDVI", "NDMI", "MNDWI", "BSI"]
stack = composites["dry2020"].rename([f"{b}_dry2020" for b in FEATURES])
for w in ["wet2020", "dry2025", "wet2025"]:
    stack = stack.addBands(
        composites[w].rename([f"{b}_{w}" for b in FEATURES])
    )
stack_wc = stack.addBands(wc.select(["Map"], ["wc"]))

# v1 used sample() on a class-masked image, which does NOT stratify: rare
# classes (bare, water) received 0 points. stratifiedSample is the correct
# tool and is issued in two groups to keep each payload small.
if results.get("sampling_method") != "stratified_v1":
    results["samples"] = {}
    results["sample_counts"] = {}
    results["sampling_method"] = "stratified_v1"
samples = results.get("samples") or {}

GROUPS = [[10, 20, 30, 40], [50, 60, 80, 90]]
for gi, group in enumerate(GROUPS, start=1):
    if all(samples.get(WC_CLASSES[c]) for c in group):
        print(f"   skip strata group {gi} (already saved)", flush=True)
        continue
    print(f"   strata group {gi}: {group}", flush=True)
    s = stack_wc.stratifiedSample(
        numPoints=200, classBand="wc", region=pilot, scale=10,
        classValues=group, classPoints=[200] * len(group),
        seed=42, geometries=False, tileScale=4, dropNulls=True,
    )
    val = ask(f"stratified samples group {gi}", s, None)
    for f in val.get("features", []):
        p = f.get("properties", {})
        try:
            code = int(p.get("wc"))
        except (TypeError, ValueError):
            continue
        name = WC_CLASSES.get(code)
        if name:
            samples.setdefault(name, []).append(p)
    results["samples"] = samples
    results["sample_counts"] = {k: len(v) for k, v in samples.items()}
    save()

print("   sample counts:", results.get("sample_counts"), flush=True)

# ---------------------------------------------------------- F. thumbnails
print("F: thumbnails", flush=True)
thumbs = {}
for w in WINDOWS:
    rgb = composites[w].select(["B4", "B3", "B2"])
    ndvi = composites[w].select("NDVI")
    for kind, img, opts in [
        ("rgb", rgb, {"min": 0, "max": 3000}),
        ("ndvi", ndvi, {"min": -0.2, "max": 0.8,
                        "palette": ["#d7191c", "#fdae61", "#ffffbf",
                                    "#a6d96a", "#1a9641"]}),
    ]:
        url = img.getThumbURL({
            "region": pilot, "dimensions": 640, "format": "png", **opts,
        })
        path = FIG / f"pilot_{w}_{kind}.png"
        if path.exists():
            thumbs[f"{w}_{kind}"] = str(path.name)
            print(f"   skip {path.name}", flush=True)
            continue
        try:
            urllib.request.urlretrieve(url, path)
            thumbs[f"{w}_{kind}"] = str(path.name)
            print(f"   saved {path.name}", flush=True)
        except Exception as exc:  # noqa: BLE001
            thumbs[f"{w}_{kind}"] = f"FAILED: {str(exc)[:120]}"

results["thumbnails"] = thumbs
save()
print(f"\nSaved -> {OUT}")
