# Research Feasibility Report

**Project:** Spatiotemporal Dynamics of Land Use/Land Cover, Vegetation Degradation and Environmental Change across the Nigerian Sahelian Belt (2020–2025)
**Phase:** 01 — Feasibility assessment (deliverable 1 of 5)
**Date:** 14 December 2026
**Earth Engine project:** `dazzling-sector-517617-i1`
**Companion documents:** `study_area_assessment.md`, `data_inventory.md`, `gee_query_log.md`, `research_questions.md`

---

## 1. Verdict: the project is technically feasible

**Feasibility: YES — with conditions.** Every required data stream is present, current, openly licensed and reachable from the authenticated Earth Engine environment, and every question posed in the brief could be answered with metadata-level queries alone. Three conditions attach:

1. **The study area must be stratified.** The seven candidate states are **83.6 % West Sudanian savanna and only 13.6 % Sahelian Acacia savanna** on the RESOLVE 2017 ecoregion map (query 05). The project may proceed on the seven states as *administrative reporting units*, but every result must be reported separately for the Sahelian and Sudanian portions, or the headline "Sahelian Belt" framing is not defensible.
2. **Cloud masking must be re-based.** Sentinel-2's QA60 band is masked out from 2022-01-25 to 2024-02-28 — the middle of the study window. A single, uniform cloud method (Cloud Probability or Cloud Score+) must be chosen now and applied to all six years.
3. **No ready-made change products exist for this window.** ESA WorldCover stops at 2021, JRC surface water stops at 2021, and WorldCover's two epochs used different algorithms. Land-cover and water change for 2020–2025 must be classified from scratch — which is the study itself, not a barrier to it.

Nothing in the feasibility testing required downloading imagery, exporting rasters, or running a single pixel-level computation.

---

## 2. What was tested, and what it showed

| Brief task | Method | Outcome |
|---|---|---|
| 1. Study-area investigation | GAUL schema probe + boundary verification + RESOLVE ecoregion intersection (queries 00, 01, 05) | Authoritative boundary identified (FAO GAUL 2025, CC-BY-4.0); all 7 states verified; ecological composition quantified |
| 2. Satellite data feasibility | Metadata-only availability counts for S2, S1, L8, L9, MOD13Q1; CHIRPS; MOD11A2 (queries 02, 03) | All sensors available across the full window; S1 density measured at ~680–780 scenes/yr with no seasonal bias |
| 3. Supporting datasets | Catalog review + asset probes for CHIRPS, DEM, WorldCover, GHSL, surface water (queries 03, 04) | All present; three material temporal gaps documented (see §5) |
| 4. Earth Engine feasibility test | ~25 metadata `getInfo()` calls, all logged | Worked; two failure modes identified and engineered around (see §6) |

Full operation-by-operation record: **`gee_query_log.md`**.

---

## 3. Recommended study boundary

**Tier 1 (processing + reporting):** the seven states — Sokoto, Kebbi, Zamfara, Katsina, Jigawa, Yobe, Borno — as delineated by **FAO GAUL 2025 level 1** (267,583 km²; 3.471–14.678 °E, 10.022–13.901 °N).

**Tier 2 (analysis strata, reported separately):**
- **Ecoregion strata** from RESOLVE 2017 (verified): West Sudanian savanna 223,632 km² (83.6 %), Sahelian Acacia savanna 36,449 km² (13.6 %), Lake Chad flooded savanna 7,371 km² (2.8 %), Mandara Plateau woodlands 130 km² (0.05 %).
- **Rainfall strata** from CHIRPS long-term means (to be computed in the research-design phase): e.g. < 500 mm / 500–750 mm / > 750 mm bands, giving an independent, climatic check on the ecoregion map.

**Rejected alternatives** (documented in `study_area_assessment.md`): treating the seven states as one undifferentiated "Sahelian" unit; using only the 36,400 km² Sahelian polygon; an arbitrary latitude cut such as 13 °N; expanding the state list into predominantly Sudanian/Guinean states.

**Recommended wording** for the study is given verbatim in `study_area_assessment.md` §4 — it keeps the "Sahelian Belt" framing while being factually accurate.

---

## 4. Recommended seasonal observation windows

The Sahelian climate has one short wet season (roughly June–September, with onset drifting later northward) and a long dry season (October–May, with the Harmattan peaking December–February). Any comparison of land cover or vegetation between years must compare **the same phenological window in each year**, or apparent "change" will simply be a wetter or drier season.

