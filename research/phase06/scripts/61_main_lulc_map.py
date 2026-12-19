"""
Phase 06 - Task 2: the main publication LULC figure (A3 landscape).

Panels
  A  Land cover 2020, four-class Random Forest product
  B  Land cover 2025, same product and treatment
  C  Mapped classification change 2020 -> 2025 (where the two RF maps differ)

Cartography: seven state boundaries and names, drainage channels as a separate
line overlay (HydroRIVERS, not a LULC class), restrained SRTM hillshade,
north arrow, scale bar, CRS note, Nigeria location inset, oblique terrain inset,
legend, source and a caution that panel C is mapped change, not verified
environmental change.

The map images are the Phase 04 display rasters (stitched tiles at ~500 m) of
the 250 m accounting-grid Random Forest product, rendered with no change to
class assignments. No new classification was run.

Outputs: figures/fig_main_lulc_2020_2025.png (300 dpi) and .pdf
Data  : data/_main_map_stats.json
"""

import math
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
import matplotlib.patheffects as pe
import numpy as np
from PIL import Image

from p06_common import (BBOX, CHANGE_COLORS, CHANGE_LABELS, DATA,
                        EXTENT, FIGS, P4_DATA, PUB_PALETTE, all_rings,
                        hillshade_from_dem, load_json, load_states,
                        save_json, state_label_points, states_mask, style_rc)

style_rc()

X0, Y0, X1, Y1 = BBOX
DX, DY = X1 - X0, Y1 - Y0
ASPECT = (DY / DX) / math.cos(math.radians(12.0))   # height / width on paper

# ---------------------------------------------------------------- geometry
PAGE_W, PAGE_H = 420.0, 297.0          # A3 landscape, mm
MAP_X0, MAP_W = 6.0, 230.0
MAP_H = MAP_W * ASPECT
SIDEBAR_X0 = 244.0

CAPTION_TOP = 26.5                      # mm from bottom
GAP = 2.6
C_BOT = CAPTION_TOP + 3.0
C_TOP = C_BOT + MAP_H
B_BOT = C_TOP + GAP
B_TOP = B_BOT + MAP_H
A_BOT = B_TOP + GAP
A_TOP = A_BOT + MAP_H

DPI = 300
PANEL_PX_W = int(round(MAP_W / 25.4 * DPI))
PANEL_PX_H = int(round(MAP_H / 25.4 * DPI))


def fx(mm):
    return mm / PAGE_W


def fy(mm):
    return mm / PAGE_H


def rect_mm(x0, y0, w, h):
    return [fx(x0), fy(y0), w / PAGE_W, h / PAGE_H]


# ---------------------------------------------------------------- layers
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
    layers["channels"] = Image.open(DATA / "_channels.png").convert("RGBA")
    layers["channels_arr"] = np.asarray(layers["channels"]).astype(float) / 255.0
    return layers


def panel_rgb(cls, layers, mask, strength=0.24, channels=True):
    """Render a class array at print resolution with hillshade and channels."""
    h_px, w_px = PANEL_PX_H, PANEL_PX_W
    cls_u = np.asarray(Image.fromarray(cls.astype(np.uint8)).resize(
        (w_px, h_px), Image.NEAREST))
    mask_u = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).resize(
        (w_px, h_px), Image.NEAREST)) > 127
    sh = np.asarray(Image.fromarray((layers["hillshade"] * 255).astype(np.uint8)).resize(
        (w_px, h_px), Image.BICUBIC)).astype(float) / 255.0
    rgb = np.zeros((h_px, w_px, 3), float)
    rgb[~mask_u] = 1.0
    for code, hexc in PUB_PALETTE.items():
        rgb[(cls_u == code) & mask_u] = [int(hexc[1:3], 16) / 255,
                                         int(hexc[3:5], 16) / 255,
                                         int(hexc[5:7], 16) / 255]
    factor = 1.0 + strength * (2.0 * sh - 1.0)
    rgb = rgb * factor[..., None]
    rgb[~mask_u] = 1.0
    rgb = np.clip(rgb, 0, 1)
    if channels:
        ch = layers["channels_arr"]
        ch_img = Image.fromarray((ch * 255).astype(np.uint8))
        ch_u = np.asarray(ch_img.resize((w_px, h_px), Image.LANCZOS)).astype(float) / 255.0
        a = ch_u[..., 3:4] * 0.80
        rgb = rgb * (1 - a) + ch_u[..., :3] * a
        rgb[~mask_u] = 1.0
    return rgb


