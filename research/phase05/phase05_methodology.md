# Phase 05 methodology

Phase 05 tests the Phase 04 four-class Random Forest (RF) maps against an
independent visual reference, compares the RF maps with Dynamic World (DW) and
ESA WorldCover (WC) as products rather than as truth, examines where and why the
products disagree, and reassesses the Phase 04 change findings. It stops at a
checkpoint: no manuscript, no new classifier, no new rainfall analysis.

The central distinction is:

* **Agreement** - how often two products give the same label. Phase 04 reported
  RF-DW agreement and called it accuracy-like; it is not independent accuracy.
* **Accuracy against the independent reference** - how often the RF map (or DW,
  or WC) matches a blind visual interpretation of independent imagery at
  probability-sample points. This still is not field validation, but it is
  independent of the three map products and of the training labels.

All Phase 05 results use the Phase 04 four-class legend and crosswalk:

| code | class | Phase 04 definition |
| --- | --- | --- |
| 1 | Bare land | exposed soil, sand, rock, including sparse/scattered vegetation |
| 2 | Vegetation | grassland, shrub, woodland, trees, cropland, flooded vegetation |
| 3 | Built-up | settlements and other impervious surfaces |
| 4 | Water bodies | open surface water (including seasonal open water) |

The mapped RF product is the Phase 03 seven-class RF collapsed through
`SEVEN_TO4`. DW is collapsed through `DW_TO4` (DW 3 flooded vegetation becomes
vegetation; DW 8 masked). WC is collapsed from its native classes (10,20,30,40,
90,95,100 to vegetation; 50 to built-up; 60 to bare; 80 to water).

---

## 1. What was reused and what was new

| element | Phase 05 treatment |
| --- | --- |
| RF maps | reused Phase 04 display rasters `research/phase04/data/class_2020.npy`, `class_2025.npy` (790 x 2280; 250 m accounting grid; 274,379.6 / 274,380.7 km2) |
| RF composites/features | reused Phase 03/04 caches; no RF retraining |
| parent sample | reused Phase 04 probability sample (`_probability_sample.json`): 3,079 points per year, 28 state x map-class strata, seed 2024, 100 m training-exclusion buffer; realized 110 per stratum even though the Phase 04 metadata says `n_per_stratum = 100` |
| independent reference | new two-phase subsample of 448 points/year (16 per stratum), labels interpreted blind from imagery |
| new Earth Engine work | (a) adding WC 2020 labels to the existing Phase 04 sample (`55a`); (b) rendering DW/WC display-grid rasters (`56`) for maps and pixel disagreement; no rainfall or spectral-index re-analysis |
| comparison and disagreement | new, on the Phase 04 probability sample and on the common display grid |
| change reassessment | new synthesis of independent-reference areas and existing Phase 04 spectral/rainfall results |

The two-phase subsample keeps the parent strata and probabilities. With
`m_hs = 16` used per stratum, the design weight is `w_hs = A_hs / 16`, where
`A_hs` is the stratum area from the parent sample design (equal to the RF map
class area within the state). Excluded points (`uncertain` or `unobservable`)
have weight zero in the primary estimator and weights are renormalised within
stratum to `A_hs / m_used`, so the stratum total remains `A_hs`. This is the
standard two-phase / renormalised design estimator and is documented in
`independent_reference_protocol.md`.

---

## 2. Independent reference:

### 2.1 Sample

`50_reference_sample.py` draws 16 points per year from each of 28 strata
without replacement (seed 2026): 448 point-years per year, 896 total. The
Phase 04 sample is the frame, so the Phase 04 inclusion probabilities and
training-exclusion checks are inherited. Re-checked minimum distance to a
Phase 03 training point: 0.259 km (2020) and 0.233 km (2025), both above the
0.10 km exclusion threshold; zero selected points are training points.

Data: `data/_reference_sample.json` (sample rows, stratum areas, weights, parent
index; product labels kept only for later comparison).

