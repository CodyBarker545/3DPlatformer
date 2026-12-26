"""Stops a builder from overwriting a scene that something else, usually Godot, saved since the last build.

    from scene_guard import remember, stop_if_edited
    stop_if_edited(SCENE)     before writing; add --replace to go ahead, which keeps a copy in Temp/
    remember(SCENE)           after writing

The fingerprint sits beside the builders as <scene name>.last. Commit it with the scene.
"""
from datetime import datetime
from pathlib import Path
import hashlib
import sys

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent


def fingerprint(scene):
    return hashlib.sha256(scene.read_text(encoding="utf-8").encode()).hexdigest()


def note(scene):
    return TOOLS / f"{scene.stem}.last"


def stop_if_edited(*scenes):
    edited = [s for s in scenes if s.exists()
              and (not note(s).exists() or note(s).read_text().strip() != fingerprint(s))]
    if not edited:
        return
    names = ", ".join(s.name for s in edited)
    if "--replace" not in sys.argv:
        sys.exit(f"STOPPED, nothing written. Not as this script last left it, probably saved in Godot: {names}\n"
                 "Compare first with Tools/compare_scenes.gd, carry real edits into the script, then add --replace.")
    for scene in edited:
        copy = ROOT / f"Temp/{scene.stem}-{datetime.now():%Y%m%d-%H%M%S}.tscn"
        copy.parent.mkdir(exist_ok=True)
        copy.write_bytes(scene.read_bytes())
        print(f"kept the old scene as {copy.relative_to(ROOT)}")


def remember(*scenes):
    for scene in scenes:
        note(scene).write_text(fingerprint(scene) + "\n", newline="\n")
