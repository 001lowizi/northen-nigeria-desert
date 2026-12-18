# Independent reference assessment

This report describes what the Phase 05 independent reference is, how labels
were resolved, what evidence supports them, and how much confidence they can
carry. It does not claim field validation. The final labels are the reference
against which the RF map is scored; this report assesses their quality and the
known limitations before any accuracy number is quoted.

---

## 1. Sample implementation

| item | 2020 | 2025 | total |
| --- | ---: | ---: | ---: |
| parent Phase 04 sample | 3,079 | 3,079 | 6,158 |
| strata (state x RF map class) | 28 | 28 | 28/yr |
| subsample per stratum, seed 2026 | 16 | 16 | 16 |
| point-years selected | 448 | 448 | 896 |
| used in primary estimates | 425 | 413 | 838 |
| excluded (uncertain or unobservable) | 23 | 35 | 58 |
| of which uncertain (not forced) | 19 | 35 | 54 |
| of which unobservable | 4 | 0 | 4 |
| total area of strata (km2) | 274,379.6 | 274,380.7 | - |
| min distance to Phase 03 training point (km) | 0.259 | 0.233 | - |
| points within 0.10 km of training | 0 | 0 | 0 |

Strata and weights are inherited from the Phase 04 parent design
(state x map class; `N_hs/n_hs`), and Phase 05 adds a two-phase weight
`w_hs = A_hs / 16` used within stratum, renormalised to `A_hs / m_used` after
exclusions. The stratum areas sum by map class to the RF map's own areas
(2020: 75,769.8 / 183,312.6 / 6,564.5 / 8,732.7 km2 for bare / vegetation /
built / water; 2025: 38,966.7 / 218,020.6 / 7,562.7 / 9,830.7 km2), which is
the correct mapping of the RF map, not a design error.

**Design note.** The Phase 04 metadata says `n_per_stratum = 100`; the realized
sample has 110 per stratum. Phase 05 uses the realized parent sample, which is
what `_probability_sample.json` contains.

---

## 2. Evidence per point

| evidence panel | source | what it can decide |
| --- | --- | --- |
| high-resolution RGB, ~300 m across | Esri World Imagery Wayback (Maxar/WorldView/GeoEye, 0.3-0.5 m), nearest acquisition to the map dry-season window; 192 px at zoom 17 | structures, roofs, fields, trees, channels, permanent water |
| Sentinel-2 wet true colour, ~1.8 km across | Copernicus Sentinel-2 L2A SR Harmonized median composite, Cloud Score+ >= 0.60, 1 Jun - 1 Oct of the map year, all 896 points valid fraction 1.0 | vegetation presence/greenness, open water, seasonal flooding |
| (review/case only) S2 dry true colour | same method, dry-season window | dry-season soil/bare context |
| (review/case only) Landsat wet, ~1.8 km across | Landsat 8/9 Collection 2 L2 wet-season median | independent 30 m context for vegetation and water |

The blind pass-1 sheets show only HR (top) and S2 wet (bottom). Review sheets
show four stacked panels in the order HR, S2 wet, S2 dry, Landsat wet. Adjudication
sheets show the same four panels plus both candidate labels and their evidence.
No sheet carries the RF, DW or WC class, the state, the stratum or the
coordinates.

Chips are cached in the temp directory and are not committed. Esri attribution
("imagery (c) Esri, Maxar, Earthstar Geographics and contributors") and licensing
handling are recorded in `data/_evidence_metadata.json` and `data/_run51.log`.

### 2.1 Alignment and dating of the high-resolution imagery

| alignment | 2020 | 2025 |
| --- | ---: | ---: |
| target_window (1 Nov - 1 Mar) | 186 (41.5 %) | 48 (10.7 %) |
| adjacent (within 210 days) | 131 (29.2 %) | 69 (15.4 %) |
| stale (>210 days) | 131 (29.2 %) | 331 (73.9 %) |
| HR capture years | 2012-2021 (233 in 2020, 117 in 2021) | 2017-2026 (224 in 2025, 101 in 2024) |
| HR provider | Maxar (448) | Vantor (448) |

The 2025 Wayback release (2026-11-18) carries the newest imagery available, but
wall-to-wall 2025/26 dry-season coverage is sparse; 74 % of 2025 HR chips are
stale. This is the single largest evidence limitation for 2025 labels. The
reference therefore uses wet-season S2 as the primary vegetation test for both
years, with HR as sub-metre context for structures and land-cover type. In 2020
the HR evidence is much better dated (71 % target/adjacent).

The wet-season S2 panel is same-year for the map, but it is the same sensor as
Dynamic World (which itself is a Sentinel-2 product). The interpreter sees raw
true-colour reflectance, not a product label. There is no independent field
imagery or ground campaign.

---

## 3. Label pipeline and reliability

### 3.1 Passes and resolution

