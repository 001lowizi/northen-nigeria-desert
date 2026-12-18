# RF versus Dynamic World

Phase 04 used Dynamic World (DW) as its reference and reported RF-DW agreement
as accuracy-like evidence (0.726 in 2020, 0.844 in 2025). Phase 05 treats DW
as a **product to compare with**, not as truth, and adds an independent visual
reference against which both are scored. This report covers the RF-DW
comparison only; `rf_worldcover_comparison.md` covers ESA WorldCover.

* Crosswalk: `DW_TO4` - DW 1 tree / 2 shrub / 4 grass / 5 crops / 7 flooded
  vegetation -> vegetation; 6 bare -> bare; 8 built -> built-up; 9 water ->
  water; DW 0 masked.
* Comparison basis: the full Phase 04 probability sample (3,079 points/year,
  stratum weights) for product-product agreement, and the Phase 05 subsample
  (448/year) for accuracy against the independent reference.
* Data: `data/_product_comparison.json`, `comparison/*.csv`,
  `tables/t_product_comparison.md`; figures
  `figures/fig_product_agreement_maps.png`,
  `figures/fig_product_accuracy_vs_reference.png`,
  `figures/fig_product_area_comparison.png`; pixel maps from `56_product_maps.py`
  (`data/_product_rasters.npz`).

---

## 1. How much do RF and DW agree?

| measure | 2020 (RF2020 vs DW2020) | 2025 (RF2025 vs DW2025) |
| --- | ---: | ---: |
| weighted sample agreement (area share) | 0.726 | 0.844 |
| unweighted sample agreement | 0.471 | 0.485 |
| unweighted kappa | 0.294 | 0.314 |
| full-area pixel agreement (display grid) | 0.755 | 0.832 |
| full-area pixel kappa | 0.437 | 0.416 |

Agreement is high and rises from 2020 to 2025, but kappa stays moderate
(0.3-0.4) because both maps are dominated by vegetation: the weighted
agreement is inflated by the vegetation class, which the two products share
(both call ~72-85 % of the area vegetation). Unweighted agreement near 0.47
shows that at a typical point the two products differ about half the time.

### 1.1 Class-specific agreement (weighted sample)

| class | RF share 2020 | DW share 2020 | both share | RF share 2025 | DW share 2025 | both share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bare land | 0.278 | 0.261 | 0.161 | 0.135 | 0.133 | 0.067 |
| Vegetation | 0.679 | 0.724 | 0.582 | 0.818 | 0.848 | 0.751 |
| Built-up | 0.011 | 0.008 | 0.005 | 0.011 | 0.010 | 0.006 |
| Water bodies | 0.032 | 0.007 | 0.006 | 0.036 | 0.008 | 0.008 |

Conditioned on each product's own class, agreement is: vegetation 0.86/0.92
(RF's vegetation is mostly DW vegetation), bare 0.58/0.50 (only about half the
bare cells match), built-up 0.49/0.52, water 0.19/0.21. So the products agree
well where they agree on vegetation, moderately on bare and built-up, and
poorly on water.

---

## 2. Area comparison: RF and DW say different things about the same map

Design-based areas (km2) on the same sample and crosswalk:

| year | product | Bare land | Vegetation | Built-up | Water bodies |
| --- | --- | ---: | ---: | ---: | ---: |
| 2020 | RF | 75,770 | 183,313 | 6,564 | 8,733 |
| 2020 | DW2020 | 69,521 | 199,994 | 3,064 | 1,800 |
| 2025 | RF | 38,967 | 218,021 | 7,563 | 9,831 |
| 2025 | DW2025 | 34,537 | 234,062 | 3,431 | 2,351 |
| 2025 | DW2020 (context) | 69,940 | 199,476 | 3,129 | 1,836 |

Two stable differences:

* **Water.** RF maps 4.9x (2020) and 4.2x (2025) more water than DW. DW's
  annual/low-frequency water call misses seasonal open water that the RF map
  (and the reference) can see; the independent reference puts true water at
  only 2,785 / 2,306 km2, i.e. *between* DW and RF but much closer to DW.
  Phase 04 already flagged the map's water over-count; the independent
  reference confirms RF over-maps water while DW under-maps seasonal water.
* **Built-up.** RF maps about twice DW's built-up (6,564 vs 3,064; 7,563 vs
  3,431). The reference (4,031 / 3,105 km2) sits between them.

Bare and vegetation are closer in level in 2020 (RF bare 75,770 vs DW 69,521)
and diverge in 2025 because RF's bare collapses (38,967) while DW's stays near
34,537. Note that DW2020 and DW2025 give nearly the same bare area (69,521 /
69,940) and the reference does not resolve a change either; the RF map's
2025 bare collapse is the outlier.

---

