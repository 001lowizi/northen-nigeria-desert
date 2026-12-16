"""
Phase 03 - query 29b: reference composition vs mapped composition.

The classifier is trained on a BALANCED sample (250 points per class), so its
output priors are uniform by construction and rare classes are inflated in the
map. This measures that inflation directly: the Dynamic World annual-mode
composition of the same area, in the same classes, on the same 250 m grid.

Any difference between the two columns is the balanced-training bias plus
classifier error - not land-cover change. Reported so the class-area table is
never used as an absolute accounting of settlement or cropland.

Reduced one state at a time: a single whole-area reduction of the annual label
mode stalls intermittently and returns neither a result nor an error.
"""

import importlib.util
import json
import sys
from pathlib import Path

import ee

sys.path.insert(0, str(Path(__file__).resolve().parent))

spec = importlib.util.spec_from_file_location("cls", Path(__file__).resolve().parent
                                              / "26_classification.py")
cls = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cls)

OUT = cls.DATA / "_reference_composition.json"
SCALE = 250
PX_KM2 = (SCALE / 1000.0) ** 2

results = {}
if OUT.exists():
    results = json.loads(OUT.read_text(encoding="utf-8"))

for year in (2025, 2020):
    if str(year) in results and results[str(year)].get("scale_m") == SCALE:
        print(f"{year}: cached")
        continue
    labels = cls.reference_labels(year)
    total, by_state = {}, {}
    for st in cls.STATE_NAMES:
        geom = cls.states.filter(ee.Filter.eq("GAUL1_NAME", st)).geometry()
        hist = labels.reduceRegion(ee.Reducer.frequencyHistogram(), geom, SCALE,
                                   maxPixels=1e9, tileScale=16).get("lulc").getInfo() or {}
        areas = {int(float(k)): round(v * PX_KM2, 1) for k, v in hist.items()}
        by_state[st] = areas
        for k, v in areas.items():
            total[k] = round(total.get(k, 0.0) + v, 1)
        print(f"   {st:8} {sum(areas.values()):,.0f} km2", flush=True)
    results[str(year)] = {"areas_km2": total, "by_state_km2": by_state,
                          "total_km2": round(sum(total.values()), 1), "scale_m": SCALE,
                          "source": "Dynamic World annual label mode, 250 m, summed over states"}
    print(f"{year}: { {cls.CLASSES[k]: v for k, v in sorted(total.items())} }")

OUT.write_text(json.dumps(results, indent=2), encoding="utf-8")
print("wrote", OUT.name)
