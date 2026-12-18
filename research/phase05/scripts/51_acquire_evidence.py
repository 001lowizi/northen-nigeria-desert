"""
Phase 05 - query 51: acquire independent imagery evidence for the reference
subsample, blind to the map / Dynamic World / WorldCover labels.

Two independent imagery sources are acquired for every selected point-year:

1. Very high resolution historical RGB imagery: Esri World Imagery Wayback
   (public ArcGIS tile service, imagery (c) Esri, Maxar, Earthstar Geographics
   and contributors). The Wayback snapshot nearest the map's dry-season window
   is queried through the public metadata layer to obtain the acquisition date,
   sensor and ground resolution at that exact point. A 192 x 192 pixel chip at
   zoom 17 (~300 m across, ~1.2 m/pixel) is cropped around the point.

2. Copernicus Sentinel-2 L2A surface reflectance (open data): a median true
   colour (B4,B3,B2) composite over the map's wet-season window and over its
   dry-season window, masked with Cloud Score+ >= 0.60 (the Phase 03 mask).
   The chip is 144 x 144 pixels over 0.016 degrees (~1.8 km, ~12 m/pixel).

The chips are cached OUTSIDE the repository (restricted Esri tiles are not
committed). Only labels, coordinates, imagery dates/sources and derived figures
from open imagery are committed.

Output: data/_evidence_metadata.json
"""

import concurrent.futures as cf
import io
import json
import math
import sys
import threading
import time
from datetime import date
from pathlib import Path

import requests
from PIL import Image, ImageDraw

from p05_common import DATA, TEMP, jload, jsave

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "phase04" / "scripts"))
import p04_common as c  # noqa: E402

ee = c.ee
CHIPS = TEMP / "chips"
(CHIPS / "2020").mkdir(parents=True, exist_ok=True)
(CHIPS / "2025").mkdir(parents=True, exist_ok=True)

OUT = DATA / "_evidence_metadata.json"
BLIND = DATA / "_reference_sheets_manifest.json"

ESRI_CFG_URL = "https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json"
TILE_URL = ("https://wayback.maptiles.arcgis.com/arcgis/rest/services/"
            "World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/"
            "{key}/{z}/{y}/{x}")
HEADERS = {"User-Agent": "Mozilla/5.0 (research; phase05 land-cover validation)"}

# Candidate Wayback snapshots: (itemTitle substring, release key, metadata URL)
# 2020: release of 2021-12-21 carries Dec 2020 - Mar 2021 imagery over the study
#       states (dry-season window of the 2020 map); the 2020-12-16 release is a
#       fallback for points still carrying 2020 imagery there.
# 2025: the latest release (2026-11-18) carries the newest imagery available;
#       the 2025-12-18 release is a fallback.
CANDIDATES = {
    2020: [
        ("World Imagery (Wayback 2021-12-21)", "26120",
         "https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2021_r17/MapServer"),
        ("World Imagery (Wayback 2020-12-16)", "29260",
         "https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2020_r16/MapServer"),
    ],
    2025: [
        ("World Imagery (Wayback 2026-11-18)", "3692",
         "https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2026_r11/MapServer"),
        ("World Imagery (Wayback 2025-12-18)", "13192",
         "https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2025_r12/MapServer"),
    ],
}

# target dry-season mid-point and acceptance windows
TARGET = {2020: date(2021, 1, 15), 2025: date(2026, 1, 15)}
TARGET_WINDOW = {2020: (date(2020, 11, 1), date(2021, 3, 1)),
                 2025: (date(2025, 11, 1), date(2026, 3, 1))}
S2_WINDOWS = {2020: {"wet": c.p3.WINDOWS["wet2020"],
                     "dry": c.p3.WINDOWS["dry2020"]},
              2025: {"wet": c.p3.WINDOWS["wet2025"],
                     "dry": c.p3.WINDOWS["dry2025"]}}

META_LOCK = threading.Lock()
TILE_CACHE = {}
TILE_LOCK = threading.Lock()

_s2_composites = {}


