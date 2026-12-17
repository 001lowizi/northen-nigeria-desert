# Probability sample: realized design

| year | n | dropped < 100 m from training | strata | n per stratum (range) |
| --- | --- | --- | --- | --- |
| 2020 | 3079 | 0 | 28 | 109-110 |
| 2025 | 3079 | 0 | 28 | 109-110 |

Design: strata are **state x map class** (7 states x 4 classes = 28); 110 points are drawn per stratum and all were retained; the sample is simple random within stratum at 250 m, seed 2024, independent of the training seed 42; reference labels are read at 10 m. `A` is the 250 m grid area of the seven states (274,379 km2) and the weight is `N_hs / n_hs` in km2 per point. Per-stratum weights are listed in `_probability_sample.json`.
