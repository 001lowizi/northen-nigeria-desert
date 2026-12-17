"""
Phase 04 - query 49: drainage networks and surface water, kept apart.

Three different things are commonly merged into one "water" layer, and this
script refuses to merge them:

  1. MAPPED HYDROGRAPHY - where channels are. The HydroRIVERS reach network
     (served in Earth Engine as WWF/HydroSHEDS/v1/FreeFlowingRivers) as vector
     lines, with mean discharge (DIS_AV_CMS) and stream order available, so a
     major river and a first-order channel can be told apart.
  2. OBSERVED SURFACE WATER - where water was seen. JRC Global Surface Water
     occurrence classes, and the Phase 03 MNDWI frequency rule (query 22).
  3. THE LULC WATER CLASS - what the four-class map assigned. This is neither of
     the above: it is a 250 m spectral class and it is the one with a measured
     accuracy.

A channel with no water in it is a drainage feature, not a water body, and the
dry-season imagery in this study shows exactly that: HydroRIVERS length in the
study area is far larger than the area that is ever wet.

Products
--------
* HydroRIVERS length per state, total and split at 100 m3/s mean discharge.
* JRC GSW permanent (occurrence >= 75 %) and seasonal (25-75 %) area fractions
  per state, from indicator means at 250 m (mean of a binary image is the area
  fraction, so no nearest-neighbour resampling bias).
* Phase 03 MNDWI water_any / water_persistent per window, read from the Phase 03
  cache rather than recomputed.
* Drainage density per state (km of channel per 1000 km2), and the association
  between drainage density, seasonal water and the map's bare-land change.
  Seven states, so this is descriptive - no significance claim.

Per-state length sums use filterBounds, so a channel crossing a state boundary is
counted in both states. The bias is small (segments are short) and upward; the
study-area total is reported separately and states are also given as shares of
the sum of states, which removes most of it. Stated, not adjusted.

Output: data/_drainage_water.json, figures/fig_drainage_water_base.png
"""

import urllib.request

import numpy as np

from p04_common import (BBOX, DATA, FIGS, STATE_NAMES, bbox, canon, ee,
                        fisher_ci, load_json, pearson, p3, save_json, spearman,
                        states)

OUT = DATA / "_drainage_water.json"
WATER_EXTENT = DATA.parent.parent / "analysis" / "data" / "_water_extent.json"
MAPS = DATA / "_fourclass_maps.json"

METHOD = {
    "hydrography": ("WWF/HydroSHEDS/v1/FreeFlowingRivers - the HydroRIVERS reach "
                    "network with free-flowing attributes; LENGTH_KM, "
                    "DIS_AV_CMS, RIV_ORD"),
    "observed_water": "JRC/GSW1_4/GlobalSurfaceWater occurrence (30 m, epoch 1984-2021)",
    "phase03_water": "MNDWI frequency rule from Phase 03 query 22 (cache read, not recomputed)",
    "permanent": "occurrence >= 75 %",
    "seasonal": "25 % <= occurrence < 75 %",
    "major_discharge_m3s": 100,
    "area_scale_m": 250,
    "payload_version": 2,
}

ee.data.setDeadline(900000)
results = load_json(OUT, default=None) or {}
if canon(results.get("method")) != canon(METHOD):
    results = {"query": "49_drainage_water", "method": METHOD, "hydrography": {},
               "observed_water": {}, "phase03_water": {}, "associations": {},
               "_call_log": []}


def save():
    save_json(OUT, results)


def rivers():
    return ee.FeatureCollection("WWF/HydroSHEDS/v1/FreeFlowingRivers").filterBounds(
        ee.Geometry.Rectangle(BBOX, None, False))


