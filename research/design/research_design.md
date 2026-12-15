# Research Design — Phase 02

**Study:** Spatiotemporal Dynamics of Land Use/Land Cover, Vegetation Degradation and Environmental Change across the Nigerian Sahelian Belt (2020–2025)
**Phase:** 02 — Research design and pilot validation
**Date:** 15 December 2026
**Earth Engine project:** `dazzling-sector-517617-i1`
**Predecessor:** Phase 01 feasibility package (`research/feasibility/`), committed at `28d787f`

**Companion documents**
- `study_area_finalization.md` — boundary, rainfall and ecoregion strata, exclusions
- `lulc_classification_framework.md` — the seven-class legend and its separability assessment
- `seasonal_compositing_protocol.md` — observation windows, calendar handling, cloud masking, compositing
- `pilot_validation_report.md` — measured pilot results and the go/no-go verdict
- `research/feasibility/gee_query_log.md` — every Earth Engine operation, extended with this phase

---

## 1. What this phase had to decide

Phase 01 established technical feasibility and recommended a two-tier boundary, but left four design questions open. Phase 02 answers them with evidence, not opinion:

| Open question (Phase 01) | Answer in this phase | Evidence |
|---|---|---|
| Is the study area really "Sahelian"? | No — the extent stays the seven states, but only **7.9 %** has MAP < 500 mm; **33.0 %** is the 500–700 mm transition and **59.1 %** is Sudanian. All results are reported by stratum | `study_area_finalization.md` §3; query 10 |
| Which seasonal windows, and how is the Nov–Feb year boundary handled? | Wet 1 Jun – 30 Sep; dry 1 Nov – end Feb, **labelled by start year**, so "dry 2025" = Nov 2025 – Feb 2026 | `seasonal_compositing_protocol.md` §1 |
| Cloud Probability or Cloud Score+? | **Cloud Score+ `cs_cdf ≥ 0.60`**, applied uniformly 2020–2025. The `shadow` band cannot be used (absent for part of the archive). The original justification — that s2cloudless over-masks bright sand — was **tested and rejected**; the mask is kept on observation-depth, aerosol and uniformity grounds | `seasonal_compositing_protocol.md` §2.2.1; pilot §4 |
| Can 7 LULC classes be separated at 10 m? | Partly. **Water is strongly separable (B 4.4–14.6, F1 0.94)**; no land pair is. Weak: grass↔crop (B 0.64), dense↔open woody (0.85), built↔bare (0.91), and a new woody↔wetland confusion (0.71). Cropland — the majority class in an agricultural landscape — has F1 0.16 | `lulc_classification_framework.md` §4; pilot §5 |
| Does the design capture phenology? | **Yes, in a rainfed reference box** (wet > dry in both years at MAP 481 mm). In the floodplain pilot box the contrast changes sign between years, which is a property of that box | pilot §3.4; query 11d |
| Can water come from the standard median composite? | **No.** At the same water pixels NDVI moved +0.54 across years while land classes moved ≤ 0.07. Water needs a dedicated SWIR/MNDWI rule | `seasonal_compositing_protocol.md` §3.2; pilot §5.5 |

---

## 2. Study boundary (summary)

- **Extent:** seven states (Sokoto, Kebbi, Zamfara, Katsina, Jigawa, Yobe, Borno), FAO GAUL 2025 level 1, CC-BY-4.0, **267,583 km²**, bbox [3.4711, 10.0222, 14.6781, 13.9010]. Nothing outside the seven states; no spatial exclusions.
- **Primary strata:** rainfall from CHIRPS 2016–2025 — S1 core Sahel < 500 mm (21,081 km², 7.9 %), S2 transition 500–700 mm (88,391 km², 33.0 %), S3 Sudanian ≥ 700 mm (158,112 km², 59.1 %).
- **Secondary strata:** RESOLVE 2017 ecoregions (Sahelian Acacia 581 mm mean, West Sudanian 800 mm), used as an independent cross-check.
- **Binding wording rule:** "Sahelian" unqualified only for S1; S2 is always "Sahelian–Sudanian transition"; S3 is Sudanian.

Full detail, including the west–east disagreement between rainfall and RESOLVE and the threshold sensitivity: `study_area_finalization.md`.

---

