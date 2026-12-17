# Design-based area estimation

Phase 03 could not state how much of the landscape was bare, vegetated, built or
water, because its training sample was balanced and the class proportions were a
property of the design. Phase 04 draws an independent probability sample and
estimates those areas with intervals (`42_probability_sample.py`, design in
`sampling_design.md`).

The headline: **the four-class map's own pixel counts are not area estimates, and
the gaps are large for the rare classes.** Water is over-counted by a factor of
4.9 in 2020 and 4.2 in 2025; built-up by 2.1 and 2.2. Bare land is over-counted by
9 % in 2020 and 13 % in 2025. The vegetation class absorbs the difference.

All numbers below are design-based estimates over the 250 m accounting grid
(A = 274,379 km²). Table: `t_areas.md`; figure: `fig_class_areas.png`.

---

## 1. What was estimated, and against what

| element | value |
| --- | --- |
| population | 4,390,064 cells, 274,379 km², seven states |
| strata | state × map class (28) |
| sample | 110 per stratum, 3,079 points per year, seed 2024 |
| reference | Dynamic World collapsed to four classes, read at 10 m |
| intervals | stratified bootstrap, 2,000 resamples within strata |
| label-noise floor | Dynamic World 2021 vs ESA WorldCover 2021: 75.5 % agreement (2020 sample), 71.8 % (2025 sample) |

Every estimate is **agreement with Dynamic World**. The reference is a model
product, not ground truth, and the map was trained on it. What the estimator does
that the map counts cannot is remove the balanced-training prior: the result is
unbiased for the reference composition of the landscape however the map was
trained.

---

## 2. Areas, 2020 and 2025

| class | 2020 km² | 2020 95 % CI | 2020 share | 2025 km² | 2025 95 % CI | 2025 share |
| --- | --- | --- | --- | --- | --- | --- |
| Bare land | **69,521** | 63,691 - 75,449 | 25.3 % | **34,537** | 30,820 - 38,511 | 12.6 % |
| Vegetation | **199,994** | 194,078 - 205,734 | 72.9 % | **234,062** | 229,829 - 237,983 | 85.3 % |
| Built-up | **3,064** | 2,295 - 4,285 | 1.12 % | **3,431** | 2,575 - 4,799 | 1.25 % |
| Water bodies | **1,800** | 1,522 - 2,088 | 0.66 % | **2,351** | 2,010 - 2,711 | 0.86 % |

The intervals are tight enough to separate the two big classes by a wide margin
and wide enough that built-up's change is not resolvable (Section 4).

**The reference agrees with itself.** The same landscape read by Dynamic World's
own annual composition at the 250 m grid gives 71,428 km² bare, 198,477 km²
vegetation, 2,550 km² built and 1,925 km² water for 2020. The probability
estimates land within 2.7 % (bare), 0.8 % (vegetation), 20 % (built) and 6.5 %
(water) of those totals. That is not independent validation - it is the same
product, and it should agree - but it confirms the estimator is wired correctly
and that the differences in Section 3 come from the map, not the arithmetic.

---

## 3. Why the map counts differ: the prior, not the landscape

| class | map count 2020 | estimate 2020 | ratio | map count 2025 | estimate 2025 | ratio |
| --- | --- | --- | --- | --- | --- | --- |
| Bare land | 75,770 | 69,521 | 1.09 | 38,967 | 34,537 | 1.13 |
| Vegetation | 183,313 | 199,994 | 0.92 | 218,021 | 234,062 | 0.93 |
| Built-up | 6,565 | 3,064 | 2.14 | 7,563 | 3,431 | 2.20 |
| Water | 8,733 | 1,800 | 4.85 | 9,831 | 2,351 | 4.18 |

Two mechanisms, and they must not be confused:

1. **Balanced training.** The seven-class model was trained with 250 points per
   class, so it is not penalised for spreading rare classes over the landscape.
   Rare classes are over-predicted and vegetation, the majority class, is
   under-predicted. This is the dominant effect for water and built-up.
2. **The 250 m cell.** A cell is assigned one class, so a river running through a
   cell contributes a whole 250 m cell (0.0625 km²) of "water" even where water
   covers a fraction of it. Point-referenced estimates measure the fraction of the
   landscape where water actually occupies the sample point, which is the correct
   definition of water area and is much smaller for narrow channels.

The second mechanism is not an error in the estimate; it is why the estimate and
the map count legitimately differ. It is also why the water class has a low
user's accuracy (Section 4): a cell the map calls water is often mostly dry land
with a channel through it.

**Neither number is "the" area of water.** The design-based estimate answers "what
fraction of the landscape is water at 10 m"; the map count answers "how much of
the 250 m grid the classifier painted water". The first is the area statement; the
second is what the map looks like. The drainage report adds a third, independent
answer from JRC surface water.

---

## 4. Accuracy under the probability design

| | 2020 | 2025 |
| --- | --- | --- |
| overall accuracy | **0.726** (0.705-0.747) | **0.844** (0.830-0.859) |
| user's: bare | 0.478 | 0.461 |
| user's: vegetation | 0.830 | 0.934 |
| user's: built-up | 0.369 | 0.355 |
| user's: water | 0.207 | 0.193 |
| producer's: bare | 0.573 | 0.618 |
| producer's: vegetation | 0.775 | 0.877 |
| producer's: built-up | 0.785 | 0.748 |
| producer's: water | 1.000* | 0.992 |

