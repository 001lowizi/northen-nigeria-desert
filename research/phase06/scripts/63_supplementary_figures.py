"""
Phase 06 - supplementary figures (local only, no Earth Engine).

  supplementary/fig_S1_independent_confusion.png/.pdf
      Design-weighted confusion matrices, 2020 and 2025 (rows = RF map class,
      columns = independent visual reference), with km2, row %, sample counts
      and marginal user's / producer's accuracy.
  supplementary/fig_S2_product_agreement_maps.png/.pdf
      Pixel agreement/disagreement type between RF, Dynamic World and ESA
      WorldCover on the display grid (same rasters as Phase 05 script 57).
"""

import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch, Rectangle
import matplotlib.patheffects as pe
import numpy as np

from p06_common import (BBOX, DATA, FIGS, P4_DATA, P5_DATA, PUB_PALETTE,
                        PUB_PALETTE_DARK, SUPP, add_north_arrow, add_scalebar, all_rings,
                        load_json, load_states, state_label_points, states_mask, style_rc)

style_rc()
plt.rcParams.update({
    "font.size": 8,
    "xtick.labelsize": 7.4,
    "ytick.labelsize": 7.4,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.04,
})

CLASSES = [1, 2, 3, 4]
CLABEL = {1: "Bare land", 2: "Vegetation", 3: "Built-up", 4: "Water"}
CPAL = PUB_PALETTE
CPAL_DARK = PUB_PALETTE_DARK
X0, Y0, X1, Y1 = BBOX
P4 = P4_DATA
P5D = P5_DATA


def savefig(fig, stem):
    png = SUPP / f"{stem}.png"
    pdf = SUPP / f"{stem}.pdf"
    fig.savefig(png, dpi=300)
    fig.savefig(pdf)
    plt.close(fig)
    print("wrote", png.name, pdf.name, flush=True)


