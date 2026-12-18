"""
Phase 05 - query 55: product comparison at the Phase 04 probability sample.

Compares, on the same 3,079 phase-1 points per year (phase 1 design weights
preserved):
  RF   = the Phase 04 four-class map class at the point (year-specific map)
  DW   = Dynamic World annual mode collapsed through the Phase 04 crosswalk
  WC   = ESA WorldCover collapsed through the Phase 04 crosswalk
         (v100 = 2020; v200 = 2021; no WorldCover 2025 exists in Earth Engine)

Every design-weighted statistic uses the Phase 04 strata (state x RF map class)
and weights N_hs/n_hs, so the weighted area of the RF classes reproduces the
map counts exactly and the weighted areas of DW and WC are probability-sample
estimates of each product's composition. CIs: 2,000 stratified bootstrap
resamples within the 28 strata.

Agreement between products is NOT accuracy. Only the independent visual
reference (queries 53-54) can speak to accuracy; this query describes how the
products relate to one another.

Output: data/_product_comparison.json
"""

import json
import math
from pathlib import Path

import numpy as np

from p05_common import DATA, P4_DATA, CLASS4, jload, jsave

SAMPLE = P4_DATA / "_probability_sample.json"
LABELS = DATA / "_product_sample_labels.json"
OUT = DATA / "_product_comparison.json"

N_BOOT = 2000
SEED = 2026


def build_rows():
    sample = jload(SAMPLE)
    labels = jload(LABELS)
    out = {}
    for year in ("2020", "2025"):
        src = sample["samples"][year]["rows"]
        w = sample["estimates"][year]["weights_per_point"]
        # merge WorldCover labels by idx
        wc = {}
        for st, lst in labels["years"][year].items():
            for r in lst:
                wc[r["idx"]] = r
        rows = []
        for i, r in enumerate(src):
            q = wc.get(i)
            if q is None:
                continue
            stratum = f"{r['state']}|{int(r['lulc_map'])}"
            rows.append({
                "state": r["state"], "stratum": stratum,
                "weight": float(w[stratum]),
                "RF": int(r["lulc_map"]),
                "DW20": int(r["ref20"]), "DW25": int(r["ref25"]),
                "DW21": int(r["ref21"]),
                "WC20": int(q["wc20"]), "WC21": int(q["wc21"]),
            })
        out[year] = rows
    return out


def estimate_weighted(rows, field):
    tot = sum(r["weight"] for r in rows)
    out = {c: 0.0 for c in CLASS4}
    for r in rows:
        out[int(r[field])] += r["weight"]
    return out, tot


def agreement_matrix(rows, f1, f2):
    m = np.zeros((4, 4), float)          # weighted area km2, rows f1, cols f2
    n = np.zeros((4, 4), int)
    for r in rows:
        a, b = int(r[f1]), int(r[f2])
        m[a - 1, b - 1] += r["weight"]
        n[a - 1, b - 1] += 1
    return m, n


def matrix_stats(m, n):
    area = float(m.sum())
    oa = float(np.trace(m) / area) if area else float("nan")
    # unweighted overall agreement on the sample
    oa_u = float(np.trace(n) / n.sum()) if n.sum() else float("nan")
    # Cohen's kappa on the unweighted sample confusion (descriptive, the
    # weighted matrix is not a count table)
    row = n.sum(1).astype(float)
    col = n.sum(0).astype(float)
    pe = float((row * col).sum() / (n.sum() ** 2)) if n.sum() else float("nan")
    kappa_u = float((oa_u - pe) / (1 - pe)) if pe < 1 else float("nan")
    # per class agreement (recall of f1 class matched in f2, weighted)
    per_class = {}
    for c in range(1, 5):
        a = m[c - 1, :].sum()
        p = m[:, c - 1].sum()
        tp = m[c - 1, c - 1]
        per_class[str(c)] = {
            "area_f1_km2": round(float(a), 1),
            "area_f2_km2": round(float(p), 1),
            "area_both_km2": round(float(tp), 1),
            "f1_recall_vs_f2": round(float(tp / a), 4) if a else None,
            "f2_recall_vs_f1": round(float(tp / p), 4) if p else None,
            "point_count_f1": int(n[c - 1, :].sum()),
            "point_count_f2": int(n[:, c - 1].sum()),
            "point_agree": int(n[c - 1, c - 1]),
        }
    return {
        "weighted_agreement": round(oa, 4),
        "unweighted_agreement": round(oa_u, 4),
        "unweighted_kappa": round(kappa_u, 4),
        "n": int(n.sum()),
        "weighted_matrix_km2": [[round(float(x), 1) for x in row] for row in m],
        "count_matrix": n.tolist(),
        "per_class": per_class,
    }


