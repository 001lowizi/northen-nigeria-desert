"""
Feasibility query 02 (v5, resumable) - Optical imagery availability (metadata only).

Purpose
-------
Establish, for the seven-state study area, 2020-2025 availability of
Sentinel-2 SR Harmonized, Landsat 8/9 Collection 2 L2 and MODIS MOD13Q1,
plus Sentinel-2 scene-cloud statistics and a month-of-year profile.

Version history
--------------
v1 (one giant getInfo)       -> "User memory limit exceeded"
v2 (per-question getInfo,
    year-by-year filters)    -> never returned (>15 min); killed
v3 (single-pass histograms,
    dissolved state polygon) -> >31 min on first question; killed.
    The dissolved 7-state polygon has many vertices; filterBounds against it
    is expensive for tens of thousands of Sentinel-2 scenes. v4+ uses the
    study-area BOUNDING BOX - cheap, adequate for an availability count.
    Counts are approximate upper bounds (box corners lie outside the states).
v4 (bbox, 4 questions)       -> Q1-Q2 ok, Q3 (.map + aggregate_histogram)
    cancelled by server restart; Q2 lost to a save-ordering bug (ask()
    flushed the JSON before the caller's assignment landed).
v5 (this version)            -> RESUMABLE: existing keys in the output JSON
    are skipped, so a crashed run costs nothing. ask(key, ...) assigns and
    saves atomically. Q3 rewritten as 12 cheap calendarRange+size() filters
    per year (the proven Q1 pattern) instead of .map + aggregate_histogram.

Earth Engine operations (all metadata, no pixels read)
------------------------------------------------------
- ee.Geometry.Rectangle([3.471, 10.022, 14.678, 13.901])  (from query 01)
- per collection: filterBounds + filterDate + size() per year
- S2 cloud: aggregate_mean("CLOUDY_PIXEL_PERCENTAGE") + lt(20)/lt(40) sizes
- S2 month profile: per year, 12 x (filterBounds + filterDate +
  ee.Filter.calendarRange(m, m, "month") + size()), one getInfo per year
- getInfo() x N, one small question each; results SAVED AFTER EACH call.

Rules honoured: no downloads, no exports, no pixel reads, no raster
reductions, no repeated exploratory queries.
"""

import json
from pathlib import Path

import ee

PROJECT = "dazzling-sector-517617-i1"
YEARS = [2020, 2021, 2022, 2023, 2024, 2025]
HERE = Path(__file__).resolve().parent
OUT = HERE / "_availability_optical.json"
SPEC = HERE / "_study_area_spec.json"

# Study-area bounding box from query 01: [minLon, minLat, maxLon, maxLat]
BBOX = [3.471, 10.022, 14.678, 13.901]

ee.Initialize(project=PROJECT)
region = ee.Geometry.Rectangle(BBOX, None, False)

# Resume: keep anything a previous run already persisted.
if OUT.exists():
    with open(OUT, encoding="utf-8") as fh:
        results = json.load(fh)
else:
    results = {}
results.setdefault(
    "study_area", json.load(open(SPEC, encoding="utf-8"))["states"]
)
results["spatial_filter"] = f"bounding box {BBOX} (approximate; upper-bound counts)"
call_log = results.get("_call_log", [])


def ask(key, label, obj):
    """One small getInfo; assign THEN save atomically; skip if already saved."""
    if results.get(key) is not None:
        print(f"  skip : {label} (already in {OUT.name})", flush=True)
        return results[key]
    try:
        val = obj.getInfo()
        call_log.append({"label": label, "status": "ok"})
        print(f"  ok   : {label}", flush=True)
    except Exception as exc:  # noqa: BLE001
        val = None
        call_log.append({"label": label, "status": "failed", "error": str(exc)[:200]})
        print(f"  FAIL : {label} -> {str(exc)[:140]}", flush=True)
    results[key] = val
    results["_call_log"] = call_log
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, default=str)
    return val


def annual_sizes(col):
    counts = {}
    for y in YEARS:
        start = ee.Date.fromYMD(y, 1, 1)
        counts[str(y)] = (
            ee.ImageCollection(col).filterBounds(region)
            .filterDate(start, start.advance(1, "year")).size()
        )
    return ee.Dictionary(counts)


# ---------------------------------------------------- 1) Sentinel-2 annual counts
print("Question 1/6: Sentinel-2 annual counts", flush=True)
ask("s2_annual", "S2 annual counts 2020-2025",
    annual_sizes("COPERNICUS/S2_SR_HARMONIZED"))

