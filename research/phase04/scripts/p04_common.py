"""
Phase 04 - shared definitions.

Everything that more than one Phase 04 script needs lives here, and nothing
that costs an Earth Engine call: importing this module only builds lazy graphs.

Design decisions recorded here, because every script inherits them:

Four-class legend (codes used in every map, table and figure)
    1 bare      exposed soil, sand, rock, sparse vegetation
    2 vegetation grass, shrub, woodland, trees, cropland - all vegetation
    3 built     settlements and other impervious surfaces
    4 water     rivers, lakes, reservoirs and detectable surface water

Crosswalk from Dynamic World (EE band order: 0 water, 1 trees, 2 grass,
3 flooded_vegetation, 4 crops, 5 shrub_and_scrub, 6 built, 7 bare, 8 snow):

    0 -> 4 water
    1,2,4,5 -> 2 vegetation
    3 -> 2 vegetation        flooded vegetation is vegetated, not open water
    6 -> 3 built
    7 -> 1 bare
    8 -> masked

Phase 03 grouped DW class 3 (flooded_vegetation) with water as "water_wetland".
Phase 04 separates them and puts flooded vegetation in the vegetation class,
because the agreed water class is "detectable surface water" and a flooded
grassland is not open water. The share of the area affected is measured in
query 40 so the choice can be reversed if it matters.

Features are the Phase 03 "full" set, unchanged (13 bands), so the 4-class
results are directly comparable with the Phase 03 7-class results.
"""

import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PHASE04 = HERE.parent
DATA = PHASE04 / "data"
FIGS = PHASE04 / "figures"
TABLES = PHASE04 / "tables"
for d in (DATA, FIGS, TABLES):
    d.mkdir(parents=True, exist_ok=True)

PHASE03_SCRIPTS = HERE.parent.parent / "analysis" / "scripts"
sys.path.insert(0, str(PHASE03_SCRIPTS))

# Phase 03 modules are imported by path: they are not an installed package.
_spec = importlib.util.spec_from_file_location(
    "p3", PHASE03_SCRIPTS / "26_classification.py")
p3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p3)

ee = p3.ee
STATE_NAMES = p3.STATE_NAMES
BBOX = p3.BBOX

# ---------------------------------------------------------------- legend
CLASS4 = {1: "bare", 2: "vegetation", 3: "built", 4: "water"}
CLASS4_LONG = {1: "Bare land", 2: "Vegetation", 3: "Built-up", 4: "Water bodies"}
PALETTE4 = {1: "#c8b49a", 2: "#4f7d3a", 3: "#8b1a1a", 4: "#2e6f95"}

# DW -> 4-class. Keys are the EE band order codes.
DW_TO4 = {0: 4, 1: 2, 2: 2, 3: 2, 4: 2, 5: 2, 6: 3, 7: 1, 8: None}

# Phase 03 7-class -> 4-class, for the aggregation comparison (no retraining).
SEVEN_TO4 = {1: 2, 2: 2, 3: 2, 4: 2, 5: 1, 6: 3, 7: 4}

CROSSWALK = {
    "dynamic_world": [
        {"dw_code": 0, "dw_name": "water", "class4": 4, "class4_name": "water"},
        {"dw_code": 1, "dw_name": "trees", "class4": 2, "class4_name": "vegetation"},
        {"dw_code": 2, "dw_name": "grass", "class4": 2, "class4_name": "vegetation"},
        {"dw_code": 3, "dw_name": "flooded_vegetation", "class4": 2,
         "class4_name": "vegetation",
         "note": "Phase 03 mapped this to water_wetland; see module docstring"},
        {"dw_code": 4, "dw_name": "crops", "class4": 2, "class4_name": "vegetation"},
        {"dw_code": 5, "dw_name": "shrub_and_scrub", "class4": 2, "class4_name": "vegetation"},
        {"dw_code": 6, "dw_name": "built", "class4": 3, "class4_name": "built"},
        {"dw_code": 7, "dw_name": "bare", "class4": 1, "class4_name": "bare"},
        {"dw_code": 8, "dw_name": "snow_and_ice", "class4": None,
         "class4_name": "masked"},
    ],
    "phase03_seven_class": [
        {"code": 1, "name": "dense_woody", "class4": 2},
        {"code": 2, "name": "open_woody", "class4": 2},
        {"code": 3, "name": "grassland", "class4": 2},
        {"code": 4, "name": "cropland", "class4": 2},
        {"code": 5, "name": "bare", "class4": 1},
        {"code": 6, "name": "built", "class4": 3},
        {"code": 7, "name": "water_wetland", "class4": 4},
    ],
}

