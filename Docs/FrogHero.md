# Frog hero integration

## Original player and rollback

The prototype runs `Game/Scenes/Levels/test_level.tscn`, which instances `Game/Scenes/Player/PlayerController.tscn`. The player started as a `CharacterBody3D` with a capsule, a hidden debug mesh, a camera pivot and spring arm, a separate `VisualRoot/DreamAnt` GLB instance, a sibling `AnimationTree`, the antenna attack, and a ground shadow.

`PlayerMovement.cs` computes velocity and the gameplay state. `PlayerController.cs` turns the visual root, applies movement and collision, and feeds locomotion blend and jump, fall, landing, and crouch states into the animation tree. The ant model held its own skeleton and AnimationPlayer. The antenna attack read the ant skeleton by path. The prototype overrode the ant transform inside its player instance.

The Git branch `checkpoint/pre-frog-hero` marks the original commit. `checkpoint/pre-frog-hero-working-tree` captures the original tracked working files, including the local level, movement, and attack edits present before the replacement. The original ant GLB, source assets, and import settings remain in the project.

## Source, rig and scale

The source is `SourceAssets/Characters/Frog/Model/Meshy_AI_n64_frog_platformer_hero_20261121_animated_mixamo_All_animation.glb`. The editable version is `SourceAssets/Characters/Frog/Model/FrogHero.blend`. The runtime GLB and imported texture are under `Game/Assets/Characters/Frog`.

Blender inspection found a single skinned mesh with 2,800 vertices, 2,553 triangles, one UV set, one material with a packed texture, and a 32-bone Mixamo armature. All vertices had deform weights. The repairs removed thigh and hip influence from the cuffs, corrected weight spill into the thighs, and attached palm weights to the animated wrist bones. The existing rest geometry and bone hierarchy were preserved. Blender timeline sampling found finite joint poses and unit bone scale across the 25 exported takes.

The grounded mesh is 1.20 m tall in its rest pose and 1.50 m tall at the player scene’s 1.25 visual scale. The ant was about 1.80 m tall in its player scene. The existing collision capsule has radius 0.40 m and total height 1.80 m, with its center 0.90 m above the player origin. The frog faces the controller’s local +Z direction. The camera retains its 70° field of view and 5.0 m spring length. Its collision mask is 0 in the existing camera setup.

## Animation mapping

| Player state | Frog source and treatment |
| --- | --- |
| Idle | `Jig`, with a loop closure and in-place hips. Both hands move. |
| Running | `Running`, with alternating foot contacts, a closed loop, and playback speed driven by the locomotion blend. |
| Jump Start | The compression and launch section of `Jump`. |
| Jump Rise | The airborne hold section of `jump_in_air`. |
| Falling | `fall_in_air`, with translation removed and torso and head yaw limited. Head yaw in the gameplay take stays within about 12° of forward. |
| Landing | The compression and recovery section of `Jumping_Down`. |
| Crouch and slide | The source jump’s compression segment plays into a held pose and reverses on release. |
| Long jump and double jump | The corresponding takeoff and airborne states use the same frog clips. |

The additional source actions remain in the export. The Blender file retains the original takes for edited actions. The mouth marker `VisualRoot/MouthAttachment/TongueOrigin` follows the frog’s head bone.

## Changed Godot files

- `Game/Scenes/Player/PlayerController.tscn` contains the frog instance, animation graph configuration, and mouth marker.
- `Game/Scenes/Levels/test_level.tscn` inherits the frog transform from the player scene.
- `Game/Scripts/Player/PlayerController.cs` resolves the AnimationPlayer from the graph, sets running cadence, and advances from takeoff on completion.
- The movement and crouch runtime checks resolve the current rig and exercise the frog configuration.

## Verification

The C# project builds with zero warnings and errors. Godot checks exercised repeated idle loops, both hands moving, four running directions and reversals, run cadence, stationary and moving jump and landing, double jump, falling, crouch, slide, long jump, camera follow, texture loading, and mouth attachment. Rendered frames in the prototype were reviewed for silhouette, textures, ground contact, and visibility. The broader playground traversal suite reports the same six route failures and identical positions in the original ant build and the frog build.
