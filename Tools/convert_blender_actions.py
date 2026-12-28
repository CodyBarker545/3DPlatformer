"""Bring frog actions authored in Blender into ActionAnimations.tres and FaceAnimations.tres.

    python Tools/convert_blender_actions.py
    python Tools/convert_blender_actions.py --ground
    python Tools/convert_blender_actions.py --swing
    python Tools/convert_blender_actions.py --ledge

Edit the actions listed in CLIPS in MeshyNewfie/NewfieFrog.blend, save the file, then run this.
It reads the saved file in a background Blender, so an open Blender session is not touched.
To add a clip, add it to CLIPS. REFERENCE is a clip that is also in FrogNewfie.glb: the two must
match, which proves the bone names, axes and scale.

Blender is found through the BLENDER environment variable, then PATH, then DEFAULT_BLENDER.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "SourceAssets" / "Characters" / "Frog" / "Model" / "MeshyNewfie"
SOURCE = MODELS / "NewfieFrog.blend"
GROUND_SOURCE = MODELS / "NewfieFrog_Ground.blend"
GROUND_CLIPS = {"Frog_Crouch": ("Crouch", False), "Frog_Glide": ("Slide", True)}
# The swing, his struggle on it, its catch, the leap off it, and the ways he fights a pull. MeshyNewfie/scripts/swing_clips.py rebuilds it.
SWING_SOURCE = MODELS / "NewfieFrog_Swing.blend"
SWING_CLIPS = {"Swing_Behind": ("Swing_Behind", True), "Swing_Under": ("Swing_Under", True),
               "Swing_Ahead": ("Swing_Ahead", True), "Swing_Catch": ("Swing_Catch", False),
               "Swing_Leap": ("Swing_Leap", False)} | {name: (name, True) for name in (
                   "Kick_Behind", "Kick_Under", "Kick_Ahead", "Struggle_Look", "Struggle_Limp", "Struggle_Reach",
                   "Pull_Brake", "Pull_Bolt", "Pull_Tug")}
# The catch, the dangle and the kick up and over. MeshyNewfie/scripts/ledge_clips.py rebuilds it.
LEDGE_SOURCE = MODELS / "NewfieFrog_Ledge.blend"
LEDGE_CLIPS = {"Frog_Ledge_Catch": ("Catch", False), "Frog_Ledge_Hang": ("Hang", True), "Frog_Ledge_Climb": ("Climb", False)}
# Sources that fill a library of their own: file, clips, library.
OWN = {"--ground": (GROUND_SOURCE, GROUND_CLIPS, "GroundAnimations"),
       "--swing": (SWING_SOURCE, SWING_CLIPS, "SwingAnimations"),
       "--ledge": (LEDGE_SOURCE, LEDGE_CLIPS, "LedgeAnimations")}
# A copy of SOURCE plus the jump clips. MeshyNewfie/scripts/jump_clips.py rebuilds it.
JUMP_SOURCE = MODELS / "NewfieFrog_Jump.blend"
# The easy and panicking falls. MeshyNewfie/scripts/fall_clips.py rebuilds it.
FALL_SOURCE = MODELS / "NewfieFrog_Fall.blend"
# The face library. MeshyNewfie/scripts/faces/build.py rebuilds it.
FACE_SOURCE = MODELS / "NewfieFrog_Faces.blend"
SAMPLES = ROOT / "Temp" / "blender_actions.json"
DEFAULT_BLENDER = Path(r"D:\Blender\blender.exe")
SAMPLE_RATE = 60
REFERENCE = "Wall_Slide"
# Face bones belong to the tongue code and the face clips, so body clips leave them alone.
FACE = ("Jaw", "Eye", "Lid", "Brow", "Mouth")
# Blender action: (clip name in Godot, loops)
CLIPS = {
    "Tongue_Shot": ("Tongue_Shot", False),
    "Tongue_Pull": ("Tongue_Pull", True),
    "Wall_Slide_Grip": ("Wall_Slide", True),
    "Ledge_Hang_Sway": ("Ledge_Hang", True),
}
JUMP_CLIPS = {name: (name, False) for name in (
    "Frog_Jump_Start", "Frog_Jump_Rise", "Frog_Falling", "Frog_Landing",
    "Frog_Long_Jump_Start", "Frog_Long_Jump_Rise", "Frog_Long_Falling")} | {"Frog_Slide": ("Frog_Slide", True)}
FALL_CLIPS = {name: (name, True) for name in ("Frog_Fall_Easy", "Frog_Fall_Panic")}


def sample_in_blender():
    """Runs inside Blender. Writes each bone's transform relative to its parent, Y up."""
    import bpy

    own = next((entry for entry in OWN.values() if entry[0] == Path(bpy.data.filepath)), None)
    names = own[1] if own else CLIPS | JUMP_CLIPS | FALL_CLIPS
    clips = sample_actions([*(own[1] if own else CLIPS), REFERENCE])
    faces = {}
    if not own:
        bpy.ops.wm.open_mainfile(filepath=str(JUMP_SOURCE))
        clips |= sample_actions(JUMP_CLIPS)
        bpy.ops.wm.open_mainfile(filepath=str(FALL_SOURCE))
        clips |= sample_actions(FALL_CLIPS)
        bpy.ops.wm.open_mainfile(filepath=str(FACE_SOURCE))
        faces = sample_faces()
    SAMPLES.parent.mkdir(exist_ok=True)
    SAMPLES.write_text(json.dumps({
        "clips": clips, "faces": faces, "reference": REFERENCE,
        "library": own[2] if own else "",
        "names": {action: {"name": name, "loop": loop} for action, (name, loop) in names.items()},
    }), encoding="utf-8")


