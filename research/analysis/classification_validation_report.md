# Classification and validation report (preliminary)

**Study:** Spatiotemporal Dynamics of Land Use/Land Cover, Vegetation Degradation and Environmental Change across the Nigerian Sahelian Belt (2020–2025)
**Phase:** 03 · **Date:** 15 December 2026
**Status:** **Preliminary and not fit for change detection.** Overall accuracy is 0.625 against a target of ≥ 0.80. No change, expansion or degradation claim is made anywhere on this basis.
**Artefacts:** `data/_classification.json`, `_classification_summary.json`, `_classification_maps.json`, `_reference_composition.json` · **Scripts:** `26`, `27`, `28`, `29b`, `30`

---

## 1. Design

### 1.1 Legend

| # | Class | Reporting aggregation (binding) |
|---|---|---|
| 1 | Dense woody | Woody (1 + 2) |
| 2 | Open woodland / shrubland | Woody (1 + 2) |
| 3 | Grassland | Herbaceous |
| 4 | Cropland | Cropland mosaic |
| 5 | Bare / sparse | Bare |
| 6 | Built-up | Built |
| 7 | Water & wetland | Water (reported separately from the water product) |

### 1.2 Features — two sets, so the effect of added evidence is measured, not claimed

| Set | Count | Contents |
|---|---|---|
| `spectral` | 11 | wet and dry NDVI, SAVI, EVI, BSI, MNDWI; wet−dry NDVI and BSI differences |
| `full` | 13 | `spectral` + dry-BSI 3×3 standard deviation + GHSL built-surface 2020 |

The `spectral` set is exactly the Phase 02 evidence base. Both are validated through the identical folds, so the difference between them is attributable to the two added features.

### 1.3 Reference labels and sampling

* Reference = **Dynamic World annual label mode**, chosen because Dynamic World runs through 2025. WorldCover-2021 was rejected as temporally stale for a 2020–2025 study.
* **Dynamic World's label codes follow the Earth Engine band order** — `water, trees, grass, flooded_vegetation, crops, shrub_and_scrub, built, bare, snow_and_ice` — so **6 = built and 7 = bare**. The documentation's order differs, and using it produced a sample table with zero bare and zero built points. This was caught by checking `bandNames()` and a histogram over Yobe. The mapping used is `{0:7, 1:1, 2:3, 3:7, 4:4, 5:2, 6:6, 7:5, 8:None}` with the snow class masked.
* 250 points per class per year (1,750), drawn by `stratifiedSample` on the label image at **100 m** — a 10 m draw makes Earth Engine evaluate the annual mode at full resolution and times out — then features attached by `sampleRegions` at 10 m.

### 1.4 Classifier and validation

Random Forest, 100 trees, minimum leaf population 3, bag fraction 0.6, seed 7 — **the same parameterisation is used for validation and for the map**, so the quoted accuracy covers the mapped product.

**5-fold spatially blocked cross-validation.** Folds are assigned by 0.5° block:

```
fold = (floor(lon / 0.5) + 3 * floor(lat / 0.5)) mod 5
```

No test point shares a 0.5° block with its training points. A random split would place near-duplicate pixels on both sides and overstate accuracy on autocorrelated imagery; the blocked design is the honest one for a spatial product.

---

## 2. Accuracy (2025, blocked CV, n = 1,750)

**Overall accuracy 0.625 · kappa 0.563.** 2020 is materially identical (OA 0.626, kappa 0.563).

| Class | Precision | Recall | F1 | Target |
|---|---|---|---|---|
| Dense woody | 0.63 | 0.78 | 0.69 | met |
| Open woodland / shrubland | 0.32 | 0.39 | **0.35** | not met |
| Grassland | 0.72 | 0.62 | 0.66 | met |
| Cropland | 0.40 | 0.32 | **0.36** | not met |
| Bare / sparse | 0.62 | 0.57 | 0.59 | marginal |
| Built-up | 0.90 | 0.90 | **0.90** | met |
| Water & wetland | 0.83 | 0.80 | 0.81 | met |

Four of seven classes meet or approach the per-class F1 ≥ 0.6 target; **three do not**, and they include the two classes on which the study's land-use questions depend.

### 2.1 Pooled confusion matrix, 2025 `full` (rows = reference, columns = mapped, n = 250 per row)

| ref ↓ / map → | Dense | Open | Grass | Crop | Bare | Built | Water |
|---|---|---|---|---|---|---|---|
| **Dense woody** | **194** | 26 | 24 | 5 | 0 | 0 | 1 |
| **Open woody** | 44 | **98** | 3 | 52 | 37 | 14 | 2 |
| **Grassland** | 45 | 16 | **154** | 12 | 1 | 1 | 21 |
| **Cropland** | 19 | 86 | 6 | **81** | 44 | 5 | 9 |
| **Bare** | 0 | 55 | 0 | 43 | **142** | 5 | 5 |
| **Built-up** | 1 | 13 | 1 | 4 | 2 | **225** | 4 |
| **Water & wetland** | 7 | 10 | 26 | 5 | 2 | 0 | **200** |

Bold = correct. The matrix is read directly:

