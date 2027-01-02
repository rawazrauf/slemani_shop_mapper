#!/usr/bin/env python3
"""The list a person compares with the photos, after a step is done: python3 show_person.py 205 1
Steps: 1 signs, 2 buildings, 3 outlines, 4 street fronts, 5 shops. Prints Markdown with a link to each picture sheet.
The assistant pastes the whole output into the chat. Nothing is changed or saved."""
import json, os, re, sys
from collections import defaultdict
os.chdir(os.path.dirname(os.path.abspath(__file__)))
no = sys.argv[1].strip().lstrip("sS").zfill(3) if len(sys.argv) == 3 else ""
if not re.fullmatch(r"\d{3}", no) or sys.argv[2] not in "12345": sys.exit(__doc__)
sid, step = "s" + no, int(sys.argv[2]); D = f"data/{sid}/"
WEB = f"https://github.com/rawazrauf/slemani_shop_mapper/blob/tools/{D}"      # the sheets come from the job, so they are always there
load = lambda f: json.load(open(D + f, encoding="utf-8"))
cell = lambda s: " ".join(str(s if s is not None else "").replace("|", "/").split())
sure = lambda x, k="sure": "yes" if x.get(k) else "**NO**"
def table(head, rows):
    print("| " + " | ".join(head) + " |\n|" + "---|" * len(head))
    for r in rows: print("| " + " | ".join(cell(c) or "-" for c in r) + " |")
    print()
def end(*lines):
    print("**What to do now**\n"); [print(f"- {x}") for x in lines]
    print("- Tell me what is wrong, with its number. Can't tell either? Then it stays \"not sure\", and the mapper decides. A gap is fine, a wrong name is not.")

if step == 1:
    R, sheet = load("read.json"), {f["no"]: f["sheet"] for f in load("signs.json")["fronts"]}
    same = defaultdict(list); [same[x["same_as"]].append(x["no"]) for x in R if x.get("same_as") is not None]
    main = [x for x in R if x["shop"] and x.get("same_as") is None]; by = defaultdict(list); [by[sheet.get(x["no"], 0)].append(x) for x in main]
    print(f"## Section {no}: {len(main)} shops read, {sum(not x['sure'] for x in main)} not sure\n\nOpen each sheet beside its list. The green number above each picture is the number here.\n")
    for s in sorted(by):
        print(f"### [Sheet {s}]({WEB}signs/sheet_{s:02d}.jpg)\n")
        table(["No.", "Name", "Type", "Floor", "Phone", "Sure", "Not clear", "Also in"], [[x["no"], x["name"], x["tag"], x["floor"], x["phone"], sure(x), "" if x["sure"] else x["note"], ", ".join(map(str, same[x["no"]]))] for x in by[s]])
    missed = [(x["no"], x["note"].split("MISSED:", 1)[1]) for x in R if "MISSED:" in x["note"]]
    if missed: print("### Shops without a cut-out, seen beside a sign. The next step looks for them\n"); table(["Beside no.", "What"], missed)
    out = [x for x in R if not x["shop"] and x.get("same_as") is None]
    if out: print("### Left out, because they are no shops or are gone\n"); table(["No.", "Sheet", "Why"], [[x["no"], f"[{sheet[x['no']]}]({WEB}signs/sheet_{sheet[x['no']]:02d}.jpg)" if x["no"] in sheet else "", x["note"]] for x in out])
    end("Compare each name letter by letter with the sign, first the ones marked NO. Easy to mix up: ر ڕ, گ ک, ی ێ, و ۆ, ل ڵ.", "Compare every digit of the phone numbers.", "Is something left out that is a shop?")
elif step == 2:
    B = load("buildings_read.json")
    print(f"## Section {no}: {sum(b['what'] == 'building' for b in B)} buildings, in the order they stand\n")
    for side in ("left", "right"):
        L = sorted((b for b in B if b["side"] == side), key=lambda b: b["order"])
        S = sorted({p for b in L for p in b["photos"]})
        print(f"### {side.capitalize()} side. Photos: " + ", ".join(f"[{p}]({WEB}fronts/{p}.jpg)" for p in S) + "\n")
        table(["Order", "What", "Metres", "Name", "Floors", "Floors sure", "Signs in it", "Photo"], [[b["order"], b["what"], f"{b['from_m']} to {b['to_m']}", b["name"], b["floors"] if b["what"] == "building" else "", sure(b, "floors_sure") if b["what"] == "building" else "", ", ".join(map(str, b["shops"])), ", ".join(b["photos"])] for b in L])
    end("Go along the photos: is every building in the list, in the right order, and every gap or side street?", "Count the rows of windows, the ground floor included. That is the number of floors.", "Are the shop signs in the right building? The numbers are those of the sign sheets.")
elif step == 3:
    O = load("outlines.geojson")["features"]
    print(f"## Section {no}: {len(O)} outlines drawn\n\nOpen the links \"outlines\" in the table of `{D}satellite_own.md`. They show the drawing on the satellite picture. (Assistant: `python3 grid.py {sid}` makes that file, after the drawing has been pushed to the person's copy. Paste its links here. Can't push? Show the person a picture of the outlines instead.)\n")
    R = [r for r in load("outline.json").get("reshape", [])]
    if R: print("### Buildings OpenStreetMap has already: does the shape there fit?\n"); table(["Building", "Name", "Fits", "What is wrong", "Look"], [[", ".join(r["buildings"]), r.get("name"), {True: "yes", False: "**NO**"}.get(r.get("fits"), "not judged"), r.get("why"), f"[open]({r['look']})" if r.get("look") else ""] for r in R])
    end("A computer or a tablet held sideways is best. Don't save anything in that editor.", "Does each outline lie on one roof? A strip beside a tall roof is its side wall, not roof.", "Do the walls between neighbours lie where the roofs change?", "Does any outline reach into a street?")
elif step == 4:
    have = [s for s in ("left", "right") if os.path.exists(f"{D}front_{s}_check.jpg")]
    print(f"## Section {no}: the picture of the street fronts\n\n(Assistant: show the person " + " and ".join(f"`{D}front_{s}_check.jpg`" for s in have) + f", and what `{D}front_report.md` says is not good.)\n")
    print("Photos to compare with: " + ", ".join(f"[{f[:-4]}]({WEB}fronts/{f})" for f in sorted(os.listdir(D + "fronts")) if f.endswith(".jpg")) + "\n")
    end("Does each box hold exactly one building, from wall to wall?", "Is a building missing, cut in two, or shown twice?", "Is a stretch black? Say so, with the metres.")
else:
    S = load("shops_checked.json")
    print(f"## Section {no}: {len(S)} shops ready for the mapper, {sum(not x['sure'] for x in S)} not sure\n")
    for side in ("left", "right"):
        print(f"### {side.capitalize()} side\n")
        table(["Shop", "Name", "Type", "Floor", "Phone", "Last seen", "Sure", "Photo", "Question"], [[x["id"].split("_")[1], x["name"], x["tag"], x["level"], x["phone"], x["check_date"], sure(x), f"[open](https://www.mapillary.com/app/?pKey={x['mapillary']}&focus=photo)" if x["mapillary"] else "", x.get("ask")] for x in S if x["side"] == side])
    print("Street photos, to look for missed shops: " + ", ".join(f"[{f[:-4]}]({WEB}fronts/{f})" for f in sorted(os.listdir(D + "fronts")) if f.endswith(".jpg")) + "\n")
    end("Open the photo of each shop: does it show that shop, with that name?", "Look through the street photos for shops that aren't in the list, also on upper floors.", "Answer the questions in the last column if you know the place. You don't have to.")
