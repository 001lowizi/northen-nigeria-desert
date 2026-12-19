# Data availability and restrictions

This repository is the public, reproducible research archive for the Northern
Nigeria LULC and Environmental Change Study (2020–2025). It contains original
scripts, derived products, figures, tables, documentation and the Phase 06
manuscript draft. It does not redistribute most raw third-party source
imagery or data, and it does not publish restricted high-resolution reference
imagery.

No new primary field data were collected. The Phase 05 reference is a
product-blind visual interpretation of existing imagery, not field validation.

## What is included

### Scripts and processing records

- Phase 01 feasibility and Phase 02 design scripts and reports:
  `research/feasibility/scripts/`, `research/design/scripts/`.
- Phase 03 scripts (`research/analysis/scripts/`, queries 20–30) and derived
  summaries: `research/analysis/data/` and `research/analysis/*.md`.
- Phase 04 scripts (`research/phase04/scripts/`, queries 40–52), derived maps
  and tables: `research/phase04/data/`, `research/phase04/tables/`,
  `research/phase04/*.md`.
- Phase 05 scripts (`research/phase05/scripts/`, queries 50–59), derived
  reference labels, accuracy, comparison, disagreement and table files:
  `research/phase05/labels/`, `research/phase05/accuracy/`,
  `research/phase05/comparison/`, `research/phase05/confusion/`,
  `research/phase05/disagreement/`, `research/phase05/tables/`,
  `research/phase05/data/`, `research/phase05/*.md`.
- Phase 06 scripts (`research/phase06/scripts/`, queries 60–68), QC report,
  figure audit and completion report: `research/phase06/scripts/`,
  `research/phase06/data/_qc_report.txt`, `research/phase06/figure_audit.md`,
  `research/phase06/phase06_completion_report.md`.

### Derived datasets and caches

- Random Forest four-class display rasters: `research/phase04/data/class_2020.npy`
  and `class_2025.npy` (790 × 2,280 cells, approximately 500 m display grid
  covering the seven states; 918,567 valid pixels).
- Phase 04 probability sample, design-based estimates, change assessment,
  spectral-condition change, drainage/water, Harmattan sensitivity and
  rainfall–vegetation results in `research/phase04/data/` (JSON) and
  `research/phase04/tables/`.
- Phase 05 reference sample, reference labels, adjudication/review records,
  accuracy and area estimates, product comparison, disagreement blocks, and
  product rasters in `research/phase05/data/` and `research/phase05/labels/`.
  `_evidence_metadata.json` contains capture metadata and provider
  attribution for the reference imagery, without image pixels.
- Phase 06 cartographic caches: SRTM elevation render and metadata, HydroRIVERS
  channel overlay, derived Nigeria outline and seven-state boundaries, main-map
  statistics: `research/phase06/data/`.

### Figures, tables, manuscript and documentation

- Main publication figure: `research/phase06/figures/fig_main_lulc_2020_2025.png`
  and `.pdf`.
- LinkedIn/presentation version: `research/phase06/figures/fig_main_lulc_linkedin.png`,
  `.pdf` and `_social.png`.
- Figures 2–6: `research/phase06/figures/fig02_*` through `fig06_*` (PNG and PDF).
- Supplementary figures S1–S2: `research/phase06/supplementary/` (PNG and PDF).
- Main tables 1–8: `research/phase06/tables/`.
- Supplementary tables S1–S6 and supplementary README:
  `research/phase06/supplementary/`.
- Manuscript Markdown, editable DOCX, figure captions, table captions and
  references: `research/phase06/manuscript/`.
- Repository-level documentation: `README.md`, `DATA_SOURCES.md`,
  `DATA_AVAILABILITY.md`, `ACKNOWLEDGEMENTS.md`, `LICENSE`, `CITATION.cff`,
  `requirements.txt` and `research/zenodo_preparation_report.md`.

## What is not included or is restricted

### Source datasets to obtain from original providers

The repository does not redistribute raw or full-resolution source datasets.
Reusers should obtain them from the providers listed in
[DATA_SOURCES.md](DATA_SOURCES.md), subject to the relevant licences and terms:

- Copernicus Sentinel-2 Level-2A surface reflectance scenes (Copernicus Data
  Space Ecosystem / Google Earth Engine);
- Dynamic World and ESA WorldCover layers (Earth Engine / original providers);
- CHIRPS daily precipitation (Climate Hazards Center / Earth Engine);
- SRTM elevation tiles, HydroRIVERS vectors, JRC Global Surface Water,
  Sentinel-5P TROPOMI AAI, Landsat 8/9, GHSL layers and RESOLVE Ecoregions
  (providers / Earth Engine);
- Esri World Imagery Wayback high-resolution chips (see below).

### Restricted high-resolution reference imagery

The Phase 05 visual reference used high-resolution true-colour chips from Esri
World Imagery Wayback (imagery © Esri, Maxar, Earthstar Geographics and
contributors; 2025 chips include Vantor imagery per Phase 05 records). These
chips are cached **outside** the repository and are not redistributed.

