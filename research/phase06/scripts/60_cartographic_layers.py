"""
Phase 06 - query 60: cartographic base layers for the main LULC figure.

Two tiny Earth Engine operations, both for cartography only (no analysis, no
new variables):

  1. Nigeria national outline from FAO/GAUL/2025/level0, simplified to 2 km,
     for the study-area location inset. Same GAUL release as the seven-state
     boundaries already stored in research/analysis/data/_state_boundaries.geojson,
     so the states nest exactly inside the country outline.
  2. SRTM elevation (USGS/SRTMGL1_003) over the study bounding box: min/max
     statistics and one 2400-px grayscale render. Used locally for a restrained
     hillshade overlay on the LULC panels and a small perspective terrain inset.
  3. HydroRIVERS channels (WWF/HydroSHEDS/v1/FreeFlowingRivers), painted as a
     transparent line overlay (major >= 100 m3/s, minor < 100 m3/s) for the same
     map. Channels are drainage features, not a LULC class.

Everything is cached in research/phase06/data/ and skipped on re-run.
"""

import json
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

from p06_common import BBOX, DATA, load_json, save_json

import ee  # noqa: E402  (p06_common imports p04_common which initialises lazily)

PROJECT = "dazzling-sector-517617-i1"
ee.Initialize(project=PROJECT)
ee.data.setDeadline(900000)
ee.data.setMaxRetries(2)

META_PATH = DATA / "_cartographic_layers.json"
META = load_json(META_PATH, default=None) or {"query": "60_cartographic_layers", "layers": {}}
GEOM = ee.Geometry.Rectangle(BBOX, None, False)


def save():
    save_json(META_PATH, META)


def fetch_png(url, path, timeout=900):
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        path.write_bytes(resp.read())
    return path


def nigeria_outline():
    key = "nigeria_outline"
    path = DATA / "_nigeria_boundary.geojson"
    if META["layers"].get(key, {}).get("ok") and path.exists():
        print("nigeria outline: cached", flush=True)
        return
    # GAUL 2025 has no level0 asset in Earth Engine, so the national outline is
    # the union of all 37 GAUL 2025 level-1 states (same release as the seven
    # study-state boundaries). Union first, then simplify once, so no seams
    # between neighbouring simplified states remain.
    from shapely.geometry import shape, mapping
    from shapely.ops import unary_union

    fc = (ee.FeatureCollection("FAO/GAUL/2025/level1")
          .filter(ee.Filter.eq("ISO3_CODE", "NGA")))
    payload = fc.map(
        lambda f: ee.Feature(f.geometry().simplify(2500), {})).getInfo()
    geoms = [shape(f["geometry"]) for f in payload["features"] if f.get("geometry")]
    ok = [g.buffer(0) if not g.is_valid else g for g in geoms]
    # close sub-kilometre slivers along simplified state borders, then resimplify
    merged = unary_union(ok).buffer(0.04).buffer(-0.04)
    # shapely tolerance is in degrees: 0.0225 deg is about 2.5 km
    dissolved = merged.simplify(0.0225, preserve_topology=True)
    gj = {
        "type": "FeatureCollection",
        "source": "FAO/GAUL/2025/level1 (union of 37 states)",
        "simplify_m": 2500,
        "features": [{"type": "Feature", "properties": {"name": "Nigeria"},
                      "geometry": mapping(dissolved)}],
    }
    path.write_text(json.dumps(gj), encoding="utf-8")
    META["layers"][key] = {"ok": True, "path": str(path.relative_to(DATA.parent.parent.parent)),
                           "source": "FAO/GAUL/2025/level1 union of 37 states",
                           "simplify_m": 2500, "n_states": len(ok),
                           "bytes": path.stat().st_size}
    save()
    print(f"nigeria outline: {path.stat().st_size // 1024} KB", flush=True)


