"""python3 playback.py <data/playback_road.json> <folder with frames.json and the photos>
Joins one-minute pieces of side-facing drives into whole-road playbacks for the Shop Mapper page: thins them to one photo per 1.3 m, finds each photo's place on the street picture,
and packs small webp frames (32 to a file) with an index in <out>/play.json. Part = [drive, from m, to m, where the car stands (m) when a shop is mid-picture]."""
import collections, datetime as dt, json, math, os, shutil, sys
import cv2, numpy as np
KX, KY = 111320 * math.cos(math.radians(35.56)), 110950; CF, SRC = sys.argv[1:3]; W, H, Q, PACK, STEP = 768, 432, 48, 32, 1.3
line = None
for f in json.load(open("data/pilot_road_39.geojson"))["features"]:
    if "462555096" in json.dumps(f["properties"]) + str(f.get("id")): line = [(x * KX, y * KY) for x, y in f["geometry"]["coordinates"]]
line += [(x * KX, y * KY) for x, y in ([45.4075072, 35.566777], [45.4076056, 35.5666978], [45.4077688, 35.5665643])]      # on past the OSM line's end
def on(P, x, y, open_end=False):                           # distance to a line, metres along it, its direction
    b = (1e9, 0, 0); s0 = 0; n = len(P) - 2
    for i, (p, q) in enumerate(zip(P, P[1:])):
        L = math.dist(p, q) or 1e-9; ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L; t = (x - p[0]) * ux + (y - p[1]) * uy; c = min(max(t, -400 if open_end and i == 0 else 0), L + (400 if open_end and i == n else 0)); d = math.dist((x, y), (p[0] + ux * c, p[1] + uy * c))
        if d < b[0]: b = (d, s0 + c, math.degrees(math.atan2(ux, uy)))
        s0 += L
    return b
F = collections.defaultdict(list)
for r in json.load(open(f"{SRC}/frames.json")):
    r["x"], r["y"] = r["c"][0] * KX, r["c"][1] * KY; r["d"], r["s"], a = on(line, r["x"], r["y"]); r["rel"] = (r["a"] - a) % 360; F[r["seq"]].append(r)
