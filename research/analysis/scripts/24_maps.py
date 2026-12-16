"""
Phase 03 - query 24: publication-quality map figures.

Renders seasonal index composites to PNG thumbnails via Earth Engine's
getThumbURL (no export task, no asset, no egress bucket) at EPSG:4326 so the
images can be laid out in true lon/lat space and overlaid with the GAUL state
outlines fetched in query 23.

The masking/compositing/indices are imported directly from
`20_seasonal_composites.py` - the same code path that produced the numbers, so
a map can never disagree with the table it accompanies.

Figures written to ../figures/ (300 dpi):
    fig_ndvi_wet_maps.png       wet-season NDVI, 6 years
    fig_ndvi_dry_maps.png       dry-season NDVI, 6 years
    fig_bsi_dry_maps.png        dry-season BSI, first vs last year
    fig_ndvi_change_wet.png     wet NDVI 2025 minus 2020 (illustrative)
    fig_mndwi_dry_maps.png      dry-season MNDWI, first vs last year
    fig_valid_obs_maps.png      clear observations per pixel, first vs last year

Thumbnails are cached in ../data/thumbnails/ and are NOT committed (see
.gitignore) - they are regenerable from the scripts.
"""

import importlib.util
import json
import time
import urllib.request
from pathlib import Path

import ee
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize
from matplotlib.patches import Polygon as MplPolygon

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
FIGS = HERE.parent / "figures"
THUMBS = DATA / "thumbnails"
FIGS.mkdir(parents=True, exist_ok=True)
THUMBS.mkdir(parents=True, exist_ok=True)

# import the compositing module by path (file name starts with a digit)
spec = importlib.util.spec_from_file_location("seasonal", HERE / "20_seasonal_composites.py")
seasonal = importlib.util.module_from_spec(spec)
spec.loader.exec_module(seasonal)

ee.Initialize(project="dazzling-sector-517617-i1")
# Turn an indefinite hang into an exception: several whole-area requests have
# stalled without returning either a result or an error, which blocks the run
# forever. With a deadline, the retry logic in thumb() gets a chance to act.
ee.data.setDeadline(300000)   # milliseconds, not seconds
ee.data.setMaxRetries(2)

BBOX = [3.4711, 10.0222, 14.6781, 13.9010]
BBOX_EE = ee.Geometry.Rectangle(BBOX, None, False)
WIDTH_PX = 1100          # per full-width row (1800 exceeds the EE memory limit)
ASPECT = (BBOX[2] - BBOX[0]) / (BBOX[3] - BBOX[1])
MISSING = []             # tile names that failed; written to _maps_status.json
REDUCED = {}             # tile -> width actually used, when it fell back

BOUNDS = json.loads((DATA / "_state_boundaries.geojson").read_text(encoding="utf-8"))


# ------------------------------------------------------------------ geometry
def rings(geom):
    """Return a list of (n,2) coordinate arrays for any GeoJSON geometry."""
    t = geom["type"]
    if t == "Polygon":
        return [np.asarray(geom["coordinates"][0])]
    if t == "MultiPolygon":
        return [np.asarray(poly[0]) for poly in geom["coordinates"]]
    if t == "GeometryCollection":
        out = []
        for g in geom["geometries"]:
            out.extend(rings(g))
        return out
    return []


STATE_RINGS = [
    (f["properties"]["name"], r) for f in BOUNDS["features"] for r in rings(f["geometry"])
]


def centroid(name):
    for f in BOUNDS["features"]:
        if f["properties"]["name"] == name:
            pts = np.vstack(rings(f["geometry"]))
            return pts[:, 0].mean(), pts[:, 1].mean()
    return None


def draw_states(ax, labels=True, color="#4d4d4d", lw=0.55):
    for name, ring in STATE_RINGS:
        ax.add_patch(MplPolygon(ring, closed=True, fill=False, edgecolor=color,
                                linewidth=lw, zorder=3))
    if labels:
        for name in {n for n, _ in STATE_RINGS}:
            c = centroid(name)
            if c:
                ax.text(c[0], c[1], name, fontsize=6.2, ha="center", va="center",
                        color="#1a1a1a", zorder=4,
                        bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.62))