The following six Phase 05 case-study figures embed restricted high-resolution
chips and are therefore **excluded from the public repository and the Zenodo
archive** pending explicit confirmation of redistribution rights:

- `research/phase05/figures/fig_case_bare_to_veg.png`
- `research/phase05/figures/fig_case_bare_veg.png`
- `research/phase05/figures/fig_case_locations.png`
- `research/phase05/figures/fig_case_sparse_veg.png`
- `research/phase05/figures/fig_case_veg_built.png`
- `research/phase05/figures/fig_case_water.png`

Table S6 and the textual case-study descriptions remain in the supplementary
package. Attribution and capture metadata for the Phase 05 reference remain in
`research/phase05/data/_evidence_metadata.json` and
`research/phase05/data/_case_study_selection.json`.

**Git history note.** These six files were tracked in earlier commits of this
repository before this release preparation. They are removed from the current
tree and ignored by `.gitignore`, so the archived snapshot does not contain
them, but they remain in the earlier commit history unless the author decides
to rewrite history and force-push. That history-rewrite decision is left to
the author. Local copies can be retained outside version control or deleted.

### Temporary and local-only files excluded by `.gitignore`

- Python virtual environments (`.venv/`, `venv/`), bytecode caches, and test/
  linter caches;
- credentials and API tokens (`.env*`, `*credentials*.json`,
  `*service-account*.json`, `ee-*.json`, `.earthengine/`, `secrets/`, key
  files);
- scratch logs (`*.log`), temporary exports (`*.tmp`, `tmp/`, `temp/`) and
  OS/editor configuration;
- Phase 03 raw thumbnail tiles (`research/analysis/data/thumbnails/`);
- Phase 04 whole-area composite tiles and the drainage base render
  (`research/phase04/figures/cc_*.png`,
  `research/phase04/figures/fig_drainage_water_base.png`);
- Phase 05 chips, contact/review/adjudication sheets and the six case-study
  figures listed above.

The machine-specific local cache directories used to acquire restricted
imagery (for example the path defined in `research/phase05/scripts/p05_common.py`)
are intentionally outside the repository and excluded. No API keys,
service-account keys or Earth Engine credentials are stored in the repository.

## How to reproduce the committed outputs

The committed scripts and derived data are sufficient to regenerate the
Phase 06 figures, tables, manuscript DOCX and QC report without new Earth
Engine queries or external credentials. From the repository root:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

# Local/cached Phase 06 workflow (no Earth Engine authentication)
python research/phase06/scripts/62_refined_figures.py
python research/phase06/scripts/63_supplementary_figures.py
python research/phase06/scripts/64_tables.py
python research/phase06/scripts/61_main_lulc_map.py
python research/phase06/scripts/68_linkedin_main_map.py
python research/phase06/scripts/66_build_docx.py
python research/phase06/scripts/67_qc_check.py
```

`research/phase06/scripts/65_references.py` is a local utility that rebuilds
the reference block in `research/phase06/manuscript/references.md` from the
verified reference list and embedded manuscript section; run it before
`66_build_docx.py` if editing the reference list. `60_cartographic_layers.py`
requires Google Earth Engine authentication and is only needed to rebuild the
cached SRTM/HydroRIVERS/GAUL cartographic layers; the committed caches let
`61_main_lulc_map.py` and `68_linkedin_main_map.py` run offline.

Phase 05 local re-runs of accuracy, product comparison, product rasters,
disagreement and tables/figures (`54_accuracy.py`, `55_product_comparison.py`,
`56_product_maps.py`, `57_disagreement.py`, `58_tables_figures.py`) use the
committed derived sample/label/product inputs. Scripts `50`–`53` and `59`
involve sampling, reference-sheet preparation, high-resolution chip acquisition
and case-study rendering. Re-acquiring the restricted imagery requires access
to the Esri Wayback tile service and adapting the temporary directory path in
`research/phase05/scripts/p05_common.py` (currently a machine-specific local
path outside the repository). Those restricted raw materials are not needed
to reproduce the committed derived labels and tables.

Full re-processing from raw satellite data (Phase 03–04) requires a Google
Earth Engine account and a registered project. Scripts contain a project
identifier (`dazzling-sector-517617-i1`); replace it with your own project or
authenticate with an account that has access. Some steps involve long-running
Earth Engine reductions and external services; caches are used where present.

## Reuse and redistribution responsibilities

- The repository's original code and scripts are released under the MIT
  License (see [LICENSE](LICENSE)); third-party data remain under their own
  terms.
- Derived products inherit attribution and usage obligations from their source
  datasets; see [DATA_SOURCES.md](DATA_SOURCES.md) and
  [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md).
- Do not redistribute the restricted Esri/Maxar/Vantor reference chips or
  figures embedding them without confirming the applicable rights.
- The 2020 and 2025 reference samples are separate cross-sections, not a paired
  transition dataset; mapped bare→vegetation differences do not establish
  vegetation recovery.
