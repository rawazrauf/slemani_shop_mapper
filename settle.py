"""Road 39 after the first upload (25 Dec 2026). Buildings are in OSM now, so don't run buildings.py for this road again: it would move walls they share.
This takes the drafts as uploaded (data/v3), marks what OSM has (data/osm_now.json, from the job "osm shops and streets"), and applies what the Mapbox
picture settled. python3 settle.py, then shops_into_buildings.py and drafts_geojson.py"""
import osm_notes as O
import json
EDGE = "One side edge was hidden in the photos, so check the width."
# checked one by one on the straightened Mapbox picture next to the street picture: outline fits within about 1.5 m, question answered
OK = {"Travus", "Modern + Ai Zone", "Aircare", "Orange villa", "Voss", "Bland", "Banner frame", "London", "Mardin", "Hamuwan", "Jules", "Shabany", "Bigza", "River", "Hyperline", "Father", "House by Melyas", "Melyas", "7 Days", "iZone", "Diyarbakir",
      "White house", "Brick villa", "Hidden house", "Frame", "Asya", "Cream house", "Halwest", "Manolia", "Onex", "Vibe", "Elegance", "Hengst + Hazhan", "Rossana", "80s", "Italian + Nemat", "MQ", "Miran", "Flyerbil", "Cloud", "Red house", "Black Ball", "Eatt",
      "Wsha", "Chinaran", "eSpace", "Corner house", "Pavillion",
      # 25 Dec 2026, evening: south side checked again on Mapbox (sheet.html) and in full-height photos; floors counted, edges fit
      "Brick", "Three-bay house", "Jollai", "Cavalli clinic", "Shake Shake", "AsiaPay", "Gulan", "Hana", "Prince", "Chivas", "Quartz", "Bresk",
      # 26 Dec 2026: floors, colours and names read off photos taken along the street, where each whole front shows
      "Ngin", "beige + Sam"}
EDGES_OK = {"Cavalli W", "Villa"}    # only the floors are still open
FIX = {"Wsha": {"east": 22.4}, "Brick": {"east": 23.3}, "Red house": {"front": 2.5}, "Hidden house": {"front": 5.5}, "Vibe": {"lv": 1}, "Bresk": {"lv": 2}, "eSpace": {"front": -1.5}}
NOTE = {"Columned house": "The satellite shows this house running on behind Onex. A rectangle can't show that, so reshape it in iD.",
        "Flyerbil": "The front has 3 floors. From the side street there seems to be a 4th one, set back behind the roof sign. Tap the right number."}
# names of buildings, from the board on the roof or high on the front: name, and name:en where the sign has the English word too
NAME = {"80s": ("تەلاری بێشکان", "Beshkan Building"), "Flyerbil": ("Master Building", ""), "Halwest": ("تەلاری لاومەند", ""), "Hengst + Hazhan": ("تەلاری هەژان", ""), "Sana": ("Talary Lana", "")}
PHOTO = {n: i for n, (i, _) in json.load(open("walk/south_building_photos.json")).items()}   # one photo per south building with its whole front in it
# drawn by Rawaz himself in iD (changeset 193770871), so not to be uploaded again
OWN = {"Peshawa": 1597415382, "Pavillion": 1597415383, "Travus": 1597415384, "Babona": 1597415385, "Darin": 1597415386, "Modern + Ai Zone": 1597415387}
# front colour, one per building (building:colour takes one CSS name or hex value), read off the street picture. Not listed: hidden, unfinished or rebuilt since
COLOUR = {
    "white": "Micheal,Grand,Noona,Suli Center,Travus,Aircare,next to Aircare,Lux Look,Zrebar,Voss,Bland,Memet,London,Velora,Meridian,Falafel arches,Rio,Kral,Karrada,Bay Deniz,Sharo,Kosrat,7 Days,iZone,Vellucci,Shnrwe,Foresight,White house,Cavalli old,Renas,Vibe,Rizzoli,Gulan,Organic,Ai Zone,iOne,AsiaPay",
    "beige": "Hi Store,Hona,W.Day,Mardin,Hamuwan,Jules,Dawd,Villa,Laundry,Kani,House by Melyas,Babo,Bees,Salon Istanbul,Three-bay house,Zaytun,Cream house,Onex,Columned house,Sana,Miran,Cloud,Bresk,BB,Black Ball,Shadman,Eatt,USA Barber,Corner house,eSpace,Italian + Nemat,Moda Mall,Hidden house",
    "grey": "Hevar left,Talary Bakhtiary,Modern + Ai Zone,Wix,Qatar,Moon,Sheikh Yusuf,Chenar,Deniz,Cappuccino,Early Travel,Shabany,Colonel,Stairs,Hyperline,Fano,Coach,Marka,Cavalli E,Royal Jordanian,Asya,Halwest,Hengst + Hazhan,Sharqiya,Rossana,City Star,Payo,80s,MQ,Hana,Ngin,Quartz,Wsha,Chinaran,Manolia,Cavalli clinic,Shake Shake,Chivas,Amsho,Migros,B&B glass,Him",
    "black": "Leila,Cavalli W,Tiger,Istanbul Bldg,Bigza,Shvan,Kebab,Andy,Firefly,Baranan,Diyarbakir,Libertas,Jollai,Vet Plus,Jersey,Elegance,Flyerbil,Prince,beige + Sam",
    "brown": "Riska,Brick villa,Amez,Brick,Bakhtyari Ball",
    "yellow": "Babona,River,Melyas", "orange": "Orange villa,Father", "red": "Dina,Red house,Kaiwan", "blue": "Barin,Zand", "turquoise": "Turquoise", "purple": "Darin", "green": "Laily"}
