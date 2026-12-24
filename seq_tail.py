#!/usr/bin/env python3
"""Photos of a drive that lie outside the road's corridor (its end, or a corner): python3 seq_tail.py W S E N <sequence id>...
Writes data/seq_tail.json (id, sequence, captured_at, position, direction) and adds the ids to data/photo_extra.txt for fetch_photos.py."""
import concurrent.futures as cf, json, os, sys, time, urllib.parse, urllib.request
T = os.environ["MLY_TOKEN"]; W, S, E, N = map(float, sys.argv[1:5])
def get(path, **q):
    for k in range(5):
        try: return json.load(urllib.request.urlopen(f"https://graph.mapillary.com/{path}?" + urllib.parse.urlencode(dict(q, access_token=T)), timeout=60))
        except Exception as e: err = type(e).__name__; time.sleep(2 ** k)
    return {"error": err}
ids = [(d["id"], s) for s in sys.argv[5:] for d in get("image_ids", sequence_id=s).get("data", [])]; print(len(ids), "photos in", len(sys.argv) - 5, "drives")
def one(a):
    r = get(a[0], fields="id,captured_at,computed_geometry,geometry,computed_compass_angle,compass_angle,make,model"); g = (r.get("computed_geometry") or r.get("geometry") or {}).get("coordinates")
    return dict(id=a[0], sequence=a[1], captured_at=r.get("captured_at"), c=g, angle=r.get("computed_compass_angle"), make=r.get("make")) if g else None
with cf.ThreadPoolExecutor(8) as ex: R = [r for r in ex.map(one, ids) if r and W <= r["c"][0] <= E and S <= r["c"][1] <= N]
json.dump(sorted(R, key=lambda r: (r["sequence"], r["captured_at"])), open("data/seq_tail.json", "w")); have = set(open("data/photo_extra.txt").read().split()); new = [r["id"] for r in R if r["id"] not in have]; open("data/photo_extra.txt", "a").write("".join(i + "\n" for i in new)); print(len(R), "inside the box,", len(new), "new")
