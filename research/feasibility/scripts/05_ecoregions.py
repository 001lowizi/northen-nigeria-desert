"""
Feasibility query 05 - Ecological zones intersecting the 7-state study area.

Purpose
-------
Identify, from an authoritative open dataset (RESOLVE/WWF Ecoregions 2017,
Dinerstein et al. 2017, CC-BY-4.0), which terrestrial ecoregions actually
occur inside the seven candidate states, and how much of each state's area
they cover. This establishes whether the study area is genuinely Sahelian,
Sudanian, or a mixture - the central question for the study-boundary
recommendation.

Earth Engine operations (vector only - no raster pixels touched)
----------------------------------------------------------------
- ee.FeatureCollection("RESOLVE/ECOREGIONS/2017").filterBounds(region)
- intersection with the dissolved 7-state geometry (geometry ops only)
- geometry().area() per intersecting ecoregion (geodesic, metadata level)
- geometry().bounds() to report the latitude band of each zone
- getInfo() x 1 (single consolidated payload)

Rules honoured: no downloads, no exports, no pixel reads, no raster
reductions, single getInfo() call.
"""

import json
from pathlib import Path

import ee

HERE = Path(__file__).resolve().parent

PROJECT = "dazzling-sector-517617-i1"
STATE_NAMES = ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]

ee.Initialize(project=PROJECT)

states = (
    ee.FeatureCollection("FAO/GAUL/2025/level1")
    .filter(ee.Filter.eq("ISO3_CODE", "NGA"))
    .filter(ee.Filter.inList("GAUL1_NAME", STATE_NAMES))
)
region = states.geometry()

eco = ee.FeatureCollection("RESOLVE/ECOREGIONS/2017").filterBounds(region)


def _bounds_minlat(f):
    ring = ee.List(ee.List(f.geometry().bounds().coordinates()).get(0))
    return ee.List(ring.get(0)).get(1)


def _bounds_maxlat(f):
    ring = ee.List(ee.List(f.geometry().bounds().coordinates()).get(0))
    return ee.List(ring.get(2)).get(1)


def _bounds_minlon(f):
    ring = ee.List(ee.List(f.geometry().bounds().coordinates()).get(0))
    return ee.List(ring.get(0)).get(0)


def _bounds_maxlon(f):
    ring = ee.List(ee.List(f.geometry().bounds().coordinates()).get(0))
    return ee.List(ring.get(2)).get(0)


# Intersect each ecoregion with the study region, then measure the overlap.
# The intersection geometry is computed once and reused for area AND bounds
# (an earlier version took bounds of the whole ecoregion, which reports the
# zone's continental extent rather than its extent inside the study area).
def _bounds(geom):
    ring = ee.List(ee.List(geom.bounds().coordinates()).get(0))
    min_pt = ee.List(ring.get(0))
    max_pt = ee.List(ring.get(2))
    return {
        "min_lat": min_pt.get(1),
        "max_lat": max_pt.get(1),
        "min_lon": min_pt.get(0),
        "max_lon": max_pt.get(0),
    }


def _intersect(f):
    geom = f.geometry().intersection(region, 1)
    props = {
        "eco_name": f.get("ECO_NAME"),
        "eco_id": f.get("ECO_ID"),
        "biome_name": f.get("BIOME_NAME"),
        "overlap_km2": geom.area().divide(1e6).round(),
    }
    props.update(_bounds(geom))
    return ee.Feature(geom).set(props)


inter = eco.map(_intersect)

# (zero-area intersections are dropped client-side after getInfo - see NOTE)

# State bounding latitudes are already available from query 01
# (_study_area_spec.json), so no second mapped collection is needed here:
# combining two mapped collections in one getInfo() triggered an Earth Engine
# "Feature.intersection: Parameter 'right' ... may not be null" error even
# though each collection evaluates correctly on its own (documented in
# gee_query_log.md). Reading them from the saved artefact avoids that call.

# NOTE: an earlier version applied .filter(ee.Filter.gt("overlap_km2", 1)) on
# the mapped collection. Earth Engine reproducibly failed that combination
# with "Feature.intersection: Parameter 'right' ... may not be null" (the same
# map evaluates correctly with .size() and .toList() but not through a
# property filter). The zero-area drop is therefore applied client-side below.

payload = ee.Dictionary(
    {
        "ecoregions_intersecting": ee.List(inter.toList(inter.size())),
        "n_ecoregions": inter.size(),
    }
).getInfo()

rows = payload["ecoregions_intersecting"]
rows = [ft["properties"] for ft in rows] if rows and isinstance(rows[0], dict) and "properties" in rows[0] else rows
rows = [r for r in rows if (r.get("overlap_km2") or 0) > 1]   # client-side zero-area drop
payload["ecoregions_intersecting"] = rows
payload["n_ecoregions"] = len(rows)

# State bounding latitudes come from query 01's saved artefact (no EE call).
with open(HERE / "_study_area_spec.json", encoding="utf-8") as fh:
    spec = json.load(fh)
payload["state_latitudes"] = spec["features"]

print("=" * 96)
print("ECOREGIONS INSIDE THE 7-STATE STUDY AREA (RESOLVE 2017 x FAO GAUL 2025)")
print("=" * 96)
print(f"{'ecoregion':44s} {'biome':30s} {'overlap_km2':>11s}  lat band")
print("-" * 96)
total = 0
for r in sorted(rows, key=lambda x: -x["overlap_km2"]):
    total += r["overlap_km2"]
    print(f"{r['eco_name'][:44]:44s} {str(r['biome_name'])[:30]:30s} "
          f"{r['overlap_km2']:>11,}  {r['min_lat']:.2f}-{r['max_lat']:.2f}N")
print("-" * 96)
print(f"{'TOTAL':44s} {'':30s} {total:>11,}")

print("\nState latitudinal ranges (GAUL 2025 bounding boxes, from query 01):")
for r in sorted(payload["state_latitudes"], key=lambda x: -x["max_lat"]):
    print(f"  {r['adm1_name']:10s} {r['min_lat']:.3f} - {r['max_lat']:.3f} N "
          f"({r['area_km2']:,} km2)")

with open(HERE / "_ecoregions_in_study_area.json", "w", encoding="utf-8") as fh:
    json.dump(payload, fh, indent=2, default=str)
print("\nSaved -> research/feasibility/scripts/_ecoregions_in_study_area.json")