| Window | Months | Recommended use | Trade-off |
|---|---|---|---|
| **Peak wet season (primary)** | **July–September** (peak August) | Vegetation condition, LULC classification of crops and green vegetation, degradation assessment | Heaviest cloud — requires the Cloud Probability / Cloud Score+ masking strategy; some gaps are unavoidable |
| **Late dry season (primary)** | **February–March** | Structural/bare-land extent, woody cover, settlement, post-harvest bare soil, SAR-optical fusion | Reflects *post-harvest* conditions — bare soil here is largely agricultural, not degradation |
| **Early dry season** | November–December | Secondary dry-season composite; burning/fallow detection | Harmattan haze reduces optical quality; widespread burning |
| **Avoid as a primary window** | April–June | — | Onset, burning, planting and harvest all overlap; class differences are not reproducible year to year |

**Supporting seasonal facts measured this phase (Sentinel-2, 2020–2025):** scene supply is flat across all twelve months (monthly totals within −13 %/+5 % of the mean), so neither window suffers an acquisition gap; 44–57 % of scenes per year are < 20 % cloud, which makes masking and compositing — not availability — the real constraint on the Jul–Sep composite. Full table and month profile in §4.1.

**Practical rule for the main study:** build **two composites per year** (wet: Jul–Sep; dry: Feb–Mar) and analyse *like-for-like* pairs; never compare a wet-season image of one year against a dry-season image of another.

---

### 4.1 Sentinel-2 seasonal availability (measured)

Measured by `02_optical_availability.py` (v5) against the study-area bounding box `[3.471, 10.022, 14.678, 13.901]` — metadata only, no pixels read. Counts are **upper bounds**: the box includes corners that fall outside the seven states.

| Year | S2 scenes | < 20 % cloud | < 40 % cloud | Mean scene cloud |
|---|---|---|---|---|
| 2020 | 8,101 | 4,205 (51.9 %) | 4,981 (61.5 %) | 35.7 % |
| 2021 | 8,032 | 4,541 (56.5 %) | 5,321 (66.3 %) | 31.7 % |
| 2022 | 8,005 | 3,764 (47.0 %) | 4,659 (58.2 %) | 38.5 % |
| 2023 | 8,028 | 3,518 (43.8 %) | 4,564 (56.9 %) | 40.1 % |
| 2024 | 8,123 | 3,769 (46.4 %) | 4,634 (57.0 %) | 39.6 % |
| 2025 | 11,207 | 5,362 (47.8 %) | 6,652 (59.4 %) | 37.8 % |
| **Total** | **51,496** | 25,159 (48.9 %) | 30,811 (59.8 %) | 37.2 %* |

