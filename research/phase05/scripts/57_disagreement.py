"""
Phase 05 - query 57: full-area product comparison, spatial disagreement maps and
disagreement hotspots.

Compares the Phase 04 RF display rasters (class_2020.npy, class_2025.npy) with
the Dynamic World and ESA WorldCover rasters rendered by query 56 on the same
grid. Statistics are pixel fractions inside the seven states (cos-latitude
weighted); the probability-sample estimates in _product_comparison.json are the
authoritative area estimates. Agreement is not accuracy.

Output: data/_disagreement.json
        comparison/agreement_pairs.csv, comparison/agreement_class.csv
        disagreement/hotspots_rf_dw_2025.csv, hotspots_rf_dw_2020.csv
        disagreement/hotspots_rf_wc_2020.csv
        figures/fig_product_agreement_maps.png
        figures/fig_disagreement_hotspots.png
"""

import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

from p05_common import (DATA, PHASE05, P4_DATA, FIGS, BBOX, PALETTE4, CLASS4,
                        CLASS4_LONG, states_mask, jload, jsave)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "phase04" / "scripts"))
import p04_common as c  # noqa: E402

COMP = PHASE05 / "comparison"
DIS = PHASE05 / "disagreement"
for d in (COMP, DIS, FIGS):
    d.mkdir(parents=True, exist_ok=True)
OUT = DATA / "_disagreement.json"
STATES_GJ = PHASE05.parent / "analysis" / "data" / "_state_boundaries.geojson"
X0, Y0, X1, Y1 = BBOX
EXTENT = [X0, X1, Y0, Y1]

plt.rcParams.update({
    "figure.dpi": 180, "savefig.dpi": 180, "font.size": 9,
    "axes.titlesize": 10, "axes.labelsize": 9, "axes.grid": False,
    "figure.facecolor": "white", "savefig.bbox": "tight",
})


def draw_states(ax, color="#333333", lw=0.6):
    bounds = jload(STATES_GJ)
    for f in bounds["features"]:
        g = f.get("geometry") or {}
        polys = ([g["coordinates"]] if g.get("type") == "Polygon"
                 else g.get("coordinates", []) if g.get("type") == "MultiPolygon" else [])
        for poly in polys:
            ring = np.asarray(poly[0], float)
            ax.plot(ring[:, 0], ring[:, 1], color=color, lw=lw, zorder=4)
            name = f["properties"].get("name")
            if name:
                ax.text(ring[:, 0].mean(), ring[:, 1].mean(), name, ha="center",
                        va="center", fontsize=7, color=color, zorder=5,
                        bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.65))


def state_of(lon, lat):
    from matplotlib.path import Path as MPath
    bounds = jload(STATES_GJ)
    for f in bounds["features"]:
        g = f.get("geometry") or {}
        polys = ([g["coordinates"]] if g.get("type") == "Polygon"
                 else g.get("coordinates", []) if g.get("type") == "MultiPolygon" else [])
        for poly in polys:
            if MPath(np.asarray(poly[0], float)).contains_point((lon, lat)):
                return f["properties"].get("name")
    return None


def row_lat_weights(shape, bbox=BBOX):
    h = shape[0]
    x0, y0, x1, y1 = bbox
    lat = y1 - (np.arange(h) + 0.5) / h * (y1 - y0)
    w = np.cos(np.radians(lat))
    return w / w.mean()


def weighted_metrics(a, b, mask, rw):
    """Cos-lat weighted confusion matrix (rows a, cols b) inside mask."""
    w = np.broadcast_to(rw[:, None], a.shape)[mask]
    av, bv = a[mask].astype(int), b[mask].astype(int)
    M = np.zeros((4, 4), float)
    for i in range(1, 5):
        for j in range(1, 5):
            M[i - 1, j - 1] = w[(av == i) & (bv == j)].sum()
    tot = M.sum()
    row, col = M.sum(1), M.sum(0)
    oa = np.trace(M) / tot
    pe = float((row * col).sum() / tot ** 2)
    kappa = (oa - pe) / (1 - pe) if pe < 1 else float("nan")
    per = {}
    for i, cl in enumerate((1, 2, 3, 4)):
        per[str(cl)] = {
            "share_a": round(float(row[i] / tot), 4),
            "share_b": round(float(col[i] / tot), 4),
            "agreement_share_of_a": round(float(M[i, i] / row[i]), 4) if row[i] else None,
            "agreement_share_of_b": round(float(M[i, i] / col[i]), 4) if col[i] else None,
            "both_share": round(float(M[i, i] / tot), 4),
        }
    return {
        "pixel_agreement_weighted": round(float(oa), 4),
        "kappa_weighted": round(float(kappa), 4),
        "n_pixels": int(mask.sum()),
        "matrix_weighted_share": [[round(float(x / tot), 5) for x in r] for r in M],
        "per_class": per,
    }


