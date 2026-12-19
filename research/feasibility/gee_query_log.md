# Earth Engine Query Log

**Project:** `dazzling-sector-517617-i1`
**Purpose:** Complete, reproducible record of every Google Earth Engine operation performed during the Phase 01 feasibility assessment.
**Date:** 13–14 December 2026
**Environment:** local Python virtual environment (`.venv`), `ee` Python API, authenticated via `ee.Initialize(project="dazzling-sector-517617-i1")`.

---

## Operating rules in force

1. No satellite imagery downloaded; no raster exports (`Export.*` never called).
2. No classifications; no pixel-level computations.
3. Metadata inspection only — `size()`, `aggregate_*()`, `propertyNames()`, `bandNames()`, `get()` of scalar properties.
4. Every `getInfo()` call is listed below, with its purpose.
5. Results reused across documents from saved JSON artefacts rather than re-queried.

## Summary of Earth Engine transactions

| # | Script | `getInfo()` calls | Status | Result artefact |
|---|--------|-------------------|--------|-----------------|
| 00 | `scripts/00_gaul_schema_probe.py` | 1 | success | (printed to console) |
| 01 | `scripts/01_boundary_check.py` | 1 | success | `scripts/_study_area_spec.json` |
| 02 | `scripts/02_optical_availability.py` (v4, then v5 resumable) | 12 total (1 + 1 in v4; 10 in v5, 1 question skipped as already saved) | complete | `scripts/_availability_optical.json` |
| 03 | `scripts/03_sar_rain_ancillary.py` | 17 (one small question each) | 14 ok / 3 failed | `scripts/_availability_sar_rain_ancillary.json` |
| 04 | `scripts/04_ancillary_fixups.py` | 1 | success | `scripts/_ancillary_probe_corrected.json` |
| 05 | `scripts/05_ecoregions.py` | 1 | success (after 2 documented corrections) | `scripts/_ecoregions_in_study_area.json` |
| 05a–05d | debug probes | 1 each (4 calls) | diagnostic only | (console) |
| 05e | `scripts/05e_postprocess.py` | 0 (local JSON only) | success | `scripts/_ecoregions_postprocessed.json` |

**Total successful `getInfo()` calls: 1 initial test (`test_gee.py`), 2 (`test_sentinel2.py`), 1 probe (00), 1 (01), 12 (02, v4+v5), 17 (03), 1 (04), 1 (05), 4 (05a–05d debug), 0 (05e local only) = 40 small calls.**
No query was repeated for exploration; failed queries were corrected once with a documented reason (see "Failed operations"). The one "repeat" in script 02 — re-running question 2 after a host restart — was a recovery of a lost answer, not a new question, and question 1 was skipped by the resume check instead of being re-queried.

---

## Operation log

### Test scripts pre-existing in the repository (before this phase)

| Call | Collection / asset | Operation | Purpose |
|------|--------------------|-----------|---------|
| `test_gee.py` ×1 | `NASA/NASADEM_HGT/001` | `image.get("system:id").getInfo()` | Confirm API authentication and asset access |
| `test_sentinel2.py` ×2 | `COPERNICUS/S2_SR_HARMONIZED` | `.filterBounds(point).filterDate(2025-01).filter(cloud<40).size().getInfo()` and first-image property dictionary | Confirm Sentinel-2 availability over northern Nigeria |

### 00 — GAUL schema probe (`00_gaul_schema_probe.py`)

- **Why:** script 01 initially filtered `FAO/GAUL/2015/level1` on `ADM0_CODE`/`ADM1_NAME` and returned 0 features; one diagnostic call was needed to learn the schema of the current asset.
- **`ee.FeatureCollection("FAO/GAUL/2025/level1")`** → `size()`, `first().propertyNames()`, `first().toDictionary()`, `filter(stringContains("ADM0_NAME","Nig")).aggregate_array("ADM0_NAME").distinct()` — 1 × `getInfo()`.
- **Finding:** GAUL 2015 is **deprecated** in the GEE catalogue and superseded by `FAO/GAUL/2025/level1`; field names changed to `GAUL0_NAME`, `GAUL1_NAME`, `GAUL0_CODE`, `GAUL1_CODE`, `ISO3_CODE`. The `ADM0_NAME` probe returned `[]` because GAUL 2025 uses the new names.
- **Consequence:** all later queries use `FAO/GAUL/2025/level1` filtered by `ISO3_CODE == "NGA"`.

### 01 — Boundary verification (`01_boundary_check.py`)

- `ee.FeatureCollection("FAO/GAUL/2025/level1")` → `.filter(eq("ISO3_CODE","NGA"))` → `.filter(inList("GAUL1_NAME", [...12 names...]))` (7 study states + 5 neighbour states used only as a filter sanity check).
- Per feature: `geometry().area().divide(1e6)` (geodesic area, metadata-level) and `geometry().bounds().coordinates()` (bounding box).
- 1 × `getInfo()` returning a single dictionary of 12 features.
- **Result:** 37 Nigerian ADM1 units in GAUL 2025; all 7 requested states matched exactly; combined area **267,583 km²**; study bbox **[3.471, 10.022, 14.678, 13.901]**.
- **Artefact:** `scripts/_study_area_spec.json`.

### 02 — Optical availability (`02_optical_availability.py`, four versions)