def srtm_dem():
    key = "srtm_dem"
    png = DATA / "_dem_srtm.png"
    if META["layers"].get(key, {}).get("ok") and png.exists():
        print("srtm dem: cached", flush=True)
        return
    dem = ee.Image("USGS/SRTMGL1_003").select("elevation")
    stats = dem.reduceRegion(ee.Reducer.minMax(), GEOM, 1000, bestEffort=True).getInfo()
    lo, hi = float(stats["elevation_min"]), float(stats["elevation_max"])
    # small margin so the extremes are not clipped
    lo = np.floor(lo / 50.0) * 50.0
    hi = np.ceil(hi / 50.0) * 50.0
    w = 2400
    h = int(round(w * (BBOX[3] - BBOX[1]) / (BBOX[2] - BBOX[0])))
    url = dem.visualize(min=lo, max=hi, palette=["000000", "ffffff"]).getThumbURL(
        {"region": GEOM, "dimensions": f"{w}x{h}", "crs": "EPSG:4326", "format": "png"})
    fetch_png(url, png)
    im = Image.open(png)
    META["layers"][key] = {
        "ok": True, "path": str(png.relative_to(DATA.parent.parent.parent)),
        "source": "USGS/SRTMGL1_003", "min_m": lo, "max_m": hi,
        "size": list(im.size), "bytes": png.stat().st_size,
    }
    save()
    print(f"srtm dem: min {lo} max {hi} {im.size}", flush=True)


def channels():
    key = "channels"
    png = DATA / "_channels.png"
    if META["layers"].get(key, {}).get("ok") and png.exists():
        print("channels: cached", flush=True)
        return
    rv = (ee.FeatureCollection("WWF/HydroSHEDS/v1/FreeFlowingRivers")
          .filterBounds(GEOM))
    major = rv.filter(ee.Filter.gte("DIS_AV_CMS", 100))
    minor = rv.filter(ee.Filter.lt("DIS_AV_CMS", 100))
    inside = (ee.Image(0).byte()
              .paint(ee.FeatureCollection("FAO/GAUL/2025/level1")
                     .filter(ee.Filter.eq("ISO3_CODE", "NGA"))
                     .filter(ee.Filter.inList("GAUL1_NAME", ["Sokoto", "Kebbi", "Zamfara",
                                                             "Katsina", "Jigawa", "Yobe",
                                                             "Borno"])), 1))
    ch = (ee.Image(0).byte()
          .paint(minor, 1, 2)
          .paint(major, 2, 4)
          .updateMask(inside))
    ch = ch.selfMask()
    vis = {"min": 1, "max": 2, "palette": ["#8f9aa1", "#4f6470"]}
    w = 3600
    h = int(round(w * (BBOX[3] - BBOX[1]) / (BBOX[2] - BBOX[0])))
    url = ch.visualize(**vis).getThumbURL(
        {"region": GEOM, "dimensions": f"{w}x{h}", "crs": "EPSG:4326", "format": "png"})
    fetch_png(url, png)
    im = Image.open(png)
    arr = np.asarray(im)
    alpha = arr[..., 3] if arr.ndim == 3 and arr.shape[-1] == 4 else np.full(arr.shape[:2], 255)
    META["layers"][key] = {
        "ok": True, "path": str(png.relative_to(DATA.parent.parent.parent)),
        "source": "WWF/HydroSHEDS/v1/FreeFlowingRivers",
        "major_m3s": 100, "size": list(im.size), "bytes": png.stat().st_size,
        "painted_pixel_share": float((alpha > 0).mean()),
        "note": "channels are mapped hydrography (HydroRIVERS), not observed flow or a LULC class",
    }
    save()
    print(f"channels: {im.size} painted {100 * (alpha > 0).mean():.2f} %", flush=True)


def main():
    for fn in (nigeria_outline, srtm_dem, channels):
        try:
            fn()
        except Exception as exc:  # noqa: BLE001
            print(f"{fn.__name__}: FAILED {type(exc).__name__}: {exc}", flush=True)
            META["layers"][fn.__name__] = {"ok": False, "error": str(exc)}
            save()
    print("done", flush=True)


if __name__ == "__main__":
    main()
