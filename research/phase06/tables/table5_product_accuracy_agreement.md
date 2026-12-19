# Table 5. Accuracy of the three products against the independent reference and agreement between products

**A. Agreement with the independent visual reference** (same 448 points per year and Phase 05 weights; 95 % bootstrap intervals from 500 resamples). User's accuracy is shown for each class.

| year | product | overall accuracy (95 % CI) | κ | UA bare | UA veg | UA built | UA water |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2020 | RF (this study) | 0.734 (0.687–0.787) | 0.476 | 0.803 | 0.740 | 0.505 | 0.183 |
| 2020 | Dynamic World 2020 | 0.712 (0.661–0.769) | 0.399 | 0.785 | 0.692 | 0.896 | 0.335 |
| 2020 | ESA WorldCover 2020 | 0.578 (0.516–0.632) | 0.042 | 0.849 | 0.577 | 0.557 | 0.106 |
| 2020 | ESA WorldCover 2021 | 0.581 (0.518–0.633) | 0.052 | 0.826 | 0.578 | 0.890 | 0.219 |
| 2020 | Dynamic World 2021 | 0.708 (0.653–0.761) | 0.388 | 0.801 | 0.685 | 0.814 | 0.439 |
| 2025 | RF (this study) | 0.556 (0.474–0.631) | 0.173 | 0.725 | 0.550 | 0.392 | 0.167 |
| 2025 | Dynamic World 2025 | 0.589 (0.507–0.665) | 0.199 | 0.883 | 0.551 | 0.902 | 0.579 |
| 2025 | ESA WorldCover 2021 † | 0.510 (0.426–0.585) | 0.036 | 0.739 | 0.503 | 0.967 | 0.648 |
| 2025 | ESA WorldCover 2020 † | 0.501 (0.419–0.577) | 0.022 | 0.413 | 0.502 | 0.554 | 0.000 |
| 2025 | Dynamic World 2020 | 0.648 (0.567–0.722) | 0.313 | 0.816 | 0.597 | 0.819 | 0.460 |

† No ESA WorldCover 2025 product exists. WorldCover 2021 (reference year 2021) and WorldCover 2020 are shown against the 2025 points as temporally mismatched context only; these are not 2025 accuracy estimates. Because the reference-product comparison uses 500 bootstrap resamples while Table 2 uses 2,000, the RF intervals in this table differ slightly from Table 2.

**B. Agreement between products** (probability sample, 3,079 points per year, Phase 04 stratum weights; display-grid pixel agreement in parentheses is the cos-latitude-weighted pixel agreement with κ). Agreement is not accuracy.

| pair | weighted agreement 2020 | unweighted agreement 2020 | unweighted κ 2020 | weighted agreement 2025 | unweighted agreement 2025 | unweighted κ 2025 | display-grid pixel agreement 2020 (κ) | display-grid pixel agreement 2025 (κ) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| RF vs DW | 0.726 | 0.471 | 0.294 | 0.844 | 0.485 | 0.314 | 0.755 (0.437) | 0.832 (0.416) |
| RF vs WC | 0.680 | 0.360 | 0.146 | 0.806 | 0.356 | 0.142 | 0.691 (0.064) | 0.828 (0.118) |
| DW vs WC | 0.742 | 0.709 | 0.355 | 0.868 | 0.785 | 0.436 | 0.734 (0.075) | 0.858 (0.142) |
| WC2020 vs WC2021 | 0.991 | 0.957 | 0.826 | – | – | – | 0.994 (0.825) | 0.994 (0.825) |
| RF2020 vs RF2025 | – | – | – | – | – | – | 0.751 (0.387) | – |
| DW2020 vs DW2025 | 0.821 | 0.801 | 0.609 | – | – | – | 0.822 (0.494) | – |

Reading: RF and Dynamic World had overlapping 95 % intervals for accuracy against the independent reference in 2020 (RF OA 0.734, 95 % CI 0.687–0.787; DW 2020 OA 0.712, 95 % CI 0.661–0.769) and were both weak in 2025 (RF 0.556, 95 % CI 0.474–0.631; DW 2025 0.589, 95 % CI 0.507–0.665; DW 2020 evaluated on 2025 points 0.648, 95 % CI 0.567–0.722); the RF–DW weighted sample agreement rises from 0.726 to 0.844 while RF accuracy against the independent reference falls from 0.734 to 0.556. WorldCover has the lowest agreement with the reference under the four-class crosswalk (OA 0.50–0.58; κ 0.02–0.05), almost entirely because its bare class does not cover the sparse-vegetation range that the study legend calls bare (bare producer's accuracy 0.005–0.027). Display-grid values for the RF and DW change pairs are not weighted sample agreement: the RF pair is the same-year comparison of the two maps, not a transition measure.

Source: `research/phase05/data/_accuracy.json` (`products_vs_reference`); `research/phase05/data/_product_comparison.json` (`pairs`); `research/phase05/data/_disagreement.json` (`pairs`); `research/phase05/rf_dynamic_world_comparison.md`; `rf_worldcover_comparison.md`.
