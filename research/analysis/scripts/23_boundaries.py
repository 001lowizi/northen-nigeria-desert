"""
Phase 03 - query 23: state boundaries, fetched ONCE for local cartography.

Thumbnails from Earth Engine carry no administrative outlines, and re-querying
GAUL for every figure would be wasteful. So the seven state outlines are
fetched once, simplified to ~500 m and stored as GeoJSON next to the data. The
figure script then overlays true boundaries with matplotlib.

No Phase 01/02 metadata is re-derived here - same collection, same state list,
same ISO3 filter as everywhere else.
"""

import json
from pathlib import Path

import ee

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
OUT = DATA / "_state_boundaries.geojson"

PROJECT = "dazzling-sector-517617-i1"
STATE_NAMES = ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]
BBOX = [3.4711, 10.0222, 14.6781, 13.9010]

ee.Initialize(project=PROJECT)

states = (
    ee.FeatureCollection("FAO/GAUL/2025/level1")
    .filter(ee.Filter.eq("ISO3_CODE", "NGA"))
    .filter(ee.Filter.inList("GAUL1_NAME", STATE_NAMES))
)

# Simplify in EE so the client payload stays small (~sub-MB) while the outline
# is still visually exact at 1400 px over 11 degrees of longitude.
simplified = states.map(
    lambda f: ee.Feature(f.geometry().simplify(500), {"GAUL1_NAME": f.get("GAUL1_NAME"),
                                                      "adm1_code": f.get("ADM1_CODE")})
)

payload = simplified.getInfo()

gj = {
    "type": "FeatureCollection",
    "source": "FAO/GAUL/2025/level1",
    "simplify_m": 500,
    "bbox": BBOX,
    "features": [
        {
            "type": "Feature",
            "properties": {
                "name": f["properties"].get("GAUL1_NAME"),
                "adm1_code": f["properties"].get("adm1_code"),
            },
            "geometry": f["geometry"],
        }
        for f in payload["features"]
    ],
}

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(gj, fh)

print(f"wrote {OUT}  ({OUT.stat().st_size / 1024:.0f} KB, {len(gj['features'])} states)")
for f in gj["features"]:
    print(f"  {f['properties']['name']:10s} {f['geometry']['type']}")
