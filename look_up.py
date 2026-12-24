"""Details and a 1024 px copy of single Mapillary photos: python3 look_up.py <photo id>... -> previews/<id>.jpg and previews/info.json. Needs MLY_TOKEN (never written out)."""
import json, os, sys, urllib.parse, urllib.request
T = os.environ["MLY_TOKEN"]; os.makedirs("previews", exist_ok=True); out = []
F = "id,make,model,width,height,captured_at,camera_type,sequence,geometry,computed_geometry,computed_compass_angle,creator,thumb_1024_url"
for i in sys.argv[1:]:
    try:
        r = json.load(urllib.request.urlopen(f"https://graph.mapillary.com/{int(i)}?" + urllib.parse.urlencode(dict(fields=F, access_token=T)), timeout=60)); u = r.pop("thumb_1024_url", None); out.append(r)
        if u: open(f"previews/{int(i)}.jpg", "wb").write(urllib.request.urlopen(u, timeout=60).read())
    except Exception as e: out.append({"id": i, "error": type(e).__name__})   # never print the address: it holds the token
json.dump(out, open("previews/info.json", "w"), indent=1); print(json.dumps(out))
