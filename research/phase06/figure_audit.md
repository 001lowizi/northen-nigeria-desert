# Phase 06 figure audit

Scope: every PNG in `research/analysis/figures/` (Phase 03, 16 files),
`research/phase04/figures/` (Phase 04, 42 files: 12 figures, 4 `cc_*` contact
sheets and 26 `cc_*` tiles) and `research/phase05/figures/` (Phase 05, 13
files). Each figure was inspected visually alongside the script that produced it
and the report that quotes it. No Phase 03–05 file was modified.

> **Archive note (19 December 2026).** The six Phase 05 case-study PNGs
> (`fig_case_*.png`) embed restricted Esri/Maxar/Vantor imagery and are
> excluded from the public repository/Zenodo archive. They remain listed in
> this historical audit for provenance; Table S6 and the textual descriptions
> are retained. See [`DATA_AVAILABILITY.md`](../../DATA_AVAILABILITY.md).

Classification scale:

| class | meaning |
| --- | --- |
| **Publication-ready** | could go into a paper with no or cosmetic change |
| **Needs minor adjustment** | sound content and layout; typography, labelling or palette polish needed |
| **Needs substantial redesign** | message is valid but the figure is too small, cluttered or misleading in its current form; redraw |
| **Supplementary material** | useful context/provenance, not a main-text figure |
| **Not recommended** | internal working/QA artefact or superseded output; do not publish |

---

## 1. Summary

| phase | files | publication-ready | minor adjustment | substantial redesign | supplementary | not recommended |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Phase 03 (`research/analysis/figures/`) | 16 | 0 | 4 | 1 | 11 | 0 |
| Phase 04 (`research/phase04/figures/`, non-`cc_` figures) | 12 | 0 | 5 | 6 | 0 | 1 |
| Phase 04 `cc_*` compositing/QA layers | 30 | 0 | 0 | 0 | 0 | 30 |
| Phase 05 (`research/phase05/figures/`) | 13 | 0 | 9* | 4 | 0 | 0 |

\* Of the 9 "needs minor adjustment" Phase 05 figures, the five case-study panels and their locator map (6 files) are supplementary-only and subject to Esri/Maxar/Vantor imagery attribution and co-author licensing checks; the 4 "needs substantial redesign" figures (independent areas, product accuracy, product areas, disagreement hotspots) are redrawn as Phase 06 Figs. 2–5. Across all three phases **no existing figure is fully publication-ready** at journal standard: the best Phase 05 figures (independent accuracy, confusion matrix, case studies) need class-consistent colours, larger type and cleaner titles, and the LULC maps need the unified cartography delivered in Phase 06.

Cross-cutting problems found in the existing figures:

1. **No shared class palette.** Phase 04 and Phase 05 use different colours for
   the same four classes (e.g. blue/green bars for UA/PA, generic orange/blue
   for products) and the LULC maps use a different red/green/blue scheme from
   the swatches in the legends. Phase 06 fixes one palette everywhere
   (bare = warm sand/ochre, vegetation = natural green, built-up = dark
   terracotta, water = blue).
2. **Captions inside the image.** Almost all figures carry multi-line titles or
   subtitles inside the PNG, which duplicates the journal caption and makes the
   text too small at column width. Refined Phase 06 figures move this text to
   the caption.
3. **Map furniture missing or inconsistent.** Phase 04 LULC maps and Phase 05
   hotspot maps lack a north arrow, scale bar, CRS note and a clear
   source/legend hierarchy; state labels collide with map frames or are placed
   outside the state body.
4. **Ambiguous wording on change figures.** `fig_bare_change.png` and
   `fig_transition_map.png` carry some caution text, but the bare→vegetation
   colouring and "hotspots" are still easy to read as recovery/degradation.
   Phase 06 Panel C and Fig. 4 make the mapped-difference status explicit in the
   title, legend and caption.
5. **Small type and low resolution.** Several Phase 03/04 figures are exported
   at ~100–150 dpi with 5–7 pt labels (e.g. `fig_classification_views.png`,
   `fig_independent_confusion.png`, `fig_case_*.png`), below journal minimum at
   single-column width.
