"""Where everything in the bay is. Read by draw_bay_plan.py (the map) and build_bay.py (the greybox), so they agree.

Places are in metres as on the map: x to the right, y DOWN, the top is out to sea. Turns are clockwise, in degrees.
The shore is height 0. What it is for: Docs/VillageLevel.md.
"""
import math

START = (100, 156.5)
HOUSES_HIGH, UPPER_HIGH, HILL_HIGH, BACK_HIGH = 7, 12, 20, 30  # The lower town, the upper town, the hill, the wood.
WEST, EAST, SOUTH = -42, 242, 278  # Where the level ends.

# Land, from the shore up. Each line runs left to right round the U; the land is below it on the map.
COAST = [(-62, 62), (-34, 76), (-4, 70), (16, 66), (32, 76), (41, 94), (41, 114), (49, 134), (70, 149), (100, 154), (130, 148), (148, 132), (153, 112), (148, 93), (152, 78), (166, 71), (184, 74), (204, 66), (232, 78), (262, 68)]
CLIFF = [(-62, 73), (-34, 87), (-4, 78), (14, 75), (26, 84), (31, 100), (30, 122), (40, 145), (64, 162), (100, 168), (136, 162), (159, 143), (164, 118), (158, 96), (160, 84), (170, 79), (186, 82), (204, 75), (232, 89), (262, 80)]
UPPER = [(-62, 148), (-10, 158), (14, 176), (40, 196), (70, 206), (100, 209), (132, 205), (162, 190), (184, 168), (212, 152), (262, 144)]
HILL = [(-62, 192), (-14, 206), (20, 226), (60, 240), (100, 244), (142, 239), (180, 224), (214, 202), (262, 188)]
BACK = [(x, y + 18) for x, y in HILL]  # The wooded edge of it all.

ISLAND, ISLAND_SHORE, ISLAND_TOP = (170, 34), 19, 15.5  # Middle, and how far the shore and the grass reach.
TOWER = (173, 31)
BERG, BERG_WIDE, BERG_DEEP = (100, 32), 20, 16.5
ARCH = [(166, 84), (164.5, 71), (164.5, 58), (167, 46)]  # Foot, over the water, over the water, foot.

WHARF = [(53, 92, 30, 8, -14), (68, 81, 9, 22, -14)]                          # x, y, long, wide, turn.
STAGES = [(66, 78, 6, 8, -14, "Red"), (50, 93, 7, 5, -14, "Teal")]
FLAKE = (142.5, 150.5, 11, 6, -38)

# Things to jump on in the water: x, y and how far it reaches from its middle.
ROCKS = [(95.5, 144.5, 3), (104, 134, 2.6), (120, 118, 3), (133, 110, 3.6), (142, 100, 2.6), (112, 97, 4), (134, 38, 3), (145, 32, 2.6), (136, 62, 3.2), (146, 55, 2.6), (125, 74, 3.2),
         (129, 102, 2.2), (144.5, 113, 2.5), (154, 49, 2.2)]
ICE = [(82, 57, 3), (88, 49, 2.6), (124, 34, 3), (103, 58, 3), (74, 43, 2.8), (118, 52, 2.6)]
BOATS = [(80, 96, 15, -20, "Red"), (75, 66, 12, -60, "Blue"), (99, 124.5, 9, 8, "White"), (104, 84, 14, 25, "Teal"), (104, 70, 8, -70, "Yellow"), (60, 108, 7, 60, "Yellow"), (118, 151, 8, 200, "Grey")]
FLOATS = [(87, 106), (92, 115), (104, 114), (92, 76), (112, 106), (124, 95), (56, 119), (66, 122), (114, 80), (131, 68)]
FLOAT_WIDE, BOAT_BEAM = 1.5, 0.4  # A float's radius; a boat's width as a part of its length.

# Small rises, so that the houses do not all stand level: x, y, wide, deep, height.
KNOLLS = [(119.5, 174, 12, 7.8, 9), (14, 111, 9, 8, 9.2), (177, 108, 8, 7, 9.5)]

