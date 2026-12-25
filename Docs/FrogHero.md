# Frog hero integration

## Original player and rollback

The prototype runs `Game/Scenes/Levels/test_level.tscn`, which instances `Game/Scenes/Player/PlayerController.tscn`. The player started as a `CharacterBody3D` with a capsule, a hidden debug mesh, a camera pivot and spring arm, a separate `VisualRoot/DreamAnt` GLB instance, a sibling `AnimationTree`, the antenna attack, and a ground shadow.

`PlayerMovement.cs` computes velocity and the gameplay state. `PlayerController.cs` turns the visual root, applies movement and collision, and feeds locomotion blend and jump, fall, landing, and crouch states into the animation tree. The ant model held its own skeleton and AnimationPlayer. The antenna attack read the ant skeleton by path. The prototype overrode the ant transform inside its player instance.

The Git branch `checkpoint/pre-frog-hero` marks the original commit. `checkpoint/pre-frog-hero-working-tree` captures the original tracked working files, including the local level, movement, and attack edits present before the replacement. The original ant GLB, source assets, and import settings remain in the project.

## Source, rig and scale

The source is `SourceAssets/Characters/Frog/Model/Meshy_AI_n64_frog_platformer_hero_20261121_animated_mixamo_All_animation.glb`. The editable version is `SourceAssets/Characters/Frog/Model/FrogHero.blend`. The runtime GLB and imported texture are under `Game/Assets/Characters/Frog`.

Blender inspection found a single skinned mesh with 2,800 vertices, 2,553 triangles, one UV set, one material with a packed texture, and a 32-bone Mixamo armature. All vertices had deform weights. The repairs removed thigh and hip influence from the cuffs, corrected weight spill into the thighs, and attached palm weights to the animated wrist bones. The existing rest geometry and bone hierarchy were preserved. Blender timeline sampling found finite joint poses and unit bone scale across the 25 exported takes.

The grounded mesh is 1.20 m tall in its rest pose and 1.50 m tall at the player scene’s 1.25 visual scale. The ant was about 1.80 m tall in its player scene. The existing collision capsule has radius 0.40 m and total height 1.80 m, with its center 0.90 m above the player origin. The frog faces the controller’s local +Z direction. The camera retains its 70° field of view and 5.0 m spring length. Its collision mask is 0 in the existing camera setup.

## The Newfoundland frog

In the game since 22 December 2026, as `Game/Assets/Characters/Frog/FrogNewfie.glb`. `PlayerController.tscn` instances it under the old node name, `FrogHero`, because levels, tests and animation paths use that name. The old `FrogHero.glb` is kept but the player no longer uses it. The new file leaves out the covered skin piece.

`SourceAssets/Characters/Frog/Model/MeshyNewfie/NewfieFrog.blend`, 22 December 2026. Body and sweater from Meshy, hat rebuilt from the original mesh. It uses the same 32 bones and rest poses, plus a `Jaw` bone under the head. `NewfieFrog_Jump.blend` and the game file also have finger bones.

| Piece | Triangles | Notes |
| --- | --- | --- |
| `NewfieBody` | 4,711 | Includes the inside of the mouth, as its own material |
| `NewfieUnderSweater` | 833 | Skin the sweater covers. Hide it while the sweater is on, or it pokes through |
| `NewfieSweater` | 7,804 | One joined mesh with folds modelled in. The whole frog is about 16,000, over the 8,000 target |
| `NewfieHat` | 2,100 | Smooth sou'wester with a rolled brim. Separate, follows the head. The back brim has its own bone |
| `NewfieStrap` | 488 | Chin strap: cord, lock and two loose ends. Shares the hat's material and pictures |
| `NewfieEyes` | 920 | Eyeballs and eyelids, own 1024 x 512 texture |

Face bones, all under the head: `Jaw`, `EyeL/R`, `LidTopL/R`, `LidLowL/R`, `BrowL/R`, `MouthL/R`. `HatBack` lifts the back brim off the sweater and is already keyed in the clips that need it. A full blink turns the top lid 84 degrees and the lower lid -32.