## 3. Classification design (summary)

Seven classes: dense woody (1), open woodland/shrubland (2), grassland/herbaceous (3), agricultural land (4), bare/sparsely vegetated (5), built-up (6), water & wetlands (7).

Design choices:
- **Two-season classification** (wet + dry pair), because the woody/herbaceous and crop/grass separations live in different seasons.
- **Bare is a cover class, never a degradation finding.** Persistent bare (both seasons, multiple years) is the only observation relevant to degradation — and it is tested in Phase 3, not in the legend.
- **Reporting aggregation** is defined up front (woody = 1+2; herbaceous = 3; cropland mosaic = 4; etc.) so weak pairs never drive a headline.
- MMU 0.5 ha; regional accuracy claim, not parcel-level.
- Reference labels from WorldCover 2020 / Dynamic World / image interpretation; validation spatially blocked, image-based because of access constraints in Borno and Zamfara.

Full detail: `lulc_classification_framework.md`.

---

## 4. Seasonal and cloud-masking design (summary)

| Item | Decision |
|---|---|
| Wet window | 1 Jun – 30 Sep, label year = start year |
| Dry window | 1 Nov – end Feb, **label year = start year** (crosses into the next calendar year; "dry 2025" uses Jan–Feb 2026 imagery — stated wherever it appears) |
| Mask | Cloud Score+ `cs_cdf ≥ 0.60`, no QA60, no SCL, no scene-percentage filtering |
| Shadow | Handled through `cs_cdf`; the `shadow` band exists only for part of the archive and using it conditionally would create a mid-series method change |
| Composite | Per-band median of masked scenes |
| Water | **Not** the median composite — dedicated min-SWIR / max-MNDWI rule, JRC GSW prior to 2021 (pilot finding) |
| Validity | ≥ 3 clear observations per pixel, otherwise no-data |
| Bands | B2 B3 B4 B8 B8A B11 B12 + NDVI, NDMI, MNDWI, BSI |
| Fallback | Widen the wet window by ±15 days, or fill with S1/Landsat — never relax the validity rule silently |

Full detail, including the s2cloudless comparison design and failure handling: `seasonal_compositing_protocol.md`.

---

## 5. Pilot design and result

- **Primary box:** 33 × 33 km (**1,086 km²**) in the Hadejia river corridor — floodplain, irrigated dry-season farmland (fadama), rainfed cropland and a stabilized dune ridge — entirely within Jigawa, centre ≈ 12.6 °N 10.3 °E, measured 2016–2025 MAP **567 mm** (transition stratum, S2).
- **Why this box:** it is the only compact area in the transition stratum that contains **all seven target classes** (including permanent water and wetland, which purely rainfed areas lack), so class separability can be tested in one place. Caveats stated in the pilot report: wetland (10 %) and cropland (67 %) are over-represented, so class *proportions* are not extrapolable; and its hydrology destabilises the seasonal NDVI signal, so it validates the machinery, not the regional phenology.
- **Rainfed reference box:** 482 km² at MAP 481 mm in northern Yobe, water and wetland masked out, added because the floodplain box cannot answer the phenology question. Wet NDVI exceeds dry in both years there.
- **Years:** 2020 and 2025 only, as required. **Composites:** dry 2020, wet 2020, dry 2025, wet 2025.
- **Tests:** valid-pixel coverage; cloud/shadow contamination (CS+ vs s2cloudless); seasonal image quality; spectral separability; temporal stability of the class means. No classifier was trained.

**Measures that matter:** 21–44 clear observations per pixel in every window; 100 % of both boxes met the ≥ 3-observation rule; no visible cloud or haze residue in eight previews; water F1 0.94; cropland F1 0.16; grass↔crop the weakest pair (B 0.64).

Full results, the rejected over-masking hypothesis, the water-compositing failure and the go/no-go verdict: `pilot_validation_report.md`.

---

## 6. Analysis plan for Phase 3 (proposed, not started)

