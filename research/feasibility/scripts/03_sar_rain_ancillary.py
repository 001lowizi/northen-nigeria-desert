"""
Feasibility query 03 - SAR, rainfall and ancillary dataset checks.

Purpose
-------
For the verified 7-state study area (FAO GAUL 2025 level 1):
  * Sentinel-1 GRD annual availability 2020-2025, month-of-year profile,
    orbit directions and instrument modes present (metadata only)
  * CHIRPS daily rainfall temporal extent + per-year image counts
  * Cheap existence / extent probes for supporting datasets:
      - ESA WorldCover v200 (epoch year)
      - JRC Global Surface Water 1.4 (temporal extent of the dataset)
      - GHSL built surface + population (epoch years)
      - NASADEM elevation (single asset check)
      - MODIS MOD11A2 land surface temperature (annual counts)
  None of these reads pixel values: only collection/asset metadata.

Earth Engine operations
-----------------------
- GAUL 2025 7-state dissolve (as in script 02)
- COPERNICUS/S1_GRD: filterBounds + filterDate + size() per year; one
  aggregate_histogram("month") pass; distinct() on orbit properties
- UCSB-CHG/CHIRPS/DAILY: size() per year, date range via sort/first/last
- 5x small metadata probes (system:time_start / system:id / properties)
- getInfo() x ~12, one small question each (same split as script 02, because
  a combined call exceeded EE's user memory limit)

Rules honoured: no downloads, no exports, no pixel reads, no reductions over
raster data, no repeated exploratory queries.
"""

import json
from pathlib import Path

import ee

HERE = Path(__file__).resolve().parent

PROJECT = "dazzling-sector-517617-i1"
STATE_NAMES = ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]
YEARS = [2020, 2021, 2022, 2023, 2024, 2025]

ee.Initialize(project=PROJECT)

states = (
    ee.FeatureCollection("FAO/GAUL/2025/level1")
    .filter(ee.Filter.eq("ISO3_CODE", "NGA"))
    .filter(ee.Filter.inList("GAUL1_NAME", STATE_NAMES))
)
region = states.geometry()

call_log = []
results = {}


def ask(label, obj):
    """One small getInfo; failures are recorded, not fatal."""
    try:
        val = obj.getInfo()
        call_log.append({"label": label, "status": "ok"})
        print(f"  ok   : {label}")
        return val
    except Exception as exc:  # noqa: BLE001
        call_log.append({"label": label, "status": "failed", "error": str(exc)[:200]})
        print(f"  FAIL : {label} -> {str(exc)[:120]}")
        return None


def annual_counts(col, years=YEARS, extra=None):
    counts = {}
    for y in years:
        start = ee.Date.fromYMD(y, 1, 1)
        c = ee.ImageCollection(col).filterBounds(region).filterDate(
            start, start.advance(1, "year")
        )
        if extra is not None:
            c = c.filter(extra)
        counts[str(y)] = c.size()
    return ee.Dictionary(counts)


# ---------------------------------------------------- 1) Sentinel-1 GRD
print("Sentinel-1 questions:")
s1 = ee.ImageCollection("COPERNICUS/S1_GRD").filterBounds(region)
s1_month = s1.filterDate("2020-01-01", "2026-01-01").map(
    lambda img: img.set("month", ee.Date(img.get("system:time_start")).get("month"))
)
results["COPERNICUS/S1_GRD"] = {
    "annual_by_year": ask("S1 GRD annual counts 2020-2025",
                          annual_counts("COPERNICUS/S1_GRD")),
    "month_profile": ask("S1 GRD month-of-year histogram 2020-2025",
                         s1_month.aggregate_histogram("month")),
    "orbit_directions": ask("S1 GRD orbit_direction distinct",
                            s1.aggregate_array("orbit_properties_pass").distinct()),
    "instruments": ask("S1 GRD instrument_mode distinct",
                       s1.aggregate_array("instrument_mode").distinct()),
    "transmitter_receiver": ask("S1 GRD transmitter_receiver_polarisation distinct",
                                s1.aggregate_array(
                                    "transmitter_receiver_polarisation"
                                ).distinct()),
}

# ------------------------------------------------------------ 2) CHIRPS daily
print("CHIRPS questions:")
chirps = ee.ImageCollection("UCSB-CHG/CHIRPS/DAILY")
chirps_sorted = chirps.filterBounds(region).sort("system:time_start")
results["UCSB-CHG/CHIRPS/DAILY"] = {
    "first_date": ask("CHIRPS first image date",
                      ee.Date(chirps_sorted.first().get("system:time_start"))
                      .format("yyyy-MM-dd")),
    "last_date": ask("CHIRPS last image date",
                     ee.Date(chirps_sorted.limit(1, "system:time_start", False)
                             .first().get("system:time_start"))
                     .format("yyyy-MM-dd")),
    "annual_by_year": ask("CHIRPS daily image counts 2020-2025",
                          annual_counts("UCSB-CHG/CHIRPS/DAILY")),
}

