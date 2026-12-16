# Rainfall variability analysis (CHIRPS)

**Study:** Spatiotemporal Dynamics of Land Use/Land Cover, Vegetation Degradation and Environmental Change across the Nigerian Sahelian Belt (2020–2025)
**Phase:** 03 · **Date:** 15 December 2026
**Source:** `UCSB-CHG/CHIRPS/DAILY` · **Artefact:** `data/_rainfall_seasonal.json` · **Script:** `scripts/21_rainfall_seasonal.py`

---

## 1. What was computed, and what the baseline is

| Quantity | Window | Coverage |
|---|---|---|
| Wet-season total | 1 Jun – 30 Sep, label = start year | 2016–2025 (10 seasons) |
| Dry-season total | 1 Nov – 28/29 Feb, label = start year | 2016–2025 (10 seasons) |
| Monthly total | calendar month | 2020–2025 (72 months) |
| Per-state break-up | same windows, 7 states | 2016–2025 |

**Baseline: 2016–2025, the recent decade.** This is not a 1991–2020 climate normal and must not be presented as one. It was chosen because it is the decade containing the study years and because a 1991–2020 baseline requires evaluating ~11,000 daily CHIRPS rasters, which Phase 02 deliberately declined to do. Every anomaly in this document is therefore phrased "relative to the recent decade".

Sums are area-weighted means over the dissolved seven-state area (267,583 km²), on the state geometries, not the bounding box.

---

## 2. Wet-season totals

| Year | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|
| mm | 591.5 | 579.6 | 691.7 | 653.5 | 769.0 | 623.5 | 714.4 | 643.3 | 769.0 | 719.7 |
| anomaly % | −12.5 | −14.2 | +2.4 | −3.3 | **+13.8** | **−7.7** | **+5.8** | **−4.8** | **+13.8** | **+6.5** |
| z | −1.30 | −1.48 | +0.25 | −0.34 | +1.45 | −0.81 | +0.60 | −0.50 | +1.45 | +0.68 |

Decade mean 675.5 mm; observed range 579.6–769.0 mm.

**The study period spans the full observed range of the decade and is not monotonic.** 2020 and 2024 are the wettest years (+13.8 %), 2021 the driest (−7.7 %). The six study years run: +13.8, −7.7, +5.8, −4.8, +13.8, +6.5 %. Any "2020→2025" difference in a vegetation or land-cover product is embedded in this variability; it cannot be read as a trend.

The 2024 and 2020 totals are identical to the first decimal (769.0 mm). That is a coincidence, not a copy error — the underlying daily sums differ (769.046 and 768.972 mm) and are stored unrounded in the JSON.

`fig_rainfall_seasonal.png` shows the series and anomalies.

---

## 3. Monthly profile

2020–2025 means:

| Month | J | F | M | A | M | J | J | A | S | O | N | D |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mm | 0.0 | 0.0 | 1.0 | 9.7 | 35.8 | 96.5 | 195.6 | 248.6 | 165.8 | 27.6 | 0.2 | 0.0 |

* The **Jun–Sep window captures 90.5 %** of annual rainfall. This independently validates the wet-season window, without relying on the pilot result.
* May (35.8 mm) and October (27.6 mm) together hold ~8 %: small in volume, but they are the shoulder months in which land preparation and harvest occur. They are outside both composites and this is a known gap for any crop-phenology work.
* November–February is 0.2 mm in total. The dry season is dry in the rainfall record, not just in the imagery.

`fig_monthly_rainfall.png` shows the profile and the two window boundaries.

---

## 4. Dry-season rainfall is effectively nil, and dry-season anomalies are not reported as percentages

Per dry window (mm over the whole study area):

| Window | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|
| mm | 0.13 | 0.24 | 0.28 | 0.14 | 0.17 | 0.21 | 0.22 | **0.72** | 0.24 | 0.25 |

