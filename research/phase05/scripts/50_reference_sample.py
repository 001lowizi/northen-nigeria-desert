"""
Phase 05 - query 50: two-phase probability subsample for independent reference
interpretation.

Phase 04 drew 3,079 points per year, stratified by state x map class (28 strata,
about 110 per stratum), with weights N_hs / n_hs. That design is appropriate and
is reused: the 250 m population grid and the stratum sizes N_hs are unchanged.

Visual interpretation of every point in two years is not feasible with the
imagery and interpreter resources available here, so Phase 05 uses a *two-phase*
probability subsample:

    phase 1 (Phase 04):  n_hs ~ 110 points per stratum, simple random
    phase 2 (this query): m = 16 points per stratum, simple random without
                          replacement from the phase 1 points, seed 2026

Because the phase 2 draw is simple random within each phase 1 stratum, the
phase 2 points are a simple random sample of m_hs points from the N_hs cells of
stratum hs. The design weight is therefore

    w_hs = N_hs / m_hs   (km2 per interpreted point)

which is exactly the Phase 04 weight multiplied by n_hs / m_hs. Strata,
population, years and the 100 m training exclusion are preserved; nothing new
is drawn from the landscape.

The phase 2 seed (2026) is different from the Phase 04 seed (2024) and the
training seed (42).

Output: data/_reference_sample.json
        data/_reference_sheets_manifest.json  (blind: ID, year, coordinates only)
"""

import math
import sys
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PHASE05 = HERE.parent
PHASE04_SCRIPTS = PHASE05.parent / "phase04" / "scripts"
sys.path.insert(0, str(PHASE04_SCRIPTS))
from p04_common import DATA as P4DATA, load_json, save_json

DATA = PHASE05 / "data"
DATA.mkdir(parents=True, exist_ok=True)
OUT = DATA / "_reference_sample.json"
BLIND = DATA / "_reference_sheets_manifest.json"

M_PER_STRATUM = 16
SEED = 2026
YEARS = ("2020", "2025")

sample = load_json(P4DATA / "_probability_sample.json")
maps = load_json(P4DATA / "_fourclass_maps.json")

# Phase 03 training locations, both years, for an independent distance check.
p3 = load_json(P4DATA.parent.parent / "analysis" / "data" / "_classification.json")
train = [(float(r["lon"]), float(r["lat"]))
         for y in ("2020", "2025")
         for r in p3["samples"][f"{y}_full"]["rows"]]
train_lon = np.array([p[0] for p in train])
train_lat = np.array([p[1] for p in train])


def haversine_km(lon, lat):
    r = 6371.0
    p1, p2 = np.radians(lat), np.radians(train_lat)
    dp = p2 - p1
    dl = np.radians(train_lon - lon)
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * r * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def main():
    if OUT.exists() and load_json(OUT).get("method", {}).get("m_per_stratum") == M_PER_STRATUM:
        print("cached", OUT)
        return
    rng = np.random.default_rng(SEED)
    out = {
        "query": "50_reference_sample",
        "method": {
            "design": ("two-phase probability sample: Phase 04 state x map-class "
                       "stratified sample (n ~ 110/stratum) followed by a simple "
                       "random subsample of 16 points per stratum without replacement"),
            "phase1": "Phase 04 query 42, 250 m grid, state x map class, 3079 points/year",
            "m_per_stratum": M_PER_STRATUM,
            "seed": SEED,
            "weight_rule": "w_hs = N_hs / m_hs = stratum area / m_hs (km2 per point)",
            "training_exclusion_km": 0.1,
            "years": list(YEARS),
            "reference_available": False,
            "note": ("Phase 04 Dynamic World labels in the parent rows are kept for "
                     "later product comparison only and are never shown to the "
                     "imagery interpreter."),
        },
        "years": {},
    }
    blind = {"years": {}}
    for year in YEARS:
        src = sample["samples"][year]["rows"]
        w1 = sample["estimates"][year]["weights_per_point"]
        strata = {}
        for i, r in enumerate(src):
            key = f"{r['state']}|{int(r['lulc_map'])}"
            strata.setdefault(key, []).append((i, r))
        chosen = []
        stratum_area = {}
        for key in sorted(strata.keys()):
            items = strata[key]
            n1 = len(items)
            idx = rng.choice(n1, size=M_PER_STRATUM, replace=False)
            # stratum area = sum of phase-1 weights = n1 * w1[key]
            a_hs = float(w1[key]) * n1
            stratum_area[key] = round(a_hs, 3)
            for j in idx:
                i, r = items[int(j)]
                chosen.append((i, r, key))
        # shuffle so that sample_id order does not reveal stratum
        order = rng.permutation(len(chosen))
        chosen = [chosen[int(k)] for k in order]
        rows = []
        blind_rows = []
        min_dist = 1e9
        for seq, (i, r, key) in enumerate(chosen, start=1):
            sid = f"{year}_{seq:04d}"
            d = float(haversine_km(r["lon"], r["lat"]).min())
            min_dist = min(min_dist, d)
            a_hs = stratum_area[key]
            rows.append({
                "sample_id": sid,
                "year": int(year),
                "lat": float(r["lat"]),
                "lon": float(r["lon"]),
                "state": r["state"],
                "stratum": key,
                "stratum_area_km2": a_hs,
                "m_hs": M_PER_STRATUM,
                "weight_km2": round(a_hs / M_PER_STRATUM, 6),
                "map_class": int(r["lulc_map"]),
                "parent_row_index": int(i),
                "parent_dist_train_km": float(r.get("dist_train_km", float("nan"))),
                "dist_train_km_recomputed": round(d, 3),
                # Phase 04 model labels, evaluation-only
                "phase04_ref20": int(r["ref20"]),
                "phase04_ref25": int(r["ref25"]),
                "phase04_ref21": int(r["ref21"]),
                "phase04_wc21": int(r["wc21"]),
            })
            blind_rows.append({"sample_id": sid, "year": int(year),
                               "lat": float(r["lat"]), "lon": float(r["lon"])})
        out["years"][year] = {
            "n": len(rows),
            "n_strata": len(stratum_area),
            "m_per_stratum": M_PER_STRATUM,
            "stratum_area_km2": stratum_area,
            "total_area_km2": round(sum(stratum_area.values()), 1),
            "min_dist_train_km": round(min_dist, 4),
            "rows": rows,
        }
        blind["years"][year] = blind_rows
        print(year, "n", len(rows), "strata", len(stratum_area),
              "min dist train km", round(min_dist, 3),
              "area", round(sum(stratum_area.values()), 1))
    save_json(OUT, out)
    save_json(BLIND, blind)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