def disagreement_cat(a, b):
    """0 agree, 1 bare-veg, 2 built-related, 3 water-related, 4 other."""
    a = a.astype(int)
    b = b.astype(int)
    cat = np.full(a.shape, 4, np.uint8)
    cat[a == b] = 0
    dis = a != b
    cat[dis & ((a == 3) | (b == 3))] = 2
    cat[dis & ((a == 4) | (b == 4))] = 3
    cat[dis & (((a == 1) & (b == 2)) | ((a == 2) & (b == 1)))] = 1
    return cat


def cat_name(k):
    return {0: "agree", 1: "bare-veg", 2: "built-related", 3: "water-related",
            4: "other"}[k]


CAT_COLOURS = {1: "#e07b00", 2: "#8e44ad", 3: "#1b9e77", 4: "#d62728"}


def agreement_figure(rasters, mask, name_map, path):
    panels = [("RF2020 vs DW2020", rasters["rf2020"], rasters["dw2020"]),
              ("RF2025 vs DW2025", rasters["rf2025"], rasters["dw2025"]),
              ("RF2020 vs WC2020", rasters["rf2020"], rasters["wc2020"]),
              ("RF2025 vs WC2021 (context)", rasters["rf2025"], rasters["wc2021"])]
    fig, axes = plt.subplots(2, 2, figsize=(11.2, 6.6), constrained_layout=True)
    for ax, (title, a, b) in zip(axes.ravel(), panels):
        cat = disagreement_cat(a, b)
        cat[~mask] = 0
        rgb = np.ones(cat.shape + (3,), float)
        rgb[cat == 0] = [0.90, 0.90, 0.90]
        for k, hexc in CAT_COLOURS.items():
            rgb[cat == k] = [int(hexc[1:3], 16) / 255, int(hexc[3:5], 16) / 255,
                             int(hexc[5:7], 16) / 255]
        rgb[~mask] = 1.0
        ax.imshow(rgb, extent=EXTENT, origin="upper", interpolation="nearest", aspect="auto")
        draw_states(ax)
        dis_frac = float(((cat > 0) & mask).sum() / mask.sum())
        ax.set_title(f"{title}: disagreement {100 * dis_frac:.1f} % of state pixels",
                     fontsize=9)
        ax.set_xticks([])
        ax.set_yticks([])
    handles = [Patch(fc="#e6e6e6", ec="#999", label="agree"),
               Patch(fc=CAT_COLOURS[1], label="bare-veg"),
               Patch(fc=CAT_COLOURS[2], label="built-related"),
               Patch(fc=CAT_COLOURS[3], label="water-related"),
               Patch(fc=CAT_COLOURS[4], label="other")]
    fig.legend(handles=handles, loc="lower center", ncol=5, frameon=False,
               bbox_to_anchor=(0.5, -0.03), fontsize=8)
    fig.suptitle("Pixel agreement between the RF map and global products (display grid, inside the seven states)\n"
                 "agreement is not accuracy; grey = agree, colour = disagreement type",
                 fontsize=10)
    fig.savefig(path)
    plt.close(fig)


