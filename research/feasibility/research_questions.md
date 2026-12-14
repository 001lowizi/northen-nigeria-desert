# Research Questions and Hypotheses

**Study:** Spatiotemporal Dynamics of Land Use/Land Cover, Vegetation Degradation and Environmental Change across the Nigerian Sahelian Belt (2020–2025)
**Phase:** 01 — Feasibility assessment
**Date:** 14 December 2026

These questions are drafted for review before any classification work begins. They are deliberately framed to avoid the most common interpretive error in Sahelian remote-sensing studies: **treating the presence of bare ground, or a decline in greenness, as evidence of desertification.**

---

## 1. Framing principle: observation vs. inference

Every question below separates three layers:

| Layer | What it is | How it is measured here |
|-------|-----------|--------------------------|
| **Observed change** | A measurable difference in the land surface signal between dates | LULC class transitions, vegetation-index trends, surface-water extent, built-up expansion |
| **Attributed process** | The land-use or ecological process consistent with that change (still an interpretation) | Cropland expansion, deforestation, urban growth, degradation of rangeland |
| **Inferred driver** | The environmental or human driver hypothesised to cause the process | Rainfall variability, drought, conflict-driven displacement, population pressure, fire |

A change in bare-soil fraction is an *observation*. "Desertification" is a *process claim* that requires evidence that land productivity has declined beyond the range of natural variability — not merely that bare soil exists in a semi-arid landscape, where bare soil is the seasonal norm.

---

## 2. Primary research questions

**RQ1 — Land use/land cover dynamics.**
How did the distribution and extent of LULC classes (cropland, closed/open savanna woodland, grassland, bare land, built-up, water) change across the study area between 2020 and 2025, and which transitions dominate?

- *Observation:* class area and transition matrix between reference dates.
- *Attribution:* e.g. grassland → cropland indicates agricultural conversion, not degradation.
- *Constraint:* requires seasonal compositing (wet vs dry) so that class differences are not phenological artefacts.

**RQ2 — Vegetation condition and degradation.**
Did vegetation condition (greenness, cover, productivity) show persistent decline between 2020 and 2025, after removing the seasonal cycle and accounting for rainfall variability?

- *Observation:* trends in peak-season and dry-season NDVI/EVI, and in vegetation-cover fraction.
- *Attribution:* "degradation" only where decline persists across seasons **and** is not explained by concurrent rainfall decline or by conversion to cropland.
- *Explicit null:* much of the inter-annual variation will be normal wet/dry fluctuation in a semi-arid system.

**RQ3 — Bare-land dynamics and the desertification claim.**
Did bare or sparsely vegetated land expand over the study period, and is that expansion a permanent loss of productive land, a seasonal/phenological signal, or a land-use change (fallow, post-harvest, cleared ground)?

- *Observation:* dry-season and wet-season bare-soil extent, and their year-to-year trajectory.
- *Attribution:* requires distinguishing *persistent* bare land (>1 consecutive season) from *seasonal* bare land.
- *Caution:* bare land is a natural and extensive class in the Sahel; its presence is not evidence of degradation.

**RQ4 — Agricultural land conversion.**
What is the rate and spatial pattern of conversion of savanna/grassland to cropland, and where is cropland intensifying or being abandoned (fallow cycles)?

- *Observation:* cropland area trajectory; transitions from and to cropland.
- *Attribution:* abandonment and re-cultivation must not be mislabelled as degradation or recovery.

**RQ5 — Drought and vegetation stress.**
What was the rainfall regime over 2020–2025 (CHIRPS), did any drought episodes occur, and how did vegetation respond — immediately, or with lag?

- *Observation:* rainfall totals/anomalies, vegetation response metrics.
- *Inference:* drought-related stress is inferred only where vegetation decline co-occurs with, and is spatially consistent with, rainfall deficit — and where no land-cover transition explains it.

**RQ6 — Surface water and hydrological change.**
Did surface-water bodies (Lake Chad margin, reservoirs, rivers, seasonal ponds) change in extent over the study period?

