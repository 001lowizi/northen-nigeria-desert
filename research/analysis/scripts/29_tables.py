"""Emit markdown tables from the Phase 03 payloads (no EE calls)."""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
comp = json.loads((DATA / "_seasonal_composites.json").read_text(encoding="utf-8"))
rain = json.loads((DATA / "_rainfall_seasonal.json").read_text(encoding="utf-8"))
water = json.loads((DATA / "_water_extent.json").read_text(encoding="utf-8"))
summ = json.loads((DATA / "_seasonal_summary.json").read_text(encoding="utf-8"))

W = comp["windows"]
ORDER = [f"{s}{y}" for y in range(2020, 2026) for s in ("wet", "dry")]
STATES = ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]
STRATA = ["S1_core_sahel", "S2_transition", "S3_sudanian"]
out = []


def p(s=""):
    out.append(s)


p("### Seasonal composite coverage\n")
p("| Window | Dates | Scenes (CS+) | Clear obs / pixel | % pixels with >= 3 obs |")
p("|---|---|---|---|---|")
for w in ORDER:
    d = W[w]
    p(f"| {w} | {d['start']} to {d['end']} | {d['scenes_cs']} | "
      f"{d['mean_valid_obs']:.1f} | {100 * d['frac_ge3']:.1f} |")

p("\n### Index means by season window (study area)\n")
p("| Window | NDVI | SAVI | EVI | BSI | MNDWI |")
p("|---|---|---|---|---|---|")
for w in ORDER:
    o = W[w]["overall"]
    p(f"| {w} | {o['NDVI']:.3f} | {o['SAVI']:.3f} | {o['EVI']:.3f} | "
      f"{o['BSI']:.3f} | {o['MNDWI']:.3f} |")

p("\n### Index means by rainfall stratum\n")
p("| Window | S1 NDVI | S2 NDVI | S3 NDVI | S1 BSI | S2 BSI | S3 BSI |")
p("|---|---|---|---|---|---|---|")
for w in ORDER:
    b = W[w]["by_stratum"]
    p(f"| {w} | " + " | ".join(f"{b[s]['NDVI']:.3f}" for s in STRATA) + " | " +
      " | ".join(f"{b[s]['BSI']:.3f}" for s in STRATA) + " |")

p("\n### NDVI by state\n")
p("| Window | " + " | ".join(STATES) + " |")
p("|---" * (len(STATES) + 1) + "|")
for w in ORDER:
    p(f"| {w} | " + " | ".join(f"{W[w]['by_state'][s]['NDVI']:.3f}" for s in STATES) + " |")

p("\n### Wet/dry NDVI contrast by stratum\n")
p("| Stratum | " + " | ".join(str(r["year"]) for r in summ["wet_dry_contrast"]
                               if r["stratum"] == STRATA[0]) + " |")
p("|---" * 7 + "|")
for s in STRATA:
    vals = [r["wet_minus_dry"] for r in summ["wet_dry_contrast"] if r["stratum"] == s]
    p(f"| {s} | " + " | ".join(f"{v:+.3f}" for v in vals) + " |")

p("\n### Wet-season NDVI by stratum\n")
p("| Stratum | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | OLS slope / yr |")
p("|---|---|---|---|---|---|---|---|")
for s in STRATA:
    vals = [r["ndvi_wet"] for r in summ["wet_dry_contrast"] if r["stratum"] == s]
    sl = summ["wet_ndvi_slopes"][s]["wet_ndvi_ols_slope_per_year"]
    p(f"| {s} | " + " | ".join(f"{v:.3f}" for v in vals) + f" | {sl:+.4f} |")

p("\n### Seasonal rainfall (mm), study area\n")
p("| Season | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |")
p("|---|---|---|---|---|---|---|---|---|---|---|")
for season in ("wet", "dry"):
    vals = [rain["derived"]["overall"][f"{season}{y}"] for y in range(2016, 2026)]
    p(f"| {season} | " + " | ".join(f"{v:.1f}" for v in vals) + " |")

p("\n### Rainfall anomaly (% of 2016-2025 mean), study years\n")
p("| Season | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |")
p("|---|---|---|---|---|---|---|")
for season in ("wet", "dry"):
    vals = [rain["derived"]["anomaly_pct"][f"STUDY_AREA|{season}{y}"] for y in range(2020, 2026)]
    p(f"| {season} | " + " | ".join(f"{v:+.1f}" for v in vals) + " |")

