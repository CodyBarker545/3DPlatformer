"""Write the painted material of every wharf prop and deck, and point the models' .import files at them.

    python Tools/paint_wharf_props.py      Then import: Godot --headless --path Game --import

Close Godot first, or reload the project after. An open editor holds the old materials and can save them back over these, which
once dropped the baked shade from eleven props. Game/Tests/PaintedMaterialsCheck.gd looks for that.

This is where the colors live. For a prop each pair is (color found in its Meshy picture, paint it becomes), 0-255."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "Game"
OUT = ROOT / "Assets/Materials"
WOOD, TIN, WET = "HandMask", "TinMask", "WetMask"  # HandMask is cut from the painted board sheet.
PICTURES = ["FishBox"]  # Fully painted: <name>_Hand.png, made by SourceAssets/Props/Wharf/scripts/paint_fishbox.py.
WORN = {"BigShed": 0.12, "LobsterPot": 0.45, "Pulley": 0.45, "RopeCoil": 0.4, "TealShed": 0.3, "LongShed": 0.3}  # Thin parts bake as all edge, so rub them less.
KEEP = {"Boat": 0.0, "Tub": 0.3, "Buoy": 0.35, "Boot": 0.5}  # How much of the model's own detail shows. The rest use 0.7.
EDGES = {"Boot": (150, 178, 172), "Tub": (206, 224, 228), "Buoy": (226, 214, 196), "MooringPost": (170, 164, 172), "Anchor": (168, 160, 166)}
AS_IS = ["Boat"]  # No baked shade or model detail: the developer likes it as it is.
RUST, BARE = (150, 82, 56), (150, 118, 104)
PROPS = {
    "Boat": (WOOD, dict(metres=4, grain_along_x="true", under_amount=0.3, groove_at=0.016), BARE,
             [((150, 45, 55), (158, 44, 36)), ((95, 22, 34), (112, 30, 36)), ((205, 190, 155), (214, 198, 160)),
              ((165, 145, 120), (168, 148, 126)), ((110, 90, 78), (112, 90, 88)), ((55, 32, 34), (58, 38, 50))]),
    "Boot": (WET, dict(metres=3, under_amount=0.2), (92, 116, 118),
             [((38, 52, 56), (52, 78, 82)), ((66, 88, 92), (84, 116, 116)), ((22, 30, 34), (34, 48, 60)),
              ((126, 62, 50), (164, 70, 48)), ((90, 46, 40), (120, 50, 44)), ((150, 85, 68), (186, 96, 66))]),
    "Tub": (WET, dict(metres=7, under_amount=0.45, shine=0.6, groove_at=0.004), RUST,
            [((74, 94, 112), (136, 170, 184)), ((60, 78, 96), (110, 144, 164)), ((90, 110, 126), (160, 190, 198)),
             ((46, 62, 78), (86, 114, 138)), ((104, 124, 138), (176, 202, 206)), ((34, 46, 60), (62, 84, 110))]),
    "FishBox": (WOOD, dict(metres=3, under_amount=0.35), BARE,
                [((90, 78, 66), (112, 92, 86)), ((70, 58, 48), (84, 68, 70)), ((62, 108, 100), (74, 134, 128)),
                 ((48, 82, 78), (54, 102, 104)), ((150, 125, 92), (176, 144, 108)), ((116, 100, 82), (138, 114, 98))]),
    "LobsterPot": (WOOD, dict(metres=3, under_amount=0.3), BARE,
                   [((90, 80, 62), (120, 98, 82)), ((62, 54, 44), (82, 66, 66)), ((126, 116, 90), (158, 136, 102)),
                    ((104, 108, 84), (112, 122, 98)), ((82, 100, 92), (80, 124, 118)), ((150, 138, 108), (186, 164, 124))]),
    "Buoy": (WET, dict(metres=4, under_amount=0.2, shine=0.7), RUST,
             [((180, 66, 66), (182, 50, 40)), ((150, 48, 52), (142, 36, 38)), ((214, 190, 146), (178, 204, 212)),
              ((184, 156, 112), (142, 172, 188)), ((128, 100, 62), (138, 106, 72)), ((112, 108, 122), (104, 104, 126))]),
    "MooringPost": (TIN, dict(metres=2.5, under_amount=0.5), RUST,
                    [((94, 72, 66), (92, 84, 100)), ((116, 100, 104), (124, 120, 136)), ((122, 98, 56), (176, 142, 88)),
                     ((92, 72, 42), (128, 98, 66)), ((124, 66, 36), (160, 88, 56)), ((66, 50, 50), (66, 58, 76))]),
    "Anchor": (TIN, dict(metres=3, under_amount=0.6, groove_at=0.01), RUST,
               [((72, 58, 60), (82, 78, 98)), ((92, 84, 92), (110, 110, 130)), ((108, 54, 34), (158, 84, 54)),
                ((58, 44, 46), (62, 56, 76)), ((112, 108, 122), (136, 138, 154)), ((84, 48, 40), (118, 68, 56))]),
    "Pulley": (WOOD, dict(metres=2.5, under_amount=0.35), BARE,
               [((142, 100, 62), (156, 112, 78)), ((108, 74, 46), (116, 82, 66)), ((168, 128, 82), (190, 150, 102)),
                ((116, 112, 130), (118, 122, 144)), ((84, 80, 98), (84, 84, 108)), ((130, 104, 60), (170, 136, 84))]),
    "RopeCoil": (WOOD, dict(metres=2.5, under_amount=0.1, groove_at=0.03), BARE,
                 [((150, 122, 78), (184, 148, 92)), ((120, 94, 58), (148, 112, 74)), ((180, 150, 102), (214, 180, 122)),
                  ((90, 68, 42), (108, 78, 62)), ((200, 174, 126), (230, 202, 148)), ((66, 48, 32), (74, 54, 56))]),
    "Cod": (WOOD, dict(metres=6, under_amount=0.3, groove_at=0.012), BARE,
            [((214, 196, 156), (222, 206, 168)), ((160, 134, 96), (170, 142, 108)), ((106, 76, 46), (118, 86, 70)),
             ((44, 108, 98), (66, 126, 118)), ((68, 46, 30), (72, 54, 60)), ((60, 82, 74), (62, 92, 96))]),
    "BigShed": (WOOD, dict(metres=5, roof_above=18, under_amount=0.4, groove_at=0.012), BARE,
                [((172, 72, 72), (142, 42, 36)), ((204, 190, 164), (216, 202, 172)), ((98, 84, 66), (106, 88, 88)),
                 ((58, 46, 38), (66, 54, 64)), ((98, 124, 148), (104, 134, 144)), ((122, 72, 50), (158, 88, 58))]),
    "TealShed": (WOOD, dict(metres=5, clapboard=0.7, under_amount=0.5), BARE,
                 [((40, 110, 108), (74, 128, 124)), ((30, 80, 82), (54, 96, 102)), ((90, 74, 56), (106, 88, 88)),
                  ((190, 178, 160), (206, 196, 172)), ((62, 48, 36), (70, 58, 68)), ((116, 98, 78), (134, 112, 102))]),
    "LongShed": (WOOD, dict(metres=5, clapboard=0.7, under_amount=0.4), BARE,
                 [((112, 100, 84), (130, 114, 110)), ((172, 162, 146), (184, 174, 158)), ((44, 56, 82), (84, 104, 114)),
                  ((78, 66, 54), (90, 76, 82)), ((60, 66, 74), (74, 80, 98)), ((140, 126, 108), (156, 140, 126))]),
}
# Rooms are bare timber, whatever color the model's picture is in there.
name, values, under, pairs = "BigShed", *PROPS["BigShed"][1:]
INDOORS = {"BigShedInside": (name, {k: v for k, v in values.items() if k != "roof_above"} | {"groove_at": 0.0005}, under, [(k, (104, 86, 90) if i in (0, 5) else (90, 74, 82) if i in (3, 4) else v) for i, (k, v) in enumerate(pairs)]),
           "BigShedLegs": (name, {k: v for k, v in values.items() if k != "roof_above"} | {"metres": 6, "shine": 0.6, "under_amount": 0.15}, under, [(k, [(118, 138, 150), (150, 172, 180), (126, 146, 158), (84, 100, 122), (138, 160, 170), (108, 126, 142)][i]) for i, (k, v) in enumerate(pairs)])}
DECKS = {
    "PaintedPlanks": (WOOD, dict(board_width=1.15, board_length=11, wet=0.45), (118, 104, 104), (100, 90, 98), (138, 118, 108), (160, 134, 116)),
    "PaintedPiling": (WOOD, dict(board_width=0.7, board_length=9, metres=5, upright="true", gap=0.025), (92, 80, 90), (78, 68, 82), (108, 92, 94), (132, 108, 100)),
    "PaintedSlick": (WET, dict(board_width=2.4, board_length=9, metres=5, nail=0.06, nail_step=0.9, under_amount=0.55, wet=0.6, shine=0.75), (138, 172, 188), (122, 156, 178), (156, 188, 198), RUST),
}

# Lids, shelves, planks and the hoist: the deck's own painted boards, a little lighter and warmer.
# Written out in full, because Godot writes every value into the file when it saves one.
LID = dict(bright=0.225, tint="Vector3(1.14, 0.97, 0.80)", board_width=1.3, board_length=8, gap=0.018, nail=0.035, punch=1.35, rub=0.8, shade_ends=0.55)
LIDS = {"PaintedWarmPlanks": LID | {"in_world": "true"}, "PaintedMoving": LID | {"in_world": "false"}}


def color(c, alpha=True):
    return ", ".join(f"{v / 255:.3f}" for v in c) + (", 1" if alpha else "")


def write(name, shader, pictures, values, ink):
    # Whole numbers must be written as 5.0: Godot drops a 5 given to a decimal value when it saves the file.
    values = {k: float(v) if isinstance(v, int) else v for k, v in values.items()}
    old = OUT / f"{name}.tres"
    uid = re.search(r' uid="uid://\w+"', old.read_text(encoding="utf-8").split("]")[0]) if old.exists() else None
    text = f'[gd_resource type="ShaderMaterial" format=3{uid.group(0) if uid else ""}]\n\n[ext_resource type="Shader" path="res://Assets/Materials/{shader}.gdshader" id="1"]\n'
    text += "".join(f'[ext_resource type="Texture2D" path="{p}" id="t_{k}"]\n' for k, p in pictures.items())
    text += '[ext_resource type="Material" path="res://Assets/Materials/InkScenery.tres" id="ink"]\n' if ink else ""
    text += "\n[resource]\n" + ('next_pass = ExtResource("ink")\n' if ink else "") + 'shader = ExtResource("1")\n'
    text += "".join(f'shader_parameter/{k} = ExtResource("t_{k}")\n' for k in pictures) + "".join(f"shader_parameter/{k} = {v}\n" for k, v in values.items())
    (OUT / f"{name}.tres").write_text(text, encoding="utf-8", newline="\n")


for name, (mask, values, under, pairs) in PROPS.items():
    arrays = {k: "PackedColorArray(" + ", ".join(color(p[i]) for p in pairs) + ")" for i, k in enumerate(("keys", "paints"))}
    # No outline on netting, rope and thin iron: it would fill them in black.
    if name in PICTURES:
        write(f"{name}Painted", "PaintedPicture", {"picture": f"res://Assets/Props/Wharf/{name}_Hand.png"}, {}, True)
        continue
    more = {"keep": KEEP.get(name, 0.7), "worn_amount": WORN.get(name, 0.75)} | ({"worn": f"Color({color(EDGES[name])})"} if name in EDGES else {})
    write(f"{name}Painted", "PaintedModel", {"parts": f"res://Assets/Props/Wharf/{name}_{name}_Color.png", "mask": f"res://Assets/Materials/{mask}.png"}
          | ({} if name in AS_IS else {"shade": f"res://Assets/Props/Wharf/{name}_Shade.png"}),
          arrays | {"under": f"Color({color(under)})"} | values | more, name not in ("LobsterPot", "RopeCoil"))
    path = ROOT / f"Assets/Props/Wharf/{name}.glb.import"
    text = path.read_text(encoding="utf-8")
    if name == "BigShed":  # Two materials, so its .import file is set by hand.
        continue
    if f"{name}Painted.tres" not in text:
        assert "_subresources={}" in text, name
        path.write_text(text.replace("_subresources={}", '_subresources={"materials": {"%s": {"use_external/enabled": true, "use_external/path": "res://Assets/Materials/%sPainted.tres"}}}' % (name, name)),
                        encoding="utf-8", newline="\n")
for name, (model, values, under, pairs) in INDOORS.items():
    arrays = {k: "PackedColorArray(" + ", ".join(color(p[i]) for p in pairs) + ")" for i, k in enumerate(("keys", "paints"))}
    write(f"{name}Painted", "PaintedModel", {"parts": f"res://Assets/Props/Wharf/{model}_{model}_Color.png", "mask": f"res://Assets/Materials/{WET if 'shine' in values else WOOD}.png",
                                             "shade": f"res://Assets/Props/Wharf/{model}_Shade.png"},
          arrays | {"under": f"Color({color(under)})", "worn_amount": 0.12} | values, False)
for name, (mask, values, a, b, c, under) in DECKS.items():
    write(name, "PaintedDeck", {"mask": f"res://Assets/Materials/{mask}.png"},
          {k: f"Color({color(v)})" for k, v in zip(("color_a", "color_b", "color_c", "under"), (a, b, c, under))} | values, False)
# Built from staves in Blender by SourceAssets/Props/Wharf/scripts/build_barrel.py, and colored there.
write("BarrelPainted", "PaintedPlank", {"boards": "res://Assets/Materials/WharfBoards.png"}, dict(wet=0.0, calm=0.05, fade_from=900.0, fade_to=1000.0), True)
for name, values in LIDS.items():
    write(name, "PaintedLid", {"boards": "res://Assets/Materials/WharfBoards.png"}, values, False)
print("painted", len(PROPS), "props and", len(DECKS), "decks")