# ------------------------------------------------------------------ thumbnails
def _fetch_thumb(image, vis, path, width):
    """One width, up to four attempts. Returns True on success.

    No .reproject() call: asking for an explicit 250 m grid makes Earth Engine
    evaluate the whole 12-window composite graph at that grid and it runs out of
    memory. Passing `dimensions` lets Earth Engine derive a resolution from the
    output size, which stays inside the limit.

    Retries matter: the thumbnail endpoint returns 502/503 fairly often on these
    long graphs even when the same request later succeeds. A 400 is the hard
    memory ceiling and is not retried at this width - the caller drops to a
    smaller output size instead.
    """
    height = int(round(width / ASPECT))
    for attempt in range(4):
        try:
            url = image.visualize(**vis).getThumbURL({
                "region": BBOX,
                "dimensions": f"{width}x{height}",
                "crs": "EPSG:4326",
                "format": "png",
            })
            # Explicit socket timeout: urllib's default is "wait forever". 300 s
            # is deliberate - these whole-area composites take 2-4 minutes to
            # come back, and a 120 s timeout simply aborted good requests and
            # forced a retry that then had to wait again.
            with urllib.request.urlopen(url, timeout=300) as resp:
                path.write_bytes(resp.read())
            print(f"   thumb {path.stem} @ {width}px: "
                  f"{path.stat().st_size / 1024:.0f} KB", flush=True)
            return True
        except Exception as exc:  # noqa: BLE001
            code = getattr(exc, "code", None)
            body = ""
            if hasattr(exc, "read"):
                try:
                    body = exc.read().decode("utf-8", "replace")[:120].replace("\n", " ")
                except Exception:  # noqa: BLE001
                    body = ""
            print(f"   thumb {path.stem} @ {width}px attempt {attempt + 1} failed: "
                  f"{type(exc).__name__} {code or ''} {body}", flush=True)
            if code == 400:
                return False
            time.sleep(8 * (attempt + 1))
    return False


def thumb(image, vis, name, widths=(WIDTH_PX, 900, 700)):
    """Download a PNG thumbnail for an ee.Image, cached by name.

    Falls back to progressively smaller output sizes. The dry-season BSI tiles
    are the heaviest graphs in the set (a SWIR index on a four-month median) and
    do not render at 1100 px - one returns a hard `User memory limit exceeded`,
    the other times out - but they render at 700 px. Only display size changes,
    never the index, so a fallback tile is still the same measurement.
    """
    path = THUMBS / f"{name}.png"
    if path.exists() and path.stat().st_size > 1000:
        return path
    for width in widths:
        if _fetch_thumb(image, vis, path, width):
            if width != widths[0]:
                REDUCED[name] = width
            return path
    # Do not abort the run: a missing tile is reported as a missing tile in the
    # figure (and listed in the status file), not silently dropped, and the next
    # run re-requests only what is absent because the cache is on disk.
    print(f"   FAILED {name} at every width {widths}", flush=True)
    MISSING.append(name)
    return None


def ndvi_vis():
    pal = ["#7a3b0a", "#b5651d", "#d9b382", "#f2e8c9", "#c9e0a4", "#7cae57", "#356b1f"]
    return {"min": -0.05, "max": 0.72, "palette": pal}


def bsi_vis():
    pal = ["#2b6b4a", "#9fc59a", "#f2f0e6", "#d9b98a", "#a9743d"]
    return {"min": -0.30, "max": 0.42, "palette": pal}


def mndwi_vis():
    pal = ["#f2e8c9", "#d9cdb0", "#9fb6c4", "#4f86a8", "#123f66"]
    return {"min": -0.65, "max": 0.25, "palette": pal}


def diverging_vis(lo, hi):
    return {"min": lo, "max": hi,
            "palette": ["#7b3294", "#c2a5cf", "#f7f7f7", "#a6dba0", "#1b7837"]}


# ------------------------------------------------------------------ panels
def palette_cmap(palette):
    return LinearSegmentedColormap.from_list("custom", palette)


