# Table 1. Study design, probability sample and independent visual reference

Two-phase design: the Phase 04 probability sample (state × RF map-class strata, 250 m grid) is subsampled at random within stratum (seed 2026); the reference label is a product-blind visual interpretation of high-resolution Wayback RGB and wet-season Sentinel-2 true-colour imagery, carried out as AI image-interpretation sessions under the Phase 05 protocol (no human field campaign), with a second-pass review and adjudication of low-confidence, uncertain and a random 10 % QC sample. It is a visual reference, not a field or ground-truth validation.

| item | 2020 | 2025 |
| --- | ---: | ---: |
| Phase 04 parent sample (points) | 3,079 | 3,079 |
| Strata (7 states × 4 RF map classes) | 28 | 28 |
| Phase 05 subsample per stratum | 16 | 16 |
| Points selected | 448 | 448 |
| Points used in primary estimates | 425 | 413 |
| Excluded (uncertain + unobservable) | 23 (19 + 4) | 35 (35 + 0) |
| Excluded share of points | 5.1 % | 7.8 % |
| Excluded share of design area | 3.0 % | 8.8 % |
| Total stratum area (km²) | 274,380 | 274,381 |
| Minimum distance to a Phase 03 training point (km) | 0.259 | 0.233 |
| Label confidence of used points (high / medium / low) | 143 / 269 / 13 | 143 / 266 / 4 |
| High-resolution capture alignment of selected points (target / adjacent / stale) | 186 / 131 / 131 | 48 / 69 / 331 |
| Second-pass review: reviewed / agreed / disagreed | 78 / 45 / 33 | 90 / 60 / 30 |
| Second-pass review: adjudicated / unresolved / unobservable | 29 / 2 / 2 | 29 / 1 / 0 |

Second-pass review of the combined 896 point-years: 168 point-years were reviewed; pass-1 and second pass agreed on 105 and disagreed on 63, of which 58 were adjudicated, 3 remained unresolved and 2 were unobservable (all unresolved, uncertain or unobservable points excluded from primary estimates). `target` = high-resolution capture inside the map's dry-season window (1 Nov–1 Mar); `adjacent` = within 210 days; `stale` = more than 210 days away. Wet-season Sentinel-2 is the primary evidence for the map-year vegetation status when high-resolution imagery is stale.

Source: `research/phase05/data/_accuracy.json`, `_reference_sample.json`, `_reference_labels.json`, `labels/reference_labels.csv`; `research/phase05/independent_reference_assessment.md`.
