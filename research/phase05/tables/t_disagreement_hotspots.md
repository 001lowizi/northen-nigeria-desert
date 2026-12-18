# Disagreement hotspots (0.25 degree blocks, inside the seven states)

Block disagreement fraction is the share of valid display-grid pixels where the two products differ. Dominant type is the most frequent disagreement category in the block. `rf_bare_to_veg_share` is the share of block pixels that the RF map changed from bare 2020 to vegetation 2025.

## RF_vs_DW_2025

420 blocks; top-decile threshold 0.355. Top-20 dominant types: {'bare-veg': 19, 'built-related': 0, 'water-related': 1, 'other': 0}. Spearman correlation of block disagreement with RF bare->veg share: 0.699; with RF veg->bare share: 0.653.

| lat | lon | state | disagreement | dominant type | type share | bare-veg | built | water | RF bare->veg share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 13.025 | 10.365 | Yobe | 0.538 | bare-veg | 0.99 | 0.53 | 0.01 | 0.00 | 0.21 |
| 12.273 | 11.368 | Yobe | 0.532 | bare-veg | 0.96 | 0.51 | 0.00 | 0.02 | 0.34 |
| 12.273 | 14.59 | None | 0.531 | water-related | 0.98 | 0.01 | 0.00 | 0.52 | 0.10 |
| 12.273 | 10.866 | Yobe | 0.498 | bare-veg | 0.99 | 0.49 | 0.00 | 0.00 | 0.43 |
| 13.025 | 10.114 | Yobe | 0.486 | bare-veg | 0.99 | 0.48 | 0.00 | 0.00 | 0.38 |
| 12.774 | 13.373 | None | 0.484 | bare-veg | 1.00 | 0.48 | 0.00 | 0.00 | 0.27 |
| 12.524 | 11.117 | Yobe | 0.462 | bare-veg | 1.00 | 0.46 | 0.00 | 0.00 | 0.29 |
| 12.524 | 11.869 | Yobe | 0.459 | bare-veg | 0.96 | 0.44 | 0.00 | 0.02 | 0.48 |
| 13.275 | 10.365 | Yobe | 0.455 | bare-veg | 1.00 | 0.45 | 0.00 | 0.00 | 0.18 |
| 12.774 | 12.12 | Yobe | 0.454 | bare-veg | 0.93 | 0.42 | 0.00 | 0.03 | 0.49 |
| 12.774 | 13.624 | None | 0.451 | bare-veg | 0.98 | 0.44 | 0.01 | 0.00 | 0.24 |
| 13.275 | 4.098 | None | 0.445 | bare-veg | 0.97 | 0.43 | 0.01 | 0.01 | 0.33 |
| 12.273 | 11.117 | Yobe | 0.443 | bare-veg | 0.91 | 0.40 | 0.00 | 0.04 | 0.46 |
| 12.774 | 11.869 | Yobe | 0.441 | bare-veg | 0.76 | 0.34 | 0.01 | 0.10 | 0.44 |
| 13.275 | 10.114 | None | 0.439 | bare-veg | 1.00 | 0.44 | 0.00 | 0.00 | 0.34 |
| 12.774 | 13.122 | None | 0.438 | bare-veg | 1.00 | 0.44 | 0.00 | 0.00 | 0.16 |
| 13.025 | 10.616 | Yobe | 0.434 | bare-veg | 0.98 | 0.43 | 0.01 | 0.00 | 0.30 |
| 13.025 | 12.12 | Yobe | 0.433 | bare-veg | 0.72 | 0.31 | 0.00 | 0.12 | 0.33 |
| 12.774 | 12.37 | Yobe | 0.429 | bare-veg | 1.00 | 0.43 | 0.00 | 0.00 | 0.36 |
| 13.776 | 6.103 | None | 0.424 | bare-veg | 0.78 | 0.33 | 0.01 | 0.08 | 0.51 |

## RF_vs_DW_2020

420 blocks; top-decile threshold 0.466. Top-20 dominant types: {'bare-veg': 15, 'built-related': 0, 'water-related': 5, 'other': 0}. Spearman correlation of block disagreement with RF bare->veg share: 0.773; with RF veg->bare share: 0.593.

