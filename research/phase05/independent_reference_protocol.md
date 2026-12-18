# Independent reference interpretation protocol

Phase 05 builds an independent reference sample by blind visual interpretation
of imagery at a probability subsample of the Phase 04 sample locations. The
interpreter never sees the Random Forest class, the Dynamic World class, the
ESA WorldCover class, the state, the stratum or the coordinates while assigning
a label. The reference label is an interpretation of imagery, not field
verification, and is distinguished throughout from both the RF map and the
global land-cover products.

---

## 1. Sample and design

The Phase 04 sample (query 42) is the parent design: 3,079 points per year,
simple random within 28 strata (7 states x 4 map classes), weight `N_hs/n_hs`,
seed 2024, 250 m locations, 100 m training-exclusion buffer. Phase 05 draws a
two-phase subsample: 16 points per stratum without replacement, seed 2026
(`50_reference_sample.py`). The phase-2 weight is

    w_hs = N_hs / m_hs = stratum area (km2) / 16

which equals the Phase 04 weight multiplied by `n_hs/16`. All 28 strata have at
least 16 Phase 04 points. The minimum distance from any selected point to any
Phase 03 training point is reported in `independent_reference_assessment.md`
(0.23 km, larger than the 0.10 km exclusion threshold); no selected point is a
training point.

Raw sample records (with coordinates, stratum, weights, map class, parent
Dynamic World / WorldCover labels for later comparison) are in
`data/_reference_sample.json`. The interpreter's blind manifest contains only
sample ID, year and coordinates.

---

## 2. Evidence shown to the interpreter

Every selected point-year gets a blind sheet cell with two chips centred on the
sample point, marked by a magenta cross with an open centre:

| panel | source | date alignment | purpose |
| --- | --- | --- | --- |
| TOP, high-resolution RGB | Esri World Imagery Wayback (Maxar/WorldView/GeoEye, 0.3-0.5 m), public ArcGIS tile cache, 192 px at zoom 17 (~300 m across) | acquisition date queried per point from the Wayback metadata layer; dry-season snapshot nearest the map's dry-season window | structures, fields, trees, channels, permanent water |
| BOTTOM, Sentinel-2 true colour | Copernicus Sentinel-2 L2A SR Harmonized median composite, Cloud Score+ >= 0.60 mask, bands B4/B3/B2, 144 px over 0.016 deg (~1.8 km across) | wet season of the map year: 1 Jun - 1 Oct 2020 or 2025 | vegetation presence / greenness, open water, landscape context |

The high-resolution imagery dates vary by point (mostly Nov-Mar, the dry season
of the map, because that is when cloud-free sub-metre imagery is acquired over
the Sahel). Where the nearest archive image is older than the target window,
this is recorded per point (`alignment`: `target_window`, `adjacent`, `stale`)
and the interpreter is told that the wet-season panel is the primary evidence
for that point's vegetation status. If a chip is missing, the point is marked
unobservable; no class is forced.

The wet-season S2 panel is derived from the same sensor as Dynamic World (which
is itself built from Sentinel-2), but the interpreter sees only raw reflectance,
not any product label. The high-resolution source is an independent provider.
This is a limitation of the available historical imagery over the Sahel and is
stated in the assessment; it is not field verification.

---

## 3. Class definitions and decision rules

The four classes are the Phase 04 legend. The interpreted unit is the land
cover at the sample point (the central ~50 m around the cross), judged in the
context of the surrounding ~300 m / ~1.8 km. The reference is the predominant
land cover of the year, so seasonal greenness counts as vegetation cover.

1. **Bare land (1)** - exposed soil, sand or rock, including sparse/scattered
   vegetation (isolated shrubs or grass tufts on otherwise bare ground). Dry
   sandy plains, rock, tracks, fallow fields that are predominantly bare at the
   cross in the wet-season panel. Do **not** call isolated green specks
   vegetation if the surrounding unit at the point is bare.
2. **Vegetation (2)** - grassland, shrub, woodland, trees, cropland (all types),
   and flooded vegetation. Evidence: at the cross, wet-season S2 is
   predominantly green/dark green, or the high-resolution chip shows a
   cultivated field, grass cover, shrubs or tree canopy. Grassland/fields that
   are green in the wet season are vegetation even if the high-resolution
   dry-season chip looks brown. Flooded vegetation / marsh (green plants in
   water) is vegetation, not water.
