"""
Phase 06 - query 68: LinkedIn / presentation version of the main LULC figure.

A simplified navy-and-white infographic built from the SAME Phase 04 display
rasters of the Random Forest four-class product (class_2020.npy, class_2025.npy;
790 x 2280 cells, ~500 m, stitched from the 250 m accounting grid). No new
classification, no new Earth Engine query, no invented geography: every map
pixel comes from the RF rasters, the state boundaries come from the Phase 03
GAUL 2025 GeoJSON, terrain shading from the cached SRTM layer and channels from
the cached HydroRIVERS overlay.

Panels
  A  RF CLASSIFICATION | 2020
  B  RF CLASSIFICATION | 2025   (identical extent, scale, projection, styling)
  C  Mapped classification differences 2020 -> 2025 (pixel-level map difference;
     NOT verified environmental transitions and NOT ecological recovery)

Outputs
  figures/fig_main_lulc_linkedin.png          high-resolution 300 dpi (4800 x 2760)
  figures/fig_main_lulc_linkedin.pdf          vector PDF (text/layout vector; maps raster)
  figures/fig_main_lulc_linkedin_social.png   LinkedIn viewing version (1920 x 1104)
  data/_linkedin_map_stats.json               statistics used in the legend/panel C

The existing publication main figure (fig_main_lulc_2020_2025.*) is untouched.
"""

from __future__ import annotations

import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle
from matplotlib.textpath import TextPath, TextToPath
import numpy as np
from PIL import Image

from p06_common import (BBOX, CHANGE_COLORS, DATA, EXTENT, FIGS, P4_DATA,
                        P5_DATA, PUB_PALETTE, all_rings, hillshade_from_dem,
                        load_json, load_states, save_json, state_label_points,
                        states_mask)

# ------------------------------------------------------------------ design tokens
NAVY = "#0e2c53"
NAVY_DARK = "#0a2343"
GOLD = "#f2b632"
GOLD_SOFT = "#f7cf72"
BG = "#eaf0f7"
CARD_EC = "#d3deeb"
INK = "#12233d"
MUTED = "#51637b"
PALE_BLUE = "#cfe0f5"
WHITE = "#ffffff"

FONT = "Segoe UI"
FONT_BOLD = "Segoe UI Semibold"

X0, Y0, X1, Y1 = BBOX
DX, DY = X1 - X0, Y1 - Y0
ASPECT = (DY / DX) / math.cos(math.radians(12.0))  # height / width on paper

# ------------------------------------------------------------------ page geometry (inches)
W, H = 16.0, 9.2
DPI = 300
HEADER_H = 1.10
HEADER_BOT = H - HEADER_H
FOOTER_H = 0.50
MARGIN = 0.18
CONTENT_TOP = HEADER_BOT - 0.18
CONTENT_BOT = FOOTER_H + 0.18
SIDEBAR_W = 2.32
SIDEBAR_X = W - MARGIN - SIDEBAR_W
MAIN_X = MARGIN
MAIN_W = SIDEBAR_X - 0.14 - MAIN_X
CARD_GAP = 0.14
CARD_A_W = (MAIN_W - CARD_GAP) / 2.0
CARD_B_X = MAIN_X + CARD_A_W + CARD_GAP
MAP_PAD = 0.10
MAP_W_AB = CARD_A_W - 2 * MAP_PAD
MAP_H_AB = MAP_W_AB * ASPECT
STRIP_H = 0.28
ROW1_TOP = CONTENT_TOP
ROW1_H = 0.42 + MAP_H_AB + STRIP_H
ROW1_BOT = ROW1_TOP - ROW1_H
ROW2_TOP = ROW1_BOT - 0.12
MAP_W_C = 9.84
MAP_H_C = MAP_W_C * ASPECT
ROW2_H = 0.42 + MAP_H_C + STRIP_H
ROW2_BOT = ROW2_TOP - ROW2_H
MAP_A_X, MAP_A_Y = MAIN_X + MAP_PAD, ROW1_BOT + STRIP_H
MAP_B_X, MAP_B_Y = CARD_B_X + MAP_PAD, ROW1_BOT + STRIP_H
MAP_C_X, MAP_C_Y = MAIN_X + MAP_PAD, ROW2_BOT + STRIP_H
LEGEND_X = MAP_C_X + MAP_W_C + 0.18
LEGEND_W = (MAIN_X + MAIN_W - 0.12) - LEGEND_X

# Render maps at 1.5x the 300 dpi display size for crisp print/PDF output.
RENDER_SCALE = 1.5
STATS_PATH = DATA / "_linkedin_map_stats.json"
OUT_PNG = FIGS / "fig_main_lulc_linkedin.png"
OUT_PDF = FIGS / "fig_main_lulc_linkedin.pdf"
OUT_SOCIAL = FIGS / "fig_main_lulc_linkedin_social.png"