def get_s2_median(year, season):
    key = (year, season)
    if key not in _s2_composites:
        start, end = S2_WINDOWS[year][season]
        _s2_composites[key] = (c.p3.masked_collection(start, end)
                               .select(["B4", "B3", "B2"]).median())
    return _s2_composites[key]


def parse_date(s):
    s = str(s or "").strip()
    if len(s) >= 8 and s[:8].isdigit():
        return date(int(s[:4]), int(s[4:6]), int(s[6:8]))
    return None


def identify_point(lat, lon, meta_url):
    """Capture date, sensor and resolution of the Wayback image at a point."""
    for attempt in range(3):
        try:
            r = requests.get(
                meta_url + "/identify",
                params={
                    "geometry": json.dumps({"x": lon, "y": lat,
                                            "spatialReference": {"wkid": 4326}}),
                    "geometryType": "esriGeometryPoint", "sr": 4326,
                    "layers": "all", "tolerance": 2,
                    "mapExtent": f"{lon - 1},{lat - 1},{lon + 1},{lat + 1}",
                    "imageDisplay": "400,400,96", "returnGeometry": "false",
                    "f": "json"},
                timeout=30, headers=HEADERS)
            res = r.json().get("results") or []
            if not res:
                return None
            a = res[0].get("attributes", {})
            return {"src_date": a.get("SRC_DATE"), "src_res": a.get("SRC_RES"),
                    "src_desc": a.get("SRC_DESC"), "nice_desc": a.get("NICE_DESC"),
                    "nice_name": a.get("NICE_NAME")}
        except Exception:
            time.sleep(1 + attempt)
    return None


def best_hr(lat, lon, year, timings=None):
    cands = []
    for i, (title, key, meta_url) in enumerate(CANDIDATES[year]):
        t0 = time.time()
        attr = identify_point(lat, lon, meta_url)
        if timings is not None:
            timings.append(("identify", time.time() - t0))
        d = parse_date(attr.get("src_date")) if attr else None
        if d is None:
            continue
        score = abs((d - TARGET[year]).days)
        cands.append({"release": title, "release_key": key,
                      "capture_date": d.isoformat(), "sensor": attr.get("src_desc"),
                      "provider": attr.get("nice_desc"),
                      "resolution_m": attr.get("src_res"), **_classify_date(d, year),
                      "_score": score, "_date": d})
        # the preferred snapshot answered; only try the fallback if this one is stale
        if cands[-1]["alignment"] != "stale":
            break
    if not cands:
        return None
    # prefer target-window/adjacent imagery nearest the target midpoint
    cands.sort(key=lambda x: (x["alignment"] == "stale", x["_score"]))
    best = cands[0]
    best.pop("_date", None)
    best.pop("_score", None)
    best["candidates_checked"] = len(cands)
    return best


def _classify_date(d, year):
    lo, hi = TARGET_WINDOW[year]
    if d < lo:
        gap_days = (lo - d).days
    elif d > hi:
        gap_days = (d - hi).days
    else:
        gap_days = 0
    if gap_days == 0:
        align = "target_window"
    elif gap_days <= 210:
        align = "adjacent"
    else:
        align = "stale"
    return {"alignment": align, "days_from_target_window": int(gap_days)}


