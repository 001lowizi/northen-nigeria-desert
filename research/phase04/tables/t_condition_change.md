# Condition change and persistence

| change | study area | Sokoto | Kebbi | Zamfara | Katsina | Jigawa | Yobe | Borno |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dry_NDVI | 0.0068 | 0.0268 | 0.0018 | 0.0234 | 0.01 | -0.0183 | 0.0038 | 0.0015 |
| wet_NDVI | 0.0352 | 0.0196 | -0.0379 | 0.0399 | 0.0334 | 0.024 | 0.0581 | 0.0662 |
| dry_EVI | -0.0008 | 0.0078 | -0.0035 | 0.0015 | 0.0006 | -0.0157 | -0.0003 | -0.0001 |
| wet_EVI | 0.0127 | 0.0055 | -0.0393 | 0.0121 | 0.019 | 0.0113 | 0.0357 | 0.0261 |

Persistence screen on NDVI (dead band +/-0.02):

| zone | decline both | mixed / dead band | increase both |
| --- | --- | --- | --- |
| STUDY_AREA_union | 0.0758 | 0.7195 | 0.2047 |
| Sokoto | 0.0528 | 0.6229 | 0.3243 |
| Kebbi | 0.1707 | 0.7214 | 0.108 |
| Zamfara | 0.0584 | 0.6037 | 0.3379 |
| Katsina | 0.0507 | 0.7366 | 0.2126 |
| Jigawa | 0.1282 | 0.8423 | 0.0295 |
| Yobe | 0.0209 | 0.8316 | 0.1475 |
| Borno | 0.0722 | 0.7007 | 0.2271 |

| season | NDVI change | EVI change | same sign |
| --- | --- | --- | --- |
| dry | 0.0068 | -0.0008 | False |
| wet | 0.0352 | 0.0127 | True |
