# Table 2. Independent-reference accuracy of the Random Forest four-class maps

Design-weighted two-phase estimates with 95 % intervals from 2,000 stratified bootstrap resamples. Uncertain and unobservable points are excluded and weights are renormalised within stratum. Accuracy is against the independent visual reference, not field validation.

| year / class | user's accuracy (95 % CI) | producer's accuracy (95 % CI) | F1 (95 % CI) | RF map area (km²) | independent-reference area, km² (95 % CI) |
| --- | --- | --- | --- | ---: | ---: |
| **2020** | **OA 0.734 (0.677–0.784)** | **κ 0.476 (0.381–0.564)** | n = 425 of 448 | | |
| 2020 Bare land | 0.803 (0.714–0.883) | 0.543 (0.474–0.612) | 0.648 (0.580–0.712) | 75,770 | 111,971 (98,445–127,426) |
| 2020 Vegetation | 0.740 (0.666–0.806) | 0.872 (0.834–0.907) | 0.800 (0.746–0.845) | 183,313 | 155,592 (139,909–168,913) |
| 2020 Built-up | 0.505 (0.409–0.602) | 0.823 (0.656–1.000) | 0.626 (0.531–0.721) | 6,565 | 4,031 (2,994–5,240) |
| 2020 Water bodies | 0.183 (0.102–0.280) | 0.574 (0.268–1.000) | 0.278 (0.158–0.405) | 8,733 | 2,785 (1,034–5,615) |
| **2025** | **OA 0.556 (0.483–0.638)** | **κ 0.173 (0.100–0.259)** | n = 413 of 448 | | |
| 2025 Bare land | 0.725 (0.617–0.828) | 0.213 (0.175–0.261) | 0.329 (0.276–0.391) | 38,967 | 132,796 (110,937–153,360) |
| 2025 Vegetation | 0.550 (0.459–0.651) | 0.880 (0.844–0.912) | 0.677 (0.598–0.755) | 218,021 | 136,174 (115,060–158,128) |
| 2025 Built-up | 0.392 (0.301–0.490) | 0.956 (0.899–1.000) | 0.556 (0.456–0.650) | 7,563 | 3,105 (2,394–3,860) |
| 2025 Water bodies | 0.167 (0.078–0.271) | 0.711 (0.373–1.000) | 0.270 (0.137–0.405) | 9,831 | 2,306 (941–4,068) |

Overall accuracy change 2020 → 2025: −0.177 (95 % CI −0.266 to −0.085). Map areas are 250 m grid counts from the RF map; reference areas are design-based estimates. In 2025 the largest error mass is the map's vegetation class on reference bare land (98,200 km², 52 of 103 points); in 2020 the largest error mass is the map's water class on reference bare/vegetation (7,121 of 8,733 km²). Sensitivity of these estimates is in Supplementary Table S1.

Source: `research/phase05/data/_accuracy.json`; `research/phase05/accuracy/accuracy_stats.csv`; `research/phase05/independent_accuracy_report.md`.
