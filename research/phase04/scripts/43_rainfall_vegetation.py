"""
Phase 04 - query 43: the rainfall-vegetation relationship, with uncertainty.

Phase 03 reported two numbers that Phase 04 has to test rather than repeat:

  * dry-season NDVI vs antecedent wet-season rainfall, study area, n = 6: r = +0.84
  * wet-season NDVI vs wet-season rainfall, within states, n = 42:     r = -0.08

Both are recomputed here with confidence intervals, a rank statistic, a
leave-one-year-out range, and a decomposition into between-state and
within-state components. The point is not to confirm the headline number but to
establish how much of it survives the small sample.

Antecedent period, defined once and used everywhere:
    dry Y  (1 Nov Y - 28/29 Feb Y+1)  <-  wet Y  (1 Jun - 30 Sep Y)

Alternatives tested:
    same-year wet rainfall          (the definition above)
    previous-year wet rainfall      (does a two-season memory fit better?)
    two-season cumulative rainfall  (wet Y + wet Y-1)

No causal language is used anywhere: six years, one realisation, and rainfall is
correlated with everything else that varies between years.

Output: data/_rainfall_vegetation.json
"""

import numpy as np

from p04_common import (DATA, bootstrap_ci, fisher_ci, load_json, pearson,
                        save_json, spearman)

ANALYSIS = DATA.parent.parent / "analysis" / "data"
SEAS = load_json(ANALYSIS / "_seasonal_composites.json")
RAIN = load_json(ANALYSIS / "_rainfall_seasonal.json")
OUT = DATA / "_rainfall_vegetation.json"

YEARS = list(range(2020, 2026))
STATE_NAMES = ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]
INDICES = ["NDVI", "EVI", "SAVI", "BSI"]


def wet_rain(year):
    return RAIN["derived"]["overall"][f"wet{year}"]


def state_rain(year, state):
    return RAIN["derived"]["by_state"][f"wet{year}"][state]


def dry_index(year, index, state=None):
    w = SEAS["windows"][f"dry{year}"]
    if state is None:
        return w["overall"][index]
    return w["by_state"][state][index]


def wet_index(year, index, state=None):
    w = SEAS["windows"][f"wet{year}"]
    if state is None:
        return w["overall"][index]
    return w["by_state"][state][index]


def summarise(x, y, label):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    r = pearson(x, y)
    lo, hi = fisher_ci(r, len(x))
    blo, bhi = bootstrap_ci(x, y)
    loo = []
    for i in range(len(x)):
        keep = np.ones(len(x), bool)
        keep[i] = False
        loo.append(pearson(x[keep], y[keep]))
    return {
        "label": label, "n": int(len(x)),
        "pearson_r": round(r, 4),
        "fisher_ci95": [round(lo, 4), round(hi, 4)],
        "bootstrap_ci95": [round(blo, 4), round(bhi, 4)],
        "spearman_rho": round(spearman(x, y), 4),
        "leave_one_year_out_range": [round(min(loo), 4), round(max(loo), 4)],
        "x_mean": round(float(np.mean(x)), 3), "y_mean": round(float(np.mean(y)), 4),
    }


def centred(values, groups):
    """Remove group means - the within-group component."""
    values = np.asarray(values, float)
    out = np.empty_like(values)
    groups = np.asarray(groups)
    for g in np.unique(groups):
        m = groups == g
        out[m] = values[m] - values[m].mean()
    return out


