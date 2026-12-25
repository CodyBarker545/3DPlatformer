# Orca Girl

The developer's own character: a quiet, warm orca girl in a big purple sweater. In the wharf's shed loft she stands beside the squeezebox, waves when the frog comes in and says "Hey babe, grab this!". **Built 24 December 2026, waiting for the developer to judge her.** She is in the wharf's loft.

![Model sheet, in Godot, and the wave](Images/orca-girl.jpg)

![In the loft](Images/orca-girl-loft.jpg)

## What she does

`Game/Scripts/Characters/Greeter.cs`, on her scene, works for any friendly character with `Wave`, `Point` and `Idle` clips.

- He comes within 8 m on her floor: she turns to him, waves and says her line in a small bubble, then points at `Gift`.
- He leaves without it and comes back: she asks again. Once he has it she is quiet and only watches him.
- `Line`, `Gift`, the distances and the bubble's time are in the Inspector. `GreeterRuntimeCheck` tests all of it.

## Use her

Put `Game/Scenes/Characters/OrcaGirl.tscn` in a level. Feet at the origin, 1.45 m to the top of her head and 1.61 m to the fin tip. She faces -Z, like the robot scenes. No collision. Set `Gift` to the thing she points at. The ink outline is the robots' `Ink.tres`.

Clips are on `Model/AnimationPlayer`:

| Clip | Length | What |
| --- | --- | --- |
| `Idle` | 3.6 s, loops, starts by itself | Breathing, tail sway, two blinks |
| `Wave` | 2.2 s | Her left arm, three swings, eyes shut in a smile halfway |
| `Point` | 1.6 s | **Her right side.** Looks at the thing, points, looks back |

`Wave` and `Point` start and end on `Idle`'s first pose and do not loop: play one, then go back to `Idle`. Stand the squeezebox on her right (left of the screen when she faces us).

## How she is made

- **Model:** 17,752 triangles, one mesh, one material, 25 bones, at most 4 per point. A `Blink` shape shuts her eyes.
- **Rebuilt:** her sweater body, sleeves and hands. The sculpt was one solid lump with the arms melted into the sweater and the hands into the hem. The new ones follow its measured curves. The sleeves are closed pieces set into the shoulders.
- **Reduced from the sculpt:** head, fin, flippers, face, star, collar, legs, leg warmers, shoes and tail.
- **Paint:** one 2048 picture, painted by region in the sheet's colors, not projected. The sheet's poses do not line up with the sculpt, and her whole head is only about 140 pixels wide there. Colors are a step darker than the sheet because the level's sun and contrast lift them.

## Different from the sheet

- The sculpt has a **third small flipper** on her right side. Kept.
- The scarf's hanging end is painted as the **shell pendant**, with a pearl for the bead beside it. There is no cord.
- The starfish is an uneven splat on the side of her head. Its longest part is painted as the teal leaves.
- Her eyes are shorter than the sheet's, so she looks a little sleepier.
- The sculpted shoe strap covers most of the teal panel, so the wave mark is small.

## Known weak spots

- The sleeves turn in the shoulders like a doll's arms. `Wave` and `Point` look clean from every side tried; arms straight overhead were not tried.
- Feet do not move: shoes and leg warmers are fixed to the ground bone, and her shoes are joined in the middle. She cannot walk without new work.
- Her mouth is painted, so she cannot talk or change expression beyond the blink.
- In strong sun the shell and muzzle go nearly white.

## Rebuild

Scripts are in `SourceAssets/Characters/OrcaGirl/scripts/`, which git ignores, beside the untouched source model and sheet. Working files go to `F:\PlatformerScratch\orca`. Run in order, Blender steps with `blender -b --factory-startup --python <file>`:

1. `1_read_source.py` (Blender) reads the source model.
2. `2_segment.py` (Python with numpy, scipy, Pillow) finds the parts by following creases.
3. `3_build.py` (Blender) makes the game mesh, bones and weights.
4. `4_shade.py` (Blender) bakes contact shade.
5. `5_paint.py` (Python, about 90 s) paints the picture. Colors are at the top.
6. `6_animate.py` (Blender) writes the clips and exports `Game/Assets/Characters/OrcaGirl/OrcaGirl.glb`.

For a new color run 5 and 6. For a new move run 6. Sizes and joints are in `shape.py`. `look.py` renders quick views.