def style() -> None:
    matplotlib.rcParams.update({
        "font.family": [FONT, "DejaVu Sans"],
        "font.size": 9,
        "figure.facecolor": BG,
        "savefig.facecolor": BG,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "text.color": INK,
    })


# ------------------------------------------------------------------ helpers
def text_w(s: str, size: float, weight: str = "bold", family: str = FONT) -> float:
    """Rendered text advance width in inches (includes spaces)."""
    fp = FontProperties(family=family, weight=weight, size=size)
    w, _, _ = TextToPath().get_text_width_height_descent(s, fp, False)
    return float(w) / 72.0


def add_rect_axes(fig, x, y, w, h, zorder=0, transparent=True):
    ax = fig.add_axes([x / W, y / H, w / W, h / H], zorder=zorder)
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.set_axis_off()
    if transparent:
        ax.patch.set_alpha(0.0)
    return ax


def rounded(ax, x, y, w, h, fc, ec="none", lw=0.0, r=0.08, z=5, alpha=1.0):
    p = FancyBboxPatch((x, y), w, h,
                       boxstyle=f"round,pad=0,rounding_size={r}",
                       facecolor=fc, edgecolor=ec, linewidth=lw,
                       alpha=alpha, zorder=z, mutation_aspect=1.0)
    ax.add_patch(p)
    return p


def card(ax, x, y, w, h, r=0.08):
    # soft, restrained drop shadow + white card with a fine cool-grey border
    rounded(ax, x + 0.025, y - 0.035, w, h, fc="#0b1f3a", alpha=0.07, r=r, z=1)
    rounded(ax, x, y, w, h, fc=WHITE, ec=CARD_EC, lw=0.9, r=r, z=2)


def tab(ax, x, y_top, letter: str, title: str, size=10.6, h=0.27,
        pad_x=0.11, gap=0.06):
    """Navy rounded panel tab with an optional gold letter prefix."""
    y = y_top - 0.10 - h
    lw_ = text_w(letter, size, "bold") if letter else 0.0
    tw = text_w(title, size, "bold")
    w = pad_x + lw_ + (gap if letter else 0.0) + tw + pad_x
    rounded(ax, x, y, w, h, fc=NAVY_DARK, r=0.06, z=4)
    cx = x + pad_x
    if letter:
        ax.text(cx, y + h / 2.0 + 0.005, letter, fontsize=size, fontweight="bold",
                color=GOLD, va="center", ha="left", zorder=5, family=FONT)
        cx += lw_ + gap
    ax.text(cx, y + h / 2.0 + 0.005, title, fontsize=size, fontweight="bold",
            color=WHITE, va="center", ha="left", zorder=5, family=FONT)
    return y


def rich_center(ax, x, y, segments, ha="center", va="center", z=6, gaps=None):
    """Place coloured text segments on one line. segments = [(text, dict), ...].

    Widths are measured with TextToPath so the composition is centred exactly.
    gaps is an optional list of extra inter-segment gaps in inches (spaces at
    the ends of strings are not relied upon).
    """
    widths = []
    for text, kw in segments:
        widths.append(text_w(text, kw.get("fontsize", 10),
                             "bold" if kw.get("fontweight") in ("bold", 600) else "normal",
                             kw.get("family", FONT)))
    if gaps is None:
        gaps = [0.0] * (len(segments) - 1)
    total = sum(widths) + sum(gaps)
    if ha == "center":
        cx = x - total / 2.0
    elif ha == "right":
        cx = x - total
    else:
        cx = x
    for k, ((text, kw), wseg) in enumerate(zip(segments, widths)):
        ax.text(cx, y, text, ha="left", va=va, zorder=z, **kw)
        cx += wseg
        if k < len(gaps):
            cx += gaps[k]
    return total


# ------------------------------------------------------------------ map layers
def load_layers():
    layers = {}
    dem_img = np.asarray(Image.open(DATA / "_dem_srtm.png").convert("L")).astype(float)
    meta = load_json(DATA / "_cartographic_layers.json", default={})
    lo = meta["layers"]["srtm_dem"]["min_m"]
    hi = meta["layers"]["srtm_dem"]["max_m"]
    elev = dem_img / 255.0 * (hi - lo) + lo
    lat_mean = math.radians((Y0 + Y1) / 2.0)
    lons_per_px = DX / dem_img.shape[1]
    lats_per_px = DY / dem_img.shape[0]
    res_m = 0.5 * (lons_per_px * 111320.0 * math.cos(lat_mean) + lats_per_px * 110574.0)
    layers["elev"] = elev
    layers["hillshade"] = hillshade_from_dem(elev, z_factor=1.0, azimuth=315.0,
                                             altitude=42.0, res_m=res_m)
    layers["channels"] = np.asarray(Image.open(DATA / "_channels.png").convert("RGBA"))
    return layers


