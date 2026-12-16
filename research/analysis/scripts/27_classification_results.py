"""
Phase 03 - query 27: classification accuracy, pooled across spatial folds.

No Earth Engine calls. Reads _classification.json, pools the five blocked
confusion matrices, and reports the numbers the brief requires:

    overall accuracy, kappa, producer/consumer accuracy and F1 per class,
    and the same table for the spectral-only feature set so the effect of
    texture + GHSL can be seen rather than asserted.

Also draws the two confusion matrices (absolute and row-normalised).
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
FIGS = HERE.parent / "figures"

CLASSES = {1: "dense_woody", 2: "open_woody", 3: "grassland", 4: "cropland",
           5: "bare", 6: "built", 7: "water_wetland"}
SHORT = {1: "Dense\nwoody", 2: "Open\nwoody", 3: "Grass-\nland", 4: "Crop-\nland",
         5: "Bare", 6: "Built", 7: "Water/\nwetland"}

plt.rcParams.update({"font.size": 8.5, "savefig.dpi": 300, "savefig.bbox": "tight",
                     "axes.spines.top": False, "axes.spines.right": False})


def pooled(cv_entry):
    """Sum the fold matrices. EE returns rows = reference, columns = mapped.

    Earth Engine emits an 8x8 matrix ordered 0..7 even though no sample carries
    class 0 (the legend is 1..7); the spare row/column is empty. It is verified
    to be empty and stripped, otherwise every per-class label is shifted by one
    - which silently reported dense_woody as having no samples.
    """
    mats = [np.asarray(f["matrix"], dtype=float) for f in cv_entry["folds"]]
    n = mats[0].shape[0]
    mats = [m for m in mats if m.shape == (n, n)]
    if n == 8 and all(m[0, :].sum() == 0 and m[:, 0].sum() == 0 for m in mats):
        mats = [m[1:, 1:] for m in mats]
    return sum(mats)


def metrics(cm):
    """Per-class precision, recall, F1 from an actual x predicted matrix."""
    tp = np.diag(cm)
    actual = cm.sum(axis=1)
    pred = cm.sum(axis=0)
    recall = np.divide(tp, actual, out=np.zeros_like(tp), where=actual > 0)
    precision = np.divide(tp, pred, out=np.zeros_like(tp), where=pred > 0)
    f1 = np.divide(2 * precision * recall, precision + recall,
                   out=np.zeros_like(tp), where=(precision + recall) > 0)
    oa = tp.sum() / cm.sum()
    pe = (actual * pred).sum() / (cm.sum() ** 2)
    kappa = (oa - pe) / (1 - pe) if pe < 1 else float("nan")
    return {"oa": float(oa), "kappa": float(kappa),
            "precision": precision, "recall": recall, "f1": f1,
            "n": int(cm.sum())}


def report(cv, key):
    if key not in cv:
        return None
    cm = pooled(cv[key])
    m = metrics(cm)
    classes = sorted(CLASSES)
    rows = []
    for i, c in enumerate(classes):
        if i >= cm.shape[0]:
            break
        rows.append({"class": c, "name": CLASSES[c],
                     "precision": round(float(m["precision"][i]), 3),
                     "recall": round(float(m["recall"][i]), 3),
                     "f1": round(float(m["f1"][i]), 3),
                     "n": int(cm[i].sum())})
    return {"tag": key, "oa": round(m["oa"], 4), "kappa": round(m["kappa"], 4),
            "n": m["n"], "per_class": rows, "matrix": cm.tolist()}


def draw(cm, classes, path, title, normalise=True):
    n = cm.shape[0]
    data = cm / np.maximum(cm.sum(axis=1, keepdims=True), 1) if normalise else cm
    fig, ax = plt.subplots(figsize=(5.4, 4.6))
    im = ax.imshow(data, cmap="Blues", vmin=0, vmax=1 if normalise else None)
    for i in range(n):
        for j in range(n):
            v = data[i, j]
            if v <= 0.005:
                continue
            txt = f"{v:.2f}" if normalise else f"{int(v)}"
            ax.text(j, i, txt, ha="center", va="center", fontsize=6.6,
                    color="white" if v > (0.55 if normalise else 0.55 * data.max()) else "#222222")
    ax.set_xticks(range(n))
    ax.set_yticks(range(n))
    ax.set_xticklabels([SHORT.get(c, str(c)) for c in classes[:n]], fontsize=7)
    ax.set_yticklabels([SHORT.get(c, str(c)) for c in classes[:n]], fontsize=7)
    ax.set_xlabel("mapped class")
    ax.set_ylabel("reference class")
    ax.set_title(title, fontsize=9.5, loc="left")
    fig.colorbar(im, ax=ax, fraction=0.04, pad=0.03,
                 label="row proportion" if normalise else "pixels")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    print(f"  -> {path.name}")


if __name__ == "__main__":
    d = json.loads((DATA / "_classification.json").read_text(encoding="utf-8"))
    cv = d["cv"]
    print("available cv tags:", list(cv))

    out = {"method": d["method"], "results": {}}
    for key in cv:
        r = report(cv, key)
        if r:
            out["results"][key] = r
            print(f"\n{key}: OA={r['oa']:.3f} kappa={r['kappa']:.3f} n={r['n']}")
            print(f"  {'class':18s} {'prec':>6s} {'rec':>6s} {'F1':>6s} {'n':>6s}")
            for p in r["per_class"]:
                print(f"  {p['name']:18s} {p['precision']:6.2f} {p['recall']:6.2f} "
                      f"{p['f1']:6.2f} {p['n']:6d}")

    if "2025_full" in out["results"]:
        cm = np.asarray(out["results"]["2025_full"]["matrix"])
        draw(cm, sorted(CLASSES), FIGS / "fig_confusion_2025_full.png",
             "2025, full feature set (texture + GHSL)\n"
             f"OA {out['results']['2025_full']['oa']:.2f}, "
             f"kappa {out['results']['2025_full']['kappa']:.2f}, row-normalised")
    if "2025_spectral" in out["results"]:
        cm = np.asarray(out["results"]["2025_spectral"]["matrix"])
        draw(cm, sorted(CLASSES), FIGS / "fig_confusion_2025_spectral.png",
             "2025, spectral features only\n"
             f"OA {out['results']['2025_spectral']['oa']:.2f}, "
             f"kappa {out['results']['2025_spectral']['kappa']:.2f}, row-normalised")

    # compact feature-set comparison
    if "2025_full" in out["results"] and "2025_spectral" in out["results"]:
        f = out["results"]["2025_full"]["per_class"]
        s = {p["class"]: p for p in out["results"]["2025_spectral"]["per_class"]}
        print("\n  effect of texture + GHSL on per-class F1 (2025):")
        print(f"  {'class':18s} {'spectral':>9s} {'full':>7s} {'delta':>7s}")
        comp = []
        for p in f:
            base = s.get(p["class"], {}).get("f1")
            if base is None:
                continue
            comp.append({"class": p["class"], "name": p["name"],
                         "f1_spectral": base, "f1_full": p["f1"],
                         "delta": round(p["f1"] - base, 3)})
            print(f"  {p['name']:18s} {base:9.2f} {p['f1']:7.2f} "
                  f"{p['f1'] - base:+7.2f}")
        out["feature_set_comparison"] = comp

    (DATA / "_classification_summary.json").write_text(
        json.dumps(out, indent=2), encoding="utf-8")
    print("\nwrote _classification_summary.json")
