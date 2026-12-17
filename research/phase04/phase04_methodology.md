# Phase 04 methodology

Phase 03 left a seven-class map at 0.625 blocked overall accuracy, with cropland
F1 0.36 and open woody cover F1 0.35, and with class areas that could not be
quoted as landscape proportions because the training sample was balanced. Phase
04 asks whether simplifying the legend to four classes, with an independent
probability sample and design-based estimation, produces a defensible product.
It also re-examines the rainfall-vegetation result, tests the Harmattan dust
sensitivity of the dry-season composites, and separates drainage from water.

This document records what was decided and why. Every number it cites is
reproduced in the report named beside it.

---

## 1. The four-class legend

| code | class | includes | excludes |
| --- | --- | --- | --- |
| 1 | Bare land | exposed soil, sand, rock, sparse vegetation | nothing is excluded for being "sparse"; sparse cover is bare by definition here |
| 2 | Vegetation | grassland, shrub, woodland, trees, cropland, flooded vegetation | - |
| 3 | Built-up | settlements, other impervious surfaces | - |
| 4 | Water bodies | rivers, lakes, reservoirs detectable as surface water | dry channels, which are mapped as hydrography, not as a class |

Two consequences are deliberate and worth stating plainly.

**Sparse vegetation is bare land.** The brief defines bare land as including
sparse vegetation. This means the bare/vegetation boundary is a cover-density
threshold, not a material boundary, and it is the single most important source
of confusion in the map (Section 4).

**Cropland disappears as a class.** Cropland is now part of vegetation, so the
Phase 04 map cannot answer "how much cropland is there". It can answer "how much
of the area is vegetated", which is the question the rainfall analysis needs.

---

## 2. Crosswalk from existing labels

### 2.1 Dynamic World (the reference product)

Dynamic World label codes follow the Earth Engine band order, not the order of
the documentation table: `0 water, 1 trees, 2 grass, 3 flooded_vegetation,
4 crops, 5 shrub_and_scrub, 6 built, 7 bare, 8 snow_and_ice`. This was
established in Phase 03 and is repeated here because it is the kind of detail
that silently corrupts a crosswalk.

| DW code | DW name | 4-class code | 4-class name |
| --- | --- | --- | --- |
| 0 | water | 4 | water |
| 1 | trees | 2 | vegetation |
| 2 | grass | 2 | vegetation |
| 3 | flooded_vegetation | 2 | vegetation |
| 4 | crops | 2 | vegetation |
| 5 | shrub_and_scrub | 2 | vegetation |
| 6 | built | 3 | built |
| 7 | bare | 1 | bare |
| 8 | snow_and_ice | - | masked |

**Flooded vegetation is assigned to vegetation, and the alternative is
quantified.** Phase 03 routed DW class 3 to its `water_wetland` class. Phase 04
does not, because the agreed water class is "detectable surface water" and a
flooded grassland is not open water. The choice is not free: DW class 3 covers
2,204 km², 0.80 % of the study area (table `t_crosswalk.md`). Assigning it to
water instead would move that 0.80 % from vegetation to water. It is smaller
than the difference between the map's water class and the design-based estimate
of water (Section 5), so the choice cannot change any conclusion in this phase;
it is recorded so that a reader who disagrees can move the number.

### 2.2 The Phase 03 seven-class map

| Phase 03 code | Phase 03 class | 4-class code |
| --- | --- | --- |
| 1 | dense_woody | 2 vegetation |
| 2 | open_woody | 2 vegetation |
| 3 | grassland | 2 vegetation |
| 4 | cropland | 2 vegetation |
| 5 | bare | 1 bare |
| 6 | built | 3 built |
| 7 | water_wetland | 4 water |

### 2.3 ESA WorldCover 2021 (cross-check only)

WorldCover is collapsed to the same four classes and read at the same points as
Dynamic World 2021. It is never used as a reference for 2020 or 2025 because it
exists for one year only. Its purpose is to size the disagreement between two
independent global products, which is the floor below which no accuracy claim can
be resolved.

---

## 3. Model, features and the aggregation test

