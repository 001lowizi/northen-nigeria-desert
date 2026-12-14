"""Debug probe for query 05: check filterBounds + a single intersection (1 getInfo)."""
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
first = ee.Feature(eco.first())

payload = ee.Dictionary({
    "n_eco": eco.size(),
    "first_name": first.get("ECO_NAME"),
    "first_geom_type": first.geometry().type(),
    "n_state_geom": states.size(),
}).getInfo()

print("ecoregions intersecting bbox:", payload["n_eco"])
print("ecoregions intersecting bbox:", payload["n_eco"])
print("first:", payload["first_name"], payload["first_geom_type"])

# single intersection test
test = first.geometry().intersection(region, 1)
print("intersection type:", test.type().getInfo())