def composite_categories(cats, layers, mask, strength=0.24):
    """RGB for the change panel using CHANGE_COLORS."""
    h_px, w_px = PANEL_PX_H, PANEL_PX_W
    cat_u = np.asarray(Image.fromarray(cats).resize((w_px, h_px), Image.NEAREST))
    mask_u = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).resize(
        (w_px, h_px), Image.NEAREST)) > 127
    sh = np.asarray(Image.fromarray((layers["hillshade"] * 255).astype(np.uint8)).resize(
        (w_px, h_px), Image.BICUBIC)).astype(float) / 255.0
    order = ["stable", "bare_to_veg", "veg_to_bare", "to_built", "water_related", "other"]
    rgb = np.ones((h_px, w_px, 3), float)
    for i, name in enumerate(order):
        hexc = CHANGE_COLORS[name]
        rgb[(cat_u == i) & mask_u] = [int(hexc[1:3], 16) / 255,
                                      int(hexc[3:5], 16) / 255,
                                      int(hexc[5:7], 16) / 255]
    # Relief is applied only to the stable grey; mapped-change colours keep
    # their full hue so the change signal is neither suppressed nor exaggerated.
    is_stable = (cat_u == 0) & mask_u
    factor = 1.0 + strength * (2.0 * sh - 1.0)
    rgb[is_stable] = (rgb[is_stable] * factor[is_stable][:, None])
    rgb[~mask_u] = 1.0
    rgb = np.clip(rgb, 0, 1)
    ch = layers["channels_arr"]
    ch_u = np.asarray(Image.fromarray((ch * 255).astype(np.uint8)).resize(
        (w_px, h_px), Image.LANCZOS)).astype(float) / 255.0
    a = ch_u[..., 3:4] * 0.50
    rgb = rgb * (1 - a) + ch_u[..., :3] * a
    rgb[~mask_u] = 1.0
    return rgb


def draw_states(ax, lw=0.65, color="#2a2a2a"):
    gj = load_states()
    for f in gj["features"]:
        for ring in all_rings(f["geometry"]):
            r = np.asarray(ring, float)
            ax.plot(r[:, 0], r[:, 1], color=color, lw=lw, zorder=6,
                    solid_joinstyle="round")


def draw_state_labels(ax, fontsize=8.0):
    pts = state_label_points()
    for name, (lon, lat) in pts.items():
        t = ax.text(lon, lat, name, ha="center", va="center", fontsize=fontsize,
                    color="#1a1a1a", zorder=9)
        t.set_path_effects([pe.withStroke(linewidth=2.4, foreground="white", alpha=0.85)])


def panel_badge(ax, letter, title):
    ax.text(0.012, 0.925, letter, transform=ax.transAxes, fontsize=15,
            fontweight="bold", va="center", ha="left", color="white", zorder=30,
            bbox=dict(boxstyle="round,pad=0.28", fc="#1f1f1f", ec="white", lw=0.8, alpha=0.94))
    t = ax.text(0.045, 0.928, title, transform=ax.transAxes, fontsize=10.5,
                fontweight="bold", va="center", ha="left", color="#111111", zorder=30)
    t.set_path_effects([pe.withStroke(linewidth=3.0, foreground="white", alpha=0.92)])


def setup_map_axes(ax):
    ax.set_xlim(X0, X1)
    ax.set_ylim(Y0, Y1)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_edgecolor("#333333")
        s.set_linewidth(0.8)


