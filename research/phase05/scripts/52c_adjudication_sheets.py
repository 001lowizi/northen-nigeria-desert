"""
Phase 05 - query 52c: adjudication sheets for pass-1 / review disagreements.

For every point in the review set where the first pass and the blind second pass
assigned different classes (including one null), build a 2 x 2 sheet whose cells
show the same four imagery panels (HR, S2 wet, S2 dry, Landsat wet) and, above
the panels, the two candidate labels with their evidence phrases. The third
pass adjudicates from the imagery; if it cannot resolve the point it returns
class null and the point is excluded as uncertain.

Output: data/_adjudication_sheet_index.json
"""

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from p05_common import DATA, TEMP, jload, jsave

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
CHIPS = TEMP / "chips"
SHEETS = TEMP / "adjudication_sheets"
SHEETS.mkdir(parents=True, exist_ok=True)
OUT = DATA / "_adjudication_sheet_index.json"

CELL = 170
COLS, ROWS = 2, 2
PAD = 10
TEXT_H = 54
TITLE_H = 30
PANELS = [("hr_xh", "HR"), ("s2wet_xh", "S2 wet"), ("s2dry_xh", "S2 dry"), ("lswet_xh", "Landsat")]


def font(size):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except Exception:
        return ImageFont.load_default()


def wrap(text, width=58):
    words = str(text).split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= width:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines[:2]


def load_pass(folder):
    out = {}
    for p in sorted((DATA / "interpretation" / folder).glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        recs = d.get("labels", d) if isinstance(d, dict) else d
        if isinstance(recs, list):
            for r in recs:
                if r.get("sample_id"):
                    out[r["sample_id"]] = r
    return out


def norm_class(v):
    try:
        v = int(v)
        return v if v in (1, 2, 3, 4) else None
    except Exception:
        return None


def build_sheet(year, index, items):
    w = PAD + COLS * (CELL + PAD)
    row_h = TEXT_H + len(PANELS) * (CELL + 4) + PAD
    h = TITLE_H + ROWS * row_h + PAD
    canvas = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(canvas)
    d.text((PAD, 7), f"Year {year} | adjudication {index:02d} | P1 = pass 1, R2 = blind review | cross = point",
           fill=(0, 0, 0), font=font(11))
    f_small = font(10)
    for k, it in enumerate(items):
        r, c = divmod(k, COLS)
        x = PAD + c * (CELL + PAD)
        y = TITLE_H + r * row_h
        d.text((x + 2, y), f"{it['sample_id']}   P1: {it['p1']} ({it['p1_conf']})   R2: {it['r2']} ({it['r2_conf']})",
               fill=(0, 0, 0), font=font(12))
        yy = y + 17
        for tag, txt in (("P1", it["p1_ev"]), ("R2", it["r2_ev"])):
            for line in wrap(f"{tag}: {txt}", 60):
                d.text((x + 2, yy), line, fill=(40, 40, 40), font=f_small)
                yy += 12
        py = y + TEXT_H
        for key, label in PANELS:
            p = CHIPS / str(year) / f"{it['sample_id']}_{key}.png"
            if p.exists():
                im = Image.open(p).convert("RGB").resize((CELL, CELL), Image.LANCZOS)
                canvas.paste(im, (x, py))
            else:
                d.rectangle([x, py, x + CELL, py + CELL], fill=(80, 80, 80))
            d.text((x + 4, py + 2), label, fill=(255, 255, 255), font=font(10))
            py += CELL + 4
        d.rectangle([x - 1, y - 1, x + CELL + 1, y + TEXT_H + len(PANELS) * (CELL + 4)],
                    outline=(170, 170, 170), width=1)
    path = SHEETS / str(year) / f"adj_{index:02d}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path)
    return str(path)


def main():
    sample = jload(DATA / "_reference_sample.json")
    p1 = load_pass("pass1")
    rv = load_pass("review")
    meta = {}
    for y in ("2020", "2025"):
        for r in sample["years"][y]["rows"]:
            meta[r["sample_id"]] = r
    dis = {"2020": [], "2025": []}
    for sid, r in rv.items():
        a = p1.get(sid, {})
        c1, c2 = norm_class(a.get("class")), norm_class(r.get("class"))
        if c1 == c2:
            continue
        if c1 is None and c2 is None:
            continue
        it = {"sample_id": sid,
              "p1": "null" if c1 is None else c1,
              "p1_conf": a.get("confidence", "?"),
              "p1_ev": a.get("evidence", ""),
              "r2": "null" if c2 is None else c2,
              "r2_conf": r.get("confidence", "?"),
              "r2_ev": r.get("evidence", "")}
        dis[str(meta[sid]["year"])].append(it)
    index = {"sheets": {}, "n_disagreements": sum(len(v) for v in dis.values())}
    for year in ("2020", "2025"):
        items = sorted(dis[year], key=lambda d: d["sample_id"])
        sheets = []
        for i in range(0, len(items), COLS * ROWS):
            chunk = items[i:i + COLS * ROWS]
            path = build_sheet(year, len(sheets) + 1, chunk)
            sheets.append({"sheet": len(sheets) + 1, "path": path,
                           "sample_ids": [c["sample_id"] for c in chunk]})
            print(year, "adj sheet", len(sheets), [c["sample_id"] for c in chunk])
        index["sheets"][year] = sheets
    jsave(OUT, index)
    print("disagreements", index["n_disagreements"], "sheets",
          sum(len(v) for v in index["sheets"].values()))


if __name__ == "__main__":
    main()
