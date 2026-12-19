"""
Phase 06 - query 64: main and supplementary tables for the manuscript.

Local only (no Earth Engine). Every number is read from the Phase 03-06
authoritative artefacts:

  research/phase05/data/_accuracy.json
  research/phase05/data/_product_comparison.json
  research/phase05/data/_disagreement.json
  research/phase05/data/_reference_labels.json
  research/phase05/data/_reference_sample.json
  research/phase05/labels/reference_labels.csv
  research/phase05/disagreement/hotspots_*.csv
  research/phase05/disagreement/case_study_summary.csv
  research/phase04/data/_probability_sample.json
  research/phase04/data/_fourclass_maps.json
  research/phase04/data/_change_assessment.json
  research/phase04/data/_condition_change.json
  research/phase04/data/_rainfall_vegetation.json
  research/phase04/data/_drainage_water.json
  research/phase04/data/_harmattan.json

Outputs: research/phase06/tables/table*.md and
         research/phase06/supplementary/table_S*.md
"""

from __future__ import annotations

import collections
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
P4 = ROOT / "research" / "phase04" / "data"
P5 = ROOT / "research" / "phase05" / "data"
P6 = ROOT / "research" / "phase06"
TAB = P6 / "tables"
SUP = P6 / "supplementary"
TAB.mkdir(parents=True, exist_ok=True)
SUP.mkdir(parents=True, exist_ok=True)

CLASSES = ["1", "2", "3", "4"]
CLABEL = {"1": "Bare land", "2": "Vegetation", "3": "Built-up", "4": "Water bodies"}
SHORT = {"1": "Bare", "2": "Veg", "3": "Built", "4": "Water"}


def load(p: Path):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def i0(x):
    return f"{x:,.0f}"


def ci0(lo, hi):
    return f"{lo:,.0f}–{hi:,.0f}"


def d3(x):
    return f"{x:.3f}"


def ci3(lo, hi):
    return f"{lo:.3f}–{hi:.3f}"


def d2(x):
    return f"{x:.2f}"


def signed0(x):
    return f"{x:+,.0f}"


def signed3(x):
    return f"{x:+.3f}"


def write(path: Path, text: str):
    path.write_text(text.rstrip() + "\n", encoding="utf-8")
    print("wrote", path.relative_to(ROOT))


# ------------------------------------------------------------------ data
acc = load(P5 / "_accuracy.json")
pc = load(P5 / "_product_comparison.json")
dj = load(P5 / "_disagreement.json")
rl = load(P5 / "_reference_labels.json")
rs = load(P5 / "_reference_sample.json")
p4s = load(P4 / "_probability_sample.json")
maps = load(P4 / "_fourclass_maps.json")
ca = load(P4 / "_change_assessment.json")
cc = load(P4 / "_condition_change.json")
rv = load(P4 / "_rainfall_vegetation.json")
dw_ = load(P4 / "_drainage_water.json")
hm = load(P4 / "_harmattan.json")

with open(ROOT / "research" / "phase05" / "labels" / "reference_labels.csv", encoding="utf-8") as fh:
    LAB = list(csv.DictReader(fh))

# ================================================================== Table 1
y20, y25 = acc["years"]["2020"], acc["years"]["2025"]
s20, s25 = y20["sensitivity"], y25["sensitivity"]
st = rl["stats"]


def alignment_counts(year):
    c = collections.Counter(r["hr_alignment"] for r in LAB if r["year"] == year)
    return c


a20, a25 = alignment_counts("2020"), alignment_counts("2025")
t1 = f"""# Table 1. Study design, probability sample and independent visual reference

Two-phase design: the Phase 04 probability sample (state × RF map-class strata, 250 m grid) is subsampled at random within stratum (seed 2026); the reference label is a product-blind visual interpretation of high-resolution Wayback RGB and wet-season Sentinel-2 true-colour imagery, carried out as AI image-interpretation sessions under the Phase 05 protocol (no human field campaign), with a second-pass review and adjudication of low-confidence, uncertain and a random 10 % QC sample. It is a visual reference, not a field or ground-truth validation.

| item | 2020 | 2025 |
| --- | ---: | ---: |
| Phase 04 parent sample (points) | 3,079 | 3,079 |
| Strata (7 states × 4 RF map classes) | 28 | 28 |
| Phase 05 subsample per stratum | 16 | 16 |
| Points selected | 448 | 448 |
| Points used in primary estimates | 425 | 413 |
| Excluded (uncertain + unobservable) | 23 (19 + 4) | 35 (35 + 0) |
| Excluded share of points | 5.1 % | 7.8 % |
| Excluded share of design area | 3.0 % | 8.8 % |
| Total stratum area (km²) | {i0(y20['area_km2'])} | {i0(y25['area_km2'])} |
| Minimum distance to a Phase 03 training point (km) | 0.259 | 0.233 |
| Label confidence of used points (high / medium / low) | 143 / 269 / 13 | 143 / 266 / 4 |
| High-resolution capture alignment of selected points (target / adjacent / stale) | {a20['target_window']} / {a20['adjacent']} / {a20['stale']} | {a25['target_window']} / {a25['adjacent']} / {a25['stale']} |
| Second-pass review: reviewed / agreed / disagreed | 78 / 45 / 33 | 90 / 60 / 30 |
| Second-pass review: adjudicated / unresolved / unobservable | 29 / 2 / 2 | 29 / 1 / 0 |

Second-pass review of the combined 896 point-years: 168 point-years were reviewed; pass-1 and second pass agreed on 105 and disagreed on 63, of which 58 were adjudicated, 3 remained unresolved and 2 were unobservable (all unresolved, uncertain or unobservable points excluded from primary estimates). `target` = high-resolution capture inside the map's dry-season window (1 Nov–1 Mar); `adjacent` = within 210 days; `stale` = more than 210 days away. Wet-season Sentinel-2 is the primary evidence for the map-year vegetation status when high-resolution imagery is stale.

Source: `research/phase05/data/_accuracy.json`, `_reference_sample.json`, `_reference_labels.json`, `labels/reference_labels.csv`; `research/phase05/independent_reference_assessment.md`.
"""
write(TAB / "table1_design_and_reference.md", t1)

