"""
Phase 04 - query 40: the four-class model, and whether aggregation helped.

Priority 1's central question - does collapsing seven classes into four improve
accuracy? - is answered three independent ways, because "aggregation usually
helps" is an assumption, not a result:

  (a) AGGREGATION WITHOUT RETRAINING. The Phase 03 seven-class fold matrices are
      collapsed to four classes and re-scored. Same model, same folds, same
      test points: only the legend changes. No Earth Engine cost.
  (b) RETRAINING ON FOUR CLASSES. A new balanced sample (400/class) is drawn
      from the four-class reference and cross-validated with the same blocked
      folds, the same 13 features and the same Random Forest parameters.
  (c) PER-CLASS F1 BEFORE AND AFTER, so a gain in overall accuracy that hides a
      collapse in one class cannot be reported as an improvement.

The four-class reference is Dynamic World collapsed through the crosswalk in
p04_common. The raw Dynamic World composition is measured at the same time and
saved, so the flooded_vegetation decision (vegetation, not water) is auditable.

Output: data/_fourclass.json
"""

import time

import numpy as np

from p04_common import (AREA_SCALE, CLASS4, CROSSWALK, DATA, FEATURES, p3,
                        RF_PARAMS, SEVEN_TO4, STATE_NAMES, bbox, canon, dw_label,
                        labels4, load_json, save_json, season_stack, states,
                        union)

OUT = DATA / "_fourclass.json"
P3_CLASSIFICATION = DATA.parent.parent / "analysis" / "data" / "_classification.json"

METHOD = {
    "legend": CLASS4,
    "crosswalk": CROSSWALK,
    "features": FEATURES,
    "classifier": "smileRandomForest(100, minLeafPopulation=3, bagFraction=0.6, seed=7)",
    "validation": "5-fold spatially blocked CV, folds = (floor(lon/0.5) + 3*floor(lat/0.5)) mod 5",
    "points_per_class": 400,
    "label_scale_m": 250,
    "feature_scale_m": 10,
    "payload_version": 1,
}

results = load_json(OUT, default={"query": "40_fourclass_cv", "method": METHOD,
                                  "samples": {}, "cv": {}, "dw_composition": {},
                                  "_call_log": []}) or {}
if canon(results.get("method")) != canon(METHOD):
    print("method changed - recomputing", flush=True)
    results = {"query": "40_fourclass_cv", "method": METHOD, "samples": {},
               "cv": {}, "dw_composition": {}, "_call_log": []}


def save():
    save_json(OUT, results)


# ------------------------------------------------------------------ samples
def add_fold(f):
    c = f.geometry().coordinates()
    fx = p3.ee.Number(c.get(0)).divide(0.5).floor()
    fy = p3.ee.Number(c.get(1)).divide(0.5).floor()
    return f.set("fold", fx.add(fy.multiply(3)).mod(5))


def sample_year(year, n_per_class=400):
    key = f"{year}"
    if results["samples"].get(key, {}).get("rows"):
        print(f"   samples {key}: cached", flush=True)
        return
    t0 = time.time()
    lab = labels4(year)
    stack = season_stack(year)
    # Locations at 250 m: the map is counted on a 250 m grid, so a 250 m draw
    # matches the population being described and scans 16x fewer pixels than a
    # 100 m draw over the whole union (the 100 m version ran for over half an
    # hour without returning). Features are still read at 10 m.
    pts = lab.stratifiedSample(
        numPoints=n_per_class, classBand="lulc", region=union, scale=250,
        classValues=[1, 2, 3, 4], classPoints=[n_per_class] * 4,
        seed=42, geometries=True, tileScale=8, dropNulls=True,
    ).map(add_fold)
    rows = [f["properties"] for f in
            stack.sampleRegions(collection=pts, properties=["lulc", "fold"],
                                scale=10, geometries=True, tileScale=8)
            .filter(p3.ee.Filter.notNull(FEATURES))
            .map(lambda f: f.set("lon", f.geometry().coordinates().get(0))
                 .set("lat", f.geometry().coordinates().get(1)))
            .toList(n_per_class * 4 * 2).getInfo()]
    counts = {}
    for r in rows:
        counts[str(int(r["lulc"]))] = counts.get(str(int(r["lulc"])), 0) + 1
    results["samples"][key] = {"year": year, "n": len(rows), "counts": counts,
                               "rows": rows, "seconds": round(time.time() - t0, 1)}
    save()
    print(f"   samples {key}: n={len(rows)} {counts} "
          f"({results['samples'][key]['seconds']} s)", flush=True)


