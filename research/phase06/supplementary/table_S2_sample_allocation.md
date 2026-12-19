# Table S2. Sample allocation, exclusions, label confidence and descriptive accuracy checks

**A. Sample allocation and exclusions by RF map class.** The two-phase design selects 16 points per state × map-class stratum per year (112 per map class).

| year | RF map class | selected | used | excluded | used label confidence (high / medium / low) |
| --- | --- | ---: | ---: | ---: | --- |
| 2020 | Bare land | 112 | 110 | 2 | 36 / 72 / 2 |
| 2020 | Vegetation | 112 | 108 | 4 | 30 / 73 / 5 |
| 2020 | Built-up | 112 | 107 | 5 | 48 / 56 / 3 |
| 2020 | Water bodies | 112 | 100 | 12 | 29 / 68 / 3 |
| 2025 | Bare land | 112 | 108 | 4 | 37 / 70 / 1 |
| 2025 | Vegetation | 112 | 103 | 9 | 26 / 76 / 1 |
| 2025 | Built-up | 112 | 105 | 7 | 55 / 49 / 1 |
| 2025 | Water bodies | 112 | 97 | 15 | 25 / 71 / 1 |

**B. Descriptive unweighted accuracy of the RF map by state** (used points only; not design-weighted and not accompanied by intervals). These are the per-state ranges quoted in the accuracy report (2020: 41–66 %; 2025: 41–54 %).

| year | state | n used | unweighted sample OA |
| --- | --- | ---: | ---: |
| 2020 | Sokoto | 62 | 66.1 % |
| 2020 | Kebbi | 61 | 60.7 % |
| 2020 | Zamfara | 60 | 55.0 % |
| 2020 | Katsina | 60 | 45.0 % |
| 2020 | Jigawa | 61 | 41.0 % |
| 2020 | Yobe | 60 | 50.0 % |
| 2020 | Borno | 61 | 55.7 % |
| 2025 | Sokoto | 61 | 41.0 % |
| 2025 | Kebbi | 60 | 53.3 % |
| 2025 | Zamfara | 61 | 42.6 % |
| 2025 | Katsina | 60 | 45.0 % |
| 2025 | Jigawa | 61 | 42.6 % |
| 2025 | Yobe | 56 | 53.6 % |
| 2025 | Borno | 54 | 48.1 % |

**C. Descriptive unweighted accuracy within label-confidence and capture-alignment subgroups** (used points only). These are sensitivity checks on label and imagery quality, not primary estimates; design-weighted subgroup OAs are not reported because subgroup sample sizes are small.

| year | grouping | subgroup | n used | unweighted sample OA |
| --- | --- | --- | ---: | ---: |
| 2020 | label confidence | high | 143 | 65.7 % |
| 2020 | label confidence | medium | 269 | 46.8 % |
| 2020 | label confidence | low | 13 | 53.8 % |
| 2020 | HR capture alignment | target_window | 175 | 65.1 % |
| 2020 | HR capture alignment | adjacent | 122 | 45.1 % |
| 2020 | HR capture alignment | stale | 128 | 45.3 % |
| 2025 | label confidence | high | 143 | 66.4 % |
| 2025 | label confidence | medium | 266 | 36.1 % |
| 2025 | label confidence | low | 4 | 25.0 % |
| 2025 | HR capture alignment | target_window | 44 | 47.7 % |
| 2025 | HR capture alignment | adjacent | 59 | 37.3 % |
| 2025 | HR capture alignment | stale | 310 | 48.1 % |

Source: `research/phase05/labels/reference_labels.csv`; `research/phase05/data/_reference_labels.json`, `_reference_sample.json`; `research/phase05/independent_accuracy_report.md`.