**v1** — all optical questions in one `getInfo()` → `User memory limit exceeded`.
**v2** — one `getInfo()` per question, but year-by-year `filterDate`/`size`/`aggregate_*` loops against the **dissolved 7-state polygon**; the first question never returned (>15 min) and the run was killed by a host restart.
**v3** — single-pass `aggregate_histogram()` (image tagged `"<year>_<cloud decile>"`, `"<year>_<month>"`) but still using the dissolved polygon; **>31 minutes on the first question**, manually killed (`Stop-Process`). Diagnosis: `filterBounds` against a many-vertex dissolved polygon is expensive when the collection holds tens of thousands of Sentinel-2 scenes.
**v4** — same questions, but the spatial filter is the study-area **bounding box** `ee.Geometry.Rectangle([3.471, 10.022, 14.678, 13.901])` (geometry from query 01), each question in its own `getInfo()`, and **the JSON artefact is rewritten after every successful call**. Q1 and Q2 returned; the host then restarted while Q3 (`.map(set month)` + `aggregate_histogram`) was in flight. Q2's answer was **lost** despite succeeding, because `ask()` wrote the file *before* the caller's `results[key] = ask(...)` assignment ran — each answer only reached disk when the *next* question flushed (Q1 survived only because Q2's flush carried it).
**v5 (current, resumable)** — three fixes: (a) `ask(key, ...)` assigns to the results dict **then** writes the file, so an answer cannot exist only in memory; (b) the script resumes from the existing JSON and **skips questions already answered** (Q1 was skipped by this check, not re-queried); (c) Q3's `.map(set month)` + `aggregate_histogram("month")` — which stalled in both v3 and v4 — was replaced by 12 `ee.Filter.calendarRange(m, m, "month")` + `size()` filters per year, i.e. 72 cheap counts in 6 `getInfo()` calls, the same pattern that works in Q1.

| # | Question | Operations (metadata only) | `getInfo()` |
|---|----------|---------------------------|-------------|
| 1 | S2 annual counts 2020–2025 | per year `filterBounds`+`filterDate`+`size()` | 1 |
| 2 | S2 cloud statistics per year | per year `aggregate_mean("CLOUDY_PIXEL_PERCENTAGE")` + `filter(lt(...,20)).size()` + `filter(lt(...,40)).size()` | 1 |
| 3 | S2 month-of-year profile | per year, 12 × `filter(ee.Filter.calendarRange(m,m,"month")).size()` (v5) | 6 |
| 4 | L8 / L9 / MOD13Q1 annual counts | per year `filterBounds`+`filterDate`+`size()` for each collection | 3 |

**Measured result (v5, complete):**

| Year | S2 | S2 <20 % cloud | S2 <40 % cloud | mean cloud | L8 | L9 | MOD13Q1 |
|---|---|---|---|---|---|---|---|
| 2020 | 8,101 | 4,205 | 4,981 | 35.7 % | 741 | — | 23 |
| 2021 | 8,032 | 4,541 | 5,321 | 31.7 % | 757 | 97 | 23 |
| 2022 | 8,005 | 3,764 | 4,659 | 38.5 % | 748 | 730 | 23 |
| 2023 | 8,028 | 3,518 | 4,564 | 40.1 % | 758 | 767 | 23 |
| 2024 | 8,123 | 3,769 | 4,634 | 39.6 % | 723 | 733 | 23 |
| 2025 | 11,207 | 5,362 | 6,652 | 37.8 % | 751 | 750 | 23 |

Month-of-year totals (scenes, 2020–2025 summed): Jan 4,069 · Feb 3,745 · Mar 4,292 · Apr 4,336 · May 4,491 · Jun 4,347 · Jul 4,444 · Aug 4,387 · Sep 4,324 · Oct 4,414 · Nov 4,169 · Dec 4,478 → wet 34.0 %, dry 40.3 %, transition 25.7 %.

**Known approximation:** the bounding box includes scenes that only clip its corners (outside the seven states), so counts are an **upper bound** on usable scenes. This is stated in the artefact, in `data_inventory.md` and in the report (§4.1).

**Command actually used:** `.venv\Scripts\python.exe research\feasibility\scripts\02_optical_availability.py *> scripts\_run02_v5.log` — exit 0, 10 `getInfo()`, 1 skip.

Earlier construction errors (client-side only, no EE cost): computed dict keys cannot be used in `ee.Feature`/`ee.Dictionary` promotion; `ee.FeatureCollection.map()` returning a `FeatureCollection` serialises differently from an `ee.List`.

**Failed attempts (documented, not repeated):**

1. *Single combined `getInfo()`* returning all optical questions at once → `HttpError 400: User memory limit exceeded.` The payload was therefore split into one small call per question. This is the only reason script 02 issues more than one `getInfo()`.
2. *First split attempt* still bundled annual counts + cloud aggregates + month histogram for Sentinel-2 in one `getInfo()` → same `User memory limit exceeded`. Split again to one call per question.
3. Earlier construction errors (client-side, no EE cost): computed dictionary keys are not allowed in `ee.Feature`/`ee.Dictionary` promotion, and `ee.FeatureCollection.map()` returning a `FeatureCollection` serialised differently from expected — replaced with `ee.List`/plain dictionaries.

### 03 — SAR, rainfall, supporting datasets (`03_sar_rain_ancillary.py`)

| Question | Operations (all metadata) | `getInfo()` | Status |
|----------|---------------------------|-------------|--------|
| Sentinel-1 GRD annual counts 2020–2025 | per year `filterBounds`+`filterDate`+`size()` | 1 | ok |
| Sentinel-1 month-of-year profile | `.map(set month)` + `aggregate_histogram("month")` | 1 | ok |
| Sentinel-1 orbit directions | `aggregate_array("orbit_properties_pass").distinct()` | 1 | ok |
| Sentinel-1 instrument modes | `aggregate_array("instrument_mode").distinct()` | 1 | ok |
| Sentinel-1 polarisations | `aggregate_array("transmitter_receiver_polarisation").distinct()` | 1 | ok |
| CHIRPS first date | `sort("system:time_start").first()` → `ee.Date(...).format("yyyy-MM-dd")` | 1 | ok |
| CHIRPS last date | `sort(desc).first()` → date format | 1 | ok |
| CHIRPS daily counts 2020–2025 | per year `filterBounds`+`filterDate`+`size()` | 1 | ok |
| WorldCover v200 epoch + count | `first().get("year")`, `size()` | 2 | 1 ok / 1 null |
| JRC GSW 1.4 count + dates | `ImageCollection(...)` load + `size()` + `first()` dates | 3 | **failed** (asset is an Image, not a collection) |
| GHSL built-surface count + epochs | `size()`, `aggregate_array("year").distinct()` | 2 | count ok, epochs `[]` |
| GHSL population epochs | `aggregate_array("year").distinct()` | 1 | `[]` |
| NASADEM id | `ee.Image("NASA/NASADEM_HGT/001").get("system:id")` | 1 | ok |
| MODIS MOD11A2 annual counts | per year `filterBounds`+`filterDate`+`size()` | 1 | ok |

### 04 — Corrected supporting-dataset probes (`04_ancillary_fixups.py`)

- **Why:** the three JRC GSW queries in script 03 failed (`JRC/GSW1_4/GlobalSurfaceWater` is a single `Image`, not an `ImageCollection`), and WorldCover/GHSL epoch years were not exposed as expected. One consolidated corrective call replaced them.
- `ee.Image("JRC/GSW1_4/GlobalSurfaceWater")` → `bandNames()`, `propertyNames()`
- `ee.ImageCollection("ESA/WorldCover/v200").first()` → `bandNames()`, `propertyNames()`, `get("classification_schema")`
- `ee.ImageCollection("JRC/GHSL/P2023A/GHS_BUILT_S").sort("system:time_start").first()` → `bandNames()`, `propertyNames()`, `ee.Date(get("system:time_start")).format("yyyy-MM-dd")`
- 1 × `getInfo()` — **success.**

**Findings:** JRC GSW = single composite image, 7 bands (`occurrence`, `change_abs`, `change_norm`, `seasonality`, `recurrence`, `transition`, `max_extent`); WorldCover v200 = single image, band `Map`; GHSL built-surface = 12 images, earliest epoch 1975-01-01 (consistent with 5-year epochs 1975–2030).

### 02 — Optical availability, version 3 (`02_optical_availability.py`, rewritten twice)

**Version 1** (all optical questions in one `getInfo`) → `User memory limit exceeded`.
**Version 2** (one `getInfo` per question, but year-by-year `filterDate`/`size`/`aggregate_*` loops) → started but never returned within 15 minutes; killed when the host restarted. Cause: dozens of separate collection scans over a complex dissolved polygon.
**Version 3 (current)** — one collection pass per sensor, tagging each image with a compact string key and reading everything from a single `aggregate_histogram()`:

| Question | Operations | `getInfo()` |
|----------|-----------|-------------|
| S2 annual counts **and** cloud deciles 2020–2025 | `.map(set "yc" = year_cloudDecile)` + `aggregate_histogram("yc")` | 1 |
| S2 month-of-year profile | `.map(set "ym" = year_month)` + `aggregate_histogram("ym")` | 1 |
| L8 / L9 / MOD13Q1 annual counts | `.map(set "yr")` + `aggregate_histogram("yr")` (one each) | 3 |

Cloud deciles give mean scene cloud cover, counts <20 % and <40 % per year without touching pixels (decile midpoints used for the mean — an approximation documented as such).

### 05 — Ecological zones (`05_ecoregions.py`) + debug probes 05a–05d

**Purpose:** which RESOLVE 2017 ecoregions occur inside the seven states, with overlap area and latitude bands.

**Final working operations (1 × `getInfo()`):**
- `ee.FeatureCollection("RESOLVE/ECOREGIONS/2017").filterBounds(region)` → 4 features
- `eco.map(...)`: per feature `f.geometry().intersection(region, 1)` once, then `.area()/1e6` and `bounds()` of **that intersection** attached as properties
- `inter.toList(inter.size())` + `inter.size()` in a single `ee.Dictionary(...).getInfo()`
- Zero-area drop and all reporting done **client-side** (plus `05e_postprocess.py`, which makes **0** EE calls).

**Debug calls made while getting there (all diagnostic, 1 `getInfo` each):**
- `05a_debug.py` — confirmed `filterBounds` returns 4 ecoregions and that a single `geometry.intersection(region, 1)` works.
- `05b_debug.py` — confirmed both `geometry.intersection` and `feature.intersection` work inside `map()` when evaluated alone.
- `05c_debug.py` — isolated the failure to the **combined** payload (two mapped collections in one `getInfo`).
- `05d_debug.py` — bisected to the exact trigger: **`filter(ee.Filter.gt("overlap_km2", 1))` on a mapped collection whose properties come from `Feature.intersection`** reproducibly raises `Feature.intersection: Parameter 'right' ... may not be null`, while the identical map evaluates fine through `.size()` and `.toList()`.

**Corrections applied:**
1. Bounds were first computed on the *whole* ecoregion (reporting its continental extent, e.g. 7.51–15.67 °N for West Sudanian savanna) → recomputed on the *intersection* geometry (correct: 10.02–13.90 °N inside the study area).
2. The saved payload originally discarded geometry before writing JSON → server-side bounds are now stored as properties so post-processing needs no second query.

---

## Failed operations and how they were resolved

| Failure | Cause | Resolution |
|---------|-------|------------|
| GAUL 2015 filter returned 0 features | Asset deprecated; renamed fields | Switched to `FAO/GAUL/2025/level1`, `ISO3_CODE`/`GAUL1_NAME` (one diagnostic call) |
| `toList(0)` → "value of 'count' must be positive" | Downstream of the 0-feature filter | Fixed by correcting the filter |
| `ComputedObject has no attribute 'get'` | Nested list access without `ee.List` cast | Cast chain to `ee.List` |
| `User memory limit exceeded` (×2) | Over-large combined `getInfo()` payload | Split into one small question per `getInfo()` |
| `Expected asset ... to be an ImageCollection, found 'Image'` (×3) | JRC GSW is a composite Image | Replaced with `ee.Image(...)` metadata probes (script 04) |
| `WorldCover ... is not an Image` | v200 is a 1-image collection | Used `.first()` |
| `Collection.toList: The value of 'count' must be positive. Got: 0` | Downstream of the GAUL 2015 field-name mismatch | Fixed by switching to GAUL 2025 fields |
| `Cannot create Feature out of a Feature and properties` | `ee.Feature(f.intersection(...), props)` — `intersection` already returns a Feature | Attach properties with `.set({...})` instead |
| `Feature.intersection: Parameter 'right' ... may not be null` (×3) | Earth Engine quirk: a **property filter** applied to a collection mapped with `Feature.intersection` fails, while `.size()` / `.toList()` on the same map succeed (bisected with probes 05a–05d) | Dropped the server-side filter; zero-area features dropped client-side after `getInfo()` |
| Two mapped collections in one `getInfo()` (×1) | Same quirk surfaced when combining ecoregion + state maps | State latitudes read from `scripts/_study_area_spec.json` instead of re-querying |
| v2 of script 02 never returned (>15 min) | Year-by-year loops × many collections against a many-vertex dissolved polygon | Killed by host restart; replaced by single-pass histograms |
| v3 of script 02 never returned (>31 min) | Same cost driver: `filterBounds` on the dissolved polygon over ~40 k Sentinel-2 scenes | Manually killed; v4 uses the study-area bounding box and saves incrementally |
| v4 of script 02 cancelled mid-Q3 | Host process restart (not an EE error); Q3 was the `.map`+`aggregate_histogram` pattern that had already stalled twice | v5 replaced Q3 with 72 `calendarRange`+`size()` counts (6 small `getInfo()`), which complete |
| v4 Q2 answer lost after a successful call | Save-ordering bug: `ask()` flushed the JSON *before* the caller assigned the answer into `results`, so each answer reached disk only on the next question's flush | v5 `ask(key, ...)` assigns then saves; resume check skips answered questions, so a crash now costs only the in-flight question |

---

## What was deliberately NOT done

- No `Export.image.*`, `Export.table.*`, `Export.video.*` calls.
- No `.sample()`, `.reduceRegion()`, `.classify()`, `.train()` or any pixel-level reduction over the study area.
- No image compositing, mosaicking, or cloud-masking applied (assessed on paper only).
- No repeated counts for the same question; all results reused from the saved JSON artefacts in `scripts/`.

## Artefacts produced

| File | Contents |
|------|----------|
| `scripts/_study_area_spec.json` | Verified 7-state boundary: codes, areas, bbox |
| `scripts/_availability_optical.json` | S2 / L8 / L9 / MOD13Q1 annual counts, S2 cloud statistics, and per-year S2 month-of-year profile (12 getInfo across v4+v5) |
| `scripts/_availability_sar_rain_ancillary.json` | S1, CHIRPS, WorldCover, GHSL, NASADEM, MOD11A2 probes |
| `scripts/_ancillary_probe_corrected.json` | Corrected band/property metadata for GSW, WorldCover, GHSL |
| `scripts/_ecoregions_in_study_area.json` | RESOLVE ecoregion overlaps, areas and intersection bounding boxes |
| `scripts/_ecoregions_postprocessed.json` | Same, with percentage shares computed locally (0 EE calls) |

---
---

# Earth Engine Query Log — Phase 02

**Phase:** 02 — Research design and pilot validation
**Date:** 15 December 2026
**Extends:** the Phase 01 log above. Same project, same authentication, extended rules.

---

## Operating rules in force for Phase 02

Phase 01 forbade pixel-level work entirely. Phase 02 must *justify* a pixel design, so the rules are relaxed in exactly two controlled ways and stay strict everywhere else:

1. **Coarse climate zonation is allowed** (query 10): CHIRPS reduction at its native 5.6 km grid plus 1 km area accounting over the seven states. No 10 m work.
2. **Pilot-box pixel work is allowed** (queries 11, 11d): two small boxes (1,086 km² and 482 km²), four seasonal composites each, stratified sampling, small reductions. Nothing outside those boxes.
3. **Still forbidden:** full-scale compositing, any seven-state 10 m reduction, any classification or `.train()`, any `Export.*`, any large raster download. Previews are 640 px `getThumbURL` PNGs, not analysis rasters.
4. Every `getInfo()` is counted and listed.
5. Artefacts are JSON; completed questions are skipped on re-run, and a window-spec hash prevents results from different window definitions being mixed.

## Summary of Phase 02 transactions

| # | Script | `getInfo()` calls | Failed calls | Status | Artefact |
|---|---|---|---|---|---|
| 10 | `10_rainfall_strata.py` (v1 → v2 resume) | 6 (4 + 2) | 0 | complete | `_rainfall_strata.json` |
| 11 | `11_pilot_validation.py` (v1 → v3) | 8 in v3, plus 8 in v2 and 7 in v1 | 3 | complete | `_pilot_validation.json` |
| 11d | `11d_rainfed_reference.py` | 1 | 0 | complete | `_rainfed_reference.json` |
| 12 | `12_local_figures.py` | 0 | 0 | complete | `figures/fig_*.png` |
| 13 | `13_separability.py` | 0 | 0 | complete | `_separability.json` |

**Total Phase 02 successful `getInfo()` calls: 30** (6 + 23 + 1), of which 15 were repeats caused by the failures documented below. No Phase 01 question was re-run.

---

## 10 — Rainfall stratification (`10_rainfall_strata.py`)

**Purpose:** supply the rainfall stratum Phase 01 deferred, and cross-check it against the RESOLVE ecoregions.

| # | Question | Operations | `getInfo()` |
|---|---|---|---|
| 1 | MAP distribution 2016–2025 | 10 annual CHIRPS sums → mean; `minMax + mean + percentile[5,25,50,75,95]` and `histogram(140,50,1450)` at 5.6 km over the 7-state union | 1 |
| 2 | Area below 400/500/600/700/750/800 mm per state | 6 `pixelArea().divide(1e6).updateMask(map.lt(t))` bands → `reduceRegions(sum, 1 km)` | 1 |
| 3 | Same, total | `reduceRegion(sum, 1 km)` over the union | 1 |
| 4 | Mean MAP per state | `reduceRegions(mean, 5.6 km)` | 1 |
| 5 | MAP inside RESOLVE Sahelian / West Sudanian polygons | `geometry.intersection(union, ErrorMargin(1000))` then `reduceRegion(mean, 5.6 km)` | 1 |

**v1 failure (client-side only, no EE cost):** all four calls succeeded and were saved, then the script died building `{state: mean}` because `FeatureCollection.getInfo()` returns `{"type","features"}`, not a list — `AttributeError: 'str' object has no attribute 'get'`. **v2** added a `feat_props()` helper and a resume check that skipped the first three questions (all server-side work preserved) and issued only questions 4 and 5.

**Result:** MAP min 268.9 / mean 759.9 / max 1,463.5 mm; `<500` 21,081 km² (7.9 %), `500–700` 88,391 km² (33.0 %), `>700` 158,112 km² (59.1 %). Ecoregion cross-check: Sahelian Acacia 581 mm, West Sudanian 800 mm.

---

## 11 — Pilot validation (`11_pilot_validation.py`)

**Purpose:** one box, four composites, mask comparison, WorldCover proportions, stratified sampling, previews.

| # | Question | Operations | `getInfo()` |
|---|---|---|---|
| A | Pilot metadata | `pilot.area(1000)`, states intersecting, CHIRPS MAP at 5.6 km, S2 scene counts per window | 1 |
| B | Four composites + coverage | per window: `.map(add_cs).map(mask_cs)`, `.median()`, indices; `count()` of clear obs; s2cloudless `probability<40` summed; 6 small `reduceRegion` at 30 m | 4 |
| C | Over-masking test | clear-obs count per WorldCover class (bare/tree/crop) for the two 2025 windows | 1 |
| D | WorldCover composition | `frequencyHistogram` at 30 m | 1 |
| E | Stratified sampling | `stratifiedSample(numPoints=200, classBand="wc")` on a 45-band stack (4 windows × 11 features + `wc`), two class groups | 2 |
| F | Previews | 8 × `getThumbURL` at 640 px (downloads, not `getInfo`) | 0 |

### Failures and fixes (in order)

| # | Failure | Cause | Fix |
|---|---|---|---|
| 1 | `HttpError 400 … Geometry.area: Unable to perform this geometry operation. Please specify a non-zero error margin` | `ee.Geometry.Rectangle.area()` requires an explicit margin | `pilot.area(1000)` |
| 2 | `Error in map(ID=20201105T…): Image.select: Band pattern 'shadow'` | Cloud Score+ exposes only `cs`/`cs_cdf` for part of the archive; the full 8-band product (with `shadow`) appears later | Mask with `cs_cdf` only. **Now a design decision, not just a fix** — using `shadow` conditionally would create a mid-series method change, the QA60 failure mode |
| 3 | `Error in map(ID=20250930T…): Image.select: Parameter 'input' is required and may not be null` | `.first()` on an empty Cloud Score+ join: some scenes have no CS+ counterpart | Inner-join on `system:index` via `filter(inList("system:index", cs_ids))`; dropped scenes counted and reported per window |
| 4 | `sample()` returned **0 points** for bare and water | `Image.sample()` does not stratify — it draws where the masked image has data, so rare classes were missed | Replaced with `stratifiedSample(classBand="wc", classPoints=200)`, issued in two class groups to keep payloads small. Result: 200 points for all 8 classes |
| 5 | A **16-month "wet 2025" window** (2025-06-01 → 2026-10-01), 292 scenes, 146 clear obs/pixel | Typo in `WINDOWS`: the end date reused 2026 instead of 2025, silently spanning two wet seasons | Corrected to 2025-10-01, plus a hard guard raising if any window exceeds 130 days, plus a window-spec hash so cached results from a different spec are discarded rather than mixed |
| 6 | v2 re-issued 6 already-answered questions | `results` was re-initialised rather than loaded, so resume checks had nothing to skip | Load the artefact and resume only when the window spec matches (v3) |

**Failure 5 is the one worth remembering.** Nothing raised, the numbers looked plausible, the mask statistics were healthy, and the preview image was believable. It surfaced only when per-class NDVI showed open water at +0.35. A window is now validated against its expected length before any query runs, and the per-class temporal-stability table is a standing check rather than a one-off.

### Measured result (v3, authoritative)

| Window | S2 scenes | With CS+ | Clear obs/pixel (CS+) | Clear obs/pixel (s2cloudless) | ≥3 obs |
|---|---|---|---|---|---|
| Dry 2020 | 46 | 46 | 27.4 | 25.2 | 100 % |
| Wet 2020 | 48 | 48 | 20.8 | 16.1 | 100 % |
| Dry 2025 | 72 | 72 | 44.0 | 37.7 | 100 % |
| Wet 2025 | 72 | 71 | 29.5 | 27.2 | 100 % |

---

## 11d — Rainfed reference box (`11d_rainfed_reference.py`)

**Purpose:** answer "does the seasonal design capture phenology" in a landscape where hydrology does not confound it. The floodplain pilot box cannot: its dry/wet NDVI contrast changes sign between years.

- Box `[11.80, 13.00, 12.00, 13.20]`, northern Yobe, 482 km², CHIRPS MAP **481 mm** (core Sahel, S1).
- One `ee.Dictionary` containing: area, MAP, WorldCover histogram, and per window the scene count plus mean NDVI over all pixels and over rainfed classes only (water/wetland masked out).
- **1 × `getInfo()`.**

**Result:** wet NDVI > dry NDVI in both years — 0.190 vs 0.171 (2020) and 0.241 vs 0.166 (2025). The seasonal signal is real and the compositing captures it. Composition: grassland 65 %, cropland 32 %, bare 2 %.

---

## 12 / 13 — Local analysis (0 EE calls)

`12_local_figures.py` draws the strata, coverage and mask-comparison figures from the JSON artefacts. `13_separability.py` computes nearest-centroid accuracy, the confusion matrix, Bhattacharyya/JM distances and per-class signatures from the sampled points, in-process. Neither touches Earth Engine.

**Methodological note found in the process:** the Jeffries–Matusita transform `√(2(1−e^−B))` saturates at √2. In the first run, 12 of 28 pairs printed 1.40–1.414, making water-vs-bare indistinguishable from water-vs-wetland. Bhattacharyya distance `B` is now reported alongside JM and is the ranking statistic used in the report.

---

## What was deliberately NOT done in Phase 02

- No `Export.image.*`, `Export.table.*`, `Export.video.*`.
- No `.classify()`, `.train()`, `.cluster()` — no model was trained, per the brief.
- No composite for 2021–2024; only 2020 and 2025, as required.
- No reduction over the seven states at 10 m — the only pixel work is inside the two small boxes.
- No re-run of any Phase 01 question: boundary, optical counts, SAR, ecoregions all read from the Phase 01 artefacts.

## Phase 02 artefacts

| File | Contents |
|---|---|
| `research/design/scripts/_rainfall_strata.json` | CHIRPS MAP distribution, threshold areas by state and total, mean MAP per state, ecoregion cross-check |
| `research/design/scripts/_pilot_validation.json` | Pilot metadata, four composite statistics, mask comparison, WorldCover histogram, 1,600 stratified samples |
| `research/design/scripts/_rainfed_reference.json` | Rainfed reference box: MAP, composition, four-window NDVI |
| `research/design/scripts/_separability.json` | Season tests, confusion matrix, per-class P/R/F1, Bhattacharyya/JM distances, per-class signatures and NDVI |
| `research/design/figures/*.png` | 8 pilot previews, strata figure, coverage figure, mask-comparison figure |

---

# Phase 03 — seasonal composites, indices, rainfall, preliminary classification

**Date:** 15 December 2026
**Scope:** generate the twelve seasonal composites and their index summaries, the CHIRPS rainfall analysis, a separate surface-water product, and a preliminary validated classification. No manuscript, no change claims, no raster exports.

## Operating rules in force for Phase 03

1. No `Export.image.*` / `Export.table.*`; every product is either a JSON summary or a PNG thumbnail fetched from `getThumbURL`.
2. Phase 02 decisions are reused, never re-derived: Cloud Score+ `cs_cdf >= 0.60`, per-band median, >= 3 clear observations, the 1 Jun–30 Sep / 1 Nov–28 Feb windows, and the rainfall strata from `_rainfall_strata.json`.
3. No Phase 01 or Phase 02 metadata is re-queried: boundary, state list, bbox and strata thresholds are read from their existing artefacts.
4. Expensive operations are piloted on one window or one state before scaling.
5. Every window is evaluated in staged requests of at most 5 aggregations (see the concurrency failure below).
6. Results are saved after every unit of work and skipped on re-run, so any interruption costs one request, not the phase.

## Summary of Phase 03 transactions

| Query | Purpose | Requests | Exports |
|---|---|---|---|
| 20 | 12 seasonal composites, 5 indices, zonal summaries | ~52 | 0 |
| 21 | CHIRPS seasonal (20 windows) + monthly (72 months) | ~53 | 0 |
| 22 | Surface-water frequency, 12 windows + JRC reference | ~38 | 0 |
| 23 | State outlines for cartography (once) | 1 | 0 |
| 24 | 16 map thumbnails | 16 HTTP | 0 |
| 25 | Charts and seasonal summary table | 0 | 0 |
| 26 | Sampling + 15 blocked-CV fold runs | ~34 | 0 |
| 27 | Accuracy tables, confusion matrices | 0 | 0 |
| 28 | Class areas, change matrix, 4 classification thumbnails | ~7 | 0 |
| 29 | Markdown tables | 0 | 0 |
| 29b | Reference composition (DW, 2 years) | 2 | 0 |
| 30 | Classification figure | 0 | 0 |

## 20 — Seasonal composites (`20_seasonal_composites.py`)

Twelve windows, each: CS+ inner join, `cs_cdf >= 0.60` mask, per-band median of seven bands, then NDVI/SAVI/EVI/BSI/MNDWI computed **from the composite**. Summaries at 1 km (states, study area) and 2 km (rainfall strata).

**Result:** 2,575–3,887 scenes per window; 13.5–42.2 clear observations per pixel; 99.7–100.0 % of pixels clearing the 3-observation rule. Full coverage table and index table in `research/analysis/seasonal_composite_metadata.md`.

**Failures and fixes (in order).**

1. `reduceRegions(...).map(strip)` with `ee.Feature(None, f.toDictionary())` returned **empty features** after the `getInfo` round trip, so `by_state` came back as `{}`. Replaced with one `reduceRegion` per state geometry; the empty payload was the only symptom, so this was caught by inspecting the saved JSON rather than by trusting the run's "ok".
2. A single 13-key payload failed **every** window with `Too many concurrent aggregations`. The pilot had passed with the same payload, so this was a project-level limit, not a code error. Windows are now evaluated in four staged requests (`_ee_batch.batched`, size ≤ 5). Cost per window rose from ~6 s to ~20 s; correctness over speed.

## 21 — Rainfall (`21_rainfall_seasonal.py`)

CHIRPS seasonal sums for 2016–2025 (wet and dry labels) and monthly totals for 2020–2025.

**Two bugs found and fixed:**

1. `ee.Dictionary({"by_state": <FeatureCollection>})` silently evaluates to an **empty feature list**, so the per-state rainfall table was `{}`. FeatureCollections are now evaluated in their own request.
2. `reduceRegions` names its output property `mean`, not the band name, so `by_state` values were `None` even once the features arrived. Read `mean`.

**Result:** wet-season totals 579.6–769.0 mm; study-area anomalies +13.8 %, −7.7 %, +5.8 %, −4.8 %, +13.8 %, +6.5 %. Dry windows contain 0.13–0.72 mm — effectively nil.

## 22 — Surface water (`22_water_extent.py`)

MNDWI > 0 counted across clear observations; `water_any` (>= 1 observation) and `water_persistent` (>= 50 % of clear observations), plus a JRC GSW reference.

**Bug found:** `ImageCollection.gt()` does not exist (operators are Image-level); the scene loop is now `.map(lambda i: i.normalizedDifference(...).gt(0))`.

**Reporting bug found:** JRC GSW masks every never-wet pixel, so the raw mean of `occurrence >= 75` is a fraction of the *ever-wet footprint*, not of the study area — it printed as "67 % of the study area is water". Area fractions are now multiplied by the valid fraction (0.50 % of the area).

**Result:** `water_persistent` 0.30–0.75 % brackets the JRC reference (0.33 %); `water_any` 0.70–4.09 % is seasonally inundated surface, not open water.

## 23 / 24 — Cartography (1 request + thumbnails)

State outlines fetched once, simplified to 500 m, stored as `_state_boundaries.geojson` (100 KB). Map thumbnails are requested at EPSG:4326 so they can be laid out in true lon/lat and overlaid with those outlines. Compositing functions are **imported from `20_seasonal_composites.py`**, so a map cannot disagree with the table beside it.

**Four failures, all on the thumbnail endpoint, all with the same root cause — evaluating a 12-window composite graph over 267,583 km²:**

1. `1500×520` at 10 m: `User memory limit exceeded` (400).
2. `1800×623`: same. `1400×485`: `503 Earth Engine memory capacity exceeded`.
3. `1100×381` **without** an explicit grid: succeeds (723 KB).
4. Adding `.reproject(crs="EPSG:4326", scale=250)` to make it cheaper **made it fail**: asking for an explicit grid forces evaluation of the whole median graph at that grid. Passing only `dimensions` lets Earth Engine derive a resolution from the output size and stay inside the limit. The reproject was removed.

The endpoint also returns transient `502 Bad Gateway` / `503` on requests that later succeed, so `thumb()` retries four times with backoff and fails fast on `400` (a real memory ceiling does not improve with retry). `WIDTH_PX` is 1100.

**Two more lessons, both cost several hours across re-runs:**

* **A failed tile must not abort a 16-panel run.** `thumb()` now returns `None`, the panel is drawn as an annotated blank, and every failure is listed in `data/_maps_status.json`. Nothing is silently dropped, and a re-run requests only what is absent.
* **`ee.data.setDeadline()` takes milliseconds, not seconds.** Passing `240` produced `read timeout=0.24` and every call failed instantly. The value finally used is `setDeadline(900000)`: 300 s was long enough for the composite tiles but too short for the classification thumbnails, because `getThumbId` blocks until the sub-region has been computed and those need five minutes or more. This matters because several whole-area requests had been *hanging* rather than failing; with a deadline they raise and the retry logic can act.
* **A failed tile must not abort a 16-panel run or a 6-panel run.** `thumb()` returns `None`, the panel is drawn as an annotated blank, and every failure is listed in `data/_maps_status.json` together with any tile that had to be rendered at a reduced size — measured from the PNGs on disk, so a tile cached from an earlier run is described accurately too. Nothing is silently dropped, and a re-run requests only what is absent.
* The two dry-season BSI tiles failed at 1100 px (one hard `400`, one timeout) and render at 700 px through the built-in fallback. Only the display size changed.

## 26 — Classification and blocked validation (`26_classification.py`)

**Two failures worth recording, both silent-wrongness traps:**

1. `stratifiedSample` at 10 m over a state makes Earth Engine evaluate the annual Dynamic World mode at full resolution over the whole region; the request timed out twice. Sampling is now two steps: locations at 100 m, features at 10 m via `sampleRegions`.
2. **Dynamic World label codes follow the EE band order** (`water, trees, grass, flooded_vegetation, crops, shrub_and_scrub, built, bare, snow_and_ice`), i.e. **6 = built and 7 = bare**. The documentation order used first had bare masked out and built mapped to bare: the sample table contained no bare points and no built points at all, which would have silently deleted the exact comparison the query exists for. Verified against `bandNames()` and a histogram over Yobe before proceeding. The mask that removes snow was also still dropping label 7, i.e. all bare ground.

A third bug: the cached-results guard compared `prev["method"] == METHOD`, but JSON turns the integer keys of the DW mapping into strings, so every re-run would have discarded the saved work. Comparison is now through `json.dumps(..., sort_keys=True)`.

**Method:** 13 features (wet and dry index pairs, wet−dry differences, dry-BSI 3×3 texture, GHSL built surface 2020); 250 sample points per class from the DW annual mode; 5-fold **spatially blocked** CV (0.5° blocks); Random Forest (100 trees, min leaf 3). The spectral-only feature set is validated separately so the effect of texture + GHSL is measured, not claimed.

**Result:** 2025 OA 0.625, kappa 0.563 (spectral-only 0.532 / 0.454). Built-up F1 rises 0.49 → 0.90; bare 0.49 → 0.59; cropland remains the weakest class at 0.36. Below the 80 % target, therefore no change claim is made anywhere.

## 27 — Accuracy tables (`27_classification_results.py`, 0 EE calls)

**A label-shift bug that produced a plausible-looking but wrong table.** Earth Engine returns the fold confusion matrices as **8 × 8, ordered 0…7**, although no sample carries class 0 and the legend is 1…7. The spare row and column are empty. Reading them as 1…7 shifted every class by one, which reported `dense_woody` as having zero samples and 0.00 F1 — a result that looks like a legitimate class failure. The pooled function now verifies that row 0 and column 0 are empty before stripping them, and refuses to guess otherwise.

Rows are reference and columns are mapped, as confirmed against the per-class precision/recall.

## 28 — Preliminary class areas (`28_classification_map.py`)

RF trained on all 1,750 points per year, applied to the 13-band stack, areas and apparent 2020→2025 transitions, plus map thumbnails.

Four corrections during the run:

1. **The change matrix at 100 m times out.** Two joint classifications over the whole area exceed the computation limit; it is now 250 m, and the resolution is stated wherever the matrix appears. The matrix is evidence of classifier instability, so the coarser grid costs nothing that matters.
2. **A whole-area classification thumbnail cannot be rendered** at any resolution, because the 10 m texture term has to be evaluated across the full graph. Two sub-region views (Yobe, Katsina) are rendered instead; class areas are server-side and unaffected.
3. **The applied model originally used 150 trees while validation used 100.** A map produced by a different model than the one whose accuracy is quoted is not covered by that accuracy, so the applied model is now 100 trees and the cache is invalidated when the RF parameters change.
4. **The whole-area reduction of the classified image stalls.** It returns neither a result nor an error, at 100 m and at 250 m, repeatedly, and only for some year-and-model combinations — one year would complete and the next would not. Materialising 13 bands over 267,000 km² in a single `reduceRegion` is simply too large a request. Areas are now reduced **one state at a time and summed** (`class_area_by_state`): seven smaller requests, each of which completes in 10–60 s, with the per-state totals stored. As a side effect this produces a per-state class-area breakdown that the phase did not otherwise have.

Because the per-state path and the single-union path count grid-cell edges slightly differently (274,380 vs 274,301 km²), **all classification accounting is now on the same basis**: 250 m, summed over the seven state geometries. The Dynamic World reference composition in query 29b is computed the same way, so the ratio columns compare like with like.

A fifth, non-EE failure: the four sub-region classification thumbnails kept dying on `read operation timed out` / `Remote end closed connection`. Nothing was wrong with the request — each thumbnail recomputes the classification over its sub-region and takes minutes, and the first version had a 300 s socket timeout and no retry. They now retry four times at 600 s and, if the endpoint still refuses, step down to 0.75 then 0.55 of the output size (the same policy as query 24). The class areas never depended on this; the tiles are only the figure.

## 29b — Reference composition (`29b_reference_composition.py`)

The same-area Dynamic World composition in the project's classes, on the same 250 m grid, reduced state by state. This exists to quantify two distortions that would otherwise be invisible: the balanced-training prior (built-up maps to 2.4–2.6× its reference share, open woodland to 0.70–0.81×) and the reference's own instability (DW bare falls 71,428 → 37,346 km² between the epochs). The second is why the apparent cropland increase (+22,113 km²) can coexist with a reference cropland decrease (−7,474 km²) — opposite signs from the same labels.

A first version cached its result under the year alone, so changing the grid silently reused the 100 m numbers. The cache key now includes `scale_m`.

## 29 / 30 — Tables and figures (0 EE calls)

`29_tables.py` emits `data/_tables.md`; `30_classification_figure.py` composes the two sub-region views into `fig_classification_views.png`. Neither touches Earth Engine.

## What was deliberately NOT done in Phase 03

- No raster export of any composite, classification or change layer.
- No 10 m wall-to-wall accounting: composites are summarised at 1–2 km, classifications at 250 m.
- No change detection, no trend test, no attribution. Six years, one sub-80 % classifier and a rainfall-confounded signal do not support either.
- No re-query of Phase 01/02 metadata; no second look at the s2cloudless hypothesis.
- No MSAVI (SAVI with L = 0.5 was the Phase 02 decision), no SAR, no manuscript.

## Phase 03 artefacts

| File | Contents |
|---|---|
| `research/analysis/data/_seasonal_composites.json` | 12 windows: scene counts, observation depth, coverage, 5 indices overall / by state / by stratum |
| `research/analysis/data/_rainfall_seasonal.json` | 20 seasonal totals + 72 monthly totals, by state; derived anomalies and z-scores |
| `research/analysis/data/_water_extent.json` | 12 windows of water frequency, JRC reference with area fractions |
| `research/analysis/data/_seasonal_summary.json` | wet/dry contrast and wet-season NDVI slopes by stratum |
| `research/analysis/data/_classification.json` | 3,500 sample rows, 15 fold confusion matrices, feature sets |
| `research/analysis/data/_classification_summary.json` | pooled accuracy, per-class P/R/F1, feature-set comparison |
| `research/analysis/data/_classification_maps.json` | class areas, apparent transitions, thumbnails |
| `research/analysis/data/_state_boundaries.geojson` | 7 simplified state outlines |
| `research/analysis/figures/*.png` | 16 figures: 9 charts, 6 map figures, 1 classification view |
| `research/analysis/seasonal_composite_metadata.md` | the consolidated metadata document |
| `research/analysis/phase03_results_report.md` | the Phase 03 results report |


## Phase 04 - four classes, probability sampling, change and water

Phase 04 reused the Phase 03 caches wherever possible and limited new Earth Engine work to the four-class validation, the probability sample, the strict-mask test, the condition-change composites and the drainage/water layers.

## 40 / 46 / 47 - Does collapsing the seven classes work? (`40_fourclass_cv.py`, `46_aggregation.py`, `47_sub4_cv.py`)

The Phase 03 sample rows are re-used; no new sampling. Three scores are compared on the same blocked folds: the 7-class model scored as 7 classes, the same predictions collapsed through `SEVEN_TO4`, and a RF retrained on 4 classes. The collapse raises OA from 0.626/0.625 to 0.801/0.818. Retraining does not beat it (0.787/0.812 at 400/class; 0.821/0.822 subtype-balanced, at the cost of bare recall falling to 0.50-0.54). Decision: the mapped product is the collapsed 7-class model. `t_aggregation.md`.

## 41 - Four-class maps (`41_fourclass_maps.py`)

Areas and transitions are read from the Phase 03 `_classification_maps.json` and collapsed, then checked against a fresh 2020 per-state count (agreement 0.2 km2; local check 0.0). The 2025 Borno fresh reduction stalled for over 15 minutes and the cache was adopted; that is recorded in `_fourclass_maps.json`. Full-area tiles are three by two at 760 px, stitched locally, with a 532 px fallback upsampled NEAREST and recorded in `tiles_resampled`. Decode quality: 0.012 % off-palette (2020), 0.0 % (2025).

## 42 - Probability sample (`42_probability_sample.py`)

Strata are state x map class (28), 110 points per stratum, seed 2024, reference read at 10 m. A single all-state `sampleRegions` at 10 m hung for over 10 minutes; the sample is drawn **state by state**, so a stall costs one state. 3,079 points survive in each year; zero fall within 100 m of a training point. The 2025 Borno state read was the slow one and completed on a later attempt. A first version printed overall accuracy as an area because the weighted correct count was not divided by A; the estimator was corrected before the stored estimates were finalised.

## 44 / 44b / 44c - Harmattan (`44_harmattan.py`, `44b_aerosol.py`, `44c_union_zonal.py`)

Only dry2020 and dry2025 are rebuilt, at cs_cdf 0.80 as well as the adopted 0.60. A first pass reduced the study-area row over the bounding rectangle; 44c recomputed it over the seven-state union and kept the rectangle row as `bbox_mean`. After the correction the values match the Phase 03 cache exactly (0.2444 / 0.2512 NDVI). 44b reads Sentinel-5P AER_AI for the two windows and for November-February.

## 48 / 48b - Condition change (`48_condition_change.py`, `48b_union_zonal.py`)

Four whole-area change images (dry/wet NDVI/EVI) and a +/-0.02 persistence screen. Whole-area 1200 px renders sat on the server for over 15 minutes; the renderer now uses six 760 px tiles with explicit `urlopen(timeout=240)`. The persistence tiles timed out on every attempt and the numeric screen was completed without them. The first study-area means were over the bounding rectangle; 48b recomputed them over the state union (dry NDVI +0.0019 -> +0.0068, wet +0.0168 -> +0.0352) and kept `bbox_mean`.

## 49 - Drainage and water (`49_drainage_water.py`)

`WWF/HydroRIVERS/HYDRO_RIVERS_v10` is not resolvable in this project (`Collection.loadTable: asset not found`). The same reach network is served as `WWF/HydroSHEDS/v1/FreeFlowingRivers` and is used instead; 24,233 features. JRC GSW occurrence is reduced as area fractions at 250 m. The base map was re-rendered at 1600 px with minor channels in light grey and major channels in red after the first version was too noisy to read.

## 45 / 50 / 51 / 52 - Local products (0 EE calls)

`45_change_assessment.py` combines the design-based areas, transitions, rainfall context and 25 km hotspot blocks; the first hotspot pass counted pixels outside the states and was corrected with a raster state mask. `50_figures.py` and `51_tables.py` are local. `52_transition_evidence.py` reads NDVI/BSI at the 3,079 probability points from the Phase 03 composites; the first version rebuilt the composite for every group and was changed to cache the four composites.

## What was deliberately NOT done in Phase 04

- No wall-to-wall 10 m export; the probability sample is point-referenced at 10 m.
- No reflectance-based dust screen (it would delete bare ground).
- No regeneration of all twelve Phase 03 composites.
- No independent ground reference: every accuracy and area number is agreement with Dynamic World.
- No manuscript.


# Phase 05 - independent reference, product comparison and disagreement

Phase 05 reuses the Phase 04 sample, maps, caches and composites. New Earth
Engine work was restricted to (a) the WC 2020 label read on the existing
sample, (b) Sentinel-2 / Landsat context chips for the review, adjudication and
case-study sets, and (c) rendering the DW/WC display-grid rasters. No rainfall
query, no spectral-index time series, no RF retraining, no new composites.

## Operating rules in force for Phase 05

1. Esri World Imagery Wayback tiles are fetched over HTTPS from Esri's public
   tile service, not through Earth Engine; tiles are cached only in
   `C:/Users/louis/AppData/Local/Temp/opencode/phase05/chips/{2020,2025}/`
   and are never committed, never redistributed, and never used as labels.
2. Attribution: "imagery (c) Esri, Maxar, Earthstar Geographics and
   contributors"; the Wayback metadata layer supplies `SRC_DATE`, `SRC_RES`,
   `SRC_DESC` per point. Recorded per point in
   `research/phase05/data/_evidence_metadata.json` and in `data/_run51.log`.
3. RF, DW and WC classes are never shown on an interpretation sheet and are
   never used as labels.
4. No `Export.*` call. Chips are small RGB thumbnails (192 px / 144 px).
5. Results are read back from local JSON/CSV artefacts rather than re-queried.

## Summary of Phase 05 transactions

| # | Script | EE? | What it did | Result artefact |
|---|---|---|---|---|
| 50 | `50_reference_sample.py` | no | two-phase subsample, 16/stratum x 28 x 2 yr, seed 2026; blind manifest off-repo | `data/_reference_sample.json` |
| 51 | `51_acquire_evidence.py` | yes (S2) | 896 Esri Wayback HR chips + metadata (HTTPS, not EE) and 896 Sentinel-2 wet true-colour chips | `data/_evidence_metadata.json`, `data/_run51.log` |
| 52 | `52_contact_sheets.py` | no | 100 blind 3x3 pass-1 contact sheets | `sheets/pass1/*.png` (not committed) |
| 52b | `52b_review_sheets.py` | yes (context) | review sheets; on-demand S2 dry + Landsat 8/9 wet chips for the 168-point review set | `data/interpretation/review/*.json` |
| 52c | `52c_adjudication_sheets.py` | no | 17 adjudication sheets for the 63 pass1/review disagreements | `data/interpretation/qc/*.json` |
| 53 | `53_reference_labels.py` | no | compile pass1/review/adjudication into final labels | `data/_reference_labels.json`, `labels/reference_labels.csv` |
| 54 | `54_accuracy.py` | no | design-weighted confusion, OA/kappa/UA/PA/F1, areas, 2,000 bootstrap | `data/_accuracy.json`, `accuracy/*.csv`, `confusion/*.csv` |
| 55a | `55a_wc2020_labels.py` | yes | WC 2020 labels on the existing 3,079-point sample; verified only `v100` (2020) and `v200` (2021) exist - no WC 2025 | `data/_product_comparison.json` inputs |
| 55 | `55_product_comparison.py` | no | pairwise product agreement, design-based product areas, product-vs-reference metrics | `data/_product_comparison.json`, `comparison/*.csv` |
| 56 | `56_product_maps.py` | yes (renders) | DW2020/DW2025/WC2020/WC2021 rasters on the Phase 04 display grid (3x2 tiles, ~380 s) | `data/_product_rasters.npz` |
| 57 | `57_disagreement.py` | no | full-area pixel agreement, 0.25-deg hotspots, Spearman vs RF bare->veg | `data/_disagreement.json`, `disagreement/*.csv` |
| 58 | `58_tables_figures.py` | no | six Markdown tables and all main figures | `tables/t_*.md`, `figures/fig_*.png` |
| 59 | `59_case_studies.py` | no | five case-study figures + location map from cached chips | `figures/fig_case_*.png`, `data/_case_study_selection.json` |

## Notes on the EE-touching operations

- **51 - evidence chips.** One Sentinel-2 L2A SR Harmonized wet-season median
  (1 Jun - 1 Oct of the map year, Cloud Score+ >= 0.60) per point-year, 144 px
  over 0.016 deg; plus dry-season S2 and Landsat 8/9 C2 L2 wet chips only for
  the review/adjudication/case-study points (fetched by `52b.ensure_chips`).
  All 896 wet chips have valid fraction 1.0. HR chips come from Esri's Wayback
  tile service over HTTPS with `urlopen` timeouts; two 2020 tiles were missing
  (`tile_missing`) and two more were blank at the cross - those points are
  recorded unobservable, not forced.
- **55a - WorldCover.** `ESA/WorldCover/v100` (2020) and `ESA/WorldCover/v200`
  (2021) only. WC 2020 label differences vs WC 2021: 133/3,079 (2020 sample)
  and 123/3,079 (2025 sample). RF 2025 vs WC is temporally mismatched and is
  reported as context only.
- **56 - product raster tiles.** Four products x two years on the 790 x 2280
  display grid, rendered as 3x2 tiles; the render took ~380 s and is the slowest
  Phase 05 EE operation. Decode quality was checked against the palette (the
  same check as Phase 04's RF tiles).
- **Not re-queried:** Phase 03/04 composites, RF training, the Phase 04
  probability sample, rainfall (CHIRPS/IMERG), Harmattan, hydrography, JRC GSW.
  All were read from existing JSON/NPY caches.

## What was deliberately NOT done in Phase 05

- No new classification, no RF retraining, no legend change (the
  sparse-vegetation tension is documented, not resolved).
- No rainfall re-analysis and no new spectral-index time series; Phase 04
  rainfall/NDVI results are re-interpreted, not re-derived.
- No field campaign and no claim of field validation.
- No WorldCover 2025 comparison (no such product exists).
- No paired 2020/2025 reference transition design.
- No wall-to-wall 10 m export; no `Export.*`.
- No manuscript.

## Phase 05 artefacts

- Reports: `research/phase05/*.md` (methodology, protocol, reference
  assessment, independent accuracy, RF-DW, RF-WC, disagreement, reassessment,
  summary).
- Tables: `research/phase05/tables/t_*.md`; figures:
  `research/phase05/figures/fig_*.png` (case-study sheet images are not
  committed).
- Data: `research/phase05/data/*.json`, `labels/`, `accuracy/`, `confusion/`,
  `comparison/`, `disagreement/`.
- Imagery chips and interpretation sheets live only in the temp directory and
  in `data/interpretation/` (JSON records only); private/restricted Esri
  imagery is never committed.


# Phase 06 - figure refinement, main map and manuscript preparation

Phase 06 reuses the Phase 03-05 caches. New Earth Engine work was limited to
three small cartographic layers for the A3 main map; all figures, tables,
references and manuscript files are generated locally from existing
artefacts. No RF training, no legend change, no new composite or point query.

## Operating rules in force for Phase 06

1. No new analytical Earth Engine query unless a cartographic layer was
   missing. Layers are cached in `research/phase06/data/` before use; re-runs
   read the cache and skip Earth Engine.
2. No new classification, no RF retraining, no legend change, no image
   reprocessing, no new rainfall/condition analysis.
3. All Phase 03-05 outputs remain unmodified; Phase 06 writes only under
   `research/phase06/` (plus this log entry).
4. Third-party high-resolution imagery is not redistributed; the main figure
   and Phase 06 supplementary figures use derived products only.

## Summary of Phase 06 transactions

| # | Script | EE? | What it did | Result artefact |
|---|---|---|---|---|
| 60 | `60_cartographic_layers.py` | yes (3 layers) | GAUL 2025 level-1 union of 37 states for Nigeria locator inset; SRTM min/max (`reduceRegion` at 1,000 m) and 2,400-px grayscale render; HydroRIVERS channels inside the seven states painted transparent (major ≥ 100 m³ s⁻¹, minor < 100 m³ s⁻¹) at 3,600 px | `data/_nigeria_boundary.geojson`, `data/_dem_srtm.png`, `data/_channels.png`, `data/_cartographic_layers.json`, `data/_run60.log` |
| 61 | `61_main_lulc_map.py` | no (cached) | A3 landscape one-page Fig. 1 (2020, 2025, mapped-change panel, terrain inset, sidebar, insets, caption) | `figures/fig_main_lulc_2020_2025.png` + `.pdf`, `data/_main_map_stats.json`, `data/_run61.log` |
| 62 | `62_refined_figures.py` | no | refined Figs. 2-6 (PNG 300 dpi + PDF) | `figures/fig02_*` ... `fig06_*` |
| 63 | `63_supplementary_figures.py` | no | supplementary Figs. S1-S2 | `supplementary/fig_S1_*`, `fig_S2_*` |
| 64 | `64_tables.py` | no | 8 main tables + 6 supplementary tables | `tables/table*.md`, `supplementary/table_S*.md` |
| 65 | `65_references.py` | no | 42 verified references; refreshes manuscript reference section | `manuscript/references.md`, `manuscript/manuscript.md` |
| 66 | `66_build_docx.py` | no | editable DOCX with manuscript, figures, main/supplementary tables | `manuscript/manuscript.docx` |
| 67 | `67_qc_check.py` | no | numeric, reference, wording and deliverable checks | `data/_qc_report.txt` |

## Notes on the EE-touching operations

- **60a - Nigeria outline.** `FAO/GAUL/2025/level1` has no level0 asset in this
  project, so the national outline is the union of all 37 states with
  `ISO3_CODE == "NGA"` (same GAUL 2025 release as the seven-state study
  boundary), simplified to 2.5 km and saved as 7 KB GeoJSON.
- **60b - SRTM DEM.** `USGS/SRTMGL1_003` elevation over the study bounding box:
  `reduceRegion(minMax)` at 1,000 m returned 100-1,500 m; the 2,400-px grayscale
  render (`getThumbURL`) is used as an identical hillshade backdrop in Panels
  A/B and only on stable cells in Panel C, not as a class input.
- **60c - HydroRIVERS channels.** `WWF/HydroSHEDS/v1/FreeFlowingRivers`
  filtered to the study bbox and clipped to the seven GAUL 2025 states; major
  reaches `DIS_AV_CMS >= 100`, minor `< 100`; painted transparent at 3,600 px
  (8.1 % of pixels touched). These are mapped channels, not observed flow and
  not a land-cover class.
- **Cached re-runs.** `60_cartographic_layers.py` printed "srtm dem: cached /
  channels: cached" on the final run; `61` and later scripts made no EE calls.
  GAUL, SRTM and HydroRIVERS were the only EE assets touched in Phase 06.

## What was deliberately NOT done in Phase 06

- No new probabilistic accuracy assessment or field campaign; the Phase 05
  visual reference is reused unchanged.
- No RF retraining, legend change, WorldCover 2025 comparison (no such product
  exists) or Phase 04 bare/vegetation/water change confirmation.
- No journal submission, no invented author names/affiliations, no claim of
  licence clearance for Esri/Maxar/Vantor case-study imagery.
- No change to any Phase 01-05 output.

## Phase 06 artefacts

- Audit: `research/phase06/figure_audit.md`.
- Main figure: `research/phase06/figures/fig_main_lulc_2020_2025.png` and
  `.pdf`; refined Figs. 2-6; supplementary Figs. S1-S2.
- Tables: `research/phase06/tables/table1-8_*.md`,
  `research/phase06/supplementary/table_S1-S6_*.md`.
- Manuscript: `research/phase06/manuscript/manuscript.md`,
  `manuscript.docx`, `figure_captions.md`, `table_captions.md`,
  `references.md`.
- Supplementary README: `research/phase06/supplementary/README.md`.
- QC report: `research/phase06/data/_qc_report.txt`.
- Completion report: `research/phase06/phase06_completion_report.md`.
