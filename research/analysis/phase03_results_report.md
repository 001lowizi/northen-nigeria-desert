# Phase 03 results report

**Study:** Spatiotemporal Dynamics of Land Use/Land Cover, Vegetation Degradation and Environmental Change across the Nigerian Sahelian Belt (2020–2025)
**Phase:** 03 — seasonal composites, indices, rainfall analysis, preliminary spatial outputs
**Date:** 15 December 2026
**Scope:** core composites, indices, rainfall analysis and preliminary spatial outputs. No manuscript, no change claims, no raster exports.

---

## 0. Headline

Twelve seasonal composites (six wet, six dry) were built and summarised across 267,583 km², five indices were derived, CHIRPS rainfall was analysed for 2016–2025, surface water was mapped by a rule independent of the land-cover classification, and a preliminary 7-class classification was trained and validated with spatially blocked sampling.

Three results carry the phase:

1. **Wet-season NDVI is not rainfall-limited across these six years** (r = −0.27 to +0.23 by stratum), but **dry-season NDVI tracks the preceding wet season strongly** (r = +0.84). Rainfall variability in this landscape expresses itself in the dry-season state, not the wet-season peak. Any degradation assessment must therefore be rain-adjusted on the dry composite, not read off a wet-season NDVI trend.
2. **The built-up weakness identified in Phase 02 is solved by evidence, not by tuning**: adding GHSL built-surface and a 3 × 3 BSI texture term raises built-up F1 from 0.49 to 0.90. Bare improves 0.49 → 0.59. Cropland does not improve materially (0.31 → 0.36) and remains the weakest class.
3. **The classification is not fit for change detection, and no change claim is made.** Blocked-CV OA is 0.625 (target ≥ 80 %); the balanced training design inflates or deflates class areas by 0.7–2.6×; and the reference labels themselves shift by 34,082 km² of bare ground (−48 %) and +36,998 km² of open woody (+30 %) between 2020 and 2025. The apparent cropland *increase* of +22,113 km² in the map is accompanied by a *decrease* of −7,474 km² in its own reference, so the sign of the apparent change is an artefact.

---

## 1. What was produced

### 1.1 Composites and indices

| Product | Count |
|---|---|
| Seasonal composites (B2, B3, B4, B8, B8A, B11, B12) | 12 (wet 2020–2025, dry 2020–2025) |
| Indices from each composite (NDVI, SAVI, EVI, BSI, MNDWI) | 60 index layers |
| Zonal summaries (study area, 7 states, 3 rainfall strata) | 12 windows × 11 zones |
| Surface-water frequency products | 12 × 2 (`water_any`, `water_persistent`) |
| CHIRPS seasonal sums / monthly totals | 20 / 72 |
| Classification products | 2 years × 7 classes, areas + apparent transitions |

Metadata, coverage and index definitions are in `seasonal_composite_metadata.md`.

### 1.2 Figures

| File | Content |
|---|---|
| `fig_ndvi_wet_maps.png`, `fig_ndvi_dry_maps.png` | NDVI for the six wet / six dry seasons |
| `fig_bsi_dry_maps.png` | Bare Soil Index, dry 2020/21 vs 2025/26 |
| `fig_mndwi_dry_maps.png` | MNDWI, dry 2020/21 vs 2025/26 |
| `fig_ndvi_change_wet.png` | Wet NDVI 2025 − 2020 (illustrative only) |
| `fig_valid_obs_maps.png` | Clear observations per pixel, wet 2020 vs 2025 |
| `fig_indices_timeseries.png` | NDVI/SAVI/EVI/BSI/MNDWI through 12 windows, plus NDVI by stratum |
| `fig_indices_by_state.png` | NDVI and BSI by state |
| `fig_rainfall_seasonal.png` | Wet-season totals and anomalies 2016–2025 |
| `fig_monthly_rainfall.png` | Monthly profile justifying the two windows |
| `fig_valid_coverage.png` | Observation depth and coverage per window |
| `fig_water_extent.png` | Water extent by window and by state |
| `fig_rainfall_ndvi_relation.png` | The rainfall control, wet vs dry |
| `fig_confusion_2025_full.png`, `fig_confusion_2025_spectral.png` | Blocked-CV confusion matrices |
| `fig_classification_views.png` | Preliminary classification, two sub-regions, two years |