def panel_grid(items, title, path, ncols=None, panel_h=2.5, fig_title=None, cbar=None):
    """items = [(label, png_path), ...] laid out left-to-right."""
    n = len(items)
    ncols = ncols or n
    nrows = int(np.ceil(n / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(3.15 * ncols, panel_h * nrows + 0.85))
    axes = np.atleast_1d(axes).ravel()
    for ax in axes[n:]:
        ax.axis("off")
    for ax, (label, png) in zip(axes, items):
        if png is None:
            ax.text(0.5, 0.5, "tile not rendered\n(see _maps_status.json)",
                    ha="center", va="center", transform=ax.transAxes,
                    fontsize=7.5, color="#888888")
            ax.set_title(label, fontsize=9, pad=3)
            ax.set_xticks([])
            ax.set_yticks([])
            continue
        img = plt.imread(png)
        ax.imshow(img, extent=[BBOX[0], BBOX[2], BBOX[1], BBOX[3]],
                  origin="upper", interpolation="bilinear", zorder=1)
        draw_states(ax, labels=(n <= 4))
        ax.set_xlim(BBOX[0], BBOX[2])
        ax.set_ylim(BBOX[1], BBOX[3])
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(label, fontsize=9, pad=3)
        for s in ax.spines.values():
            s.set_linewidth(0.6)
            s.set_edgecolor("#666666")
    if fig_title:
        fig.suptitle(fig_title, fontsize=11.5)
    fig.tight_layout(rect=[0, 0, 1, 0.965 if fig_title else 1])
    if cbar:
        vis, label = cbar
        sm = ScalarMappable(norm=Normalize(vis["min"], vis["max"]),
                            cmap=palette_cmap(vis["palette"]))
        cb = fig.colorbar(sm, ax=list(axes[:n]), orientation="horizontal",
                          fraction=0.030, pad=0.025, aspect=55)
        cb.set_label(label, fontsize=8.5)
        cb.ax.tick_params(labelsize=7.5)
    fig.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"   -> {path.name}", flush=True)


def add_colorbar(fig, vis, label, cmap):
    from matplotlib.cm import ScalarMappable
    from matplotlib.colors import Normalize
    sm = ScalarMappable(norm=Normalize(vis["min"], vis["max"]), cmap=cmap)
    cbar = fig.colorbar(sm, ax=fig.axes, orientation="horizontal",
                        fraction=0.028, pad=0.02, aspect=45)
    cbar.set_label(label, fontsize=8.5)
    cbar.ax.tick_params(labelsize=7.5)