def deg2world(lat, lon, z):
    n = 2 ** z
    wx = (lon + 180.0) / 360.0 * n * 256.0
    wy = (1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * n * 256.0
    return wx, wy


def fetch_tile(key, z, x, y):
    ck = (key, z, x, y)
    with TILE_LOCK:
        if ck in TILE_CACHE:
            return TILE_CACHE[ck]
    path = TEMP / "tiles" / f"{key}_{z}_{y}_{x}.jpg"
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.stat().st_size > 500:
        data = path.read_bytes()
    else:
        data = None
        for attempt in range(3):
            try:
                r = requests.get(TILE_URL.format(key=key, z=z, y=y, x=x),
                                 timeout=30, headers=HEADERS)
                if r.status_code == 200 and len(r.content) > 500:
                    data = r.content
                    path.write_bytes(data)
                    break
                if r.status_code == 404:
                    break
            except Exception:
                time.sleep(0.5 + attempt)
    with TILE_LOCK:
        TILE_CACHE[ck] = data
    return data


def hr_chip(lat, lon, key, z=17, out_px=192):
    """Crop a centred RGB chip from the Wayback tile pyramid."""
    wx, wy = deg2world(lat, lon, z)
    half = out_px / 2.0
    x0, y0 = int(math.floor(wx - half)), int(math.floor(wy - half))
    tx0, ty0 = x0 // 256, y0 // 256
    tx1, ty1 = (x0 + out_px - 1) // 256, (y0 + out_px - 1) // 256
    # the centre tile must exist
    cx, cy = int(wx) // 256, int(wy) // 256
    centre = fetch_tile(key, z, cx, cy)
    if centre is None:
        return None
    canvas = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256), (22, 22, 22))
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            data = fetch_tile(key, z, tx, ty)
            if data is None:
                continue
            try:
                im = Image.open(io.BytesIO(data)).convert("RGB")
                canvas.paste(im, ((tx - tx0) * 256, (ty - ty0) * 256))
            except Exception:
                continue
    ox, oy = x0 - tx0 * 256, y0 - ty0 * 256
    chip = canvas.crop((ox, oy, ox + out_px, oy + out_px))
    return chip


def s2_chip(lat, lon, year, season, out_px=144):
    med = get_s2_median(year, season)
    region = ee.Geometry.Rectangle([lon - 0.008, lat - 0.008,
                                    lon + 0.008, lat + 0.008], None, False)
    vis = med.visualize(bands=["B4", "B3", "B2"], min=600, max=4000)
    url = vis.getThumbURL({"region": region, "dimensions": out_px, "format": "png"})
    for attempt in range(3):
        try:
            r = requests.get(url, timeout=120)
            if r.status_code == 200 and len(r.content) > 500:
                im = Image.open(io.BytesIO(r.content)).convert("RGBA")
                # fraction of opaque pixels
                alpha = list(im.getchannel("A").getdata())
                valid = sum(1 for a in alpha if a > 0) / max(1, len(alpha))
                rgb = Image.new("RGB", im.size, (235, 235, 235))
                rgb.paste(im, mask=im.getchannel("A"))
                return rgb, round(valid, 4)
            time.sleep(1 + attempt)
        except Exception:
            time.sleep(1 + attempt)
    return None, 0.0


def crosshair(chip):
    """Mark the sample point with a magenta cross that leaves the centre open."""
    if chip is None:
        return None
    im = chip.copy()
    d = ImageDraw.Draw(im)
    cx, cy = im.size[0] // 2, im.size[1] // 2
    arms = [((cx - 10, cy), (cx - 3, cy)), ((cx + 3, cy), (cx + 10, cy)),
            ((cx, cy - 10), (cx, cy - 3)), ((cx, cy + 3), (cx, cy + 10))]
    for a, b in arms:
        d.line([a, b], fill=(0, 0, 0), width=3)
    for a, b in arms:
        d.line([a, b], fill=(255, 0, 255), width=1)
    return im


