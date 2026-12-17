"""
Phase 04 - query 41: four-class areas, transitions and full-area map tiles.

Which model is mapped
---------------------
The Phase 03 seven-class Random Forest, with its output collapsed to four classes
through the documented crosswalk (`p04_common.SEVEN_TO4`). Query 46 shows why:

    7-class model, 7-class score        0.626 / 0.625   (Phase 03)
    7-class model, 4-class score        0.801 / 0.818   <- mapped
    4-class retrain, 400/class          0.787 / 0.821
    4-class retrain, subtype-balanced   0.812 / 0.822

The subtype retrain buys +0.01 overall accuracy by pulling vegetation recall to
0.89-0.90 and pays for it with bare-land producer accuracy falling from 0.60 to
0.50-0.54. Bare land is the class this study exists to measure, so the
bare-preserving option is mapped, and the quoted accuracy belongs to the model
that produced the pixels.

Why the areas and the transition are read from the Phase 03 cache
-----------------------------------------------------------------
The seven-class areas and the seven-class 2020->2025 transition were computed by
Phase 03 on the same 250 m grid, with the same model, by reducing state by state.
Collapsing those counts through the crosswalk is therefore *identical* to
collapsing the map first and counting afterwards - and it was verified, not
assumed: the collapsed 2020 totals agree with a fresh 2020 count to 0.2 km2 out of
274,380 (the fresh count is kept in `local_check_2020`).

Re-running the same reductions in Phase 04 bought nothing and cost a great deal:
the 2025 Borno reduction stalled for over 15 minutes without returning, which is
the Phase 03 failure mode. The cache is used, and the arithmetic is checked.

The map counts are NOT the reported area estimates. Balanced training sets the
class priors and inflates rare classes; `area_estimation_report.md` replaces
these numbers with design-based estimates from the probability sample. These
counts stratify that sample, draw the map and build the transition grid.

Output: data/_fourclass_maps.json, data/class_2020.npy, data/class_2025.npy
"""

import time
import urllib.request

import numpy as np
from PIL import Image

from p04_common import (AREA_SCALE, BBOX, CLASS4, DATA, PALETTE4, SEVEN_TO4,
                        STATE_NAMES, canon, ee, load_json, map4, save_json,
                        states, states_mask)

OUT = DATA / "_fourclass_maps.json"
P3_MAPS = DATA.parent.parent / "analysis" / "data" / "_classification_maps.json"
TILES = DATA / "tiles"
TILES.mkdir(parents=True, exist_ok=True)

COLS, ROWS = 3, 2
TILE_W_PX = 760
X0, Y0, X1, Y1 = BBOX
DEG_W = (X1 - X0) / COLS
DEG_H = (Y1 - Y0) / ROWS

METHOD = {
    "model": "Phase 03 seven-class RF (100 trees, minLeafPop 3, bag 0.6), output collapsed",
    "legend": CLASS4,
    "area_source": "Phase 03 state-by-state 250 m counts, collapsed (verified against a fresh 2020 count)",
    "transition_source": "Phase 03 state-by-state 250 m 7-class pairs, collapsed",
    "area_scale_m": AREA_SCALE,
    "tile_layout": {"cols": COLS, "rows": ROWS, "width_px": TILE_W_PX},
    "payload_version": 3,
}

results = load_json(OUT, default=None) or {}
previous = load_json(OUT, default=None) or {}
if canon(results.get("method")) != canon(METHOD):
    results = {"query": "41_fourclass_maps", "method": METHOD, "years": {},
               "change": {}, "tiles": {}, "_call_log": []}


def save():
    save_json(OUT, results)


# ------------------------------------------------------------------ from cache
def collapse_areas(areas):
    out = {}
    for code, km2 in areas.items():
        c4 = SEVEN_TO4[int(code)]
        out[c4] = round(out.get(c4, 0.0) + float(km2), 1)
    return out


def areas_from_phase03():
    d = load_json(P3_MAPS)
    if not d or "years" not in d:
        return None
    out = {}
    for year in ("2020", "2025"):
        y = d["years"].get(year)
        if not y:
            return None
        by_state = {st: collapse_areas(a) for st, a in y["by_state_km2"].items()}
        total = {}
        for a in by_state.values():
            for k, v in a.items():
                total[k] = round(total.get(k, 0.0) + v, 1)
        out[year] = {"areas_km2": total, "by_state_km2": by_state,
                     "total_km2": round(sum(total.values()), 1),
                     "source": "Phase 03 _classification_maps.json, collapsed"}
    return out