3. **Built-up (3)** - buildings, roofs, walled compounds, roads, settlements or
   other impervious surfaces at the point. The high-resolution chip is
   decisive: roofs and street patterns. A single isolated hut in otherwise
   vegetated/bare land does not make the point built-up unless the built
   surface occupies the immediate point area.
4. **Water bodies (4)** - open surface water (river, lake, reservoir, pond,
   seasonally flooded open water) visible at the point in either dated panel.
   In S2 wet-season it appears dark blue/black and smooth; in high-resolution it
   can show a dark channel/pond. Wet mud, dry riverbed, irrigated field or
   flooded vegetation are not water. If open water is present only in the wet
   season (seasonal pond/flood), still class it water.

Mixed/boundary points: choose the class covering the larger part of the
immediate central area and reduce confidence. Never use prior expectations
about the Sahel or about what the map is likely to say.

---

## 4. Confidence and review

Each label gets a confidence and an uncertainty flag:

* **high**: clear class in both panels, consistent sources, no material date
  mismatch or mixture.
* **medium**: class clear enough but one panel is temporally offset/cloudy, or
  the centre is slightly mixed; or a small/isolated feature.
* **low**: conflicting signals, boundary/mixed pixel, or evidence that could
  reasonably support two classes. `uncertain = true` must be set when the
  interpreter could not confidently choose; the best candidate may still be
  recorded but is flagged for review.
* **unobservable**: imagery missing/grey at the cross or completely obscured.

Protocol for uncertain points: the first interpreter records the candidate,
confidence `low` and `uncertain=true`. A second independent interpreter reviews
all `uncertain`/`low` points and a random 10 % of medium/high points, blind to
the first label, using the same panels plus dry-season S2 true colour and a
Landsat wet-season chip as extra context. If the two labels agree, the label is
accepted with the lower confidence; if they disagree, a third pass adjudicates;
if still unresolved, the point is classified `uncertain` and excluded from the
primary estimates. The excluded share and a bounded sensitivity analysis are
reported; no uncertain point is forced into a class.

No point is assigned a label from Dynamic World, ESA WorldCover, the Random
Forest map, the Phase 03 training labels or from a neighbour's product label.

---

## 5. Interpretation passes and record format

Interpretation is done in two independent blind passes by separate interpreter
sessions (AI image interpretation under this protocol; there is no human field
campaign). The first pass covers every usable point; the second covers the
review set. Each pass writes one JSON file per sheet:

```json
[{"sample_id": "2020_0001", "class": 2, "confidence": "medium",
  "uncertain": false, "evidence": "wet S2 green fields; HR shows cropland"}]
```

`class` is 1-4 or `null` if unobservable. Evidence is a short phrase grounded in
the visible panel, not in prior knowledge or coordinates. The sheet index
(`data/_sheet_index.json`) maps sheet files to sample IDs; sheet images live
outside the repository because the high-resolution chips are restricted Esri
imagery and are not redistributed. Raw records, imagery metadata (source,
release, acquisition date, sensor, resolution, window), pass files and the
compiled labels are kept in `data/`.

---

## 6. Known limitations stated up front

* Interpretation of 1-2 m / 10 m imagery is not field validation and not a
  probability sample of ground truth; it has its own error, quantified only by
  repeatability (second pass) and not by independent field data.
* The S2 panel is same-sensor as Dynamic World; high-resolution dates are
  offset from the map year at some points (recorded per point).
* The bare/vegetation boundary ("sparse vegetation") is a definitional
  judgement; the protocol fixes it as vegetation if green field/grass cover
  dominates the wet-season panel, bare if only isolated specks occur.
* Seasonal water: a point flooded only part of the year is water if open water
  is visible at the point in the year's wet-season composites, which can differ
  from an annual-mode product's label; this definitional difference is examined
  in the comparison reports.
* The fixed subsample (16/stratum) trades precision for feasible blind
  interpretation; intervals are wider than Phase 04's Dynamic World intervals.
