#!/usr/bin/env python3
"""After an upload: what the mapper left out goes from the changeset into the site's shared list (left.js reads it).
  bash fetch.sh "osm shops and streets" "<box>" s551; git pull --rebase     (the job also saves data/s551/left_out.json)
  python3 sync_left_out.py s551                                             -> shop_mapper/sections/left_out.json; commit it on main
The newest list counts and replaces the old one, because a page always sends its whole list. Anybody can write a changeset tag: look at the name it prints."""
import json, re, sys
ID = next((a for a in sys.argv[1:] if re.fullmatch(r"s\d{3}", a)), "s551"); P = "shop_mapper/sections/left_out.json"; A = json.load(open(P)); S = f"shop_mapper/sections/{ID}"
known = {"buildings": {f["properties"]["id"] for f in json.load(open(S + ".geojson"))["features"]}, "shops": {s["id"].split("_")[1] for s in json.load(open(S + "/shops.json"))}}
def lists(C):                                                  # {kind: (changeset, ids)}, from the newest changeset that has one
    out = {}
    for c in sorted(C, key=lambda c: -c["id"]):
        for kind in known:
            v = [c["tags"][k] for k in sorted((k for k in c["tags"] if re.fullmatch(rf"left_out:{kind}(:\d+)?", k)), key=lambda k: int((re.search(r":(\d+)$", k) or [0, 1])[1]))]
            if kind in out or not v or not all(x.startswith(ID + ": ") for x in v): continue
            out[kind] = (c, [i for x in v for i in x.split(": ", 1)[1].split() if i in known[kind]])
    return out
if __name__ == "__main__":
    L = lists(json.load(open(f"data/{ID}/left_out.json"))); print("no list in any changeset" if not L else "")
    for kind, (c, ids) in L.items():
        old = A.setdefault(ID, {}).get(kind, []); A[ID][kind] = ids; print(f"{kind}: changeset {c['id']} by {c['user']}: {' '.join(ids) or 'none'}; new: {' '.join(i for i in ids if i not in old) or '-'}; put back: {' '.join(i for i in old if i not in ids) or '-'}")
    json.dump(A, open(P, "w"), indent=1)