def hotspots(a, b, mask, cat, rw, bh, bw, rf20, rf25, block_ok=150):
    H, W = mask.shape
    nbr, nbc = (H + bh - 1) // bh, (W + bw - 1) // bw
    rows = []
    for br in range(nbr):
        r0, r1 = br * bh, min(H, (br + 1) * bh)
        lat = Y1 - (0.5 * (r0 + r1)) / H * (Y1 - Y0)
        for bc in range(nbc):
            c0, c1 = bc * bw, min(W, (bc + 1) * bw)
            lon = X0 + (0.5 * (c0 + c1)) / W * (X1 - X0)
            m = mask[r0:r1, c0:c1]
            n = int(m.sum())
            if n < block_ok:
                continue
            aa = a[r0:r1, c0:c1][m].astype(int)
            bb = b[r0:r1, c0:c1][m].astype(int)
            dis = aa != bb
            cc = cat[r0:r1, c0:c1][m]
            frac_dis = float(dis.mean())
            cats = {cat_name(k): round(float((cc == k).sum() / n), 4) for k in (1, 2, 3, 4)}
            dom = max((k for k in (1, 2, 3, 4)), key=lambda k: (cc == k).sum())
            r20 = rf20[r0:r1, c0:c1][m].astype(int)
            r25 = rf25[r0:r1, c0:c1][m].astype(int)
            b2v = float(((r20 == 1) & (r25 == 2)).mean())
            v2b = float(((r20 == 2) & (r25 == 1)).mean())
            rows.append({
                "lat": round(float(lat), 3), "lon": round(float(lon), 3),
                "state": state_of(lon, lat), "n_pixels": n,
                "disagreement_frac": round(frac_dis, 4),
                "dominant_type": cat_name(dom),
                "dominant_type_share": round(float((cc == dom).sum() / max(1, dis.sum())), 4),
                "share_bare_veg": cats["bare-veg"],
                "share_built": cats["built-related"],
                "share_water": cats["water-related"],
                "share_other": cats["other"],
                "rf_bare_to_veg_share": round(b2v, 4),
                "rf_veg_to_bare_share": round(v2b, 4),
            })
    rows.sort(key=lambda r: -r["disagreement_frac"])
    return rows


