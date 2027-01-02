#!/usr/bin/env python3
"""The two zips and the text for a finished section's GitHub release (used for 291, made from the pattern of 198).
1. bash fetch.sh "osm shops and streets" "<box>" "s291"; git pull --rebase; python3 release_section.py s291 ids       prints the photo numbers
2. bash fetch.sh "look up photos" "" "<those numbers>"; clone the branch previews to /tmp/prev and city-images to /tmp/ci
3. python3 release_section.py s291 build "<title>" "<length in m>" "<day, 31 December 2026>" "<preparation>"          writes /tmp/rel/ (zips, notes.md)
Stops if a photo is missing or anybody but rawaz85 has photos within 300 m: then the credits have to be written by hand.
Rawaz publishes the release (tag section-<no>, target tools); then finish_section.py."""
import collections, contextlib, csv, datetime as dt, glob, gzip, io, json, math, os, re, shutil, sys, zipfile
from xml.sax.saxutils import quoteattr as qa
ID, step, *rest = sys.argv[1:]; NO = ID[1:]; SITE = f"shop_mapper/sections/{ID}"; DATA = f"data/{ID}"
sys.argv = ["x", ID]; G = {}
PICK = json.load(open(DATA + "/release.json")) if os.path.exists(DATA + "/release.json") else None      # a section with no prepared buildings (136): the outlines and places are named by hand, from what OSM has along the road
if PICK:
    X = json.load(open(f"data/around_{ID}.json")); n = {e["id"]: e for e in X if e["type"] == "node"}; w = {e["id"]: e for e in X if e["type"] == "way"}
    first = lambda i: n[w[i]["nodes"][0]]
    G = dict(N=n, W=w, OUT=set(), use={i: f"B{k}" for k, i in enumerate(PICK["buildings"], 1)}, seen=set(PICK["places"]), F=PICK["buildings"], S=PICK["places"], lon0=first(PICK["buildings"][0])["lon"], lat0=first(PICK["buildings"][0])["lat"])
else:
    with contextlib.redirect_stdout(io.StringIO()): exec(open("check_section.py").read(), G)
N, W, use, seen = G["N"], G["W"], G["use"], G["seen"]; pid = lambda T: re.findall(r"\d{12,18}", T.get("mapillary", ""))
num = lambda w: (use[w["id"]][0], int(re.sub(r"\D", "", use[w["id"]]))); ways = sorted((W[w] for w in use), key=num); shops = sorted((N[i] for i in seen), key=lambda e: e["lon"])
NOT = sorted(G["OUT"] - set(use.values()))      # left out by the mapper: said in the text, not missing
if len(ways) + len(NOT) != len(G["F"]) or len(shops) != len(G["S"]): sys.exit(f"Not finished: {len(ways)} of {len(G['F'])} buildings, {len(shops)} of {len(G['S'])} shops")
if step == "ids": print(*sorted({p for e in ways + shops for p in pid(e["tags"])})); sys.exit()
IGN = {x[7:] for x in rest if x.startswith("ignore=")}; title, length, day, prep = [x for x in rest if not x.startswith("ignore=")]; O = "/tmp/rel"; shutil.rmtree(O, ignore_errors=True); D, P = f"{O}/section-{NO}-osm-data", f"{O}/section-{NO}-imagery"
for d in (D, *(f"{P}/{x}" for x in ("photos", "signs", "sign-views", "street-picture", "photo-sheets"))): os.makedirs(d)
meta = lambda e: {"osm_type": e["type"], "osm_id": e["id"], "osm_version": e["version"], "osm_timestamp": e["timestamp"], "osm_url": f"https://www.openstreetmap.org/{e['type']}/{e['id']}"}
def ring(w):
    r = [[N[n]["lon"], N[n]["lat"]] for n in w["nodes"]]; assert r[0] == r[-1]
    return r if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:])) > 0 else r[::-1]
fb = [dict(type="Feature", id=f"way/{w['id']}", geometry=dict(type="Polygon", coordinates=[ring(w)]), properties={**w["tags"], "section_building": use[w["id"]], **meta(w)}) for w in ways]
fs = [dict(type="Feature", id=f"node/{e['id']}", geometry=dict(type="Point", coordinates=[e["lon"], e["lat"]]), properties={**e["tags"], **meta(e)}) for e in shops]
for n, f in (("buildings", fb), ("shops", fs)): json.dump(dict(type="FeatureCollection", name=f"Section {NO} {n}", attribution="© OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright", features=f), open(f"{D}/{n}.geojson", "w"), ensure_ascii=False, indent=1)
kind = lambda T: next((f"{k}={T[k]}" for k in ("shop", "amenity", "office", "tourism", "leisure", "healthcare", "craft") if k in T), "")
def table(f, H, rows):
    with open(f, "w", newline="", encoding="utf-8-sig") as h: w = csv.writer(h); w.writerow(H); w.writerows(rows)
