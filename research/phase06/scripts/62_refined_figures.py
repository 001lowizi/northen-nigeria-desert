"""
Phase 06 - Task 3: refined publication figures (local only, no Earth Engine).

Draws from saved Phase 04/05 statistics only:
  figures/fig02_independent_accuracy.png/.pdf
  figures/fig03_product_comparison.png/.pdf
  figures/fig04_disagreement_hotspots.png/.pdf   (detailed change/disagreement)
  figures/fig05_areas_change.png/.pdf
  figures/fig06_rainfall_vegetation.png/.pdf

Palette: the four classes always use PUB_PALETTE (bare ochre, vegetation green,
built-up terracotta, water blue). Products use neutral non-class colours
(RF charcoal, Dynamic World purple, WorldCover grey).
"""

import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
import matplotlib.patheffects as pe
import numpy as np
import pandas as pd

from p06_common import (BBOX, CLASS_SHORT, DATA, FIGS, P3_DATA, P4_DATA, P5_DATA,
                        PHASE04, PHASE05, PUB_PALETTE, add_north_arrow, add_scalebar,
                        all_rings, load_json, load_states, save_json, state_label_points,
                        states_mask, style_rc)

style_rc()
plt.rcParams.update({
    "font.size": 8,
    "axes.labelsize": 8,
    "xtick.labelsize": 7.2,
    "ytick.labelsize": 7.2,
    "legend.fontsize": 7.2,
    "axes.titlesize": 8.5,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.04,
})

CLASSES = [1, 2, 3, 4]
CLABEL = {1: "Bare land", 2: "Vegetation", 3: "Built-up", 4: "Water"}
CPAL = PUB_PALETTE
PROD_COL = {"RF": "#2f2f2f", "DW": "#6a51a3", "WC": "#8a8a8a"}
YEAR_COL = {"2020": "#9aa8b5", "2025": "#2f2f2f"}
X0, Y0, X1, Y1 = BBOX
EXTENT = [X0, X1, Y0, Y1]


def lighten(hexc, f=0.55):
    h = hexc.lstrip("#")
    r, g, b = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(int(round(c + (255 - c) * f)) for c in (r, g, b))


def savefig(fig, stem):
    png = FIGS / f"{stem}.png"
    pdf = FIGS / f"{stem}.pdf"
    fig.savefig(png, dpi=300)
    fig.savefig(pdf)
    plt.close(fig)
    print("wrote", png.name, pdf.name, flush=True)


def panel_label(ax, letter, x=-0.10, y=1.04):
    ax.text(x, y, f"({letter})", transform=ax.transAxes, fontsize=9.5,
            fontweight="bold", ha="left", va="bottom", color="#111111")


def clean_axes(ax, grid_axis="y"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis=grid_axis, color="#dddddd", lw=0.55, zorder=0)
    ax.set_axisbelow(True)