def sample_faces():
    """Every Face_ action, one key a frame, for the face bones only."""
    import bpy

    scene = bpy.context.scene
    rig = bpy.data.objects["SmartRigArmature"]
    bones = [bone for bone in rig.pose.bones if bone.name.startswith(FACE)]
    faces = {}
    for action in bpy.data.actions:
        if not action.name.startswith("Face_"):
            continue
        rig.animation_data.action = action
        rig.animation_data.action_slot = action.slots[0]
        start, end = (round(frame) for frame in action.frame_range)
        keys = {bone.name: [] for bone in bones}
        for frame in range(start, end + 1):
            scene.frame_set(frame)
            for bone in bones:
                local = bone.parent.matrix.inverted() @ bone.matrix
                q = local.to_quaternion()
                keys[bone.name].append([q.x, q.y, q.z, q.w, *local.translation])
        faces[action.name.removeprefix("Face_")] = {"length": (end - start) / scene.render.fps, "keys": keys}
    return faces


def sample_actions(names):
    import bpy
    from mathutils import Matrix

    scene = bpy.context.scene
    rig = bpy.data.objects["SmartRigArmature"]
    y_up = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    fps = scene.render.fps / scene.render.fps_base
    clips = {}
    for action_name in names:
        action = bpy.data.actions[action_name]
        rig.animation_data.action = action
        rig.animation_data.action_slot = action.slots[0]
        start, end = action.frame_range
        count = max(1, round((end - start) / fps * SAMPLE_RATE))
        bones = [bone for bone in rig.pose.bones if not bone.name.startswith(FACE)]
        rotations = {bone.name: [] for bone in bones}
        hips = []
        for index in range(count + 1):
            frame = start + (end - start) * index / count
            scene.frame_set(int(frame), subframe=frame - int(frame))
            for bone in bones:
                parent = bone.parent.matrix.inverted() if bone.parent else y_up
                local = parent @ bone.matrix
                q = local.to_quaternion()
                rotations[bone.name].append([q.x, q.y, q.z, q.w])
                if bone.name == "mixamorig:Hips":
                    hips.append(list(local.translation))
        clips[action_name] = {"length": (end - start) / fps, "rotations": rotations, "hips": hips}
    return clips


def main():
    from run_checks import GAME, find_godot

    blender = next((str(p) for p in (os.environ.get("BLENDER"), shutil.which("blender"), DEFAULT_BLENDER)
                    if p and Path(p).is_file()), None)
    if blender is None:
        sys.exit("Blender not found. Set the BLENDER environment variable to its exe.")
    SAMPLES.unlink(missing_ok=True)
    source = next((entry[0] for flag, entry in OWN.items() if flag in sys.argv), SOURCE)
    subprocess.run([blender, "--background", str(source), "--python-exit-code", "1", "--python", __file__],
                   check=True, stdout=subprocess.DEVNULL, timeout=300)
    sys.exit(subprocess.run([find_godot(), "--headless", "--path", str(GAME), "--script",
                             "../Tools/save_blender_actions.gd"], timeout=120).returncode)


if __name__ == "__main__":
    if "bpy" in sys.modules:
        sample_in_blender()
    else:
        main()