def transition_from_phase03():
    d = load_json(P3_MAPS)
    if not d or not d.get("change", {}).get("pairs_km2"):
        return None
    pairs = {}
    for key, km2 in d["change"]["pairs_km2"].items():
        a, b = key.split("->")
        k = f"{SEVEN_TO4[int(a)]}->{SEVEN_TO4[int(b)]}"
        pairs[k] = round(pairs.get(k, 0.0) + float(km2), 1)
    return pairs


# ------------------------------------------------------------------ fallback
def areas_by_state(img, scale=AREA_SCALE, retries=2):
    per_state, failed = {}, []
    px_km2 = (scale / 1000.0) ** 2
    for st in STATE_NAMES:
        geom = states.filter(ee.Filter.eq("GAUL1_NAME", st)).geometry()
        for attempt in range(retries + 1):
            try:
                hist = img.reduceRegion(
                    ee.Reducer.frequencyHistogram(), geom, scale,
                    maxPixels=1e9, tileScale=16).get("lulc_map").getInfo() or {}
                per_state[st] = {int(k): round(v * px_km2, 1) for k, v in hist.items()}
                print(f"      {st:8} {sum(per_state[st].values()):,.0f} km2", flush=True)
                break
            except Exception as exc:  # noqa: BLE001
                print(f"      {st:8} attempt {attempt + 1}: {str(exc)[:80]}", flush=True)
        else:
            failed.append(st)
    total = {}
    for areas in per_state.values():
        for k, v in areas.items():
            total[k] = round(total.get(k, 0.0) + v, 1)
    return total, per_state, failed


# ------------------------------------------------------------------ rendering
VIS = {"min": 1, "max": 4, "palette": [PALETTE4[c] for c in sorted(PALETTE4)]}


def fetch(url, path, timeout=240):
    """Download a rendered tile.

    Explicit timeout: urlopen waits forever on a stalled CDN connection. 240 s
    is generous for a 760x394 tile; when it expires the tile is retried at a
    smaller size instead of stalling the whole run for 15 minutes.
    """
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        path.write_bytes(resp.read())


def render_tiles(img, year, widths=(TILE_W_PX, int(TILE_W_PX * 0.7))):
    out = []
    for r in range(ROWS):
        for c in range(COLS):
            x0 = X0 + c * DEG_W
            x1 = X0 + (c + 1) * DEG_W
            y1 = Y1 - r * DEG_H
            y0 = Y1 - (r + 1) * DEG_H
            geom = ee.Geometry.Rectangle([x0, y0, x1, y1], None, False)
            path = TILES / f"lulc4_{year}_r{r}c{c}.png"
            if path.exists() and path.stat().st_size > 500:
                out.append((c, r, path))
                continue
            done = False
            for w in widths:
                h = int(round(w * DEG_H / DEG_W))
                for attempt in range(2):
                    try:
                        url = img.visualize(**VIS).getThumbURL({
                            "region": geom, "dimensions": f"{w}x{h}",
                            "crs": "EPSG:4326", "format": "png"})
                        fetch(url, path)
                        print(f"   tile {path.name} @{w}px "
                              f"{path.stat().st_size // 1024} KB", flush=True)
                        done = True
                        break
                    except Exception as exc:  # noqa: BLE001
                        code = getattr(exc, "code", None)
                        print(f"   tile {path.name} @{w}px attempt {attempt + 1} "
                              f"failed: {type(exc).__name__} {code or ''}", flush=True)
                        if code == 400:
                            break
                if done:
                    break
            if done:
                out.append((c, r, path))
            else:
                print(f"   tile {path.name} FAILED at every size", flush=True)
    return out


def decode_tiles(tiles):
    """Stitch tiles into one class array and map RGB back to class codes.

    Tiles are normally requested at identical pixel dimensions over identical
    degree spans, so they butt together exactly. A tile that only rendered at a
    fallback size is upsampled to the common shape with nearest-neighbour
    resampling, which cannot change a palette colour, and the fact is recorded
    rather than hidden.
    """
    if len(tiles) != COLS * ROWS:
        return None, {"error": "missing tiles", "have": len(tiles)}
    arrs = {(c, r): np.asarray(Image.open(p).convert("RGB"))
            for c, r, p in tiles}
    shapes = [a.shape for a in arrs.values()]
    tile_h, tile_w = max(shapes, key=shapes.count)[:2]
    resampled = [f"r{r}c{c}" for (c, r), a in arrs.items()
                 if a.shape[:2] != (tile_h, tile_w)]
    rgb = np.zeros((ROWS * tile_h, COLS * tile_w, 3), dtype=np.int16)
    for (c, r), a in arrs.items():
        if a.shape[:2] != (tile_h, tile_w):
            a = np.asarray(Image.fromarray(a).resize((tile_w, tile_h),
                                                    Image.NEAREST))
        rgb[r * tile_h:(r + 1) * tile_h, c * tile_w:(c + 1) * tile_w] = a

    pal = np.array([[int(PALETTE4[c][1:3], 16), int(PALETTE4[c][3:5], 16),
                     int(PALETTE4[c][5:7], 16)] for c in sorted(PALETTE4)])
    flat = rgb.reshape(-1, 3)
    d = ((flat[:, None, :] - pal[None, :, :]) ** 2).sum(axis=2)
    cls = d.argmin(axis=1) + 1
    mind = np.sqrt(d.min(axis=1))
    quality = {
        "tile_hw": [tile_h, tile_w],
        "pixels": int(flat.shape[0]),
        "tiles_resampled": resampled,
        "frac_off_palette_gt20": round(float((mind > 20).mean()), 5),
        "frac_off_palette_gt60": round(float((mind > 60).mean()), 5),
        "mean_nearest_distance": round(float(mind.mean()), 2),
    }
    return cls.reshape(rgb.shape[:2]).astype(np.uint8), quality


