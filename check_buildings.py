#!/usr/bin/env python3
"""Checks the list of buildings of a section (playbook/describe-buildings.md). It can't see whether a building is described well, only whether the list is complete and fits together.
  python3 check_buildings.py s198"""
import collections, json, re, sys
from section_geo import Line, sec_id
d = "data/" + sec_id(sys.argv[1]); F = json.load(open(d + "/fronts.json")); F["length"] = max(F["length"], round(Line(sys.argv[1]).L)); L = json.load(open(d + "/buildings_read.json")); R = {r["no"]: r for r in json.load(open(d + "/read.json"))}; along = {f["no"]: (f["side"], f["along"]) for f in json.load(open(d + "/signs.json"))["fronts"]}; bad, look = [], []
KEYS = {"side", "order", "what", "from_m", "to_m", "name", "kind", "floors", "floors_sure", "colour", "osm_way", "shops", "extra", "photos", "sure", "note"}; KIND = {"commercial", "retail", "hotel", "apartments", "residential", "house", "office", "roof", "construction", "yes"}
ways = {o["way"]: o for o in F["in_osm"] if o["what"] == "building"}; near = {w["id"] for w in json.load(open(d + "/osm_now.json")) if w["type"] == "way" and "building" in w.get("tags", {})}; sheets = {r["sheet"] for r in F["rows"]}; seen = collections.Counter()
for side in ("left", "right"):
    S = [b for b in L if b.get("side") == side]
    if not S: bad.append(f"nothing on the {side} side"); continue
    if [b.get("order") for b in S] != list(range(1, len(S) + 1)): bad.append(f"{side}: order must be 1, 2, 3 ...")
    end = None
    for b in S:
        t = f"{side} {b.get('order')}"
        if set(b) != KEYS: bad.append(f"{t}: fields differ: {sorted(set(b) ^ KEYS)}"); continue
        if not all(isinstance(b[k], (int, float)) for k in ("from_m", "to_m")) or b["to_m"] <= b["from_m"]: bad.append(f"{t}: from_m has to be smaller than to_m"); continue
        if end is None:
            if not -50 <= b["from_m"] <= 6: bad.append(f"{t}: the first entry starts at about 0 m, or before it (down to -50) if a building with one of our signs stands there")
        elif abs(b["from_m"] - end) > 6: bad.append(f"{t}: starts at {b['from_m']} m, but the one before ends at {end} m")
        end = b["to_m"]
        if b["what"] not in ("building", "gap"): bad.append(f"{t}: what is building or gap")
        if b["what"] == "gap":
            if not b["note"]: bad.append(f"{t}: say in note what kind of gap this is")
            if b["shops"] or b["extra"]: look.append(f"{t}: a gap with shops? A kiosk is fine, say so in note")
        else:
            if b["kind"] not in KIND: bad.append(f"{t}: kind {b['kind']!r}")
            if not isinstance(b["floors"], int) or not 1 <= b["floors"] <= 40: bad.append(f"{t}: floors has to be a whole number")
            if not re.fullmatch(r"#[0-9a-fA-F]{6}", b["colour"] or ""): bad.append(f"{t}: colour as #rrggbb")
            if b["to_m"] - b["from_m"] > 70: look.append(f"{t}: {b['to_m'] - b['from_m']:.0f} m wide, really one building?")
        if b["osm_way"] is not None:
            o = ways.get(b["osm_way"])
            if not o and b["osm_way"] in near: pass          # past the ends of the section
            elif not o: bad.append(f"{t}: {b['osm_way']} is not a building in the list in_osm")
            elif o["side"] != side or min(o["to_m"], b["to_m"]) - max(o["from_m"], b["from_m"]) < -15: look.append(f"{t}: way {b['osm_way']} is at {o['side']} {o['from_m']} to {o['to_m']} m")
        if not b["photos"] or any(p not in sheets for p in b["photos"]): bad.append(f"{t}: photos are sheet names such as left_01")
        for n in b["shops"]:
            seen[n] += 1
            if n not in R or R[n]["same_as"] is not None or not R[n]["shop"]: bad.append(f"{t}: {n} is not a main entry of read.json"); continue
            s, a = along[n]
            if s != side or not b["from_m"] - 25 < a < b["to_m"] + 25: look.append(f"{t}: sign {n} ({R[n]['name']}) was seen at {s} {a:.0f} m")
        for x in b["extra"]:
            if set(x) != {"name", "tag", "floor", "sure"}: bad.append(f"{t}: an extra shop needs name, tag, floor, sure")
    if end is None or not -15 <= end - F["length"] <= 30: bad.append(f"{side}: ends at {end} m, the section is {F['length']} m long")
bad += [f"sign {n} is in {c} buildings" for n, c in seen.items() if c > 1]; miss = [n for n, r in R.items() if r["shop"] and r["same_as"] is None and r["name"] and n not in seen]; used = {b.get("osm_way") for b in L}
MISSED = {n: m[1].strip() for n, r in R.items() if (m := re.search(r"MISSED:(.*)", r["note"], re.S))}
if MISSED: look.append("shops without a cut-out that step 1 saw. Is each one in extra? " + "; ".join(f"beside {n}: {v}" for n, v in MISSED.items()))
if miss: look.append("shops without a building: " + ", ".join(f"{n} {R[n]['name']}" for n in miss))
if set(ways) - used: look.append("buildings of OpenStreetMap that nobody used: " + ", ".join(f"{w} ({ways[w]['side']} {ways[w]['from_m']} to {ways[w]['to_m']} m)" for w in ways if w not in used))
B = [b for b in L if b.get("what") == "building"]; print(f"{len(B)} buildings ({sum(b['side'] == 'left' for b in B)} left, {sum(b['side'] == 'right' for b in B)} right), {len(L) - len(B)} gaps; floors sure for {sum(bool(b.get('floors_sure')) for b in B)}; {len(seen)} shops placed, {sum(len(b.get('extra') or []) for b in B)} new ones found")
print("\n".join(["LOOK  " + x for x in look[:30]] + ["WRONG " + x for x in bad[:40]]) or "Nothing odd."); print("RESULT:", "not finished" if bad else "the list is complete. Now a person has to compare it with the photos."); sys.exit(bool(bad))
