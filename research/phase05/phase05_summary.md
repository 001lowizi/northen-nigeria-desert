# Phase 05 summary and checkpoint

Phase 05 independently validated the Phase 04 four-class RF LULC maps (2020,
2025), compared RF with Dynamic World (DW) and ESA WorldCover (WC), located and
explained product disagreement, and reassessed the Phase 04 change findings
against an independent visual reference. It stops at this checkpoint: no
manuscript, no new classifier, no rainfall re-analysis.

This file answers the checkpoint questions directly. Supporting detail is in
the eight reports and the tables/figures index at the end.

---

## Q1. How accurately does the RF map reproduce the independent labels?

Design-weighted against the blind visual reference (2,000 stratified bootstrap;
uncertain/unobservable points excluded and weights renormalised within stratum):

| year | OA (95 %) | kappa (95 %) | used / sampled |
| --- | ---: | ---: | ---: |
| 2020 | **0.734** (0.677-0.784) | **0.476** (0.381-0.564) | 425 / 448 |
| 2025 | **0.556** (0.483-0.638) | **0.173** (0.100-0.259) | 413 / 448 |
| change | **-0.177** (-0.266 to -0.085) | - | - |

So: reasonable in 2020, weak in 2025, and the drop is statistically
resolvable. Exclusion bounds are 71.4-74.4 % (2020) and 50.9-59.8 % (2025);
strict high/medium-confidence OA 72.7 % and 55.4 %. Against the same reference,
DW2020 scores 0.712 (2020 points) and 0.589 (2025 points), DW2020-on-2025
0.648, WC2020 0.578, WC2021 0.510 - so **RF is not more accurate than DW**,
and the 2025 weakness is specific to the RF map.

Not field validation. See `independent_reference_assessment.md`.

---

## Q2. Which classes are reliable?

| class | 2020 UA / PA / F1 | 2025 UA / PA / F1 | verdict |
| --- | --- | --- | --- |
| Vegetation | 0.740 / 0.872 / 0.800 | 0.550 / 0.880 / 0.677 | **most reliable**; best PA both years, UA falls in 2025 as the class absorbs reference bare |
| Bare land | 0.803 / 0.543 / 0.648 | 0.725 / **0.213** / 0.329 | reliable where the map says bare; **2025 PA collapse is the single largest failure** |
| Built-up | 0.505 / 0.823 / 0.626 | 0.392 / 0.956 / 0.556 | high PA, low UA - the map over-maps built-up; small area, wide intervals |
| Water bodies | 0.183 / 0.574 / 0.278 | 0.167 / 0.710 / 0.270 | **least reliable in both years**; RF maps 4-5x more water than DW or the reference |

Short form for a paper: *vegetation is the only class with F1 > 0.67 in both
years; water is unusable for area statements; 2025 bare land is largely missed
by the map.*

---

## Q3. How do RF, DW and WC compare?

**Agreement (product vs product, full sample / display grid):**
RF-DW 0.726 (2020) / 0.844 (2025) weighted sample; pixel 0.755 / 0.832, kappa
0.437 / 0.416. RF-WC 0.680 / 0.806 sample; pixel 0.691 / 0.828 but kappa only
0.064 / 0.118. DW-WC 0.742 / 0.868. WC2020-WC2021 0.991 / 0.994 (versions
identical).

**Accuracy against the independent reference (same points, same weights):**

| year | RF | DW (own year) | DW (2020 map) | WC2020 | WC2021 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2020 points | 0.734 | 0.712 | - | 0.578 | 0.581 |
| 2025 points | 0.556 | 0.589 | 0.648 | 0.501 | 0.510 |

**Areas (design-based):** bare - WC ~2-3k km2 (1 % of the area), DW 34-70k,
RF 39-76k, independent reference 112-133k; vegetation - WC 268k, DW 200-234k,
RF 183-218k, reference 136-156k; built - RF ~2x DW; water - RF ~4x DW, DW
closest to reference.

**Headline:** RF > DW > WC in 2020 (overlapping RF/DW intervals); DW2020 >
DW2025 > RF > WC on 2025 points. WC has no 2025 product (only v100=2020,
v200=2021) and, under the Phase 04 crosswalk, maps ~98 % of the region as
vegetation. The four products disagree about *how much of the Sahel is bare* by
two orders of magnitude at the WC end - a legend/crosswalk finding, not noise.

---

## Q4. Where do the products disagree most?

* **Bare/vegetation boundary dominates everything.** Top-20 hotspot blocks:
  RF-DW 2025 = 19 bare-veg / 1 water; RF-DW 2020 = 15 bare-veg / 5 water;
  RF-WC 2020 = 20 bare-veg / 0 built. Strongest block 13.025 N, 10.365 E
  (Yobe) at 0.538 (RF-DW2025) and 0.955 (RF-WC2020).
