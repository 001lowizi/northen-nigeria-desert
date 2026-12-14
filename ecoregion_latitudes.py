import urllib.request, urllib.parse, json

BASE = ("https://services.arcgis.com/P3ePLMYs2RVChkJx/arcgis/rest/services/"
        "Resolve_Ecoregions/FeatureServer/0/query?")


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


names = [
    "Sahelian Acacia savanna",
    "West Sudanian savanna",
    "East Sudanian savanna",
    "Lake Chad flooded savanna",
    "Guinean forest-savanna",
    "Mandara Plateau woodlands",
]

for name in names:
    d = query("ECO_NAME='%s'" % name)
    lats = []
    lons = []
    for f in d["features"]:
        g = f["geometry"]
        for ring in g.get("rings", []):
            for x, y in ring:
                # Nigeria longitude band only
                if 2.6 <= x <= 14.7:
                    lats.append(y)
                    lons.append(x)
    if lats:
        print("%-28s lat %.3f N to %.3f N   lon %.3f to %.3f  (n=%d)"
              % (name, min(lats), max(lats), min(lons), max(lons), len(lats)))
    else:
        print("%-28s no vertices inside Nigeria lon band" % name)