def length_by_state():
    if results["hydrography"].get("by_state"):
        print("   hydrography: cached", flush=True)
        return
    rv = rivers()
    major = rv.filter(ee.Filter.gte("DIS_AV_CMS", METHOD["major_discharge_m3s"]))
    minor = rv.filter(ee.Filter.lt("DIS_AV_CMS", METHOD["major_discharge_m3s"]))
    out, calls = {}, {}
    for st in STATE_NAMES:
        geom = states.filter(ee.Filter.eq("GAUL1_NAME", st)).geometry()
        calls[f"{st}_all"] = rv.filterBounds(geom).aggregate_sum("LENGTH_KM")
        calls[f"{st}_major"] = major.filterBounds(geom).aggregate_sum("LENGTH_KM")
        calls[f"{st}_minor"] = minor.filterBounds(geom).aggregate_sum("LENGTH_KM")
    total = rv.aggregate_sum("LENGTH_KM")
    n_feat = rv.size()
    vals = p3.batched(calls, size=5)
    vals["STUDY_AREA_all"] = total.getInfo()
    vals["n_features"] = n_feat.getInfo()
    by_state = {}
    for st in STATE_NAMES:
        by_state[st] = {
            "length_km": round(float(vals[f"{st}_all"] or 0), 1),
            "major_km": round(float(vals[f"{st}_major"] or 0), 1),
            "minor_km": round(float(vals[f"{st}_minor"] or 0), 1)}
    results["hydrography"] = {
        "by_state": by_state,
        "total_km": round(float(vals["STUDY_AREA_all"] or 0), 1),
        "sum_of_states_km": round(sum(v["length_km"] for v in by_state.values()), 1),
        "n_features": int(vals["n_features"] or 0),
        "note": ("filterBounds counts a boundary-crossing segment in both states; "
                 "sum_of_states is an upper bound on the total")}
    save()
    print(f"   HydroRIVERS: {results['hydrography']['n_features']} features, "
          f"{results['hydrography']['total_km']:,.0f} km total", flush=True)


def observed_water():
    if results["observed_water"].get("by_state"):
        print("   GSW: cached", flush=True)
        return
    gsw = ee.Image("JRC/GSW1_4/GlobalSurfaceWater")
    occ = gsw.select("occurrence").unmask(0)
    perm = occ.gte(75).rename("permanent")
    seas = occ.gte(25).And(occ.lt(75)).rename("seasonal")
    ever = gsw.select("max_extent").unmask(0).rename("ever")
    img = ee.Image.cat([perm, seas, ever])
    by_state, calls = {}, {}
    for st in STATE_NAMES:
        geom = states.filter(ee.Filter.eq("GAUL1_NAME", st)).geometry()
        calls[st] = img.reduceRegion(ee.Reducer.mean(), geom, 250,
                                     maxPixels=1e9, tileScale=8,
                                     bestEffort=True)
    study = img.reduceRegion(ee.Reducer.mean(), ee.Geometry.Rectangle(BBOX, None, False),
                             250, maxPixels=1e9, tileScale=8, bestEffort=True)
    vals = p3.batched(calls, size=5)
    for st in STATE_NAMES:
        v = vals[st] or {}
        by_state[st] = {k: round(float(v.get(k) or 0), 5)
                        for k in ("permanent", "seasonal", "ever")}
    sv = study.getInfo() or {}
    results["observed_water"] = {
        "by_state": by_state,
        "study_area": {k: round(float(sv.get(k) or 0), 5)
                       for k in ("permanent", "seasonal", "ever")},
        "note": ("fractions of the 250 m cell area where the 30 m occurrence "
                 "class applies; JRC epoch ends 2021")}
    save()
    print("   GSW study area:", results["observed_water"]["study_area"], flush=True)


def phase03_water():
    d = load_json(WATER_EXTENT)
    out = {}
    for win, w in d["windows"].items():
        out[win] = {"frac_any_water": round(w["frac_any_water"], 5),
                    "frac_persistent_water": round(w["frac_persistent_water"], 5),
                    "mean_clear_obs": round(w["mean_clear_obs"], 2),
                    "by_state_frac_any": {k: round(v, 5)
                                          for k, v in w["by_state_frac_any"].items()}}
    results["phase03_water"] = {"windows": out, "jrc_reference": d["jrc_reference"]}
    save()


