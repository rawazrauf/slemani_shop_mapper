#!/usr/bin/env python3
"""Step 1 of a street strip: solve where every photo was taken, with COLMAP.

  python3 reconstruct.py westbound work_north [max photos]
  python3 reconstruct.py dash:CJI,0Bs,toK,GeP work_south     side-window dashcam drives instead of the iPhone drive

Needs: pip install pycolmap rapidocr-onnxruntime PyMaxflow torch, and LightGlue (github.com/cvg/LightGlue).
1 SIFT features and sequential matching (COLMAP)   2 LightGlue on the neighbours COLMAP matches weakly
3 incremental mapping with the iPhone wide lens fixed at 822 px (letting COLMAP guess it breaks the road into bits)
4 a text detector marks where lettering is, so seams can avoid it; nothing is read
Then: list the solved pieces in a json (see data/pieces_westbound.json) and run facade_strip.py."""
import json, os, shutil, sys, time
import cv2, numpy as np, pycolmap
CW, WD = sys.argv[1:3]; MAX = int(sys.argv[3]) if len(sys.argv) > 3 else 9999; pycolmap.logging.minloglevel = 2; t0 = time.time()
DASH = CW.startswith("dash:"); W0, H0 = (2048, 1152) if DASH else (2048, 1536)
LENS = json.load(open("data/dash_lens.json")) if DASH else [822., 1024., 768., -0.002]; MODEL = "RADIAL" if DASH else "SIMPLE_RADIAL"
if DASH:
    fr = json.load(open("walk/south_2026_frames.json")); sq = CW[5:].split(","); os.makedirs(f"{WD}/img", exist_ok=True)
    for i, (_, _, k) in enumerate(sorted((sq.index(v[0][:3]), v[2], k) for k, v in fr.items() if v[0][:3] in sq)[:MAX]): shutil.copy(f"photos/{k}.jpg", f"{WD}/img/{i:03d}_{k}.jpg")
F = [f["properties"] for f in json.load(open("data/pilot_images_iphone.geojson"))["features"]]; F = [] if DASH else sorted((p for p in F if p["sequence"].startswith("vUrRQL") and p["carriageway"] == CW and os.path.exists(f"photos/{p['id']}.jpg")), key=lambda p: p["captured_at"])
os.makedirs(f"{WD}/img", exist_ok=True)
for i, p in enumerate(F[:MAX]): shutil.copy(f"photos/{p['id']}.jpg", f"{WD}/img/{i:03d}_{p['id']}.jpg")
db = f"{WD}/db.db"; os.path.exists(db) and os.remove(db)
eo = pycolmap.FeatureExtractionOptions(); eo.max_image_size = 2048 if DASH else 1600; eo.sift.max_num_features = 8000 if DASH else 6000; eo.use_gpu = False
ro = pycolmap.ImageReaderOptions(); ro.camera_model = MODEL; ro.camera_params = ",".join(map(str, LENS))
if DASH:                                                    # only the part of the picture above the traffic: features on passing cars wreck the scale
    eo.sift.peak_threshold = .004; ro.mask_path = f"{WD}/mask"; os.makedirs(ro.mask_path, exist_ok=True); top = np.zeros((H0, W0), "u1"); top[:int(.56 * H0)] = 255
    for f in os.listdir(f"{WD}/img"): cv2.imwrite(f"{WD}/mask/{f}.png", top)
pycolmap.extract_features(db, f"{WD}/img", camera_mode=pycolmap.CameraMode.SINGLE, reader_options=ro, extraction_options=eo)
po = pycolmap.SequentialPairingOptions(); po.overlap = 5 if DASH else 6; po.quadratic_overlap = False; po.loop_detection = False
mo = pycolmap.FeatureMatchingOptions(); mo.use_gpu = False; pycolmap.match_sequential(db, matching_options=mo, pairing_options=po); print("SIFT done", round(time.time() - t0), flush=True)

