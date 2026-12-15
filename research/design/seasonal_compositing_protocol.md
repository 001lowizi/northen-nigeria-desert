# Seasonal Compositing Protocol

**Study:** Spatiotemporal Dynamics of Land Use/Land Cover, Vegetation Degradation and Environmental Change across the Nigerian Sahelian Belt (2020–2025)
**Phase:** 02 — Research design and pilot validation
**Date:** 15 December 2026
**Status:** Design proposal — the cloud-masking choice is validated in the pilot (`pilot_validation_report.md`)

---

## 1. Observation windows

Two windows per study year, as required by the brief:

| Window | Definition | Dates (inclusive start, exclusive end) | Phenological state |
|---|---|---|---|
| **Wet** | 1 June – 30 September | `Y-06-01` → `(Y+1)-01-01`? **No:** `Y-06-01` → `Y-10-01` | Peak green-up, crops standing, herbaceous layer at maximum cover |
| **Dry** | 1 November – end of February | `Y-11-01` → `(Y+1)-03-01` | Post-harvest, herbaceous layer senescent, Harmattan haze period |

### 1.1 Handling the November–February calendar-year boundary

The dry window necessarily crosses a calendar-year boundary. Two conventions are possible:

| Convention | Dry 2020 means | Consequence |
|---|---|---|
| **(A) Label by start year — adopted** | 2020-11-01 → 2021-03-01 | Pairs the dry season with the wet season that *follows* it in the same label year (Nov 2020 – Sep 2021 ≈ one agricultural cycle). All data lie inside 2020-11 → 2026-02. |
| (B) Label by end year | 2019-11-01 → 2020-03-01 | Would need 2019 imagery (outside the nominal window) and pairs the dry season with the wet season that *precedes* it. |

**Adopted: convention (A).** The label year is the year in which the season starts. Consequences that must be stated in every output:

- **"Dry 2020" = 1 Nov 2020 → 28 Feb 2021.** "Dry 2025" = 1 Nov 2025 → 28 Feb 2026. The 2025 dry composite therefore uses imagery from **2026**, which is legitimately inside the archive (Sentinel-2 is current to the present), and this is stated wherever the composite is described.
- The wet window never crosses a year: "Wet 2020" = 1 Jun – 30 Sep 2020.
- Leap years need no special handling: the exclusive end is always `1 March`, so February 2020 has 29 days and every other year 28.

### 1.2 Exact windows for the study

| Label year | Wet window | Dry window |
|---|---|---|
| 2020 | 2020-06-01 → 2020-10-01 | 2020-11-01 → 2021-03-01 |
| 2021 | 2021-06-01 → 2021-10-01 | 2021-11-01 → 2022-03-01 |
| 2022 | 2022-06-01 → 2022-10-01 | 2022-11-01 → 2023-03-01 |
| 2023 | 2023-06-01 → 2023-10-01 | 2023-11-01 → 2024-03-01 |
| 2024 | 2024-06-01 → 2024-10-01 | 2024-11-01 → 2025-03-01 |
| 2025 | 2025-06-01 → 2025-10-01 | 2025-11-01 → 2026-03-01 |

Pilot uses **2020** and **2025** only, per the brief.

### 1.3 Why these windows

- **Wet (Jun–Sep):** the only period in which herbaceous cover, crop type and vegetation condition are observable. Peak is August. It is also the cloudiest period — which is why the masking protocol below is the critical design choice.
- **Dry (Nov–Feb):** the period in which the herbaceous layer is senescent and the woody signal dominates, making woody/herbaceous separation possible; also the period of maximum bare-soil exposure (post-harvest), and the period when Harmattan dust/haze is worst.
- **November rather than February–March:** Phase 01 offered Feb–Mar as the "late dry season". The brief specifies Nov–Feb, which is earlier: it captures the immediate post-harvest state (crop residues still partly present) and the start of the Harmattan. The trade-off must be stated: **Nov–Feb includes residual crop residue**, so "bare" in this window is a mix of harvested fields, fallow and natural bare ground — never a degradation indicator by itself. Feb–Mar would be cleaner bare ground but loses residue discrimination and coincides with the start of the hot dry season and pre-monsoon dust.

---

## 2. Cloud and shadow masking: the decision

### 2.1 The two candidate approaches

