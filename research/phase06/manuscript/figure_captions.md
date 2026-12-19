# Figure captions

Manuscript figure captions for Phase 06. Captions are written to stand outside
the image at journal column width; Fig. 1 is an A3 landscape one-page figure
with its caption and source notes printed on the page, and the caption below is
repeated for the manuscript file and for DOCX/HTML rendering. File paths are
relative to `research/phase06/`.

## Figure 1

**Figure 1.** Four-class land cover of the northern Nigerian Sahelian–Sudanian
study area in 2020 (**A**) and 2025 (**B**) from the Random Forest product, and
mapped classification change between the two dates (**C**). Panels A and B use
identical extent, scale, projection and rendering; the restrained hillshade is a
terrain backdrop and does not modify the class assignment. Panel C maps where
the two classification outputs differ (stable cells in grey); it is a map
difference, not an independently verified land-cover transition, and the mapped
bare→vegetation and vegetation→bare shares must not be read as vegetation
recovery or loss. Independent visual-reference accuracy of the RF map is 73.4 %
(2020; κ = 0.476, n = 425) and 55.6 % (2025; κ = 0.173, n = 413), with the
bare/vegetation boundary the dominant confusion; no class-area change between
2020 and 2025 is resolvable at the 95 % level (Fig. 5). Legend shares are counts
of the mapped display grid (not design-based area estimates). Drainage channels
(HydroRIVERS major and minor reaches) are shown as separate line features and
are not a land-cover class. CRS: geographic coordinates, WGS 84 (EPSG:4326),
north up; the 100 km scale bar applies to panels A–C at the study-area centre
(12° N), with east–west distances drawn at true cos(12° N) scale. Sources:
Random Forest classification of Sentinel-2 L2A surface-reflectance seasonal
medians (wet 1 June–30 September; dry 1 November–end February) masked with Cloud
Score+ ≥ 0.60, 2020 and 2025; RF is the Phase 03 seven-class model with output
collapsed to four classes (Phase 04; 100 trees, features unchanged); terrain
from SRTM v3 (elevation 100–1,500 m; oblique terrain inset is illustrative,
vertical exaggeration ×60); channels from HydroRIVERS served via HydroSHEDS
FreeFlowingRivers (mapped hydrography, not observed flow); boundaries from FAO
GAUL 2025 level 1. *File:* `figures/fig_main_lulc_2020_2025.png` (raster) and
`figures/fig_main_lulc_2020_2025.pdf` (vector; production version).

## Figure 2

**Figure 2.** Independent-reference accuracy of the Random Forest four-class
maps for 2020 and 2025. (**a**) Overall accuracy (OA) and Cohen's κ with 95 %
intervals from 2,000 stratified bootstrap resamples; n = 425 of 448 points in
2020 and 413 of 448 in 2025 after excluding uncertain or unobservable points.
OA changed by −0.177 (95 % CI −0.266 to −0.085). (**b**) User's accuracy and
(**c**) producer's accuracy by class with 95 % intervals; lighter bars are 2020
and darker bars 2025, and bar colour identifies the class (bare land,
vegetation, built-up, water bodies). The reference is a product-blind visual
interpretation of high-resolution and wet-season Sentinel-2 imagery, not field
validation. Values are in Table 2 and full confusion matrices in Table 3 and
Fig. S1. *Files:* `figures/fig02_independent_accuracy.png/.pdf`.

## Figure 3

**Figure 3.** Accuracy against the independent reference compared with
inter-product agreement. (**a**) Overall accuracy of the RF map, Dynamic World
(DW) and ESA WorldCover (WC) on the same independent-reference points and
weights: the first group is evaluated on 2020 points and the second on 2025
points (95 % bootstrap intervals from 500 resamples; see Table 5). †No ESA
WorldCover 2025 product exists; WC 2021 (reference year 2021) is shown against
the 2025 points as temporally mismatched context only. DW 2020 is also shown
against the 2025 points to separate map change from reference change. (**b**)
The RF–DW weighted sample agreement rises from 0.726 (2020) to 0.844 (2025),
while OA against the independent reference falls from 0.734 to 0.556 for RF and
from 0.712 to 0.589 for DW (own-year products). Agreement is not accuracy.
*Files:* `figures/fig03_product_comparison.png/.pdf`.

## Figure 4

