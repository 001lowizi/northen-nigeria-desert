"""
Phase 03 - query 30: classification figure (no Earth Engine calls).

Two sub-regions x two years, with the project legend. The panels are a view,
not the accounting: class areas come from the server-side reductions in query
28. The caption and figure title say so.
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch, Polygon as MplPolygon

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
FIGS = HERE.parent / "figures"

PALETTE = {1: "#1a5e20", 2: "#7bb661", 3: "#d9d26a", 4: "#e08e0b",
           5: "#c8b49a", 6: "#8b1a1a", 7: "#2e6f95"}
NAMES = {1: "Dense woody", 2: "Open woodland / shrubland", 3: "Grassland",
         4: "Cropland", 5: "Bare / sparse", 6: "Built-up", 7: "Water & wetland"}
VIEWS = {
    "yobe": {"extent": [9.5, 12.8, 10.9, 13.05], "title": "Yobe (core Sahel)"},
    "katsina": {"extent": [7.2, 9.2, 11.7, 13.1], "title": "Katsina (transition / Sudanian)"},
}

cm = json.loads((DATA / "_classification_maps.json").read_text(encoding="utf-8"))
bounds = json.loads((DATA / "_state_boundaries.geojson").read_text(encoding="utf-8"))


def rings(geom):
    t = geom["type"]
    if t == "Polygon":
        return [np.asarray(geom["coordinates"][0])]
    if t == "MultiPolygon":
        return [np.asarray(p[0]) for p in geom["coordinates"]]
    if t == "GeometryCollection":
        return [r for g in geom["geometries"] for r in rings(g)]
    return []


def draw_bounds(ax, extent):
    for f in bounds["features"]:
        for r in rings(f["geometry"]):
            ax.add_patch(MplPolygon(r, closed=True, fill=False, lw=0.6,
                                    edgecolor="#333333", zorder=3))


fig, axes = plt.subplots(2, 2, figsize=(10.6, 7.2))
for row, year in enumerate((2020, 2025)):
    for col, view in enumerate(("yobe", "katsina")):
        ax = axes[row, col]
        key = f"{year}_{view}"
        png = cm.get("thumbnails", {}).get(key)
        ax.set_xlim(VIEWS[view]["extent"][0], VIEWS[view]["extent"][1])
        ax.set_ylim(VIEWS[view]["extent"][2], VIEWS[view]["extent"][3])
        if png and Path(png).exists():
            img = plt.imread(png)
            ax.imshow(img, extent=VIEWS[view]["extent"], origin="upper",
                      interpolation="nearest", zorder=1)
            ax.set_title(f"{VIEWS[view]['title']} — {year}", fontsize=9)
        else:
            ax.text(0.5, 0.5, "thumbnail unavailable", ha="center", va="center",
                    transform=ax.transAxes, fontsize=9, color="#777777")
        draw_bounds(ax, VIEWS[view]["extent"])
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color("#666666")
            s.set_linewidth(0.6)

handles = [Patch(facecolor=PALETTE[c], edgecolor="#555555", label=NAMES[c]) for c in sorted(PALETTE)]
fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=8,
           bbox_to_anchor=(0.5, -0.015))
fig.suptitle("Preliminary classification (Random Forest, 13 features, blocked-CV OA 0.63)\n"
             "Views of two sub-regions; class areas are server-side, this is not the accounting",
             fontsize=10)
fig.tight_layout(rect=[0, 0.06, 1, 0.94])
out = FIGS / "fig_classification_views.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
print("wrote", out.name)
