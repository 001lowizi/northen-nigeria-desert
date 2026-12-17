"""
Phase 04 - query 42: probability sampling and design-based estimation.

Why this exists
---------------
The four-class map is trained on a balanced sample (250 points for each of seven
classes), so its class proportions are a property of the training design, not of
the landscape. Phase 03 measured that distortion at 0.7-2.6x. Priority 2 asks for
an independent probability sample and design-based estimates, and this is it.

Design (map-as-strata, Olofsson et al. 2014), with states as a second stratum
--------------------------------------------------------------------------------
* Population: every 250 m grid cell inside the seven states - the grid the map is
  counted on, so stratum sizes N_hs are known exactly from the map, per state.
* Strata: **state x map class**. Two reasons: the map class is the stratum the
  estimator needs, and the state is the unit the study reports on. Splitting by
  state also keeps every draw to one state's worth of classification, which is
  the only scale at which this project has ever completed a 250 m reduction.
* Sample: simple random within stratum, 100 points per state-class, seed 2024 -
  deliberately different from the training seed 42. About 2,800 points per year.
* Selection probability within stratum: n_hs / N_hs. Weight: N_hs / n_hs.
* Reference label: Dynamic World, collapsed through the project crosswalk, read
  at 10 m. Dynamic World 2021 and ESA WorldCover 2021 are read at the same points
  to size the label-noise floor between two products.

WHAT THIS IS NOT
----------------
Dynamic World is a model, not ground truth, and the map was trained on it. These
estimates describe *agreement with the Dynamic World reference*, and the
intervals describe sampling error only - they do not include label error. No
model prediction is presented as an observation anywhere in Phase 04.

Estimators
----------
  area_j        = sum_s sum_h A_s * W_hs * (n_hsj / n_hs)
  overall acc   = sum_s sum_h (A_s/A) * W_hs * (n_hhs / n_hs)
  user's acc_j  = n_jj / n_j                    (within stratum j)
  producer's j  = area(map j and ref j) / area(ref j)
  transition c  = sum_s sum_h A_s * W_hs * (n_hsc / n_hs)
  c = ref2020 x ref2025
Intervals: stratified bootstrap, 2,000 resamples drawn within strata.

Output: data/_probability_sample.json
"""

import time

import numpy as np

from p04_common import (CLASS4, DATA, STATE_NAMES, canon, ee, labels4,
                        load_json, map4, p3_rows, save_json, states,
                        worldcover4)

OUT = DATA / "_probability_sample.json"
MAPS = DATA / "_fourclass_maps.json"

N_PER_STRATUM = 100          # per state x map class
SEED = 2024
# 100 m removes sample points that would sit on a training point (at 10 m there
# are only a handful of such coincidences) without removing 4 % of the landscape
# the way a 1 km buffer would. Dropping is not random, so the buffer is kept as
# small as the purpose allows and the number dropped is reported.
MIN_TRAIN_DISTANCE_KM = 0.1
N_BOOT = 2000

METHOD = {
    "design": "stratified simple random sample; strata = state x map class; one sample per year",
    "n_per_stratum": N_PER_STRATUM,
    "seed": SEED,
    "location_scale_m": 250,
    "label_scale_m": 10,
    "reference": ("Dynamic World collapsed to four classes "
                  "(model product, not ground truth)"),
    "auxiliary": "Dynamic World 2021 and ESA WorldCover v200 2021, four classes",
    "min_distance_to_training_km": MIN_TRAIN_DISTANCE_KM,
    "bootstrap": N_BOOT,
    "payload_version": 2,
}

results = load_json(OUT, default=None) or {}
if canon(results.get("method")) != canon(METHOD):
    results = {"query": "42_probability_sample", "method": METHOD,
               "samples": {}, "estimates": {}, "_call_log": []}

maps_data = load_json(MAPS)

train_lon = np.array([r["lon"] for y in ("2020", "2025")
                      for r in p3_rows(y)], float)
train_lat = np.array([r["lat"] for y in ("2020", "2025")
                      for r in p3_rows(y)], float)


def haversine_km(lon1, lat1, lon2, lat2):
    r = 6371.0
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp = p2 - p1
    dl = np.radians(np.asarray(lon2) - lon1)
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * r * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def state_geoms():
    return {st: states.filter(ee.Filter.eq("GAUL1_NAME", st)).geometry()
            for st in STATE_NAMES}


