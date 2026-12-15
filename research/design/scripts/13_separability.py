"""
Phase 02 - local separability analysis (zero Earth Engine calls).

Reads the stratified samples saved by query 11 and answers three questions:

  1. Are the seven classes spectrally separable at all, and which pairs fail?
     -> pairwise Jeffries-Matusita distance (ridge-regularised covariance)
  2. Does the two-season design actually help?
     -> nearest-centroid accuracy using dry-only, wet-only and both-season
        features on the same 2020 samples
  3. What does the expected confusion look like?
     -> confusion matrix, per-class precision/recall/F1

Labels are ESA WorldCover 2020 classes (transferred), so this measures whether
the spectral data can separate *WorldCover's definitions*. It is a necessary,
not sufficient, condition for the project legend - stated explicitly in the
report.

Outputs: research/design/scripts/_separability.json
"""

import itertools
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SRC = HERE / "_pilot_validation.json"
OUT = HERE / "_separability.json"

FEAT_BASE = ["B2", "B3", "B4", "B8", "B8A", "B11", "B12",
             "NDVI", "NDMI", "MNDWI", "BSI"]


def feats(window):
    return [f"{b}_{window}" for b in FEAT_BASE]


def load_samples():
    with open(SRC, encoding="utf-8") as fh:
        data = json.load(fh)
    return data.get("samples") or {}


def to_matrix(rows, names):
    X = np.array([[r.get(n, np.nan) for n in names] for r in rows], dtype=float)
    keep = np.isfinite(X).all(axis=1)
    return X[keep]


def split(X, y, frac=0.6, seed=0):
    rng = np.random.default_rng(seed)
    tr_idx, te_idx = [], []
    for c in np.unique(y):
        idx = np.where(y == c)[0]
        rng.shuffle(idx)
        n = int(round(frac * len(idx)))
        tr_idx.extend(idx[:n])
        te_idx.extend(idx[n:])
    return X[tr_idx], y[tr_idx], X[te_idx], y[te_idx]


def nearest_centroid(Xtr, ytr, Xte):
    classes = np.unique(ytr)
    cents = np.vstack([Xtr[ytr == c].mean(axis=0) for c in classes])
    d = ((Xte[:, None, :] - cents[None, :, :]) ** 2).sum(axis=2)
    return classes[d.argmin(axis=1)], classes


def confusion(yte, pred, classes):
    mat = np.zeros((len(classes), len(classes)), dtype=int)
    pos = {c: i for i, c in enumerate(classes)}
    for t, p in zip(yte, pred):
        mat[pos[t], pos[p]] += 1
    return mat


def prf(mat, classes):
    out = {}
    for i, c in enumerate(classes):
        tp = mat[i, i]
        fp = mat[:, i].sum() - tp
        fn = mat[i, :].sum() - tp
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        out[c] = {"precision": prec, "recall": rec, "f1": f1,
                  "support": int(mat[i, :].sum())}
    return out


def bhattacharyya(A, B):
    """Bhattacharyya distance between two sample sets (ridge-stabilised).

    Reported alongside the JM distance because the JM transform
    sqrt(2*(1-exp(-B))) SATURATES at sqrt(2) ~ 1.414: two completely
    different classes (water vs bare) and two merely different classes can
    both print ~1.41. B itself does not saturate and is the honest ranking
    statistic; JM is kept only for comparability with the literature.
    """
    mu1, mu2 = A.mean(0), B.mean(0)
    S1 = np.cov(A, rowvar=False)
    S2 = np.cov(B, rowvar=False)
    S = 0.5 * (S1 + S2)
    d = S.shape[0]
    lam = 1e-3 * np.trace(S) / d
    S = S + lam * np.eye(d)
    S1 = S1 + lam * np.eye(d)
    S2 = S2 + lam * np.eye(d)
    delta = mu1 - mu2
    b = 0.125 * delta @ np.linalg.solve(S, delta) \
        + 0.5 * np.log(np.linalg.det(S) / np.sqrt(np.linalg.det(S1) * np.linalg.det(S2)))
    return float(max(b, 0.0))


def jm_from_b(b):
    return float(np.sqrt(2 * (1 - np.exp(-b))))


