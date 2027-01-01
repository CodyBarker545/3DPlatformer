"""Where everything in the bay is. Read by draw_bay_plan.py (the map) and build_bay.py (the greybox), so they agree.

Places are in metres as on the map: x to the right, y DOWN, the top is out to sea. Turns are clockwise, in degrees.
The shore is height 0. What it is for: Docs/BayChallenges.md.
"""
import math

START = (-42, 244)  # A gap in the rocks, up on the hill in the south-west corner. The boss zone is in the opposite one.
BEACH = (100, 156.5)
HOUSES_HIGH, UPPER_HIGH, HILL_HIGH, BACK_HIGH = 7, 12, 20, 30  # The lower town, the upper town, the hill, the wood.
WEST, EAST, SOUTH = -90, 318, 335  # Where the level ends.

# Land, from the shore up. Each line runs left to right round the U; the land is below it on the map.
COAST = [(-120, 70), (-60, 64), (-34, 76), (-4, 70), (16, 66), (32, 76), (41, 94), (41, 114), (49, 134), (70, 149), (100, 154), (130, 148), (148, 132), (153, 112), (148, 93), (152, 78), (166, 71), (184, 76), (206, 72), (222, 56), (236, 34), (258, 20), (290, 16), (340, 24)]
CLIFF = [(-120, 82), (-60, 76), (-34, 87), (-4, 78), (14, 75), (26, 84), (31, 100), (30, 122), (40, 145), (64, 162), (100, 168), (136, 162), (159, 143), (164, 118), (158, 96), (160, 84), (170, 79), (188, 86), (212, 82), (230, 66), (244, 44), (262, 31), (292, 27), (340, 35)]
UPPER = [(-120, 168), (-50, 172), (-10, 188), (22, 210), (60, 227), (112, 233), (160, 226), (198, 204), (236, 182), (340, 172)]
HILL = [(-120, 214), (-62, 222), (-24, 240), (10, 262), (60, 276), (130, 280), (190, 264), (240, 238), (340, 216)]
BACK = [(x, y + 38) for x, y in HILL]  # The wooded edge of it all.

ISLAND, ISLAND_SHORE, ISLAND_TOP = (170, 34), 19, 15.5  # Middle, and how far the shore and the grass reach.
TOWER = (173, 31)
BERG, BERG_WIDE, BERG_DEEP = (100, 32), 20, 16.5
ARCH = [(166, 84), (164.5, 71), (164.5, 58), (167, 46)]  # Foot, over the water, over the water, foot.

WHARF = [(53, 92, 30, 8, -14), (68, 81, 9, 22, -14)]                          # x, y, long, wide, turn.
STAGES = [(66, 78, 6, 8, -14, "Red"), (50.7, 95.9, 7, 5, -14, "Teal")]
FLAKE = (142.5, 150.5, 11, 6, -38)

# Things to jump on in the water: x, y and how far it reaches from its middle.
ROCKS = [(95.5, 144.5, 3), (104, 134, 2.6), (120, 118, 3), (133, 110, 3.6), (142, 100, 2.6), (112, 97, 4), (134, 38, 3), (145, 32, 2.6), (136, 62, 3.2), (146, 55, 2.6), (125, 74, 3.2),
         (129, 102, 2.2), (144.5, 113, 2.5), (154, 49, 2.2),
         (91.5, 75, 2.8), (80.5, 73, 2.5), (114, 80, 2.6), (131, 68, 2.2), (103, 76.3, 2)]  # The last five: straight from the wharf to the lighthouse, for the race.
ICE = [(82, 57, 3), (88, 49, 2.6), (124, 34, 3), (103, 58, 3), (74, 43, 2.8), (118, 52, 2.6)]
BOATS = [(80, 96, 15, -20, "Red"), (75, 66, 12, -60, "Blue"), (99, 124.5, 9, 8, "White"), (104, 84, 14, 25, "Teal"), (104, 70, 8, -70, "Yellow"), (60, 108, 7, 60, "Yellow"), (118, 151, 8, 200, "Grey")]
FLOATS = [(87, 106), (92, 115), (104, 114), (112, 106), (124, 95), (56, 119), (66, 122)]
SLABS = [(199.5, 38, 3), (211, 42, 3), (221, 43, 3)]  # What is left of the bridge to the boss.
FLOAT_WIDE, BOAT_BEAM = 1.5, 0.4  # A float's radius; a boat's width as a part of its length.