def _resize(arr, w, h, mode="nearest"):
    im = Image.fromarray(arr)
    resample = {"nearest": Image.NEAREST, "bicubic": Image.BICUBIC,
                "lanczos": Image.LANCZOS}[mode]
    return np.asarray(im.resize((w, h), resample))


def render_classes(cls, layers, mask, out_w, out_h, strength=0.22,
                   channels_alpha=0.78, outside=(1.0, 1.0, 1.0)):
    """Actual RF class array -> RGB with restrained hillshade + channel overlay."""
    cls_u = _resize(cls.astype(np.uint8), out_w, out_h, "nearest")
    mask_u = _resize((mask * 255).astype(np.uint8), out_w, out_h, "nearest") > 127
    sh = _resize((layers["hillshade"] * 255).astype(np.uint8), out_w, out_h, "bicubic").astype(np.float32) / 255.0
    rgb = np.empty((out_h, out_w, 3), np.float32)
    rgb[...] = outside
    for code, hexc in PUB_PALETTE.items():
        col = (int(hexc[1:3], 16) / 255.0, int(hexc[3:5], 16) / 255.0,
               int(hexc[5:7], 16) / 255.0)
        rgb[(cls_u == code) & mask_u] = col
    factor = (1.0 + strength * (2.0 * sh - 1.0))[..., None]
    rgb = rgb * factor
    ch = _resize(layers["channels"], out_w, out_h, "lanczos").astype(np.float32) / 255.0
    a = ch[..., 3:4] * channels_alpha
    rgb = rgb * (1.0 - a) + ch[..., :3] * a
    rgb[~mask_u] = outside
    return (np.clip(rgb, 0, 1) * 255.0 + 0.5).astype(np.uint8)


CHANGE_ORDER = ["stable", "bare_to_veg", "veg_to_bare", "to_built", "water_related", "other"]


def render_change(cats, layers, mask, out_w, out_h, strength=0.22,
                  channels_alpha=0.42, outside=(1.0, 1.0, 1.0)):
    cat_u = _resize(cats, out_w, out_h, "nearest")
    mask_u = _resize((mask * 255).astype(np.uint8), out_w, out_h, "nearest") > 127
    sh = _resize((layers["hillshade"] * 255).astype(np.uint8), out_w, out_h, "bicubic").astype(np.float32) / 255.0
    rgb = np.empty((out_h, out_w, 3), np.float32)
    rgb[...] = outside
    for i, name in enumerate(CHANGE_ORDER):
        hexc = CHANGE_COLORS[name]
        col = (int(hexc[1:3], 16) / 255.0, int(hexc[3:5], 16) / 255.0,
               int(hexc[5:7], 16) / 255.0)
        rgb[(cat_u == i) & mask_u] = col
    # Relief only under the stable grey; changed cells keep their full hue so
    # the mapped-change signal is neither suppressed nor exaggerated.
    stable = (cat_u == 0) & mask_u
    factor = 1.0 + strength * (2.0 * sh - 1.0)
    rgb[stable] = rgb[stable] * factor[stable][:, None]
    ch = _resize(layers["channels"], out_w, out_h, "lanczos").astype(np.float32) / 255.0
    a = ch[..., 3:4] * channels_alpha
    rgb = rgb * (1.0 - a) + ch[..., :3] * a
    rgb[~mask_u] = outside
    return (np.clip(rgb, 0, 1) * 255.0 + 0.5).astype(np.uint8)


def change_categories(a, b):
    cats = np.full(a.shape, 0, np.uint8)              # 0 stable
    cats[(a == 1) & (b == 2)] = 1                     # bare -> veg
    cats[(a == 2) & (b == 1)] = 2                     # veg -> bare
    cats[(a != 3) & (b == 3)] = 3                     # -> built
    cats[((a == 4) ^ (b == 4)) & (b != 3)] = 4        # water-related
    cats[(a != b) & (cats == 0)] = 5                  # other non-stable
    return cats


# ------------------------------------------------------------------ map axes
def map_axes(fig, x, y, w, h):
    ax = fig.add_axes([x / W, y / H, w / W, h / H], zorder=2)
    ax.set_facecolor(WHITE)
    ax.set_xlim(X0, X1)
    ax.set_ylim(Y0, Y1)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    return ax