import torch
from lightglue import LightGlue
torch.set_grad_enabled(False); D = pycolmap.Database.open(db); I = {int(i.name[:3]): i for i in D.read_all_images()}; inv = {i.image_id: k for k, i in I.items()}; N = max(I)
ids, tv = D.read_two_view_geometries(); n = {tuple(sorted((inv[a], inv[b]))): len(g.inlier_matches) for (a, b), g in zip([pycolmap.pair_id_to_image_pair(p) for p in ids], tv)}
LOW = 70 if DASH else 160; weak = {i for i in range(N) if n.get((i, i + 1), 0) < LOW}; P = sorted({(j, j + d) for i in weak for d in ((1, 2) if DASH else (1, 2, 3)) for j in range(i - d + 1, i + 1) if j >= 0 and j + d <= N and n.get((j, j + d), 0) < LOW}); print(len(P), "weak pairs", flush=True)
net = LightGlue(features="sift").eval(); C = {}
def feat(k):
    if k not in C:
        q = np.asarray(D.read_keypoints(I[k].image_id)); d = D.read_descriptors(I[k].image_id); d = np.asarray(getattr(d, "data", d)).astype("f4"); s = np.sqrt(np.abs(q[:, 2] * q[:, 5] - q[:, 3] * q[:, 4])); o = np.arctan2(q[:, 4], q[:, 2])
        u = np.unique(np.round(q[:, :2], 2), axis=0, return_index=True)[1]; u = u[np.argsort(-s[u])][:3072]; d = d[u]; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; T = lambda x: torch.from_numpy(np.ascontiguousarray(x).astype("f4"))[None]
        C[k] = (dict(keypoints=T(q[u, :2]), scales=T(s[u]), oris=T(o[u]), descriptors=T(d), image_size=torch.tensor([[float(W0), float(H0)]])), u)
    return C[k]
for a, b in P:
    (fa, ua), (fb, ub) = feat(a), feat(b); m = net({"image0": fa, "image1": fb})["matches"][0].numpy(); m = np.stack([ua[m[:, 0]], ub[m[:, 1]]], 1) if len(m) else np.zeros((0, 2), int); x, y = I[a].image_id, I[b].image_id
    old = np.asarray(D.read_matches(x, y)) if D.exists_matches(x, y) else np.zeros((0, 2), int); s0, s1 = set(m[:, 0].tolist()), set(m[:, 1].tolist()); M = np.array(m.tolist() + [r for r in old.tolist() if r[0] not in s0 and r[1] not in s1], dtype="u4").reshape(-1, 2)
    if D.exists_matches(x, y): D.delete_matches(x, y)
    if D.exists_two_view_geometry(x, y): D.delete_two_view_geometry(x, y)
    if len(M): D.write_matches(x, y, M)
D.close(); open(f"{WD}/pairs.txt", "w").write("\n".join(f"{I[a].name} {I[b].name}" for a, b in P)); P and pycolmap.verify_matches(db, f"{WD}/pairs.txt"); print("LightGlue on", len(P), "pairs", round(time.time() - t0), flush=True)

o = pycolmap.IncrementalPipelineOptions(); o.min_model_size = 3; o.max_num_models = 40; o.max_model_overlap = 6; o.min_num_matches = 12; o.ba_refine_focal_length = o.ba_refine_extra_params = o.ba_refine_principal_point = False
o.mapper.abs_pose_min_num_inliers = 12; o.mapper.abs_pose_min_inlier_ratio = .12; o.mapper.init_min_num_inliers = 50; o.mapper.init_min_tri_angle = 6; o.mapper.filter_max_reproj_error = 6
shutil.rmtree(f"{WD}/out3", ignore_errors=True); os.makedirs(f"{WD}/out3")
for k, r in pycolmap.incremental_mapping(db, f"{WD}/img", f"{WD}/out3", o).items(): z = sorted(int(i.name[:3]) for i in r.images.values() if i.has_pose); print("piece", k, len(z), "photos", z[0], "-", z[-1])
from rapidocr_onnxruntime import RapidOCR
det = RapidOCR().text_detector; T = {}
for f in sorted(os.listdir(f"{WD}/img")): r = det(cv2.imread(f"{WD}/img/{f}")[:H0 - 136])[0]; T[f[:-4]] = [[[round(float(a)) for a in p] for p in b] for b in (r if r is not None else [])]
json.dump(T, open(f"{WD}/text.json", "w")); print("done", round(time.time() - t0))
