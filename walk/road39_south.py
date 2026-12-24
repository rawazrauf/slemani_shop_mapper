"""Road 39 south side, read by eye from the 15 Oct 2026 strip (19 Aug 2026 at the east end) and the July 2026 side-window views (Latin text only).
The strip runs from east (x = 0) to west, because the south side is seen facing south."""
SIDE = {"title": "Road 39, south side", "dir": "south/", "off": -13.0, "flip": True, "batch": "", "walk1": "", "frames": "walk/south_2026_frames.json", "v": 3,
        "ext": [[45.4075072, 35.566777], [45.4076056, 35.5666978], [45.4077688, 35.5665643]],   # the road carried on past the end of its OSM line (from the 14 Aug 2026 drive), for the shops at the east end
       
        "drives": [("1 Nov 2025", ("vUr",), 0), ("25 Jul 2026", ("y0Z", "1YO", "lJL"), -2), ("19 Aug 2026", ("Ttz", "TuO"), 0), ("15 Oct 2026", ("CJI", "0Bs", "toK", "GeP"), 0), ("15 Oct 2026, side street", ("X15",), 0), ("15 Oct 2026, ahead", ("8Au", "EX8", "qFg", "Vcy", "CMI", "i9k", "TDr"), -12)]}
# side streets: OSM metres along the road, strip (south3d) pixel of the street's middle, OSM name
STREETS = [(1588.0, -2453, "109-10"), (1384.2, 12150, "109-14"), (1320.7, 16200, "109-16"), (1175.1, 27205, "Harem"), (920.3, 44250, "37"), (868.4, 48180, "111-36"), (815.7, 51500, "111-38"), (748.6, 56150, "111-42"),
           (649.8, 63650, "111-46"), (598.5, 66950, "111-48"), (412.8, 79750, "111-56"), (361.9, 83600, "111-60"), (311.2, 87230, "111-62")]