def draw_states(ax, lw=0.72, halo=True):
    gj = load_states()
    for f in gj["features"]:
        for ring in all_rings(f["geometry"]):
            r = np.asarray(ring, float)
            if halo:
                ax.plot(r[:, 0], r[:, 1], color="white", lw=lw * 3.0, alpha=0.62,
                        zorder=6, solid_joinstyle="round", solid_capstyle="round")
    for f in gj["features"]:
        for ring in all_rings(f["geometry"]):
            r = np.asarray(ring, float)
            ax.plot(r[:, 0], r[:, 1], color="#152a44", lw=lw, alpha=0.96,
                    zorder=7, solid_joinstyle="round", solid_capstyle="round")


def draw_state_labels(ax, fontsize=9.0):
    pts = state_label_points()
    for name, (lon, lat) in pts.items():
        t = ax.text(lon, lat, name, ha="center", va="center", fontsize=fontsize,
                    color="#0e223c", fontweight="bold", zorder=9, family=FONT)
        t.set_path_effects([pe.withStroke(linewidth=3.1, foreground="white", alpha=0.92)])


# ------------------------------------------------------------------ overlays
def draw_scale_bar(ax, card_x, card_y, card_w, map_w, length_km=200, fontsize=7.7):
    """0-100-200 km alternating scale bar in the card's bottom strip (no map
    occlusion); WGS 84 / north-up note right-aligned on the same strip."""
    km_per_deg_lon = 111.32 * math.cos(math.radians(12.0))
    bar_w = (length_km / km_per_deg_lon) / DX * map_w
    x0 = card_x + 0.16
    y0 = card_y + 0.065
    bh = 0.050
    seg = bar_w / 4.0
    for i in range(4):
        ax.add_patch(Rectangle((x0 + i * seg, y0), seg, bh,
                               facecolor=("#14263e" if i % 2 == 0 else WHITE),
                               edgecolor="#14263e", linewidth=0.65, zorder=6))
    for i, lab in ((0, "0"), (2, "100"), (4, "200")):
        ax.text(x0 + i * seg, y0 + bh + 0.030, lab, ha="center", va="bottom",
                fontsize=fontsize, color="#14263e", fontweight="bold", zorder=7,
                family=FONT)
    ax.text(x0 + bar_w + 0.07, y0 + bh / 2.0, "km", ha="left", va="center",
            fontsize=fontsize, color="#14263e", fontweight="bold", zorder=7,
            family=FONT)
    ax.text(card_x + card_w - 0.14, y0 + bh / 2.0 + 0.025, "WGS 84 \u00b7 north up",
            ha="right", va="center", fontsize=6.8, color=MUTED, zorder=7,
            family=FONT)


def draw_flag(ax, x, y, w, h):
    # rounded clipping path for the three stripes
    rounded(ax, x, y, w, h, fc=WHITE, ec="none", r=0.045, z=8)
    clip = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.045",
                          transform=ax.transData)
    greens = ("#0b8a4a", "#0b8a4a")
    ax.add_patch(Rectangle((x, y), w / 3.0, h, facecolor=greens[0], edgecolor="none", zorder=9))
    ax.add_patch(Rectangle((x + w / 3.0, y), w / 3.0, h, facecolor=WHITE, edgecolor="none", zorder=9))
    ax.add_patch(Rectangle((x + 2 * w / 3.0, y), w / 3.0, h, facecolor=greens[1], edgecolor="none", zorder=9))
    for p in ax.patches[-3:]:
        p.set_clip_path(clip)
    rounded(ax, x, y, w, h, fc="none", ec="#ffffff", lw=0.8, r=0.045, z=10, alpha=0.55)


def draw_north_arrow(ax, cx, cy, h=0.34):
    w = h * 0.62
    top = (cx, cy + h / 2.0)
    bot_l = (cx - w / 2.0, cy - h / 2.0)
    bot_r = (cx + w / 2.0, cy - h / 2.0)
    mid = (cx, cy - h * 0.12)
    ax.add_patch(Polygon([top, bot_l, mid], closed=True, facecolor=WHITE,
                         edgecolor=WHITE, lw=0.5, zorder=10))
    ax.add_patch(Polygon([top, bot_r, mid], closed=True, facecolor="#9db9dc",
                         edgecolor=WHITE, lw=0.5, zorder=10))
    ax.text(cx, cy + h / 2.0 + 0.075, "N", ha="center", va="bottom", fontsize=10.5,
            color=WHITE, fontweight="bold", zorder=11, family=FONT)


