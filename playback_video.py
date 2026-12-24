"""python3 playback_video.py <data.json> <play.json> <play key> <photo folder> <title> <out.mp4> [photos a second]: a playback as a small video, with date, time, block number and a progress line."""
import datetime as dt, json, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
G, P, key, SRC, title, out = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), *sys.argv[3:7]; fps = float(sys.argv[7]) if len(sys.argv) > 7 else 6
F = [p for p in P["plays"] if p["k"] == key][0]["f"]; W, H, B = 854, 480, 56; COL = [(63, 134, 245), (240, 180, 41), (31, 157, 85), (217, 80, 80), (160, 107, 240)]
f1, f2 = (ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{n}.otf", s) for n, s in (("SemiBold", 19), ("Regular", 15))); day = [f"{(d := dt.datetime.fromtimestamp(f[1], dt.timezone.utc)).day} {d:%b %Y}" for f in F]
blk = lambda x: next((i + 1 for i, b in enumerate(G["blocks"]) if b["a"] <= x < b["b"]), None); seg = [0] + [i for i in range(1, len(F)) if day[i] != day[i - 1]] + [len(F)]
X = lambda i: 14 + i / (len(F) - 1) * (W - 28); foot = Image.new("RGB", (W, B), (23, 25, 30)); d = ImageDraw.Draw(foot)
for k, (a, b) in enumerate(zip(seg, seg[1:])): d.line([X(a) + 1, 8, X(b - 1), 8], fill=COL[k % 5], width=5)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H + B}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "30", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for i, f in enumerate(F):
    im = cv2.imread(f"{SRC}/{f[0]}.jpg"); r = max(W / im.shape[1], H / im.shape[0]); im = cv2.resize(im, (round(im.shape[1] * r), round(im.shape[0] * r)), interpolation=cv2.INTER_AREA)[:H, :W]
    bar = foot.copy(); d = ImageDraw.Draw(bar); x = X(i); d.ellipse([x - 7, 1, x + 7, 15], fill=(255, 225, 77)); t = f"{day[i]}, {dt.datetime.fromtimestamp(f[1], dt.timezone.utc):%H:%M}"; d.text((14, 24), t, font=f1, fill=(241, 242, 244)); b = blk(f[2])
    d.text((W - 14, 27), title + (f"  ·  Block {b}" if b else ""), font=f2, fill=(163, 169, 181), anchor="ra"); ff.stdin.write(np.vstack([cv2.cvtColor(im, cv2.COLOR_BGR2RGB), np.asarray(bar)]).tobytes())
ff.stdin.close(); ff.wait(); print(out, len(F), "photos,", round(len(F) / fps), "s")