## 3. Accuracy against the independent reference (same points, same weights)

| year | product | OA (95 %) | kappa | bare UA | veg UA | built UA | water UA |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2020 | RF | 0.734 (0.687-0.787) | 0.476 | 0.803 | 0.740 | 0.505 | 0.183 |
| 2020 | DW2020 | 0.712 (0.661-0.769) | 0.399 | 0.785 | 0.692 | 0.896 | 0.335 |
| 2020 | DW2021 | 0.708 (0.653-0.761) | 0.388 | - | - | - | - |
| 2020 | WC2020 | 0.578 (0.516-0.632) | 0.042 | 0.849 | 0.577 | 0.557 | 0.106 |
| 2025 | RF | 0.556 (0.474-0.631) | 0.173 | 0.725 | 0.550 | 0.392 | 0.167 |
| 2025 | DW2025 | 0.589 (0.507-0.665) | 0.199 | 0.883 | 0.551 | 0.902 | 0.579 |
| 2025 | DW2020 | 0.648 (0.567-0.722) | 0.313 | 0.816 | 0.597 | 0.819 | 0.460 |

Reading:

* **2020:** RF and DW score about equally against the independent reference
  (0.734 vs 0.712; intervals overlap). RF has better vegetation and bare user's
  accuracy; DW has much better built-up UA (0.90 vs 0.51) and water UA (0.34 vs
  0.18) because DW's built/water classes are small and selective.
* **2025:** DW2025 (0.589) is slightly better than RF (0.556), and DW2020
  evaluated on the 2025 points is best of all (0.648) - the 2025 DW map is not
  better than the 2020 one against this reference; rather the *reference* barely
  changed between years while the RF map changed a lot. DW2025's high water UA
  (0.579) comes from calling very little water (2,351 km2), so only the
  clearest water cells are labelled.
* The RF 2025 weakness (see `independent_accuracy_report.md`) is specific to
  the RF map: against the same reference, DW2020-on-2025-points loses only
  0.064 OA relative to its 2020 score, while RF loses 0.177.

---

## 4. Why RF and DW disagree: causes

1. **Sparse-vegetation threshold (largest).** `DW_TO4` sends DW grass,
   shrub/scrub and cropland to vegetation. DW therefore reports vegetation
   wherever its 10 m model sees any herbaceous/shrub signal, including the
   5-20 % cover cells the independent interpreter calls bare under the Phase 04
   legend. RF, trained through this crosswalk, inherits the boundary but its
   own 250 m aggregation and features shift it. The bare/vegetation
   disagreements (RF bare vs DW veg and vice versa) concentrate on this
   boundary; hotspots in `disagreement_analysis.md` are overwhelmingly
   bare-vegetation pairs.
2. **Seasonal water vs annual DW.** DW's water probability is smoothed over
   time and misses short seasonal open water; RF (dry-season composite) and the
   reference both see ponded/seasonal water. This produces RF-water vs
   DW-bare/vegetation cells (top disagreement blocks in 2020 include a
   water-related block at 13.525, 12.872).
3. **Spatial resolution and aggregation.** RF is a 250 m majority/consensus
   product over a 10 m DW input; small built-up and water features are diluted
   or inflated differently. DW's built-up is conservative (few, clear
   settlements); RF's is more inclusive, which raises both RF built UA errors
   and RF built area.
4. **Temporal aggregation of RF features.** RF uses dry-season composites and
   multi-date features; DW is a per-date model fused to an annual product. In a
   year with unusual rainfall the two respond differently (2025).
5. **Not a crosswalk bug.** Labels, sample IDs, strata and weights are
   internally consistent; the same pipeline gives the expected 2020 pattern.

---

## 5. What can be said about RF vs DW in a paper

* RF and DW agree on ~3/4 of the area (pixel) but only ~0.47 at a random point,
  driven by shared vegetation dominance; kappa 0.3-0.4.
* Against an independent visual reference they are **statistically
  indistinguishable in 2020** and **both weak in 2025** (DW2025 0.589, RF
  0.556, intervals overlapping), so Phase 04's claim that RF improves on DW is
  not supported by independent accuracy.
* The stable, reportable differences are structural: RF maps ~4x more water and
  ~2x more built-up than DW; DW is conservative on both.
* Disagreement is dominated by the bare/vegetation cover-density boundary and
  by seasonal water, not by random noise.
* Agreement must never be reported as accuracy; Phase 04's 0.726/0.844 are
  RF-DW agreement figures.

Caveats: DW is itself a Sentinel-2 product and the reference's vegetation test
uses Sentinel-2 wet-season reflectance, so RF-DW-reference comparisons share a
sensor; no field labels; 2025 reference evidence is weakened by stale
high-resolution imagery (74 % of 2025 HR chips stale).
