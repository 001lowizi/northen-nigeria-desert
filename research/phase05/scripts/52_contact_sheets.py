"""
Phase 05 - query 52: blind contact sheets for visual interpretation.

Each 16-point sheet (4 x 4 cells) shows, for one point:
  TOP     high-resolution historical RGB chip (Esri World Imagery Wayback)
          centred on the sample point, ~300 m across;
  BOTTOM  Sentinel-2 wet-season true-colour median composite, ~1.8 km across.

A magenta cross with an open centre marks the sample point in both chips.
Cells carry only an opaque sample ID; no map, Dynamic World, WorldCover, state
or stratum information is shown. Sheets are written outside the repository
because the high-resolution chips are restricted Esri imagery and must not be
redistributed.

Output: data/_sheet_index.json
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from p05_common import DATA, TEMP, jload, jsave

HERE = Path(__file__).resolve().parent
TEMP_CHIPS = TEMP / "chips"
SHEETS = TEMP / "sheets"
SHEETS.mkdir(parents=True, exist_ok=True)

CELL = 200
COLS, ROWS = 3, 3
PER_SHEET = COLS * ROWS
PAD = 10
LABEL_H = 20
TITLE_H = 34


def font(size):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except Exception:
        return ImageFont.load_default()


def load_chip(path, size=CELL):
    im = Image.open(path).convert("RGB")
    return im.resize((size, size), Image.LANCZOS)


def build_sheet(year, index, sids, blind_map, meta):
    w = PAD + COLS * (CELL + PAD)
    row_h = LABEL_H + CELL * 2 + PAD
    h = TITLE_H + ROWS * row_h + PAD
    canvas = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(canvas)
    f_title = font(15)
    f_label = font(14)
    d.text((PAD, 8), f"Year {year} | sheet {index:02d} | TOP HR RGB, BOTTOM S2 wet | cross = point",
           fill=(0, 0, 0), font=font(13))
    for k, sid in enumerate(sids):
        r, c = divmod(k, COLS)
        x = PAD + c * (CELL + PAD)
        y = TITLE_H + r * row_h
        d.text((x + 2, y), sid, fill=(0, 0, 0), font=f_label)
        yr = str(year)
        hr = TEMP_CHIPS / yr / f"{sid}_hr_xh.png"
        wet = TEMP_CHIPS / yr / f"{sid}_s2wet_xh.png"
        if hr.exists():
            canvas.paste(load_chip(hr), (x, y + LABEL_H))
        else:
            d.rectangle([x, y + LABEL_H, x + CELL, y + LABEL_H + CELL], fill=(80, 80, 80))
            d.text((x + 6, y + LABEL_H + 68), "HR missing", fill=(255, 255, 255), font=f_label)
        if wet.exists():
            canvas.paste(load_chip(wet), (x, y + LABEL_H + CELL + 4))
        else:
            d.rectangle([x, y + LABEL_H + CELL + 4, x + CELL, y + LABEL_H + 2 * CELL + 4],
                        fill=(80, 80, 80))
            d.text((x + 6, y + LABEL_H + CELL + 70), "S2 missing", fill=(255, 255, 255), font=f_label)
        # cell border
        d.rectangle([x - 1, y - 1, x + CELL + 1, y + LABEL_H + CELL * 2 + 4],
                    outline=(180, 180, 180), width=1)
    path = SHEETS / str(year) / f"sheet_{index:02d}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path)
    return str(path)


def main():
    blind = jload(DATA / "_reference_sheets_manifest.json")
    meta = jload(DATA / "_evidence_metadata.json", default={}).get("points", {})
    index = {"sheets": {}}
    for year in ("2020", "2025"):
        rows = blind["years"][year]
        blind_map = {r["sample_id"]: r for r in rows}
        # only points with acquired chips
        usable = [r["sample_id"] for r in rows
                  if (TEMP_CHIPS / year / f"{r['sample_id']}_hr_xh.png").exists()
                  and (TEMP_CHIPS / year / f"{r['sample_id']}_s2wet_xh.png").exists()]
        sheets = []
        for i in range(0, len(usable), PER_SHEET):
            sids = usable[i:i + PER_SHEET]
            path = build_sheet(year, len(sheets) + 1, sids, blind_map, meta)
            sheets.append({"sheet": len(sheets) + 1, "path": path, "sample_ids": sids})
            print(year, "sheet", len(sheets), len(sids), path, flush=True)
        index["sheets"][year] = sheets
    jsave(DATA / "_sheet_index.json", index)
    print("wrote sheet index", sum(len(v) for v in index["sheets"].values()), "sheets")


if __name__ == "__main__":
    main()