* **Cropland leaks massively into open woody (86 of 250)** and, in the reverse direction, receives 52 open-woody and 43 bare points. Its 0.32 recall is not a threshold problem; the spectral signature is not there.
* **Bare is confused with open woody (55 of 250)** — sparse shrub over bright soil reads as bare and vice versa. This is the physical ambiguity, not a bad model.
* **Grassland leaks 45 into dense woody and 21 into water/wetland.** The latter is flooded grassland, which the legend puts in class 7.
* **Built-up is clean**: 225/250 correct with only 13 losses to open woody.

`fig_confusion_2025_full.png` and `fig_confusion_2025_spectral.png` render these.

---

## 3. The three named weaknesses, answered with measurements

Phase 02 required the classification to be tested on grass↔crop, dense↔open woody, and built↔bare. Validating both feature sets measures whether added evidence helps:

| Class | F1 spectral-only | F1 full | Change |
|---|---|---|---|
| Built-up | 0.49 | **0.90** | **+0.41** |
| Bare / sparse | 0.49 | 0.59 | +0.10 |
| Water & wetland | 0.77 | 0.81 | +0.05 |
| Cropland | 0.31 | 0.36 | +0.04 |
| Open woodland | 0.33 | 0.35 | +0.02 |
| Grassland | 0.64 | 0.66 | +0.02 |
| Dense woody | 0.69 | 0.69 | 0.00 |
| **Overall accuracy** | **0.532** | **0.625** | +0.093 |

* **Built ↔ bare — substantially solved.** GHSL built-surface plus 3×3 BSI texture lifts built-up F1 from 0.49 to 0.90 and OA by 9 points. Phase 02's diagnosis held: the problem was that mud-brick and laterite compounds are spectrally bare, so it needed non-spectral evidence rather than a better classifier.
* **Grass ↔ crop — not solved.** Cropland F1 0.36. Texture and settlement context do nothing for it, because the discriminating information is *temporal* (a field is bare, then green, then harvested, within weeks) and an 11-feature wet/dry pair cannot express it.
* **Dense ↔ open woody — not solved.** Open woodland F1 0.35; dense woody recall 0.78 with precision 0.63, i.e. the classifier over-assigns to the dense class. The 10 %–40 % woody-cover boundary is not recoverable from seasonal 10 m indices.

**The classes that matter for degradation and agricultural narratives are exactly the ones that did not improve.** Overall accuracy rose because a class that was already tractable (built) became easy, not because the landscape became legible.

---

## 4. Areas — and why they cannot be reported as land-cover statistics

All figures are on the **250 m** grid, reduced state by state and summed, so the map and its reference share one basis. (100 m is not usable here: the whole-area reduction of the two-year classification stalls indefinitely without returning a result or an error.)

| Class | 2020 map | 2020 DW | ratio | 2025 map | 2025 DW | ratio |
|---|---|---|---|---|---|---|
| Dense woody | 36,706 | 15,424 | 2.38 | 36,340 | 18,626 | 1.95 |
| Open woody | 101,627 | 125,560 | 0.81 | 113,690 | 162,558 | 0.70 |
| Grassland | 4,655 | 2,392 | 1.95 | 5,554 | 3,102 | 1.79 |
| Cropland | 40,324 | 52,898 | 0.76 | 62,437 | 45,424 | 1.37 |
| Bare | 75,770 | 71,428 | 1.06 | 38,967 | 37,346 | 1.04 |
| Built-up | 6,565 | 2,550 | **2.57** | 7,563 | 3,096 | **2.44** |
| Water/wetland | 8,733 | 4,130 | 2.11 | 9,831 | 4,229 | 2.32 |
| **Total** | **274,380** | **274,381** | | **274,381** | **274,380** | |

km². The 250 m grid sums to 274,380 km² against the vector area of 267,583 km² — a 2.5 % overshoot from including every cell that touches a state polygon. It is identical in both columns and both years, so ratios are unaffected.

### 4.1 Distortion 1 — balanced training moves class areas

Training on 250 points per class sets uniform priors. Built-up lands at **2.4–2.6× its reference share**, dense woody 2.0–2.4×, water 2.1–2.3×, grassland 1.8–2.0×; open woodland is *under*-assigned (0.70–0.81×), and cropland crosses the reference (0.76× in 2020, 1.37× in 2025). The direction is stable across the two years even where the magnitude is not, which shows this is a property of the sampling design rather than of the landscape.

**A class-area table from a balanced classifier is not an areal estimate.** A design-based estimate needs a probability sample (stratified random, unequal probability) with inclusion probabilities carried into the estimator. That is Phase 04 work.

### 4.2 Distortion 2 — the reference labels are not stable

Dynamic World's own composition over the same area, same classes, same grid:

| Class | 2020 km² | 2025 km² | change km² | change % |
|---|---|---|---|---|
| Dense woody | 15,424 | 18,626 | +3,202 | +20.8 |
| Open woody | 125,560 | 162,558 | **+36,998** | +29.5 |
| Grassland | 2,392 | 3,102 | +710 | +29.7 |
| Cropland | 52,898 | 45,424 | −7,474 | −14.1 |
| Bare | 71,428 | 37,346 | **−34,082** | **−47.7** |
| Built-up | 2,550 | 3,096 | +546 | +21.4 |
| Water/wetland | 4,130 | 4,229 | +99 | +2.4 |