def main():
    samples = load_samples()
    if not samples:
        raise SystemExit("no samples found - run query 11 first")

    classes = [c for c, v in samples.items() if len(v) >= 30]
    print(f"classes with >=30 samples: {classes}")

    # ---------------- Q2: does the season pair help? (2020 only)
    names = feats("dry2020") + feats("wet2020")
    X = np.vstack([to_matrix(samples[c], names) for c in classes])
    y = np.concatenate([[c] * len(to_matrix(samples[c], names)) for c in classes])

    results = {
        "classes": classes,
        "n_samples": {c: int((y == c).sum()) for c in classes},
        "season_tests": {},
        "jm": {},
        "confusion": {},
    }

    feature_sets = {
        "dry_only": feats("dry2020"),
        "wet_only": feats("wet2020"),
        "both_seasons": names,
    }
    for name, subset in feature_sets.items():
        idx = [names.index(n) for n in subset]
        Xs = X[:, idx]
        Xtr, ytr, Xte, yte = split(Xs, y, 0.6, seed=42)
        mu, sd = Xtr.mean(0), Xtr.std(0)
        sd[sd == 0] = 1
        Xtr_s, Xte_s = (Xtr - mu) / sd, (Xte - mu) / sd
        pred, cls = nearest_centroid(Xtr_s, ytr, Xte_s)
        acc = float((pred == yte).mean())
        results["season_tests"][name] = {"accuracy": acc,
                                         "n_features": len(subset),
                                         "n_test": int(len(yte))}
        print(f"{name:>14}: nearest-centroid accuracy = {acc:.3f} "
              f"({len(subset)} features, n_test={len(yte)})")

    # ---------------- confusion for the both-season model (2020)
    Xtr, ytr, Xte, yte = split(X, y, 0.6, seed=42)
    mu, sd = Xtr.mean(0), Xtr.std(0)
    sd[sd == 0] = 1
    pred, cls = nearest_centroid((Xtr - mu) / sd, ytr, (Xte - mu) / sd)
    mat = confusion(yte, pred, cls)
    results["confusion"] = {
        "classes": [str(c) for c in cls],
        "matrix": mat.tolist(),
        "per_class": prf(mat, cls),
        "overall_accuracy": float(np.trace(mat) / mat.sum()),
        "macro_f1": float(np.mean([v["f1"] for v in prf(mat, cls).values()])),
    }
    print(f"\noverall accuracy (both seasons, nearest centroid): "
          f"{results['confusion']['overall_accuracy']:.3f}; "
          f"macro F1 {results['confusion']['macro_f1']:.3f}")

    print("\nconfusion matrix (rows = WorldCover label, cols = predicted):")
    print("            " + "".join(f"{c[:10]:>12}" for c in cls))
    for i, c in enumerate(cls):
        print(f"{c[:11]:>12}" + "".join(f"{v:>12}" for v in mat[i]))

    print("\nper-class:")
    for c, m in results["confusion"]["per_class"].items():
        print(f"  {c:<12} P={m['precision']:.2f} R={m['recall']:.2f} "
              f"F1={m['f1']:.2f} n={m['support']}")

    # ---------------- Q1: pairwise separability (both seasons, full samples)
    print("\npairwise separability (B = Bhattacharyya, unsaturated; JM saturates at 1.414):")
    jm = {}
    rows_b = []
    for a, b in itertools.combinations(classes, 2):
        A = to_matrix(samples[a], names)
        B = to_matrix(samples[b], names)
        dist_b = bhattacharyya(A, B)
        dist_jm = jm_from_b(dist_b)
        jm[f"{a}|{b}"] = {"bhattacharyya": dist_b, "jm": dist_jm,
                          "saturated": dist_jm > 1.40}
        rows_b.append((dist_b, a, b, dist_jm))
    for dist_b, a, b, dist_jm in sorted(rows_b):
        flag = "  <-- WEAK" if dist_b < 2.0 else ("  <- moderate" if dist_b < 4.0 else "")
        sat = " (JM saturated)" if dist_jm > 1.40 else ""
        print(f"  {a:<11} vs {b:<11} B={dist_b:7.2f}  JM={dist_jm:.3f}{flag}{sat}")
    results["jm"] = jm
    results["separability_ranking"] = [
        {"pair": f"{a}|{b}", "bhattacharyya": dist_b, "jm": dist_jm}
        for dist_b, a, b, dist_jm in sorted(rows_b)
    ]

    # ---------------- per-class spectral signature (descriptive only)
    sig = {}
    KEY = ["B2", "B4", "B8", "B11", "B12", "NDVI", "NDMI", "MNDWI", "BSI"]
    for c in classes:
        sig[c] = {}
        for w in ["dry2020", "wet2020"]:
            for band in KEY:
                vals = np.array([r.get(f"{band}_{w}", np.nan)
                                 for r in samples[c]], dtype=float)
                vals = vals[np.isfinite(vals)]
                sig[c][f"{band}_{w}"] = {
                    "mean": float(vals.mean()) if len(vals) else None,
                    "sd": float(vals.std()) if len(vals) else None,
                }
    results["spectral_signature"] = sig

    # ---------------- per-class seasonal NDVI
    ndvi = {}
    for c in classes:
        rows = samples[c]
        def mean_of(col):
            vals = np.array([r.get(col, np.nan) for r in rows], dtype=float)
            vals = vals[np.isfinite(vals)]
            return float(vals.mean()) if len(vals) else float("nan")
        ndvi[c] = {
            "ndvi_dry2020": mean_of("NDVI_dry2020"),
            "ndvi_wet2020": mean_of("NDVI_wet2020"),
            "ndvi_dry2025": mean_of("NDVI_dry2025"),
            "ndvi_wet2025": mean_of("NDVI_wet2025"),
        }
        d = ndvi[c]
        print(f"  {c:<12} NDVI dry/wet 2020 = {d['ndvi_dry2020']:.3f} / "
              f"{d['ndvi_wet2020']:.3f}   contrast = "
              f"{d['ndvi_wet2020'] - d['ndvi_dry2020']:+.3f}")
    results["ndvi_by_class"] = ndvi

    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, default=str)
    print(f"\nSaved -> {OUT}")


if __name__ == "__main__":
    main()
