# Data sources

This file documents the principal third-party data sources used in the
Northern Nigeria LULC and Environmental Change Study (2020–2025). It records
the product/version, the identifier used in the project scripts (Google Earth
Engine asset IDs where applicable), the role in the study, the official access
location and the applicable licence or usage restriction.

**Scope note.** This file does not grant any rights to third-party materials.
Licences and terms remain those of the original providers and may change;
reusers should check the current official terms. URLs and licence statements
below were checked against provider or Earth Engine catalogue pages on
19 December 2026. Bibliographic references are in
[`research/phase06/manuscript/references.md`](research/phase06/manuscript/references.md).

## 1. Copernicus Sentinel-2 Level-2A surface reflectance (Harmonized)

| Item | Details |
| --- | --- |
| Product / version | Copernicus Sentinel-2 MSI Level-2A surface reflectance, Harmonized collection |
| Project identifier | `COPERNICUS/S2_SR_HARMONIZED` |
| Resolution | 10 m (B2, B3, B4, B8), 20 m (B8A, B11, B12, red-edge and SCL), 60 m |
| Official access | Copernicus Data Space Ecosystem: <https://dataspace.copernicus.eu/>; Earth Engine catalogue: <https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED> |
| Role in study | Primary optical input. Wet-season (1 June–30 September) and dry-season (1 November–end February) median composites for 2020 and 2025; bands B2, B3, B4, B8 at 10 m and B8A, B11, B12 resampled to 10 m; spectral indices NDVI, SAVI, EVI, BSI and MNDWI; true-colour reference panels in Phase 05 (1 June–1 October). |
| Licence / restrictions | Free, full and open access under the Copernicus Sentinel Data Terms and Conditions (see <https://dataspace.copernicus.eu/terms-and-conditions> and the Earth Engine dataset terms). Attribution to the Copernicus Programme/ESA is required. Raw scenes are not redistributed in this repository. |
| Reference | Drusch et al. (2012), doi:10.1016/j.rse.2011.11.026 |

## 2. Google Earth Engine

| Item | Details |
| --- | --- |
| Product / version | Google Earth Engine planetary-scale geospatial analysis platform |
| Official access | <https://earthengine.google.com/>; Terms of Service: <https://earthengine.google.com/terms/> |
| Role in study | Processing platform for Sentinel-2 cloud masking and compositing, index calculation, Random Forest classification, probability sampling, product comparison layers and the two Phase 06 cartographic cache operations (SRTM elevation render, HydroRIVERS channel overlay, Nigeria outline union). |
| Licence / restrictions | Use is governed by the Google Earth Engine Terms of Service. The service is free for research, education and nonprofit use; commercial use may require a paid agreement. Scripts contain project identifiers (for example `dazzling-sector-517617-i1`), not credentials. Users must authenticate with their own Google Earth Engine account/project. |
| Reference | Gorelick et al. (2017), doi:10.1016/j.rse.2017.06.031 |

## 3. Cloud Score+ (cloud mask)

| Item | Details |
| --- | --- |
| Product / version | Cloud Score+ S2 Harmonized V1 (`cs_cdf` band) |
| Project identifier | `GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED` |
| Official access | Earth Engine catalogue: <https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_CLOUD_SCORE_PLUS_V1_S2_HARMONIZED> |
| Role in study | Cloud/shadow masking (`cs_cdf >= 0.60`) of Sentinel-2 scenes for the 2020–2025 seasonal composites and Phase 05 Sentinel-2 reference panels; the shadow band was not used because it is not available across the whole archive. |
| Licence / restrictions | CC-BY-4.0 per the Earth Engine catalogue page. |
| Reference | Pasquarella et al. (2023), doi:10.1109/CVPRW59228.2023.00206 |

## 4. Dynamic World

| Item | Details |
| --- | --- |
| Product / version | Dynamic World V1 near-real-time 10 m land cover; annual label mode |
| Project identifier | `GOOGLE/DYNAMICWORLD/V1` |
| Official access | Earth Engine catalogue: <https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_DYNAMICWORLD_V1>; project site: <https://dynamicworld.app/> |
| Role in study | Training labels for the Phase 03 Random Forest model (annual label modes, 250 points per class per year for the seven-class model); comparison product in Phase 05; reference for the separate Phase 04 Dynamic World-reference class-area estimates, which are not treated as independent. |
| Licence / restrictions | CC-BY-4.0. The Earth Engine catalogue requires the attribution: “This dataset is produced for the Dynamic World Project by Google in partnership with National Geographic Society and the World Resources Institute.” Contains modified Copernicus Sentinel data [2015–present]. Raw Dynamic World layers are not redistributed here. |
| Reference | Brown et al. (2022), doi:10.1038/s41597-022-01307-4 |

## 5. ESA WorldCover

| Item | Details |
| --- | --- |
| Product / version | ESA WorldCover 10 m 2020 v100 and 2021 v200 (no 2022–2025 product exists) |
| Project identifiers | `ESA/WorldCover/v100` (2020), `ESA/WorldCover/v200` (2021) |
| Official access | <https://esa-worldcover.org/en/data-access>; Earth Engine catalogues: <https://developers.google.com/earth-engine/datasets/catalog/ESA_WorldCover_v100> and <https://developers.google.com/earth-engine/datasets/catalog/ESA_WorldCover_v200> |
| Role in study | Comparison product in Phase 05, collapsed to the four study classes. WorldCover 2020 and 2021 were evaluated as context; WorldCover 2021 (reference year 2021) was evaluated against 2025 points only as temporally mismatched context. |
| Licence / restrictions | CC-BY-4.0 per the Earth Engine catalogue and ESA WorldCover data access page. Raw WorldCover layers are not redistributed here. |
| References | Zanaga et al. (2021), doi:10.5281/zenodo.5571936; Zanaga et al. (2022), doi:10.5281/zenodo.7254221 |

## 6. CHIRPS daily precipitation (version 2)

| Item | Details |
| --- | --- |
| Product / version | Climate Hazards Center CHIRPS daily precipitation v2, 0.05° (~5.6 km) |
| Project identifier | `UCSB-CHG/CHIRPS/DAILY` |
| Official access | Climate Hazards Center: <https://www.chc.ucsb.edu/data/chirps>; Earth Engine catalogue: <https://developers.google.com/earth-engine/datasets/catalog/UCSB_CHG_CHIRPS_DAILY> |
| Role in study | Seasonal and annual rainfall for 2016–2025; rainfall-band study stratification; wet-season rainfall versus following dry-season NDVI descriptive context (2020–2025, n = 6 years). |
| Licence / restrictions | Public domain as registered with Creative Commons; the CHC CHIRPS page states that Pete Peterson has waived copyright and related or neighboring rights to CHIRPS. Attribution by citation is requested. Raw rainfall grids are not redistributed here. |
| Reference | Funk et al. (2015), doi:10.1038/sdata.2015.66 |

## 7. SRTM terrain (SRTMGL1 v3)

| Item | Details |
| --- | --- |
| Product / version | NASA Shuttle Radar Topography Mission (SRTM) 1 arc-second global digital elevation model, v3 (`SRTMGL1_003`), void-filled |
| Project identifier | `USGS/SRTMGL1_003` |
| Official access | USGS EarthExplorer: <https://earthexplorer.usgs.gov/>; Earth Engine catalogue: <https://developers.google.com/earth-engine/datasets/catalog/USGS_SRTMGL1_003> |
| Role in study | Cartographic terrain only: restrained hillshade under the Phase 06 LULC maps and illustrative terrain inset; static context, not a classification predictor or change variable. |
| Licence / restrictions | Publicly available US Government data (NASA/USGS). The Earth Engine catalogue terms link to the JPL Image Use Policy. Credit USGS/NASA and cite Farr et al. (2007). The repository contains only a derived grayscale elevation cache, not raw DEM tiles. |
| Reference | Farr et al. (2007), doi:10.1029/2005RG000183 |

## 8. HydroRIVERS / HydroSHEDS FreeFlowingRivers

| Item | Details |
| --- | --- |
| Product / version | HydroRIVERS reach network, served in Earth Engine as HydroSHEDS FreeFlowingRivers |
| Project identifier | `WWF/HydroSHEDS/v1/FreeFlowingRivers` |
| Official access | HydroSHEDS: <https://www.hydrosheds.org/products/hydrorivers>; Earth Engine catalogue: <https://developers.google.com/earth-engine/datasets/catalog/WWF_HydroSHEDS_v1_FreeFlowingRivers> |
| Role in study | Mapped channel network: Phase 04 drainage-length context and Phase 06 line overlay on maps (major reaches mean discharge ≥ 100 m³ s⁻¹; minor reaches < 100 m³ s⁻¹). Represents mapped hydrography, not observed flow, and is never a land-cover class. |
| Licence / restrictions | HydroSHEDS data are freely available for scientific, educational and commercial use under the HydroSHEDS license agreement; attribution and terms are described at the HydroSHEDS product page. The repository contains only a derived cartographic overlay, not raw HydroRIVERS vectors. |
| References | Lehner et al. (2008), doi:10.1029/2008EO100001; Lehner & Grill (2013), doi:10.1002/hyp.9740 |

## 9. Administrative boundaries (FAO GAUL 2025)

| Item | Details |
| --- | --- |
| Product / version | FAO Global Administrative Unit Layers (GAUL), 2025 release level 1 (`FAO/GAUL/2025/level1`); Nigeria national outline derived as the union of the 37 level-1 units |
| Project identifier | `FAO/GAUL/2025/level1` |
| Official access | FAO data catalogue: <https://data.apps.fao.org/catalog/iso/>; Earth Engine catalogue: <https://developers.google.com/earth-engine/datasets/catalog/FAO_GAUL_2025_level1> |
| Role in study | Seven state boundaries (Sokoto, Kebbi, Zamfara, Katsina, Jigawa, Yobe, Borno) used for sampling, mapping, state labels and study-area extent (267,583 km²); Nigeria outline used in the map inset. |
| Licence / restrictions | CC-BY-4.0 per the Earth Engine catalogue. Attribution to FAO is required; FAO's standard designation disclaimer applies (see catalogue page). The repository includes derived boundary extracts (`research/analysis/data/_state_boundaries.geojson` and `research/phase06/data/_nigeria_boundary.geojson`). |
| Reference | FAO (2025), *The Global Administrative Unit Layers (GAUL) 2024*, doi:10.4060/cd4262en (as listed in the manuscript reference list; the Earth Engine asset is the 2025 release) |

## 10. Global Human Settlement Layer (GHSL) built-up surface

| Item | Details |
| --- | --- |
| Product / version | GHSL P2023A built-up surface grid (`GHS_BUILT_S`), 2020 epoch, 100 m |
| Project identifier | `JRC/GHSL/P2023A/GHS_BUILT_S` (2020 image) |
| Official access | Copernicus GHSL: <https://human-settlement.emergency.copernicus.eu/>; Earth Engine catalogue: <https://developers.google.com/earth-engine/datasets/catalog/JRC_GHSL_P2023A_GHS_BUILT_S> |
| Role in study | Predictor feature (`ghsl_built`) in the 13-feature Random Forest model; it improved separation of built-up areas. |
| Licence / restrictions | Produced by the European Commission Joint Research Centre as open and free data; reuse is authorised provided the source is acknowledged (European Commission Reuse and Copyright Notice, linked from the catalogue page). |
| Reference | Pesaresi et al. (2024), doi:10.1080/17538947.2024.2390454 |

## 11. Population and ancillary datasets (where used, or assessed only)

| Dataset | Identifier / access | Role and status | Licence / restrictions |
| --- | --- | --- | --- |
| GHSL population grid | `JRC/GHSL/P2023A/GHS_POP`, 100 m, 5-year epochs 1975–2030; <https://developers.google.com/earth-engine/datasets/catalog/JRC_GHSL_P2023A_GHS_POP> | Assessed in Phase 01 feasibility only; **not used** in the final Random Forest features, accuracy assessment or results. The 2025/2030 epochs are projections. | Open and free GHSL data under European Commission reuse conditions; source acknowledgement required. |
| JRC Global Surface Water (GSW) | `JRC/GSW1_4/GlobalSurfaceWater`, 30 m, epoch 1984–2021; <https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_GlobalSurfaceWater> | Surface-water context and historical reference in Phases 03–04; not a 2020–2025 trend because coverage ends in 2021. | Produced under the Copernicus Programme, provided free of charge without restriction of use; proper acknowledgement and the attribution text on the catalogue page are required. |
| Sentinel-5P TROPOMI Absorbing Aerosol Index | `COPERNICUS/S5P/OFFL/L3_AER_AI`, 3.5 km; <https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S5P_OFFL_L3_AER_AI> | Harmattan dust/aerosol context for the dry 2020 and dry 2025 composites (Phase 04); not a classification input. | Copernicus Sentinel Data Terms and Conditions. |
| Landsat 8/9 Collection 2 Level-2 | `LANDSAT/LC08/C02/T1_L2`, `LANDSAT/LC09/C02/T1_L2`, 30 m; <https://developers.google.com/earth-engine/datasets/catalog/LANDSAT_LC08_C02_T1_L2> | Review, adjudication and case-study visual context only (Phase 05); not a primary classification input. | Public domain (US Government work); USGS acknowledgement requested. |
| RESOLVE Ecoregions 2017 | `RESOLVE/ECOREGIONS/2017`, vector; <https://developers.google.com/earth-engine/datasets/catalog/RESOLVE_ECOREGIONS_2017> | Study-area ecological context and ecoregion overlap in Phases 01–02; not a classification input. | CC-BY-4.0 per the dataset `LICENSE` field and catalogue page. |
| Sentinel-1 GRD, MODIS (MOD13Q1/MOD11A2), VIIRS night-time lights, NASADEM, Copernicus DEM GLO30, PERSIANN-CDR, GPM IMERG, GHSL SMOD, s2cloudless | Various; documented in `research/feasibility/data_inventory.md` and `research/feasibility/supporting_dataset_research.md` | Assessed during Phase 01 feasibility only; **not used** in final results. | Subject to each provider's terms; see the feasibility reports and provider pages. |

## 12. Esri World Imagery Wayback (high-resolution visual reference)

| Item | Details |
| --- | --- |
| Product / version | Esri World Imagery Wayback public ArcGIS tile service and Wayback metadata service; high-resolution RGB chips (~300 m across, 192 px, zoom 17; 0.3–0.5 m imagery; providers recorded as Maxar for 2020 and Vantor for 2025) |
| Access endpoints used in the project | Wayback release configuration: <https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json>; ArcGIS World Imagery Wayback tile service as implemented in `research/phase05/scripts/51_acquire_evidence.py`; Esri World Imagery item: <https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9> |
| Role in study | Top panel of the product-blind interpretation sheets and review/case-study panels in Phase 05; nearest available acquisition to the map dry-season window. Used together with Sentinel-2 true-colour panels, which carry the primary map-year vegetation-status evidence where high-resolution imagery is stale. |
| Licence / restrictions | Esri World Imagery and third-party provider imagery (Esri, Maxar, Earthstar Geographics and contributors; Vantor for 2025 imagery per Phase 05 records) remain subject to the applicable Esri/ArcGIS and imagery-provider terms. **The chips and sheets are cached outside this repository and are not redistributed.** Six Phase 05 case-study figures that embed these chips are excluded from the public repository/Zenodo archive pending confirmation of redistribution rights. Attribution and capture metadata are preserved in `research/phase05/data/_evidence_metadata.json`. |

## 13. Repository-specific derived inputs

The following are project-generated caches or derived products, not third-party
source datasets, and are documented here for completeness:

- `research/analysis/data/_state_boundaries.geojson` — seven-state boundary extract derived from FAO GAUL 2025 level 1.
- `research/phase06/data/_nigeria_boundary.geojson` — Nigeria outline derived as the union of 37 GAUL 2025 level-1 units, simplified (~2.5 km).
- `research/phase06/data/_dem_srtm.png` and `_cartographic_layers.json` — cached grayscale SRTM elevation render over the study bounding box, with min/max elevation metadata, used only for hillshade/terrain cartography.
- `research/phase06/data/_channels.png` — cached HydroRIVERS line overlay (major/minor reaches) painted inside the seven states.
- `research/phase04/data/class_2020.npy`, `class_2025.npy` — Phase 04 four-class display rasters (790 × 2,280 cells) assembled from the 250 m Random Forest product.
- `research/phase05/data/_product_rasters.npz` — cached derived Dynamic World and WorldCover display-grid rasters used for product comparison figures and disagreement analysis.

Source terms and attribution obligations continue to apply to these derived
extracts. See [DATA_AVAILABILITY.md](DATA_AVAILABILITY.md) for what is included
and excluded.