# Not a row: every group is there for a reason. x, y, along, deep, turn, color, height of the roof's edge.
HOUSES = {
    # Work, crowded round the way to the wharf.
    "Store": (35, 131, 14, 9, 62, "DarkRed", 11.5), "Salt": (25, 110, 6, 5, 98, "Teal", 10.4), "Twine": (21.5, 119, 5, 5, 70, "Grey", 11.4), "Net": (13.5, 111.5, 8, 6, 52, "Yellow", 13.2),
    # One on stilts over the beach, to see the boats come in. The rooftop run starts here.
    "Perch": (58, 161, 9, 7, 30, "Teal", 13),
    # Homes huddled round the lane up from the beach.
    "Yellow": (80, 171, 7, 7, -12, "Yellow", 13), "Red": (92, 174.5, 10, 8, 28, "Red", 14.2), "Plum": (112, 174.5, 9, 7, -38, "Plum", 15.2), "Blue": (123.5, 175.5, 7, 6, 12, "Blue", 14),
    # Two that dry fish, corner to corner over the flake.
    "Orange": (137, 170, 9, 7, -25, "Orange", 13.4), "TealEast": (146, 162, 8, 7, -50, "Teal", 14.6),
    # The square: the shop and the post office look at each other over the street.
    "Shop": (86, 201.5, 11, 6.5, 3, "Blue", 14), "Post": (121, 200.5, 9, 6.5, -6, "Orange", 13),
    # Farms on the west arm, round the hayfield.
    "Smithy": (12, 146, 8, 7, 50, "Grey", 12), "WestA": (-4, 134, 8, 7, 10, "White", 13), "WestB": (-24, 122, 9, 7, -20, "Plum", 13.6), "Barn": (-22, 99, 13, 9, 15, "DarkRed", 15),
    # The upper town: school and homes strung along the upper lane, out of the wind.
    "School": (58, 223, 14, 9, 8, "White", 19), "UpA": (82, 220, 8, 7, -18, "Yellow", 18), "UpB": (94, 233, 9, 7, 30, "Teal", 18.6), "UpC": (120, 220, 8, 7, 14, "Red", 18.4),
    "UpD": (136, 228, 9, 7, -25, "Plum", 19.2), "UpE": (176, 207, 8, 7, -40, "Blue", 18), "UpF": (200, 184, 9, 7, -20, "Orange", 18.5), "UpG": (222, 170, 8, 7, 20, "Grey", 17.5),
    # Gardens and goats on the east arm.
    "EastA": (194, 126, 8, 7, -15, "Yellow", 13), "EastB": (210, 138, 9, 7, 25, "Teal", 13.4), "EastC": (220, 108, 8, 7, -35, "Red", 14),
    # The one who would not move down, alone on the hill.
    "Stubborn": (110, 253, 8, 7, 20, "Red", 26.5),
    # Left empty: two grey sheds, and a shack that keeps to itself by the arch.
    "Shed1": (169, 131, 8, 6, 62, "Grey", 11), "Shed2": (176.5, 108, 8, 6, 112, "Grey", 13), "Shack": (177, 90, 5, 4, 24, "Yellow", 10.5),
    "Church": (8, 206, 9, 13, 15, "White", 19.5)}
SQUARE = (103, 190.5, 8)  # The town square, over the street.
LANES = {"Main": [(30, 168), (37, 174), (52, 184), (70, 191), (124, 191), (141, 186), (158, 174), (163, 176)], "West": [(30, 168), (25, 152), (14, 134), (0, 118), (-8, 108)], "Wharf": [(20, 97), (3, 112)],
         "East": [(158, 174), (164, 152), (181, 142), (186, 118), (164, 97)], "Gardens": [(181, 142), (203, 128), (212, 122)],
         "Upper": [(20, 191), (30, 205), (52, 213), (78, 212), (103, 214.5), (128, 212), (150, 212), (176, 188), (206, 172)]}
FIELD = (-2, 97, 13, 8)  # Hay.
CELLARS = [(202, 96, 20), (146, 217, 200)]  # Root cellars: x, y, turn.
STILTS = ("Store", "Perch")  # Stand on the beach, over the edge of the cliff.
# The light poles over the main street, to swing along from west to east without touching the ground: x, y, height of the hook.
# 19 m apart: he has to hold forward to reach the next. 14 works with nothing held, 22 is about the most (Docs/LevelCheatSheet.md).
LIGHTS = [(34.0, 170.0, 15.5), (48.7, 182.1, 16), (66.3, 189.6, 15.5), (85.2, 192.2, 16.3), (104.3, 192.7, 15.5), (123.3, 190.6, 16.3), (141.4, 184.8, 15.5)]

