"""
Phase 03 - query 26: multi-date classification, spatial cross-validation and the
per-class accuracy the brief demands.

Phase 02's nearest-centroid pilot reached OA 0.467 and exposed three specific
weaknesses (grass <-> crop B 0.64, built <-> bare B 0.91, dense <-> open woody
B 0.85). This query tests whether added evidence fixes them, and reports the
answer honestly whether or not it does.

Design
------
* Features are the 2025 season pair plus explicit multi-date evidence:
    wet  NDVI, SAVI, EVI, BSI, MNDWI   (5)
    dry  NDVI, SAVI, BSI, MNDWI        (4)
    wet-dry NDVI difference, wet-dry BSI difference (2)
    dry BSI 3x3 standard deviation - settlement/field texture (1)
    GHSL built-up surface 2020 - settlement prior, 100 m (1)
  = 13 features, the "full" set.
* The "spectral" set drops the last two, i.e. exactly the Phase-02 evidence, so
  the two confusion matrices are directly comparable.
* Reference labels: Dynamic World annual mode (10 m), because DW runs to 2025
  and therefore matches the observation years; WorldCover stops in 2021.
* Validation is SPATIALLY BLOCKED: folds are assigned by 0.5 degree cell, so a
  test point never shares a block with its training points. Random splits
  overstate accuracy on autocorrelated imagery.

Everything is saved per step and resumable. Pilot: `python 26_classification.py pilot`
runs a reduced Yobe-only sample to prove the graph before the full area.
"""

import json
import sys
import time
from pathlib import Path

import ee

from _ee_batch import batched

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
OUT = DATA / "_classification.json"

PROJECT = "dazzling-sector-517617-i1"
STATE_NAMES = ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]
BBOX = [3.4711, 10.0222, 14.6781, 13.9010]

WINDOWS = {}
for y in range(2020, 2026):
    WINDOWS[f"wet{y}"] = (f"{y}-06-01", f"{y}-10-01")
    WINDOWS[f"dry{y}"] = (f"{y}-11-01", f"{y + 1}-03-01")

BANDS = ["B2", "B3", "B4", "B8", "B8A", "B11", "B12"]

# project legend 1..7; label codes are kept as they are used in every table
CLASSES = {1: "dense_woody", 2: "open_woody", 3: "grassland", 4: "cropland",
           5: "bare", 6: "built", 7: "water_wetland"}

# Dynamic World label codes follow the EE BAND ORDER, which is
#   water, trees, grass, flooded_vegetation, crops, shrub_and_scrub, built, bare,
#   snow_and_ice
# i.e. 6 = built and 7 = bare. (The DW documentation lists built before bare in
# some versions; verified against bandNames() and a histogram over Yobe - using
# the documented order masked all bare ground and returned no built pixels at
# all, which silently broke the built <-> bare comparison this query exists for.)
DW_TO_PROJECT = {0: 7, 1: 1, 2: 3, 3: 7, 4: 4, 5: 2, 6: 6, 7: 5, 8: None}

FEATURES_FULL = ["wet_NDVI", "wet_SAVI", "wet_EVI", "wet_BSI", "wet_MNDWI",
                 "dry_NDVI", "dry_SAVI", "dry_BSI", "dry_MNDWI",
                 "dNDVI", "dBSI", "dry_BSI_tex", "ghsl_built"]
FEATURES_SPECTRAL = FEATURES_FULL[:11]

METHOD = {
    "reference": "GOOGLE/DYNAMICWORLD/V1 annual mode of label (10 m)",
    "label_mapping": DW_TO_PROJECT,
    "features_full": FEATURES_FULL,
    "features_spectral": FEATURES_SPECTRAL,
    "classifier": "smileRandomForest(100, minLeafPopulation=3, bagFraction=0.6, seed=7)",
    "validation": "5-fold spatially blocked CV, folds = (floor(lon/0.5) + 3*floor(lat/0.5)) mod 5",
    "points_per_class": 250,
    "payload_version": 3,
}

ee.Initialize(project=PROJECT)
# Give every request a deadline. Several whole-area requests in this phase hung
# indefinitely - returning neither a result nor an error - which blocks a run
# with no traceback. A deadline converts that into an exception the retry logic
# can act on. The argument is MILLISECONDS: passing 240 yields "read timeout=0.24"
# and every call fails instantly. 900 s, not 300 s: `getThumbId` blocks until the
# requested sub-region has been computed, and the classification thumbnails in
# query 28 routinely need more than five minutes, so a 300 s deadline aborted
# good requests.
ee.data.setDeadline(900000)
ee.data.setMaxRetries(2)
bbox = ee.Geometry.Rectangle(BBOX, None, False)
states = (
    ee.FeatureCollection("FAO/GAUL/2025/level1")
    .filter(ee.Filter.eq("ISO3_CODE", "NGA"))
    .filter(ee.Filter.inList("GAUL1_NAME", STATE_NAMES))
)
union = states.geometry()

