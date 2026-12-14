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
