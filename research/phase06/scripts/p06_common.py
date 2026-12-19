"""
Phase 06 - shared paths, palette and cartographic helpers.

Phase 06 changes no analysis: it re-draws Phase 03-05 figures to publication
standard and prepares the manuscript. The four-class legend, palette order and
all numbers are inherited unchanged from Phase 04/05.
"""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PHASE06 = HERE.parent
REPO = PHASE06.parent.parent
PHASE04 = REPO / "research" / "phase04"
PHASE05 = REPO / "research" / "phase05"
P3_DATA = REPO / "research" / "analysis" / "data"
P4_DATA = PHASE04 / "data"
P5_DATA = PHASE05 / "data"

DATA = PHASE06 / "data"
FIGS = PHASE06 / "figures"
TABLES = PHASE06 / "tables"
MANUSCRIPT = PHASE06 / "manuscript"
SUPP = PHASE06 / "supplementary"

for d in (DATA, FIGS, TABLES, MANUSCRIPT, SUPP):
    d.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(PHASE04 / "scripts"))
from p04_common import (BBOX, CLASS4, CLASS4_LONG, load_json, save_json,  # noqa: E402,F401
                        states_mask, STATE_NAMES)

STATES_GJ = P3_DATA / "_state_boundaries.geojson"
X0, Y0, X1, Y1 = BBOX
EXTENT = [X0, X1, Y0, Y1]

# Publication palette: the same four colours in every map, legend and statistic.
#   Bare land   warm sand / ochre
#   Vegetation  natural green
#   Built-up    dark terracotta
#   Water       blue
PUB_PALETTE = {
    1: "#d9b77c",   # bare land  - warm sand / ochre
    2: "#4e8a4a",   # vegetation - natural green
    3: "#a63d2f",   # built-up   - dark terracotta
    4: "#2f7fb5",   # water      - blue
}
PUB_PALETTE_DARK = {
    1: "#b08a4f",
    2: "#356b34",
    3: "#7d2a20",
    4: "#1f5d8a",
}
CLASS_SHORT = {1: "Bare land", 2: "Vegetation", 3: "Built-up", 4: "Water"}

# Change-map categories for Panel C (mapped classification change only).
CHANGE_COLORS = {
    "stable": "#e7e4de",
    "bare_to_veg": "#7fae6b",
    "veg_to_bare": "#c99a52",
    "to_built": "#a63d2f",
    "water_related": "#3f8fc0",
    "other": "#8c7aa8",
}
CHANGE_LABELS = {
    "stable": "Stable (same class in both years)",
    "bare_to_veg": "Bare \u2192 vegetation (mapped)",
    "veg_to_bare": "Vegetation \u2192 bare (mapped)",
    "to_built": "\u2192 Built-up (mapped)",
    "water_related": "Water-related change (mapped)",
    "other": "Other class change (mapped)",
}


def rings(geom):
    """Yield outer rings of a (Multi)Polygon geometry."""
    if geom is None:
        return
    kind = geom.get("type")
    if kind == "Polygon":
        yield geom["coordinates"][0]
    elif kind == "MultiPolygon":
        for poly in geom["coordinates"]:
            yield poly[0]
    elif kind == "GeometryCollection":
        for sub in geom.get("geometries", []):
            yield from rings(sub)


def all_rings(geom):
    """Yield every ring (outer and holes) of a (Multi)Polygon geometry."""
    if geom is None:
        return
    kind = geom.get("type")
    if kind == "Polygon":
        for r in geom["coordinates"]:
            yield r
    elif kind == "MultiPolygon":
        for poly in geom["coordinates"]:
            for r in poly:
                yield r
    elif kind == "GeometryCollection":
        for sub in geom.get("geometries", []):
            yield from all_rings(sub)


def load_states():
    return load_json(STATES_GJ)


def state_label_points(bounds=None):
    """Label position per state: centroid of the largest ring, nudged by
    hand for the narrow southern extension of Kebbi and the eastern states
    where the geometric centroid falls awkwardly."""
    gj = load_states()
    pts = {}
    for f in gj["features"]:
        name = f["properties"]["name"]
        best, best_area = None, -1.0
        for ring in rings(f["geometry"]):
            r = np.asarray(ring, float)
            # shoelace area in degrees^2 (with cos-lat correction)
            lat = r[:, 1].mean()
            area = abs(np.dot(r[:, 0], np.roll(r[:, 1], -1))
                       - np.dot(r[:, 1], np.roll(r[:, 0], -1))) * np.cos(np.radians(lat))
            if area > best_area:
                best, best_area = r, area
        pts[name] = (float(best[:, 0].mean()), float(best[:, 1].mean()))
    # manual nudges so labels sit on land and inside the state body
    nudges = {
        "Kebbi": (0.18, 0.42),
        "Sokoto": (0.05, 0.25),
        "Zamfara": (0.15, -0.05),
        "Katsina": (0.20, -0.05),
        "Jigawa": (-0.15, -0.05),
        "Yobe": (0.15, -0.05),
        "Borno": (0.10, -0.15),
    }
    for k, (dx, dy) in nudges.items():
        if k in pts:
            pts[k] = (pts[k][0] + dx, pts[k][1] + dy)
    return pts


