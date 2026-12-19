# Where and why the products disagree

Phase 05 maps pairwise disagreement between the RF maps, Dynamic World (DW)
and ESA WorldCover (WC) on the common 250 m display grid inside the seven
states, identifies 0.25-degree hotspot blocks, classifies the dominant
disagreement type per block, and tests whether disagreement concentrates where
the RF map itself changed from bare to vegetation between 2020 and 2025.
Agreement between products is **not** accuracy and a majority class is **not**
ground truth; this report is a product comparison, scored separately against
the independent reference in `independent_accuracy_report.md`.

* Grid: 790 x 2280 display grid, extent [3.4711, 10.0222, 14.6781, 13.901],
  cos-latitude weighted, seven-state mask (918,567 valid pixels).
* Hotspots: 420 blocks of 0.25 deg; disagreement fraction = share of valid
  pixels where the two products differ.
* Data: `data/_disagreement.json`, `disagreement/hotspots_*.csv`;
  figures `figures/fig_disagreement_hotspots.png`,
  `figures/fig_product_agreement_maps.png`.
* Script: `57_disagreement.py` (local only; no Earth Engine).

---

## 1. Pairwise agreement on the display grid

| pair | pixel agreement | kappa | reading |
| --- | ---: | ---: | --- |
| RF2020 vs DW2020 | 0.755 | 0.437 | moderate; shared vegetation dominance |
| RF2025 vs DW2025 | 0.832 | 0.416 | higher raw agreement, same kappa |
| RF2020 vs WC2020 | 0.691 | 0.064 | raw agreement from vegetation share only |
| RF2025 vs WC2021 | 0.828 | 0.118 | same |
| DW2020 vs WC2020 | 0.734 | 0.075 | DW and WC both vegetation-heavy |
| DW2025 vs WC2021 | 0.858 | 0.142 | same |
| RF2020 vs RF2025 | 0.751 | 0.387 | the RF map changed over 5 years |
| DW2020 vs DW2025 | 0.822 | 0.494 | DW changed less |
| WC2020 vs WC2021 | 0.994 | 0.825 | WC versions nearly identical |

All RF-WC kappas are near zero: the products share the vegetation class but
disagree on almost every bare cell. RF-DW kappas (0.42-0.44) are the only
moderate ones. WC's near-identity across versions confirms that WC disagreement
is a legend/crosswalk effect, not a version effect.

---

## 2. Disagreement hotspots

### 2.1 RF vs DW 2025 (top decile > 0.355)

Top-20 dominant types: **19 bare-vegetation, 1 water-related, 0 built**.
Strongest block: 13.025 N, 10.365 E (Yobe) at 0.538 disagreement, 99 % of it
bare-vegetation, with 21 % of the block's pixels being RF bare->vegetation
change. Other top blocks sit in Yobe and along the Niger border (12.273 N,
14.59 E, water-related at 0.531).

Spearman correlation of block disagreement with the block's RF bare->vegetation
share: **0.699**; with RF vegetation->bare share: 0.653.

### 2.2 RF vs DW 2020 (top decile > 0.466)

Top-20: **15 bare-vegetation, 5 water-related, 0 built**. Strongest block
13.525 N, 12.872 E at 0.677 (mixed, 37 % water-related); second12.774 N,
3.847 E at 0.676 (bare-vegetation, 67 %). Water-related hotspot blocks appear
near 12.774 N/10.365 E (Jigawa), 12.273 N/14.59 E and 13.776 N/13.373 E -
seasonal water bodies and reservoirs where RF sees open water and DW does not.

Spearman with RF bare->vegetation share: **0.773**; with vegetation->bare:
0.593.

### 2.3 RF vs WC 2020 (top decile > 0.748)

Top-20: **all 20 bare-vegetation**. Disagreement is near-total (0.89-0.955)
across Yobe and the western Sahel, because WC has essentially no bare class
there. Spearman with RF bare->vegetation share: **0.905** - the strongest
relationship of the three, as expected from WC's crosswalk.

---

## 3. What the disagreement is made of

| disagreement type | RF-DW 2025 top-20 | RF-DW 2020 top-20 | RF-WC 2020 top-20 |
| --- | ---: | ---: | ---: |
| bare-vegetation | 19 | 15 | 20 |
| water-related | 1 | 5 | 0 |
| built-related | 0 | 0 | 0 |
| other | 0 | 0 | 0 |

Three causes, in order of importance:

1. **Bare/vegetation cover-density boundary.** Dominates every hotspot table
   and correlates strongly with the RF map's own bare->vegetation change
   (Spearman 0.70-0.91). This is the sparse-vegetation definitional tension:
   DW and WC put the boundary toward vegetation (grass/shrub/cropland ->
   vegetation), RF moves it somewhat toward bare, and the independent
   reference moves it furthest toward bare. Hotspot blocks in Yobe and along
   the Niger are precisely the transition zone where cover is 5-30 %.
2. **Seasonal water vs annual water call.** The second RF-DW 2020 hotspot
   class (5 of 20 blocks). RF's dry-season composite plus seasonal ponding
   produces open-water pixels that DW's annual product misses; the independent
   reference also sees seasonal water, which is why RF's water UA is low but
   its water PA is moderate.