# ------------------------------------------------- 3) supporting dataset probes
print("Supporting dataset probes:")

wc = ee.ImageCollection("ESA/WorldCover/v200")
results["ESA/WorldCover/v200"] = {
    "epoch_year": ask("WorldCover v200 epoch year", wc.first().get("year")),
    "n_images": ask("WorldCover v200 image count", wc.size()),
}

gsw = ee.ImageCollection("JRC/GSW1_4/GlobalSurfaceWater")
results["JRC/GSW1_4/GlobalSurfaceWater"] = {
    "n_images": ask("JRC GSW 1.4 image count", gsw.size()),
    "first_date": ask("JRC GSW 1.4 first date",
                      ee.Date(gsw.first().get("system:time_start"))
                      .format("yyyy-MM-dd")),
    "last_date": ask("JRC GSW 1.4 last date",
                     ee.Date(gsw.sort("system:time_start", False).first()
                             .get("system:time_start")).format("yyyy-MM-dd")),
}

ghsl_built = ee.ImageCollection("JRC/GHSL/P2023A/GHS_BUILT_S")
results["JRC/GHSL/P2023A/GHS_BUILT_S"] = {
    "n_images": ask("GHSL built-surface image count", ghsl_built.size()),
    "epochs": ask("GHSL built-surface epoch years",
                  ghsl_built.aggregate_array("year").distinct()),
}

ghsl_pop = ee.ImageCollection("JRC/GHSL/P2023A/GHS_POP")
results["JRC/GHSL/P2023A/GHS_POP"] = {
    "epochs": ask("GHSL population epoch years",
                  ghsl_pop.aggregate_array("year").distinct()),
}

results["NASA/NASADEM_HGT/001"] = {
    "id": ask("NASADEM asset id",
              ee.Image("NASA/NASADEM_HGT/001").get("system:id")),
}

results["MODIS/061/MOD11A2"] = {
    "annual_by_year": ask("MOD11A2 LST annual counts 2020-2025",
                          annual_counts("MODIS/061/MOD11A2")),
}

results["_call_log"] = call_log

# ------------------------------------------------------------------- report
print()
print("=" * 78)
print("SAR / RAINFALL / SUPPORTING DATASETS - 7-state study area")
print("=" * 78)

s1a = (results["COPERNICUS/S1_GRD"].get("annual_by_year") or {})
if s1a:
    print("\nSentinel-1 GRD annual image counts:")
    for y in YEARS:
        print(f"  {y}: {s1a.get(str(y), '-')}")

s1m = results["COPERNICUS/S1_GRD"].get("month_profile")
if s1m:
    s1m = {int(k): int(v) for k, v in s1m.items()}
    print("\nSentinel-1 month-of-year profile (2020-2025):")
    mx = max(s1m.values())
    for m in range(1, 13):
        v = s1m.get(m, 0)
        print(f"  {m:02d}: {v:>6} {'#' * int(40 * v / mx)}")
    wet = sum(s1m.get(m, 0) for m in [6, 7, 8, 9])
    dry = sum(s1m.get(m, 0) for m in [11, 12, 1, 2, 3])
    tot = wet + dry + sum(s1m.get(m, 0) for m in [4, 5, 10])
    print(f"  wet (Jun-Sep) share: {100 * wet / tot:.1f}%   "
          f"dry (Nov-Mar) share: {100 * dry / tot:.1f}%")

print("\nCHIRPS:")
c = results["UCSB-CHG/CHIRPS/DAILY"]
print(f"  extent: {c.get('first_date')} -> {c.get('last_date')}")
if c.get("annual_by_year"):
    print("  daily image counts: " + ", ".join(
        f"{y}:{c['annual_by_year'].get(str(y))}" for y in YEARS))

print("\nSupporting datasets:")
for key in ["ESA/WorldCover/v200", "JRC/GSW1_4/GlobalSurfaceWater",
            "JRC/GHSL/P2023A/GHS_BUILT_S", "JRC/GHSL/P2023A/GHS_POP",
            "NASA/NASADEM_HGT/001", "MODIS/061/MOD11A2"]:
    print(f"  {key}: {json.dumps(results[key], default=str)}")

with open(HERE / "_availability_sar_rain_ancillary.json", "w", encoding="utf-8") as fh:
    json.dump(results, fh, indent=2, default=str)
print("\nSaved -> research/feasibility/scripts/_availability_sar_rain_ancillary.json")