L4 = ("name", "name:ckb", "name:ar", "name:en")
table(f"{D}/shops.csv", [*L4, "type", "level", "phone", "check_date", "lat", "lon", "mapillary", "osm_url"], [[*(e["tags"].get(k, "") for k in L4), kind(e["tags"]), e["tags"].get("level", ""), e["tags"].get("phone") or e["tags"].get("contact:phone", ""), e["tags"].get("check_date", ""), e["lat"], e["lon"], e["tags"].get("mapillary", ""), meta(e)["osm_url"]] for e in shops])
with open(f"{D}/section-{NO}.osm", "w", encoding="utf-8") as h:
    h.write('<?xml version="1.0" encoding="UTF-8"?>\n<osm version="0.6" generator="slemani_shop_mapper" copyright="OpenStreetMap and contributors" attribution="https://www.openstreetmap.org/copyright" license="https://opendatacommons.org/licenses/odbl/1-0/" upload="false">\n')
    tags = lambda e: "".join(f"  <tag k={qa(k)} v={qa(v)}/>\n" for k, v in (e.get("tags") or {}).items()); m = lambda e: f'id="{e["id"]}" version="{e["version"]}" timestamp="{e["timestamp"]}" visible="true"'
    for i in sorted({n for w in ways for n in w["nodes"]} | {e["id"] for e in shops}): e = N[i]; h.write(f' <node {m(e)} lat="{e["lat"]}" lon="{e["lon"]}">\n{tags(e)} </node>\n')
    for w in sorted(ways, key=lambda w: w["id"]): h.write(f" <way {m(w)}>\n" + "".join(f'  <nd ref="{n}"/>\n' for n in w["nodes"]) + tags(w) + " </way>\n")
    h.write("</osm>\n")
# ---- imagery
I = {i["id"]: i for i in json.load(open("/tmp/prev/info.json"))}; by = collections.defaultdict(list)
for w in ways:
    for p in pid(w["tags"]): by[p].append(f"building {use[w['id']]}" + (f" ({w['tags']['name']})" if "name" in w["tags"] else ""))
for e in shops:
    for p in pid(e["tags"]): by[p].append(f"shop {e['tags'].get('name', '')}".strip())
if set(by) != set(I): sys.exit("The photos in /tmp/prev aren't the ones OSM points to now: do steps 1 and 2 again")
ME = "1706645850736221"; a, b = G["lat0"], G["lon0"]; others = {i["creator"]["username"] for i in I.values()} - {"rawaz85"} | {r[2] for r in json.load(gzip.open(glob.glob("/tmp/ci/*.gz")[0])) if r[2] != ME and math.hypot((r[1] - a) * 110950, (r[0] - b) * 90500) < 300 + float(length)}
others -= IGN      # ignore=<Mapillary user number>: only after checking that none of their photos is used (468 and 551: a few of 2019 at the edge)
if others: sys.exit(f"Photos of others nearby, write the credits by hand: {others}")
for p in I: shutil.copy(f"/tmp/prev/{p}.jpg", P + "/photos/")
for g, d in ((SITE + "/signs/*.webp", "signs"), (SITE + "/sign_views/*.webp", "sign-views"), (SITE + "/*.webp", "street-picture"), (DATA + "/fronts/*.jpg", "photo-sheets")):
    for f in glob.glob(g): shutil.copy(f, f"{P}/{d}/")
    if not os.listdir(f"{P}/{d}"): sys.exit(f"No files for {d}")
V = {v[0]: v for v in json.load(open(DATA + "/views.json"))}; what = collections.defaultdict(set)
def ids(o):
    for v in o.values() if isinstance(o, dict) else o if isinstance(o, list) else (): yield from ids(v)
    if isinstance(o, str) and re.fullmatch(r"\d{14,18}", o): yield o
def cam(o):
    for k, v in o.items():
        if isinstance(v, dict): yield from cam(v)
        elif k == "photos": yield from (x[0] for x in v)
for p in I: what[p].add("photos")
for f in glob.glob(P + "/sign-views/*.webp"): what[os.path.basename(f)[:-5].split("_")[-1]].add("sign-views")
for r in json.load(open(DATA + "/fronts.json"))["rows"]:
    for q in filter(None, r["photos"]): what[q["id"]].add("photo-sheets")
for p in ids(json.load(open(DATA + "/signs.json"))):
    if p in V: what[p].add("signs")
for p in cam(json.load(open(DATA + "/cameras.json"))): what[p].add("street-picture")
for f in glob.glob(DATA + "/front_gap_*.json"):
    for p in json.load(open(f))["photos"]: what[p].add("street-picture")
