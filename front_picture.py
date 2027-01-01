#!/usr/bin/env python3
"""The picture of all building fronts of a section, both sides (playbook/front-picture.md).
  python3 front_picture.py s198            makes the picture, or makes it again after a change in pins.json. Light: numpy, scipy, shapely, pillow, opencv
  python3 front_picture.py s198 solve      works out where each photo was taken, data/s198/cameras.json. Uses CUDA (Colab/Linux), MPS (Apple Silicon), or CPU; set SSM_DEVICE=auto|cuda|mps|cpu and optionally SSM_JOBS=<n>
Needs the photos of the section from the branch "photos-<id>"; fetches them to /tmp/photos if they aren't there."""
import collections, glob, importlib.util, json, os, shutil, subprocess, sys, time
from section_geo import sec_id
sid = sec_id(sys.argv[1]); PH = "/tmp/photos"; W = f"/tmp/f_{sid}"; CJ = f"data/{sid}/cameras.json"; sh = lambda c: subprocess.run(c, shell=True, check=True); os.makedirs(W, exist_ok=True); py = sys.executable; t0 = time.time()
if not os.path.exists(PH + "/views.json"):                 # every section has its own branch; your copy may be older than the photos, so also look in the first repo. "photos" is the old name (section 198)
    own = subprocess.run("git remote get-url origin", shell=True, capture_output=True, text=True).stdout.strip()
    any(subprocess.run(["rm", "-rf", PH]).returncode or not subprocess.run(["git", "clone", "-q", "--depth", "1", "-b", b, u, PH], stderr=subprocess.DEVNULL).returncode for b in ("photos-" + sid, "photos") for u in (own, "https://github.com/rawazrauf/slemani_shop_mapper")) or sys.exit("The photos of this section aren't there yet")
V = json.load(open(PH + "/views.json")); assert sec_id(V["section"]) == sid, f"the branch photos holds section {V['section']} now: the photos of {sid} have to be fetched again (step 1)"

def solve():
    req = os.environ.get("SSM_DEVICE", "auto").lower()
    if req not in ("auto", "cpu", "cuda", "mps"): sys.exit(f"Invalid SSM_DEVICE={req!r}; use auto, cpu, cuda, or mps")
    if not all(importlib.util.find_spec(m) for m in ("cv2", "lightglue", "pycolmap", "torch", "torchvision")):  # check without loading both pycolmap and torch libomp
        pip = f"{py} -m pip install -q "
        has_nv = bool(shutil.which("nvidia-smi"))
        want_cpu = req == "cpu" or (req == "auto" and not has_nv and sys.platform != "darwin")
        if want_cpu:
            if subprocess.run(pip + "torch torchvision --index-url https://download.pytorch.org/whl/cpu", shell=True).returncode: sh(pip + "torch torchvision")
        elif not all(importlib.util.find_spec(m) for m in ("torch", "torchvision")):
            sh(pip + "torch torchvision")
        colmap_pkg = "pycolmap"
        if not want_cpu and has_nv and sys.platform.startswith("linux"):
            cu = subprocess.run([py, "-c", "import torch; print((torch.version.cuda or '').split('.')[0])"], capture_output=True, text=True).stdout.strip()
            cuda_pkg = {"13": "pycolmap-cuda13", "12": "pycolmap-cuda12"}.get(cu)
            if cuda_pkg and subprocess.run(pip + cuda_pkg, shell=True).returncode == 0: colmap_pkg = ""
        sh(pip + f"{colmap_pkg} scipy shapely pillow opencv-python-headless git+https://github.com/cvg/LightGlue")
    probe_code = (
        "import os, sys, torch; req = os.environ['SSM_DEVICE']; "
        "c, m = torch.cuda.is_available(), torch.backends.mps.is_available(); "
        "sys.exit('SSM_DEVICE=cuda requested, but CUDA is not available') if req == 'cuda' and not c else None; "
        "sys.exit('SSM_DEVICE=mps requested, but MPS is not available') if req == 'mps' and not m else None; "
        "print(int((req == 'cuda' and c) or (req == 'mps' and m) or (req == 'auto' and (c or m))))"
    )
    probe = subprocess.run([py, "-c", probe_code], env=dict(os.environ, SSM_DEVICE=req), capture_output=True, text=True)
    if probe.returncode != 0: sys.exit((probe.stderr or probe.stdout).strip())
    gpu = probe.stdout.strip() == "1"
    D = collections.defaultdict(list); [D[v["side"], v["sequence"]].append(v["s"]) for v in V["photos"]]; todo = []; P = []; bad = []
    for side in ("left", "right"):
        for n, (_, q) in enumerate(sorted((min(s), q) for (sd, q), s in D.items() if sd == side and len(s) > 9), 1): todo.append((f"{W}/{side[0]}{n}", q))
    cpus = os.cpu_count() or 2
    budget = max(1, (cpus * 3) // 4) if cpus > 2 else cpus
    max_jobs = int(os.environ["SSM_JOBS"]) if os.environ.get("SSM_JOBS") else (1 if gpu else budget)
    jobs = max(1, min(max_jobs, len(todo) or 1))
    threads = max(1, budget // jobs)
    env = dict(os.environ)
    env.setdefault("OMP_NUM_THREADS", str(threads))
    names = [w for w, _ in todo]; print("drives:", [(os.path.basename(w), q) for w, q in todo], f"jobs={jobs} threads={env['OMP_NUM_THREADS']} device={req}", flush=True)
    while todo or P:                                       # run drives sequentially on GPU to avoid VRAM contention, or in parallel on CPU
        while todo and len(P) < jobs: w, q = todo.pop(0); P.append((w, subprocess.Popen([py, "reconstruct.py", "dash:" + q[:3], w, "9999", PH], env=env, stdout=open(w + ".log", "w"), stderr=subprocess.STDOUT)))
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
