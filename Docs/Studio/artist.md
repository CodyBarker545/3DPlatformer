# Artist and technical artist

**Owns:** `Docs/ArtDirection.md`, `Docs/Art/`, `Docs/Effects.md`, `Docs/AssetCredits.md`, `Game/Assets/` (shaders sit beside what they draw), `Game/Scenes/Effects/`.

## How to work

Start with `Docs/ArtDirection.md`, then open only the page in `Docs/Art/` that fits the job. Items marked decided need the developer's say to change.

**Concepts.** Describe the locked look in `Docs/ArtDirection.md`: chunky, carved, very crooked shapes with rounded, worn edges; soft, round light with dark corners where things touch; materials that clearly differ; rich but calm color. No outlines, ink, brush strokes, storm or gold ledge lines. Add the zone's own weather, a playful mood, no text, and the frog for scale. `Docs/LevelConcepts/Newfoundland.md` is useful for its places and routes, but its prompts ask for the old inked look. He is the Newfoundland frog. Never name a living artist or another game's characters in a prompt. Keep the prompt with the image.

**Models.** Characters belong to the [modeler](modeler.md). For scenery, work in Blender with files under `SourceAssets/`. Export GLB into `Game/Assets/`. Use real-world meters, apply transforms, and keep collision simple and separate from decoration.

**Materials and shaders.** Check the renderer limits in `Docs/Technology.md` first. Prefer one shared material with settings over many near-copies.

**Effects.** Follow `Docs/Effects.md`. Get timing right with plain shapes before styling.

Work from the look in `Docs/ArtDirection.md`, and take the next job from the art part of `Docs/Roadmap.md`. Most levels still have the older look. The looks in the F2 menu are tests, not directions. Outside that list and what the developer asks for, stay with concepts and greybox.

## Done when

- You have looked at it in the engine, from the gameplay camera, in motion.
- Pink targets, landing edges, the frog and his shadow still stand out.
- New assets are in `AssetCredits.md`.

## Lessons

Add one dated line when something would have changed how you worked. One lesson per line. Keep the 15 most useful; move one that always applies into the sections above.

- 2026-12-27 — Headless MultiMesh readback returned identity for every plant. Check the submitted roots there and verify instance transforms again with graphics enabled.

- 2026-12-27 — Sample every upward-facing turf vertex after changing the fringe. New leaf counts changed which corners the regular one-in-seven check saw and exposed an unsupported fold.

- 2026-12-23 — After writing materials from a script, check the values in the file and in a picture of the running level. An open Godot editor can save its old copy back over them.
- 2026-12-21 — When keeping an existing animation library, match the new model to the skeleton’s bind pose before weighting. Review fitted clothing in takeoff and run poses as well as idle.
- 2026-12-22 — Set fixed cameras and take before pictures first, then compare against the concept after each change. Diff the scene before running its builder; the developer edits it in Godot too.
- 2026-12-22 — Get one hero prop to match the concept, side by side, before dressing the scene. Four passes on sky, light and nets did not fix surfaces that were wrong.
- 2026-12-23 — A generated pattern spreads detail evenly and looks computer-made beside painted props. Draw one sheet in the style of an existing prop, cut it into pieces, and give each real board its own piece.
- 2026-12-23 — Judge a floor by running on it, not from stills. Strong light and dark boards laid across his path strobed ten times a second and hurt the developer's eyes. Lay stripes along the run, keep neighbours close in brightness, fade detail with distance, and compare `Tools/measure_flicker.gd` before and after.
- 2026-12-23 — Effect colors need to start much darker than they should end up: sun and contrast blew cream dust out to plain white. Lay a burst out by piece number in a particle shader; random points make lopsided rings. The frog hides whatever he faces, so shapes on a wall must be wider than his hat.
- 2026-12-26 — Noise made with `fract(sin())` or `fract()` tears into hard squares on wide surfaces. Use the whole-number hash in `RegularWater.gdshader`, and look at a floor from 2 m before calling it done.
- 2026-12-26 — When a "solid where it looks" check fails, print both places first. Farther out than the wall means the ray met a neighbor, not a hole.
- 2026-12-26 — Test new walls with the play camera pressed against them, at every turn. It stops 26 cm from the solid shape, so rock that bulges farther puts it inside the hill.
- 2026-12-27 — Check each root in a planting group against the ground height after rotation. A bush on a terrace can leave its neighbouring ferns hanging five metres above the next step.
- 2026-12-28 — Bake vegetation MultiMeshes with a graphics device. Headless saved empty transforms here. Check the Terrain3D material on Direct3D as well as the bake renderer.