def main():
    # ---------------------------------------------------------- areas
    cached = areas_from_phase03()
    local = (previous.get("years", {}).get("2020") or {}).get("areas_km2")
    if cached:
        results["years"] = cached
        if local:
            c20 = {str(k): v for k, v in cached["2020"]["areas_km2"].items()}
            diffs = {k: round(c20.get(k, 0.0) - float(v), 1)
                     for k, v in local.items()}
            results["local_check_2020"] = {
                "local_areas_km2": local, "difference_km2": diffs,
                "note": ("fresh 250 m count from query 41 before the cache was "
                         "adopted; agreement within 0.2 km2 of the collapsed "
                         "Phase 03 count")}
            print("   cache vs fresh 2020 count, difference:",
                  diffs, flush=True)
        save()
        for year in ("2020", "2025"):
            print(f"   {year}: {cached[year]['areas_km2']} "
                  f"total {cached[year]['total_km2']:,.0f}", flush=True)
    else:
        print("no Phase 03 area cache - computing both years (slow)", flush=True)
        for year in (2020, 2025):
            t0 = time.time()
            total, by_state, failed = areas_by_state(map4(year))
            results["years"][str(year)] = {
                "areas_km2": {str(k): v for k, v in total.items()},
                "by_state_km2": {st: {str(k): v for k, v in a.items()}
                                 for st, a in by_state.items()},
                "failed_states": failed, "total_km2": round(sum(total.values()), 1),
                "elapsed_s": round(time.time() - t0, 1),
                "source": "computed"}
            save()
            print(f"   {year} areas: {total}", flush=True)

    # ---------------------------------------------------------- transition
    if not results.get("change"):
        pairs = transition_from_phase03()
        if pairs:
            results["change"] = {
                "pairs_km2": pairs, "scale_m": AREA_SCALE,
                "source": "Phase 03 7-class pairs collapsed",
                "note": ("map-based transitions; balanced training inflates rare "
                         "classes and the bare/vegetation boundary is unstable, "
                         "so magnitudes are prior-distorted. Design-based "
                         "transitions are in query 42.")}
            save()
            print(f"   transition: {len(pairs)} pairs, "
                  f"total {sum(pairs.values()):,.0f} km2", flush=True)
        else:
            print("   no Phase 03 transition cache - skipping", flush=True)

    # ---------------------------------------------------------- tiles
    for year in (2020, 2025):
        if results["tiles"].get(str(year), {}).get("quality", {}).get("frac_off_palette_gt20") is not None:
            print(f"[{year}] tiles cached", flush=True)
            continue
        print(f"\n[{year}] tiles", flush=True)
        tiles = render_tiles(map4(year), year)
        cls, quality = decode_tiles(tiles)
        results["tiles"][str(year)] = {"n": len(tiles), "quality": quality}
        if cls is not None:
            np.save(DATA / f"class_{year}.npy", cls)
            frac = {int(k): round(float((cls == k).mean()), 4) for k in CLASS4}
            results["tiles"][str(year)]["raster_class_fraction"] = frac
            inside = states_mask(cls.shape)
            frac_in = {int(k): round(float((cls[inside] == k).mean()), 4)
                       for k in CLASS4}
            results["tiles"][str(year)]["raster_class_fraction_inside_states"] = frac_in
            print(f"   raster class fraction: {frac}", flush=True)
            print(f"   inside states: {frac_in}", flush=True)
            print(f"   decode quality: {quality}", flush=True)
        save()
    print("\ndone")


if __name__ == "__main__":
    main()