def scale_bar(ax, length_km=100, loc_mm=(12, 8), fontsize=7.6):
    """Alternating 0-50-100 km scale bar at the study-area centre latitude."""
    x0f, y0f = loc_mm[0] / MAP_W, loc_mm[1] / MAP_H
    km_per_deg_lon = 111.32 * math.cos(math.radians(12.0))
    deg_per_km = 1.0 / km_per_deg_lon
    seg_deg = (length_km / 4.0) * deg_per_km
    bar_h_deg = 0.035 * DY
    xs = X0 + x0f * DX
    ys = Y0 + y0f * DY
    pad = 0.008 * DX
    w_total = 4 * seg_deg
    ax.add_patch(Rectangle((xs - pad, ys - 0.65 * bar_h_deg),
                           w_total + 2 * pad + 1.7 * pad, 3.55 * bar_h_deg,
                           facecolor="white", edgecolor="none", alpha=0.80, zorder=14))
    for i in range(4):
        fc = "#1a1a1a" if i % 2 == 0 else "white"
        ax.add_patch(Rectangle((xs + i * seg_deg, ys), seg_deg, bar_h_deg,
                               facecolor=fc, edgecolor="#1a1a1a", lw=0.7, zorder=15))
    for i, lab in ((0, "0"), (2, "50"), (4, "100")):
        ax.text(xs + i * seg_deg, ys + 1.55 * bar_h_deg, lab, ha="center",
                va="bottom", fontsize=fontsize, zorder=16, color="#111111")
    ax.text(xs + w_total + 0.5 * pad, ys + 0.5 * bar_h_deg, "km", ha="left",
            va="center", fontsize=fontsize, zorder=16, color="#111111")


def north_arrow(ax, xf=0.962, yf=0.84, size=0.10):
    from matplotlib.patches import Polygon
    ax.add_patch(Rectangle((xf - 0.030, yf - 0.055), 0.060, size + 0.085,
                           transform=ax.transAxes, facecolor="white", edgecolor="none",
                           alpha=0.82, zorder=18))
    left = [(xf, yf + size), (xf - 0.018, yf), (xf, yf + 0.030)]
    right = [(xf, yf + size), (xf + 0.018, yf), (xf, yf + 0.030)]
    ax.add_patch(Polygon(left, closed=True, transform=ax.transAxes, facecolor="#1a1a1a",
                         edgecolor="#1a1a1a", lw=0.5, zorder=20))
    ax.add_patch(Polygon(right, closed=True, transform=ax.transAxes, facecolor="white",
                         edgecolor="#1a1a1a", lw=0.5, zorder=20))
    ax.text(xf, yf + size + 0.014, "N", transform=ax.transAxes, ha="center",
            va="bottom", fontsize=9.5, fontweight="bold", color="#111111", zorder=21)


def change_categories(a, b):
    cats = np.full(a.shape, 0, np.uint8)      # 0 stable
    cats[(a == 1) & (b == 2)] = 1             # bare -> veg
    cats[(a == 2) & (b == 1)] = 2             # veg -> bare
    cats[(a != 3) & (b == 3)] = 3             # -> built
    cats[((a == 4) ^ (b == 4)) & (b != 3)] = 4   # water-related
    cats[(a != b) & (cats == 0)] = 5          # other non-stable
    return cats


