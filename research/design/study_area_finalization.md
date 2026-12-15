# Study Area Finalization

**Study:** Spatiotemporal Dynamics of Land Use/Land Cover, Vegetation Degradation and Environmental Change across the Nigerian Sahelian Belt (2020–2025)
**Phase:** 02 — Research design and pilot validation
**Date:** 15 December 2026
**Supersedes:** the deferred rainfall stratum in `research/feasibility/study_area_assessment.md` §4

---

## 1. What is being finalized

Phase 01 recommended a two-tier boundary (seven states as reporting units, ecological strata reported separately) but deliberately deferred the **rainfall stratum** because a CHIRPS climatology reduction was outside its computational rules. This document supplies that stratum, reconciles it with the RESOLVE ecoregions, and fixes the study boundary and strata for the whole project.

**Result in one line:** the seven states remain the analysis extent (267,583 km²), but only **21,081 km² (7.9 %)** has a 2016–2025 mean annual rainfall below 500 mm; **88,391 km² (33.0 %)** is the 500–700 mm Sahel–Sudan transition, and **158,112 km² (59.1 %)** is Sudanian (> 700 mm).

---

## 2. Authoritative boundary source (unchanged)

| Item | Value |
|---|---|
| Administrative boundary | **FAO GAUL 2025, level 1** — `FAO/GAUL/2025/level1` (Earth Engine) |
| Licence | **CC-BY-4.0** (FAO/UN; attribution required) |
| Citation | FAO 2025, *Global Administrative Unit Layers (GAUL)*; technical guidelines doi:10.4060/cd4262en |
| Unit of analysis | Nigeria (`ISO3_CODE = NGA`), ADM1 units: Sokoto, Kebbi, Zamfara, Katsina, Jigawa, Yobe, Borno |
| Extent | 267,583 km²; bounding box [3.4711, 10.0222, 14.6781, 13.9010] |
| Verification | Query 01 (Phase 01): all seven states matched exactly; areas and bounding boxes stored in `scripts/_study_area_spec.json` |
| Stability over 2020–2025 | No ADM1 boundary changes known in northern Nigeria; a single 2025-vintage boundary is used for all years |

No clipping, simplification or manual editing of the GAUL geometry was applied. The dissolved 7-state geometry is the processing extent; smaller boxes (bounding box, pilot box) are used **only** as computational filters where stated, never as area accounting.

---

## 3. Rainfall climatology (new, measured)

**Source:** `UCSB-CHG/CHIRPS/DAILY` (CHIRPS v2, 0.05° ≈ 5.6 km, daily). Licence: open, cite Funk et al. 2015, doi:10.1038/sdata.2015.66.
**Baseline:** 2016–2025 annual totals (10 complete years), mean annual precipitation (MAP).
**Query:** `10_rainfall_strata.py`; values in `scripts/_rainfall_strata.json`.

### 3.1 Distribution over the seven states

| Statistic | MAP (mm/yr) |
|---|---|
| Minimum | 269 |
| 5th percentile | 461 |
| 25th percentile | 612 |
| Median | 740 |
| **Mean** | **760** |
| 75th percentile | 907 |
| 95th percentile | 1,076 |
| Maximum | 1,464 |

The distribution is wide: the seven states span the full Sahel–Sudan–northern Guinea gradient, from ~270 mm at the Lake Chad edge to >1,400 mm in southern Kebbi/Borno.

### 3.2 Areas under candidate thresholds

| Threshold | Area below (km²) | Share of 267,583 km² |
|---|---|---|
| < 400 mm | 5,787 | 2.2 % |
| **< 500 mm** | **21,081** | **7.9 %** |
| < 600 mm | 59,802 | 22.3 % |
| **< 700 mm** | **109,471** | **40.9 %** |
| < 750 mm | 137,545 | 51.4 % |
| < 800 mm | 156,283 | 58.4 % |

### 3.3 Adopted strata (500 / 700 mm)

| Stratum | Definition | Area | Share | Interpretation |
|---|---|---|---|---|
| **S1 — Core Sahel** | MAP < 500 mm | 21,081 km² | 7.9 % | The genuinely Sahelian part: northern Borno, northern Yobe, Lake Chad margin, small northern Sokoto fringe |
| **S2 — Sahel–Sudan transition** | 500 ≤ MAP < 700 mm | 88,391 km² | 33.0 % | The ecotone the study is really about: most of Sokoto, Jigawa, southern Yobe, northern Borno, northern Katsina |
| **S3 — Sudanian** | MAP ≥ 700 mm | 158,112 km² | 59.1 % | Southern Kebbi, Zamfara, Katsina, Borno; the majority of the seven states |

