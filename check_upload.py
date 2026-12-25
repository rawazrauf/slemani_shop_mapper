"""Compare what is in OSM now (data/osm_now.json) with the building drafts. python3 check_upload.py [changeset]"""
import json, math, sys
import osm_notes as O
MLAT, mlon = 110950, 111320 * math.cos(math.radians(35.56)); cs = int(sys.argv[1]) if len(sys.argv) > 1 else None
E = json.load(open("data/osm_now.json")); N = {e["id"]: e for e in E if e["type"] == "node"}; W = [e for e in E if e["type"] == "way" and "building" in e.get("tags", {})]
area = lambda p: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2
def draft():
    for side, f in (("north", "shop_mapper/"), ("south", "shop_mapper/south/")):
        D = json.load(open(f + "buildings.json")); G = json.load(open(f + "data.json"))["blocks"]; s = 1 if side == "north" else -1; m = lambda b: sum(D["runs"][b["k"]]["x"][i] for i in b["w"]) / 2
        for i, g in enumerate(G):
            for n, b in enumerate(sorted((b for b in D["b"] if g["a"] <= m(b) < g["b"]), key=m), 1):
                R = D["runs"][b["k"]]; ex, ey = R["e"]; v0, v1 = b["v"], b["v"] + b["d"]
                P = [(R["o"][1] * mlon + ex * R["w"][b["w"][i_]] - ey * v * s, R["o"][0] * MLAT + ey * R["w"][b["w"][i_]] + ex * v * s) for i_, v in ((0, v0), (1, v0), (1, v1), (0, v1))]
                yield side, i + 1, n, b, P
xy = lambda w: [(N[n]["lon"] * mlon, N[n]["lat"] * MLAT) for n in w["nodes"][:-1]]
if __name__ == "__main__":
    U = [w for w in W if w["changeset"] == cs] if cs else W; by = {w["tags"].get("note"): w for w in U if O.ours(w["tags"].get("note"))}; REC = O.known(); at = {w["id"]: w for w in U}; n_new = 0; BL = {s: json.load(open(f + "data.json"))["blocks"] for s, f in (("north", "shop_mapper/"), ("south", "shop_mapper/south/"))}; tags = {}; bad = []; n_ok = 0; missing = []; rest = []
    print(len(W), "buildings along the road,", len(U), "from this upload;", len(by), "carry one of our notes")
    for w in U:
        for k, v in w["tags"].items(): tags.setdefault(k, {}).setdefault("…" if k == "note" else v, []).append(w["id"])
        if w["nodes"][0] != w["nodes"][-1] or any(n not in N for n in w["nodes"]): bad.append((w["id"], "not closed or a missing corner"))
    print({k: {a: len(b) for a, b in v.items()} for k, v in tags.items()})
    for side, i, n, b, P in draft():
        new = O.note(side, i - 1, n, BL[side]); w = by.get(new) or by.get(O.OLD % (side, i, n)) or at.get(REC.get(b["id"])) or at.get(b["way"]); lab = f"{side[0].upper()}{i}-{n} {b['n']}"
        if not w: (rest if b["q"] or not b["sure"] else missing).append((lab, b["sure"], b["q"], b["osm"], b["note"][:60])); continue
        off = max(min(math.dist(p, q) for q in xy(w)) for p in P); da = area(xy(w)) - area(P); lv = w["tags"].get("building:levels"); n_ok += 1; n_new += w["tags"].get("note") == new
        if off > .15 or abs(da) > 1 or (b["lv"] and str(b["lv"]) != lv): bad.append((lab, w["id"], f"corner off {off:.2f} m, area {da:+.1f}, floors {lv} (draft {b['lv']})", w["tags"]))
    print("match a draft:", n_ok, "| with the side-street note:", n_new, "| wrong:", len(bad)); [print("  ", x) for x in bad]; print("good drafts not uploaded:", missing); print("still to look at:", len(rest))
    ids = {w["id"] for w in U}; S = {}
    for w in W:
        for k in set(w["nodes"]): S.setdefault(k, set()).add(w["id"])
    print("corners shared by neighbours:", sum(len(v) > 1 for v in S.values()))
    import itertools
    from shapely.geometry import Polygon
    G = {w["id"]: Polygon(xy(w)) for w in W if len(w["nodes"]) > 3 and all(n in N for n in w["nodes"])}
    print("overlaps:", [(a, b, round(G[a].intersection(G[b]).area, 1)) for a, b in itertools.combinations(G, 2) if (a in ids or b in ids) and G[a].is_valid and G[b].is_valid and G[a].intersection(G[b]).area > .5]); print("invalid shapes:", [a for a in G if a in ids and not G[a].is_valid])
    # corners that touch a neighbour's wall without being a point of it (checkers such as OSM Simple 3D Editor flag these)
    from shapely.geometry import Point
    nd = {w["id"]: w["nodes"] for w in W}; mine = [i for i in G if i in set(REC.values()) | (ids if cs else set())]; near = lambda k, b: G[b].exterior.distance(Point(N[k]["lon"] * mlon, N[k]["lat"] * MLAT)) < .15
    lo = [(a, b, k) for a in mine for b in mine if a != b and G[a].distance(G[b]) < .5 for k in set(nd[a]) - set(nd[b]) if near(k, b)]
    print("walls not joined:", len(lo), lo[:10])
