#!/usr/bin/env python3
"""Download OSM buildings and existing POIs within 80 m of Road 39 (Overpass)."""
import json, urllib.parse, urllib.request
ids = "462555096,1138708424"
q = f"""[out:json][timeout:120];
way(id:{ids})->.road;
(
  way(around.road:80)["building"];
  relation(around.road:80)["building"];
  nwr(around.road:80)["shop"];
  nwr(around.road:80)["amenity"];
  nwr(around.road:80)["office"];
  nwr(around.road:80)["tourism"];
  nwr(around.road:80)["leisure"];
  nwr(around.road:80)["healthcare"];
  nwr(around.road:80)["craft"];
);
out body geom;"""
# side streets: the fixed reference points for the street strip
q2 = f"""[out:json][timeout:120];way(id:{ids})->.road;way(around.road:25)["highway"];out body geom;"""
import time
urls = ("https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter",
        "https://maps.mail.ru/osm/tools/overpass/api/interpreter", "https://overpass.kumi.systems/api/interpreter")


def ask(q):
    for url in urls * 3:
        try:
            req = urllib.request.Request(url, data=urllib.parse.urlencode({"data": q}).encode(),
                                         headers={"User-Agent": "slemani-shop-mapper (OSM mapping, github.com/rawazrauf)"})
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.load(r)
        except Exception as e:
            print(url, e)
            time.sleep(15)
    raise SystemExit("All Overpass servers failed")


json.dump(ask(q2), open("data/osm_streets.json", "w"), separators=(",", ":"))
d = ask(q)
els = d["elements"]
json.dump(d, open("data/osm_area.json", "w"), separators=(",", ":"))
b = sum(1 for e in els if "building" in e.get("tags", {}))
print(len(els), "elements;", b, "buildings;", len(els) - b, "POIs/other")