6. **Restricted imagery in case-study composites.** The five Phase 05 case
   study panels embed Esri World Imagery Wayback chips (Maxar/Vantor). These
   are illustrative only and their redistribution for publication is a
   licensing question for the co-authors; keep them as supplementary material
   subject to Esri attribution and permission, and rely on main-text figures
   that use only derived products.

---

## 2. Phase 03 figures (`research/analysis/figures/`)

These figures belong to the seven-class preliminary phase. Phase 04 replaced
the seven-class legend with four classes, so none is a candidate for the main
manuscript figures; they document the spectral/rainfall screening that the
Phase 04/05 results lean on.

| file | script | content | class | reason / action |
| --- | --- | --- | --- | --- |
| `fig_bsi_dry_maps.png` | `24_maps.py` | dry-season BSI 2020 vs 2025 | Supplementary material | useful spectral context for bare soil; small labels, no shared palette; keep as supplementary only |
| `fig_classification_views.png` | `30_classification_figure.py` | zoomed tiles of the seven-class 2021 RF map, two sub-regions | Supplementary material | shows the Phase 03 seven-class product; superseded by the four-class legend; tile labels tiny |
| `fig_confusion_2025_full.png` | `27_classification_results.py` | seven-class 2025 CV confusion, full feature set | Supplementary material | methods provenance for the 0.625 blocked OA; not an independent accuracy assessment |
| `fig_confusion_2025_spectral.png` | `27_classification_results.py` | seven-class 2025 CV confusion, spectral-only | Supplementary material | shows texture/GHSL ablation; same caveat as above |
| `fig_indices_by_state.png` | `25_figures.py` | NDVI and BSI seasonal by state, 2020–2025 | Supplementary material | 7 series with tiny markers; descriptive spectral context; not needed in main text |
| `fig_indices_timeseries.png` | `25_figures.py` | seasonal NDVI/SAVI/EVI/BSI/MNDWI/NDVIR time series | Supplementary material | dense six-panel series; readable only as supplementary context |
| `fig_mndwi_dry_maps.png` | `24_maps.py` | dry-season MNDWI 2020 vs 2025 | Supplementary material | documents surface-water indicator; better replaced in main text by independent area evidence |
| `fig_monthly_rainfall.png` | `25_figures.py` | monthly rainfall profile and window boundaries | Needs minor adjustment | clear and quotable; needs consistent fonts, window shading explained in caption, export ≥300 dpi; use as supplementary/context |
| `fig_ndvi_change_wet.png` | `24_maps.py` | wet-season NDVI change 2025 minus 2020 | Needs minor adjustment | diverging colour scale is correct; tiny map, no north arrow/scale; could be supplementary |
| `fig_ndvi_dry_maps.png` | `24_maps.py` | dry-season NDVI maps, six years | Supplementary material | six small maps; labels legible only enlarged; no north arrow/scale |
| `fig_ndvi_wet_maps.png` | `24_maps.py` | wet-season NDVI maps, six years | Supplementary material | as above |
| `fig_rainfall_ndvi_relation.png` | `25_figures.py` | two scatter panels, wet and dry relationships | Needs substantial redesign | too small, axis/title text below journal size, mixes three panels in one; replaced by Phase 06 rainfall–vegetation figure |
| `fig_rainfall_seasonal.png` | `25_figures.py` | wet-season totals and anomalies 2016–2025 | Needs minor adjustment | good content; duplicated in Phase 04/06 style; make supplementary with larger type |
| `fig_valid_coverage.png` | `25_figures.py` | clear observations and coverage per window | Needs minor adjustment | sound QA figure; fonts small; supplementary only |
| `fig_valid_obs_maps.png` | `24_maps.py` | clear-observation depth maps, wet 2020/2025 | Supplementary material | useful QA provenance; tiny labels |
| `fig_water_extent.png` | `25_figures.py` | surface-water extent by window and state | Supplementary material | busy two-panel plot with small annotations; Phase 04 drainage/water table is clearer |

---

## 3. Phase 04 figures (`research/phase04/figures/`)

