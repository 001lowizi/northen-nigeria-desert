"""Debug probe 4: bisect the query-05 payload (one getInfo per variant)."""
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


def _b(f, i, j):
    ring = ee.List(ee.List(f.geometry().bounds().coordinates()).get(0))
    return ee.List(ring.get(i)).get(j)


def make_lambda(include_lonlat):
    def fn(f):
        d = {
            "eco_name": f.get("ECO_NAME"),
            "eco_id": f.get("ECO_ID"),
            "biome_name": f.get("BIOME_NAME"),
            "overlap_km2": f.intersection(region, 1).geometry().area().divide(1e6).round(),
            "min_lat": _b(f, 0, 1),
            "max_lat": _b(f, 2, 1),
        }
        if include_lonlat:
            d["min_lon"] = _b(f, 0, 0)
            d["max_lon"] = _b(f, 2, 0)
        return ee.Feature(f.intersection(region, 1)).set(d)
    return fn


def run(label, obj):
    try:
        v = obj.getInfo()
        print(f"  ok   : {label} -> {v}")
        return v
    except Exception as exc:  # noqa: BLE001
        print(f"  FAIL : {label} -> {str(exc)[:180]}")
        return None


print("Variant tests (separate getInfo each):")
run("A lambda (no lon) + size", eco.map(make_lambda(False)).size())
run("B lambda (with lon) + size", eco.map(make_lambda(True)).size())

col_a = eco.map(make_lambda(True))
run("C B + filter + size", col_a.filter(ee.Filter.gt("overlap_km2", 1)).size())
run("D B + toList(size)", ee.List(col_a.toList(col_a.size())))
run("E B + filter + toList + size",
    ee.Dictionary({
        "list": ee.List(col_a.filter(ee.Filter.gt("overlap_km2", 1)).toList(
            col_a.filter(ee.Filter.gt("overlap_km2", 1)).size())),
        "n": col_a.filter(ee.Filter.gt("overlap_km2", 1)).size(),
    }))
