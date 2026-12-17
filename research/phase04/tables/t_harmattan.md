# Harmattan aerosol sensitivity

| pair (dry year, index) | Pearson across states | Spearman across states | mean shift 0.60->0.80 | n states |
| --- | --- | --- | --- | --- |
| dry2020_NDVI | +0.997 | +1.000 | +0.0017 | 7 |
| dry2020_BSI | +0.997 | +0.964 | +0.0004 | 7 |
| dry2020_EVI | +0.996 | +1.000 | +0.0008 | 7 |
| dry2025_NDVI | +1.000 | +1.000 | +0.0028 | 7 |
| dry2025_BSI | +0.998 | +1.000 | +0.0019 | 7 |
| dry2025_EVI | +0.999 | +0.991 | +0.0008 | 7 |

| window | cs_cdf | NDVI | BSI | mean clear obs |
| --- | --- | --- | --- | --- |
| dry2020 | 0.60 | 0.2444 | 0.1788 | 33.0897 |
| dry2020 | 0.80 | 0.2458 | 0.1792 | 31.933 |
| dry2025 | 0.60 | 0.2512 | 0.1837 | 42.1739 |
| dry2025 | 0.80 | 0.2539 | 0.1855 | 39.1787 |

| change under each mask | value |
| --- | --- |
| change_NDVI_0.60 | +0.0068 |
| change_NDVI_0.80 | +0.0081 |
| change_BSI_0.60 | +0.0049 |
| change_BSI_0.80 | +0.0063 |

| aerosol window | mean AAI | 90th percentile AAI | share of days AAI > 1 |
| --- | --- | --- | --- |
| dry2020 | -0.6408 | 0.1291 | 0.0143 |
| dry2025 | 0.8399 | 1.6784 | 0.4097 |
| month_Nov | 0.3645 | 0.9757 | 0.1083 |
| month_Dec | 0.3734 | 1.1119 | 0.1624 |
| month_Jan | 0.6488 | 1.5422 | 0.3333 |
| month_Feb | 0.9095 | 1.8063 | 0.511 |

| window | observation retention at 0.80 vs 0.60 |
| --- | --- |
| dry2020 | Sokoto: 0.981, Kebbi: 0.979, Zamfara: 0.965, Katsina: 0.955, Jigawa: 0.920, Yobe: 0.947, Borno: 0.977, STUDY_AREA: 0.965 |
| dry2025 | Sokoto: 0.928, Kebbi: 0.923, Zamfara: 0.902, Katsina: 0.896, Jigawa: 0.943, Yobe: 0.950, Borno: 0.937, STUDY_AREA: 0.929 |