# ------------------------------------------------------------------ main
def main():
    print("building composite graphs", flush=True)
    ndvi, bsi, mndwi, obs = {}, {}, {}, {}
    for w in seasonal.WINDOW_ORDER:
        start, end = seasonal.WINDOWS[w]
        col = seasonal.window_collection(start, end)
        med = col.select(seasonal.BANDS).median()
        idx = seasonal.index_stack(med)
        ndvi[w] = idx.select("NDVI")
        bsi[w] = idx.select("BSI")
        mndwi[w] = idx.select("MNDWI")
        obs[w] = col.select("B8").count()

    figs = {}

    # 1-2. NDVI, wet and dry
    for season in ("wet", "dry"):
        items = [(f"{season.capitalize()} {y}",
                  thumb(ndvi[f"{season}{y}"], ndvi_vis(), f"ndvi_{season}{y}"))
                 for y in range(2020, 2026)]
        p = FIGS / f"fig_ndvi_{season}_maps.png"
        panel_grid(items, season, p, ncols=3, panel_h=2.3,
                   fig_title=f"Seasonal median NDVI, {season} seasons 2020-2025 "
                             f"(Cloud Score+ $\\geq$ 0.60, wet = Jun-Sep, dry = Nov-Feb)")
        figs[p.name] = p

    # 3. dry BSI first vs last
    items = [(f"Dry {y}", thumb(bsi[f"dry{y}"], bsi_vis(), f"bsi_dry{y}"))
             for y in (2020, 2025)]
    p = FIGS / "fig_bsi_dry_maps.png"
    panel_grid(items, "BSI", p, ncols=2, panel_h=3.0,
               fig_title="Dry-season Bare Soil Index: 2020/21 vs 2025/26",
               cbar=(bsi_vis(), "BSI"))
    figs[p.name] = p

    # 4. dry MNDWI first vs last
    items = [(f"Dry {y}", thumb(mndwi[f"dry{y}"], mndwi_vis(), f"mndwi_dry{y}"))
             for y in (2020, 2025)]
    p = FIGS / "fig_mndwi_dry_maps.png"
    panel_grid(items, "MNDWI", p, ncols=2, panel_h=3.0,
               fig_title="Dry-season MNDWI: 2020/21 vs 2025/26 (surface water indicator)",
               cbar=(mndwi_vis(), "MNDWI"))
    figs[p.name] = p

    # 5. NDVI change, wet 2025 - wet 2020
    print("change maps", flush=True)
    vis = diverging_vis(-0.18, 0.18)
    chg = (seasonal.index_stack(seasonal.window_collection(*seasonal.WINDOWS["wet2025"])
                                .select(seasonal.BANDS).median()).select("NDVI")
           .subtract(seasonal.index_stack(
               seasonal.window_collection(*seasonal.WINDOWS["wet2020"])
               .select(seasonal.BANDS).median()).select("NDVI")))
    items = [("Wet 2025 minus wet 2020", thumb(chg, vis, "ndvi_change_wet_2020_2025"))]
    p = FIGS / "fig_ndvi_change_wet.png"
    panel_grid(items, "NDVI change", p, ncols=1, panel_h=3.4,
               fig_title="Wet-season NDVI difference 2025 minus 2020 "
                         "(illustrative: includes rainfall and compositing effects)",
               cbar=(vis, "NDVI difference"))
    figs[p.name] = p

    # 6. observation depth first vs last
    OBS_VIS = {"min": 0, "max": 45,
               "palette": ["#f7f7f7", "#c9d8b6", "#7fb069", "#2f6b3f", "#123b22"]}
    items = [(f"Wet {y}: clear obs/pixel",
              thumb(obs[f"wet{y}"], OBS_VIS, f"obs_wet{y}")) for y in (2020, 2025)]
    p = FIGS / "fig_valid_obs_maps.png"
    panel_grid(items, "obs", p, ncols=2, panel_h=3.0,
               fig_title="Cloud Score+ clear observations per pixel, wet 2020 vs wet 2025",
               cbar=(OBS_VIS, "clear observations per pixel"))
    figs[p.name] = p

    (DATA / "_figure_index.json").write_text(
        json.dumps({k: str(v.relative_to(FIGS.parent.parent)) for k, v in figs.items()},
                   indent=2), encoding="utf-8")
    # Measure the tiles rather than trusting this run's log: a tile cached from
    # an earlier run never passes through the fallback, and the status file has
    # to describe what is actually on disk. Classification tiles are excluded -
    # they are rendered by query 28 at their own sub-region sizes, so WIDTH_PX
    # is not their reference width.
    try:
        from PIL import Image
        reduced = {p.stem: Image.open(p).size[0] for p in sorted(THUMBS.glob("*.png"))
                   if not p.stem.startswith("lulc_")
                   and Image.open(p).size[0] < WIDTH_PX - 5}
    except Exception:  # noqa: BLE001
        reduced = REDUCED
    (DATA / "_maps_status.json").write_text(json.dumps({
        "missing_tiles": sorted(set(MISSING)),
        "reduced_resolution": reduced,
        "note": ("Tiles that could not be rendered within the Earth Engine memory "
                 "and timeout limits. A missing tile appears as an annotated blank "
                 "panel in its figure; nothing is silently dropped. Re-running the "
                 "script requests only the absent tiles. Tiles listed under "
                 "reduced_resolution were rendered at a smaller output size than "
                 "the rest; only display size differs, not the measurement.")
    }, indent=2), encoding="utf-8")
    print("thumbnails:", len(list(THUMBS.glob('*.png'))),
          "missing:", sorted(set(MISSING)), flush=True)


if __name__ == "__main__":
    main()