\* The 2020 producer's accuracy for water is exactly 1.000 because no sampled
point outside the map's water stratum had a water reference label. With 1,800 km²
of water in a 274,379 km² landscape, a 3,079-point sample expects 20 water points
and got 159; all of them fell in cells the map had already called water. The
statistic is real but degenerate - it says the map found all the water the sample
saw, not that it found it in the right place.

**Overall accuracy is higher in 2025 (0.844) than 2020 (0.726), and that is not
because the 2025 map is better in any general sense.** The class mix changed: the
map's 2025 strata are 79.5 % vegetation, the class with the highest user's
accuracy, against 66.8 % in 2020. A landscape the map calls mostly vegetation is
easier to get right than one it splits evenly. The year-to-year difference in
overall accuracy is mostly a difference in class composition, and the per-class
numbers do not improve in the same way - built-up user's accuracy actually falls.

### Confusion under the design (rows = map class, columns = reference)

2020, counts out of 770 per row:

| map \ ref | bare | vegetation | built | water |
| --- | --- | --- | --- | --- |
| bare | **368** | 402 | 0 | 0 |
| vegetation | 129 | **639** | 2 | 0 |
| built | 108 | 378 | **284** | 0 |
| water | 120 | 488 | 2 | **159** |

2025, counts out of 770 per row:

| map \ ref | bare | vegetation | built | water |
| --- | --- | --- | --- | --- |
| bare | **355** | 411 | 3 | 1 |
| vegetation | 49 | **719** | 2 | 0 |
| built | 59 | 437 | **273** | 1 |
| water | 61 | 554 | 6 | **148** |

Three things follow, and they are the most useful results in this phase:

* **The bare stratum is barely better than a coin toss.** 47.8 % of cells the map
  calls bare are bare at the sample point; the rest are vegetation. This is the
  sparse-vegetation boundary from the classification report, seen from the map's
  side rather than the reference's. The map's bare class and the reference's bare
  class disagree on half the cells the map assigns to bare.
* **The built and water strata are mostly vegetation at 10 m.** Only 36.9 % of
  built-stratum cells and 20.7 % of water-stratum cells are built or water at the
  point. That is the signature of a 250 m cell class applied to features much
  smaller than a cell, plus the balanced prior. It does not mean the map's built
  and water polygons are in the wrong places - producer's accuracy is 0.75-0.79 -
  it means the cells are over-claimed.
* **Vegetation is where everything else goes.** 49.1 % of built-stratum cells and
  63.5 % of water-stratum cells are vegetation at the point. Vegetation is the
  map's default answer for mixed cells, and it is right often enough that its
  user's accuracy is 0.83-0.93.

---

## 5. Changes between 2020 and 2025, with uncertainty

| class | 2020 | 2025 | change km² | conservative 95 % | resolvable? |
| --- | --- | --- | --- | --- | --- |
| Bare land | 69,521 | 34,537 | **−34,984** | −41,990 to −27,978 | yes |
| Vegetation | 199,994 | 234,062 | **+34,068** | +26,955 to +41,181 | yes |
| Built-up | 3,064 | 3,431 | +366 | −1,125 to +1,858 | **no** |
| Water bodies | 1,800 | 2,351 | +551 | +101 to +1,001 | yes, barely |

The interval for a difference combines the two independent yearly intervals in
quadrature and is therefore conservative - it ignores the fact that most of the
landscape is the same in both years, which would narrow a paired interval.

Two results matter:

* **Bare land halves, and the change is far outside sampling error.** That is a
  statement about the Dynamic World reference, not about the ground (Section 6).
* **Built-up change is not resolvable with this sample.** A +366 km² change
  against a ±1,500 km² interval is a null result, and it is reported as one. Any
  claim that built-up expanded by a specific amount between 2020 and 2025 cannot
  be supported by this design; the map's built counts (+998 km²) are prior-driven
  and do not help.

---

## 6. The bare-land change is a reference statement, not a ground statement

The design-based estimate says the Dynamic World reference classifies half as much
bare land in 2025 as in 2020 (69,521 → 34,537 km²). Dynamic World's own
composition says the same thing (71,428 → 37,346 km²). The map says the same thing
(75,770 → 38,967 km²).

Agreement among three numbers is expected here, because all three derive from the
same labels. It is **not** three independent confirmations.

The spectral evidence is examined separately in `52_transition_evidence.py`: for
sample points that the reference calls bare in 2020 and vegetation in 2025, does
the study's own dry- and wet-season NDVI rise and BSI fall? That is the only
available test of whether the label change corresponds to a surface change, and
it is reported in `lulc_change_assessment.md`. The answer is "partly", which is
why this phase describes the bare change as a candidate transition with a measured
spectral signature rather than as vegetation recovery.

---

## 7. What would change these numbers

* **A different reference.** Every area here is Dynamic World's view. WorldCover
  agrees with Dynamic World on 75.5 % of the same points, so a WorldCover-based
  estimate would move the rare classes by a comparable fraction of their area.
* **A different cell size.** At 250 m the rare classes are aggregated into cells;
  at 10 m the water and built fractions would be measured directly. The estimate
  is already point-referenced at 10 m, so the cell size affects the strata and the
  map, not the estimate.
* **More points.** 110 per stratum gives ±4.8 % worst-case standard error within a
  stratum. Doubling the sample would narrow built-up's interval enough to resolve
  a +366 km² change, but it would not make the reference more correct.
