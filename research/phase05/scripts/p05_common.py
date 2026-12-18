"""
Phase 05 - shared paths and definitions.

Phase 05 does not change the four-class legend or the crosswalk. It adds an
independent reference interpretation at a probability subsample of the Phase 04
sample points, compares the RF map with Dynamic World and ESA WorldCover, and
reassesses the Phase 04 change findings.
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PHASE05 = HERE.parent
REPO = PHASE05.parent.parent
PHASE04 = REPO / "research" / "phase04"
P4_SCRIPTS = PHASE04 / "scripts"
P4_DATA = PHASE04 / "data"
P3_DATA = REPO / "research" / "analysis" / "data"
DATA = PHASE05 / "data"
FIGS = PHASE05 / "figures"
TABLES = PHASE05 / "tables"
TEMP = Path("C:/Users/louis/AppData/Local/Temp/opencode/phase05")

for d in (DATA, FIGS, TABLES, TEMP):
    d.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(P4_SCRIPTS))
from p04_common import (CLASS4, CLASS4_LONG, PALETTE4, DW_TO4, load_json,  # noqa: E402,F401
                        save_json, states_mask, BBOX, STATE_NAMES)

CLASS4 = {1: "bare", 2: "vegetation", 3: "built", 4: "water"}
CLASS4_LONG = {1: "Bare land", 2: "Vegetation", 3: "Built-up", 4: "Water bodies"}
PALETTE4 = {1: "#c8b49a", 2: "#4f7d3a", 3: "#8b1a1a", 4: "#2e6f95"}

REF_FIELDS = (
    "sample_id", "year", "lat", "lon", "state", "stratum", "map_class",
    "weight_km2", "stratum_area_km2", "m_hs",
)


def jload(path, default=None):
    return load_json(path, default)


def jsave(path, obj):
    save_json(path, obj)


def read_jsonl(path):
    if not Path(path).exists():
        return []
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()
            if line.strip()]
