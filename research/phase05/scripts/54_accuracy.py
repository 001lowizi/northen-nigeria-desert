"""
Phase 05 - query 54: design-based accuracy of the RF map against the independent
visual reference, independent design-based areas, and sensitivity bounds.

Design: two-phase stratified sample, m_hs = 16 points per stratum
(state x RF map class, 28 strata), weight A_hs / m_hs. Points flagged
uncertain or unobservable are excluded from the primary estimates; within each
stratum the weights of the remaining points are renormalised to A_hs / m_used.
Sensitivity bounds put every excluded point at its best (correct) and worst
(incorrect) case.

Uncertainty: 2,000 stratified bootstrap resamples (points resampled with
replacement within stratum; the exclusion status of a drawn point is fixed).

Output: data/_accuracy.json
        confusion/weighted_confusion_2020.csv, weighted_confusion_2025.csv
        confusion/count_confusion_2020.csv, count_confusion_2025.csv
        accuracy/accuracy_stats.csv, accuracy/independent_areas.csv
"""

import csv
from pathlib import Path

import numpy as np

from p05_common import DATA, PHASE05, CLASS4, CLASS4_LONG, jload, jsave

LABELS = DATA / "_reference_labels.json"
PRODUCT_LABELS = DATA / "_product_sample_labels.json"
P4_SAMPLE = PHASE05.parent / "phase04" / "data" / "_probability_sample.json"
P4_MAPS = PHASE05.parent / "phase04" / "data" / "_fourclass_maps.json"
OUT = DATA / "_accuracy.json"
CONF_DIR = PHASE05 / "confusion"
ACC_DIR = PHASE05 / "accuracy"
for d in (CONF_DIR, ACC_DIR):
    d.mkdir(parents=True, exist_ok=True)

N_BOOT = 2000
SEED = 2026
CLASSES = [1, 2, 3, 4]


def matrix_metrics(C):
    """C: 4x4 array, rows map class, cols reference class (area units)."""
    tot = C.sum()
    if tot <= 0:
        return {}
    row = C.sum(axis=1)
    col = C.sum(axis=0)
    tp = np.diag(C)
    oa = tp.sum() / tot
    pe = float(np.sum(row * col) / (tot * tot))
    kappa = (oa - pe) / (1 - pe) if pe < 1 else float("nan")
    per = {}
    for i, c in enumerate(CLASSES):
        ua = tp[i] / row[i] if row[i] > 0 else float("nan")
        pa = tp[i] / col[i] if col[i] > 0 else float("nan")
        f1 = 2 * ua * pa / (ua + pa) if (ua + pa) > 0 and np.isfinite(ua + pa) else float("nan")
        per[str(c)] = {"ua": float(ua), "pa": float(pa), "f1": float(f1)}
    return {"oa": float(oa), "kappa": float(kappa), "per_class": per,
            "area_km2": float(tot),
            "map_area_km2": {str(c): float(row[i]) for i, c in enumerate(CLASSES)},
            "ref_area_km2": {str(c): float(col[i]) for i, c in enumerate(CLASSES)}}


def weighted_confusion(rows, weights, field="ref_class"):
    C = np.zeros((4, 4), float)
    N = np.zeros((4, 4), int)
    for r, w in zip(rows, weights):
        if r[field] is None or not w or w <= 0:
            continue
        i, j = int(r["map_class"]) - 1, int(r[field]) - 1
        C[i, j] += w
        N[i, j] += 1
    return C, N


def boot_once(strata, rng, field="ref_class"):
    """One stratified bootstrap replicate; returns C and total area."""
    C = np.zeros((4, 4), float)
    tot_area = 0.0
    for hs, block in strata.items():
        rows = block["rows"]
        used = block["used"]
        m = len(rows)
        A = block["area"]
        idx = rng.integers(0, m, m)
        draw_used = [i for i in idx if used[i]]
        if not draw_used:
            continue
        w = A / len(draw_used)
        for i in draw_used:
            r = rows[i]
            if r[field] is None:
                continue
            C[int(r["map_class"]) - 1, int(r[field]) - 1] += w
            tot_area += w
    return C, tot_area


