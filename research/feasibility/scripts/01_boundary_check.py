"""
Feasibility query 01 - Administrative boundary verification.

Purpose
-------
Identify an authoritative, openly accessible admin-boundary source inside
Earth Engine and verify that the seven candidate states exist with the
expected names before any of them is used in later queries.

Source assessed: FAO Global Administrative Unit Layers (GAUL) 2025, level 1.
GAUL is produced by FAO/UN and is publicly distributed; it is a commonly
accepted authoritative source for sub-national boundaries in peer-reviewed
work where the national mapping agency product is not redistributable.
(GAUL 2015 was found to be deprecated in the GEE catalogue and superseded by
FAO/GAUL/2025/level1, so the current version is used here.)

Earth Engine operations
-----------------------
- ee.FeatureCollection("FAO/GAUL/2025/level1")  : metadata/geometry only
- filter() on ADM0_NAME == "Nigeria"            : metadata only
- getInfo() x 1 (single consolidated call)      : returns names + areas

Rules honoured: no raster pixels read, no exports, one getInfo() call.
"""

import json
from pathlib import Path

import ee

HERE = Path(__file__).resolve().parent

PROJECT = "dazzling-sector-517617-i1"
STATE_NAMES = ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]

ee.Initialize(project=PROJECT)

gaul = ee.FeatureCollection("FAO/GAUL/2025/level1")
nigeria = gaul.filter(ee.Filter.eq("ISO3_CODE", "NGA"))

# Candidate states (exact GAUL1_NAME match) + a few neighbours used only to
# test whether the filter is behaving (they are NOT part of the study area).
probe_names = STATE_NAMES + ["Kano", "Kaduna", "Gombe", "Bauchi", "Adamawa"]
probe = nigeria.filter(ee.Filter.inList("GAUL1_NAME", probe_names))

# One consolidated metadata call: names, codes, geodesic area, bounding box.
# bounds() coordinates are read server-side so the whole payload fits in a
# single getInfo() call. The ring is cast to ee.List because .coordinates()
# returns an untyped Object.
def _bbox(f):
    ring = ee.List(ee.List(f.geometry().bounds().coordinates()).get(0))
    min_pt = ee.List(ring.get(0))
    max_pt = ee.List(ring.get(2))
    return {
        "adm1_name": f.get("GAUL1_NAME"),
        "adm1_code": f.get("GAUL1_CODE"),
        "area_km2": f.geometry().area().divide(1e6).round(),
        "min_lon": min_pt.get(0),
        "min_lat": min_pt.get(1),
        "max_lon": max_pt.get(0),
        "max_lat": max_pt.get(1),
    }


feats = probe.toList(probe.size())
records = feats.map(
    lambda f: ee.Dictionary(_bbox(ee.Feature(f)))
)

payload = ee.Dictionary(
    {
        "source": "FAO/GAUL/2025/level1",
        "nigeria_adm1_total": nigeria.size(),
        "probe_features": records,
    }
).getInfo()

found = [r["adm1_name"] for r in payload["probe_features"]]
missing = [s for s in STATE_NAMES if s not in found]

print("=" * 70)
print("BOUNDARY SOURCE CHECK - FAO GAUL 2025 level 1 (GEE: FAO/GAUL/2025/level1)")
print("=" * 70)
print(f"Nigeria ADM1 features in GAUL : {payload['nigeria_adm1_total']}")
print(f"Requested states found        : {len(STATE_NAMES) - len(missing)}/{len(STATE_NAMES)}")
print(f"Missing                       : {missing or 'none'}")
print()
print(f"{'state':12s} {'code':>6s} {'area_km2':>10s}  bbox (minlon,minlat,maxlon,maxlat)")
for r in sorted(payload["probe_features"], key=lambda x: x["adm1_name"]):
    if r["adm1_name"] in STATE_NAMES:
        bbox = (
            f"({r['min_lon']:.3f}, {r['min_lat']:.3f}, "
            f"{r['max_lon']:.3f}, {r['max_lat']:.3f})"
        )
        print(f"{r['adm1_name']:12s} {r['adm1_code']:>6} {r['area_km2']:>10,}  {bbox}")

study = [r for r in payload["probe_features"] if r["adm1_name"] in STATE_NAMES]
total_area = sum(r["area_km2"] for r in study)
print(f"\nCombined area of 7 states     : {total_area:,} km2")

lons = [r["min_lon"] for r in study] + [r["max_lon"] for r in study]
lats = [r["min_lat"] for r in study] + [r["max_lat"] for r in study]
print(f"Study bbox (approx)           : "
      f"[{min(lons):.3f}, {min(lats):.3f}, {max(lons):.3f}, {max(lats):.3f}]")

# Persist the verified boundary spec for reuse by later scripts (text only).
out = {
    "source": payload["source"],
    "states": sorted(STATE_NAMES),
    "total_area_km2": total_area,
    "bbox": [round(min(lons), 4), round(min(lats), 4),
             round(max(lons), 4), round(max(lats), 4)],
    "features": sorted(
        [r for r in payload["probe_features"] if r["adm1_name"] in STATE_NAMES],
        key=lambda x: x["adm1_name"],
    ),
}
with open(HERE / "_study_area_spec.json", "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=2)
print("\nSaved verified boundary spec -> research/feasibility/scripts/_study_area_spec.json")
