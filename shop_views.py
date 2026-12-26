"""Find each shop's sign of the south list in the 2026 side photos (template match from the street picture), to cut it out at full size and to date it.
Writes /tmp/w/views.json: {id: [[photo, drive, date, cx, cy, score, dx], ...]} with cx, cy as shares of the photo."""
import json, os, cv2, numpy as np, datetime
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
Image.MAX_IMAGE_PIXELS = None; cv2.setNumThreads(1)
G = json.load(open("shop_mapper/south/data.json")); PX = json.load(open("data/play_x_south.json")); FR = json.load(open("walk/south_2026_frames.json"))
import importlib; S = importlib.import_module("walk.road39_south").S
im = cv2.cvtColor(np.array(Image.open("strip/south3d.png").convert("RGB")), cv2.COLOR_RGB2GRAY); print(im.shape)
SETS = [("CJI", "0Bs", "toK", "GeP"), ("Ttz", "TuO"), ("y0Z", "1YO", "lJL")]
day = lambda i: datetime.datetime.utcfromtimestamp(FR[i][2] / 1000).date().isoformat()
def one(q):
    k, name, tags, lv, x, y, o = q; out = []
    if not 0 < x < im.shape[1]: return k, out
    y = min(max(y, 70), 740); t = im[max(0, y - 90):y + 90, max(0, x - 170):x + 170]
    if t.std() < 8: return k, out
    for ST in SETS:
        L = sorted((abs(v - x), i, v) for i, v in PX.items() if i in FR and FR[i][0][:3] in ST and abs(v - x) < 750 and os.path.exists(f"photos/{i}.jpg"))[:3]; best = []
        for d, i, v in L:
            f = cv2.imread(f"photos/{i}.jpg", 0); r = None
            for s in (.7, .85, 1, 1.15, 1.3, 1.5, 1.75):   # half size is enough to find it
                tt = cv2.resize(t, None, fx=s / 2, fy=s / 2, interpolation=cv2.INTER_AREA); m = cv2.matchTemplate(cv2.resize(f, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), tt, cv2.TM_CCOEFF_NORMED); _, c, _, p = cv2.minMaxLoc(m)
                if r is None or c > r[0]: r = (c, (p[0] + tt.shape[1] / 2) * 2 / f.shape[1], (p[1] + tt.shape[0] / 2) * 2 / f.shape[0], s)
            best.append([i, FR[i][0][:3], day(i), round(r[1], 4), round(r[2], 4), round(r[0], 2), round(x - v), r[3]])
        best.sort(key=lambda b: -b[5]); out += best[:2]
    return k, out
with ThreadPoolExecutor(2) as ex: V = dict(ex.map(one, S))
json.dump(V, open("/tmp/w/views.json", "w")); print(sum(bool(v) for v in V.values()), "of", len(V)); [print(k, [(b[1], b[2][5:], b[5], b[6], b[7]) for b in v]) for k, v in list(V.items())[::9]]
