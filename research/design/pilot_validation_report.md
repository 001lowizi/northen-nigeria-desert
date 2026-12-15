# Pilot Validation Report

**Study:** Spatiotemporal Dynamics of Land Use/Land Cover, Vegetation Degradation and Environmental Change across the Nigerian Sahelian Belt (2020–2025)
**Phase:** 02 — Research design and pilot validation
**Date:** 15 December 2026
**Scripts:** `scripts/11_pilot_validation.py` (composites, masks, sampling, thumbnails), `scripts/13_separability.py` (local analysis, 0 EE calls), `scripts/12_local_figures.py` (0 EE calls)
**Data:** `scripts/_pilot_validation.json`, `scripts/_separability.json`, `figures/pilot_*.png`

---

## 1. Verdict

**The pilot passes, with three design amendments and one rejected hypothesis.**

| Question | Answer |
|---|---|
| Is Sentinel-2 sampling depth sufficient at 10 m? | **Yes.** 21–44 clear observations per pixel in every window; 100 % of the pilot met the ≥ 3-observation validity rule. |
| Is the Cloud Score+ mask clean? | **Yes.** No visible cloud or shadow residue in any of the eight previews, and the dry-season composites — the hardest case, with Harmattan haze over bright sand — show no haze-driven artefacts. |
| Does s2cloudless over-mask bright bare ground, as hypothesised? | **No — not in this area.** It retains 9–17 % fewer observations than Cloud Score+ *uniformly across classes*, including tree cover; bare ground is not specially penalised. The hypothesis is rejected; the mask choice is retained for different, still valid reasons (§4). |
| Are the seven classes spectrally separable? | **Partly.** Water is separable from everything (F1 0.94). No land class pair is strongly separable at 10 m: grassland ↔ cropland (B 0.64), dense ↔ open woody (0.85) and built ↔ bare (0.91) are weak. Cropland — the majority class in the landscape — has F1 0.16. This confirms the reporting aggregation in the class framework and adds one new confusion (woody ↔ wetland). |
| Does the seasonal design capture phenology? | **Yes — in the rainfed core Sahel.** In a 482 km² reference box at MAP 481 mm, wet NDVI exceeds dry in both years (2020: 0.190 vs 0.171; 2025: 0.241 vs 0.166). In the floodplain pilot box the sign is unstable between years, which is a property of that box, not of the design (§3.4). |
| Is the pilot box representative of regional phenology? | **No, and it must not be treated as such.** It is a floodplain/irrigated mosaic. It was chosen for class diversity, and a separate rainfed box supplies the phenological evidence. |
| Can water be produced from the median composite? | **No.** At the same WorldCover water pixels, NDVI moved from −0.189 (dry 2020) to +0.349 (dry 2025); every land class moved by ≤ 0.07. Median suppresses intermittent water. Water needs its own rule (§5.5). |
| Ready for full-scale classification? | **Yes, subject to the amendments in §7 and review approval.** |

---

## 2. Pilot area

### 2.1 Definition

| Item | Value |
|---|---|
| Box | 10.15–10.45 °E, 12.45–12.75 °N (`ee.Geometry.Rectangle`, geodesic) |
| Area | **1,086 km²** |
| States intersected | Jigawa (entirely) |
| 2016–2025 mean annual rainfall (CHIRPS) | **567 mm** → rainfall stratum **S2, Sahel–Sudanian transition** |
| Landscape | Hadejia river corridor: floodplain, irrigated dry-season farmland (fadama), rainfed cropland, stabilized dune ridge with shrub, scattered settlements |

### 2.2 Why this box, and what it does not represent

It was selected because it is the only compact area in the transition stratum that contains **all eight WorldCover classes** and therefore exercises the whole legend, including permanent water and wetland, which purely rainfed areas lack. Measured WorldCover 2020 composition (30 m pixels, 1,239,267 total):

