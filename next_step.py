#!/usr/bin/env python3
"""What comes next for a section: python3 next_step.py 205
Looks at the files in data/s205/, runs the checks, and says which step is next and which page to read. Do that one step, run this again, stop.
  python3 next_step.py 205 section_s205.zip     first takes in the work of an earlier chat (for assistants that can't push to GitHub)"""
import json, os, re, subprocess, sys, tempfile, time, zipfile
UP = "https://github.com/rawazrauf/slemani_shop_mapper"
no = sys.argv[1].strip().lstrip("sS").zfill(3) if len(sys.argv) > 1 else ""
if not re.fullmatch(r"\d{3}", no): sys.exit(__doc__)
sid = "s" + no; D = f"data/{sid}/"; Z = f"section_{sid}.zip"; os.chdir(os.path.dirname(os.path.abspath(__file__))); have = lambda *n: all(os.path.exists(D + x) for x in n)
MINE = re.compile(r"(read|buildings_read|outline|pins|shops_checked)\.json|outlines(_roofs)?\.geojson|((front|shops)_report|stuck|unclear)\.md|log\.jsonl|front_(left|right)_check\.jpg|front/(left|right)(\.json|_\d+\.webp)")      # what a preparer makes; everything else comes from the job
run = lambda *c: subprocess.run([sys.executable, *c], capture_output=True, text=True)

if len(sys.argv) > 2:
    with zipfile.ZipFile(sys.argv[2]) as z:
        for i in z.infolist():
            m = re.fullmatch(re.escape(D) + "(.+)", i.filename)
            if not m or not MINE.fullmatch(m[1]) or i.file_size > 40e6: print("not taken:", i.filename); continue
            os.makedirs(os.path.dirname(i.filename), exist_ok=True); open(i.filename, "wb").write(z.read(i))
    print("Taken in:", sys.argv[2])
job = lambda: json.load(open(D + "job.json")) if have("job.json") else {}
if not have("signs.json", "fronts.json", "grid.geojson") or not have("cameras.json") and job().get("picture") != "failed":      # photos fetched after this copy was made
    thin = subprocess.run(["git", "rev-parse", "--is-shallow-repository"], capture_output=True, text=True).stdout.strip() == "true"      # --depth in a whole copy would cut its history, and it couldn't be synced any more
    if not subprocess.run(["git", "fetch", "-q", *["--depth", "1"] * thin, UP, "tools"], capture_output=True).returncode:
        L = subprocess.run(["git", "ls-tree", "-r", "--name-only", "FETCH_HEAD", D, f"data/around_{sid}.json"], capture_output=True, text=True).stdout.split("\n"); L = [f for f in L if f and not MINE.fullmatch(f.removeprefix(D))]
        if L: subprocess.run(["git", "checkout", "-q", "FETCH_HEAD", "--", *L]); subprocess.run(["git", "reset", "-q", "--", *L], capture_output=True); print(f"Got {len(L)} files of {sid} from {UP}")
by = json.load(open(D + "outlines.geojson", encoding="utf-8")).get("by") if have("outlines.geojson") else None
if by: sys.exit(f"Section {no} is finished and in OpenStreetMap, mapped by {by}. There is nothing to prepare. Its files are a good example.")
if have("checked.md"): sys.exit(f"Section {no} is prepared, checked and with the mapper. There is nothing to prepare. Its files are a good example.")
if not have("signs.json", "fronts.json", "grid.geojson"): sys.exit(f"STOP: the photos and signs of section {no} aren't there yet. They come by themselves a few minutes after the claim is approved; a comment on the claim says so.")
try: import shapely, numpy, cv2
except ImportError: sys.exit("First: bash setup.sh   then this again.")