def weighted_agreement_boot(rows, f1, f2, n_boot=N_BOOT, seed=SEED):
    """Stratified bootstrap of weighted agreement and class areas."""
    rng = np.random.default_rng(seed)
    strata = {}
    for r in rows:
        strata.setdefault(r["stratum"], []).append(r)
    keys = sorted(strata)
    ag = []
    areas = {p: {c: [] for c in CLASS4} for p in ("A", "B")}
    for _ in range(n_boot):
        ok = 0.0
        tot = 0.0
        area_a = {c: 0.0 for c in CLASS4}
        area_b = {c: 0.0 for c in CLASS4}
        for k in keys:
            sub = strata[k]
            idx = rng.integers(0, len(sub), len(sub))
            for j in idx:
                r = sub[int(j)]
                wt = r["weight"]
                a, b = int(r[f1]), int(r[f2])
                tot += wt
                if a == b:
                    ok += wt
                area_a[a] += wt
                area_b[b] += wt
        ag.append(ok / tot)
        for c in CLASS4:
            areas["A"][c].append(area_a[c])
            areas["B"][c].append(area_b[c])
    ci = lambda v: [round(float(np.percentile(v, 2.5)), 4),
                    round(float(np.percentile(v, 97.5)), 4)]
    return {
        "agreement_ci": ci(ag),
        "area_ci": {p: {str(c): [round(float(np.percentile(areas[p][c], 2.5)), 1),
                                 round(float(np.percentile(areas[p][c], 97.5)), 1)]
                        for c in CLASS4} for p in ("A", "B")},
    }


PAIRS = [
    ("RF_vs_DW", {"2020": ("RF", "DW20"), "2025": ("RF", "DW25")}),
    ("RF_vs_WC", {"2020": ("RF", "WC20"), "2025": ("RF", "WC21")}),
    ("RF2020_vs_WC2021", {"2020": ("RF", "WC21")}),
    ("RF2025_vs_WC2020", {"2025": ("RF", "WC20")}),
    ("DW_vs_WC", {"2020": ("DW20", "WC20"), "2025": ("DW25", "WC21")}),
    ("DW_vs_RF", {"2020": ("DW20", "RF"), "2025": ("DW25", "RF")}),
    ("WC_vs_RF", {"2020": ("WC20", "RF"), "2025": ("WC21", "RF")}),
    ("WC2020_vs_WC2021", {"2020": ("WC20", "WC21")}),
    ("DW_vs_DW_change", {"2020": ("DW20", "DW25")}),
    ("RF_vs_RF_change", {"2020": ("RF", "RF")}),
]


def main():
    rows_by_year = build_rows()
    out = {
        "query": "55_product_comparison",
        "method": {
            "sample": "Phase 04 probability sample, 3,079 points/year, 28 state x RF-map-class strata",
            "weights": "Phase 04 N_hs/n_hs; weighted RF class areas equal the map counts",
            "worldcover": {"2020": "ESA/WorldCover/v100", "2021": "ESA/WorldCover/v200",
                           "2025": "not available in Earth Engine"},
            "note": "agreement between products is not accuracy",
            "bootstrap": N_BOOT,
        },
        "pairs": {},
        "area_estimates": {},
    }
    for year in ("2020", "2025"):
        rows = rows_by_year[year]
        prod_fields = {"RF": "RF", "DW20": "DW20", "DW25": "DW25",
                       "WC20": "WC20", "WC21": "WC21"}
        block = {}
        for name, field in prod_fields.items():
            if name.startswith("DW") and not name.endswith(year[2:]):
                # still estimate every product composition for context
                pass
            vals, tot = estimate_weighted(rows, field)
            ci = weighted_agreement_boot(rows, field, field)["area_ci"]["A"]
            block[name] = {
                "area_km2": {str(c): round(vals[c], 1) for c in CLASS4},
                "share": {str(c): round(vals[c] / tot, 4) for c in CLASS4},
                "ci95_km2": {str(c): ci[str(c)] for c in CLASS4},
            }
        out["area_estimates"][year] = block
    for name, spec in PAIRS:
        out["pairs"][name] = {}
        for year, (f1, f2) in spec.items():
            if name == "RF_vs_RF_change":
                # trivial map unchanged; skip
                continue
            rows = rows_by_year[year]
            m, n = agreement_matrix(rows, f1, f2)
            st = matrix_stats(m, n)
            if name in ("RF_vs_DW", "RF_vs_WC"):
                st.update(weighted_agreement_boot(rows, f1, f2))
            out["pairs"][name][year] = st
            print(f"{name:22} {year} weighted={st['weighted_agreement']:.3f} "
                  f"unweighted={st['unweighted_agreement']:.3f} kappa={st['unweighted_kappa']:.3f}",
                  flush=True)
    jsave(OUT, out)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
