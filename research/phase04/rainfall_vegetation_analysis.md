# Rainfall and vegetation, re-examined

Phase 03 reported two correlations that carried most of its ecological weight:

* dry-season NDVI against antecedent wet-season rainfall, study area, n = 6:
  **r = +0.84**;
* wet-season NDVI against wet-season rainfall, within states, n = 42:
  **r = −0.08**, with a between-state r of +0.50.

A six-point correlation is fragile by construction, and the two results point in
opposite directions. Phase 04 recomputes both with intervals, a rank statistic, a
leave-one-year-out range, a within/between decomposition and three alternative
antecedent windows. The scripts are `43_rainfall_vegetation.py`; the numbers are
in `t_rainfall.md` and `fig_rainfall_vegetation.png`.

**No causal claim is made anywhere below.** Six years, one realisation, and
rainfall is correlated with every other thing that differed between those years.

---

## 1. Data and windows

| item | definition |
| --- | --- |
| wet window | 1 Jun - 30 Sep, label = start year |
| dry window | 1 Nov - 28/29 Feb, label = start year (dry 2025 includes Jan-Feb 2026) |
| antecedent rule | dry `Y` follows wet `Y` - used everywhere in this report |
| rainfall | CHIRPS daily, summed on the native ~5.6 km grid, area-weighted over GAUL 2025 states |
| vegetation index | NDVI from the per-window median composite (Cloud Score+ ≥ 0.60), Phase 03 method |
| analysis years | 2020-2025, six wet seasons and six dry seasons |
| spatial units | study area (area-weighted), seven states, three rainfall strata |

Wet-season rainfall for the six analysis years, 2020→2025: **769.0, 623.5,
714.4, 643.3, 769.0, 719.7 mm** (mean 706.5). Dry-season NDVI over the same
years: **0.244, 0.212, 0.241, 0.234, 0.272, 0.251** (mean 0.242).

---

## 2. The headline result survives, with a wide interval

| statistic | value |
| --- | --- |
| Pearson r (dry NDVI vs wet rainfall) | **+0.845** |
| Fisher-z 95 % interval | +0.106 to +0.983 |
| bootstrap 95 % interval (5,000 resamples) | +0.281 to +1.000 |
| Spearman rho | +0.829 |
| leave-one-year-out range | +0.703 to +0.946 |
| n | 6 |

The point estimate is unchanged. The honest summary is that the interval is very
wide: the lower Fisher bound, +0.11, is "no relationship". The leave-one-out
range never falls below +0.70, which means no single year carries the result -
but that is a statement about influence, not about precision, because with six
points every leave-one-out fit still uses five correlated observations from the
same decade.

## 3. It is not an NDVI artefact

| index (dry season) | r | Fisher 95 % | Spearman | leave-one-out range |
| --- | --- | --- | --- | --- |
| NDVI | +0.845 | +0.106 .. +0.983 | +0.829 | +0.703 .. +0.946 |
| EVI | +0.928 | +0.471 .. +0.992 | +0.943 | +0.869 .. +0.990 |
| SAVI | +0.832 | +0.061 .. +0.981 | +0.829 | +0.676 .. +0.944 |
| BSI | −0.795 | −0.977 .. +0.046 | −0.657 | −0.863 .. −0.725 |

EVI, which is less prone to saturation over dense cover, gives the strongest
association (+0.93). Bare Soil Index moves the other way (−0.80), which is the
expected sign if wetter years leave more residue and less exposed soil at the
start of the dry season. The four indices agree, so the result is a property of
the surface, not of one index's transfer function.

The consistency is also the result's weakness: NDVI, EVI, SAVI and BSI all see
the same surface brightness, so agreement among them is not four independent
confirmations. It rules out an index-specific artefact; it does not add evidence
about causation.

## 4. Spatial and temporal components do not behave the same way

The panel is 42 state-years (7 states × 6 years).

| panel | dry-season NDVI | wet-season NDVI |
| --- | --- | --- |
| pooled r | +0.558 | +0.256 |
| **within-state** r | **+0.612** | **−0.082** |
| between-state r | +0.512 | +0.498 |

The wet-season result reproduces Phase 03 exactly: across states, wetter states
have greener wet seasons (+0.50), but within a state from year to year, wetter
wet seasons do not produce greener wet-season NDVI (−0.08). That is the signature
of a saturation effect: in the wet season the vegetation is already at its
seasonal maximum, so extra rainfall does not raise NDVI, while the between-state
gradient reflects the aridity gradient.