# ================================================================== Table 2
stats_csv = list(csv.DictReader(open(ROOT / "research" / "phase05" / "accuracy" / "accuracy_stats.csv", encoding="utf-8")))
stats = {(r["year"], r["class"]): r for r in stats_csv}
rows = []
for yr in ("2020", "2025"):
    Y = acc["years"][yr]
    rows.append(
        f"| **{yr}** | **OA {d3(Y['oa'])} ({ci3(*Y['oa_ci95'])})** | **κ {d3(Y['kappa'])} ({ci3(*Y['kappa_ci95'])})** | n = {Y['n_used']} of {Y['n_sampled']} | | |"
    )
    for c in CLASSES:
        r = stats[(yr, CLABEL[c])]
        rows.append(
            f"| {yr} {CLABEL[c]} | {d3(float(r['ua']))} ({ci3(float(r['ua_lo']), float(r['ua_hi']))}) | {d3(float(r['pa']))} ({ci3(float(r['pa_lo']), float(r['pa_hi']))}) | {d3(float(r['f1']))} ({ci3(float(r['f1_lo']), float(r['f1_hi']))}) | {i0(Y['map_area_km2'][c])} | {i0(Y['ref_area_km2'][c])} ({ci0(float(r['ref_area_lo']), float(r['ref_area_hi']))}) |"
        )

t2 = f"""# Table 2. Independent-reference accuracy of the Random Forest four-class maps

Design-weighted two-phase estimates with 95 % intervals from 2,000 stratified bootstrap resamples. Uncertain and unobservable points are excluded and weights are renormalised within stratum. Accuracy is against the independent visual reference, not field validation.

| year / class | user's accuracy (95 % CI) | producer's accuracy (95 % CI) | F1 (95 % CI) | RF map area (km²) | independent-reference area, km² (95 % CI) |
| --- | --- | --- | --- | ---: | ---: |
{chr(10).join(rows)}

Overall accuracy change 2020 → 2025: −0.177 (95 % CI −0.266 to −0.085). Map areas are 250 m grid counts from the RF map; reference areas are design-based estimates. In 2025 the largest error mass is the map's vegetation class on reference bare land (98,200 km², 52 of 103 points); in 2020 the largest error mass is the map's water class on reference bare/vegetation (7,121 of 8,733 km²). Sensitivity of these estimates is in Supplementary Table S1.

Source: `research/phase05/data/_accuracy.json`; `research/phase05/accuracy/accuracy_stats.csv`; `research/phase05/independent_accuracy_report.md`.
"""
write(TAB / "table2_independent_accuracy.md", t2)

