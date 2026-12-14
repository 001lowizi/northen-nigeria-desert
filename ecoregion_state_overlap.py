"""Intersect RESOLVE Ecoregions 2017 (Nigeria subset) with candidate Sahelian states.

Uses the simplified geoBoundaries NGA ADM1 file already downloaded to %TEMP%.
Pure-python (ray casting); grid sampling at ~0.02 deg for area shares.
"""
import json
import math
import os
import urllib.parse
import urllib.request

BASE = ("https://services.arcgis.com/P3ePLMYs2RVChkJx/arcgis/rest/services/"
        "Resolve_Ecoregions/FeatureServer/0/query?")

ECO_NAMES = [
    "Sahelian Acacia savanna",
    "West Sudanian savanna",
    "East Sudanian savanna",
    "Lake Chad flooded savanna",
    "Guinean forest-savanna",
    "Mandara Plateau woodlands",
]

WANT = ["Sokoto", "Kebbi", "Zamfara", "Katsina", "Jigawa", "Yobe", "Borno"]


def query(where):
    params = {
        "where": where,
        "outFields": "ECO_NAME,ECO_ID,BIOME_NAME",
        "returnGeometry": "true",
        "outSR": "4326",
        "f": "json",
    }
    url = BASE + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=180) as r:
        return json.load(r)


def load_states(path):
    d = json.load(open(path, encoding="utf-8"))
    states = {}
    for f in d["features"]:
        name = f["properties"].get("shapeName")
        g = f["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        states[name] = polys
    return states


def inside_ring(ring, x, y):
    c = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            c = not c
        j = i
    return c


def in_multipoly(polys, x, y):
    for p in polys:
        if inside_ring(p[0], x, y):
            inner = any(inside_ring(h, x, y) for h in p[1:])
            if not inner:
                return True
    return False


def bbox(polys):
    xs = [pt[0] for p in polys for r in p for pt in r]
    ys = [pt[1] for p in polys for r in p for pt in r]
    return min(xs), min(ys), max(xs), max(ys)


def main():
    tmp = os.environ.get("TEMP", ".")
    states = load_states(os.path.join(tmp, "nga_adm1.geojson"))

    ecoregions = {}
    for name in ECO_NAMES:
        d = query("ECO_NAME='%s'" % name)
        polys = []
        for f in d["features"]:
            g = f["geometry"]
            polys.extend(g.get("rings", []))
            # keep rings grouped as polygons: rings[0]=exterior, rest holes handled below
        # rebuild proper multipolygon structure
        mp = []
        for f in d["features"]:
            g = f["geometry"]
            if g.get("rings"):
                mp.append(g["rings"])
        ecoregions[name] = mp
        print("loaded %-28s polygons=%d" % (name, len(mp)))

    # pre-compute bounding boxes to speed up the point-in-polygon tests
    eco_bbox = {}
    for name, mp in ecoregions.items():
        xs = [pt[0] for p in mp for r in p for pt in r]
        ys = [pt[1] for p in mp for r in p for pt in r]
        eco_bbox[name] = (min(xs), min(ys), max(xs), max(ys))

    def in_eco(name, x, y):
        b = eco_bbox[name]
        if not (b[0] <= x <= b[2] and b[1] <= y <= b[3]):
            return False
        return in_multipoly(ecoregions[name], x, y)

    print()
    step = 0.02
    header = "%-9s" % "state" + "".join("%18s" % n[:17] for n in ECO_NAMES)
    print(header)
    print("-" * len(header))

    # Also compute latitudinal extent of Sahelian Acacia savanna *inside Nigeria*
    sahel_lats = []
    for state_name, polys in states.items():
        x0, y0, x1, y1 = bbox(polys)
        y = y0
        while y <= y1:
            x = x0
            while x <= x1:
                if in_multipoly(polys, x, y):
                    if in_multipoly(ecoregions["Sahelian Acacia savanna"], x, y):
                        sahel_lats.append(y)
                x += step
            y += step

    for state_name in WANT:
        polys = states[state_name]
        x0, y0, x1, y1 = bbox(polys)
        totals = {n: 0 for n in ECO_NAMES}
        tot = 0
        y = y0
        while y <= y1:
            x = x0
            while x <= x1:
                if in_multipoly(polys, x, y):
                    w = math.cos(math.radians(y))
                    tot += w
                    for n in ECO_NAMES:
                        if in_multipoly(ecoregions[n], x, y):
                            totals[n] += w
                            break
                x += step
            y += step
        row = "%-9s" % state_name
        for n in ECO_NAMES:
            pct = 100.0 * totals[n] / tot if tot else 0.0
            row += "%17.1f%%" % pct
        print(row)

    if sahel_lats:
        print()
        print("Sahelian Acacia savanna inside Nigeria (grid sample): lat %.3f N to %.3f N"
              % (min(sahel_lats), max(sahel_lats)))


if __name__ == "__main__":
    main()
