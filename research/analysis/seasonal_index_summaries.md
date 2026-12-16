# Vegetation, exposed surface and water summaries

**Study:** Spatiotemporal Dynamics of Land Use/Land Cover, Vegetation Degradation and Environmental Change across the Nigerian Sahelian Belt (2020–2025)
**Phase:** 03 · **Date:** 15 December 2026
**Companions:** `seasonal_composite_metadata.md` (how the composites were built), `rainfall_analysis.md`, `classification_validation_report.md`, `data/_tables.md` (all tables, machine-generated).

All numbers here come from `data/_seasonal_composites.json` and `data/_water_extent.json`. Nothing in this document is a trend claim; the series is six years long and is read descriptively.

---

## 1. Valid-pixel coverage assessment

The Phase 02 validity rule is ≥ 3 clear observations per pixel. It never binds on this study area:

| Test | Result |
|---|---|
| Windows with ≥ 99 % of pixels at ≥ 3 clear observations | 12 of 12 |
| Minimum fraction of pixels at ≥ 3 observations | 99.7 % (wet 2020, wet 2024) |
| Clear observations per pixel, range | 13.5 – 42.2 |
| Windows needing per-pixel masking for the summaries | 0 |

Two features of the coverage record shape the interpretation and are carried as caveats rather than corrected:

* **Observation depth rises monotonically.** Wet seasons 15.6 → 25.7, dry seasons 33.1 → 42.2 clear observations per pixel between 2020 and 2025. Wet 2025 has 3,887 usable scenes against 2,575–2,754 in 2020–2024, a 41 % increase consistent with Sentinel-2C entering service in late 2024. A median computed over 14 and over 26 observations is an equally valid estimator, but it samples intermittent surfaces (flooded grassland, freshly burned ground, post-harvest fields) differently. Any 2020→2025 difference therefore mixes surface change with estimator change.
* **Dry windows are roughly twice as deep as wet windows** (32–42 vs 13–26 observations) because they span four months of clearer skies. Wet–dry differences are partly differences in sampling depth.

`fig_valid_coverage.png` and `fig_valid_obs_maps.png` show both.

---

## 2. Vegetation condition

### 2.1 Seasonal cycle

Study-area means (from `_tables.md`):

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

Every year has dry NDVI below wet NDVI and dry BSI above wet BSI. The direction of the seasonal signal is therefore consistent in all six years — which is the minimum test a compositing protocol must pass, and it passes.

**The amplitude is small and this is a property of the chosen window.** Wet − dry NDVI is +0.005 (S1, 2020) to +0.177 (S3, 2023). Starting the dry window on 1 November retains green herbaceous cover from late in the wet season, so the composite captures "dry season" as it is in early November rather than at its barest. A 1 December start would sharpen the contrast but would discard a month of clear Harmattan observations. The trade-off is recorded, not silently resolved: the dry composite under-represents the annual maximum of exposed surface.

### 2.2 By rainfall stratum

| Stratum | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | OLS slope·yr⁻¹ |
|---|---|---|---|---|---|---|---|
| S1 core Sahel (< 500 mm) | 0.280 | 0.283 | 0.351 | 0.320 | 0.338 | 0.335 | +0.0117 |
| S2 transition (500–700) | 0.240 | 0.255 | 0.281 | 0.316 | 0.300 | 0.292 | +0.0123 |
| S3 Sudanian (≥ 700) | 0.334 | 0.334 | 0.359 | 0.424 | 0.373 | 0.356 | +0.0084 |

All three strata give a positive wet-season OLS slope of +0.008 to +0.012 NDVI per year. **This is not reported as greening.** With n = 6 and no significance testing, a slope of that size is well inside the interannual scatter, and §2.3 shows that the wet-season series has no rainfall explanation at all.

One feature of the table is more informative than the slope: **S1 (the driest stratum) reads greener than S2 in all six wet seasons**, despite having less rain. That is not a rainfall effect; it reflects composition — S2 has the largest cropland share and the most heavily grazed and cleared land, while parts of S1 are sandy rangeland with a responsive herbaceous layer.

### 2.3 By state

Wet-season NDVI:

| State | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|
| Sokoto | 0.259 | 0.257 | 0.271 | 0.320 | 0.268 | 0.279 |
| Kebbi | 0.306 | 0.260 | 0.302 | 0.371 | 0.294 | 0.268 |
| Zamfara | 0.351 | 0.336 | 0.402 | 0.442 | 0.418 | 0.391 |
| Katsina | 0.289 | 0.332 | 0.361 | 0.340 | 0.429 | 0.322 |
| Jigawa | 0.270 | 0.280 | 0.229 | 0.353 | 0.311 | 0.294 |
| Yobe | 0.218 | 0.263 | 0.265 | 0.312 | 0.281 | 0.276 |
| Borno | 0.348 | 0.355 | 0.408 | 0.446 | 0.397 | 0.414 |

Yobe is the least green state in all six wet seasons. Borno or Zamfara is the greenest in five of six (Katsina in 2024).

### 2.4 The rainfall relation, separated into its two components

This is the phase's most consequential measurement. Correlating wet-season NDVI with wet-season rainfall:

