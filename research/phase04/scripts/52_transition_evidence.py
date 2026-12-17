"""
Phase 04 - query 52: does the reference's own change show up in the spectra?

The probability sample (query 42) carries a Dynamic World label for both years at
every point. The design-based transition matrix built from those labels shows a
very large flow between bare land and vegetation. Before any of that is written
down as change, it has to pass one test: if a point is bare in 2020 and vegetated
in 2025 according to the reference, did the surface actually get greener?

The test uses the study's own composites, which are independent of Dynamic World:

    dNDVI_dry = dry 2025 NDVI - dry 2020 NDVI
    dNDVI_wet = wet 2025 NDVI - wet 2020 NDVI
    dBSI_dry  = dry 2025 BSI  - dry 2020 BSI

For a real bare-to-vegetation transition, both seasonal NDVI changes should be
positive and BSI should fall. If the reference records a transition that the
spectra do not show, the transition is a property of the label product, not of
the ground. This is the difference between "the map changed" and "the landscape
changed", and it is the only way to tell them apart without field data.

Output: data/_transition_evidence.json
"""

import numpy as np

from p04_common import DATA, ee, load_json, p3, save_json

OUT = DATA / "_transition_evidence.json"
SAMPLE = DATA / "_probability_sample.json"
DEADBAND = 0.02

NAMES = {1: "bare", 2: "vegetation", 3: "built", 4: "water"}
GROUPS = [("1->1", "bare stable"), ("1->2", "bare -> vegetation"),
          ("2->1", "vegetation -> bare"), ("2->2", "vegetation stable"),
          ("3->3", "built stable"), ("4->4", "water stable")]

ee.data.setDeadline(900000)


_COMPOSITES = {}


def composite(year, season):
    key = (year, season)
    if key not in _COMPOSITES:
        start, end = p3.WINDOWS[f"{season}{year}"]
        med = p3.masked_collection(start, end).select(p3.BANDS).median()
        _COMPOSITES[key] = p3.indices(med)
    return _COMPOSITES[key]


def main():
    sample = load_json(SAMPLE)
    rows = (sample or {}).get("samples", {}).get("2025", {}).get("rows") or []
    if not rows:
        raise SystemExit("no probability sample - run 42 first")
    print(f"sample points: {len(rows)}", flush=True)

    d_dry = (composite(2025, "dry").select("NDVI")
             .subtract(composite(2020, "dry").select("NDVI")).rename("dNDVI_dry"))
    d_wet = (composite(2025, "wet").select("NDVI")
             .subtract(composite(2020, "wet").select("NDVI")).rename("dNDVI_wet"))
    d_bsi = (composite(2025, "dry").select("BSI")
             .subtract(composite(2020, "dry").select("BSI")).rename("dBSI_dry"))
    img = ee.Image.cat([d_dry, d_wet, d_bsi])

    feats = [ee.Feature(ee.Geometry.Point([r["lon"], r["lat"]]),
                        {"ref20": int(r["ref20"]), "ref25": int(r["ref25"]),
                         "map25": int(r["lulc_map"])})
             for r in rows]
    fc = ee.FeatureCollection(feats)
    vals = img.sampleRegions(collection=fc, properties=["ref20", "ref25", "map25"],
                             scale=250, geometries=False, tileScale=8).getInfo()
    got = []
    for f in vals["features"]:
        p = f["properties"]
        if any(p.get(k) is None for k in ("dNDVI_dry", "dNDVI_wet", "dBSI_dry")):
            continue
        got.append(p)
    print(f"values read: {len(got)} of {len(rows)}", flush=True)

    groups = {}
    for key, label in GROUPS:
        a, b = (int(x) for x in key.split("->"))
        sub = [p for p in got if int(p["ref20"]) == a and int(p["ref25"]) == b]
        if not sub:
            continue
        dd = np.array([p["dNDVI_dry"] for p in sub], float)
        dw = np.array([p["dNDVI_wet"] for p in sub], float)
        db = np.array([p["dBSI_dry"] for p in sub], float)
        groups[key] = {
            "label": label, "n": len(sub),
            "dNDVI_dry_mean": round(float(dd.mean()), 4),
            "dNDVI_dry_median": round(float(np.median(dd)), 4),
            "dNDVI_wet_mean": round(float(dw.mean()), 4),
            "dBSI_dry_mean": round(float(db.mean()), 4),
            "share_both_positive": round(float(((dd > DEADBAND) & (dw > DEADBAND)).mean()), 4),
            "share_both_negative": round(float(((dd < -DEADBAND) & (dw < -DEADBAND)).mean()), 4),
            "share_within_deadband": round(float(((np.abs(dd) <= DEADBAND) &
                                                  (np.abs(dw) <= DEADBAND)).mean()), 4),
        }
        print(f"   {label:22} n={len(sub):4d} dNDVI_dry={dd.mean():+.3f} "
              f"dNDVI_wet={dw.mean():+.3f} dBSI={db.mean():+.3f} "
              f"both_up={groups[key]['share_both_positive']:.2f}", flush=True)

    g12 = groups.get("1->2", {})
    verdict = None
    if g12:
        verdict = {
            "expected_for_real_transition": "both seasonal NDVI up, BSI down",
            "observed": (f"dry {g12['dNDVI_dry_mean']:+.3f}, wet "
                         f"{g12['dNDVI_wet_mean']:+.3f}, BSI "
                         f"{g12['dBSI_dry_mean']:+.3f}"),
            "supports_spectral_change": bool(
                g12["dNDVI_dry_mean"] > DEADBAND / 2
                and g12["dNDVI_wet_mean"] > DEADBAND / 2),
        }

    out = {"query": "52_transition_evidence",
           "method": {"source": "Phase 03 composites, independent of Dynamic World",
                      "scale_m": 250, "deadband_ndvi": DEADBAND,
                      "groups": "reference label 2020 -> reference label 2025"},
           "groups": groups, "bare_to_vegetation_verdict": verdict,
           "n_points": len(got),
           "note": ("If a reference transition is accompanied by no spectral "
                    "change, the transition belongs to the label product, not "
                    "to the landscape. Reported as evidence, not as proof: two "
                    "dates cannot establish a trajectory in either direction.")}
    save_json(OUT, out)
    print("wrote", OUT.name)


if __name__ == "__main__":
    main()
