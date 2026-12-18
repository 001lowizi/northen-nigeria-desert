"""
Phase 05 - query 58: tables and figures from the saved Phase 05 statistics.

Draws only from saved JSON (no Earth Engine calls):
  figures/fig_independent_confusion.png
  figures/fig_independent_accuracy.png
  figures/fig_independent_areas.png
  figures/fig_product_area_comparison.png
  figures/fig_product_accuracy_vs_reference.png
  tables/t_independent_accuracy.md
  tables/t_independent_confusion.md
  tables/t_independent_areas.md
  tables/t_product_comparison.md
  tables/t_reference_summary.md
  tables/t_disagreement_hotspots.md
"""

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch

from p05_common import (DATA, PHASE05, FIGS, TABLES, CLASS4, CLASS4_LONG,
                        PALETTE4, jload, jsave)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "phase04" / "scripts"))
import p04_common as c  # noqa: E402

TABLES.mkdir(parents=True, exist_ok=True)
FIGS.mkdir(parents=True, exist_ok=True)
CLASSES = [1, 2, 3, 4]
plt.rcParams.update({
    "figure.dpi": 180, "savefig.dpi": 180, "font.size": 9,
    "axes.titlesize": 10, "axes.labelsize": 9, "axes.grid": False,
    "figure.facecolor": "white", "savefig.bbox": "tight",
})


def pct(x, d=1):
    return "n/a" if x is None else f"{100 * x:.{d}f}"


def ci_txt(ci, d=1, scale=100):
    if not ci or ci[0] is None:
        return ""
    return f"{scale * ci[0]:.{d}f}-{scale * ci[1]:.{d}f}"


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |",
           "| " + " | ".join("---" for _ in headers) + " |"]
    for r in rows:
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)