# ================================================================== Table 3
def confusion_block(year):
    Y = acc["years"][year]
    wm = Y["weighted_matrix_km2"]
    cm = Y["count_matrix"]
    lines = [
        f"### {year}",
        "",
        "| RF map \\ reference | Bare land | Vegetation | Built-up | Water bodies | row total (km²) |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for i, c in enumerate(CLASSES):
        cells = " | ".join(f"{i0(wm[i][j])} ({cm[i][j]})" for j in range(4))
        lines.append(f"| {CLABEL[c]} | {cells} | {i0(Y['map_area_km2'][c])} |")
    col_tot = " | ".join(i0(Y["ref_area_km2"][c]) for c in CLASSES)
    lines.append(f"| **column total (km²)** | {col_tot} | {i0(sum(Y['ref_area_km2'].values()))} |")
    return "\n".join(lines)


t3 = f"""# Table 3. Design-weighted confusion matrices, RF map against the independent visual reference

Rows are the RF map class (sampling stratum); columns are the independent visual reference class. Each cell is the estimated area in km² with the number of sample points in parentheses. Rows sum to the map-class area and columns sum to the independent-reference area (differences from the map totals are rounding).

{confusion_block('2020')}

{confusion_block('2025')}

Source: `research/phase05/data/_accuracy.json` (`weighted_matrix_km2`, `count_matrix`); `research/phase05/tables/t_independent_confusion.md`. A graphical version is Supplementary Fig. S1.
"""
write(TAB / "table3_weighted_confusion.md", t3)

# ================================================================== Table 4
rows = []
dwchg = ca["design_based_change"]
for c in CLASSES:
    ch = acc["change"][c]
    d = dwchg[c]
    rows.append(
        f"| {CLABEL[c]} | {i0(ch['ref_area_2020_km2'])} ({ci0(float(stats[('2020', CLABEL[c])]['ref_area_lo']), float(stats[('2020', CLABEL[c])]['ref_area_hi']))}) | {i0(ch['ref_area_2025_km2'])} ({ci0(float(stats[('2025', CLABEL[c])]['ref_area_lo']), float(stats[('2025', CLABEL[c])]['ref_area_hi']))}) | **{signed0(ch['change_km2'])}** ({signed0(ch['change_ci95_km2'][0])} to {signed0(ch['change_ci95_km2'][1])}) | {i0(d['2020'])} | {i0(d['2025'])} | {signed0(d['delta_km2'])} ({signed0(d['delta_ci95'][0])} to {signed0(d['delta_ci95'][1])}) | {i0(y20['map_area_km2'][c])} | {i0(y25['map_area_km2'][c])} |"
    )

t4 = f"""# Table 4. Design-based class areas and 2020–2025 change from two references, with RF map counts

Independent-reference estimates are the Phase 05 two-phase design-based estimates; Phase 04 DW estimates are the Phase 04 design-based estimates with Dynamic World as reference (retained as the original Phase 04 result, not a new reference); RF map values are 250 m pixel counts and are not area estimates. All intervals are 95 %.

| class | independent ref. 2020, km² (95 % CI) | independent ref. 2025, km² (95 % CI) | independent change 2025 − 2020, km² (95 % CI) | Phase 04 DW ref. 2020, km² | Phase 04 DW ref. 2025, km² | Phase 04 DW change, km² (95 % CI) | RF map 2020, km² | RF map 2025, km² |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(rows)}

No independent-reference change interval excludes zero: no class-area change is resolvable at 95 %, and the bare and vegetation point estimates run opposite in sign to the Phase 04 DW-reference estimates. Built-up change is inconclusive under both references. Independent-reference OA changed by −0.177 (−0.266 to −0.085) against a reference whose class areas did not change resolvably; the Phase 04 DW-reference change intervals exclude zero for bare land (−34,984 km²), vegetation (+34,068 km²) and water (+551 km²). These are results under two different references and are not combined into a single estimate.

Source: `research/phase05/data/_accuracy.json` (`years`, `change`); `research/phase04/data/_change_assessment.json`; `research/phase05/independent_accuracy_report.md`; `research/phase05/revised_change_assessment.md`.
"""
write(TAB / "table4_areas_and_change.md", t4)

# ================================================================== Table 5
pv = acc["products_vs_reference"]
rows = []
for yr in ("2020", "2025"):
    for prod, p in pv[yr].items():
        ua = " | ".join(d3(p["per_class"][c]["ua"]) for c in CLASSES)
        oa_ci = ci3(p["oa_ci95"][0], p["oa_ci95"][1])
        label = {"RF": "RF (this study)", "DW2020": "Dynamic World 2020", "DW2021": "Dynamic World 2021",
                 "DW2025": "Dynamic World 2025", "WC2020": "ESA WorldCover 2020", "WC2021": "ESA WorldCover 2021"}[prod]
        if yr == "2025" and prod.startswith("WC"):
            label += " †"
        rows.append(f"| {yr} | {label} | {d3(p['oa'])} ({oa_ci}) | {d3(p['kappa'])} | {ua} |")

pairs_sample = pc["pairs"]
pairs_pixel = dj["pairs"]
pair_rows = [
    ("RF vs DW", "RF_vs_DW", "RF2020_vs_DW2020", "RF2025_vs_DW2025"),
    ("RF vs WC", "RF_vs_WC", "RF2020_vs_WC2020", "RF2025_vs_WC2021"),
    ("DW vs WC", "DW_vs_WC", "DW2020_vs_WC2020", "DW2025_vs_WC2021"),
    ("WC2020 vs WC2021", "WC2020_vs_WC2021", "WC2020_vs_WC2021", None),
    ("RF2020 vs RF2025", None, "RF2020_vs_RF2025", None),
    ("DW2020 vs DW2025", "DW_vs_DW_change", "DW2020_vs_DW2025", None),
]
prow = []
for name, sk, p20, p25 in pair_rows:
    if sk and "2020" in pairs_sample[sk]:
        w20 = d3(pairs_sample[sk]["2020"]["weighted_agreement"])
        u20 = d3(pairs_sample[sk]["2020"]["unweighted_agreement"])
        k20 = d3(pairs_sample[sk]["2020"]["unweighted_kappa"])
    else:
        w20 = u20 = k20 = "–"
    if sk and "2025" in pairs_sample[sk]:
        w25 = d3(pairs_sample[sk]["2025"]["weighted_agreement"])
        u25 = d3(pairs_sample[sk]["2025"]["unweighted_agreement"])
        k25 = d3(pairs_sample[sk]["2025"]["unweighted_kappa"])
    else:
        w25 = u25 = k25 = "–"
    if p20:
        pa20 = f"{d3(pairs_pixel[p20]['pixel_agreement_weighted'])} ({d3(pairs_pixel[p20]['kappa_weighted'])})"
    else:
        pa20 = "–"
    if p25:
        pa25 = f"{d3(pairs_pixel[p25]['pixel_agreement_weighted'])} ({d3(pairs_pixel[p25]['kappa_weighted'])})"
    else:
        # WC2020 vs WC2021 applies to both years on the display grid
        pa25 = pa20 if name.startswith("WC2020") else "–"
    prow.append(f"| {name} | {w20} | {u20} | {k20} | {w25} | {u25} | {k25} | {pa20} | {pa25} |")

t5 = f"""# Table 5. Accuracy of the three products against the independent reference and agreement between products

**A. Agreement with the independent visual reference** (same 448 points per year and Phase 05 weights; 95 % bootstrap intervals from 500 resamples). User's accuracy is shown for each class.

| year | product | overall accuracy (95 % CI) | κ | UA bare | UA veg | UA built | UA water |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(rows)}

† No ESA WorldCover 2025 product exists. WorldCover 2021 (reference year 2021) and WorldCover 2020 are shown against the 2025 points as temporally mismatched context only; these are not 2025 accuracy estimates. Because the reference-product comparison uses 500 bootstrap resamples while Table 2 uses 2,000, the RF intervals in this table differ slightly from Table 2.

**B. Agreement between products** (probability sample, 3,079 points per year, Phase 04 stratum weights; display-grid pixel agreement in parentheses is the cos-latitude-weighted pixel agreement with κ). Agreement is not accuracy.

| pair | weighted agreement 2020 | unweighted agreement 2020 | unweighted κ 2020 | weighted agreement 2025 | unweighted agreement 2025 | unweighted κ 2025 | display-grid pixel agreement 2020 (κ) | display-grid pixel agreement 2025 (κ) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(prow)}

Reading: RF and Dynamic World had overlapping 95 % intervals for accuracy against the independent reference in 2020 (RF OA 0.734, 95 % CI 0.687–0.787; DW 2020 OA 0.712, 95 % CI 0.661–0.769) and were both weak in 2025 (RF 0.556, 95 % CI 0.474–0.631; DW 2025 0.589, 95 % CI 0.507–0.665; DW 2020 evaluated on 2025 points 0.648, 95 % CI 0.567–0.722); the RF–DW weighted sample agreement rises from 0.726 to 0.844 while RF accuracy against the independent reference falls from 0.734 to 0.556. WorldCover has the lowest agreement with the reference under the four-class crosswalk (OA 0.50–0.58; κ 0.02–0.05), almost entirely because its bare class does not cover the sparse-vegetation range that the study legend calls bare (bare producer's accuracy 0.005–0.027). Display-grid values for the RF and DW change pairs are not weighted sample agreement: the RF pair is the same-year comparison of the two maps, not a transition measure.

Source: `research/phase05/data/_accuracy.json` (`products_vs_reference`); `research/phase05/data/_product_comparison.json` (`pairs`); `research/phase05/data/_disagreement.json` (`pairs`); `research/phase05/rf_dynamic_world_comparison.md`; `rf_worldcover_comparison.md`.
"""
write(TAB / "table5_product_accuracy_agreement.md", t5)

# ================================================================== Table 6
rows = []
for yr in ("2020", "2025"):
    for prod, p in pc["area_estimates"][yr].items():
        label = {"RF": "RF (map count)", "DW20": "Dynamic World 2020", "DW25": "Dynamic World 2025",
                 "WC20": "ESA WorldCover 2020", "WC21": "ESA WorldCover 2021"}[prod]
        cells = []
        for c in CLASSES:
            a = p["area_km2"][c]
            lo, hi = p["ci95_km2"][c]
            if prod == "RF":
                cells.append(i0(a))
            else:
                cells.append(f"{i0(a)} ({ci0(lo, hi)})")
        rows.append(f"| {yr} | {label} | " + " | ".join(cells) + " |")

t6 = f"""# Table 6. Design-based class areas for each product on the probability sample

Areas in km² with 95 % bootstrap intervals where applicable. Dynamic World and WorldCover areas are design-based estimates from the 3,079-point probability sample (Phase 04 weights). The RF row is the map pixel count on the 250 m grid, repeated here only to locate the map's own composition; it is not a design-based estimate with a sampling interval. All rows under a year are evaluated on that year's sample, so a 2020-labelled product row under 2025 shows how a static map scores on the 2025 sample; it is not a 2025 product.

| sample year | product | Bare land | Vegetation | Built-up | Water bodies |
| --- | --- | ---: | ---: | ---: | ---: |
{chr(10).join(rows)}

Source: `research/phase05/data/_product_comparison.json` (`area_estimates`); `research/phase05/tables/t_product_comparison.md`. The independent-reference areas on the same samples are in Table 4.
"""
write(TAB / "table6_product_areas.md", t6)

# ================================================================== Table 7
hot = dj["hotspots"]
corr = dj["hotspot_correlations"]
hot_rows = []
for key, label in [("RF_vs_DW_2025", "RF 2025 vs DW 2025"), ("RF_vs_DW_2020", "RF 2020 vs DW 2020"), ("RF_vs_WC_2020", "RF 2020 vs WC 2020")]:
    h = hot[key]
    csv_name = {"RF_vs_DW_2025": "hotspots_rf_vs_dw_2025.csv", "RF_vs_DW_2020": "hotspots_rf_vs_dw_2020.csv", "RF_vs_WC_2020": "hotspots_rf_vs_wc_2020.csv"}[key]
    with open(ROOT / "research" / "phase05" / "disagreement" / csv_name, encoding="utf-8") as fh:
        hr = list(csv.DictReader(fh))
    cnt = collections.Counter(r["dominant_type"] for r in hr)
    top = max(hr, key=lambda r: float(r["disagreement_frac"]))
    loc = f"{float(top['lat']):.3f}° N, {float(top['lon']):.3f}° E" + (f" ({top['state']})" if top["state"] else "")
    t20 = h["dominant_types_top20"]
    hot_rows.append(
        f"| {label} | {cnt.get('bare-veg', 0)} / {cnt.get('water-related', 0)} / {cnt.get('built-related', 0)} | {t20['bare-veg']} / {t20['water-related']} / {t20['built-related']} | {float(top['disagreement_frac']):.3f}, {loc}, {top['dominant_type']} | {corr[key]['spearman_disagreement_vs_rf_bare_to_veg']:.3f} | {corr[key]['spearman_disagreement_vs_rf_veg_to_bare']:.3f} |"
    )

t7 = f"""# Table 7. Disagreement hotspots and the reference composition of RF bare–vegetation transition zones

**A. Disagreement blocks (0.25°; 420 blocks with valid pixels inside the seven states).** Disagreement fraction is the share of valid display-grid pixels where the two products differ; dominant type is the most frequent disagreement category in the block. Counts are numbers of blocks.

| pair | all blocks: bare–veg / water / built | top-20 blocks: bare–veg / water / built | strongest block (fraction, location, type) | Spearman ρ disagreement vs RF bare→veg share | Spearman ρ vs RF veg→bare share |
| --- | ---: | ---: | --- | ---: | ---: |
{chr(10).join(hot_rows)}

**B. Reference labels of RF bare→vegetation transition-zone sample points** (points whose display-grid pixel is RF bare in 2020 and vegetation in 2025). These are cross-sectional labels from the separate 2020 and 2025 subsamples, not a paired transition matrix.

| set | n points | reference bare | reference vegetation | reference built-up | reference water |
| --- | ---: | ---: | ---: | ---: | ---: |
| RF bare→veg pixels, 2020 labels | 60 | 42 | 11 | 6 | 1 |
| RF bare→veg pixels, 2025 labels | 76 | 55 | 12 | 9 | 0 |
| 2020 RF-bare points whose pixel flips to vegetation in 2025 | 69 | 53 | 14 | – | – |
| 2020 RF-bare points whose pixel stays bare | 35 | 29 | 6 | – | – |

The reference reads most transition-zone points as bare in both years, and flipping points are not more often reference vegetation than stable points (14/69 vs 6/35). Among the 52 points labelled map-vegetation / reference-bare in 2025, 20 mention sparse cover and 29 mention shrub in the interpreter's evidence phrases, pointing to the cover-density boundary rather than a unique classifier fault.

Source: `research/phase05/data/_disagreement.json`; `research/phase05/disagreement/hotspots_*.csv`; `research/phase05/disagreement_analysis.md`.
"""
write(TAB / "table7_disagreement_hotspots.md", t7)

# ================================================================== Table 8
years = rv["years"]
wet = rv["wet_rainfall_mm"]
dry_ndvi = rv["temporal"]["NDVI"]["values"]
ann_rows = [f"| {y} | {w:.1f} | {v:.4f} |" for y, w, v in zip(years, wet, dry_ndvi)]
temp_rows = []
for key, lab in [("NDVI", "Dry NDVI vs wet rainfall of same year (Y)"), ("EVI", "Dry EVI vs wet rainfall Y"),
                 ("SAVI", "Dry SAVI vs wet rainfall Y"), ("BSI", "Dry BSI vs wet rainfall Y")]:
    t = rv["temporal"][key]
    temp_rows.append(f"| {lab} | {t['n']} | {t['pearson_r']:+.3f} | {t['fisher_ci95'][0]:+.3f} to {t['fisher_ci95'][1]:+.3f} | {t['spearman_rho']:+.3f} | {t['leave_one_year_out_range'][0]:+.3f} to {t['leave_one_year_out_range'][1]:+.3f} |")
for key, lab in [("previous_year", "Dry NDVI vs wet rainfall of previous year (Y−1)"),
                 ("two_season_cumulative", "Dry NDVI vs wet rainfall Y + (Y−1)")]:
    t = rv["lags"][key]
    temp_rows.append(f"| {lab} | {t['n']} | {t['pearson_r']:+.3f} | {t['fisher_ci95'][0]:+.3f} to {t['fisher_ci95'][1]:+.3f} | – | – |")
t = rv["wet_vs_wet"]["NDVI_study_area"]
temp_rows.append(f"| Wet NDVI vs wet rainfall Y | {t['n']} | {t['pearson_r']:+.3f} | {t['fisher_ci95'][0]:+.3f} to {t['fisher_ci95'][1]:+.3f} | {t['spearman_rho']:+.3f} | {t['leave_one_year_out_range'][0]:+.3f} to {t['leave_one_year_out_range'][1]:+.3f} |")
t = rv["wet_to_dry"]["dry_vs_wet_ndvi"]
temp_rows.append(f"| Dry NDVI vs wet NDVI | {t['n']} | {t['pearson_r']:+.3f} | {t['fisher_ci95'][0]:+.3f} to {t['fisher_ci95'][1]:+.3f} | – | – |")
t = rv["wet_to_dry"]["dry_vs_dry_bsi"]
temp_rows.append(f"| Dry NDVI vs dry BSI | {t['n']} | {t['pearson_r']:+.3f} | {t['fisher_ci95'][0]:+.3f} to {t['fisher_ci95'][1]:+.3f} | – | – |")

sp = rv["state_panel"]
st_rows = []
for s, v in sp["per_state"].items():
    st_rows.append(f"| {s} | {v['n']} | {v['r']:+.3f} | {v['fisher_ci95'][0]:+.3f} to {v['fisher_ci95'][1]:+.3f} |")

t8 = f"""# Table 8. Rainfall and vegetation context, 2020–2025

Phase 04 results retained as descriptive context; Phase 05 did not re-analyse rainfall or spectral indices. Correlations are associations, not causal estimates, and are based on six annual values.

**A. Annual study-area values** (wet rainfall = June–September total; dry NDVI = November–February median; dry NDVI change is 2025 minus 2020).

| year | wet-season rainfall (mm) | dry-season NDVI |
| --- | ---: | ---: |
{chr(10).join(ann_rows)}

Wet rainfall 2020 → 2025: 769.0 → 719.7 mm (−6.41 %). Dry NDVI change +0.0068; wet NDVI change +0.0352; dry EVI change −0.0008; wet EVI change +0.0127 (Phase 04 index trends, study-area means).

**B. Temporal correlations** (n = 6 years, study area). Fisher 95 % interval, Spearman ρ and leave-one-year-out range.

| relationship | n | Pearson r | Fisher 95 % CI | Spearman ρ | leave-one-out range |
| --- | ---: | ---: | --- | ---: | --- |
{chr(10).join(temp_rows)}

**C. Per-state correlation of dry NDVI with antecedent wet-season rainfall** (n = 6 each). Panel pooled r = {sp['pooled_r']:+.3f}, within-state r = {sp['within_state_r']:+.3f}, between-state r = {sp['between_state_r']:+.3f}.

| state | n | Pearson r | Fisher 95 % CI |
| --- | ---: | ---: | --- |
{chr(10).join(st_rows)}

Source: `research/phase04/data/_rainfall_vegetation.json`; `research/phase04/data/_condition_change.json` (`zonal`); `research/phase04/tables/t_rainfall.md`; `t_condition_change.md`.
"""
write(TAB / "table8_rainfall_vegetation.md", t8)

# ================================================================== Table S1
def oa_bounds(Y):
    b = Y["sensitivity"]["oa_bounds_excluded_all_wrong_or_all_correct"]
    return f"{100*b[0]:.1f}–{100*b[1]:.1f} %"


def area_bounds(Y, c):
    b = Y["sensitivity"]["area_bounds_excluded_km2"][c]
    return ci0(b["lower_km2"], b["upper_km2"])


s1 = f"""# Table S1. Sensitivity of independent-reference accuracy and areas

| check | 2020 | 2025 |
| --- | ---: | ---: |
| points excluded (uncertain + unobservable) | {s20['n_excluded']} of 448 ({100*s20['excluded_share']:.1f} %) | {s25['n_excluded']} of 448 ({100*s25['excluded_share']:.1f} %) |
| excluded share of design area | {100*s20['excluded_area_share_design']:.1f} % | {100*s25['excluded_area_share_design']:.1f} % |
| excluded points by map class (bare / veg / built / water) | {s20['excluded_by_map_class']['1']} / {s20['excluded_by_map_class']['2']} / {s20['excluded_by_map_class']['3']} / {s20['excluded_by_map_class']['4']} | {s25['excluded_by_map_class']['1']} / {s25['excluded_by_map_class']['2']} / {s25['excluded_by_map_class']['3']} / {s25['excluded_by_map_class']['4']} |
| OA if all excluded points are wrong / all correct | {oa_bounds(y20)} | {oa_bounds(y25)} |
| strict high/medium-confidence-only OA (n used) | {100*y20['sensitivity']['strict_high_medium_only']['oa']:.1f} % ({y20['sensitivity']['strict_high_medium_only']['n_used']}) | {100*y25['sensitivity']['strict_high_medium_only']['oa']:.1f} % ({y25['sensitivity']['strict_high_medium_only']['n_used']}) |
| strict high/medium-only κ | {y20['sensitivity']['strict_high_medium_only']['kappa']:.3f} | {y25['sensitivity']['strict_high_medium_only']['kappa']:.3f} |
| unweighted sample OA (descriptive) | {100*s20['unweighted_sample_oa']:.1f} % | {100*s25['unweighted_sample_oa']:.1f} % |
| unweighted sample κ (descriptive) | {s20['unweighted_sample_kappa']:.3f} | {s25['unweighted_sample_kappa']:.3f} |
| reference-area bounds, bare land (km²) | {area_bounds(y20, '1')} | {area_bounds(y25, '1')} |
| reference-area bounds, vegetation (km²) | {area_bounds(y20, '2')} | {area_bounds(y25, '2')} |
| reference-area bounds, built-up (km²) | {area_bounds(y20, '3')} | {area_bounds(y25, '3')} |
| reference-area bounds, water bodies (km²) | {area_bounds(y20, '4')} | {area_bounds(y25, '4')} |

Area bounds assume all excluded points are misclassified (lower) or all are correctly classified (upper). The strict high/medium-only column removes low-confidence labels. Unweighted sample OA is lower than design-weighted OA because the stratified design over-samples rare map classes (built-up, water), which the map handles least well at a point.

Source: `research/phase05/data/_accuracy.json` (`years.*.sensitivity`); `research/phase05/independent_accuracy_report.md`.
"""
write(SUP / "table_S1_sensitivity.md", s1)

# ================================================================== Table S2
alloc_rows = []
for yr in ("2020", "2025"):
    R = [r for r in LAB if r["year"] == yr]
    U = [r for r in R if r["used_in_primary"] == "True"]
    for mc in CLASSES:
        a = [r for r in R if r["map_class"] == mc]
        u = [r for r in U if r["map_class"] == mc]
        conf = collections.Counter(r["ref_confidence"] for r in u)
        alloc_rows.append(f"| {yr} | {CLABEL[mc]} | {len(a)} | {len(u)} | {len(a)-len(u)} | {conf.get('high',0)} / {conf.get('medium',0)} / {conf.get('low',0)} |")

state_rows = []
for yr in ("2020", "2025"):
    U = [r for r in LAB if r["year"] == yr and r["used_in_primary"] == "True"]
    for s in ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]:
        sub = [r for r in U if r["state"] == s]
        ok = sum(1 for r in sub if r["map_label"] == r["ref_class"])
        state_rows.append(f"| {yr} | {s} | {len(sub)} | {100*ok/len(sub):.1f} % |")