The feature stack is unchanged from Phase 03: 13 bands from the two seasonal
median composites (`wet_*` and `dry_*` NDVI, SAVI, EVI, BSI, MNDWI, plus
`dNDVI`, `dBSI`, `dry_BSI_tex`, `ghsl_built`). The classifier is the same
`smileRandomForest` with 100 trees, `minLeafPopulation=3`, `bagFraction=0.6`,
`seed=7`. Using the same stack and the same composites is what makes the
four-class result comparable with the seven-class result, and it costs no new
imagery.

Four models were scored on the same spatially blocked folds
(`(floor(lon/0.5) + 3*floor(lat/0.5)) mod 5`), so the folds partition the
landscape identically for all of them:

| model | what it tests |
| --- | --- |
| seven-class model, seven-class score | the Phase 03 baseline |
| seven-class model, four-class score | the legend aggregated, nothing else |
| four-class retrain, 400 points per class | a fresh four-class sample |
| four-class retrain, subtype-balanced sample | a four-class sample that keeps the vegetation subtypes represented |

**Result (table `t_aggregation.md`, figure `fig_accuracy_confusion.png`).**
Collapsing the validated seven-class predictions gains +0.175 (2020) and +0.193
(2025) overall accuracy. Retraining on four classes gains at most +0.011 over
the collapse, and the subtype-balanced retrain pays for its small gain by
dropping bare-land producer accuracy from 0.60 to 0.50-0.54.

So the improvement came from the legend, not from a better classifier. The
mapped product is therefore the Phase 03 seven-class model with its output
collapsed, because that is the model whose accuracy is quoted and because it is
the variant that preserves bare-land recall - the class this study exists to
measure. This is an uncomfortable result for a "rebuild" and is reported as
such: Phase 04 did not build a better model, it built a better legend and a
better estimator.

The mechanism is worth one sentence: keeping the vegetation subtypes during
training lets the forest route ambiguous pixels into grass, shrub or crop, and
all of those collapse into vegetation. A four-class model has to make one hard
bare/vegetation decision with no internal structure to absorb the ambiguity.

---

## 4. Validation design

### 4.1 Spatially blocked cross-validation

Five folds blocked on 0.5° cells, so neighbouring pixels cannot be split across
train and test. This is the Phase 03 design, kept so the two phases are
comparable. It measures how the model generalises to unseen blocks of landscape.

### 4.2 Probability sample

Blocked CV alone cannot give area estimates, because the training sample is
balanced and its class proportions are a property of the design. A second,
independent sample is drawn:

* **population**: the 250 m grid cells of the seven-state area - the same grid
  the map is counted on, so stratum sizes are known exactly from the map;
* **strata**: **state × map class** (28 strata). The map class is what the
  estimator needs; the state is the reporting unit, and splitting by state keeps
  every 10 m label read to one state's worth of imagery, which is the only scale
  at which this project has completed a fine-scale read;
* **draw**: simple random within stratum, 110 points per stratum (about 440 per
  state, 3,079 realized in 2020), seed 2024, independent of the training seed 42;
* **inclusion probability**: `n_hs / N_hs` within stratum `hs`; weight
  `N_hs / n_hs` in km² per point;
* **reference**: Dynamic World collapsed to four classes, read at 10 m;
* **training separation**: points within 100 m of a training location are
  dropped, so no reference point is also a training point. No point in the
  realized 2020 draw fell within 100 m of a training location; the count is
  reported per year.

Sample size: 110 per stratum, 28 strata, 3,079 points in 2020. The standard error
of a within-stratum proportion is at worst `sqrt(0.5*0.5/110) = 4.8 %`, and after
weighting by a water stratum's share of its state the contribution to the water
area interval is a few tens of km². That is smaller than the label disagreement
between two global products, which is 24.5 % of the same points (Section 4.3), so
more points would buy precision the reference cannot support.

### 4.3 What the reference is and is not

Dynamic World is a model, not ground truth, and the map was trained on it. No
field reference exists for this study area and none can be invented. Therefore:

* every accuracy in this phase is **agreement with Dynamic World**, not
  accuracy against the ground;
* the sampling intervals cover sampling error only; they do not include label
  error;
