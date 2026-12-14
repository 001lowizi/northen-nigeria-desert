"""
Post-processing for query 05 - NO Earth Engine calls.

The payload saved by 05_ecoregions.py already contains the full intersection
geometry for each ecoregion, so bounding latitudes and area shares are
computed locally from that file rather than re-querying Earth Engine.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

with open(HERE / "_ecoregions_in_study_area.json", encoding="utf-8") as fh:
    payload = json.load(fh)

rows = payload["ecoregions_intersecting"]
if rows and isinstance(rows[0], dict) and "properties" in rows[0]:
    rows = [ft["properties"] for ft in rows]
rows = [r for r in rows if (r.get("overlap_km2") or 0) > 1]


def iter_coords(obj):
    """Yield (lon, lat) pairs from a GeoJSON geometry (any depth)."""
    if isinstance(obj, (list, tuple)):
        if len(obj) >= 2 and all(isinstance(v, (int, float)) for v in obj[:2]):
            yield float(obj[0]), float(obj[1])
        else:
            for item in obj:
                yield from iter_coords(item)


# Bounding box of each intersection. Preferred: server-side bounds computed
# from the intersection geometry (script 05, "min_lat".."max_lon" properties).
# Fallback: derive from returned GeoJSON geometry if present.
geoms = payload["ecoregions_intersecting"]
if geoms and isinstance(geoms[0], dict) and "geometry" in geoms[0]:
    by_name = {}
    for ft in geoms:
        props = ft.get("properties", {})
        lons, lats = [], []
        for lon, lat in iter_coords(ft["geometry"]["coordinates"]):
            lons.append(lon)
            lats.append(lat)
        by_name[props.get("eco_name")] = (min(lats), max(lats), min(lons), max(lons))
    for r in rows:
        bb = by_name.get(r["eco_name"])
        if bb:
            r["_min_lat"], r["_max_lat"], r["_min_lon"], r["_max_lon"] = bb
else:
    for r in rows:
        r["_min_lat"] = r.get("min_lat")
        r["_max_lat"] = r.get("max_lat")
        r["_min_lon"] = r.get("min_lon")
        r["_max_lon"] = r.get("max_lon")

total = sum(r["overlap_km2"] for r in rows)

print("=" * 92)
print("ECOREGION COMPOSITION OF THE 7-STATE STUDY AREA (from saved query-05 payload)")
print("=" * 92)
print(f"{'ecoregion':32s} {'km2':>10s} {'share':>7s}  intersection lat/lon band")
print("-" * 92)
for r in sorted(rows, key=lambda x: -x["overlap_km2"]):
    band = (f"{r.get('_min_lat', float('nan')):.2f}-{r.get('_max_lat', float('nan')):.2f}N, "
            f"{r.get('_min_lon', float('nan')):.2f}-{r.get('_max_lon', float('nan')):.2f}E"
            if "_min_lat" in r else "n/a")
    print(f"{r['eco_name'][:32]:32s} {r['overlap_km2']:>10,} "
          f"{100 * r['overlap_km2'] / total:>6.1f}%  {band}")
print("-" * 92)
print(f"{'TOTAL':32s} {total:>10,}")

# Sahelian vs non-Sahelian split
sahel = sum(r["overlap_km2"] for r in rows
            if "sahel" in r["eco_name"].lower() or "lake chad" in r["eco_name"].lower())
print(f"\nSahelian Acacia savanna share      : "
      f"{100 * sum(r['overlap_km2'] for r in rows if 'sahel' in r['eco_name'].lower()) / total:.1f}%")
print(f"Sahel + Lake Chad flooded savanna   : {100 * sahel / total:.1f}%")

with open(HERE / "_ecoregions_postprocessed.json", "w", encoding="utf-8") as fh:
    json.dump({"total_km2": total, "ecoregions": rows}, fh, indent=2)
print("\nSaved -> research/feasibility/scripts/_ecoregions_postprocessed.json")
