
import ee

PROJECT = "dazzling-sector-517617-i1"

ee.Initialize(project=PROJECT)

# Temporary test location near Kano, northern Nigeria
study_point = ee.Geometry.Point([8.5, 12.0])

# Search Sentinel-2 imagery for January 2025
collection = (
    ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
    .filterBounds(study_point.buffer(10000))
    .filterDate("2025-01-01", "2025-02-01")
    .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 40))
)

count = collection.size().getInfo()

print("=" * 45)
print("SENTINEL-2 DATA ACCESS TEST")
print("=" * 45)
print(f"Project: {PROJECT}")
print(f"Period: January 2025")
print(f"Available images: {count}")

if count > 0:
    first = ee.Image(collection.sort("system:time_start").first())

    properties = first.toDictionary([
        "PRODUCT_ID",
        "SPACECRAFT_NAME",
        "CLOUDY_PIXEL_PERCENTAGE",
        "system:time_start"
    ]).getInfo()

    print("\nFirst available image:")
    print(properties)
    print("\nSentinel-2 access successful!")
else:
    print("No matching images found. Check the query.")
