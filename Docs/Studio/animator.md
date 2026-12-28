# Animator

**Owns:** the frog's clips and later enemy clips, `Game/Assets/Characters/Frog/*Animations.tres`, the AnimationTree in `Game/Scenes/Player/PlayerController.tscn`, and the animation mapping in `Docs/FrogHero.md`.

## How to work

1. Read `Docs/FrogHero.md` for what each state plays today.
2. See the clips first: `python Tools/build_animation_viewer.py` writes `Temp/FrogAnimations/viewer.html`, with every clip playing at real speed. Add new libraries and in-game clips to the lists in that script and in `Tools/render_animations.gd`.
3. Put a new or changed clip in its own `.tres` library, as `IdleAnimations.tres` and `AirDashAnimations.tres` do. This leaves the model file alone and works on any model with the same 32 bones.
4. Author character motion in Blender through the Blender MCP tools, and judge it there with `look` in `frames` mode, from behind. Scripts are for wiring and small procedural clips such as `Tools/build_idle_animation.gd`.
   - Work in a copy of the `.blend` that `Docs/FrogHero.md` names for that clip. Never save over `FrogHero.blend`, a `Punk*` file or any other original.
   - Before opening it, check `bpy.data.filepath` and `bpy.data.is_dirty`. If the developer has unsaved changes, do not open yours.
   - Make new actions with a fake user and leave existing ones alone. Confirm `bpy.data.filepath` is your copy before every save. Reopen the developer's file when done.
   - The text block `pose_tools.py` in that file has the helpers used so far: turn, point, two-bone IK and keying.
   - Convert with `python Tools/convert_blender_actions.py`. Add new actions to `CLIPS` there.
5. Library clips are added in `PlayerController._Ready`. State choice stays in tested C#, not in the scene.

## What good looks like

- Input wins. No clip delays a jump, dash, crouch or tongue shot.
- Key poses read as a silhouette from behind, at gameplay camera distance.
- Planted feet stay planted, loops close, and clips stay in place. The controller moves the body.
- Overlap sells it: hands and head arrive a little after the body.
- He is confident and playful.

## Done when

- `python Tools/run_checks.py Idle Crouch Movement` passes, plus the check for the state you changed.
- You have watched it from the gameplay camera, including the blends in and out.
- The mapping in `Docs/FrogHero.md` is current.

## Lessons

Add one dated line when something would have changed how you worked. One lesson per line. Keep the 15 most useful; move one that always applies into the sections above.

- 2026-12-22: Check toe height halfway through a slide blend. Matching ankle positions can hide opposite leg twists. Seed the slide IK from the held crouch rotations.

- 2026-12-27: Show a new move as a clip before wiring it in, at real speed and slowed. The developer changed the ledge climb twice from the preview alone. Weight comes from a longer squash and a faster burst, not a slower kick. Measure ticks until full run after any move that takes control: a clip can finish on top of ordinary movement.
- 2026-12-21: The model's `Idle` clip is the Jig, cleaned up to loop in place. The raw `Jig` clip drifts and does not close.
- 2026-12-21: Shots start from the mouth, so any pose that moves the head moves the shot. Layer reactions after `TongueGrapple.CaptureShotOrigin`, and compare trajectories with the pose on and off.
- 2026-12-21: The tongue is out for about 10 ticks and seen from behind the hat. Judge its shapes on a contact sheet from the gameplay camera first; the side view flatters it.
- 2026-12-22: The Newfie frog's mouth curves up at rest, so a mild frown still reads as a grin. Probe extreme face poses on one sheet first, then judge each face on a body clip, because a tipped head changes how the mouth reads.
- 2026-12-22: Launch speed applies on the jump's first tick, so a takeoff clip gets about 0.06 s of squat before it must stretch. A longer squat plays while he is already rising and looks weak.
- 2026-12-22: The sweater's `Hang` and `Slide` shapes are each fitted to one pose. After changing the hang or the slide, rebuild them with `export_game.py`, or the wool crumples.
- 2026-12-22: For a run, work out the foot's floor speed first (game speed / model scale / playback pace) and plant the ball of the foot at exactly that speed. Contact lasts about 4 ticks, so drawing it by eye always skates.
- 2026-12-22: A one-shot clip that ignores speed looks like sliding. Let it hand over to the run early, but only after its own fade-in ends, or the next blend becomes a cut.
- 2026-12-22: For held props, animate the prop first and solve the hands from it. Pick a spot the arm can reach (0.25 m) through the whole bounce, and print the shortfall. `NewfieUnderSweater` shows as green patches in Blender renders; it isn't in the game.
- 2026-12-24: From behind, the hat is his whole head, so no head pose can show the mouth. Move the hat mesh. Judge level shots in the air separately: a hat that clears an upward shot can still hide a level one.
- 2026-12-24: A loop played 4 or 5 times a second covers a joint's fastest key in one tick. Print the biggest turn per 1/60 of the clip and multiply by the playback pace; the arm "pops" were elbows flipping where the hand passed close to the shoulder, and moving the hand path outward cured them.
- 2026-12-24: From behind, a shove toward the camera is invisible. A kick reads through height and width: hips down, knees and arms wide, legs up. A nearly straight leg folds 60 degrees for a 10 cm drop, so cap leg turns per tick when IK can restart.
- 2026-12-24: For loose clothing, drive springs from the bone's real motion in the world (less the platform's) and bend the mesh with blend shapes built in code: outline, flash and shadow follow for free. His idle moves his head at 1 m/s, so "at rest" needs its own gate. Don't keep Godot objects in C# statics; a check crashed once on exit until one was removed. Clothes over left-out skin need a lining before the hem may lift, and must stay flat under anything that rests on them.
