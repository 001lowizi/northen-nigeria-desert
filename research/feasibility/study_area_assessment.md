# Study Area Assessment

**Study:** Spatiotemporal Dynamics of Land Use/Land Cover, Vegetation Degradation and Environmental Change across the Nigerian Sahelian Belt (2020–2025)
**Phase:** 01 — Feasibility assessment
**Date:** 14 December 2026

---

## 1. Candidate states and their actual geography

The seven candidate states were verified inside Earth Engine against FAO GAUL 2025 (query `01_boundary_check.py`). All seven exist with exactly matching names; combined area **267,583 km²**; study bounding box **[3.471°E, 10.022°N, 14.678°E, 13.901°N]**.

| State | GAUL1_CODE | Area (km²) | Latitudinal range (bounding box) | Position |
|-------|-----------|-----------|----------------------------------|----------|
| Sokoto | 1550 | 32,335 | 11.582 – 13.901 °N | Far north-west; northern tip is the most Sahelian part of the western group |
| Borno | 1524 | 72,885 | 10.022 – 13.715 °N | Largest; spans ~3.7° of latitude — its south is well outside the Sahel |
| Yobe | 1552 | 44,959 | 10.568 – 13.376 °N | North-east; mostly semi-arid, southern margin transitional |
| Katsina | 1537 | 23,981 | 11.138 – 13.340 °N | Northern edge semi-arid |
| Kebbi | 1538 | 36,146 | 10.113 – 13.270 °N | Extends far south (to ~10.1 °N) along the Niger; southern Kebbi is Sudanian |
| Zamfara | 1553 | 33,765 | 10.863 – 13.160 °N | Transitional; southern parts markedly wetter |
| Jigawa | 1534 | 23,512 | 10.942 – 13.044 °N | Entirely north of 10.9 °N but never above 13.05 °N |

**Conclusion:** the candidate states span roughly **10.0 °N to 13.9 °N** — a latitude range of almost 4°, i.e. about 430 km north–south. The Sahel/Sudanian transition in West Africa lies within this span, so **the seven states cannot be treated as uniformly Sahelian.** Southern Kebbi, southern Borno, southern Zamfara and southern Yobe are clearly Sudanian; only the northern strips of the states sit in the semi-arid belt.

---

## 2. Authoritative administrative boundary sources

| Source | Access | Licence | Currency | Assessment |
|--------|--------|---------|----------|------------|
| **FAO GAUL 2025, level 1** (`FAO/GAUL/2025/level1`) | Native in Earth Engine | **CC-BY-4.0** (verified on the GEE catalog page) | 2025 | **Recommended.** FAO/UN product, standardised coding, current version, directly usable in GEE with no download, and citable (FAO 2025, doi:10.4060/cd4262en for the technical guidelines). Note: GAUL 2015 is deprecated in GEE and was replaced by GAUL 2025 — the field names changed (`GAUL0_NAME`, `GAUL1_NAME`, `ISO3_CODE`, …), which is why a schema probe was needed (see `gee_query_log.md`). |
| FAO GAUL 2015 (`FAO/GAUL/2015/level1`) | GEE | CC-BY-4.0 | 2015 | **Avoid** — deprecated; GEE emits a deprecation warning and it will eventually be removed. |
| geoBoundaries (ADM1, Nigeria) | Download from geoboundaries.org | CC-BY-4.0 (as published by the geoBoundaries project) | versions change | Good alternative for a **downloaded** boundary (e.g. for a figure or for work outside GEE). *Not verified in this phase — web search was unavailable (HTTP 402); confirm the current release and licence before citing.* |
| GADM | Download | Licence restricts redistribution/commercial use | periodic | **Avoid** for publication-grade redistribution; licence is more restrictive than CC-BY. *Details not re-verified this phase.* |
| OpenStreetMap state boundaries | Download/overpass | ODbL | continuous | Usable but quality varies by state; ODbL share-alike obligations apply. Not the primary choice. |
| Nigeria's national mapping agency (NIPOST/Office of the Surveyor General) | — | — | — | **Not used** — not readily open/redistributable; GAUL is the standard substitute in the literature. |

**Recommendation:** use **FAO GAUL 2025 level 1** as the analysis and reporting boundary. It is authoritative (FAO/UN), openly licensed (CC-BY-4.0), current (2025), and natively available in Earth Engine — which keeps the entire workflow inside one reproducible environment. All boundaries used in this assessment come from it (queries 01, 02, 03, 05).

---

## 3. Ecological-zone sources

### 3.1 What was verified