# ---------------------------------------------------------------- insets
def draw_nigeria_inset(fig, layers):
    ax = fig.add_axes(rect_mm(245.0, 118.0, 66.0, 54.0))
    ax.set_axis_off()
    gj = load_json(DATA / "_nigeria_boundary.geojson")
    from shapely.geometry import shape
    geom_parts = []
    for f in gj["features"]:
        g = shape(f["geometry"])
        if g.geom_type == "Polygon":
            geom_parts.append(g)
        elif g.geom_type == "MultiPolygon":
            geom_parts.extend(g.geoms)
        elif g.geom_type == "GeometryCollection":
            geom_parts.extend([p for p in g.geoms if p.geom_type in ("Polygon", "MultiPolygon")])
    for g in geom_parts:
        geoms = [g] if g.geom_type == "Polygon" else list(g.geoms)
        for poly in geoms:
            outer = np.asarray(poly.exterior.coords, float)
            ax.fill(outer[:, 0], outer[:, 1], fc="#ececec", ec="#555555", lw=0.65, zorder=2)
            for hole in poly.interiors:
                h = np.asarray(hole.coords, float)
                ax.fill(h[:, 0], h[:, 1], fc="white", ec="#555555", lw=0.4, zorder=2)
    # study states
    states = load_states()
    for f in states["features"]:
        for ring in all_rings(f["geometry"]):
            r = np.asarray(ring, float)
            ax.fill(r[:, 0], r[:, 1], fc="#d9b77c", ec="#2a2a2a", lw=0.55,
                    alpha=0.92, zorder=4)
    ax.set_xlim(2.2, 15.0)
    ax.set_ylim(3.8, 14.2)
    ax.set_aspect(1.0 / math.cos(math.radians(9.0)))
    for s in ax.spines.values():
        s.set_visible(True)
        s.set_edgecolor("#555555")
        s.set_linewidth(0.7)
    ax.set_xticks([4, 8, 12])
    ax.set_yticks([4, 8, 12])
    ax.tick_params(labelsize=6.0, length=1.8, pad=1.0, colors="#333333")
    ax.set_xlabel("°E", fontsize=6.2, labelpad=0.3, color="#333333")
    ax.set_ylabel("°N", fontsize=6.2, labelpad=0.3, color="#333333")
    ax.text(8.6, 8.2, "Nigeria", fontsize=7.6, ha="center", va="center",
            color="#555555", style="italic", zorder=6)
    # title above inset
    fig.text(fx(245.0), fy(175.2), "Location within Nigeria", fontsize=8.8,
             fontweight="bold", va="bottom", ha="left", color="#111111")
    fig.text(fx(245.0), fy(115.8),
             "GAUL 2025 national outline; seven study states shaded.",
             fontsize=5.8, color="#444444", ha="left", va="top")


