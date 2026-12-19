# Table S4. Drainage and surface-water context by state (Phase 04)

Drainage is mapped hydrography (HydroRIVERS reaches, not observed flow, not a LULC class). Observed-water shares are JRC Global Surface Water occurrence classes (30 m, epoch 1984–2021; permanent ≥ 75 %, seasonal 25–75 %, ever > 0 %) expressed as percentages of the 250 m grid cell area.

| state | mapped channel length (km) | major channels ≥ 100 m³ s⁻¹ (km) | minor channels < 100 m³ s⁻¹ (km) | JRC permanent (%) | JRC seasonal (%) | JRC ever water (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Sokoto | 6,803 | 165 | 6,638 | 0.211 | 0.134 | 0.873 |
| Kebbi | 7,954 | 500 | 7,455 | 1.902 | 0.203 | 3.433 |
| Zamfara | 7,354 | 0 | 7,354 | 0.089 | 0.041 | 0.257 |
| Katsina | 5,234 | 0 | 5,234 | 0.207 | 0.044 | 0.398 |
| Jigawa | 6,674 | 0 | 6,674 | 0.036 | 0.077 | 1.012 |
| Yobe | 11,067 | 39 | 11,028 | 0.049 | 0.037 | 0.488 |
| Borno | 18,250 | 124 | 18,125 | 0.083 | 0.149 | 2.978 |
| **study area (sum of states, upper bound)** | **63,336** | **828** | **62,508** | **0.568** | **0.161** | **2.007** |

Mapped channel length is the sum of state intersections (63,336 km; 828 km major ≥ 100 m³ s⁻¹, 62,508 km minor); it is an upper bound because reaches crossing a state boundary are counted in both neighbouring states. A single bounding-rectangle filter returns 117,132 km (24,233 reaches; includes neighbouring countries) and is not used. The 250 m gridded permanent/seasonal shares (0.568 % / 0.161 %; Phase 04 reported 1,558 km² / 442 km²) are independent of the RF classification. JRC epoch ends in 2021. Drainage density vs RF map bare-share change across seven states: r = −0.184 (95 % CI −0.82 to +0.66), Spearman +0.179, n = 7, descriptive only.

Source: `research/phase04/data/_drainage_water.json`; `research/phase04/tables/t_drainage_water.md`.