def boot_product(strata, rng, field):
    """Stratified bootstrap for a product-vs-reference confusion matrix.

    Rows are the product class in `field`, columns are the independent
    reference class. Weights are renormalised to A_hs / m_used within stratum.
    """
    C = np.zeros((4, 4), float)
    for hs, block in strata.items():
        rows = block["rows"]
        used = block["used"]
        m = len(rows)
        A = block["area"]
        idx = rng.integers(0, m, m)
        draw_used = [i for i in idx if used[i]]
        if not draw_used:
            continue
        w = A / len(draw_used)
        for i in draw_used:
            r = rows[i]
            if r.get(field) is None or r.get("ref_class") is None:
                continue
            C[int(r[field]) - 1, int(r["ref_class"]) - 1] += w
    return C


def ci(vals):
    vals = np.asarray([v for v in vals if np.isfinite(v)], float)
    if len(vals) == 0:
        return [None, None]
    return [round(float(np.percentile(vals, 2.5)), 4),
            round(float(np.percentile(vals, 97.5)), 4)]


def write_matrix_csv(path, M, fmt="{:.1f}"):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["map_class"] + [f"ref_{CLASS4[c]}" for c in CLASSES] + ["row_total"])
        for i, c in enumerate(CLASSES):
            w.writerow([CLASS4[c]] + [fmt.format(M[i, j]) for j in range(4)]
                       + [fmt.format(M[i].sum())])
        w.writerow(["col_total"] + [fmt.format(M[:, j].sum()) for j in range(4)]
                   + [fmt.format(M.sum())])


