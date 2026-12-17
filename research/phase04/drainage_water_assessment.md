# Drainage and surface water

Four things are routinely collapsed into one "water" layer, and Phase 04 keeps
them apart:

1. **mapped hydrography** - where channels are, whether or not they carry water;
2. **observed surface water** - where water was seen, with a permanence class;
3. **the map's water class** - a 250 m spectral class with a measured accuracy;
4. **the design-based water area** - the fraction of the landscape that is water
   at a sampled point.

They answer different questions and they differ by up to a factor of five. A dry
channel is a drainage feature and is never counted as a water body in this phase.

Script: `49_drainage_water.py`. Data: `data/_drainage_water.json`, table
`t_drainage_water.md`, figures `fig_drainage_water_base.png` and
`fig_drainage_water.png`.

---

## 1. Mapped hydrography

Source: the HydroRIVERS reach network, served in Earth Engine as
`WWF/HydroSHEDS/v1/FreeFlowingRivers` (24,233 reaches intersect the bounding
rectangle; `LENGTH_KM`, `DIS_AV_CMS`, `RIV_ORD`). The original
`WWF/HydroRIVERS/HYDRO_RIVERS_v10` asset id is not resolvable in this project, so
the HydroSHEDS service of the same network is used; the reach geometry and
attributes are the same lineage. That substitution is recorded rather than hidden.

| state | channel km | of which major (>100 m³/s) | density km per 1,000 km² |
| --- | --- | --- | --- |
| Sokoto | 6,803 | 165 | 204.5 |
| Kebbi | 7,955 | 500 | 215.0 |
| Zamfara | 7,354 | 0 | 212.5 |
| Katsina | 5,234 | 0 | 212.7 |
| Jigawa | 6,674 | 0 | 276.8 |
| Yobe | 11,067 | 39 | 240.0 |
| Borno | 18,250 | 124 | 244.4 |
| **sum of states** | **63,336** | **828** | **231** |

The sum of states is an upper bound on the network length inside the seven states,
because a reach that crosses a boundary is counted in both. The bounding-rectangle
total is 117,132 km and is **not** used: the rectangle includes parts of Niger,
Benin, Cameroon and Chad.

Two features of the table matter:

* **Drainage density is remarkably uniform** - 205 to 277 km per 1,000 km² - across
  states whose rainfall ranges from about 500 to 900 mm. This is a property of the
  vector network (a globally consistent, DEM-derived channel extraction) more than
  of the terrain; it means drainage density cannot be used here as a proxy for
  runoff or aridity.
* **Almost all channels are minor.** 828 km of 63,336 km (1.3 %) exceed 100 m³/s
  mean discharge, and they are concentrated in Kebbi and Sokoto (the Niger),
  Borno (the Chari system and Lake Chad inflow) and Yobe (the Komadugu Yobe). A
  map that treats "hydrography" as "water" would call 98.7 % of the network a
  water body. That is the error this section exists to avoid.

---

## 2. Observed surface water

JRC Global Surface Water, occurrence 1984-2021, read as area fractions at 250 m:

| class | share of study area | km² |
| --- | --- | --- |
| permanent (occurrence ≥ 75 %) | 0.568 % | 1,558 |
| seasonal (25-75 %) | 0.161 % | 442 |
| ever wet (`max_extent`) | 2.007 % | 5,506 |

By state, permanent water is concentrated in Kebbi (1.90 % of the state, about
720 km² - the Niger and Kainji system) and is below 0.3 % in Zamfara, Jigawa,
Yobe and Borno. Seasonal water is largest in Kebbi (0.20 %) and Borno (0.15 %),
the two states with large floodplains (the Niger and the Lake Chad basin).

The Phase 03 MNDWI frequency rule gives the study-year view, which is not the same
thing:

| window | any water | persistent water |
| --- | --- | --- |
| wet 2020 | 3.41 % | 0.75 % |
| dry 2020 | 0.80 % | 0.49 % |
| wet 2025 | 3.14 % | 0.45 % |
| dry 2025 | 0.88 % | 0.52 % |
| wet range 2020-2025 | 1.44 - 4.09 % | 0.30 - 0.75 % |
| dry range 2020-2025 | 0.70 - 0.98 % | 0.43 - 0.54 % |

"Any water" is the share of the window with at least one water detection; it is
three to four times larger in the wet season than the dry, which is the seasonal
floodplain signal. "Persistent" is water detected in most clear observations and
is stable at 0.3-0.75 % across all twelve windows, which is the right order for
permanent water.

---

## 3. The map's water class is not a water area

