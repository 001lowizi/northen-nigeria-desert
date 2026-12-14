# Data Inventory

**Study:** Spatiotemporal Dynamics of Land Use/Land Cover, Vegetation Degradation and Environmental Change across the Nigerian Sahelian Belt (2020–2025)
**Phase:** 01 — Feasibility assessment
**Date:** 14 December 2026
**Platform:** Google Earth Engine, project `dazzling-sector-517617-i1`

**Conventions used in this table**
- **Verified in EE** = an Earth Engine query in this phase confirmed the asset, its structure or its coverage (see `gee_query_log.md` for the exact operation).
- **Documented** = taken from the official GEE Data Catalog / mission documentation page (URL given), not re-queried.
- Coverage end-dates reflect what the catalogue displayed on 13–14 December 2026.
- The full source notes behind this inventory (including mission-status corrections such as Sentinel-2C's launch date and the Sentinel-1B anomaly date) are preserved in `supporting_dataset_research.md`.

---

## 1. Primary satellite sensors

### 1.1 Sentinel-2 harmonised surface reflectance

| Field | Value |
|---|---|
| GEE ID | `COPERNICUS/S2_SR_HARMONIZED` |
| Resolution | 10 m (B2/B3/B4/B8), 20 m (red-edge, B11/B12, SCL), 60 m (B1/B9/QA60); 290 km swath |
| Temporal coverage | 2017-03-28 → present (catalogue showed data to 2026-12-13); nominal 5-day revisit with two satellites |
| Revisit in study window | S2A + S2B throughout 2020–2024; **S2C launched 5 Sep 2024**, took S2B's slot 21 Jan 2025; S2A extension campaign from 13 Mar 2025 boosts revisit over tropical Africa |
| Access | `ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")` (EE); raw via Copernicus Data Space |
| Key limitations | **QA60 is masked 2022-01-25 → 2024-02-28** — the middle of the study window has no QA60 band, so a QA60-based cloud mask would change method mid-series. Use `COPERNICUS/S2_CLOUD_PROBABILITY` or `GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED` consistently across the whole window. `HARMONIZED` removes the +1000 DN shift from processing baseline 04.00 (post-2022-01-25), so reflectance is internally consistent. QA10/QA20 always empty; no B10 in L2A. |
| Verified in EE | ✅ asset exists; annual/monthly availability and cloud statistics queried (see §1.5) |
| Citation | GEE catalog: <https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED> ; mission status: <https://sentiwiki.copernicus.eu/web/s2-mission> |

### 1.2 Sentinel-1 SAR (ground range detected)

| Field | Value |
|---|---|
| GEE ID | `COPERNICUS/S1_GRD` (float version `COPERNICUS/S1_GRD_FLOAT`) |
| Resolution | IW mode, 10 m, VV+VH over land; 250 km swath |
| Temporal coverage | 2014-10-03 → present; nominal 6-day revisit (2 sats), 12-day with one |
| Constellation status in window | **S1B produced no data after 2021-12-23** (end of mission announced 2022-08-03) → Sept 2022–Apr 2025 was effectively single-S1A (12-day); S1C operational May 2025 |
| Access | `ee.ImageCollection("COPERNICUS/S1_GRD")`; raw scenes in requester-pays GCS bucket |
| Key limitations | Speckle, incidence-angle and orbit-direction effects — comparisons must match orbit direction and season. The nominal revisit assumption fails for most of the window at constellation level. |
| Verified in EE | ✅ **acquisition density over the seven states measured** (see §1.5): coverage is present in every year 2020–2025 |
| Citation | <https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S1_GRD> ; <https://sentiwiki.copernicus.eu/web/s1-mission> |

### 1.3 Landsat 8 / 9 Collection 2 Level-2

| Field | Value |
|---|---|
| GEE IDs | `LANDSAT/LC08/C02/T1_L2`, `LANDSAT/LC09/C02/T1_L2` |
| Resolution | 30 m all bands; SR via LaSRC (scale 2.75e-05, offset −0.2); surface temperature via single-channel algorithm (scale 0.00341802, offset 149) |
| Temporal coverage | L8: 2013-03-18 → present; **L9: 2021-10-31 → present** (so 2020–2021 has L8 only); combined L8+L9 ≈ 8-day revisit |
| Landsat 7 | Ends 2024-01-19; orbit drifted since 2017 → **excluded** from the change stack |
| Access | `ee.ImageCollection(...)`; raw files also in requester-pays GCS bucket |
| Key limitations | `QA_PIXEL` CFMASK masking; some scenes are L2SR-only (surface temperature masked); known surface-temperature errors over cloud/shadow (Cook et al. 2014) and missing pixels where ASTER GED emissivity is absent; no nighttime LST. |
| Verified in EE | ✅ annual availability queried (see §1.5) |
| Citation | <https://developers.google.com/earth-engine/datasets/catalog/LANDSAT_LC08_C02_T1_L2> , .../LANDSAT_LC09_C02_T1_L2 ; <https://www.usgs.gov/landsat-missions/landsat-7> (public domain — courtesy USGS) |

### 1.4 MODIS vegetation indices and land surface temperature

| Field | Value |
|---|---|
| GEE IDs | `MODIS/061/MOD13Q1` (Terra NDVI/EVI 250 m, 16-day), `MODIS/061/MYD13Q1` (Aqua), `MODIS/061/MOD13A2` (1 km), `MODIS/061/MOD11A2` (LST 1 km 8-day), `MODIS/061/MOD15A2H` (LAI/FPAR 500 m), `MODIS/061/MOD16A2` (ET 500 m) |
| Temporal coverage | MOD13Q1: 2000-02-18 → 2026-11-17; MYD13Q1: 2002-07-04 → 2026-11-25; MOD11A2: 2000-02-18 → 2026-11-25; **MOD16A2 starts 2021-01-01** (use `MOD16A2GF` for 2020) |
| Mission status | **Terra stops science data collection 2026-12-01** (NASA, 17 Nov 2026) — the whole 2020–2025 window is covered, but there is no Terra continuity beyond it |
| Key limitations | Best-pixel compositing biases VI upward; `DetailedQA`/`SummaryQA` filtering required. MOD11A2 is a simple 8-day average without QA filtering. MOD16 ET is **model output** (Penman-Monteith + reanalysis), not observation. |
| Verified in EE | ✅ MOD13Q1 and MOD11A2 annual counts queried (see §1.5) |
| Citation | <https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD13Q1> ; Terra end: <https://science.nasa.gov/blogs/science-news/2026/11/17/nasas-terra-mission-to-end/> |

### 1.5 Availability measured this phase (Earth Engine, metadata only)

Query scripts: `02_optical_availability.py`, `03_sar_rain_ancillary.py`. Region = dissolved seven states (FAO GAUL 2025). Counts are *scenes intersecting the region*, not pixels.

*(Sentinel-2 / Landsat / MOD13Q1 annual table — see §1.5a below; produced by `02_optical_availability.py`.)*

**Sentinel-1 GRD — annual image counts (verified):**

| 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|------|------|------|------|------|------|
| 700 | 681 | 715 | 778 | 731 | 767 |

Month-of-year profile (2020–2025, summed): 311–383 scenes/month, essentially **uniform across the year**; wet season (Jun–Sep) 33.9 %, dry season (Nov–Mar) 40.3 % of scenes. Orbit directions, instrument modes and polarisations were queried and returned the expected distinct sets (IW, VV+VH).

**Interpretation:** contrary to the fear that the S1B loss would leave holes, the seven states retain **~680–780 S1 acquisitions per year with no seasonal bias** — S1 is usable as a complementary (dry-season-agnostic) source, though per-tile revisit must still be checked before any time-series design.

**CHIRPS daily rainfall (verified):**

| Field | Value |
|---|---|
| GEE ID | `UCSB-CHG/CHIRPS/DAILY` (**not** `UCSB-CHIRPS/...`) |
| Resolution | 0.05° (~5,566 m), daily |
| Extent verified in EE | **1981-01-01 → 2026-10-31** |
| Completeness in window | daily image counts: 2020: 366, 2021: 365, 2022: 365, 2023: 365, 2024: 366, 2025: 365 — **complete for every study year** |
| Limitations | Gauge-sparse Sahel (blended satellite-gauge); **CHC ends v2 production after Dec 2026** and moves to v3 (ERA5/IMERG-based) — cite the version explicitly; baseline break if the series is extended past the window |
| Citation | <https://developers.google.com/earth-engine/datasets/catalog/UCSB_CHG_CHIRPS_DAILY> ; Funk et al. 2015, doi:10.1038/sdata.2015.66 ; <https://chc.ucsb.edu/data/chirps> |

**Other rainfall products (documented, not queried):** `NOAA/PERSIANN-CDR` (27,830 m daily, 1983→2026-07-31, ~3-month lag); `NASA/GPM_L3/IMERG_V07` (~11 km, 30-min, 1998→present, **provisional only beyond 2025-09-30** during the V08 transition).

---

## 2. Land cover, settlement and human-pressure datasets

| Dataset | GEE ID | Resolution / epochs | Verified in EE | Key limitations | Citation |
|---|---|---|---|---|---|
| ESA WorldCover 2020 (v100) | `ESA/WorldCover/v100` | 10 m, single epoch **2020**, 11 classes | documented | One epoch only; project completed | doi:10.5281/zenodo.5571936 |
| ESA WorldCover 2021 (v200) | `ESA/WorldCover/v200` | 10 m, single epoch **2021** | ✅ 1-image collection; band `Map`, class-name/palette properties present | **v100 and v200 used different algorithm versions** → 2020→2021 "change" mixes real and algorithm change. No 2022–2025 map exists; successor (Copernicus LCFM, announced 25 Feb 2026) not confirmed in GEE. | Zanaga et al. 2022, doi:10.5281/zenodo.7254221 ; <https://esa-worldcover.org/en/data-access> |
| GHSL built-up surface | `JRC/GHSL/P2023A/GHS_BUILT_S` | 100 m, 5-yr epochs 1975–2030 | ✅ 12 images, earliest epoch 1975-01-01 | Epochs 2025/2030 are interpolated/projected, not independent observations | doi:10.2905/9F06F36F-4B11-47EC-ABB0-4F8B7B1D72EA |
| GHSL population | `JRC/GHSL/P2023A/GHS_POP` | 100 m, 5-yr epochs 1975–2030 | ✅ asset present (epoch list not exposed as a property) | 2025/2030 epochs are projections; census-driven input uncertainty in Nigeria | doi:10.2905/2FF68A52-5B5B-4A22-8F40-C41DA8332CFE |
| GHSL degree of urbanisation | `JRC/GHSL/P2023A/GHS_SMOD_V2-0` | 1000 m, epochs 1975–2030 | documented | Same epoch caveats | doi:10.2905/A0DF7A6F-49DE-46EA-9BDE-563437A6E2BA |
| Dynamic World (NRT cross-check) | `GOOGLE/DYNAMICWORLD/V1` | 10 m class probabilities, 2015 → present | documented | Built from Sentinel-2 L1C; useful for cross-validation only | <https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_DYNAMICWORLD_V1> |
| VIIRS night-time lights (annual) | `NOAA/VIIRS/DNB/ANNUAL_V22` | 463.83 m, yearly | documented | Catalogue wording about which years V22 covers is ambiguous — **verify assets individually** before building a series | Elvidge et al. 2021, doi:10.3390/rs13050922 |
| VIIRS night-time lights (monthly) | `NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG` | 463.83 m, 2014-01 → 2026-09 | documented | Not filtered for fires/boats; use `cf_cvg` band; zero average ≠ no lights | same |

---

## 3. Surface water

| Field | Value |
|---|---|
| GEE ID | `JRC/GSW1_4/GlobalSurfaceWater` (v1.2 deprecated) |
| Type | **Single composite Image** (not a collection) — verified this phase |
| Bands (verified) | `occurrence`, `change_abs`, `change_norm`, `seasonality`, `recurrence`, `transition`, `max_extent` |
| Resolution / extent | 30 m; **1984-03-16 → 2021-12-31** |
| Verified in EE | ✅ asset type, band list and property names |
| Key limitations | **No 2022–2025 coverage at all** — this product cannot document surface-water change over the last four years of the study window. Its change bands compare 1984–1999 vs 2000–2021. Documented quirk: the `occurrence` band's mask equals the band value (double-counting warning in the GEE docs). |
| Work-arounds for 2022–2025 | (a) classify water from Sentinel-2/Landsat yourself for the whole window; (b) `GOOGLE/DYNAMICWORLD/V1` water class as a cross-check; (c) static baselines `MODIS/006/MOD44W` (250 m, ~2000) and WWF HydroSHEDS (SRTM-derived, static) for context only |
| Citation | <https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_GlobalSurfaceWater> ; Pekel et al. 2016, doi:10.1038/nature20584 |

---

## 4. Terrain and ancillary

| Dataset | GEE ID | Resolution / epoch | Verified in EE | Notes |
|---|---|---|---|---|
| NASADEM | `NASA/NASADEM_HGT/001` | 30 m, acquired Feb 2000 | ✅ asset id | Bands `elevation`, `num`, `swb`; SRTM reprocessed with ASTER GDEM + ICESat/GLAS; EGM96. Used successfully by the pre-existing `test_gee.py`. |
| SRTM 1 arc-second V3 | `USGS/SRTMGL1_003` | 30 m, Feb 2000 | documented | Void-filled with ASTER GDEM2/GMTED2010/NED; coverage 56°S–60°N includes Nigeria |
| Copernicus DEM GLO30 (2024) | `COPERNICUS/DEM/GLO30_2024_1` | 30 m DSM, tiles 2010-12 → 2020-11 | documented | **ImageCollection, not Image** — mosaic + `setDefaultProjection` before terrain operations; EGM2008; free licence with DLR/Airbus attribution notice |
| FAO GAUL 2025 (boundaries) | `FAO/GAUL/2025/level1` | vector, 2025 | ✅ used throughout | **CC-BY-4.0**, FAO/UN; supersedes deprecated GAUL 2015 |
| RESOLVE Ecoregions 2017 | `RESOLVE/ECOREGIONS/2017` | vector, 2017 | ✅ used (query 05) | **CC-BY-4.0**; Dinerstein et al. 2017, doi:10.1093/biosci/bix014 |

Terrain is **static** over 2020–2025 — use it as ancillary (slope, drainage, terrain position), never as a change variable.

---

## 1.5a Optical availability table

Produced by `02_optical_availability.py` (v5), bounding-box filter `[3.471, 10.022, 14.678, 13.901]`, all metadata (no pixels read). Raw values: `scripts/_availability_optical.json`.

| Year | Sentinel-2 SR | S2 < 20 % cloud | S2 < 40 % cloud | S2 mean cloud | Landsat 8 | Landsat 9 | MOD13Q1 |
|---|---|---|---|---|---|---|---|
| 2020 | 8,101 | 4,205 | 4,981 | 35.7 % | 741 | — | 23 |
| 2021 | 8,032 | 4,541 | 5,321 | 31.7 % | 757 | 97 | 23 |
| 2022 | 8,005 | 3,764 | 4,659 | 38.5 % | 748 | 730 | 23 |
| 2023 | 8,028 | 3,518 | 4,564 | 40.1 % | 758 | 767 | 23 |
| 2024 | 8,123 | 3,769 | 4,634 | 39.6 % | 723 | 733 | 23 |
| 2025 | 11,207 | 5,362 | 6,652 | 37.8 % | 751 | 750 | 23 |
| **Total** | **51,496** | 25,159 | 30,811 | 37.2 % | 4,478 | 3,077 | 138 |

Sentinel-2 month-of-year profile (scenes, 2020–2025 summed):

| Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4,069 | 3,745 | 4,292 | 4,336 | 4,491 | 4,347 | 4,444 | 4,387 | 4,324 | 4,414 | 4,169 | 4,478 |

Derived seasonal shares: wet (Jun–Sep) 34.0 %, dry (Nov–Mar) 40.3 %, transition 25.7 %.

Reading notes:
- **Counts are approximate upper bounds** — a bounding box was used because `filterBounds` on the dissolved 7-state polygon repeatedly stalled (>15–31 min, see `gee_query_log.md`). Scene counts include images touching only the box corners.
- **MOD13Q1 = 23 per year** is exactly as expected for a 16-day composite product; the count alone does not prove per-pixel validity.
- **Landsat 9 starts 2021-10-31**, hence 97 scenes in 2021 and ~730–770/yr thereafter; L8 alone covers 2020–mid-2021.
- **The 2025 Sentinel-2 jump (11,207)** is the S2C launch plus the S2A extension campaign — not a revisit change; do not read it as improved data quality.
- Bulk of the year (≈60 %) carries < 40 % scene cloud, so the limiting factor for the Jul–Sep composite is masking/compositing, not acquisition.

---

## 5. Summary of gaps and risks for 2020–2025

| # | Gap / risk | Impact | Mitigation |
|---|-----------|--------|------------|
| 1 | **Sentinel-1 constellation gap** (S1B dead from 2021-12-23; single-sat 12-day scenario to Apr 2025) | Nominal 6-day revisit assumption invalid at global scale | Measured locally: ~680–780 scenes/yr over the study area with no seasonal bias — verify per-tile revisit before designing any S1 time series |
| 2 | **Sentinel-2 QA60 masked 2022-01-25 → 2024-02-28** | A QA60 cloud mask changes method mid-window | Use S2 Cloud Probability or Cloud Score+ **for all six years**, uniformly |
| 3 | **CHIRPS v2 production ends after Dec 2026** | Version/baseline break if the series is extended | Cite "CHIRPS v2" explicitly; plan reprocessing if extended |
| 4 | **JRC surface water ends 2021** | No ready-made 2022–2025 water-change layer | Classify water from optical imagery, or use Dynamic World as cross-check |
| 5 | **WorldCover only 2020 and 2021, different algorithms** | Cannot be used as a change product; only as a training/validation aid | Classify the study period ourselves; use WorldCover for ancillary context |
| 6 | **MODIS Terra ends 2026-12-01** | Window fully covered, no forward continuity | Fine for 2020–2025; note in methods |
| 7 | **MOD16A2 starts 2021-01-01** | One-year gap at a 2020 start | Use `MOD16A2GF` or start ET analysis in 2021 |
| 8 | **Landsat 7 ended 2024-01-19, orbit drift since 2017** | Unusable for consistent change detection | Exclude L7; L8+L9 covers the window (L9 from 2021-10-31) |
| 9 | **GPM IMERG provisional beyond 2025-09-30** | Late-2025 rainfall may be revised | Prefer CHIRPS for the main rainfall analysis |
| 10 | **GHSL 2025 epoch is projected** | Cannot be presented as observed population change | Label clearly; corroborate with VIIRS lights |
| 11 | **Mid-window sensor transitions** (S2C 2024/2025, S1C 2024/2025) | Subtle revisit/composition shifts | Record per-image `SPACECRAFT_NAME` in the archive |
| 12 | **Seven states are 84 % Sudanian, only 14 % Sahelian** (RESOLVE) | Mislabeling risk for the whole study | Stratify all results by ecoregion/rainfall band — see `study_area_assessment.md` |

---

## 6. Recommended data stack for the main study

| Purpose | Primary source | Secondary / validation |
|---|---|---|
| LULC classification (10 m) | Sentinel-2 SR harmonised, seasonal composites (wet + dry) | ESA WorldCover 2020/2021 for label transfer & accuracy reference; Dynamic World cross-check |
| Vegetation condition / trends | Sentinel-2 NDVI (10 m) + MOD13Q1 (250 m, 16-day, full window) | Landsat 8/9 (30 m) for a longer, coarser series |
| Moisture / structure independent of cloud | Sentinel-1 GRD VV/VH (matched orbit direction, season) | — |
| Rainfall (driver) | CHIRPS v2 daily → seasonal/annual aggregates | PERSIANN-CDR or IMERG for sensitivity |
| Drought / thermal stress | MOD11A2 LST | Landsat surface temperature (spot checks) |
| Settlement / human pressure | GHSL built-up (1975–2030 epochs) | VIIRS night-time lights |
| Surface water | Own classification of S2/Landsat for 2020–2025 | JRC GSW as historical baseline to 2021 |
| Terrain | NASADEM (30 m) | Copernicus DEM GLO30 |
| Boundaries / strata | FAO GAUL 2025 (reporting units) | RESOLVE 2017 ecoregions + CHIRPS rainfall bands (strata) |
