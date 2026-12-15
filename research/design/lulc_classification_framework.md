# LULC Classification Framework

**Study:** Spatiotemporal Dynamics of Land Use/Land Cover, Vegetation Degradation and Environmental Change across the Nigerian Sahelian Belt (2020–2025)
**Phase:** 02 — Research design and pilot validation
**Date:** 15 December 2026
**Status:** Design proposal — requires approval before any full classification

---

## 1. Design principle: two seasons, one legend

The classification is built on a deliberate two-season design. In the Sahel and Sudanian savanna the **same pixel looks like different classes in different seasons**:

- In the **wet season** the herbaceous layer is green, so grassland, cropland and open woodland all carry a strong vegetation signal and are hard to separate.
- In the **dry season** the herbaceous layer is senescent and the cultivated layer is bare, so the **woody** signal (evergreen/semi-evergreen canopy, shadow, wood) dominates — which is exactly what separates woody from herbaceous cover.

So the legend is applied to a **wet + dry composite pair per year**, never to a single date. Physical justification: the phenological difference between woody and herbaceous cover is largest in the dry season; the difference between cropland and grassland is largest around the wet-season peak and harvest. Using both seasons converts two weak single-date separations into one stronger joint separation.

A second principle is binding: **the legend describes land cover, not land condition.** "Bare" is a cover class, not evidence of degradation; "grassland → bare" within a year is normal phenology, not desertification. Process claims are made only by the change analysis in Phase 3, never by the legend.

---

## 2. The seven-class legend

Class codes are stable identifiers for the whole project (map, samples, confusion matrices, transition matrices).

| Code | Class | Operational definition (what a pixel/parcel must satisfy) | Primary spectral evidence | Secondary evidence | Expected reliability |
|---|---|---|---|---|---|
| **1** | **Dense woody vegetation** | Woody canopy cover ≳ 40 % at 10 m scale; closed or nearly closed canopy — riparian forest, gallery forest, dense woodland, mature orchards/plantations | Low visible, high NIR, low SWIR; **dry-season NDVI stays high (≳0.4)** — the decisive test | Texture/shadow; WorldCover "Tree cover"; continuity with drainage lines | Moderate. Rare in the Sahelian stratum; confusable with irrigated/perennial cropland |
| **2** | **Open woodland and shrubland** | Woody cover ~10–40 %; scattered trees/shrubs over a herbaceous or bare matrix (typical Sahelian *Acacia* parkland, shrubland) | Intermediate NIR, moderate SWIR; dry-season NDVI 0.2–0.4; high within-pixel variance | Dry-season canopy shadows; WorldCover "Shrubland"; proximity to class 1 | Moderate. The 10–40 % band is broad; density is not directly measurable at 10 m |
| **3** | **Grassland and herbaceous vegetation** | Herbaceous-dominated, woody cover < ~10 %; includes rangeland, fallow grassland, seasonally flooded grassland outside the wetland season | Strong wet-season green-up (NDVI ≳ 0.45) that **collapses** in the dry season (NDVI < 0.2) | WorldCover "Grassland"; smooth texture; absence of field boundaries | Good in the wet season; weak in the dry season (looks like bare) |
| **4** | **Agricultural land** | Land under annual crops or in the crop/fallow cycle: millet, sorghum, cowpea, groundnut, rice; includes harvested fields and active fallow | Wet-season green with field geometry; **dry-season bare with stubble/residue** (lower albedo than clean sand, SWIR elevated) | Field boundaries, proximity to settlements/tracks; WorldCover "Cropland"; Dynamic World "crops" | **Weakest class.** Spectrally close to grassland (wet) and bare (dry); reliable only as a mosaic |
| **5** | **Bare and sparsely vegetated surfaces** | Exposed soil, sand, laterite/rock, dry riverbed, heavily grazed or cleared ground; vegetation cover < ~10 % at the observation date | High visible and SWIR, low NDVI in **both** seasons | BSI high; WorldCover "Bare/sparse"; low NIR | Good spectrally — but *not* interpretable as degradation |
| **6** | **Built-up areas** | Continuous settlement/structures: towns, villages, compounds, roads, industrial/airport surfaces — mapped where the built surface is the dominant land cover of the pixel neighbourhood | Low NDVI, low NIR, high visible; distinct texture and straight edges | GHSL built-up surface (prior); VIIRS lights; WorldCover "Built-up" | Moderate for towns, poor for hamlets (sub-pixel at 10 m) |
| **7** | **Water bodies and wetlands** | Open water (rivers, ponds, reservoirs, lake margins) **and** herbaceous wetlands (Hadejia–Nguru, Lake Chad fringe, floodplains) | Water: MNDWI ≫ 0; NIR ≈ 0. Wetland: water in the wet season, green/herbaceous in the dry season | Seasonality between the two composites; JRC GSW (to 2021) for baseline; WorldCover "Water"/"Herbaceous wetland" | Good for open water; moderate for wetland (seasonal boundary is fuzzy) |