# Small rises, so that the houses do not all stand level: x, y, wide, deep, height.
KNOLLS = [(14, 111, 9, 8, 9.2), (177, 108, 8, 7, 9.5)]

# Not a row: every group is there for a reason. x, y, along, deep, turn, color, height of the roof's edge.
HOUSES = {
    # Work, shoulder to shoulder on the way to the wharf.
    "Store": (35, 131, 14, 9, 62, "DarkRed", 11.5), "Salt": (25, 110, 6, 5, 98, "Teal", 10.4), "Twine": (22, 119, 6, 5, 74, "Grey", 11.4), "Net": (13, 111, 8, 6, 52, "Yellow", 13.2), "Loft": (29, 146, 7, 6, 40, "Orange", 12),
    # The huddle: homes packed round one yard, doors to the middle. The way over the roofs starts at the house on stilts.
    "Perch": (58, 161, 9, 7, 30, "Teal", 13), "Yellow": (80, 169, 8, 7, 8, "Yellow", 13), "Red": (93, 172, 9, 7, 24, "Red", 14.2), "Blue": (96, 184, 8, 7, 86, "Blue", 14),
    "Plum": (68, 176, 8, 7, 70, "Plum", 12.6), "White": (72, 188, 8, 7, 120, "White", 13), "Small": (86, 187, 6, 6, 0, "Orange", 11.6),
    # Fish-drying families, looking over the flake.
    "FlakePlum": (124, 174, 8, 7, 14, "Plum", 13), "FlakeRed": (135, 178, 7, 6, -30, "Red", 13.6), "FlakeBlue": (134, 167, 7, 6, -16, "Blue", 12.6), "TealEast": (154.2, 166.5, 12, 7, -60, "Teal", 21),
    # The square: the shop and the post office face each other.
    "Shop": (95, 192.6, 11, 7, 6, "Blue", 14), "Post": (127, 218, 9, 7, -10, "Orange", 13),
    # Two tall ones on the street. He kicks off them where a light pole is missing.
    "KickWest": (84.3, 216, 12, 7, 6, "Yellow", 21), "KickPier": (32.9, 167.7, 12, 7, 38, "Plum", 21), "Corner": (157, 204, 12, 7, -22, "Yellow", 14.4),
    # Church and school share one yard.
    "Church": (38, 229, 9, 13, 24, "White", 19.5), "School": (68, 238, 14, 9, 12, "White", 19),
    # The upper town: two knots of homes, with open green between.
    "UpA": (94, 257, 8, 7, -20, "Yellow", 18), "UpB": (106, 254, 8, 7, 16, "Teal", 18.6), "UpC": (103, 266, 8, 7, 70, "Red", 18.4), "UpD": (158, 253, 8, 7, 20, "Plum", 19.2), "UpE": (170, 247, 8, 7, -30, "Blue", 18), "UpF": (171, 258, 7, 7, 60, "Orange", 18.5),
    # The sawmill in the woods, and the one who would not move down.
    "Mill": (231, 309, 14, 9, 0, "DarkRed", 38), "MillShed": (222, 295, 7, 6, 20, "Grey", 35), "Stubborn": (120, 292, 8, 7, 20, "Red", 26.5),
    # Farms, round the hayfield.
    "Barn": (-22, 99, 13, 9, 15, "DarkRed", 15), "WestA": (-6, 134, 8, 7, 10, "White", 13), "WestB": (-28, 128, 9, 7, -20, "Plum", 13.6), "WestC": (-50, 112, 8, 7, 30, "Teal", 13), "WestD": (-46, 146, 8, 7, -12, "Yellow", 12.6),
    # Gardens on the east arm.
    "EastA": (207, 145, 8, 7, 25, "Yellow", 13), "EastB": (224, 163.5, 12, 7, -18, "Red", 21), "EastC": (244, 143.5, 8, 7, 60, "Teal", 13),
    # Boarded up: the company bought them out. More of them the nearer he gets to its building site.
    "Shack": (177, 90, 5, 4, 24, "Yellow", 10.5), "Shed": (176, 108, 8, 6, 112, "Grey", 13), "EmptyA": (210, 109, 8, 7, 18, "Grey", 12.6), "EmptyB": (227, 122, 8, 6, -34, "Grey", 12), "EmptyC": (242, 109, 8, 7, 48, "Grey", 13), "EmptyD": (221, 99, 7, 6, -12, "Grey", 12)}
