# Independent accuracy of the four-class RF maps

This report scores the Phase 04 RF maps (2020, 2025) against the Phase 05
independent visual reference: design-weighted confusion matrices, overall
accuracy, kappa, per-class user's/producer's accuracy, F1, uncertainty
intervals, and design-based reference areas. It is the independent-accuracy
answer to Phase 04's Dynamic-World-agreement numbers, which are **not**
independent accuracy and are kept strictly separate.

* Estimator: design-weighted (two-phase), `w_hs = A_hs / m_used` after
  excluding uncertain/unobservable points and renormalising within stratum.
* Intervals: 95 % from 2,000 stratified bootstrap resamples (resample within
  stratum, renormalise, recompute).
* Not field validation. See `independent_reference_assessment.md`.

Figures: `figures/fig_independent_accuracy.png`,
`figures/fig_independent_confusion.png`, `figures/fig_independent_areas.png`.
Tables: `tables/t_independent_accuracy.md`,
`tables/t_independent_confusion.md`, `tables/t_independent_areas.md`.
Data: `data/_accuracy.json`, `accuracy/accuracy_stats.csv`,
`accuracy/independent_areas.csv`, `confusion/*.csv`.

---

## 1. Overall accuracy and kappa

| year | OA (95 %) | kappa (95 %) | used / sampled | OA change vs other year |
| --- | --- | --- | --- | --- |
| 2020 | **0.734** (0.677-0.784) | **0.476** (0.381-0.564) | 425 / 448 | - |
| 2025 | **0.556** (0.483-0.638) | **0.173** (0.100-0.259) | 413 / 448 | **-0.177** (-0.266 to -0.085) |

The RF map reproduces the independent reference reasonably in 2020 (OA 73 %,
kappa 0.48) but substantially worse in 2025 (OA 56 %, kappa 0.17). The OA
difference between years is resolvable (interval excludes zero). For context,
Phase 04's RF-DW *agreement* was 0.726 (2020) and 0.844 (2025): agreement with
Dynamic World went up in 2025 while agreement with the independent reference
went down. That divergence is the central accuracy finding of Phase 05.

---

## 2. Weighted confusion matrices (RF map vs independent reference)

Rows = RF map class (stratum); columns = independent reference. Cells show
estimated area (km2) with point counts in brackets. Rows sum to the RF map
class area; columns sum to the independent-reference area.

### 2020

| map \ ref | Bare land | Vegetation | Built-up | Water bodies | row total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bare land | 60,824 (87) | 14,244 (21) | 702 (2) | 0 (0) | 75,770 |
| Vegetation | 46,525 (38) | 135,602 (69) | 0 (0) | 1,185 (1) | 183,313 |
| Built-up | 1,776 (29) | 1,470 (23) | 3,318 (55) | 0 (0) | 6,564 |
| Water bodies | 2,846 (39) | 4,275 (44) | 12 (1) | 1,600 (16) | 8,733 |
| **total** | 111,971 | 155,592 | 4,031 | 2,785 | 274,380 |

### 2025

| map \ ref | Bare land | Vegetation | Built-up | Water bodies | row total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bare land | 28,264 (86) | 9,968 (20) | 67 (1) | 668 (1) | 38,967 |
| Vegetation | 98,200 (52) | 119,820 (51) | 0 (0) | 0 (0) | 218,021 |
| Built-up | 3,288 (44) | 1,307 (17) | 2,967 (44) | 0 (0) | 7,563 |
| Water bodies | 3,043 (35) | 5,079 (49) | 70 (2) | 1,638 (11) | 9,831 |
| **total** | 132,796 | 136,174 | 3,105 | 2,306 | 274,381 |

Read the dominant cells: in 2020 the biggest error mass is the map's water
class spread over reference bare/vegetation (8,121 of 8,733 km2) and the map's
bare class on reference vegetation/built (14,946 of 75,770 km2); in 2025 the
dominant failure is the map's vegetation class on reference bare
(98,200 of 218,021 km2, 52 of 103 points).

---

## 3. Per-class accuracy and reference areas

