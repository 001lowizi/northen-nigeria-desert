# Phase 04 summary

Phase 04 replaces the seven-class product with a four-class one, adds a
probability sample and design-based areas, re-tests the rainfall result, tests
Harmattan sensitivity, and separates change from seasonality and classifier
behaviour. It stops at this checkpoint: no manuscript is written.

The short version: **the map can be simplified without retraining, but its pixel
counts are not areas; the reference says bare land halved; only part of that is a
surface change; and the strongest independent check in the phase is that
design-based water and JRC water agree while the map does not.**

---

## 1. Four classes, and how the crosswalk was proved

Legend: **bare** (soil, sand, rock, sparse vegetation), **vegetation** (grass,
shrub, woodland, trees, cropland), **built-up**, **water**. Drainage is a separate
geographic layer, never a class.

Dynamic World was collapsed as 0→water; 1,2,3,4,5→vegetation; 6→built; 7→bare;
8 (snow) masked. **Flooded vegetation (DW 3) is vegetation**, reversing Phase 03;
that choice moves 2,204.5 km² (0.80 %) in 2020 and is quantified in
`t_crosswalk.md`. The seven-class Phase 03 labels collapse through `SEVEN_TO4`.

The aggregation was tested, not assumed. On spatially blocked CV:

| model | 2020 OA | 2025 OA |
| --- | --- | --- |
| Phase 03 7-class, scored as 7 classes | 0.626 | 0.625 |
| Phase 03 7-class, collapsed to 4 classes | **0.801** | **0.818** |
| retrained 4-class, 400/class | 0.787 | 0.821 |
| retrained 4-class, subtype-balanced | 0.812 | 0.822 |

Collapsing the existing model gains about 0.18 OA; retraining on four classes
does not beat the collapse by a meaningful margin, and the subtype-balanced
retrain buys +0.011/+0.004 by dropping bare recall to about 0.50-0.54. **The
mapped product is therefore the Phase 03 model with collapsed output.** Kappa is
0.672 (2020) and 0.700 (2025). Per-class P/R/F1 and both confusion matrices are in
`lulc_classification_report.md` and `fig_accuracy_confusion.png`.

The weak classes are unchanged: bare↔sparse vegetation is the dominant confusion,
and vegetation↔built is the second. Four classes do not remove the boundary
problem; they make it visible.

---

## 2. The probability sample changes the area statement

The Phase 03 training sample was balanced, so its class proportions were a
property of the design. Phase 04 draws an independent sample stratified by
**state × map class** (28 strata), 110 points per stratum, 3,079 points per year,
seed 2024, reference read at 10 m, 100 m training exclusion (zero points dropped).
Design-based estimates with 2,000-replicate stratified bootstrap intervals:

| class | 2020 km² | 2025 km² | change | 95 % interval |
| --- | --- | --- | --- | --- |
| Bare land | 69,521 | 34,537 | −34,984 | −42,009 .. −27,959 |
| Vegetation | 199,994 | 234,062 | +34,068 | +26,955 .. +41,180 |
| Built-up | 3,064 | 3,431 | +366 | −1,125 .. +1,858 |
| Water | 1,800 | 2,351 | +551 | +100 .. +1,002 |

Overall accuracy under the design is 0.726 [0.705, 0.747] for 2020 and 0.844
[0.830, 0.859] for 2025. The 2025 figure is higher partly because the 2025 map is
mostly vegetation, the easiest class, not because the map improved.

The distortion is concentrated in the rare classes:

| class | map count / estimate, 2020 | 2025 |
| --- | --- | --- |
| Bare | 1.09× | 1.13× |
| Vegetation | 0.92× | 0.93× |
| Built-up | 2.14× | 2.20× |
| Water | **4.85×** | **4.18×** |

Water user's accuracy is 0.207 (2020) and 0.193 (2025): four out of five cells the
map calls water are vegetation at an independent 10 m point. Built-up user's
accuracy is 0.369/0.354. Producer's accuracy stays high (water 1.00/0.99, built
0.79/0.75), so the features are in the right places but the cells over-claim
them. **Map counts are never used as areas in this phase.**

Cross-check: Dynamic World's own composition at the 250 m grid gives 71,428 km²
bare, 2,550 built and 1,925 water for 2020, and the estimator lands within 3 %, 20 %
and 6.5 % of those. JRC permanent + seasonal water is 1,999 km² against the design
estimate 1,800 [1,522, 2,088]. The estimator and an independent 30 m product
converge; the map's 8,733 km² does not.

---

## 3. The rainfall result survives, with caveats

Phase 03's `r = +0.84` between dry-season NDVI and antecedent wet-season rainfall
is reproduced exactly: **r = +0.845** (Fisher 95 % +0.106 to +0.983), Spearman
+0.829, n = 6 years. It is not an NDVI artefact: EVI +0.928, SAVI +0.832, BSI
−0.795. It is not a lag: same-year wet +0.845, previous-year wet −0.510, partial
controlling for the previous year +0.785.