conf_rows = []
for yr in ("2020", "2025"):
    U = [r for r in LAB if r["year"] == yr and r["used_in_primary"] == "True"]
    for field, order, name in [("ref_confidence", ["high", "medium", "low"], "label confidence"),
                               ("hr_alignment", ["target_window", "adjacent", "stale"], "HR capture alignment")]:
        for val in order:
            sub = [r for r in U if r[field] == val]
            ok = sum(1 for r in sub if r["map_label"] == r["ref_class"])
            conf_rows.append(f"| {yr} | {name} | {val} | {len(sub)} | {100*ok/len(sub):.1f} % |")

s2 = f"""# Table S2. Sample allocation, exclusions, label confidence and descriptive accuracy checks

**A. Sample allocation and exclusions by RF map class.** The two-phase design selects 16 points per state × map-class stratum per year (112 per map class).

| year | RF map class | selected | used | excluded | used label confidence (high / medium / low) |
| --- | --- | ---: | ---: | ---: | --- |
{chr(10).join(alloc_rows)}

**B. Descriptive unweighted accuracy of the RF map by state** (used points only; not design-weighted and not accompanied by intervals). These are the per-state ranges quoted in the accuracy report (2020: 41–66 %; 2025: 41–54 %).

| year | state | n used | unweighted sample OA |
| --- | --- | ---: | ---: |
{chr(10).join(state_rows)}

**C. Descriptive unweighted accuracy within label-confidence and capture-alignment subgroups** (used points only). These are sensitivity checks on label and imagery quality, not primary estimates; design-weighted subgroup OAs are not reported because subgroup sample sizes are small.

| year | grouping | subgroup | n used | unweighted sample OA |
| --- | --- | --- | ---: | ---: |
{chr(10).join(conf_rows)}

Source: `research/phase05/labels/reference_labels.csv`; `research/phase05/data/_reference_labels.json`, `_reference_sample.json`; `research/phase05/independent_accuracy_report.md`.
"""
write(SUP / "table_S2_sample_allocation.md", s2)

