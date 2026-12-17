# Four-class classification report

Phase 03 produced a seven-class map at 0.625 blocked overall accuracy, with
cropland F1 0.36 and open woody cover F1 0.35. Phase 04 replaces the legend with
four classes and asks a narrower question: does the simplified product describe
the landscape well enough to support area and change statements?

The answer is mixed, and the most useful part of it is that **the improvement
came from the legend, not from a better model**. This report shows the evidence
for that, the per-class behaviour, and the two confusions that matter.

---

## 1. What was built

| element | Phase 04 |
| --- | --- |
| legend | bare, vegetation, built, water |
| features | 13 bands, unchanged from Phase 03 (wet/dry NDVI, SAVI, EVI, BSI, MNDWI, dNDVI, dBSI, 10 m BSI texture, GHSL built) |
| composites | Phase 03 seasonal medians, reused (Cloud Score+ ≥ 0.60) |
| classifier | Random Forest, 100 trees, minLeafPopulation 3, bagFraction 0.6, seed 7 |
| validation | 5-fold spatially blocked CV, 0.5° blocks, Phase 03 folds |
| reference | Dynamic World collapsed to four classes |
| mapped model | the seven-class model with its output collapsed through the crosswalk |

The crosswalk is in `phase04_methodology.md` §2. The one judgement call -
Dynamic World's flooded vegetation is assigned to vegetation, not water - moves
0.80 % of the study area and is quantified in `t_crosswalk.md`.

---

## 2. Aggregation was tested, not assumed

Four models were scored on identical folds (`fig_accuracy_confusion.png`,
`t_aggregation.md`):

| model | 2020 OA | 2020 kappa | 2025 OA | 2025 kappa |
| --- | --- | --- | --- | --- |
| seven-class model, seven-class score | 0.626 | 0.563 | 0.625 | 0.563 |
| **seven-class model, four-class score** | **0.801** | **0.672** | **0.818** | **0.700** |
| four-class retrain, 400/class | 0.787 | 0.717 | 0.821 | 0.761 |
| four-class retrain, subtype-balanced | 0.812 | 0.681 | 0.822 | 0.698 |

Collapsing the legend gains +0.175 (2020) and +0.193 (2025) overall accuracy from
the same model and the same test points. Retraining on four classes gains at most
+0.011 beyond the collapse.

Two details matter more than the headline:

* **Kappa is not comparable across these rows.** The coarse retrain has a higher
  kappa (0.717/0.761) than the collapse (0.672/0.700) at a lower overall
  accuracy, because kappa depends on the marginal class distribution and the two
  rows come from different sample designs (400 per class versus
  250 per seven-class category). Quoting the kappa that flatters the preferred
  model would be a choice, not a result, so both are shown.
* **The subtype-balanced retrain buys its +0.01 by sacrificing bare land.** Its
  bare-land producer accuracy is 0.50-0.54 against 0.57-0.60 for the collapse,
  because it pulls ambiguous pixels into vegetation (bare→vegetation confusion
  rises from 92/98 to 107/116 of 250 reference points).

Bare land is the class this study exists to measure. The mapped product is
therefore the collapse: the Phase 03 model with the four-class legend applied to
its output, so the quoted accuracy belongs to the pixels that were mapped.

**Honest summary:** Phase 04 did not build a better classifier. It built a better
legend, and the seven-class model was already carrying the information the
four-class legend exposes.

---

## 3. Per-class performance

Collapsed four-class model, blocked CV (`t_aggregation.md`):

| class | 2020 P | 2020 R | 2020 F1 | 2025 P | 2025 R | 2025 F1 |
| --- | --- | --- | --- | --- | --- | --- |
| Bare land | 0.580 | 0.596 | 0.588 | 0.623 | 0.568 | 0.594 |
| Vegetation | 0.828 | 0.840 | 0.834 | 0.840 | 0.865 | 0.852 |
| Built-up | 0.924 | 0.928 | 0.926 | 0.900 | 0.900 | 0.900 |
| Water | 0.793 | 0.720 | 0.755 | 0.826 | 0.800 | 0.813 |

Against the Phase 03 targets (OA ≥ 0.80, per-class F1 ≥ 0.60), the four-class
product meets the accuracy target and misses the per-class target **only for bare
land** (F1 0.59). Vegetation, built and water clear it comfortably.

Built-up is the strongest class, which is worth noting because Phase 03 needed
GHSL and 10 m BSI texture to get there; the collapse preserves that. Water is
strong in the balanced CV (F1 0.76-0.81) but see §6 - it is the class whose area
the map gets most wrong.