| year / class | user's acc. (95 %) | producer's acc. (95 %) | F1 (95 %) | ref area km2 (95 %) | map area km2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| **2020** | OA 0.734, kappa 0.476 | | | | |
| Bare land | 0.803 (0.714-0.883) | 0.543 (0.474-0.612) | 0.648 (0.580-0.712) | 111,971 (98,445-127,426) | 75,770 |
| Vegetation | 0.740 (0.666-0.806) | 0.872 (0.834-0.907) | 0.800 (0.746-0.845) | 155,592 (139,909-168,913) | 183,313 |
| Built-up | 0.505 (0.409-0.602) | 0.823 (0.656-1.000) | 0.626 (0.531-0.721) | 4,031 (2,994-5,240) | 6,564 |
| Water bodies | 0.183 (0.102-0.280) | 0.574 (0.268-1.000) | 0.278 (0.158-0.405) | 2,785 (1,034-5,615) | 8,733 |
| **2025** | OA 0.556, kappa 0.173 | | | | |
| Bare land | 0.725 (0.617-0.828) | **0.213** (0.175-0.261) | 0.329 (0.276-0.391) | 132,796 (110,937-153,360) | 38,967 |
| Vegetation | 0.550 (0.459-0.651) | 0.880 (0.844-0.912) | 0.677 (0.598-0.755) | 136,174 (115,060-158,128) | 218,021 |
| Built-up | 0.392 (0.301-0.490) | 0.956 (0.899-1.000) | 0.556 (0.456-0.650) | 3,105 (2,394-3,860) | 7,563 |
| Water bodies | 0.167 (0.078-0.271) | 0.710 (0.373-1.000) | 0.270 (0.137-0.405) | 2,306 (941-4,068) | 9,831 |

### Class-level reading

* **Bare land.** 2020: good when the map says bare (UA 0.80) but it misses more
  than half the reference bare (PA 0.54); reference bare is much larger than
  the map's bare class (111,971 vs 75,770 km2). 2025: UA still 0.73 but PA
  collapses to 0.21 - the map's bare class catches only a fifth of the
  reference bare, because most reference bare is mapped as vegetation or
  built-up (98,200 + 3,288 km2). This is the single largest accuracy failure.
* **Vegetation.** Best-performing class in both years on the producer side
  (PA 0.87 / 0.88): almost all reference vegetation is inside the map's
  vegetation class. User's accuracy falls in 2025 (0.74 -> 0.55) because the
  class absorbs reference bare. Reference vegetation is *smaller* than the
  map's vegetation class in both years (155,592 vs 183,313; 136,174 vs
  218,021 km2).
* **Built-up.** High PA (0.82 / 0.96) with low UA (0.51 / 0.39): the map
  catches almost all reference built-up but labels many bare/vegetation cells
  as built. Small area (3-4k km2), wide intervals.
* **Water bodies.** Weakest class in both years: UA 0.18 / 0.17, F1 ~0.27.
  The map's water class (8,733 / 9,831 km2) is mostly reference bare or
  vegetation in the design weighting (seasonal water, sand/mud bars, flooded
  vegetation); reference water itself is only ~2-3k km2 with a wide interval.
  PA intervals reach 1.0 because few points are reference water.

### Bare vs vegetation, the pair that matters

| year | map bare -> ref bare | map bare -> ref veg | map veg -> ref bare | map veg -> ref veg |
| --- | ---: | ---: | ---: | ---: |
| 2020 (km2) | 60,824 | 14,244 | 46,525 | 135,602 |
| 2025 (km2) | 28,264 | 9,968 | **98,200** | 119,820 |

The bare/vegetation confusion is asymmetric and changes direction between
years: in 2020 the map under-calls bare (reference bare mostly sits in map
vegetation/built/water rows), in 2025 the map over-calls vegetation (reference
bare mostly sits in the map vegetation row). Part of this is the definitional
sparse-vegetation threshold (see Section 6); part is a genuinely weaker 2025
vegetation class.

---

## 4. Design-based reference areas and change

| class | indep. ref 2020 km2 (95 %) | indep. ref 2025 km2 (95 %) | change 2025-2020 (95 %) | Phase 04 DW change |
| --- | ---: | ---: | ---: | ---: |
| Bare land | 111,971 (98,445-127,426) | 132,796 (110,937-153,360) | **+20,825** (-5,066 to +46,087) | -34,984 |
| Vegetation | 155,592 (139,909-168,913) | 136,174 (115,060-158,128) | **-19,418** (-44,203 to +6,189) | +34,068 |
| Built-up | 4,031 (2,994-5,240) | 3,105 (2,394-3,860) | -926 (-2,280 to +380) | +366 |
| Water bodies | 2,785 (1,034-5,615) | 2,306 (941-4,068) | -479 (-3,852 to +2,097) | +551 |

