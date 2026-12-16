"""
Phase 03 - query 22: surface water, kept separate from the land-cover classes.

Phase 02 established that the median composite cannot carry water: at fixed
WorldCover water pixels, NDVI drifted from -0.19 to +0.35 across years while
every land class moved by <= 0.07. A median suppresses anything that is only
intermittently wet, and the suppression worsens as sampling depth grows.

So water is derived here by a frequency rule on the MASKED collection:
    w_t     = MNDWI(scene) > 0          (1 where that clear scene is water)
    wcount  = sum(w_t)                  # clear observations that were water
    clear   = count(any clear band)     # clear observations at all

Products per window:
    water_any         wcount >= 1                (ever wet during the window)
    water_persistent  wcount >= 0.5 * clear      (wet in most clear observations)
    mean_water_obs    mean water-observation count per pixel

Plus a JRC Global Surface Water baseline (occurrence >= 75 %) which is
independent of Sentinel-2 and only valid to 2021 - used as a reference, never
as the study-year observation.

Cost control: staged payloads (<= 5 aggregations per request, see _ee_batch),
one window per run step, saved incrementally and resumable.
Pilot mode: `python 22_water_extent.py wet2020`.
"""

import json
import sys
import time
from pathlib import Path

import ee

from _ee_batch import batched

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
OUT = DATA / "_water_extent.json"

PROJECT = "dazzling-sector-517617-i1"
STATE_NAMES = ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]
BBOX = [3.4711, 10.0222, 14.6781, 13.9010]

WINDOWS = {}
for y in range(2020, 2026):
    WINDOWS[f"wet{y}"] = (f"{y}-06-01", f"{y}-10-01")
    WINDOWS[f"dry{y}"] = (f"{y}-11-01", f"{y + 1}-03-01")
WINDOW_ORDER = [f"{s}{y}" for y in range(2020, 2026) for s in ("wet", "dry")]

METHOD = {
    "rule": "MNDWI = (B3-B11)/(B3+B11) > 0 on Cloud Score+ masked scenes",
    "water_any": "at least one clear observation classified as water",
    "water_persistent": "water in at least 50% of clear observations, with >= 3 clear observations",
    "reference": "JRC/GSW1_4/GlobalSurfaceWater occurrence >= 75 (valid to 2021)",
    "scale_m": 1000,
    "payload_version": 2,
}

ee.Initialize(project=PROJECT)
bbox = ee.Geometry.Rectangle(BBOX, None, False)
states = (
    ee.FeatureCollection("FAO/GAUL/2025/level1")
    .filter(ee.Filter.eq("ISO3_CODE", "NGA"))
    .filter(ee.Filter.inList("GAUL1_NAME", STATE_NAMES))
)
union = states.geometry()
STATE_GEOMS = {s: states.filter(ee.Filter.eq("GAUL1_NAME", s)).first().geometry()
               for s in STATE_NAMES}

s2 = ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
cs = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")

results = {"query": "22_water_extent", "method": METHOD, "windows": {}, "jrc_reference": None,
           "_call_log": []}
if OUT.exists():
    with open(OUT, encoding="utf-8") as fh:
        prev = json.load(fh)
    if prev.get("method") == METHOD:
        results = prev
        results.setdefault("_call_log", [])

CS_THRESHOLD = 0.60


def save():
    results["windows"] = {k: results["windows"][k] for k in WINDOW_ORDER if k in results["windows"]}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, default=str)


def add_cs(img):
    idx = img.get("system:index")
    return img.addBands(
        ee.Image(cs.filter(ee.Filter.eq("system:index", idx)).first()).select(["cs_cdf"])
    )


def mask_cs(img):
    return img.updateMask(img.select("cs_cdf").gte(CS_THRESHOLD))


def water_counts(start, end):
    """(clear_count, water_count) images for one window."""
    cs_ids = cs.filterDate(start, end).filterBounds(bbox).aggregate_array("system:index")
    col = (
        s2.filterDate(start, end).filterBounds(bbox)
        .filter(ee.Filter.inList("system:index", cs_ids))
        .map(add_cs).map(mask_cs)
    )
    clear = col.select("B8").count().rename("clear")
    water = (
        col.map(lambda i: i.normalizedDifference(["B3", "B11"]).gt(0).rename("w"))
        .sum()
        .rename("wcount")
    )
    return col, clear, water