3. **Built-up density.** No top-20 block is built-dominated, but built
   disagreement exists at lower intensity (RF maps ~2x DW's built-up); it is
   too spatially scattered to dominate a 0.25-degree block.

### 3.1 Does disagreement track the Phase 04 bare->vegetation transitions?

Yes, strongly. Blocks where the RF map changed bare->vegetation between 2020
and 2025 are exactly the blocks where RF and DW (and especially RF and WC)
disagree most (Spearman 0.699 / 0.773 / 0.905). This does **not** mean the RF
transitions are correct or incorrect; it means the products' disagreement is
structured along the same bare/vegetation boundary that Phase 04's change
analysis moved. The independent reference does not support reading those
transitions as vegetation recovery (see below and
`revised_change_assessment.md`).

---

## 4. Do the transition zones look like vegetation in the reference?

Using the Phase 05 subsample points whose **display-grid pixel** is RF
bare->vegetation (pixel 2020 = 1, pixel 2025 = 2):

| set | n points | reference bare | reference vegetation | reference built | reference water |
| --- | ---: | ---: | ---: | ---: | ---: |
| RF bare->veg points, 2020 labels | 60 | 42 | 11 | 6 | 1 |
| RF bare->veg points, 2025 labels | 76 | 55 | 12 | 9 | 0 |

And among 2020 RF map-class-1 (bare) sample points, split by whether their
display pixel flips to vegetation in 2025:

| group | n | reference bare | reference vegetation |
| --- | ---: | ---: | ---: |
| pixel flips bare->veg | 69 | 53 | 14 |
| pixel stays bare | 35 | 29 | 6 |

The reference reads most RF transition-zone points as **bare**, in both years,
and the flipping points are not more reference-vegetation than the stable
points (77 % vs 83 % reference bare). The Phase 04 bare->vegetation hotspots
are therefore best interpreted as **boundary/definition shifts and classifier
behaviour along the sparse-vegetation gradient**, not as observed vegetation
recovery. This is a direct, sample-based challenge to Phase 04's headline
change claim.

Caveat: the 2020 and 2025 Phase 05 subsamples are separate draws (only 47
rounded coordinates overlap), so these are cross-sectional evidence about
transition-zone points, not a paired reference transition matrix.

---

## 5. Case studies of disagreement

Five illustrative points (`59_case_studies.py`, `figures/fig_case_*.png`,
`disagreement/case_study_summary.csv`, `figures/fig_case_locations.png`):

| theme | sample | year | state | RF map -> reference | what it shows |
| --- | --- | --- | --- | --- | --- |
| bare_to_veg | 2020_0206 | 2020 | Borno | bare -> vegetation | an RF 2020-bare point whose 2025 pixel is vegetation; reference reads vegetation in 2020 - transition-zone ambiguity |
| bare_veg | 2025_0428 | 2025 | Borno | bare -> vegetation | RF bare vs reference vegetation on pale sandy soil with scattered green - the cover-density boundary |
| sparse_veg | 2025_0239 | 2025 | Yobe | vegetation -> bare | RF vegetation vs reference bare (sparse shrub/grass on sand) - the sparse-vegetation tension in one point |
| veg_built | 2020_0187 | 2020 | Kebbi | built-up -> vegetation | high-confidence reference vegetation, RF built-up - RF's inclusive built class |
| water | 2020_0298 | 2020 | Kebbi | water -> bare | pale sand/mud bar beside dark water; RF water - seasonal water/sediment confusion |

Each figure has HR, S2 wet, S2 dry and Landsat wet panels above and RF 2020,
RF 2025, DW map-year and WC map-year crops below. The case studies are
illustrative, not validation.

> **Archive note (19 December 2026).** The six `fig_case_*.png` files embed
> restricted Esri/Maxar/Vantor imagery and are excluded from the public
> repository/Zenodo archive; the table, `case_study_summary.csv` and this
> textual record are retained. See
> [`DATA_AVAILABILITY.md`](../../DATA_AVAILABILITY.md).

---

## 6. Publication-ready outputs from this analysis

* `figures/fig_disagreement_hotspots.png` - hotspot maps for RF-DW 2020/2025
  and RF-WC 2020 with dominant disagreement type.
* `figures/fig_product_agreement_maps.png` - full pairwise agreement maps on
  the display grid.
* `tables/t_disagreement_hotspots.md` - top-20 blocks per pair with dominant
  type and bare->vegetation share.
* `disagreement/hotspots_rf_vs_dw_2020.csv`,
  `hotspots_rf_vs_dw_2025.csv`, `hotspots_rf_vs_wc_2020.csv` - full block
  tables.
* `figures/fig_case_*.png` + `fig_case_locations.png` - five case studies.
* Text: the hotspot/type table in Section 3 and the transition-zone reference
  table in Section 4 are directly quotable.

## 7. Limitations

* Display-grid comparison uses the RF display raster (250 m majority product);
  sample `map_class` can differ from the rounded display pixel (case-study
  selection checks equality).
* Block hotspots are descriptive; 420 blocks with a 0.25-deg scale cannot
  resolve field-scale disagreement.
* Disagreement correlates with RF change, but correlation does not identify
  which product is right; only the independent reference can, and it is itself
  limited (see `independent_reference_assessment.md`).
* No rainfall re-analysis was done; the bare/vegetation boundary effect is
  treated as definition + classifier, not attributed to rainfall.