### 2.2 Evidence

`51_acquire_evidence.py` fetches, per point-year, blind chips centred on the
sample point (magenta cross, open centre; no map, DW, WC, state or coordinate
labels):

* **High-resolution RGB**: Esri World Imagery Wayback public tile service,
  192 px at zoom 17 (~300 m across), nearest available acquisition to the map's
  dry-season window. Imagery (c) Esri, Maxar, Earthstar Geographics and
  contributors; tiles are cached in the temp directory and never committed or
  redistributed. Capture date, sensor, provider and resolution are read from
  the Wayback metadata layer per point.
* **Sentinel-2 wet-season true colour**: Copernicus Sentinel-2 L2A SR
  Harmonized median composite, Cloud Score+ >= 0.60, B4/B3/B2, 144 px over
  0.016 deg (~1.8 km), 1 Jun - 1 Oct of the map year. All 896 wet chips have
  valid fraction 1.0.

Additional context was acquired only for the review/adjudication and case-study
sets (`52b`, `52c`): Sentinel-2 dry-season true colour and a Landsat 8/9
Collection 2 L2 wet-season median chip. The blind pass-1 interpreter saw HR RGB
(TOP) and S2 wet (BOTTOM) only. Reviewers saw HR, S2 wet, S2 dry and Landsat
wet in that order.

Data: `data/_evidence_metadata.json` (one record per point with HR release,
capture date, sensor/provider/resolution, alignment and S2 valid fraction).
Imagery chips live only in
`C:/Users/louis/AppData/Local/Temp/opencode/phase05/chips/{2020,2025}/`.

### 2.3 Blind interpretation and label resolution

Sheets (`52_contact_sheets.py`, `52b_review_sheets.py`,
`52c_adjudication_sheets.py`) are 3x3 pass-1 contact sheets or 2x2 review /
adjudication sheets with opaque sample IDs. Interpretation is visual, not
field verification, and never uses RF, DW, WC or training labels.

* **Pass 1** (`data/interpretation/pass1/*.json`, 100 sheets): every point-year
  gets class 1-4, confidence high/medium/low, an `uncertain` flag, a short
  evidence phrase, or `null` if unobservable.
* **Review set** (168 points: all pass-1 low-confidence, uncertain or
  unobservable points plus a random 10 % of medium/high points, seed 2027):
  reviewed blind to the first label; records in
  `data/interpretation/review/*.json`.
* **Adjudication** (all pass-1/review disagreements: 63 records, 17 sheets):
  third pass sees both candidates and the evidence, plus the four-panel
  context; records in `data/interpretation/qc/*.json`.

Rules (`53_reference_labels.py`, fixed in the protocol):

1. pass-1 point not in review -> pass-1 label;
2. review agrees with pass 1 -> accepted, lower of the two confidences;
3. review disagrees -> adjudicated label if adjudication resolves it;
4. still unresolved -> keep candidate but flag `uncertain` and exclude;
5. `null` / unobservable -> no class forced, excluded.

Final labels: `data/_reference_labels.json`, `labels/reference_labels.csv`
(896 rows). Per-point fields include sample ID, year, coordinates, stratum,
map class, weight, pass-1/review/adjudication evidence, final class, confidence,
uncertain/unobservable flags, HR source/date/sensor/alignment, S2 wet window and
valid fraction.

### 2.4 Evidence-quality caveat

Historical sub-metre imagery over the Sahel is unevenly dated. By year, HR
alignment to the map's dry-season window was:

| alignment | 2020 (n=448) | 2025 (n=448) |
| --- | ---: | ---: |
| target_window (1 Nov - 1 Mar) | 186 | 48 |
| adjacent (within 210 days) | 131 | 69 |
| stale (>210 days) | 131 | 331 |

