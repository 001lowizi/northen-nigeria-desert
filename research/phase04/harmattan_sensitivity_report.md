# Harmattan aerosol sensitivity

The dry-season window (1 November - end February) is the Harmattan season. Mineral
dust lifted from the Sahel is transported south over the study area and adds path
radiance that a surface-reflectance product does not fully remove. Phase 03 masked
clouds with Cloud Score+ at `cs_cdf >= 0.60`, a threshold chosen on observation
depth, not on dust. Phase 04 asks a narrow question: **do the dry-season index
values, the state pattern, or the 2020→2025 change depend on that choice?**

The answer is: the values shift slightly, the pattern does not, and the change
does not flip sign. The dust itself is highly variable between the two mapped
years, which makes the insensitivity a meaningful result rather than a null one.

Scripts: `44_harmattan.py` (strict-mask composites, pattern check),
`44b_aerosol.py` (dust context) and `44c_union_zonal.py` (study-area means on
the seven-state union, so the levels match the Phase 03 composites). Data:
`data/_harmattan.json`, table `t_harmattan.md`, figure
`fig_harmattan_sensitivity.png`.

---

## 1. What was done, and what was deliberately not done

| test | implementation |
| --- | --- |
| stricter mask | rebuild the dry composite for **dry2020 and dry2025 only** at `cs_cdf >= 0.80`; compare NDVI, EVI, SAVI, BSI, MNDWI and clear-observation count |
| pattern stability | state means and state ranks under the two thresholds; sign of the 2020→2025 change under each |
| dust context | Sentinel-5P UV absorbing aerosol index (AAI), seasonal mean, 90th percentile, and frequency of days with AAI > 1 |
| not done | rebuilding all twelve Phase 03 windows; any reflectance-based dust screen |

**Why not all twelve windows.** The LULC product uses only dry2020 and dry2025.
If those two are insensitive, no other dry window can change the map, and
rebuilding the other ten would spend Earth Engine quota to answer a question the
map does not ask. The Phase 03 composites are reused unchanged.

**Why not a reflectance screen.** Rejecting bright pixels would delete bare
ground, sand and rock - the surfaces this study exists to map - so a
brightness-based dust filter is circular here. That is a limitation, stated rather
than engineered around: a dust layer that brightens a pixel without changing its
spectral shape would survive both the 0.60 and the 0.80 mask.

---

## 2. Dust differed sharply between the two mapped years

Sentinel-5P absorbing aerosol index, dry windows, study area (no cloud screening;
AAI is not a dust concentration):

| window | mean AAI | 90th percentile | share of days AAI > 1 |
| --- | --- | --- | --- |
| dry2020 | −0.64 | 0.13 | 1.4 % |
| dry2025 | +0.84 | 1.68 | 41.0 % |

The Harmattan months, pooled 2020-2026:

| month | mean AAI | 90th percentile | share AAI > 1 |
| --- | --- | --- | --- |
| November | 0.36 | 0.98 | 10.8 % |
| December | 0.37 | 1.11 | 16.2 % |
| January | 0.65 | 1.54 | 33.3 % |
| February | 0.91 | 1.81 | 51.1 % |

Dust builds through the window, peaking in February, which is the expected
Harmattan cycle. The important point is the year contrast: **dry2025 was a
substantially dustier season than dry2020** by every statistic. Any test of mask
sensitivity that only looked at a quiet year would prove little; this one is run
on the dustiest year in the record.

A negative seasonal mean in 2020 is not "clean air". A mean over all retrieved
scenes mixes dust (positive) with cloud and non-absorbing aerosol (negative), so
the mean can sit below zero in a season with some dust days. That is why the 90th
percentile and the dust-day frequency are the interpretable quantities, and why
only contrasts between windows are used.

---

## 3. The strict mask changes the values a little, not the pattern at all

Study-area means, adopted mask (0.60) versus strict mask (0.80):

