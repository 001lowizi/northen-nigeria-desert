"""
Phase 05 - query 53: compile the independent reference labels.

Inputs (blind interpretation passes, JSON arrays or {"labels": [...]}):

    data/interpretation/pass1/*.json     first pass, every usable point
    data/interpretation/review/*.json    second blind pass on the review set
    data/interpretation/qc/adjudication.json   third pass on disagreements

Review set:
    * every pass-1 point with confidence "low" or uncertain=true, plus
    * a random 10 % of pass-1 medium/high points (seed 2027) for QC.

Rules (fixed in independent_reference_protocol.md):
    * not in review set -> pass-1 label
    * in review set, pass-1 and pass-2 agree -> accepted, lower confidence
    * in review set, they disagree -> adjudicated label if the third pass
      resolves it; otherwise uncertain=true, excluded from primary estimates
    * class null / unobservable -> excluded

Nothing here reads the map, Dynamic World or WorldCover labels.

Output: data/_reference_labels.json
        labels/reference_labels.csv
"""

import csv
import json
from pathlib import Path

import numpy as np

from p05_common import DATA, PHASE05, CLASS4_LONG, jload, jsave

INTERP = DATA / "interpretation"
SAMPLE = DATA / "_reference_sample.json"
EVID = DATA / "_evidence_metadata.json"
OUT = DATA / "_reference_labels.json"
LABEL_DIR = PHASE05 / "labels"
LABEL_DIR.mkdir(parents=True, exist_ok=True)
CSV_OUT = LABEL_DIR / "reference_labels.csv"
SEED = 2027
QC_FRACTION = 0.10