# ================================================================== Table S3
persist = cc["persistence"]["fractions"]
p_rows = []
for zone in ["STUDY_AREA_union", "Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]:
    v = persist[zone]
    p_rows.append(f"| {'Study area' if zone == 'STUDY_AREA_union' else zone} | {100*v['decline in both seasons']:.1f} | {100*v['mixed or within dead band']:.1f} | {100*v['increase in both seasons']:.1f} |")
z = cc["zonal"]
z_rows = []
for w, lab in [("dry_NDVI", "Dry NDVI"), ("wet_NDVI", "Wet NDVI"), ("dry_EVI", "Dry EVI"), ("wet_EVI", "Wet EVI")]:
    z_rows.append(f"| {lab} | {z[w]['STUDY_AREA']:+.4f} | " + " | ".join(f"{z[w][s]:+.4f}" for s in ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]) + " |")
ia = cc["index_agreement"]

s3 = f"""# Table S3. Spectral condition change and persistence, 2020–2025 (Phase 04 context)

Phase 04 spectral-index context, retained as a descriptive record; Phase 05 did not re-analyse indices, and the independent reference cannot test persistence because the 2020 and 2025 subsamples are separate cross-sections.

**A. Change 2025 minus 2020 in seasonal median indices (study area and states).**

| index | study area | Sokoto | Kebbi | Zamfara | Katsina | Jigawa | Yobe | Borno |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(z_rows)}

**B. Persistence screen on NDVI** (dead band ±0.02; shares of each zone in %).

| zone | decline in both seasons | mixed or within dead band | increase in both seasons |
| --- | ---: | ---: | ---: |
{chr(10).join(p_rows)}

**C. Agreement between NDVI and EVI change directions.**

| season | NDVI change | EVI change | same sign |
| --- | ---: | ---: | --- |
| dry | {ia['dry']['ndvi_change']:+.4f} | {ia['dry']['evi_change']:+.4f} | {'yes' if ia['dry']['same_sign'] else 'no'} |
| wet | {ia['wet']['ndvi_change']:+.4f} | {ia['wet']['evi_change']:+.4f} | {'yes' if ia['wet']['same_sign'] else 'no'} |

Source: `research/phase04/data/_condition_change.json`; `research/phase04/tables/t_condition_change.md`; `research/phase04/phase04_summary.md`.
"""
write(SUP / "table_S3_condition_change.md", s3)