### 2.1 Reference-data mapping

The legend is deliberately aligned with ESA WorldCover 2020 so that reference labels can be transferred with minimal semantic drift:

| Project class | WorldCover 2020 (`ESA/WorldCover/v100`) | Dynamic World (`GOOGLE/DYNAMICWORLD/V1`) |
|---|---|---|
| 1 Dense woody | 10 Tree cover | trees |
| 2 Open woodland/shrubland | 20 Shrubland (+ part of 10) | shrub_and_scrub (+ part of trees) |
| 3 Grassland | 30 Grassland | grass |
| 4 Agricultural land | 40 Cropland | crops |
| 5 Bare/sparse | 60 Bare/sparse vegetation | bare |
| 6 Built-up | 50 Built-up | built |
| 7 Water & wetlands | 80 Permanent water + 90 Herbaceous wetland | water + flooded_vegetation |

This is a **label source, not truth**. WorldCover's own accuracy in the Sahel is materially lower than its global headline figures, its "tree cover" threshold (≥10 %) does not match our "dense" definition (≳40 %), and its cropland is itself a mosaic class. It is used to (a) seed samples, (b) cross-check class extents, (c) provide a prior for ambiguous pixels — never as the final answer, and never as the sole accuracy reference.

---

## 3. Bands, indices and what each is for

Sentinel-2 SR Harmonized, both seasons, same band set:

| Feature | Formula / bands | Purpose |
|---|---|---|
| Visible | B2 (blue), B3 (green), B4 (red) | Soil brightness, built-up, water turbidity, haze screening |
| NIR | B8 (10 m), B8A (20 m) | Vegetation vigour, water contrast |
| SWIR | B11 (1610 nm), B12 (2190 nm), 20 m | Moisture, soil/stubble vs sand, built-up vs vegetation |
| Red edge | B5, B6, B7 (20 m) | Optional: crop vs grass phenology, chlorophyll |
| NDVI | (B8 − B4)/(B8 + B4) | Greenness; seasonal contrast is the core woody/herbaceous discriminator |
| NDMI | (B8 − B11)/(B8 + B11) | Canopy/soil moisture; separates irrigated/perennial from rainfed |
| MNDWI | (B3 − B11)/(B3 + B11) | Open water and flooded surfaces |
| BSI | ((B11+B4) − (B8+B2)) / ((B11+B4) + (B8+B2)) | Bare soil / built-up exposure |
| NDBI | (B11 − B8)/(B11 + B8) | Built-up **weakly** — bare soil is also high; must not be used alone in drylands |

**20 m bands.** B11/B12 (and the red edge) are 20 m native. They are resampled to the 10 m analysis grid (bilinear) for classification; this blurs field boundaries slightly but preserves the SWIR contrast that matters. No pan-sharpening is applied.

**What is deliberately not used:** QA60 (absent 2022-01-25 → 2024-02-28), SCL as a mask (scene-level quality only), and any single-date vegetation index as a class predictor.

---

## 4. What the data can and cannot distinguish

This section began as a hypothesis set and was tested by the pilot. The measured column is now filled in from `pilot_validation_report.md` §5: Bhattacharyya distance (B; higher = more separable, ≥ 4 = strongly separable) and per-class F1 from a nearest-centroid baseline on transferred WorldCover 2020 labels. **The baseline is a lower bound, not an accuracy forecast** — no classifier was trained in Phase 02.