def main():
    acc = jload(DATA / "_accuracy.json")
    labels = jload(DATA / "_reference_labels.json")
    comp = jload(DATA / "_product_comparison.json")
    dis = jload(DATA / "_disagreement.json")
    p4 = jload(PHASE05.parent / "phase04" / "data" / "_probability_sample.json")
    maps = jload(PHASE05.parent / "phase04" / "data" / "_fourclass_maps.json")

    # ------------------------------------------------------------ confusion figure
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.2), constrained_layout=True)
    for ax, year in zip(axes, ("2020", "2025")):
        met = acc["years"][year]
        M = np.asarray(met["weighted_matrix_km2"], float)
        N = np.asarray(met["count_matrix"], int)
        norm = M / np.maximum(M.sum(axis=1, keepdims=True), 1e-9)
        im = ax.imshow(norm, cmap="Blues", vmin=0, vmax=1)
        for i in range(4):
            for j in range(4):
                ax.text(j, i, f"{norm[i, j] * 100:.0f} %\n{N[i, j]} pts\n{M[i, j]:,.0f} km2",
                        ha="center", va="center", fontsize=6.6,
                        color="white" if norm[i, j] > 0.55 else "#222222")
        ax.set_xticks(range(4))
        ax.set_xticklabels([CLASS4_LONG[k] for k in CLASSES], rotation=20, ha="right")
        ax.set_yticks(range(4))
        ax.set_yticklabels([CLASS4_LONG[k] for k in CLASSES])
        ax.set_xlabel("independent reference class")
        ax.set_ylabel("RF map class (stratum)")
        ax.set_title(f"{year}: weighted confusion (row %)\n"
                     f"OA {100 * met['oa']:.1f} % [{100 * met['oa_ci95'][0]:.1f}-{100 * met['oa_ci95'][1]:.1f}], "
                     f"kappa {met['kappa']:.2f}", fontsize=9)
    fig.suptitle("RF map vs independent visual reference, design-weighted (two-phase sample, 16 pts/stratum)\n"
                 "rows are map classes; cells show row %, sample points and estimated km2", fontsize=10)
    fig.savefig(FIGS / "fig_independent_confusion.png")
    plt.close(fig)

    # ------------------------------------------------------------ accuracy figure
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.0), constrained_layout=True,
                             sharey=True)
    x = np.arange(4)
    w = 0.36
    for ax, year in zip(axes, ("2020", "2025")):
        met = acc["years"][year]
        ua = [met["per_class"][str(k)]["ua"] for k in CLASSES]
        pa = [met["per_class"][str(k)]["pa"] for k in CLASSES]
        ua_lo = [met["per_class"][str(k)]["ua"] - met["per_class"][str(k)]["ua_ci95"][0] for k in CLASSES]
        ua_hi = [met["per_class"][str(k)]["ua_ci95"][1] - met["per_class"][str(k)]["ua"] for k in CLASSES]
        pa_lo = [met["per_class"][str(k)]["pa"] - met["per_class"][str(k)]["pa_ci95"][0] for k in CLASSES]
        pa_hi = [met["per_class"][str(k)]["pa_ci95"][1] - met["per_class"][str(k)]["pa"] for k in CLASSES]
        ax.bar(x - w / 2, ua, w, yerr=[ua_lo, ua_hi], capsize=2.5,
               color="#3b6ea5", label="user's accuracy (precision)")
        ax.bar(x + w / 2, pa, w, yerr=[pa_lo, pa_hi], capsize=2.5,
               color="#7fb36b", label="producer's accuracy (recall)")
        for i, k in enumerate(CLASSES):
            f1 = met["per_class"][str(k)]["f1"]
            ax.plot([i - w / 2 - 0.14, i + w / 2 + 0.14], [f1, f1], color="#c0392b",
                    lw=1.6, label="F1" if i == 0 else None)
        ax.set_xticks(x)
        ax.set_xticklabels([CLASS4_LONG[k] for k in CLASSES], rotation=15, ha="right")
        ax.set_ylim(0, 1.05)
        ax.set_title(f"{year}: OA {100 * met['oa']:.1f} % "
                     f"[{100 * met['oa_ci95'][0]:.1f}-{100 * met['oa_ci95'][1]:.1f}], "
                     f"kappa {met['kappa']:.2f}", fontsize=9)
        ax.set_ylabel("accuracy against independent reference")
        if year == "2020":
            ax.legend(fontsize=7, loc="lower left", frameon=True)
    fig.suptitle("Independent-reference accuracy by class, RF map (95 % stratified bootstrap intervals, n = 448/yr)\n"
                 "user's accuracy = precision; producer's accuracy = recall", fontsize=10)
    fig.savefig(FIGS / "fig_independent_accuracy.png")
    plt.close(fig)

    # ------------------------------------------------------------ area figure
    fig, axes = plt.subplots(2, 2, figsize=(10.2, 6.4), constrained_layout=True)
    for ax, k in zip(axes.ravel(), CLASSES):
        x = np.arange(2)
        vals = {"independent reference": ([], []),
                "Phase 04 DW-based": ([], []),
                "RF map count": ([], [])}
        errs = {"independent reference": ([], []), "Phase 04 DW-based": ([], [])}
        for yi, year in enumerate(("2020", "2025")):
            met = acc["years"][year]
            a = met["ref_area_km2"][str(k)]
            lo, hi = met["per_class"][str(k)]["ref_area_ci95_km2"]
            vals["independent reference"][yi].append(a)
            errs["independent reference"][0].append(max(0, a - lo))
            errs["independent reference"][1].append(max(0, hi - a))
            e = p4["estimates"][year]
            da = e["area_km2"].get(str(k), e["area_km2"].get(k))
            vals["Phase 04 DW-based"][yi].append(da)
            dci = e["area_ci_km2"].get(str(k), e["area_ci_km2"].get(k))
            errs["Phase 04 DW-based"][0].append(max(0, da - dci[0]))
            errs["Phase 04 DW-based"][1].append(max(0, dci[1] - da))
            vals["RF map count"][yi].append(maps["years"][year]["areas_km2"].get(str(k), 0))
        w = 0.26
        colours = {"independent reference": "#2c7fb8", "Phase 04 DW-based": "#fdae6b",
                   "RF map count": "#bdbdbd"}
        for bi, (name, (v20, v25)) in enumerate(vals.items()):
            if name in errs:
                ax.bar(x + (bi - 1) * w, [v20[0], v25[0]], w, yerr=[[errs[name][0][0], errs[name][0][1]],
                                                                   [errs[name][1][0], errs[name][1][1]]],
                       capsize=2.5, color=colours[name], label=name)
            else:
                ax.bar(x + (bi - 1) * w, [v20[0], v25[0]], w, color=colours[name], label=name)
        ax.set_xticks(x)
        ax.set_xticklabels(["2020", "2025"])
        ax.set_title(CLASS4_LONG[k], fontsize=9.5)
        ax.set_ylabel("area (km2)")
        if k == 1:
            ax.legend(fontsize=7, loc="upper right")
    fig.suptitle("Design-based area estimates: independent visual reference vs Phase 04 Dynamic-World reference\n"
                 "bars show 95 % intervals; RF map counts are shown for context (balanced training inflates rare classes)",
                 fontsize=10)
    fig.savefig(FIGS / "fig_independent_areas.png")
    plt.close(fig)

    # ------------------------------------------------------------ product area figure
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.2), constrained_layout=True, sharey=True)
    x = np.arange(4)
    w = 0.26
    for ax, year in zip(axes, ("2020", "2025")):
        ae = comp["area_estimates"][year]
        series = [("RF map", "RF", "#4f7d3a"), ("Dynamic World", "DW20" if year == "2020" else "DW25", "#2c7fb8"),
                  ("ESA WorldCover", "WC20" if year == "2020" else "WC21", "#d95f02")]
        for bi, (name, key, colour) in enumerate(series):
            vals = [ae[key]["area_km2"][str(k)] for k in CLASSES]
            lo = [ae[key]["area_km2"][str(k)] - ae[key]["ci95_km2"][str(k)][0] for k in CLASSES]
            hi = [ae[key]["ci95_km2"][str(k)][1] - ae[key]["area_km2"][str(k)] for k in CLASSES]
            ax.bar(x + (bi - 1) * w, vals, w, yerr=[lo, hi], capsize=2,
                   color=colour, label=name)
        ax.set_xticks(x)
        ax.set_xticklabels([CLASS4_LONG[k] for k in CLASSES], rotation=15, ha="right")
        ax.set_title(f"{year}" + (" (WorldCover is 2021: context only)" if year == "2025" else
                                  " (WorldCover 2020)"), fontsize=9)
        ax.set_ylabel("design-based area (km2)")
        if year == "2020":
            ax.legend(fontsize=7)
    fig.suptitle("Four-class area composition by product, same probability sample and weights\n"
                 "RF areas equal the map counts by design; DW and WC are sample estimates; intervals are 95 % bootstrap",
                 fontsize=10)
    fig.savefig(FIGS / "fig_product_area_comparison.png")
    plt.close(fig)

    # ------------------------------------------------------------ product accuracy vs reference
    fig, ax = plt.subplots(figsize=(8.4, 3.9))
    groups = []
    for year in ("2020", "2025"):
        block = acc["products_vs_reference"][year]
        for name in block:
            if name in ("RF",) or name.startswith("DW2") or name.startswith("WC2"):
                groups.append((year, name, block[name]))
    # keep only relevant pairs: RF, year-matched DW, year-matched WC (and WC2021 in 2020 for context)
    keep = []
    for year, name, met in groups:
        if name == "RF":
            keep.append((year, name, met))
        elif year == "2020" and name in ("DW2020", "WC2020", "WC2021"):
            keep.append((year, name, met))
        elif year == "2025" and name in ("DW2025", "WC2021", "WC2020"):
            keep.append((year, name, met))
    labels_x = [f"{name}\n{year}" for year, name, _ in keep]
    vals = [m["oa"] for _, _, m in keep]
    lo = [m["oa"] - m["oa_ci95"][0] for _, _, m in keep]
    hi = [m["oa_ci95"][1] - m["oa"] for _, _, m in keep]
    colours = ["#4f7d3a" if n == "RF" else "#2c7fb8" if n.startswith("DW") else "#d95f02"
               for _, n, _ in keep]
    ax.bar(range(len(keep)), vals, yerr=[lo, hi], capsize=3, color=colours)
    for i, v in enumerate(vals):
        ax.text(i, min(1.02, v + hi[i] + 0.015), f"{100 * v:.1f}", ha="center", fontsize=7.5)
    ax.set_xticks(range(len(keep)))
    ax.set_xticklabels(labels_x, fontsize=7.5)
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("agreement with independent reference")
    ax.set_title("Agreement of each product with the independent visual reference\n"
                 "same 448 points/year and weights; error bars are 95 % bootstrap intervals; "
                 "WC 2021 vs 2025 map is temporally mismatched (context only)", fontsize=9)
    fig.savefig(FIGS / "fig_product_accuracy_vs_reference.png")
    plt.close(fig)

    # ============================================================ tables
    # reference summary
    st = labels["stats"]
    lines = ["# Independent reference sample: summary", "",
             f"Two-phase subsample of the Phase 04 probability sample: 16 points per stratum "
             f"(28 state x RF-map-class strata), seed 2026. Total point-years: {st['n']} "
             f"(448 per year).", "",
             md_table(["item", "2020", "2025"], [
                 ["points selected", st["by_year"]["2020"]["n"], st["by_year"]["2025"]["n"]],
                 ["used in primary estimates", st["by_year"]["2020"]["used"], st["by_year"]["2025"]["used"]],
                 ["excluded from primary estimates", st["by_year"]["2020"]["excluded"], st["by_year"]["2025"]["excluded"]],
                 ["-- uncertain (not forced)", st["by_year"]["2020"]["uncertain_only"], st["by_year"]["2025"]["uncertain_only"]],
                 ["-- unobservable / imagery missing", st["by_year"]["2020"]["unobservable"], st["by_year"]["2025"]["unobservable"]],
             ]), "",
             f"Review set: {st['n_review_set']} points (all low-confidence/uncertain/unobservable "
             f"plus a random 10 % QC sample); second-pass records available: {st['n_review_done']}; "
             f"agree {st['n_agree']}, disagree {st['n_disagree']}, adjudicated {st['n_adjudicated']}, "
             f"unresolved {st['n_unresolved']}.", "",
             "Imagery availability: 894 of 896 point-years have both a high-resolution chip and a "
             "Sentinel-2 wet-season chip. Four points in 2020 are unobservable and excluded, not forced: "
             "2020_0233 and 2020_0236 lack a high-resolution tile, and 2020_0263 and 2020_0424 have "
             "chips that are blank/obscured at the cross in the blind pass.", ""]
    ev = jload(DATA / "_evidence_metadata.json")["points"]
    al = {}
    for p in ev.values():
        a = p.get("hr", {}).get("alignment", "missing")
        al[a] = al.get(a, 0) + 1
    lines += ["High-resolution (Esri Wayback) capture alignment to the map's dry-season window:", "",
              md_table(["alignment", "points", "share"], [
                  [k, v, f"{100 * v / max(1, sum(al.values())):.1f} %"]
                  for k, v in sorted(al.items(), key=lambda kv: -kv[1])]), "",
              "`target_window` = inside 1 Nov-1 Mar; `adjacent` = within 210 days of that window; "
              "`stale` = more than 210 days away. Stale high-resolution chips are context only; the "
              "wet-season Sentinel-2 panel is the primary evidence for the map year's vegetation status.", ""]
    (TABLES / "t_reference_summary.md").write_text("\n".join(lines), encoding="utf-8")

    # accuracy table
    rows = []
    for year in ("2020", "2025"):
        met = acc["years"][year]
        rows.append(["**" + year + "**", f"n={met['n_used']} of {met['n_sampled']}",
                     f"{pct(met['oa'])} ({ci_txt(met['oa_ci95'])})",
                     f"{met['kappa']:.3f} ({met['kappa_ci95'][0]:.3f}-{met['kappa_ci95'][1]:.3f})",
                     "", "", ""])
        for k in CLASSES:
            pc = met["per_class"][str(k)]
            rows.append([f"{year} {CLASS4_LONG[k]}",
                         f"{pc['ua']:.3f} ({pc['ua_ci95'][0]:.3f}-{pc['ua_ci95'][1]:.3f})",
                         f"{pc['pa']:.3f} ({pc['pa_ci95'][0]:.3f}-{pc['pa_ci95'][1]:.3f})",
                         f"{pc['f1']:.3f} ({pc['f1_ci95'][0]:.3f}-{pc['f1_ci95'][1]:.3f})",
                         f"{met['ref_area_km2'][str(k)]:,.0f} ({pc['ref_area_ci95_km2'][0]:,.0f}-{pc['ref_area_ci95_km2'][1]:,.0f})",
                         f"{met['map_area_km2'][str(k)]:,.0f}",
                         f"{met['confidence_counts_used']['high']}/{met['confidence_counts_used']['medium']}/{met['confidence_counts_used']['low']}"])
    lines = ["# Independent-reference accuracy of the RF map", "",
             "Design-weighted estimates; 95 % intervals from 2,000 stratified bootstrap resamples. "
             "Uncertain and unobservable points are excluded and weights renormalised within stratum.", "",
             md_table(["year / class", "user's acc. (95 %)", "producer's acc. (95 %)", "F1 (95 %)",
                       "ref area km2 (95 %)", "map area km2", "used conf. h/m/l"], rows), ""]
    for year in ("2020", "2025"):
        met = acc["years"][year]
        sens = met["sensitivity"]
        lines += [f"**{year} sensitivity**: {sens['n_excluded']} of {met['n_sampled']} points excluded "
                  f"({100 * sens['excluded_share']:.1f} % of points, {100 * sens['excluded_area_share_design']:.1f} % of design area); "
                  f"OA bounds if all excluded points are wrong/correct: "
                  f"{100 * sens['oa_bounds_excluded_all_wrong_or_all_correct'][0]:.1f}-"
                  f"{100 * sens['oa_bounds_excluded_all_wrong_or_all_correct'][1]:.1f} %; "
                  f"strict high/medium-only OA {100 * sens['strict_high_medium_only']['oa']:.1f} % "
                  f"(n={sens['strict_high_medium_only']['n_used']}); "
                  f"unweighted sample OA {100 * sens['unweighted_sample_oa']:.1f} %.", ""]
    (TABLES / "t_independent_accuracy.md").write_text("\n".join(lines), encoding="utf-8")

    # confusion table
    lines = ["# Weighted confusion matrices, RF map vs independent reference", "",
             "Rows = RF map class (stratum); columns = independent reference class. "
             "Cells show estimated area (km2) with sample point count in brackets. "
             "Rows sum to the map-class area; columns sum to the independent-reference area.", ""]
    for year in ("2020", "2025"):
        met = acc["years"][year]
        M = np.asarray(met["weighted_matrix_km2"])
        N = np.asarray(met["count_matrix"])
        rows = []
        for i, k in enumerate(CLASSES):
            rows.append([CLASS4_LONG[k]] + [f"{M[i, j]:,.0f} ({N[i, j]})" for j in range(4)]
                        + [f"{M[i].sum():,.0f}"])
        rows.append(["**total**"] + [f"{M[:, j].sum():,.0f}" for j in range(4)] + [f"{M.sum():,.0f}"])
        lines += [f"## {year}", "",
                  md_table(["map \\ ref"] + [CLASS4_LONG[k] for k in CLASSES] + ["row total"], rows), ""]
    (TABLES / "t_independent_confusion.md").write_text("\n".join(lines), encoding="utf-8")

    # areas table
    rows = []
    e20, e25 = p4["estimates"]["2020"], p4["estimates"]["2025"]
    for k in CLASSES:
        r20 = acc["years"]["2020"]
        r25 = acc["years"]["2025"]
        d20 = e20["area_km2"].get(str(k), e20["area_km2"].get(k))
        d25 = e25["area_km2"].get(str(k), e25["area_km2"].get(k))
        c20 = e20["area_ci_km2"].get(str(k), e20["area_ci_km2"].get(k))
        c25 = e25["area_ci_km2"].get(str(k), e25["area_ci_km2"].get(k))
        ch = acc["change"][str(k)]
        rows.append([
            CLASS4_LONG[k],
            f"{r20['ref_area_km2'][str(k)]:,.0f} ({r20['per_class'][str(k)]['ref_area_ci95_km2'][0]:,.0f}-{r20['per_class'][str(k)]['ref_area_ci95_km2'][1]:,.0f})",
            f"{d20:,.0f} ({c20[0]:,.0f}-{c20[1]:,.0f})",
            f"{maps['years']['2020']['areas_km2'].get(str(k), 0):,.0f}",
            f"{r25['ref_area_km2'][str(k)]:,.0f} ({r25['per_class'][str(k)]['ref_area_ci95_km2'][0]:,.0f}-{r25['per_class'][str(k)]['ref_area_ci95_km2'][1]:,.0f})",
            f"{d25:,.0f} ({c25[0]:,.0f}-{c25[1]:,.0f})",
            f"{maps['years']['2025']['areas_km2'].get(str(k), 0):,.0f}",
            f"{ch['change_km2']:+,.0f} ({ch['change_ci95_km2'][0]:+,.0f} to {ch['change_ci95_km2'][1]:+,.0f})",
        ])
    lines = ["# Design-based areas: independent reference vs Phase 04 Dynamic World reference vs map counts", "",
             "The independent-reference columns are the Phase 05 two-phase sample estimates; the "
             "Phase 04 columns are the Dynamic-World-reference estimates (the original Phase 04 "
             "results, not a new reference); map counts are the RF map pixels on the 250 m grid.", "",
             md_table(["class", "indep. ref 2020 km2 (95 %)", "Phase 04 DW 2020 (95 %)",
                       "map 2020", "indep. ref 2025 km2 (95 %)", "Phase 04 DW 2025 (95 %)",
                       "map 2025", "indep. change 2025-2020 (95 %)"], rows), "",
             f"Independent-reference OA change 2020->2025: {acc['change']['oa_change']['change']:+.3f} "
             f"({acc['change']['oa_change']['change_ci95'][0]:+.3f} to {acc['change']['oa_change']['change_ci95'][1]:+.3f}).", ""]
    (TABLES / "t_independent_areas.md").write_text("\n".join(lines), encoding="utf-8")

    # product comparison table
    lines = ["# Product comparison at the Phase 04 probability sample (3,079 points/year)", "",
             "Agreement between products is not accuracy. Weighted statistics use the Phase 04 "
             "stratum weights; unweighted kappa is computed on the sample confusion table for "
             "descriptive comparison only.", "",
             "## Pairwise agreement (weighted area share)", ""]
    rows = []
    for name, block in comp["pairs"].items():
        for year, met in block.items():
            rows.append([name, year, f"{met['weighted_agreement']:.3f}",
                         f"{met['unweighted_agreement']:.3f}", f"{met['unweighted_kappa']:.3f}",
                         met["n"]])
    lines.append(md_table(["pair", "year", "weighted agreement", "unweighted agreement",
                           "unweighted kappa", "n"], rows))
    lines += ["", "## Design-based area composition (km2, 95 % bootstrap interval)", ""]
    rows = []
    for year in ("2020", "2025"):
        for prod in comp["area_estimates"][year]:
            ae = comp["area_estimates"][year][prod]
            rows.append([year, prod] + [f"{ae['area_km2'][str(k)]:,.0f} ({ae['ci95_km2'][str(k)][0]:,.0f}-{ae['ci95_km2'][str(k)][1]:,.0f})"
                                         for k in CLASSES])
    lines.append(md_table(["year", "product"] + [CLASS4_LONG[k] for k in CLASSES], rows))
    lines += ["", "## Agreement of each product with the independent visual reference (Phase 05 subsample)", "",
              "Same 448 points/year and Phase 05 weights; 95 % bootstrap intervals (500 resamples).", ""]
    rows = []
    for year in ("2020", "2025"):
        for name, met in acc["products_vs_reference"][year].items():
            if name in ("RF", "DW2020", "DW2025", "WC2020", "WC2021"):
                rows.append([year, name, f"{met['oa']:.3f} ({met['oa_ci95'][0]:.3f}-{met['oa_ci95'][1]:.3f})",
                             f"{met['per_class']['1']['ua']:.3f}", f"{met['per_class']['2']['ua']:.3f}",
                             f"{met['per_class']['3']['ua']:.3f}", f"{met['per_class']['4']['ua']:.3f}"])
    lines.append(md_table(["year", "product", "overall agreement with reference (95 %)",
                           "UA bare", "UA veg", "UA built", "UA water"], rows))
    lines += ["", "## Full-area pixel agreement on the display grid (cos-latitude weighted, inside states)", "",
              md_table(["pair", "pixel agreement", "kappa", "n pixels"], [
                  [name, f"{met['pixel_agreement_weighted']:.3f}", f"{met['kappa_weighted']:.3f}", met["n_pixels"]]
                  for name, met in dis["pairs"].items()]), ""]
    (TABLES / "t_product_comparison.md").write_text("\n".join(lines), encoding="utf-8")

    # hotspots table
    lines = ["# Disagreement hotspots (0.25 degree blocks, inside the seven states)", "",
             "Block disagreement fraction is the share of valid display-grid pixels where the two "
             "products differ. Dominant type is the most frequent disagreement category in the block. "
             "`rf_bare_to_veg_share` is the share of block pixels that the RF map changed from bare "
             "2020 to vegetation 2025.", ""]
    for name, block in dis["hotspots"].items():
        lines += [f"## {name}", "",
                  f"{block['n_blocks']} blocks; top-decile threshold {block['threshold_top10_frac']:.3f}. "
                  f"Top-20 dominant types: {block['dominant_types_top20']}. "
                  f"Spearman correlation of block disagreement with RF bare->veg share: "
                  f"{dis['hotspot_correlations'][name]['spearman_disagreement_vs_rf_bare_to_veg']}; "
                  f"with RF veg->bare share: "
                  f"{dis['hotspot_correlations'][name]['spearman_disagreement_vs_rf_veg_to_bare']}.", "",
                  md_table(["lat", "lon", "state", "disagreement", "dominant type", "type share",
                            "bare-veg", "built", "water", "RF bare->veg share"],
                           [[r["lat"], r["lon"], r["state"], f"{r['disagreement_frac']:.3f}",
                             r["dominant_type"], f"{r['dominant_type_share']:.2f}",
                             f"{r['share_bare_veg']:.2f}", f"{r['share_built']:.2f}",
                             f"{r['share_water']:.2f}", f"{r['rf_bare_to_veg_share']:.2f}"]
                            for r in block["top20"]]), ""]
    (TABLES / "t_disagreement_hotspots.md").write_text("\n".join(lines), encoding="utf-8")

    print("wrote figures and tables")


if __name__ == "__main__":
    main()
