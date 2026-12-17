# Land-cover change, 2020 to 2025

Phase 03 reported a bare-land decline and left it there. Phase 04 can say more,
and it can also say what the decline is not.

**The result in one sentence:** the Dynamic World reference puts 34,984 km² less
bare land in 2025 than in 2020 (95 % interval −42,009 to −27,959), almost all of
it relabelled vegetation; the change is concentrated in a few 25 km blocks; it
has a weak but consistent spectral signature that is strongest in the wet season;
and it is not evidence of desertification, nor of ecological recovery.

Products: `fig_lulc_2020.png`, `fig_lulc_2025.png`, `fig_transition_map.png`,
`fig_bare_change.png`, `fig_ndvi_condition_change.png`, `fig_change_hotspots.png`;
tables `t_areas.md`, `t_transition.md`, `t_hotspots.md`, `t_bare_by_state.md`,
`t_condition_change.md`.

---

## 1. Areas and change, with uncertainty

Design-based estimates (`area_estimation_report.md`), not map counts:

| class | 2020 km² | 2025 km² | change | 95 % interval | resolvable |
| --- | --- | --- | --- | --- | --- |
| Bare land | 69,521 | 34,537 | **−34,984** | −42,009 .. −27,959 | yes |
| Vegetation | 199,994 | 234,062 | **+34,068** | +26,955 .. +41,180 | yes |
| Built-up | 3,064 | 3,431 | +366 | −1,125 .. +1,858 | **no** |
| Water bodies | 1,800 | 2,351 | +551 | +100 .. +1,002 | barely |

The two big classes move by about 17 % of the study area in five years. That is a
large change for land cover, and it is the first reason to treat the result as a
statement about the reference labels rather than about the ground.

The map counts tell the same story with a different magnitude (bare 75,770 →
38,967; vegetation 183,313 → 218,021; built 6,565 → 7,563; water 8,733 → 9,831).
They are not used as area statements; they are used for the spatial pattern in
Sections 3 and 4.

**Built-up change is a null result.** The map's +998 km² is prior-driven, and the
design-based +366 km² has an interval that spans zero. No claim of built-up
expansion is made.

---

## 2. The transition matrix

Design-based, from the 2020 and 2025 reference labels at the same sample points
(strata = state × map class; 3,079 points per year):

| from \ to | bare | vegetation | built | water | total 2020 |
| --- | --- | --- | --- | --- | --- |
| bare | **28,169** | **41,431** | 185 | 155 | 69,940 |
| vegetation | 6,312 | **192,243** | 332 | 589 | 199,476 |
| built | 36 | 180 | **2,914** | 0 | 3,130 |
| water | 20 | 208 | 0 | **1,607** | 1,835 |

Stable in both years: **224,933 km², 82.0 %** of the study area. The four
largest flows are vegetation→vegetation (192,243), bare→vegetation (41,431),
bare→bare (28,169) and vegetation→bare (6,312). Every other transition is below
600 km². Row totals differ from Section 1 by at most 0.6 % because a transition
requires a usable reference label in both years.

Three things follow:

* **The net bare decline is a two-way flow, not a one-way conversion.** 41,431 km²
  of bare became vegetation and 6,312 km² went the other way. The net −34,984 is
  the difference, and it is six times the reverse flow.
* **The map's transition matrix exaggerates instability.** It puts stable area at
  75.1 % against the design's 82.0 %, and its vegetation→bare flow at 11,687 km²
  against 6,312. Independent points at 10 m see more stability than 250 m cells
  classified twice. That is expected: a cell straddling a boundary can flip year
  to year while the point inside it does not.
* **The transition map is supported at the population level, not point by
  point.** Bare→vegetation is 41,431 km² with an interval that excludes zero, so
  the flow is real in the reference. Individual pixels on `fig_transition_map.png`
  are the model's spatial pattern and carry the map's bare user's accuracy
  (0.48), so the figure is used to locate change, not to measure it.

---

## 3. Where the change is