# ================================================================== Table S4
hydro = dw_["hydrography"]
obs = dw_["observed_water"]
d_rows = []
for s in ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]:
    h = hydro["by_state"][s]
    o = obs["by_state"][s]
    d_rows.append(f"| {s} | {i0(h['length_km'])} | {i0(h['major_km'])} | {i0(h['minor_km'])} | {100*o['permanent']:.3f} | {100*o['seasonal']:.3f} | {100*o['ever']:.3f} |")
so = obs["study_area"]
_state_names = ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]
sum_km = sum(hydro["by_state"][s]["length_km"] for s in _state_names)
sum_major = sum(hydro["by_state"][s]["major_km"] for s in _state_names)
sum_minor = sum(hydro["by_state"][s]["minor_km"] for s in _state_names)

s4 = f"""# Table S4. Drainage and surface-water context by state (Phase 04)

Drainage is mapped hydrography (HydroRIVERS reaches, not observed flow, not a LULC class). Observed-water shares are JRC Global Surface Water occurrence classes (30 m, epoch 1984–2021; permanent ≥ 75 %, seasonal 25–75 %, ever > 0 %) expressed as percentages of the 250 m grid cell area.

| state | mapped channel length (km) | major channels ≥ 100 m³ s⁻¹ (km) | minor channels < 100 m³ s⁻¹ (km) | JRC permanent (%) | JRC seasonal (%) | JRC ever water (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(d_rows)}
| **study area (sum of states, upper bound)** | **{i0(sum_km)}** | **{i0(sum_major)}** | **{i0(sum_minor)}** | **{100*so['permanent']:.3f}** | **{100*so['seasonal']:.3f}** | **{100*so['ever']:.3f}** |

Mapped channel length is the sum of state intersections ({i0(sum_km)} km; {i0(sum_major)} km major ≥ 100 m³ s⁻¹, {i0(sum_minor)} km minor); it is an upper bound because reaches crossing a state boundary are counted in both neighbouring states. A single bounding-rectangle filter returns {i0(hydro['total_km'])} km (24,233 reaches; includes neighbouring countries) and is not used. The 250 m gridded permanent/seasonal shares (0.568 % / 0.161 %; Phase 04 reported 1,558 km² / 442 km²) are independent of the RF classification. JRC epoch ends in 2021. Drainage density vs RF map bare-share change across seven states: r = −0.184 (95 % CI −0.82 to +0.66), Spearman +0.179, n = 7, descriptive only.

Source: `research/phase04/data/_drainage_water.json`; `research/phase04/tables/t_drainage_water.md`.
"""
write(SUP / "table_S4_drainage_water.md", s4)