FEATURES = p3.FEATURES_FULL      # 13 bands, unchanged from Phase 03
RF_PARAMS = dict(numberOfTrees=100, minLeafPopulation=3, bagFraction=0.6, seed=7)
AREA_SCALE = 250
TOTAL_AREA_KM2 = 267583.0        # GAUL 2025 vector area of the seven states

# ---------------------------------------------------------------- imagery
bbox = p3.bbox
states = p3.states
union = p3.union


def season_stack(year):
    """The Phase 03 13-band feature image, unchanged."""
    return p3.season_stack(year)


def dw_label(year):
    """Dynamic World annual label mode, unmapped, snow removed."""
    dw = (ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1")
          .filterDate(f"{year}-01-01", f"{year + 1}-01-01")
          .filterBounds(bbox).select("label"))
    return dw.mode().updateMask(dw.mode().neq(8))


# ---------------------------------------------------------------- mapped model
# The four-class map is the Phase 03 seven-class Random Forest with its output
# collapsed through SEVEN_TO4. Query 46 measured why: collapsing the validated
# seven-class predictions gains +0.18 OA, while retraining on four classes adds
# -0.01 (coarse sample) to +0.01 (subtype-balanced sample) over that, and the
# subtype retrain pays for its small OA gain by halving bare-land producer
# accuracy (0.60 -> 0.50). Bare land is the class this study is about, so the
# collapse is used and the quoted accuracy is the accuracy of the model that
# actually produced the pixels.
PHASE03_DATA = PHASE04.parent / "analysis" / "data" / "_classification.json"


def p3_rows(year):
    d = load_json(PHASE03_DATA)
    return d["samples"][f"{year}_full"]["rows"]


def p3_trained(year):
    """The Phase 03 seven-class classifier, rebuilt from the cached sample."""
    rows = p3_rows(year)
    feats = [ee.Feature(ee.Geometry.Point([r["lon"], r["lat"]]),
                        {k: v for k, v in r.items() if k not in ("lon", "lat")})
             for r in rows]
    return ee.Classifier.smileRandomForest(**RF_PARAMS).train(
        ee.FeatureCollection(feats), "lulc", FEATURES)


def map4(year):
    """Four-class map: Phase 03 model, legend collapsed. Byte codes 1-4."""
    seven = season_stack(year).classify(p3_trained(year), "lulc_map").toByte()
    return seven.remap(list(SEVEN_TO4.keys()), list(SEVEN_TO4.values())).rename(
        "lulc_map").toByte()


def labels4(year):
    """Reference labels on the four-class legend."""
    mode = dw_label(year)
    out = ee.Image(0).byte()
    for dw_code, c4 in DW_TO4.items():
        if c4 is None:
            continue
        out = out.where(mode.eq(dw_code), c4)
    return out.rename("lulc").selfMask()


def worldcover4():
    """ESA WorldCover 2021 collapsed to the four classes, for a label-quality
    cross-check only. 2021 is the only year available; it is never used as
    ground truth for 2020 or 2025."""
    wc = ee.ImageCollection("ESA/WorldCover/v200").first().select("Map")
    # 10 tree, 20 shrub, 30 grass, 40 crop, 50 built, 60 bare, 70 snow,
    # 80 water, 90 wetland, 95 mangrove, 100 moss
    out = ee.Image(0).byte()
    out = out.where(wc.eq(50), 3)
    out = out.where(wc.eq(80), 4)
    for code in (10, 20, 30, 40, 90, 95, 100):
        out = out.where(wc.eq(code), 2)
    out = out.where(wc.eq(60), 1)
    return out.rename("wc4").updateMask(out.neq(0))


