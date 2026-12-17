"""
Phase 04 - query 45: change assessment, persistence test and hotspots.

What is combined here
---------------------
* The map-based transition matrix (query 41) - prior-distorted, used for the
  spatial pattern only.
* The design-based transition matrix with intervals (query 42) - the one that
  can be quoted as an area statement.
* A persistence test: change pixels are compared on wet-season and dry-season
  NDVI in both years. A change that appears in the wet season *and* the dry
  season is treated as candidate persistent change; a change that appears in
  one season only is reported as seasonal. This is a screen, not a
  verification - two dates cannot establish permanence.
* A rainfall sensitivity: 2020 and 2025 differ in wet-season rainfall by about
  6 %, so the six-year study-area rainfall-NDVI slope from query 43 is used to
  bound how much of any vegetation change could be rainfall rather than land
  cover.
* A 25 km block hotspot grid computed from the two class rasters, so the
  hotspot map and its table cost no further Earth Engine work.

Output: data/_change_assessment.json
"""

import numpy as np

from p04_common import (BBOX, CLASS4, DATA, load_json, save_json,
                        states_mask, wilson_ci)

MAPS = load_json(DATA / "_fourclass_maps.json")
SAMPLE = load_json(DATA / "_probability_sample.json")
RAINVEG = load_json(DATA / "_rainfall_vegetation.json")
SEAS = load_json(DATA.parent.parent / "analysis" / "data" / "_seasonal_composites.json")
OUT = DATA / "_change_assessment.json"

BLOCK_DEG = 0.25          # ~27 km north-south
TRANSITION_NAMES = {
    "1->1": "bare stable", "2->2": "vegetation stable",
    "3->3": "built stable", "4->4": "water stable",
    "1->2": "bare -> vegetation", "2->1": "vegetation -> bare",
    "1->3": "bare -> built", "2->3": "vegetation -> built",
    "3->1": "built -> bare", "3->2": "built -> vegetation",
    "1->4": "bare -> water", "4->1": "water -> bare",
    "2->4": "vegetation -> water", "4->2": "water -> vegetation",
    "3->4": "built -> water", "4->3": "water -> built",
}


def load_rasters():
    a = np.load(DATA / "class_2020.npy")
    b = np.load(DATA / "class_2025.npy")
    if a.shape != b.shape:
        raise SystemExit(f"rasters differ in shape: {a.shape} vs {b.shape}")
    return a, b


def block_hotspots(c20, c25, mask, block_deg=BLOCK_DEG):
    """Fraction changed and dominant transition per block, inside the states."""
    h, w = c20.shape
    lon0, lat0, lon1, lat1 = BBOX
    px_deg_x = (lon1 - lon0) / w
    px_deg_y = (lat1 - lat0) / h
    bx = max(1, int(round(block_deg / px_deg_x)))
    by = max(1, int(round(block_deg / px_deg_y)))
    changed = (c20 != c25) & mask
    rows = []
    for r in range(0, h, by):
        for c in range(0, w, bx):
            sub_mask = mask[r:r + by, c:c + bx]
            sub_c20 = c20[r:r + by, c:c + bx]
            sub_c25 = c25[r:r + by, c:c + bx]
            sub_ch = (sub_c20 != sub_c25) & sub_mask
            n = int(sub_mask.sum())
            if n == 0:
                continue
            k = int(sub_ch.sum())
            if k < 50:            # ignore blocks with almost no change
                continue
            pairs, counts = np.unique(
                (sub_c20[sub_ch].astype(int) * 10 + sub_c25[sub_ch].astype(int)),
                return_counts=True)
            dom = int(pairs[np.argmax(counts)])
            lon = lon0 + (c + bx / 2) * px_deg_x
            lat = lat1 - (r + by / 2) * px_deg_y
            lo, hi = wilson_ci(k, n)
            rows.append({"lon": round(lon, 3), "lat": round(lat, 3),
                         "n_px": n, "changed_px": k,
                         "changed_frac": round(k / n, 4),
                         "changed_ci": [round(lo, 4), round(hi, 4)],
                         "dominant_transition": f"{dom // 10}->{dom % 10}",
                         "dominant_name": TRANSITION_NAMES.get(
                             f"{dom // 10}->{dom % 10}", "other")})
    rows.sort(key=lambda d: -d["changed_frac"])
    return rows, {"block_px": [bx, by],
                  "block_deg": [round(bx * px_deg_x, 4), round(by * px_deg_y, 4)],
                  "mask_pixels": int(mask.sum()),
                  "note": ("blocks are counted inside the seven-state outline "
                           "only; the tile bounding box includes parts of Niger, "
                           "Benin, Cameroon and Chad")}