| file | script | content | class | reason / action |
| --- | --- | --- | --- | --- |
| `fig_accuracy_confusion.png` | `50_figures.py` | four-model blocked-CV comparison (7-class vs collapsed vs 4-class retrains) + confusion matrices | Needs minor adjustment | answers "legend not model"; move to supplementary, remove embedded suptitle, use class palette, larger fonts |
| `fig_bare_change.png` | `50_figures.py` | 2020/2025 bare-pixel persistence/change map | Needs substantial redesign | visual weight of red "bare lost"/"bare gained" still invites degradation reading; tiny legend; superseded by Phase 06 Panel C and disagreement figure; keep only as supplementary if needed |
| `fig_change_hotspots.png` | `50_figures.py` | 25 km blocks ranked by changed fraction, top-40 labelled | Needs substantial redesign | map + long label list cramped; "hotspot = changing, not degrading" caveat is in title only; replaced by Phase 06 disagreement-hotspot figure |
| `fig_class_areas.png` | `50_figures.py` | Phase 04 DW-based areas and change with 95 % intervals | Needs minor adjustment | correct DW-based estimates but omits independent-reference areas and uses generic colours; superseded by Phase 06 area figure; retain as supplementary DW-reference version |
| `fig_drainage_water.png` | `50_figures.py` | HydroRIVERS density vs JRC/observed water by state | Needs minor adjustment | useful separation of hydrography/water; bar labels tiny, legend crowded; supplementary |
| `fig_drainage_water_base.png` | `49_drainage_water.py` | beige state base map with HydroRIVERS channels | Not recommended (standalone) | working base layer for compositing, no legend/scale; reused only via the new Phase 06 channel overlay |
| `fig_harmattan_sensitivity.png` | `50_figures.py` | AAI 2020/2025, strict-mask NDVI/EVI/BSI/MNDWI | Needs minor adjustment | good sensitivity result; 4-panel layout with uneven scales and small type; polish as supplementary |
| `fig_lulc_2020.png` | `50_figures.py` | four-class RF LULC 2020 | Needs substantial redesign | replaced by Phase 06 main figure; legend colours not identical to map, axis clutter, no north/scale/inset |
| `fig_lulc_2025.png` | `50_figures.py` | four-class RF LULC 2025 | Needs substantial redesign | as above; must not be published as a standalone pair without uncertainty context |
| `fig_ndvi_condition_change.png` | `50_figures.py` | dry/wet NDVI and EVI change maps 2020→2025 | Needs minor adjustment | clear four-panel screen; diverging palette differs from main class palette; tiny ticks; supplementary |
| `fig_rainfall_vegetation.png` | `50_figures.py` | scatter + within/between bars + per-state panel | Needs substantial redesign | three cramped panels, small text, generic colours; replaced by Phase 06 rainfall–vegetation figure |
| `fig_transition_map.png` | `50_figures.py` | RF map transitions 2020→2025 on the display grid | Needs substantial redesign | valid map-difference legend but tiny, lacks cartographic furniture, and is visually dominated by change colours; replaced by Phase 06 Panel C and detailed disagreement figure |
| `cc_dry_evi.png`, `cc_dry_ndvi.png`, `cc_wet_evi.png`, `cc_wet_ndvi.png` | `48/44` composite scripts | contact sheets of seasonal composite tiles | Not recommended | QA/compositing layers; keep out of manuscript |
| `cc_persist_r0c0.png`, `cc_persist_r0c2.png` and 24 `cc_*_r?c?.png` tiles | composite scripts | individual composite tiles | Not recommended | working tiles, not figures |

---

## 4. Phase 05 figures (`research/phase05/figures/`)

