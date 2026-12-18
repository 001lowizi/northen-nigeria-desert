# Independent reference sample: summary

Two-phase subsample of the Phase 04 probability sample: 16 points per stratum (28 state x RF-map-class strata), seed 2026. Total point-years: 896 (448 per year).

| item | 2020 | 2025 |
| --- | --- | --- |
| points selected | 448 | 448 |
| used in primary estimates | 425 | 413 |
| excluded from primary estimates | 23 | 35 |
| -- uncertain (not forced) | 19 | 35 |
| -- unobservable / imagery missing | 4 | 0 |

Review set: 168 points (all low-confidence/uncertain/unobservable plus a random 10 % QC sample); second-pass records available: 168; agree 105, disagree 63, adjudicated 58, unresolved 5.

Imagery availability: 894 of 896 point-years have both a high-resolution chip and a Sentinel-2 wet-season chip. Four points in 2020 are unobservable and excluded, not forced: 2020_0233 and 2020_0236 lack a high-resolution tile, and 2020_0263 and 2020_0424 have chips that are blank/obscured at the cross in the blind pass.

High-resolution (Esri Wayback) capture alignment to the map's dry-season window:

| alignment | points | share |
| --- | --- | --- |
| stale | 462 | 51.6 % |
| target_window | 234 | 26.1 % |
| adjacent | 200 | 22.3 % |

`target_window` = inside 1 Nov-1 Mar; `adjacent` = within 210 days of that window; `stale` = more than 210 days away. Stale high-resolution chips are context only; the wet-season Sentinel-2 panel is the primary evidence for the map year's vegetation status.