No change is resolvable at 95 % (all intervals include zero), but the point
estimates run **opposite** to Phase 04's DW-based bare decrease / vegetation
increase, and the bare and vegetation intervals do not even overlap the Phase
04 point estimates. This is the contradiction that `revised_change_assessment.md`
works through; it is not smoothed over here.

Also note the level difference: the independent reference puts far more bare
land than DW in both years (111,971 vs 69,521 in 2020; 132,796 vs 34,537 in
2025) and far less vegetation. The two references disagree about the *level*
of bare/vegetation cover, not only about the trend - exactly what a
sparse-vegetation threshold difference predicts.

---

## 5. Uncertainty and sensitivity

| check | 2020 | 2025 |
| --- | ---: | ---: |
| points excluded (uncertain + unobservable) | 23 / 448 (5.1 %) | 35 / 448 (7.8 %) |
| excluded share of design area | 3.0 % | 8.8 % |
| OA if all excluded wrong / all correct | 71.4 - 74.4 % | 50.9 - 59.8 % |
| strict high/medium-confidence OA | 72.7 % (n=412) | 55.4 % (n=409) |
| unweighted sample OA (descriptive) | 53.4 % | 46.5 % |
| OA by confidence h / m / l | 0.657 / 0.468 / 0.538 | 0.664 / 0.361 / 0.250 |
| OA by HR alignment target / adjacent / stale | 0.651 / 0.451 / 0.453 | 0.477 / 0.373 / 0.481 |
| per-state OA range | 0.41 - 0.66 | 0.41 - 0.54 |

Exclusion bounds are narrow in 2020 and moderate in 2025; neither changes the
qualitative picture. Unweighted OA is much lower than weighted OA because the
design over-samples rare map strata (built, water), which are the classes the
map does worst on at a point. High-confidence points agree with the map far
more than medium-confidence points in both years, which supports the labels as
a coherent reference. In 2025, alignment does not show a simple stale-bad
pattern (target 0.477 vs stale 0.481), so the 2025 weakness is not explained
by stale high-resolution imagery alone, although only 48 of 448 2025 chips
fall inside the target window.

---

## 6. How much of the error is definition, not classification?

The independent reference applies the Phase 04 legend (bare includes sparse
vegetation) with an operational rule: isolated shrub/grass specks on otherwise
bare ground = bare; green cover dominating the point and the wet-season panel =
vegetation. The Phase 04 DW crosswalk, and the RF trained through it, maps
grass/shrub/cropland to vegetation whenever DW reports any of them. Evidence
phrases behind the 2025 map-vegetation / reference-bare labels frequently cite
"sparse", "shrub", "field" and "sand" (20 of 52 such labels mention sparse
cover, 29 mention shrub), i.e. exactly the cover-density boundary.

So the bare/vegetation cells in Section 2 mix two things that Phase 05 cannot
separate with this design: (a) a genuine map error (a cell with no meaningful
vegetation called vegetation, or vice versa), and (b) a legend/crosswalk
threshold difference on cells with 5-20 % cover. The report therefore does not
attribute the whole bare/vegetation confusion to the classifier, but it also
does not excuse it: the map and the reference use the same legend, and on the
reference's own reading the 2025 vegetation class is wrong about half its area.

---

## 7. What this report does and does not establish

**Establishes:** design-weighted accuracy of the RF maps against a
product-blind visual reference, with intervals and sensitivity bounds; per-class
UA/PA/F1; design-based reference areas and their (non-resolvable) change; the
2020 > 2025 accuracy drop as a resolvable difference.

**Does not establish:** field-validated accuracy; a paired 2020->2025 reference
transition matrix (separate cross-sections); a cause for the 2025 weakness
(classifier vs definition vs season); that any product is "right" where the
reference is uncertain (58 excluded point-years).

**Distinguish from Phase 04:** Phase 04's accuracy-like numbers are RF-DW
agreement (0.726 / 0.844) with Dynamic World as the reference. The numbers in
this report use an independent visual reference and are the only Phase 05
accuracy claims.