# ============================================================ Figure 2
def fig_accuracy():
    acc = load_json(P5_DATA / "_accuracy.json")
    fig = plt.figure(figsize=(7.1, 3.15))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.3, 1, 1], wspace=0.30,
                          left=0.075, right=0.985, bottom=0.19, top=0.86)

    # (a) OA and kappa
    ax = fig.add_subplot(gs[0, 0])
    metrics = [("oa", "Overall accuracy"), ("kappa", "\u03ba")]
    x = np.arange(2)
    w = 0.34
    for yi, year in enumerate(("2020", "2025")):
        m = acc["years"][year]
        vals = [m["oa"], m["kappa"]]
        lo = [m["oa"] - m["oa_ci95"][0], m["kappa"] - m["kappa_ci95"][0]]
        hi = [m["oa_ci95"][1] - m["oa"], m["kappa_ci95"][1] - m["kappa"]]
        ax.bar(x + (yi - 0.5) * w, vals, w, yerr=[lo, hi], capsize=2.6,
               color=YEAR_COL[year], edgecolor="none",
               label=year, zorder=3)
        for xi, v, h in zip(x, vals, hi):
            ax.text(xi + (yi - 0.5) * w, v + h + 0.025, f"{v:.2f}",
                    ha="center", va="bottom", fontsize=6.8)
    ax.set_xticks(x)
    ax.set_xticklabels([m[1] for m in metrics])
    ax.set_ylim(0, 1.06)
    ax.set_ylabel("value (0\u20131)")
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 0.89), frameon=False,
              handlelength=0.9, borderaxespad=0.0, labelspacing=0.25)
    clean_axes(ax)
    ch = acc["change"]["oa_change"]
    n0, n5 = acc["years"]["2020"], acc["years"]["2025"]
    ax.text(0.02, 0.99,
            f"n = {n0['n_used']}/{n0['n_sampled']} (2020), {n5['n_used']}/{n5['n_sampled']} (2025)\n"
            f"OA change {100 * ch['change']:+.1f} pts (95 % CI {100 * ch['change_ci95'][0]:+.1f} to {100 * ch['change_ci95'][1]:+.1f})",
            transform=ax.transAxes, va="top", ha="left", fontsize=6.2, color="#333333")
    panel_label(ax, "a", x=-0.24, y=1.02)

    # (b) user's accuracy and (c) producer's accuracy
    for col, key, title, letter in ((1, "ua", "User\u2019s accuracy", "b"),
                                    (2, "pa", "Producer\u2019s accuracy", "c")):
        ax = fig.add_subplot(gs[0, col])
        x = np.arange(4)
        w = 0.36
        for yi, year in enumerate(("2020", "2025")):
            m = acc["years"][year]
            vals, lo, hi = [], [], []
            for k in CLASSES:
                pc = m["per_class"][str(k)]
                v = pc[key]
                ci = pc[f"{key}_ci95"]
                vals.append(v)
                lo.append(max(0.0, v - ci[0]))
                hi.append(max(0.0, ci[1] - v))
            ax.bar(x + (yi - 0.5) * w, vals, w, yerr=[lo, hi], capsize=2.2,
                   color=[lighten(CPAL[k], 0.42) if year == "2020" else CPAL[k] for k in CLASSES],
                   edgecolor=[CPAL[k] for k in CLASSES], linewidth=0.6, zorder=3)
        ax.set_xticks(x)
        ax.set_xticklabels([CLABEL[k] for k in CLASSES], rotation=22, ha="right")
        ax.set_ylim(0, 1.12)
        ax.set_ylabel("accuracy against reference")
        clean_axes(ax)
        ax.set_title(title, fontsize=8.3, pad=4)
        panel_label(ax, letter, x=-0.22, y=1.02)

    # shared year key above panels b and c (class colours carry the class)
    handles = [Patch(facecolor=lighten("#777777", 0.55), edgecolor="#777777", label="2020 (lighter)"),
               Patch(facecolor="#777777", edgecolor="#777777", label="2025 (darker)")]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.655, 1.005),
               ncol=2, frameon=False, fontsize=6.9, handlelength=1.0,
               columnspacing=1.2, handletextpad=0.4, borderaxespad=0.0)

    savefig(fig, "fig02_independent_accuracy")


