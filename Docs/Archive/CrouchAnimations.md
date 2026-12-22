# Crouch animation integration

Source clips:

- `SourceAssets/Characters/Ant_Animations_maxio/Crouching Idle.fbx`
- `SourceAssets/Characters/Ant_Animations_maxio/Crouched To Standing.fbx`

The two source FBXs have 99-bone rigs. Their matching Mixamo bone rotations were retargeted in world/rest space onto DreamAnt's existing 58-bone skeleton. A directional alignment correction matches the source's actual limb directions after transferring rotations: using rest-pose rotation deltas alone incorrectly left the arms sticking sideways because the source and target have different arm rest poses. Foot height is anchored to the original skinned model ground. The animation does not add horizontal root travel. The source FBXs and open Blender working scene were not edited.

Two clips were appended to `Game/Assets/Characters/DreamAnt/DreamAnt.glb`:

| Clip | Duration | Use |
| --- | --- | --- |
| CrouchIdle | 2.5 s | Loop while gameplay state is Crouching |
| CrouchToStand | 0.633333 s | Forward to stand; backward to crouch |

`PlayerController.tscn` contains separate CrouchEnter, CrouchIdle and CrouchExit AnimationTree nodes. CrouchEnter uses backward playback of CrouchToStand. CrouchExit uses forward playback. Both transitions stretch the full source clip into a **0.22-second custom timeline**. The controller reads this timeline duration for completion and mirrored-time reversal, with a small tolerance for floating-point end times. CrouchIdle uses an explicit looping timeline.

`PlayerController.cs` selects these animation states independently from gameplay movement. Both Crouching and Sliding gameplay states request the crouch animation, so running into a slide begins crouch entry immediately instead of waiting for slide friction to stop the character. Releasing or pressing Shift midway through the transition mirrors the elapsed time onto the opposite playback direction. The AnimationTree is evaluated at time zero before advancing to the mirrored time, avoiding a pose snap. Jumping and leaving the ground interrupt crouch. Landing retains its existing priority and completes before crouch entry.

The full capsule is unchanged; this is a visual crouch. Ordinary movement tuning, sliding, long jumps and double jumping are preserved. Slide-specific and long-jump-specific animations remain future work.

`Tools/import_crouch_animations.py` records the conversion. It saves the original exported model to `Temp/DreamAnt_before_crouch.glb`, converts through scratch GLBs, then appends only new animation data. Preservation checks compare the original node hierarchy, mesh definitions, skin definitions, material/texture/image definitions and all six prior animation definitions. Original binary data remains an unchanged prefix of the new buffer. Scratch-export mesh/weight changes are never merged into the final model.

Validation:

- Full xUnit suite: **97 passed**, including 12 new crouch animation state cases.
- C# build: **0 warnings, 0 errors**.
- Godot 4.7.2 Mono runtime checks: **CROUCH ANIMATION RUNTIME CHECK PASSED** and **MOVEMENT RUNTIME CHECK PASSED**. They cover backward entry, idle playback, forward exit, both mid-transition reversals, immediate jump interruption, preserved jump velocity, unchanged model transform, downward-bending arms in the crouch pose, and crouch animation starting immediately while sliding with visible hip lowering before the slide stops.
- Rendered standing, crouch-entry, crouch-idle and crouch-exit captures were inspected in `Temp/DreamAnt_*.png`.

Run `res://Tests/CrouchAnimationRuntimeCheck.tscn` for the opt-in runtime check. It exits automatically and does not change the project's main scene.