SQUARE = (112, 207, 8.5)  # The town square, over the street.
LANES = {"Entry": [(-16, 224), (1, 207)], "Down": [(14, 195.5), (22, 188)], "Main": [(22, 188), (42, 192), (64, 202), (90, 207), (120, 206), (148, 198), (172, 184)],
         "West": [(22, 188), (20, 156), (14, 134), (0, 118), (-6, 104)], "Wharf": [(20, 97), (8, 97), (-6, 104)], "Roofs": [(34, 158), (20, 156)], "Beach": [(103, 181.5), (104, 204)], "Sheds": [(164, 151.5), (184, 158)],
         "East": [(172, 184), (186, 162), (196, 146), (214, 124), (230, 104), (246, 86)], "Arch": [(186, 162), (182, 138), (170, 120), (167.5, 108), (163.5, 96.5)], "Gardens": [(214, 124), (227, 151), (234, 154), (243, 166), (241, 174)],
         "Church": [(22, 188), (21, 201)], "High": [(112, 214), (112, 225)], "UpEast": [(172, 184), (178, 200)],
         "Upper": [(21, 216), (22, 234), (34, 245), (52, 250), (74, 250), (112, 242), (150, 243), (180, 233), (185, 216), (212, 206), (246, 191)], "Mill": [(180, 233), (198, 243)], "Caplin": [(-1, 89), (-2, 100)], "MillYard": [(207, 266), (222, 262), (236, 254)], "MillWoods": [(240, 284), (240, 293)]}
FIELD = (-2, 95, 12, 7)  # Hay.
CELLARS = [(196, 98, 20), (138, 254, 200)]  # Root cellars: x, y, turn.
STILTS = ("Store", "Perch")  # Stand on the beach, over the edge of the cliff.
# The light poles over the main street, to swing along from west to east without touching the ground: x, y, height of the hook.
# After the ones in KICKS one is missing: tongue to the tall house there, and kick off it to the next.
# From the white house on the left, down to the main street, over the square, up past the flakes and to the teal house on the right.
LIGHTS = [(4.5, 148.5, 15.5), (15, 163, 16.5), (35.4, 185.9, 15.5), (52.5, 187.3, 17), (65.1, 202.9, 15.5), (100.5, 208.1, 15.5), (120.5, 205.7, 17), (131.3, 193, 16), (152, 188.1, 15.5),
          (171.5, 160.8, 15.5), (189, 158.5, 17), (207.8, 160.5, 15.5), (232, 150.5, 15.5)]  # Placed by the developer in Godot, 31 December 2026.
POST_LEFT = (4, 8)  # These have their post on the other side.
KICKS = {2: "KickPier", 5: "KickWest", 9: "TealEast", 12: "EastB"}  # After which pole, off which house.
STONES = [(-54, 238, 7.5, 31), (-42, 257, 7.5, 29), (-45, 230, 5, 27), (-29, 250, 6, 28)]  # Round the start: x, y, wide, height.
# The company's broken building site, where the boss will be: middle and reach of its floor, and the fence round it.
BOSS = (276, 58, 23)
SITE = [(250, 80), (249, 62), (262, 38), (288, 33), (308, 42), (310, 72), (292, 90), (266, 92)]
CRANES = [(252, 72, -28, 34), (304, 46, 205, 38)]  # x, y, turn, length of the arm.
# Lights out, on the same floor. All measured from the middle of BOSS: right, down.
SMASH = [(15, 17.5, "Crate"), (45, 15.5, "TableHard"), (75, 17.5, "Tub"), (105, 18.5, "Crate"), (135, 15.5, "Table"), (165, 18.5, "Tub"), (195, 19, "Crate"), (225, 15.5, "TableHard"), (255, 17.5, "Tub"), (285, 18.5, "Crate"), (315, 15.5, "Table"), (345, 17.5, "Tub")]  # Bearing from the bottom of the map, how far out.
LIGHTS_OUT = [((-22, 2), (-14, 20), 5, 4), ((0, -14), (0, 14), 4, 4.5), ((6, -18), (20, -4), 5, 4), ((4, 18), (20, 6), 5, 4), ((-18, -8), (-4, -18), 5, 4), ((15, -14.5), (28, -14.5), 3.5, 3)]  # From, to, seconds, radius.
GUARDS = [(-10, 21), (18, 14), (22, -6), (-20, -12), (2, -21)]
SITE_RINGS = [(-5, 5), (5, -5)]  # Over the middle, from one high table to the next.
OFFICE = (299, 36, 7, 6)  # x, y, wide, deep. The door is at the bottom.
SCRAP = [(255, 88, 12, 4, 20), (297, 84, 14, 5, -35), (303, 62, 9, 6, 15), (284, 32, 13, 4, 8)]

