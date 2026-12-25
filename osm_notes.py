"""The note tag on each building in OSM (Rawaz's idea, 25 Dec 2026): it says where the building is in words any mapper can use,
with the side streets as OSM names them. Block numbers stay in our own pages. The page writes the same text (noteOf in buildings.html);
settle.py hands it the "between ..." part for each block, so the street names are kept here only.
in_osm.json remembers which outline in OSM is which draft, so nothing depends on the wording of a note."""
import json, re
STREET = "Jamal Erfan street"      # 39 in OSM and on six street signs; one sign at the east end says St 45. The notes leave the number out
NAMES = {"Road 45": "Tawar street", "37": "Ahmad Mukhtar Jaff street", "Harem": "Harem street"}     # the others are numbered side streets, like 117-16
OLD = "Road 39 %s side, block %d, building %s"; RECORD = "data/v3/in_osm.json"
def between(left, right, first, last):
    a, z = left or ("the west end of the street" if first else "an unnamed side street"), right or ("the east end of the street" if last else "an unnamed side street")
    if re.match(r"\d+-\d+$", a) and re.match(r"\d+-\d+$", z): return f"between side streets {a} and {z}"
    return "between %s and %s" % tuple(NAMES.get(n, ("side street " if re.match(r"\d+-\d+$", n) else "") + n) for n in (a, z))
def near(side, G):                 # north blocks run west to east, south blocks east to west; the numbers count the same way
    ends = ("the west end of the street", "the east end of the street"); out = []
    for i, g in enumerate(G):
        a, z = g["left"], g["right"]
        if side == "south": a = a or ("the east end of the street" if i == 0 else ""); z = z or ("the west end of the street" if i == len(G) - 1 else "")
        out.append(between(a, z, i == 0, i == len(G) - 1))
    return out
def note(side, i, n, G): return f"Building {n} {near(side, G)[i]}, {side} side of {STREET}, counted from the {'west' if side == 'north' else 'east'}"
def ours(t): return bool(re.match(r"(Road 39 (north|south) side, block |Building \w+ between .* side of Jamal Erfan street)", t or ""))
def outlines(E): return {e["id"]: e for e in E if e["type"] == "way" and "building" in e.get("tags", {})}
def known(): 
    try: return json.load(open(RECORD))
    except FileNotFoundError: return {}