def main():
    labels = jload(LABELS)
    rows_all = labels["rows"]
    sample = jload(P4_SAMPLE)
    maps = jload(P4_MAPS)
    prod = jload(PRODUCT_LABELS)
    wc20 = {}
    for year in ("2020", "2025"):
        for st, lst in prod["years"][year].items():
            for r in lst:
                wc20[r["idx"]] = int(r["wc20"])
    for r in rows_all:
        r["wc20"] = wc20.get(r.get("parent_row_index"))
    by_year = {y: [r for r in rows_all if str(r["year"]) == y] for y in ("2020", "2025")}

    out = {"query": "54_accuracy", "n_boot": N_BOOT, "seed": SEED,
           "note": ("independent visual reference; design-based estimates with "
                    "two-phase weights A_hs/m_hs, uncertain/unobservable excluded "
                    "and renormalised within stratum"),
           "years": {}, "products_vs_reference": {}, "change": {}}
    boot_oa = {}
    boot_area = {}
    boot_mats = {}
    acc_csv_rows = []

    for year in ("2020", "2025"):
        rows = by_year[year]
        strata = {}
        for r in rows:
            hs = r["stratum"]
            b = strata.setdefault(hs, {"rows": [], "used": [], "area": float(r["stratum_area_km2"]),
                                       "m": 0})
            b["rows"].append(r)
            b["used"].append(bool(r["used_in_primary"]))
            b["m"] += 1
        weights = []
        for r in rows:
            b = strata[r["stratum"]]
            m_used = sum(b["used"])
            weights.append(float(r["stratum_area_km2"]) / m_used
                           if r["used_in_primary"] and m_used > 0 else 0.0)
        C, N = weighted_confusion(rows, weights)
        met = matrix_metrics(C)
        # unweighted sample confusion metrics for transparency
        met_u = matrix_metrics(N.astype(float))
        # excluded points and design-weight bounds
        excl_w = []
        used_ok_w = 0.0
        used_total_w = 0.0
        for r, b in zip(rows, [strata[r["stratum"]] for r in rows]):
            w_design = b["area"] / b["m"]
            if r["used_in_primary"]:
                used_total_w += w_design
                if int(r["map_class"]) == int(r["ref_class"]):
                    used_ok_w += w_design
            else:
                excl_w.append((r, w_design))
        total_area_design = sum(b["area"] for b in strata.values())
        excl_area = sum(w for _, w in excl_w)
        oa_best = (used_ok_w + excl_area) / total_area_design
        oa_worst = used_ok_w / total_area_design
        # class-area bounds with design weights
        area_bounds = {}
        for c in CLASSES:
            lo = sum(b["area"] / b["m"] for r, b in zip(rows, [strata[r["stratum"]] for r in rows])
                     if r["used_in_primary"] and int(r["ref_class"]) == c)
            hi = lo + excl_area
            area_bounds[str(c)] = {"lower_km2": round(lo, 1), "upper_km2": round(hi, 1)}
        # bootstrap
        rng = np.random.default_rng(SEED + int(year))
        b_oa, b_kappa = [], []
        b_area = {c: [] for c in CLASS4}
        b_ua = {c: [] for c in CLASS4}
        b_pa = {c: [] for c in CLASS4}
        b_f1 = {c: [] for c in CLASS4}
        mats = []
        for _ in range(N_BOOT):
            Cb, _ = boot_once(strata, rng)
            mats.append(Cb)
            mb = matrix_metrics(Cb)
            if not mb:
                continue
            b_oa.append(mb["oa"])
            b_kappa.append(mb["kappa"])
            for c in CLASS4:
                b_area[c].append(mb["ref_area_km2"][str(c)])
                b_ua[c].append(mb["per_class"][str(c)]["ua"])
                b_pa[c].append(mb["per_class"][str(c)]["pa"])
                b_f1[c].append(mb["per_class"][str(c)]["f1"])
        boot_oa[year] = b_oa
        boot_area[year] = b_area
        boot_mats[year] = mats
        met["oa_ci95"] = ci(b_oa)
        met["kappa_ci95"] = ci(b_kappa)
        for c in CLASSES:
            met["per_class"][str(c)].update({
                "ua_ci95": ci(b_ua[c]), "pa_ci95": ci(b_pa[c]),
                "f1_ci95": ci(b_f1[c]),
                "ref_area_ci95_km2": [round(float(np.percentile(b_area[c], 2.5)), 1),
                                      round(float(np.percentile(b_area[c], 97.5)), 1)],
            })
        # sensitivity: exclude low-confidence accepted points too
        w_strict = []
        strata_used = {hs: sum(1 for r, u in zip(b["rows"], b["used"])
                               if u and r["ref_confidence"] in ("high", "medium"))
                       for hs, b in strata.items()}
        for r in rows:
            ok = r["used_in_primary"] and r["ref_confidence"] in ("high", "medium")
            w_strict.append(float(r["stratum_area_km2"]) / strata_used[r["stratum"]]
                            if ok and strata_used[r["stratum"]] > 0 else 0.0)
        Cs, Ns = weighted_confusion(rows, w_strict)
        met_strict = matrix_metrics(Cs)
        met["sensitivity"] = {
            "n_excluded": int(sum(1 for r in rows if not r["used_in_primary"])),
            "excluded_share": round(sum(1 for r in rows if not r["used_in_primary"]) / len(rows), 4),
            "excluded_area_share_design": round(excl_area / total_area_design, 4),
            "excluded_by_map_class": {str(c): int(sum(1 for r in rows if not r["used_in_primary"]
                                                       and int(r["map_class"]) == c))
                                      for c in CLASSES},
            "oa_bounds_excluded_all_wrong_or_all_correct": [round(oa_worst, 4), round(oa_best, 4)],
            "area_bounds_excluded_km2": area_bounds,
            "strict_high_medium_only": {
                "oa": round(met_strict.get("oa", float("nan")), 4),
                "kappa": round(met_strict.get("kappa", float("nan")), 4),
                "n_used": int(sum(1 for r in rows if r["used_in_primary"]
                                  and r["ref_confidence"] in ("high", "medium"))),
                "ref_area_km2": {k: round(v, 1) for k, v in
                                 met_strict.get("ref_area_km2", {}).items()},
            },
            "unweighted_sample_oa": round(met_u.get("oa", float("nan")), 4),
            "unweighted_sample_kappa": round(met_u.get("kappa", float("nan")), 4),
        }
        met["n_sampled"] = len(rows)
        met["n_used"] = int(sum(1 for r in rows if r["used_in_primary"]))
        met["confidence_counts_used"] = {k: int(sum(1 for r in rows if r["used_in_primary"]
                                                   and r["ref_confidence"] == k))
                                         for k in ("high", "medium", "low")}
        met["weighted_matrix_km2"] = [[round(float(x), 1) for x in row] for row in C]
        met["count_matrix"] = N.tolist()
        out["years"][year] = met
        # CSV outputs
        write_matrix_csv(CONF_DIR / f"weighted_confusion_{year}.csv", C)
        write_matrix_csv(CONF_DIR / f"count_confusion_{year}.csv", N, fmt="{:d}")
        print(f"{year}: n={met['n_sampled']} used={met['n_used']} "
              f"OA={met['oa']:.3f} [{met['oa_ci95'][0]:.3f},{met['oa_ci95'][1]:.3f}] "
              f"kappa={met['kappa']:.3f}", flush=True)
        for c in CLASSES:
            pc = met["per_class"][str(c)]
            print(f"   {CLASS4_LONG[c]:11} UA={pc['ua']:.3f} PA={pc['pa']:.3f} "
                  f"F1={pc['f1']:.3f} ref area={met['ref_area_km2'][str(c)]:,.0f} "
                  f"[{pc['ref_area_ci95_km2'][0]:,.0f},{pc['ref_area_ci95_km2'][1]:,.0f}]",
                  flush=True)

    # ---------------- products vs reference (same sample and weights)
    def product_weights(rows):
        strata = {}
        for r in rows:
            b = strata.setdefault(r["stratum"], {"rows": [], "used": [], "area": float(r["stratum_area_km2"])})
            b["rows"].append(r)
            b["used"].append(bool(r["used_in_primary"]))
        w = []
        for r in rows:
            b = strata[r["stratum"]]
            mu = sum(b["used"])
            w.append(float(r["stratum_area_km2"]) / mu if r["used_in_primary"] and mu else 0.0)
        return w, strata

    for year, fields in (("2020", {"RF": "map_class", "DW2020": "dw20", "WC2020": "wc20",
                                   "WC2021": "wc21", "DW2021": "dw21"}),
                         ("2025", {"RF": "map_class", "DW2025": "dw25", "WC2021": "wc21",
                                   "WC2020": "wc20", "DW2020": "dw20"})):
        rows = by_year[year]
        w, strata = product_weights(rows)
        block = {}
        for name, field in fields.items():
            C = np.zeros((4, 4), float)
            for r, wt in zip(rows, w):
                if r["ref_class"] is None or r.get(field) is None:
                    continue
                C[int(r[field]) - 1, int(r["ref_class"]) - 1] += wt
            met = matrix_metrics(C)
            if not met:
                continue
            rng = np.random.default_rng(SEED + 77 + int(year))
            b_oa, b_area = [], {c: [] for c in CLASS4}
            for _ in range(500):
                Cb = boot_product(strata, rng, field=field)
                mb = matrix_metrics(Cb)
                if mb:
                    b_oa.append(mb["oa"])
                    for c in CLASS4:
                        b_area[c].append(mb["map_area_km2"][str(c)])
            met["oa_ci95"] = ci(b_oa)
            met["product_area_ci95_km2"] = {
                str(c): [round(float(np.percentile(b_area[c], 2.5)), 1),
                         round(float(np.percentile(b_area[c], 97.5)), 1)]
                for c in CLASSES}
            block[name] = met
            print(f"{year} {name:7} vs ref: OA={met['oa']:.3f} "
                  f"[{met['oa_ci95'][0]:.3f},{met['oa_ci95'][1]:.3f}]", flush=True)
        out["products_vs_reference"][year] = block

    # ---------------- independent area change 2020 -> 2025
    ch = {}
    for c in CLASSES:
        b20, b25 = np.asarray(boot_area["2020"][c]), np.asarray(boot_area["2025"][c])
        a20 = out["years"]["2020"]["ref_area_km2"][str(c)]
        a25 = out["years"]["2025"]["ref_area_km2"][str(c)]
        n = min(len(b20), len(b25))
        diff = b25[:n] - b20[:n]
        ch[str(c)] = {
            "ref_area_2020_km2": round(a20, 1), "ref_area_2025_km2": round(a25, 1),
            "change_km2": round(a25 - a20, 1),
            "change_ci95_km2": [round(float(np.percentile(diff, 2.5)), 1),
                                round(float(np.percentile(diff, 97.5)), 1)],
            "change_pct_of_2020": round(100 * (a25 - a20) / a20, 2) if a20 else None,
        }
    n = min(len(boot_oa["2020"]), len(boot_oa["2025"]))
    d_oa = np.asarray(boot_oa["2025"][:n]) - np.asarray(boot_oa["2020"][:n])
    ch["oa_change"] = {
        "oa_2020": round(out["years"]["2020"]["oa"], 4),
        "oa_2025": round(out["years"]["2025"]["oa"], 4),
        "change": round(out["years"]["2025"]["oa"] - out["years"]["2020"]["oa"], 4),
        "change_ci95": [round(float(np.percentile(d_oa, 2.5)), 4),
                        round(float(np.percentile(d_oa, 97.5)), 4)],
    }
    out["change"] = ch
    print("change (independent reference):")
    for c in CLASSES:
        print(f"   {CLASS4_LONG[c]:11} {ch[str(c)]['change_km2']:+,.0f} "
              f"[{ch[str(c)]['change_ci95_km2'][0]:+,.0f},{ch[str(c)]['change_ci95_km2'][1]:+,.0f}]")
    print("   OA change", ch["oa_change"])
    jsave(OUT, out)

    # ---------------- CSV tables
    with open(ACC_DIR / "accuracy_stats.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["year", "class", "n_sampled", "n_used", "oa", "oa_lo", "oa_hi",
                    "kappa", "kappa_lo", "kappa_hi", "ua", "ua_lo", "ua_hi",
                    "pa", "pa_lo", "pa_hi", "f1", "f1_lo", "f1_hi",
                    "ref_area_km2", "ref_area_lo", "ref_area_hi"])
        for year in ("2020", "2025"):
            met = out["years"][year]
            for c in CLASSES:
                pc = met["per_class"][str(c)]
                w.writerow([year, CLASS4_LONG[c], met["n_sampled"], met["n_used"],
                            round(met["oa"], 4), met["oa_ci95"][0], met["oa_ci95"][1],
                            round(met["kappa"], 4), met["kappa_ci95"][0], met["kappa_ci95"][1],
                            round(pc["ua"], 4), pc["ua_ci95"][0], pc["ua_ci95"][1],
                            round(pc["pa"], 4), pc["pa_ci95"][0], pc["pa_ci95"][1],
                            round(pc["f1"], 4), pc["f1_ci95"][0], pc["f1_ci95"][1],
                            round(met["ref_area_km2"][str(c)], 1),
                            pc["ref_area_ci95_km2"][0], pc["ref_area_ci95_km2"][1]])
    with open(ACC_DIR / "independent_areas.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["class", "ref_2020_km2", "ref_2020_lo", "ref_2020_hi",
                    "ref_2025_km2", "ref_2025_lo", "ref_2025_hi",
                    "change_km2", "change_lo", "change_hi", "change_pct_2020",
                    "phase04_dw_2020_km2", "phase04_dw_2025_km2",
                    "phase04_change_km2", "map_2020_km2", "map_2025_km2"])
        e20, e25 = sample["estimates"]["2020"], sample["estimates"]["2025"]
        for c in CLASSES:
            m20 = out["years"]["2020"]
            m25 = out["years"]["2025"]
            p20 = e20["area_km2"].get(str(c), e20["area_km2"].get(c))
            p25 = e25["area_km2"].get(str(c), e25["area_km2"].get(c))
            w.writerow([CLASS4_LONG[c],
                        round(m20["ref_area_km2"][str(c)], 1),
                        m20["per_class"][str(c)]["ref_area_ci95_km2"][0],
                        m20["per_class"][str(c)]["ref_area_ci95_km2"][1],
                        round(m25["ref_area_km2"][str(c)], 1),
                        m25["per_class"][str(c)]["ref_area_ci95_km2"][0],
                        m25["per_class"][str(c)]["ref_area_ci95_km2"][1],
                        ch[str(c)]["change_km2"], ch[str(c)]["change_ci95_km2"][0],
                        ch[str(c)]["change_ci95_km2"][1], ch[str(c)]["change_pct_of_2020"],
                        p20, p25,
                        round(p25 - p20, 1) if p20 is not None and p25 is not None else None,
                        maps["years"]["2020"]["areas_km2"].get(str(c)),
                        maps["years"]["2025"]["areas_km2"].get(str(c))])
    print("wrote", OUT, "and CSV tables")


if __name__ == "__main__":
    main()
