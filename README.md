# Northern Nigeria LULC and Environmental Change Study (2020–2025)

**Land use / land cover classification, independent-reference accuracy assessment and environmental change context for seven northern Nigerian states.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**Archive status:** This repository contains the Phase 01–06 research workflow and the Phase 06 manuscript draft package. It is prepared for a GitHub–Zenodo release; a Zenodo DOI has **not** yet been assigned. The manuscript has not been submitted to a journal and author/affiliation details remain placeholders pending co-author confirmation. See [research/zenodo_preparation_report.md](research/zenodo_preparation_report.md).

![Main four-class land cover figure for northern Nigeria, 2020 and 2025](research/phase06/figures/fig_main_lulc_2020_2025.png)

*Figure 1. Four-class land cover in the seven northern Nigerian states in 2020 (A) and 2025 (B) from the Random Forest product, and mapped classification differences between the two dates (C). Panel C is a map difference only, not an independently verified land-cover transition or evidence of vegetation recovery. Independent visual-reference overall accuracy is 73.4% (2020) and 55.6% (2025). Full caption and caveats: [`research/phase06/manuscript/figure_captions.md`](research/phase06/manuscript/figure_captions.md).*

---

## Research overview

This repository documents a reproducible assessment of a four-class land use/land cover (LULC) product for the seven northern Nigerian states of Sokoto, Kebbi, Zamfara, Katsina, Jigawa, Yobe and Borno for 2020 and 2025. The map was produced with a Random Forest (RF) classifier using Copernicus Sentinel-2 seasonal composites and auxiliary features in Google Earth Engine. The study then tests how reliable those maps are: it evaluates RF against an independent probability sample interpreted visually without access to product labels, compares RF with Dynamic World (DW) and ESA WorldCover (WC) under a common four-class crosswalk, maps product disagreement, and re-examines earlier change estimates using the independent reference.

The central finding is conditional. The RF maps are useful spatial overviews, but their independent-reference accuracy is moderate in 2020 and substantially lower in 2025 (73.4% and 55.6% overall accuracy). Agreement between products is not accuracy, and mapped differences between 2020 and 2025 do not establish land-cover transitions, desertification or vegetation recovery.

## Study area