def main():
    results = {"query": "43_rainfall_vegetation", "years": YEARS,
               "antecedent_definition": "dry Y follows wet Y (1 Jun - 30 Sep Y)",
               "temporal": {}, "decomposition": {}, "lags": {},
               "wet_vs_wet": {}, "state_panel": {}, "_note": []}

    wet_r = np.array([wet_rain(y) for y in YEARS])
    results["wet_rainfall_mm"] = [round(v, 1) for v in wet_r]

    # ---------------------------------------------------------- temporal, area
    for idx in INDICES:
        y = np.array([dry_index(y, idx) for y in YEARS])
        results["temporal"][idx] = summarise(wet_r, y, f"dry {idx} vs wet rainfall")
        results["temporal"][idx]["values"] = [round(v, 4) for v in y]

    ndvi_dry = np.array([dry_index(y, "NDVI") for y in YEARS])
    results["wet_vs_wet"]["NDVI_study_area"] = summarise(
        wet_r, np.array([wet_index(y, "NDVI") for y in YEARS]),
        "wet NDVI vs wet rainfall")

    # ---------------------------------------------------------- lags
    prev = np.array([wet_rain(y - 1) if y - 1 >= 2016 else np.nan for y in YEARS])
    cum = wet_r + prev
    ok = np.isfinite(prev)
    results["lags"]["same_year"] = summarise(wet_r[ok], ndvi_dry[ok],
                                             "dry NDVI vs wet Y")
    results["lags"]["previous_year"] = summarise(prev[ok], ndvi_dry[ok],
                                                 "dry NDVI vs wet Y-1")
    results["lags"]["two_season_cumulative"] = summarise(cum[ok], ndvi_dry[ok],
                                                         "dry NDVI vs wet Y + wet Y-1")
    # partial correlation of the same-year relationship controlling for Y-1
    x1, x2, yv = wet_r[ok], prev[ok], ndvi_dry[ok]
    r12, r1y, r2y = pearson(x1, x2), pearson(x1, yv), pearson(x2, yv)
    partial = ((r1y - r2y * r12) /
               np.sqrt((1 - r2y ** 2) * (1 - r12 ** 2)))
    results["lags"]["partial_same_year_given_previous"] = {
        "partial_r": round(float(partial), 4), "n": int(ok.sum()),
        "note": ("r(dry NDVI, wet Y | wet Y-1). All six dry seasons have a "
                 "preceding year in the rainfall record")}

    # ---------------------------------------------------------- state panel
    def panel(index, season):
        xs, ys, groups = [], [], []
        for st in STATE_NAMES:
            for y in YEARS:
                xs.append(state_rain(y, st))
                ys.append(dry_index(y, index, st) if season == "dry"
                          else wet_index(y, index, st))
                groups.append(st)
        xs, ys, groups = np.array(xs), np.array(ys), np.array(groups)
        per_state = {}
        for st in STATE_NAMES:
            m = groups == st
            r = pearson(xs[m], ys[m])
            lo, hi = fisher_ci(r, int(m.sum()))
            per_state[st] = {"r": round(r, 4),
                             "fisher_ci95": [round(lo, 4), round(hi, 4)],
                             "n": int(m.sum())}
        return {
            "n": int(len(xs)),
            "pooled_r": round(pearson(xs, ys), 4),
            "within_state_r": round(pearson(centred(xs, groups),
                                            centred(ys, groups)), 4),
            "between_state_r": round(pearson(
                [np.mean(xs[groups == s]) for s in STATE_NAMES],
                [np.mean(ys[groups == s]) for s in STATE_NAMES]), 4),
            "per_state": per_state,
        }

    results["state_panel"] = panel("NDVI", "dry")
    results["state_panel_wet"] = panel("NDVI", "wet")

    # ---------------------------------------------------------- timing check
    # If the relationship is a dry-season memory of the wet season, dry NDVI
    # should track wet NDVI weakly and rainfall strongly. Report both.
    results["wet_to_dry"] = {
        "dry_vs_wet_ndvi": summarise(
            np.array([wet_index(y, "NDVI") for y in YEARS]), ndvi_dry,
            "dry NDVI vs wet NDVI"),
        "dry_vs_dry_bsi": summarise(
            np.array([dry_index(y, "BSI") for y in YEARS]), ndvi_dry,
            "dry NDVI vs dry BSI"),
    }

    save_json(OUT, results)
    print("temporal:")
    for idx in INDICES:
        t = results["temporal"][idx]
        print(f"  {idx:5} r={t['pearson_r']:+.3f} "
              f"CI[{t['fisher_ci95'][0]:+.3f},{t['fisher_ci95'][1]:+.3f}] "
              f"rho={t['spearman_rho']:+.3f} LOO[{t['leave_one_year_out_range'][0]:+.3f},"
              f"{t['leave_one_year_out_range'][1]:+.3f}]")
    print("state panel:", results["state_panel"]["pooled_r"],
          results["state_panel"]["within_state_r"],
          results["state_panel"]["between_state_r"])
    print("lags:", {k: (v.get("pearson_r") if isinstance(v, dict) else v)
                    for k, v in results["lags"].items()})
    print("wrote", OUT.name)


if __name__ == "__main__":
    main()