| WorldCover class | Project class | Share |
|---|---|---|
| 40 Cropland | agricultural | **67.1 %** |
| 30 Grassland | grassland/herbaceous | 11.2 % |
| 90 Herbaceous wetland | water & wetlands | 9.9 % |
| 20 Shrubland | open woodland/shrubland | 7.6 % |
| 10 Tree cover | dense woody | 2.0 % |
| 60 Bare/sparse | bare/sparsely vegetated | 0.9 % |
| 50 Built-up | built-up | 0.8 % |
| 80 Water | water & wetlands | 0.5 % |

Two consequences must be stated wherever these results are used:

1. **Class proportions are not extrapolable.** Cropland at 67 % and wetland at 10 % are far above the study-area averages. Only masking performance and separability transfer.
2. **The phenology is inverted relative to the regional norm** (§3.3). The box is hydrologically anomalous by design. It validates the *machinery*, not the *seasonal signal*.

---

## 3. Composite quality

### 3.1 Sampling depth and validity

| Window | S2 scenes (intersecting) | Scenes with Cloud Score+ | Mean clear obs / pixel (CS+) | Mean clear obs / pixel (s2cloudless) | Pixels meeting ≥ 3 obs |
|---|---|---|---|---|---|
| Dry 2020 (Nov 2020 – Feb 2021) | 46 | 46 | **27.4** | 25.2 | 100 % |
| Wet 2020 (Jun – Sep 2020) | 48 | 48 | **20.8** | 16.1 | 100 % |
| Dry 2025 (Nov 2025 – Feb 2026) | 72 | 72 | **44.0** | 37.7 | 100 % |
| Wet 2025 (Jun – Sep 2025) | 72 | 71 | **29.5** | 27.2 | 100 % |

The observation counts rise steeply between 2020 and 2025 (27 → 44 clear observations per pixel in the dry window) because of the Sentinel-2C addition and a denser acquisition plan. This is a **supply** asymmetry, not a quality asymmetry, but it has a consequence for the main study: the 2025 composites rest on roughly twice the evidence of the 2020 composites, so any 2020-vs-2025 change estimate must carry the sampling depth as a covariate or flag the shallowest 2020 pixels.

**Interpretation.** Even the weakest window (wet 2020, 20.8 clear observations per pixel) is seven times the validity threshold. The ≥ 3-observation rule is not the binding constraint in this landscape; the median composite is robust everywhere in the box.

### 3.2 Masking performance

Cloud Score+ (`cs_cdf ≥ 0.60`) retained 42–61 % of scene-observations per pixel. The eight previews (`figures/pilot_<window>_{rgb,ndvi}.png`) show no residual cloud, no cloud-shadow streaks and no haze veil; the dune ridge, the river channels, the irrigation blocks and individual settlements are all visible and crisp.

**The dry-season composites are the strong result.** This is the case the design was most worried about — Harmattan dust over bright sand. The dry 2020 and dry 2025 previews show clean separation of bright dune sand from senescent grass and from the dark floodplain, with no dust wash. If the mask had leaked haze, the dune field would be uniformly pale-blue; it is not.

The haze indicator behaves as expected and is small: mean blue/red ratio over the bare class was 0.588 (dry 2020), 0.663 (wet 2020), 0.552 (dry 2025) and 0.602 (wet 2025) — the wet windows are ~7–13 % hazier, consistently in both years. This is residual scattering rather than mask failure, and it is the reason NDVI is reported per class (§3.3) instead of as a single area mean.

### 3.3 Seasonal NDVI: the signal is unstable in sign, and that matters

| Window | Mean NDVI over the whole box |
|---|---|
| Dry 2020 | **0.350** |
| Wet 2020 | **0.282** |
| Dry 2025 | **0.328** |
| Wet 2025 | **0.350** |

**The contrast does not have a stable sign.** In 2020 the dry composite is 0.068 *greener* than the wet composite; in 2025 the wet composite is 0.022 greener than the dry. Which way it goes is not a property of the landscape in general — it is a property of this box, and it changes between years.

Three mechanisms operate here, and they pull in different directions:

1. **Wet-season flooding.** Between June and September the floodplain and paddies carry standing water, and water has near-zero or negative NDVI. Greenness and water extent peak together, so the two signals partly cancel in an area mean.
2. **Dry-season irrigated cropping (fadama).** Wheat, vegetables and fodder are grown *under irrigation* in November–February along the Hadejia. Parts of the "dry" composite are green from irrigation, not rainfall.
3. **Residual haze in the wet window** (blue/red 0.66 vs 0.55–0.59), which depresses wet-season NDVI slightly.

The per-class view (§5.5) shows the same instability: in 2020 every class except grassland is greener in the dry composite, while in 2025 several classes reverse. A composite-wide offset of that kind is a *processing/atmosphere* effect more than a phenological one.

**The design implication is unambiguous: an area-wide seasonal NDVI contrast is not a valid acceptance test**, because its expected sign is not known in advance and a negative value does not indicate a bad composite. The contrast must be computed per class, per year and per stratum, with the expected sign stated in advance — and for a rainfed reference area, not for a floodplain. This amendment is recorded in `seasonal_compositing_protocol.md` §4.1, and the rainfed reference test is reported in §3.4.

### 3.4 Rainfed reference test

Because the pilot box cannot answer "does the design capture phenology", the same four windows were measured over a second, deliberately rainfed box: northern Yobe, **MAP 481 mm (core Sahel, S1)**, 482 km², water and wetland masked out so only tree/shrub/grass/crop/bare contribute. Composition: grassland 65 %, cropland 32 %, bare 2 %, with negligible water and wetland.

| Window | Mean NDVI, rainfed pixels | Direction |
|---|---|---|
| Dry 2020 | 0.171 | — |
| Wet 2020 | **0.190** | wet **>** dry (+0.019) |
| Dry 2025 | 0.166 | — |
| Wet 2025 | **0.241** | wet **>** dry (+0.075) |

**The seasonal signal is present and correctly signed in both years** where the landscape is not hydrologically confounded. Two conclusions follow:

1. **The compositing design works.** Cloud Score+ + median + ≥3 observations resolves the dry/senescent to wet/green transition at 10 m in sparse Sahelian rangeland. The low absolute NDVI (0.17–0.24) is also evidence that the composites are not haze-lifted: residual scattering raises red reflectance and compresses NDVI contrast, which would flatten exactly the seasonal step observed here.
2. **The floodplain instability in §3.3 is a property of that box, not a defect.** The pilot box was chosen for class diversity; the rainfed box confirms phenology. Together they bracket the study area and neither alone would have been sufficient.

The 2020 contrast (+0.019) is much weaker than 2025 (+0.075). This is consistent with 2020 being the shallowest year for observations (46 scenes, and the core-Sahel box is at the edge of several S2 orbits), and it is a concrete warning for the main study: **the 2020 baseline is the weakest link, and change estimates that depend on 2020 phenology carry more uncertainty than those that depend on 2025.**

---

## 4. Cloud Score+ versus s2cloudless: a rejected hypothesis

The design predicted that s2cloudless would over-mask bright bare ground, and that this would be the decisive argument for Cloud Score+. The pilot tested it directly: mean clear observations per pixel, computed separately inside each WorldCover class, for the two 2025 windows.

| Class | Dry 2025, Cloud Score+ | Dry 2025, s2cloudless | Wet 2025, Cloud Score+ | Wet 2025, s2cloudless |
|---|---|---|---|---|
| Bare (bright sand) | 44.6 | 38.1 | 30.3 | 27.4 |
| Cropland | 43.8 | 37.7 | 29.4 | 26.8 |
| Tree cover | 46.4 | 38.7 | 31.3 | 29.8 |
| **Bare ÷ tree retention** | **0.960** | **0.984** | 0.969 | 0.920 |

**Reading:** s2cloudless retains 9–17 % fewer observations than Cloud Score+ in *every* class. The deficit is not concentrated on bright surfaces. In the dry window — the case the hypothesis was about — bare ground actually *gains* slightly relative to tree cover under s2cloudless (0.984 vs 0.960), i.e. the opposite of over-masking. Only in the wet window does bare lose marginally more than tree (0.920 vs 0.969), a 5-point difference in the predicted direction but nowhere near large enough to be decisive.