The decomposition is the useful part. Pooled across state-years r = +0.558;
within-state +0.612; between-state +0.512. The relationship is therefore not only
a north-south rainfall gradient, but it is weaker inside states than the
six-point study-area value suggests. The wet-season panel has a within-state
r = −0.082, i.e. no relationship, which is expected because wet-season NDVI is
rain-driven at the same time.

Caveats, stated in `rainfall_vegetation_analysis.md`: six years, one realisation,
no causal claim, and Kebbi breaks the pattern (dry-season r = +0.14, consistent
with floodplain greenness rather than rainfall).

---

## 4. Harmattan dust does not drive the result

Dry 2025 was much dustier than dry 2020: mean absorbing aerosol index +0.84 versus
−0.64, and 41.0 % versus 1.4 % of days above AAI 1. A stricter Cloud Score+
threshold (0.80 versus the adopted 0.60) raises dry NDVI by +0.0014 (2020) and
+0.0027 (2025), lowers MNDWI by 0.002-0.005, and leaves the state ranking
identical (Spearman 1.0). Observation retention is 96.5 % and 92.9 %, so the
stricter mask is affordable. The 2020→2025 dry NDVI change is +0.0068 at 0.60 and
+0.0081 at 0.80: same sign, slightly larger under the strict mask.

What is not established: the composites are masked, not dust-corrected. A
homogeneous dust layer that preserves spectral shape would survive both
thresholds. No reflectance screen is used because rejecting bright pixels would
delete the bare and sandy surfaces the study maps.

---

## 5. What changed, and what the change is not

Design-based transitions: 82.0 % of the area keeps its class. The largest flows
are vegetation→vegetation 192,243 km², bare→vegetation 41,431, bare→bare 28,169
and vegetation→bare 6,312. The map's matrix shows only 75.1 % stable and a larger
vegetation→bare flow (11,687), which is the 250 m instability that point sampling
removes.

The change is spatially concentrated. 365 25 km blocks have at least 50 changed
cells; the top five are 76 %, 72 %, 68 %, 63 % and 62 % changed, all dominated by
bare→vegetation, in north-west Sokoto/Zamfara and a belt from Jigawa through Yobe
into Borno. All top-40 blocks except four are bare→vegetation.

**Spectral test on the reference transitions.** For the 435 points whose
reference label goes bare→vegetation, the study's own composites show dry NDVI
+0.016, wet NDVI +0.050 and BSI −0.003. The reverse transition (92 points) shows
dry −0.016, wet −0.015 and BSI +0.007. The direction is right. The strength is
not: only 23.0 % of bare→vegetation points rise in both seasons beyond the ±0.02
dead band, against 11.3 % of stable bare points.

**Season and persistence.** Dry NDVI change is +0.0068 and wet +0.0352; dry EVI is
flat (−0.0008). The persistence screen puts 20.5 % of the area in two-season
increase, 7.6 % in two-season decrease and 72.0 % in the dead band or mixed. The
state split breaks the simple story: Sokoto 32.4 % and Zamfara 33.8 % persistent
increase, but Jigawa only 3.0 % despite one of the largest bare-share declines, and
Kebbi 17.1 % persistent decrease. **The label-change map and the two-season
condition-change map are not the same map.**