| Separation | Can Sentinel-2 at 10 m do it? | Why / what is needed | Measured (pilot) |
|---|---|---|---|
| Woody vs herbaceous | **Yes, with the season pair** | Dry-season NDVI and SWIR separate evergreen/semi-evergreen canopy from senescent grass | Supported: dense woody NDVI 0.52 (dry) vs 0.44 (wet), grassland 0.27 in both; F1 0.47 / 0.36 |
| Dense vs open woody | **Partly** | Density is a continuous property; 10 m pixels integrate canopy gaps. Expect an operational (NDVI/SWIR) boundary, not a physical one. Report both but be ready to merge for change analysis | **Weak: B 0.85.** Confirmed. Dense-woody points were split almost equally between open shrub (19) and wetland (20) |
| Grassland vs cropland | **Weakly** | Same physiology, similar phenology. Only field geometry, residue and settlement proximity help. Expect the largest confusion in the study | **Weakest pair: B 0.64.** Confirmed, and worse than expected — cropland F1 0.16, precision 0.21 |
| Cropland vs bare (dry season) | **Partly** | Harvested fields are bare; residue and plough patterns help, but a just-harvested field is spectrally bare | **Weak: B 0.91.** Confirmed |
| Bare vs built-up | **Only above a size threshold** | Hamlets and compounds are sub-pixel mixtures; towns are separable | **Weak: B 0.91**, and the cause is worse than size: mud-brick compounds are spectrally *bare*. Bare F1 0.20, built F1 0.43. Needs texture/GHSL, not spectra |
| Water vs wetland | **Yes, with the season pair** | Water is water in both seasons; wetland is flooded in the wet season and herbaceous in the dry season | **Strong: B 4.38**, water F1 0.94. Confirmed — but see the compositing caveat below |
| Dense woody vs wetland | *not previously considered* | Riparian woodland and wetland vegetation are both dark, high-NIR, both in the floodplain | **Weak: B 0.71.** New finding. 20/80 dense-woody points were called wetland and 21/80 wetland points were called dense woody |
| Bare vs "degraded" | **No — and this is the point** | Degradation is a process, not a spectral class. It requires the multi-year, rainfall-adjusted analysis of Phase 3 | Unchanged by the pilot; deliberately not tested |

Consequences for the design:
1. **The 7-class map is the target, but four pairs are accuracy-limited** (grass/crop, dense/open woody, built/bare, dense/wetland). The framework therefore defines an explicit **reporting aggregation** (below) so that a weak pair never drives a headline claim.
2. **Built-up will be assessed at two scales** (settlement clusters vs pixels), reported with a size caveat, and will not be derived from spectra alone.
3. **Bare land will always be reported with its season and its prior class** — "bare in the dry season" and "bare in the wet season" are different observations, and "persistent bare" (bare in both seasons, multiple years) is the only one relevant to degradation claims. The pilot adds a warning: bare is spectrally indistinguishable from both senescent grass and earthen settlements, so bare *area* is not a degradation metric at all.
4. **Cropland will not be reported as a class area change.** The pilot shows a land-use class covering two-thirds of an agricultural landscape has no coherent spectral identity (F1 0.16). It enters reporting only through the "cropland mosaic" aggregate, with multi-year evidence.
5. **No interpretation of woody change inside the floodplain**, because of the dense-woody ↔ wetland confusion.
6. **Water is mapped by a dedicated rule, not the median composite** — see `seasonal_compositing_protocol.md` §3.2, where the pilot's water NDVI instability (+0.54 across years while land classes moved ≤ 0.07) is documented.

---

## 5. Spatial units and minimum mapping unit

| Parameter | Value | Rationale |
|---|---|---|
| Analysis grid | 10 m (Sentinel-2 B2/B3/B4/B8 native) | Matches the finest available band; SWIR resampled |
| Minimum mapping unit (MMU) | **0.5 ha** (50 pixels) | Typical Sahelian field is 0.3–3 ha; 0.5 ha keeps field-scale cropland while suppressing speckle |
| Minimum feature width | 20 m (2 pixels) | Avoids single-pixel linear features (tracks, compound walls) |
| Edge/mixed-pixel rule | A pixel is assigned to the class covering the majority of its 3×3 neighbourhood **only** for the built-up and water layers | Reduces salt-and-pepper without inventing geometry |
| Change unit | 10 m pixel for the transition matrix, aggregated to 0.5 ha for reporting | Consistent with Phase 3 requirements |