**The over-masking hypothesis is therefore rejected** for this area. It is reported as a rejected hypothesis rather than quietly dropped, because it was the stated reason for preferring Cloud Score+ and a reviewer is entitled to see it tested.

**The mask choice is retained, for the reasons that survive the test:**

1. **More usable observations.** Cloud Score+ retains 9–17 % more clear observations per pixel across all classes — a direct gain in composite stability, largest exactly where it matters most (wet 2020: 20.8 vs 16.1, a 29 % deficit for s2cloudless).
2. **Shadow without geometry.** Cloud Score+ handles shadow internally through `cs_cdf`. s2cloudless requires an explicit cloud-height and solar-geometry shadow projection plus a dark-pixel test: more code, more assumptions, another failure mode.
3. **Aerosol modelling.** The wet windows are measurably hazier than the dry ones in both years; Cloud Score+ models aerosol explicitly, s2cloudless does not model haze at all.
4. **Uniform availability.** One threshold, one band, applied identically 2020–2025. (`shadow` is deliberately *not* used — it is absent for part of the archive, and using it conditionally would recreate the QA60 mid-series break.)

**What is not claimed:** that s2cloudless would fail in this study area. In this box it performs adequately; it is simply more conservative and needs more supporting code. The decision is a cost/robustness decision, not a correctness one.

---

## 5. Class separability

Sampling: 200 stratified points per WorldCover class (10 m), all eight classes, 1,600 points in total. Each point carries 44 features (7 bands + 4 indices, × 4 windows).

**An important qualifier on what is being tested.** The labels are *transferred WorldCover 2020 classes*, so this measures whether the spectra can separate **WorldCover's definitions** — a necessary but not sufficient condition for the project legend. Only the 2020 features (22) enter the separability statistics, because the labels describe 2020; the 2025 features are used for the temporal-stability check in §5.5. Using 2025 spectra to separate 2020 labels would be circular.

### 5.1 Does the two-season design help?

Nearest-centroid accuracy on held-out samples (60/40 split, 640 test points, same samples in all three runs):

| Feature set | Features | Accuracy |
|---|---|---|
| Dry 2020 only | 11 | 0.422 |
| Wet 2020 only | 11 | 0.453 |
| **Both 2020 seasons** | **22** | **0.467** |

Adding the dry season improves on wet-alone by **+1.4 points** and on dry-alone by +4.5. This is a real but modest gain, and it should not be over-interpreted in either direction:

- **Why it is modest:** WorldCover's labels are coarse. Its "cropland" is a land-*use* class with no coherent spectral signature (it covers 67 % of this box), so no amount of seasonal information can make it separable. A better-labelled test would reward the dry season more, because the dry season is what exposes crop residue, fallow and bare soil.
- **Why the two-season design is kept anyway:** the dry season is the only window in which the herbaceous layer is senescent and woody structure dominates, and it is the window in which harvested fields show residue. Its value is for the *bare / agriculture / woody-density* decisions, which WorldCover labels cannot isolate. Phase 3 should re-test the season choice with purpose-built labels before the design is declared optimal.

**The 0.467 figure is not an accuracy forecast.** Nearest-centroid is a deliberately simple rule with a single spherical cluster per class; on 22 correlated features it is a weak learner, and it serves here as a *lower bound* and a sanity check, not as an estimate of Phase 3 accuracy. The target of OA ≥ 80 % and per-class F1 ≥ 0.6 set in the class framework refers to a trained classifier on purpose-built labels, and remains unproven.

### 5.2 Pairwise separability

Bhattacharyya distance **B** is the ranking statistic. The Jeffries–Matusita distance is reported alongside for comparability with the literature, but its transform `√(2(1−e^−B))` **saturates at 1.414**, so it cannot rank strongly separated pairs — 12 of 28 pairs printed 1.40–1.414, making water-vs-bare indistinguishable from water-vs-wetland. That saturation was found in this pilot and is why B is used.

**Weakest pairs (B < 2.0) — the ones that matter:**

