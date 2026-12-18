"""
Phase 05 - query 56: full-area comparison rasters for Dynamic World and
ESA WorldCover, on the same display grid as the Phase 04 RF maps.

The Phase 04 RF display rasters (class_2020.npy, class_2025.npy, 790 x 2280)
cover the Phase 04 bounding box on a 3 x 2 tile layout at 760 px per tile.
This query renders the comparison products on exactly the same layout and
decodes them back to 1-4 class codes, so that pixel-wise agreement maps can be
computed locally:

  DW 2020 = Dynamic World annual mode 2020 collapsed through DW_TO4
  DW 2025 = Dynamic World annual mode 2025 collapsed through DW_TO4
  WC 2020 = ESA WorldCover v100 (2020) collapsed through the Phase 04 crosswalk
  WC 2021 = ESA WorldCover v200 (2021) collapsed through the Phase 04 crosswalk

There is no ESA WorldCover 2025 product in Earth Engine (v100 = 2020,
v200 = 2021); WC 2021 is carried as temporal context only.

Tiles are cached in the temporary directory (not the repository). The decoded
class rasters are compressed into data/_product_rasters.npz (small, derived
from open data).

Output: data/_product_rasters.npz, data/_product_maps.json
"""

import concurrent.futures as cf
import time
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

from p05_common import DATA, TEMP, BBOX, PALETTE4, CLASS4, jsave

import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "phase04" / "scripts"))
from p04_common import ee, DW_TO4, load_json  # noqa: E402

OUT = DATA / "_product_maps.json"
NPZ = DATA / "_product_rasters.npz"
TILES = TEMP / "product_tiles"
TILES.mkdir(parents=True, exist_ok=True)

COLS, ROWS = 3, 2
TILE_W_PX = 760
X0, Y0, X1, Y1 = BBOX
DEG_W = (X1 - X0) / COLS
DEG_H = (Y1 - Y0) / ROWS
VIS = {"min": 1, "max": 4, "palette": [PALETTE4[c] for c in sorted(PALETTE4)]}


def dw4(year):
    col = (ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1")
           .filterDate(f"{year}-01-01", f"{year + 1}-01-01")
           .filterBounds(ee.Geometry.Rectangle(BBOX, None, False))
           .select("label"))
    mode = col.mode()
    out = ee.Image(0).byte()
    for code, c4 in DW_TO4.items():
        if c4 is None:
            continue
        out = out.where(mode.eq(code), c4)
    return out.selfMask().rename("cls")


def wc4(version):
    wc = ee.ImageCollection(f"ESA/WorldCover/{version}").first().select("Map")
    out = ee.Image(0).byte()
    out = out.where(wc.eq(50), 3).where(wc.eq(80), 4)
    for code in (10, 20, 30, 40, 90, 95, 100):
        out = out.where(wc.eq(code), 2)
    out = out.where(wc.eq(60), 1)
    return out.selfMask().rename("cls")


def fetch(url, path, timeout=240):
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        path.write_bytes(resp.read())


def render_one(name, img, c, r):
    x0 = X0 + c * DEG_W
    x1 = X0 + (c + 1) * DEG_W
    y1 = Y1 - r * DEG_H
    y0 = Y1 - (r + 1) * DEG_H
    geom = ee.Geometry.Rectangle([x0, y0, x1, y1], None, False)
    path = TILES / f"{name}_r{r}c{c}.png"
    if path.exists() and path.stat().st_size > 500:
        return name, c, r, "cached", path.stat().st_size
    t0 = time.time()
    for w in (TILE_W_PX, int(TILE_W_PX * 0.7)):
        h = int(round(w * DEG_H / DEG_W))
        for attempt in range(3):
            try:
                url = img.visualize(**VIS).getThumbURL({
                    "region": geom, "dimensions": f"{w}x{h}",
                    "crs": "EPSG:4326", "format": "png"})
                fetch(url, path)
                if path.stat().st_size > 500:
                    return name, c, r, f"ok@{w}px", round(time.time() - t0, 1)
            except Exception as exc:  # noqa: BLE001
                print(f"   {name} r{r}c{c} attempt {attempt + 1}: "
                      f"{type(exc).__name__} {str(exc)[:80]}", flush=True)
                time.sleep(2 + attempt * 3)
    return name, c, r, "FAILED", None