| | **Sentinel-2 Cloud Probability** (`COPERNICUS/S2_CLOUD_PROBABILITY`, "s2cloudless") | **Cloud Score+** (`GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED`) |
|---|---|---|
| Type | Per-scene probability raster (0–100), from a random-forest ensemble on TOA reflectance | Per-scene probability raster plus cloud/shadow/snow/water/aerosol layers, from a neural network on TOA reflectance |
| Availability | 2016 → present, joined on `system:index` | 2019 → present, joined on `system:index` |
| Shadow handling | **Requires an explicit geometric shadow projection** (cloud height assumption + solar azimuth/elevation) plus a NIR-dark test | `cs_cdf` is a calibrated clear-sky probability that accounts for cloud **and shadow**; a separate `shadow` band exists only for part of the archive (see §2.2) |
| Haze/dust | Not modelled explicitly | `aerosol` layer; `cs_cdf` trained to degrade with haze — important in Harmattan months |
| Known failure mode | **Bright desert/bare surfaces are frequently assigned high cloud probability** → over-masking exactly in the driest, brightest part of this study area — *tested and not confirmed, see §2.2.1* | Slight under-masking of very thin cirrus in some scenes |
| Implementation cost | Two collections to join + custom shadow geometry code per scene | One collection join + one threshold |
| Consistency across 2020–2025 | Stable but threshold-sensitive | Stable and versioned; `cs_cdf` is calibrated |

### 2.2 Adopted procedure: Cloud Score+ primary, s2cloudless sensitivity

**Primary mask: Cloud Score+**

```
cs = ee.ImageCollection('GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED')
s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')

def add_cs(img):
    cs_img = cs.filter(ee.Filter.eq('system:index', img.get('system:index'))).first()
    return img.addBands(ee.Image(cs_img).select(['cs_cdf']))

mask = cs_cdf.gte(0.60)      # calibrated clear-sky probability (cloud + shadow aware)
```

