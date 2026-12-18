# RF versus ESA WorldCover

ESA WorldCover (WC) is included as a third product for context. Two facts
constrain every WC statement in Phase 05:

1. **There is no WC 2025 product.** Earth Engine carries only
   `ESA/WorldCover/v100` (reference year 2020) and `ESA/WorldCover/v2020` /
   `v200` (reference year 2021). RF 2025 can therefore only be compared with
   WC 2020 or WC 2021, both temporally mismatched; those comparisons are
   context, not accuracy.
2. **WC's crosswalk collapses almost the whole region into vegetation.**
   Native classes 10 (trees), 20 (shrubland), 30 (grassland), 40 (cropland),
   90 (moss/lichen), 95 (snow/ice), 100 (moss) -> vegetation; 50 (built) ->
   built-up; 60 (bare/sparse vegetation) -> bare; 80 (water) -> water. WC has
   no "sparse vegetation" class separate from grassland/shrubland, and in the
   Sahel it assigns grassland/shrubland/cropland over most of the area that the
   Phase 04 legend calls bare.

Data: `data/_product_comparison.json`, `comparison/agreement_*.csv`,
`tables/t_product_comparison.md`; figures
`figures/fig_product_agreement_maps.png`,
`figures/fig_product_accuracy_vs_reference.png`,
`figures/fig_product_area_comparison.png`; WC raster labels from
`55a_wc2020_labels.py` and display rasters from `56_product_maps.py`.

---

## 1. Product availability and version differences

| product | reference year | used as | notes |
| --- | --- | --- | --- |
| WC v100 | 2020 | aligned with RF 2020 | `ESA/WorldCover/v100` |
| WC v200 | 2021 | context for RF 2025 (1-yr mismatch) and cross-version check | `ESA/WorldCover/v200` |
| WC 2025 | - | does not exist | verified absent in EE |

WC 2020 and WC 2021 are almost identical over the study area: weighted sample
agreement 0.991, full-area pixel agreement 0.994 (kappa 0.825), and only 133 of
3,079 points (2020 sample) / 123 (2025 sample) change label between versions.
So the WC version choice barely matters; the WC *crosswalk* is what drives the
results below.

---

## 2. WC's class composition is unlike RF and DW

Design-based areas (km2, full probability sample):

| year | product | Bare land | Vegetation | Built-up | Water bodies |
| --- | --- | ---: | ---: | ---: | ---: |
| 2020 | RF | 75,770 | 183,313 | 6,564 | 8,733 |
| 2020 | DW2020 | 69,521 | 199,994 | 3,064 | 1,800 |
| 2020 | **WC2020** | **3,045** | **267,775** | 2,522 | 1,037 |
| 2020 | WC2021 | 2,089 | 268,409 | 2,669 | 1,213 |
| 2025 | RF | 38,967 | 218,021 | 7,563 | 9,831 |
| 2025 | DW2025 | 34,537 | 234,062 | 3,431 | 2,351 |
| 2025 | WC2021 | 2,152 | 268,379 | 2,572 | 1,279 |
| 2025 | WC2020 | 2,727 | 268,024 | 2,524 | 1,106 |

WC calls 97-98 % of the study area vegetation and only ~1 % bare, against RF's
28 %/13 % bare and DW's 26 %/13 %. WC also maps less built-up and less water
than RF. This is a class-definition difference, not a sampling artefact: WC's
bare class (60) is designed for deserts with essentially no vegetation cover,
while the Phase 04 legend's bare class includes sparse vegetation, and DW/RF
place the sparse-vegetation boundary further toward bare than WC does.

---

## 3. Agreement between RF and WC

| pair | weighted sample agreement | unweighted kappa | full-area pixel agreement | pixel kappa |
| --- | ---: | ---: | ---: | ---: |
| RF2020 vs WC2020 | 0.680 | 0.146 | 0.691 | 0.064 |
| RF2025 vs WC2021 | 0.806 | 0.142 | 0.828 | 0.118 |
| RF2020 vs WC2021 | 0.685 | 0.165 | 0.692 | 0.068 |
| RF2025 vs WC2020 | 0.804 | 0.129 | - | - |
| DW2020 vs WC2020 | 0.742 | 0.355 | 0.734 | 0.075 |
| DW2025 vs WC2021 | 0.868 | 0.436 | 0.858 | 0.142 |

Agreement is dominated by the shared vegetation class (both call ~82-98 %
vegetation), so the raw agreement looks respectable while kappa is near zero.
Class-conditioned agreement shows where they actually differ:

| class | RF2020 share | WC2020 share | both share | RF2025 share | WC2021 share | both share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bare land | 0.278 | 0.007 | 0.005 | 0.135 | 0.006 | 0.004 |
| Vegetation | 0.679 | 0.983 | 0.677 | 0.818 | 0.983 | 0.815 |
| Built-up | 0.011 | 0.006 | 0.004 | 0.011 | 0.006 | 0.005 |
| Water bodies | 0.032 | 0.004 | 0.004 | 0.036 | 0.005 | 0.005 |

Conditioned on RF's bare class, only 1.9 % (2020) / 3.0 % (2025) of the area is
also WC-bare; conditioned on WC's vegetation, 69 % / 83 % is RF vegetation. The
bare/vegetation boundary is therefore almost completely disjoint between the two
products, and RF's extra water/built area is invisible to WC.

---

## 4. WC against the independent reference (same subsample, same weights)

| year | product | OA (95 %) | kappa | bare UA / PA | veg UA / PA | built UA / PA | water UA / PA |
| --- | --- | ---: | ---: | --- | --- | --- | --- |
| 2020 | RF | 0.734 (0.687-0.787) | 0.476 | 0.803 / 0.543 | 0.740 / 0.872 | 0.505 / 0.823 | 0.183 / 0.574 |
| 2020 | DW2020 | 0.712 (0.661-0.769) | 0.399 | 0.785 / 0.436 | 0.692 / 0.923 | 0.896 / 0.557 | 0.335 / 0.274 |
| 2020 | **WC2020** | **0.578 (0.516-0.632)** | **0.042** | 0.849 / **0.027** | 0.577 / 0.993 | 0.557 / 0.191 | 0.106 / 0.061 |
| 2020 | WC2021 | 0.581 (0.518-0.633) | 0.052 | 0.826 / 0.019 | 0.578 / 0.995 | 0.890 / 0.500 | 0.219 / 0.126 |
| 2025 | RF | 0.556 (0.474-0.631) | 0.173 | 0.725 / 0.213 | 0.550 / 0.880 | 0.392 / 0.956 | 0.167 / 0.710 |
| 2025 | DW2025 | 0.589 (0.507-0.665) | 0.199 | 0.883 / 0.196 | 0.551 / 0.973 | 0.902 / 0.661 | 0.579 / 0.531 |
| 2025 | **WC2021** | **0.510 (0.426-0.585)** | **0.036** | 0.739 / **0.018** | 0.503 / 0.993 | 0.967 / 0.590 | 0.648 / 0.192 |
| 2025 | WC2020 | 0.501 (0.419-0.577) | 0.022 | 0.413 / 0.005 | 0.502 / 0.992 | 0.554 / 0.584 | 0.000 / 0.000 |

WC has the lowest accuracy of the three products in both years (OA 0.50-0.58,
kappa 0.02-0.05). Its bare producer's accuracy is 1.8-2.7 %: WC misses almost
all reference bare land because it has almost no bare class in this region.
Conversely its vegetation producer's accuracy is 0.99 because it labels almost
everything vegetation. WC's built-up user's accuracy can be high (0.90-0.97)
because its built class is small and selective, but its built producer's
accuracy is only 0.19-0.59.

WC is a **10 m global land-cover map with a legend designed for global
consistency**, not for Sahelian bare/sparse-vegetation separation. Scoring it
against a reference that uses the Phase 04 four-class legend is legitimate for
comparison but should not be read as "WC is a bad product"; it is a different
product answering a different question. The correct statement for a paper is:
*under the Phase 04 four-class crosswalk, WC agrees with the independent
reference far less than RF or DW, almost entirely because WC's bare class does
not extend to the sparse-vegetation cover range the study's legend calls bare.*

---

## 5. What WC adds to the Phase 05 picture

1. **It brackets the sparse-vegetation debate.** WC (bare ~1 %), DW (bare
   13-26 %), RF (bare 13-28 %), independent reference (bare 41-48 %): four
   products, four bare extents, all "correct" under their own legend. The
   bare/vegetation area of the Sahel is legend-dependent at the tens-of-
   thousands-km2 level. This is the clearest single finding of the product
   comparison and must be stated in any paper.
2. **WC is not a usable 2025 benchmark.** No 2025 product exists; WC2020 and
   WC2021 agree at 99 % so the version choice does not rescue the temporal
   mismatch.
3. **WC does not change the RF accuracy verdict.** Against the independent
   reference, RF > DW > WC in 2020, and DW2020 > DW2025 > RF > WC in 2025;
   WC is last in both years. The RF 2025 weakness remains RF-specific.
4. **WC maps are still useful as context figures** (agreement maps, hotspot
   overlays) and as evidence that disagreement concentrates on the
   bare/vegetation boundary rather than being random.

Caveats: same Sentinel-2 heritage as DW for the vegetation test; no field
labels; the WC crosswalk is a Phase 05 choice that follows Phase 04's legend,
and a vegetation-fraction threshold would change all WC numbers.