for L in F.values(): L.sort(key=lambda r: r["t"])
C = json.load(open(CF))
for side, S in C["sides"].items():
    G = json.load(open(S["data"])); geo = [(g[1] * KX, g[0] * KY) for g in G["geo"]]; per = 100 / (sum(math.dist(a, b) for a, b in zip(geo, geo[1:])) / (len(geo) - 1)); known = {p[0]: (p[1] - G["k"]) * G["px"] for d in G["drives"] for p in d["p"]}
    sg = -1 if S["out"].count("south") else 1; shutil.rmtree(S["out"], ignore_errors=True); os.makedirs(S["out"]); plays = []
    reg = json.load(open(f"data/playback_places_{side}.json")) if os.path.exists(f"data/playback_places_{side}.json") else {}; base = {}; allx = {}       # places found by matching photos to the street picture (playback_match.py)
    for P in S["plays"]:
        fr = []
        for seq, a, b, off, *how in P["parts"]:
            if how:                                        # "time": the dashcam had no GPS fix, so places come only from the matched photos, by time
                kn = [(r["t"], reg[r["id"]][0]) for r in F[seq] if r["id"] in reg]; T, V = np.array(kn).T; V = np.array([np.median(V[max(0, i - 2):i + 3]) for i in range(len(V))]); V = np.minimum.accumulate(V) if V[-1] < V[0] else np.maximum.accumulate(V); keep = []
                for r in F[seq]:
                    x = float(np.interp(r["t"], T, V))
                    if not keep or abs(x - keep[-1][1]) >= STEP * G["px"]: keep.append((r, x))
                fr = [q for q in fr if (q["X"] - keep[0][1]) * (V[-1] - V[0]) < 0]; fr += [dict(r, X=int(x), off=0, lt=int(r["t"] / 1000)) for r, x in keep]; print("  by time:", len(keep), "photos", end=""); continue
            L = [r for r in F[seq] if a <= r["s"] <= b and r["d"] < 32]
            if seq.startswith("y0Z"): k = min(range(len(L)), key=lambda i: L[i]["s"]); L = [r for r in F[seq] if a <= r["s"] <= b and r["d"] < 32 and ((r["t"] <= L[k]["t"]) if P["looks"] == "N" else (r["t"] > L[k]["t"] and 30 < r["rel"] < 150))]    # the U-turn: north side before it, south side after
            if seq.startswith("vUr"): T = [r["t"] for r in F[seq] if r["id"] in known]; L = [r for r in L if min(T) - 4000 <= r["t"] <= max(T) + 4000 and (200 < r["rel"] < 340 if P["looks"] == "N" else 20 < r["rel"] < 160)]
            keep = []
            for r in L:
                if not keep or math.dist((r["x"], r["y"]), (keep[-1]["x"], keep[-1]["y"])) >= STEP: keep.append(r)
            if not keep: print("nothing for", seq); continue
            X = np.array([on(geo, r["x"], r["y"], True)[1] * per for r in keep]); T = np.array([r["t"] for r in keep]); kn = [i for i, r in enumerate(keep) if r["id"] in known]     # nudge the GPS places to those of the solved photos
            if len(kn) > 5: res = np.array([known[keep[i]["id"]] - X[i] for i in kn]); res = np.array([np.median(res[max(0, i - 4):i + 5]) for i in range(len(res))]); X = X + np.interp(T, T[kn], res); print("  moved by", round(float(np.median(np.abs(res))) / G["px"], 1), "m median", end="")
            X = np.array([np.median(X[max(0, i - 2):i + 3]) for i in range(len(X))]) - sg * off * G["px"]; date = dt.date.fromtimestamp(keep[0]["t"] / 1000)
            rn = [i for i, r in enumerate(keep) if r["id"] in reg]; rs = np.array([reg[keep[i]["id"]][0] - X[i] for i in rn]); md = np.array([np.median(rs[max(0, i - 3):i + 4]) for i in range(len(rs))]); ok = np.abs(rs - md) < 4 * G["px"] if len(rs) else []
            rn, rs = [i for i, k in zip(rn, ok) if k], md[ok] if len(rs) else rs
            if len(rn) >= 5: X = X + np.interp(T, T[rn], rs); base[date] = float(np.median(rs)); print("  matched", len(rn), "photos, moved", round(base[date] / G["px"], 1), "m", end="")
            elif date in base: X = X + base[date]; print("  moved like the rest of that day", round(base[date] / G["px"], 1), "m", end="")
            X = np.maximum.accumulate(X) if X[-1] > X[0] else np.minimum.accumulate(X)
            tz = 3 if keep[0].get("make") == "Apple" else 0                         # the dashcam's own clock is already local time
            fr = [q for q in fr if (q["X"] - X[0]) * (X[-1] - X[0]) < 0]                    # where two pieces overlap, the later one carries on
            fr += [dict(r, X=int(x), off=off, lt=int(r["t"] / 1000 + tz * 3600)) for r, x in zip(keep, X)]
        D = {q: np.median([on(geo, r["x"], r["y"], True)[0] for r in fr if r["seq"] == q]) for q in {r["seq"] for r in fr}}; gx = np.arange(len(geo)) * 100      # the camera on the map: at its place along the shopfronts, as far out as that drive was
        for r in fr:
            xx = r["X"]; px, py = (np.interp(xx, gx, [g[k] for g in geo]) for k in (0, 1)); i = int(min(max(xx // 100, 1), len(geo) - 3)); ex, ey = geo[i + 1][0] - geo[i - 1][0], geo[i + 1][1] - geo[i - 1][1]; L = math.hypot(ex, ey); ov = min(0, xx) + max(0, xx - gx[-1]); px += ov / G["px"] * ex / L; py += ov / G["px"] * ey / L
            nx, ny = ey / L, -ex / L; r["m"] = ((py + ny * D[r["seq"]]) / KY, (px + nx * D[r["seq"]]) / KX); r["h"] = round(math.degrees(math.atan2(-nx, -ny))) % 360      # the road is on the right-hand side of the picture's direction, on both sides
            allx.setdefault(r["id"], r["X"])
        ap = fr[0].get("make") == "Apple"; idx, buf, n = [], b"", 0
        for i, r in enumerate(fr):
            im = cv2.imread(f"{SRC}/{r['id']}.jpg"); im = im[:int(im.shape[0] * .8)] if ap else im; w = round(im.shape[1] * H / im.shape[0]); e = cv2.imencode(".webp", cv2.resize(im, (w, H), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, Q])[1].tobytes()
            idx.append([r["id"], r["lt"], r["X"], round(r["m"][0], 6), round(r["m"][1], 6), r["h"], len(e)]); buf += e
            if len(idx) % PACK == 0 or i == len(fr) - 1: open(f"{S['out']}/{P['key']}_{n}.bin", "wb").write(buf); buf = b""; n += 1
        plays.append({"k": P["key"], "n": P["name"], "note": P["note"], **({"low": P["low"]} if P.get("low") else {}), "w": w, "h": H, "pack": PACK, "f": idx}); d = [dt.datetime.fromtimestamp(r["lt"], dt.timezone.utc) for r in fr]
        jump = [(round(abs(b["X"] - a["X"]) / G["px"]), round(a["s"])) for a, b in zip(fr, fr[1:]) if abs(b["X"] - a["X"]) / G["px"] > 14]
        print(f"\n{side} {P['key']}: {len(fr)} frames, x {fr[0]['X']} to {fr[-1]['X']} of {G['w']}, {d[0]:%d %b %Y %H:%M} to {d[-1]:%d %b %Y %H:%M}, {sum(os.path.getsize(S['out'] + '/' + f) for f in os.listdir(S['out']) if f.startswith(P['key'] + '_')) / 1e6:.1f} MB, jumps over 14 m (m, at) {jump}")
    json.dump(allx, open(f"data/play_x_{side}.json", "w"))                             # build_strip.py uses these for the photo viewer
    json.dump({"v": int(dt.datetime.now().timestamp()), "plays": plays}, open(f"{S['out']}/play.json", "w"), separators=(",", ":"))