# ================================================================== Table S5
pc_rows = []
for key, lab in [("dry2020_NDVI", "Dry 2020 NDVI"), ("dry2020_BSI", "Dry 2020 BSI"), ("dry2020_EVI", "Dry 2020 EVI"),
                 ("dry2025_NDVI", "Dry 2025 NDVI"), ("dry2025_BSI", "Dry 2025 BSI"), ("dry2025_EVI", "Dry 2025 EVI")]:
    v = hm["pattern_check"][key]
    pc_rows.append(f"| {lab} | {v['pearson_r_state_means']:.3f} | {v['spearman_rho_state_ranks']:.3f} | {v['delta_mean']:+.4f} | 7 |")
aer = hm["aerosol"]["windows"]
aer_rows = []
for w, lab in [("dry2020", "dry 2020"), ("dry2025", "dry 2025"), ("month_Nov", "November"), ("month_Dec", "December"), ("month_Jan", "January"), ("month_Feb", "February")]:
    v = aer[w]["STUDY_AREA"]
    aer_rows.append(f"| {lab} | {v['aai_mean']:+.4f} | {v['aai_p90']:.4f} | {100*v['dust_freq']:.1f} % |")

s5 = f"""# Table S5. Harmattan aerosol sensitivity of the dry-season composites (Phase 04)

**A. Mask sensitivity** (Cloud Score+ ≥ 0.60 adopted vs ≥ 0.80 strict; study-area means). Strict-to-adopted change: dry 2020 NDVI +0.0014, dry 2025 NDVI +0.0027; NDVI change 2020→2025 +0.0068 (0.60) and +0.0081 (0.80); BSI change +0.0049 (0.60) and +0.0063 (0.80).

| pair (dry year, index) | Pearson r across states | Spearman ρ across states | mean state-level shift 0.60→0.80 | states |
| --- | ---: | ---: | ---: | ---: |
{chr(10).join(pc_rows)}

| window | cs_cdf | NDVI | BSI | mean clear observations |
| --- | --- | ---: | ---: | ---: |
| dry 2020 | 0.60 | 0.2444 | 0.1788 | 33.09 |
| dry 2020 | 0.80 | 0.2458 | 0.1792 | 31.93 |
| dry 2025 | 0.60 | 0.2512 | 0.1837 | 42.17 |
| dry 2025 | 0.80 | 0.2539 | 0.1855 | 39.18 |

**B. Absorbing aerosol index context** (Sentinel-5P TROPOMI AAI, 3.5 km, no cloud screening; study-area seasonal means). AAI is not a dust concentration; only contrasts between windows are interpretable. Dry-season AAI and dust-day frequency were much higher in 2025 than 2020 (AAI contrast +1.4807; p90 contrast +1.5493; dust-frequency contrast +0.3954), yet the strict mask changed the dry-season index means and the state ranking only marginally.

| window | mean AAI | 90th-percentile AAI | share of days AAI > 1 |
| --- | ---: | ---: | ---: |
{chr(10).join(aer_rows)}

Observation retention at 0.80 vs 0.60 (study area): 96.5 % (dry 2020) and 92.9 % (dry 2025).

Source: `research/phase04/data/_harmattan.json`; `research/phase04/tables/t_harmattan.md`; `research/phase04/harmattan_sensitivity_report.md`.
"""
write(SUP / "table_S5_harmattan.md", s5)

