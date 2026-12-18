"""
Phase 05 - query 59: illustrative case-study figures for disagreement themes.

Selects one representative point per disagreement theme from the independent
reference sample (preferring points in the review set, for which all four
imagery panels are cached in TEMP):

  bare_veg        RF bare, reference vegetation
  sparse_veg      RF vegetation, reference bare (sparse-cover / bare confusion)
  veg_built       RF/reference disagree between vegetation and built-up
  water           RF/reference disagree involving water (seasonal water,
                  flooded vegetation, sediment)
  bare_to_veg     Phase 04 RF bare 2020 -> vegetation 2025 transition, where
                  the independent reference for 2020 is vegetation

Each figure is a 2 x 4 panel: HR (Esri Wayback), S2 wet, S2 dry, Landsat wet,
RF map 2020 crop, RF map 2025 crop, Dynamic World crop, ESA WorldCover crop.
Crops are ~11 km across on the 250 m display grid. Imagery chips are read
from TEMP; nothing is downloaded by this script.

Outputs:
  data/_case_study_selection.json
  figures/fig_case_<theme>.png
  figures/fig_case_locations.png
  disagreement/case_study_summary.csv
"""

import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
from PIL import Image

from p05_common import (DATA, FIGS, PHASE05, TEMP, CLASS4_LONG, PALETTE4,
                        BBOX, jload, jsave)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "phase04" / "scripts"))
import p04_common as c  # noqa: E402

X0, Y0, X1, Y1 = BBOX
EXTENT = [X0, X1, Y0, Y1]
CHIPS = TEMP / "chips"
OUT_DIR = PHASE05 / "disagreement"
OUT_DIR.mkdir(parents=True, exist_ok=True)
HALF = 10  # pixels -> ~11 km across

plt.rcParams.update({
    "figure.dpi": 180, "savefig.dpi": 180, "font.size": 8.5,
    "axes.titlesize": 9, "axes.labelsize": 8, "axes.grid": False,
    "figure.facecolor": "white", "savefig.bbox": "tight",
})


def latlon_to_rc(lat, lon):
    row = int(round((Y1 - lat) / (Y1 - Y0) * 790))
    col = int(round((lon - X0) / (X1 - X0) * 2280))
    return row, col


def palette_rgb(arr, mask=None):
    rgb = np.zeros(arr.shape + (3,), float)
    for code, hexc in PALETTE4.items():
        rgb[arr == code] = [int(hexc[1:3], 16) / 255, int(hexc[3:5], 16) / 255,
                            int(hexc[5:7], 16) / 255]
    if mask is not None:
        rgb[~mask] = 1.0
    return rgb


def crop_rgb(arr, lat, lon, half=HALF):
    r, col = latlon_to_rc(lat, lon)
    r0, r1 = max(0, r - half), min(arr.shape[0], r + half)
    c0, c1 = max(0, col - half), min(arr.shape[1], col + half)
    sub = arr[r0:r1, c0:c1]
    return palette_rgb(sub), (r, col, sub.shape)


