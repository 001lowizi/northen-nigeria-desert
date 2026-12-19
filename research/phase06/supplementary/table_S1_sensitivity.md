# Table S1. Sensitivity of independent-reference accuracy and areas

| check | 2020 | 2025 |
| --- | ---: | ---: |
| points excluded (uncertain + unobservable) | 23 of 448 (5.1 %) | 35 of 448 (7.8 %) |
| excluded share of design area | 3.0 % | 8.8 % |
| excluded points by map class (bare / veg / built / water) | 2 / 4 / 5 / 12 | 4 / 9 / 7 / 15 |
| OA if all excluded points are wrong / all correct | 71.4–74.4 % | 50.9–59.8 % |
| strict high/medium-confidence-only OA (n used) | 72.7 % (412) | 55.4 % (409) |
| strict high/medium-only κ | 0.468 | 0.171 |
| unweighted sample OA (descriptive) | 53.4 % | 46.5 % |
| unweighted sample κ (descriptive) | 0.374 | 0.281 |
| reference-area bounds, bare land (km²) | 109,187–117,321 | 122,158–146,355 |
| reference-area bounds, vegetation (km²) | 150,617–158,751 | 123,244–147,441 |
| reference-area bounds, built-up (km²) | 3,863–11,997 | 2,906–27,103 |
| reference-area bounds, water bodies (km²) | 2,579–10,713 | 1,876–26,073 |

Area bounds assume all excluded points are misclassified (lower) or all are correctly classified (upper). The strict high/medium-only column removes low-confidence labels. Unweighted sample OA is lower than design-weighted OA because the stratified design over-samples rare map classes (built-up, water), which the map handles least well at a point.

Source: `research/phase05/data/_accuracy.json` (`years.*.sensitivity`); `research/phase05/independent_accuracy_report.md`.