- **Location:** seven northern Nigerian states — Sokoto, Kebbi, Zamfara, Katsina, Jigawa, Yobe and Borno.
- **Extent:** 3.47–14.68° E, 10.02–13.90° N; 267,583 km² geodesic area (FAO GAUL 2025 level 1).
- **Accounting grid:** 274,379.6 km² (2020) / 274,380.7 km² (2025) on the 250 m grid because every cell touching a state polygon is included (2.5% above vector area).
- **Climate gradient:** mean annual precipitation 760 mm yr⁻¹ (range 269–1,464 mm; 2016–2025 CHIRPS), from the Sahelian margin near Lake Chad to Sudanian savanna in the south; most rain falls in June–September.
- **Landscape:** rain-fed cropland, grazing land, seasonal wetlands, river systems (Niger, Sokoto–Rima, Hadejia–Jama'are/Komadugu Yobe, Lake Chad basin) and growing settlements.
- **Boundaries and CRS:** FAO GAUL 2025 level 1; maps use geographic coordinates, WGS 84 (EPSG:4326), north up, with east–west distances drawn at true cos(12° N) scale.

## Research objectives

The Phase 06 manuscript integrates the Phase 03–05 workflow and does not introduce a new classifier or legend. Its objectives are to:

1. Quantify independent-reference accuracy and class-specific reliability of the four-class RF maps for 2020 and 2025 using a probability sample and a product-blind visual reference.
2. Compare RF with Dynamic World and ESA WorldCover under a common four-class crosswalk, distinguishing accuracy against the reference from inter-product agreement.
3. Locate disagreement hotspots and test what the independent reference reads inside RF bare→vegetation transition zones.
4. Reassess the Phase 04 design-based class-area changes reported with a Dynamic World reference against the independent reference, including uncertainty.
5. Place results in the context of rainfall–vegetation covariation, seasonal spectral condition and the separation of drainage from surface water.

## Four-class LULC classification scheme

| Code | Class | Includes (summary) | Map colour |
| ---: | --- | --- | --- |
| 1 | **Bare land** | Exposed soil, sand, rock and sparse vegetation; sparse cover is bare by definition | `#d9b77c` (warm sand/ochre) |
| 2 | **Vegetation** | Grassland, shrubland, woodland, trees, cropland and flooded vegetation | `#4e8a4a` (natural green) |
| 3 | **Built-up** | Settlements and other impervious surfaces | `#a63d2f` (terracotta) |
| 4 | **Water** | Rivers, lakes and reservoirs detectable as surface water; dry channels excluded | `#2f7fb5` (blue) |

The four-class legend was fixed in Phase 04. The Phase 03 seven-class model output was collapsed by class mapping: dense woody, open woody, grassland and cropland → vegetation; bare land → bare land; built-up → built-up; water/wetland → water. The sparse-vegetation boundary between bare land and vegetation is the dominant definitional and accuracy issue. HydroRIVERS channels are shown as a separate line overlay, not as a fifth class.

## Satellite imagery and datasets

Principal sources are listed below; full versions, identifiers, official URLs, licence terms and attribution requirements are in [DATA_SOURCES.md](DATA_SOURCES.md).

| Source | Product / version | Role in study | Access / licence summary |
| --- | --- | --- | --- |
| Copernicus Sentinel-2 | Level-2A surface reflectance, Harmonized collection, 10 m | Wet/dry seasonal median composites (2020, 2025); indices; reference panels | Copernicus Data Space / Earth Engine; Copernicus Sentinel Data Terms and Conditions |
| Cloud Score+ | S2 Harmonized V1, `cs_cdf >= 0.60` | Cloud/shadow mask for composites | Earth Engine; CC-BY-4.0 |
| Google Earth Engine | Processing platform | Compositing, RF classification, sampling, cartographic caches | Subject to Google Earth Engine Terms of Service |
| Dynamic World | V1, 10 m annual label mode | RF training labels; comparison product; separate Phase 04 DW-reference estimates | Earth Engine; CC-BY-4.0 with required attribution |
| ESA WorldCover | v100 (2020), v200 (2021), 10 m | Comparison product; no 2025 product exists | Earth Engine / ESA; CC-BY-4.0 |
| CHIRPS | Daily v2 precipitation, 0.05° | Rainfall context and rainfall-band stratification (2016–2025) | CHC / Earth Engine; public domain |
| SRTM | SRTMGL1 v3, 30 m | Cartographic hillshade/terrain only | USGS/NASA; public Government data |
| HydroRIVERS | HydroSHEDS FreeFlowingRivers | Mapped channel line overlay and drainage context | HydroSHEDS licence; free for scientific, educational and commercial use |
| FAO GAUL | 2025 level 1 boundaries | Seven-state extent, labels and national outline | CC-BY-4.0 |
| GHSL built-up surface | P2023A, 2020 epoch, 100 m | Predictor feature in the 13-feature RF model | EC JRC open and free data, source acknowledgement required |
| JRC Global Surface Water | v1.4, 30 m, 1984–2021 | Surface-water context only; not a 2020–2025 trend | Copernicus Programme; free of charge, attribution required |
| Sentinel-5P TROPOMI AAI | L3 absorbing aerosol index, 3.5 km | Harmattan dust/aerosol context | Copernicus Sentinel Data Terms and Conditions |
| Landsat 8/9 | Collection 2 Level-2, 30 m | Visual review/adjudication context only | USGS; public domain |
| RESOLVE Ecoregions | 2017 | Study-area ecological context | CC-BY-4.0 |
| Esri World Imagery Wayback | High-resolution RGB chips (~0.3–0.5 m) | Product-blind visual reference and review context | Restricted imagery; cached outside repository; **not redistributed** |
| GHSL population and other ancillary layers | Assessed in Phase 01 feasibility | **Not used** in final results | See [DATA_SOURCES.md](DATA_SOURCES.md) |

## Methodological workflow

1. **Seasonal composites (Phase 03).** Sentinel-2 L2A surface reflectance (Harmonized) was masked with Cloud Score+ (`cs_cdf >= 0.60`) and composited as medians for 2020 and 2025: wet season 1 June–30 September and dry season 1 November–end February (dry 2025 therefore includes January–February 2026). No BRDF or topographic correction was applied. Clear-observation depth was 13.5–42.2 observations per pixel across the twelve 2020–2025 windows.
2. **Feature set and Random Forest (Phase 03/04).** Thirteen features were used: wet and dry NDVI, SAVI (L = 0.5), EVI, BSI and MNDWI (10 bands), wet-minus-dry NDVI and BSI differences (2 bands), a 3 × 3 standard deviation texture of dry-season BSI, and the GHSL 2020 built-surface layer. The classifier was Earth Engine `smileRandomForest` with 100 trees, minimum leaf population 3, bag fraction 0.6 and random seed 7, trained on 250 points per class per year drawn from Dynamic World annual label modes (1,750 points/year for seven classes) and collapsed to four classes. Five-fold spatially blocked cross-validation (0.5° blocks) gave agreement with DW-derived training labels of 0.801 (2020) and 0.818 (2025); these are not independent accuracy estimates.
3. **Mapping and grids (Phase 04).** The mapped product is the 250 m accounting grid for design-based estimation. A common 790 × 2,280 display grid (approximately 500 m cells; 918,567 valid pixels inside the seven states) was assembled for cartography and pixel-level comparison. Display-grid shares and 250 m pixel counts are not design-based area estimates.
4. **Probability sample (Phase 04/05).** A stratified random sample of the 250 m grid used 28 strata (7 states × 4 RF map classes), approximately 110 points per stratum (3,079 points/year), seed 2024, with a 100 m training-point exclusion buffer. Phase 05 drew a two-phase subsample of 16 points per stratum without replacement (seed 2026): 448 points/year, of which 425 (2020) and 413 (2025) remained after excluding uncertain or unobservable points.
5. **Independent visual reference (Phase 05).** Selected point-years were prepared as product-blind sheets with no product class, state, stratum or coordinates. Each sheet paired a high-resolution Esri World Imagery Wayback chip (~300 m across) showing the acquisition nearest the dry-season window with a Sentinel-2 true-colour wet-season median panel (~1.8 km across) used as the primary evidence for map-year vegetation status. Two blind interpretation passes were AI image-interpretation sessions under the documented protocol; review/adjudication used dry-season Sentinel-2 and Landsat context. **No human field campaign was conducted.** Uncertain or unobservable points were excluded, not forced. The reference labels are visual interpretations with their own error, not field observations or ground truth.
6. **Design-based estimation and uncertainty (Phase 05).** Accuracy and class areas were estimated from the design-weighted confusion matrix (map class rows, reference class columns), with weights renormalised per stratum after exclusions. Overall accuracy, Cohen's κ, user's accuracy, producer's accuracy, F1 and class areas are reported with 95% intervals from 2,000 stratified bootstrap resamples. Product-comparison accuracy intervals used 500 resamples on the same points and weights. Phase 04 DW-reference estimates (full 3,079-point parent sample) are retained separately and are not combined with the independent reference.
7. **Product comparison and disagreement (Phase 05).** Dynamic World and ESA WorldCover were crosswalked to the four classes. Agreement was quantified on the probability sample (design-weighted; unweighted) and on the display grid (cos-latitude weighted pixel agreement and κ); agreement is not accuracy. Disagreement was aggregated into 0.25° blocks (420 blocks with valid pixels), with dominant type and top-20 hotspots for RF–DW 2025, RF–DW 2020 and RF–WC 2020, and block disagreement correlated with RF bare→vegetation share.
8. **Environmental context (Phases 03–04).** Wet-season rainfall (CHIRPS) and dry-season median NDVI were compared for 2020–2025 (n = 6 years; descriptive, not causal). Spectral-condition changes, NDVI persistence, Harmattan dust sensitivity (TROPOMI AAI) and hydrography/surface-water context (HydroRIVERS, JRC Global Surface Water) are retained as descriptive context; Phase 05 did not re-analyse them.
9. **Cartography and QC (Phase 06).** All figures are scripted in Python/Matplotlib. Panels A and B use identical extent, scale, projection and rendering; terrain shading is subtle and identical across years; Panel C shows map differences only (stable grey; bare→vegetation; vegetation→bare; to built-up; water-related; other). Phase 06 includes an A3 publication main figure, refined Figs. 2–6, supplementary Figs. S1–S2, eight main tables, six supplementary tables, the manuscript Markdown/DOCX, captions and automated QC (`research/phase06/data/_qc_report.txt`).

## Independent reference assessment

Design-weighted results against the independent visual reference:

| Year | Overall accuracy (95% CI) | κ (95% CI) | Points used | Class notes |
| --- | --- | --- | --- | --- |
| 2020 | **73.4%** (67.7–78.4%) | 0.476 (0.381–0.564) | 425 of 448 | Vegetation most reliable; bare land PA 0.543; built-up UA 0.505; water least reliable (UA 0.183) |
| 2025 | **55.6%** (48.3–63.8%) | 0.173 (0.100–0.259) | 413 of 448 | Vegetation most reliable (PA 0.880; F1 0.677; UA fell to 0.550); bare-land PA fell to 0.213; built-up UA 0.392; water UA 0.167 |

Key interpretation points:

- The 17.7-point decline in overall accuracy (95% CI −26.6 to −8.5 percentage points) is resolvable: **the 2025 RF classification has lower independent-reference accuracy than the 2020 map**.
- **RF is the classification model.** Dynamic World and ESA WorldCover are comparison products, not independent validation data. RF–DW weighted sample agreement rose from 0.726 (2020) to 0.844 (2025) while RF accuracy fell; **agreement is not accuracy**.
- **No field validation was conducted.** The reference is a product-blind visual interpretation carried out through AI image-interpretation sessions under the protocol; labels carry their own error and high-resolution capture timing was uneven (notably weaker in 2025).
- **Mapped bare-to-vegetation changes do not establish vegetation recovery.** Panel C is a map difference; under the independent reference, no class-area change between 2020 and 2025 is resolvable at the 95% level (all change intervals cross zero). The Phase 04 DW-reference class-area changes are not independently confirmed.
- WorldCover has no 2025 product; WC 2021 is shown against 2025 points as temporally mismatched context only. WorldCover's low bare-class producer's accuracy reflects its global legend/crosswalk in this sparse-cover region, not a general judgement of the product.

## Key scientific findings

- **Independent-reference OA was 73.4% in 2020 and 55.6% in 2025**, with non-overlapping, resolvable decline of 17.7 percentage points; κ fell from 0.476 to 0.173.
- **Vegetation was the most reliable class** (producer's accuracy 0.872 / 0.880; F1 0.800 / 0.677), although its 2025 user's accuracy fell to 0.550 as it absorbed areas the reference calls bare.
- **Bare land showed substantial confusion with vegetation.** Bare-land producer's accuracy fell from 0.543 to 0.213; the 2025 map captured only about one-fifth of reference bare land and under-represented bare land relative to the independent reference.
- **Built-up was over-mapped** (user's accuracy 0.505 / 0.392; RF 250 m counts about twice DW's estimated area).
- **Water was the least reliable class** (user's accuracy 0.183 / 0.167; F1 0.278 / 0.270), even though RF mapped far more water than DW or the independent reference.
- **Change is not resolvable under the independent reference.** Estimated 2025 − 2020 changes were +20,825 km² bare land (−5,066 to +46,087), −19,418 km² vegetation (−44,203 to +6,189), −926 km² built-up (−2,280 to +380) and −479 km² water (−3,852 to +2,097); every 95% interval crosses zero. The Phase 04 DW-reference estimates (bare −34,984 km²; vegetation +34,068 km²; water +551 km²) are not independently confirmed.
- **Disagreement concentrates on the bare/vegetation boundary and, secondarily, seasonal water.** RF–DW weighted sample agreement rose from 0.726 to 0.844 while RF accuracy fell. Among sample points in RF bare→vegetation transition zones, the independent reference labelled 42/60 (2020) and 55/76 (2025) as bare; these are cross-sectional classification-boundary hotspots, not recovery.
- **Mapped display-grid differences:** 75.1% stable, 18.0% bare→vegetation, 3.9% vegetation→bare, 2.8% water-related, 0.1% to built-up and 0.1% other. These are display-grid map counts, not design-based areas and not verified transitions.
- **Rainfall and dry-season NDVI covaried across six years** (r = +0.845, 95% CI +0.106 to +0.983; n = 6), but this is a descriptive association, not causal, and does not validate a land-cover transition.
- **Short study window:** two mapped dates over five years cannot establish long-term degradation, recovery or desertification trends against strong rainfall variability.

## Main figures and manuscript

All Phase 06 deliverables are under `research/phase06/`. Captions are in separate Markdown files to support journal formatting.

| Item | Location |
| --- | --- |
| **Main LULC figure (Fig. 1)** | `research/phase06/figures/fig_main_lulc_2020_2025.png` (300 dpi) and `.pdf` (vector) |
| **LinkedIn/presentation version** | `research/phase06/figures/fig_main_lulc_linkedin.png` (4800 × 2760, 300 dpi), `.pdf`, and `fig_main_lulc_linkedin_social.png` (1920 × 1104, sRGB) |
| Main figures 2–6 | `research/phase06/figures/fig02_independent_accuracy.*`, `fig03_product_comparison.*`, `fig04_disagreement_hotspots.*`, `fig05_areas_change.*`, `fig06_rainfall_vegetation.*` (`.png` and `.pdf`) |
| Supplementary figures S1–S2 | `research/phase06/supplementary/fig_S1_independent_confusion.*`, `fig_S2_product_agreement_maps.*` (`.png` and `.pdf`) |
| Main tables 1–8 | `research/phase06/tables/table1_design_and_reference.md` … `table8_rainfall_vegetation.md` |
| Supplementary tables S1–S6 | `research/phase06/supplementary/table_S1_sensitivity.md` … `table_S6_case_studies.md` |
| Figure and table captions | `research/phase06/manuscript/figure_captions.md`, `research/phase06/manuscript/table_captions.md` |
| **Manuscript (Markdown, authoritative)** | `research/phase06/manuscript/manuscript.md` |
| **Manuscript (editable Word)** | `research/phase06/manuscript/manuscript.docx` |
| References | `research/phase06/manuscript/references.md` (42 verified references; 41 DOI links plus one non-DOI report) |
| Supplementary README | `research/phase06/supplementary/README.md` |
| Phase 06 completion report | `research/phase06/phase06_completion_report.md` |
| Figure audit | `research/phase06/figure_audit.md` |
| Automated QC report | `research/phase06/data/_qc_report.txt` |
| Methodology and results reports | Phase 03: `research/analysis/*.md`; Phase 04: `research/phase04/*.md`; Phase 05: `research/phase05/*.md`; Phase 06: `research/phase06/phase06_completion_report.md` |

**Manuscript title:** *Assessing Land Use/Land Cover Classification Reliability and Environmental Change across the Nigerian Sahelian–Sudanian Belt (2020–2025)*.

**Status:** Phase 06 integrated draft package for co-author review; not yet submitted to a journal. Author names, affiliations, corresponding author, CRediT contributions and competing-interests statement remain explicit placeholders. Figures 1–6, S1–S2 and Tables 1–8, S1–S6 are final Phase 06 package outputs; the six Phase 05 case-study figures embedding restricted imagery are excluded from the public repository (Table S6 and textual descriptions remain). No duplicate or obsolete drafts are included as separate manuscript versions; earlier phase reports are retained as the project record.

## Repository structure

```text
.
├── README.md                     # this file
├── LICENSE                       # MIT License for original code/scripts (with third-party scope note)
├── CITATION.cff                  # citation metadata (DOI to be added after Zenodo assignment)
├── DATA_SOURCES.md               # source products, versions, URLs, licences/restrictions
├── DATA_AVAILABILITY.md          # included/excluded data, restrictions and reproduction
├── ACKNOWLEDGEMENTS.md           # data provider, software and transparency acknowledgements
├── requirements.txt              # direct Python dependencies (pinned to producing environment)
├── .gitignore
├── ecoregion_*.py, test_*.py      # early feasibility/utility scripts
└── research/
    ├── feasibility/              # Phase 01: data inventory, availability probes, GEE query log
    ├── design/                   # Phase 02: research design, legend framework, pilot validation
    ├── analysis/                 # Phase 03: seasonal composites, indices, rainfall, preliminary RF
    ├── phase04/                  # Phase 04: four-class LULC, probability sample, change, drainage
    ├── phase05/                  # Phase 05: independent visual reference, product comparison,
    │                             #          disagreement, change reassessment
    │   ├── accuracy/ comparison/ confusion/ disagreement/ labels/ tables/
    │   ├── data/                 # derived sample/labels/metadata JSON; no restricted chips
    │   ├── figures/              # derived figures; restricted fig_case_*.png excluded (see DATA_AVAILABILITY.md)
    │   └── scripts/              # scripts 50–59 and p05_common.py
    └── phase06/                  # Phase 06: publication figures, tables, manuscript, QC
        ├── data/                 # cartographic caches, stats, QC report, run logs
        ├── figures/              # main figure, LinkedIn version, Figs. 2–6
        ├── manuscript/           # manuscript.md, manuscript.docx, captions, references
        ├── scripts/              # scripts 60–68 and p06_common.py
        ├── supplementary/        # Figs. S1–S2, Tables S1–S6, README
        └── tables/               # Tables 1–8
```

**Phase key:** Phase 01 = feasibility (`research/feasibility/`); Phase 02 = research design and pilot (`research/design/`); Phase 03 = seasonal composites, indices and preliminary classification (`research/analysis/`); Phase 04 = four-class LULC, sampling and change (`research/phase04/`); Phase 05 = independent reference and product comparison (`research/phase05/`); Phase 06 = publication figures, tables, manuscript and QC (`research/phase06/`).

## Reproducibility

### Local/cached reproduction (no Earth Engine credentials needed)

The committed derived data and cached cartographic layers are sufficient to regenerate the Phase 06 figures, tables, DOCX and QC report:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python research/phase06/scripts/62_refined_figures.py
python research/phase06/scripts/63_supplementary_figures.py
python research/phase06/scripts/64_tables.py
python research/phase06/scripts/61_main_lulc_map.py
python research/phase06/scripts/68_linkedin_main_map.py
python research/phase06/scripts/66_build_docx.py
python research/phase06/scripts/67_qc_check.py
```

Useful details:

- `65_references.py` is a local utility that rebuilds the reference block in `research/phase06/manuscript/references.md` from the verified list and the manuscript's references section; no network call is made. Run it before `66_build_docx.py` only if references are edited.
- `61_main_lulc_map.py` and `68_linkedin_main_map.py` read `research/phase06/data/_dem_srtm.png`, `_channels.png`, `_nigeria_boundary.geojson` and `_cartographic_layers.json`; they do not make new Earth Engine queries when those caches exist.
- `67_qc_check.py` writes `research/phase06/data/_qc_report.txt` and should finish with 0 failures and 0 warnings.
- Phase 05 local re-runs (`54_accuracy.py`, `55_product_comparison.py`, `56_product_maps.py`, `57_disagreement.py`, `58_tables_figures.py`) operate on the committed derived sample, labels and product rasters.

### Full re-processing (external data and credentials)

- Rebuilding cartographic caches (`60_cartographic_layers.py`) or re-running Phases 01–04 requires a Google Earth Engine account and a registered project. Scripts use a project identifier (`dazzling-sector-517617-i1`); substitute your own project/authentication as needed. No credentials are stored in the repository.
- Phase 05 reference re-acquisition (`50`–`53`, `59`) requires access to high-resolution imagery tiles and Sentinel-2 composites; the temporary cache path in `p05_common.py` is machine-specific and should be adapted. Restricted raw chips and sheets are not distributed, so the committed derived labels/tables are the reproducible record.
- External provider terms apply to all re-acquired data (see [DATA_SOURCES.md](DATA_SOURCES.md)).
- The repository does not include a single end-to-end runner; phases are run sequentially with their documented caches and environment.

## Software and dependencies

Tested environment: **Python 3.12.10** (Windows; scripts are standard Python and should also run on macOS/Linux with equivalent packages). Direct dependencies are pinned in [`requirements.txt`](requirements.txt):

| Package | Version | Used for |
| --- | --- | --- |
| numpy | 2.5.5 | Arrays and numerical calculations |
| matplotlib | 3.11.2 | All figures and maps |
| Pillow | 13.0.0 | Raster I/O and resizing |
| python-docx | 1.2.0 | Editable Word manuscript |
| shapely | 2.2.0 | Boundary geometry and clipping |
| pandas | 3.1.2 | Tabular figure data |
| requests | 2.34.2 | Phase 05 imagery acquisition |
| earthengine-api | 1.7.56 | Earth Engine queries and caches |

No GIS desktop software, GeoPandas, Cartopy or SciPy is required by the committed scripts. Google Earth Engine is accessed remotely via the `earthengine-api` for the relevant phases.

## Data availability and restrictions

- **Included:** scripts, derived datasets, cached derived layers, main/LinkedIn/supplementary figures, tables, captions, manuscript Markdown/DOCX and documentation are all in this repository. See [DATA_AVAILABILITY.md](DATA_AVAILABILITY.md) for the detailed inventory.
- **Not redistributed:** raw Sentinel-2 scenes, Dynamic World/WorldCover rasters, CHIRPS grids, SRTM tiles, HydroRIVERS vectors, GHSL/JRC layers and other source products must be obtained from their providers under their own terms.
- **Restricted imagery:** Esri World Imagery Wayback high-resolution chips (Maxar/Vantor imagery) used for the Phase 05 reference are cached outside the repository and are **not redistributed**. The six Phase 05 case-study figures that embed these chips (`research/phase05/figures/fig_case_*.png`) are excluded from the current tree and ignored; they remain in earlier git history unless the author chooses to rewrite it. Attribution and evidence metadata are preserved in `research/phase05/data/_evidence_metadata.json`. Table S6 and textual case-study descriptions remain.
- **Excluded local/temporary files:** virtual environments, bytecode, credentials/keys, logs, temporary exports, raw thumbnail and composite tiles, and caches not intended for release are excluded by `.gitignore`.
- **No primary field data:** no field validation was conducted; the reference is a visual interpretation.

## Citation

Citation metadata is provided in [`CITATION.cff`](CITATION.cff). On GitHub, use the repository's **Cite this repository** menu. The study can be cited as:

> 001lowizi (2026). *Northern Nigeria LULC and Environmental Change Study (2020–2025)* (Version 1.0.0) [Computer software / research data archive]. GitHub. https://github.com/001lowizi/northen-nigeria-desert

- **Author name:** the repository establishes only the GitHub handle `001lowizi`; no legal name or ORCID is asserted. Confirm the author name/affiliation/ORCID before formal publication and update `CITATION.cff`.
- **Version / date:** proposed archive version `1.0.0`, 2026-12-19; adjust to the actual release date if archived later.
- **DOI:** no DOI has been assigned yet. After Zenodo confirms the archived record, add the assigned DOI to `CITATION.cff` and this README. Do not cite a Zenodo DOI until it exists.
- **Manuscript:** the Phase 06 manuscript (`research/phase06/manuscript/manuscript.md` / `.docx`) is an unpublished draft marked for co-author review; author/affiliation placeholders remain. Cite the archived repository release and cite the original data sources listed in [DATA_SOURCES.md](DATA_SOURCES.md) alongside it.
- **Third-party data:** cite the original datasets and follow their attribution requirements (see [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md) and [DATA_SOURCES.md](DATA_SOURCES.md)).

## Licence and acknowledgements

- **Original code, scripts and software components:** MIT License — see [LICENSE](LICENSE). Copyright (c) 2026 001lowizi.
- **Third-party materials:** not covered by the MIT License; they remain subject to their respective licences and terms. No ownership is claimed over third-party datasets, imagery, basemaps or external reference imagery. The repository's derived data, figures and manuscript incorporate those sources; users are responsible for observing the original terms.
- **Derived data and manuscript licence:** no separate open licence for the derived datasets, figures or manuscript is asserted in this preparation pass; this should be confirmed by the author before Zenodo publication (recommended metadata and open decisions are recorded in [research/zenodo_preparation_report.md](research/zenodo_preparation_report.md)).
- **Acknowledgements:** data providers, software projects and the transparency note on the visual reference are in [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md). No institutional partnerships, funding, field assistants or contributors are invented or claimed.
