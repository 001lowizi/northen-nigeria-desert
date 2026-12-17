"""
Phase 04 - query 47: the fair retraining test.

Query 46 showed that collapsing the Phase 03 seven-class predictions onto four
classes gains +0.18 OA, while retraining on four classes gains nothing. But the
retrained model in query 40 was handicapped by design: 400 points for the whole
vegetation class had to cover trees, grass, cropland and shrub at once, whereas
the seven-class model had 250 points for each of the four vegetation subtypes.

This script removes that handicap without spending Earth Engine quota on new
sampling. The Phase 03 sample tables (250 points x 7 classes, 13 features,
blocked folds) are already cached, so the labels are collapsed to four classes
and the same blocked folds are re-run. That is a genuine four-class retrain on a
sample with subtype-balanced representation.

Comparison now has four members:
  (a) seven-class model, seven-class score        Phase 03 baseline
  (b) seven-class model, four-class score         legend aggregated
  (c) four-class retrain, 400/class coarse sample query 40
  (d) four-class retrain, subtype-balanced sample  this script

If (d) lands near (b), the reason (b) wins is that keeping the subtype
structure during training regularises the coarse decision - a real mechanism,
not an artefact of sample size. If (d) beats (b), the four-class model is the
better product and is used for the map.

Output: data/_fourclass.json (adds cv[<year>_sub4])
"""

import time

import numpy as np

from p04_common import (DATA, FEATURES, RF_PARAMS, SEVEN_TO4, load_json, p3,
                        save_json)

P3 = DATA.parent.parent / "analysis" / "data" / "_classification.json"
P4 = DATA / "_fourclass.json"


def build(year):
    d3 = load_json(P3)
    rows = d3["samples"][f"{year}_full"]["rows"]
    feats = []
    for r in rows:
        props = {k: v for k, v in r.items() if k not in ("lon", "lat")}
        props["lulc"] = SEVEN_TO4[int(r["lulc"])]
        props["fold"] = int(r["fold"])
        feats.append(p3.ee.Feature(
            p3.ee.Geometry.Point([r["lon"], r["lat"]]), props))
    return p3.ee.FeatureCollection(feats)


def cross_validate(year, k=5):
    tag = f"{year}_sub4"
    d4 = load_json(P4)
    if d4["cv"].get(tag):
        print(f"   {tag}: cached", flush=True)
        return d4
    fc = build(year)
    t0 = time.time()
    folds = []
    for f in range(k):
        train = fc.filter(p3.ee.Filter.neq("fold", f))
        test = fc.filter(p3.ee.Filter.eq("fold", f))
        rf = p3.ee.Classifier.smileRandomForest(**RF_PARAMS).train(
            train, "lulc", FEATURES)
        cm = test.classify(rf, "pred").errorMatrix("lulc", "pred")
        val = p3.batched({"matrix": cm, "accuracy": cm.accuracy(),
                          "kappa": cm.kappa(), "n_test": test.size()}, size=4)
        folds.append(val)
        print(f"      fold {f}: OA={val['accuracy']:.3f} n={val['n_test']}",
              flush=True)
    d4["cv"][tag] = {"folds": folds, "features": FEATURES,
                     "sample": "Phase 03 subtype-balanced rows, labels collapsed",
                     "seconds": round(time.time() - t0, 1)}
    save_json(P4, d4)
    print(f"   {tag} done ({d4['cv'][tag]['seconds']} s)", flush=True)
    return d4


def main():
    for year in (2020, 2025):
        print(f"[{year}] four-class retrain on subtype-balanced sample", flush=True)
        cross_validate(year)
    print("done - re-run 46 for the comparison")


if __name__ == "__main__":
    main()
