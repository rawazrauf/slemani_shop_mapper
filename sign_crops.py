#!/usr/bin/env python3
"""Cut signs out of the full-size Mapillary photos, for reading names. Reads data/crop_list.json: [name, photo id, centre x, centre y, half width, half height] (shares of the photo).
Saves signs/<name>.jpg on the branch "signs". Token from MLY_TOKEN."""
import collections, concurrent.futures as cf, io, json, os, time, urllib.parse, urllib.request
from PIL import Image
T = os.environ["MLY_TOKEN"]; os.makedirs("signs", exist_ok=True); by = collections.defaultdict(list)
for n, i, *b in json.load(open("data/crop_list.json")): by[i].append((n, b))
def one(i):
    for k in range(5):
        try:
            u = json.load(urllib.request.urlopen(f"https://graph.mapillary.com/{i}?" + urllib.parse.urlencode({"fields": "thumb_original_url", "access_token": T}), timeout=60)).get("thumb_original_url")
            if not u: return f"{i} gone"
            p = Image.open(io.BytesIO(urllib.request.urlopen(u, timeout=120).read())).convert("RGB"); w, h = p.size
            for n, (x, y, a, b) in by[i]: p.crop((int(max(0, x - a) * w), int(max(0, y - b) * h), int(min(1, x + a) * w), int(min(1, y + b) * h))).save(f"signs/{n}.jpg", quality=80)
            return None
        except Exception as e: err = type(e).__name__; time.sleep(2 ** k)
    return f"{i} {err}"
with cf.ThreadPoolExecutor(6) as ex: bad = [r for r in ex.map(one, by) if r]
print(len(by), "photos there,", sum(map(len, by.values())), "crops; failed:", bad)
