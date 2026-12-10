import json, urllib.request, urllib.parse, time, os

MIRRORS = ["https://overpass.kumi.systems/api/interpreter",
           "https://overpass-api.de/api/interpreter"]
BBOXES = {"cairo": "29.95,31.10,30.32,31.95", "giza": "29.45,30.30,30.16,31.35"}

def run(query):
    data = urllib.parse.urlencode({"data": query}).encode()
    last = None
    for base in MIRRORS:
        for attempt in range(3):
            try:
                req = urllib.request.Request(base, data=data,
                        headers={"User-Agent": "EMap-University-Project/1.0 (student project)"})
                with urllib.request.urlopen(req, timeout=180) as resp:
                    raw = resp.read().decode("utf-8")
                return json.loads(raw)
            except Exception as exc:
                last = exc
                print("  fail:", base, "attempt", attempt + 1, exc)
                time.sleep(8)
    raise last

for key, bbox in BBOXES.items():
    path = "osm_%s.json" % key
    if os.path.exists(path):
        print(key, "cached")
        continue
    query = '[out:json][timeout:120];nwr["amenity"="hospital"](%s);out center;' % bbox
    payload = run(query)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload["elements"], fh)
    print(key, "elements:", len(payload["elements"]))
    time.sleep(5)

for key in BBOXES:
    elements = json.load(open("osm_%s.json" % key))
    named = [e for e in elements if (e.get("tags", {}).get("name:en") or e.get("tags", {}).get("name"))]
    print(key, "total:", len(elements), "named:", len(named))