A 0.25° block (about 25 km, 2,601 cells at the 250 m grid) is called a hotspot
when at least 50 of its cells change class. 365 blocks qualify. The top blocks:

| rank | lon | lat | changed | dominant transition |
| --- | --- | --- | --- | --- |
| 1 | 6.61 | 12.52 | 75.9 % | bare → vegetation |
| 2 | 9.86 | 12.77 | 72.5 % | bare → vegetation |
| 3 | 6.61 | 12.77 | 67.5 % | bare → vegetation |
| 4 | 12.62 | 12.77 | 63.2 % | bare → vegetation |
| 5 | 9.36 | 12.77 | 61.6 % | bare → vegetation |

Of the top 40 blocks, 36 are dominated by bare→vegetation, one by
vegetation→bare, two by vegetation→water and one by water→vegetation. The mean
changed share of the top 40 is 56.1 %.

The map (`fig_change_hotspots.png`) shows two clusters: a north-west cluster on
the Sokoto/Zamfara border around 4-7° E, and a long belt from about 9° E through
Jigawa and Yobe into western Borno at 12-13.5° N. This is the same belt that
carries the sharpest bare-share declines by state:

| state | bare share 2020 | bare share 2025 | change (points) |
| --- | --- | --- | --- |
| Yobe | 57.8 % | 34.6 % | −23.3 |
| Sokoto | 31.8 % | 12.5 % | −19.2 |
| Jigawa | 32.4 % | 13.6 % | −18.8 |
| Zamfara | 16.2 % | 3.1 % | −13.1 |
| Katsina | 22.8 % | 9.9 % | −12.9 |
| Kebbi | 16.1 % | 7.3 % | −8.8 |
| Borno | 18.1 % | 12.5 % | −5.6 |

(These are map shares, for the geographic pattern only; the design-based total
is Section 1.)

A changing block is not a degrading block, and a block that goes from bare to
vegetation is not necessarily a block that got wetter or greener. Section 4 tests
that directly.

---

## 4. Does the bare→vegetation label change correspond to a surface change?

`52_transition_evidence.py` takes the 3,079 probability-sample points, groups
them by their 2020→2025 **reference** transition, and reads the study's own
seasonal NDVI and BSI at those points from the Phase 03 composites. This is
independent of Dynamic World: the indices are computed from Sentinel-2, not from
the label product.

| group | n | ΔNDVI dry | ΔNDVI wet | ΔBSI dry | both seasons up |
| --- | --- | --- | --- | --- | --- |
| bare stable | 425 | −0.000 | +0.024 | +0.003 | 11.3 % |
| **bare → vegetation** | **435** | **+0.016** | **+0.050** | **−0.003** | **23.0 %** |
| vegetation → bare | 92 | −0.016 | −0.015 | +0.007 | 3.3 % |
| vegetation stable | 1,655 | +0.006 | +0.019 | +0.005 | 18.9 % |
| built stable | 233 | +0.006 | +0.004 | +0.000 | 13.4 % |
| water stable | 107 | −0.025 | −0.043 | +0.029 | 14.0 % |

Reading the table:

* **The direction is right for bare→vegetation.** Mean dry and wet NDVI both rise
  and BSI falls slightly, which is the signature a real vegetation gain would
  leave. The reverse transition has the opposite signature, on 92 points.
* **The signal is much weaker than the label change.** Only 23 % of
  bare→vegetation points have NDVI up in both seasons beyond the ±0.02 dead band,
  against 11 % of stable bare points. Most of the transition is a label change
  with no strong two-season spectral change.
* **The label change is bigger than the spectral change.** A 41,431 km² flow
  accompanied by a mean dry NDVI change of +0.016 is not a transformation of the
  surface; it is consistent with a boundary shift between sparse vegetation and
  bare soil, plus a wet-season productivity increase that Dynamic World reads as
  a class change.
* **Water points look drier, not wetter** (NDVI down in both seasons, BSI up).
  That is the seasonal drawdown and mixed-pixel problem in the water class
  (`drainage_water_assessment.md`), not a water loss.