Finger bones, six per hand: `HandIndex` (long finger), `HandPinky` (outer) and `HandThumb`, each 1 and 2, named like `mixamorig:LeftHandIndex1`. A positive turn about a bone's own X closes it. Only `Ugly_Stick` uses them; other clips leave the hands open. `fist()` in `build_run_idle.py` works out the curl for a rod of any thickness, so reuse it for the next thing he holds.

Colour, normal and roughness are baked from the detailed sculpts in `NewfieFrog_Posed.blend`: 2048 px for body and sweater, 1024 px for the hat. Rotate `Jaw` about -28° on X to open the mouth. The scripts are in `MeshyNewfie/scripts/`; their paths point at `F:/PlatformerScratch`.

### Wet skin

The hat and sweater use `FrogHatMaterial.tres` and `FrogSweaterMaterial.tres` (calmer yellow and red), linked the same way. `FrogSkinMaterial.tres` with `FrogSkin.gdshader` replaces the body's imported material. The link is in `FrogNewfie.glb.import` (`use_external`), so it survives a new export.

**Edge light.** `EdgeLight.gdshader` lays a thin painted edge of light over skin, sweater and hat. Until 24 December 2026 it painted cream patches on the sweater ([before and after](Images/frog-armpit.jpg)). A raised arm stretches the wool so far that its smooth normals point away from us, and the shader took that for an edge. It now skips any place where the triangle itself still faces us. On the sweater the light is red (`SweaterEdgeTint` on the player), because broad cream edges looked like holes in the wool.

| Technique | What it does here |
| --- | --- |
| Normal map | Bumps, warts and joint wrinkles without extra triangles. Sculpted ridges made 1.45 times deeper |
| Ambient occlusion and cavity | Creases go darker and cooler, crests lighter. This is what gives depth |
| Roughness map | Crests shine, creases stay duller, wetness varies in patches |
| Clearcoat | A smooth film of water over the bumps, with its own sharp highlight |
| Mirrored sky | Two bright streaks and a faint sky, painted by the shader. Our levels have no reflections, and gloss needs something to mirror |
| Backlight | A cheap stand-in for light passing through thin skin. Real subsurface scattering needs the Forward+ renderer; we use Mobile |

- **Tune it** in the material: `film`, `film_roughness`, `sky_strength`, `bump_depth`. The mirrored sky does not dim in the dark, so lower `sky_strength` in a dark zone.
- **Rebuild:** `scripts/skin_detail.py` bakes the detail, then `scripts/skin_maps.py` mixes it with the painted colour. Add `fast` for a quick half-size try.
- Keep the bumps soft and the face calm. Thin lines between bumps look like dry mud or lizard scales.

### Face library

`MeshyNewfie/NewfieFrog_Faces.blend` holds 21 actions named `Face_<Name>`, 24 fps. Each keys all 11 face bones and nothing else, so it plays over any body clip and fully replaces another face. No face action means the resting smirk. "Suits" lists good uses; the pairings in the game are below.

`FaceChoice.cs` picks the face and `FrogFace.cs` plays it over the body clip, from `FaceAnimations.tres`. `python Tools/convert_blender_actions.py` rebuilds that file from the .blend.

| Moment | Face |
| --- | --- |
| Standing; jig | `LookAround`; `BigGrin` |
| 30 s without input | `Yawn`, then `Sleepy`. He stops dancing until he moves. |
| Run, dash, take-off, crouch, slide, tongue shot | `Determined` |
| Rise, somersault | `Wheee` |
| On a hook, by what he is doing | `Whoa` kicking, `Strain` holding on, `Gulp` looking down, `Dizzy` worn out |
| Leap off a hook | `BigGrin`, until a long drop worries him |
| Falling | Resting smirk; `Worried` after 0.6 s; `Panic` (the wide-eyed middle of `Surprised`, looped) once he is half panicked; `BigGrin` from a long jump |
| Landing; skid | `Blink`; `Surprised` |
| Tongue pull; hitting the wall; after a pull | `Whoa`, or `Strain` when he tugs; `Ouch`; `Gulp` |
| Ledge | `Strain` |
| Wall slide | `Worried` |