A 34,082 km² loss of bare ground and a 36,998 km² gain of open woodland in five years is not credible for this landscape. Either the Sahel gained 37,000 km² of woody cover (it did not), or Dynamic World's annual mode is not stable between epochs. The second is the parsimonious reading, and it caps what any classifier trained on it can achieve.

---

## 5. Why the apparent change matrix is an artefact

| Apparent transition | km² |
|---|---|
| Bare → Open woody | 28,573 |
| Open woody → Cropland | 26,898 |
| Cropland → Open woody | 18,721 |
| Bare → Cropland | 18,422 |
| Open woody → Dense woody | 10,192 |
| Dense woody → Open woody | 9,371 |

**48.9 % of the area keeps its class between 2020 and 2025; 51.1 % switches** (250 m, 274,380 km² classified in both years).

The decisive evidence is the sign test. The map shows cropland **+22,113 km²**; its own reference over the same area shows cropland **−7,474 km²**. Two opposite signs from the same labels and the same landscape mean the difference is dominated by which year's model is applied — classifier instability — not by land-cover change. The transition list is dominated by exactly the pairs the confusion matrix flags as confusable (bare↔open woody, open woody↔cropland).

The matrix is published only as evidence of instability. **It is not a change result and must not be quoted as one.**

---

## 6. What would be needed to make a defensible statement

| Requirement | Status |
|---|---|
| Better cropland signal: multi-date phenology at 5–10 day resolution across the growing season, or a crop-mask product as a stratifier | not attempted |
| Dense vs open woody: lidar, SAR structure, or a fractional-cover regression instead of a discrete class | not attempted (SAR was deliberately out of scope) |
| Stable reference labels across epochs, or a single-epoch reference with independent validation samples | not achieved — DW annual mode is unstable (§4.2) |
| Design-based area estimation with a probability sample | not attempted; needed for any area number |
| Per-class accuracy from an independent (not DW) reference, ideally field or high-resolution imagery | not available in this phase |
| Aggregation to the 4-class reporting legend to see whether OA reaches the target | **recommended next step** (woody / herbaceous / cropland mosaic / bare-built-water) |

The 4-class aggregation is the cheap test: if OA does not reach ≥ 80 % once dense and open woody are merged and grassland is merged with the crop mosaic, then the problem is not the legend and the classification route needs to be abandoned in favour of index-based indicators.

---

## 7. Limitations, stated plainly

1. **Accuracy is below target** (0.625 vs ≥ 0.80) and three per-class F1 scores are below 0.6.
2. **Areas swing 0.7–2.6× away from their reference** because of balanced training (§4.1).
3. **The reference labels are themselves unstable** between the two epochs (§4.2).
4. **The change matrix is classifier instability**, not change (§5).
5. **Balanced sampling gives no area estimate and no confidence intervals.**
6. **Only two years are mapped** (2020, 2025). The intermediate years were sampled for validation but not classified.
7. **Analysis is on a 250 m grid** (areas, change matrix, reference comparison) and the map figures are sub-region views: the 10 m texture term makes whole-area, full-resolution evaluation exceed the Earth Engine memory or computation limits. All accounting shares the same 250 m basis.
8. **Water in this legend is not the water product.** Class 7 is the composite's water/wetland signature at the classification grid; the study's water layer is the independent MNDWI frequency product in `seasonal_index_summaries.md` §4.
9. **No attribution.** Nothing here separates grazing, fuelwood, cropping or rainfall.

---

## 8. Map products

`fig_classification_views.png` shows 2020 and 2025 for two sub-regions (Yobe — core Sahel; Katsina — transition/Sudanian), with state outlines and the project legend.

**The views are partial by necessity.** A whole-area thumbnail at any useful resolution exceeds the Earth Engine memory limit, because the 10 m texture term must be evaluated across the full graph. Two sub-regions were rendered instead. The **class areas are computed server-side by `reduceRegion` and are unaffected by this** — only the display is partial, and the figure says so in its title.

Each sub-region panel is a separate multi-minute computation, and the thumbnail endpoint returned timeouts on roughly half the attempts; one panel (Katsina 2025) was eventually rendered at a smaller output size after two failures at full size. This affects sharpness only. The failures and the retry/fallback policy are logged in `research/feasibility/gee_query_log.md`.

---

## 9. Reproduction

```bash
python research/analysis/scripts/26_classification.py          # sampling + 15 blocked-CV folds
python research/analysis/scripts/27_classification_results.py  # pooled matrices, P/R/F1, feature comparison
python research/analysis/scripts/28_classification_map.py      # class areas, change matrix, thumbnails
python research/analysis/scripts/29b_reference_composition.py  # DW composition of the same area
python research/analysis/scripts/30_classification_figure.py   # the figure
```

All steps are resumable: samples, fold matrices and per-year areas are cached in `data/_classification*.json` and skipped on re-run.