# ============================================================ S1 confusion
def fig_confusion():
    acc = load_json(P5D / "_accuracy.json")
    fig = plt.figure(figsize=(7.2, 4.1))
    shade = LinearSegmentedColormap.from_list("rowshare", ["#ffffff", "#f6e7cf", "#d9a441"])
    box_w_in = 2.08
    box_h = box_w_in / 4.1
    bottom = 0.25
    lefts = {"2020": 0.105, "2025": 0.575}

    for year, letter in zip(("2020", "2025"), ("a", "b")):
        m = acc["years"][year]
        M = np.asarray(m["weighted_matrix_km2"], float)
        N = np.asarray(m["count_matrix"], float)
        row_tot = M.sum(1)
        col_tot = M.sum(0)
        row_share = M / row_tot[:, None] * 100.0
        diag = np.diag(M)
        ua = diag / row_tot
        pa = diag / col_tot
        left = lefts[year]
        ax = fig.add_axes([left, bottom, box_w_in / 7.2, box_h])
        ax.set_xlim(0, 4)
        ax.set_ylim(0, 4)
        ax.set_aspect("equal")
        ax.axis("off")

        for i in range(4):
            for j in range(4):
                pct = row_share[i, j]
                y = 3 - i
                ax.add_patch(Rectangle((j, y), 1, 1,
                                       facecolor=shade(min(pct, 100.0) / 100.0),
                                       edgecolor="white", lw=1.2, zorder=1))
                is_diag = i == j
                ax.add_patch(Rectangle((j, y), 1, 1, fill=False,
                                       edgecolor="#1a1a1a" if is_diag else "#cccccc",
                                       lw=1.3 if is_diag else 0.5, zorder=3))
                if pct >= 0.05:
                    ax.text(j + 0.5, y + 0.62, f"{pct:.1f} %", ha="center", va="center",
                            fontsize=7.2, fontweight="bold" if is_diag else "normal",
                            color="#1a1a1a", zorder=4)
                    ax.text(j + 0.5, y + 0.30, f"{M[i, j]:,.0f} km\u00b2", ha="center",
                            va="center", fontsize=5.3, color="#3a3a3a", zorder=4)

        # row labels with swatch, coloured in the class dark tone (outside axes)
        for i, k in enumerate(CLASSES):
            y = 3 - i + 0.5
            ax.add_patch(Rectangle((-0.32, y - 0.11), 0.16, 0.22, facecolor=CPAL[k],
                                   edgecolor="#333333", lw=0.5, clip_on=False, zorder=5))
            ax.text(-0.42, y + 0.10, CLABEL[k], ha="right", va="center", fontsize=6.6,
                    color="#1a1a1a", clip_on=False)
            ax.text(-0.42, y - 0.16, f"n = {N[i].sum():.0f}", ha="right", va="center",
                    fontsize=5.4, color="#555555", clip_on=False)
        # column labels (coloured names)
        for j, k in enumerate(CLASSES):
            ax.text(j + 0.5, -0.30, CLABEL[k], ha="center", va="center", fontsize=6.6,
                    color="#1a1a1a", clip_on=False)
            ax.add_patch(Rectangle((j + 0.5 - 0.13, -0.62), 0.26, 0.14, facecolor=CPAL[k],
                                   edgecolor="#333333", lw=0.5, clip_on=False, zorder=5))
        # margins: UA on the right, PA along the bottom
        for i in range(4):
            ax.text(4.10, 3 - i + 0.5, f"{ua[i]:.2f}", ha="left", va="center", fontsize=7.2,
                    color=CPAL_DARK[i + 1], fontweight="bold", clip_on=False)
        for j in range(4):
            ax.text(j + 0.5, -0.02, f"{pa[j]:.2f}", ha="center", va="top", fontsize=7.0,
                    color=CPAL_DARK[j + 1], fontweight="bold", clip_on=False)
        ax.text(4.10, 4.16, "UA", ha="left", va="bottom", fontsize=6.6, color="#333333",
                fontweight="bold", clip_on=False)
        ax.text(-0.10, 4.16, "% of map-class row", ha="left", va="bottom", fontsize=5.7,
                color="#555555", style="italic", clip_on=False)
        ax.text(-0.10, -0.02, "PA", ha="right", va="top", fontsize=6.6, color="#333333",
                fontweight="bold", clip_on=False)
        fig.text(left + 0.0, 0.87,
                 f"({letter}) {year}  \u00b7  OA {100 * m['oa']:.1f} %, "
                 f"\u03ba {m['kappa']:.2f}  (n = {m['n_used']}/{m['n_sampled']})",
                 ha="left", va="bottom", fontsize=8.3, fontweight="bold", color="#1a1a1a")

    fig.text(0.5, 0.015,
             "Rows: RF map class (row % in bold; design-weighted area below; n = sampled points). "
             "Columns: blind visual reference.\nUA = user\u2019s accuracy (diagonal / map-class row); "
             "PA = producer\u2019s accuracy (diagonal / reference-class column). "
             "95 % intervals are in Table 2.",
             ha="center", va="bottom", fontsize=6.0, color="#333333")
    savefig(fig, "fig_S1_independent_confusion")


# ============================================================ S2 agreement maps
def disagreement_cat(a, b):
    a = a.astype(int)
    b = b.astype(int)
    cat = np.full(a.shape, 4, np.uint8)
    cat[a == b] = 0
    dis = a != b
    cat[dis & ((a == 3) | (b == 3))] = 2
    cat[dis & ((a == 4) | (b == 4))] = 3
    cat[dis & (((a == 1) & (b == 2)) | ((a == 2) & (b == 1)))] = 1
    return cat


CAT_COL = {0: "#e9e6e0", 1: "#7fae6b", 2: "#a63d2f", 3: "#3f8fc0", 4: "#8c7aa8"}