---

## 2. Data quality and coverage

Every window clears the Phase 02 validity rule by a wide margin: **99.7–100.0 % of pixels have ≥ 3 clear observations**, with 13.5–42.2 observations per pixel. No window had to be dropped, and no pixel-level masking was needed for the summaries.

Two structural features of the record matter for interpretation:

* **Observation depth increases monotonically**: wet 15.6 → 25.7, dry 33.1 → 42.2 clear observations per pixel from 2020 to 2025. The 2025 jump is driven by Sentinel-2C entering service in late 2024 (wet 2025 has 3,887 scenes vs 2,575–2,754 earlier). A median over 14 and over 26 observations are both valid, but they sample intermittent surfaces differently. This is one reason surface water is not taken from the composite.
* **Dry windows are ~2× deeper than wet windows** (32–42 vs 13–26 observations), because they span four months of clearer skies. Dry–wet differences are therefore partly differences in sampling depth, not only in surface condition.

The 130-day window guard of Phase 02 is no longer needed in its original form: windows are generated programmatically from the label year, so a 16-month window cannot be constructed.

---

## 3. Vegetation condition

### 3.1 Seasonal cycle

Mean index values, study area:

| Window | NDVI | SAVI | EVI | BSI | MNDWI |
|---|---|---|---|---|---|
| wet2020 | 0.298 | 0.226 | 0.247 | 0.090 | −0.385 |
| dry2020 | 0.244 | 0.180 | 0.173 | 0.179 | −0.486 |
| wet2021 | 0.304 | 0.230 | 0.243 | 0.109 | −0.417 |
| dry2021 | 0.212 | 0.159 | 0.153 | 0.189 | −0.468 |
| wet2022 | 0.332 | 0.252 | 0.262 | 0.093 | −0.417 |
| dry2022 | 0.241 | 0.180 | 0.171 | 0.173 | −0.479 |
| wet2023 | 0.380 | 0.282 | 0.297 | 0.065 | −0.426 |
| dry2023 | 0.234 | 0.175 | 0.160 | 0.199 | −0.503 |
| wet2024 | 0.346 | 0.261 | 0.276 | 0.076 | −0.404 |
| dry2024 | 0.272 | 0.200 | 0.186 | 0.171 | −0.504 |
| wet2025 | 0.333 | 0.250 | 0.260 | 0.098 | −0.427 |
| dry2025 | 0.251 | 0.184 | 0.172 | 0.184 | −0.499 |

The seasonal signal is unambiguous in BSI (+0.08 to +0.13 from wet to dry in every year) and consistent in NDVI (dry always below wet).

**The NDVI contrast is small, and that is a property of the window, not a failure**: wet − dry NDVI is only +0.005 to +0.177 depending on stratum and year. Starting the dry window on 1 November retains green herbaceous cover from the late wet season. A 1 December start would sharpen the contrast but would discard a month of clear observations in the Harmattan season. This is recorded as a limitation rather than fixed by re-running.

### 3.2 Wet-season NDVI by stratum

| Stratum | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | OLS slope/yr |
|---|---|---|---|---|---|---|---|
| S1 core Sahel | 0.280 | 0.283 | 0.351 | 0.320 | 0.338 | 0.335 | +0.0117 |
| S2 transition | 0.240 | 0.255 | 0.281 | 0.316 | 0.300 | 0.292 | +0.0123 |
| S3 Sudanian | 0.334 | 0.334 | 0.359 | 0.424 | 0.373 | 0.356 | +0.0084 |

All three strata show a positive OLS slope of +0.008 to +0.012 NDVI per year. **This is not evidence of improving vegetation, and it is equally not evidence of degradation.** Three reasons:

1. n = 6, no significance testing is appropriate or performed.
2. Rainfall co-varies with the series and the years are not homogeneous (see §5).
3. 2020, the lowest wet NDVI, is also one of the two wettest years (769 mm). The series is therefore not rainfall-driven in the wet season.