def state_geom(name):
    return states.filter(ee.Filter.eq("GAUL1_NAME", name)).geometry()


STATES_GJ = PHASE04.parent / "analysis" / "data" / "_state_boundaries.geojson"


def states_mask(shape, bounds=None):
    """Boolean mask of the seven states on a raster with `shape`.

    Row 0 is north, matching the `origin="upper"` array convention used for the
    stitched class tiles. The tiles cover the full bounding rectangle, which
    includes parts of Niger, Benin, Cameroon and Chad; every map figure and every
    hotspot statistic has to exclude those pixels or it describes the neighbours.
    """
    from PIL import Image as _Image, ImageDraw

    bounds = bounds or BBOX
    x0, y0, x1, y1 = bounds
    h, w = shape
    canvas = _Image.new("1", (w, h), 0)
    draw = ImageDraw.Draw(canvas)

    def rings(geom):
        if geom is None:
            return
        kind = geom.get("type")
        if kind == "Polygon":
            yield geom["coordinates"][0]
        elif kind == "MultiPolygon":
            for poly in geom["coordinates"]:
                yield poly[0]
        elif kind == "GeometryCollection":
            for sub in geom.get("geometries", []):
                yield from rings(sub)

    for feature in json.loads(STATES_GJ.read_text(encoding="utf-8"))["features"]:
        for ring in rings(feature.get("geometry")):
            pts = [((x - x0) / (x1 - x0) * (w - 1),
                    (y1 - y) / (y1 - y0) * (h - 1)) for x, y in ring]
            if len(pts) >= 3:
                draw.polygon(pts, fill=1)
    return np.array(canvas, dtype=bool)


# ---------------------------------------------------------------- io
def save_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, default=str), encoding="utf-8")


def load_json(path, default=None):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def canon(d):
    return json.dumps(d, sort_keys=True, default=str)


# ---------------------------------------------------------------- stats
def mean(xs):
    return float(np.mean(xs))


def pearson(x, y):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    if len(x) < 3:
        return float("nan")
    return float(np.corrcoef(x, y)[0, 1])


def rankdata(a):
    """Average ranks, so Spearman needs no scipy."""
    a = np.asarray(a, float)
    order = np.argsort(a)
    ranks = np.empty(len(a), float)
    ranks[order] = np.arange(1, len(a) + 1)
    # average ties
    vals, inv, counts = np.unique(a, return_inverse=True, return_counts=True)
    for i, c in enumerate(counts):
        if c > 1:
            ranks[inv == i] = ranks[inv == i].mean()
    return ranks


def spearman(x, y):
    return pearson(rankdata(x), rankdata(y))


def fisher_ci(r, n, z=1.959964):
    """Fisher-z confidence interval for a Pearson correlation."""
    if not np.isfinite(r) or n < 4 or abs(r) >= 1:
        return (float("nan"), float("nan"))
    zr = math.atanh(r)
    se = 1.0 / math.sqrt(n - 3)
    return (math.tanh(zr - z * se), math.tanh(zr + z * se))


def bootstrap_ci(x, y, stat=pearson, n_boot=5000, seed=7, alpha=0.05):
    """Percentile bootstrap over paired observations."""
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    if n < 4:
        return (float("nan"), float("nan"))
    vals = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        r = stat(x[idx], y[idx])
        if np.isfinite(r):
            vals.append(r)
    if not vals:
        return (float("nan"), float("nan"))
    return (float(np.quantile(vals, alpha / 2)),
            float(np.quantile(vals, 1 - alpha / 2)))


def wilson_ci(k, n, z=1.959964):
    """Wilson score interval for a binomial proportion."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))
