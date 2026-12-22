"""Run in background Blender on NewfieFrog_Jump.blend to build a separate ground action file."""
import bpy
import math
from pathlib import Path
from mathutils import Quaternion, Vector

source = Path(bpy.data.filepath)
assert bpy.app.background and source.name == "NewfieFrog_Jump.blend"
exec(bpy.data.texts["pose_tools.py"].as_string())
arm.animation_data.use_nla = False
rest = snapshot("Landing", 8)
sole = {side + part: rot(side + part) for side in ("Left", "Right") for part in ("Foot", "ToeBase")}
start_feet = {side: head(side+"Foot") for side in ("Left", "Right")}
start_knees = {side: head(side+"Leg") - head(side+"UpLeg") for side in start_feet}


def pose(height, lean, gaze, ankle, hand, palm, back):
    """Z up, facing -Y. Keep ankle positions constant through the weight shift."""
    restore(rest)
    for name in ("Hips", "Spine", "Spine1", "Spine2", "Neck", "Head", "LeftShoulder", "RightShoulder"):
        setrot(name, B(name).bone.matrix_local.to_quaternion())
    move("Hips", Vector((0, back, height)) - head("Hips"))
    turn("Hips", X, lean * .5)
    for name in ("Spine", "Spine1", "Spine2"):
        turn(name, X, lean / 6)
    turn("Neck", X, (gaze - lean) * .4)
    turn("Head", X, (gaze - lean) * .6)
    for side, sign in (("Left", 1), ("Right", -1)):
        def mirror(point):
            return Vector((sign * point[0], point[1], point[2]))
        # Start both solves with the same world-space leg roll. A steep hip
        # tilt can otherwise flip one shin when blending between the clips.
        for part in ("UpLeg", "Leg"):
            setrot(side + part, leg_roll[side + part])
        ik(side+"UpLeg", side+"Leg", side+"Foot", mirror(ankle), mirror((1, -.65, .14)))
        for part in ("Foot", "ToeBase"):
            flat = sole[side + part]
            forward = flat @ Y
            yaw = math.atan2(-1, .34 * sign) - math.atan2(forward.y, forward.x)
            setrot(side + part, Quaternion(Z, yaw) @ flat)
        ik(side+"Arm", side+"ForeArm", side+"Hand", mirror(hand), mirror((.85, .6, .32)))
        wrist = B(side+"Hand")
        direction = (wrist.tail - wrist.head).normalized()
        setrot(side+"Hand", direction.rotation_difference(mirror(palm).normalized()) @ rot(side+"Hand"))


def action(name, frames, draw):
    assert not bpy.data.actions.get(name)
    new_action(name)
    _last.clear()
    for i in range(frames * 2 + 1):
        t = i / 2
        draw(t)
        key(t)
    clip = arm.animation_data.action
    clip.use_frame_range = True
    clip.frame_start, clip.frame_end = 0, frames


def crouch(t):
    # Fold into a poised squat. Let the hands finish after the weight drops.
    pose(.325, 51, 4, (.19, .045, .122), (.23, -.19, .22), (.18, -.8, -.55), .065)
    end_feet = {side: head(side+"Foot") for side in start_feet}
    end_sole = {part: rot(part) for part in sole}
    for bone in arm.pose.bones:
        delay = .45 if "Hand" in bone.name or "ForeArm" in bone.name else 0
        weight = curve([(0, 0.), (4 - delay, 1.)], t - delay)
        position, rotation = rest[bone.name]
        bone.location = position.lerp(bone.location, weight)
        bone.rotation_quaternion = rotation.slerp(bone.rotation_quaternion, weight)
    up()
    # Joint-by-joint rotation alone pushes the toes through the floor midway.
    progress = curve([(0, 0.), (4, 1.)], t)
    for side, sign in (("Left", 1), ("Right", -1)):
        target = start_feet[side].lerp(end_feet[side], progress)
        pole = start_knees[side].normalized().lerp(Vector((sign, -.65, .14)), progress)
        ik(side+"UpLeg", side+"Leg", side+"Foot", target, pole)
        for part in (side+"Foot", side+"ToeBase"):
            setrot(part, sole[part].slerp(end_sole[part], progress))


def slide(t):
    dip = .5 - .5 * math.cos(math.tau * t / 12)
    pose(.228 - .009 * dip, 79 + 2 * dip, 9 - 3 * dip, (.233, .065, .122),
         (.19, -.194, .073), (.23, -.72, -.65), .075)


def leg_rotations():
    return {side + part: rot(side + part) for side in start_feet for part in ("UpLeg", "Leg")}


leg_roll = leg_rotations()
action("Frog_Crouch", 4, crouch)
leg_roll = leg_rotations()
action("Frog_Glide", 12, slide)
assert Path(bpy.data.filepath) == source
bpy.ops.wm.save_as_mainfile(filepath=str(source.with_name("NewfieFrog_Ground.blend")), copy=True)