* the Dynamic World / WorldCover 2021 disagreement at the same points is
  reported as a label-noise floor (`t_accuracy_probability.md`);
* no model prediction is presented as an observation anywhere in this phase.

This is a real limitation, not a caveat to be skimmed. A map trained on and
validated against the same product cannot be independently validated by that
product. What the probability sample *can* do, and does, is remove the balanced
training prior from the area estimates - that part does not depend on the
reference being true, only on it being consistent.

---

## 5. Area estimation

Stratified estimator with strata = state × map class (Olofsson et al. 2014):

```
area_j        = sum_s A_s * sum_h W_hs * (n_hsj / n_hs)
overall acc   = sum_s sum_h (A_s/A) * W_hs * (n_hhs / n_hs)
user's acc_j  = n_jj / n_j
producer's j  = area(map j and ref j) / area(ref j)
transition c  = sum_s A_s * sum_h W_hs * (n_hsc / n_hs)   c = ref2020 x ref2025
```

`A` is the 250 m grid area of the seven states (274,379 km², 2.5 % above the
267,583 km² vector area because the grid extends past the coastline and
boundaries; the grid is the population that was actually sampled, so it is the
right `A` for these estimates and the difference is stated). `A_s` is the map area
of state `s`, `W_hs` the stratum's share of its state, and `n_hs` the realized
sample size in stratum `hs`.

Intervals are a stratified bootstrap: 2,000 resamples drawn with replacement
within each stratum, recomputing the estimator each time. The change interval
for a class between years combines the two independent yearly intervals in
quadrature and is labelled conservative.

The map's own pixel counts are also reported, because they are what the map
shows, and the difference between them and the design-based estimate is the size
of the prior distortion. They are never used as area statements.

---

## 6. Change assessment

Two dates cannot establish permanence. The change report therefore keeps four
things apart:

1. **Design-based transitions** between reference classes 2020 and 2025 at the
   same sample points, with intervals. This is the only transition statement
   that carries a probability design.
2. **Map transitions**, used for spatial pattern only, with the balanced prior
   attached.
3. **Persistent vs seasonal condition change**: dry-season and wet-season index
   change computed separately, with a dead band of ±0.02 NDVI. Agreement in sign
   across both seasons is a candidate persistent shift; disagreement is
   seasonal or phenological. This is a screen, not a verification. All study-area
   means are reduced over the **union of the seven states**, not their bounding
   rectangle; queries 48b and 44c recomputed the two study-area rows that had
   been taken over the rectangle (which is only 51 % inside the states) and kept
   the rectangle values as `bbox_mean`.
4. **Rainfall context**: the 2020 and 2025 wet seasons differ by about 6 %, and
   the state-level rainfall-NDVI slope is used to bound how much of any
   vegetation change could be rainfall rather than cover. The slope is fitted to
   the same six years, so it bounds the competing explanation; it does not
   correct the map.

**Bare land is not desertification.** A bare pixel is a surface with little
vegetation at the observed date. It may be sand, rock, fallow, recently cleared
farmland, or a seasonally dry floodplain. Nothing in this phase converts a bare
class into a degradation claim, and the bare-change map says so on its face.

---

## 7. Rainfall-vegetation re-analysis

Phase 03 reported `r = +0.84` between dry-season NDVI and antecedent wet-season
rainfall (n = 6 years, study area). Phase 04 re-derives it with:

* a Fisher-z interval and a percentile bootstrap interval;
* Spearman's rho, so one influential year cannot carry the result alone;
* leave-one-year-out, which reports the range of r rather than one value;
* the same test for EVI and SAVI, so the result is not an NDVI artefact;
* a decomposition into within-state and between-state components, and a
  per-state panel;
* three antecedent definitions (same-year wet, previous-year wet, two-season
  cumulative) and a partial correlation controlling for the previous year.

The antecedent window is defined once and used everywhere: dry `Y` (1 Nov `Y` to
end Feb `Y+1`) follows wet `Y` (1 Jun - 30 Sep `Y`). No causal language is used:
six years, one realisation, and rainfall is correlated with everything else that
differs between years.