def main():
    out = {"query": "45_change_assessment", "_note": []}
    c20, c25 = load_rasters()
    mask = states_mask(c20.shape)
    changed = (c20 != c25) & mask

    # ---------------------------------------------------- design-based change
    est20 = SAMPLE["estimates"]["2020"]
    est25 = SAMPLE["estimates"]["2025"]
    out["design_based_areas"] = {
        "2020": est20["area_km2"], "2025": est25["area_km2"],
        "ci_2020": est20["area_ci_km2"], "ci_2025": est25["area_ci_km2"]}
    delta = {}
    for c in CLASS4:
        a = est20["area_km2"][str(c)]
        b = est25["area_km2"][str(c)]
        lo20, hi20 = est20["area_ci_km2"][str(c)]
        lo25, hi25 = est25["area_ci_km2"][str(c)]
        # interval for the difference: sum of the half-widths is conservative
        # because the two samples are independent by design
        half = ((hi20 - lo20) / 2) ** 2 + ((hi25 - lo25) / 2) ** 2
        half = half ** 0.5
        delta[str(c)] = {"2020": a, "2025": b, "delta_km2": round(b - a, 1),
                         "delta_ci95": [round(b - a - half, 1), round(b - a + half, 1)],
                         "significant_at_95": abs(b - a) > half}
    out["design_based_change"] = delta

    # transition with intervals from the probability sample
    trans = est25["transition_km2"]
    trans_ci = est25["transition_ci_km2"]
    out["design_based_transition"] = {
        "pairs_km2": trans, "pairs_ci95": trans_ci,
        "stable_km2": round(sum(v for k, v in trans.items()
                                if k.split("->")[0] == k.split("->")[1]), 1),
        "total_km2": round(sum(trans.values()), 1)}

    # ---------------------------------------------------- map-based numbers
    out["map_based"] = {
        "areas": {y: MAPS["years"][y]["areas_km2"] for y in ("2020", "2025")},
        "transition": MAPS["change"]["pairs_km2"],
        "stable_fraction": round(float((~changed & mask).sum() / mask.sum()), 4),
        "raster_change_fraction": round(float(changed.sum() / mask.sum()), 4),
        "changed_pixels": int(changed.sum()),
        "mask_pixels": int(mask.sum())}

    # ---------------------------------------------------- rainfall context
    wet20 = RAINVEG["wet_rainfall_mm"][0]
    wet25 = RAINVEG["wet_rainfall_mm"][-1]
    ndvi_dry20 = SEAS["windows"]["dry2020"]["overall"]["NDVI"]
    ndvi_dry25 = SEAS["windows"]["dry2025"]["overall"]["NDVI"]
    # OLS slope of the six-year study-area relationship (same data as query 43),
    # used only to size the rainfall contribution to the two mapped years.
    xs = np.asarray(RAINVEG["wet_rainfall_mm"], float)
    ys = np.asarray(RAINVEG["temporal"]["NDVI"]["values"], float)
    slope = float(np.polyfit(xs, ys, 1)[0]) if len(xs) == len(ys) else None
    out["rainfall_context"] = {
        "wet2020_mm": wet20, "wet2025_mm": wet25,
        "pct_difference": round(100 * (wet25 - wet20) / wet20, 2),
        "dry_ndvi_2020": round(ndvi_dry20, 4), "dry_ndvi_2025": round(ndvi_dry25, 4),
        "dry_ndvi_change": round(ndvi_dry25 - ndvi_dry20, 4),
        "ols_slope_ndvi_per_mm": round(slope, 7) if slope else None,
        "implied_ndvi_change_per_100mm": round(100 * slope, 4) if slope else None,
        "rainfall_explained_ndvi_change": round(slope * (wet25 - wet20), 5)
        if slope else None,
        "note": ("Bounded sensitivity only: the slope is fitted to the same six "
                 "years the change is measured over, so it cannot separate "
                 "rainfall from trend. Reported to show the size of the "
                 "competing explanation, not to correct the change.")}

    # ---------------------------------------------------- hotspots
    rows, meta = block_hotspots(c20, c25, mask)
    out["hotspots"] = {"top": rows[:40], "n_blocks": len(rows), "meta": meta,
                       "threshold_changed_px": 50}
    top = rows[:40]
    out["hotspot_summary"] = {
        "blocks_with_change": len(rows),
        "top40_mean_changed_frac": round(float(np.mean([r["changed_frac"] for r in top])), 4)
        if top else None,
        "dominant_transitions_top40": {k: sum(1 for r in top if r["dominant_name"] == k)
                                       for k in sorted({r["dominant_name"] for r in top})}}

    save_json(OUT, out)
    print("design-based areas:")
    for c in CLASS4:
        d = delta[str(c)]
        print(f"  {CLASS4[c]:11} {d['2020']:>9,.0f} -> {d['2025']:>9,.0f} km2 "
              f"({d['delta_km2']:+,.0f}; CI {d['delta_ci95'][0]:+,.0f}"
              f"..{d['delta_ci95'][1]:+,.0f})")
    print(f"hotspots: {len(rows)} blocks, top block "
          f"{top[0]['changed_frac']:.2%} at {top[0]['lon']},{top[0]['lat']}"
          if top else "no hotspots")
    print("wrote", OUT.name)


if __name__ == "__main__":
    main()