| Pair | B | JM | Comment |
|---|---|---|---|
| grassland ↔ cropland | **0.64** | 0.97 | The predicted weak pair, confirmed. Grass and crop are the same thing spectrally for much of the year |
| dense woody ↔ wetland | **0.71** | 1.01 | Riparian woodland vs wetland vegetation — both dark green, both in the floodplain |
| dense woody ↔ open shrubland | **0.85** | 1.07 | The predicted woody-density pair, confirmed |
| built-up ↔ bare | **0.91** | 1.09 | Sahelian settlements are earthen: mud-brick compounds and bare sand are spectrally identical |
| cropland ↔ bare | 0.91 | 1.10 | Harvested fields vs natural bare ground |
| grassland ↔ bare | 0.92 | 1.10 | Senescent grass vs bare soil |
| open shrubland ↔ grassland | 1.10 | 1.16 | |
| open shrubland ↔ cropland | 1.32 | 1.21 | |
| open shrubland ↔ wetland | 1.48 | 1.24 | |
| grassland ↔ built-up | 1.67 | 1.27 | |
| open shrubland ↔ bare | 1.76 | 1.29 | |
| cropland ↔ built-up | 1.80 | 1.29 | |

**Moderately separated (2.0 ≤ B < 4.0):** dense woody ↔ cropland 2.18, dense woody ↔ bare 2.31, cropland ↔ wetland 2.40, dense woody ↔ grassland 2.53, open shrub ↔ built 2.62, bare ↔ wetland 2.67, grassland ↔ wetland 3.48, dense woody ↔ built 3.93.

**Strongly separated (B ≥ 4.0):** every pair involving open water — water ↔ wetland 4.38, bare ↔ water 4.94, built ↔ wetland 5.15, dense woody ↔ water 5.95, open shrub ↔ water 7.97, cropland ↔ water 8.41, grassland ↔ water 9.85, built ↔ water 14.62.

**Reading:** water is separable from everything. No *pair of land classes* reaches B ≥ 4. The two-tier structure of the problem is clear: the water boundary is easy, the land-cover boundaries are moderate to weak, and four of the six weakest pairs involve bare ground, grass or crop — i.e. exactly the surfaces that dominate the Sahel and that the study is about.

### 5.3 Confusion structure (both seasons, nearest centroid)

Rows are the WorldCover label; columns the prediction (80 test points per class):

| label ↓ / pred → | bare | built | crop | dense | grass | shrub | water | wetland |
|---|---|---|---|---|---|---|---|---|
| **bare** | 11 | 21 | 18 | 2 | 19 | 3 | 4 | 2 |
| **built** | 12 | **41** | 11 | 0 | 7 | 9 | 0 | 0 |
| **cropland** | 3 | 21 | **10** | 12 | 16 | 13 | 0 | 5 |
| **dense woody** | 0 | 0 | 0 | **40** | 1 | 19 | 0 | 20 |
| **grassland** | 2 | 28 | 6 | 2 | **27** | 14 | 0 | 1 |
| **open shrub** | 2 | 0 | 3 | 14 | 2 | **41** | 0 | 18 |
| **water** | 0 | 0 | 0 | 0 | 0 | 0 | **76** | 4 |
| **wetland** | 0 | 0 | 0 | 21 | 0 | 5 | 1 | **53** |

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| water | **0.94** | **0.95** | **0.94** | 80 |
| wetland | 0.51 | 0.66 | 0.58 | 80 |
| dense woody | 0.44 | 0.50 | 0.47 | 80 |
| open shrubland | 0.39 | 0.51 | 0.45 | 80 |
| built-up | 0.37 | 0.51 | 0.43 | 80 |
| grassland | 0.38 | 0.34 | 0.36 | 80 |
| bare | 0.37 | 0.14 | 0.20 | 80 |
| **cropland** | 0.21 | 0.12 | **0.16** | 80 |
| **Overall** | | | 0.467 OA / 0.447 macro F1 | 640 |

**Three results deserve emphasis:**

