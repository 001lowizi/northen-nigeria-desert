"""
Feasibility query 04 - Corrected probes for supporting datasets.

Why: query 03 assumed JRC Global Surface Water, WorldCover and GHSL epochs
were exposed as collection/image properties. They are not:
  - JRC/GSW1_4/GlobalSurfaceWater is a single composite IMAGE (not a
    collection), so temporal extent comes from the documentation, not assets.
  - ESA/WorldCover/v200 is a single-image ImageCollection (no 'year'
    property on the image).
  - GHSL epoch years are not exposed via an aggregate_array('year').

This script issues ONE consolidated getInfo() with the corrected probes:
band names, property names, and any date properties actually present.
Metadata only - no pixel values are read.
"""

import json
from pathlib import Path

import ee

HERE = Path(__file__).resolve().parent

ee.Initialize(project="dazzling-sector-517617-i1")

gsw = ee.Image("JRC/GSW1_4/GlobalSurfaceWater")
wc = ee.ImageCollection("ESA/WorldCover/v200").first()
ghsl_first = ee.Image(
    ee.ImageCollection("JRC/GHSL/P2023A/GHS_BUILT_S").sort(
        "system:time_start"
    ).first()
)

payload = ee.Dictionary({
    "gsw": {
        "type": "single Image composite",
        "band_names": gsw.bandNames(),
        "property_names": gsw.propertyNames(),
    },
    "worldcover_v200": {
        "band_names": wc.bandNames(),
        "property_names": wc.propertyNames(),
        "classification_schema": wc.get("classification_schema"),
    },
    "ghsl_built_first": {
        "band_names": ghsl_first.bandNames(),
        "property_names": ghsl_first.propertyNames(),
        "time_start": ee.Date(ghsl_first.get("system:time_start")).format(
            "yyyy-MM-dd"
        ),
    },
}).getInfo()

print(json.dumps(payload, indent=2))
with open(HERE / "_ancillary_probe_corrected.json", "w", encoding="utf-8") as fh:
    json.dump(payload, fh, indent=2)
print("Saved -> research/feasibility/scripts/_ancillary_probe_corrected.json")