- Threshold `cs_cdf ≥ 0.60` is the primary setting (matching the Cloud Score+ publication's operating point). A 0.50/0.70 sensitivity sweep was planned but dropped from the pilot to keep requests consolidated; it is a Phase 3 sensitivity item, not a design blocker.
- **Shadow is not handled with a separate band.** Cloud Score+ exposes only `cs` and `cs_cdf` for part of the archive — every scene inspected in the pilot's 2020 dry window carried only those two bands; the full product (including `shadow`) appears later. Applying a `shadow < 0.5` rule only where the band exists would introduce a **mid-series method change**, i.e. exactly the QA60 failure mode this design is avoiding. Shadows are therefore handled through `cs_cdf`, which is calibrated for cloud and shadow over the whole archive.
- **No QA60, no SCL, no `CLOUDY_PIXEL_PERCENTAGE` thresholding** anywhere in the pixel path. `CLOUDY_PIXEL_PERCENTAGE` remains useful only for scene-level screening/reporting.

**Sensitivity mask: s2cloudless**

```
prob = ee.ImageCollection('COPERNICUS/S2_CLOUD_PROBABILITY')
  joined on system:index, probability >= 40
  + geometric shadow projection (cloud height 1 km, solar geometry from metadata)
  + NIR < 0.15 dark-pixel test inside the projected shadow
```

This was implemented in the pilot **only to quantify the difference**, not to produce the final composites.

### 2.2.1 The over-masking hypothesis was tested and rejected

The original reason for preferring Cloud Score+ was the prediction that s2cloudless would over-mask bright bare ground, of which this study area has a great deal. The pilot tested it directly: mean clear observations per pixel were computed *inside each WorldCover class* for both 2025 windows.

| Class | Dry 2025 CS+ | Dry 2025 s2cloudless | Wet 2025 CS+ | Wet 2025 s2cloudless |
|---|---|---|---|---|
| Bare (bright sand) | 44.6 | 38.1 | 30.3 | 27.4 |
| Cropland | 43.8 | 37.7 | 29.4 | 26.8 |
| Tree cover | 46.4 | 38.7 | 31.3 | 29.8 |
| Bare ÷ tree ratio | 0.960 | **0.984** | 0.969 | 0.920 |

s2cloudless retains **9–17 % fewer** observations than Cloud Score+ in *every* class. In the dry window, bare ground actually fares slightly *better* than tree cover under s2cloudless (0.984 vs 0.960) — the opposite of over-masking. In the wet window bare loses 5 points more than tree, a difference in the predicted direction but too small to be decisive.

**Cloud Score+ is retained, but on different grounds**, which are the ones that actually survived the test:

1. **Observation depth** — 9–17 % more clear observations per pixel everywhere, and 29 % more in the weakest window (wet 2020: 20.8 vs 16.1).
2. **Shadow handling without geometry** — no cloud-height assumption, no solar-geometry projection, no dark-pixel test to maintain.
3. **Aerosol** — the wet windows are measurably hazier (bare blue/red 0.60–0.66 vs 0.55–0.59 in the dry); Cloud Score+ models aerosol, s2cloudless does not.
4. **Uniform availability** — one band, one threshold, 2020–2025.

The hypothesis is recorded as rejected rather than deleted, because it was the stated justification and a reviewer must be able to see it fail.

### 2.3 Why not simply use scene-level cloud percentage?

Because the pilot must answer "how much of each 10 m pixel is valid", not "how cloudy was the scene". Scene-level filtering discards whole scenes for local cloud and still admits thin haze; it cannot deliver the per-pixel validity map that the classification and the accuracy assessment need.

---

## 3. Compositing algorithm

For each (year, season):

1. Filter `COPERNICUS/S2_SR_HARMONIZED` to the exact date range and to the analysis geometry (pilot polygon in Phase 02; state or tile in Phase 3).
2. Join Cloud Score+ by `system:index`, apply the mask of §2.2.
3. Select the analysis bands: `B2 B3 B4 B8 B8A B11 B12`, plus `SCL` retained as a diagnostic band only (not used for masking).
4. Composite with **`ee.Reducer.median()`**, band by band, at 10 m. Median is chosen over mean (sensitive to residual cloud edges) and over "best single scene" (not reproducible, not spatially complete).
5. Separately composite **`count`** of valid observations per pixel, and a **`valid_fraction`** = valid count / total scenes in the window.
6. Compute `NDVI`, `NDMI`, `MNDWI`, `BSI` from the median composite (not from per-scene indices, to avoid mixing dates).

**Band scaling:** Sentinel-2 SR harmonised is already surface reflectance × 10 000; composites are kept in that integer scale and divided by 10 000 only at analysis/visualisation time. No additional atmospheric correction is applied.

**Spatial grid:** 10 m analysis grid; SWIR/red-edge resampled bilinearly from 20 m. The composite is built on the same grid for both seasons so that pixel-wise seasonal comparison is exact.

### 3.1 Validity rule

A pixel is **valid** in a composite if it has at least **3 clear observations** in the window. Pixels below that threshold are masked in the composite and carried as "no data" in all subsequent statistics. The pilot reports the fraction of the pilot area meeting this rule per window; that number is the planning input for Phase 3 (if a window fails, the design response is to widen the window by ±15 days or to rely on SAR/Landsat, not to relax the threshold silently).

### 3.2 Water is composited differently — a correction from the pilot

The median composite **must not** be used to derive surface water. Measured at the same WorldCover water pixels in the pilot box, mean NDVI moved from **−0.189** (dry 2020) to **+0.349** (dry 2025) — a shift of 0.54 — while every land class moved by at most 0.07. The cause is structural, not a data problem: a median over dozens of dates suppresses any surface that is only intermittently water, and the suppression gets stronger as sampling depth increases, which is why the newer, better-sampled year is worse.

Water is therefore derived by a separate rule applied to the *same* masked collection:

```
water_score = collection.select('B11').min()          # darkest SWIR in the window
           or collection.map(mndwi_gt_0).sum()        # count of water-like observations
water = water_score above a threshold, refined by JRC/GSW1_4/GlobalSurfaceWater
        (occurrence band) for years up to 2021
```

- The per-pixel **minimum `B11`** (or maximum `MNDWI`) over the window captures *any* observation in which the pixel was inundated, which is the desired behaviour for a seasonal floodplain and for small ponds.
- A **frequency count** (`MNDWI > 0`) additionally distinguishes permanent from intermittent water, which is the distinction the legend needs.
- JRC GSW is used as a **prior and for validation up to 2021 only**; it does not extend into the last four study years, so post-2021 water is observation-only and is stated as such.
- Water and wetland remain one reporting class, but they are mapped by this rule and by the standard composite respectively, then reconciled.

This is a Phase 3 design change forced by the pilot, not an optional refinement.

---

## 4. Quality metrics reported for every composite

| Metric | Definition | Purpose |
|---|---|---|
| Scene count | Images in the window intersecting the region | Supply check |
| Mean valid observations / pixel | From the `count` band | Sampling depth |
| Valid fraction (≥3 obs) | Area meeting the validity rule / area | Usability |
| Masked fraction (CS+) | Fraction of all pixel-observations rejected | Cost of masking |
| Masked fraction (s2cloudless) | Same, alternative method | Comparison |
| Residual haze indicator | Mean blue/red ratio over the bare class (should be stable across windows) | Detects haze leakage |
| Seasonal NDVI contrast | Mean NDVI per reference class, wet vs dry | Confirms phenological signal is present **where it should be** |

The last two are diagnostic only and are not used as class predictors.

### 4.1 A caution learned from the pilot: the contrast is class- and year-dependent

The pilot box is dominated by floodplain and irrigated land, and there the expected "wet greener than dry" contrast is **not stable**: mean NDVI was 0.350 (dry 2020) against 0.282 (wet 2020) — dry greener — but 0.328 (dry 2025) against 0.350 (wet 2025) — wet greener. Two mechanisms explain the floodplain behaviour, and both are real:

1. **Wet-season flooding.** Between June and September the floodplain and paddies carry standing water, and water has near-zero or negative NDVI. Maximum greenness and maximum water extent coincide in this landscape.
2. **Dry-season irrigated cropping (fadama).** Wheat, vegetables and fodder are grown *in* the dry season under irrigation along the Hadejia and its channels, so parts of the dry composite are genuinely green — from irrigation, not rainfall.

A composite-wide offset that changes sign between years is more likely a processing/atmosphere effect than a phenological one.

The diagnostic must therefore be reported **per class, per year and per stratum**, with its expected sign stated: positive (wet > dry) for rainfed grassland, shrubland and rainfed cropland; negative or null for wetland, open water and irrigated floodplain. A single area-wide contrast is not a meaningful acceptance test, and a negative value is not evidence that the composites are wrong.

**The positive control is a rainfed box.** In the pilot's second box — northern Yobe, MAP 481 mm, water and wetland masked out — wet NDVI exceeded dry in *both* years: 0.190 vs 0.171 (2020) and 0.241 vs 0.166 (2025). That is the test the design should use: if the contrast fails to appear in a rainfed area with correct sign, the compositing is wrong; in a floodplain, its sign carries no information.

A third, smaller contributor is residual atmospheric scattering: the blue/red ratio over the bare class was 0.66 in the 2020 wet window against 0.59 in the dry, and 0.60 against 0.55 in 2025, i.e. the wet composites are hazier in both years, which depresses NDVI slightly. This is a reason to inspect the blue/red indicator in every window (§4, row 6) rather than an argument for an extra correction.

---

## 5. Fallbacks and failure handling

| Failure | Response |
|---|---|
| Wet composite has < 3 valid observations over > 10 % of the area | Widen the wet window to 15 May – 15 Oct (documented), or fill with Sentinel-1 VV/VH and Landsat 8/9 |
| Persistent Harmattan haze in the dry window | The `aerosol` layer of Cloud Score+ is used as an additional screen; the blue/red haze indicator is checked |
| Cloud Score+ missing for a scene | Scene dropped (never substituted with QA60); the drop is logged |
| Very bright bare surfaces over-masked | Compare with s2cloudless and inspect; if both fail, use the wet-season composite to constrain the bare class |
| S2 processing-baseline change | `S2_SR_HARMONIZED` absorbs the +1000 DN shift; no per-scene correction is applied |

---

## 6. What the pilot measured

The pilot (2020 and 2025) produced the evidence for this protocol:

1. Scene counts and valid-observation statistics for the four composites.
2. Cloud-mask comparison (CS+ vs s2cloudless): retained fraction per class, and the over-masking test (§2.2.1).
3. Seasonal NDVI contrast, area-wide and per class — plus a **second, rainfed reference box** in the core Sahel, because the floodplain box cannot answer the phenology question.
4. Visual evidence: true-colour and NDVI previews for each of the four composites.
5. A temporal-stability check on the water class, which exposed the median-compositing problem in §3.2.

Results and the go/no-go recommendation are in `pilot_validation_report.md`.

---

## 7. Decisions requiring approval

1. Adopt convention (A) for the dry-season label year (and the resulting 2026 dates for "dry 2025").
2. Adopt Cloud Score+ `cs_cdf ≥ 0.60` as the single mask for 2020–2025 (no `shadow` band — not uniformly available), on observation-depth/aerosol/uniformity grounds, **not** on the rejected over-masking claim.
3. Adopt median compositing with the ≥ 3 clear observations validity rule — **for land classes only**.
4. Adopt the Nov–Feb dry window (per brief) with its documented residue caveat, rather than Phase 01's Feb–Mar suggestion.
5. **Derive water by a dedicated rule** (min SWIR / max MNDWI / MNDWI>0 frequency), not from the median composite (§3.2).
6. **Validate the seasonal contrast on a rainfed reference area**, per class and per year, not area-wide on a floodplain (§4.1).