def load_pass(folder):
    out = {}
    for p in sorted((INTERP / folder).glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            print("WARN cannot parse", p.name, exc)
            continue
        recs = d.get("labels", d) if isinstance(d, dict) else d
        if not isinstance(recs, list):
            print("WARN unexpected structure", p.name)
            continue
        for r in recs:
            sid = r.get("sample_id")
            if sid:
                r = dict(r)
                r["_source_file"] = p.name
                out[sid] = r
    return out


def norm_class(v):
    if v is None or v == "" or (isinstance(v, str) and v.strip().lower() in
                                ("null", "none", "unobservable", "na", "n/a")):
        return None
    try:
        v = int(v)
    except Exception:  # noqa: BLE001
        return None
    return v if v in (1, 2, 3, 4) else None


def norm_conf(v):
    v = str(v or "medium").strip().lower()
    return v if v in ("high", "medium", "low") else "medium"


def norm_uncertain(v):
    if isinstance(v, bool):
        return v
    return str(v).strip().lower() in ("true", "1", "yes", "y")


def main():
    sample = jload(SAMPLE)
    evid = jload(EVID).get("points", {})
    pass1 = load_pass("pass1")
    review = load_pass("review")
    adj = {}
    for qp in sorted((INTERP / "qc").glob("*.json")):
        try:
            adj_raw = json.loads(qp.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            print("WARN cannot parse", qp.name, exc)
            continue
        recs = adj_raw.get("labels", adj_raw) if isinstance(adj_raw, dict) else adj_raw
        if isinstance(recs, dict):
            recs = list(recs.values())
        if not isinstance(recs, list):
            print("WARN unexpected adjudication structure", qp.name)
            continue
        for r in recs:
            if isinstance(r, dict) and r.get("sample_id"):
                adj[r["sample_id"]] = r

    all_rows = []
    for year in ("2020", "2025"):
        for r in sample["years"][year]["rows"]:
            all_rows.append(r)
    ids = [r["sample_id"] for r in all_rows]
    missing = [s for s in ids if s not in pass1]
    extra = [s for s in pass1 if s not in set(ids)]
    print(f"sample {len(ids)}; pass1 records {len(pass1)}; missing {len(missing)}; "
          f"unexpected {len(extra)}")
    if extra:
        print("   unexpected IDs:", extra[:10])

    # review set: all low / uncertain / unobservable + random 10% of rest
    rng = np.random.default_rng(SEED)
    review_required, qc_pool = [], []
    for sid in ids:
        p = pass1.get(sid)
        if p is None:
            continue
        c = norm_class(p.get("class"))
        conf = norm_conf(p.get("confidence"))
        unc = norm_uncertain(p.get("uncertain"))
        if c is None or conf == "low" or unc:
            review_required.append(sid)
        else:
            qc_pool.append(sid)
    n_qc = int(round(QC_FRACTION * len(qc_pool)))
    qc_ids = set(rng.choice(qc_pool, size=n_qc, replace=False).tolist()) if n_qc else set()
    review_ids = set(review_required) | qc_ids
    print(f"review required (low/uncertain/unobservable): {len(review_required)}; "
          f"random QC: {len(qc_ids)}; review records available: {len(review)}; "
          f"adjudication records: {len(adj)}")

    rows = []
    stats = {"n": 0, "n_pass1": 0, "n_review_set": 0, "n_review_done": 0,
             "n_agree": 0, "n_disagree": 0, "n_adjudicated": 0,
             "n_unresolved": 0, "n_uncertain": 0, "n_unobservable": 0,
             "n_excluded": 0, "by_year": {}}
    for r in all_rows:
        sid = r["sample_id"]
        year = str(r["year"])
        p = pass1.get(sid, {})
        p_class = norm_class(p.get("class"))
        p_conf = norm_conf(p.get("confidence"))
        p_unc = norm_uncertain(p.get("uncertain"))
        in_review = sid in review_ids
        rv = review.get(sid) if in_review else None
        rv_class = norm_class(rv.get("class")) if rv else None
        rv_conf = norm_conf(rv.get("confidence")) if rv else None
        rv_unc = norm_uncertain(rv.get("uncertain")) if rv else False
        adj_rec = adj.get(sid)
        adj_class = norm_class(adj_rec.get("class")) if adj_rec else None

        final = p_class
        final_conf = p_conf
        uncertain = bool(p_unc)
        unobservable = p_class is None
        rule = "pass1"
        review_status = "not_in_review"
        if in_review:
            if rv is None:
                review_status = "missing_review"
                # keep pass-1 but flag for transparency
                uncertain = uncertain or (p_conf == "low")
            else:
                review_status = "reviewed"
                stats["n_review_done"] += 1
                if rv_class == p_class and p_class is not None:
                    stats["n_agree"] += 1
                    rule = "review_agree"
                    # accept with the lower confidence
                    order = {"high": 2, "medium": 1, "low": 0}
                    final_conf = min(p_conf, rv_conf, key=lambda x: order[x])
                    uncertain = bool(p_unc or rv_unc) and final_conf == "low"
                else:
                    stats["n_disagree"] += 1
                    if adj_class is not None:
                        stats["n_adjudicated"] += 1
                        final = adj_class
                        final_conf = norm_conf(adj_rec.get("confidence", "low"))
                        uncertain = False
                        unobservable = False
                        rule = "adjudicated"
                    else:
                        stats["n_unresolved"] += 1
                        # unresolved disagreement: keep candidate but exclude
                        final_conf = "low"
                        uncertain = True
                        rule = "unresolved_disagreement"
        if unobservable:
            final = None
            uncertain = True
            final_conf = "low"
            rule = "unobservable" if p_class is None else rule
        if final is not None and uncertain:
            pass
        used = (final is not None) and (not uncertain)
        if uncertain and not unobservable:
            stats["n_uncertain"] += 1
        if unobservable:
            stats["n_unobservable"] += 1
        if not used:
            stats["n_excluded"] += 1

        ev = evid.get(sid, {})
        hr = ev.get("hr", {}) or {}
        s2 = ev.get("s2_wet", {}) or {}
        rows.append({
            "sample_id": sid, "year": int(year), "lat": r["lat"], "lon": r["lon"],
            "state": r["state"], "stratum": r["stratum"],
            "map_class": int(r["map_class"]),
            "weight_km2": r["weight_km2"],
            "stratum_area_km2": r["stratum_area_km2"], "m_hs": r["m_hs"],
            "pass1_class": p_class, "pass1_confidence": p_conf,
            "pass1_uncertain": p_unc, "pass1_evidence": p.get("evidence", ""),
            "in_review": bool(in_review), "review_reason":
                ("low/uncertain/unobservable" if sid in review_required
                 else "random_qc" if sid in qc_ids else None),
            "review_status": review_status,
            "review_class": rv_class, "review_confidence": rv_conf,
            "review_evidence": (rv or {}).get("evidence", ""),
            "adjudicated_class": adj_class,
            "adjudication_evidence": (adj_rec or {}).get("evidence", ""),
            "rule": rule,
            "ref_class": final,
            "ref_confidence": final_conf,
            "uncertain": bool(uncertain),
            "unobservable": bool(unobservable),
            "used_in_primary": bool(used),
            "hr_source": hr.get("release"), "hr_capture_date": hr.get("capture_date"),
            "hr_sensor": hr.get("sensor"), "hr_provider": hr.get("provider"),
            "hr_resolution_m": hr.get("resolution_m"),
            "hr_alignment": hr.get("alignment"),
            "hr_days_from_window": hr.get("days_from_target_window"),
            "s2_wet_window": "-".join(s2.get("window", [])) if s2.get("window") else None,
            "s2_valid_fraction": s2.get("valid_fraction"),
            "imagery_ok": bool(ev.get("imagery_ok")),
            # product labels kept for comparison only (never used for reference)
            "map_label": int(r["map_class"]),
            "dw20": r.get("phase04_ref20"), "dw25": r.get("phase04_ref25"),
            "dw21": r.get("phase04_ref21"), "wc21": r.get("phase04_wc21"),
            "parent_row_index": r.get("parent_row_index"),
        })
    stats["n"] = len(rows)
    stats["n_pass1"] = len(pass1)
    stats["n_review_set"] = len(review_ids)
    for y in ("2020", "2025"):
        sub = [r for r in rows if str(r["year"]) == y]
        stats["by_year"][y] = {
            "n": len(sub), "used": sum(1 for r in sub if r["used_in_primary"]),
            "excluded": sum(1 for r in sub if not r["used_in_primary"]),
            "uncertain": sum(1 for r in sub if r["uncertain"]),
            "uncertain_only": sum(1 for r in sub if r["uncertain"] and not r["unobservable"]),
            "unobservable": sum(1 for r in sub if r["unobservable"]),
            "unreviewed_required": sum(1 for r in sub if r["in_review"] and
                                       r["review_status"] == "missing_review"),
            "ref_counts": {str(c): sum(1 for r in sub if r["ref_class"] == c)
                           for c in (1, 2, 3, 4)},
            "map_vs_ref_agree": sum(1 for r in sub if r["used_in_primary"] and
                                    r["ref_class"] == r["map_class"]),
        }
    out = {"query": "53_reference_labels", "seed_qc": SEED,
           "qc_fraction": QC_FRACTION, "stats": stats, "rows": rows}
    jsave(OUT, out)
    fields = list(rows[0].keys())
    with open(CSV_OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(json.dumps(stats, indent=1))
    print("wrote", OUT, "and", CSV_OUT)


if __name__ == "__main__":
    main()
