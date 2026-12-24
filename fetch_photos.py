"""Download the useful Mapillary photos once (2048 px) into photos/.

Set: the side-facing iPhone drive of 1 Nov 2025 (both sides of Road 39) plus the
photos linked on the batch cards. Photos already in photos/ are skipped.
Needs MLY_TOKEN. Run by .github/workflows/fetch_photos.yml.
"""
import concurrent.futures as cf, glob, json, os, time, urllib.parse, urllib.request

SIDE_DRIVE = "vUrRQLOIuPhpdStDM0fZBK"
TOKEN = os.environ["MLY_TOKEN"]
ids = {str(f["properties"]["id"]) for f in json.load(open("data/pilot_images_iphone.geojson"))["features"]
       if f["properties"]["sequence"] == SIDE_DRIVE}
for path in glob.glob("batch/*.json"):
    for s in json.load(open(path)).get("shops", []):
        ids |= {str(s[k]) for k in ("img", "dimg") if s.get(k)}
if os.path.exists("data/photo_extra.txt"):  # dashcam side-window frames for the stretch being mapped
    ids |= set(open("data/photo_extra.txt").read().split())
os.makedirs("photos", exist_ok=True)
todo = sorted(i for i in ids if not os.path.exists(f"photos/{i}.jpg"))
print(f"{len(ids)} wanted, {len(todo)} to download")


def get(i):
    for n in range(7):
        try:
            q = urllib.parse.urlencode({"fields": "thumb_2048_url", "access_token": TOKEN})
            url = json.load(urllib.request.urlopen(f"https://graph.mapillary.com/{i}?{q}", timeout=30)).get("thumb_2048_url")
            if not url: return f"{i} Mapillary has no picture for it"
            data = urllib.request.urlopen(url, timeout=60).read()
            open(f"photos/{i}.jpg", "wb").write(data)
            return None
        except Exception as e:
            err = f"{type(e).__name__} {getattr(e, 'code', '')}"  # never print the URL: it holds the token
            time.sleep(2 ** n)
    return f"{i} {err}"


with cf.ThreadPoolExecutor(8) as ex:
    bad = [r for r in ex.map(get, todo) if r]
print(f"failed: {len(bad)}", *bad, sep="\n")
have = glob.glob("photos/*.jpg")
print(f"{len(have)} photos, {sum(map(os.path.getsize, have)) / 1e6:.0f} MB")