There is no World Imagery Wayback release with wall-to-wall 2025/26 dry-season
coverage in the study area; the latest release carries newest available imagery
but only 48 points are inside the target window for 2025. Stale HR is used as
context only; the S2 wet-season panel is the primary evidence for vegetation
status in the map year. In 2020 HR captures span 2012-2021 (233 in 2020, 117
in 2021); in 2025 they span 2017-2026 (224 in 2025, 101 in 2024). The imagery
assessment is therefore an interpretation of the best available evidence, not a
uniformly dated reference.

Four 2020 points are unobservable: 2020_0233 and 2020_0236 have a missing HR
tile, and 2020_0263 and 2020_0424 have blank/obscured chips at the cross in the
blind pass. No labels are forced for them. Two other blank-HR points were
adjudicated to bare from S2 dry/Landsat context; this conservative treatment is
listed in the limitations.

---

## 3. Class definitions and the sparse-vegetation tension

The Phase 04 legend defines bare land to include sparse vegetation, and leaves
"sparse" as a cover-density judgement rather than a numerical threshold. The
protocol makes this explicit: isolated shrub or grass specks on otherwise bare
ground at the cross are bare; green field/grass cover dominating the immediate
point area and wet-season panel is vegetation; flooded vegetation is vegetation,
not water.

This is **consistent with the Phase 04 legend text but inconsistent with the
Phase 04 DW crosswalk**: `DW_TO4` maps DW grass, shrub/scrub and cropland to
vegetation, so any non-zero sparse herbaceous/shrub cover read by DW becomes
vegetation. The independent interpreter uses a visibly higher bare threshold
than DW and often than the RF map. This definitional tension is a first-order
cause of the RF/DW versus visual-reference divergence, especially along the
Sahelian bare/vegetation transition. It is reported prominently in
`independent_accuracy_report.md`, `rf_dynamic_world_comparison.md`, and
`revised_change_assessment.md`; it cannot be resolved inside Phase 05 without
changing the legend.

Other decision rules: bare = exposed pale sand/soil/rock, fallow field
predominantly bare at the cross in wet S2; vegetation = green/dark wet-S2 cross
or clear HR crop/grass/shrub/tree canopy (green wet-season grass is vegetation
even if dry-season HR is brown); built-up = roofs/compounds/roads occupying the
immediate point, not one isolated hut; water = open surface water visible at the
point in either dated panel (seasonal open water counts), excluding wet mud,
dry riverbed, irrigated field and flooded vegetation.

---

## 4. Accuracy estimation

`54_accuracy.py` computes design-weighted confusion matrices (rows = RF map
class / stratum, columns = independent reference), and from them OA, kappa,
per-class user's accuracy (precision), producer's accuracy (recall), F1 and
design-based reference areas. 95 % intervals are 2,000 stratified bootstrap
resamples: for each year, resample points with replacement within each stratum
and renormalise to `A_hs / m_used_boot`; recompute the full matrix and derived
statistics. The per-year accuracy change uses paired bootstrap replicates of the
two years' matrices (the samples are independent across years, the change
interval is formed from the same replicate draws).

Sensitivity checks:

* exclusion bounds: OA if all excluded points were wrong vs all correct;
* strict high/medium-confidence-only OA and areas;
* unweighted sample confusion matrix and OA (descriptive; not the estimator);
* excluded share by map class and by design area.

Product-vs-reference confusion matrices use the same subsample, rows = product
class, columns = independent reference, same renormalised weights and 500
stratified bootstrap resamples for product intervals. They are not directly
comparable with the 2,000-resample primary RF intervals except that the primary
RF 2020/2025 OA matches the product-vs-reference RF rows.

Reference area change is `area_2025 - area_2020` with bootstrap intervals; a
change is called resolvable only if the 95 % interval excludes zero.

---

## 5. Product comparison