def process_point(row, year):
    sid = row["sample_id"]
    lat, lon = float(row["lat"]), float(row["lon"])
    rec = {"sample_id": sid, "year": year, "lat": lat, "lon": lon}
    year_dir = CHIPS / str(year)
    timings = []
    t0 = time.time()

    hr_meta = best_hr(lat, lon, year, timings)
    timings.append(("hr_meta", time.time() - t0))
    t1 = time.time()
    hr_path = year_dir / f"{sid}_hr.png"
    s2w_path = year_dir / f"{sid}_s2wet.png"

    # HR chip
    if hr_meta:
        chip = hr_chip(lat, lon, hr_meta["release_key"])
        timings.append(("hr_tile", time.time() - t1))
        if chip is not None:
            chip.save(hr_path)
            crosshair(chip).save(year_dir / f"{sid}_hr_xh.png")
            hr_meta["status"] = "ok"
            hr_meta["tile_zoom"] = 17
            hr_meta["chip_px"] = 192
            hr_meta["ground_span_m"] = 300
        else:
            hr_meta["status"] = "tile_missing"
    else:
        hr_meta = {"status": "metadata_missing"}
    rec["hr"] = hr_meta

    # S2 wet chip (primary seasonal evidence); dry chips are fetched on demand
    t2 = time.time()
    chip, valid = s2_chip(lat, lon, year, "wet")
    timings.append(("s2_wet", time.time() - t2))
    meta = {
        "source": "Copernicus Sentinel-2 L2A surface reflectance (S2_SR_HARMONIZED), median composite, Cloud Score+ >= 0.60",
        "window": list(S2_WINDOWS[year]["wet"]),
        "bands": "B4 B3 B2 true colour, min 600 max 4000",
        "chip_px": 144,
        "ground_span_deg": 0.016,
        "valid_fraction": valid,
        "status": "ok" if chip is not None and valid > 0.2 else "missing",
    }
    if chip is not None:
        chip.save(s2w_path)
        crosshair(chip).save(year_dir / f"{sid}_s2wet_xh.png")
    rec["s2_wet"] = meta
    rec["s2_dry"] = {"status": "not_acquired", "window": list(S2_WINDOWS[year]["dry"])}
    rec["imagery_ok"] = bool(rec["hr"].get("status") == "ok"
                             and rec["s2_wet"]["status"] == "ok")
    rec["hr_alignment"] = rec["hr"].get("alignment", "missing")
    rec["seconds"] = {k: round(v, 2) for k, v in timings}
    return rec


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    blind = jload(BLIND)
    results = jload(OUT, default=None) or {
        "query": "51_acquire_evidence",
        "method": {
            "hr_source": "Esri World Imagery Wayback public tile service (imagery (c) Esri, Maxar, Earthstar Geographics and contributors); tiles cached outside the repository and not redistributed",
            "s2_source": "Copernicus Sentinel-2 L2A SR Harmonized, Cloud Score+ >= 0.60 wet and dry median composites (open data)",
            "hr_chip": "192 px at zoom 17, ~300 m across, centred on the sample point",
            "s2_chip": "144 px over 0.016 deg (~1.8 km), true colour wet-season median; dry-season chips fetched on demand for review/case studies",
            "blind": "chips carry no map, Dynamic World, WorldCover or training label",
            "candidate_releases": {str(k): [x[0] for x in v] for k, v in CANDIDATES.items()},
        },
        "points": {},
    }
    points = results.setdefault("points", {})
    todo = []
    for year in ("2020", "2025"):
        for row in blind["years"][year]:
            sid = row["sample_id"]
            existing = points.get(sid)
            year_dir = CHIPS / str(year)
            files_ok = all((year_dir / f"{sid}_{n}.png").exists() for n in
                           ("hr", "s2wet"))
            if existing and existing.get("imagery_ok") and files_ok:
                continue
            todo.append((int(year), row))
    if args.limit:
        todo = todo[:args.limit]
    print(f"points to acquire: {len(todo)} of {sum(len(v) for v in blind['years'].values())}",
          flush=True)

    t0 = time.time()
    done = 0
    with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(process_point, row, year): (year, row)
                for year, row in todo}
        for fut in cf.as_completed(futs):
            year, row = futs[fut]
            try:
                rec = fut.result()
            except Exception as e:
                rec = {"sample_id": row["sample_id"], "year": year,
                       "error": f"{type(e).__name__}: {e}", "imagery_ok": False}
            with META_LOCK:
                points[rec["sample_id"]] = rec
                done += 1
                if done % 10 == 0 or done == len(todo):
                    jsave(OUT, results)
                    ok = sum(1 for p in points.values() if p.get("imagery_ok"))
                    print(f"   {done}/{len(todo)} processed; {ok} ok; "
                          f"{time.time() - t0:.0f}s", flush=True)
    results["n"] = len(points)
    results["n_ok"] = sum(1 for p in points.values() if p.get("imagery_ok"))
    jsave(OUT, results)
    print("done", results["n_ok"], "of", results["n"], "imagery ok", flush=True)


if __name__ == "__main__":
    main()