s2 = ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
cs = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")


# ------------------------------------------------------------------ composites
def add_cs(img):
    idx = img.get("system:index")
    return img.addBands(
        ee.Image(cs.filter(ee.Filter.eq("system:index", idx)).first()).select(["cs_cdf"]))


def masked_collection(start, end, thr=0.60):
    """Cloud Score+ masked collection.

    `thr` exists so Phase 04 can test a stricter mask (Harmattan sensitivity)
    against the adopted 0.60 without duplicating this logic. The default is the
    Phase 02 value, so every Phase 03 call is unchanged.
    """
    cs_ids = cs.filterDate(start, end).filterBounds(bbox).aggregate_array("system:index")
    return (s2.filterDate(start, end).filterBounds(bbox)
            .filter(ee.Filter.inList("system:index", cs_ids))
            .map(add_cs).map(lambda i: i.updateMask(i.select("cs_cdf").gte(thr))))


def indices(img):
    f = img.divide(10000.0)
    nir, red, blue, swir, green = (f.select("B8"), f.select("B4"), f.select("B2"),
                                   f.select("B11"), f.select("B3"))
    ndvi = img.normalizedDifference(["B8", "B4"]).rename("NDVI")
    mndwi = img.normalizedDifference(["B3", "B11"]).rename("MNDWI")
    evi = (nir.subtract(red).multiply(2.5)
           .divide(nir.add(red.multiply(6)).subtract(blue.multiply(7.5)).add(1.0))
           .rename("EVI").clamp(-1.5, 1.5))
    savi = (nir.subtract(red).divide(nir.add(red).add(0.5)).multiply(1.5).rename("SAVI"))
    bsi = (img.select("B11").add(img.select("B4"))
           .subtract(img.select("B8").add(img.select("B2")))
           .divide(img.select("B11").add(img.select("B4"))
                   .add(img.select("B8").add(img.select("B2")))).rename("BSI"))
    return ee.Image.cat([ndvi, evi, savi, bsi, mndwi])


def season_stack(year):
    """13-band feature image for one year."""
    wet = indices(masked_collection(*WINDOWS[f"wet{year}"]).select(BANDS).median())
    dry = indices(masked_collection(*WINDOWS[f"dry{year}"]).select(BANDS).median())

    wet_r = wet.rename([f"wet_{b}" for b in ["NDVI", "EVI", "SAVI", "BSI", "MNDWI"]])
    dry_r = dry.select(["NDVI", "SAVI", "BSI", "MNDWI"]).rename(
        ["dry_NDVI", "dry_SAVI", "dry_BSI", "dry_MNDWI"])

    # texture: 3x3 standard deviation of dry BSI, the settlement/field-edge signal
    kernel = ee.Kernel.square(radius=1, units="pixels", normalize=False)
    tex = (dry.select("BSI").reduceNeighborhood(ee.Reducer.stdDev(), kernel)
           .rename("dry_BSI_tex"))

    # settlement prior: GHSL built-up surface (m2 per 100 m cell), 2020 epoch
    ghsl = (ee.Image("JRC/GHSL/P2023A/GHS_BUILT_S/2020").select("built_surface")
            .rename("ghsl_built"))

    stack = (wet_r.addBands(dry_r)
             .addBands(wet.select("NDVI").subtract(dry.select("NDVI")).rename("dNDVI"))
             .addBands(wet.select("BSI").subtract(dry.select("BSI")).rename("dBSI"))
             .addBands(tex).addBands(ghsl))
    return stack.select(FEATURES_FULL)


def reference_labels(year):
    """Dynamic World annual label mode, remapped to the project legend."""
    dw = (ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1")
          .filterDate(f"{year}-01-01", f"{year + 1}-01-01")
          .filterBounds(bbox).select("label"))
    mode = dw.mode()
    remapped = ee.Image(0).byte()
    for dw_code, proj in DW_TO_PROJECT.items():
        if proj is None:
            continue
        remapped = remapped.where(mode.eq(dw_code), proj)
    # drop snow_and_ice only (label 8; label 7 is bare and must be kept)
    return remapped.rename("lulc").updateMask(mode.neq(8)).selfMask()


def add_fold(f):
    c = f.geometry().coordinates()
    fx = ee.Number(c.get(0)).divide(0.5).floor()
    fy = ee.Number(c.get(1)).divide(0.5).floor()
    return f.set("fold", fx.add(fy.multiply(3)).mod(5))


# ------------------------------------------------------------------ state
def canon(d):
    """JSON-canonical form, so int dict keys survive a save/load round trip."""
    return json.dumps(d, sort_keys=True, default=str)


results = {"query": "26_classification", "method": METHOD,
           "samples": {}, "cv": {}, "_call_log": []}
if OUT.exists():
    with open(OUT, encoding="utf-8") as fh:
        prev = json.load(fh)
    if canon(prev.get("method")) == canon(METHOD):
        results = prev
        results.setdefault("_call_log", [])
    else:
        print("method changed - recomputing", flush=True)


