# Table S5. Harmattan aerosol sensitivity of the dry-season composites (Phase 04)

**A. Mask sensitivity** (Cloud Score+ ≥ 0.60 adopted vs ≥ 0.80 strict; study-area means). Strict-to-adopted change: dry 2020 NDVI +0.0014, dry 2025 NDVI +0.0027; NDVI change 2020→2025 +0.0068 (0.60) and +0.0081 (0.80); BSI change +0.0049 (0.60) and +0.0063 (0.80).

| pair (dry year, index) | Pearson r across states | Spearman ρ across states | mean state-level shift 0.60→0.80 | states |
| --- | ---: | ---: | ---: | ---: |
| Dry 2020 NDVI | 0.997 | 1.000 | +0.0017 | 7 |
| Dry 2020 BSI | 0.997 | 0.964 | +0.0004 | 7 |
| Dry 2020 EVI | 0.996 | 1.000 | +0.0008 | 7 |
| Dry 2025 NDVI | 1.000 | 1.000 | +0.0028 | 7 |
| Dry 2025 BSI | 0.998 | 1.000 | +0.0019 | 7 |
| Dry 2025 EVI | 0.999 | 0.991 | +0.0008 | 7 |

| window | cs_cdf | NDVI | BSI | mean clear observations |
| --- | --- | ---: | ---: | ---: |
| dry 2020 | 0.60 | 0.2444 | 0.1788 | 33.09 |
| dry 2020 | 0.80 | 0.2458 | 0.1792 | 31.93 |
| dry 2025 | 0.60 | 0.2512 | 0.1837 | 42.17 |
| dry 2025 | 0.80 | 0.2539 | 0.1855 | 39.18 |

**B. Absorbing aerosol index context** (Sentinel-5P TROPOMI AAI, 3.5 km, no cloud screening; study-area seasonal means). AAI is not a dust concentration; only contrasts between windows are interpretable. Dry-season AAI and dust-day frequency were much higher in 2025 than 2020 (AAI contrast +1.4807; p90 contrast +1.5493; dust-frequency contrast +0.3954), yet the strict mask changed the dry-season index means and the state ranking only marginally.

| window | mean AAI | 90th-percentile AAI | share of days AAI > 1 |
| --- | ---: | ---: | ---: |
| dry 2020 | -0.6408 | 0.1291 | 1.4 % |
| dry 2025 | +0.8399 | 1.6784 | 41.0 % |
| November | +0.3645 | 0.9757 | 10.8 % |
| December | +0.3734 | 1.1119 | 16.2 % |
| January | +0.6488 | 1.5422 | 33.3 % |
| February | +0.9095 | 1.8063 | 51.1 % |

Observation retention at 0.80 vs 0.60 (study area): 96.5 % (dry 2020) and 92.9 % (dry 2025).

Source: `research/phase04/data/_harmattan.json`; `research/phase04/tables/t_harmattan.md`; `research/phase04/harmattan_sensitivity_report.md`.