---

## 4. The two confusions that matter

The collapsed confusion matrices (counts out of 1,000 reference points per class):

**Bare ↔ vegetation.** 37-39 % of reference bare land is mapped as vegetation,
and 8-10 % of reference vegetation is mapped as bare. The error is strongly
asymmetric: the map under-represents bare land, and the misplaced bare pixels
become vegetation. That is the direct cost of defining bare land to include
sparse vegetation - a pixel with 15 % grass cover is bare by the legend and
vegetation by the spectrum. In the Sahel, that is most of the transition zone.

This is a definitional limit, not a training failure. It can only be reduced by
changing the legend threshold (for example, a minimum vegetation-fraction rule),
which would contradict the brief.

**Water → vegetation.** 19-27 % of reference water is mapped as vegetation. At
250 m, a river cell is labelled by whichever 10 m pixel the point falls on, and a
wet floodplain in the wet composite looks like vegetation in the annual Dynamic
World mode. The map therefore both over-predicts water in area (see §6) and
misplaces a quarter of the water reference. Water on this legend is a spectral
class with a seasonal definition problem, and the drainage report treats it that
way.

**Vegetation ↔ built** was the Phase 03 concern and is not reproduced: built-up
producer accuracy is 0.90-0.93 and only 6-8 % of reference built is mapped as
vegetation. The GHSL and texture features fixed that problem and the legend
change did not undo it.

---

## 5. Where the map's own areas go wrong

The map is counted on a 250 m grid, state by state, and summed. Those counts are
**not** area estimates: balanced training sets the class priors, and the four
classes are not equally inflated.

| class | map count 2020 (km²) | map share | Dynamic World share |
| --- | --- | --- | --- |
| Bare land | 75,770 | 27.6 % | 26.0 % |
| Vegetation | 183,313 | 66.8 % | 72.3 % |
| Built-up | 6,565 | 2.4 % | 0.9 % |
| Water | 8,733 | 3.2 % | 0.7 % |

Built and water are inflated 2.6× and 4.5× respectively; vegetation is
under-counted. This is exactly the distortion Priority 2 exists to remove, and
`area_estimation_report.md` removes it. The map is used for the pattern, the
transition grid and the figures; the area statements come from the probability
sample.

Note also that the 250 m grid total is 274,379 km² against a 267,583 km² vector
area (2.5 % high), because cells are counted whole at boundaries and past the
coast. The grid is the sampled population, so the estimator uses the grid area
consistently and the difference is stated rather than scaled away.

---

## 6. Accuracy under the probability design

The blocked CV above answers "does the model generalise to unseen blocks". It
cannot answer "how accurate is the map as a whole", because the balanced sample
fixes the class proportions. The probability sample in query 42 does, and its
numbers are in `t_accuracy_probability.md`.

The important structural difference: in the balanced CV every class contributes
250-400 test points regardless of its area; under the probability design a class
contributes points in proportion to the map's own claim about it. A class that
the map over-predicts is therefore sampled in proportion to its over-prediction,
and its user's accuracy drops accordingly. That is the measurement the map needs.

---

## 7. Per-class limitations, stated

| class | limitation |
| --- | --- |
| Bare land | includes sparse vegetation by definition; 37-39 % of reference bare is mapped to vegetation; the map under-represents it; "bare" is not "degraded" |
| Vegetation | lumps cropland, grassland, shrub and woodland, so it cannot support any crop or woody-cover statement; F1 is high partly because most of the landscape is vegetation |
| Built-up | spectrally separable here, but a 250 m cell is "built" if the sample pixel is built, so scattered rural settlement is under-represented in area even when correctly classified |
| Water | seasonal definition problem: 19-27 % of reference water maps to vegetation, the class is geomorphically fine-scale, and the map's water count is 4.5× the Dynamic World share; the surface-water product in the drainage report is the better water layer |

---

## 8. Reproduce

```
python research/phase04/scripts/40_fourclass_cv.py   # sample + CV + DW composition
python research/phase04/scripts/47_sub4_cv.py        # subtype-balanced retrain
python research/phase04/scripts/46_aggregation.py    # the four-way comparison
python research/phase04/scripts/41_fourclass_maps.py # maps, areas, transition, tiles
```

`40` writes `data/_fourclass.json`; `46` reads it plus the Phase 03 CV matrices and
writes `data/_aggregation.json`. No step requires the others' output except that
order.