# ============================================================ Figure 3
def fig_products():
    acc = load_json(P5_DATA / "_accuracy.json")
    comp = load_json(P5_DATA / "_product_comparison.json")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.1, 3.0),
                                   gridspec_kw={"width_ratios": [1.45, 1]})
    fig.subplots_adjust(left=0.075, right=0.985, bottom=0.20, top=0.93, wspace=0.28)

    # (a) accuracy against independent reference
    rows = [
        ("2020", "RF", "RF", PROD_COL["RF"]),
        ("2020", "DW2020", "DW 2020", PROD_COL["DW"]),
        ("2020", "WC2020", "WC 2020", PROD_COL["WC"]),
        ("2025", "RF", "RF", PROD_COL["RF"]),
        ("2025", "DW2025", "DW 2025", PROD_COL["DW"]),
        ("2025", "DW2020", "DW 2020", PROD_COL["DW"]),
        ("2025", "WC2021", "WC 2021\u2020", PROD_COL["WC"]),
    ]
    xs = np.arange(len(rows))
    vals, lo, hi, cols = [], [], [], []
    for year, key, label, col in rows:
        m = acc["products_vs_reference"][year][key]
        vals.append(m["oa"])
        lo.append(m["oa"] - m["oa_ci95"][0])
        hi.append(m["oa_ci95"][1] - m["oa"])
        cols.append(col)
    ax1.bar(xs, vals, 0.66, yerr=[lo, hi], capsize=2.6, color=cols, edgecolor="none", zorder=3)
    for xi, v, h in zip(xs, vals, hi):
        ax1.text(xi, v + h + 0.02, f"{100 * v:.1f}", ha="center", va="bottom", fontsize=6.6)
    ax1.set_xticks(xs)
    ax1.set_xticklabels([r[2] for r in rows], rotation=25, ha="right")
    ax1.set_ylim(0, 1.0)
    ax1.set_ylabel("agreement with independent reference (OA)")
    clean_axes(ax1)
    # evaluation-year brackets
    ax1.axvline(2.5, color="#999999", lw=0.6, ls=":")
    ax1.text(1.0, 0.965, "evaluated on 2020 points", ha="center", va="top", fontsize=7.0, color="#444444")
    ax1.text(4.5, 0.965, "evaluated on 2025 points", ha="center", va="top", fontsize=7.0, color="#444444")
    panel_label(ax1, "a", x=-0.11)

    # (b) agreement is not accuracy
    pairs = [("RF\u2013DW agreement", "RF_vs_DW", "#6a51a3", True),
             ("RF OA (vs reference)", None, "#2f2f2f", False),
             ("DW OA (vs reference)", None, "#b9a7d6", False)]
    x = np.arange(2)
    w = 0.25
    b1 = [comp["pairs"]["RF_vs_DW"]["2020"]["weighted_agreement"],
          comp["pairs"]["RF_vs_DW"]["2025"]["weighted_agreement"]]
    b2 = [acc["products_vs_reference"]["2020"]["RF"]["oa"],
          acc["products_vs_reference"]["2025"]["RF"]["oa"]]
    b3 = [acc["products_vs_reference"]["2020"]["DW2020"]["oa"],
          acc["products_vs_reference"]["2025"]["DW2025"]["oa"]]
    ax2.bar(x - w, b1, w, color="#6a51a3", zorder=3, label="RF\u2013DW weighted agreement")
    ax2.bar(x, b2, w, color="#2f2f2f", zorder=3, label="RF OA vs independent reference")
    ax2.bar(x + w, b3, w, color="#b9a7d6", zorder=3, label="DW OA vs independent reference")
    for xi in range(2):
        for dx, arr in ((-w, b1), (0, b2), (w, b3)):
            ax2.text(xi + dx, arr[xi] + 0.02, f"{100 * arr[xi]:.1f}", ha="center",
                     va="bottom", fontsize=6.4)
    ax2.set_xticks(x)
    ax2.set_xticklabels(["2020", "2025"])
    ax2.set_ylim(0, 1.14)
    ax2.set_ylabel("proportion / OA")
    clean_axes(ax2)
    ax2.legend(loc="upper left", frameon=False, fontsize=6.4, handlelength=1.0,
               borderaxespad=0.1)
    ax2.text(0.5, 0.015, "agreement rises while RF accuracy falls", transform=ax2.transAxes,
             ha="center", va="bottom", fontsize=6.7, color="#5a340d", style="italic", zorder=8,
             bbox=dict(boxstyle="square,pad=0.18", fc="white", ec="none", alpha=0.82))
    panel_label(ax2, "b", x=-0.16)

    savefig(fig, "fig03_product_comparison")


# ============================================================ Figure 4
def load_hotspot_csv(name):
    return pd.read_csv(PHASE05 / "disagreement" / name)