The dry season behaves differently: the association is present *within* states
(+0.61), not only between them (+0.51). That is the first real evidence that the
+0.84 is a temporal signal rather than a spatial gradient read as a time series -
the criticism that kills most Sahel "greening" correlations.

Per state (dry NDVI vs wet rainfall, n = 6 each):

| state | r | Fisher 95 % |
| --- | --- | --- |
| Sokoto | +0.513 | −0.511 .. +0.935 |
| Kebbi | +0.135 | −0.760 .. +0.853 |
| Zamfara | +0.414 | −0.599 .. +0.917 |
| Katsina | +0.918 | +0.418 .. +0.991 |
| Jigawa | +0.866 | +0.182 .. +0.985 |
| Yobe | +0.666 | −0.317 .. +0.959 |
| Borno | +0.923 | +0.446 .. +0.992 |

Five of seven states exceed +0.5 and two (Katsina, Borno) have intervals that
exclude zero. Kebbi is the clear exception (+0.14); it is also the state with the
largest seasonal water share (Section 6 of the drainage report), so its dry-season
NDVI is partly a floodplain signal rather than a rainfall signal.

## 5. Which antecedent window fits

| antecedent rainfall | r with dry NDVI | Fisher 95 % |
| --- | --- | --- |
| wet `Y` (same year) | **+0.845** | +0.106 .. +0.983 |
| wet `Y-1` (previous year) | −0.510 | −0.935 .. +0.515 |
| wet `Y` + wet `Y-1` (two-season cumulative) | +0.358 | −0.639 .. +0.906 |
| partial r(dry NDVI, wet `Y` \| wet `Y-1`) | **+0.785** | - |

Same-year rainfall fits; a one-year lag has the wrong sign; summing two seasons
dilutes the signal because the previous year's anomaly is negatively correlated
with the current one (r = −0.64 between wet `Y` and wet `Y-1` in this record).
Controlling for the previous year leaves +0.785, so the same-year relationship is
not a proxy for a multi-year memory.

This matters for the change analysis: 2025 followed a wet 2024 (769.0 mm) and had
a near-average wet season itself (719.7 mm), while 2020 had 769.0 mm. If dry-season
condition is set mostly by the immediately preceding wet season, then the two
mapped years had similar antecedent rainfall, and any large vegetation change
between them is less likely to be a rainfall artefact. That is consistent with
the change assessment, which finds the 2020 and 2025 wet seasons within 6.4 % of
each other.

## 6. What this does and does not support

Supported:

* dry-season condition is strongly associated with the immediately preceding
  wet season, in the study area (+0.85) and within states (+0.61);
* the association is not an NDVI artefact and not a lag effect;
* the wet-season association is a between-state gradient, not a temporal one.

Not supported:

* that rainfall *causes* the vegetation response. Six years is one draw from a
  noisy system, and the same years differ in population, conflict, fuelwood
  extraction, agricultural policy and market access, none of which are measured
  here;
* that a dry-season NDVI decline between two dates is degradation. Section 4 of
  the change report shows that most of the pixel-level change does not persist
  across both seasons;
* that the relationship holds at a point. These are area-weighted means over
  states of 25,000-75,000 km²; a state-level correlation says nothing about a
  farm.

## 7. Limitations

* **n = 6.** The Fisher interval assumes bivariate normality and independent
  years. Neither is exactly true: wet seasons are weakly anti-autocorrelated
  here, which inflates the apparent precision of any lag test.
* **Area-weighted means.** A state mean mixes the rainfall gradient inside the
  state. The within-state panel removes state means, not within-state spatial
  structure.
* **One rainfall product.** CHIRPS is a gauge-satellite blend; its Sahel
  performance is good at seasonal totals and weaker at the daily extremes that
  drive vegetation.
* **One vegetation product.** Sentinel-2 median composites with a fixed cloud
  mask; the Harmattan report shows that the dry-season values move when the mask
  is tightened, though the ranking of states does not.
* **Two dates per class.** The change analysis compares 2020 with 2025; this
  rainfall analysis uses all six years, so the two are not the same sample and
  the slope is not applied as a correction.