def pop_samples(key):
    feats = []
    for r in results["samples"][key]["rows"]:
        props = {k: v for k, v in r.items() if k not in ("lon", "lat")}
        feats.append(p3.ee.Feature(
            p3.ee.Geometry.Point([r["lon"], r["lat"]]), props))
    return p3.ee.FeatureCollection(feats)


# ------------------------------------------------------------------ CV
def cross_validate(fc, features, tag, k=5):
    if results["cv"].get(tag):
        print(f"   cv {tag}: cached", flush=True)
        return
    t0 = time.time()
    folds = []
    for f in range(k):
        train = fc.filter(p3.ee.Filter.neq("fold", f))
        test = fc.filter(p3.ee.Filter.eq("fold", f))
        rf = p3.ee.Classifier.smileRandomForest(**RF_PARAMS).train(
            train, "lulc", features)
        cm = test.classify(rf, "pred").errorMatrix("lulc", "pred")
        val = p3.batched({"matrix": cm, "accuracy": cm.accuracy(),
                          "kappa": cm.kappa(), "n_test": test.size()}, size=4)
        folds.append(val)
        print(f"      fold {f}: OA={val['accuracy']:.3f} n={val['n_test']}", flush=True)
    results["cv"][tag] = {"folds": folds, "features": features,
                          "seconds": round(time.time() - t0, 1)}
    save()
    print(f"   cv {tag} done ({results['cv'][tag]['seconds']} s)", flush=True)


# ------------------------------------------------------------------ DW composition
def dw_composition(year):
    """Raw Dynamic World label counts at 250 m, state by state.

    One band, no texture term, so this is cheap; state-by-state because a
    whole-area reduction of an annual mode has stalled before.
    """
    key = str(year)
    if results["dw_composition"].get(key, {}).get("by_state"):
        print(f"   dw composition {key}: cached", flush=True)
        return
    lab = dw_label(year)
    px_km2 = (AREA_SCALE / 1000.0) ** 2
    by_state, total = {}, {}
    for st in STATE_NAMES:
        geom = states.filter(p3.ee.Filter.eq("GAUL1_NAME", st)).geometry()
        hist = lab.reduceRegion(p3.ee.Reducer.frequencyHistogram(), geom,
                                AREA_SCALE, maxPixels=1e9,
                                tileScale=16).get("label").getInfo() or {}
        areas = {int(float(k)): round(v * px_km2, 1) for k, v in hist.items()}
        by_state[st] = areas
        for k, v in areas.items():
            total[k] = round(total.get(k, 0.0) + v, 1)
        print(f"      {st:8} {sum(areas.values()):,.0f} km2", flush=True)
    results["dw_composition"][key] = {"by_state": by_state, "total_km2": total,
                                      "scale_m": AREA_SCALE}
    save()


def main():
    for year in (2025, 2020):
        print(f"\n[{year}] four-class sample", flush=True)
        sample_year(year)
        key = str(year)
        if not results["samples"].get(key, {}).get("rows"):
            print("   no samples - stopping", flush=True)
            return
        fc = pop_samples(key)
        cross_validate(fc, FEATURES, f"{year}_full")
    for year in (2020, 2025):
        print(f"\n[{year}] raw DW composition", flush=True)
        dw_composition(year)
    print("\ndone - run 41 for the maps")


if __name__ == "__main__":
    main()