def fig_agreement():
    rf20 = np.load(P4 / "class_2020.npy")
    rf25 = np.load(P4 / "class_2025.npy")
    z = np.load(P5D / "_product_rasters.npz")
    rasters = {"rf2020": rf20, "rf2025": rf25,
               "dw2020": z["dw2020"], "dw2025": z["dw2025"],
               "wc2020": z["wc2020"], "wc2021": z["wc2021"]}
    shape = rf20.shape
    from PIL import Image
    for k in list(rasters):
        if rasters[k].shape != shape:
            rasters[k] = np.asarray(Image.fromarray(rasters[k]).resize(
                (shape[1], shape[0]), Image.NEAREST))
    mask = states_mask(shape)
    states = load_states()
    pts = state_label_points()

    panels = [
        ("RF 2020 vs DW 2020", "rf2020", "dw2020"),
        ("RF 2025 vs DW 2025", "rf2025", "dw2025"),
        ("RF 2020 vs WC 2020", "rf2020", "wc2020"),
        ("RF 2025 vs WC 2021 (context only)", "rf2025", "wc2021"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 4.55))
    fig.subplots_adjust(left=0.015, right=0.985, top=0.93, bottom=0.135, wspace=0.06, hspace=0.14)
    asp = 1.0 / math.cos(math.radians(12.0))
    for idx, (ax, (title, ka, kb)) in enumerate(zip(axes.ravel(), panels)):
        cat = disagreement_cat(rasters[ka], rasters[kb])
        cat[~mask] = 0
        rgb = np.ones(cat.shape + (3,), float)
        for k, hexc in CAT_COL.items():
            rgb[cat == k] = [int(hexc[1:3], 16) / 255, int(hexc[3:5], 16) / 255,
                             int(hexc[5:7], 16) / 255]
        rgb[~mask] = 1.0
        ax.imshow(rgb, extent=[X0, X1, Y0, Y1], origin="upper", interpolation="nearest",
                  aspect=asp, zorder=1)
        for f in states["features"]:
            for ring in all_rings(f["geometry"]):
                r = np.asarray(ring, float)
                ax.plot(r[:, 0], r[:, 1], color="#3a3a3a", lw=0.5, zorder=4)
        dis_frac = float(((cat > 0) & mask).sum() / mask.sum())
        if idx in (0, 1):
            for name, (lon, lat) in pts.items():
                t = ax.text(lon, lat, name, ha="center", va="center", fontsize=6.2,
                            color="#222222", zorder=6)
                t.set_path_effects([pe.withStroke(linewidth=2.0, foreground="white", alpha=0.8)])
        ax.text(0.012, 0.965, f"({chr(97 + idx)}) {title}", transform=ax.transAxes,
                ha="left", va="top", fontsize=7.8, fontweight="bold", color="#111111", zorder=20,
                bbox=dict(boxstyle="square,pad=0.20", fc="white", ec="none", alpha=0.86))
        ax.text(0.012, 0.03,
                f"disagreement {100 * dis_frac:.1f} % of state pixels",
                transform=ax.transAxes, ha="left", va="bottom", fontsize=6.4, color="#222222",
                zorder=20, bbox=dict(boxstyle="square,pad=0.16", fc="white", ec="none", alpha=0.82))
        add_north_arrow(ax, loc=(0.973, 0.75), size=0.10, fontsize=6.8)
        add_scalebar(ax, 10.5, length_km=200, loc=(0.79, 0.08), fontsize=5.8, segments=2,
                     box=True)
        ax.set_xlim(X0, X1)
        ax.set_ylim(Y0, Y1)
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_edgecolor("#666666")
            s.set_linewidth(0.6)

    handles = [Patch(fc=CAT_COL[0], ec="#999999", label="agree"),
               Patch(fc=CAT_COL[1], label="bare\u2013vegetation mismatch"),
               Patch(fc=CAT_COL[2], label="built-up-related"),
               Patch(fc=CAT_COL[3], label="water-related"),
               Patch(fc=CAT_COL[4], label="other")]
    fig.legend(handles=handles, loc="lower center", ncol=5, frameon=False,
               bbox_to_anchor=(0.5, 0.035), fontsize=6.5, handlelength=1.1,
               columnspacing=0.9, handletextpad=0.4)
    fig.text(0.5, 0.005,
             "Display-grid pixel comparison inside the seven states (cos-latitude weighted). "
             "Agreement is not accuracy; no WorldCover 2025 product exists, so RF 2025 is shown "
             "against WC 2021 for context only.",
             ha="center", va="bottom", fontsize=5.9, color="#333333")
    savefig(fig, "fig_S2_product_agreement_maps")


if __name__ == "__main__":
    fig_confusion()
    fig_agreement()