# ------------------------------------------------------------------ sidebar
def draw_sidebar(ax):
    top = CONTENT_TOP
    bottom = CONTENT_BOT
    n_gap = 0.12
    h_classes = 1.90
    h_study = 2.50
    h_key = (top - bottom) - 2 * n_gap - h_classes - h_study
    xs, ws = SIDEBAR_X, SIDEBAR_W

    # ---------------- Classes
    y = top
    card(ax, xs, y - h_classes, ws, h_classes)
    tab(ax, xs + 0.12, y, "", "CLASSES", size=9.6, h=0.25)
    rows = [(1, "Bare land"), (2, "Vegetation"), (3, "Built-up"), (4, "Water")]
    ry = y - 0.62
    for code, name in rows:
        rounded(ax, xs + 0.16, ry - 0.095, 0.30, 0.19, fc=PUB_PALETTE[code],
                ec="#ffffff", lw=0.6, r=0.028, z=6)
        ax.text(xs + 0.56, ry, name, fontsize=10.0, color=INK, va="center",
                ha="left", zorder=6, family=FONT)
        ry -= 0.27
    ax.plot([xs + 0.16, xs + ws - 0.16], [ry - 0.03, ry - 0.03],
            color="#e1e8f0", lw=0.7, zorder=5)
    ax.plot([xs + 0.20, xs + 0.42], [ry - 0.17, ry - 0.17], color="#4f6470",
            lw=1.6, zorder=6, solid_capstyle="round")
    ax.text(xs + 0.56, ry - 0.17, "Mapped channel (line overlay)", fontsize=7.2,
            color=MUTED, va="center", ha="left", zorder=6, family=FONT)
    y -= h_classes + n_gap

    # ---------------- Study area inset
    card(ax, xs, y - h_study, ws, h_study)
    tab(ax, xs + 0.12, y, "", "STUDY AREA", size=9.6, h=0.25)
    inset_w = 1.98
    inset_h = inset_w * (10.4 / 12.8) / math.cos(math.radians(9.0))
    ix = xs + (ws - inset_w) / 2.0
    iy = y - 0.47 - inset_h
    iax = ax.inset_axes([ix, iy, inset_w, inset_h], transform=ax.transData)
    iax.set_xlim(2.2, 15.0)
    iax.set_ylim(3.8, 14.2)
    iax.set_xticks([])
    iax.set_yticks([])
    iax.set_facecolor("#f6f8fb")
    for s in iax.spines.values():
        s.set_edgecolor("#cfdae8")
        s.set_linewidth(0.8)
    gj = load_json(DATA / "_nigeria_boundary.geojson")
    from shapely.geometry import shape
    parts = []
    for f in gj["features"]:
        g = shape(f["geometry"])
        parts.extend([g] if g.geom_type == "Polygon" else
                     [p for p in g.geoms if p.geom_type == "Polygon"])
    for g in parts:
        outer = np.asarray(g.exterior.coords, float)
        iax.fill(outer[:, 0], outer[:, 1], fc="#e3e9f1", ec="#8090a5", lw=0.8, zorder=2)
        for hole in g.interiors:
            hh = np.asarray(hole.coords, float)
            iax.fill(hh[:, 0], hh[:, 1], fc="#f6f8fb", ec="#8090a5", lw=0.4, zorder=2)
    states = load_states()
    for f in states["features"]:
        for ring in all_rings(f["geometry"]):
            r = np.asarray(ring, float)
            iax.fill(r[:, 0], r[:, 1], fc="#efb63d", ec="#ffffff", lw=0.55, zorder=4)
    for f in states["features"]:
        for ring in all_rings(f["geometry"]):
            r = np.asarray(ring, float)
            iax.plot(r[:, 0], r[:, 1], color="#1c3555", lw=0.55, zorder=5)
    iax.text(8.35, 7.55, "NIGERIA", fontsize=8.4, color="#5d6f86", fontweight="bold",
             ha="center", va="center", zorder=6, family=FONT, alpha=0.9)
    # caption under inset
    cy = y - h_study + 0.21
    rounded(ax, xs + 0.28, cy - 0.058, 0.13, 0.12, fc="#efb63d", ec="none", r=0.022, z=6)
    ax.text(xs + 0.48, cy, "Study area: 7 northern states", fontsize=8.0,
            color=INK, fontweight="bold", va="center", ha="left", zorder=6, family=FONT)
    y -= h_study + n_gap

    # ---------------- Key insights
    card(ax, xs, y - h_key, ws, h_key)
    tab(ax, xs + 0.12, y, "", "KEY INSIGHTS", size=9.6, h=0.25)
    items = [
        (2, "Vegetation", ["Most reliable class"]),
        (1, "Bare land", ["Substantial confusion", "with vegetation"]),
        (3, "Built-up", ["Over-mapping observed"]),
        (4, "Water", ["Least reliable class"]),
    ]
    iy0 = y - 0.60
    step = (h_key - 0.60 - 0.16) / 4.0
    for k, (code, name, desc_lines) in enumerate(items):
        cy = iy0 - k * step
        ax.add_patch(Circle((xs + 0.27, cy), 0.060, facecolor=PUB_PALETTE[code],
                            edgecolor="white", linewidth=0.6, zorder=6))
        ax.text(xs + 0.46, cy + 0.095, name, fontsize=10.0, color=INK,
                fontweight="bold", va="center", ha="left", zorder=6, family=FONT)
        dy = -0.055
        for ln in desc_lines:
            ax.text(xs + 0.46, cy + dy, ln, fontsize=8.3, color=MUTED,
                    va="center", ha="left", zorder=6, family=FONT)
            dy -= 0.135


