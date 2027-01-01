#!/usr/bin/env python3
"""Can Mapillary's camera positions be trusted in this section? Compares them with the GPS of the camera itself, drive by drive, before anybody lines up a picture.
  python3 check_drives.py s551 /tmp/photos        the folder with views.json; front_picture.py runs this by itself
Each drive has the name front_strip.py gives its pieces: l2 is l2/0, l2/1 and so on.
ALONG    Mapillary has the drive too far along the road, or not far enough. Try the number as "move" in pins.json for the pieces of this drive, and look
ACROSS   Mapillary lets the car wander across the road, or puts it beside the road, though its GPS doesn't: see "lane" in pins.json. Read the lane off the satellite picture;
         don't copy the one of the GPS (551, right: GPS says -17, the picture fitted at -3, and nobody knows why)
It is an alarm, not a repair, and "fine" proves nothing: 588 r1 was 14 m off and is called fine. Look at the joints as before.
The GPS of the dashcam lags behind the picture, by about a second, not the same in every drive (0.85 s fitted best on 291, 551 and 588). Limits set on sections 128, 291, 468, 551, 588 and 603."""
import collections, json, sys
import numpy as np
from section_geo import Line, sec_id, xy
LAG, ALONG, WANDER, BESIDE = .85, 20, 13, 10               # seconds, then metres
NEED = "geometry", "computed_geometry", "captured_at", "width", "height"
def check(sid, photos):
    G = Line(sid); Q = collections.defaultdict(list); out = []; spread = lambda x: float(np.percentile(x, 90) - np.percentile(x, 10))
    for v in photos: Q[v["side"], v["sequence"]].append(v)
    for side in ("left", "right"):                         # names and order as in front_picture.py, solve()
        for n, (_, seq) in enumerate(sorted((min(v["s"] for v in L), q) for (sd, q), L in Q.items() if sd == side and len(L) > 9), 1):
            L = sorted((v for v in Q[side, seq] if all(v.get(k) for k in NEED)), key=lambda v: v["captured_at"]); r = dict(drive=f"{side[0]}{n}", seq=seq, n=len(L), flags=[]); out.append(r)
            if len(L) < 10: r["flags"].append("can't be checked, too few photos with a GPS position"); continue
            def at(key): return np.array([(s, c if k == side else -c) for k, s, c in (G.sc(xy(*v[key]["coordinates"])) for v in L)])      # metres along, metres from the line towards this side
            gps, mly = at("geometry"), at("computed_geometry"); t = np.array([v["captured_at"] for v in L]) / 1000; lag = np.zeros(len(L))
            if L[0]["width"] / L[0]["height"] > 1.5:        # the dashcam; iPhone photos are 4:3
                for i in range(len(L)):
                    a, b = max(0, i - 4), min(len(L) - 1, i + 4); dt = t[b] - t[a]; lag[i] = LAG * (gps[b, 0] - gps[a, 0]) / dt if 0 < dt < 40 else 0
            move = float(np.median(gps[:, 0] + lag - mly[:, 0])); wg, wm = spread(gps[:, 1]), spread(mly[:, 1]); cg, cm = np.median(gps[:, 1]), np.median(mly[:, 1]); r.update(day=L[0].get("day", ""), s=(round(mly[:, 0].min()), round(mly[:, 0].max())), move=move, wander=(wg, wm), lane=(float(cg), float(cm)))
            if abs(move) > ALONG: r["flags"].append(f"ALONG: about {abs(move):.0f} m out, try \"move\" {move:+.0f} in total, not on top of a move already in pins.json")
            if wm - wg > WANDER: r["flags"].append(f"ACROSS: wanders {wm:.0f} m across the road, by its GPS {wg:.0f} m")
            elif abs(cg - cm) > BESIDE: r["flags"].append(f"ACROSS: stands {abs(cg - cm):.0f} m beside its GPS")
    return out
if __name__ == "__main__":
    R = check(sec_id(sys.argv[1]), json.load(open(sys.argv[2] + "/views.json"))["photos"]); print("Mapillary's positions against the GPS (check_drives.py says what to do):" if R else "No drive to check")
    for r in R: print(f"  {r['drive']}  {r['n']:3} photos" + (f", {r['day']}, {r['s'][0]} to {r['s'][1]} m" if "s" in r else "") + ":", "; ".join(r["flags"]) or "fine")