| source | water area 2020 | water area 2025 | basis |
| --- | --- | --- | --- |
| four-class map count | 8,733 km² (3.18 %) | 9,831 km² (3.58 %) | 250 m cells painted water |
| design-based estimate | 1,800 km² (0.66 %) | 2,351 km² (0.86 %) | point-referenced at 10 m |
| JRC permanent + seasonal | 1,999 km² (0.73 %) | - | 30 m occurrence, 1984-2021 |
| JRC permanent only | 1,558 km² (0.57 %) | - | as above |

**Two independent products agree with the design-based estimate and not with the
map.** JRC's permanent-plus-seasonal water is 1,999 km²; the probability sample
says 1,800 km² in 2020 with a 95 % interval of 1,522-2,088. The map says 8,733.
The map is 4.4-4.8× too high, and the probability sample's interval contains the
JRC figure. That is the strongest cross-check in Phase 04: the estimator and an
independent 30 m product converge on the same answer, and the map does not.

The cause is the balanced training prior plus 250 m cell aggregation (see
`area_estimation_report.md` §3). A river cell is painted water in full even where
water covers a fraction of it, and the classifier was never penalised for
over-assigning water during training.

This does not make the map's water polygons useless: producer's accuracy is 0.99-
1.00, so essentially all reference water is inside cells the map called water. It
makes the map's water *area* unusable, which is why no area statement in this
phase is taken from it.

---

## 4. Relationship between drainage, water and bare-land change

Across the seven states (n = 7, one realisation each):

| association | Pearson r | 95 % interval | Spearman |
| --- | --- | --- | --- |
| drainage density vs bare-share change | −0.18 | −0.82 to +0.66 | +0.18 |
| drainage density vs seasonal-water share | −0.14 | −0.81 to +0.68 | +0.11 |

Both intervals span zero and the Pearson and Spearman statistics disagree in
sign, which is what happens when seven points contain no structure. **No
association is claimed.** The table is reported because the brief asks for the
relation to be examined, and the honest answer is that seven state-level values
cannot separate drainage from rainfall, soils, population or the classifier's own
behaviour.

What can be said descriptively:

* the states with the largest bare-share decline (Yobe −23.3 points, Sokoto −19.2,
  Jigawa −18.8) are not the states with the highest drainage density (Jigawa is
  highest, but Yobe is third and Sokoto is lowest), and Kebbi - the state with by
  far the most permanent water - has one of the smallest declines (−8.8);
* Kebbi is also the state where the dry-season NDVI/rainfall relationship breaks
  down (r = +0.14, `rainfall_vegetation_analysis.md` §4), consistent with its
  dry-season greenness being a floodplain signal rather than a rainfall signal.

Neither observation is a mechanism. They are the kind of pattern that would need
sub-state data and several dates to test.

---

## 5. Wet and dry, permanent and seasonal

The three layers separate permanence in three different ways, and none of them is
a substitute for the others:

* **JRC** gives a 37-year recurrence class at 30 m. It says where water is
  reliably present (1,558 km²) versus intermittently present (442 km²). Its epoch
  ends in 2021, so it cannot describe 2025.
* **Phase 03 MNDWI** gives a per-window frequency at 10-20 m. It shows the
  seasonal floodplain expanding from 0.8 % (dry) to 3.4 % (wet) of the area, and a
  persistent core that does not move.
* **The four-class map** gives a single class per cell per year, with no
  permanence information at all. Its water change (+1,098 km² by map count,
  +551 km² design-based) is within the range of seasonal variation in the MNDWI
  series and cannot be read as a permanent gain.

The design-based water increase of +551 km² (interval +100 to +1,002) is small and
borderline. It is consistent with 2025 having slightly more surface water in the
mapped window, but it is not evidence of a permanent change in the water regime,
and it is not used as one.

---

## 6. Limitations

* **Hydrography is not observed flow.** The network is DEM-derived and static; it
  does not say whether a channel was wet in 2020 or 2025. Lake Chad's shrinkage
  and the seasonal Komadugu Yobe flood are not represented in it.
* **JRC ends in 2021.** For 2025 the only study-year water evidence is the MNDWI
  frequency and the map class.
* **The MNDWI rule is index-based**, with a fixed threshold inherited from Phase
  03. The Harmattan test shows the mask threshold moves MNDWI by 0.002-0.004
  (toward less water under a stricter mask), so the water frequency is slightly
  sensitive to haze but not enough to explain the map's over-prediction.
* **Boundary double counting.** State lengths sum to an upper bound; the
  study-area total is not exactly the sum of states.
* **No flow or gauge data.** Discharge is the HydroRIVERS long-term mean, not a
  study-period measurement.