| Dataset | Access | Licence | Verification status |
|---------|--------|---------|---------------------|
| **RESOLVE Ecoregions 2017** (`RESOLVE/ECOREGIONS/2017`) | Native in GEE | **CC-BY-4.0** (field `LICENSE`, confirmed on catalog page) | **Verified**: catalog page fetched; query `05_ecoregions.py` executed successfully. Citation: Dinerstein et al. 2017, *BioScience* 67(6):534–545, doi:10.1093/biosci/bix014. |
| FAO GAUL 2025 (see §2) | GEE | CC-BY-4.0 | Verified |
| ESA WorldCover (land cover as an ecological proxy) | GEE | CC-BY-4.0 | Verified in phase (see `data_inventory.md`) |

### 3.2 Sources that could NOT be verified this phase

Web search was unavailable (HTTP 402), so the following are named as **candidates to confirm during research design**, not as established facts:

- **FAO GAEZ / FAO agro-ecological zones** for Nigeria (global or country layers) — widely used, but current download route and version not confirmed here.
- **Nigeria-specific ecological zone maps** (e.g. from the Federal Ministry of Environment, NESREA, or published NEST/ICRISAT/IITA studies delineating Sahel / Sudan / Guinea belts) — a Nigeria-specific layer would be the most locally authoritative, but must be obtained from a citable, redistributable source.
- **WWF biome layer** (`ECO/WWF/HydroSHEDS/Biomes` in GEE) — coarser than RESOLVE (biome rather than ecoregion); existence not re-checked this phase.

### 3.3 What the verified data actually show

Query `05_ecoregions.py` intersected RESOLVE 2017 with the dissolved seven-state geometry. Result:

| Ecoregion | Overlap (km²) | Share of study area | Extent inside study area |
|-----------|--------------|--------------------|--------------------------|
| **West Sudanian savanna** | 223,632 | **83.6 %** | 10.02–13.90 °N, 3.47–13.85 °E |
| **Sahelian Acacia savanna** | 36,449 | **13.6 %** | 11.10–13.69 °N, 10.02–14.67 °E |
| Lake Chad flooded savanna | 7,371 | 2.8 % | 12.15–13.71 °N, 13.31–14.68 °E |
| Mandara Plateau woodlands | 130 | 0.05 % | 10.94–11.13 °N, 13.67–13.86 °E |
| **Total** | **267,582** | 100 % | |

**This is the single most important finding of the study-area assessment.** On the best globally-standardised, openly-licensed ecoregion map available in Earth Engine:

- Only **~14 %** of the seven-state area belongs to the Sahelian Acacia savanna ecoregion.
- **~84 %** belongs to the **West Sudanian savanna** — the belt *south* of the Sahel.
- The Sahelian portion occurs mainly in the **east** (10.0–14.7 °E, i.e. Katsina/Jigawa/Yobe/Borno margin), not as a uniform northern strip across all seven states.

Caveats on this result:
1. RESOLVE ecoregions are **biogeographic** units (biodiversity assemblages), delineated circa 2017 — they are not a climatic classification, and their boundaries are generalised.
2. The Sahel–Sudan boundary is a **gradual transition**, not a line; any single map imposes a hard edge on a continuous rainfall gradient.
3. Because RESOLVE's Sahel polygon appears to exclude the arid north-west (Sokoto/Kebbi north), which local usage and rainfall would often call Sahelian, an **independent rainfall-based check is required** (see recommendation below).

---

## 4. Recommended study boundary

### Recommendation: a two-tier boundary (reporting units + ecological strata)

