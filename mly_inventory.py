#!/usr/bin/env python3
"""
mly_inventory.py - Step 1 of the Slemani shop-sign pipeline.

Pulls your Mapillary images along one OSM road, keeps ONLY the whitelisted
camera (AZDOME dashcam), and drops anything not actually on that road.

Filters, in order:
  1. Camera whitelist - make (and optionally model) must match exactly.
     iPhone images are excluded by whitelisting the dashcam, not by
     blacklisting the iPhone, so missing/odd EXIF is dropped too.
  2. Corridor - image position within --buffer metres of the road line.
  3. Travel direction - worked out from consecutive positions in each drive
     (NOT Mapillary's compass angle, which is unreliable and is legitimately
     ~90 deg off for side-window captures). Must be within --max-angle of the
     legal direction of a carriageway: drops cross-street frames and assigns
     each frame to the eastbound or westbound side.

Usage
  1) Discovery - see what make/model strings your images carry:
       python3 mly_inventory.py --way data/pilot_road_39.geojson --creator <you>

  2) Filter - keep only the dashcam and write GeoJSON:
       python3 mly_inventory.py --way data/pilot_road_39.geojson --creator <you> --dashcam

     The AZDOME GS63H writes no EXIF make/model, so --dashcam keeps images
     with blank make/model AND 3840x2160. iPhones write "Apple" at 4032x3024.

  Token is read from the MLY_TOKEN environment variable.
"""
import argparse
import collections
import json
import math
import os
import sys
import urllib.parse
import urllib.request


def summary(md):
    """Append markdown to the GitHub Actions job summary when running there."""
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(md + "\n")

API = "https://graph.mapillary.com/images"
LIMIT = 2000
FIELDS = ",".join([
    "id", "captured_at", "make", "model", "camera_type", "creator",
    "width", "height", "sequence",
    "geometry", "computed_geometry",
    "compass_angle", "computed_compass_angle",
    "thumb_2048_url",
])
M_LAT = 110574.0


def m_lon(lat):
    return 111320.0 * math.cos(math.radians(lat))


def fetch(token, bbox, creator=None):
    params = {"access_token": token, "bbox": ",".join(f"{v:.6f}" for v in bbox),
              "fields": FIELDS, "limit": LIMIT}
    if creator:
        params["creator_username"] = creator
    url = API + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=90) as r:
        return json.load(r).get("data", [])


def fetch_tiled(token, bbox, creator, depth=0):
    """Fetch a bbox; if it hits the API limit, split it in four and recurse."""
    data = fetch(token, bbox, creator)
    if len(data) < LIMIT or depth >= 5:
        if len(data) >= LIMIT:
            print(f"  warning: tile still at {LIMIT} images after splitting", file=sys.stderr)
        return data
    x0, y0, x1, y1 = bbox
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    out = []
    for b in ((x0, y0, xm, ym), (xm, y0, x1, ym), (x0, ym, xm, y1), (xm, ym, x1, y1)):
        out += fetch_tiled(token, b, creator, depth + 1)
    return out


def load_lines(path):
    """Return [(label, [(lon, lat), ...]), ...] - one entry per carriageway."""
    gj = json.load(open(path, encoding="utf-8"))
    feats = gj["features"] if gj.get("type") == "FeatureCollection" else [gj]
    out = []
    for f in feats:
        p = f.get("properties", {})
        label = p.get("direction") or str(p.get("osm_way", len(out)))
        out.append((label, [tuple(c) for c in f["geometry"]["coordinates"]]))
    return out


def match_carriageway(lines, lon, lat, heading, buffer_m):
    """Among carriageways within buffer_m, pick the one whose legal travel
    direction best matches the camera heading. GPS error can put a car on the
    wrong side of a narrow median, so direction decides, not distance.
    Returns (distance_m, heading_diff_deg or None, label) or None if off corridor."""
    best = None
    for label, line in lines:
        d, b = nearest_on_line(line, lon, lat)
        if d > buffer_m:
            continue
        diff = angle_diff(heading, b) if heading is not None else None
        key = (diff if diff is not None else 0, d)
        if best is None or key < best[0]:
            best = (key, (d, diff, label))
    return best[1] if best else None


