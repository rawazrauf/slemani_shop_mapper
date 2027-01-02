#!/usr/bin/env python3
"""Puts a prepared section on the site, for whoever looks after the repo: python3 publish_section.py s205, after its pull request into tools was merged. Then commit on main."""
import glob, json, os, shutil, subprocess, sys
import numpy as np
from PIL import Image
from section_geo import Line, sec_id, xy
sid = sec_id(sys.argv[1]); D, S = f"data/{sid}", "shop_mapper/sections"

def problems():
    """Nothing goes in front of a mapper with a known fault (Rawaz, 30 Dec 2026): no building without its street picture, and every problem the preparer reported is dealt with first."""
    bad = []; G = Line(sid); F = json.load(open(f"{D}/outlines.geojson"))["features"]
    for side in ("left", "right"):
        if not any(f["properties"]["side"] == side for f in F): continue
        if not os.path.exists(f"{D}/front/{side}.json"): bad.append(f"{side}: no street picture"); continue
        J = json.load(open(f"{D}/front/{side}.json")); im = np.concatenate([np.array(Image.open(f"{D}/front/{side}_{k}.webp").convert("L")) for k in range(-(-J["w"] // J["tile"]))], 1); im = im[:, ::-1] if J["flip"] else im
        low = im[-round(8 * J["px"]):]                       # the lowest 8 m; the sky above may be missing
        for f in F:
            if f["properties"]["side"] != side: continue
            s = [G.sc(xy(*p))[1] for p in f["geometry"]["coordinates"][0]]; a, b = max(0, min(s)), min(G.L, max(s)); part = low[:, round(a * J["px"]):round(b * J["px"])]
            if b - a > 2 and (e := float((part < 30).mean(0).__gt__(.8).mean())) > .15 and e * (b - a) > 1.5: bad.append(f"{f['properties']['id']}: {e:.0%} of its front is black in the street picture")
    if not os.path.exists(f"{D}/checked.md"): bad.append(f"{D}/checked.md is missing: go through stuck.md, front_report.md and shops_report.md, repair what they report, and write one line for each problem: what was done, or why it can stay")
    elif "OPEN:" in open(f"{D}/checked.md", encoding="utf-8").read(): bad.append(f"{D}/checked.md still has a line with OPEN:")
    return bad
if bad := problems(): sys.exit("NOT PUBLISHED. Repair this first:\n  " + "\n  ".join(bad))
os.makedirs(f"{S}/{sid}", exist_ok=True)
shutil.copy(f"{D}/outlines.geojson", f"{S}/{sid}.geojson"); [shutil.copy(f, f"{S}/{sid}/") for f in glob.glob(f"{D}/front/*")]
def reshape():
    """Shapes in OSM that the preparer found too rough (reshape in outline.json) go on the mapper's list, under what to put right first. An item that's there already, for the same way, stays as it is."""
    R = [r for r in json.load(open(f"{D}/outline.json", encoding="utf-8")).get("reshape", []) if r.get("fits") is False] if os.path.exists(f"{D}/outline.json") else []
    if not R: return
    T = json.load(open(f"{D}/todo.json", encoding="utf-8")) if os.path.exists(f"{D}/todo.json") else {}; have = {i.get("way") for k in ("first", "last") for i in T.get(k, [])}
    since = max(e.get("timestamp", "") for e in json.load(open(f"data/around_{sid}.json")))      # the newest edit in our copy of OSM: whatever comes later may be the repair
    new = [{"way": r["way"], "since": since, "text": f"Reshape this one: {r.get('name') or ' and '.join(r['buildings'])}", "more": r["why"]} for r in R if r["way"] not in have]
    T["first"] = T.get("first", []) + new; json.dump(T, open(f"{D}/todo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(f"{len(new)} shapes of OSM to correct, added to todo.json")
reshape()
if os.path.exists(f"{D}/todo.json"): shutil.copy(f"{D}/todo.json", f"{S}/{sid}/")          # title, what has to be put right in OSM first, and last: the home page shows it until it's done
json.dump(sorted(f[:-8] for f in os.listdir(S) if f.endswith(".geojson")), open(f"{S}/index.json", "w"))       # the home page's list of sections
if os.path.exists(f"{D}/shops_checked.json"): subprocess.run([sys.executable, "shop_page.py", sid], check=True)
print(f"section.html?s={sid} and shops.html?s={sid}: commit sections/ on main. For the buildings page the claim gets the label prepared.")