p("\n### Wet-season rainfall by state (mm)\n")
p("| Year | " + " | ".join(STATES) + " |")
p("|---" * (len(STATES) + 1) + "|")
for y in range(2020, 2026):
    p(f"| {y} | " + " | ".join(f"{rain['derived']['by_state'][f'wet{y}'][s]:.0f}"
                               for s in STATES) + " |")

p("\n### Surface water extent\n")
p("| Window | Water in >=1 obs (%) | Water in >=50 % obs (%) | Mean clear obs |")
p("|---|---|---|---|")
for w in ORDER:
    d = water["windows"][w]
    p(f"| {w} | {100 * d['frac_any_water']:.2f} | {100 * d['frac_persistent_water']:.2f} | "
      f"{d['mean_clear_obs']:.1f} |")
j = water["jrc_reference"]
p(f"\nJRC GSW reference: >=75 % occurrence covers {100 * j['frac_area_occ_ge75']:.2f} % of the "
  f"study area ({j['frac_area_occ_ge75'] * 267583:.0f} km2); JRC masks all never-wet ground "
  f"({100 * j['frac_occ_valid']:.2f} % of the area is valid).")

# ------------------------------------------------------------------ classification
cm_path = DATA / "_classification_maps.json"
ref_path = DATA / "_reference_composition.json"
if cm_path.exists() and ref_path.exists():
    cmaps = json.loads(cm_path.read_text(encoding="utf-8"))
    refs = json.loads(ref_path.read_text(encoding="utf-8"))
    names = {1: "Dense woody", 2: "Open woody", 3: "Grassland", 4: "Cropland",
             5: "Bare", 6: "Built", 7: "Water/wetland"}

    p("\n### Mapped class areas vs reference composition (km2, 250 m grid, summed over states)\n")
    p("| Class | 2020 map | 2020 DW | ratio | 2025 map | 2025 DW | ratio |")
    p("|---|---|---|---|---|---|---|")
    for c, nm in names.items():
        m20 = cmaps["years"]["2020"]["areas_km2"].get(str(c)) or 0
        m25 = cmaps["years"]["2025"]["areas_km2"].get(str(c)) or 0
        r20 = refs["2020"]["areas_km2"].get(str(c)) or 0
        r25 = refs["2025"]["areas_km2"].get(str(c)) or 0
        p(f"| {nm} | {m20:,.0f} | {r20:,.0f} | {m20 / r20 if r20 else float('nan'):.2f} | "
          f"{m25:,.0f} | {r25:,.0f} | {m25 / r25 if r25 else float('nan'):.2f} |")
    t20 = cmaps["years"]["2020"]["total_km2"]
    t25 = cmaps["years"]["2025"]["total_km2"]
    p(f"| **Total** | **{t20:,.0f}** | **{refs['2020']['total_km2']:,.0f}** | | "
      f"**{t25:,.0f}** | **{refs['2025']['total_km2']:,.0f}** | |")

    p("\n### Reference (Dynamic World) composition stability, 2020 vs 2025\n")
    p("| Class | 2020 km2 | 2025 km2 | change km2 | change % |")
    p("|---|---|---|---|---|")
    for c, nm in names.items():
        r20 = refs["2020"]["areas_km2"].get(str(c)) or 0
        r25 = refs["2025"]["areas_km2"].get(str(c)) or 0
        p(f"| {nm} | {r20:,.0f} | {r25:,.0f} | {r25 - r20:+,.0f} | "
          f"{100 * (r25 - r20) / r20 if r20 else float('nan'):+.1f} |")

    ch = (cmaps.get("change") or {}).get("pairs_km2") or {}
    if ch:
        same = sum(v for k, v in ch.items() if k.split("->")[0] == k.split("->")[1])
        tot = sum(ch.values())
        p(f"\nApparent 2020->2025 agreement at 250 m: {same:,.0f} of {tot:,.0f} km2 "
          f"({100 * same / tot:.1f} %) keep their class; {100 * (1 - same / tot):.1f} % switch.")
        top = sorted(((k, v) for k, v in ch.items() if k.split("->")[0] != k.split("->")[1]),
                     key=lambda kv: -kv[1])[:8]
        p("\n| Apparent transition | km2 |\n|---|---|")
        for k, v in top:
            a, b = k.split("->")
            p(f"| {names.get(int(a), a)} -> {names.get(int(b), b)} | {v:,.0f} |")

(DATA / "_tables.md").write_text("\n".join(out), encoding="utf-8")
print("\n".join(out))