def sample_year(year):
    """Draw and label the sample one state at a time.

    Reading 10 m labels for points spread across all seven states in a single
    `sampleRegions` request makes Earth Engine materialise 10 m tiles across the
    whole 267,000 km2 region; the first attempt sat in that call for over ten
    minutes without returning. Phase 03's working pattern was one state per
    request, and that is what is used here. Each state's rows are saved as soon
    as it returns, so a stall costs one state rather than the whole year.
    """
    key = str(year)
    block = results["samples"].setdefault(key, {"year": year, "by_state": {},
                                                "requested_per_stratum": N_PER_STRATUM})
    block.setdefault("by_state", {})
    missing = [st for st in STATE_NAMES if not block["by_state"].get(st)]
    if not missing:
        total = sum(len(v) for v in block["by_state"].values())
        print(f"   {key}: cached ({total} rows, {len(block['by_state'])} states)",
              flush=True)
        return

    t0 = time.time()
    map_img = map4(year)
    combo = (labels4(2020).rename("ref20")
             .addBands(labels4(2021).rename("ref21"))
             .addBands(labels4(2025).rename("ref25"))
             .addBands(worldcover4().rename("wc21")))
    draw = N_PER_STRATUM + 10        # small margin for null labels
    for st in missing:
        geom = states.filter(ee.Filter.eq("GAUL1_NAME", st)).geometry()
        pts = map_img.stratifiedSample(
            numPoints=draw, classBand="lulc_map", region=geom,
            scale=250, classValues=[1, 2, 3, 4],
            classPoints=[draw] * 4, seed=SEED, geometries=True,
            tileScale=8, dropNulls=True
        ).map(lambda f: f.set("state", st))
        rows = [f["properties"] for f in
                combo.sampleRegions(collection=pts, properties=["lulc_map", "state"],
                                    scale=10, geometries=True, tileScale=8)
                .filter(ee.Filter.notNull(["ref20", "ref21", "ref25", "wc21"]))
                .map(lambda f: f.set("lon", f.geometry().coordinates().get(0))
                     .set("lat", f.geometry().coordinates().get(1)))
                .toList(draw * 4).getInfo()]
        keep, dropped = [], 0
        for r in rows:
            d = float(haversine_km(r["lon"], r["lat"], train_lon, train_lat).min())
            r["dist_train_km"] = round(d, 2)
            if d >= MIN_TRAIN_DISTANCE_KM:
                keep.append(r)
            else:
                dropped += 1
        block["by_state"][st] = keep
        block.setdefault("dropped_near_training", {})[st] = dropped
        save_json(OUT, results)
        print(f"      {st:8} n={len(keep):3d} (drawn {len(rows)}, "
              f"dropped {dropped}) {time.time() - t0:,.0f} s", flush=True)

    block["rows"] = [r for st in STATE_NAMES for r in block["by_state"].get(st, [])]
    realized = {}
    for r in block["rows"]:
        k = f"{r['state']}|{int(r['lulc_map'])}"
        realized[k] = realized.get(k, 0) + 1
    block["realized"] = realized
    block["seconds"] = round(time.time() - t0, 1)
    block["dropped_total"] = sum(block.get("dropped_near_training", {}).values())
    save_json(OUT, results)
    print(f"   {key}: n={len(block['rows'])} "
          f"(dropped {block['dropped_total']} near training) {block['seconds']} s",
          flush=True)


# ------------------------------------------------------------------ estimators
class Design:
    """State x map class strata with known sizes from the map counts."""

    def __init__(self, year):
        y = maps_data["years"][str(year)]
        self.area_total = float(y["total_km2"])
        self.n_hs = {}
        self.a_s = {}
        for st, areas in y["by_state_km2"].items():
            a_s = sum(float(v) for v in areas.values())
            self.a_s[st] = a_s
            for c, v in areas.items():
                self.n_hs[(st, int(c))] = float(v)

    def weight(self, st, c, n_hs):
        """A_s * W_hs / n_hs  =  (N_hs / N_total) * (A / n_hs)."""
        n = self.n_hs.get((st, c), 0.0)
        return (n / self.area_total) * (self.area_total / n_hs) if n_hs else 0.0


def weights(rows, design):
    counts = {}
    for r in rows:
        k = (r["state"], int(r["lulc_map"]))
        counts[k] = counts.get(k, 0) + 1
    return {k: design.weight(k[0], k[1], v) for k, v in counts.items()}


def area_by_ref(rows, field, w):
    out = {c: 0.0 for c in CLASS4}
    for r in rows:
        out[int(r[field])] += w[(r["state"], int(r["lulc_map"]))]
    return out


def accuracy(rows, w, field):
    tot = 0.0
    for r in rows:
        if int(r[field]) == int(r["lulc_map"]):
            tot += w[(r["state"], int(r["lulc_map"]))]
    return tot