| lat | lon | state | disagreement | dominant type | type share | bare-veg | built | water | RF bare->veg share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 13.525 | 12.872 | None | 0.677 | water-related | 0.54 | 0.30 | 0.01 | 0.37 | 0.13 |
| 12.774 | 3.847 | None | 0.676 | bare-veg | 0.99 | 0.67 | 0.01 | 0.00 | 0.51 |
| 12.774 | 12.621 | None | 0.668 | bare-veg | 1.00 | 0.67 | 0.00 | 0.00 | 0.60 |
| 12.774 | 10.365 | Jigawa | 0.640 | water-related | 0.69 | 0.18 | 0.01 | 0.44 | 0.24 |
| 13.525 | 13.122 | None | 0.630 | bare-veg | 0.67 | 0.42 | 0.00 | 0.20 | 0.05 |
| 12.524 | 9.362 | Jigawa | 0.605 | bare-veg | 0.98 | 0.59 | 0.01 | 0.00 | 0.24 |
| 12.273 | 14.59 | None | 0.595 | water-related | 0.76 | 0.14 | 0.00 | 0.45 | 0.10 |
| 12.774 | 4.098 | Kebbi | 0.587 | bare-veg | 0.99 | 0.58 | 0.00 | 0.00 | 0.51 |
| 13.525 | 6.354 | Sokoto | 0.582 | bare-veg | 0.63 | 0.36 | 0.01 | 0.21 | 0.32 |
| 12.524 | 13.122 | None | 0.564 | bare-veg | 1.00 | 0.56 | 0.00 | 0.00 | 0.34 |
| 12.023 | 11.117 | Yobe | 0.549 | bare-veg | 0.99 | 0.54 | 0.00 | 0.00 | 0.57 |
| 12.273 | 10.866 | Yobe | 0.548 | bare-veg | 1.00 | 0.55 | 0.00 | 0.00 | 0.43 |
| 13.275 | 12.621 | None | 0.545 | water-related | 0.52 | 0.26 | 0.00 | 0.28 | 0.22 |
| 12.774 | 12.37 | Yobe | 0.543 | bare-veg | 1.00 | 0.54 | 0.00 | 0.00 | 0.36 |
| 13.275 | 12.872 | None | 0.537 | bare-veg | 0.90 | 0.49 | 0.00 | 0.05 | 0.08 |
| 13.025 | 13.624 | None | 0.537 | bare-veg | 0.99 | 0.53 | 0.00 | 0.00 | 0.23 |
| 13.025 | 4.098 | None | 0.527 | bare-veg | 0.99 | 0.52 | 0.00 | 0.00 | 0.47 |
| 13.025 | 12.37 | Yobe | 0.525 | bare-veg | 0.65 | 0.34 | 0.00 | 0.18 | 0.35 |
| 13.776 | 13.373 | None | 0.525 | water-related | 0.78 | 0.11 | 0.01 | 0.41 | 0.09 |
| 12.273 | 12.872 | None | 0.524 | bare-veg | 1.00 | 0.52 | 0.00 | 0.00 | 0.37 |

## RF_vs_WC_2020

420 blocks; top-decile threshold 0.748. Top-20 dominant types: {'bare-veg': 20, 'built-related': 0, 'water-related': 0, 'other': 0}. Spearman correlation of block disagreement with RF bare->veg share: 0.905; with RF veg->bare share: 0.509.

| lat | lon | state | disagreement | dominant type | type share | bare-veg | built | water | RF bare->veg share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 13.025 | 10.365 | Yobe | 0.955 | bare-veg | 0.99 | 0.94 | 0.01 | 0.00 | 0.21 |
| 13.025 | 11.618 | Yobe | 0.952 | bare-veg | 1.00 | 0.95 | 0.00 | 0.00 | 0.32 |
| 13.025 | 9.864 | Yobe | 0.950 | bare-veg | 0.99 | 0.94 | 0.01 | 0.00 | 0.41 |
| 12.524 | 11.368 | Yobe | 0.947 | bare-veg | 0.98 | 0.92 | 0.00 | 0.02 | 0.33 |
| 12.524 | 11.117 | Yobe | 0.947 | bare-veg | 1.00 | 0.95 | 0.00 | 0.00 | 0.29 |
| 13.275 | 10.616 | Yobe | 0.943 | bare-veg | 0.99 | 0.94 | 0.00 | 0.00 | 0.17 |
| 12.774 | 11.869 | Yobe | 0.929 | bare-veg | 0.91 | 0.85 | 0.01 | 0.07 | 0.44 |
| 12.524 | 10.866 | Yobe | 0.925 | bare-veg | 0.98 | 0.91 | 0.00 | 0.01 | 0.50 |
| 12.774 | 12.12 | Yobe | 0.924 | bare-veg | 0.97 | 0.90 | 0.00 | 0.03 | 0.49 |
| 13.025 | 10.114 | Yobe | 0.923 | bare-veg | 0.99 | 0.92 | 0.01 | 0.00 | 0.38 |
| 13.025 | 11.368 | Yobe | 0.923 | bare-veg | 1.00 | 0.92 | 0.00 | 0.00 | 0.33 |
| 13.275 | 10.365 | Yobe | 0.918 | bare-veg | 1.00 | 0.92 | 0.00 | 0.00 | 0.18 |
| 13.025 | 11.117 | Yobe | 0.917 | bare-veg | 0.99 | 0.91 | 0.01 | 0.00 | 0.30 |
| 12.774 | 11.368 | Yobe | 0.912 | bare-veg | 0.94 | 0.86 | 0.00 | 0.05 | 0.30 |
| 13.275 | 11.117 | Yobe | 0.907 | bare-veg | 0.99 | 0.90 | 0.00 | 0.01 | 0.21 |
| 13.025 | 11.869 | Yobe | 0.907 | bare-veg | 0.94 | 0.85 | 0.01 | 0.05 | 0.29 |
| 12.273 | 10.866 | Yobe | 0.903 | bare-veg | 1.00 | 0.90 | 0.00 | 0.00 | 0.43 |
| 12.774 | 11.117 | Yobe | 0.899 | bare-veg | 0.94 | 0.85 | 0.01 | 0.04 | 0.41 |
| 13.025 | 10.866 | Yobe | 0.888 | bare-veg | 1.00 | 0.88 | 0.00 | 0.00 | 0.36 |
| 13.025 | 10.616 | Yobe | 0.887 | bare-veg | 0.96 | 0.85 | 0.01 | 0.03 | 0.30 |