def nearest_on_line(line, lon, lat):
    """Return (distance_m, segment_bearing_deg) to the nearest point of the line."""
    k = m_lon(lat)
    px, py = lon * k, lat * M_LAT
    best = (float("inf"), 0.0)
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        ax, ay, bx, by = ax * k, ay * M_LAT, bx * k, by * M_LAT
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy or 1e-9
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
        d = math.hypot(px - (ax + t * dx), py - (ay + t * dy))
        if d < best[0]:
            best = (d, math.degrees(math.atan2(dx, dy)) % 360)
    return best


def bearing(p, q):
    """Initial bearing p->q in degrees, from (lon, lat) pairs."""
    k = m_lon((p[1] + q[1]) / 2)
    dx, dy = (q[0] - p[0]) * k, (q[1] - p[1]) * M_LAT
    return math.degrees(math.atan2(dx, dy)) % 360, math.hypot(dx, dy)


def travel_bearings(pts, min_move=3.0, window=4):
    """Direction of travel at each point, from the nearest neighbours in the
    drive that are at least min_move metres away (before and after)."""
    out = []
    n = len(pts)
    for j in range(n):
        prev = next((pts[k] for k in range(j - 1, max(-1, j - window - 1), -1)
                     if bearing(pts[k], pts[j])[1] >= min_move), None)
        nxt = next((pts[k] for k in range(j + 1, min(n, j + window + 1))
                    if bearing(pts[j], pts[k])[1] >= min_move), None)
        a, b = prev or pts[j], nxt or pts[j]
        if a is b or bearing(a, b)[1] < min_move:
            out.append(None)
        else:
            out.append(bearing(a, b)[0])
    # stationary frames inherit the nearest known direction in the same drive
    for j in range(n):
        if out[j] is None:
            for d in range(1, n):
                for k in (j - d, j + d):
                    if 0 <= k < n and out[k] is not None and bearing(pts[k], pts[j])[1] < 30:
                        out[j] = out[k]
                        break
                if out[j] is not None or d > window * 3:
                    break
    return out


def angle_diff(a, b):
    """Smallest difference between two headings (0-180)."""
    return abs((a - b + 180) % 360 - 180)


def norm(s):
    return (s or "").strip().lower()


