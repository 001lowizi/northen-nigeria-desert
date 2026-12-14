"""Diagnostic: GAUL 2025 schema + Nigeria ADM1 names (1 getInfo, metadata only)."""
import ee

ee.Initialize(project="dazzling-sector-517617-i1")

gaul = ee.FeatureCollection("FAO/GAUL/2025/level1")
first = ee.Feature(gaul.first())

payload = ee.Dictionary({
    "total": gaul.size(),
    "property_names": first.propertyNames(),
    "sample": first.toDictionary(),
    "adm0_values_sample": gaul.filter(
        ee.Filter.stringContains("ADM0_NAME", "Nig")
    ).aggregate_array("ADM0_NAME").distinct(),
}).getInfo()

print("GAUL 2025 total features:", payload["total"])
print("Property names:", payload["property_names"])
print("Sample feature:", payload["sample"])
print("ADM0 values containing 'Nig':", payload["adm0_values_sample"])