No parcel-level claims are made. The map is a regional land-cover product (1:100,000–1:250,000 equivalent), and accuracy statements will be reported at that scale.

---

## 6. Reporting aggregation (binding)

To prevent weak separations from contaminating conclusions, every results table will show both the **map legend** (7 classes) and one of two **reporting aggregations**:

| Reporting group | Map classes | When used |
|---|---|---|
| Woody cover | 1 + 2 | Change/trend statements about tree and shrub cover, where dense/open confusion does not affect the total |
| Herbaceous / rangeland | 3 (+ 4 where cropland accuracy is < target) | Grassland condition and grazing statements |
| Cropland mosaic | 4 (+ fallow parts of 3) | Agricultural conversion statements |
| Bare & sparsely vegetated | 5 | Always reported *by season*; never labelled degradation |
| Settlement | 6 | Reported at settlement-cluster scale with the GHSL prior |
| Water & wetland | 7 | Reported by water body, with seasonality stated |

Rules:
- A "Sahelian" statement must come from the Sahelian stratum (see `study_area_finalization.md`).
- A class-area change is always stated with its season (dry or wet).
- Where class accuracy falls below the target (F1 < 0.6), the class is reported **only in aggregated form**, and the raw 7-class map is released as "experimental".

---

## 7. Training and validation strategy (design only — not executed in Phase 02)

- **Sampling frame:** stratified random sample within the pilot/study strata, with a minimum of 300 samples per class per stratum where the class exists, drawn from polygons ≥ 2 MMU in size (buffer 1 pixel inward) to avoid edge contamination.
- **Label sources, in order of preference:** (1) high-resolution image interpretation (Sentinel-2 10 m true colour, dry + wet, plus historical imagery where available); (2) ESA WorldCover 2020 label transfer for unambiguous cores only (eroded 1 pixel); (3) Dynamic World class probabilities ≥ 0.75 as a weak label; (4) GHSL built-up for settlement cores.
- **Conflict constraint:** ground access in Borno and parts of Zamfara is restricted, so validation is **image-based**; this is stated as a limitation, not hidden. Where field data exist (e.g. prior projects), they are used as an independent check only.
- **Split:** spatially blocked (e.g. 10 × 10 km blocks), never random pixels, so that spatial autocorrelation does not inflate accuracy.
- **Targets (to be confirmed after pilot):** overall accuracy ≥ 80 %, per-class F1 ≥ 0.6, with mandatory reporting of the confusion matrix and per-stratum accuracy. Kappa is reported but never used as the sole criterion.

---

## 8. Alternatives considered and rejected

| Option | Verdict |
|---|---|
| 5-class legend (woody / herb / crop / bare / water+built) | Rejected as the *primary* legend: the brief requires built-up and water separately, and 7 classes remain defensible. Retained as the **reporting aggregation** where accuracy demands it. |
| 10+ class legend (splitting crop types, fallow, irrigated, rock) | Rejected: not supportable at 10 m in this environment without field data; would produce a false impression of detail. |
| Single-season classification | Rejected: wet-only merges woody with herbaceous; dry-only merges crop with bare and grassland with bare. |
| Pixel-level "degradation" class | Rejected outright: degradation is not a land-cover class. It is inferred in Phase 3 from persistent, rainfall-adjusted change. |
| WorldCover as the final map | Rejected: only 2020/2021, different algorithms between epochs, no 2022–2025 coverage. |

---

## 9. Open issues requiring approval

1. Confirm the 7-class legend and the reporting aggregation (§6).
2. Confirm that dense/open woody may be merged for change analysis if the pilot separability is weak.
3. Confirm MMU 0.5 ha and the regional (not parcel) accuracy claim.
4. Confirm the image-based validation strategy given access constraints in Borno/Zamfara.