# Slopes: name, low end, height, high end, height.
RAMPS = [("EntryHill", (-16, 224), 12, (-36, 239), 20), ("EntryTown", (14, 195.5), 7, (1, 207), 12),
         ("Middle", (103, 163), 0, (103, 181.5), 7), ("ToRoofs", (49, 147), 0, (34, 158), 7), ("ToSheds", (150, 141), 0, (164, 151.5), 7), ("ToArch", (157, 113), 0, (163.5, 96.5), 7), ("FromWharf", (36.5, 103.5), 0, (20, 97), 7),
         ("HighStreet", (112, 225), 7, (112, 240), 12), ("ChurchLane", (21, 201), 7, (21, 216), 12), ("EastLane", (178, 200), 7, (185, 216), 12), ("PartyLane", (241, 174), 7, (246, 191), 12),
         ("ToHill", (74, 262), 12, (71, 286), 20), ("ToMill", (198, 243), 12, (207, 266), 20), ("ToWoods", (236, 254), 20, (240, 284), 30), ("FromFarm", (4, 73), 0, (-1, 89), 7), ("FromBridge", (234, 50), 0, (252, 50), 7)]

# The slide in the ice cave inside the iceberg. Each piece: gap in metres and drop before it, has walls, then stretches of
# length, degrees to turn (right is +) and drop for each metre. Between pieces he jumps; the long gap has a ring over it.
SLIDE = [(0, 0, True, [(26, 0, 0.32), (42, 90, 0.18), (42, -90, 0.18), (190, 450, 0.18), (18, 0, 0.12)]),
         (10, 2.5, True, [(26, 0, 0.2)]),
         (0, 0, False, [(36, 60, 0.16), (62, -110, 0.16), (32, 50, 0.16), (24, 0, 0.12)]),
         (22, 3, True, [(40, 0, 0.16), (60, -180, 0.16), (14, 0, 0.16), (60, 180, 0.16), (44, 0, 0.22), (10, 0, 0.02)])]
# The ant's way: from the farm round the whole U by land to the lighthouse.
# From the end of the wharf back to the beach in D4, round the U on the sand and up to the sea arch, faster than long jumps by land. Only the straight line over the water beats him.
RACE = [(67, 88.5, 0.07), (50, 91.2, 0.06), (42, 94, 0.06), (36.5, 103.5, 0), (36.5, 111, 0), (38, 120, 0), (45, 133, 0), (56, 146.5, 0), (74, 155, 0), (100, 159.5, 0), (118, 158.5, 0), (132, 152, 0), (141.7, 143.3, 0), (152, 131, 0), (157, 113, 0), (163.5, 96.5, 7),
        (166, 84, 7), (164.5, 71, 10.5), (164.5, 58, 10.5), (167, 46, 7), (161, 37, 7)]
