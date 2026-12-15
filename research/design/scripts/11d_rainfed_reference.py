"""
Phase 02 - query 11d: rainfed reference box for the seasonal-NDVI diagnostic.

Why this exists: the pilot box (Hadejia floodplain) is hydrologically anomalous,
and its area-wide dry-vs-wet NDVI contrast is unstable in sign (dry > wet in
2020, wet > dry in 2025). That makes it useless as a test of whether the
seasonal design captures phenology at all.

This query measures the same four windows over a small RAINFED box in the core
Sahel stratum (no floodplain, no irrigation scheme), restricted to rainfed
WorldCover classes (tree, shrub, grass, crop, bare - water and wetland masked
out). If the seasonal signal is real and the design captures it, wet NDVI must
exceed dry NDVI here.

Cost control: one box (~20 x 20 km, ~400 km2), four medians, ONE getInfo.
"""

import json
from pathlib import Path

import ee

HERE = Path(__file__).resolve().parent
OUT = HERE / "_rainfed_reference.json"
PROJECT = "dazzling-sector-517617-i1"

# Northern Yobe, core Sahel (MAP < 500 mm), open rangeland - no river corridor.
RAINFED = [11.80, 13.00, 12.00, 13.20]

WINDOWS = {
    "dry2020": ("2020-11-01", "2021-03-01"),
    "wet2020": ("2020-06-01", "2020-10-01"),
    "dry2025": ("2025-11-01", "2026-03-01"),
    "wet2025": ("2025-06-01", "2025-10-01"),
}

BANDS = ["B2", "B3", "B4", "B8", "B8A", "B11", "B12"]
RAINFED_CLASSES = [10, 20, 30, 40, 60]   # tree, shrub, grass, crop, bare

ee.Initialize(project=PROJECT)

box = ee.Geometry.Rectangle(RAINFED, None, False)
s2 = ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
cs = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")
wc = ee.ImageCollection("ESA/WorldCover/v100").first()

chirps = ee.ImageCollection("UCSB-CHG/CHIRPS/DAILY")


def annual_total(y):
    return chirps.filterDate(f"{y}-01-01", f"{y + 1}-01-01").sum().rename("precipitation")


mapr = ee.ImageCollection(
    [annual_total(y) for y in range(2016, 2026)]
).mean().rename("map_mm")


def add_cs(img):
    idx = img.get("system:index")
    cs_img = cs.filter(ee.Filter.eq("system:index", idx)).first()
    return img.addBands(ee.Image(cs_img).select(["cs_cdf"]))


def mask_cs(img):
    return img.updateMask(img.select("cs_cdf").gte(0.60))


rainfed_mask = ee.Image(0)
for c in RAINFED_CLASSES:
    rainfed_mask = rainfed_mask.Or(wc.eq(c))

payload = {
    "bbox": RAINFED,
    "area_km2": box.area(1000).divide(1e6),
    "map_mm": mapr.reduceRegion(ee.Reducer.mean(), box, 5566, maxPixels=1e8).get("map_mm"),
    "worldcover_hist": wc.reduceRegion(
        ee.Reducer.frequencyHistogram(), box, 30, maxPixels=1e8).get("Map"),
    "windows": {},
}

for w, (start, end) in WINDOWS.items():
    cs_ids = cs.filterDate(start, end).filterBounds(box).aggregate_array("system:index")
    col = (
        s2.filterDate(start, end).filterBounds(box)
        .filter(ee.Filter.inList("system:index", cs_ids))
        .map(add_cs).map(mask_cs)
    )
    ndvi = col.select(BANDS).median().normalizedDifference(["B8", "B4"]).rename("NDVI")
    payload["windows"][w] = {
        "scenes": col.size(),
        "ndvi_all": ndvi.reduceRegion(
            ee.Reducer.mean(), box, 30, maxPixels=1e8).get("NDVI"),
        "ndvi_rainfed": ndvi.updateMask(rainfed_mask).reduceRegion(
            ee.Reducer.mean(), box, 30, maxPixels=1e8).get("NDVI"),
    }

print("query 11d: rainfed reference box", flush=True)
val = ee.Dictionary(payload).getInfo()
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(val, fh, indent=2, default=str)

print(json.dumps(val, indent=2, default=str))
print(f"\nSaved -> {OUT}")