def fig_disagreement():
    dis = load_json(P5_DATA / "_disagreement.json")
    labels = load_json(P5_DATA / "_reference_labels.json")
    states = load_states()
    pts = state_label_points()

    fig = plt.figure(figsize=(7.2, 10.3))
    gs = fig.add_gridspec(4, 2, height_ratios=[1, 1, 1, 1.35], hspace=0.26, wspace=0.44,
                          left=0.14, right=0.94, bottom=0.065, top=0.985)
    maps = [
        ("RF 2025 vs DW 2025", "hotspots_rf_vs_dw_2025.csv",
         "RF_vs_DW_2025", "top-20 blocks: 19 bare\u2013vegetation, 1 water-related"),
        ("RF 2020 vs DW 2020", "hotspots_rf_vs_dw_2020.csv",
         "RF_vs_DW_2020", "top-20 blocks: 15 bare\u2013vegetation, 5 water-related"),
        ("RF 2020 vs WC 2020", "hotspots_rf_vs_wc_2020.csv",
         "RF_vs_WC_2020", "top-20 blocks: 20 bare\u2013vegetation"),
    ]
    cmap = LinearSegmentedColormap.from_list(
        "disagree", ["#fff7ec", "#fdd49e", "#fdbb84", "#fc8d59", "#d7301f", "#7f0000"])
    vmax = 0.95
    for i, (title, csvname, key, subt) in enumerate(maps):
        ax = fig.add_subplot(gs[i, :])
        df = load_hotspot_csv(csvname)
        lats = np.sort(df["lat"].unique())
        lons = np.sort(df["lon"].unique())
        grid = np.full((len(lats), len(lons)), np.nan)
        lat_idx = {v: j for j, v in enumerate(lats)}
        lon_idx = {v: j for j, v in enumerate(lons)}
        for _, r in df.iterrows():
            grid[lat_idx[r["lat"]], lon_idx[r["lon"]]] = r["disagreement_frac"]
        dlat = float(np.median(np.diff(lats)))
        dlon = float(np.median(np.diff(lons)))
        ax.imshow(grid, origin="lower", cmap=cmap, vmin=0, vmax=vmax, interpolation="nearest",
                  extent=[lons[0] - dlon / 2, lons[-1] + dlon / 2, lats[0] - dlat / 2, lats[-1] + dlat / 2],
                  aspect=1.0 / math.cos(math.radians(12.0)), zorder=1)
        for f in states["features"]:
            for ring in all_rings(f["geometry"]):
                r = np.asarray(ring, float)
                ax.plot(r[:, 0], r[:, 1], color="#333333", lw=0.55, zorder=4)
        if i == 0:
            for name, (lon, lat) in pts.items():
                t = ax.text(lon, lat, name, ha="center", va="center", fontsize=6.4,
                            color="#222222", zorder=6)
                t.set_path_effects([pe.withStroke(linewidth=2.2, foreground="white", alpha=0.8)])
        # top-20 dominant-type markers
        top20 = dis["hotspots"][key]["top20"]
        for j, r in enumerate(top20):
            dtype = r["dominant_type"]
            marker = "o" if dtype == "bare-veg" else ("^" if dtype == "water-related" else "s")
            col = "#111111" if dtype == "bare-veg" else ("#1f6fb0" if dtype == "water-related" else "#7a4fa0")
            ax.scatter(r["lon"], r["lat"], s=13, marker=marker, facecolors="none",
                       edgecolors=col, linewidths=0.9, zorder=7)
        ax.set_xlim(X0, X1)
        ax.set_ylim(Y0, Y1)
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_edgecolor("#666666")
            s.set_linewidth(0.6)
        # compact north arrow and scale bar (200 km at 10.5 deg N)
        add_north_arrow(ax, loc=(0.972, 0.68), size=0.075, fontsize=7.5)
        add_scalebar(ax, 10.5, length_km=200, loc=(0.82, 0.075), fontsize=6.2,
                     segments=2)
        # title and note inside top-left, with white backdrop
        ax.text(0.008, 0.965, f"({chr(97 + i)}) {title}", transform=ax.transAxes,
                fontsize=8.4, fontweight="bold", ha="left", va="top", color="#111111", zorder=20,
                bbox=dict(boxstyle="square,pad=0.22", fc="white", ec="none", alpha=0.86))
        ax.text(0.008, 0.035,
                subt + f"  \u00b7  Spearman \u03c1 vs RF bare\u2192veg share = {dis['hotspot_correlations'][key]['spearman_disagreement_vs_rf_bare_to_veg']:.2f}",
                transform=ax.transAxes, fontsize=6.3, ha="left", va="bottom", color="#222222", zorder=20,
                bbox=dict(boxstyle="square,pad=0.20", fc="white", ec="none", alpha=0.82))
    # colorbar for the three maps, placed to the right of the last map
    cax = fig.add_axes([0.955, 0.455, 0.010, 0.245])
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(0, vmax))
    cb = fig.colorbar(sm, cax=cax)
    cb.set_label("disagreement fraction of block", fontsize=6.6, labelpad=2)
    cb.ax.tick_params(labelsize=6.0, length=2)

    # (d) reference reading of transition-zone sample points
    ax = fig.add_subplot(gs[3, 0])
    # counts from disagreement_analysis.md section 4 (Phase 05 reference labels)
    groups = [
        ("RF bare\u2192veg pixels\n2020 reference labels (n=60)", [42, 11, 6, 1]),
        ("RF bare\u2192veg pixels\n2025 reference labels (n=76)", [55, 12, 9, 0]),
        ("2020 RF-bare points\npixel flips bare\u2192veg (n=69)", [53, 14, 0, 0]),
        ("2020 RF-bare points\npixel stays bare (n=35)", [29, 6, 0, 0]),
    ]
    y = np.arange(len(groups))[::-1]
    left = np.zeros(len(groups))
    for ci, k in enumerate(CLASSES):
        vals = np.array([g[1][ci] / sum(g[1]) * 100 for g in groups])
        ax.barh(y, vals, left=left, height=0.62, color=CPAL[k], edgecolor="white", lw=0.5, zorder=3)
        for yi, v, l in zip(y, vals, left):
            if v >= 8:
                ax.text(l + v / 2, yi, f"{v:.0f} %", ha="center", va="center", fontsize=6.4,
                        color="white" if k == 3 else "#1a1a1a")
        left += vals
    ax.set_yticks(y)
    ax.set_yticklabels([g[0] for g in groups], fontsize=6.2)
    ax.set_xlim(0, 100)
    ax.set_xlabel("share of sample points (%)")
    clean_axes(ax, grid_axis="x")
    ax.set_title("Reference labels, RF bare\u2013vegetation zones", fontsize=7.9, pad=4)
    handles = [Patch(facecolor=CPAL[k], label=CLABEL[k]) for k in CLASSES]
    ax.legend(handles=handles, ncol=4, loc="upper center", bbox_to_anchor=(0.47, -0.27),
              frameon=False, fontsize=6.2, handlelength=1.0, columnspacing=0.8,
              borderaxespad=0.0, handletextpad=0.35)
    panel_label(ax, "d", x=-0.25, y=1.07)

    # (e) per-state disaggregation of top-20 dominant types
    ax = fig.add_subplot(gs[3, 1])
    rows = []
    for key, short in (("RF_vs_DW_2025", "RF\u2013DW\n2025"), ("RF_vs_DW_2020", "RF\u2013DW\n2020"),
                       ("RF_vs_WC_2020", "RF\u2013WC\n2020")):
        types = [r["dominant_type"] for r in dis["hotspots"][key]["top20"]]
        rows.append((short, types.count("bare-veg"), types.count("water-related"), types.count("built-related")))
    x = np.arange(3)
    bv = [r[1] for r in rows]
    wt = [r[2] for r in rows]
    bl = [r[3] for r in rows]
    ax.bar(x, bv, 0.58, color="#d9d9d9", edgecolor="#555555", lw=0.6, label="bare\u2013vegetation", zorder=3)
    ax.bar(x, wt, 0.58, bottom=bv, color=CPAL[4], edgecolor="white", lw=0.5, label="water-related", zorder=3)
    ax.bar(x, bl, 0.58, bottom=np.array(bv) + np.array(wt), color=CPAL[3], edgecolor="white",
           lw=0.5, label="built-related", zorder=3)
    for xi, (b1, b2, b3) in zip(x, [(r[1], r[2], r[3]) for r in rows]):
        ax.text(xi, b1 + b2 + b3 + 0.5, f"{b1} / {b2} / {b3}", ha="center", va="bottom", fontsize=6.6)
    ax.set_xticks(x)
    ax.set_xticklabels([r[0] for r in rows])
    ax.set_ylim(0, 24)
    ax.set_ylabel("blocks in top 20")
    clean_axes(ax)
    ax.set_title("Dominant type, top-20 blocks", fontsize=7.9, pad=17)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.015), ncol=3, frameon=False,
              fontsize=5.9, handlelength=0.9, columnspacing=0.7, borderaxespad=0.0,
              handletextpad=0.35)
    panel_label(ax, "e", x=-0.24, y=1.07)

    savefig(fig, "fig04_disagreement_hotspots")