Justification for the thresholds:
- **500 mm** is a conservative lower bound of the core Sahel in Nigeria (the Sahel is conventionally 200–600 mm; the 400–600 mm band is the Nigerian Sahel proper). Using 500 rather than 600 avoids labelling the Sokoto/Jigawa plains "Sahelian core" when they receive 600–700 mm.
- **700 mm** is the northern limit of the Sudanian zone in most West African classifications and matches the observed forest–savanna transition in the data; the RESOLVE Sudanian polygon averages 800 mm, so 700 mm is a permissive (southern-biased) boundary that keeps the transition zone explicit.
- The 600/800 alternative is reported in §5 as a sensitivity test, not as the primary definition.

### 3.4 Per-state structure

| State | Total (km²) | MAP (mm) | < 500 km² | 500–700 km² | > 700 km² | Share in transition |
|---|---|---|---|---|---|---|
| Sokoto | 32,335 | 651 | 564 | 22,500 | 9,271 | 69.6 % |
| Kebbi | 36,146 | 931 | 0 | 5,985 | 30,161 | 16.6 % |
| Zamfara | 33,765 | 906 | 0 | 2,597 | 31,168 | 7.7 % |
| Katsina | 23,981 | 819 | 0 | 4,226 | 19,755 | 17.6 % |
| Jigawa | 23,512 | 690 | 104 | 14,537 | 8,871 | 61.8 % |
| Yobe | 44,959 | 631 | 9,966 | 18,104 | 16,889 | 40.3 % |
| Borno | 72,885 | 739 | 10,452 | 20,560 | 41,873 | 28.2 % |
| **Total** | **267,583** | **760** | **21,085** | **88,509** | **157,989** | **33.1 %** |

State totals are the GAUL 2025 geodesic areas from Phase 01; the three stratum columns are the 1 km area accounting. **Note:** summing the strata state by state gives 88,509 km² in the transition band, while a single reduction over the dissolved union gives 88,390 km². The 0.1 % difference is pixel-centre rounding along state borders, not a data discrepancy; §3.2 and §3.3 quote the union figures, this table quotes the state-by-state figures, and no conclusion depends on the difference. Figure: `figures/fig_strata_by_state.png`.

**Reading:** the Sahelian core is not a northern strip across all seven states — it is concentrated in **Borno + Yobe (20,418 km² of the 21,085 km², i.e. 97 %)**, on the Lake Chad side. Sokoto, the state most often associated with "the Sahel" in Nigerian usage, is 70 % transition and only 1.7 % core; Kebbi, Zamfara and Katsina have **no** core Sahel at all. This is the same east–west asymmetry that the RESOLVE ecoregions showed in Phase 01.

### 3.5 Cross-check against RESOLVE ecoregions

Mean MAP inside the RESOLVE polygons (2016–2025 CHIRPS):

| RESOLVE ecoregion | Area (km²) | Mean MAP (mm) |
|---|---|---|
| Sahelian Acacia savanna | 36,449 | **581** |
| West Sudanian savanna | 223,632 | **800** |

The two independent classifications are **consistent in the aggregate** (Sahelian polygon is ~220 mm drier than the Sudanian one) but **disagree in the west**: RESOLVE maps the Sokoto/Jigawa plains as West Sudanian even though they receive 600–700 mm, and it excludes the northern Sokoto fringe (500–650 mm) from the Sahelian polygon. Possible reasons: RESOLVE ecoregions are biogeographic units (species assemblages, delineated from vegetation and expert mapping), not isohyet maps, and their Sahelian polygon appears anchored to the Lake Chad/Acacia zone rather than to rainfall alone.

**Resolution adopted:** the two stratifications are both retained and reported side by side.

- **Primary analysis stratum = rainfall (S1/S2/S3)** — climate-driven, reproducible, and directly relevant to a rainfall-sensitive degradation study.
- **Secondary stratum = RESOLVE ecoregion** — biogeographic, used to check that conclusions are not artefacts of one zonation, and to keep continuity with Phase 01.
- Where they disagree (mainly the western transition), results are reported for both and the difference is stated; no single "Sahelian" label is attached to a disagreement area.

---

## 4. Final boundary definition

### 4.1 Extent

**Included (spatial):** all of Sokoto, Kebbi, Zamfara, Katsina, Jigawa, Yobe and Borno as defined by FAO GAUL 2025 level 1 — **267,583 km²**.

**Excluded (spatial):** none of the seven states is excluded. Areas outside the seven states (Niger Republic to the north, Benin to the west, Cameroon/Chad to the east, and the other Nigerian states to the south) are outside the analysis extent; no buffer is applied.

