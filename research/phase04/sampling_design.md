# Sampling design

Phase 03 trained on a balanced sample: 250 points for each of seven classes. A
balanced sample is the right thing for fitting a classifier and the wrong thing
for describing a landscape, because it sets the class proportions by construction.
Phase 03 measured the resulting distortion at 0.7-2.6× and could not quote its
class areas as landscape proportions. Phase 04 fixes that with a second,
independent sample drawn for estimation rather than for training.

The script is `42_probability_sample.py`; realized counts are in
`t_sampling_design.md`.

---

## 1. What is being sampled

**Population.** Every 250 m grid cell inside the seven states, as defined by the
GAUL 2025 boundaries: 4,390,064 cells, 274,379 km². This is the grid the map is
counted on, so the stratum sizes `N_hs` are known exactly from the map itself and
no population N has to be estimated.

The 250 m grid covers 2.5 % more area than the 267,583 km² vector outline because
cells are counted whole at the boundary and the grid extends slightly past the
coast. The grid is the population that was actually sampled and classified, so
`A = 274,379 km²` is used consistently in the estimator. The difference is stated
here rather than hidden in a scaling factor.

**Unit.** The 250 m cell. The map class is the cell's class at 250 m; the
reference label is read at 10 m at the sample point. This is a deliberate choice:
the reference is the finest product available, while the reported unit is the one
the map is drawn on.

**Years.** Two samples, one per map year. A 2020 accuracy estimated under the
2025 map's strata would not match the map it describes, so each year's sample is
stratified by that year's map.

---

## 2. Strata, draw and weights

| element | choice |
| --- | --- |
| strata | **state × map class**: 7 states × 4 classes = 28 |
| allocation | 110 points per stratum, about 440 per state, 3,079 realized in 2020 |
| draw | simple random within stratum (`stratifiedSample`), 250 m spacing |
| seed | 2024 - deliberately not the training seed 42 |
| inclusion probability | `n_hs / N_hs` within stratum `hs` |
| weight | `N_hs / n_hs` (km² per point) |
| reference | Dynamic World collapsed to four classes, read at 10 m |
| auxiliary | Dynamic World 2021 and ESA WorldCover 2021 at the same points |
| training exclusion | points within 100 m of a training location are dropped |

Two strata rather than one. The map class is the stratum the estimator needs; the
state is the unit the study reports on, and splitting by state also keeps every
draw and every 10 m label read to one state's worth of imagery, which is the only
scale at which this project has ever completed a fine-scale read. The cost is that
the sample is not proportional to state area: Sokoto (33,266 km²) and Borno
(74,658 km²) each contribute about 440 points, and the weights absorb the
difference. That is what weights are for.

**Why 110 per stratum.** The quantity that controls an area interval is the
within-stratum proportion. With n ≈ 110 the worst-case standard error of a
proportion is `sqrt(0.25/110) = 4.8 %` within stratum. After weighting by the
smallest stratum share (water in a dry state, under 1 % of the grid), the
contribution to the water area interval is a few tens of km². The disagreement
between two independent global reference products at the same points is much
larger - 24.5 % of the sample - so a larger sample would buy precision the
reference cannot support. The sample is sized to the reference, not to an
arbitrary target.

**Training/validation separation.** The probability sample and the training sample
are drawn from the same reference product but are independent draws, and any
probability point within 100 m of a training point is removed. In the realized
2020 draw, **zero** points fell within 100 m of a training location (the minimum
observed distance is reported per year in `_probability_sample.json`). A 1 km
buffer would have removed about 4 % of the landscape and, because training points
are not uniformly distributed across map strata, would have distorted the weights.
The 100 m buffer therefore costs nothing and removes the only real risk - a point
that is literally a training point.

---

## 3. Estimation

```
area_j        = sum_s A_s * sum_h W_hs * (n_hsj / n_hs)
overall acc   = sum_s sum_h (A_s/A) * W_hs * (n_hhs / n_hs)
user's acc_j  = n_jj / n_j
producer's j  = area(map j and ref j) / area(ref j)
transition c  = sum_s A_s * sum_h W_hs * (n_hsc / n_hs)      c = ref2020 x ref2025
```

where `A_s` is the map area of state `s`, `W_hs = N_hs / A_s` is the stratum's
share of its state, `n_hs` is the realized sample size in stratum `hs`, and `n_hsj`
is the number of those points whose reference label is `j`. This is the standard
stratified estimator for map accuracy and area (Olofsson et al. 2014), and it is
unbiased for the reference composition of the mapped population regardless of how
the map was trained.

**Intervals.** Stratified bootstrap: 2,000 resamples drawn with replacement within
each of the 28 strata, recomputing the estimator each time; the 2.5th and 97.5th
percentiles are reported. Resampling within strata preserves the design. The
interval for a change between years combines the two independent yearly intervals
in quadrature and is conservative (it ignores the positive correlation induced by
permanent landscape features that are stable in both years).

**What the estimator is not.** It is not a correction that makes the map's pixel
counts right. It is a separate estimate of the same landscape, and the gap between
the two is the size of the training prior's distortion. Both are reported.

---

## 4. Design effects worth naming

* **Stratification by the map being evaluated** is efficient but not independent:
  a stratum that is wrong in a coherent way is sampled in proportion to its
  wrongness. That is exactly why user's accuracy is measured directly within each
  stratum - and why the water and built-up strata collapse (Section 6 of the area
  report) when the map over-predicts them.
* **The reference and the map share a training product.** Dynamic World is both
  the training label and the reference label. Accuracy here means agreement with
  Dynamic World. No amount of sampling fixes that; only independent reference data
  would, and none exists for this area.
* **The 250 m unit and the 10 m reference** mean that a cell with a narrow river
  is labelled by whichever 10 m pixel the point falls on. Over 4.4 million cells
  this is unbiased for the mean fraction, but it has high variance for fine
  features, which is why water is the noisiest class in both the map and the
  estimate.
* **A balanced draw within state** means each stratum gets the same n, so the
  sample is not self-weighting. Every reported quantity is weighted; the raw
  class counts in this design (770 per map class) must never be read as
  proportions.

---

## 5. The label-noise floor

Dynamic World 2021 and ESA WorldCover 2021, read at the same 3,079 points and
collapsed to the same four classes, agree on **75.5 %** of them in the 2020
sample and **71.8 %** in the 2025 sample. That disagreement is a floor: no
accuracy statement in this phase can resolve differences smaller than the
disagreement between two competent products, and the reference is a model
output, not an observation.

For scale: the map's own agreement with Dynamic World under this design is close
to that floor for the rare classes, and above it for vegetation. That ordering -
map-versus-DW is not much better than DW-versus-WorldCover - is the single most
important caveat in Phase 04.

---

## 6. Reproduction

```
python research/phase04/scripts/42_probability_sample.py
```

Seed 2024, 110 per state × class stratum, four strata per state, two years. The
draw is deterministic given the Earth Engine asset versions in the method block
stored with the result (`data/_probability_sample.json`, field `method`).
Re-running with a different seed produces a different sample and slightly
different intervals; re-running with the same seed reproduces the stored rows
exactly. Rows are saved state by state, so a stall costs one state rather than the
whole run.