The honest verdict is **partial support**: the spectral evidence points the right
way for the group as a whole, but the two-season persistence is highest in
Sokoto and Zamfara, where the label change is not concentrated, and lowest in
Jigawa, where it is (Section 6). It does not support describing the change as
vegetation recovery. Two dates cannot distinguish a trajectory from a
fluctuation in any case.

---

## 5. Competing explanations, tested

### 5.1 Rainfall

Wet-season rainfall was 769.0 mm in 2020 and 719.7 mm in 2025, a **6.4 %
decrease**. Dry-season NDVI nevertheless rose by 0.0068. The six-year
rainfall–NDVI slope (`rainfall_vegetation_analysis.md`) implies that 6.4 % less
rain should have lowered dry NDVI by about 0.013, not raised it. Rainfall is
therefore not the explanation; if the slope is taken at face value, the
rainfall-adjusted greening is larger (+0.020), not smaller. The slope is fitted to
the same six years, so this is a bounded sensitivity, not a correction.

### 5.2 Image quality

2025 has more clear observations: 42.2 versus 33.1 valid observations per pixel in
the dry window (+27 %), and 25.7 versus 15.6 in the wet window (+65 %). More clear
days can change a median composite by admitting more of the season, and it
reduces residual cloud and haze. The effect cannot be quantified with this
design. It is a plausible contributor to a small positive NDVI shift and is
listed as an unresolved competing explanation, not as the cause.

### 5.3 Harmattan aerosol

The dry 2025 window was far dustier than dry 2020 (mean absorbing aerosol index
+0.84 versus −0.64; 41 % versus 1.4 % of days above AAI 1). A stricter cloud mask
(0.80 versus 0.60) raises dry NDVI by +0.0024 and leaves the state ranking
unchanged (Spearman 1.0). Haze therefore does not explain the greening: removing
hazier observations makes the surface look slightly greener, not less
(`harmattan_sensitivity_report.md`).

### 5.4 Season and phenology

This is the strongest competing explanation. Dry-season NDVI changed by +0.0068,
wet-season NDVI by +0.0352 — five times larger — and dry-season EVI did not change
at all (−0.0008). A land-cover conversion should appear in both seasons. A
productivity or phenology shift appears mainly in the wet season. The persistence
screen (Section 6) confirms that most of the area is within the dead band in at
least one season.

### 5.5 Classification behaviour

The bare class has a user's accuracy of 0.478: half the cells the map calls bare
are vegetation at an independent 10 m point. The class boundary is therefore
soft, and a modest change in the spectral mixture of a cell can move it across
that boundary. This does not invalidate the design-based change — that is
measured from reference labels at points, not from the map — but it does explain
why the map's bare→vegetation flow (47,528 km²) is larger than the design's
(41,431 km²) and why the transition map should not be read pixel by pixel.

---

## 6. Wet versus dry, persistent versus seasonal

Per-window change over the seven-state union (Phase 03 composites, recomputed and
matched to four decimal places by `48b_union_zonal.py`):

| window | NDVI 2020 | NDVI 2025 | change | EVI change |
| --- | --- | --- | --- | --- |
| dry | 0.2444 | 0.2512 | **+0.0068** | −0.0008 |
| wet | 0.2981 | 0.3333 | **+0.0352** | +0.0127 |

The pixel-level persistence screen uses a ±0.02 NDVI dead band and asks whether
dry and wet change agree in sign:

| persistence class | share of study area |
| --- | --- |
| decline in both seasons | 7.6 % |
| mixed, or within the dead band in at least one season | 72.0 % |
| increase in both seasons | **20.5 %** |

So about one fifth of the area has a two-season NDVI increase large enough to
clear the dead band, and 7.6 % has a two-season decrease. The remaining 72 % is
where a two-date comparison cannot separate condition change from season,
phenology or noise. The change maps (`fig_ndvi_condition_change.png`) show the
wet-season increase is broad, with the strongest green in Sokoto, Zamfara and
Borno and red patches on the Kebbi floodplain and around Lake Chad.