def draw_change_legend(ax, stats):
    x = LEGEND_X
    right = x + LEGEND_W
    y = ROW2_TOP - 0.50
    ax.text(x, y, "Mapped classification difference", fontsize=9.6, color=INK,
            fontweight="bold", va="center", ha="left", zorder=6, family=FONT)
    ax.text(x, y - 0.20, "Share of mapped grid (2020 \u2192 2025)", fontsize=7.0,
            color=MUTED, va="center", ha="left", zorder=6, family=FONT)
    # stacked share bar
    by = y - 0.44
    bh = 0.15
    rounded(ax, x, by, LEGEND_W, bh, fc="#f1f4f8", ec="#cfdae8", lw=0.5, r=0.03, z=4)
    cx = x
    for key in CHANGE_ORDER:
        share = stats["change_shares"][key] / 100.0
        wseg = LEGEND_W * share
        if wseg > 0:
            ax.add_patch(Rectangle((cx, by), wseg, bh, facecolor=CHANGE_COLORS[key],
                                   edgecolor="none", zorder=5))
        cx += wseg
    # legend rows
    labels = {
        "stable": "Stable (same class)",
        "bare_to_veg": "Bare \u2192 vegetation",
        "veg_to_bare": "Vegetation \u2192 bare",
        "to_built": "\u2192 Built-up",
        "water_related": "Water-related",
        "other": "Other change",
    }
    ry = by - 0.28
    for key in CHANGE_ORDER:
        rounded(ax, x, ry - 0.072, 0.20, 0.145, fc=CHANGE_COLORS[key],
                ec="#8c97a6", lw=0.4, r=0.022, z=6)
        ax.text(x + 0.30, ry, labels[key], fontsize=8.2, color=INK, va="center",
                ha="left", zorder=6, family=FONT)
        ax.text(right, ry, f"{stats['change_shares'][key]:.1f} %", fontsize=8.2,
                color=INK, va="center", ha="right", zorder=6, family=FONT)
        ry -= 0.245
    # caution note box
    ny_top = ry - 0.02
    note = ("Map difference only: these categories show where the two RF maps "
            "differ, not verified land-cover transitions. Bare \u2192 vegetation "
            "is not evidence of ecological recovery.")
    # wrap manually to the narrow legend column
    words = note.split()
    lines, cur = [], ""
    max_chars = 44
    for wd in words:
        cand = (cur + " " + wd).strip()
        if len(cand) <= max_chars:
            cur = cand
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    box_h = 0.20 + len(lines) * 0.145
    rounded(ax, x, ny_top - box_h, LEGEND_W, box_h, fc="#fbf5e8", ec="#e2c98d",
            lw=0.7, r=0.05, z=4)
    ty = ny_top - 0.14
    for ln in lines:
        ax.text(x + 0.10, ty, ln, fontsize=7.1, color="#4a3b1c", va="center",
                ha="left", zorder=6, family=FONT)
        ty -= 0.145