### 3.3 The rainfall control lies in the dry season

Correlation between wet-season rainfall and NDVI, six years:

| Stratum | Wet NDVI vs wet rainfall | Dry NDVI vs antecedent wet rainfall |
|---|---|---|
| S1 core Sahel | r = +0.23 | (see below) |
| S2 transition | r = −0.15 | |
| S3 Sudanian | r = −0.27 | |
| Study area | r = −0.21 | **r = +0.84** |

The correlation decomposes cleanly and the decomposition is the useful result:

| Component | n | r |
|---|---|---|
| Between states (decade means) | 7 | +0.50 |
| Within states (annual deviations) | 42 | −0.08 |

Wet-season NDVI is decoupled from wet-season rainfall in time (r = −0.08 within states) and only loosely related in space (r = +0.50, non-monotonic — the driest stratum, S1, reads greener than S2 in all six wet seasons). The herbaceous layer saturates within the 580–770 mm range, and the 2020 case confirms it: one of the two wettest years (769 mm) and the lowest wet-season NDVI in the series. The dry-season composite, by contrast, carries the previous wet season's rainfall strongly (r = +0.84 across six years).

**Consequence for the study design:** a rainfall-adjusted assessment must be built on the dry-season composite with antecedent wet-season rainfall as the covariate. A wet-season NDVI trend cannot be interpreted as vegetation change in either direction. This is the single most important methodological finding of the phase and it changes the Phase 04 plan (see §9).

---

## 4. Exposed surface

Dry-season BSI is stable: 0.171–0.199 across six dry seasons, with no monotonic direction. The strata do differ in the wet season — the Sudanian stratum is consistently the least exposed (BSI 0.033–0.089) and the transition the most (0.105–0.141) — but in the dry season all three fall inside 0.13–0.20, a much narrower spread. That convergence is itself informative: the dry season is when the landscape's exposure is set by land use rather than by the north–south rainfall gradient.

Two cautions apply, both of which the brief requires:

* **Exposed soil is not desertification.** BSI measures how much bare ground is visible at the dry-season median date. In this landscape that is dominated by the agricultural cycle (post-harvest fields) and by grazing pressure, both reversible within a year.
* The dry composite's late start (1 November, §3.1) means BSI under-represents the annual maximum of exposed surface, which occurs later in the dry season.

No spatial "desertification front" is mapped or claimed.

---

## 5. Rainfall variability

Wet-season (1 Jun – 30 Sep) totals, study area:

| Year | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|
| mm | 591.5 | 579.6 | 691.7 | 653.5 | 769.0 | 623.5 | 714.4 | 643.3 | 769.0 | 719.7 |
| anomaly % | −12.5 | −14.2 | +2.4 | −3.3 | **+13.8** | **−7.7** | **+5.8** | **−4.8** | **+13.8** | **+6.5** |