SHEETS = f"{D}signs/", f"{D}fronts/"; ok = lambda r, t: t in r.stdout
def tail(r): return "\n".join("   | " + x for x in (r.stdout + r.stderr[-600:]).strip().split("\n")[-14:])
STEPS = [
    ("Read the shop signs", "playbook/read-signs.md", ["read.json"], ["check_reading.py", sid], "the file is complete", f"Look at every sheet in {SHEETS[0]} and write {D}read.json."),
    ("Describe the buildings", "playbook/describe-buildings.md", ["buildings_read.json"], ["check_buildings.py", sid], "the list is complete", f"Look at every sheet in {SHEETS[1]} and write {D}buildings_read.json: order, floors, colours, which shops are in which building."),
    ("Draw the buildings", "playbook/draw-buildings.md", ["outline.json"], ["draw_outlines.py", sid], "the outlines are complete", f"{D}outline.json is begun. Read the missing numbers off the satellite picture, through the links in {D}satellite.md, and judge each shape that OSM has already (reshape). You need a browser that shows you pictures."),
    ("Make the picture of the street fronts", "playbook/front-picture.md", ["front/left.json", "front/right.json", "front_report.md"], ["check_front.py", sid], "RESULT: complete", f"python3 front_picture.py {sid}, then look at every picture in /tmp/f_{sid}/look/ and line it up."),
    ("Prepare the shops", "playbook/prepare-shops.md", ["shops_checked.json", "shops_report.md"], ["section_shops.py", "check", sid], "the list is complete", f"{D}shops_checked.json is drafted. Compare every shop with its photo, look for missed ones, write {D}shops_report.md."),
]
show = lambda k: print(f"\nDid you do step {k} in this chat? Then show the person what to compare with the photos: python3 show_person.py {no} {k}   Paste ALL of its output into the chat, tables and links, correct what the person finds wrong, run python3 next_step.py {no} again, and save after that.")
def begun(n):                                               # stuck.md may hand on a step with a few open points, not one that was hardly begun
    try:
        J = lambda f: json.load(open(D + f, encoding="utf-8"))
        if n == 1: return {f["no"] for f in J("signs.json")["fronts"]} <= {r["no"] for r in J("read.json")}
        if n == 2: return {b["side"] for b in J("buildings_read.json")} >= {"left", "right"}
        if n == 3: return len(J("outlines.geojson")["features"]) >= .5 * sum(b["what"] == "building" for b in J("buildings_read.json"))
        if n == 5: return len(J("shops_checked.json")) >= .5 * sum(r["shop"] and r["same_as"] is None for r in J("read.json"))
        return True
    except (OSError, ValueError, KeyError, TypeError, AttributeError): return False
def record():                                               # data/<id>/log.jsonl: one line for each run, so that we can see later where the instructions or checks fail. No clock time and no folder names, because it becomes public: only the minutes since the run before, if that was in the same chat. A fault in here must never stop a step
    try:
        names = [f for f in ("read.json", "buildings_read.json", "outline.json", "pins.json", "shops_checked.json", "front_report.md", "shops_report.md", "stuck.md", "unclear.md") if have(f)]
        now = {f: open(D + f, encoding="utf-8", errors="replace").read() for f in names}; old, last = {}, None
        for x in open(D + "log.jsonl", encoding="utf-8") if have("log.jsonl") else []:
            try: last = json.loads(x); old.update(last["files"])
            except (ValueError, KeyError, TypeError): pass
        new = {f: t for f, t in now.items() if old.get(f) != t}
        if not new and last and last.get("checks") == checks: return
        T = os.path.join(tempfile.gettempdir(), f"last_run_{sid}"); m = round((time.time() - os.path.getmtime(T)) / 60) if os.path.exists(T) else None; open(T, "w").close()      # stays on this machine
        with open(D + "log.jsonl", "a", encoding="utf-8") as f: f.write(json.dumps({"minutes": m if m is not None and m <= 180 else None, "next": n, "checks": checks, "files": new}, ensure_ascii=False) + "\n")
    except Exception as e: print("(The record of this run wasn't saved:", e, "This doesn't matter for your work.)")