**Competing explanations tested:** rainfall fell 6.4 % while dry NDVI rose, so
rainfall cannot explain the greening (the fitted slope implies −0.013, observed
+0.0068); Harmattan dust does not explain it (Section 4); image quality differs
(2025 has 27-65 % more clear observations) and cannot be fully removed; the bare
class boundary is soft (user's accuracy 0.48). The defensible statement is a
wet-season productivity increase with a modest, spatially partial dry-season
component — not vegetation recovery, and not desertification.

**Built-up** change is not resolvable (+366 km², interval spans zero). **Water**
rises by 551 km² [100, 1,002], but the MNDWI wet/dry and JRC permanence evidence
put it within seasonal variation, not a permanent gain.

---

## 6. Drainage is not water

Hydrography (`WWF/HydroSHEDS/v1/FreeFlowingRivers`, the HydroRIVERS network;
24,233 reaches) totals 63,336 km across the states (an upper bound because
boundary-crossing reaches are counted twice). Only 828 km (1.3 %) exceed 100 m³/s.
Drainage density is nearly uniform at 205-277 km per 1,000 km², so it is a property
of the vector network, not an aridity proxy.

Observed water: JRC permanent 1,558 km² (0.57 %), seasonal 442 km² (0.16 %), ever
wet 5,506 km² (2.01 %). Phase 03 MNDWI "any water" is 3.41 % in wet 2020 and 3.14 %
in wet 2025, 0.80 % and 0.88 % in the dry seasons; persistent water is 0.75 % →
0.45 % (wet) and 0.49 % → 0.52 % (dry). The wet-season floodplain signal is
three to four times the dry-season one.

The relation between drainage density and bare-share change is r = −0.18
[−0.82, +0.66], Spearman +0.18, n = 7: no association is claimed. The drainage
map and the three water layers are in `fig_drainage_water.png`; the distinction
between mapped hydrography and observed water is the point of
`drainage_water_assessment.md`.

---

## 7. Failed tests and corrections, reported

* **Built-up change** is a null result, not a small positive.
* **The 2025 Borno fresh classification reduction** stalled for over 15 minutes;
  the Phase 03 cache was used. A fresh 2020 count agreed with the cache to
  0.2 km², and the local cache check shows 0.0 differences.
* **The persistence map tiles** timed out on every tile. The numeric screen is
  complete; the spatial pattern is carried by the four change maps.
* **The HydroRIVERS asset id** (`WWF/HydroRIVERS/HYDRO_RIVERS_v10`) is not
  resolvable in this project; the same network was read from
  `WWF/HydroSHEDS/v1/FreeFlowingRivers`. Recorded, not hidden.
* **Two study-area means were first reduced over the bounding rectangle**, which
  is only 51 % inside the seven states. Queries 48b and 44c recomputed them over
  the state union; the rectangle values are kept as `bbox_mean`. After correction
  the Phase 03 composites reproduce exactly (dry NDVI 0.2444→0.2512, wet
  0.2981→0.3333).
* **No independent ground reference exists.** Every accuracy and area statement
  is agreement with Dynamic World; the label-noise floor is 75.5 % (2020 sample)
  and 71.8 % (2025 sample) agreement between Dynamic World and WorldCover.

---

## 8. Deliverables

Reports: `phase04_methodology.md`, `lulc_classification_report.md`,
`sampling_design.md`, `area_estimation_report.md`,
`rainfall_vegetation_analysis.md`, `harmattan_sensitivity_report.md`,
`lulc_change_assessment.md`, `drainage_water_assessment.md`, this summary.

Figures (11): `fig_lulc_2020.png`, `fig_lulc_2025.png`,
`fig_accuracy_confusion.png`, `fig_class_areas.png`, `fig_transition_map.png`,
`fig_bare_change.png`, `fig_ndvi_condition_change.png`,
`fig_rainfall_vegetation.png`, `fig_drainage_water.png`,
`fig_change_hotspots.png`, `fig_harmattan_sensitivity.png`.

Tables (12): crosswalk, aggregation, sampling design, accuracy, areas,
transition, rainfall, Harmattan, hotspots, condition change, drainage, bare by
state.

Scripts: `40`-`52` in `research/phase04/scripts/`, all importing `p04_common.py`
for the legend, crosswalk and statistics. Data: `research/phase04/data/*.json`,
`class_2020.npy`, `class_2025.npy`.

---

## 9. The ten-point checkpoint

1. **Four-class legend and crosswalk** are fixed in `p04_common.py`, with DW 3 as
   vegetation and DW 8 masked; 2,204.5 km² of flooded vegetation moved in 2020.
2. **Aggregation was proved, not assumed**: collapsing the 7-class output gains
   0.175-0.193 OA; retraining does not beat it meaningfully.
3. **The mapped product is the collapsed Phase 03 model**, with blocked-CV OA
   0.801 (2020) / 0.818 (2025), kappa 0.672 / 0.700.
4. **Independent probability sampling** (state × map class, 110/stratum, 3,079
   points/year, seed 2024, zero training overlaps) gives design-based areas with
   intervals and an OA of 0.726 / 0.844.
5. **The map's pixel counts are not areas**: water is over-counted 4.85×/4.18×,
   built-up 2.14×/2.20×, and water user's accuracy is 0.21/0.19.
6. **The rainfall relationship is robust but descriptive**: r = +0.845
   [+0.106, +0.983], EVI +0.928, within-state +0.612, no lag, no causal claim.
7. **Harmattan dust is not the driver**: dry2025 was far dustier, yet the strict
   mask moves NDVI by ≤0.003 and leaves the state pattern unchanged.
8. **Bare land halves in the reference** (−34,984 km², interval excludes zero),
   with 41,431 km² bare→vegetation and 6,312 km² the other way; built-up change
   is not resolvable.
9. **The change is partly surface, partly label**: directionally supported by
   independent indices, but only 23 % of transition points rise in both seasons,
   and persistence is highest where the label change is not concentrated.
10. **Drainage is separate from water**: 63,336 km of channel, 1.3 % major;
    design-based water agrees with JRC, while the map's water area does not.

The phase stops here. No manuscript has been written. The next phase, if any,
would need independent reference data or a multi-date time series before any
claim about degradation, recovery or permanent water change could be made.