1. **Cropland is the worst class (F1 0.16) and it is the majority class in the landscape.** 21 of its 80 test points were called built-up, 16 grassland, 13 shrubland, 12 dense woody. A land-use class spread over 67 % of an agricultural box has no single spectral identity: it contains bare post-harvest fields, millet at various heights, irrigated wheat, and settlements' garden plots. **No classifier will fix this**; only labels that subdivide the class (crop type, crop state, fraction) or multi-date evidence will.
2. **Bare ground collapses (F1 0.20, recall 0.14).** Most bare points went to built-up (21) and grassland (19). This is the Sahelian-specific trap: earthen settlements are spectrally bare, and senescent grass is spectrally bare for much of the year. Bare is therefore **not** a class to be mapped from a single date's spectra — which is fortunate, because it is also the class most likely to be misread as "desertification".
3. **Dense woody ↔ wetland is a confusion the framework did not anticipate.** 20 of 80 dense-woody points were called wetland and 21 of 80 wetland points were called dense woody. Both are dark, high-NIR surfaces in the floodplain. Any statement about "woody encroachment into wetlands" would be built on this confusion, and must not be made from this legend.

### 5.4 What this means for the legend

| Finding | Consequence |
|---|---|
| Water separable (B ≥ 4.4 vs all, F1 0.94) | Keep water/wetland as its own class; it is the most reliable output |
| Grass ↔ crop weakest (B 0.64), cropland F1 0.16 | **Never** report crop area change at class level. Use the "cropland mosaic" reporting aggregate and require multi-year evidence |
| Dense ↔ open woody weak (B 0.85) | Report "woody cover" as the change variable; the density split is experimental |
| Built ↔ bare weak (B 0.91) | Settlement change needs texture, GHSL prior and cluster-scale logic — not spectra alone |
| Bare F1 0.20, confused with grass and built | Bare may be reported as a *cover state*, never as a degradation finding, and only with the seasonal context attached |
| Dense woody ↔ wetland (B 0.71) | Add to the framework's rejected-comparison list; do not interpret woody change inside the floodplain |

All six were anticipated in `lulc_classification_framework.md` §4 except the woody↔wetland pair, which is new and is now recorded there.

### 5.5 Temporal stability and the water-compositing problem

Mean NDVI per WorldCover class, all four windows:

| Class | Dry 2020 | Wet 2020 | Dry 2025 | Wet 2025 | 2020→2025 shift (dry) |
|---|---|---|---|---|---|
| dense woody | 0.524 | 0.439 | 0.478 | 0.501 | −0.046 |
| open shrubland | 0.433 | 0.394 | 0.434 | 0.500 | +0.001 |
| grassland | 0.274 | 0.283 | 0.276 | 0.377 | +0.002 |
| cropland | 0.343 | 0.263 | 0.314 | 0.315 | −0.029 |
| built-up | 0.239 | 0.218 | 0.228 | 0.220 | −0.011 |
| bare | 0.243 | 0.227 | 0.271 | 0.276 | +0.028 |
| wetland | 0.491 | 0.341 | 0.419 | 0.401 | −0.072 |
| **water** | **−0.189** | **−0.039** | **+0.349** | **+0.213** | **+0.538** |

Every land class moved by at most 0.07 between 2020 and 2025. **Water moved by 0.54**, from clearly negative to clearly positive, at the same WorldCover water pixels.

That is not a phenological change — it is a compositing failure with a known cause. The WorldCover water class in this box is narrow channels, ponds and canals, a few pixels wide. A **median** over 46–72 dates suppresses any surface that is only intermittently water: with more observations (2025), the median is increasingly likely to select a dry or vegetated date. The effect therefore grows with sampling depth, which is why 2025 is worse than 2020 even though the composite is otherwise better.

**Design consequence:** water must be mapped with a water-specific rule — per-pixel maximum `MNDWI` (or minimum `B8`) over the window, or a `MNDWI > 0` frequency count — not by thresholding the standard median composite. The JRC Global Surface Water layer (to 2021) provides the prior for the early years. This is a change to the Phase 3 plan and is recorded in `seasonal_compositing_protocol.md` §3.2.