**Figure 4.** Where the products disagree and what the independent reference
reads in RF bare→vegetation transition zones. (**a–c**) Disagreement fraction
per 0.25° block (420 blocks with valid pixels inside the seven states) for RF
2025 vs DW 2025 (**a**), RF 2020 vs DW 2020 (**b**) and RF 2020 vs WC 2020
(**c**). Open markers show the top-20 blocks by dominant disagreement type
(circles, bare–vegetation; triangles, water-related; squares, built-related);
the top-20 type counts and the Spearman correlation of block disagreement with
the RF bare→vegetation share are given beneath each map. Scale bar and north
arrow apply to each map; state names are shown in (a). The colour scale is
shared across (a–c). (**d**) Independent-reference class composition of sample
points whose display-grid pixel is RF bare→vegetation in 2020 (2020 reference
labels, n = 60) and 2025 (2025 labels, n = 76), and of 2020 RF-bare sample
points whose pixel flips bare→vegetation by 2025 (n = 69) or stays bare
(n = 35). The 2020 and 2025 subsamples are separate cross-sections, so these
are cross-sectional labels, not a paired transition matrix. (**e**) Dominant
disagreement type among the top-20 blocks for the three product pairs. Values
are in Table 7; pairwise agreement maps are shown in Fig. S2. *Files:*
`figures/fig04_disagreement_hotspots.png/.pdf`.

## Figure 5

**Figure 5.** Class areas and 2020–2025 change under two references, with 95 %
confidence intervals. (**a**) Class area in 2020 and 2025 from the independent
visual reference (solid bars) and from the Phase 04 Dynamic World reference
(pale bars, shown as the original Phase 04 result and not an independent
estimate). (**b**) Change 2025 − 2020 with 95 % interval: circles, independent
reference (all four intervals cross zero); open squares, Phase 04 DW reference
(intervals exclude zero for bare land, vegetation and water). Annotated values
are the independent-reference point estimates. (**c**) 2025 bare-land area by
source on a log scale: ESA WorldCover 2021 (2,152 km²) and Dynamic World 2025
(34,537 km²) are design-based estimates on the 2025 sample; the RF map count
(38,967 km²) is a 250 m pixel count, not a sampling estimate; the independent
reference (132,796 km²) is the design-based estimate with its 95 % interval.
Map pixel counts are not area estimates, and the two references are not combined.
Values are in Tables 4 and 6. *Files:*
`figures/fig05_areas_change.png/.pdf`.

## Figure 6

**Figure 6.** Rainfall and dry-season vegetation context, 2020–2025 (Phase 04
results retained as descriptive context; Phase 05 did not re-analyse rainfall or
spectral indices). (**a**) Study-area wet-season rainfall (June–September,
CHIRPS) against the following dry-season median NDVI (November–February) for
the six years; the line is an ordinary least-squares fit for display only.
Pearson r = +0.845 (Fisher 95 % CI +0.106 to +0.983), Spearman ρ = +0.829, and
leave-one-year-out r ranges from +0.703 to +0.946. (**b**) Per-state Pearson r
between dry-season NDVI and antecedent wet-season rainfall, with Fisher 95 %
intervals (n = 6 each); the dotted vertical line marks the within-state
correlation (+0.612; pooled state-year r = +0.557; between-state r = +0.512).
Correlations are descriptive associations based on six annual values, not causal
estimates. Values are in Table 8. *Files:*
`figures/fig06_rainfall_vegetation.png/.pdf`.

## Supplementary Figure S1

**Figure S1.** Design-weighted confusion matrices of the Random Forest map
against the independent visual reference for (**a**) 2020 and (**b**) 2025.
Rows are the RF map class (the sampling strata; n used in parentheses at left)
and columns are the reference class. Each cell shows the row percentage (bold),
the design-weighted area in km² and the number of sampled points; shading is the
row percentage of the map class. UA is user's accuracy (diagonal / map-class
row) at right and PA is producer's accuracy (diagonal / reference-class column)
at bottom. Title values: 2020 OA 73.4 %, κ = 0.48, n = 425/448; 2025 OA 55.6 %,
κ = 0.17, n = 413/448. Class colours are consistent with the other figures.
Full 95 % intervals are in Table 2 and numeric values in Table 3. *Files:*
`supplementary/fig_S1_independent_confusion.png/.pdf`.

## Supplementary Figure S2

**Figure S2.** Pairwise pixel agreement on the common display grid inside the
seven states (790 × 2,280 cells, 918,567 valid pixels, cos-latitude weighted).
(**a**) RF 2020 vs DW 2020 (disagreement 24.5 % of state pixels); (**b**) RF
2025 vs DW 2025 (16.8 %); (**c**) RF 2020 vs WC 2020 (31.0 %); (**d**) RF 2025 vs
WC 2021 (17.2 %), shown for context only because no WorldCover 2025 product
exists and WC 2021 is temporally mismatched. Grey indicates agreement;
green, bare–vegetation mismatch; terracotta, built-up-related; blue,
water-related; purple, other. Agreement is not accuracy. *Files:*
`supplementary/fig_S2_product_agreement_maps.png/.pdf`.