def run_window(w):
    start, end = WINDOWS[w]
    t0 = time.time()
    print(f"\n[{w}] {start} -> {end}", flush=True)

    col, clear, wcount = water_counts(start, end)
    any_water = wcount.gte(1).rename("wcount")
    persistent = (
        wcount.gte(clear.multiply(0.5)).And(clear.gte(3)).rename("wcount")
    )

    val = batched({
        "scenes_cs": col.size(),
        "mean_clear_obs": clear.reduceRegion(
            ee.Reducer.mean(), union, METHOD["scale_m"], maxPixels=1e9, tileScale=8).get("clear"),
        "mean_water_obs": wcount.reduceRegion(
            ee.Reducer.mean(), union, METHOD["scale_m"], maxPixels=1e9, tileScale=8).get("wcount"),
        "frac_any_water": any_water.reduceRegion(
            ee.Reducer.mean(), union, METHOD["scale_m"], maxPixels=1e9, tileScale=8).get("wcount"),
        "frac_persistent_water": persistent.reduceRegion(
            ee.Reducer.mean(), union, METHOD["scale_m"], maxPixels=1e9, tileScale=8).get("wcount"),
    }, size=5)

    per_state = {}
    names = list(STATE_GEOMS)
    for i in range(0, len(names), 4):
        per_state.update(batched({
            s: any_water.reduceRegion(
                ee.Reducer.mean(), STATE_GEOMS[s], METHOD["scale_m"],
                maxPixels=1e9, tileScale=8).get("wcount")
            for s in names[i:i + 4]
        }, size=4))
    val["by_state_frac_any"] = per_state

    val["start"], val["end"] = start, end
    val["elapsed_s"] = round(time.time() - t0, 1)
    results["windows"][w] = val
    results["_call_log"].append({"window": w, "status": "ok", "elapsed_s": val["elapsed_s"]})
    save()
    print(f"   ok ({val['elapsed_s']} s)  water_any={100 * val['frac_any_water']:.2f}%  "
          f"persistent={100 * val['frac_persistent_water']:.2f}%", flush=True)


def run_reference():
    """JRC GSW 1984-2021 occurrence, at 100 m as an independent reference.

    JRC GSW masks pixels that never had water, so a plain reduceRegion mean is
    a fraction of the *valid* (ever-wet) footprint, not of the study area. The
    area fractions are therefore multiplied by the valid fraction - otherwise
    the raw output reads as "67 % of the study area is permanent water".
    """
    occ = ee.Image("JRC/GSW1_4/GlobalSurfaceWater").select("occurrence")
    vals = batched({
        "frac_occ_ge75": occ.gte(75).reduceRegion(
            ee.Reducer.mean(), union, 100, maxPixels=1e9, tileScale=8).get("occurrence"),
        "frac_occ_ge50": occ.gte(50).reduceRegion(
            ee.Reducer.mean(), union, 100, maxPixels=1e9, tileScale=8).get("occurrence"),
        "frac_occ_valid": occ.mask().reduceRegion(
            ee.Reducer.mean(), union, 100, maxPixels=1e9, tileScale=8).get("occurrence"),
    }, size=3)
    valid = vals["frac_occ_valid"] or 0.0
    vals["frac_area_occ_ge75"] = vals["frac_occ_ge75"] * valid
    vals["frac_area_occ_ge50"] = vals["frac_occ_ge50"] * valid
    vals["note"] = ("JRC GSW reference, epoch 1984-2021; valid only where water was ever "
                    "observed (%.2f %% of the study area); not a study-year observation"
                    % (100 * valid))
    results["jrc_reference"] = vals
    save()
    print("JRC reference:", {k: (round(v, 6) if isinstance(v, float) else v)
                             for k, v in vals.items()}, flush=True)


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else None
    if which and which not in WINDOWS:
        raise SystemExit(f"unknown window {which}; choose from {WINDOW_ORDER}")
    if not results.get("jrc_reference") or "frac_area_occ_ge75" not in (results.get("jrc_reference") or {}):
        run_reference()
    todo = [which] if which else [w for w in WINDOW_ORDER if w not in results["windows"]]
    if not todo:
        print("nothing to do - all windows present")
        return
    for w in todo:
        try:
            run_window(w)
        except Exception as exc:  # noqa: BLE001
            msg = str(exc)[:400]
            print(f"   FAILED {w}: {msg}", flush=True)
            results["_call_log"].append({"window": w, "status": "failed", "error": msg})
            save()
    print("\ndone")


if __name__ == "__main__":
    main()
