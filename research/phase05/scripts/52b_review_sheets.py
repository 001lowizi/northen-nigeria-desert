"""
Phase 05 - query 52b: second-pass review sheets (blind) with extra context.

Review set (same rule as 53_reference_labels.py):
  * every pass-1 point with confidence "low", uncertain=true or class null
  * a random 10 % of pass-1 medium/high points (seed 2027) for QC

For every review point this script acquires (if not already cached in TEMP):
  * Sentinel-2 dry-season true-colour median composite for the map year
  * Landsat 8/9 Collection 2 L2 wet-season true-colour median composite
and builds 2 x 2 review sheets where each cell shows four stacked panels:
  HR (Esri Wayback) | S2 wet | S2 dry | Landsat wet
with a magenta cross marking the sample point.

The reviewer sees only the opaque sample ID and the four images.

Output: data/_review_sheet_index.json
"""

import concurrent.futures as cf
import io
import json
import sys
import time
from pathlib import Path

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFont

from p05_common import DATA, TEMP, jload, jsave

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / "phase04" / "scripts"))
import p04_common as c  # noqa: E402
import importlib.util
_spec = importlib.util.spec_from_file_location("acq51", HERE / "51_acquire_evidence.py")
acq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(acq)

ee = c.ee
CHIPS = TEMP / "chips"
REVIEW = TEMP / "review_sheets"
REVIEW.mkdir(parents=True, exist_ok=True)
OUT = DATA / "_review_sheet_index.json"
SEED = 2027
QC_FRACTION = 0.10

CELL = 170
COLS, ROWS = 2, 2
PAD = 10
LABEL_H = 20
TITLE_H = 34
PANELS = [("hr_xh", "HR"), ("s2wet_xh", "S2 wet"), ("s2dry_xh", "S2 dry"),
          ("lswet_xh", "Landsat wet")]
S2_DRY_WINDOW = {2020: c.p3.WINDOWS["dry2020"], 2025: c.p3.WINDOWS["dry2025"]}
S2_WET_WINDOW = {2020: c.p3.WINDOWS["wet2020"], 2025: c.p3.WINDOWS["wet2025"]}


def font(size):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except Exception:
        return ImageFont.load_default()


def landsat_median(lat, lon, start, end):
    reg = ee.Geometry.Rectangle([lon - 0.03, lat - 0.03, lon + 0.03, lat + 0.03],
                                None, False)

    def prep(col):
        col = col.filterDate(start, end).filterBounds(reg)

        def mask(im):
            qa = im.select("QA_PIXEL")
            clear = qa.bitwiseAnd(1 << 3).eq(0).And(qa.bitwiseAnd(1 << 4).eq(0))
            return im.updateMask(clear).select(["SR_B4", "SR_B3", "SR_B2"])
        return col.map(mask)

    col = prep(ee.ImageCollection("LANDSAT/LC08/C02/T1_L2")).merge(
        prep(ee.ImageCollection("LANDSAT/LC09/C02/T1_L2")))
    return col.median()


def ls_chip(lat, lon, year):
    start, end = S2_WET_WINDOW[year]
    med = landsat_median(lat, lon, start, end)
    region = ee.Geometry.Rectangle([lon - 0.008, lat - 0.008,
                                    lon + 0.008, lat + 0.008], None, False)
    vis = med.visualize(bands=["SR_B4", "SR_B3", "SR_B2"], min=7000, max=16000)
    url = vis.getThumbURL({"region": region, "dimensions": 144, "format": "png"})
    for attempt in range(3):
        try:
            r = requests.get(url, timeout=120)
            if r.status_code == 200 and len(r.content) > 500:
                im = Image.open(io.BytesIO(r.content)).convert("RGBA")
                rgb = Image.new("RGB", im.size, (235, 235, 235))
                rgb.paste(im, mask=im.getchannel("A"))
                return rgb
            time.sleep(1 + attempt)
        except Exception:
            time.sleep(1 + attempt)
    return None


def ensure_chips(sid, year, lat, lon):
    ydir = CHIPS / str(year)
    paths = {k: ydir / f"{sid}_{k}.png" for k, _ in PANELS}
    if all(p.exists() for p in paths.values()):
        return sid, "cached"
    # S2 dry
    dry_xh = ydir / f"{sid}_s2dry_xh.png"
    if not dry_xh.exists():
        chip, valid = acq.s2_chip(lat, lon, year, "dry")
        if chip is not None:
            chip.save(ydir / f"{sid}_s2dry.png")
            acq.crosshair(chip).save(dry_xh)
    # Landsat wet
    ls_xh = ydir / f"{sid}_lswet_xh.png"
    if not ls_xh.exists():
        chip = ls_chip(lat, lon, year)
        if chip is not None:
            chip.save(ydir / f"{sid}_lswet.png")
            acq.crosshair(chip).save(ls_xh)
    return sid, "ok"