def save():
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, default=str)


# ------------------------------------------------------------------ sampling
def sample_year(year, n_per_class, region, tag):
    key = f"{year}_{tag}"
    if results["samples"].get(key, {}).get("n"):
        print(f"   samples {key} already saved", flush=True)
        return
    labels = reference_labels(year)
    stack = season_stack(year)
    t0 = time.time()
    total = n_per_class * 7

    # Two cheap steps instead of one impossible one:
    #   1. choose locations on the label image at 100 m (full-res evaluation of
    #      the whole annual Dynamic World mode over a state is what timed out)
    #   2. read the 13 features at those 420 points at 10 m
    pts = labels.stratifiedSample(
        numPoints=n_per_class, classBand="lulc", region=region, scale=100,
        classValues=[1, 2, 3, 4, 5, 6, 7],
        classPoints=[n_per_class] * 7,
        seed=42, geometries=True, tileScale=8, dropNulls=True,
    ).map(add_fold)

    # sampleRegions returns only band values; the point coordinates have to be
    # added explicitly or the saved table cannot be rebuilt into a collection.
    rows = [f["properties"] for f in
            stack.sampleRegions(collection=pts, properties=["lulc", "fold"],
                                scale=10, geometries=True, tileScale=8)
            .filter(ee.Filter.notNull(FEATURES_FULL))
            .map(lambda f: f.set("lon", f.geometry().coordinates().get(0))
                 .set("lat", f.geometry().coordinates().get(1)))
            .toList(total).getInfo()]
    counts = {}
    for r in rows:
        c = str(int(r["lulc"]))
        counts[c] = counts.get(c, 0) + 1

    results["samples"][key] = {
        "year": year, "tag": tag, "n": len(rows), "counts": counts,
        "features": FEATURES_FULL, "rows": rows,
        "label_sample_scale_m": 100, "feature_scale_m": 10,
        "seconds": round(time.time() - t0, 1),
    }
    save()
    print(f"   samples {key}: n={len(rows)} counts={counts} "
          f"({results['samples'][key]['seconds']} s)", flush=True)


def pop_samples(key):
    """Rebuild a FeatureCollection from the saved rows (no ES query needed)."""
    feats = []
    for r in results["samples"][key]["rows"]:
        lon, lat = r.get("lon"), r.get("lat")
        if lon is None or lat is None:
            continue
        props = {k: v for k, v in r.items() if k not in ("lon", "lat")}
        feats.append(ee.Feature(ee.Geometry.Point([lon, lat]), props))
    return ee.FeatureCollection(feats)


# ------------------------------------------------------------------ CV
def cross_validate(fc, features, tag, k=5):
    if results["cv"].get(tag):
        print(f"   cv {tag} already saved", flush=True)
        return
    t0 = time.time()
    folds = []
    for f in range(k):
        train = fc.filter(ee.Filter.neq("fold", f))
        test = fc.filter(ee.Filter.eq("fold", f))
        rf = ee.Classifier.smileRandomForest(
            numberOfTrees=100, minLeafPopulation=3, bagFraction=0.6, seed=7
        ).train(train, "lulc", features)
        cm = test.classify(rf, "pred").errorMatrix("lulc", "pred")
        val = batched({
            "matrix": cm,
            "accuracy": cm.accuracy(),
            "kappa": cm.kappa(),
            "producers": cm.producersAccuracy(),
            "consumers": cm.consumersAccuracy(),
            "n_test": test.size(),
        }, size=5)
        folds.append(val)
        print(f"      fold {f}: OA={val['accuracy']:.3f} n={val['n_test']}", flush=True)
    results["cv"][tag] = {"folds": folds, "features": features,
                          "seconds": round(time.time() - t0, 1)}
    save()
    print(f"   cv {tag} done ({results['cv'][tag]['seconds']} s)", flush=True)


def main():
    pilot = len(sys.argv) > 1 and sys.argv[1] == "pilot"
    if pilot:
        region = (states.filter(ee.Filter.eq("GAUL1_NAME", "Yobe")).geometry())
        tag, n = "pilot_yobe", 60
        print("PILOT: Yobe only, 60 points/class", flush=True)
    else:
        region, tag, n = union, "full", 250

    for year in (2025, 2020):
        print(f"\n[{year}]", flush=True)
        sample_year(year, n, region, tag)
        key = f"{year}_{tag}"
        if not results["samples"].get(key, {}).get("rows"):
            print("   no samples - stopping", flush=True)
            continue
        fc = pop_samples(key)
        if tag == "full":
            cross_validate(fc, FEATURES_FULL, f"{year}_full")
            if year == 2025:
                cross_validate(fc, FEATURES_SPECTRAL, f"{year}_spectral")
        else:
            cross_validate(fc, FEATURES_FULL, f"{year}_{tag}")
    print("\ndone")


if __name__ == "__main__":
    main()
