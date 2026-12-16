# Seasonal composite metadata

**Study:** Spatiotemporal Dynamics of Land Use/Land Cover, Vegetation Degradation and Environmental Change across the Nigerian Sahelian Belt (2020–2025)
**Phase:** 03 — seasonal composites, indices and rainfall analysis
**Date:** 15 December 2026
**Status:** Generated and verified; classification is preliminary (see `phase03_results_report.md`)

---

## 1. What exists

Twelve seasonal composites (six wet, six dry) covering the seven-state study area (267,583 km²), each carrying five spectral indices:

| Product | Count | Format in this repo |
|---|---|---|
| Season composites (7 reflectance bands) | 12 | Earth Engine on-the-fly, rebuilt by `scripts/20_seasonal_composites.py` |
| Vegetation/surface indices (NDVI, SAVI, EVI, BSI, MNDWI) | 12 × 5 | derived from the composites, same script |
| Zonal summaries (study area, 7 states, 3 rainfall strata) | 12 × 11 | `data/_seasonal_composites.json` |
| Surface-water frequency products | 12 × 2 | `data/_water_extent.json` |
| Rainfall seasonal + monthly summaries | 20 + 72 | `data/_rainfall_seasonal.json` |

No image assets were exported to Drive. Composites are defined deterministically in code; the JSON summaries and this metadata fix exactly what was computed, so any composite can be reproduced bit-for-bit by re-running one script.

---

## 2. Temporal convention (binding)

| Season | Window | Label | Example |
|---|---|---|---|
| Wet | 1 June – 30 September | start year | `wet2025` = 1 Jun – 30 Sep 2025 |
| Dry | 1 November – 28/29 February | start year | `dry2025` = 1 Nov 2025 – 28 Feb 2026 |

**The final dry composite therefore contains January–February 2026 imagery.** This is intended: the 2025/26 dry season is only complete in February 2026, and labelling it `dry2025` keeps the label equal to the year in which the season begins. Any table, figure or sentence that refers to "dry 2025" means November 2025 through February 2026.

Window dates are generated programmatically from the label year, so a mis-typed 16-month window (the Phase 02 near-miss) cannot recur.

The dry window deliberately starts on 1 November, not 1 December. The consequence is measurable and is reported rather than hidden: early November still carries green herbaceous cover, which compresses the wet–dry NDVI contrast to +0.005 … +0.177 (by stratum and year). A 1 Dec – 28 Feb window would show a sharper contrast but would lose a month of usable clear observations in the Harmattan season.

---

## 3. Inputs

| Item | Value |
|---|---|
| Optical collection | `COPERNICUS/S2_SR_HARMONIZED` (Level-2A surface reflectance, DN) |
| Cloud mask | `GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED`, `cs_cdf ≥ 0.60` |
| Join | inner join on `system:index` (a scene without a CS+ counterpart is dropped) |
| Bands composited | B2, B3, B4, B8, B8A, B11, B12 |
| Rainfall | `UCSB-CHG/CHIRPS/DAILY` |
| Water reference | `JRC/GSW1_4/GlobalSurfaceWater` (valid to 2021) |
| Boundary | `FAO/GAUL/2025/level1`, seven states |

The Cloud Score+ `shadow` band is **not** used: it is absent for part of the archive, so using it would create a mid-series mask break. No QA60 and no SCL masking is used — Phase 02 formally rejected the s2cloudless/QA60 alternative on observation depth (CS+ retained 9–17 % more usable observations), aerosol handling, and mask uniformity. See `research/design/pilot_validation_report.md`.

Collection filtering uses the study bounding box `[3.4711, 10.0222, 14.6781, 13.9010]`, not the dissolved seven-state polygon: `filterBounds` on the dissolved polygon is pathologically slow (Phase 01 finding). Statistics are requested on the state geometries, so no cost is paid for the box's unused corners.

---

## 4. Compositing algorithm

Per band, the **median of all clear observations** in the window (`ImageCollection.median()`), evaluated at 10 m.

Validity is reported, not imposed, at the summary stage:

