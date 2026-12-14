
import ee

PROJECT = "dazzling-sector-517617-i1"

ee.Initialize(project=PROJECT)

print("Earth Engine connection successful!")

image = ee.Image("NASA/NASADEM_HGT/001")

print("Dataset:", image.get("system:id").getInfo())
print("Elevation dataset accessible!")
