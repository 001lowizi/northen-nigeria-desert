# Reassessment of the Phase 04 change findings

Phase 04 concluded, using Dynamic World (DW) as its reference: bare land
decreased strongly, vegetation increased strongly, built-up change was
inconclusive, water increased, bare->vegetation hotspots dominated the change,
rainfall and dry-season vegetation moved together, and wet-season greening was
better supported than persistent recovery. Phase 05 re-tests each of those
claims against the independent visual reference and the product comparisons.

The comparison is deliberately asymmetric and no claim is forced either way:

* Phase 04 numbers are **design-based with DW as reference**
  (`research/phase04/data/_change_assessment.json` etc.).
* Phase 05 numbers are **design-based with the independent visual reference**
  (`research/phase05/data/_accuracy.json`).
* RF/DW/WC **map pixel counts are not area estimates** and are shown only to
  locate the map's own position.
* Phase 05 does not re-analyse rainfall: the interpretation of the rainfall
  signal changes only if the vegetation/change interpretation changes, and it
  does (below). Existing Phase 04 spectral and rainfall results are treated as
  context, not re-derived.

---

## 1. Summary verdict table

| Phase 04 claim | Phase 05 evidence | verdict |
| --- | --- | --- |
| Bare land decreased 2020->2025 (-34,984 km2, CI excludes 0) | independent reference: bare **+20,825** (-5,066 to +46,087); interval includes zero and its point estimate is opposite | **not supported**; direction contradicted, no resolvable change either way |
| Vegetation increased (+34,068 km2, CI excludes 0) | independent reference: vegetation **-19,418** (-44,203 to +6,189) | **not supported**; direction contradicted, no resolvable change |
| Built-up change inconclusive (+366, CI includes 0) | independent reference: **-926** (-2,280 to +380), also includes zero | **agrees in kind** (inconclusive), opposite point direction |
| Water increased (+551 km2, CI excludes 0) | independent reference: **-479** (-3,852 to +2,097), includes zero | **not supported**; no resolvable change |
| Bare->vegetation hotspots dominate (36 of top 40 blocks) | hotspot blocks do correlate with RF bare->veg change (Spearman 0.70-0.91), but reference reads most transition-zone points as bare; RF-DW/WC disagreement is highest exactly there | **hotspots real as map behaviour, not as observed recovery** |
| Rainfall-vegetation relationship (dry NDVI r=+0.845, n=6) | not re-analysed; but the vegetation layer it correlates with is now in doubt as a *cover* measure | **retained as a within-DW/spectral relationship, weakened as a land-cover claim** |
| Wet-season greening better supported than persistent recovery | persistence fractions (20.5 % increase both seasons / 7.6 % decline / 72.0 % dead band) are from Phase 04 indices; independent reference cannot test persistence (separate cross-sections) | **not testable in Phase 05; keep as spectral, not cover** |

---

## 2. Bare decrease and vegetation increase

### 2.1 The two estimates side by side

| class | Phase 04 DW reference | Phase 05 independent reference | RF map pixels |
| --- | --- | --- | --- |
| bare 2020 | 69,521 (63,691-75,449) | 111,971 (98,445-127,426) | 75,770 |
| bare 2025 | 34,537 (30,820-38,511) | 132,796 (110,937-153,360) | 38,967 |
| bare change | **-34,984** (-42,009 to -27,959), significant | **+20,825** (-5,066 to +46,087), not significant | -36,803 |
| veg 2020 | 199,994 (194,078-205,734) | 155,592 (139,909-168,913) | 183,313 |
| veg 2025 | 234,062 (229,829-237,983) | 136,174 (115,060-158,128) | 218,021 |
| veg change | **+34,068** (+26,955 to +41,180), significant | **-19,418** (-44,203 to +6,189), not significant | +34,708 |

Three things are true at once:

1. **Level:** the independent reference sees far more bare land than DW in both
   years (111,971 vs 69,521; 132,796 vs 34,537) and far less vegetation. The
   two references disagree about how much of the Sahel is bare, which is the
   sparse-vegetation threshold (Phase 04's own legend says bare includes sparse
   vegetation; `DW_TO4` sends DW grass/shrub/cropland to vegetation).
2. **Trend:** DW says bare halved and vegetation grew; the independent
   reference says neither changed resolvably and the point estimates run the
   other way. The independent intervals do not even overlap the DW point
   estimates for bare and vegetation.
3. **Map:** the RF map follows DW's trend (bare -36,803, veg +34,708 km2),
   because RF was trained through the DW crosswalk. Agreement between RF and
   DW in 2025 (0.844) is therefore agreement with the reference Phase 04 used,
   not evidence that the trend is real.