# ============================================================ Figure 5
def fig_areas():
    acc = load_json(P5_DATA / "_accuracy.json")
    p4 = load_json(P4_DATA / "_probability_sample.json")
    maps = load_json(P4_DATA / "_fourclass_maps.json")
    comp = load_json(P5_DATA / "_product_comparison.json")
    fig = plt.figure(figsize=(7.1, 5.35))
    gs = fig.add_gridspec(2, 4, height_ratios=[1.0, 1.05], hspace=0.55, wspace=0.50,
                          left=0.085, right=0.985, bottom=0.105, top=0.935)

    # top row: area by class, independent reference vs Phase 04 DW reference
    for i, k in enumerate(CLASSES):
        ax = fig.add_subplot(gs[0, i])
        x = np.arange(2)
        w = 0.34
        vals_i, lo_i, hi_i, vals_d, lo_d, hi_d = [], [], [], [], [], []
        for year in ("2020", "2025"):
            m = acc["years"][year]
            v = m["ref_area_km2"][str(k)]
            ci = m["per_class"][str(k)]["ref_area_ci95_km2"]
            vals_i.append(v); lo_i.append(v - ci[0]); hi_i.append(ci[1] - v)
            e = p4["estimates"][year]
            vd = e["area_km2"][str(k)]
            cd = e["area_ci_km2"][str(k)]
            vals_d.append(vd); lo_d.append(max(0, vd - cd[0])); hi_d.append(max(0, cd[1] - vd))
        ax.bar(x - w / 2, vals_i, w, yerr=[lo_i, hi_i], capsize=2.2, color=CPAL[k],
               edgecolor="none", zorder=3, label="Independent reference")
        ax.bar(x + w / 2, vals_d, w, yerr=[lo_d, hi_d], capsize=2.2, color=lighten(CPAL[k], 0.55),
               edgecolor=CPAL[k], linewidth=0.6, zorder=3, label="Phase 04 DW reference")
        ax.set_xticks(x)
        ax.set_xticklabels(["2020", "2025"])
        ax.set_title(CLABEL[k], fontsize=8.4, color="#111111")
        top = max(v + h for v, h in zip(vals_i, hi_i))
        top = max(top, max(v + h for v, h in zip(vals_d, hi_d)))
        ax.set_ylim(0, top * (1.38 if i == 0 else 1.12))
        ax.ticklabel_format(axis="y", style="plain")
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"{v / 1000:.0f}k"))
        if i == 0:
            ax.set_ylabel("area (thousand km\u00b2)")
        clean_axes(ax)
        if i == 0:
            ax.legend(loc="upper left", frameon=False, fontsize=6.0, handlelength=1.0,
                      borderaxespad=0.1, labelspacing=0.25)
            panel_label(ax, "a", x=-0.32)
        else:
            ax.tick_params(axis="y", labelsize=6.6)

    # bottom-left: change 2025-2020 with 95 % CI (independent vs DW reference)
    ax = fig.add_subplot(gs[1, 0:2])
    y = np.arange(4)[::-1]
    h = 0.32
    for yi, k in zip(y, CLASSES):
        c = acc["change"][str(k)]
        ax.errorbar(c["change_km2"], yi + h / 2,
                    xerr=[[c["change_km2"] - c["change_ci95_km2"][0]],
                          [c["change_ci95_km2"][1] - c["change_km2"]]],
                    fmt="o", color=CPAL[k], ecolor=CPAL[k], elinewidth=1.4, capsize=2.5,
                    markersize=5.5, zorder=5)
        e20, e25 = p4["estimates"]["2020"], p4["estimates"]["2025"]
        dc = e25["area_km2"][str(k)] - e20["area_km2"][str(k)]
        lo = e20["area_ci_km2"][str(k)]
        hi = e25["area_ci_km2"][str(k)]
        # Phase 04 change CI from _change_assessment.json if present, else quadrature of yearly CIs
        ch4 = load_json(P4_DATA / "_change_assessment.json")["design_based_change"][str(k)]
        dci = ch4["delta_ci95"]
        ax.errorbar(dc, yi - h / 2, xerr=[[dc - dci[0]], [dci[1] - dc]],
                    fmt="s", mfc="white", mec=CPAL[k], ecolor=CPAL[k], elinewidth=1.1,
                    capsize=2.3, markersize=5.0, mew=1.1, zorder=4)
        ax.text(c["change_ci95_km2"][1] + 1300, yi + h / 2, f"{c['change_km2']:+,.0f}",
                fontsize=6.3, va="center", color="#111111")
    ax.axvline(0, color="#444444", lw=0.8, ls="--", zorder=1)
    ax.set_yticks(y)
    ax.set_yticklabels([CLABEL[k] for k in CLASSES], fontsize=7.2)
    ax.set_xlim(-60000, 68000)
    ax.set_ylim(-0.65, 4.2)
    ax.set_xlabel("change 2025 \u2212 2020 (km\u00b2), 95 % CI")
    clean_axes(ax, grid_axis="x")
    ax.set_title("Change 2025\u22122020: all CIs cross zero", fontsize=7.7, pad=4, loc="left")
    handles = [Line2D([0], [0], marker="o", color="#555555", lw=1.4, markersize=5, label="Independent reference"),
               Line2D([0], [0], marker="s", markerfacecolor="white", markeredgecolor="#555555",
                      color="#555555", lw=1.1, markersize=5, label="Phase 04 DW reference")]
    ax.legend(handles=handles, loc="upper left", frameon=False, fontsize=6.2, handlelength=1.8,
              borderaxespad=0.1, labelspacing=0.25)
    panel_label(ax, "b", x=-0.24)

    # bottom-right: 2025 bare land by source (legend dependence), log x
    ax = fig.add_subplot(gs[1, 2:4])
    sources = [
        ("WC 2021", comp["area_estimates"]["2025"]["WC21"]["area_km2"]["1"],
         comp["area_estimates"]["2025"]["WC21"]["ci95_km2"]["1"], PROD_COL["WC"], "o"),
        ("DW 2025", comp["area_estimates"]["2025"]["DW25"]["area_km2"]["1"],
         comp["area_estimates"]["2025"]["DW25"]["ci95_km2"]["1"], PROD_COL["DW"], "o"),
        ("RF map", maps["years"]["2025"]["areas_km2"]["1"], None, PROD_COL["RF"], "s"),
        ("Independent\nreference", acc["change"]["1"]["ref_area_2025_km2"],
         acc["years"]["2025"]["per_class"]["1"]["ref_area_ci95_km2"], CPAL[1], "D"),
    ]
    y = np.arange(len(sources))[::-1]
    for yi, (name, v, ci, col, mk) in zip(y, sources):
        if ci is not None:
            ax.plot([ci[0], ci[1]], [yi, yi], color=col, lw=1.3, zorder=3)
        fc = "white" if name == "RF map" else col
        ax.plot(v, yi, marker=mk, color=col, markerfacecolor=fc, markersize=6.0, mew=1.2, zorder=4)
        ax.text(v * 1.20 if v > 5000 else v * 1.50, yi, f"{v:,.0f}", va="center", ha="left",
                fontsize=6.6, color="#111111")
    ax.set_xscale("log")
    ax.set_xlim(1200, 900000)
    ax.set_yticks(y)
    ax.set_yticklabels([s[0] for s in sources], fontsize=6.6)
    ax.set_xlabel("bare land in 2025 (km\u00b2, log scale)")
    clean_axes(ax, grid_axis="x")
    ax.set_title("Bare land in 2025 by source", fontsize=7.9, pad=4)
    panel_label(ax, "c", x=-0.30)

    savefig(fig, "fig05_areas_change")


# ============================================================ Figure 6
def fig_rainfall():
    rv = load_json(P4_DATA / "_rainfall_vegetation.json")
    years = rv["years"]
    rain = rv["wet_rainfall_mm"]
    ndvi = rv["temporal"]["NDVI"]["values"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.1, 2.85),
                                   gridspec_kw={"width_ratios": [1.1, 1]})
    fig.subplots_adjust(left=0.085, right=0.985, bottom=0.16, top=0.93, wspace=0.30)

    # (a) study-area six-year scatter
    x = np.array(rain, float)
    y = np.array(ndvi, float)
    slope, intercept = np.polyfit(x, y, 1)
    xx = np.linspace(x.min() - 12, x.max() + 12, 50)
    ax1.plot(xx, intercept + slope * xx, color="#7a7a7a", lw=1.1, zorder=2)
    ax1.scatter(x, y, s=34, color="#3d6b35", edgecolor="white", linewidth=0.6, zorder=4)
    offsets = {2020: (6, -10), 2021: (-4, 8), 2022: (6, -10), 2023: (-8, 8),
               2024: (6, 4), 2025: (-10, 8)}
    for yr, xi, yi in zip(years, x, y):
        dx, dy = offsets[int(yr)]
        ax1.annotate(str(yr), (xi, yi), xytext=(dx, dy), textcoords="offset points",
                     fontsize=6.6, color="#222222")
    t = rv["temporal"]["NDVI"]
    ax1.text(0.03, 0.97,
             f"n = 6 years; Pearson r = {t['pearson_r']:+.2f}\n"
             f"Fisher 95 % CI {t['fisher_ci95'][0]:+.2f} to {t['fisher_ci95'][1]:+.2f}\n"
             f"Spearman \u03c1 = {t['spearman_rho']:+.2f}; leave-one-out\n"
             f"r range {t['leave_one_year_out_range'][0]:+.2f} to {t['leave_one_year_out_range'][1]:+.2f}",
             transform=ax1.transAxes, va="top", ha="left", fontsize=6.5, color="#333333")
    ax1.set_xlabel("wet-season rainfall, Jun\u2013Sep Y (mm)")
    ax1.set_ylabel("dry-season NDVI, Nov Y \u2013 Feb Y+1")
    clean_axes(ax1, grid_axis="both")
    panel_label(ax1, "a", x=-0.14)

    # (b) per-state r with Fisher 95 % CI
    per = rv["state_panel"]["per_state"]
    names = ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]
    rs = [per[n]["r"] for n in names]
    cis = [per[n]["fisher_ci95"] for n in names]
    ypos = np.arange(len(names))[::-1]
    for yi, n, r, ci in zip(ypos, names, rs, cis):
        col = CPAL[2] if r >= 0 else CPAL[3]
        ax2.plot([ci[0], ci[1]], [yi, yi], color=col, lw=1.3, alpha=0.75, zorder=3)
        ax2.plot(r, yi, "o", color=col, markersize=5.2, zorder=4)
        ax2.text(1.04, yi, f"{r:+.2f}  [{ci[0]:+.2f}, {ci[1]:+.2f}]", fontsize=6.0,
                 va="center", ha="left", color="#333333")
    ax2.axvline(0, color="#444444", lw=0.8, ls="--", zorder=1)
    ax2.axvline(rv["state_panel"]["within_state_r"], color="#666666", lw=0.8, ls=":", zorder=1)
    ax2.set_yticks(ypos)
    ax2.set_yticklabels(names, fontsize=7.0)
    ax2.set_xlim(-1.05, 1.05)
    ax2.set_xlabel("Pearson r, dry NDVI vs antecedent wet rainfall")
    clean_axes(ax2, grid_axis="x")
    ax2.set_title("Per-state r (n = 6 each; bars are Fisher 95 % CI)", fontsize=8.0, pad=5)
    ax1.text(0.98, 0.03, "descriptive association; not causal", transform=ax1.transAxes,
             ha="right", va="bottom", fontsize=6.4, color="#5a340d", style="italic")
    panel_label(ax2, "b", x=-0.20)

    savefig(fig, "fig06_rainfall_vegetation")


def main():
    fig_accuracy()
    fig_products()
    fig_disagreement()
    fig_areas()
    fig_rainfall()


if __name__ == "__main__":
    main()