* **Disagreement tracks the RF map's own bare->vegetation change**: Spearman
  0.699 (RF-DW 2025), 0.773 (RF-DW 2020), 0.905 (RF-WC 2020).
* **Second type: seasonal water vs annual water call** (5 of top-20 RF-DW
  2020 blocks; e.g. 13.525 N, 12.872 E at 0.677).
* **Built-up**: scattered, never a top-20 block, but RF maps ~2x DW's built.
* **Causes, in order:** sparse-vegetation definitional threshold (Phase 04
  legend says bare includes sparse vegetation, `DW_TO4` sends DW grass/shrub/
  cropland to vegetation); seasonal water/sediment; 250 m aggregation vs 10 m
  input; RF's multi-date features vs DW's annual model. Not a crosswalk bug -
  labels/IDs/weights are internally consistent.
* **Transition zones are not reference vegetation**: of sample points whose
  display pixel is RF bare->vegetation, 42/60 (2020) and 55/76 (2025) are
  reference *bare*; flipping pixels are no greener than stable ones (53/69 vs
  29/35 reference bare).

Figures: `fig_disagreement_hotspots.png`, `fig_product_agreement_maps.png`,
five `fig_case_*.png` + `fig_case_locations.png`.

---

## Q5. Which Phase 04 areas / vegetation-increase claims are supported?

| Phase 04 claim | Phase 05 independent reference | verdict |
| --- | --- | --- |
| bare -34,984 km2 (CI excludes 0) | bare +20,825 (-5,066 to +46,087) | **not supported; opposite direction** |
| vegetation +34,068 km2 (CI excludes 0) | vegetation -19,418 (-44,203 to +6,189) | **not supported; opposite direction** |
| built +366 (inconclusive) | built -926 (-2,280 to +380) | **agrees: inconclusive** |
| water +551 (CI excludes 0) | water -479 (-3,852 to +2,097) | **not supported** |
| bare->veg hotspots (36 of top 40) | hotspots real as map behaviour; reference reads them as bare/vegetation boundary | **re-describe as boundary hotspots, not recovery** |
| rainfall-dry NDVI r=+0.845 | not re-analysed; interpret as spectral/product relationship only | **retained, weakened as cover claim** |
| wet-season greening > persistent recovery | not testable (separate cross-sections); consistent with reference showing no class change | **strengthened as spectral, class framing weakened** |

Phase 04's own caveat - that the change "is consistent with a boundary shift
between sparse vegetation and bare soil, plus a wet-season productivity
increase that Dynamic World reads as a class change" - is the interpretation
Phase 05 independently supports. The headline class-change framing is not.

---

## Q6. Which conclusions can enter a paper?

**Publishable now (supported):**

1. Independent-reference accuracy of the RF maps: OA 0.734 / 0.556, kappa
   0.476 / 0.173, resolvable decline; per-class UA/PA/F1 with intervals.
2. Vegetation is the most reliable class; water the least; 2025 bare PA 0.21.
3. No class-area change 2020->2025 is resolvable under the independent
   reference; built-up remains inconclusive (as Phase 04 said).
4. RF is not more accurate than DW against an independent reference; Phase 04's
   0.726/0.844 are RF-DW agreement, not accuracy.
5. Product disagreement is structured along the bare/vegetation cover-density
   boundary and seasonal water (hotspot tables, Spearman 0.70-0.91).
6. Bare extent is legend-dependent: WC ~1 %, DW 13-26 %, RF 13-28 %, independent
   visual reference 41-48 % of the study area - a methodological finding about
   dryland LULC change detection.
7. Wet-season greening / productivity increase is a better description of the
   observed signal than class-level vegetation recovery.
8. The five case studies as illustrative figures of boundary, sparse-vegetation,
   built-up and seasonal-water confusion.

**Must be withdrawn or heavily qualified:**

1. "Bare land decreased ~35,000 km2" as an independent result.
2. "Vegetation increased ~34,000 km2" as an independent result.
3. "Water increased ~551 km2" as an independent result.
4. Bare->vegetation hotspot blocks as observed recovery / reversal of
   desertification.
5. Any accuracy claim from RF-DW agreement, or any claim that RF beats DW.

**Keep with Phase 04 caveats:** rainfall-vegetation covariation (spectral),
Harmattan sensitivity (small, rank-stable), hydrography incompleteness.

---

## Q7. Limitations

1. **No field validation.** Independent visual interpretation of 0.3-0.5 m and
   10 m imagery has its own error; 58 of 896 point-years were excluded as
   uncertain/unobservable rather than forced.
