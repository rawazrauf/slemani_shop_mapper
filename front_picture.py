#!/usr/bin/env python3
"""The picture of all building fronts of a section, both sides (playbook/front-picture.md).
  python3 front_picture.py s198            makes the picture, or makes it again after a change in pins.json. Light: numpy, scipy, shapely, pillow, opencv
  python3 front_picture.py s198 solve      works out where each photo was taken, data/s198/cameras.json. Heavy (COLMAP, torch), once per section; on GitHub: job "front photos" with "198 solve"
Needs the photos of the section from the branch "photos-<id>"; fetches them to /tmp/photos if they aren't there."""
import collections, glob, json, os, subprocess, sys, time
from section_geo import sec_id
sid = sec_id(sys.argv[1]); PH = "/tmp/photos"; W = f"/tmp/f_{sid}"; CJ = f"data/{sid}/cameras.json"; sh = lambda c: subprocess.run(c, shell=True, check=True); os.makedirs(W, exist_ok=True); py = sys.executable; t0 = time.time()
if not os.path.exists(PH + "/views.json"):                 # every section has its own branch; your copy may be older than the photos, so also look in the first repo. "photos" is the old name (section 198)
    own = subprocess.run("git remote get-url origin", shell=True, capture_output=True, text=True).stdout.strip()
    any(subprocess.run(["rm", "-rf", PH]).returncode or not subprocess.run(["git", "clone", "-q", "--depth", "1", "-b", b, u, PH], stderr=subprocess.DEVNULL).returncode for b in ("photos-" + sid, "photos") for u in (own, "https://github.com/rawazrauf/slemani_shop_mapper")) or sys.exit("The photos of this section aren't there yet")
V = json.load(open(PH + "/views.json")); assert sec_id(V["section"]) == sid, f"the branch photos holds section {V['section']} now: the photos of {sid} have to be fetched again (step 1)"

def solve():
    try: import cv2, lightglue, pycolmap, torch, torchvision
    except Exception:                                      # torch and torchvision from the same place, or they don't fit together
        pip = f"{py} -m pip install -q "
        if subprocess.run(pip + "torch torchvision --index-url https://download.pytorch.org/whl/cpu", shell=True).returncode: sh(pip + "torch torchvision")
        sh(pip + "pycolmap scipy shapely pillow opencv-python-headless git+https://github.com/cvg/LightGlue")
    D = collections.defaultdict(list); [D[v["side"], v["sequence"]].append(v["s"]) for v in V["photos"]]; todo = []; P = []; bad = []; env = dict(os.environ, OMP_NUM_THREADS="1")
    for side in ("left", "right"):
        for n, (_, q) in enumerate(sorted((min(s), q) for (sd, q), s in D.items() if sd == side and len(s) > 9), 1): todo.append((f"{W}/{side[0]}{n}", q))
    names = [w for w, _ in todo]; print("drives:", [(os.path.basename(w), q) for w, q in todo], flush=True)
    while todo or P:                                       # as many at a time as there are processors
        while todo and len(P) < (os.cpu_count() or 2): w, q = todo.pop(0); P.append((w, subprocess.Popen([py, "reconstruct.py", "dash:" + q[:3], w, "9999", PH], env=env, stdout=open(w + ".log", "w"), stderr=subprocess.STDOUT)))
        w, p = P.pop(0); bad += [w] if p.wait() else []; print(os.path.basename(w), "FAILED" if p.returncode else "solved", round(time.time() - t0), "s |", open(w + ".log").read()[-600:].strip().replace("\n", " | "), flush=True)
    if bad: sys.exit("RESULT: not solved: " + " ".join(map(os.path.basename, bad)))
    save(names)

def save(names):                                           # only what the picture needs: the lens, and where each photo was taken and which way it looks
    import pycolmap
    C = {}
    for w in names:
        for m in sorted(glob.glob(w + "/out3/*")):
            r = pycolmap.Reconstruction(m); I = sorted((im for im in r.images.values() if im.has_pose), key=lambda im: im.name)
            if len(I) < 5: continue
            C.setdefault(os.path.basename(w), {})[os.path.basename(m)] = dict(lens=[round(float(x), 6) for x in list(r.cameras.values())[0].params], photos=[[im.name[4:-4], [round(float(x), 7) for x in im.cam_from_world().rotation.matrix().ravel()], [round(float(x), 5) for x in im.cam_from_world().translation]] for im in I])
    json.dump(C, open(CJ, "w"), separators=(",", ":")); print("RESULT: cameras.json,", {w + "/" + m: len(q["photos"]) for w, p in C.items() for m, q in p.items()})

if "solve" in sys.argv[2:]: solve(); sys.exit()
if "save" in sys.argv[2:]: save(sorted(glob.glob(W + "/[lr][0-9]"))); sys.exit()
assert os.path.exists(CJ), f"{CJ} is missing: start the job \"front photos\" with \"{sid[1:]} solve\" on GitHub, or run this with \"solve\""
C = json.load(open(CJ)); ids = {i[0] for p in C.values() for q in p.values() for i in q["photos"]}; gone = [i for i in ids if not os.path.exists(f"{PH}/{i}.jpg")]; assert not gone, f"{len(gone)} photos of cameras.json aren't in {PH}"
subprocess.run([py, "check_drives.py", sid, PH])           # an alarm only: if it fails, the picture is made all the same
for side in ("left", "right"): sh(f"{py} front_strip.py {sid} {side} {PH}")
print(f"RESULT: made in {time.time() - t0:.0f} s. Now look at every picture in {W}/look/ and compare the fronts with the yellow boxes.")