# ------------------------------------------------------------------ build
def main() -> None:
    style()
    layers = load_layers()
    c20 = np.load(P4_DATA / "class_2020.npy")
    c25 = np.load(P4_DATA / "class_2025.npy")
    mask = states_mask(c20.shape)
    cats = change_categories(c20, c25)

    acc_raw = load_json(P5_DATA / "_accuracy.json")
    acc = {
        "2020": float(acc_raw["years"]["2020"]["oa"]),
        "2025": float(acc_raw["years"]["2025"]["oa"]),
    }
    if abs(acc["2020"] * 100 - 73.4) > 0.05 or abs(acc["2025"] * 100 - 55.6) > 0.05:
        raise RuntimeError(f"accuracy values changed unexpectedly: {acc}")

    # statistics from the same display grid as the publication main figure
    n = int(mask.sum())
    shares = {}
    for code in (1, 2, 3, 4):
        shares[code] = {
            "2020": 100.0 * float((c20[mask] == code).mean()),
            "2025": 100.0 * float((c25[mask] == code).mean()),
        }
    change_shares = {k: 100.0 * float((cats[mask] == i).mean())
                     for i, k in enumerate(CHANGE_ORDER)}
    stats = {
        "query": "68_linkedin_main_map",
        "grid_shape": list(c20.shape),
        "valid_pixels": n,
        "shares": shares,
        "change_shares": change_shares,
        "accuracy_oa": acc,
        "note": ("Presentation version of the Phase 06 main figure. Panels A-C are rendered from "
                 "the Phase 04 display rasters of the 250 m Random Forest product; shares are "
                 "counts of the mapped display grid, not design-based area estimates. Panel C "
                 "shows mapped classification differences only, not verified transitions."),
    }
    save_json(STATS_PATH, stats)
    print("shares 2020:", {k: round(v["2020"], 2) for k, v in shares.items()})
    print("shares 2025:", {k: round(v["2025"], 2) for k, v in shares.items()})
    print("change:", {k: round(v, 2) for k, v in change_shares.items()})
    print(f"layout: ROW1 {ROW1_TOP:.3f}-{ROW1_BOT:.3f}  ROW2 {ROW2_TOP:.3f}-{ROW2_BOT:.3f}  "
          f"MAP_AB {MAP_W_AB:.3f}x{MAP_H_AB:.3f}  MAP_C {MAP_W_C:.3f}x{MAP_H_C:.3f}  "
          f"LEGEND_W {LEGEND_W:.3f}")

    fig = plt.figure(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor(BG)

    # ---------------------------------------------------------------- background + cards
    bg = add_rect_axes(fig, 0, 0, W, H, zorder=0)
    bg.add_patch(Rectangle((0, 0), W, H, facecolor=BG, edgecolor="none", zorder=0))
    # header band and gold rule
    bg.add_patch(Rectangle((0, HEADER_BOT), W, HEADER_H, facecolor=NAVY, edgecolor="none", zorder=1))
    bg.add_patch(Rectangle((0, HEADER_BOT), W, 0.045, facecolor=GOLD, edgecolor="none", zorder=2))
    # footer band
    bg.add_patch(Rectangle((0, 0), W, FOOTER_H, facecolor=NAVY, edgecolor="none", zorder=1))

    # header content
    draw_flag(bg, 0.42, HEADER_BOT + 0.36, 0.72, 0.44)
    title_segments = [
        ("LAND COVER ACROSS NORTHERN NIGERIA  |", dict(fontsize=25.5, fontweight="bold", color=WHITE, family=FONT)),
        ("2020\u20132025", dict(fontsize=25.5, fontweight="bold", color=GOLD, family=FONT)),
    ]
    rich_center(bg, W / 2.0 + 0.05, HEADER_BOT + 0.68, title_segments, z=6, gaps=[0.16])
    bg.text(W / 2.0 + 0.05, HEADER_BOT + 0.29,
            "Random Forest Classification and Land Cover Assessment",
            fontsize=14.6, style="italic", color=PALE_BLUE, ha="center", va="center",
            zorder=6, family=FONT)
    draw_north_arrow(bg, W - 0.62, HEADER_BOT + 0.57, h=0.34)

    # cards
    card(bg, MAIN_X, ROW1_BOT, CARD_A_W, ROW1_H)
    card(bg, CARD_B_X, ROW1_BOT, CARD_A_W, ROW1_H)
    card(bg, MAIN_X, ROW2_BOT, MAIN_W, ROW2_H)
    tab(bg, MAIN_X + 0.12, ROW1_TOP, "A.", "RF CLASSIFICATION | 2020")
    tab(bg, CARD_B_X + 0.12, ROW1_TOP, "B.", "RF CLASSIFICATION | 2025")
    tab(bg, MAIN_X + 0.12, ROW2_TOP, "C.", "MAPPED CLASSIFICATION DIFFERENCES | 2020 \u2192 2025")
    draw_sidebar(bg)
    draw_change_legend(bg, stats)
    draw_scale_bar(bg, MAIN_X, ROW1_BOT, CARD_A_W, MAP_W_AB)
    draw_scale_bar(bg, CARD_B_X, ROW1_BOT, CARD_A_W, MAP_W_AB)
    draw_scale_bar(bg, MAIN_X, ROW2_BOT, MAIN_W, MAP_W_C)

    # footer content
    fseg = [
        ("Independent reference accuracy:", dict(fontsize=11.2, color=WHITE, family=FONT)),
        (f"{acc['2020'] * 100:.1f}% (2020)  |  {acc['2025'] * 100:.1f}% (2025)",
         dict(fontsize=11.2, color=GOLD, fontweight="bold", family=FONT)),
        (".  Apparent mapped changes require cautious interpretation.", dict(fontsize=11.2, color=WHITE, family=FONT)),
    ]
    total = sum(text_w(t, kw.get("fontsize", 11.2),
                       "bold" if kw.get("fontweight") == "bold" else "normal") for t, kw in fseg) + 0.065
    x_start = W / 2.0 - total / 2.0
    bg.add_patch(Circle((x_start - 0.42, FOOTER_H / 2.0), 0.115, facecolor="none",
                        edgecolor=GOLD, linewidth=1.4, zorder=6))
    bg.text(x_start - 0.42, FOOTER_H / 2.0 - 0.005, "i", fontsize=10.5, color=GOLD,
            fontweight="bold", ha="center", va="center", zorder=6, family="Georgia")
    rich_center(bg, x_start, FOOTER_H / 2.0, fseg, ha="left", z=6, gaps=[0.065, 0.0])

    # ---------------------------------------------------------------- map panels
    def add_map(x, y, w, h, img):
        ax = map_axes(fig, x, y, w, h)
        ax.imshow(img, extent=EXTENT, origin="upper", interpolation="nearest",
                  aspect="auto", zorder=1)
        return ax

    ow_ab, oh_ab = int(round(MAP_W_AB * DPI * RENDER_SCALE)), int(round(MAP_H_AB * DPI * RENDER_SCALE))
    ow_c, oh_c = int(round(MAP_W_C * DPI * RENDER_SCALE)), int(round(MAP_H_C * DPI * RENDER_SCALE))
    print(f"render A/B {ow_ab}x{oh_ab}, C {ow_c}x{oh_c}")

    img20 = render_classes(c20, layers, mask, ow_ab, oh_ab)
    img25 = render_classes(c25, layers, mask, ow_ab, oh_ab)
    imgch = render_change(cats, layers, mask, ow_c, oh_c)

    ax_a = add_map(MAP_A_X, MAP_A_Y, MAP_W_AB, MAP_H_AB, img20)
    draw_states(ax_a)
    draw_state_labels(ax_a, fontsize=8.9)
    ax_b = add_map(MAP_B_X, MAP_B_Y, MAP_W_AB, MAP_H_AB, img25)
    draw_states(ax_b)
    draw_state_labels(ax_b, fontsize=8.9)
    ax_c = add_map(MAP_C_X, MAP_C_Y, MAP_W_C, MAP_H_C, imgch)
    draw_states(ax_c, lw=0.66)
    draw_state_labels(ax_c, fontsize=9.0)

    # ---------------------------------------------------------------- outputs
    fig.savefig(OUT_PNG, dpi=DPI)
    fig.savefig(OUT_PDF, dpi=DPI)
    plt.close(fig)

    hi = Image.open(OUT_PNG).convert("RGB")
    social_w = 1920
    social_h = int(round(social_w * H / W))
    social = hi.resize((social_w, social_h), Image.LANCZOS)
    social.save(OUT_SOCIAL, optimize=True, dpi=(96, 96))

    # ---------------------------------------------------------------- self-checks
    for p in (OUT_PNG, OUT_PDF, OUT_SOCIAL, STATS_PATH):
        if not p.exists() or p.stat().st_size == 0:
            raise RuntimeError(f"output missing or empty: {p}")
    with Image.open(OUT_PNG) as im:
        if im.size != (int(round(W * DPI)), int(round(H * DPI))):
            raise RuntimeError(f"unexpected high-resolution size: {im.size}")
        dpi_meta = im.info.get("dpi", (0, 0))
        if abs(dpi_meta[0] - DPI) > 1 or abs(dpi_meta[1] - DPI) > 1:
            raise RuntimeError(f"unexpected high-resolution DPI: {dpi_meta}")
    with Image.open(OUT_SOCIAL) as im:
        if im.size != (social_w, social_h) or im.mode != "RGB":
            raise RuntimeError(f"unexpected social version: {im.size}, {im.mode}")
    # cross-check the display-grid statistics against the publication main figure
    main_stats_path = DATA / "_main_map_stats.json"
    if main_stats_path.exists():
        main_stats = load_json(main_stats_path)
        shares_json = {str(k): v for k, v in stats["shares"].items()}
        if main_stats.get("shares") != shares_json:
            raise RuntimeError("class shares differ from the publication main figure")
        if main_stats.get("change_shares") != stats["change_shares"]:
            raise RuntimeError("change shares differ from the publication main figure")
    # source cross-checks: change categories are derived directly from the two RF arrays
    re_cats = change_categories(c20, c25)
    if not np.array_equal(re_cats, cats):
        raise RuntimeError("change categories are not deterministic from the RF arrays")
    if int((cats[mask] != 0).sum()) + int((cats[mask] == 0).sum()) != n:
        raise RuntimeError("change category accounting does not close")

    print("wrote", OUT_PNG, OUT_PDF, OUT_SOCIAL)
    print("sizes:", Image.open(OUT_PNG).size, Image.open(OUT_SOCIAL).size)
    print("self-checks: OK (RF arrays, shares, accuracy, outputs)")


if __name__ == "__main__":
    main()
