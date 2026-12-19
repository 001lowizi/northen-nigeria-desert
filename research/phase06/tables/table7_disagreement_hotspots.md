# Table 7. Disagreement hotspots and the reference composition of RF bare–vegetation transition zones

**A. Disagreement blocks (0.25°; 420 blocks with valid pixels inside the seven states).** Disagreement fraction is the share of valid display-grid pixels where the two products differ; dominant type is the most frequent disagreement category in the block. Counts are numbers of blocks.

| pair | all blocks: bare–veg / water / built | top-20 blocks: bare–veg / water / built | strongest block (fraction, location, type) | Spearman ρ disagreement vs RF bare→veg share | Spearman ρ vs RF veg→bare share |
| --- | ---: | ---: | --- | ---: | ---: |
| RF 2025 vs DW 2025 | 321 / 88 / 11 | 19 / 1 / 0 | 0.538, 13.025° N, 10.365° E (Yobe), bare-veg | 0.699 | 0.653 |
| RF 2020 vs DW 2020 | 359 / 47 / 14 | 15 / 5 / 0 | 0.677, 13.525° N, 12.872° E, water-related | 0.773 | 0.593 |
| RF 2020 vs WC 2020 | 351 / 51 / 18 | 20 / 0 / 0 | 0.955, 13.025° N, 10.365° E (Yobe), bare-veg | 0.905 | 0.509 |

**B. Reference labels of RF bare→vegetation transition-zone sample points** (points whose display-grid pixel is RF bare in 2020 and vegetation in 2025). These are cross-sectional labels from the separate 2020 and 2025 subsamples, not a paired transition matrix.

| set | n points | reference bare | reference vegetation | reference built-up | reference water |
| --- | ---: | ---: | ---: | ---: | ---: |
| RF bare→veg pixels, 2020 labels | 60 | 42 | 11 | 6 | 1 |
| RF bare→veg pixels, 2025 labels | 76 | 55 | 12 | 9 | 0 |
| 2020 RF-bare points whose pixel flips to vegetation in 2025 | 69 | 53 | 14 | – | – |
| 2020 RF-bare points whose pixel stays bare | 35 | 29 | 6 | – | – |

The reference reads most transition-zone points as bare in both years, and flipping points are not more often reference vegetation than stable points (14/69 vs 6/35). Among the 52 points labelled map-vegetation / reference-bare in 2025, 20 mention sparse cover and 29 mention shrub in the interpreter's evidence phrases, pointing to the cover-density boundary rather than a unique classifier fault.

Source: `research/phase05/data/_disagreement.json`; `research/phase05/disagreement/hotspots_*.csv`; `research/phase05/disagreement_analysis.md`.