| file | script | content | class | reason / action |
| --- | --- | --- | --- | --- |
| `fig_independent_accuracy.png` | `58_tables_figures.py` | OA/kappa and per-class UA/PA/F1 with 95 % intervals | Needs minor adjustment | content is the core result; blue/green bars do not map to classes; embedded titles; redrawn as Phase 06 Fig. 2 with one palette, OA/kappa panel and class-coloured UA/PA |
| `fig_independent_confusion.png` | `58_tables_figures.py` | design-weighted confusion matrices 2020/2025 | Needs minor adjustment | correct and complete; type too small (6.6 pt) and row-% only; Phase 06 version shows row %, counts and km² with class colours for marginal labels; keep supplementary if needed |
| `fig_independent_areas.png` | `58_tables_figures.py` | independent vs Phase 04 DW areas + map counts, 4 panels | Needs substantial redesign | dense and uses generic colours; message (no change resolvable, opposite direction) is buried; replaced by Phase 06 area/change figure |
| `fig_product_accuracy_vs_reference.png` | `58_tables_figures.py` | OA of RF/DW/WC vs independent reference | Needs substantial redesign | single bar panel; product colours not linked to legend; omits the agreement-vs-accuracy contrast; replaced by Phase 06 Fig. 3 |
| `fig_product_area_comparison.png` | `58_tables_figures.py` | design-based class areas by product | Needs substantial redesign | four classes × three products with generic colours, WC mixed into 2020/2025; replaced by Phase 06 Fig. 5 |
| `fig_product_agreement_maps.png` | `57_disagreement.py` | four panels of pairwise agreement on display grid | Needs minor adjustment | informative for supplementary; small labels, title overlap, no north arrow/scale; polish as supplementary |
| `fig_disagreement_hotspots.png` | `57_disagreement.py` | RF2025 vs DW2025 0.25° block disagreement map only (magma colours, 15 circles) | Needs substantial redesign | shows only one pair and no dominant disagreement type; dark purple/black palette obscures states; replaced by Phase 06 detailed disagreement figure with all three key pairs, dominant-type markers and transition-zone evidence |
| `fig_case_locations.png` | `59_case_studies.py` | location of five case-study points on the 2025 RF map | Needs minor adjustment | useful locator; tiny labels; make supplementary with Phase 06 palette and larger symbols |
| `fig_case_bare_to_veg.png` | `59_case_studies.py` | case 2020_0206, Borno (HR, S2 wet/dry, Landsat + product crops) | Needs minor adjustment | strong illustrative panel; tiny bottom-crop captions; Esri chip licensing restricts publication; supplementary only, subject to attribution |
| `fig_case_bare_veg.png` | `59_case_studies.py` | case 2025_0428, Borno | Needs minor adjustment | as above |
| `fig_case_sparse_veg.png` | `59_case_studies.py` | case 2025_0239, Yobe | Needs minor adjustment | as above |
| `fig_case_veg_built.png` | `59_case_studies.py` | case 2020_0187, Kebbi | Needs minor adjustment | as above |
| `fig_case_water.png` | `59_case_studies.py` | case 2020_0298, Kebbi | Needs minor adjustment | as above |

---

## 5. Phase 06 disposition

| Phase 06 output | replaces / reuses | status |
| --- | --- | --- |
| `figures/fig_main_lulc_2020_2025.png` (+ `.pdf`) | `fig_lulc_2020`, `fig_lulc_2025`, `fig_transition_map` | new A3 landscape main figure: panels A/B/C, state names, HydroRIVERS overlay, hillshade, insets, legend, scale/north/CRS, source, caution, caption |
| `figures/fig02_independent_accuracy.png` (+ `.pdf`) | `fig_independent_accuracy` (Phase 05) | refined Figure 2: OA/kappa change + class-coloured UA/PA with intervals |
| `figures/fig03_product_comparison.png` (+ `.pdf`) | `fig_product_accuracy_vs_reference`, parts of `fig_product_area_comparison` | refined Figure 3: accuracy vs independent reference and agreement vs accuracy |
| `figures/fig04_disagreement_hotspots.png` (+ `.pdf`) | `fig_disagreement_hotspots`, `fig_bare_change`, `fig_transition_map` | new detailed change/disagreement figure: hotspot maps for RF–DW 2025, RF–DW 2020, RF–WC 2020; dominant type; transition-zone reference composition |
| `figures/fig05_areas_change.png` (+ `.pdf`) | `fig_independent_areas`, `fig_class_areas`, `fig_product_area_comparison` | refined Figure 5: independent-reference and DW-reference areas with 95 % CIs, change intervals, product comparison |
| `figures/fig06_rainfall_vegetation.png` (+ `.pdf`) | `fig_rainfall_vegetation`, `fig_rainfall_ndvi_relation` | refined Figure 6: six-year rainfall–NDVI covariation with Fisher interval, within/between state panel, and explicit no-causal-claim wording |
| Supplementary figures | selected Phase 03–05 figures | retain polished independent confusion matrices, product agreement maps, case studies (licensing permitting), blocked-CV comparison, Harmattan sensitivity, drainage/water separation |
