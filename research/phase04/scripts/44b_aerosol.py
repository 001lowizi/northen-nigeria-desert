"""
Phase 04 - query 44b: a dust metric that survives a simple seasonal mean.

Query 44 took the plain seasonal mean of Sentinel-5P absorbing aerosol index and
got about -0.6 for the dry window. That is not a dust-free sky: a mean over all
retrieved scenes mixes dust (positive AAI) with cloud and non-absorbing aerosol
(negative AAI), and in a season with persistent haze the mean can sit below zero
while dust days are common.

Two statistics are added, both robust to that mixture:

  * the 90th percentile of daily AAI over the window, which is close to "the
    dustiest days in this window";
  * the frequency of days with AAI > 1, the conventional absorbing-aerosol
    threshold, which is a count of dust-affected observations.

Both are compared between dry2020 and dry2025 and across the Harmattan months.
The absolute value of the AAI is not interpreted as a dust concentration; only
the contrast between windows and months is used, and the report says so.

Merges into data/_harmattan.json (replaces the `aerosol` block).

Output: data/_harmattan.json
"""

import numpy as np

from p04_common import BBOX, DATA, STATE_NAMES, ee, load_json, save_json, states

OUT = DATA / "_harmattan.json"
WINDOWS = {"dry2020": ("2020-11-01", "2021-03-01"),
           "dry2025": ("2025-11-01", "2026-03-01")}
MONTHS = {"Nov": 11, "Dec": 12, "Jan": 1, "Feb": 2}
SCALE = 5000

ee.data.setDeadline(900000)


def aai():
    return (ee.ImageCollection("COPERNICUS/S5P/OFFL/L3_AER_AI")
            .select("absorbing_aerosol_index")
            .filterBounds(ee.Geometry.Rectangle(BBOX, None, False)))


def stats_image(col):
    mean = col.mean().rename("aai_mean")
    p90 = col.reduce(ee.Reducer.percentile([90])).rename("aai_p90")
    freq = col.map(lambda i: i.gt(1).rename("dust_day")).mean().rename("dust_freq")
    return mean.addBands(p90).addBands(freq)


def zonal(img, zones=STATE_NAMES + ["STUDY_AREA"]):
    out = {}
    for name in zones:
        geom = (ee.Geometry.Rectangle(BBOX, None, False) if name == "STUDY_AREA"
                else states.filter(ee.Filter.eq("GAUL1_NAME", name)).geometry())
        vals = img.reduceRegion(ee.Reducer.mean(), geom, SCALE, maxPixels=1e9,
                                tileScale=8, bestEffort=True).getInfo() or {}
        out[name] = {k: (None if v is None else round(float(v), 4))
                     for k, v in vals.items()
                     if k in ("aai_mean", "aai_p90", "dust_freq")}
    return out


def main():
    results = load_json(OUT) or {}
    out = {}
    for win, (start, end) in WINDOWS.items():
        col = aai().filterDate(start, end)
        out[win] = zonal(stats_image(col))
        print(f"   {win}: {out[win]['STUDY_AREA']}", flush=True)
    core = aai().filterDate("2020-12-01", "2026-02-28")
    for label, month in MONTHS.items():
        col = core.filter(ee.Filter.calendarRange(month, month, "month"))
        out[f"month_{label}"] = zonal(stats_image(col), zones=["STUDY_AREA"])
        print(f"   month_{label}: {out[f'month_{label}']['STUDY_AREA']}", flush=True)

    # window contrast, with the same difference-under-two-thresholds logic used
    # for the composite mask
    a, b = out["dry2020"]["STUDY_AREA"], out["dry2025"]["STUDY_AREA"]
    results["aerosol"] = {
        "source": "COPERNICUS/S5P/OFFL/L3_AER_AI, 3.5 km, no cloud screening",
        "statistics": ["seasonal mean", "90th percentile of daily AAI",
                       "frequency of days with AAI > 1"],
        "windows": out,
        "contrast_2020_to_2025": {
            k: (None if a.get(k) is None or b.get(k) is None
                else round(b[k] - a[k], 4)) for k in ("aai_mean", "aai_p90", "dust_freq")},
        "note": ("AAI is not a dust concentration. A seasonal mean mixes dust with "
                 "cloud and non-absorbing aerosol and can be negative; the 90th "
                 "percentile and the dust-day frequency are the interpretable "
                 "quantities, and only contrasts between windows are used.")}
    save_json(OUT, results)
    print("wrote", OUT.name)


if __name__ == "__main__":
    main()
