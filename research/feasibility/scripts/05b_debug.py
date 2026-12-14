"""Debug probe 2: reproduce the mapped intersection from query 05 (1 getInfo)."""
import ee

ee.Initialize(project="dazzling-sector-517617-i1")

STATE_NAMES = ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]
states = (
    ee.FeatureCollection("FAO/GAUL/2025/level1")
    .filter(ee.Filter.eq("ISO3_CODE", "NGA"))
    .filter(ee.Filter.inList("GAUL1_NAME", STATE_NAMES))
)
region = states.geometry()
eco = ee.FeatureCollection("RESOLVE/ECOREGIONS/2017").filterBounds(region)


def _minlat(f):
    ring = ee.List(ee.List(f.geometry().bounds().coordinates()).get(0))
    return ee.List(ring.get(0)).get(1)


# Variant A: intersection computed once, stored on the feature
def variant_a(f):
    geom = f.geometry().intersection(region, 1)
    return ee.Feature(geom).set({
        "eco_name": f.get("ECO_NAME"),
        "overlap_km2": geom.area().divide(1e6).round(),
        "min_lat": _minlat(f),
    })


# Variant B: original style - Feature.intersection inside map
def variant_b(f):
    return ee.Feature(f.intersection(region, 1)).set({"eco_name": f.get("ECO_NAME")})


for name, fn in [("A: geometry.intersection", variant_a),
                 ("B: feature.intersection", variant_b)]:
    try:
        col = eco.map(fn).filter(ee.Filter.gt("overlap_km2", 1)) if name.startswith("A") \
            else eco.map(fn)
        n = col.size().getInfo()
        print(f"  ok   : {name} -> {n} features")
    except Exception as exc:  # noqa: BLE001
        print(f"  FAIL : {name} -> {str(exc)[:200]}")
