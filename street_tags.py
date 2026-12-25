#!/usr/bin/env python3
"""OSM as it is now around some streets: every highway with its tags, everything with an address, and the history of chosen ways.
  python3 street_tags.py west south east north [way id ...]     -> data/street_tags.json"""
import json, sys, urllib.request
def get(p):
    r = urllib.request.Request("https://api.openstreetmap.org/api/0.6/" + p, headers={"User-Agent": "slemani-shop-mapper (OSM mapping, github.com/rawazrauf)"})
    with urllib.request.urlopen(r, timeout=120) as f: return json.load(f)["elements"]
E = get("map.json?bbox=" + ",".join(sys.argv[1:5])); N = {e["id"]: (e["lon"], e["lat"]) for e in E if e["type"] == "node"}
mid = lambda e: (e["lon"], e["lat"]) if e["type"] == "node" else tuple(sum(N[n][k] for n in e["nodes"] if n in N) / max(1, sum(n in N for n in e["nodes"])) for k in (0, 1)) if e["type"] == "way" else None
out = {"roads": [{"id": e["id"], "tags": e["tags"], "g": [N[n] for n in e["nodes"] if n in N], "version": e["version"], "user": e.get("user"), "at": e.get("timestamp")} for e in E if e["type"] == "way" and "highway" in e.get("tags", {})],
       "addr": [{"type": e["type"], "id": e["id"], "ll": mid(e), "tags": e["tags"]} for e in E if any(k.startswith("addr:") for k in e.get("tags", {}))],
       "history": {i: [{k: v.get(k) for k in ("version", "user", "timestamp", "changeset", "tags")} for v in get(f"way/{i}/history.json")] for i in sys.argv[5:]}}
json.dump(out, open("data/street_tags.json", "w"), ensure_ascii=False, indent=0); print({k: len(v) for k, v in out.items()})