| statistic | 2020 | 2025 | total |
| --- | ---: | ---: | ---: |
| pass-1 records | 448 | 448 | 896 |
| pass-1 unobservable (class null) | 6 | 0 | 6 |
| review set | 78 | 90 | 168 |
| -- low / uncertain / unobservable required | 38 | 49 | 87 |
| -- random 10 % QC (seed 2027) | 40 | 41 | 81 |
| review records available | 78 | 90 | 168 |
| pass-1 / review agree | 45 | 60 | 105 |
| pass-1 / review disagree | 33 | 30 | 63 |
| adjudicated | 29 | 29 | 58 |
| unresolved (uncertain, excluded) | 2 | 1 | 3 |
| final unobservable (excluded) | 4 | 0 | 4 |
| final uncertain (excluded, candidate kept) | 19 | 35 | 54 |

Pass-1 class distribution and final reference distribution:

| class | 2020 pass1 | 2020 final (used) | 2025 pass1 | 2025 final (used) |
| --- | ---: | ---: | ---: | ---: |
| 1 bare | 202 | 193 | 222 | 217 |
| 2 vegetation | 160 | 157 | 158 | 137 |
| 3 built-up | 60 | 58 | 49 | 47 |
| 4 water | 20 | 17 | 19 | 12 |
| null / unobservable | 6 | excluded | 0 | excluded |

Two pass-1 null points (2020_0108, 2020_0432) were adjudicated to water and
bare respectively using S2 dry/Landsat context and are in the used set; four
unobservable points (2020_0233, 2020_0236, 2020_0263, 2020_0424) stay excluded.
That is an asymmetric outcome for visually similar blank-HR points and is one
reason the exclusion protocol is conservative: no uncertain label is forced,
but some adjudicated context-supported labels are kept.

Final confidence of used points: 2020 143 high / 269 medium / 13 low; 2025 143
high / 266 medium / 4 low. Unweighted sample agreement between the RF map and
the reference is 53.4 % (2020) and 46.5 % (2025); design-weighted agreement is
73.4 % and 55.6 % because the stratified design over-samples rare map strata
(built and water) relative to their design areas.

### 3.2 Exclusions by map stratum

| excluded points by map class | 2020 | 2025 |
| --- | ---: | ---: |
| 1 bare | 2 | 4 |
| 2 vegetation | 4 | 9 |
| 3 built-up | 5 | 7 |
| 4 water | 12 | 15 |
| total | 23 | 35 |

Exclusions are concentrated in the water and built strata, where the cells are
small and mixed; they are 5.1 % / 7.8 % of points but 3.0 % / 8.8 % of design
area. OA bounds if all excluded points were wrong vs all correct: 71.4-74.4 %
(2020) and 50.9-59.8 % (2025); both bounds leave the same qualitative picture.
Strict high/medium-only OA: 72.7 % (n=412) and 55.4 % (n=409).

---

## 4. Does the reference look internally consistent?

### 4.1 Confidence and alignment

| 2020 used points | n | unweighted RF agreement |
| --- | ---: | ---: |
| high confidence | 143 | 66 % |
| medium | 269 | 47 % |
| low | 13 | 54 % |
| HR target_window | 175 | 65 % |
| adjacent | 122 | 45 % |
| stale | 128 | 45 % |

| 2025 used points | n | unweighted RF agreement |
| --- | ---: | ---: |
| high confidence | 143 | 66 % |
| medium | 266 | 36 % |
| low | 4 | 25 % |
| HR target_window | 44 | 48 % |
| adjacent | 59 | 37 % |
| stale | 310 | 48 % |

High-confidence labels agree with the RF map much more often than medium
confidence labels in both years, as expected. Alignment does not show a simple
stale-good/fresh-bad pattern in 2025 (48 % target vs 48 % stale), so the 2025
weakness is not explained by HR staleness alone; but the low target-window count
still limits how confidently any single 2025 label can be defended from HR.

### 4.2 The 2025 weak-accuracy signal

The independent labels are internally consistent with the wet-season S2 colour
of each year. At the same-year wet-season chips, reference-bare points are
browner than reference-vegetation points in both years, and the separation is
not a 2025 artefact: mean red-minus-green at the chip centre is 36.7 vs 11.1
for 2020 bare vs vegetation and 37.4 vs 13.1 for 2025 bare vs vegetation. The
2025 RF map's own vegetation-class points are browner in 2025 (21.6) than the
2020 RF map's vegetation points (13.0), i.e. the map is labelling wetter-brown
cells as vegetation in 2025.