# ------------------------------------------- 2) Sentinel-2 cloud statistics/year
print("Question 2/6: Sentinel-2 cloud statistics", flush=True)
s2_cloud = {}
for y in YEARS:
    col_y = (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
             .filterBounds(region).filterDate(f"{y}-01-01", f"{y + 1}-01-01"))
    s2_cloud[str(y)] = ee.Dictionary({
        "mean_scene_cloud_pct": col_y.aggregate_mean("CLOUDY_PIXEL_PERCENTAGE"),
        "n_cloud_lt_20": col_y.filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 20)).size(),
        "n_cloud_lt_40": col_y.filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 40)).size(),
    })
ask("s2_cloud", "S2 mean/cloud<20/cloud<40 per year", ee.Dictionary(s2_cloud))

# ------------------------------- 3) Sentinel-2 month-of-year profile (per year)
# v5: 12 calendarRange+size() filters per year, one getInfo per year.
# Replaces v4's .map(set month) + aggregate_histogram, which stalled twice.
print("Question 3/6: Sentinel-2 month profile (12 size() filters x 6 years)",
      flush=True)
s2_month = results.get("s2_month_profile") or {}
for y in YEARS:
    col_y = (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
             .filterBounds(region).filterDate(f"{y}-01-01", f"{y + 1}-01-01"))
    months = {
        f"{m:02d}": col_y.filter(ee.Filter.calendarRange(m, m, "month")).size()
        for m in range(1, 13)
    }
    got = ask(f"s2_month_{y}", f"S2 month sizes {y}", ee.Dictionary(months))
    if got:
        s2_month[str(y)] = got
results["s2_month_profile"] = s2_month
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(results, fh, indent=2, default=str)

# ------------------------------------- 4) Landsat 8/9 + MOD13Q1 annual counts
print("Question 4/6: Landsat 8 annual counts", flush=True)
ask("landsat8_annual", "L8 annual counts 2020-2025",
    annual_sizes("LANDSAT/LC08/C02/T1_L2"))
print("Question 5/6: Landsat 9 annual counts", flush=True)
ask("landsat9_annual", "L9 annual counts 2020-2025",
    annual_sizes("LANDSAT/LC09/C02/T1_L2"))
print("Question 6/6: MOD13Q1 annual counts", flush=True)
ask("modis13q1_annual", "MOD13Q1 annual counts 2020-2025",
    annual_sizes("MODIS/061/MOD13Q1"))

# ------------------------------------------------------------- client-side report
print()
print("=" * 82)
print("OPTICAL IMAGE AVAILABILITY (bounding-box filter, approximate upper bounds)")
print("=" * 82)
s2a = results.get("s2_annual") or {}
cld = results.get("s2_cloud") or {}
l8 = results.get("landsat8_annual") or {}
l9 = results.get("landsat9_annual") or {}
md = results.get("modis13q1_annual") or {}

hdr = (f"{'year':>6} {'S2 total':>9} {'S2<20%':>8} {'S2<40%':>8} "
       f"{'S2 meanCld':>11} {'L8':>6} {'L9':>6} {'MOD13Q1':>9}")
print(hdr)
print("-" * len(hdr))
for y in YEARS:
    s = s2a.get(str(y))
    c = cld.get(str(y)) or {}
    mc = c.get("mean_scene_cloud_pct") or 0.0
    print(f"{y:>6} {str(s):>9} {str(c.get('n_cloud_lt_20')):>8} "
          f"{str(c.get('n_cloud_lt_40')):>8} {mc:>11.1f} "
          f"{str(l8.get(str(y))):>6} {str(l9.get(str(y))):>6} {str(md.get(str(y))):>9}")

hist = {}
for y_key, months in (results.get("s2_month_profile") or {}).items():
    for m_key, v in (months or {}).items():
        hist[m_key] = hist.get(m_key, 0) + int(v)
if hist:
    print("\nSentinel-2 month-of-year profile (scenes 2020-2025, summed):")
    mx = max(hist.values())
    for m in range(1, 13):
        v = hist.get(f"{m:02d}", 0)
        print(f"  {m:02d}: {v:>6} {'#' * int(40 * v / mx)}")
    wet = sum(hist.get(f"{m:02d}", 0) for m in [6, 7, 8, 9])
    dry = sum(hist.get(f"{m:02d}", 0) for m in [11, 12, 1, 2, 3])
    trans = sum(hist.get(f"{m:02d}", 0) for m in [4, 5, 10])
    tot = wet + dry + trans
    print("\nDerived seasonal share of Sentinel-2 scenes (client-side):")
    print(f"  Wet season (Jun-Sep)      : {wet:>6} ({100 * wet / tot:.1f}%)")
    print(f"  Dry season (Nov-Mar)      : {dry:>6} ({100 * dry / tot:.1f}%)")
    print(f"  Transition (Apr-May, Oct) : {trans:>6} ({100 * trans / tot:.1f}%)")
    results["_s2_season_shares"] = {"wet": wet, "dry": dry, "transition": trans}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, default=str)

print(f"\nSaved -> {OUT}")