**Tier 1 — Reporting / administrative unit (primary boundary):**
The **seven states as verified in FAO GAUL 2025** (267,583 km²). This is the boundary for:
- image collection filtering and all Earth Engine processing,
- area accounting and transition statistics,
- policy-facing reporting (Nigeria's administrative structure, Great Green Wall implementation units).

**Tier 2 — Ecological strata (analysis strata, reported separately):**
Partition the study area into ecological strata so that no result is labelled "Sahelian" unless it comes from the Sahelian part:

1. **RESOLVE ecoregion strata** — Sahelian Acacia savanna / West Sudanian savanna / Lake Chad flooded savanna (+ Mandara Plateau as a negligible sliver), as computed above.
2. **Aridity/rainfall strata (to be computed in the research-design phase)** — derived from CHIRPS long-term mean annual precipitation (e.g. < 500 mm, 500–750 mm, > 750 mm bands). This provides an independent check on the ecoregion map and follows the standard climatic definition of the Sahel (semi-arid belt between the Sahara and the Sudanian savanna; roughly 200–700 mm/yr, with the strict Sahelian band commonly quoted at ~200–700 mm and the Nigeria-specific Sahel/Sudan boundary commonly placed around the 500 mm isohyet, ~12.5–13 °N).

*Rationale:* a rainfall-based stratum is both more defensible for a *climate-sensitive* study and easy to compute reproducibly from CHIRPS without new external data. Where the two stratifications disagree, results should be reported for both.

### Alternatives considered

| Option | Verdict |
|--------|---------|
| **(a) Seven states as one undifferentiated unit** | Rejected as the *only* basis: 84 % is Sudanian, so blanket "Nigerian Sahelian Belt" claims would be wrong. Acceptable as the *administrative* frame if Tier 2 strata are always reported alongside. |
| **(b) Only the Sahelian ecoregion portion (~36,400 km²)** | Rejected as the sole unit: too small relative to the effort, and it would exclude northern Sokoto/Kebbi that local and rainfall-based definitions include. Could be used as a *focal subset* for a "core Sahel" sensitivity analysis. |
| **(c) A latitudinal cut (e.g. all land north of 13 °N)** | Rejected: an arbitrary line that cuts through states and ignores the longitudinal variation of the isohyets (the Sahel dips south in the west and north in the east). |
| **(d) Rainfall-defined belt inside the seven states (MAP < ~600 mm)** | **Recommended alongside (Tier 2, stratum 2)** — climatically meaningful, reproducible from CHIRPS, and directly relevant to a vegetation/drought study. |
| **(e) Expand the state list (add Kano, Kaduna, Gombe, Bauchi, Adamawa)** | Not recommended now: these are predominantly Sudanian/Guinean and would dilute the Sahelian signal. Worth revisiting only if the research question becomes "northern Nigeria" rather than "Sahelian belt". |

### Recommended wording for the study

> "The study covers the seven northern Nigerian states of Sokoto, Kebbi, Zamfara, Katsina, Jigawa, Yobe and Borno (267,583 km²; 3.47–14.68 °E, 10.02–13.90 °N), which together span the Sahelian–Sudanian transition. Results are reported separately for the Sahelian and Sudanian portions of the study area, delineated using the RESOLVE 2017 ecoregions and verified against CHIRPS long-term rainfall."

This phrasing is accurate, defensible, and still allows the project title's "Sahelian Belt" framing — provided the strata are respected in the analysis.

---

## 5. Ecological context relevant to interpretation

- The Sahel is defined as the **transition zone** between the Sahara (north) and the Sudanian savanna (south), with annual rainfall roughly 100–200 mm at the desert edge rising to ~700–1,000 mm at the Sudanian margin (Wikipedia/WWF summary of the WWF ecoregion definition; the same rainfall logic underlies the FAO and Nigerian national belt definitions).
- The **Sahelian Acacia savanna** is characterised by grass cover with scattered drought-tolerant *Acacia*, a long dry season, and highly irregular rainfall — bare ground during the dry season is *normal*, not degradation.
- The **West Sudanian savanna** carries denser tree cover (Combretaceae, *Parkia*, shea, baobab) with sorghum/millet parklands, and 750–1,000+ mm rainfall.
- Consequently, a change from "open savanna" to "bare land" means something **different in each stratum**: in the Sahelian stratum it may be seasonal or drought-related; in the Sudanian stratum it is more likely to indicate land-use change (felling, cultivation). Analysis must be stratified for this reason alone.

---

## 6. Data-quality notes for the boundary

- GAUL is assembled from "the best available data from most reliable sources" and matched to a UN reference for international boundaries; it is a **generalised** boundary product. It is adequate for regional analysis but should not be used for parcel-level or boundary-dispute work.
- GAUL 2025 is a **2025 vintage** boundary; no state boundaries in northern Nigeria are known to have changed during 2020–2025, so a single boundary is valid across the study window.
- Areas reported here are **geodesic** (computed on the ellipsoid via `geometry().area()`), so they differ slightly from official state figures published on other projections.

---

## 7. Deliverable checklist for this document

- [x] Authoritative, openly accessible administrative boundary identified and verified in Earth Engine
- [x] Ecological-zone datasets identified; the recommended one verified and executed
- [x] All seven states confirmed present; no state assumed Sahelian
- [x] Evidence produced showing the seven states are predominantly Sudanian per RESOLVE
- [x] A scientifically defensible, two-tier study boundary recommended, with rejected alternatives documented
- [ ] Rainfall-based verification stratum — **deferred to the research-design phase** (requires a CHIRPS climatology reduction, deliberately not run in this phase under the computational rules)