The 2025 map-class-2 (vegetation) points split almost evenly in the reference:
51 of 103 are reference-vegetation, 52 of 103 are reference-bare (design-weighted
row: 52 of 103 bare; 119,820 of 218,021 km2 vegetation, 98,200 of 38,967 km2
bare, 3,289 of 7,563 km2 built, 3,043 of 9,831 km2 water). Many of the
map-veg / reference-bare labels cite pale sandy or tan HR ground and orange-tan
wet S2, with "sparse", "shrub" and "field" in the evidence phrases (20 of 52
2025 map2->ref1 labels mention sparse cover; 29 mention shrub). This is
consistent with (a) the definitional tension in Section 5, (b) a 2025 wet-season
or classifier behaviour that is browner/mixed, or (c) small per-stratum n and a
genuinely weaker 2025 map. It is not an obvious join bug: labels, sample IDs,
weights, strata and product fields are internally consistent, and the same join
gives the expected 2020 pattern.

The honest statement is therefore: **the 2025 RF map reproduces the independent
visual reference substantially worse than the 2020 map (OA 0.556 vs 0.734,
kappa 0.173 vs 0.476; OA change -0.177 [-0.266, -0.085]), and the dominant
failure is bare-vs-vegetation in the 2025 map's vegetation class.** The
independent reference cannot fully separate a weak 2025 classifier from a
definitional sparse-vegetation threshold and 2025 seasonal/imagery effects, so
the 2025 accuracy is reported with that ambiguity rather than attributed to one
cause.

---

## 5. The sparse-vegetation definitional tension

Phase 04 defines bare land to include sparse vegetation and states that "sparse
cover is bare land by definition here" (`phase04_methodology.md`). The Phase 05
protocol keeps that legend but makes the judgement operational: isolated shrubs
or grass tufts on otherwise bare ground at the cross are bare; green field,
grass or shrub cover dominating the point area and the wet-season panel is
vegetation.

The Phase 04 **crosswalk**, however, maps DW grass, shrub/scrub and cropland
classes to vegetation. So DW (and often the RF map trained on it) can call a
point vegetation with 5-15 % cover that the independent interpreter calls bare
under the study's own legend. This is not a Phase 05 change of legend; it is the
same legend read with a stricter cover threshold than the crosswalk allows.

Consequences, quantified where possible:

* Reference-bare is much larger than DW-bare: 111,971 km2 vs 69,521 km2 in 2020
  and 132,796 km2 vs 34,537 km2 in 2025 (independent vs Phase 04 DW design
  estimates), and larger than RF-map bare in 2025 (38,967 km2).
* Reference-bare is largest where the map says vegetation or built-up: in the
  2020 used points, 106 of 193 reference-bare points fall outside the RF bare
  stratum (38 vegetation, 29 built, 39 water); in 2025, 131 of 217.
* 2020 reference-bare within the RF bare stratum is 87 of 110 (79 %); in 2025
  the RF bare stratum is only 86 of 108 reference-bare (79 %), but the 2025 RF
  vegetation stratum contains 52 reference-bare points out of 103.

The bare/vegetation confusion is therefore mostly definitional-threshold plus
classifier behaviour, not a simple mapping error. No Phase 05 report treats
bare-vegetation disagreement as automatically "the map is wrong"; it is
reported as a cover-density boundary whose location depends on the legend and
the reference's operational rule.

---

## 6. What the reference can and cannot support

**Can support:**

* design-weighted class areas for the four classes at the two sample years,
  with bootstrap intervals;
* design-weighted RF map accuracy (OA, kappa, UA/PA/F1) against an interpretation
  that is blind to all three products and to training labels;
* the same accuracy measures for DW and WC on the same points;
* point-level evidence phrases that explain specific disagreement cases;
* exclusion sensitivity bounds and confidence/alignment diagnostics.

**Cannot support:**

* field-validated accuracy or ground truth;
* paired 2020->2025 transition matrices (the two years are separate
  cross-sections; only 47 rounded coordinates overlap by chance/design);
* a statement that any product is "right" when the reference is uncertain
  (58 excluded point-years, 5 unresolved disagreements);
* a claim that sparse-vegetation cover-density confusion can be resolved without
  changing the legend or adding a vegetation-fraction threshold;
* a claim about 2025 HR-based land-cover change, since 74 % of 2025 HR chips
  are stale and the wet-season panel is a single composite.

---

## 7. Verdict on the reference

The reference is **usable as an independent, product-blind, image-based
reference with stated error and definitional limits**, not as ground truth.
Its strongest evidence is the 2020 set (well-dated HR, 71 % target/adjacent,
high-confidence OA pattern, 425 used points). Its weakest is 2025 bare-versus-
vegetation (48/69/331 alignment split, medium-confidence OA 36 %, map2/ref1
split near even, sparse-cover language in the majority of those labels).

The reference contradicts the Phase 04 DW-based 2025 bare-decrease / vegetation-
increase conclusion in point estimate and interval direction, and gives the RF
map a much lower 2025 accuracy than Phase 04's DW-agreement numbers. That
contradiction is carried forward as the central result of the reassessment, not
smoothed away. The protocol, the exclusion rules and the evidence records are
designed so the contradiction is auditable: sample IDs, coordinates, imagery
dates, evidence phrases and review/adjudication outcomes are all in `data/`.
