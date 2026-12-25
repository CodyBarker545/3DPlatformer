"""Build the greybox practice level for tongue swinging, Game/Scenes/Levels/SwingYard.tscn.

    python Tools/build_swing_yard.py             build it
    python Tools/build_swing_yard.py --replace   also when Godot saved it since; keeps a copy in Temp/

This script owns the scene and overwrites it, so make layout changes here. It uses the pieces of build_challenges.py.
Game/Tests/SwingYardCheck.gd drives the real frog through it. One idea per section, each from its own checkpoint, and
the pit floor is just below everything: a miss puts him back in a moment. He heads north (-z).

Sizes come from the reach table in Docs/Movement.md (Game/Tests/SwingBench.gd prints it): a swing from a standing
jump lands 13 to 17 m past the edge, a running one 15 to 19 m. A long jump gets 10.4 m, or 12 m with every trick.
A hook sits 5 to 6 m past the edge and 7 m over the deck, and the next one in a row 10 m on.
"""
from datetime import datetime
import json
import sys

import build_challenges as basis
from build_challenges import ROOT, box, checkpoint, goal, group, nodes, robots, sign, slab, slick_block, vec

SCENE = ROOT / "Game/Scenes/Levels/SwingYard.tscn"
LAST = ROOT / "Tools/build_swing_yard.last"
FALL = -2
WIDE = (-6, 6)


def hook(name, y, z, x=0):
    nodes.append(f'[node name="{name}" parent="Hooks" instance=ExtResource("hook")]\nposition = {vec((x, y, z))}\n')
    # A beam to hang from, so it does not float.
    box(f"Beams/{name}", (x - 0.2, x + 0.2), (y + 1.3, y + 1.7), (z - 0.2, z + 0.2), "Concrete", collide=False)
    box(f"Beams/{name}Bar", (-8, 8), (y + 1.7, y + 2.1), (z - 0.2, z + 0.2), "Concrete", collide=False)
    for side in (-8, 8):
        box(f"Beams/{name}Post{'W' if side < 0 else 'E'}", (side - 0.25, side + 0.25), (-3, y + 2.1), (z - 0.25, z + 0.25),
            "Concrete", collide=False)


def yard():
    group("Decks", "Hooks", "Beams", "Signs")
    slab("Decks/Pit", (-40, 40), (-190, 20), -3, "Concrete", 1)

    # 1. One hook over flat ground: nothing to fall off.
    slab("Decks/Ground", WIDE, (-24, 6), 0, thick=3)
    checkpoint("Start", (0, 0, 2))
    hook("One", 6.5, -8)
    sign("Signs/One", (4, 2.2, -3), "Shoot the pink ring. Space lets go.")

    # 2. A gap no jump crosses.
    checkpoint("Gap", (0, 0, -18))
    hook("Two", 7, -29.5)
    sign("Signs/Two", (4, 2.2, -23), "Let go on the way up")
    slab("Decks/Landing", WIDE, (-52, -38), 0, thick=3)

    # 3. Four in a row.
    checkpoint("Row", (0, 0, -46))
    for i in range(4):
        hook(f"Row{i + 1}", 7, -58 - 10 * i)
    sign("Signs/Row", (4, 2.2, -51), "Let go, look up, shoot the next")
    slab("Decks/RowEnd", WIDE, (-111, -97), 0, thick=3)

    # 4. Up to a higher ledge. Its face is slick, so the swing is the way.
    checkpoint("Ledge", (0, 0, -105))
    hook("Up", 8, -116.5)
    sign("Signs/Up", (4, 2.2, -110), "Higher: let go later")
    slick_block("Decks/High", WIDE, (-3, 3.5), (-137, -122), "s")

    # 5. Fly off and shoot a robot.
    checkpoint("Robot", (0, 3.5, -131))
    hook("Last", 10.5, -142.5)
    sign("Signs/Robot", (4, 5.7, -136), "Swing, let go, shoot the robot")
    robots("Robots", "lookout", [(0, 6, -154)], delay=2.0, facing=0)
    goal((-6, 6), (-172, -160), 3.5)


def main():
    known = json.loads(LAST.read_text()) if LAST.exists() else ""
    if SCENE.exists() and known != basis.fingerprint(SCENE):
        if "--replace" not in sys.argv:
            sys.exit("STOPPED, nothing written. SwingYard.tscn was saved by something else since the last build. "
                     "Carry real edits into this script, then add --replace.")
        copy = ROOT / f"Temp/SwingYard-{datetime.now():%Y%m%d-%H%M%S}.tscn"
        copy.parent.mkdir(exist_ok=True)
        copy.write_bytes(SCENE.read_bytes())
        print(f"kept the old scene as {copy.relative_to(ROOT)}")
    group("Checkpoints", "Motes", "Goal")
    yard()
    text = basis.scene("SwingYard", "SWING YARD", 0, FALL, "0.4, 0.46, 0.42")
    anchor = '[sub_resource type="Environment"'
    text = text.replace(anchor, '[ext_resource type="PackedScene" path="res://Scenes/Interactables/SwingHook.tscn" '
                        'id="hook"]\n\n' + anchor, 1)
    text = text.replace("WASD: run | Space: jump / wall kick | Click / E: tongue",
                        "Aim at a ring and click once: he swings. Space: let go\nWASD: run | Space: jump / wall kick | Click / E: tongue")
    text = text.replace("offset_top = 95.0", "offset_top = 122.0").replace("offset_top = 121.0", "offset_top = 148.0")
    SCENE.write_text(text, encoding="utf-8", newline="\n")
    LAST.write_text(json.dumps(basis.fingerprint(SCENE)) + "\n", newline="\n")
    print(f"wrote {SCENE.relative_to(ROOT)} ({len(nodes)} nodes)")


if __name__ == "__main__":
    main()