---

## 8. Harmattan sensitivity

The dry window is the Harmattan season. Cloud Score+ is a cloud/haze mask, not
an aerosol retrieval, and its 0.60 threshold was chosen in Phase 02 on
observation depth. Three tests:

1. **Aerosol context**: Sentinel-5P UV absorbing aerosol index (AER_AI) for each
   dry window and for the Harmattan months separately.
2. **Stricter mask**: rebuild the dry composite for the two mapped years only at
   `cs_cdf >= 0.80` and compare NDVI, BSI and MNDWI, per state and overall. All
   twelve windows are deliberately not rebuilt - if the two mapped years are
   insensitive, the others are not needed for the LULC work, and the Phase 03
   composites are reused as they are.
3. **Pattern stability**: state rank correlation between the two thresholds and
   the sign of the 2020→2025 change under each. A pattern that exists at one
   threshold only is reported as threshold-dependent.

Reflectance screening is deliberately not used. Rejecting bright pixels would
delete bare ground and sand, the very surfaces this study maps, so any
reflectance-based dust screen would be circular. That limitation is stated
rather than engineered around.

---

## 9. Drainage and water

Three layers that are usually merged are kept apart:

* **mapped hydrography** - the HydroRIVERS reach network, served in Earth Engine
  as `WWF/HydroSHEDS/v1/FreeFlowingRivers`, with mean discharge and stream order,
  so a major river and a first-order channel differ (the
  `WWF/HydroRIVERS/HYDRO_RIVERS_v10` id is not resolvable in this project);
* **observed surface water** - JRC Global Surface Water occurrence classes
  (permanent ≥ 75 %, seasonal 25-75 %) and the Phase 03 MNDWI frequency rule;
* **the map's water class** - a 250 m spectral class with a measured accuracy,
  which is neither of the other two.

A dry channel is a drainage feature, not a water body. The relation between
drainage density, seasonal water and the map's bare-share change is examined
across the seven states as a descriptive association, with n = 7 stated: it
cannot separate drainage from rainfall, soils or population.

---

## 10. Earth Engine cost control and assumptions changed

Reused from Phase 03 without re-querying: the seasonal composites, the rainfall
series, the water-extent cache, the classification sample tables, the state
boundaries. New Earth Engine work in Phase 04 is limited to: the four-class
sample and CV matrices (query 40), the subtype retrain (47), the four-class
areas, transition and tiles (41), the probability sample and reference read
(42), the strict-mask dry composites (44, 44c), the condition-change composites
and tiles (48, 48b), and the hydrography/water layers (49).

Operational rules carried over: never reduce a 13-band classification over the
whole area in one request (it stalls without error), so every classification
accounting is reduced state by state and summed; batch at most five aggregations
per `getInfo`; use thumbnails per tile rather than whole-area renders when the
10 m texture term is in the graph; set the deadline in milliseconds.

Assumptions changed in Phase 04, each documented where it is used:

| Phase 03 | Phase 04 | reason |
| --- | --- | --- |
| label sampling at 100 m | 250 m | a 100 m stratified draw over the full union ran for over 30 minutes without returning; 250 m matches the accounting grid |
| `masked_collection` hard-coded at 0.60 | takes a threshold argument, default 0.60 | allows the strict-mask test without duplicating mask logic; every Phase 03 call is unchanged |
| whole-area thumbnails | six tiles, stitched locally | whole-area renders of a 13-band classification exceed the memory limit |
| study-area means over the bounding rectangle | over the seven-state union | the rectangle is 51 % inside the states; the first pass in queries 44 and 48 was corrected by 44c and 48b |
| seven classes | four classes | brief |

---

## 11. What this phase does not do

* It does not produce a ground-validated map. The reference is a model product.
* It does not attribute change to a cause. Rainfall is bounded, not removed;
  population, policy, conflict and markets are not in the design.
* It does not distinguish permanent from seasonal water at the map level beyond
  the JRC classes and the wet/dry MNDWI comparison.
* It does not measure degradation, desertification, or land productivity. Bare
  land is not a degradation metric.
* It does not resolve cropland, grassland or woodland, by design.