- *Observation:* water extent at comparable seasonal dates.
- *Limitation:* the standard JRC product ends in 2021, so 2022–2025 requires an alternative approach (see `data_inventory.md`).

**RQ7 — Settlement and human pressure.**
How did built-up area and human settlement footprint change, and how does it spatially relate to observed land-cover transitions?

- *Observation:* GHSL built-up epochs; night-time lights as corroboration.
- *Caution:* GHSL 2025 is a projection, not an observation (see `data_inventory.md`).

---

## 3. Hypotheses (to be tested, not assumed)

- **H1:** LULC change over 2020–2025 is dominated by agricultural expansion and land-use cycling rather than by net bare-land expansion.
- **H2:** Apparent "vegetation decline" in dry-season imagery is largely phenological and disappears (or weakens substantially) when compared like-for-like (same season, rainfall-adjusted).
- **H3:** Where genuine vegetation degradation exists, it is spatially concentrated near settlement, cultivated-land margins, and routes of human access — not uniformly across the aridity gradient.
- **H4:** Rainfall variability over 2020–2025 explains a substantial share of inter-annual vegetation variation; residual (rainfall-unexplained) decline is the appropriate signal for degradation.
- **H5:** Bare-land expansion, where observed, is predominantly reversible (fallow, harvest timing) rather than a progressive, one-way shift toward desert conditions.

---

## 4. Questions that must NOT be asked of this data

1. *"How much desertification has occurred?"* — presumes the conclusion; unfalsifiable as posed.
2. *"Is the Sahara advancing?"* — the study area contains almost no direct Sahara–Sahel contact, and a vegetation trend cannot establish desert boundary movement.
3. *"Does bare soil prove degradation?"* — no; bare soil is the seasonal default in much of the study area.

---

## 5. Open questions to resolve during research design

| # | Question | Why it matters | Status |
|---|----------|----------------|--------|
| Q1 | What is the defensible *ecological* study boundary — the seven states, or the portion of them inside the Sahelian/Sudanian transition? | Determines whether results are reported as "Sahelian" or as "northern Nigerian states" | Partly answered: RESOLVE puts only ~14% of the seven states in the Sahelian Acacia savanna (see `study_area_assessment.md`) |
| Q2 | Which seasonal observation windows give the most reliable comparison? | Wet-season cloud vs dry-season phenology bias | Answered from availability data: see `data_inventory.md` and `research_feasibility_report.md` |
| Q3 | What reference dates/years should anchor the change analysis (e.g. 2020 vs 2025 composites, or annual time series)? | Determines whether we detect trend or endpoint difference | Open — requires design review |
| Q4 | How should rainfall adjustment be performed (CHIRPS annual, seasonal, SPI)? | Without it, H2/H4 cannot be tested | Open |
| Q5 | Is a 5–6 year window long enough to claim a "trend"? | Short windows are dominated by inter-annual variability; claims must be framed as *change over the study period*, not long-term trend | Open — affects wording of all conclusions |
| Q6 | Which classification scheme (number of classes, legend) is realistic at 10–30 m for this area? | Affects accuracy assessment design and comparability with ESA WorldCover | Open |
| Q7 | How will conflict-related access/instability in Borno and Zamfara affect ground-truthing? | Limits accuracy-assessment strategy (likely image-based labelling + sparse reference data) | Open |

---

## 6. Potential contribution of the study

- A rigorous, **seasonally-controlled** 2020–2025 LULC account of a region that is under-represented relative to its size and environmental sensitivity.
- Explicit separation of *observed* land-surface change from *inferred* environmental drivers — a methodological contribution given how often these are conflated in the desertification literature.
- A reproducible Earth Engine workflow (metadata-logged, as started in `gee_query_log.md`) that other groups can re-run.
- Evidence relevant to the Great Green Wall and to national afforestation/desertification-control reporting for northern Nigeria.