# Slopes: name, low end, height, high end, height.
RAMPS = [("Middle", (103, 163), 0, (103, 181.5), 7), ("ToRoofs", (49, 147), 0, (34, 158), 7), ("ToSheds", (150, 141), 0, (164, 151.5), 7), ("ToArch", (157, 113), 0, (163.5, 96.5), 7),
         ("FromWharf", (36.5, 103.5), 0, (20, 97), 7), ("HighStreet", (103, 200), 7, (103, 214), 12), ("ChurchLane", (31, 180), 7, (20, 191), 12), ("EastLane", (163, 176), 7, (176, 187), 12),
         ("ToHill", (70, 232), 12, (60, 249), 20), ("ToHillEast", (152, 224), 12, (164, 242), 20)]

# Ideas for squeezeboxes: number, x, y on the map, name. Not picked yet; what each is: Docs/VillageLevel.md.
GOALS = [(1, 118, 191, "Light the street"), (2, 80, 170, "Rooftop run"), (3, 12, 197, "Ring the church bell"), (4, 38, 218, "Robot gang"), (5, 60, 222, "School's out"), (6, -22, 99, "Up the barn"),
         (8, 212, 122, "Return to sender"), (9, 112, 159, "Race to the lighthouse"), (10, 70, 85, "Big enemy on the wharf"), (11, 62, 119, "Floaters"), (12, 104, 84, "Catch the boats"),
         (13, 104, 27, "Iceberg climb"), (14, 90, 38, "Slide inside the iceberg"), (15, *TOWER, "Light the lighthouse"), (16, 160, 45, "Long way down"), (17, 164, 65, "Secret door to space"), (18, None, None, "Five lost things"), (19, None, None, "All the coins")]

# The slide in the ice cave inside the iceberg. Each piece: gap in metres and drop before it, has walls, then stretches of
# length, degrees to turn (right is +) and drop for each metre. Between pieces he jumps; the long gap has a ring over it.
SLIDE = [(0, 0, True, [(26, 0, 0.32), (42, 90, 0.18), (42, -90, 0.18), (190, 450, 0.18), (18, 0, 0.12)]),
         (10, 2.5, True, [(26, 0, 0.2)]),
         (0, 0, False, [(36, 60, 0.16), (62, -110, 0.16), (32, 50, 0.16), (24, 0, 0.12)]),
         (22, 3, True, [(40, 0, 0.16), (60, -180, 0.16), (14, 0, 0.16), (60, 180, 0.16), (44, 0, 0.22), (10, 0, 0.02)])]
# The rival's way from the beach to the lighthouse.
RACE = [(112, 158.5, 0), (130, 154, 0), (147, 140, 0), (155, 118, 0), (157, 113, 0), (163.5, 96.5, 7), (166, 84, 7), (164.5, 71, 10.5), (164.5, 58, 10.5), (167, 46, 7), (160, 41, 7), (157, 32, 7), (160.5, 23.5, 7)]
RACE_SECONDS = 24  # The driven frog needs 18 by land.
# Lost mitts: x, y, height over the ground.
MITTS = [(-35, 97, 1), (11, 194, 7.5), (146, 222, 1), (220, 108, 9.6), (118, 52, 1.8)]

WATER = {  # Over the water, from the edge of one shore to the edge of another.
    "wharf to iceberg": [(65.3, 70.3), (75, 66), (82, 57), (88, 49), (92, 45)],
    "iceberg to lighthouse": [(119, 32), (124, 34), (134, 38), (145, 32), (152, 34)],
    "beach to iceberg": [(98, 154), (95.5, 144.5), (104, 134), (99, 124.5), (104, 114), (112, 106), (112, 97), (104, 84), (104, 70), (103, 58), (101, 47.5)],
    "wharf to the middle": [(73, 91), (80, 96), (87, 106), (92, 115), (99, 124.5)],
    "middle to the right beach": [(112, 97), (124, 95), (129, 102), (133, 110), (144.5, 113), (153, 112)],
    "middle to the lighthouse": [(104, 84), (114, 80), (125, 74), (131, 68), (136, 62), (146, 55), (154, 49), (157, 47)],
}
WIDEST = 8.5  # Jump and dash, "Normal" to "Hard" in Docs/LevelCheatSheet.md.


def reach(place, toward):
    """How far the thing at a place goes on in the direction of another place. Shores are given by their edge already."""
    for x, y, r in ROCKS + ICE:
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
