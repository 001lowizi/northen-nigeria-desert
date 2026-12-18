"""
Phase 05 - query 55a: add ESA WorldCover 2020 labels to the Phase 04 sample
rows (WorldCover 2021 is already there as `wc21`).

ESA WorldCover available years in Earth Engine: v100 = 2020, v200 = 2021.
There is no WorldCover 2025 product; this is verified and documented in
rf_worldcover_comparison.md. WorldCover 2020 is temporally aligned with the
2020 RF map. For 2025 it is not a valid accuracy reference and is used only as
context for the RF2025 vs WorldCover comparison.

Collapse (same as Phase 04):
  10 tree, 20 shrub, 30 grass, 40 crop, 90 wetland, 95 mangrove, 100 moss -> 2 vegetation
  50 built-up -> 3
  60 bare -> 1
  80 water -> 4

The Phase 04 sample rows are read state by state, as every fine-scale sample
read in this project has to be.

Output: data/_product_sample_labels.json
"""

import time

from p05_common import DATA, P4_DATA, jload, jsave, CLASS4
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "phase04" / "scripts"))
from p04_common import ee, states, STATE_NAMES, load_json  # noqa: E402

OUT = DATA / "_product_sample_labels.json"
SAMPLE = P4_DATA / "_probability_sample.json"


def wc4(version):
    wc = ee.ImageCollection(f"ESA/WorldCover/{version}").first().select("Map")
    out = ee.Image(0).byte()
    out = out.where(wc.eq(50), 3)
    out = out.where(wc.eq(80), 4)
    for code in (10, 20, 30, 40, 90, 95, 100):
        out = out.where(wc.eq(code), 2)
    out = out.where(wc.eq(60), 1)
    return out.rename("wc").updateMask(out.neq(0))


def main():
    sample = load_json(SAMPLE)
    results = jload(OUT, default=None) or {
        "query": "55a_wc2020_labels",
        "method": {
            "worldcover_years_available": {"v100": 2020, "v200": 2021},
            "worldcover_2025_available": False,
            "collapse": "10,20,30,40,90,95,100->2 veg; 50->3 built; 60->1 bare; 80->4 water",
            "read_scale_m": 10,
        },
        "years": {},
        "_call_log": [],
    }
    img20 = wc4("v100")
    img21 = wc4("v200")
    ee.data.setDeadline(900000)
    for year in ("2020", "2025"):
        block = results["years"].setdefault(year, {})
        rows = sample["samples"][year]["rows"]
        # group by state
        by_state = {}
        for i, r in enumerate(rows):
            by_state.setdefault(r["state"], []).append((i, r))
        missing = [st for st in STATE_NAMES if st not in block]
        if not missing:
            print(year, "cached", len(block), "states")
            continue
        for st in missing:
            t0 = time.time()
            items = by_state[st]
            feats = [ee.Feature(ee.Geometry.Point([r["lon"], r["lat"]]),
                                {"idx": i, "map": int(r["lulc_map"]),
                                 "dw20": int(r["ref20"]), "dw25": int(r["ref25"]),
                                 "dw21": int(r["ref21"]), "wc21": int(r["wc21"])})
                     for i, r in items]
            fc = ee.FeatureCollection(feats)
            got = img20.addBands(img21.rename("wc21_v2")).sampleRegions(
                collection=fc,
                properties=["idx", "map", "dw20", "dw25", "dw21", "wc21"],
                scale=10, geometries=False, tileScale=8).getInfo()
            out = []
            for f in got["features"]:
                p = f["properties"]
                out.append({
                    "idx": int(p["idx"]), "map": int(p["map"]),
                    "dw20": int(p["dw20"]), "dw25": int(p["dw25"]),
                    "dw21": int(p["dw21"]), "wc21": int(p["wc21"]),
                    "wc20": int(p["wc"]), "wc21_v2": int(p["wc21_v2"]),
                })
            block[st] = out
            results["_call_log"].append({"op": f"wc2020 sample {year} {st}",
                                          "n": len(out),
                                          "seconds": round(time.time() - t0, 1)})
            jsave(OUT, results)
            agree = sum(1 for r in out if r["wc21"] == r["wc21_v2"]) / max(1, len(out))
            print(f"   {year} {st:8} n={len(out)} wc21 reproducibility={agree:.3f} "
                  f"{time.time() - t0:.1f}s", flush=True)
    print("done")


if __name__ == "__main__":
    main()