2. **High-resolution imagery dating.** 2025: 74 % of HR chips are stale
   (>210 days from the map dry-season window), only 48/448 inside the target
   window; 2020 much better (71 % target/adjacent). Wet-season S2 is same-year
   but same-sensor as DW.
3. **Sparse-vegetation definitional tension.** The reference applies a visibly
   higher bare threshold than DW and often than RF; part of the bare/vegetation
   error is legend/crosswalk, not classification. Cannot be resolved inside
   Phase 05.
4. **Small subsample.** 16 points per stratum (425/413 used) gives wide
   intervals, especially for water and built-up.
5. **No paired transition reference.** 2020 and 2025 subsamples are separate
   cross-sections (47 rounded coordinates overlap), so no reference transition
   matrix or persistence statistic.
6. **Seasonal water** is hard to interpret at a point and product definitions
   differ (annual DW vs dry-season RF).
7. **No WorldCover 2025**; RF 2025 vs WC 2020/2021 is temporally mismatched
   context only.
8. **Agreement is not accuracy**; majority class is not truth; map pixel counts
   are not area estimates.
9. **No rainfall re-analysis** was performed; rainfall statements are Phase 04
   results re-interpreted, not re-derived.

---

## Q8. Publication-ready maps, tables and figures

**Figures** (`research/phase05/figures/`):

| figure | content |
| --- | --- |
| `fig_independent_accuracy.png` | OA/kappa with intervals, per-class UA/PA/F1, 2020 vs 2025 |
| `fig_independent_confusion.png` | weighted confusion matrices both years |
| `fig_independent_areas.png` | reference vs Phase 04 DW vs map areas with change intervals |
| `fig_product_accuracy_vs_reference.png` | RF/DW/WC accuracy against the independent reference |
| `fig_product_area_comparison.png` | 4-class area comparison across products and years |
| `fig_product_agreement_maps.png` | full pairwise agreement maps on the display grid |
| `fig_disagreement_hotspots.png` | 0.25-deg hotspot maps with dominant disagreement type |
| `fig_case_bare_to_veg.png`, `fig_case_bare_veg.png`, `fig_case_sparse_veg.png`, `fig_case_veg_built.png`, `fig_case_water.png` | five illustrative case studies (HR, S2 wet/dry, Landsat + RF/DW/WC crops) |
| `fig_case_locations.png` | case-study locations on the study-area map |

> **Archive note (19 December 2026).** The six `fig_case_*.png` files listed
> above embed restricted Esri/Maxar/Vantor imagery and are excluded from the
> public repository/Zenodo archive; the filenames are retained here as part of
> the Phase 05 record. Table S6 and the textual case descriptions remain. See
> [`DATA_AVAILABILITY.md`](../../DATA_AVAILABILITY.md).

**Tables** (`research/phase05/tables/`): `t_independent_accuracy.md`,
`t_independent_confusion.md`, `t_independent_areas.md`,
`t_product_comparison.md`, `t_reference_summary.md`,
`t_disagreement_hotspots.md`.

**Machine-readable:** `accuracy/*.csv`, `confusion/*.csv`,
`comparison/*.csv`, `disagreement/*.csv`, `labels/reference_labels.csv`,
`data/_accuracy.json`, `data/_product_comparison.json`,
`data/_disagreement.json`, `data/_reference_labels.json`,
`data/_reference_sample.json`, `data/_evidence_metadata.json`,
`data/_case_study_selection.json`.

**Reports:** `phase05_methodology.md`, `independent_reference_protocol.md`,
`independent_reference_assessment.md`, `independent_accuracy_report.md`,
`rf_dynamic_world_comparison.md`, `rf_worldcover_comparison.md`,
`disagreement_analysis.md`, `revised_change_assessment.md`, this file.

**Scripts** (`research/phase05/scripts/`, 50-59): sample, evidence, sheets,
labels, accuracy, WC labels, product comparison, product maps, disagreement,
tables/figures, case studies - all re-runnable with `.venv\Scripts\python.exe`.

---

## Q9. What was NOT done (scope discipline)

* No manuscript, no journal formatting.
* No RF retraining, no new classifier, no legend change (the sparse-vegetation
  tension is reported, not resolved).
* No rainfall re-analysis, no new spectral-index time series.
* No field campaign; no claim of field validation.
* No WorldCover 2025 (does not exist).
* No paired 2020/2025 reference transition design.
* Esri high-resolution chips cached only in the temp directory, never
  committed; attribution/licensing recorded in `data/_evidence_metadata.json`
  and `data/_run51.log`; all Earth Engine operations logged in
  `research/feasibility/gee_query_log.md`.