* `mean_valid_obs` — mean number of clear observations per pixel;
* `frac_ge3` — fraction of pixels with at least 3 clear observations, the Phase 02 validity rule.

Both are in the coverage table (§6). Values are 13.5–42.2 observations/pixel and 99.7–100.0 % of pixels meeting the ≥ 3 rule, so the rule never binds on this study area; a per-pixel mask was unnecessary for the summaries.

Band resolution: B2/B3/B4/B8 are 10 m; B8A/B11/B12 are 20 m and Earth Engine resamples them to the 10 m computation grid. This is the standard Sentinel-2 workflow and is stated because it means SWIR-derived indices (BSI, MNDWI) carry an effective resolution of 20 m, not 10 m.

No BRDF/normalisation correction and no topographic correction are applied. Reflectance is used as DN/10000 without an illumination (cosine) correction, matching Phase 02.

---

## 5. Index definitions

| Index | Formula | Notes |
|---|---|---|
| NDVI | (B8 − B4) / (B8 + B4) | computed on DN; scale-invariant |
| SAVI | 1.5 (B8 − B4) / (B8 + B4 + 0.5) | L = 0.5, appropriate for sparse cover |
| EVI | 2.5 (NIR − Red) / (NIR + 6 Red − 7.5 Blue + 1) | reflectance (DN/10000); clamped to ±1.5 |
| BSI | ((B11 + B4) − (B8 + B2)) / ((B11 + B4) + (B8 + B2)) | bare-soil / built exposure |
| MNDWI | (B3 − B11) / (B3 + B11) | water indicator, **not** the water product (see §7) |

Indices are computed from the **median composite**, not per scene and then averaged. This is deliberate: a per-scene index mean is biased by the observation-count weighting of each pixel, whereas the composite median is an actual surface state.

**SAVI is retained alongside NDVI** because the Sahelian strata have very low leaf area (bare fraction is high), and SAVI's soil adjustment changes the ranking between the transition and Sudanian strata relative to NDVI. MSAVI was not produced: SAVI with L = 0.5 is the Phase 02 decision.

---

## 6. Coverage

| Window | Dates | Scenes (CS+) | Clear obs / pixel | % pixels ≥ 3 obs |
|---|---|---|---|---|
| wet2020 | 2020-06-01 to 2020-10-01 | 2754 | 15.6 | 99.8 |
| dry2020 | 2020-11-01 to 2021-03-01 | 2575 | 33.1 | 100.0 |
| wet2021 | 2021-06-01 to 2021-10-01 | 2689 | 18.2 | 100.0 |
| dry2021 | 2021-11-01 to 2022-03-01 | 2642 | 33.9 | 100.0 |
| wet2022 | 2022-06-01 to 2022-10-01 | 2693 | 14.3 | 100.0 |
| dry2022 | 2022-11-01 to 2023-03-01 | 2611 | 32.5 | 100.0 |
| wet2023 | 2023-06-01 to 2023-10-01 | 2667 | 17.9 | 100.0 |
| dry2023 | 2023-11-01 to 2024-03-01 | 2621 | 32.3 | 100.0 |
| wet2024 | 2024-06-01 to 2024-10-01 | 2710 | 13.5 | 99.7 |
| dry2024 | 2024-11-01 to 2025-03-01 | 2684 | 33.8 | 100.0 |
| wet2025 | 2025-06-01 to 2025-10-01 | 3887 | 25.7 | 100.0 |
| dry2025 | 2025-11-01 to 2026-03-01 | 3543 | 42.2 | 100.0 |

Two structural changes are visible and must be carried as covariates in any trend interpretation:

1. **2025 has far more scenes** than 2020–2024 (wet: 3,887 vs 2,575–2,754; +41 %). Sentinel-2C entered service in late 2024, so acquisition supply, not just cloud, changed inside the study period.
2. **Dry seasons always have ~2× the wet-season observation depth** (32–42 vs 13–26), because the dry window spans four months of clearer skies. Dry–wet differences therefore partly reflect different sampling depth, which is one reason the dry composite is not a "worse" wet composite but a different estimator.

