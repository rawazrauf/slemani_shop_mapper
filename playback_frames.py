"""Every photo of the side-facing drives in data/playback_<road>.json, at 1024 px, for the playbacks on the page.
Saves <id>.jpg and frames.json (id, drive, time, position, direction) in playback/. Needs MLY_TOKEN; run by playback_frames.yml. Photos already there are skipped."""
import concurrent.futures as cf, glob, json, os, time, urllib.parse, urllib.request
T = os.environ["MLY_TOKEN"]; OUT = "playback"; os.makedirs(OUT, exist_ok=True)
def get(path, **q):
    for k in range(5):
        try: return json.load(urllib.request.urlopen(f"https://graph.mapillary.com/{path}?" + urllib.parse.urlencode(dict(q, access_token=T)), timeout=60))
        except Exception as e: err = type(e).__name__; time.sleep(2 ** k)      # never print the address: it holds the token
    return {"error": err}
seqs = sorted({q[0] for f in glob.glob("data/playback_road*.json") for d in json.load(open(f)).get("sides", {}).values() for p in d["plays"] for q in p["parts"]})
ids = [(d["id"], s) for s in seqs for d in get("image_ids", sequence_id=s).get("data", [])]; print(len(seqs), "drives,", len(ids), "photos")
def one(a):
    r = get(a[0], fields="id,captured_at,computed_geometry,geometry,computed_compass_angle,compass_angle,quality_score,width,height,make,model,thumb_1024_url"); p = f"{OUT}/{a[0]}.jpg"
    if "error" in r or not r.get("thumb_1024_url"): return None
    if not os.path.exists(p):
        for k in range(4):
            try: b = urllib.request.urlopen(r["thumb_1024_url"], timeout=60).read(); open(p, "wb").write(b); break
            except Exception: time.sleep(2 ** k)
        else: return None
    c = (r.get("computed_geometry") or r["geometry"])["coordinates"]
    return dict(id=a[0], seq=a[1], t=r["captured_at"], c=[round(x, 7) for x in c], gps=[round(x, 7) for x in r["geometry"]["coordinates"]], a=r.get("computed_compass_angle", r.get("compass_angle")), q=r.get("quality_score"), w=r["width"], h=r["height"], make=r.get("make"))
with cf.ThreadPoolExecutor(12) as ex: R = [r for r in ex.map(one, ids) if r]
json.dump(sorted(R, key=lambda r: (r["t"], r["id"])), open(f"{OUT}/frames.json", "w")); J = glob.glob(OUT + "/*.jpg")
print(len(R), "of", len(ids), "saved;", len(J), "photos,", round(sum(map(os.path.getsize, J)) / 1e6), "MB")

# windscreen photos picked in data/forward_ids.json (id, direction, metres along the road, metres across), at 2048 px, used to count floors
if os.path.exists("data/forward_ids.json"):
    os.makedirs(OUT + "/fwd", exist_ok=True)
    def fwd(i):
        p = f"{OUT}/fwd/{i}.jpg"
        if os.path.exists(p): return 1
        r = get(i, fields="thumb_2048_url")
        for k in range(4):
            try: b = urllib.request.urlopen(r["thumb_2048_url"], timeout=60).read(); open(p, "wb").write(b); return 1
            except Exception: time.sleep(2 ** k)
        return 0
    with cf.ThreadPoolExecutor(12) as ex: L = list(ex.map(fwd, [q[0] for q in json.load(open("data/forward_ids.json"))]))
    print("forward photos:", sum(L), "of", len(L))