def field_ok(value, wanted):
    """Exact, case-insensitive match. "none" matches a blank field; Mapillary
    reports missing EXIF as the literal string "none", so treat both alike."""
    if not wanted:
        return True
    if norm(wanted) == "none":
        return norm(value) in ("", "none", "unknown")
    return norm(value) == norm(wanted)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--way", required=True, help="GeoJSON LineString of the pilot road")
    ap.add_argument("--creator", help="your Mapillary username (recommended)")
    ap.add_argument("--make", help='whitelisted camera make (case-insensitive); "none" = blank EXIF')
    ap.add_argument("--model", help='whitelisted camera model (optional); "none" = blank EXIF')
    ap.add_argument("--resolution", help="also require this exact size, e.g. 3840x2160")
    ap.add_argument("--dashcam", action="store_true",
                    help="preset for the AZDOME GS63H: blank make/model and 3840x2160")
    ap.add_argument("--buffer", type=float, default=20.0, help="corridor half-width, metres")
    ap.add_argument("--max-angle", type=float, default=35.0,
                    help="max deviation of travel direction from road direction, degrees")
    ap.add_argument("--out", default="data/pilot_images.geojson")
    a = ap.parse_args()

    if a.dashcam:
        a.make, a.model, a.resolution = "none", "none", "3840x2160"

    token = os.environ.get("MLY_TOKEN")
    if not token:
        sys.exit("Set MLY_TOKEN first.")

    lines = load_lines(a.way)
    allpts = [p for _, l in lines for p in l]
    lat0 = sum(p[1] for p in allpts) / len(allpts)
    pad_lon, pad_lat = a.buffer / m_lon(lat0), a.buffer / M_LAT
    bbox = (min(p[0] for p in allpts) - pad_lon, min(p[1] for p in allpts) - pad_lat,
            max(p[0] for p in allpts) + pad_lon, max(p[1] for p in allpts) + pad_lat)

    imgs = {i["id"]: i for i in fetch_tiled(token, bbox, a.creator)}.values()
    imgs = list(imgs)
    print(f"{len(imgs)} images in road bbox\n")

    tally = collections.Counter(
        (i.get("make") or "<none>", i.get("model") or "<none>",
         f'{i.get("width")}x{i.get("height")}') for i in imgs)
    print("make | model | resolution | count")
    for (mk, md, res), n in tally.most_common():
        print(f"{mk} | {md} | {res} | {n}")
    summary(f"### {len(imgs)} images along the road\n\n| make | model | resolution | count |\n|---|---|---|---|")
    for (mk, md, res), n in tally.most_common():
        summary(f"| {mk} | {md} | {res} | {n} |")

    if not a.make:
        print("\nDiscovery only. Re-run with --dashcam (or --make/--model/--resolution).")
        return

    stats = collections.Counter()
    # Pass 1: right camera, and within the corridor of either carriageway.
    # Camera heading is NOT used: Mapillary's compass angle is unreliable, and a
    # side-window camera legitimately points ~90 deg away from the road.
    cand = []
    for i in imgs:
        res = f'{i.get("width")}x{i.get("height")}'
        if (not field_ok(i.get("make"), a.make) or not field_ok(i.get("model"), a.model)
                or (a.resolution and res != a.resolution)):
            stats["wrong camera"] += 1
            continue
        geom = i.get("computed_geometry") or i.get("geometry")
        lon, lat = geom["coordinates"]
        if min(nearest_on_line(l, lon, lat)[0] for _, l in lines) > a.buffer:
            stats["off corridor"] += 1
            continue
        cand.append((i, geom))

    # Pass 2: direction of travel from consecutive positions within each drive.
    by_seq = collections.defaultdict(list)
    for i, geom in cand:
        by_seq[i.get("sequence")].append((i, geom))
    feats = []
    for seq, items in by_seq.items():
        items.sort(key=lambda t: t[0].get("captured_at") or 0)
        pts = [t[1]["coordinates"] for t in items]
        travel = travel_bearings(pts)
        for (i, geom), tb in zip(items, travel):
            if tb is None:
                stats["no movement (can't tell direction)"] += 1
                continue
            lon, lat = geom["coordinates"]
            m = match_carriageway(lines, lon, lat, tb, a.buffer)
            if m is None:
                stats["off corridor"] += 1
                continue
            dist, diff, side = m
            if diff > a.max_angle:
                stats["travelling along a cross street"] += 1
                continue
            cam = i.get("computed_compass_angle")
            if cam is None:
                cam = i.get("compass_angle")
            props = {k: i.get(k) for k in (
                "id", "captured_at", "make", "model", "width", "height",
                "compass_angle", "computed_compass_angle")}
            props["sequence"] = seq
            props["position_source"] = "computed" if i.get("computed_geometry") else "gps"
            if i.get("geometry"):
                props["gps"] = [round(v, 8) for v in i["geometry"]["coordinates"]]   # original GPS (what iD draws)
            props["dist_to_road_m"] = round(dist, 1)
            props["carriageway"] = side
            props["travel_bearing"] = round(tb, 1)
            props["mly_cam_offset"] = round((cam - tb) % 360, 1) if cam is not None else None
            feats.append({"type": "Feature", "geometry": geom, "properties": props})

    feats.sort(key=lambda f: (f["properties"]["sequence"] or "", f["properties"]["captured_at"] or 0))
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": feats}, f, ensure_ascii=False)

    sfm = sum(1 for x in feats if x["properties"]["position_source"] == "computed")
    seqs = len({x["properties"]["sequence"] for x in feats})
    per_side = collections.Counter(x["properties"]["carriageway"] for x in feats)
    print(f"\nKept {len(feats)} dashcam images from {seqs} sequences.")
    for k, n in per_side.items():
        print(f"  {k}: {n}")
    for k, n in stats.items():
        print(f"  dropped {n}: {k}")
    print(f"{sfm}/{len(feats)} have SfM-computed positions.")
    print(f"Wrote {a.out}")
    summary(f"\n### Kept {len(feats)} dashcam images from {seqs} sequences\n")
    for k, n in per_side.items():
        summary(f"- {k}: {n}")
    for k, n in stats.items():
        summary(f"- dropped {n}: {k}")
    summary(f"- {sfm}/{len(feats)} with SfM-computed positions")


if __name__ == "__main__":
    main()