def find_cases(labels, rf20, rf25, dw20, dw25, wc20, wc21):
    rows = labels["rows"]
    ev = jload(DATA / "_evidence_metadata.json")["points"]
    sample = jload(DATA / "_reference_sample.json")
    meta = {}
    for y in ("2020", "2025"):
        for r in sample["years"][y]["rows"]:
            meta[r["sample_id"]] = r

    def chips_ok(sid, year):
        ydir = CHIPS / str(year)
        return all((ydir / f"{sid}_{k}.png").exists()
                   for k in ("hr_xh", "s2wet_xh", "s2dry_xh", "lswet_xh"))

    cand = [r for r in rows if r.get("used_in_primary") and chips_ok(r["sample_id"], r["year"])]
    used = set()

    def pick(name, pred, key=None):
        pool = [r for r in cand if r["sample_id"] not in used and pred(r)]
        if not pool:
            return None
        if key is None:
            pool.sort(key=lambda r: (-{"high": 3, "medium": 2, "low": 1}.get(
                r.get("ref_confidence"), 0), r["sample_id"]))
        else:
            pool.sort(key=key)
        r = pool[0]
        used.add(r["sample_id"])
        return r

    # Phase 04 bare->veg transition candidates first (most specific)
    def is_b2v(r):
        if r["year"] != 2020 or r["map_class"] != 1 or r["ref_class"] != 2:
            return False
        rr, cc = latlon_to_rc(r["lat"], r["lon"])
        return int(rf20[rr, cc]) == 1 and int(rf25[rr, cc]) == 2

    # Preferred illustrative examples (chosen from the validated candidate
    # list: display pixel equals map_class, four imagery panels available,
    # good HR alignment or high confidence). Fallback to automatic selection
    # below if a preferred ID no longer satisfies its predicate.
    preferred = {
        "bare_to_veg": "2020_0206",  # Borno: RF 2020 bare -> 2025 veg; ref 2020 veg
        "bare_veg": "2025_0428",     # Borno: target-window HR, RF bare vs ref veg
        "sparse_veg": "2025_0239",   # Yobe: reviewed, target-window HR, RF veg vs ref bare
        "veg_built": "2020_0187",    # Kebbi: high-confidence ref veg, RF built
        "water": "2020_0298",        # Kebbi: mud bar/sand beside dark water, RF water vs ref bare
    }

    def matches(r, pred):
        if not pred(r):
            return False
        # the point's 250 m map class must agree with the rounded display pixel
        # used in the map-crop panel
        arr = rf20 if r["year"] == 2020 else rf25
        rr, cc = latlon_to_rc(r["lat"], r["lon"])
        return int(arr[rr, cc]) == int(r["map_class"])

    sel = {}
    order = [
        ("bare_to_veg", lambda r: (r["year"] == 2020 and r["map_class"] == 1 and
                                   r["ref_class"] == 2 and is_b2v(r))),
        ("bare_veg", lambda r: r["map_class"] == 1 and r["ref_class"] == 2),
        ("sparse_veg", lambda r: r["map_class"] == 2 and r["ref_class"] == 1),
        ("veg_built", lambda r: {r["map_class"], r["ref_class"]} == {2, 3}),
        ("water", lambda r: ((r["map_class"] == 4 and r["ref_class"] in (1, 2)) or
                             (r["map_class"] in (1, 2) and r["ref_class"] == 4))),
    ]
    for name, pred in order:
        chosen = None
        want = preferred.get(name)
        if want:
            for r in cand:
                if r["sample_id"] == want and r["sample_id"] not in used and matches(r, pred):
                    chosen = r
                    break
        if chosen is None:
            pool = [r for r in cand if r["sample_id"] not in used and matches(r, pred)]
            pool.sort(key=lambda r: (
                0 if r.get("hr_alignment") == "target_window" else 1,
                0 if r["in_review"] else 1,
                -{"high": 3, "medium": 2, "low": 1}.get(r.get("ref_confidence"), 0),
                r["sample_id"]))
            if pool:
                chosen = pool[0]
        if chosen is not None:
            used.add(chosen["sample_id"])
            sel[name] = chosen
        else:
            sel[name] = None
    return sel


def make_figure(theme, r, rf20, rf25, dw20, dw25, wc20, wc21, out_dir=FIGS):
    year = int(r["year"])
    sid = r["sample_id"]
    lat, lon = r["lat"], r["lon"]
    ydir = CHIPS / str(year)

    fig, axes = plt.subplots(2, 4, figsize=(10.8, 5.6), constrained_layout=True)
    panels = [
        ("hr_xh", "High-resolution RGB (Esri Wayback)"),
        ("s2wet_xh", f"Sentinel-2 wet {year}"),
        ("s2dry_xh", f"Sentinel-2 dry {year}" + ("/21" if year == 2020 else "/26")),
        ("lswet_xh", f"Landsat wet {year} (30 m)"),
    ]
    for ax, (key, title) in zip(axes[0], panels):
        p = ydir / f"{sid}_{key}.png"
        if p.exists():
            ax.imshow(np.asarray(Image.open(p).convert("RGB")))
        ax.set_title(title, fontsize=8.5)
        ax.axis("off")

    dw = dw20 if year == 2020 else dw25
    wc = wc20 if year == 2020 else wc21
    wc_year = "2020" if year == 2020 else "2021"
    maps = [("RF map 2020", rf20), ("RF map 2025", rf25),
            (f"Dynamic World {year}", dw), (f"ESA WorldCover {wc_year}", wc)]
    for ax, (title, arr) in zip(axes[1], maps):
        rgb, (rr, cc, shape) = crop_rgb(arr, lat, lon)
        ax.imshow(rgb, interpolation="nearest")
        ax.plot(HALF, HALF, marker="+", color="magenta", ms=11, mew=1.6)
        ax.set_title(title, fontsize=8.5)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_color("#888888")
            spine.set_linewidth(0.5)

    ref_txt = CLASS4_LONG.get(r["ref_class"], "uncertain")
    map_txt = CLASS4_LONG.get(r["map_class"], "?")
    fig.suptitle(
        f"Case study: {theme.replace('_', ' ')} | {sid} ({year}, {r['state']}) | "
        f"RF map: {map_txt} | independent reference: {ref_txt} "
        f"({r['ref_confidence']}) | lat {lat:.3f}, lon {lon:.3f}",
        fontsize=9.5)
    fig.text(0.01, -0.015,
             "Top: imagery around the point (cross = sample point; HR chip ~300 m across, "
             "S2 ~1.8 km, Landsat ~1.8 km). Bottom: product map crops ~11 km across; "
             "magenta cross = point. Map crops are illustrative, not a validation of either product.",
             fontsize=6.8, color="#444444")
    path = out_dir / f"fig_case_{theme}.png"
    fig.savefig(path)
    plt.close(fig)
    return path