CUT = []
B = {"shop": "beauty"}; H = {"shop": "hairdresser"}; BB = {"shop": "hairdresser", "hairdresser": "barber"}; T = {"shop": "travel_agency"}; C = {"shop": "clothes"}; M = {"shop": "mobile_phone"}
R = {"amenity": "restaurant"}; F = {"amenity": "fast_food"}; CA = {"amenity": "cafe"}; X = {"amenity": "bureau_de_change"}; O = {"office": "company"}; E = {"office": "estate_agent"}; D = {"amenity": "dentist", "healthcare": "dentist"}
A = {"office": "airline"}; TB = {"shop": "tobacco"}; PC = {"amenity": "payment_centre"}; CR = {"amenity": "car_rental"}; PH = {"leisure": "sports_centre", "sport": "billiards"}
K = "Kurdish-only sign. Type the name, or leave it out."
P = "+964 "
# key, name, tags, level, strip x, y, options: ck=needs a look, two=really a second shop with the same name nearby, ku=Kurdish on the sign, ph=phone, node=existing OSM point, dr=tags to drop from that point, of=metres from the eastbound line (kiosks, buildings set back), al=metres to shift the point along the road, n=note
S = [
 # found with Mapillary's store signs (check_signs_far.py); the first two are past the end of the road's OSM line
 ("S99", "MAAD Center", {"shop": "copyshop"}, "0", -3493, 530, dict(ck=1, al=4, of=-21, n="OSM already has Maad Center, as tags on the building outline (way 775792905). Leave this one out, or take the shop tags off that building in iD first.")),
 ("S100", "Street Food", R, "0", -4184, 486, dict(ku=1, al=4, of=-20, n="The sign says Restaurant.")),
 ("S101", "Sizzle Burger", F | {"cuisine": "burger"}, "", 92715, 480, dict(of=-12, al=2, pic="29065993126369900", n="Black kiosk at the corner of street 111-64. It's in the gap in the street picture; use the photos.")),
 ("S102", "Beshkan Company", O, "", 26430, 330, dict(ku=1, ck=1, dash=1, pic="1146063191106391", n="Sign on the Harem street side of the corner building, above 80's. Which floor, and what do they do?")),
 # east end to street 109-14
 ("S01", "Jollai Nwê Sweets", {"shop": "pastry"}, "0", 1486, 464, dict(node=8274581462, ku=1)),
 ("S02", "Vet Plus", {"amenity": "veterinary"}, "0", 2430, 307, dict(ku=1)),
 ("S03", "Amez Beauty", B, "", 4836, 331, {}),
 ("S04", "Cavalli Beauty Clinic", B, "", 5357, 324, dict(ck=1, n="Cavalli has a second building 60 m west, next to Jersey Shop. Both had their signs up in August 2026. Is this one still open?")),
 ("S05", "Moda Mall", C, "", 7200, 377, dict(ck=1, n="The board on the door numbers the floors, and clothes are in every window. One clothes shop on several floors, or a mall with separate shops? If it's a mall, change the type.")),
 ("SK01", "", H, "0", 8086, 406, dict(ku=1, ck=1, ph=P+"772 195 0044;"+P+"770 958 1508", n=K + " The logo is a woman's head.")),
 ("S06", "Royal Jordanian", A, "0", 8560, 400, dict(ku=1)),
 ("SK02", "", {}, "1", 8486, 200, dict(ku=1, ck=1, n=K + " Purple and white sign above Royal Jordanian.")),
 ("S07", "Cavalli Beauty Clinic", B, "", 9400, 257, dict(ku=1, two=1, n="The dark building next to Jersey Shop.")),
 ("S08", "Jersey Shop", C, "0", 10186, 229, {}),
 ("S09", "B&B", {}, "0", 10671, 560, dict(ck=1, ku=1, pic="2066985314189127", n="Name read from the pole sign with coloured pencils, in front of the glass shop between Jersey Shop and Asya Travel. Is that this shop, and what does it sell?")),
 ("S10", "Asya Travel", T, "0", 11030, 480, {}),
 ("S11", "Best Zaman", M, "0", 11614, 481, dict(ku=1, ph=P+"770 448 0402;"+P+"750 448 0402", n="The small line says Best Zaman For Accessories.")),
 ("S12", "Waxy Beauty Studio", B, "1", 11657, 210, {}),
 # 109-14 to 109-16
 ("S13", "Shake.Shake", R, "0", 12886, 310, dict(n="The sign says Rest. & Cafe. Tables on the floor above as well.")),
 ("SK03", "", {}, "", 14130, 600, dict(ku=1, ck=1, n=K + " White board by the door just left of Bake for me by Renas. A van hides it in this picture; look at the photos.", pic="1637440497751338")),
 ("S14", "Bake for me by Renas", {"shop": "pastry"}, "0", 14507, 516, dict(ck=1, n="Cake shop? There are tables upstairs, so it may also be a café.")),
 ("S15", "Allay Zanst", {"shop": "copyshop"}, "0", 14779, 449, dict(ku=1)),
 ("SK04", "", E, "0", 15007, 420, dict(ku=1, ck=1, ph=P+"770 222 8608;"+P+"770 157 3145", n=K + " Pictures of houses and flats on the sign.")),
 ("S16", "Halwest VIP", C | {"clothes": "men"}, "0", 15530, 484, {}),
 # 109-16 to Harem
 ("S17", "Manolia", C, "0", 17057, 257, dict(n="The sign says For US Brands. Clothes and bags in the windows.")),
 ("SK05", "", D, "1", 17543, 529, dict(ku=1, ck=1, n=K + " Small tooth sign at the door between Manolia and Onex, and a tooth on a pole. Which floor?")),
 ("S18", "Best Onex", H, "0", 18107, 374, dict(ck=1, n="Gent's barber and ladies salon. Ground floor, or upstairs as well?")),
 ("S19", "Vibe Beauty", B, "", 19743, 489, {}),
 ("S20", "AsiaPay", PC, "0", 20264, 517, dict(ck=1, n="Can people pay bills here? Then keep payment centre. If it's only the company's office, use office=financial.")),
 ("S21", "Salon Elegance", H, "0", 20857, 503, {}),
 ("SK06", "", {"shop": "car_repair"}, "0", 21329, 446, dict(ku=1, ck=1, ph=P+"770 249 3335;"+P+"772 996 8810", n=K + " Hengst is the filter brand on the sign, not the shop's name. Oil and engine symbols; cars were being worked on inside.")),
 ("SK07", "", D, "", 21679, 560, dict(ku=1, ck=1, n=K + " Red tooth sign by the entrance, and another on an upper floor. Which floor?")),
 ("S22", "Aksaray", TB, "0", 22029, 403, dict(ku=1, n="The round logo says Aksaray Hookah.")),
 ("SK08", "", {}, "0", 22564, 417, dict(ku=1, ck=1, n=K + " Arabic script, with a green and blue arrow logo, and a lit pole sign. What do they do?")),
 ("S23", "Jibal Zone", M, "0", 22993, 389, dict(ku=1, ck=1, n="Phone and earphone posters. Papers were taped to the door in October 2026. Still open?")),
 ("S24", "Rossana Beauty", B, "1", 23079, 91, {}),
 ("S25", "Adela", C | {"clothes": "women"}, "0", 23347, 370, dict(ku=1, ck=1, n="OSM already has Adela Boutique, as tags on a building outline (way 1076985003) about 15 m east of here. If you add this point, take the shop tags off that building in iD, so it isn't there twice.")),
 ("S26", "Miracle Dental Clinic", D, "", 23681, 484, dict(ku=1, ck=1, ph=P+"771 108 7000", n="Board by the stairs. Which floor?")),
 ("S27", "Tania Beauty", B, "", 23757, 491, dict(ku=1, ck=1, ph=P+"751 878 0797", n="Board by the stairs, and a Tania sign high on the building. Which floor?")),
 ("S28", "City Star Bakery & Pastry", {"shop": "bakery"}, "0", 23886, 334, dict(ku=1)),
 ("S29", "FS Commando", {}, "0", 24214, 320, dict(ku=1, ck=1, n="What does it sell? The windows don't show it.")),
 ("S30", "Luxor", {}, "2", 23871, 56, dict(ku=1, ck=1, n="Gold Luxor logo with Kurdish text above the first floor. Which floor, and what do they do?")),
 ("S31", "Evar Balloon", {"shop": "party"}, "0", 24621, 380, {}),
 ("S32", "HC Aali Al-Sahab", O, "1", 24857, 284, dict(ku=1, ck=1, ph=P+"784 483 7374;"+P+"770 263 6436", n="Small Latin line on the sign. Type the Kurdish name too, and check the phone numbers.")),
 ("S33", "Payo", PC, "0", 25007, 377, dict(ck=1, n="Can people pay bills here? Then keep payment centre. If it's only an office, use office=financial.")),
 ("S34", "Khalid Naqshbandi", {"office": "lawyer"}, "2", 25043, 134, dict(ku=1, ph=P+"770 158 5513", n="Name from the ring around the logo.")),
 ("SK09", "", {"amenity": "doctors", "healthcare": "doctor"}, "2", 25548, 103, dict(ku=1, ck=1, n=K + " Dark sign with a round green logo. A doctor?")),
 ("S35", "80's", {}, "0", 25776, 383, dict(ku=1, ck=1, n="Opened after August 2026. Tables and stools inside. Café, restaurant or fast food?")),
 # Harem to Road 37
 ("S36", "Rozh Society", {"office": "ngo"}, "", 35993, 479, dict(ku=1, n="For people with disabilities, says the sign.")),
 ("SK10", "", {"office": "government"}, "", 40943, 456, dict(ku=1, ck=1, n=K + " Government building with flags.")),
 ("SK11", "", TB, "", 41900, 484, dict(ku=1, ck=1, of=-6, ph=P+"774 647 3560;"+P+"751 881 8574", n=K + " Kiosk selling cigarettes and vapes. Magic Bar and Vozol are brands.")),
 ("S37", "", {}, "", 42929, 471, dict(ck=1, of=-6, n="Red kiosk with no sign yet in October 2026. In use?")),
 # Road 37 to 111-36
 ("S38", "Italian Pasta", R | {"cuisine": "italian"}, "0", 46643, 360, dict(node=12201444401)),
 ("S39", "Nemat Ice Cream", {"amenity": "ice_cream"}, "0", 47321, 389, dict(ku=1)),
 ("SK12", "", {}, "", 46964, 239, dict(ku=1, ck=1, n=K + " HB logo on the upstairs windows. What do they do, and on which floor?")),
 # 111-36 to 111-38
 ("S40", "Top Design", {}, "", 49443, 563, dict(ku=1, ck=1, n="Sign by the door left of Rizzoli. Architect, interior designer or something else? Which floor?")),
 ("S41", "Rizzoli", F, "0", 49964, 427, dict(n="The banner says fast food.")),
 ("S42", "MQ Store", M, "0", 50564, 407, dict(n="Mobile accessories.")),
 ("S43", "Bevel", {}, "", 50960, 190, dict(ck=1, pic="1520933063387769", n="Sign with a drop logo on the building's west side, above MQ. Check the spelling, the floor and what they do.")),
 # 111-38 to 111-42
 ("S44", "Finger Chicken", F | {"cuisine": "chicken"}, "", 52507, 364, dict(of=-9, n="The big sign says Finger, the lower one Fingar.")),
 ("S45", "Dolphin Sea", F, "", 53643, 531, dict(ku=1, ck=1, of=-8, n="Food stand under a tent, by the statue. A fixed place, or only sometimes there?")),
 # 111-42 to 111-46
 ("S46", "Gulan Ice Cream", {"amenity": "ice_cream"}, "0", 56957, 420, dict(ku=1)),
 ("SK13", "", {}, "1", 57414, 320, dict(ku=1, ck=1, n=K + " Dark window board above Gulan, with a round logo.")),
 ("S47", "Amsho Travel & Trade", T, "0", 58064, 449, dict(ku=1, node=11842914965)),
 ("S48", "Biolab", O, "", 58357, 577, dict(ku=1, ck=1, n="Which floor, and what do they do? A big blue Kurdish sign next to it, above Amsho, may be theirs too.")),
 ("S49", "", {}, "", 58626, 327, dict(ck=1, n="Blue logo of a woman's head, no name seen. A salon? Leave it out if you don't know it.")),
 ("S50", "Suli Outdoor", {"shop": "outdoor"}, "0", 58750, 423, dict(ku=1, ck=1, n="Outdoor clothes and gear, as the name suggests?")),
 ("S51", "Cow Döner Pizza", F | {"cuisine": "kebab;pizza"}, "0", 59086, 460, dict(ph=P+"53 319 7327")),
 ("S52", "Madonna Salon", H, "1", 59000, 236, {}),
 ("S53", "Royal Hookah Store", TB, "0", 59514, 414, dict(ku=1, ph=P+"774 087 9123")),
 ("S54", "Bakhtyari 8 Ball", PH, "1", 59714, 157, dict(ck=1, n="The 8 is the ball in the logo. Which floor?")),
 ("S55", "Amir Collection", C | {"clothes": "men"}, "0", 59929, 550, dict(ck=1, n="A red notice hung on the door in July 2026. Still open?")),
 ("SK14", "", {"shop": "telecommunication"}, "0", 60243, 493, dict(ku=1, ck=1, n=K + " Fastlink is the network it sells.")),
 ("S56", "Zana Barber", BB, "0", 60486, 486, dict(ku=1, ph=P+"770 148 8496")),
 ("S57", "Shawani Paiz Cafeteria", CA, "1", 60407, 371, dict(ku=1, n="Its name is also on a small window on the ground floor.")),
 ("S58", "Miran", CR, "0", 61471, 379, dict(ku=1, ph=P+"770 158 1970")),
 ("SK15", "", X, "0", 61964, 560, dict(ku=1, ck=1, n=K + " Lit £ and $ signs in the window.")),
 ("S59", "Yara Oven", {"shop": "bakery"}, "0", 62514, 324, dict(ku=1, ck=1, n="Latin name from the orange banner; its first letters are partly hidden. Check it.")),
 ("SK16", "", {"shop": "dairy"}, "0", 63021, 253, dict(ku=1, ck=1, n=K + " Pictures of yoghurt, cheese and eggs. Dairy shop or mini market?")),
 # 111-46 to 111-48
 ("S60", "FlyErbil", A, "0", 64300, 396, dict(ck=1, n="FlyErbil and Star Air share this corner. Are they two offices, or one travel agency?")),
 ("S61", "Star Air", T, "0", 64657, 249, dict(ku=1, ck=1, n="A board by the door lists several airlines, so probably a travel agency. The same office as FlyErbil?")),
 ("SK17", "", {}, "", 64771, 394, dict(ku=1, ck=1, ph=P+"773 751 4000;"+P+"773 751 2000", n=K + " Green sign with a crown.")),
 ("S62", "4Him", C | {"clothes": "men"}, "0", 65036, 391, {}),
 ("S63", "Eyebrow Queen Academy & Tattoo", B | {"beauty": "eyebrow"}, "2", 65107, 153, dict(ck=1, n="Which floor?")),
 ("SK18", "", D, "1", 65343, 389, dict(ku=1, ck=1, n=K + " Tooth logo.")),
 ("SK19", "", {"office": "lawyer"}, "", 65360, 527, dict(ku=1, ck=1, n=K + " Board with scales by the stairs, next to Reza's. Which floor?")),
 ("S64", "Reza Beauty Salon", B, "1", 65586, 377, {}),
 ("SK20", "", {"shop": "fabric"}, "0", 65640, 480, dict(ku=1, ck=1, n=K + " Fabric or ready-made dresses in the window?")),
 ("SK21", "", {"shop": "e-cigarette"}, "0", 65857, 551, dict(ku=1, ck=1, ph=P+"770 002 9393", n=K + " Arabic script with a 3. Oxbar is a vape brand. Vapes or hookah?")),
 ("SK22", "", BB, "0", 65993, 551, dict(ku=1, ck=1, n=K + " Scissors in the logo.")),
 ("S65", "Cloud Travel", T, "0", 66243, 531, dict(ku=1, ph=P+"750 329 6969;"+P+"770 773 7370")),
 # 111-48 to 111-56
 ("SK23", "", E, "0", 67621, 686, dict(ku=1, ck=1, n=K + " Drawings of buildings on the glass, left of Ngin Boutique.")),
 ("S66", "Ngin Boutique", C | {"clothes": "women"}, "0", 68057, 479, {}),
 ("S67", "", T, "0", 68571, 690, dict(ck=1, n="Two banners outside in October 2026, one for Royal Jordanian. No name seen. New travel agency?")),
 ("SK24", "", E, "0", 68807, 414, dict(ku=1, ck=1, n=K + " Green sign with a building logo, and a poster of new flats by the door.")),
 ("S68", "Chivas Prost Shop", {"shop": "alcohol"}, "0", 69886, 540, dict(ku=1, ph=P+"770 155 0147")),
 ("S69", "Antinek Houses", {"shop": "antiques"}, "1", 69900, 357, dict(ku=1, ck=1, n="Spelled like this on the sign. Glass and china in the upstairs window. Antiques?")),
 ("S70", "Mykonos", F | {"cuisine": "pizza;burger"}, "0", 70243, 520, {}),
 ("S71", "Quartz Home", {}, "2", 70864, 131, dict(ck=1, n="Which floor, and what do they sell? Worktops, kitchens?")),
 ("S72", "Beauty by Rozina", B, "1", 70886, 414, {}),
 ("S73", "Princess Fashion", C | {"clothes": "women"}, "0", 70854, 531, dict(ku=1)),
 ("S74", "Traveline", T, "0", 71079, 517, {}),
 ("S75", "BB", {"shop": "cosmetics"}, "0", 71629, 431, dict(n="Cosmetics brands above the door, clothes on racks outside.")),
 ("S76", "Migros Market", {"shop": "convenience"}, "0", 72207, 453, dict(ph=P+"770 599 7333")),
 ("S77", "Diamond", {}, "1", 72243, 329, dict(ku=1, ck=1, n="The last letter on the big sign is broken; the green side sign says Diamond. What do they do?")),
 ("S78", "Hazem Abood", {"shop": "cosmetics"}, "0", 73743, 427, dict(ku=1, ck=1, node=7823877985, dr=["tourism"], n="OSM has this shop tagged as a hostel. Saving here changes it to cosmetics and removes the hostel tag. Right?")),
 ("S79", "Black Ball", PH, "2", 74024, 109, dict(ck=1, n="Snooker and billiards. Which floor?")),
 ("S80", "SHA for Men", C | {"clothes": "men"}, "0", 74164, 520, {}),
 ("S81", "LA Nutrition", {"shop": "nutrition_supplements"}, "0", 74464, 513, {}),
 ("S82", "Organic Juices", CA | {"cuisine": "juice"}, "0", 75293, 491, {}),
 ("S83", "Viewpoint Foundation", {}, "2", 75371, 141, dict(ck=1, n="Posters on the upper windows. Training, or a charity? Which floor?")),
 ("S84", "", B, "1", 75214, 367, dict(ck=1, ku=1, n="Beauty posters on the windows (Master Class), no name read. Type it, or leave it out.")),
 ("S85", "Shadman Fashion", {"shop": "clothes"}, "0", 75971, 469, dict(ku=1, node=13347123301)),
 ("S86", "Eat & Go", F | {"cuisine": "falafel;burger"}, "0", 76700, 464, {}),
 ("S87", "Amina Salon", H, "", 76950, 171, dict(ck=1, n="Curly writing on both sides of the building. Check the name (Amina, Anita?) and the floor.")),
 ("S88", "Kazhan Academy", {"amenity": "training"}, "", 77050, 571, dict(ku=1, ck=1, n="Small letters by the door, big K logo on the front. Check the name, the floor and what they teach.")),
 ("S89", "Ai Zone", M, "0", 77300, 393, dict(n="It moved here from the north side between July and October 2026.")),
 ("S90", "Salon Sam Baghdadi", H, "0", 78214, 393, {}),
 ("S91", "USA Barber", BB, "0", 78700, 436, {}),
 ("S92", "Prince Car Rental", CR, "0", 79200, 414, dict(ku=1, ph=P+"770 187 1110")),
 # 111-56 to 111-60
 ("S93", "Wsha Phone", M, "0", 80457, 571, dict(ku=1, ph=P+"770 481 7000;"+P+"770 152 8756")),
 ("S94", "Shyaw", O, "1", 80507, 200, dict(ku=1, ck=1, n="Red sign with ice cream tubs. A company office upstairs, or only an advert?")),
 ("S95", "iOne", M, "0", 81543, 414, dict(ku=1, two=1, n="A second iOne: the other is on the north side.")),
 ("S96", "Salon Gold", H, "1", 81543, 57, dict(ku=1)),
 ("SK25", "", D, "1", 82200, 81, dict(ku=1, ck=1, ph=P+"771 680 6667", n=K + " Tooth logo, next to Salon Gold.")),
 ("SK26", "", C | {"clothes": "women"}, "0", 82200, 474, dict(ku=1, ck=1, n=K + " Arabic script, with a drawing of a woman in a long red coat.")),
 ("SK27", "", {"amenity": "pharmacy", "healthcare": "pharmacy"}, "0", 82614, 446, dict(ku=1, ck=1, n=K + " Pharmacy with a purple cross.")),
 ("SK28", "", {"amenity": "doctors", "healthcare": "doctor"}, "1", 83071, 410, dict(ku=1, ck=1, n=K + " Long grey sign next to the pharmacy with three names. One practice, or three?")),
 # west of 111-60
 ("S97", "Relooking", B, "1", 84414, 120, dict(ku=1, ck=1, n="Beauty or skin clinic. Which floors?")),
 ("S98", "eSpace", {"shop": "electronics"}, "0", 84571, 430, {}),
]
OUT = ["Bakery with its shutters down (between Harem and Road 37)", "The shut shop with a broken S...BRESK sign", "New brick building beside Rizzoli (still being fitted out)", "Closed black kiosk by the statue", "Shops that face the side streets"]
# the picture was later extended to the east: every x above is counted from the old left edge
SHIFT = 5073
STREETS = [(a, x + SHIFT, n) for a, x, n in STREETS]; S = [(k, n, t, l, x + SHIFT, y, o) for k, n, t, l, x, y, o in S]