| window | index | 0.60 | 0.80 | difference |
| --- | --- | --- | --- | --- |
| dry2020 | NDVI | 0.2444 | 0.2458 | +0.0014 |
| dry2020 | EVI | 0.1729 | 0.1735 | +0.0006 |
| dry2020 | BSI | 0.1788 | 0.1792 | +0.0004 |
| dry2020 | MNDWI | −0.4863 | −0.4881 | −0.0018 |
| dry2025 | NDVI | 0.2512 | 0.2539 | +0.0027 |
| dry2025 | EVI | 0.1721 | 0.1729 | +0.0008 |
| dry2025 | BSI | 0.1837 | 0.1855 | +0.0018 |
| dry2025 | MNDWI | −0.4988 | −0.5034 | −0.0046 |

The sign of every shift is consistent: tightening the mask slightly **raises**
NDVI and **lowers** MNDWI, i.e. residual haze in the adopted composite depresses
vegetation indices a little and inflates the water index a little. The magnitudes
are small - 0.6-1.1 % of the NDVI value - and are one to two orders of magnitude
smaller than the class boundaries the map depends on.

The shift is larger in the dusty year (dry2025) than in the clean one, which is
the correct behaviour for a dust effect and evidence that the comparison is
measuring what it claims to measure.

**Pattern.** Across the seven states, the two thresholds produce almost identical
state means and identical state rankings:

| window × index | Pearson r (state means) | Spearman rho (state ranks) | mean signed change |
| --- | --- | --- | --- |
| dry2020 NDVI | 0.997 | 1.000 | +0.0017 |
| dry2020 BSI | 0.997 | 0.964 | +0.0004 |
| dry2020 EVI | 0.996 | 1.000 | +0.0008 |
| dry2025 NDVI | 1.000 | 1.000 | +0.0028 |
| dry2025 BSI | 0.998 | 1.000 | +0.0019 |
| dry2025 EVI | 0.999 | 0.991 | +0.0008 |

No state changes rank in NDVI; one adjacent pair swaps in dry2020 BSI. The spatial
pattern is not a mask artefact.

**Change.** The 2020→2025 dry-season change in study-area NDVI is **+0.0068** at
the adopted mask and **+0.0081** at the strict mask; BSI change is **+0.0049** and
**+0.0063**. Same sign, same order, slightly larger under the strict mask.

**Observation cost.** Requiring `cs_cdf >= 0.80` retains 96.5 % of the observations
in dry2020 and 92.9 % in dry2025 (per state 89.6-98.1 %). A stricter mask is not
expensive in this dataset, which is why the adopted 0.60 threshold can be defended
as a cloud decision rather than a data-availability compromise.

---

## 4. What this does and does not establish

Established:

* the dry-season index values move by less than 0.003 NDVI under a mask twice as
  strict, in the dustiest year of the record;
* the state pattern and the sign of the 2020→2025 change survive the mask change;
* the direction of the bias is consistent with haze (NDVI low, MNDWI high), and
  the bias is larger in the dustier year;
* the Phase 03 composites do not need to be rebuilt for the LULC work.

Not established:

* that the composites are dust-corrected. They are not; they are masked. A
  homogeneous dust layer that survives Cloud Score+ and preserves spectral shape
  would still bias the indices, and nothing here can detect that.
* that the water class is unaffected. The mask shift moves MNDWI by 0.002-0.004
  toward less water, which is a small push in the direction that would reduce the
  map's water over-prediction. It is too small to explain that over-prediction
  (the map claims 8,733 km², the design-based estimate is 1,800 km²).
* that the 2020→2025 difference is a real surface change. It is small in the dry
  season (+0.007 to +0.008 NDVI), several times larger in the wet season (Section
  4 of the change report), and two dates cannot separate a trend from interannual
  variability.

---

## 5. Limitations

* **AAI is an index, not a concentration.** No AERONET or sun-photometer data are
  used; the AAI is read at 3.5 km with no cloud screening and is interpreted only
  as a relative dust indicator across windows.
* **Two windows, not a time series.** Mask sensitivity is tested where the map
  needs it, not across the full 2020-2025 record.
* **Spatial scale.** The comparison is at 1 km over states; a dust plume that
  affects a sub-state area for a few days is averaged out. The per-state table in
  `t_harmattan.md` is the finest resolution reported.
* **No independent surface reference.** There is no ground radiometry against
  which to check whether the 0.80 composite is more correct than the 0.60 one.
  This report shows the result is insensitive to the choice; it does not show
  which choice is better.