| Face | Type | Frames | Suits |
| --- | --- | --- | --- |
| `Blink` | one-shot | 8 | Any time; Landing |
| `DoubleBlink` | one-shot | 18 | Idle, reactions |
| `LookAround` | loop | 120 | Idle sway, waiting |
| `SlyGrin` | hold, loops 14 to 62 | 62 | Tongue hit, star found, idle |
| `BigGrin` | hold, loops 14 to 58 | 58 | Long jump, winning, jig |
| `Laugh` | loop | 24 | Jig, winning |
| `Wink` | one-shot | 28 | Tongue hit, checkpoint, idle |
| `Smug` | hold, loops 16 to 78 | 78 | Walking, idle, posing |
| `Determined` | hold, loops 10 to 46 | 46 | Running, dash, take-off, tongue shot |
| `Strain` | loop | 24 | Holding his own tongue, ledge, wall slide (mouth shut) |
| `Whoa` | loop | 12 | Hauled along or hung up by his own tongue: brows up, eyes darting |
| `Surprised` | one-shot | 36 | Skid, near miss, new enemy |
| `Worried` | loop | 22 | Long fall |
| `Wheee` | loop | 16 | Jump rise, long jump, somersault |
| `Ouch` | one-shot | 34 | Hurt, bonk |
| `Dizzy` | loop | 40 | After a bonk or a hard fall |
| `Angry` | hold, loops 13 to 60 | 60 | Taunting an enemy, playful huff |
| `Sad` | loop | 72 | Losing a star, game over |
| `Yawn` | one-shot | 74 | Long idle |
| `Sleepy` | loop | 120 | Long idle after Yawn |
| `Gulp` | one-shot | 30 | After the tongue comes back |

- **Hold:** eases in from neutral, then can loop between the two frames shown. On clips shorter than the ease-in, start at the first of them.
- **Tongue:** `Determined` and `Strain` keep the jaw at 0. During a shot or pull the game must drive `Jaw` itself, after the face is applied.
- **Import:** the face bones a clip leaves still are keyed on purpose. Godot's `animation/remove_immutable_tracks` would drop those tracks, so bring these in as a library that keeps them.
- **Limits seen:** full blink 88 with -36 (84 with -32 leaves a sliver); corners up to 0.035 up, 0.036 down; jaw -28; eyes 24 sideways. Rolling a top lid about Y slants it for sad or angry.
- To change a face, edit `scripts/faces/faces_data.py` and run `build.py` there, then `check.py`. `build.py` overwrites `NewfieFrog_Faces.blend`.

## Animation mapping

The idle, step dance and run are in `RunIdleAnimations.tres`, built by `scripts/build_run_idle.py` and `save_run_idle.gd` beside the frog's Blender files. `IdleAnimations.tres` (the old sway) is no longer used.