The six study years span the full observed range of the decade: 2020 and 2024 are the wettest (+13.8 %), 2021 the driest of the six (−7.7 %; the decade's driest is 2017 at −14.2 %). **The study period is not a monotonic drying or wetting sequence**, which is itself an important result: a 2020→2025 "trend" in any vegetation index is embedded in rainfall variability of ±14 %.

Per-state wet-season totals (mm) show a stable west/east wet axis and a dry northern margin, though the state ranking is not strictly monotonic in every year. Decade means: Kebbi 787, Zamfara 772, Katsina 728, Borno 658, Jigawa 646, Sokoto 592, Yobe 589. Yobe and Sokoto trade the lowest position year by year (Sokoto falls to 506 mm in 2021, below Yobe's 573):

| Year | Sokoto | Kebbi | Zamfara | Katsina | Jigawa | Yobe | Borno |
|---|---|---|---|---|---|---|---|
| 2020 | 807 | 966 | 954 | 835 | 725 | 579 | 680 |
| 2021 | 506 | 743 | 709 | 681 | 593 | 573 | 599 |
| 2022 | 592 | 835 | 711 | 723 | 742 | 699 | 708 |
| 2023 | 577 | 741 | 838 | 770 | 628 | 510 | 580 |
| 2024 | 672 | 804 | 797 | 843 | 771 | 683 | 810 |
| 2025 | 665 | 766 | 848 | 809 | 687 | 635 | 695 |

**Dry-season rainfall is nil** — 0.13–0.72 mm per dry window. Dry-season rainfall anomalies are therefore not reported as percentages: a "+178 %" anomaly in dry 2023 is 0.72 mm against a decade mean of 0.26 mm, which is meteorologically meaningless. The dry composite's state is governed by the antecedent wet season, not by rain inside the window.

Monthly profile (2020–2025 mean): June 96.5 mm, July 195.6 mm, August 248.6 mm, September 165.8 mm, October 27.6 mm, May 35.8 mm; January, February and December are effectively zero. The Jun–Sep window captures 90.5 % of annual rainfall, which validates the window choice independently of the pilot.

Baseline caveat: anomalies are relative to **2016–2025**, a decade that contains the study years. They are not relative to a 1991–2020 normal; obtaining that would require ~11,000 daily CHIRPS images and was deliberately not done in Phase 02.

---

## 6. Surface water (separate product)

| Window | water_any (% area) | water_persistent (% area) |
|---|---|---|
| wet2020 | 3.41 | 0.75 |
| dry2020 | 0.80 | 0.49 |
| wet2021 | 2.55 | 0.36 |
| dry2021 | 0.70 | 0.43 |
| wet2022 | 3.79 | 0.30 |
| dry2022 | 0.86 | 0.48 |
| wet2023 | 1.44 | 0.42 |
| dry2023 | 0.92 | 0.44 |
| wet2024 | 4.09 | 0.61 |
| dry2024 | 0.98 | 0.54 |
| wet2025 | 3.14 | 0.45 |
| dry2025 | 0.88 | 0.52 |

`water_persistent` (0.30–0.75 %, i.e. 800–2,000 km²) brackets the independent JRC Global Surface Water reference of 0.33 % (891 km² at ≥ 75 % occurrence). `water_any` (0.70–4.09 %) is **seasonally inundated surface, including flooded vegetation and wet soil**, not open water — MNDWI > 0 responds to wet ground, and the wet-season maximum coincides with the Hadejia–Nguru and Lake Chad flood peaks.

The water layer is never merged into the land-cover legend and is never used in the change matrix.

---

## 7. Preliminary classification and validation

### 7.1 Design

* 13 features: wet and dry NDVI/SAVI/EVI/BSI/MNDWI, wet−dry NDVI and BSI differences, dry-BSI 3 × 3 texture, GHSL built-surface 2020.
* 250 sample points per class (1,750 per year), reference = Dynamic World annual label mode, because Dynamic World runs to 2025 while WorldCover stops at 2021.
* Random Forest (100 trees, min leaf 3, bag fraction 0.6).
* **5-fold spatially blocked cross-validation**: folds assigned by 0.5° block, so no test point shares a block with its training points. Random splits would overstate accuracy on autocorrelated imagery.

### 7.2 Accuracy (blocked CV, 2025)

| Class | Precision | Recall | F1 | n |
|---|---|---|---|---|
| Dense woody | 0.63 | 0.78 | 0.69 | 250 |
| Open woodland / shrubland | 0.32 | 0.39 | 0.35 | 250 |
| Grassland | 0.72 | 0.62 | 0.66 | 250 |
| Cropland | 0.40 | 0.32 | **0.36** | 250 |
| Bare / sparse | 0.62 | 0.57 | 0.59 | 250 |
| Built-up | 0.90 | 0.90 | **0.90** | 250 |
| Water & wetland | 0.83 | 0.80 | 0.81 | 250 |

**Overall accuracy 0.625, kappa 0.563, n = 1,750.** 2020 is materially identical (OA 0.626, kappa 0.563).

This is below the ≥ 80 % target set in Phase 02, and below the per-class F1 ≥ 0.6 target for three of seven classes. Those targets are not met and are not restated as met.

### 7.3 The three named weaknesses, answered honestly

The Phase 02 brief required the classification to address grass↔crop, dense↔open woody and built↔bare. The spectral-only feature set is validated alongside the full one, so the effect of added evidence is measured rather than asserted:

| Class | F1 spectral-only | F1 full | Change |
|---|---|---|---|
| Built-up | 0.49 | **0.90** | **+0.41** |
| Bare / sparse | 0.49 | 0.59 | +0.10 |
| Water & wetland | 0.77 | 0.81 | +0.05 |
| Cropland | 0.31 | 0.36 | +0.04 |
| Open woodland | 0.33 | 0.35 | +0.03 |
| Grassland | 0.64 | 0.66 | +0.02 |
| Dense woody | 0.69 | 0.69 | 0.00 |

* **Built ↔ bare: substantially solved.** GHSL built-surface plus 3 × 3 texture lifts built-up F1 from 0.49 to 0.90. Phase 02's diagnosis was correct — the problem was spectral (mud-brick compounds are spectrally bare) and needed non-spectral evidence.
* **Grass ↔ crop: not solved.** Cropland F1 0.36 with precision 0.40 and recall 0.32. Adding texture and settlement context does not separate a millet field from grassland. This remains the binding constraint on any agricultural area statement.
* **Dense ↔ open woody: not solved.** Open woodland F1 0.35, with dense woody recall 0.78 and precision 0.63 — the classifier over-assigns to dense woody. The boundary between 40 % and 10–40 % woody cover is not recoverable from 10 m seasonal indices, as Phase 02 predicted.

Overall accuracy therefore remains false-hope-free: the classes that matter for degradation and agricultural narratives (crop, open woody) are exactly the ones that did not improve.

### 7.4 Areas, and why they are not usable as land-cover statistics

All figures are on the **250 m** grid, computed state by state and summed, so the map and its reference share one basis. (100 m is not usable: the whole-area reduction of the two-year classification stalls without returning either a result or an error.)

| Class | 2020 map km² | 2020 DW km² | ratio | 2025 map km² | 2025 DW km² | ratio |
|---|---|---|---|---|---|---|
| Dense woody | 36,706 | 15,424 | 2.38 | 36,340 | 18,626 | 1.95 |
| Open woody | 101,627 | 125,560 | 0.81 | 113,690 | 162,558 | 0.70 |
| Grassland | 4,655 | 2,392 | 1.95 | 5,554 | 3,102 | 1.79 |
| Cropland | 40,324 | 52,898 | 0.76 | 62,437 | 45,424 | 1.37 |
| Bare | 75,770 | 71,428 | 1.06 | 38,967 | 37,346 | 1.04 |
| Built-up | 6,565 | 2,550 | **2.57** | 7,563 | 3,096 | **2.44** |
| Water/wetland | 8,733 | 4,130 | 2.11 | 9,831 | 4,229 | 2.32 |
| **Total** | **274,380** | **274,381** | | **274,381** | **274,380** | |

Grid total 274,380 km² against a vector area of 267,583 km²: a 2.5 % overshoot from including every 250 m cell that touches a state polygon. It is identical in both years and both columns, so ratios are unaffected.

Two independent distortions are visible:

1. **Balanced-training prior distortion.** Training on 250 points per class sets uniform priors, so rare classes are inflated: built-up 2.4–2.6×, dense woody 2.0–2.4×, grassland 1.8–2.0×, water 2.1–2.3×, while open woodland is under-assigned (0.70–0.81×) and cropland swings across 1.0 (0.76× in 2020, 1.37× in 2025). The class area table is a property of the sampling design, not of the landscape. **A design-based area estimate requires a probability sample and is deferred to Phase 04.**
2. **Reference instability.** Dynamic World's own composition over the same area, same grid, moves from 71,428 km² bare in 2020 to 37,346 km² in 2025 (−48 %), with open woody rising 125,560 → 162,558 km² (+30 %). A 34,000 km² change in bare ground over five years is not credible for this landscape; it indicates that the label source is not stable across the two epochs.

### 7.5 Apparent change is an artefact

| Apparent transition (250 m) | km² |
|---|---|
| Bare → Open woody | 28,573 |
| Open woody → Cropland | 26,898 |
| Cropland → Open woody | 18,721 |
| Bare → Cropland | 18,422 |
| Open woody → Dense woody | 10,192 |
| Dense woody → Open woody | 9,371 |

**Only 48.9 % of the area keeps its class between the two years; 51.1 % switches.** The map's cropland increases by +22,113 km² while its own reference decreases by −7,474 km². The sign of the apparent "agricultural expansion" is determined by which year's model is applied, not by the land surface.

**Therefore: no agricultural expansion, no desertification, no woody-cover trend is claimed, in any direction.** The change matrix is published (above) only as evidence of classifier instability.

---

## 8. Earth Engine operations

12 composite windows, 20 rainfall windows, 72 monthly totals, 12 water windows, 1 boundary fetch, 19 map tiles and 4 classification thumbnails, 15 cross-validation fold runs, 14 state-level area reductions, 7 state-level change reductions. **Zero exports.** Everything is either a JSON summary or a PNG thumbnail.

Four failures required design changes and are logged in `research/feasibility/gee_query_log.md`:

1. `Too many concurrent aggregations` — 13 aggregations in one payload failed every window; staged to ≤ 5 (cost 6 s → 20 s per window).
2. `ee.Dictionary` silently flattens a nested `FeatureCollection` to an empty feature list — the rainfall per-state table was `{}` until evaluated separately.
3. **Dynamic World label codes follow EE band order (6 = built, 7 = bare), not the documentation order.** The first mapping masked all bare ground and produced no built samples at all.
4. Full-area thumbnails exceed the EE memory limit; rendered at 1,100 px and, for the classification, as sub-region views.

---

## 9. What this phase does not show, and decisions needed

### Not shown

* No trend in vegetation condition. Six years, ±14 % rainfall variability and a sub-80 % classifier cannot support one.
* No agricultural expansion or contraction claim, in either direction (§7.4–7.5).
* No desertification claim. Exposed soil is seasonal; BSI is stable; the 2020→2025 "bare" changes are label instability.
* No attribution to human land-use pressure. Nothing in this phase separates grazing, fuelwood, cropping and rainfall.
* No absolute class areas for reporting; they carry a known 0.7–2.6× prior distortion.

### Decisions required before Phase 04

1. **Change detection on the dry composite with rainfall as a covariate** (r = 0.84), rather than wet-season NDVI — the evidence points strongly this way, but it changes the analysis design agreed in Phase 02.
2. **Cropland is the binding constraint.** Without a better crop signal (phenological time series at 5–10 day resolution, or a probability-sample area estimate), no agricultural statement can be made. Options: accept a 4-class aggregated legend (woody / herbaceous-cropland mosaic / bare / built+water) at higher accuracy, or invest in a crop-specific multi-date model.
3. **Report at the aggregated legend level** already agreed in Phase 02 (woody = 1+2; herbaceous = 3; cropland mosaic = 4): dense/open woody cannot be separated (open F1 0.35), so reporting them separately is not defensible.
4. **Design-based area estimation** via a probability sample if areas are to be reported at all.
5. **Harmattan aerosol check** on the dry composites remains outstanding from Phase 02; the dry NDVI series does not show an obvious haze signature, but it has not been tested with AERONET or a dark-target reference.

---

## 10. Files

Data: `data/_seasonal_composites.json`, `_rainfall_seasonal.json`, `_water_extent.json`, `_seasonal_summary.json`, `_classification.json`, `_classification_summary.json`, `_classification_maps.json`, `_reference_composition.json`, `_state_boundaries.geojson`, `_tables.md`, plus `_maps_status.json` (unrenderable or reduced-size map tiles) and `_figure_index*.json`.

Scripts: `scripts/20`–`30`, numbered in execution order; `scripts/_ee_batch.py` is the shared batching helper. Run with `.venv\Scripts\python.exe`.

Figures: `figures/*.png` — 16 files: 9 charts, 6 map figures, 1 classification view.

Scripts: `scripts/20`–`30`; reproduction commands in `seasonal_composite_metadata.md` §9.