def main():
    rf20 = np.load(P4_DATA / "class_2020.npy")
    rf25 = np.load(P4_DATA / "class_2025.npy")
    z = np.load(DATA / "_product_rasters.npz")
    rasters = {"rf2020": rf20, "rf2025": rf25,
               "dw2020": z["dw2020"], "dw2025": z["dw2025"],
               "wc2020": z["wc2020"], "wc2021": z["wc2021"]}
    shape = rf20.shape
    for k in list(rasters):
        if rasters[k].shape != shape:
            from PIL import Image
            arr = np.asarray(Image.fromarray(rasters[k]).resize((shape[1], shape[0]),
                                                                Image.NEAREST))
            rasters[k] = arr
    mask = states_mask(shape)
    rw = row_lat_weights(shape)
    out = {"query": "57_disagreement",
           "note": ("display-grid pixel comparison inside the seven states, "
                    "cos-latitude weighted; probability-sample estimates in "
                    "_product_comparison.json are authoritative; agreement is "
                    "not accuracy"),
           "pairs": {}, "hotspots": {}, "hotspot_correlations": {}}

    pairs = [
        ("RF2020_vs_DW2020", "rf2020", "dw2020"),
        ("RF2025_vs_DW2025", "rf2025", "dw2025"),
        ("RF2020_vs_WC2020", "rf2020", "wc2020"),
        ("RF2025_vs_WC2021", "rf2025", "wc2021"),
        ("RF2020_vs_WC2021", "rf2020", "wc2021"),
        ("DW2020_vs_WC2020", "dw2020", "wc2020"),
        ("DW2025_vs_WC2021", "dw2025", "wc2021"),
        ("RF2020_vs_RF2025", "rf2020", "rf2025"),
        ("DW2020_vs_DW2025", "dw2020", "dw2025"),
        ("WC2020_vs_WC2021", "wc2020", "wc2021"),
    ]
    pair_csv = []
    class_csv = []
    for name, ka, kb in pairs:
        met = weighted_metrics(rasters[ka], rasters[kb], mask, rw)
        out["pairs"][name] = met
        pair_csv.append({"pair": name, **{k: met[k] for k in
                                          ("pixel_agreement_weighted", "kappa_weighted", "n_pixels")}})
        for c in ("1", "2", "3", "4"):
            class_csv.append({"pair": name, "class": CLASS4_LONG[int(c)], **met["per_class"][c]})
        print(f"{name:22} weighted pixel agreement {met['pixel_agreement_weighted']:.3f} "
              f"kappa {met['kappa_weighted']:.3f}", flush=True)
    with open(COMP / "agreement_pairs.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(pair_csv[0].keys()))
        w.writeheader()
        w.writerows(pair_csv)
    with open(COMP / "agreement_class.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(class_csv[0].keys()))
        w.writeheader()
        w.writerows(class_csv)

    agreement_figure(rasters, mask, {}, FIGS / "fig_product_agreement_maps.png")

    # hotspot grid ~0.25 degree
    bh = int(round(0.25 / (Y1 - Y0) * shape[0]))
    bw = int(round(0.25 / (X1 - X0) * shape[1]))
    print("block pixels", bh, bw, flush=True)
    hs = {}
    for name, ka, kb in (("RF_vs_DW_2025", "rf2025", "dw2025"),
                         ("RF_vs_DW_2020", "rf2020", "dw2020"),
                         ("RF_vs_WC_2020", "rf2020", "wc2020")):
        a, b = rasters[ka], rasters[kb]
        cat = disagreement_cat(a, b)
        rows = hotspots(a, b, mask, cat, rw, bh, bw, rasters["rf2020"], rasters["rf2025"])
        hs[name] = rows
        out["hotspots"][name] = {
            "n_blocks": len(rows),
            "threshold_top10_frac": round(float(np.percentile(
                [r["disagreement_frac"] for r in rows], 90)), 4),
            "top20": rows[:20],
            "dominant_types_top20": {t: sum(1 for r in rows[:20]
                                            if r["dominant_type"] == t)
                                     for t in ("bare-veg", "built-related",
                                               "water-related", "other")},
        }
        with open(DIS / f"hotspots_{name.lower()}.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(f"{name}: {len(rows)} blocks; top10 threshold "
              f"{out['hotspots'][name]['threshold_top10_frac']:.3f}; top block "
              f"{rows[0]['disagreement_frac']:.3f} at {rows[0]['lat']},{rows[0]['lon']} "
              f"({rows[0]['state']})", flush=True)

    # correlation of block disagreement with RF bare->veg transition share
    def spearman(x, y):
        x = np.asarray(x, float)
        y = np.asarray(y, float)
        rx = np.argsort(np.argsort(x)).astype(float)
        ry = np.argsort(np.argsort(y)).astype(float)
        return float(np.corrcoef(rx, ry)[0, 1])

    for name in hs:
        rows = hs[name]
        out["hotspot_correlations"][name] = {
            "spearman_disagreement_vs_rf_bare_to_veg":
                round(spearman([r["disagreement_frac"] for r in rows],
                               [r["rf_bare_to_veg_share"] for r in rows]), 3),
            "spearman_disagreement_vs_rf_veg_to_bare":
                round(spearman([r["disagreement_frac"] for r in rows],
                               [r["rf_veg_to_bare_share"] for r in rows]), 3),
        }

    # hotspot figure: disagreement fraction RF vs DW 2025, plus top blocks marked
    H, W = shape
    nbr, nbc = (H + bh - 1) // bh, (W + bw - 1) // bw
    grid = np.full((nbr, nbc), np.nan)
    for r in hs["RF_vs_DW_2025"]:
        br = int((Y1 - r["lat"]) / (Y1 - Y0) * H / bh)
        bc = int((r["lon"] - X0) / (X1 - X0) * W / bw)
        if 0 <= br < nbr and 0 <= bc < nbc:
            grid[br, bc] = r["disagreement_frac"]
    fig, ax = plt.subplots(figsize=(9.4, 4.9))
    im = ax.imshow(grid, extent=EXTENT, origin="upper", cmap="magma",
                   vmin=0, vmax=max(0.2, float(np.nanpercentile(grid, 98))),
                   interpolation="nearest", aspect="auto")
    draw_states(ax, color="#222222", lw=0.5)
    top = hs["RF_vs_DW_2025"][:15]
    ax.scatter([r["lon"] for r in top], [r["lat"] for r in top], s=26, facecolors="none",
               edgecolors="#00e5ff", linewidths=1.1, zorder=6,
               label="15 highest-disagreement blocks")
    cb = fig.colorbar(im, ax=ax, shrink=0.8, pad=0.01)
    cb.set_label("RF vs DW 2025 pixel disagreement fraction")
    ax.set_title("Disagreement hotspots: RF 2025 vs Dynamic World 2025 (0.25 degree blocks, inside states)\n"
                 "display-grid comparison; circles mark the 15 highest-disagreement blocks", fontsize=9)
    ax.legend(loc="lower right", fontsize=7, framealpha=0.9)
    fig.savefig(FIGS / "fig_disagreement_hotspots.png")
    plt.close(fig)

    jsave(OUT, out)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
