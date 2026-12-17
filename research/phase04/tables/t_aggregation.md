# Did aggregation improve accuracy?

| year | model / scoring | n test | OA | kappa |
| --- | --- | --- | --- | --- |
| 2020 | 7-class model, 7-class score | 1750 | 0.626 | 0.563 |
| 2020 | 7-class model, 4-class score (mapped) | 1750 | 0.801 | 0.672 |
| 2020 | 4-class retrain, 400/class | 1600 | 0.787 | 0.717 |
| 2020 | 4-class retrain, subtype-balanced | 1750 | 0.812 | 0.680 |
| 2025 | 7-class model, 7-class score | 1750 | 0.625 | 0.563 |
| 2025 | 7-class model, 4-class score (mapped) | 1750 | 0.818 | 0.700 |
| 2025 | 4-class retrain, 400/class | 1600 | 0.821 | 0.761 |
| 2025 | 4-class retrain, subtype-balanced | 1750 | 0.822 | 0.698 |

| year | model | class | precision (UA) | recall (PA) | F1 |
| --- | --- | --- | --- | --- | --- |
| 2020 | 7-class model, 4-class score (mapped) | Bare land | 0.580 | 0.596 | 0.588 |
| 2020 | 7-class model, 4-class score (mapped) | Vegetation | 0.828 | 0.840 | 0.834 |
| 2020 | 7-class model, 4-class score (mapped) | Built-up | 0.924 | 0.928 | 0.926 |
| 2020 | 7-class model, 4-class score (mapped) | Water bodies | 0.793 | 0.720 | 0.755 |
| 2020 | 4-class retrain, subtype-balanced | Bare land | 0.646 | 0.540 | 0.588 |
| 2020 | 4-class retrain, subtype-balanced | Vegetation | 0.812 | 0.891 | 0.850 |
| 2020 | 4-class retrain, subtype-balanced | Built-up | 0.923 | 0.912 | 0.917 |
| 2020 | 4-class retrain, subtype-balanced | Water bodies | 0.848 | 0.668 | 0.747 |
| 2025 | 7-class model, 4-class score (mapped) | Bare land | 0.623 | 0.568 | 0.594 |
| 2025 | 7-class model, 4-class score (mapped) | Vegetation | 0.840 | 0.865 | 0.852 |
| 2025 | 7-class model, 4-class score (mapped) | Built-up | 0.900 | 0.900 | 0.900 |
| 2025 | 7-class model, 4-class score (mapped) | Water bodies | 0.826 | 0.800 | 0.813 |
| 2025 | 4-class retrain, subtype-balanced | Bare land | 0.667 | 0.504 | 0.574 |
| 2025 | 4-class retrain, subtype-balanced | Vegetation | 0.821 | 0.901 | 0.859 |
| 2025 | 4-class retrain, subtype-balanced | Built-up | 0.912 | 0.876 | 0.894 |
| 2025 | 4-class retrain, subtype-balanced | Water bodies | 0.862 | 0.772 | 0.814 |


What this establishes: collapsing the Phase 03 seven-class predictions gains about +0.18 overall accuracy; retraining on four classes gains at most +0.01 beyond that, and the subtype-balanced retrain pays for its gain by dropping bare-land recall to about 0.50. The mapped product is therefore the collapsed seven-class model. Rows are reference classes; precision is the user's accuracy and recall the producer's.