### 2.2 What can be concluded

* **Do not publish "bare land decreased by ~35,000 km2" as an independent
  result.** It is a DW-reference estimate that an independent visual reference
  contradicts in direction.
* **Do not publish "vegetation increased by ~34,000 km2" either**, for the same
  reason.
* **Do publish the disagreement itself**: under the study's own legend, the
  estimated bare extent of the Sahel ranges from ~35,000 km2 (DW) to ~133,000
  km2 (independent visual reference) in 2025, and the trend sign depends on
  which reference is used. This is a defensible, novel methodological finding
  about legend/crosswalk sensitivity in dryland LULC change detection.
* The RF map's 2025 bare collapse (75,770 -> 38,967 km2) is the largest
  single-map change and is not corroborated by either reference.

---

## 3. Built-up

Phase 04: +366 km2 (-1,125 to +1,858), explicitly inconclusive. Phase 05
independent reference: -926 km2 (-2,280 to +380), also inconclusive, opposite
point direction. Both agree there is **no resolvable built-up change** over
2020-2025 at this sample size; the independent reference's built-up UA is low
(0.51/0.39) because the RF map over-maps built-up relative to the reference
(RF map built 6,564/7,563 km2 vs reference 4,031/3,105). Phase 04's cautious
wording ("inconclusive") is the one change claim that survives reassessment
essentially intact. Settlement growth over five years is below the detection
threshold of a 448-point/year sample.

---

## 4. Water

Phase 04: +551 km2 (+101 to +1,002), significant under DW reference, with the
map's water over-count already flagged (RF map water 4.85x/4.18x DW). Phase 05
independent reference: 2,785 -> 2,306 km2 (-479, -3,852 to +2,097), not
significant. So:

* the **increase is not independently supported**;
* reference water area sits between DW (1,800/2,351) and the RF map
  (8,733/9,831), confirming that the RF map over-maps water and DW under-maps
  seasonal water;
* water remains the weakest class in every product (RF water UA 0.18/0.17);
* seasonal-water disagreement is a top-3 hotspot type (5 of the top-20 RF-DW
  2020 blocks).

Safe statement: *water bodies are the least reliable class in all three
products; no water-area trend can be resolved with this design.*

---

## 5. Bare->vegetation hotspots

Phase 04: 36 of the 40 strongest change blocks were bare->vegetation, total
41,431 km2 bare->veg vs 6,312 km2 veg->bare, 82.0 % of the map stable.

Phase 05 findings:

* The hotspots are **real as map behaviour**: RF-DW and RF-WC disagreement
  correlates with the RF bare->vegetation share at Spearman 0.699/0.773/0.905,
  and the top disagreement blocks sit in Yobe and along the Niger - the same
  transition zone.
* The **independent reference does not read those zones as vegetation
  recovery**: of sample points whose display pixel is RF bare->vegetation, 42
  of 60 (2020 labels) and 55 of 76 (2025 labels) are reference **bare**; among
  2020 RF-bare points, those whose pixel flips to vegetation in 2025 are 53/69
  reference bare vs 29/35 for stable pixels - no enrichment of vegetation.
* Cause classification from the case studies and hotspot types: (a) sparse-
  vegetation cover-density boundary shifts, (b) seasonal water/sediment
  confusion, (c) classifier/feature behaviour on the 250 m grid, (d) genuine
  wet-season greening that a dry-season composite reads as class change.

So Phase 04's "bare->vegetation hotspots" should be re-described as
**bare/vegetation boundary hotspots**. The words "recovery", "regreening" and
"reversal of desertification" are not supported by the independent reference.

---

## 6. Rainfall-vegetation relationship

Phase 04 (retained as context, not re-analysed):

* wet-season rainfall 769.0 mm (2020) vs 719.7 mm (2025);
* dry NDVI +0.0068, wet NDVI +0.0352, dry EVI -0.0008 (index disagreement in
  the dry season);
* rainfall-dry NDVI r = +0.845 (n = 6 years), within-state r = +0.612;
* Harmattan strict mask shifts dry NDVI by only +0.0014/+0.0027, state ranks
  unchanged.

Phase 05 does not re-run these. What changes is their **interpretation**:

* The correlations are between rainfall and **spectral indices within the DW /
  composite record**. They remain valid as *product-internal* relationships.
* They can no longer be presented as "rainfall drives bare land / vegetation
  change" in a land-cover sense, because the land-cover change itself is not
  independently corroborated (Section 2). The vegetation increase Phase 04
  attributed partly to rainfall response is, under the independent reference,
  not an observed cover increase.