def draw_terrain_inset(fig, layers):
    from matplotlib.colors import LinearSegmentedColormap, LightSource
    elev = layers["elev"]
    step_y = max(1, elev.shape[0] // 110)
    step_x = max(1, elev.shape[1] // 340)
    z = elev[::step_y, ::step_x]
    ny, nx = z.shape
    xs = np.linspace(X0, X1, nx)
    ys = np.linspace(Y1, Y0, ny)          # image rows: north at top
    XX, YY = np.meshgrid(xs, ys)
    kmx = (XX - X0) * 111.32 * math.cos(math.radians(12.0))
    kmy = (YY - Y0) * 110.6
    z_km = z / 1000.0
    vex = 60.0
    Z = z_km * vex
    cmap = LinearSegmentedColormap.from_list(
        "terrain_pub", ["#d8cba8", "#c9b98c", "#b3a173", "#98946b", "#8a9268"])
    ls = LightSource(azdeg=315, altdeg=40)
    rgb = ls.shade(z, cmap=cmap, vert_exag=0.02, blend_mode="soft")
    ax = fig.add_axes(rect_mm(319.0, 114.0, 95.0, 58.0), projection="3d")
    ax.plot_surface(kmx, kmy, Z, facecolors=rgb, rstride=1, cstride=1,
                    linewidth=0, antialiased=True, shade=False)
    ax.view_init(elev=31, azim=-74)
    ax.set_box_aspect((kmx.max() - kmx.min(), kmy.max() - kmy.min(),
                       (Z.max() - Z.min()) * 1.5))
    ax.set_axis_off()
    ax.patch.set_alpha(0.0)
    fig.text(fx(321.0), fy(175.2), "Terrain (SRTM), oblique view", fontsize=8.8,
             fontweight="bold", va="bottom", ha="left", color="#111111")
    fig.text(fx(321.0), fy(116.4),
             "Elevation 100–1,500 m; vertical exaggeration ×60, illustrative only.\n"
             "Panels A–C use an identical, undistorted hillshade.",
             fontsize=5.8, color="#444444", ha="left", va="top", linespacing=1.25)
    return ax


# ---------------------------------------------------------------- sidebar
def sidebar(fig, stats):
    ax = fig.add_axes(rect_mm(0, 0, PAGE_W, PAGE_H))
    ax.set_xlim(0, PAGE_W)
    ax.set_ylim(0, PAGE_H)
    ax.set_axis_off()
    ax.patch.set_alpha(0.0)
    x = SIDEBAR_X0
    x_right = 412.0

    def heading(y, text):
        ax.text(x, y, text, fontsize=9.3, fontweight="bold", ha="left", va="center",
                color="#111111")

    def rule(y):
        ax.plot([x, x_right], [y, y], color="#b9b9b9", lw=0.55, zorder=5)

    def swatch(x0, y0, w, h, fc, ec="none", lw=0.0, alpha=1.0, z=10):
        ax.add_patch(Rectangle((x0, y0), w, h, facecolor=fc, edgecolor=ec, lw=lw,
                               alpha=alpha, zorder=z))

    # --- land-cover legend (panels A, B) with 2020 and 2025 shares
    heading(275.5, "Land cover (panels A, B)")
    rule(272.9)
    col20, col25 = 353.0, 378.0
    ax.text(col20, 269.2, "2020", fontsize=7.2, ha="right", va="center",
            color="#555555", fontweight="bold")
    ax.text(col25, 269.2, "2025", fontsize=7.2, ha="right", va="center",
            color="#555555", fontweight="bold")
    ax.text(x_right, 269.2, "% of mapped grid", fontsize=6.6, ha="right", va="center",
            color="#555555")
    rows = [(1, "Bare land"), (2, "Vegetation"), (3, "Built-up"), (4, "Water")]
    y = 264.2
    for code, name in rows:
        swatch(x, y - 2.2, 6.4, 4.4, PUB_PALETTE[code])
        ax.text(x + 8.4, y, name, fontsize=8.5, ha="left", va="center")
        share = stats["shares"][code]
        ax.text(col20, y, f"{share['2020']:.1f}", fontsize=8.2, ha="right", va="center",
                color="#222222")
        ax.text(col25, y, f"{share['2025']:.1f}", fontsize=8.2, ha="right", va="center",
                color="#222222")
        y -= 5.5

    # --- change legend (panel C)
    heading(240.5, "Panel C: mapped classification change")
    rule(237.9)
    order = ["stable", "bare_to_veg", "veg_to_bare", "to_built", "water_related", "other"]
    y = 233.3
    for key in order:
        swatch(x, y - 2.0, 6.4, 4.0, CHANGE_COLORS[key], ec="#777777", lw=0.4)
        ax.text(x + 8.4, y, CHANGE_LABELS[key], fontsize=8.0, ha="left", va="center")
        share = stats["change_shares"][key]
        ax.text(x_right, y, f"{share:.1f} %", fontsize=7.8, ha="right", va="center",
                color="#222222")
        y -= 5.15

    # --- geographic features
    heading(201.5, "Geographic features (not LULC classes)")
    rule(198.9)
    y = 194.2
    ax.plot([x, x + 6.6], [y, y], color="#2a2a2a", lw=0.8)
    ax.text(x + 8.4, y, "State boundary", fontsize=8.0, va="center")
    y -= 5.0
    ax.plot([x + 0.2, x + 6.4], [y, y], color="#4f6470", lw=1.9)
    ax.text(x + 8.4, y, "Major channel  (\u2265 100 m\u00b3 s\u207b\u00b9)", fontsize=8.0, va="center")
    y -= 5.0
    ax.plot([x + 0.2, x + 6.4], [y, y], color="#8f9aa1", lw=0.9)
    ax.text(x + 8.4, y, "Minor channel  (< 100 m\u00b3 s\u207b\u00b9)", fontsize=8.0, va="center")

    # --- notes block
    note_y = 108.0
    ax.text(x, note_y, "Map notes", fontsize=8.8, fontweight="bold", va="center")
    notes = [
        "Projection: geographic coordinates, WGS 84 (EPSG:4326); north up.",
        "E–W distances are drawn at true cos(12° N) scale; the 100 km scale bar",
        "applies at the study-area centre for panels A–C.",
        "Panels A and B share identical extent, scale, projection and rendering.",
        "Legend shares are counts of the mapped display grid, not design-based",
        "area estimates (reference-based areas and CIs are in Fig. 5).",
    ]
    yy = note_y - 4.9
    for line in notes:
        ax.text(x, yy, line, fontsize=6.7, va="center", color="#222222")
        yy -= 3.15

    # --- source / attribution
    src_y = 82.6
    ax.text(x, src_y, "Sources", fontsize=8.8, fontweight="bold", va="center")
    lines = [
        "Classification: Random Forest (100 trees), Phase 03 seven-class model",
        "collapsed to four classes (Phase 04); features unchanged.",
        "Imagery: Sentinel-2 L2A SR seasonal median composites, Cloud Score+ ≥ 0.60,",
        "wet (Jun–Oct) and dry (Nov–Feb) windows 2020 and 2025.",
        "Terrain: SRTM v3 (USGS/SRTMGL1_003). Channels: HydroRIVERS (WWF/HydroSHEDS;",
        "mapped hydrography, not observed flow). Boundaries: FAO GAUL 2025 level 1.",
    ]
    yy = src_y - 4.9
    for line in lines:
        ax.text(x, yy, line, fontsize=6.7, va="center", color="#222222")
        yy -= 3.05

    # --- caution box
    box_y0, box_h = 29.5, 26.5
    ax.add_patch(FancyBboxPatch((x, box_y0), x_right - x, box_h,
                                boxstyle="round,pad=0,rounding_size=1.6",
                                facecolor="#fbf3e6", edgecolor="#c79a52", lw=0.8, zorder=3))
    ax.text(x + 3.0, box_y0 + box_h - 4.2, "Interpretation caution", fontsize=8.5,
            fontweight="bold", color="#6b4a12", va="center", zorder=4)
    caution = [
        "Panel C shows where the 2020 and 2025 RF maps differ; it is not a validated",
        "transition map. Independent-reference accuracy is 73.4 % (2020) and 55.6 %",
        "(2025). The bare/vegetation boundary is the dominant error and the main source",
        "of disagreement with Dynamic World and ESA WorldCover, and no class-area",
        "change is resolvable at 95 % (Fig. 5). Panel C is not evidence of",
        "desertification, vegetation recovery or any independently verified change.",
    ]
    yy = box_y0 + box_h - 8.3
    for line in caution:
        ax.text(x + 3.0, yy, line, fontsize=6.5, va="center", color="#3a2c12", zorder=4)
        yy -= 2.95

    return ax


def caption(fig, stats):
    ax = fig.add_axes(rect_mm(0, 0, PAGE_W, PAGE_H))
    ax.set_xlim(0, PAGE_W)
    ax.set_ylim(0, PAGE_H)
    ax.set_axis_off()
    ax.patch.set_alpha(0.0)
    ax.plot([6.0, 414.0], [CAPTION_TOP + 0.8, CAPTION_TOP + 0.8], color="#999999", lw=0.6)
    cap = (
        "Figure 1. Four-class land cover of the northern Nigerian Sahelian–Sudanian study area in 2020 (A) and 2025 (B) from the "
        "Random Forest product, and mapped classification change between the two dates (C). Panels A and B use identical extent, scale, "
        "projection and rendering; the restrained hillshade is a terrain backdrop and does not modify the class assignment. Panel C "
        "maps where the two classification outputs differ (stable cells in grey); it is a map difference, not an independently verified "
        "land-cover transition, and the mapped bare→vegetation and vegetation→bare shares must not be read as vegetation recovery or "
        "loss. Independent visual-reference accuracy of the RF map is 73.4 % (2020; κ = 0.476, n = 425) and 55.6 % (2025; κ = 0.173, "
        "n = 413), with the bare/vegetation boundary the dominant confusion; no class-area change between 2020 and 2025 is resolvable "
        "at the 95 % level (Fig. 5). Legend shares are counts of the mapped display grid (not design-based area estimates)."
    )
    wrapped = textwrap.wrap(cap, width=262)
    yy = CAPTION_TOP - 2.4
    for line in wrapped:
        ax.text(6.0, yy, line, fontsize=7.3, va="top", ha="left", color="#111111")
        yy -= 4.25


def main():
    layers = load_layers()
    c20 = np.load(P4_DATA / "class_2020.npy")
    c25 = np.load(P4_DATA / "class_2025.npy")
    mask = states_mask(c20.shape)
    cats = change_categories(c20, c25)

    n = int(mask.sum())
    shares = {}
    for code in (1, 2, 3, 4):
        shares[code] = {
            "2020": 100.0 * float((c20[mask] == code).mean()),
            "2025": 100.0 * float((c25[mask] == code).mean()),
        }
    order = ["stable", "bare_to_veg", "veg_to_bare", "to_built", "water_related", "other"]
    change_shares = {k: 100.0 * float((cats[mask] == i).mean()) for i, k in enumerate(order)}
    stats = {
        "query": "61_main_lulc_map",
        "grid_shape": list(c20.shape),
        "valid_pixels": n,
        "shares": shares,
        "change_shares": change_shares,
        "note": ("Panel C categories are map differences on the Phase 04 display grid; "
                 "shares are fractions of valid state display pixels, not design-based areas."),
    }
    save_json(DATA / "_main_map_stats.json", stats)
    print("shares 2020:", {k: round(v["2020"], 2) for k, v in shares.items()})
    print("shares 2025:", {k: round(v["2025"], 2) for k, v in shares.items()})
    print("change:", {k: round(v, 2) for k, v in change_shares.items()})

    fig = plt.figure(figsize=(PAGE_W / 25.4, PAGE_H / 25.4), dpi=DPI)

    # ---- header
    fig.text(fx(6.0), fy(291.6),
             "Four-class land cover and mapped classification change, northern Nigeria, 2020–2025",
             fontsize=16.0, fontweight="bold", ha="left", va="center", color="#111111")
    fig.text(fx(6.0), fy(284.8),
             "Random Forest classification of Sentinel-2 seasonal composites  ·  seven Sahelian–Sudanian states  ·  "
             "panels A–C share extent, scale and projection",
             fontsize=8.9, ha="left", va="center", color="#333333")

    # ---- panels A, B
    for (letter, title, cls, ybot) in (
            ("A", "Land cover 2020", c20, A_BOT),
            ("B", "Land cover 2025", c25, B_BOT)):
        ax = fig.add_axes(rect_mm(MAP_X0, ybot, MAP_W, MAP_H))
        setup_map_axes(ax)
        rgb = panel_rgb(cls, layers, mask, strength=0.24)
        ax.imshow(rgb, extent=EXTENT, origin="upper", interpolation="nearest", zorder=1)
        draw_states(ax)
        panel_badge(ax, letter, title)
        draw_state_labels(ax, fontsize=8.0)
        if letter == "A":
            north_arrow(ax)
            scale_bar(ax)

    # ---- panel C
    ax = fig.add_axes(rect_mm(MAP_X0, C_BOT, MAP_W, MAP_H))
    setup_map_axes(ax)
    rgb = composite_categories(cats, layers, mask, strength=0.24)
    ax.imshow(rgb, extent=EXTENT, origin="upper", interpolation="nearest", zorder=1)
    draw_states(ax)
    panel_badge(ax, "C", "Mapped classification change, 2020 \u2192 2025 (map difference only)")

    # ---- sidebar (legend, insets, notes) and caption
    sidebar(fig, stats)
    draw_nigeria_inset(fig, layers)
    draw_terrain_inset(fig, layers)
    caption(fig, stats)

    out_png = FIGS / "fig_main_lulc_2020_2025.png"
    out_pdf = FIGS / "fig_main_lulc_2020_2025.pdf"
    fig.savefig(out_png, dpi=DPI)
    fig.savefig(out_pdf, dpi=DPI)
    plt.close(fig)
    print("wrote", out_png, out_pdf)


if __name__ == "__main__":
    main()