day_of = {q["photo"]: q["day"] for v in json.load(open(DATA + "/sign_views.json")).values() for q in v} if os.path.exists(DATA + "/sign_views.json") else {}
when = lambda p: V[p][4] if p in V else str(dt.datetime.fromtimestamp(I[p]["captured_at"] / 1000 + 10800, dt.timezone.utc).date()) if p in I else day_of.get(p, "")
table(P + "/photos.csv", ["mapillary_id", "photographer", "day", "lat", "lon", "used_in", "evidence_for_in_osm", "link"], [[p, "rawaz85", when(p), *(V[p][1:3] if p in V else ["", ""]), " + ".join(sorted(what[p])), "; ".join(by.get(p, [])), f"https://www.mapillary.com/app/?pKey={p}&focus=photo"] for p in sorted(what, key=lambda p: ("photos" not in what[p], p))])
# ---- texts
nl = sum("building:levels" in w["tags"] for w in ways); nn = sum("name" in e["tags"] for e in shops); B, S = len(ways), len(shops)
body = f"""Buildings and shops along {length} m of Malik Mahmud Ring Road (شەقامی بازنەیی مەلیک مەحمود), both sides, mapped from street photos.
This is how the section stood in OpenStreetMap on **{day}**. OpenStreetMap itself is the living version.

- **{B} buildings** with outline{' and number of floors' if nl == B else f', {nl} of them with number of floors'}{f'. {len(NOT)} more, mostly houses without a sign, were left out on purpose' if NOT else ''}
- **{S} shops** and other businesses, with {'name, ' if nn == S else ''}type, floor, address and the photo each was read from
- **{len(I)} street photos** that these entries point to, plus the sign cut-outs and the street picture made from Mapillary photos

An AI prepared outlines and names. Rawaz checked and corrected them against the photos and uploaded them to OpenStreetMap. Nobody has checked them on the spot yet.

## Who did it
| Photos (Mapillary) | Preparation | OSM mapping |
|---|---|---|
| [rawaz85](https://www.mapillary.com/app/user/rawaz85) | {prep} | [Rawaz](https://www.openstreetmap.org/user/Rawaz) |

## Files
**section-{NO}-osm-data.zip**
- `buildings.geojson`, `shops.geojson`: all tags, for QGIS, geojson.io and others
- `shops.csv`: the shops as a table, opens in Excel or Numbers
- `section-{NO}.osm`: the same in OpenStreetMap's own format, for JOSM. To look at, not to upload again

**section-{NO}-imagery.zip**
- `photos/`: the {len(I)} photos, named by their Mapillary number, up to 2048 px wide
- `signs/`, `sign-views/`: the shop signs, cut out, and the same signs in other photos
- `street-picture/`: the fronts of both sides, put together from many photos
- `photo-sheets/`: the overview sheets used to describe the buildings
- `photos.csv`: every photo used, with photographer, link and what it shows

Older entries of other mappers nearby aren't included.

## Licences
- **Map data:** © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)
- **Photos and all pictures made from them:** rawaz85 on [Mapillary](https://www.mapillary.com), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Signs were cut out, enlarged and joined.
"""
if PICK:      # say what is true here: the entries are OSM's along the road, of several origins, and not all have every tag
    i, j = body.index("- **", body.index("OpenStreetMap itself")), body.index("- **" + str(len(I)) + " street photos**")
    body = body[:i] + f"- **{B} buildings** and 3D parts along the road, {nl} of them with number of floors\n- **{S} shops** and other places, {nn} of them named\n" + body[j:]
    i, j = body.index("An AI prepared"), body.index("## Who did it")
    body = body[:i] + "An AI read the shop signs from the photos. Rawaz checked them, added to them from local knowledge, drew buildings and cleared out old entries in OpenStreetMap. Not everything here comes from the photos.\n\n" + body[j:]
    body = body.replace("Older entries of other mappers nearby aren't included.", "Places on the side streets aren't included.")
open(O + "/notes.md", "w").write(body)
for d in (D, P):
    open(d + "/README.md", "w").write(f"# Section {NO}: {title}, Slemani (Sulaymaniyah)\n\n" + body); q = shutil.make_archive(d, "zip", O, os.path.basename(d)); assert zipfile.ZipFile(q).testzip() is None; print(os.path.basename(q), round(os.path.getsize(q) / 1e6, 2), "MB")
print(B, "buildings,", nl, "with floors,", S, "shops,", nn, "named;", len(what), "photos behind it;", {d: len(os.listdir(f"{P}/{d}")) for d in ("photos", "signs", "sign-views", "street-picture", "photo-sheets")})