---

## 6. Visual evidence

| Figure | Content |
|---|---|
| `figures/pilot_dry2020_rgb.png` | True colour, dry 2020 — clean bright sand, crisp channels, no haze |
| `figures/pilot_dry2020_ndvi.png` | NDVI, dry 2020 |
| `figures/pilot_wet2020_rgb.png` | True colour, wet 2020 — greener, floodplain wider |
| `figures/pilot_wet2020_ndvi.png` | NDVI, wet 2020 |
| `figures/pilot_dry2025_rgb.png` | True colour, dry 2025 |
| `figures/pilot_dry2025_ndvi.png` | NDVI, dry 2025 |
| `figures/pilot_wet2025_rgb.png` | True colour, wet 2025 |
| `figures/pilot_wet2025_ndvi.png` | NDVI, wet 2025 |
| `figures/fig_pilot_coverage.png` | Clear observations per window, both masks |
| `figures/fig_mask_comparison.png` | Over-masking test by class |
| `figures/fig_strata_by_state.png` | Rainfall strata by state (from query 10) |

---

## 7. Recommendations and amendments

### 7.1 Amendments to the design (require approval)

1. **Map water with a dedicated rule, not the median composite.** Per-pixel maximum `MNDWI` (or minimum `B8`) across the window, or an `MNDWI > 0` frequency count, with the JRC GSW layer as prior to 2021. Evidence: §5.5 — water NDVI moved +0.54 across the study years while every land class moved ≤ 0.07. (`seasonal_compositing_protocol.md` §3.2)
2. **Replace the area-wide seasonal NDVI contrast with a per-class, per-year, per-stratum contrast**, and validate it on a rainfed reference area rather than the floodplain box. (`seasonal_compositing_protocol.md` §4.1)
3. **Restate the Cloud Score+ justification** without the over-masking claim; lead with observation depth, shadow handling, aerosol modelling and uniformity instead. (`seasonal_compositing_protocol.md` §2.3)
4. **Add the woody ↔ wetland confusion** (B 0.71) to the framework's rejected comparisons: no interpretation of woody change inside the floodplain. (`lulc_classification_framework.md` §4)
5. **Bind every change statement to the reporting aggregation** — the pilot shows the weak pairs are exactly the ones predicted (grass ↔ crop 0.64, dense ↔ open woody 0.85), plus built ↔ bare (0.91).
6. **Carry sampling depth as an explicit covariate** in Phase 3: 2020 has roughly half the clear observations of 2025 (27 vs 44 per pixel in the dry season), so change detection must weight or flag pixels whose 2020 depth is marginal.
7. **Do not use the transferred WorldCover labels as training data for cropland or built-up.** They are adequate as a sampling frame and as a prior; they are not adequate as truth for the two classes they handle worst (F1 0.16 and 0.43).

### 7.2 Go / no-go

**Go.** Sampling depth, mask cleanliness, class presence and phenological capture are all validated, and the failure modes are identified precisely enough to design around. No blocker requires re-running the pilot. The remaining risks are analytical — grass vs crop, woody density, built vs bare, water persistence — and each now has a named mitigation rather than an assumption.

### 7.3 What the pilot did not test

- **2021–2024.** No composite was built for the intervening years. The two end years bracket the period; a mid-period year could still hold surprises (2023 was the cloudiest year in Phase 01's inventory).
- **Any classifier.** No model was trained, by design, so the OA ≥ 80 % / F1 ≥ 0.6 targets remain unproven. The 0.467 nearest-centroid figure is a lower bound, not a forecast.
- **Full-stratum behaviour.** Both boxes are small (1,086 km² and 482 km²). Whether the ≥ 3-observation rule holds across the whole of Borno's Lake Chad margin and the Sokoto plains is untested.
- **Water/wetland boundary accuracy against reference data** (JRC GSW ends 2021, so there is no independent post-2021 reference).
- **Field data.** None was used or collected; all labels are transferred products, with the label-purity caveats that implies.
