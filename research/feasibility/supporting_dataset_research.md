# Dataset feasibility research — Nigerian Sahelian Belt (Sokoto, Kebbi, Zamfara, Katsina, Jigawa, Yobe, Borno), 2020–2025, Google Earth Engine

Compiled 13 December 2026. All URLs are official sources (GEE Data Catalog pages, mission pages, publisher sites).
"Availability" dates are as displayed on the GEE catalog page on the compilation date.

---

## Corrections to premises in the brief

- **Sentinel-2C was launched 5 September 2024**, not December 2024. (5 December 2024 is Sentinel-1C's launch date.) S2C replaced S2A operationally on 21 January 2025; S2A then began an extension campaign from 13 March 2025 boosting revisit over tropical Africa. Source: https://sentiwiki.copernicus.eu/web/s2-mission
- **Sentinel-1B anomaly date is 23 December 2021** (no radar data from that date), not June 2021; end of mission was announced 3 August 2022 (the page elsewhere says "declared in July 2022"). Source: https://sentiwiki.copernicus.eu/web/s1-mission

---

## 1. Sentinel-2 optical surface reflectance

| Field | Value |
|---|---|
| Official name | Copernicus Sentinel-2 MSI Level-2A surface reflectance (harmonized) |
| GEE ID | `COPERNICUS/S2_SR_HARMONIZED` |
| Resolution | 10 m (B2, B3, B4, B8), 20 m (B5, B6, B7, B8A, B11, B12, SCL), 60 m (B1, B9, QA60); 290 km swath |
| Temporal coverage | 2017-03-28 → present (page showed end 2026-12-13); 5-day nominal revisit (two satellites) |
| Access | GEE `ImageCollection('COPERNICUS/S2_SR_HARMONIZED')`; raw data via Copernicus Data Space |
| Key limitations | QA60 was rasterized cloud polygons until 2022-01-25 then discontinued, and is **masked out entirely 2022-01-25 → 2024-02-28 inclusive** — i.e. the middle of the study window has no QA60; use `COPERNICUS/S2_CLOUD_PROBABILITY` or `GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED` instead. `HARMONIZED` reverses the +1000 DN shift applied for PROCESSING_BASELINE ≥ 04.00 after 2022-01-25, so the collection is internally consistent. QA10/QA20 are always empty; B10 absent (L2A); MSK_CLASSI_* bands masked before Feb 2024. 2017–2018 L2 coverage in EE is not yet global. |
| Citation | GEE catalog: https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED ; mission status: https://sentiwiki.copernicus.eu/web/s2-mission |

Mission status: S2A (2015), S2B (2017), S2C (5 Sept 2024, operational in S2B's slot from 21 Jan 2025), S2D to succeed S2B; systematic global L2A generation since 13 Dec 2018; 13 bands, 10:30 MLST.

## 2. Sentinel-1 SAR

| Field | Value |
|---|---|
| Official name | Sentinel-1 Ground Range Detected (GRD) |
| GEE ID | `COPERNICUS/S1_GRD` (on-the-fly radiometric terrain correction; `COPERNICUS/S1_GRD_FLOAT` for float output) |
| Resolution | IW mode, 10 m, VV+VH over land; 250 km swath, 5×20 m native |
| Temporal coverage | 2014-10-03 → present; nominal 6-day revisit (two satellites), 12-day with one satellite |
| Access | GEE `ImageCollection('COPERNICUS/S1_GRD')`; raw scenes in requester-pays GCS bucket |
| Key limitations | Speckle and incidence-angle effects; acquisition density over any given Sahelian tile is far below the nominal revisit (orbit/timeliness constraints) — **not verified for Nigeria specifically**. Major constellation gap: S1B produced no data after 23 Dec 2021 (EOM 3 Aug 2022), so Sept 2022 – April 2025 was a single-S1A (12-day) scenario; S1C fully operational early May 2025; S1D operational mid-April 2026, taking over from S1A at end of June 2026 (S1A end of operations planned end of June 2026). |
| Citation | GEE catalog: https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S1_GRD ; mission status: https://sentiwiki.copernicus.eu/web/s1-mission |

## 3. Landsat 8 / 9 (+ Landsat 7) Level-2

| Field | Value |
|---|---|
| Official name | USGS Landsat Collection 2 Level-2 (Surface Reflectance + Surface Temperature) |
| GEE IDs | `LANDSAT/LC08/C02/T1_L2`, `LANDSAT/LC09/C02/T1_L2`, `LANDSAT/LE07/C02/T1_L2` |
| Resolution | 30 m all bands (SR via LaSRC: scale 2.75e-05, offset −0.2; ST via RIT/JPL single-channel: scale 0.00341802, offset 149) |
| Temporal coverage | L8: 2013-03-18 → present; **L9: 2021-10-31 → present**; **L7: 1999-05-28 → 2024-01-19** (mission ended; USGS "End of an era" page, 26 years in orbit). 16-day revisit each → ~8-day combined L8+L9. |
| Access | GEE; raw Collection 2 files also in requester-pays GCS bucket + BigQuery geo index |
| Key limitations | `QA_PIXEL` CFMASK masking; PROCESSING_LEVEL L2SP vs L2SR (some scenes have SR only, ST masked out). Known ST issues: cloud/shadow error (Cook et al. 2014, doi:10.3390/rs61111244), missing pixels where ASTER GED emissivity absent (static through time), no nighttime ST (needs ASTER NDVI). Landsat 7's orbit has drifted to an earlier acquisition time since 2017 — avoid L7 for change detection in the study window (it also ends Jan 2024). Public domain, credit "courtesy of the U.S. Geological Survey". |
| Citation | https://developers.google.com/earth-engine/datasets/catalog/LANDSAT_LC08_C02_T1_L2 , .../LANDSAT_LC09_C02_T1_L2 , .../LANDSAT_LE07_C02_T1_L2 ; https://www.usgs.gov/landsat-missions/landsat-7 |

## 4. MODIS vegetation indices

| Field | Value |
|---|---|
| Official names / GEE IDs | Terra Vegetation Indices 16-Day Global 250 m: `MODIS/061/MOD13Q1`; Aqua: `MODIS/061/MYD13Q1`; Terra 1 km: `MODIS/061/MOD13A2` |
| Resolution | 250 m (MOD13Q1/MYD13Q1: NDVI, EVI, DetailedQA, SummaryQA + SR bands), 1000 m (MOD13A2) |
| Temporal coverage | MOD13Q1: 2000-02-18 → **2026-11-17**; MYD13Q1: 2002-07-04 → 2026-11-25; MOD13A2: 2000-02-18 → 2026-11-17. 16-day cadence. |
| Access | GEE `ee.ImageCollection('MODIS/061/...')` |
| Key limitations | Best-pixel compositing (low cloud, low view angle, highest VI) biases composites upward; DetailedQA/SummaryQA filtering required. **Terra stops collecting science data 1 December 2026** (NASA announcement 17 Nov 2026), which is why the Terra collections now end mid/late November 2026 — no forward continuity from Terra; Aqua status after Terra's end not verified. |
| Citation | https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD13Q1 , .../MODIS_061_MYD13Q1 , .../MODIS_061_MOD13A2 ; Terra end: https://science.nasa.gov/blogs/science-news/2026/11/17/nasas-terra-mission-to-end/ |

## 5. MODIS LST, evapotranspiration, LAI/FPAR

| Field | Value |
|---|---|
| GEE IDs | `MODIS/061/MOD11A2` (LST 8-day 1 km), `MODIS/061/MOD16A2` (ET 8-day 500 m), `MODIS/061/MOD15A2H` (LAI/FPAR 8-day 500 m) |
| Resolution | 1000 m (MOD11A2), 500 m (MOD16A2, MOD15A2H) |
| Temporal coverage | MOD11A2: 2000-02-18 → 2026-11-25; MOD15A2H: 2000-02-18 → 2026-11-25; **MOD16A2: 2021-01-01 → 2026-11-17** (v6.1 has no data before 2021; MODIS Science Team recommends gap-filled MOD16A2GF for 2000–2022) |
| Access | GEE `ee.ImageCollection('MODIS/061/...')` |
| Key limitations | MOD11A2 is a simple average of daily LST with no QA filtering (QA set by majority of inputs); LST scale 0.02 K, QC bits for emissivity/LST error; MOD16 ET depends on reanalysis met inputs and climatology LAI/FPAR backups — treat as model output, not observation; Terra end (Dec 2026) applies here too. |
| Citation | https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD11A2 , .../MODIS_061_MOD16A2 , .../MODIS_061_MOD15A2H |

## 6. Precipitation

| Product | GEE ID | Resolution / cadence | Coverage | Key limitations | Citation |
|---|---|---|---|---|---|
| CHIRPS v2 daily | `UCSB-CHG/CHIRPS/DAILY` (note: **not** `UCSB-CHIRPS/...`) | 0.05° (~5566 m), daily | 1981-01-01 → 2026-10-31 | Gauge-sparse Sahel; **CHC will end v2 production after December 2026** and transition to v3 (`UCSB-CHC/CHIRPS/V3/DAILY_RNL` ERA5-based, `.../DAILY_SAT` IMERG-based) — a version/baseline break after the study window | https://developers.google.com/earth-engine/datasets/catalog/UCSB_CHG_CHIRPS_DAILY ; https://chc.ucsb.edu/data/chirps ; Funk et al. 2015 doi:10.1038/sdata.2015.66 |
| PERSIANN-CDR | `NOAA/PERSIANN-CDR` | 27830 m, daily | 1983-01-01 → 2026-07-31 | IR-based with ~3-month production lag (quarterly); coarse IR retrieval of Sahelian convective storms | https://developers.google.com/earth-engine/datasets/catalog/NOAA_PERSIANN_CDR ; doi:10.7289/V51V5BWQ ; Ashouri et al. 2015 doi:10.1175/BAMS-D-13-00068.1 |
| GPM IMERG V07 | `NASA/GPM_L3/IMERG_V07` | 11132 m (0.1°), 30-minute | 1998-01-01 → present (2026-12-12) | Products beyond **2025-09-30 are provisional only** (provider transition to V08); TRMM-era extension caveats; gauge-calibrated final run lags | https://developers.google.com/earth-engine/datasets/catalog/NASA_GPM_L3_IMERG_V07 ; doi:10.5067/GPM/IMERG/3B-HH/07 |

## 7. Land cover / land use

| Product | GEE ID | Resolution / epochs | Key limitations | Citation |
|---|---|---|---|---|
| ESA WorldCover 2020 (v100) | `ESA/WorldCover/v100` | 10 m, single epoch 2020 (2020-01-01 → 2021-01-01) | One class band, 11 classes; **project completed** — no 2022/2023/2024/2025 maps; successor announced 25 Feb 2026: Copernicus LCFM product suite (existence in GEE unverified) | https://developers.google.com/earth-engine/datasets/catalog/ESA_WorldCover_v100 ; doi:10.5281/zenodo.5571936 |
| ESA WorldCover 2021 (v200) | `ESA/WorldCover/v200` | 10 m, single epoch 2021 | v100 and v200 used **different algorithm versions**, so 2020→2021 "change" mixes real change and algorithm change (officially stated on esa-worldcover.org) | https://developers.google.com/earth-engine/datasets/catalog/ESA_WorldCover_v200 ; Zanaga et al. 2022 doi:10.5281/zenodo.7254221 ; https://esa-worldcover.org/en/data-access |
| GHSL built-up surface | `JRC/GHSL/P2023A/GHS_BUILT_S` | 100 m, epochs 1975–2030 in 5-yr steps | Interpolated/extrapolated epochs — the 2025 epoch is not an independent observation; derived from Sentinel-2 + Landsat composites | https://developers.google.com/earth-engine/datasets/catalog/JRC_GHSL_P2023A_GHS_BUILT_S ; doi:10.2905/9F06F36F-4B11-47EC-ABB0-4F8B7B1D72EA |
| GHSL degree of urbanisation (SMOD) | `JRC/GHSL/P2023A/GHS_SMOD_V2-0` | 1000 m, epochs 1975–2030 | Same 5-yr epoch caveats; classes 10–30 | https://developers.google.com/earth-engine/datasets/catalog/JRC_GHSL_P2023A_GHS_SMOD_V2-0 ; doi:10.2905/A0DF7A6F-49DE-46EA-9BDE-563437A6E2BA |

(Also available for near-real-time cross-check: `GOOGLE/DYNAMICWORLD/V1`, 10 m class probabilities from Sentinel-2 L1C, 2015-06-27 → present — https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_DYNAMICWORLD_V1)

## 8. Surface water

| Field | Value |
|---|---|
| Official name | JRC Global Surface Water Mapping Layers v1.4 |
| GEE ID | `JRC/GSW1_4/GlobalSurfaceWater` (v1.2 deprecated) |
| Resolution | 30 m |
| Temporal coverage | **1984-03-16 → 2021-12-31** (data end 2021; page availability shown to 2022-01-01) |
| Access | GEE |
| Key limitations | **No updates after 2021 → cannot detect 2022–2025 water change** (core gap for this study window); 7 bands (occurrence, change_abs, change_norm, seasonality, recurrence, transition, max_extent) comparing 1984–1999 vs 2000–2021; built from 4,716,475 Landsat 5/7/8 scenes; documented quirk: the occurrence band's mask equals the band value (double-counting warning in GEE docs). Static alternatives: `MODIS/006/MOD44W` (250 m land water mask, circa 2000), `WWF/HydroSHEDS` basins/river networks (static, SRTM-derived). |
| Citation | https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_GlobalSurfaceWater ; Pekel et al. 2016 Nature doi:10.1038/nature20584 |

## 9. Elevation / topography

| Product | GEE ID | Resolution / epoch | Notes & limitations | Citation |
|---|---|---|---|---|
| SRTM 1 arc-second V3 (SRTM Plus) | `USGS/SRTMGL1_003` | 30 m, acquired 2000-02-11 → 2000-02-22 | Void-filled with open data (ASTER GDEM2, GMTED2010, NED); coverage 56°S–60°N includes Nigeria; single `elevation` band; EGM96 | https://developers.google.com/earth-engine/datasets/catalog/USGS_SRTMGL1_003 ; Farr et al. 2007 doi:10.1029/2005RG000183 |
| NASADEM | `NASA/NASADEM_HGT/001` | 30 m, Feb 2000 | Bands `elevation`, `num`, `swb`; SRTM reprocessed with ASTER GDEM + ICESat GLAS + PRISM void reduction; EGM96 in merged void-free files | https://developers.google.com/earth-engine/datasets/catalog/NASA_NASADEM_HGT_001 |
| Copernicus DEM GLO30 (2024 release) | `COPERNICUS/DEM/GLO30_2024_1` | 30 m DSM, tiles acquired 2010-12 → 2020-11 | **ImageCollection, not Image** (mixed source resolutions — mosaic + `setDefaultProjection` before slope/terrain ops); bands DEM/EDM/FLM/HEM/WBM; EGM2008 (EPSG:3855); free licence with DLR/Airbus attribution notice; older `COPERNICUS/DEM/GLO30` no longer in catalog | https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_DEM_GLO30_2024_1 |

Topography is static for a 2020–2025 change study — use it as ancillary (terrain, drainage), not as a change variable.

## 10. Nighttime lights, population, human settlement

| Product | GEE ID | Resolution / coverage | Key limitations | Citation |
|---|---|---|---|---|
| VIIRS DNB annual V2.2 | `NOAA/VIIRS/DNB/ANNUAL_V22` | 463.83 m, yearly; GEE availability 2012-04-01 → 2025-01-01 | Catalog description says the V22 series is "for 2022" with earlier years in ANNUAL_V21, while the availability range spans 2012–2024 — **verify year-by-year which images are present**; bands average/median/maximum/minimum + `cf_cvg` (cloud-free coverage) | https://developers.google.com/earth-engine/datasets/catalog/NOAA_VIIRS_DNB_ANNUAL_V22 ; Elvidge et al. 2021 doi:10.3390/rs13050922 |
| VIIRS DNB monthly (stray-light corrected) | `NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG` | 463.83 m, monthly; 2014-01-01 → 2026-09-01 | V1 is **not filtered** for fires/boats/aurora; use `cf_cvg` (zero average ≠ no lights); tropical cloud cover reduces usable months; swath-edge zones excluded | https://developers.google.com/earth-engine/datasets/catalog/NOAA_VIIRS_DNB_MONTHLY_V1_VCMSLCFG |
| GHSL population | `JRC/GHSL/P2023A/GHS_POP` | 100 m, 5-yr epochs 1975–2030 | 2025 and 2030 epochs are **projections** derived from CIESIN GPWv4.11 + GHSL built-up — not observations; census-driven input uncertainty in Nigeria | https://developers.google.com/earth-engine/datasets/catalog/JRC_GHSL_P2023A_GHS_POP ; doi:10.2905/2FF68A52-5B5B-4A22-8F40-C41DA8332CFE |

---

## Risks and gaps for the 2020–2025 window

1. **Sentinel-1 revisit collapse (largest SAR risk).** S1B produced no data from 23 Dec 2021 and was retired 3 Aug 2022; Sept 2022 – April 2025 was a single-S1A, 12-day scenario. Any 6-day assumption fails for most of the study window. S1C (operational May 2025) and S1D (operational April 2026) restore density only at the very end. Actual per-tile acquisition density over northern Nigeria was not verified.
2. **Sentinel-2 QA60 hole.** QA60 is masked 2022-01-25 → 2024-02-28, covering most of the window. Cloud masking must use S2 Cloud Probability or Cloud Score+ consistently across 2020–2025, otherwise QA methodology changes mid-series.
3. **CHIRPS v2 sunset.** v2 production ends after December 2026; v3 (ERA5- or IMERG-based) changes the baseline. The 2020–2025 window itself is complete in v2, but cite the version explicitly and plan reprocessing if the series is extended.
4. **JRC Global Surface Water ends 2021** — no 2022–2025 surface-water change layer exists in this product; lake/reservoir/river change for the last four years needs an alternative (Dynamic World or local Landsat/Sentinel-2 classification).
5. **ESA WorldCover has only two epochs (2020, 2021), produced with different algorithm versions**; there is no 2022–2025 map, and the announced successor (Copernicus LCFM, 25 Feb 2026) is not yet confirmed in GEE. Land-cover change over the window must be classified from scratch.
6. **MODIS Terra is ending.** Terra stops science data collection on 1 December 2026; MOD13Q1/MOD13A2/MOD11A2/MOD15A2H/MOD16A2 all now terminate (GEE ends 2026-11-17/25). The 2020–2025 window is fully covered, but there is no Terra continuity afterwards; Aqua's own end date is unverified, and VIIRS/NPP successor products (e.g., VNP13A1) were not verified in GEE.
7. **MOD16A2 v6.1 starts only 2021-01-01** — for a 2020 start use MOD16A2GF or accept a one-year gap; ET products are model output driven by reanalysis.
8. **Landsat 7 ends 1999…2024-01-19 and its orbit drifts since 2017** — exclude L7 from the 2020–2025 change stack; rely on L8+L9 (8-day combined), which is complete for the window (L9 from 2021-10-31).
9. **GPM IMERG V07 is provisional only beyond 2025-09-30** (V08 transition) — final (gauge-calibrated) status for late-2025 data must be checked before publication; PERSIANN-CDR lags ~3 months and its GEE availability ends 2026-07-31.
10. **GHSL 2025 epoch is a projection, not a measurement** — do not present it as observed population change.
11. **VIIRS annual V22 year coverage is ambiguous in the catalog** (2012–2024 availability vs "2022" description) — verify assets individually before building a 2020–2025 lights series.
12. **Mid-window sensor transitions** (S2C launch 5 Sept 2024 / operational Jan 2025; S1C Dec 2024 / May 2025; S1D Nov 2025) can introduce subtle revisit/composition changes — record per-image space-craft IDs.

### Unverified items (flagged)
- Sentinel-1 acquisition density specifically over the seven Nigerian states.
- CHIRPS performance/bias in arid Sahelian zones (literature not fetched — `websearch` unavailable, HTTP 402).
- SRTM void-filling quality over north-east Nigeria.
- Aqua MODIS mission end date; existence of VIIRS successors in GEE.
- ESA WorldCover v210/v2025 existence (site news shows only 2020/2021 maps and the LCFM succession).
- USGS Landsat data-policy page details (public-domain status taken from GEE Terms of Use).
- GEE `MODIS/061` ingestion cadence details.