| Player state | Frog source and treatment |
| --- | --- |
| Idle | `idle/Idle`: his left foot slaps a beat at 120 a minute while knees, shoulders and head bounce. The right foot stays planted, which leaves room for a prop on that side. 8 s loop. |
| Flourish | `idle/Ugly_Stick` (8 s), then `idle/Step_Dance` (6 s), taking turns. One plays after `FlourishDelay` (8 s) of standing still, and any action cancels it. |
| Ugly stick | `IdleProps` under `FrogHero` holds the stick and its beater. The clip moves them, so hands and props can't drift apart, and `PlayerController` hides them in every other state. The rhythm is `BARS` in `build_run_idle.py`. |
| Running | `idle/Running`: a bounding hop-run, two bounds in 0.8 s, about 0.22 s of air each. The feet match the floor at 10 m/s with pace 1.15; if `MoveSpeed` or the pace changes, edit `GROUND_SPEED` in `build_run_idle.py` and rebuild. |
| Jump Start | `action/Frog_Jump_Start`: deep squat, then a snap to a full stretch with the legs trailing. |
| Jump Rise | `action/Frog_Jump_Rise`: the stretch folds into a knees-out frog tuck at the top. |
| Falling | `action/Frog_Falling`: from the tuck, feet reach down and forward and the arms spread. After about half a second he paddles in `action/Frog_Fall_Easy`. From `PanicFrom` (6 m) to `PanicFull` (18 m) of drop it blends into `action/Frog_Fall_Panic`: arms windmill, legs run. `FallPose.cs` holds the rule; `fall_clips.py` makes both loops. [Picture](Images/frog-fall-panic.jpg) |
| Landing | `action/Frog_Landing`: feet touch, he sinks deep with his hands low, then rises into the first idle pose. On the move only the first knee bend shows, then it blends into the run over `RunningLandingBlend` (0.18 s). |
| Tongue shot | The [recoil](#recoil-of-a-shot) throws his whole body away from the shot, over whatever he is doing, with a little of `action/Tongue_Shot` under it. On a wall or ledge only the clip and the head react. |
| Tongue pull | `swing/Pull_Brake`, `Pull_Bolt` or `Pull_Tug` in turn: whoa, stop! [Pictures and rules](#fighting-his-own-tongue) |
| Swing | `swing/Kick_Behind`, `_Under` and `_Ahead`, mixed by where his legs are, with `Struggle_` loops over them. The calmer `Swing_` loops show through when he is worn out. [Rules](#swing-catch-and-leap), [the fight](#fighting-his-own-tongue) |
| Catch | `swing/Swing_Catch`: a stretched jolt for about 0.07 s as the tongue goes tight. |
| Leap | `swing/Swing_Leap`: Space lets go. Coil, legs snap back, arms wide, held while he shoots up, then a tuck into `Falling`. |
| Wall slide | `action/Wall_Slide`: feet and hands on the wall, one hand slipping and grabbing again. Restarts on contact because the slide lasts only 0.24 s. |
| Ledge hang | `action/Ledge_Hang`: hips swing under fixed hands, feet arrive late, one lazy paddle per 3 s loop. |
| Crouch | `ground/Crouch` folds into a wide, forward-leaning squat over four frames at 24 fps. Hold the last pose and reverse on release. |
| Slide | `ground/Slide` loops low over the crouch. As speed falls from the slide entry threshold to the exit threshold, `SlidePose` and the sweater shape ease back to the held squat. A launch cuts straight to the long jump. |
| Long jump | `action/Frog_Long_Jump_Start`, `_Rise` and `Frog_Long_Falling`: a flat dive with both legs straight behind, then the same tuck and reach. |

To see every clip in motion, run `python Tools/build_animation_viewer.py`.

### Tongue, wall and ledge clips

The four `action/` clips live in `ActionAnimations.tres`. They were posed in Blender, in `SourceAssets/Characters/Frog/Model/MeshyNewfie/NewfieFrog.blend`, as the actions `Tongue_Shot`, `Tongue_Pull`, `Wall_Slide_Grip` and `Ledge_Hang_Sway`. That file is a copy of `FrogHero.blend` and is ignored by Git. After editing an action, save the file and run `python Tools/convert_blender_actions.py`. It also converts the model's old `Wall_Slide` and saves nothing if that does not match `FrogHero.glb`. The `AnimReference` collection holds stand-in wall and ledge blocks for posing.

The wall and ledge clips play in the AnimationTree. The shot and pull are layered on afterwards by `TongueBodyPose`, whose exports hold the timing, lean and stretch; `TonguePose` holds the tested rules. The pull now uses the loops in [Fighting his own tongue](#fighting-his-own-tongue); the old `Tongue_Pull` clip is still in the library, unused. `TongueGrapple` starts each shot from the mouth of the pose *underneath* those two layers, so they cannot change a hit or a pull. The wall and ledge poses do set where a shot starts, as before, so keep the mouth within about 2 cm of where it is now when editing them.

The additional source actions remain in the export. The Blender file retains the original takes for edited actions. The mouth marker `VisualRoot/MouthAttachment/TongueOrigin` follows the frog’s head bone.

### Tongue

`FrogTongue.glb` is a skinned tongue with 22 bones in a row (its old stand-in mouth is discarded on load). `TongueView` (under `TongueGrapple` in the player scene) moves the bones each tick, and `TongueShape` holds the tested rules: a rolled tip leads on the way out, flips and flattens on the target, the strap tightens for the pull, and the tip hooks and lags on the way home. Longer is thinner, down to `StrapMinimumWidth`. The look is tuned in the exports on `TongueView`.

It is drawing only. `TongueGrapple` decides the tip, range, speed and timing, and the last bone sits exactly on the contact while attached. The drawn arc has no collision.

The tongue is hidden until a shot. It grows from the marker `VisualRoot/JawAttachment/TongueRoot` (+Z out of the mouth, +Y up), which is separate from `TongueOrigin`, where shots start. `TongueRoot` rides on the lower jaw. `TongueView` opens the `Jaw` bone after the body pose is finished: `JawOpen` is how far, and the shot overshoots it by about a fifth. The tongue runs from the root to `Lips`, a point between the open lips, and only then bends toward the target. Without that it cuts through the snout on upward shots.

To edit the model, open `SourceAssets/Characters/Frog/Model/FrogTongue.blend` (ignored by Git) and run its `build_tongue.py` text, which rebuilds the tongue and exports the GLB. Keep the bone distances the same as in `TongueShape`.

### Recoil of a shot

![Before and after](Images/frog-recoil.jpg)

Added 24 December 2026, looks only. No clip: `TongueRecoil.cs` holds springs and small steps, and `TongueBodyPose.ApplyRecoil` draws them after the shot origin is read. The kick starts on the tick of the button, is full by the fourth, swings a little past rest and is gone within a second. Arms and legs follow a tick or two late. His back twists the other way each shot.

- **On his feet** he sits back into bent, wide knees and takes two quick steps back, one foot at a time. Two-bone IK keeps his feet where the movement put them. While he runs, his feet stay with the run.
- **In the air** he tips over by about 45 degrees and both legs fly up ahead of him.
- **Direction:** up squashes him, down kicks him up with his heels tucked, level shoves him back, sideways tips and turns him.
- **A catch** ends it in a few ticks and the pull or swing takes over. **A miss** ends in a second, smaller kick as the tongue slaps home. The empty click has none.
- **Crouched or sliding** it shows at about half. On a wall or ledge it is off.

`ShotRecoil` on `TongueBodyPose` is the strength: 0 is exactly the old look, 1 is the default, 1.5 is wild. `TongueRecoilRuntimeCheck` compares path, speed and timing at all three, and covers rapid shots, the return to rest, and ground against air. Leaning him back on a downward shot lays his chin strap on the tongue, so that lean is turned down.

### Swing, catch and leap

![Before and after](Images/frog-swing.jpg)

`TongueBodyPose` layers these over the jump and fall clips, after the shot origin is read, so they change no shot, speed or path. `SwingPose.cs` holds the rules; the tuning is in the exports on `TongueBodyPose`.

- **Legs** are a weight on a spring, driven by `SwingAhead` and `SwingSpeedAhead`. They trail on the way down, pass under him a little late and float up ahead. Past 45 degrees they dangle, so he isn't flat on the far side.
- **Body** hangs in line with the tongue and droops once it passes 40 degrees (`SwingDroop`).
- **Leap** shows for at least `LeapHold`, and starts to tuck when he rises slower than `LeapTuckSpeed`. A hit, dash, wall or ledge ends it.
- **Hat:** `HatFlip` throws the `NewfieHat` mesh back on a hinge at his nape while the tongue is out, so his head and the root of the tongue show from behind. `HatOpen` is how far, limited by `HatMaximumBack`. Any tool that treats the hat as fixed to the head must use the mesh node's transform. It also moves on its own: see [Floppy hat](#floppy-hat).

To rebuild, change the numbers in `MeshyNewfie/scripts/swing_clips.py`, run it with Blender in the background to write `NewfieFrog_Swing.blend`, then run `python Tools/convert_blender_actions.py --swing`, which saves `SwingAnimations.tres`. `SwingPoseRuntimeCheck` covers the legs, joints, leap, hat and reset, and compares the path with the poses on and off.

### Fighting his own tongue

![Before and after](Images/frog-pull.jpg)

He hates being hauled about by the tongue. Added 24 December 2026, looks only. `TongueStruggle.cs` holds the tested rules and `TongueBodyPose` draws them. Legs, body and each arm run on their own clocks, so a long hang does not repeat. The choices are counted, not random: the same play looks the same, and a respawn starts the count again.

- **On a hook** he kicks, then does one other thing, then kicks again: grabs his tongue with both hands or one and slips off, curls up and gulps at the drop, or dangles worn out. He never does the same one twice in a row. Kicks speed up through the fast bottom and where the swing turns back.
- **In a pull** a two-tick yank, then heels out and arms windmilling (`Brake`), running the other way (`Bolt`) or both hands heaving on his tongue (`Tug`). Each pull takes the next one, and past 0.42 s he changes. He leans back, but comes upright when hauled downward, or the tongue would run through his lap. On the floor he skids on his heels or his backside.
- **At a wall** he is squashed flat for a moment and springs back. That fades into the wall slide or ledge as before.
- **Hands** reach the drawn tongue with two-bone IK after the head is aimed. His arms are too short for it, so they grow (`GrabSize`) while they hold.

| To change | Setting on `TongueBodyPose` |
| --- | --- |
| Everything at once, 0 is calm, 1.5 is wilder | `SwingFrenzy`, `PullFrenzy` |
| How far he leans back; how flat he goes on the wall | `PullLeanBack`; `WallSplat` |
| Rubber arms, legs and eyes, 1 is off | `ThrashSize`, `GrabSize`, `EyeBulge` |

The loops are in `swing_clips.py` too. `TonguePoseRuntimeCheck` covers the pulls, `SwingPoseRuntimeCheck` a 20 s hang, and `TongueClearanceRuntimeCheck` keeps body, arms and legs off the tongue.

### Head aim

The body keeps playing its own animation. As the last step of each tick, `TongueBodyPose.AimHead` turns the neck and head so the open mouth points at the tongue's tip, for as long as the tongue is out. He turns his whole body for anything past `HeadMaximumYaw`, except on a ledge, and looks down no further than `HeadMaximumDown` so the tongue clears his belly. This is drawing only and changes no shot. `TongueClearanceRuntimeCheck` fires in 41 directions while falling and 24 while running, plus four from a ledge and three long swings, and fails if the tongue passes through him.

### Floppy hat

![Before and after](Images/frog-hat-motion.jpg)

Added 24 December 2026, looks only. The hat moves like floppy rubber with its own weight, held by the chin strap. `HatFlop.cs` holds the tested rules. It is driven by how his head really moves, not by clips, so any new move shakes the hat too.

- **On his head:** the brim flaps with each step, the hat floats up on its strap as he falls, and slaps down with a squashed crown when he lands. Turns, skids, the dash and the somersault leave it behind.
- **A shot** blows it back a tick late. The strap stops it, it wobbles while the tongue is out, then it slaps back on crooked and he hitches it straight. Each shot differs a little, by count and not by chance.
- **Bending:** `HatBend.cs` adds five blend shapes (four parts of the brim, and the crown) to the hat's mesh when he appears. The outline, edge light, hit flash and shadow bend with it. The GLB is unchanged.
- **At rest** it lies exactly as modelled. Standing, his idle bounce does not stir it; only a big move such as a dance does.
- Speed is measured against the platform that carries him, so a lift does not blow it about.

Settings on `TongueBodyPose`: `HatFloppy` is the strength (0 is the old stiff flip, 1 the default, 1.5 wild), `HatWeight` how hard his moves throw it, `HatWind` how hard the air lifts it, `HatReach` how far the strap lets it go (more than 0.15 stretches the strap past its limit), `HatLean` how far it tips.

`HatRuntimeCheck` covers 15 moves at three strengths: same path and timing, clear of the tongue, strap attached, no jumps, full rest, lifts, teleport, pause and frame rates from 15 to 120. Tools that need the hat's true shape must use `BendHat` as well as the mesh node's transform.

### Swinging sweater

![Before and after](Images/frog-sweater-motion.jpg)

Added 24 December 2026, looks only. The sweater moves like heavy, damp wool: the same events as the hat, but later, slower and lower. `WoolSwing.cs` holds the tested rules, driven by how his hips and arms really move.

- **Hem:** swings out and twists on turns and skids, puffs up in a fall, flares and settles on landing, trails in a pull and whips after a shot. It is about half as strong in a run, where the hat and limbs are already busy.
- **Sleeves:** the slack at the elbow and cuff lags the arms. **Body:** a small squash on landing. The collar never moves.
- **Under the thrown-back hat** the back of the wool stays flatter, most of all on a hook, or it shows through the crown.
- **Bending:** `SweaterBend.cs` adds 16 blend shapes when he appears, after `Hang`, `Slide` and `Wall`, which calm it while they show. The GLB is unchanged, and it works with any material.
- **Lining:** 24 triangles close the inside just above the hem, because his covered skin is left out and a raised hem showed a dark hole.
- **At rest** it hangs exactly as modelled.

Settings on `TongueBodyPose`: `SweaterSwing` is the strength (0 follows only his bones, 1 the default, 1.5 wild), `SweaterWeight` how hard his moves throw it, `SweaterWind` how hard the air blows it.

`SweaterRuntimeCheck` covers 14 moves at three strengths: same path and timing, no jumps, close to his body, no more skin through the wool, full rest, lifts, teleport, pause and frame rates from 15 to 120.

### Hat and chin strap

![Hat before and after](Images/frog-hat.jpg)

Rebuilt 24 December 2026. The outline of the first hat is kept: its corners are the numbers in `hat_shape.py`, smoothed, with panels, folds and a rolled edge added. Colour, normal and roughness are painted from the shape, so no facets are baked in.

`ChinStrap.cs` places the strap each tick, after head, jaw and hat are final. It only draws.

- Each point of the cord is tied to the skin it lies on, so it follows any pose or face without a clip. As `HatAngle` grows, the cord slides to his throat. Both ends stay in the brim.
- The 26 strap bones sit under the head: `Strap00` to `Strap20`, `StrapLock` and `StrapEndL1/L2/R1/R2`. Don't key them. Without the script, as in the animation viewer, the strap stays as modelled on his head, and does not follow the jaw.
- `ChinStrapRuntimeCheck` throws his head and jaw about, plays every face, shoots, swings and leaps. It fails if an end leaves the brim, or the strap crosses the tongue or his mouth.

To rebuild, run from `MeshyNewfie/`, with `--factory-startup` and full paths for the files after `--`:

1. `blender -b NewfieFrog_Jump.blend --python scripts/hat_and_strap.py -- NewfieFrog_Hat.blend PICTURE_FOLDER`
2. `blender -b NewfieFrog_Hat.blend --python scripts/export_game.py -- NewfieFrog_Ground.blend FrogNewfie.glb`
3. Copy the GLB, `FrogHat_Color.png` and the three `Newfie_hat_*.png` (as `FrogNewfie_Newfie_hat_*.png`) into `Game/Assets/Characters/Frog/`.
4. If the shape changed, paste the printed `THROAT`, `EDGES` and `TIPS` numbers into `ChinStrap.cs`.

Export the game file from `NewfieFrog_Hat.blend` from now on. `NewfieFrog_Jump.blend` still has the old hat. The old game files are in `MeshyNewfie/old_hat/`.

### Jump and slide clips

The ground actions live in `MeshyNewfie/NewfieFrog_Ground.blend`. Convert its saved `Frog_Crouch` and `Frog_Glide` actions with `python Tools/convert_blender_actions.py --ground`. To rebuild the poses from scratch, run Blender in background on `NewfieFrog_Jump.blend` with `--python Tools/pose_frog_ground.py`. This replaces the ground copy, including any hand edits. The original slide in the jump file is retained for comparison.

`MeshyNewfie/scripts/jump_clips.py` holds the key poses as numbers and writes `NewfieFrog_Jump.blend`, a copy of `NewfieFrog.blend` with the clips added. Change a pose, run the script, then run `python Tools/convert_blender_actions.py`. The clips keep the old lengths, so jump height, timing and control are unchanged.

### Sweater

The sweater is one welded mesh, built by `sweater_knit.py` as a grid whose ribs run from collar to hem and cuff. A slim raglan seam runs from collar to armpit. The folds are real geometry: creases from each armpit, rings at the elbow, and a gather above the hem. Three shape keys fit it to poses that skinning alone gets wrong: `Hang` (ledge), `Slide`, and `Wall` (wall slide). The game fades each one in.

To rebuild, in `MeshyNewfie/scripts/`, each step working on the file the last one wrote: `sweater_sleeves.py` on `NewfieFrog.blend`, then `sweater_knit.py`, then `jump_clips.py`, then `run_arms.py`, which swings the arms of `Running` clear of the wool (run it once per rebuild), then `finger_bones.py`, saved as `NewfieFrog_Jump.blend`, then `hat_and_strap.py` (see [Hat and chin strap](#hat-and-chin-strap)), then `export_game.py`, which builds the blend shapes and exports `FrogNewfie.glb`. `NewfieFrog.blend` itself still has the old sweater; run the sleeves only on that file, because they replace the original ones. The `Slide` shape is fitted to `Frog_Glide` in `NewfieFrog_Ground.blend`, so run `export_game.py` again whenever that pose changes.

## Changed Godot files

- `Game/Scenes/Player/PlayerController.tscn` contains the frog instance, animation graph configuration, and mouth marker.
- `Game/Scenes/Levels/test_level.tscn` inherits the frog transform from the player scene.
- `Game/Scripts/Player/PlayerController.cs` resolves the AnimationPlayer from the graph, sets running cadence, and advances from takeoff on completion.
- The movement and crouch runtime checks resolve the current rig and exercise the frog configuration.

## GameCube frog

**Rejected by the developer on 22 December 2026. Do not use this model.** See [Decisions](Decisions.md).

This is the same character at GameCube quality, dressed as a Newfoundland fisherman: a yellow sou'wester with a low, soft crown, a short front brim turned up and a long back brim that droops, and a red cable-knit sweater with a rolled turtleneck. Keep it warm and affectionate, not a joke costume. The punk design is not used.

- Edit `SourceAssets/Characters/Frog/Model/FrogGameCube.blend`. The game file is `Game/Assets/Characters/Frog/FrogGameCube.glb`. The old frog is kept hidden in the Blender file for reference and is not exported.
- Dressed, he is 6,136 triangles: `Body` 3,068, `EyeLeft` and `EyeRight` 224 each, `Sweater` 1,504, `SouWester` 1,116. The body is complete, so either garment can be hidden.
- There are two materials, each with a 512 px texture: `Body` (skin, mouth and eyes) and `Outfit`. Limbs, torso and clothes share texture space left and right, so paint on one side appears on both. The head is unique.
- The 32 original bones, their rest poses and all 30 clips match `FrogHero.glb` exactly. The only new bone is `Jaw`, under the head.
- **Jaw:** rotate `Jaw` about its own X axis, from its rest pose. 0° is shut, 18° is half open and 38° is wide open. No clip moves it after import, because Godot removes tracks that never change. Leave `animation/remove_immutable_tracks` on, or the clips will hold the mouth shut.
- **Tongue root:** under a `Jaw` bone attachment, use `Transform3D(1, 0, 0, 0, -0.851415, 0.524493, 0, -0.524493, -0.851415, 0, 0.122651, -0.025112)`. Farther back, the tongue cuts through the upper lip. Lower, its root shows under the chin.
- **Eyes:** each eyeball is a separate mesh on the head bone with its center at the origin, so it can be rotated to look around.

Comparison sheets: `Temp/FrogAnimations/gamecube-turnaround.png`, `gamecube-poses.png` and `gamecube-face.png`.

## Punk variant

`SourceAssets/Characters/Frog/Model/Punk.blend` is the editable bucket-hat frog. `Game/Assets/Characters/Frog/Punk.glb` exports the original 32-bone hierarchy and its 30 embedded clips. The base frog, hoodie, and shorts have separate skin weights. The hat, headphones, wrist wrap, pouch, and each drumstick are separate bone-parented objects. The sticks follow the hips in the original clips and can be keyed independently for a later draw animation.

`Game/Assets/Characters/Frog/PunkParts` contains the eight standalone untextured GLBs for rebuilding or swapping gear. Use the fitted objects in the Blender file as the starting point for rerigging. The player scene now uses `FrogNewfie.glb`. Check for clothing intersections and foot contact from the gameplay camera before swapping the player mesh.

## Verification

Checked when the first frog replaced the ant. For today, run `python Tools/run_checks.py`.