RACE_SECONDS = 17.4  # 17 m/s, just over the frog's best with long jumps, so following never works. Driven: 16.1 over the water with plain jumps, 17.9 after him with nothing but long jumps.
# Lost mitts: x, y, height over the ground.
MITTS = [(-60, 250, 1), (120, 292, 8.4), (158, 263, 1), (207, 145, 8), (118, 52, 1.8)]
# Coin dash: stretches of x, y and the height he stands at. A dash of the tour; "hop" ones have a coin on each stop and one between.
DASH_PAD = (22, 180)
DASH = [("church and upper town", "run", [(22, 190, 7), (21, 201, 7), (21, 216, 12), (22, 234, 12), (34, 245, 12), (52, 250, 12), (74, 250, 12), (112, 242, 12)]),
        ("to the party green", "run", [(112, 242, 12), (150, 243, 12), (180, 233, 12), (200, 212, 12), (212, 206, 12), (247, 194, 12)]),
        ("down through the gardens", "run", [(247, 194, 12), (246, 191, 12), (241, 174, 7), (243, 166, 7), (234, 154, 7), (227, 151, 7), (214, 124, 7), (219, 115, 7), (234, 101, 7)]),
        ("past the building site and over the arch", "run", [(234, 101, 7), (230, 90, 7), (218, 89.5, 7), (190, 95, 7), (184, 97, 7), (170, 95, 7), (166, 84, 7), (164.5, 71, 10.5), (164.5, 58, 10.5), (167, 46, 7), (160, 41.5, 7)]),
        ("across the water", "hop", [(157, 47), (154, 49), (146, 55), (136, 62), (131, 68), (125, 74), (114, 80), (104, 84), (112, 97), (112, 106), (104, 114), (99, 124.5), (92, 115), (87, 106), (80, 96), (73, 91)]),
        ("wharf to the farm", "run", [(69, 87.5, 0), (60, 88.8, 0), (50, 91.2, 0), (42, 94, 0), (36.5, 103.5, 0), (20, 97, 7), (8, 97, 7), (-6, 104, 7), (0, 118, 7), (14, 134, 7), (20, 154, 7), (34, 159, 7), (48, 168, 7)]),
        ("over the roofs to the square", "roof", [(55.3, 165.7, 10), (58, 161, 13.8), (69.5, 166.5, 17), (80, 169, 13.8), (93, 172, 15), (96, 184, 14.8), (104, 197, 7), (111, 206, 7)])]

# Stop, thief! Where the gull sits: the roof of which house. It laughs, and can be snatched at, on the ones in THIEF_ENDS.
THIEF = ["Perch", "Yellow", "Red", "Blue", "Small", "White", "Plum", "Perch"]
THIEF_ENDS = [2, 5, 7]
# Hook the big one: the raft's way, and how far to each side it may drift there. Clear of everything by that much.
COD = [(76.0, 79.0, 1.6), (83.4, 83.6, 2.8), (90.0, 88.3, 2.3), (95.3, 94.9, 3.9), (100.7, 101.5, 4.5), (106.1, 108.0, 1.7), (110.5, 114.5, 1.7), (114.0, 122.2, 1.7), (121.6, 125.0, 1.6), (127.1, 118.7, 1.6), (124.6, 110.8, 2.0), (121.7, 103.3, 2.2), (119.0, 95.3, 1.1),
       (119.4, 87.1, 2.6), (119.5, 78.6, 1.0), (118.3, 70.7, 1.0), (123.0, 63.9, 2.9), (128.2, 57.2, 3.8), (133.6, 50.3, 4.2), (138.9, 43.6, 1.2), (140.5, 35.9, 0.5), (139.1, 28.5, 0.5), (143.2, 21.2, 3.7), (148.5, 14.4, 4.5), (155.2, 9.6, 4.5), (163.0, 7.3, 4.5),
       (171.3, 7.7, 3.6), (179.3, 10.6, 2.8), (186.5, 15.5, 2.7), (191.5, 21.7, 2.7), (194.2, 29.3, 1.9), (193.2, 38.2, 1.1), (191.5, 46.1, 2.0), (186.1, 52.8, 2.6), (179.4, 57.8, 2.9), (172.9, 62.5, 1.8), (164.6, 63.3, 1.8), (156.8, 65.2, 1.8), (152.0, 72.0, 2.2)]
COD_BUOYS = [(3.5, 1.5), (17.5, -1.5), (23.5, 1.5), (25, -1.5), (27.5, 1), (33.5, -1)]  # At which point of COD, and how far to the right of the way.
COD_LOGS = [6, 12, 20, 29, 32, 36]
# The sawmill in the woods. Out to the right over stumps and a belt, across, and back to the left over the saws: the lever is above the start.
# The animal's belt lies between the two ways, so he sees it all along. Heights are the real ones; the woods are at 30.
SAW = (240, 296)
SAW_BACK, SAW_BELT = 322, 308  # How far down the map the way back and the animal's belt lie.
STUMPS = [(248, 296, 31.8), (256.5, 298.5, 33.4), (265, 294.5, 35)]
# The caplin beach, the small cove left of the wharf: from where to where the waves come in (x on the map), the buddy, and his board.
CAPLIN = (-50, -7)
CAPLIN_BUDDY, CAPLIN_BOARD = (-28, 83.5), (-24.3, 84.3)
STAR = (164.5, 64.5, 6.4)  # The way into the secret level, hanging under the arch: only the tongue gets there.
STAR_ROCK = (161.5, 69.2, 1.6)