def class_rgb(cls, palette=None, mask=None, hillshade=None, strength=0.30, bg=1.0):
    """RGB image of a class array with optional cos-lat mask and terrain
    hillshade multiply. hillshade is a float array in [0,1] (0.5 = flat)."""
    palette = palette or PUB_PALETTE
    h, w = cls.shape
    rgb = np.full((h, w, 3), bg, float)
    for code, hexc in palette.items():
        rgb[cls == code] = [int(hexc[1:3], 16) / 255, int(hexc[3:5], 16) / 255,
                            int(hexc[5:7], 16) / 255]
    if mask is not None:
        rgb[~mask] = bg
    if hillshade is not None:
        sh = hillshade
        if sh.shape != (h, w):
            from PIL import Image
            im = Image.fromarray((np.clip(sh, 0, 1) * 255).astype(np.uint8))
            sh = np.asarray(im.resize((w, h), Image.BICUBIC)).astype(float) / 255.0
        # restrained relief: multiply by a factor in [1-strength, 1+strength]
        factor = 1.0 + strength * (2.0 * sh - 1.0)
        rgb = np.clip(rgb * factor[..., None], 0, 1)
        if mask is not None:
            rgb[~mask] = bg
    return rgb


def add_scalebar(ax, lat_ref, length_km=100, loc=(0.02, 0.06), fontsize=8,
                 color="#1a1a1a", box=True, segments=4):
    """Simple alternating scale bar in data coordinates on a lon/lat axis."""
    import math
    km_per_deg_lon = 111.32 * math.cos(math.radians(lat_ref))
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    w = x1 - x0
    h = y1 - y0
    x_start = x0 + loc[0] * w
    y_start = y0 + loc[1] * h
    seg = (length_km / segments) / km_per_deg_lon
    bar_h = 0.028 * h
    if box:
        ax.add_patch(matplotlib_patch(x_start - 0.012 * w, y_start - 0.75 * bar_h,
                                      seg * segments + 0.075 * w, 2.35 * bar_h))
    for i in range(segments):
        fc = color if i % 2 == 0 else "white"
        ax.add_patch(matplotlib_patch(x_start + i * seg, y_start, seg, bar_h,
                                      facecolor=fc, edgecolor=color, lw=0.8, zorder=12))
    # ticks and labels
    for i in range(segments + 1):
        val = i * length_km / segments
        label = f"{val:g}" if i in (0, segments // 2, segments) else None
        if label is not None:
            ax.text(x_start + i * seg, y_start + bar_h * 1.55, label,
                    ha="center", va="bottom", fontsize=fontsize, color=color, zorder=13)
    ax.text(x_start + seg * segments + 0.014 * w, y_start + bar_h * 0.4, "km",
            ha="left", va="center", fontsize=fontsize, color=color, zorder=13)


def matplotlib_patch(x, y, w, h, facecolor="white", edgecolor="none", lw=0.0,
                     zorder=11, alpha=0.9):
    from matplotlib.patches import Rectangle
    return Rectangle((x, y), w, h, facecolor=facecolor, edgecolor=edgecolor,
                     lw=lw, zorder=zorder, alpha=alpha)


def add_north_arrow(ax, loc=(0.965, 0.80), size=0.085, fontsize=9, color="#1a1a1a"):
    """North arrow drawn in axes-fraction coordinates (x, y of arrow base)."""
    from matplotlib.patches import Polygon
    x, y = loc
    h = size
    # simple two-tone arrow
    left = [(x, y + h), (x - 0.36 * h * 1.0, y), (x, y + 0.30 * h)]
    right = [(x, y + h), (x + 0.36 * h, y), (x, y + 0.30 * h)]
    ax.add_patch(Polygon(left, closed=True, transform=ax.transAxes,
                         facecolor=color, edgecolor=color, lw=0.6, zorder=20))
    ax.add_patch(Polygon(right, closed=True, transform=ax.transAxes,
                         facecolor="white", edgecolor=color, lw=0.6, zorder=20))
    ax.text(x, y + h + 0.012, "N", transform=ax.transAxes, ha="center",
            va="bottom", fontsize=fontsize, fontweight="bold", color=color, zorder=21)


def hillshade_from_dem(elev, z_factor=1.0, azimuth=315.0, altitude=45.0, res_m=None):
    """Standard Horn-style hillshade from an elevation array (m)."""
    if res_m is None:
        res_m = 500.0
    az = np.radians(azimuth)
    alt = np.radians(altitude)
    # gradients (x to the right, y downward in image coords -> flip sign for y)
    dzdx = (np.roll(elev, -1, axis=1) - np.roll(elev, 1, axis=1)) / (2.0 * res_m)
    dzdy = (np.roll(elev, 1, axis=0) - np.roll(elev, -1, axis=0)) / (2.0 * res_m)
    slope = np.arctan(z_factor * np.hypot(dzdx, dzdy))
    aspect = np.arctan2(-dzdx, dzdy)  # direction of steepest descent
    hs = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
    return np.clip(hs, 0, 1)


def style_rc():
    import matplotlib as mpl
    mpl.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.titlesize": 10,
        "axes.labelsize": 9,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.fontsize": 8,
        "figure.facecolor": "white",
        "savefig.facecolor": "white",
        "axes.linewidth": 0.8,
        "axes.edgecolor": "#333333",
        "text.color": "#1a1a1a",
        "axes.labelcolor": "#1a1a1a",
        "xtick.color": "#333333",
        "ytick.color": "#333333",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })
