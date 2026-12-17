"""
Phase 04 - query 50: the required figures.

Ten figures, all drawn from saved data so that nothing here can trigger Earth
Engine work or silently substitute a different number:

  fig_lulc_2020.png / fig_lulc_2025.png   stitched four-class maps
  fig_accuracy_confusion.png              aggregation test + confusion matrices
  fig_class_areas.png                     design-based areas with 95 % intervals
  fig_transition_map.png                  where the map changed, by transition
  fig_bare_change.png                     bare <-> not-bare only
  fig_ndvi_condition_change.png           dry/wet NDVI and EVI change
  fig_rainfall_vegetation.png             the Phase 03 r = +0.84, re-examined
  fig_drainage_water.png                  hydrography vs observed water
  fig_change_hotspots.png                 25 km blocks by changed fraction

Every figure states its own basis in the title or a footer: which year, which
grid, whether it is a map product or an estimate. Figures are not evidence of
anything on their own; they are here so the numbers can be looked at.
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from PIL import Image

from p04_common import (BBOX, CLASS4, CLASS4_LONG, DATA, FIGS, PALETTE4,
                        load_json)

DPI = 180
STATES_GJ = DATA.parent.parent / "analysis" / "data" / "_state_boundaries.geojson"
X0, Y0, X1, Y1 = BBOX
EXTENT = [X0, X1, Y0, Y1]

plt.rcParams.update({
    "figure.dpi": DPI, "savefig.dpi": DPI, "font.size": 9,
    "axes.titlesize": 10, "axes.labelsize": 9, "axes.grid": False,
    "figure.facecolor": "white", "savefig.bbox": "tight",
})

BOUNDS = load_json(STATES_GJ)
MAPS = load_json(DATA / "_fourclass_maps.json")
AGG = load_json(DATA / "_aggregation.json")
SAMPLE = load_json(DATA / "_probability_sample.json")
CHANGE = load_json(DATA / "_change_assessment.json")
RAINVEG = load_json(DATA / "_rainfall_vegetation.json")
HARM = load_json(DATA / "_harmattan.json")
DRAIN = load_json(DATA / "_drainage_water.json")
COND = load_json(DATA / "_condition_change.json")


def draw_states(ax, label=True, color="#333333", lw=0.6):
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

    for f in BOUNDS["features"]:
        best, best_area = None, -1.0
        for ring in rings(f["geometry"]):
            ring = np.asarray(ring, float)
            ax.plot(ring[:, 0], ring[:, 1], color=color, lw=lw, zorder=4)
            area = abs(np.dot(ring[:, 0], np.roll(ring[:, 1], -1))
                       - np.dot(ring[:, 1], np.roll(ring[:, 0], -1)))
            if area > best_area:
                best, best_area = ring, area
        if label and best is not None:
            ax.text(best[:, 0].mean(), best[:, 1].mean(), f["properties"]["name"],
                    ha="center", va="center", fontsize=7, color=color,
                    zorder=5,
                    bbox=dict(boxstyle="round,pad=0.12", fc="white",
                              ec="none", alpha=0.65))


def lulc_map(year):
    path = DATA / f"class_{year}.npy"
    if not path.exists():
        return False
    cls = np.load(path)
    from p04_common import states_mask
    mask = states_mask(cls.shape)
    fig, ax = plt.subplots(figsize=(9.2, 4.6))
    rgb = np.zeros(cls.shape + (3,), float)
    for code, hexc in PALETTE4.items():
        rgb[cls == code] = [int(hexc[1:3], 16) / 255, int(hexc[3:5], 16) / 255,
                            int(hexc[5:7], 16) / 255]
    rgb[~mask] = 1.0
    ax.imshow(rgb, extent=EXTENT, origin="upper", interpolation="nearest")
    draw_states(ax)
    ax.set_ylabel("latitude")
    total = MAPS["years"][str(year)]["areas_km2"] if MAPS else {}
    tot = sum(total.values()) or 1
    sub = "  ".join(f"{CLASS4_LONG[c]} {100 * total.get(str(c), 0) / tot:.1f} %"
                    for c in sorted(CLASS4))
    ax.set_title(f"Four-class LULC {year}: map product, 250 m accounting grid\n"
                 f"map shares {sub} (design-based areas in fig_class_areas)",
                 fontsize=9)
    handles = [Patch(fc=PALETTE4[c], ec="none", label=CLASS4_LONG[c])
               for c in sorted(CLASS4)]
    ax.legend(handles=handles, loc="upper center", frameon=True, fontsize=7,
              ncol=4, bbox_to_anchor=(0.5, -0.06))
    fig.savefig(FIGS / f"fig_lulc_{year}.png")
    plt.close(fig)
    return True


def accuracy_figure():
    if not AGG:
        return False
    fig, axes = plt.subplots(1, 3, figsize=(11.4, 3.9),
                             gridspec_kw={"width_ratios": [1.25, 1, 1],
                                          "wspace": 0.32},
                             constrained_layout=True)
    ax = axes[0]
    labels = ["7-class\nscored 7", "7-class\nscored 4", "4-class\n400/class",
              "4-class\nsubtype"]
    keys = ["seven_class", "collapsed_four", "retrained_four",
            "retrained_four_subtype"]
    width = 0.38
    for i, year in enumerate(("2020", "2025")):
        b = AGG["years"][year]
        vals = [b[k]["overall_accuracy"] if k in b else np.nan for k in keys]
        ax.bar(np.arange(len(keys)) + (i - 0.5) * width, vals, width,
               label=year, color=("#4c72b0", "#dd8452")[i])
        for j, v in enumerate(vals):
            if np.isfinite(v):
                ax.text(j + (i - 0.5) * width, v + 0.006, f"{v:.3f}",
                        ha="center", va="bottom", fontsize=6.2, rotation=90)
    ax.set_xticks(np.arange(len(keys)))
    ax.set_xticklabels(labels, fontsize=7.5)
    ax.set_ylim(0.5, 0.9)
    ax.set_ylabel("overall accuracy (blocked CV)")
    ax.axhline(0.80, color="#999999", ls="--", lw=0.8)
    ax.text(-0.45, 0.803, "80 % target", fontsize=6.5, ha="left",
            color="#666666")
    ax.legend(fontsize=7, loc="upper left", framealpha=0.9)
    ax.set_title("Collapsing the 7-class output helped; retraining barely moved it")

    short = ["Bare", "Veg", "Built", "Water"]
    im = None
    for ax, year in zip(axes[1:], ("2020", "2025")):
        m = np.asarray(AGG["years"][year]["collapsed_four"]["matrix"], float)
        row = m.sum(axis=1, keepdims=True)
        norm = np.divide(m, row, out=np.zeros_like(m), where=row > 0)
        im = ax.imshow(norm, cmap="YlGnBu", vmin=0, vmax=1)
        ax.set_xticks(range(4), short, rotation=30, ha="right", fontsize=7.5)
        ax.set_yticks(range(4), short, fontsize=7.5)
        for i in range(4):
            for j in range(4):
                ax.text(j, i, f"{int(m[i, j])}\n{norm[i, j]:.2f}", ha="center",
                        va="center", fontsize=6.2,
                        color="white" if norm[i, j] > 0.55 else "#222222")
        ax.set_xlabel("map class", fontsize=8)
        if year == "2020":
            ax.set_ylabel("reference class", fontsize=8)
        ax.set_title(f"{year} collapsed confusion\n"
                     f"OA {AGG['years'][year]['collapsed_four']['overall_accuracy']:.3f}, "
                     f"kappa {AGG['years'][year]['collapsed_four']['kappa']:.3f}",
                     fontsize=8.5)
    fig.colorbar(im, ax=axes[1:], fraction=0.035, pad=0.02).set_label(
        "share of reference class", fontsize=7.5)
    fig.suptitle("Four-class validation: rows are reference, columns are map; "
                 "counts and row-normalised share", fontsize=9)
    fig.savefig(FIGS / "fig_accuracy_confusion.png")
    plt.close(fig)
    return True


def area_figure():
    if not SAMPLE or not SAMPLE.get("estimates"):
        return False
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8),
                             gridspec_kw={"width_ratios": [1.6, 1]})
    ax = axes[0]
    y = np.arange(4)
    h = 0.36
    for i, year in enumerate(("2020", "2025")):
        est = SAMPLE["estimates"][year]
        vals = [est["area_km2"][str(c)] for c in sorted(CLASS4)]
        los = [est["area_ci_km2"][str(c)][0] for c in sorted(CLASS4)]
        his = [est["area_ci_km2"][str(c)][1] for c in sorted(CLASS4)]
        err = [[v - lo for v, lo in zip(vals, los)], [hi - v for v, hi in zip(vals, his)]]
        ax.barh(y + (i - 0.5) * h, vals, h, label=year,
                color=("#4c72b0", "#dd8452")[i], xerr=err, capsize=3,
                error_kw={"lw": 1, "ecolor": "#222222"})
        for j, v in enumerate(vals):
            ax.text(his[j] + 4000, y[j] + (i - 0.5) * h, f"{v:,.0f}",
                    va="center", fontsize=6.5)
    ax.set_yticks(y, [CLASS4_LONG[c] for c in sorted(CLASS4)])
    ax.invert_yaxis()
    ax.set_xlabel("area (km2), design-based estimate with 95 % interval")
    ax.set_xlim(0, 320000)
    ax.legend(fontsize=7)
    ax.set_title("Probability-sample area estimates\n(strata = state x map class)")

    ax = axes[1]
    d = CHANGE["design_based_change"] if CHANGE else {}
    for j, c in enumerate(sorted(CLASS4)):
        if str(c) not in d:
            continue
        v = d[str(c)]
        col = "#3b7a3b" if v["delta_km2"] > 0 else "#a53b3b"
        ax.barh(j, v["delta_km2"], 0.55, color=col)
        ax.plot(v["delta_ci95"], [j, j], color="#222222", lw=1.2)
        ax.text(v["delta_km2"], j + 0.33,
                f"{v['delta_km2']:+,.0f}", ha="center", fontsize=6.5)
    ax.axvline(0, color="#222222", lw=0.8)
    ax.set_yticks(range(4), [CLASS4_LONG[c] for c in sorted(CLASS4)], fontsize=7)
    ax.set_xlabel("2025 minus 2020 (km2), 95 % interval")
    ax.set_title("Design-based change")
    fig.suptitle("Area estimates are independent of the balanced training sample; "
                 "reference = Dynamic World collapsed, not ground truth",
                 fontsize=8.5, y=1.02)
    fig.savefig(FIGS / "fig_class_areas.png")
    plt.close(fig)
    return True


def transition_map():
    p20, p25 = DATA / "class_2020.npy", DATA / "class_2025.npy"
    if not (p20.exists() and p25.exists()):
        return False
    a, b = np.load(p20), np.load(p25)
    from p04_common import states_mask
    mask = states_mask(a.shape)
    cats = np.zeros(a.shape, np.uint8)
    cats[(a == 1) & (b == 2)] = 1
    cats[(a == 2) & (b == 1)] = 2
    cats[(a != 3) & (b == 3)] = 3
    cats[(a != 4) & (b == 4)] = 4
    cats[(a == 4) & (b != 4)] = 5
    cats[(a == b)] = 0
    colors = ["#efefef", "#2166ac", "#b2182b", "#6a3d9a", "#1b7837", "#4393c3"]
    names = ["stable", "bare -> vegetation", "vegetation -> bare", "-> built",
             "-> water", "water -> other"]
    fig, ax = plt.subplots(figsize=(9.2, 4.6))
    rgb = np.zeros(cats.shape + (3,), float)
    for i, hexc in enumerate(colors):
        rgb[cats == i] = [int(hexc[1:3], 16) / 255, int(hexc[3:5], 16) / 255,
                          int(hexc[5:7], 16) / 255]
    rgb[~mask] = 1.0
    ax.imshow(rgb, extent=EXTENT, origin="upper", interpolation="nearest")
    draw_states(ax)
    shares = {names[i]: float((cats[mask] == i).mean()) for i in range(6)}
    ax.set_title("Map transitions 2020 -> 2025, stitched tiles at ~500 m display "
                 "resolution\n(apart from the stable class, these are map "
                 "differences, not verified transitions)")
    handles = [Patch(fc=colors[i], ec="none",
                     label=f"{names[i]} ({100 * shares[names[i]]:.1f} % of shown area)")
               for i in range(6)]
    ax.legend(handles=handles, loc="lower left", fontsize=7, ncol=3,
              bbox_to_anchor=(0, -0.2))
    fig.savefig(FIGS / "fig_transition_map.png")
    plt.close(fig)
    return True


def bare_change_map():
    a = np.load(DATA / "class_2020.npy")
    b = np.load(DATA / "class_2025.npy")
    from p04_common import states_mask
    mask = states_mask(a.shape)
    cat = np.zeros(a.shape, np.uint8)          # 0 other
    cat[(a == 1) & (b == 1)] = 1               # stable bare
    cat[(a == 1) & (b != 1)] = 2               # bare lost
    cat[(a != 1) & (b == 1)] = 3               # bare gained
    colors = ["#ffffff", "#c8b49a", "#b2182b", "#2166ac"]
    names = ["not bare in either year", "bare in both years",
             "bare 2020 only (bare lost)", "bare 2025 only (bare gained)"]
    fig, ax = plt.subplots(figsize=(9.2, 4.6))
    rgb = np.zeros(cat.shape + (3,), float)
    for i, hexc in enumerate(colors):
        rgb[cat == i] = [int(hexc[1:3], 16) / 255, int(hexc[3:5], 16) / 255,
                         int(hexc[5:7], 16) / 255]
    rgb[~mask] = 1.0
    ax.imshow(rgb, extent=EXTENT, origin="upper", interpolation="nearest")
    draw_states(ax)
    sh = {names[i]: float((cat[mask] == i).mean()) for i in range(4)}
    ax.set_title("Bare land 2020 vs 2025: a bare pixel is not a desertified pixel\n"
                 "net change mixes surface change with classifier instability and "
                 "is not evidence of desertification")
    handles = [Patch(fc=colors[i], ec="#999999",
                     label=f"{names[i]} ({100 * sh[names[i]]:.1f} %)")
               for i in range(4)]
    ax.legend(handles=handles, loc="lower left", fontsize=7, ncol=2,
              bbox_to_anchor=(0, -0.2))
    fig.savefig(FIGS / "fig_bare_change.png")
    plt.close(fig)
    return True


def condition_change():
    if not COND or not COND.get("zonal"):
        return False
    keys = [("dry_NDVI", "dry NDVI"), ("wet_NDVI", "wet NDVI"),
            ("dry_EVI", "dry EVI"), ("wet_EVI", "wet EVI")]
    fig, axes = plt.subplots(2, 2, figsize=(10, 4.6))
    for ax, (key, label) in zip(axes.ravel(), keys):
        path = FIGS / f"cc_{key.lower()}.png"
        if not path.exists():
            ax.axis("off")
            ax.text(0.5, 0.5, f"{key}: no tile", ha="center", va="center")
            continue
        img = np.asarray(Image.open(path).convert("RGB"))
        from p04_common import states_mask
        m = states_mask(img.shape[:2])
        img = img.copy()
        img[~m] = 255
        ax.imshow(img, extent=EXTENT, origin="upper")
        draw_states(ax, label=False)
        v = COND["zonal"].get(key, {}).get("STUDY_AREA")
        ax.set_title(f"{label} change 2025-2020: "
                     f"{'n/a' if v is None else f'{v:+.3f}'}", fontsize=8.5)
        ax.set_xticks([])
        ax.set_yticks([])
    sm = plt.cm.ScalarMappable(cmap=matplotlib.colors.LinearSegmentedColormap.from_list(
        "div", ["#a50026", "#d73027", "#f46d43", "#fdae61", "#ffffbf",
                "#a6d96a", "#66bd63", "#1a9850", "#006837"]),
        norm=plt.Normalize(-0.12, 0.12))
    cb = fig.colorbar(sm, ax=axes, fraction=0.025, pad=0.02)
    cb.set_label("index change (2025 minus 2020)", fontsize=7)
    fig.suptitle("Condition change by season. Agreement between dry and wet is a "
                 "candidate persistent shift; disagreement is seasonal.",
                 fontsize=9)
    fig.savefig(FIGS / "fig_ndvi_condition_change.png")
    plt.close(fig)
    return True


def rainfall_figure():
    if not RAINVEG:
        return False
    years = RAINVEG["years"]
    wet = RAINVEG["wet_rainfall_mm"]
    t = RAINVEG["temporal"]
    fig, axes = plt.subplots(1, 3, figsize=(11.6, 3.6),
                             gridspec_kw={"width_ratios": [1.1, 1.1, 1.2],
                                          "wspace": 0.38},
                             constrained_layout=True)
    ax = axes[0]
    y = t["NDVI"]["values"]
    ax.scatter(wet, y, c="#333333", zorder=3)
    # 2020 and 2024 share a rainfall value; nudge labels apart
    offsets = {"2020": (9, -13), "2024": (6, 6), "2022": (-6, 6)}
    for xv, yv, yr in zip(wet, y, years):
        ax.annotate(str(yr), (xv, yv), textcoords="offset points",
                    xytext=offsets.get(str(yr), (5, 4)), fontsize=6.5)
    coef = np.polyfit(wet, y, 1)
    xs = np.linspace(min(wet), max(wet), 20)
    ax.plot(xs, np.polyval(coef, xs), color="#b2182b", lw=1)
    ax.set_xlim(min(wet) - 25, max(wet) + 30)
    ax.set_xlabel("wet-season rainfall (mm)")
    ax.set_ylabel("dry-season NDVI")
    ax.set_title(f"dry NDVI vs wet rainfall\nr = {t['NDVI']['pearson_r']:+.2f} "
                 f"[{t['NDVI']['fisher_ci95'][0]:+.2f}, {t['NDVI']['fisher_ci95'][1]:+.2f}], "
                 f"n = {t['NDVI']['n']}", fontsize=8.5)

    ax = axes[1]
    names = ["NDVI", "EVI", "SAVI", "BSI"]
    rs = [t[n]["pearson_r"] for n in names]
    los = [t[n]["fisher_ci95"][0] for n in names]
    his = [t[n]["fisher_ci95"][1] for n in names]
    err = [[r - lo for r, lo in zip(rs, los)], [hi - r for r, hi in zip(rs, his)]]
    ax.bar(range(4), rs, 0.55, color="#4c72b0", yerr=err, capsize=4,
           error_kw={"lw": 1})
    ax.axhline(0, color="#222222", lw=0.8)
    ax.set_xticks(range(4), names)
    ax.set_ylim(-1.05, 1.05)
    ax.set_ylabel("Pearson r vs wet rainfall")
    ax.set_title("Same relationship for four indices\nFisher 95 % intervals, n = 6",
                 fontsize=8.5)

    ax = axes[2]
    lags = RAINVEG["lags"]
    labels, vals, errs = [], [], []
    for key, name in (("same_year", "wet Y"), ("previous_year", "wet Y-1"),
                      ("two_season_cumulative", "wet Y + Y-1")):
        if key in lags:
            labels.append(name)
            vals.append(lags[key]["pearson_r"])
            lo, hi = lags[key]["fisher_ci95"]
            errs.append([lags[key]["pearson_r"] - lo, hi - lags[key]["pearson_r"]])
    ax.barh(range(len(vals)), vals, 0.5, color="#55a868",
            xerr=np.array(errs).T, capsize=4, error_kw={"lw": 1})
    ax.axvline(0, color="#222222", lw=0.8)
    ax.set_yticks(range(len(vals)), labels, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(-1.05, 1.05)
    ax.set_xlabel("r with dry-season NDVI")
    ax.set_title("Antecedent window matters\nsame-season fits, a lag does not",
                 fontsize=8.5)
    fig.suptitle("Six years, one realisation. Correlations are descriptive: "
                 "no causal claim is made or supported.", fontsize=8.5, y=1.03)
    fig.savefig(FIGS / "fig_rainfall_vegetation.png")
    plt.close(fig)
    return True


def drainage_figure():
    if not DRAIN:
        return False
    fig = plt.figure(figsize=(11, 4.8))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.75, 1])
    ax = fig.add_subplot(gs[0, 0])
    base = FIGS / "fig_drainage_water_base.png"
    if base.exists():
        rgba = Image.open(base).convert("RGBA")
        white = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        ax.imshow(np.asarray(Image.alpha_composite(white, rgba).convert("RGB")),
                  extent=EXTENT, origin="upper")
        draw_states(ax, label=True)
    else:
        ax.text(0.5, 0.5, "drainage base tile missing", ha="center")
    ax.set_title("Mapped hydrography and observed water are different layers\n"
                 "grey lines = minor channels, red = major channel, blue = JRC "
                 "seasonal/permanent water", fontsize=8.5)

    ax = fig.add_subplot(gs[0, 1])
    rows = DRAIN.get("associations", {}).get("by_state", [])
    if rows:
        y = np.arange(len(rows))
        dd = [r["drainage_density_km_per_1000km2"] for r in rows]
        ax.barh(y - 0.2, dd, 0.38, color="#d62728", label="channel km / 1000 km2")
        ax2 = ax.twiny()
        sw = [100 * r["seasonal_water_share"] for r in rows]
        pw = [100 * r["permanent_water_share"] for r in rows]
        ax2.barh(y + 0.2, sw, 0.38, color="#9ecae1", label="seasonal water %")
        ax2.barh(y + 0.2, pw, 0.38, left=sw, color="#08519c",
                 label="permanent water %")
        ax.set_yticks(y, [r["state"] for r in rows], fontsize=8)
        ax.invert_yaxis()
        ax.set_xlabel("channel length per 1000 km2", color="#d62728")
        ax2.set_xlabel("share of state area (%)", color="#08519c")
        ax.tick_params(axis="x", colors="#d62728")
        ax2.tick_params(axis="x", colors="#08519c")
        ax.set_title("Drainage density vs observed water", fontsize=8.5)
        handles = [Line2D([], [], color="#d62728", lw=5, label="drainage density"),
                   Patch(fc="#9ecae1", label="seasonal water"),
                   Patch(fc="#08519c", label="permanent water")]
        ax.legend(handles=handles, fontsize=6.5, loc="lower right")
    fig.savefig(FIGS / "fig_drainage_water.png")
    plt.close(fig)
    return True


def hotspot_figure():
    if not CHANGE or not CHANGE.get("hotspots"):
        return False
    rows = CHANGE["hotspots"]["top"]
    fig, ax = plt.subplots(figsize=(9.2, 4.6))
    if (DATA / "class_2020.npy").exists():
        from p04_common import states_mask
        cls = np.load(DATA / "class_2020.npy")
        mask = states_mask(cls.shape)
        rgb = np.ones(cls.shape + (3,), float)
        for code, hexc in PALETTE4.items():
            base = np.array([int(hexc[1:3], 16), int(hexc[3:5], 16),
                             int(hexc[5:7], 16)], float) / 255
            rgb[cls == code] = 1 - 0.32 * (1 - base)
        rgb[~mask] = 1.0
        ax.imshow(rgb, extent=EXTENT, origin="upper", interpolation="nearest")
    xs = [r["lon"] for r in rows]
    ys = [r["lat"] for r in rows]
    cs = [100 * r["changed_frac"] for r in rows]
    sc = ax.scatter(xs, ys, c=cs, cmap="YlOrRd", s=45, edgecolor="#333333",
                    lw=0.3, vmin=0, vmax=max(cs) if cs else 1, zorder=5)
    draw_states(ax)
    cb = fig.colorbar(sc, ax=ax, fraction=0.03, pad=0.01)
    cb.set_label("% of 25 km block changed", fontsize=7)
    top = ", ".join(f"{100 * r['changed_frac']:.0f}%" for r in rows[:5])
    kinds = {r["dominant_name"] for r in rows[:5]}
    ax.set_title("Change hotspots: 25 km blocks ranked by share of area that "
                 "changed class\n"
                 f"top five {top}, dominant transition "
                 f"{' / '.join(sorted(kinds))}\n"
                 "a changing block is not a degrading block", fontsize=8.5)
    fig.savefig(FIGS / "fig_change_hotspots.png")
    plt.close(fig)
    return True


def harmattan_figure():
    if not HARM or not HARM.get("mask_comparison"):
        return False
    fig, axes = plt.subplots(1, 3, figsize=(11.4, 3.6), constrained_layout=True)
    ax = axes[0]
    aer = HARM.get("aerosol", {}).get("windows", {})
    names = [k for k in ("dry2020", "dry2025") if k in aer]
    vals = [aer[k]["STUDY_AREA"]["aai_mean"] for k in names]
    ax.bar(range(len(names)), vals, 0.5, color="#8c6d31")
    ax.axhline(0, color="#222222", lw=0.8)
    ax.set_xticks(range(len(names)), names)
    ax.set_ylabel("absorbing aerosol index")
    ax.set_title("Sentinel-5P AER_AI in the dry window", fontsize=8.5)

    for ax, index in zip(axes[1:], ("NDVI", "BSI")):
        for i, win in enumerate(("dry2020", "dry2025")):
            mc = HARM["mask_comparison"].get(win, {})
            for j, thr in enumerate(("0.60", "0.80")):
                v = (mc.get(thr, {}).get("by_state", {}).get("STUDY_AREA", {})
                     .get(index))
                if v is None:
                    continue
                ax.bar(i * 2.6 + j, v, 0.8,
                       color=("#4c72b0", "#55a868")[j],
                       label=f"cs_cdf >= {thr}" if i == 0 else None)
        ax.set_xticks([0.4, 3.0], ["dry 2020", "dry 2025"])
        ax.set_ylabel(index)
        ax.set_title(f"{index} under the adopted and a stricter mask", fontsize=8.5)
        ax.legend(fontsize=7)
    fig.suptitle("Harmattan sensitivity: the mask changes levels, and the "
                 "pattern is checked in the report", fontsize=9)
    fig.savefig(FIGS / "fig_harmattan_sensitivity.png")
    plt.close(fig)
    return True


def main():
    made, skipped = [], []
    for name, fn in (("lulc_2020", lambda: lulc_map(2020)),
                     ("lulc_2025", lambda: lulc_map(2025)),
                     ("accuracy", accuracy_figure),
                     ("areas", area_figure),
                     ("transition", transition_map),
                     ("bare_change", bare_change_map),
                     ("condition", condition_change),
                     ("rainfall", rainfall_figure),
                     ("drainage", drainage_figure),
                     ("hotspots", hotspot_figure),
                     ("harmattan", harmattan_figure)):
        try:
            ok = fn()
        except Exception as exc:  # noqa: BLE001
            print(f"   {name}: FAILED {type(exc).__name__}: {exc}")
            ok = False
        (made if ok else skipped).append(name)
        print(f"   {name}: {'ok' if ok else 'skipped'}", flush=True)
    print(f"\nmade {len(made)}: {', '.join(made)}")
    print(f"skipped {len(skipped)}: {', '.join(skipped)}")


if __name__ == "__main__":
    main()