def associations():
    maps = load_json(MAPS)
    if not maps or not maps["years"].get("2020"):
        print("   associations: no map areas yet - skipped", flush=True)
        return
    st_names = STATE_NAMES
    area = {}
    for st in st_names:
        a20 = maps["years"]["2020"]["by_state_km2"].get(st, {})
        a25 = maps["years"]["2025"]["by_state_km2"].get(st, {})
        tot = sum(a20.values()) or 1.0
        tot25 = sum(a25.values()) or 1.0
        area[st] = {"state_km2": round(tot, 1),
                    "bare_share_2020": round(a20.get("1", 0) / tot, 4),
                    "bare_share_2025": round(a25.get("1", 0) / tot25, 4)}
        area[st]["bare_share_change"] = round(
            area[st]["bare_share_2025"] - area[st]["bare_share_2020"], 4)

    hydro = results["hydrography"]["by_state"]
    obs = results["observed_water"]["by_state"]
    rows = []
    for st in st_names:
        km2 = area[st]["state_km2"]
        rows.append({
            "state": st,
            "drainage_km": hydro[st]["length_km"],
            "drainage_density_km_per_1000km2":
                round(hydro[st]["length_km"] / km2 * 1000, 1),
            "seasonal_water_share": obs[st]["seasonal"],
            "permanent_water_share": obs[st]["permanent"],
            "bare_share_change": area[st]["bare_share_change"],
        })
    dd = [r["drainage_density_km_per_1000km2"] for r in rows]
    sw = [r["seasonal_water_share"] for r in rows]
    bc = [r["bare_share_change"] for r in rows]
    r_dd_bc = pearson(dd, bc)
    r_dd_sw = pearson(dd, sw)
    results["associations"] = {
        "by_state": rows,
        "drainage_vs_bare_change": {
            "r": round(r_dd_bc, 4), "fisher_ci95": [round(x, 4) for x in fisher_ci(r_dd_bc, len(rows))],
            "spearman": round(spearman(dd, bc), 4), "n": len(rows)},
        "drainage_vs_seasonal_water": {
            "r": round(r_dd_sw, 4), "fisher_ci95": [round(x, 4) for x in fisher_ci(r_dd_sw, len(rows))],
            "spearman": round(spearman(dd, sw), 4), "n": len(rows)},
        "note": ("Seven states, one realisation each. These are descriptive "
                 "associations, not tests: n=7 cannot separate drainage from "
                 "rainfall, soils or population.")}
    save()


def map_thumbnail():
    path = FIGS / "fig_drainage_water_base.png"
    if path.exists() and path.stat().st_size > 2000:
        if results.get("map", {}).get("version") == 3:
            print("   map: cached", flush=True)
            return
    gsw = ee.Image("JRC/GSW1_4/GlobalSurfaceWater").select("occurrence").unmask(0)
    wcls = (ee.Image(0).byte()
            .where(gsw.gte(25), 1)
            .where(gsw.gte(75), 2))
    rv = rivers()
    major = rv.filter(ee.Filter.gte("DIS_AV_CMS", METHOD["major_discharge_m3s"]))
    minor = rv.filter(ee.Filter.lt("DIS_AV_CMS", METHOD["major_discharge_m3s"]))
    # 1 seasonal water, 2 permanent water, 3 minor channel, 4 major channel
    combo = (ee.Image(0).byte()
             .paint(minor, 3, 1)
             .paint(major, 4, 2)
             .where(wcls.gte(1), wcls))          # water drawn on top of channels
    inside = ee.Image(0).byte().paint(states, 1)
    combo = combo.updateMask(inside)
    vis = {"min": 0, "max": 4,
           "palette": ["#f2efe9", "#9ecae1", "#08519c", "#b0aca4", "#d62728"]}
    geom = ee.Geometry.Rectangle(BBOX, None, False)
    w = 1600
    h = int(round(w * (BBOX[3] - BBOX[1]) / (BBOX[2] - BBOX[0])))
    for attempt in range(2):
        try:
            url = combo.visualize(**vis).getThumbURL(
                {"region": geom, "dimensions": f"{w}x{h}",
                 "crs": "EPSG:4326", "format": "png"})
            with urllib.request.urlopen(url, timeout=900) as resp:
                path.write_bytes(resp.read())
            print(f"   map {path.name} {path.stat().st_size // 1024} KB", flush=True)
            results["map"] = {
                "path": str(path), "version": 3,
                "legend": ["no mapped water", "seasonal water (25-75 %)",
                           "permanent water (>=75 %)", "minor channel (<100 m3/s)",
                           "major channel (>=100 m3/s)"],
                "note": "channels are mapped hydrography, not observed flow"}
            save()
            return
        except Exception as exc:  # noqa: BLE001
            print(f"   map attempt {attempt + 1}: {type(exc).__name__} "
                  f"{getattr(exc, 'code', '')}", flush=True)


def main():
    print("hydrography length", flush=True)
    length_by_state()
    print("observed water", flush=True)
    observed_water()
    print("phase 03 water cache", flush=True)
    phase03_water()
    print("associations", flush=True)
    associations()
    print("map", flush=True)
    map_thumbnail()
    print("\ndone")
    for r in results["associations"].get("by_state", []):
        print(f"  {r['state']:8} drain {r['drainage_density_km_per_1000km2']:7.1f} "
              f"km/1000km2  seasonal {r['seasonal_water_share']:.4f}  "
              f"bare change {r['bare_share_change']:+.4f}")


if __name__ == "__main__":
    main()