1. **Composites:** 6 years × 2 seasons, per state (or per 1° tile), median + validity mask, Cloud Score+.
2. **Water:** separate rule (min SWIR / max MNDWI / MNDWI>0 frequency) on the same masked collection; JRC GSW as prior to 2021.
3. **Training data:** stratified samples per stratum and class, from image interpretation + WorldCover cores + Dynamic World high-confidence; spatially blocked. **WorldCover alone is not adequate truth for cropland (F1 0.16) or built-up (0.43).**
4. **Classifier:** random forest (or gradient boosting) on the seasonal stack; per-stratum models if class priors differ strongly.
5. **Accuracy:** independent spatial blocks; confusion matrix, OA, per-class F1, per stratum; report the weak pairs (grass/crop, dense/open woody, built/bare, woody/wetland) as measured, not as assumed.
6. **Change:** post-classification transition matrix 2020 → 2025 (and annual where clouds allow), by stratum; report class-area change with season stated, and carry sampling depth as a covariate (2020 has ~60 % of 2025's clear observations).
7. **Degradation test (not a class):** persistent bare / vegetation decline that survives rainfall adjustment (CHIRPS) and is not explained by a land-cover transition. Only then use the word degradation. Bare area alone is explicitly not a degradation metric — the pilot shows bare is spectrally confused with senescent grass and earthen settlements.
8. **Settlement:** built-up change at cluster scale; texture and GHSL prior; VIIRS lights as corroboration only.

---

## 7. Risks and mitigations

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Grass ↔ crop confusion drives false "agricultural expansion" | **Confirmed (B 0.64, crop F1 0.16)** | High | Reporting aggregation; multi-year evidence; field geometry features; per-stratum accuracy; never report crop area change at class level |
| Dense ↔ open woody confusion | **Confirmed (B 0.85)** | Medium | Merge to "woody cover" for change statements; report the split only as experimental |
| Built ↔ bare confusion (earthen settlements) | **Confirmed (B 0.91, bare F1 0.20)** | High | Texture + GHSL prior + cluster-scale logic; no pixel-level settlement claims |
| Woody ↔ wetland confusion in the floodplain | **Confirmed (B 0.71)** | Medium | No interpretation of woody change inside floodplains |
| Water lost to median compositing | **Confirmed (+0.54 NDVI drift)** | High | Dedicated SWIR/MNDWI rule; JRC prior to 2021 |
| Wet-season cloud gaps in 2023 | Medium | Medium | Median compositor + ≥3 obs rule; S1/Landsat fallback; per-pixel validity map published |
| Harmattan haze in the dry window | Medium | Medium | Cloud Score+ `aerosol` + blue/red haze diagnostic; visual checks; **pilot found no haze leakage** |
| Unequal sampling depth 2020 vs 2025 | **Confirmed (27 vs 44 obs/pixel)** | Medium | Carry depth as covariate; flag marginal 2020 pixels |
| Access limits ground truth (Borno, Zamfara) | High | High | Image-based validation; state the limitation; no over-claiming of accuracy |
| CHIRPS end-of-v2 / baseline change | Low | Medium | Cite version; 1991–2020 sensitivity on a coarse grid before publication |
| GHSL 2025 projection treated as observation | Medium | Medium | Explicit labelling; never used as the change variable |
| Study window too short for "trend" claims | Certain | High | Frame as change over 2020–2025, not long-term trend |

---

## 8. Governance of computation

- Every Earth Engine call is logged in `gee_query_log.md`, including failures and the fix applied.
- Artefacts are JSON metadata (no imagery) and PNG previews (no analysis rasters); no exports were run.
- Queries are resumable: completed questions are skipped on re-run, so a crash costs only the in-flight question. A window-spec hash prevents results from different window definitions being mixed after a correction.
- Pilot work is confined to two small boxes (1,086 km² and 482 km²); no study-area 10 m reduction was performed in this phase.
- Phase 02 total: 30 successful `getInfo()` calls, of which 15 were repeats forced by three documented failures and one window-length bug.

---

## 9. Approval gates

Phase 3 must not start until the following are approved:

1. The boundary and strata definition (`study_area_finalization.md` §6).
2. The seven-class legend and its reporting aggregation (`lulc_classification_framework.md` §4, §9).
3. The dry-season label convention and the Cloud Score+ mask on their revised justifications (`seasonal_compositing_protocol.md` §7).
4. The dedicated water rule (`seasonal_compositing_protocol.md` §3.2).
5. The pilot verdict and the modifications it implies (`pilot_validation_report.md` §7).