# Squeezeboxes: number, x, y on the map, name. What each is: Docs/BayChallenges.md.
# The challenges, numbered from the easy ones near the start to the boss: name, place on the map.
GOALS = [(i + 1, *goal) for i, goal in enumerate([
    (-4, 143, "Light the street"), (52, 230, "School bell"), (*CAPLIN_BUDDY, "Caplin roll"), (*RACE[0][:2], "Race to the lighthouse"), (22, 180, "Coin dash"),
    (78, 179, "Stop, thief!"), (76, 79, "Hook the big one"), (98, 32, "Iceberg climb and slide"), (*TOWER, "Lighthouse"), (*SAW, "Sawmill"),
    (*STAR[:2], "Secret level"), (None, None, "Five lost things"), (None, None, "All the coins"), (*OFFICE[:2], "Lights out"), (*BOSS[:2], "The boss")])]

WATER = {  # Over the water, from the edge of one shore to the edge of another.
    "wharf to iceberg": [(65.3, 70.3), (75, 66), (82, 57), (88, 49), (92, 45)],
    "iceberg to lighthouse": [(119, 32), (124, 34), (134, 38), (145, 32), (152, 34)],
    "beach to iceberg": [(98, 154), (95.5, 144.5), (104, 134), (99, 124.5), (104, 114), (112, 106), (112, 97), (104, 84), (104, 70), (103, 58), (101, 47.5)],
    "wharf to the middle": [(73, 91), (80, 96), (87, 106), (92, 115), (99, 124.5)],
    "middle to the right beach": [(112, 97), (124, 95), (129, 102), (133, 110), (144.5, 113), (153, 112)],
    "lighthouse to the boss": [(188.5, 36), (199.5, 38), (211, 42), (221, 43), (229, 45)],
    "middle to the lighthouse": [(104, 84), (114, 80), (125, 74), (131, 68), (136, 62), (146, 55), (154, 49), (157, 47)],
    "wharf to the lighthouse": [(71.2, 75), (80.5, 73), (91.5, 75), (103, 76.3), (114, 80), (125, 74), (131, 68), (136, 62), (146, 55), (154, 49), (157, 47)],  # The race.
}
GRID = 34  # Metres to a square of the map: A to L from the left, 1 to 10 from the top.


def square(x, y):
    """The name of the map's square a place is in, such as J9."""
    return "ABCDEFGHIJKL"[int((x - WEST) // GRID)] + str(int(y // GRID) + 1)


WIDEST = 8.5  # Jump and dash, "Normal" to "Hard" in Docs/LevelCheatSheet.md.


def reach(place, toward):
    """How far the thing at a place goes on in the direction of another place. Shores are given by their edge already."""
    for x, y, r in ROCKS + ICE + SLABS:
        if (x, y) == place:
            return r
    for x, y, long, turn, _ in BOATS:
        if (x, y) == place:
            off = math.atan2(toward[1] - y, toward[0] - x) - math.radians(turn)
            return min(long / 2 / max(abs(math.cos(off)), 1e-6), long * BOAT_BEAM / 2 / max(abs(math.sin(off)), 1e-6))
    return FLOAT_WIDE if place in FLOATS else 0


def gaps(stops):
    return [round(math.dist(a, b) - reach(a, b) - reach(b, a), 1) for a, b in zip(stops, stops[1:])]


def curve(points, cuts=4):
    """The points of a soft line through these, as the map draws it."""
    out = []
    for i in range(len(points) - 1):
        a, b, c, d = points[max(i - 1, 0)], points[i], points[i + 1], points[min(i + 2, len(points) - 1)]
        for k in range(cuts):
            t = k / cuts
            out.append(tuple(0.5 * (2 * b[n] + (c[n] - a[n]) * t + (2 * a[n] - 5 * b[n] + 4 * c[n] - d[n]) * t * t + (3 * b[n] - a[n] - 3 * c[n] + d[n]) * t ** 3) for n in (0, 1)))
    return out + [points[-1]]


if __name__ == "__main__":
    for name, stops in WATER.items():
        print(f"{name}: {gaps(stops)}", "" if max(gaps(stops)) <= WIDEST else "TOO WIDE")