\* Unweighted mean of the six annual means (2025's larger scene count is not used as a weight).

**Month-of-year profile** (six years summed; each cell is scenes acquired in that calendar month):

| Month | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Scenes | 4,069 | 3,745 | 4,292 | 4,336 | 4,491 | 4,347 | 4,444 | 4,387 | 4,324 | 4,414 | 4,169 | 4,478 |

**Seasonal shares of scenes:** wet season (Jun–Sep) **34.0 %**, dry season (Nov–Mar) **40.3 %**, transition (Apr–May, Oct) **25.7 %** — within a fraction of a point of the Sentinel-1 profile (33.9 / 40.3 / 25.8 %), i.e. the two constellations sample the year almost identically.

**What this means for the design:**
1. **No month is data-starved.** Monthly totals vary from 3,745 (February, −13 % of the 4,291 monthly mean) to 4,491 (May, +5 %). Sentinel-2's twin-satellite 5-day revisit is delivered in every month of every year, so both the Jul–Sep and Feb–Mar composites can be built from the same collection without borrowing scenes from adjacent months.
2. **Cloud is the binding constraint, not scene supply.** Roughly half of all scenes are < 20 % cloud, and about 60 % are < 40 %. Mean scene cloud peaks in 2023 (40.1 %) and is lowest in 2021 (31.7 %). A Jul–Sep composite therefore needs explicit Cloud Probability / Cloud Score+ masking and a **median or percentile compositor** (not a "best single scene" pick) to fill residual gaps; Feb–Mar is materially easier.
3. **2025 is not comparable in raw scene count.** 11,207 scenes vs ~8,050 in earlier years reflects the S2C in-orbit plus the S2A extension campaign, not a change in revisit or coverage. Scene counts must never be used as an indicator of data quality or of change.
4. **Per-pixel validity still has to be measured** in the design phase (fraction of valid observations per pixel per window). Scene-level cloud statistics are a screening indicator only.

---

## 5. Data availability and limitations

Full detail: **`data_inventory.md`**. Summary of what matters most:

**Available and adequate**
- **Sentinel-2 SR Harmonised** — 10 m, full window, nominal 5-day revisit; `HARMONIZED` collection absorbs the 2022 processing-baseline offset so reflectance is internally consistent.
- **Sentinel-1 GRD** — measured at **700 / 681 / 715 / 778 / 731 / 767 scenes** for 2020–2025 over the study area, with a flat month-of-year profile (wet 33.9 %, dry 40.3 %). The feared post-2021 constellation gap did **not** leave holes here.
- **Landsat 8 + 9** — 30 m, ~8-day combined; L9 starts 2021-10-31, so 2020–mid-2021 is L8-only.
- **MODIS MOD13Q1 / MOD11A2** — 16-day NDVI/EVI and 8-day LST across the whole window (46 LST images/yr verified).
- **CHIRPS v2 daily** — verified **1981-01-01 → 2026-10-31**, complete daily counts (365/366) for every study year.
- **NASADEM / SRTM / Copernicus GLO30** — static 30 m terrain, all present.
- **GHSL built-up and population** — 100 m, 12 epochs from 1975 (2025/2030 epochs are projections, not observations).
- **ESA WorldCover** — 10 m, epochs 2020 and 2021 only.

**Material limitations**
1. **Sentinel-2 QA60 unusable 2022-01-25 → 2024-02-28** → choose Cloud Probability / Cloud Score+ now, use it for all six years.
2. **JRC Global Surface Water ends 2021-12-31** → no 2022–2025 water-change product; water must be classified in-study (or Dynamic World used as a cross-check).
3. **WorldCover has only two epochs and they used different algorithms** → cannot serve as a change product; useful only for labels/accuracy reference.
4. **CHIRPS v2 production ends after December 2026** → cite the version; a v3 baseline break lies beyond the window.
5. **MODIS Terra ends 2026-12-01** → window fully covered, no forward continuity.
6. **Landsat 7 is unusable** (ended 2024-01-19, orbit drift since 2017) → exclude.
7. **GHSL 2025 epoch is a projection** → never present it as observed population growth.
8. **Mid-window sensor transitions** (S2C, S1C) → record `SPACECRAFT_NAME` per image.

---

## 6. Earth Engine feasibility and computational risk

### 6.1 What worked
Metadata-only queries answer every feasibility question: `size()`, `aggregate_mean()`, `aggregate_histogram()`, `propertyNames()`, `bandNames()`, `distinct()` and vector geometry operations. No pixel value was ever read, no export was attempted, no classification was run.

### 6.2 Observed failure modes (and mitigations, all already applied)

| Risk | Evidence from this phase | Mitigation |
|---|---|---|
| **Over-large single `getInfo()`** | `User memory limit exceeded` twice | Split payloads to one question per call; save incrementally |
| **`filterBounds` against complex geometry** | A query using the dissolved 7-state polygon ran >31 min without returning (v2 >15 min); killed | Use the bounding-box geometry for availability counts; reserve exact-polygon filtering for the final processing (where it is done once, not repeatedly) |
| **EE quirk: property filter on a mapped `Feature.intersection`** | Reproducibly raises `Feature.intersection: Parameter 'right' ... may not be null` while `.size()`/`.toList()` on the same map succeed (bisected with probes 05a–05d) | Perform the zero-area drop client-side after `getInfo()` |
| **Two mapped collections in one `getInfo()`** | Same error | Read previously-computed values from saved artefacts instead of re-querying |
| **Deprecated assets** | GAUL 2015 is deprecated; field names changed in GAUL 2025 | Probe schema before filtering (query 00) |
| **Asset type mismatches** | JRC GSW is an `Image`, not a collection; WorldCover is a 1-image collection | Verify asset type with a single metadata probe |
| **Repeated exploratory querying** | — | Every result is persisted to JSON in `scripts/` and reused by all five deliverables; no question was asked twice for exploration |

### 6.3 Expected cost of the main study (not yet run)
- Two composites/year × 6 years × 7 states at 10 m ≈ 12 Sentinel-2 composites over ~268,000 km² — the dominant cost.
- Export by **tiles or by state**, not one monolithic raster; run classification on exported composites or in per-state chunks.
- Keep an exact-polygon `filterBounds` only where accuracy matters (final composites), and use bounding boxes for exploratory counting.

---

## 7. Recommended analytical methods

**Phase 02 (after design approval):**

1. **Compositing** — per year and per season (Jul–Sep, Feb–Mar), build Sentinel-2 composites using a cloud-free median or a quality-score weighting (Cloud Score+), with `CLOUDY_PIXEL_PERCENTAGE`-independent masking. Normalise to surface reflectance; compute NDVI/EVI.
2. **LULC classification** — a supervised classification (random forest is the pragmatic default in GEE) on the wet + dry composites together, with a legend kept deliberately small (≈7–9 classes: cropland, closed woodland, open savanna, grassland, bare/built distinction, water). Train from a hybrid of ESA WorldCover label transfer, high-confidence sample points, and reference imagery; validate with an independent accuracy assessment (confusion matrix, OA / kappa / per-class F1) held out by *spatial block*, not random split.
3. **Change detection** — post-classification comparison of 2020 vs 2025 (and annual series where cloud allows), producing a transition matrix; report **by ecological stratum** (Tier 2) as well as by state.
4. **Vegetation condition** — seasonal NDVI/EVI trajectories; separate *seasonal* from *persistent* change; test H2/H4 by adjusting for CHIRPS rainfall (e.g. NDVI anomaly vs rainfall anomaly, or a residual trend approach). Only rainfall-unexplained, multi-season persistent decline should be labelled degradation.
5. **Bare-land analysis** — quantify bare-land extent in **both** seasons and classify each bare patch as seasonal (green-up next wet season) vs persistent (≥2 consecutive years) — this is the core test of any desertification claim.
6. **SAR support** — Sentinel-1 VV/VH matched by orbit direction and season, used to distinguish bare soil from dry crop residue and to see through cloud in the wet season.
7. **Rainfall / drought** — CHIRPS seasonal totals and anomalies (SPI-like standardised anomalies where a longer baseline is wanted, using 1981–present).
8. **Water** — classify surface water for the full window (JRC GSW ends 2021), validated against JRC for the overlapping years.
9. **Human pressure** — GHSL built-up epochs + VIIRS lights as explanatory covariates for nearby LULC transitions (never as the change variable itself where the epoch is projected).

**Methods deliberately rejected:** unadjusted single-date NDVI differencing presented as "degradation"; bare-soil fraction presented as "desertification"; random-pixel accuracy splits; comparisons across unmatched seasons.

---

## 8. Potential research contributions

1. **A seasonally-controlled 2020–2025 LULC account** of ~268,000 km² of northern Nigeria — a region with far less recent, rigorous mapping than its size and sensitivity warrant.
2. **A methodological contribution on attribution:** explicitly separating *observed* land-surface change from *inferred* environmental drivers, and testing whether apparent degradation survives rainfall adjustment — directly addressing a chronic weakness in the desertification literature.
3. **An empirical test of the "bare land = desertification" assumption** in a semi-arid system where bare ground is the seasonal default.
4. **Reproducibility:** a fully logged Earth Engine workflow (every operation recorded in `gee_query_log.md`) that others can re-run.
5. **Policy relevance:** evidence for Great Green Wall implementation reporting and for Nigeria's desertification-control and land-degradation-neutrality commitments.

---

## 9. Scientific safeguards (binding on Phase 02)

- Never report a class-area change without stating the season it was measured in.
- Never use the words *desertification*, *degradation* or *recovery* for an observation that is equally consistent with seasonal variation, crop rotation, fallow cycling or rainfall deficit — without testing those alternatives.
- Always report results **by ecological stratum**; a "Sahelian" claim must come from the Sahelian stratum.
- Distinguish **observed** (measured), **attributed** (process interpretation) and **inferred** (driver hypothesis) statements in every results section — the framing is defined in `research_questions.md` §1.
- Keep a written record of what would falsify each hypothesis (H1–H5 in `research_questions.md`).

---

## 10. Next steps (gate before any classification)

1. **Review and approve this feasibility package** (this report + the four companion documents).
2. Decide the two open design questions: (a) confirm the two-tier boundary and strata definition; (b) confirm the rainfall-stratum thresholds (500/750 mm) and the CHIRPS baseline period.
3. Fix the cloud-masking method (Cloud Probability vs Cloud Score+) and the two seasonal windows (Jul–Sep, Feb–Mar).
4. Only then: build composites, sample training data, and classify.

**No LULC classification, image download, raster export or large-scale processing has been started, in line with the brief.**
