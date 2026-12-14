"""Debug probe 3: run the exact query-05 mapped lambda (1 getInfo)."""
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


def _bounds_minlat(f):
    ring = ee.List(ee.List(f.geometry().bounds().coordinates()).get(0))
    return ee.List(ring.get(0)).get(1)


def _bounds_maxlat(f):
    ring = ee.List(ee.List(f.geometry().bounds().coordinates()).get(0))
    return ee.List(ring.get(2)).get(1)


inter = eco.map(
    lambda f: ee.Feature(f.intersection(region, 1)).set(
        {
            "eco_name": f.get("ECO_NAME"),
            "eco_id": f.get("ECO_ID"),
            "biome_name": f.get("BIOME_NAME"),
            "overlap_km2": f.intersection(region, 1).geometry().area().divide(1e6).round(),
            "min_lat": _bounds_minlat(f),
            "max_lat": _bounds_maxlat(f),
        }
    )
)

try:
    n = inter.size().getInfo()
    print("  ok: exact lambda ->", n)
except Exception as exc:  # noqa: BLE001
    print("  FAIL exact lambda ->", str(exc)[:300])

# Now add the state_rows map (uses ee.Feature(None, props))
state_rows = states.map(
    lambda f: ee.Feature(
        None,
        {
            "state": f.get("GAUL1_NAME"),
            "area_km2": f.geometry().area().divide(1e6).round(),
            "min_lat": _bounds_minlat(f),
            "max_lat": _bounds_maxlat(f),
        },
    )
)
try:
    n2 = state_rows.size().getInfo()
    print("  ok: state_rows ->", n2)
except Exception as exc:  # noqa: BLE001
    print("  FAIL state_rows ->", str(exc)[:300])

# Full combined payload, exactly as in script 05
inter_f = inter.filter(ee.Filter.gt("overlap_km2", 1))
try:
    payload = ee.Dictionary({
        "ecoregions_intersecting": ee.List(inter_f.toList(inter_f.size())),
        "n_ecoregions": inter_f.size(),
        "state_latitudes": ee.List(state_rows.toList(state_rows.size())),
    }).getInfo()
    print("  ok: combined payload ->", payload["n_ecoregions"], "ecoregions,",
          len(payload["state_latitudes"]), "states")
except Exception as exc:  # noqa: BLE001
    print("  FAIL combined payload ->", str(exc)[:400])