The computed z-score for dry 2023 is +2.87 and the anomaly "+178 %". Both are arithmetically correct and **meteorologically meaningless**: they say 0.72 mm fell where 0.26 mm normally falls.

Consequences, stated because they govern the whole analysis:

1. **The dry composite is not rainfall-driven within its own window.** Its state reflects the preceding wet season. That is why §5 pairs dry NDVI with *antecedent* wet rainfall.
2. **No dry-season rainfall anomaly appears in any figure or table** as a percentage. The absolute totals are reported instead, and the one anomalous window (dry 2023) is flagged as such.

---

## 5. The relation to vegetation

Correlation of wet-season NDVI with wet-season rainfall:

| Component | n | r | Reading |
|---|---|---|---|
| Between states (decade means) | 7 | **+0.50** | wetter states greener on average, but weakly |
| Within states (annual deviations) | 42 | **−0.08** | year-to-year NDVI does not follow year-to-year rain |
| Study area, wet season | 6 | −0.21 | as above, at the aggregate scale |
| Study area, dry season vs **antecedent** wet rain | 6 | **+0.84** | the dry-season state carries the previous wet season |

The two components of the rainfall relation point in different directions, and conflating them is the main way this dataset could be misread. Spatially the relation is positive but loose (r = +0.50) and **non-monotonic** — S1, the driest stratum, reads greener than S2 in every wet season, so composition dominates rainfall even in the spatial case. Temporally, over 580–770 mm, the wet-season herbaceous peak is saturated: 2020 is the wettest year and has the lowest wet-season NDVI. The dry season is where rainfall variability actually shows up.

That has a direct methodological consequence: **rainfall is not a usable explanatory variable for wet-season NDVI in this study area**, and it is a strong one for the dry-season composite.

`fig_rainfall_ndvi_relation.png` plots both.

---

## 6. Per-state wet-season totals

| Year | Sokoto | Kebbi | Zamfara | Katsina | Jigawa | Yobe | Borno |
|---|---|---|---|---|---|---|---|
| 2020 | 807 | 966 | 954 | 835 | 725 | 579 | 680 |
| 2021 | 506 | 743 | 709 | 681 | 593 | 573 | 599 |
| 2022 | 592 | 835 | 711 | 723 | 742 | 699 | 708 |
| 2023 | 577 | 741 | 838 | 770 | 628 | 510 | 580 |
| 2024 | 672 | 804 | 797 | 843 | 771 | 683 | 810 |
| 2025 | 665 | 766 | 848 | 809 | 687 | 635 | 695 |
| **mean 2016–2025** | 592 | 787 | 772 | 728 | 646 | 592 | 658 |

The wet axis is west/central (Kebbi, Zamfara, Katsina); the dry margin is the far north-west (Sokoto) and the north-east (Yobe, Borno). The ordering is stable but not strictly monotonic year to year: Sokoto falls to 506 mm in 2021, below Yobe's 573, so "Yobe is always driest" is false. Yobe's decade mean (589 mm) and Sokoto's (592 mm) are within 3 mm of each other.

This matters for interpretation at state level: a state comparison of NDVI is not a state comparison of rainfall, and the two cannot be used interchangeably.

---

## 7. Known limitations

1. **Baseline is 2016–2025**, which contains the study years. Anomalies are conservative (the study years pull the mean towards themselves) and are not comparable to published 1991–2020 normals.
2. **CHIRPS is a blended satellite–gauge product at 0.05°**. It is not a rain-gauge record and its absolute values over the Sahel carry a bias. Only the year-to-year and spatial contrasts are used here.
3. **Area-weighted means**: the study area's rainfall mean is not the same as any one state's, and the strata were defined on the 2016–2025 mean itself (S1 < 500, S2 500–700, S3 ≥ 700 mm), so stratum rainfall is a definition, not an independent variable.
4. **n = 6 for the study-period correlations.** No significance test is performed or implied; r values are descriptive.
5. **Dry-season rainfall is not interpretable** as a covariate (§4).