def transition(rows, w):
    out = {}
    for r in rows:
        k = f"{int(r['ref20'])}->{int(r['ref25'])}"
        out[k] = out.get(k, 0.0) + w[(r["state"], int(r["lulc_map"]))]
    return out


def boot(rows, w, field, n_boot=N_BOOT, seed=SEED):
    rng = np.random.default_rng(seed)
    strata = {}
    for r in rows:
        strata.setdefault((r["state"], int(r["lulc_map"])), []).append(r)
    keys = list(strata)
    acc, a20, a25, tr = [], [], [], []
    for _ in range(n_boot):
        s = []
        for k in keys:
            sub = strata[k]
            for i in rng.integers(0, len(sub), len(sub)):
                s.append(sub[i])
        acc.append(accuracy(s, w, field))
        a20.append(area_by_ref(s, "ref20", w))
        a25.append(area_by_ref(s, "ref25", w))
        tr.append(transition(s, w))
    return acc, a20, a25, tr


def ci(vals, lo=2.5, hi=97.5):
    v = [x for x in vals if np.isfinite(x)]
    return [round(float(np.percentile(v, lo)), 1),
            round(float(np.percentile(v, hi)), 1)] if v else [None, None]


def estimate(year):
    key = str(year)
    field = f"ref{key[2:]}"
    rows = results["samples"][key]["rows"]
    design = Design(year)
    w = weights(rows, design)

    n_h = {}
    conf = {h: {c: 0 for c in CLASS4} for h in CLASS4}
    for r in rows:
        h = int(r["lulc_map"])
        n_h[h] = n_h.get(h, 0) + 1
        conf[h][int(r[field])] += 1

    ua, pa = {}, {}
    area_ref = area_by_ref(rows, field, w)
    for c in CLASS4:
        ua[str(c)] = round(conf[c][c] / n_h[c], 4) if n_h.get(c) else None
        correct = sum(w[(r["state"], c)] for r in rows
                      if int(r["lulc_map"]) == c and int(r[field]) == c)
        pa[str(c)] = round(correct / area_ref[c], 4) if area_ref[c] > 0 else None

    acc, a20, a25, tr = boot(rows, w, field)
    oa = accuracy(rows, w, field) / design.area_total
    est = {
        "n": len(rows), "n_per_class": n_h,
        "n_strata": len({(r["state"], int(r["lulc_map"])) for r in rows}),
        "weights_per_point": {f"{k[0]}|{k[1]}": round(v, 8)
                              for k, v in sorted(w.items())},
        "confusion": {str(h): {str(c): conf[h][c] for c in CLASS4}
                      for h in CLASS4},
        "overall_accuracy": round(oa, 4),
        "overall_accuracy_ci": [round(float(np.percentile(acc, 2.5)) / design.area_total, 4),
                                round(float(np.percentile(acc, 97.5)) / design.area_total, 4)],
        "user_accuracy": ua, "producer_accuracy": pa,
        "area_km2": {str(c): round(area_ref[c], 1) for c in CLASS4},
        "area_ci_km2": {str(c): ci([d[c] for d in (a20 if key == "2020" else a25)])
                        for c in CLASS4},
        "area_share": {str(c): round(area_ref[c] / design.area_total, 4)
                       for c in CLASS4},
        "transition_km2": {k: round(v, 1) for k, v in transition(rows, w).items()},
        "transition_ci_km2": {k: ci([t.get(k, 0.0) for t in tr])
                              for k in sorted(transition(rows, w))},
    }
    agree = sum(1 for r in rows if int(r["ref21"]) == int(r["wc21"]))
    est["label_check_2021"] = {
        "n": len(rows), "agreement": round(agree / len(rows), 4),
        "note": ("Dynamic World 2021 vs ESA WorldCover 2021 at the same points; "
                 "a noise floor between two products, not validation of the map")}
    results["estimates"][key] = est
    save_json(OUT, results)
    print(f"   {key}: OA={est['overall_accuracy']:.3f} "
          f"areas={{'bare': {est['area_km2']['1']:,.0f}, "
          f"'veg': {est['area_km2']['2']:,.0f}, 'built': {est['area_km2']['3']:,.0f}, "
          f"'water': {est['area_km2']['4']:,.0f}}}", flush=True)


def main():
    for year in (2020, 2025):
        print(f"\n[{year}] sample", flush=True)
        sample_year(year)
        print(f"[{year}] estimates", flush=True)
        estimate(year)
    print("\ndone")


if __name__ == "__main__":
    main()