The state split is the most informative part, because it breaks the simple
"hotspot belt greened" story:

| state | decline both | mixed / dead band | increase both |
| --- | --- | --- | --- |
| Sokoto | 5.3 % | 62.3 % | **32.4 %** |
| Zamfara | 5.8 % | 60.4 % | **33.8 %** |
| Borno | 7.2 % | 70.1 % | 22.7 % |
| Katsina | 5.1 % | 73.7 % | 21.3 % |
| Yobe | 2.1 % | 83.2 % | 14.8 % |
| Kebbi | 17.1 % | 72.1 % | 10.8 % |
| Jigawa | 12.8 % | 84.2 % | **3.0 %** |

Jigawa has one of the largest bare-share declines (−18.8 points) and almost no
persistent NDVI increase (3.0 %); Sokoto and Zamfara have the largest persistent
increases and smaller declines. The label change and the two-season condition
change are therefore **not the same map**. Kebbi is the counter-case in the other
direction: 17.1 % persistent decline, consistent with the floodplain red patch in
the wet NDVI panel and with its weak rainfall–NDVI relationship
(`rainfall_vegetation_analysis.md`).

That divergence is the main reason this assessment does not call the bare decline
a vegetation recovery. Some of it coincides with a two-season NDVI rise; a large
part of it does not.

At the same time, the aggregate dry-season signal is a fifth of the wet-season
signal and the dry-season EVI signal is flat. The defensible statement is:
**a wet-season productivity increase with a spatially coherent but modest
dry-season component, strongest in the bare→vegetation belt** — not a
year-round vegetation recovery.

---

## 7. Water and built-up: changes that are not resolvable, and one that is

**Built-up** does not change resolvably (+366 km², interval −1,125 to +1,858).
The design-based transition flows into built-up are 185 km² from bare and 332 km²
from vegetation, both small. The map's built gain is larger and prior-driven. No
expansion rate is reported.

**Water** rises by 551 km² (interval +100 to +1,002) in the reference, but the
permanence evidence does not support reading it as a permanent gain:

* JRC permanent water is 1,558 km² and seasonal water 442 km² for 1984-2021; the
  2020 design estimate is 1,800 km², inside that combined envelope.
* Phase 03 MNDWI "any water" is 3.41 % in wet 2020, 3.14 % in wet 2025 (down),
  and 0.80 % → 0.88 % in the dry season (up). "Persistent water" moves 0.75 % →
  0.45 % in the wet season and 0.49 % → 0.52 % in the dry.
* The map's water class over-counts area by 4.2-4.9× because a 250 m cell
  containing a channel is painted water in full.

The +551 km² is therefore best described as slightly more water in the mapped
2025 windows, within the range of seasonal variation, not as a permanent
expansion. The design-based transition matrix puts 589 km² of vegetation→water
and 208 km² of water→vegetation, which is the same seasonal floodplain signal seen
from two directions.

---

## 8. What this assessment does not say

* **It does not say the Sahel is greening.** The reference labels less bare land;
  the dry-season condition is nearly unchanged; the wet-season signal is positive
  but could be phenology, image quality or a real productivity increase.
* **It does not say desertification reversed.** Bare land in this legend includes
  rock, sand and sparse vegetation; a decline in that class is not by itself an
  ecological improvement.
* **It does not give a rate.** Two dates five years apart give a difference, not
  a trend, and the 2020 and 2025 windows differ in observation count and dust.
* **It does not locate change to the pixel.** The hotspot blocks are 25 km and the
  transition map is the model's pattern; the measured flows are design-based.
* **It does not treat built-up or water change as resolved** beyond the intervals
  in Section 1.

The change is real in the reference product, spatially structured, directionally
supported by independent indices, and not attributable to rainfall or haze. That
is a stronger statement than Phase 03 could make, and a weaker one than
"vegetation recovered".
