"""
Phase 04 - query 46: did aggregation actually improve accuracy?

Priority 1 says prove it, do not assume it. Three comparisons, all on the same
spatially blocked folds:

  (a) Phase 03 seven-class model, scored as seven classes    - the baseline
  (b) Phase 03 seven-class model, scores collapsed to four    - same model,
      same folds, same test points, only the legend aggregated. Any change here
      is pure legend arithmetic, not a better classifier.
  (c) Phase 04 four-class model, trained and scored on four   - the rebuild.

If (c) beats (b), the rebuild earned something beyond relabelling. If (b) alone
matches the Phase 03 target, then the seven-class model was already carrying
the information and the legend was the problem. Either answer is a result.

Per-class precision, recall and F1 are reported for all three, because overall
accuracy can rise while one class collapses - the exact failure that Phase 03
suffered with cropland and open woody cover.

Output: data/_aggregation.json, tables/aggregation.tex-free.md is written by 50.
"""

import numpy as np

from p04_common import (CLASS4, DATA, SEVEN_TO4, load_json, save_json)

P3 = DATA.parent.parent / "analysis" / "data" / "_classification.json"
P4 = DATA / "_fourclass.json"
OUT = DATA / "_aggregation.json"

CLASS7 = {1: "dense_woody", 2: "open_woody", 3: "grassland", 4: "cropland",
          5: "bare", 6: "built", 7: "water_wetland"}


def strip_empty(m):
    """Drop a leading all-zero row/column, if present.

    Phase 03 matrices arrive as 8x8 with an empty row/col 0; a four-class
    matrix can arrive as 5x5 for the same reason. The check is generic so
    neither shape is assumed.
    """
    m = np.asarray(m, float)
    while m.shape[0] > 1 and not m[0, :].any() and not m[:, 0].any():
        m = m[1:, 1:]
    return m


def pool(folds):
    """Sum fold confusion matrices (rows = reference, cols = prediction)."""
    mats = [strip_empty(f["matrix"]) for f in folds]
    shapes = {m.shape for m in mats}
    if len(shapes) != 1:
        raise SystemExit(f"fold matrices disagree: {sorted(shapes)}")
    return np.sum(mats, axis=0)


def collapse(m7):
    """Collapse a 7x7 matrix onto the four classes, preserving the counts."""
    m4 = np.zeros((4, 4), float)
    for r in range(1, 8):
        cr = SEVEN_TO4[r] - 1
        for c in range(1, 8):
            cc = SEVEN_TO4[c] - 1
            m4[cr, cc] += m7[r - 1, c - 1]
    return m4


def metrics(m, names):
    """OA, kappa, and per-class precision / recall / F1 from a confusion matrix.

    Rows are reference, columns are prediction (the Earth Engine convention
    used throughout this project).
    """
    n = m.sum()
    diag = np.trace(m)
    oa = diag / n
    row = m.sum(axis=1)
    col = m.sum(axis=0)
    pe = float((row * col).sum() / (n * n))
    kappa = (oa - pe) / (1 - pe) if pe < 1 else float("nan")
    per = {}
    for i, name in enumerate(names):
        tp = m[i, i]
        prec = tp / col[i] if col[i] else float("nan")   # user's accuracy
        rec = tp / row[i] if row[i] else float("nan")    # producer's accuracy
        f1 = (2 * prec * rec / (prec + rec)
              if np.isfinite(prec) and np.isfinite(rec) and (prec + rec) else float("nan"))
        per[name] = {"n_ref": int(row[i]), "n_pred": int(col[i]),
                     "precision": round(float(prec), 4),
                     "recall": round(float(rec), 4),
                     "f1": round(float(f1), 4)}
    return {"n": int(n), "overall_accuracy": round(float(oa), 4),
            "kappa": round(float(kappa), 4), "per_class": per}


def main():
    d3 = load_json(P3)
    d4 = load_json(P4)
    out = {"query": "46_aggregation", "years": {}, "_note": [
        "rows = reference, columns = prediction",
        "per-class precision is the user's accuracy, recall the producer's",
        "all comparisons use the same spatially blocked 5-fold splits"]}

    for year in (2020, 2025):
        tag7 = f"{year}_full"
        if tag7 not in d3.get("cv", {}):
            print(f"   {year}: no Phase 03 CV - skipped", flush=True)
            continue
        m7 = pool(d3["cv"][tag7]["folds"])
        m4_from7 = collapse(m7)
        m4 = pool(d4["cv"][f"{year}_full"]["folds"])

        block = {
            "n_test": int(m7.sum()),
            "seven_class": metrics(m7, [CLASS7[i] for i in range(1, 8)])
            | {"matrix": m7.astype(int).tolist()},
            "collapsed_four": metrics(m4_from7, [CLASS4[i] for i in range(1, 5)])
            | {"matrix": m4_from7.astype(int).tolist()},
            "retrained_four": metrics(m4, [CLASS4[i] for i in range(1, 5)])
            | {"matrix": m4.astype(int).tolist()},
        }
        tag_sub = f"{year}_sub4"
        if tag_sub in d4.get("cv", {}):
            m4s = pool(d4["cv"][tag_sub]["folds"])
            block["retrained_four_subtype"] = (
                metrics(m4s, [CLASS4[i] for i in range(1, 5)])
                | {"matrix": m4s.astype(int).tolist()})

        b = block["seven_class"]["overall_accuracy"]
        c = block["collapsed_four"]["overall_accuracy"]
        r = block["retrained_four"]["overall_accuracy"]
        block["gain_from_collapse_only"] = round(c - b, 4)
        block["gain_from_retrain_over_collapse"] = round(r - c, 4)
        if "retrained_four_subtype" in block:
            s = block["retrained_four_subtype"]["overall_accuracy"]
            block["gain_from_subtype_retrain_over_collapse"] = round(s - c, 4)
            print(f"{year}: 7-class {b:.3f} -> collapsed {c:.3f} "
                  f"(+{c - b:.3f}) -> retrain coarse {r:.3f} -> "
                  f"retrain subtype {s:.3f} (+{s - c:.3f} vs collapse)",
                  flush=True)
        else:
            print(f"{year}: 7-class {b:.3f} -> collapsed {c:.3f} "
                  f"(+{c - b:.3f}) -> retrained {r:.3f} (+{r - c:.3f})", flush=True)
        out["years"][str(year)] = block

    save_json(OUT, out)
    print("wrote", OUT.name)


if __name__ == "__main__":
    main()
