"""
Phase 03 - query 21: CHIRPS seasonal rainfall and anomalies.

Answers the rainfall half of the brief:
  * how much rain fell in each study season, per state
  * how that compares with the recent decade (2016-2025)
  * the month-by-month profile that justifies the Jun-Sep / Nov-Feb windows

Baseline note (stated in the report): the baseline is the recent decade
2016-2025, which CONTAINS the study years. The anomalies are therefore
"relative to the recent decade", not to a 1991-2020 climatological normal. A
true normal would need ~11,000 daily CHIRPS images and was deliberately avoided
in Phase 02.

Cost control: one request per season-window, carrying at most two aggregations
(study-area mean + seven-state reduceRegions). The daily sums are cheap, but a
single 72-aggregation payload trips the project concurrency limit.
"""

import json
from pathlib import Path

import ee

from _ee_batch import batched

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
OUT = DATA / "_rainfall_seasonal.json"

PROJECT = "dazzling-sector-517617-i1"
STATE_NAMES = ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]
BASELINE_YEARS = list(range(2016, 2026))     # 2016-2025
STUDY_YEARS = list(range(2020, 2026))
SCALE = 5566                                  # CHIRPS native ~0.05 deg

ee.Initialize(project=PROJECT)

states = (
    ee.FeatureCollection("FAO/GAUL/2025/level1")
    .filter(ee.Filter.eq("ISO3_CODE", "NGA"))
    .filter(ee.Filter.inList("GAUL1_NAME", STATE_NAMES))
)
union = states.geometry()
chirps = ee.ImageCollection("UCSB-CHG/CHIRPS/DAILY")

METHOD = {
    "collection": "UCSB-CHG/CHIRPS/DAILY",
    "baseline_years": "2016-2025",
    "wet_window": "1 Jun - 30 Sep (label = start year)",
    "dry_window": "1 Nov - 28/29 Feb (label = start year; dry 2025 includes Jan-Feb 2026)",
    "reducer": f"sum on native {SCALE} m grid; area-weighted via reduceRegions over GAUL 2025 states",
}


def seasonal_sum(start, end):
    return chirps.filterDate(start, end).sum().rename("precip")


def windows():
    for y in BASELINE_YEARS:
        yield f"wet{y}", f"{y}-06-01", f"{y}-10-01"
        yield f"dry{y}", f"{y}-11-01", f"{y + 1}-03-01"


results = {"query": "21_rainfall_seasonal", "method": METHOD, "seasonal": {}, "monthly": {},
           "_call_log": []}
if OUT.exists():
    with open(OUT, encoding="utf-8") as fh:
        prev = json.load(fh)
    if prev.get("method") == METHOD:
        results = prev
        results.setdefault("_call_log", [])
    else:
        print("method changed - refetching", flush=True)


def save():
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, default=str)


def state_mean_dict(feature_collection):
    """reduceRegions result -> {state: mean}, geometry dropped server-side.

    The output property is the reducer's name ("mean"), not the band name.
    """
    return {
        f["properties"]["GAUL1_NAME"]: f["properties"].get("mean")
        for f in feature_collection.get("features", [])
        if "properties" in f
    }


# ---------------------------------------------------------------- seasonal block
missing = [(l, s, e) for l, s, e in windows() if l not in results["seasonal"]]
if not missing:
    print(f"seasonal block already saved ({len(results['seasonal'])} windows)", flush=True)
else:
    print(f"rainfall: {len(missing)} seasonal windows to compute", flush=True)
    for label, start, end in missing:
        img = seasonal_sum(start, end)
        regions = (
            img.reduceRegions(collection=states, reducer=ee.Reducer.mean(),
                              scale=SCALE, tileScale=4)
            .map(lambda f: f.setGeometry(None))
        )
        # Evaluated as two separate requests: an ee.Dictionary wrapper turns a
        # nested FeatureCollection into an empty feature list on getInfo.
        overall_val = img.reduceRegion(ee.Reducer.mean(), union, SCALE,
                                       maxPixels=1e9, tileScale=4).get("precip").getInfo()
        val = {"overall": overall_val, "by_state": state_mean_dict(regions.getInfo()),
               "start": start, "end": end}
        results["seasonal"][label] = val
        results["_call_log"].append({"block": "seasonal", "window": label, "status": "ok"})
        save()
        print(f"  {label}  {val['overall']:7.1f} mm", flush=True)

# ---------------------------------------------------------------- monthly block
STUDY_MONTHS = [
    (f"{y}-{m:02d}", f"{y}-{m:02d}-01",
     f"{y + 1}-01-01" if m == 12 else f"{y}-{m + 1:02d}-01")
    for y in STUDY_YEARS for m in range(1, 13)
]
todo_months = [(lab, s, e) for lab, s, e in STUDY_MONTHS if lab not in results["monthly"]]
if not todo_months:
    print(f"monthly block already saved ({len(results['monthly'])} months)", flush=True)
else:
    print(f"rainfall: {len(todo_months)} monthly totals to compute", flush=True)

    def month_total(start, end):
        return (chirps.filterDate(start, end).sum().rename("precip")
                .reduceRegion(ee.Reducer.mean(), union, SCALE, maxPixels=1e9, tileScale=4)
                .get("precip"))

    for i in range(0, len(todo_months), 6):
        chunk = todo_months[i:i + 6]
        vals = batched({lab: month_total(s, e) for lab, s, e in chunk}, size=6)
        results["monthly"].update(vals)
        results["_call_log"].append({"block": "monthly", "months": [c[0] for c in chunk],
                                     "status": "ok"})
        save()
        print(f"  months {chunk[0][0]} .. {chunk[-1][0]}", flush=True)

# ---------------------------------------------------------------- client-side
seasonal = results["seasonal"]
by_state = {lab: b["by_state"] for lab, b in seasonal.items()}
overall = {lab: b["overall"] for lab, b in seasonal.items()}

report = {"by_state": by_state, "overall": overall, "anomaly_pct": {}, "z_score": {}}
for season in ("wet", "dry"):
    labels = [f"{season}{y}" for y in BASELINE_YEARS]
    for zone in STATE_NAMES + ["STUDY_AREA"]:
        series = [overall[l] if zone == "STUDY_AREA" else by_state[l].get(zone) for l in labels]
        clean = [v for v in series if isinstance(v, (int, float))]
        if not clean:
            continue
        mean = sum(clean) / len(clean)
        sd = (sum((v - mean) ** 2 for v in clean) / len(clean)) ** 0.5
        for l, v in zip(labels, series):
            if not isinstance(v, (int, float)):
                continue
            key = f"{zone}|{l}"
            report["anomaly_pct"][key] = 100.0 * (v - mean) / mean if mean else None
            report["z_score"][key] = (v - mean) / sd if sd else None

results["derived"] = report
save()

print("\nSeasonal rainfall (mm), study area  [* = study year]:")
for season in ("wet", "dry"):
    print(f"  {season}:")
    for y in BASELINE_YEARS:
        l = f"{season}{y}"
        print(f"    {l}{' *' if y >= 2020 else '  '} {overall[l]:7.1f}   "
              f"z={report['z_score'].get(f'STUDY_AREA|{l}', float('nan')):+.2f}")
print(f"\nSaved -> {OUT}")