COL = {n: c for c, l in COLOUR.items() for n in l.split(",")}
RECOLOUR = {"Amsho": "white", "Migros": "white", "B&B glass": "brown", "Him": "black", "Zand": "grey", "Moda Mall": "brown"}   # in OSM with a colour of mine that the photos don't bear out: what it has now
if __name__ == "__main__":
    names = set()
    W = O.outlines(json.load(open("data/osm_now.json"))); ways = {e["tags"]["note"]: i for i, e in W.items() if O.ours(e["tags"].get("note"))}; REC = O.known(); taken = set()
    for side, f in (("north", "shop_mapper/"), ("south", "shop_mapper/south/")):
        D = json.load(open(f"data/v3/buildings_{side}.json")); G = json.load(open(f + "data.json"))["blocks"]; was = {}; m = lambda b: sum(D["runs"][b["k"]]["x"][i] for i in b["w"]) / 2
        no = {b["id"]: (i + 1, n) for i, g in enumerate(G) for n, b in enumerate(sorted((b for b in D["b"] if g["a"] <= m(b) < g["b"]), key=m), 1)}
        for b in D["b"]:
            names.add(b["n"]); b["c"] = COL.get(b["n"], "");
            if side == "south": b["ph"] = PHOTO[b["n"]]; b["nm"], b["ne"] = NAME.get(b["n"], ("", "")); b["co"] = RECOLOUR.get(b["n"], "")
            R = D["runs"][b["k"]]; bl, nr = no[b["id"]]; w = REC.get(b["id"]) or OWN.get(b["n"]) or ways.get(O.note(side, bl - 1, nr, G)) or ways.get(O.OLD % (side, bl, nr))
            if w: b["up"] = REC[b["id"]] = w; taken.add(w); b["osm"] = 0; assert w in W, f"{b['n']}: outline {w} is no longer in OSM"; continue
            if b["osm"]: continue
            old = {"v": b["v"], "d": b["d"], "lv": b["lv"], "w": [R["w"][i] for i in b["w"]]}; before = json.dumps([b, old["w"]]); x = FIX.get(b["n"], {})
            if b["n"] in OK: b.update(note="", q=0, sure=1)
            if b["n"] in EDGES_OK: b.update(note="", sure=1)
            if b["n"] in NOTE: b["note"] = NOTE[b["n"]]
            if "front" in x: b["d"] = round(b["d"] + b["v"] - x["front"], 1); b["v"] = x["front"]
            if "lv" in x: b["r"] = round(b["r"] + 2.5 * (x["lv"] - b["lv"]), 1); b["lv"] = x["lv"]
            if "east" in x:
                i = max(b["w"], key=lambda i: R["w"][i]); assert not any(i in o["w"] for o in D["b"] if o is not b and o["k"] == b["k"]); R["w"][i] = x["east"]
            if json.dumps([b, [R["w"][i] for i in b["w"]]]) != before: was[b["id"]] = old
        D["was"] = was; D["near"] = O.near(side, G); D["sv"] = 1
        if side == "south":   # second look, 25 Dec 2026 in the evening: what the first settled drafts were, so the page can update a saved copy that Rawaz hasn't touched
            S1 = json.load(open("data/v3/south_sv1.json")); now = lambda b: {"v": b["v"], "d": b["d"], "lv": b["lv"], "w": [D["runs"][b["k"]]["w"][i] for i in b["w"]], "q": b["q"], "note": b["note"]}
            D["sv"] = 3; S2 = json.load(open("data/v3/south_sv2.json"))   # third look, 26 Dec
            for k, S in (("was1", S1), ("was2", S2)): D[k] = {b["id"]: {j: S[b["id"]][j] for j in ("v", "d", "lv", "w")} for b in D["b"] if b["id"] in S and not b.get("up") and now(b) != S[b["id"]]}
        none = [b["n"] for b in D["b"] if not b["c"]]; print("no colour:", none); json.dump(D, open(f + "buildings.json", "w"), separators=(",", ":"), ensure_ascii=False)
        L = [b for b in D["b"] if not b.get("up") and not b["osm"]]; Y = [b for b in L if b["note"] or b["q"]]; print(side, "in OSM", sum(1 for b in D["b"] if b.get("up")), "| blue", len(L) - len(Y), "| yellow", len(Y), [b["n"] + ("" if b["note"] else " (floors)") for b in Y])
    assert set(ways.values()) <= taken, set(ways.values()) - taken; json.dump(REC, open(O.RECORD, "w"), indent=0)
    assert not set(COL) - names, set(COL) - names; assert sum(len(l.split(",")) for l in COLOUR.values()) == len(COL)