def main():
    labels = jload(DATA / "_reference_labels.json")
    rf20 = np.load(PHASE05.parent / "phase04" / "data" / "class_2020.npy")
    rf25 = np.load(PHASE05.parent / "phase04" / "data" / "class_2025.npy")
    z = np.load(DATA / "_product_rasters.npz")
    dw20, dw25, wc20, wc21 = z["dw2020"], z["dw2025"], z["wc2020"], z["wc2021"]

    sel = find_cases(labels, rf20, rf25, dw20, dw25, wc20, wc21)
    missing = [k for k, v in sel.items() if v is None]
    if missing:
        print("WARNING: no candidate for", missing)
    jsave(DATA / "_case_study_selection.json", {
        "themes": {k: (v["sample_id"] if v else None) for k, v in sel.items()},
        "note": "preferred illustrative points (each has all four imagery panels cached, "
                "its display-grid pixel equals its map class, and it satisfies the theme "
                "predicate) with an automatic fallback; see fig_case_<theme>.png",
    })

    rows = []
    for theme, r in sel.items():
        if r is None:
            continue
        p = make_figure(theme, r, rf20, rf25, dw20, dw25, wc20, wc21)
        rr, cc = latlon_to_rc(r["lat"], r["lon"])
        rows.append({
            "theme": theme, "sample_id": r["sample_id"], "year": r["year"],
            "state": r["state"], "lat": round(r["lat"], 4), "lon": round(r["lon"], 4),
            "map_class": r["map_class"], "map_class_name": CLASS4_LONG[r["map_class"]],
            "ref_class": r["ref_class"], "ref_class_name": CLASS4_LONG[r["ref_class"]],
            "ref_confidence": r["ref_confidence"], "ref_evidence": r.get("pass1_evidence", ""),
            "rf2020_pixel": int(rf20[rr, cc]), "rf2025_pixel": int(rf25[rr, cc]),
            "dw_pixel": int((dw20 if r["year"] == 2020 else dw25)[rr, cc]),
            "wc_pixel": int((wc20 if r["year"] == 2020 else wc21)[rr, cc]),
            "figure": p.name,
        })
        print(theme, r["sample_id"], r["year"], r["state"], r["map_class"], "->", r["ref_class"])

    with open(OUT_DIR / "case_study_summary.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # location map over the 2025 RF map
    fig, ax = plt.subplots(figsize=(8.4, 4.2))
    rgb = palette_rgb(rf25)
    mask = c.states_mask(rf25.shape)
    rgb[~mask] = 1.0
    ax.imshow(rgb, extent=EXTENT, origin="upper", interpolation="nearest")
    bounds = jload(PHASE05.parent / "analysis" / "data" / "_state_boundaries.geojson")
    def rings(geom):
        if geom is None:
            return
        kind = geom.get("type")
        if kind == "Polygon":
            yield geom["coordinates"][0]
        elif kind == "MultiPolygon":
            for poly in geom["coordinates"]:
                yield poly[0]
        elif kind == "GeometryCollection":
            for sub in geom.get("geometries", []):
                yield from rings(sub)

    for f in bounds["features"]:
        for ring in rings(f.get("geometry")):
            ring = np.asarray(ring, float)
            ax.plot(ring[:, 0], ring[:, 1], color="#333333", lw=0.6, zorder=4)
    colours = {"bare_veg": "#e41a1c", "sparse_veg": "#ff7f00", "veg_built": "#984ea3",
               "water": "#377eb8", "bare_to_veg": "#4daf4a"}
    for row in rows:
        ax.plot(row["lon"], row["lat"], marker="o", ms=6, mfc=colours.get(row["theme"], "k"),
                mec="white", mew=0.8, zorder=6)
        ax.text(row["lon"] + 0.12, row["lat"] + 0.08, row["sample_id"],
                fontsize=6.5, color="#111111", zorder=7,
                bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.7))
    handles = [Patch(fc=colours.get(r["theme"], "k"), ec="none",
                     label=f"{r['theme']} ({r['sample_id']})") for r in rows]
    ax.legend(handles=handles, loc="lower left", fontsize=6.5, frameon=True)
    ax.set_xlabel("longitude")
    ax.set_ylabel("latitude")
    ax.set_title("Case-study locations on the 2025 RF four-class map", fontsize=9)
    fig.savefig(FIGS / "fig_case_locations.png")
    plt.close(fig)
    print("wrote", len(rows), "case figures")


if __name__ == "__main__":
    main()
