"""
Phase 02 - local figures (zero Earth Engine calls).

Reads the JSON artefacts already produced by queries 10 and 11 and draws:
  1. fig_strata_by_state.png      rainfall stratum composition of each state
  2. fig_pilot_coverage.png       pilot valid-observation coverage per window
  3. fig_mask_comparison.png      Cloud Score+ vs s2cloudless over-masking test

If the pilot JSON is absent the pilot figures are skipped; the strata figure
always works because query 10 has completed.
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
FIG = HERE.parent / "figures"
FIG.mkdir(parents=True, exist_ok=True)

STRATA = HERE / "_rainfall_strata.json"
SPEC = Path(HERE).parent.parent / "feasibility" / "scripts" / "_study_area_spec.json"
PILOT = HERE / "_pilot_validation.json"

ORDER = ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------- 1. strata
strata = load(STRATA)
spec = load(SPEC)
totals = {f["adm1_name"]: f["area_km2"] for f in spec["features"]}

rows = {}
for feat in strata["threshold_areas_by_state"]["features"]:
    p = feat["properties"]
    name = p["GAUL1_NAME"]
    a500 = float(p["below_500"])
    a700 = float(p["below_700"])
    total = float(totals[name])
    rows[name] = [a500, a700 - a500, total - a700]

names = [n for n in ORDER if n in rows]
sahel = [100 * rows[n][0] / sum(rows[n]) for n in names]
trans = [100 * rows[n][1] / sum(rows[n]) for n in names]
sudan = [100 * rows[n][2] / sum(rows[n]) for n in names]

fig, ax = plt.subplots(figsize=(9, 4.6), dpi=160)
y = range(len(names))
ax.barh(y, sahel, color="#c94b2b", label="Core Sahel (< 500 mm)")
ax.barh(y, trans, left=sahel, color="#e8b23a", label="Transition (500–700 mm)")
ax.barh(y, sudan, left=[s + t for s, t in zip(sahel, trans)],
        color="#4a7c3f", label="Sudanian (≥ 700 mm)")
ax.set_yticks(list(y))
ax.set_yticklabels(names)
ax.set_xlabel("Share of state area (%)")
ax.set_xlim(0, 100)
ax.set_title("Rainfall strata by state — CHIRPS 2016–2025 mean annual precipitation",
             fontsize=11)
ax.legend(loc="lower right", fontsize=8, framealpha=0.95)
ax.grid(axis="x", alpha=0.25)
for i, n in enumerate(names):
    ax.text(101, i, f"{sum(rows[n]):,.0f} km²", va="center", fontsize=7.5)
fig.tight_layout()
fig.savefig(FIG / "fig_strata_by_state.png")
plt.close(fig)
print("saved fig_strata_by_state.png")

# ------------------------------------------------------------ 2/3. pilot
if not PILOT.exists():
    print("pilot JSON not found — pilot figures skipped")
    raise SystemExit(0)

pilot = load(PILOT)
windows = [w for w in ["dry2020", "wet2020", "dry2025", "wet2025"] if w in pilot]

frac = [float(pilot[w]["frac_ge3_obs_cs"]) * 100 for w in windows]
obs_cs = [float(pilot[w]["mean_valid_obs_cs"]) for w in windows]
obs_sc = [float(pilot[w]["mean_valid_obs_sc"]) for w in windows]

fig, ax = plt.subplots(figsize=(7.4, 4.2), dpi=160)
x = range(len(windows))
ax.bar([i - 0.2 for i in x], obs_cs, width=0.4, color="#1f6f8b",
       label="Cloud Score+ (cs_cdf ≥ 0.60)")
ax.bar([i + 0.2 for i in x], obs_sc, width=0.4, color="#8fbf9f",
       label="s2cloudless (probability < 40)")
ax.set_xticks(list(x))
ax.set_xticklabels(windows)
ax.set_ylabel("Mean clear observations per pixel")
ax2 = ax.twinx()
ax2.plot(list(x), frac, "o--", color="#b23b3b", label="% pixels with ≥ 3 clear obs (CS+)")
ax2.set_ylabel("% pixels meeting the ≥ 3 observation rule", color="#b23b3b")
ax2.set_ylim(0, 140)
ax.set_ylim(0, max(obs_cs) * 1.15)
ax.set_title("Pilot coverage: clear observations per window", fontsize=11, pad=26)
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, fontsize=7.5, loc="lower center",
          bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False)
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(FIG / "fig_pilot_coverage.png")
plt.close(fig)
print("saved fig_pilot_coverage.png")

# over-masking comparison
over = pilot.get("overmasking") or {}
if over:
    labels, cs_vals, sc_vals = [], [], []
    for w in ["dry2025", "wet2025"]:
        if w not in over:
            continue
        for cls in ["bare", "tree", "crop"]:
            labels.append(f"{cls}\n{w}")
            cs_vals.append(float(over[w][f"{cls}_clear_cs"]))
            sc_vals.append(float(over[w][f"{cls}_clear_sc"]))
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=160)
    x = range(len(labels))
    ax.bar([i - 0.2 for i in x], cs_vals, width=0.4, color="#1f6f8b",
           label="Cloud Score+")
    ax.bar([i + 0.2 for i in x], sc_vals, width=0.4, color="#8fbf9f",
           label="s2cloudless")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel("Mean clear observations per pixel")
    ax.set_title("Over-masking test: bright bare ground vs tree cover and cropland",
                 fontsize=11)
    ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIG / "fig_mask_comparison.png")
    plt.close(fig)
    print("saved fig_mask_comparison.png")