wait = ""; checks = {}
print(f"Section {no}")
for n, (what, page, files, check, good, todo) in enumerate(STEPS, 1):
    if n == 4 and not have("cameras.json"):
        if job().get("picture") == "failed": print(f" -  {n} {what}: left out, the photos didn't fit together. The mapper does without it.")
        else: wait = f"Step {n} ({what}) has to wait: the camera positions are still being worked out, up to an hour after the claim was approved."; print(f" ?  {n} {what}: waiting")
        continue
    if n == 3 and not have("outline.json"): print("   ", run("outline_start.py", sid).stdout.strip())
    if n == 5 and not have("shops_checked.json"): print("   ", run("section_shops.py", "draft", sid).stdout.strip())
    r = run(*check) if have(*files) else None
    if r: checks[str(n)] = ("ok" if ok(r, good) else "not ok") + "\n" + (r.stdout + r.stderr[-600:]).strip()[-4000:].replace(os.getcwd(), ".").replace(os.path.expanduser("~"), "~")
    if r and ok(r, good): print(f" ok {n} {what}"); continue
    why = re.search(rf"(?mi)^\W*step {n}\W+(.{{25,}})$", open(D + "stuck.md", encoding="utf-8").read()) if r and have("stuck.md") else None
    if why and begun(n): print(f" !! {n} {what}: handed on unfinished. {why[1]}"); continue
    if why: print(f" >> {n}: stuck.md can't hand on this step yet, because most of it is still missing.")
    print(f" >> {n} {what}" + (": begun, not finished. The check says:\n" + tail(r) if r else ""))
    if n > 1: show(n - 1)
    print(f"\nNEXT, step {n} of 5: {what}.\n(Did you just finish another step in this chat? Then save, show the person what to check, and STOP. Start this one only when they write \"next\".)\n1. Read {page}. Where it says s198 or 198, use {sid} or {no}.\n2. {todo}\n3. Do only this step. Then run: python3 next_step.py {no}\n4. Save the work (see SAVE): it can get lost, even in the same chat.\nThe check still says WRONG after an honest try, and the pictures show you're right? Then write one line into {D}stuck.md, \"step {n}: what is wrong and what you saw\", and the mapper decides. Never to skip work.\nWas an instruction unclear, or did a script fail? One line into {D}unclear.md: \"step {n}: which sentence or script, and what you did instead\". Nothing about the person: these files become public.")
    break
else:
    n = 6
    show(5)
    if wait: print("\n" + wait + " Everything else is done. Come back later with the same sentence.")
    else: print(f"\nALL DONE. Hand in: in the person's copy open the branch tools on GitHub and press 'Sync fork' first. Then one pull request into the branch tools of {UP}, with only the files named under SAVE. Its text: what you weren't sure about, and roughly how much of your AI plan it took. No pull request possible? Then the person attaches {Z} to the claim as a comment.")
record()
made = [os.path.join(p, f) for p, _, F in os.walk(D) for f in F if MINE.fullmatch(os.path.relpath(os.path.join(p, f), D))]
if made:
    front = [f for f in made if f.startswith(D + "front/")]; mine = " ".join(sorted(set(made) - set(front)) + [D + "front"] * bool(front))      # never the files of the job (signs, photos, cameras): a pull request with them is refused
    with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED) as z: [z.writestr(zipfile.ZipInfo(f), open(f, "rb").read(), zipfile.ZIP_DEFLATED) for f in sorted(made)]      # ZipInfo without a date: the zip is public on the claim
    print(f"\nSAVE. If you can push to the person's own copy: git add {mine} && git commit -m \"Section {no}, work so far\" -- {mine} && git push origin HEAD:tools   (never to rawazrauf's repo; only these files, no others from {D})\nIf you can't: give the person {Z} ({os.path.getsize(Z) / 1e6:.1f} MB) and say: \"Keep this file as a backup. You only need it if you go on in a new chat: attach it there, together with the same sentence.\"")