* The dry-season index disagreement (NDVI up, EVI flat) plus the reference's
  bare-heavy reading is consistent with **greening of the spectral signal
  without a class-level cover change** - i.e. Phase 04's own caveat that the
  change "is consistent with a boundary shift between sparse vegetation and
  bare soil, plus a wet-season productivity increase that Dynamic World reads
  as a class change" (`lulc_change_assessment.md`) is the interpretation Phase
  05 independently supports.

Safe statement: *rainfall and vegetation indices covary in the study period,
but the mapping from index change to land-cover class change is not
independently validated; the observed signal is at least partly productivity
and boundary shift, not cover conversion.*

---

## 7. Wet-season greening vs persistent recovery

Phase 04 persistence (Phase 04 indices, dead band 0.02, study-area union):
increase in both seasons 20.5 %, decline in both 7.6 %, mixed/within dead band
72.0 %; by state, Sokoto 32.4 % increase / Zamfara 33.8 % / Borno 22.7 %
increase vs Kebbi 10.8 % / Jigawa 3.0 % / Yobe 14.8 %, with Kebbi and Jigawa
highest on decline (17.1 % / 12.8 %).

Phase 05 **cannot test persistence**: the 2020 and 2025 independent subsamples
are separate cross-sections (only 47 rounded coordinates overlap by chance), so
there is no paired reference transition matrix and no reference-based
persistence statistic. The Phase 04 persistence result must therefore be
reported as a **spectral/product result**, with the Phase 05 caution that:

* the "increase in both seasons" population (20.5 %) is measured on indices,
  not on reference labels;
* the reference's cross-sectional areas show no resolvable cover change, so a
  20.5 % persistent-increase population cannot be mapped onto a 34,000 km2
  vegetation gain;
* the two statements can coexist only if most of the index increase is
  productivity/boundary shift within existing classes - which is exactly the
  wet-season-greening interpretation.

Phase 04's preference for "wet-season greening" over "persistent recovery" is
therefore **strengthened** by Phase 05, while the class-change framing around
it is weakened.

---

## 8. Revised conclusions suitable for a paper

**Supported by the independent reference:**

1. The four-class RF maps reproduce a product-blind visual reference with OA
   0.734 (2020) and 0.556 (2025), kappa 0.476 and 0.173; the 2025 drop is
   resolvable (-0.177, -0.266 to -0.085).
2. Vegetation is the most reliably mapped class (PA 0.87/0.88); bare land is
   the least reliably recovered in 2025 (PA 0.21); water is weakest overall
   (UA ~0.17).
3. No class-area change 2020->2025 is resolvable at 95 % under the independent
   reference, and the bare/vegetation point estimates run opposite to Phase 04.
4. Built-up change remains inconclusive, as Phase 04 said.
5. Product disagreement is structured along the bare/vegetation cover-density
   boundary (Spearman 0.70-0.91 with RF bare->veg change) and, second, on
   seasonal water.
6. Under the study's legend the bare extent is legend-dependent at the tens of
   thousands of km2 level: WC ~2-3k, DW 34-70k, RF 39-76k, independent visual
   reference 112-133k km2.
7. Wet-season greening / productivity increase is a better description of the
   observed signal than class-level vegetation recovery.

**Not supported / must be withdrawn or heavily qualified:**

1. Bare land decrease of ~35,000 km2 (2020->2025) as an independent finding.
2. Vegetation increase of ~34,000 km2 as an independent finding.
3. Water increase of ~551 km2 as an independent finding.
4. "Bare->vegetation" hotspot blocks read as vegetation recovery.
5. Any claim that RF is more accurate than DW - against the independent
   reference they are indistinguishable in 2020 and both weak in 2025.
6. Any accuracy claim based on RF-DW agreement (Phase 04's 0.726/0.844).

**Carry forward with the Phase 04 caveats intact:**

1. Rainfall-vegetation covariation as a spectral relationship.
2. Harmattan sensitivity as small and rank-stable.
3. Hydrography/water-body mapping as incomplete (JRC permanent 1,558 km2 /
   seasonal 442 km2 context, state hydrography sum 63,336 km).

---

## 9. What would resolve the contradiction (future work, not done here)

1. A vegetation-fraction threshold in the legend (e.g. >20 % cover = bare)
   applied consistently to RF, DW, WC and the reference - would separate
   definition from classification error.
2. A paired 2020/2025 reference design (same points, same imagery windows).
3. Field or very-high-resolution time-series validation of transition-zone
   blocks in Yobe and along the Niger.
4. A 2025 wet-season reference with fresh high-resolution imagery (Phase 05's
   2025 HR evidence is 74 % stale).

None of these was attempted in Phase 05, which stops at this checkpoint.