Observation depth is monotonically increasing in the wet series (15.6 → 25.7) and in the dry series (33.1 → 42.2). A median over 14 clear days and a median over 26 clear days are both valid, but their sensitivity to intermittent surfaces (flooded grassland, recently burned ground) differs. This is the reason surface water is not taken from the composite (§7).

---

## 7. Surface water is a separate product

The median composite cannot carry water. At fixed WorldCover water pixels, Phase 02 measured NDVI drifting from −0.19 to +0.35 across years while every land class moved by ≤ 0.07: a median suppresses a surface that is wet in only part of the window, and the suppression grows as sampling depth grows.

So water is derived by a frequency rule on the masked scenes:

* `wcount` = number of clear observations with MNDWI > 0;
* `water_any` = `wcount ≥ 1` (seasonally inundated surface);
* `water_persistent` = `wcount ≥ 0.5 × clear` with `clear ≥ 3` (standing water).

Results (`data/_water_extent.json`):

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

JRC GSW reference: water with ≥ 75 % occurrence covers **0.33 %** of the study area (891 km²), and JRC marks only 0.50 % of the area as ever-wet. `water_persistent` (0.30–0.75 %) brackets this reference; `water_any` (0.70–4.09 %) is 2–12× larger and should be read as **seasonally inundated surface, including flooded vegetation and wet soil**, not as open water. MNDWI > 0 responds to wet ground as well as to water, and the wet-season maximum coincides with the flood peak of the Hadejia–Nguru wetlands and Lake Chad margins.

The water layer is never merged into the land-cover legend for area accounting. The classified map's class 7 is the composite's water/wetland class and is reported separately, with its own accuracy.

---

## 8. Known limitations

1. **SWIR resolution.** BSI and MNDWI are effectively 20 m. Field-scale bare/soil contrasts below 20 m are smoothed.
2. **Median suppresses intermittent surfaces.** Documented and worked around for water (§7). The same caution applies to recently burned ground and to flooded grassland inside class 7.
3. **Early-November greenness** compresses the wet–dry contrast (§2).
4. **Sampling-depth change in 2025** (Sentinel-2C) coincides with the last study year. It does not bias a median systematically, but it does change the sampling of intermittent surfaces. Any 2020→2025 difference therefore mixes surface change with estimator change.
5. **No BRDF or topographic correction**, no illumination correction, no atmospheric re-processing beyond the provider's L2A.
6. **Dry-season rainfall is effectively zero** (0.13–0.72 mm per window), so dry-season composites cannot be interpreted as rainfall-driven *within* the window. Their state reflects the preceding wet season, which is why rainfall analysis uses the antecedent wet-season total.
7. **Zonal statistics are area-weighted means at 1 km (2 km for strata)**, not pixel-perfect sums; there is no 10 m wall-to-wall accounting for the composites. This is a deliberate cost decision, consistent with Phase 02.
8. **Rainfall baseline is 2016–2025**, which contains the study years. Anomalies are relative to the recent decade, not to a 1991–2020 normal.

---

## 9. Reproduction

```bash
# composites, indices, zonal summaries (12 windows, resumable)
python research/analysis/scripts/20_seasonal_composites.py

# CHIRPS seasonal + monthly
python research/analysis/scripts/21_rainfall_seasonal.py

# surface water frequency + JRC reference
python research/analysis/scripts/22_water_extent.py

# state outlines for cartography (once)
python research/analysis/scripts/23_boundaries.py

# map figures
python research/analysis/scripts/24_maps.py

# charts and the seasonal summary table
python research/analysis/scripts/25_figures.py

# classification, blocked CV, maps
python research/analysis/scripts/26_classification.py
python research/analysis/scripts/27_classification_results.py
python research/analysis/scripts/28_classification_map.py
python research/analysis/scripts/29b_reference_composition.py
python research/analysis/scripts/30_classification_figure.py

# all markdown tables
python research/analysis/scripts/29_tables.py
```

All scripts read and write paths relative to the repository root. Every Earth Engine operation is logged in `research/feasibility/gee_query_log.md` (Phase 03 section).