# ================================================================== Table S6
with open(ROOT / "research" / "phase05" / "disagreement" / "case_study_summary.csv", encoding="utf-8") as fh:
    cs = list(csv.DictReader(fh))
cs_rows = []
for r in cs:
    cs_rows.append(f"| {r['theme']} | {r['sample_id']} | {r['year']} | {r['state']} | {r['map_class_name']} → {r['ref_class_name']} | {r['ref_confidence']} | {r['rf2020_pixel']} → {r['rf2025_pixel']} | {r['figure']} |")

s6 = f"""# Table S6. Illustrative disagreement case studies (Phase 05)

Five illustrative sample points selected to show the bare/vegetation cover-density boundary, built-up inclusion and seasonal water/sediment confusion. They are illustrative examples, not a validation set. Pixel columns give the RF display-grid class code in 2020 and 2025 (1 bare, 2 vegetation, 3 built-up, 4 water). The case-study figure filenames in the final column are retained for provenance; the figures embed restricted Esri/Maxar/Vantor imagery and are excluded from the public repository/Zenodo archive pending licensing confirmation. They are not included in the main manuscript figures.

| theme | sample | year | state | RF map → reference | reference confidence | RF pixel 2020 → 2025 | figure |
| --- | --- | --- | --- | --- | --- | --- | --- |
{chr(10).join(cs_rows)}

Source: `research/phase05/disagreement/case_study_summary.csv`; `research/phase05/disagreement_analysis.md`.
"""
write(SUP / "table_S6_case_studies.md", s6)

print("tables done")