`55a_wc2020_labels.py` adds WC 2020 labels to the existing parent sample.
Verified Earth Engine availability: `ESA/WorldCover/v100` is 2020 and `v200` is
2021; there is no WC 2025 product. WC 2020 is temporally aligned with RF 2020;
RF 2025 versus WC 2021 (or WC 2020) is temporally mismatched and used as
context only.

`55_product_comparison.py` computes, on the full Phase 04 probability sample
(3,079 points/year, weight `N_hs/n_hs`):

* pairwise agreement (weighted by design; unweighted and unweighted kappa for
  description);
* design-based class areas for RF, DW2020, DW2025, WC2020, WC2021 with bootstrap
  intervals;
* class-specific agreement tables and confusion matrices;
* product-vs-independent-reference OA/UA/PA/F1 on the Phase 05 subsample.

`56_product_maps.py` renders the DW/WC rasters on the same 3x2 tile layout,
grid and palette as the Phase 04 RF display maps. `57_disagreement.py` computes
full-area pixel agreement, weighted kappa, class-specific pixel agreement,
0.25-degree block disagreement hotspots (420 blocks inside the seven states),
dominant disagreement type per block, and Spearman correlations with RF
bare-to-vegetation and vegetation-to-bare change shares. Agreement is not
accuracy and a majority class is not truth.

---

## 6. Disagreement and case studies

`57_disagreement.py` produces:

* weighted pixel agreement matrices for RF-DW 2020/2025, RF-WC 2020/2025,
  DW-WC, RF 2020-RF 2025, DW 2020-DW 2025, WC 2020-WC 2021;
* 0.25-degree hotspot tables for RF-vs-DW 2025, RF-vs-DW 2020, RF-vs-WC 2020;
* agreement and hotspot maps (`fig_product_agreement_maps.png`,
  `fig_disagreement_hotspots.png`).

`59_case_studies.py` selects one illustrative point per theme - bare/vegetation
confusion, sparse-vegetation/bare confusion, vegetation/built-up,
water/seasonal water, and an RF 2020-bare -> 2025-vegetation point - requiring
four cached imagery panels and display-pixel consistency with the sample's map
class. Preferred points were fixed after inspecting candidates:

| theme | sample | year | state | map -> reference | role |
| --- | --- | --- | --- | --- | --- |
| bare_to_veg | 2020_0206 | 2020 | Borno | bare -> vegetation | RF 2020 bare, RF 2025 vegetation; reference 2020 vegetation |
| bare_veg | 2025_0428 | 2025 | Borno | bare -> vegetation | RF bare vs reference vegetation |
| sparse_veg | 2025_0239 | 2025 | Yobe | vegetation -> bare | RF vegetation vs reference bare (sparse cover) |
| veg_built | 2020_0187 | 2020 | Kebbi | built-up -> vegetation | high-confidence reference vegetation, RF built |
| water | 2020_0298 | 2020 | Kebbi | water -> bare | pale sand/mud bar beside dark water; RF water |

Each figure has HR, S2 wet, S2 dry, Landsat wet on top and RF 2020, RF 2025,
DW map-year, WC map-year (~11 km crops) below. Case studies are illustrative,
not validation of any product.

---

## 7. Reassessment

`revised_change_assessment.md` compares each Phase 04 conclusion with the Phase
05 independent-reference estimate. The comparison is deliberately asymmetric:
Phase 04 estimates are design-based with DW as reference; Phase 05 estimates are
design-based with the independent visual reference; map counts are not area
estimates. No Phase 04 claim is retained merely because it agrees with the map,
and no Phase 05 claim is forced to agree with Phase 04. Existing Phase 04
spectral/rainfall/harmattan results are treated as context; no rainfall series
is re-analysed because the interpretation changes are about reference labels,
not about the rainfall signal.

---

## 8. Reproducibility, logging and artefacts

Scripts (all in `research/phase05/scripts/`, run with
`.venv\Scripts\python.exe`):

