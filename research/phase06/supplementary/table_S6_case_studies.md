# Table S6. Illustrative disagreement case studies (Phase 05)

Five illustrative sample points selected to show the bare/vegetation cover-density boundary, built-up inclusion and seasonal water/sediment confusion. They are illustrative examples, not a validation set. Pixel columns give the RF display-grid class code in 2020 and 2025 (1 bare, 2 vegetation, 3 built-up, 4 water). The case-study figure filenames in the final column are retained for provenance; the figures embed restricted Esri/Maxar/Vantor imagery and are excluded from the public repository/Zenodo archive pending licensing confirmation. They are not included in the main manuscript figures.

| theme | sample | year | state | RF map → reference | reference confidence | RF pixel 2020 → 2025 | figure |
| --- | --- | --- | --- | --- | --- | --- | --- |
| bare_to_veg | 2020_0206 | 2020 | Borno | Bare land → Vegetation | medium | 1 → 2 | fig_case_bare_to_veg.png |
| bare_veg | 2025_0428 | 2025 | Borno | Bare land → Vegetation | medium | 1 → 1 | fig_case_bare_veg.png |
| sparse_veg | 2025_0239 | 2025 | Yobe | Vegetation → Bare land | medium | 1 → 2 | fig_case_sparse_veg.png |
| veg_built | 2020_0187 | 2020 | Kebbi | Built-up → Vegetation | high | 3 → 2 | fig_case_veg_built.png |
| water | 2020_0298 | 2020 | Kebbi | Water bodies → Bare land | medium | 4 → 2 | fig_case_water.png |

Source: `research/phase05/disagreement/case_study_summary.csv`; `research/phase05/disagreement_analysis.md`.