**Excluded from analysis (data, not space):**
- Lake Chad surface outside Nigerian territory — outside GAUL NGA.
- Landsat 7 (orbit drift; mission ended 2024) — not used.
- JRC Global Surface Water after 2021-12-31 — no data (used only as a pre-2022 baseline).
- ESA WorldCover after 2021 — no data (used only as labels/prior).
- GHSL 2025/2030 epochs — projections, never used as observations.

### 4.2 Strata (analysis units)

| Code | Stratum | Area | Reporting rule |
|---|---|---|---|
| S1 | Core Sahel (< 500 mm) | 21,081 km² | The only stratum in which the word "Sahelian" may be used without qualification |
| S2 | Transition (500–700 mm) | 88,391 km² | Reported as "Sahelian–Sudanian transition"; never as "Sahelian" alone |
| S3 | Sudanian (≥ 700 mm) | 158,112 km² | Reported as Sudanian; the project title's "Sahelian Belt" does not apply |
| E1 | Sahelian Acacia savanna (RESOLVE) | 36,449 km² | Secondary cross-check stratum |
| E2 | West Sudanian savanna (RESOLVE) | 223,632 km² | Secondary cross-check stratum |
| E3 | Lake Chad flooded savanna (RESOLVE) | 7,371 km² | Reported separately (wetland hydrology) |
| E4 | Mandara Plateau woodlands (RESOLVE) | 130 km² | Reported as a negligible sliver; not analysed separately |

### 4.3 The "transition-zone boundary"

The study's *analytic* boundary for the Sahel–Sudan transition is **S2 (500–700 mm)**, 33 % of the area. It is not a line: it is a band whose edges are isohyets in a decade-mean rainfall field. Any map of "the transition" must show it as a band, and any statistic computed on it must state that it is a band, not a boundary line.

### 4.4 Wording approved for the study

> "The study covers the seven northern Nigerian states of Sokoto, Kebbi, Zamfara, Katsina, Jigawa, Yobe and Borno (267,583 km²; 3.47–14.68 °E, 10.02–13.90 °N), spanning the Sahelian–Sudanian transition. Three rainfall strata are defined from CHIRPS 2016–2025 means — core Sahel (< 500 mm, 7.9 %), transition (500–700 mm, 33.0 %) and Sudanian (≥ 700 mm, 59.1 %) — and every result is reported by stratum. The RESOLVE 2017 ecoregions are used as an independent biogeographic cross-check."

---

## 5. Sensitivity and limitations

1. **Baseline choice.** 2016–2025 was a relatively wet decade in the West African Sahel (the post-1980s rainfall recovery). A 1991–2020 normal would shift the isohyets somewhat south, enlarging the apparent core Sahel. This is not quantified here because a 30-year daily CHIRPS reduction (~11,000 images) was deliberately avoided; the direction of the bias is stated and the main study should test a 1991–2020 sensitivity on a coarse grid before any headline "Sahelian share" is published.
2. **Threshold choice.** With a 600/800 split the shares become 22.3 % / 36.1 % / 41.6 % — i.e. the "core Sahel" more than doubles and the Sudanian share falls by 17 points. No conclusion may rest on a single threshold; the three-band reporting is the safeguard.
3. **CHIRPS in a gauge-sparse region.** CHIRPS blends satellite estimates with sparse gauges; absolute values in the Sahel carry uncertainty of ~10 %, and the 0.05° grid smooths local orographic and wetland effects (e.g. the Hadejia–Nguru wetland is not resolved).
4. **Decade mean vs normals.** A 10-year mean is a *recent climate*, not a climatological normal; it is appropriate for describing 2020–2025 conditions, which is what the study analyses.
5. **RESOLVE generalisation.** Ecoregion boundaries are generalised to ~1:1,000,000 and represent biodiversity patterns, not land cover. Their use here is as a cross-check only.

---

## 6. Boundary-related decisions for approval

1. Keep the seven states as the analysis extent (no clipping to the Sahel polygon).
2. Adopt rainfall strata S1/S2/S3 (500/700 mm, 2016–2025 CHIRPS) as the **primary** stratification.
3. Retain RESOLVE ecoregions as the **secondary** cross-check, reporting both where they disagree.
4. Accept that "Sahelian" claims are confined to S1 (7.9 % of the area) and that the project title's "Sahelian Belt" is interpreted as the Sahel–Sudan belt, not the core Sahel.
5. Commission a 1991–2020 rainfall sensitivity check (coarse grid) before publication of any area-share headline.