| script | purpose | Earth Engine |
| --- | --- | --- |
| `50_reference_sample.py` | two-phase subsample, weights, off-repo blind manifest | no (reads Phase 04 data) |
| `51_acquire_evidence.py` | Esri Wayback HR chips + metadata, S2 wet chips | yes (S2 chips) |
| `52_contact_sheets.py` | 3x3 blind pass-1 sheets | no |
| `52b_review_sheets.py` | review set sheets; on-demand S2 dry + Landsat wet chips | yes (context chips) |
| `52c_adjudication_sheets.py` | adjudication sheets | no |
| `53_reference_labels.py` | compile pass 1 / review / adjudication to final labels | no |
| `54_accuracy.py` | design-weighted confusion, accuracy, areas, bootstrap | no |
| `55a_wc2020_labels.py` | add WC 2020 sample labels; verify no 2025 product | yes |
| `55_product_comparison.py` | product agreement, areas, product-vs-reference | no (local rasters/labels) |
| `56_product_maps.py` | DW/WC display-grid rasters | yes (renders) |
| `57_disagreement.py` | full-area agreement, hotspots, hotspot figures | no |
| `58_tables_figures.py` | Markdown tables and figures | no |
| `59_case_studies.py` | case-study figures/locations | no (cached chips; extra chips fetched separately via `52b.ensure_chips`) |

Earth Engine project `dazzling-sector-517617-i1`; deadline 900 s, retries 2.
Cache reuse: Phase 03/04 composites and RF rasters; no new Phase 03 composites,
no RF retraining, no rainfall queries. The only new EE sample query is WC 2020
labels; the new renders are DW/WC display rasters and the context chips for
review/case studies. The operations and their outcomes are appended to
`research/feasibility/gee_query_log.md`.

Artefacts:

* reports: this file, `independent_reference_protocol.md`,
  `independent_reference_assessment.md`, `independent_accuracy_report.md`,
  `rf_dynamic_world_comparison.md`, `rf_worldcover_comparison.md`,
  `disagreement_analysis.md`, `revised_change_assessment.md`,
  `phase05_summary.md`;
* data: `data/*.json`, `labels/reference_labels.csv`,
  `accuracy/accuracy_stats.csv`, `accuracy/independent_areas.csv`,
  `confusion/*.csv`, `comparison/*.csv`, `disagreement/*.csv`;
* tables: `tables/t_*.md`; figures: `figures/fig_*.png`.

Private/restricted Esri chips and sheet images are intentionally not committed.
Esri attribution/licensing is recorded in `data/_evidence_metadata.json` and
`data/_run51.log`, and repeated in the reference assessment.

---

## 9. Known limitations carried into every Phase 05 report

1. **No field validation.** Independent visual interpretation of 0.3-0.5 m and
   10 m imagery has its own error and is not ground truth.
2. **Temporal mismatch of HR.** 81 % of 2025 HR chips are stale (>210 days from
   the map dry-season window), against 29 % in 2020. Wet-season S2 is same-year
   but same-sensor as DW.
3. **Sparse-vegetation definition.** The reference applies a visibly higher bare
   threshold than DW and often than RF; this is a legend/crosswalk problem, not
   only a classifier problem.
4. **Seasonal water.** Wet-season open water can differ from annual-mode DW;
   water is rare and hard to interpret at a point.
5. **Small subsample.** 16 points per stratum (425/413 used per year) gives wider
   intervals than Phase 04; excluded points are not forced.
6. **No paired transition reference.** Phase 05 subsamples for 2020 and 2025 are
   separate cross-sections (only 47 rounded coordinates overlap); transition
   statements are therefore based on separate-year areas and point-level
   evidence, not a paired reference transition matrix.
7. **WorldCover has no 2025 product.** RF 2025 vs WC 2020/2021 comparisons are
   context only.
8. **Agreement is not accuracy.** RF-DW and RF-WC agreement, and hotspot maps,
   are product comparisons; they do not validate either product.
