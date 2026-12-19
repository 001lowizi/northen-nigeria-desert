# Table captions

Caption index for the manuscript tables. Full table bodies and source notes are
in `tables/` (main Tables 1–8) and `supplementary/` (Tables S1–S6); the
authoritative machine-readable sources are in `research/phase04/data/`,
`research/phase05/data/`, and the Phase 05 CSV outputs.

## Main tables

**Table 1.** Study design, probability sample and independent visual reference.
Two-phase design: the Phase 04 probability sample (state × RF map-class strata,
250 m grid) is subsampled at random within stratum (seed 2026); the reference
label is a product-blind visual interpretation of high-resolution Wayback RGB
and wet-season Sentinel-2 true-colour imagery, carried out as AI
image-interpretation sessions under the Phase 05 protocol (no human field
campaign), with a second-pass review and adjudication of low-confidence,
uncertain and a random 10 % QC sample. It is a visual reference, not a field or
ground-truth validation. *File:*
`tables/table1_design_and_reference.md`.

**Table 2.** Independent-reference accuracy of the Random Forest four-class
maps. Design-weighted two-phase estimates with 95 % intervals from 2,000
stratified bootstrap resamples; uncertain and unobservable points excluded and
weights renormalised within stratum. Accuracy is against the independent visual
reference, not field validation. *File:*
`tables/table2_independent_accuracy.md`.

**Table 3.** Design-weighted confusion matrices, RF map against the independent
visual reference. Rows are the RF map class (sampling stratum); columns are the
independent visual reference class. Each cell is estimated area in km² with the
number of sample points in parentheses. *File:*
`tables/table3_weighted_confusion.md`.

**Table 4.** Design-based class areas and 2020–2025 change from two references,
with RF map counts. Independent-reference estimates are the Phase 05 two-phase
design-based estimates; Phase 04 DW estimates are the Phase 04 design-based
estimates with Dynamic World as reference (retained as the original Phase 04
result, not a new reference); RF map values are 250 m pixel counts and are not
area estimates. All intervals are 95 %. *File:*
`tables/table4_areas_and_change.md`.

**Table 5.** Accuracy of the three products against the independent reference
and agreement between products. (**A**) Agreement with the independent visual
reference using the same 448 points per year and Phase 05 weights (95 %
bootstrap intervals from 500 resamples; user's accuracy shown for each class).
(**B**) Agreement between products on the probability sample (Phase 04 stratum
weights) and on the display grid (cos-latitude-weighted pixel agreement with κ
in parentheses). Agreement is not accuracy. *File:*
`tables/table5_product_accuracy_agreement.md`.

**Table 6.** Design-based class areas for each product on the probability
sample. Dynamic World and WorldCover areas are design-based estimates from the
3,079-point probability sample (Phase 04 weights); the RF row is the map pixel
count on the 250 m grid, repeated only to locate the map's own composition and
not a design-based estimate with a sampling interval. All rows under a year are
evaluated on that year's sample. *File:* `tables/table6_product_areas.md`.

**Table 7.** Disagreement hotspots and the reference composition of RF
bare–vegetation transition zones. (**A**) Disagreement blocks (0.25°; 420
blocks with valid pixels inside the seven states): disagreement fraction,
dominant type, strongest block and Spearman correlation with RF change shares.
(**B**) Reference labels of RF bare→vegetation transition-zone sample points
(cross-sectional labels from separate 2020 and 2025 subsamples, not a paired
transition matrix). *File:* `tables/table7_disagreement_hotspots.md`.

**Table 8.** Rainfall and vegetation context, 2020–2025. Phase 04 results
retained as descriptive context; Phase 05 did not re-analyse rainfall or
spectral indices. (**A**) Annual study-area values. (**B**) Temporal
correlations (n = 6 years; Fisher 95 % interval, Spearman ρ and leave-one-year-out
range). (**C**) Per-state correlation of dry-season NDVI with antecedent
wet-season rainfall. Correlations are associations, not causal estimates.
*File:* `tables/table8_rainfall_vegetation.md`.

## Supplementary tables

**Table S1.** Sensitivity of independent-reference accuracy and areas (excluded
points, OA bounds, strict high/medium-confidence estimates, unweighted
descriptive OA and reference-area bounds). *File:*
`supplementary/table_S1_sensitivity.md`.

**Table S2.** Sample allocation, exclusions, label confidence and descriptive
accuracy checks. (**A**) Sample allocation and exclusions by RF map class;
(**B**) descriptive unweighted accuracy by state; (**C**) descriptive unweighted
accuracy within label-confidence and high-resolution capture-alignment
subgroups. *File:* `supplementary/table_S2_sample_allocation.md`.

**Table S3.** Spectral condition change and persistence, 2020–2025 (Phase 04
context). (**A**) Change in seasonal median indices; (**B**) NDVI persistence
screen with a ±0.02 dead band; (**C**) agreement between NDVI and EVI change
directions. Phase 05 did not re-analyse indices, and persistence cannot be
tested with the separate 2020 and 2025 reference cross-sections. *File:*
`supplementary/table_S3_condition_change.md`.

**Table S4.** Drainage and surface-water context by state (Phase 04). Mapped
HydroRIVERS channel length (major and minor reaches) and JRC Global Surface
Water occurrence shares (permanent, seasonal, ever; epoch 1984–2021).
*File:* `supplementary/table_S4_drainage_water.md`.

**Table S5.** Harmattan aerosol sensitivity of the dry-season composites (Phase
04). (**A**) Mask sensitivity between Cloud Score+ ≥ 0.60 and ≥ 0.80 and state
pattern correlations; (**B**) Sentinel-5P TROPOMI absorbing aerosol index
context for dry seasons and Harmattan months. *File:*
`supplementary/table_S5_harmattan.md`.

**Table S6.** Illustrative disagreement case studies (Phase 05). Five sample
points illustrating the bare/vegetation cover-density boundary, built-up
inclusion and seasonal water/sediment confusion; illustrative examples, not a
validation set. Case-study figure filenames are retained for provenance, but
the figures embed restricted Esri/Maxar/Vantor imagery and are excluded from
the public repository/Zenodo archive; they are not main manuscript figures.
*File:* `supplementary/table_S6_case_studies.md`.