def build_sheet(year, index, sids):
    w = PAD + COLS * (CELL + PAD)
    row_h = LABEL_H + len(PANELS) * CELL + 6 * len(PANELS) + PAD
    h = TITLE_H + ROWS * row_h + PAD
    canvas = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(canvas)
    d.text((PAD, 8), f"Year {year} | review {index:02d} | HR, S2 wet, S2 dry, Landsat wet | cross = point",
           fill=(0, 0, 0), font=font(10))
    f_label = font(13)
    for k, sid in enumerate(sids):
        r, c = divmod(k, COLS)
        x = PAD + c * (CELL + PAD)
        y = TITLE_H + r * row_h
        d.text((x + 2, y), sid, fill=(0, 0, 0), font=f_label)
        py = y + LABEL_H
        for key, label in PANELS:
            p = CHIPS / str(year) / f"{sid}_{key}.png"
            if p.exists():
                im = Image.open(p).convert("RGB").resize((CELL, CELL), Image.LANCZOS)
                canvas.paste(im, (x, py))
            else:
                d.rectangle([x, py, x + CELL, py + CELL], fill=(80, 80, 80))
                d.text((x + 6, py + 70), f"{label} missing", fill=(255, 255, 255), font=f_label)
            d.text((x + 4, py + 2), label, fill=(255, 255, 255), font=font(10))
            py += CELL + 6
        d.rectangle([x - 1, y - 1, x + CELL + 1, y + LABEL_H + len(PANELS) * (CELL + 6)],
                    outline=(180, 180, 180), width=1)
    path = REVIEW / str(year) / f"review_{index:02d}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path)
    return str(path)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    sample = jload(DATA / "_reference_sample.json")
    pass1 = {}
    for p in sorted((DATA / "interpretation" / "pass1").glob("*.json")):
        try:
            for r in json.loads(p.read_text(encoding="utf-8")):
                pass1[r["sample_id"]] = r
        except Exception as exc:  # noqa: BLE001
            print("bad", p.name, exc)
    ids, meta = [], {}
    for year in ("2020", "2025"):
        for r in sample["years"][year]["rows"]:
            ids.append(r["sample_id"])
            meta[r["sample_id"]] = r

    def norm_class(v):
        try:
            v = int(v)
            return v if v in (1, 2, 3, 4) else None
        except Exception:
            return None

    review_required, qc_pool = [], []
    for sid in ids:
        p = pass1.get(sid)
        if p is None:
            continue
        conf = str(p.get("confidence", "medium")).lower()
        unc = p.get("uncertain") in (True, "true", "True", 1)
        if norm_class(p.get("class")) is None or conf == "low" or unc:
            review_required.append(sid)
        else:
            qc_pool.append(sid)
    rng = np.random.default_rng(SEED)
    n_qc = int(round(QC_FRACTION * len(qc_pool)))
    qc_ids = set(rng.choice(qc_pool, size=n_qc, replace=False).tolist())
    review_ids = review_required + [s for s in qc_pool if s in qc_ids]
    print(f"review required {len(review_required)}, qc {len(qc_ids)}, total {len(review_ids)}",
          flush=True)

    # fetch extra chips
    todo = []
    for sid in review_ids:
        r = meta[sid]
        ydir = CHIPS / str(r["year"])
        need = [k for k, _ in PANELS if not (ydir / f"{sid}_{k}.png").exists()]
        if need:
            todo.append((sid, int(r["year"]), float(r["lat"]), float(r["lon"])))
    print("need extra chips for", len(todo), "points", flush=True)
    t0 = time.time()
    if todo:
        with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = [ex.submit(ensure_chips, *t) for t in todo]
            done = 0
            for fut in cf.as_completed(futs):
                sid, status = fut.result()
                done += 1
                if done % 20 == 0 or done == len(todo):
                    print(f"   {done}/{len(todo)} chips {time.time() - t0:.0f}s", flush=True)

    index = {"seed_qc": SEED, "qc_fraction": QC_FRACTION, "sheets": {}}
    for year in ("2020", "2025"):
        sids = [s for s in review_ids if str(meta[s]["year"]) == year]
        sheets = []
        for i in range(0, len(sids), COLS * ROWS):
            chunk = sids[i:i + COLS * ROWS]
            path = build_sheet(year, len(sheets) + 1, chunk)
            sheets.append({"sheet": len(sheets) + 1, "path": path, "sample_ids": chunk})
            print(year, "review sheet", len(sheets), chunk, flush=True)
        index["sheets"][year] = sheets
    jsave(OUT, index)
    print("wrote", OUT, "sheets",
          sum(len(v) for v in index["sheets"].values()), flush=True)


if __name__ == "__main__":
    main()