def decode(name):
    arrs = {}
    for r in range(ROWS):
        for c in range(COLS):
            p = TILES / f"{name}_r{r}c{c}.png"
            if not p.exists():
                return None, {"error": "missing tile", "tile": f"r{r}c{c}"}
            arrs[(c, r)] = np.asarray(Image.open(p).convert("RGB"))
    shapes = [a.shape for a in arrs.values()]
    tile_h, tile_w = max(shapes, key=shapes.count)[:2]
    rgb = np.zeros((ROWS * tile_h, COLS * tile_w, 3), dtype=np.int16)
    for (c, r), a in arrs.items():
        if a.shape[:2] != (tile_h, tile_w):
            a = np.asarray(Image.fromarray(a).resize((tile_w, tile_h), Image.NEAREST))
        rgb[r * tile_h:(r + 1) * tile_h, c * tile_w:(c + 1) * tile_w] = a
    pal = np.array([[int(PALETTE4[c][1:3], 16), int(PALETTE4[c][3:5], 16),
                     int(PALETTE4[c][5:7], 16)] for c in sorted(PALETTE4)])
    flat = rgb.reshape(-1, 3)
    d = ((flat[:, None, :] - pal[None, :, :]) ** 2).sum(axis=2)
    cls = d.argmin(axis=1) + 1
    mind = np.sqrt(d.min(axis=1))
    quality = {
        "tile_hw": [int(tile_h), int(tile_w)],
        "frac_off_palette_gt20": round(float((mind > 20).mean()), 5),
        "frac_off_palette_gt60": round(float((mind > 60).mean()), 5),
        "mean_nearest_distance": round(float(mind.mean()), 2),
        "class_fraction": {str(k): round(float((cls == k).mean()), 4)
                           for k in CLASS4},
    }
    return cls.reshape(rgb.shape[:2]).astype(np.uint8), quality


def main():
    ee.data.setDeadline(900000)
    ee.data.setMaxRetries(2)
    products = {
        "dw2020": lambda: dw4(2020),
        "dw2025": lambda: dw4(2025),
        "wc2020": lambda: wc4("v100"),
        "wc2021": lambda: wc4("v200"),
    }
    results = load_json(OUT, default=None) or {
        "query": "56_product_maps",
        "method": {
            "layout": "same 3x2 tile layout and palette as Phase 04 query 41",
            "DW": "GOOGLE/DYNAMICWORLD/V1 annual mode, label collapsed through DW_TO4",
            "WC": "ESA/WorldCover v100=2020, v200=2021, collapsed (no 2025 product)",
            "note": "display rasters only; all statistics use the probability sample",
        },
        "products": {},
        "tiles": {},
        "_call_log": [],
    }
    tasks = []
    imgs = {}
    for name, mk in products.items():
        if results["products"].get(name, {}).get("done"):
            print(name, "decoded (cached)", flush=True)
            continue
        t0 = time.time()
        imgs[name] = mk()
        print(name, "graph built", round(time.time() - t0, 1), "s", flush=True)
        for r in range(ROWS):
            for c in range(COLS):
                tasks.append((name, c, r))
    if tasks:
        t0 = time.time()
        done = 0
        with cf.ThreadPoolExecutor(max_workers=3) as ex:
            futs = [ex.submit(render_one, name, imgs[name], c, r)
                    for name, c, r in tasks]
            for fut in cf.as_completed(futs):
                name, c, r, status, extra = fut.result()
                done += 1
                results["tiles"].setdefault(name, {})[f"r{r}c{c}"] = status
                print(f"   {done}/{len(tasks)} {name} r{r}c{c} {status} "
                      f"{extra if extra is not None else ''} "
                      f"({time.time() - t0:.0f}s)", flush=True)
                jsave(OUT, results)
    # decode
    rasters = {}
    for name in products:
        if results["products"].get(name, {}).get("done"):
            continue
        cls, quality = decode(name)
        if cls is None:
            print(name, "DECODE FAILED", quality, flush=True)
            results["products"][name] = {"done": False, **quality}
            continue
        rasters[name] = cls
        results["products"][name] = {"done": True, **quality}
        results["_call_log"].append({"op": f"render+decode {name}",
                                     "seconds": round(time.time() - t0, 1)})
        jsave(OUT, results)
        print(name, "decoded", cls.shape, quality, flush=True)
    if rasters:
        existing = {}
        if NPZ.exists():
            z = np.load(NPZ)
            existing = {k: z[k] for k in z.files}
        existing.update(rasters)
        np.savez_compressed(NPZ, **existing)
        print("wrote", NPZ, list(existing.keys()), flush=True)
    # verify against RF rasters shapes
    z = np.load(NPZ)
    for k in z.files:
        print(k, z[k].shape, np.bincount(z[k].ravel(), minlength=5)[1:].tolist())


if __name__ == "__main__":
    main()
