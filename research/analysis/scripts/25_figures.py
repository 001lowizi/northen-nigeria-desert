"""
Phase 03 - query 25: charts (no Earth Engine calls).

Reads the three analysis payloads and turns them into publication-quality
figures plus a small derived table:

  * NDVI / SAVI / EVI / BSI / MNDWI through the twelve season windows, overall
    and by rainfall stratum
  * wet vs dry season contrast per stratum and per year (seasonality, which is
    the thing that must not be mistaken for degradation)
  * rainfall: seasonal totals, anomalies against 2016-2025, monthly profile
  * observation depth and valid-pixel coverage per window
  * water extent per window and per state
  * the rainfall-NDVI relation, which is the confound the report must state

Everything is descriptive. n = 6 years, so no trend is tested for significance
and none is claimed here.
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
FIGS = HERE.parent / "figures"
FIGS.mkdir(parents=True, exist_ok=True)

YEARS = list(range(2020, 2026))
WIN = [f"{s}{y}" for y in YEARS for s in ("wet", "dry")]
LABELS = [f"W{str(y)[2:]}" for y in YEARS] + []
WIN_LABELS = []
for y in YEARS:
    WIN_LABELS += [f"wet\n{y}", f"dry\n{y}"]

STATES = ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]
STRATA = {"S1_core_sahel": "S1 core Sahel (<500 mm)",
          "S2_transition": "S2 transition (500-700 mm)",
          "S3_sudanian": "S3 Sudanian (>=700 mm)"}
STRATUM_COLORS = {"S1_core_sahel": "#c0392b", "S2_transition": "#e08e0b",
                  "S3_sudanian": "#1e6f5c"}
INDICES = ["NDVI", "SAVI", "EVI", "BSI", "MNDWI"]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titlesize": 10,
    "axes.labelsize": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

comp = json.loads((DATA / "_seasonal_composites.json").read_text(encoding="utf-8"))
rain = json.loads((DATA / "_rainfall_seasonal.json").read_text(encoding="utf-8"))
water = json.loads((DATA / "_water_extent.json").read_text(encoding="utf-8"))

W = comp["windows"]
assert set(W) == set(WIN), f"missing windows: {set(WIN) - set(W)}"

made = {}


def save(fig, name):
    p = FIGS / name
    fig.savefig(p)
    plt.close(fig)
    made[name] = str(p.relative_to(FIGS.parent.parent))
    print(f"  -> {name}")


def band(win, name, where="overall", state=None):
    if where == "by_state":
        return W[win]["by_state"].get(state, {}).get(name)
    return W[win][where].get(name)


# ------------------------------------------------------------------ 1. indices
def fig_indices():
    fig, axes = plt.subplots(2, 3, figsize=(11.4, 6.0), sharex=True)
    x = np.arange(len(WIN))
    panels = [("NDVI", "NDVI"), ("SAVI", "SAVI (L = 0.5)"), ("EVI", "EVI"),
              ("BSI", "BSI (bare soil)"), ("MNDWI", "MNDWI"),
              ("NDVI", "NDVI by rainfall stratum")]
    for ax, (key, title) in zip(axes.ravel(), panels):
        if (key, title) == ("NDVI", "NDVI by rainfall stratum"):
            for s, lab in STRATA.items():
                y = [W[w]["by_stratum"][s]["NDVI"] for w in WIN]
                ax.plot(x, y, marker="o", ms=3, lw=1.4, color=STRATUM_COLORS[s], label=lab)
            ax.legend(fontsize=6.7, frameon=False, loc="lower right")
        else:
            y = [band(w, key) for w in WIN]
            ax.plot(x, y, marker="o", ms=3.4, lw=1.6, color="#1f4e79")
            for i in range(0, len(WIN), 2):
                ax.axvspan(i - 0.5, i + 0.5, color="#e8f0e2", zorder=0)
        ax.set_title(title, loc="left", fontsize=9.5)
        ax.grid(axis="y", color="#dddddd", lw=0.5)
        ax.set_xticks(x)
        ax.set_xticklabels(WIN_LABELS, fontsize=6.4)
    for ax in axes[1]:
        ax.set_xlabel("season window (green band = wet season)")
    fig.suptitle("Seasonal composite index series, seven-state study area 2020-2025",
                 fontsize=11, y=1.0)
    fig.tight_layout()
    save(fig, "fig_indices_timeseries.png")


# ------------------------------------------------------------------ 2. states
def fig_states():
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.0))
    x = np.arange(len(WIN))
    cmap = plt.get_cmap("viridis")
    for i, s in enumerate(STATES):
        y = [W[w]["by_state"].get(s, {}).get("NDVI") for w in WIN]
        axes[0].plot(x, y, marker="o", ms=2.6, lw=1.2, color=cmap(i / (len(STATES) - 1)),
                     label=s)
    axes[0].set_title("(a) NDVI by state", loc="left")
    axes[0].legend(fontsize=6.5, ncol=2, frameon=False)
    for i, s in enumerate(STATES):
        y = [W[w]["by_state"].get(s, {}).get("BSI") for w in WIN]
        axes[1].plot(x, y, marker="o", ms=2.6, lw=1.2, color=cmap(i / (len(STATES) - 1)),
                     label=s)
    axes[1].set_title("(b) BSI by state", loc="left")
    for ax in axes:
        ax.set_xticks(x)
        ax.set_xticklabels(WIN_LABELS, fontsize=6.4)
        ax.grid(axis="y", color="#dddddd", lw=0.5)
    fig.tight_layout()
    save(fig, "fig_indices_by_state.png")


# ------------------------------------------------------------------ 3. rainfall
def fig_rainfall():
    d = rain["derived"]
    yrs = list(range(2016, 2026))
    wet = [d["overall"][f"wet{y}"] for y in yrs]
    anom = [d["anomaly_pct"][f"STUDY_AREA|wet{y}"] for y in yrs]
    mean_wet = np.mean(wet)

    fig, axes = plt.subplots(1, 2, figsize=(11.0, 3.7))
    ax = axes[0]
    cols = ["#b0b0b0" if y < 2020 else "#1e6f5c" for y in yrs]
    ax.bar([str(y) for y in yrs], wet, color=cols, edgecolor="white", lw=0.6)
    ax.axhline(mean_wet, color="#c0392b", lw=1.0, ls="--",
               label=f"2016-2025 mean = {mean_wet:.0f} mm")
    ax.set_ylabel("seasonal total (mm)")
    ax.set_title("(a) Wet-season rainfall (1 Jun - 30 Sep)", loc="left")
    ax.tick_params(axis="x", labelrotation=45, labelsize=7.5)
    ax.legend(fontsize=7.5, frameon=False)
    ax.grid(axis="y", color="#dddddd", lw=0.5)

    ax = axes[1]
    ax.bar([str(y) for y in yrs], anom, color=["#b0b0b0" if y < 2020 else "#1e6f5c"
                                               for y in yrs], edgecolor="white", lw=0.6)
    ax.axhline(0, color="#333333", lw=0.8)
    ax.set_ylabel("anomaly (% of 2016-2025 mean)")
    ax.set_title("(b) Wet-season anomaly", loc="left")
    ax.tick_params(axis="x", labelrotation=45, labelsize=7.5)
    ax.grid(axis="y", color="#dddddd", lw=0.5)
    fig.tight_layout()
    save(fig, "fig_rainfall_seasonal.png")

    # monthly profile, mean of study years
    m = rain["monthly"]
    months = [f"{y}-{mm:02d}" for y in YEARS for mm in range(1, 13)]
    prof = np.array([m[mm] for mm in months], dtype=float).reshape(len(YEARS), 12).mean(axis=0)
    fig, ax = plt.subplots(figsize=(7.4, 3.4))
    ax.bar(range(1, 13), prof, color="#4c7a9c", edgecolor="white", lw=0.6)
    ax.axvspan(5.5, 9.5, color="#cfe3c4", alpha=0.55, zorder=0, label="wet window (Jun-Sep)")
    ax.axvspan(10.5, 12.5, color="#f2e3c9", alpha=0.7, zorder=0, label="dry window (Nov-Feb)")
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"])
    ax.set_ylabel("mean monthly rainfall (mm, 2020-2025)")
    ax.set_title("Monthly rainfall profile and the two analysis windows", loc="left")
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    ax.grid(axis="y", color="#dddddd", lw=0.5)
    fig.tight_layout()
    save(fig, "fig_monthly_rainfall.png")


# ------------------------------------------------------------------ 4. coverage
def fig_coverage():
    x = np.arange(len(WIN))
    obs = [W[w]["mean_valid_obs"] for w in WIN]
    frac = [100 * W[w]["frac_ge3"] for w in WIN]
    fig, ax = plt.subplots(figsize=(8.6, 3.6))
    ax.bar(x - 0.19, obs, width=0.38, color="#2e6f95", label="mean clear observations per pixel")
    ax.set_ylabel("clear observations per pixel")
    ax.set_xticks(x)
    ax.set_xticklabels(WIN_LABELS, fontsize=6.6)
    ax2 = ax.twinx()
    ax2.bar(x + 0.19, frac, width=0.38, color="#d98b2b", label="pixels with >= 3 clear obs (%)")
    ax2.set_ylabel("% pixels with >= 3 clear observations")
    ax2.set_ylim(0, 105)
    ax2.spines["top"].set_visible(False)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, fontsize=7.5, frameon=False, loc="upper left")
    ax.set_title("Observation depth and valid-pixel coverage per season window", loc="left")
    ax.grid(axis="y", color="#dddddd", lw=0.5)
    fig.tight_layout()
    save(fig, "fig_valid_coverage.png")


# ------------------------------------------------------------------ 5. water
def fig_water():
    x = np.arange(len(WIN))
    anyw = [100 * water["windows"][w]["frac_any_water"] for w in WIN]
    pers = [100 * water["windows"][w]["frac_persistent_water"] for w in WIN]
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 3.7))
    ax = axes[0]
    ax.plot(x, anyw, marker="o", ms=3.4, lw=1.5, color="#2e6f95", label="water in >= 1 observation")
    ax.plot(x, pers, marker="s", ms=3.0, lw=1.5, color="#123f66", label="water in >= 50% of observations")
    jrc = water.get("jrc_reference") or {}
    if jrc.get("frac_area_occ_ge75"):
        ax.axhline(100 * jrc["frac_area_occ_ge75"], color="#c0392b", ls="--", lw=1.1,
                   label="JRC GSW >= 75% occurrence (1984-2021)")
    ax.set_ylabel("% of study area")
    ax.set_xticks(x)
    ax.set_xticklabels(WIN_LABELS, fontsize=6.4)
    ax.set_title("(a) Surface water extent by window", loc="left")
    ax.legend(fontsize=7.0, frameon=False)
    ax.grid(axis="y", color="#dddddd", lw=0.5)

    ax = axes[1]
    mat = np.array([[100 * water["windows"][w]["by_state_frac_any"].get(s, np.nan)
                     for w in WIN] for s in STATES])
    im = ax.imshow(mat, aspect="auto", cmap="Blues", vmin=0, vmax=max(6, np.nanmax(mat)))
    ax.set_yticks(range(len(STATES)))
    ax.set_yticklabels(STATES, fontsize=7.5)
    ax.set_xticks(x)
    ax.set_xticklabels(WIN_LABELS, fontsize=5.6, rotation=90)
    ax.set_title("(b) Water extent (% of state area, any-wet)", loc="left")
    cb = fig.colorbar(im, ax=ax, fraction=0.032, pad=0.02)
    cb.set_label("% of state area", fontsize=7.5)
    cb.ax.tick_params(labelsize=6.5)
    fig.tight_layout()
    save(fig, "fig_water_extent.png")


# ------------------------------------------------------------------ 6. rainfall-NDVI
def fig_rain_ndvi():
    """The measured rainfall control: absent in the wet season, strong in the dry.

    This is the reverse of the intuitive expectation, so the figure shows both
    panels rather than one: wet-season NDVI is essentially uncorrelated with
    wet-season rainfall (phytomass saturates within these totals), while the
    dry-season composite carries the prior wet season's rainfall (r = 0.84
    overall). That is why dry-season differences must be rainfall-adjusted
    before anything is called degradation.
    """
    d = rain["derived"]
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.0))

    def panel(ax, season_of_ndvi, title):
        for s, lab in STRATA.items():
            xs = [d["overall"][f"wet{y}"] for y in YEARS]
            ys = [W[f"{season_of_ndvi}{y}"]["by_stratum"][s]["NDVI"] for y in YEARS]
            r = np.corrcoef(xs, ys)[0, 1] if len(xs) > 2 else float("nan")
            ax.scatter(xs, ys, s=30, color=STRATUM_COLORS[s], edgecolor="white",
                       zorder=3, label=f"{s.split('_')[0]} (r = {r:+.2f})")
            for xv, yv, y in zip(xs, ys, YEARS):
                if s == "S3_sudanian":
                    ax.annotate(str(y), (xv, yv), fontsize=5.8, xytext=(3, 2),
                                textcoords="offset points", color="#555555")
        ax.set_xlabel("wet-season rainfall (mm)")
        ax.set_ylabel(f"{season_of_ndvi}-season NDVI")
        ax.set_title(title, loc="left", fontsize=9)
        ax.legend(fontsize=6.8, frameon=False, loc="lower right")
        ax.grid(color="#e5e5e5", lw=0.5)

    panel(axes[0], "wet", "(a) NDVI in the same wet season: no rainfall control")
    panel(axes[1], "dry", "(b) NDVI in the following dry season: strong control")
    fig.suptitle("Rainfall control differs by season (n = 6 years; descriptive only)",
                 fontsize=10, y=1.02)
    fig.tight_layout()
    save(fig, "fig_rainfall_ndvi_relation.png")


# ------------------------------------------------------------------ table
def write_table():
    rows = []
    for w in WIN:
        r = {"window": w, "start": W[w]["start"], "end": W[w]["end"],
             "scenes": W[w]["scenes_cs"], "obs_per_px": round(W[w]["mean_valid_obs"], 2),
             "frac_ge3": round(W[w]["frac_ge3"], 4)}
        for k in INDICES:
            r[k] = round(W[w]["overall"][k], 4)
        for s in STRATA:
            r[f"{s}_NDVI"] = round(W[w]["by_stratum"][s]["NDVI"], 4)
        rows.append(r)

    contrast = []
    for s in STRATA:
        for y in YEARS:
            wet = W[f"wet{y}"]["by_stratum"][s]["NDVI"]
            dry = W[f"dry{y}"]["by_stratum"][s]["NDVI"]
            contrast.append({"stratum": s, "year": y, "ndvi_wet": round(wet, 4),
                             "ndvi_dry": round(dry, 4), "wet_minus_dry": round(wet - dry, 4),
                             "wet_rainfall_mm": round(rain["derived"]["overall"][f"wet{y}"], 1)})

    slopes = {}
    for s in STRATA:
        ys = np.array([W[f"wet{y}"]["by_stratum"][s]["NDVI"] for y in YEARS])
        slopes[s] = {"wet_ndvi_ols_slope_per_year": round(float(np.polyfit(YEARS, ys, 1)[0]), 5),
                     "first": round(float(ys[0]), 4), "last": round(float(ys[-1]), 4),
                     "range": round(float(ys.max() - ys.min()), 4)}

    out = {"windows": rows, "wet_dry_contrast": contrast, "wet_ndvi_slopes": slopes,
           "note": "Descriptive only. n = 6; no significance testing. Wet-season NDVI is NOT "
                   "rainfall-limited at these totals (r = -0.27 to +0.23 by stratum), whereas "
                   "dry-season NDVI tracks antecedent wet-season rainfall strongly (r = +0.84). "
                   "See fig_rainfall_ndvi_relation."}
    (DATA / "_seasonal_summary.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("  -> _seasonal_summary.json")

    print("\n  wet-season NDVI, per stratum:")
    print("  stratum           2020    2021    2022    2023    2024    2025   slope/yr")
    for s in STRATA:
        vals = [W[f"wet{y}"]["by_stratum"][s]["NDVI"] for y in YEARS]
        print(f"  {s:17s} " + "  ".join(f"{v:6.3f}" for v in vals) +
              f"   {slopes[s]['wet_ndvi_ols_slope_per_year']:+.4f}")

    print("\n  wet minus dry NDVI (seasonal amplitude):")
    for s in STRATA:
        vals = [W[f"wet{y}"]["by_stratum"][s]["NDVI"] - W[f"dry{y}"]["by_stratum"][s]["NDVI"]
                for y in YEARS]
        print(f"  {s:17s} " + "  ".join(f"{v:6.3f}" for v in vals))


if __name__ == "__main__":
    fig_indices()
    fig_states()
    fig_rainfall()
    fig_coverage()
    if water.get("windows"):
        fig_water()
    fig_rain_ndvi()
    write_table()
    (DATA / "_figure_index_charts.json").write_text(json.dumps(made, indent=2), encoding="utf-8")
    print(f"\n{len(made)} figures written to {FIGS}")