| Component | n | r |
|---|---|---|
| Between states (decade means, 7 states) | 7 | **+0.50** |
| Within states (annual deviation from each state's own mean) | 42 | **−0.08** |
| Between strata (stratum means) | 3 | +0.23 / −0.15 / −0.27 by stratum |
| Dry-season NDVI vs antecedent wet rainfall (study area) | 6 | **+0.84** |

The spatial relation is weakly positive and **not monotonic**: wetter states are somewhat greener on average (r = +0.50 across seven states), but S1, the driest stratum, reads greener than S2 in all six wet seasons. The **temporal** relation is flat (r = −0.08 within states). In other words, over the 580–770 mm range spanned by these six years, the herbaceous layer's wet-season peak is saturated: more rain does not buy more peak greenness, and even the spatial correspondence is loose enough that composition (cropland share, grazing, soil) evidently matters more than rainfall at the state scale. The 2020 case makes it concrete: one of the two wettest years in the decade (769 mm), and the lowest wet-season NDVI in the series.

The dry season behaves in the opposite way: its state is strongly determined by how wet the preceding wet season was (r = +0.84). **Rainfall variability in this landscape expresses itself in the dry-season surface condition, not in the wet-season peak.** Any degradation assessment must therefore be rain-adjusted on the dry composite. Reading a wet-season NDVI trend, in either direction, would be reading noise.

`fig_rainfall_ndvi_relation.png` shows both panels.

---

## 3. Exposed surface (BSI)

Dry-season BSI, study area: 0.179 (2020/21), 0.189 (2021/22), 0.173 (2022/23), 0.199 (2023/24), 0.171 (2024/25), 0.184 (2025/26). Range 0.171–0.199; no monotonic direction.

By stratum, the wet season separates them cleanly — Sudanian least exposed (0.033–0.089), transition most (0.105–0.141) — but in the dry season all three fall inside 0.13–0.20. The stratification that organises the wet season largely disappears in the dry season. That is consistent with the dry-season surface being set by land use (post-harvest fields, grazing, fuelwood clearance) rather than by the north–south rainfall gradient, though this phase does not test that attribution.

Three cautions, all of which the brief requires:

1. **Exposed soil is not desertification.** BSI measures how much bare ground is visible at the dry-season median date. In this landscape the dominant control is the agricultural calendar — fields are bare after harvest — plus grazing pressure. Both are reversible within a year.
2. **Seasonality is not decline.** The wet→dry BSI rise (+0.08 to +0.13 every year) is the seasonal cycle, not a degradation signal.
3. **The window limits the maximum.** The dry composite starts 1 November, before the annual BSI peak.

No spatial "desertification front" is mapped or claimed anywhere in this phase. `fig_bsi_dry_maps.png` shows the dry-season BSI for 2020/21 and 2025/26 side by side, and the two look like the same landscape in the same season.

---

## 4. Surface water — a separate product, never part of the land-cover legend

| Window | water_any (% of area) | water_persistent (% of area) |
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

**Why water is not taken from the composite.** At fixed WorldCover water pixels, Phase 02 measured the composite's NDVI drifting from −0.19 to +0.35 while every land class moved by ≤ 0.07. A median across a window suppresses any surface that is wet in only part of it, and the suppression grows with observation depth. Water is therefore defined by a frequency rule on the individual masked scenes (MNDWI > 0): `water_any` = at least one clear water observation; `water_persistent` = water in ≥ 50 % of clear observations with ≥ 3 clear observations.

**Calibration against an independent source.** JRC Global Surface Water (1984–2021) marks 0.33 % of the study area (891 km²) as water with ≥ 75 % occurrence, and only 0.50 % as ever wet. `water_persistent` (0.30–0.75 %) brackets that reference. `water_any` (0.70–4.09 %) does not, and is not meant to: it is **seasonally inundated surface, including flooded vegetation and wet soil**. MNDWI > 0 responds to wet ground as well as open water.

**Spatial pattern.** Kebbi holds by far the largest water fraction in every window (8.70 % any-water in wet 2020, 3.20 % any-water even in dry 2025), followed by Sokoto and Jigawa — the Niger and Sokoto–Rima floodplains and the Hadejia–Nguru wetlands. Persistent water was not broken down by state in this pass; only the any-water fraction was, so the state table is about inundation, not about open water. Two windows stand out and are worth a look in Phase 04 rather than a claim here:

* **wet 2022**: Jigawa jumps from 2.33 % (2021) to 8.83 % any-water, with Yobe 4.77 % and Borno 2.74 %. The state-level pattern is consistent with the 2022 flood season; the phase does not verify it against a flood record.
* **dry 2023** (Nov 2023 – Feb 2024): Sokoto rises to 2.01 % any-water against 0.43–0.69 % in the other five dry seasons. This is the only dry window with non-trivial rainfall (0.72 mm against 0.13–0.25 mm), which is a plausible explanation.

`fig_water_extent.png` shows the seasonal cycle and the state breakdown.

---

## 5. What these indices do not show

* No vegetation trend: six years, ±14 % rainfall variability, no significance testing.
* No degradation: the wet–dry cycle dominates everything measurable here, and the dry composite is rain-confounded (r = 0.84).
* No desertification: exposed soil is a seasonal state, not a trajectory.
* No attribution between grazing, fuelwood, cropping and rainfall. Nothing in this phase separates them.
* No water trend: `water_any` mixes open water, wet soil and flooded vegetation; only `water_persistent` is comparable to an independent source, and it is flat.
