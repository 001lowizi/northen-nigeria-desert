# Accuracy under the probability design

| year | n | overall accuracy | 95 % interval |
| --- | --- | --- | --- |
| 2020 | 3079 | 0.726 | 0.705-0.747 |
| 2025 | 3079 | 0.844 | 0.830-0.859 |

| year | class | user's accuracy | producer's accuracy |
| --- | --- | --- | --- |
| 2020 | Bare land | 0.478 | 0.573 |
| 2020 | Vegetation | 0.830 | 0.775 |
| 2020 | Built-up | 0.369 | 0.785 |
| 2020 | Water bodies | 0.207 | 1.000 |
| 2025 | Bare land | 0.461 | 0.618 |
| 2025 | Vegetation | 0.934 | 0.877 |
| 2025 | Built-up | 0.354 | 0.748 |
| 2025 | Water bodies | 0.193 | 0.992 |

Confusion matrices, rows = map class (stratum), columns = reference class, counts of sample points:

| year | map class | ref bare | ref vegetation | ref built | ref water |
| --- | --- | --- | --- | --- | --- |
| 2020 | Bare land | 368 | 402 | 0 | 0 |
| 2020 | Vegetation | 129 | 639 | 2 | 0 |
| 2020 | Built-up | 108 | 378 | 284 | 0 |
| 2020 | Water bodies | 120 | 488 | 2 | 159 |
| 2025 | Bare land | 355 | 411 | 3 | 1 |
| 2025 | Vegetation | 49 | 719 | 2 | 0 |
| 2025 | Built-up | 59 | 437 | 273 | 1 |
| 2025 | Water bodies | 61 | 554 | 6 | 148 |

Label-noise floor: Dynamic World 2021 and ESA WorldCover 2021 agree on 75.4 % in the 2020 sample (n = 3079) and 71.8 % in the 2025 sample (n = 3079). Two independent global products disagree on roughly a quarter of the landscape, which is the scale of label error no single-product reference can resolve.


Reference labels are Dynamic World collapsed to four classes, a model product, not ground truth, and the map was trained on it. These accuracies therefore measure agreement with Dynamic World and the intervals cover sampling error only, not label error.

