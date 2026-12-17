# Crosswalk: existing labels to the four-class legend

| DW code | Dynamic World | 4-class code | 4-class name | note |
| --- | --- | --- | --- | --- |
| 0 | water | 4 | water |  |
| 1 | trees | 2 | vegetation |  |
| 2 | grass | 2 | vegetation |  |
| 3 | flooded_vegetation | 2 | vegetation | Phase 03 mapped this to water_wetland; see module docstring |
| 4 | crops | 2 | vegetation |  |
| 5 | shrub_and_scrub | 2 | vegetation |  |
| 6 | built | 3 | built |  |
| 7 | bare | 1 | bare |  |
| 8 | snow_and_ice |  | masked |  |

| Phase 03 code | Phase 03 class | 4-class code | 4-class name |
| --- | --- | --- | --- |
| 1 | dense_woody | 2 | Vegetation |
| 2 | open_woody | 2 | Vegetation |
| 3 | grassland | 2 | Vegetation |
| 4 | cropland | 2 | Vegetation |
| 5 | bare | 1 | Bare land |
| 6 | built | 3 | Built-up |
| 7 | water_wetland | 4 | Water bodies |

Dynamic World 2020 composition at the 250 m accounting grid, for auditing the flooded-vegetation decision:

| DW code | area km2 | share % |
| --- | --- | --- |
| 0 | 1925.3 | 0.7 |
| 1 | 15423.5 | 5.62 |
| 2 | 2392.2 | 0.87 |
| 3 | 2204.5 | 0.8 |
| 4 | 52897.7 | 19.28 |
| 5 | 125559.7 | 45.76 |
| 6 | 2550.4 | 0.93 |
| 7 | 71427.8 | 26.03 |

DW class 3 (flooded vegetation) is 2,204 km2, 0.80 % of the study area. It is assigned to **vegetation**, not to water. Assigning it to water would move that area from one class to the other; the choice is stated rather than hidden, and it is smaller than the map's own water-class uncertainty.
