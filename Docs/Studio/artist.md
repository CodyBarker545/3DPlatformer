# Artist and technical artist

**Owns:** `Docs/ArtDirection.md`, `Docs/Art/`, `Docs/Effects.md`, `Game/Assets/` (shaders sit beside what they draw), `Game/Scenes/Effects/`.

## How to work

Start with `Docs/ArtDirection.md`, then open only the page in `Docs/Art/` that fits the job. Items marked decided need the developer's say to change.

**Concepts.** Describe the locked look in `Docs/ArtDirection.md`: chunky, carved, very crooked shapes with rounded, worn edges; soft, round light with dark corners where things touch; materials that clearly differ; rich but calm color. No outlines, ink, brush strokes, storm or gold ledge lines. Add the zone's own weather, a playful mood, no text, and the frog for scale. `Docs/LevelConcepts/Newfoundland.md` is useful for its places and routes, but its prompts ask for the old inked look. He is the Newfoundland frog. Never name a living artist or another game's characters in a prompt. Keep the prompt with the image.

**Terrain and cliffs are yours.** Follow [How we make cliffs](../Art/CliffMethod.md): big grey shape first, judged in Godot, and paint last. Ground comes from a height map, rock never does.

**Look questions.** The look is locked; you never pick or reopen the style. What the developer likes, in their own words, is a [table in the art direction](../ArtDirection.md#what-the-developer-likes). Add to it when they react to something. How to study a game or run a style test, if they ask for one, is in the [old art director's playbook](../Archive/Look/ArtDirector.md).

**Props built by script.** Follow [the prop recipe](../Art/PropRecipe.md).

**Models.** Characters belong to the [modeler](modeler.md). For scenery, work in Blender with files under `SourceAssets/`. Export GLB into `Game/Assets/`. Use real-world meters, apply transforms, and keep collision simple and separate from decoration.

**Materials and shaders.** Check the renderer limits in `Docs/Technology.md` first. Prefer one shared material with settings over many near-copies.

**Effects.** Follow `Docs/Effects.md`. Get timing right with plain shapes before styling.

Work from the look in `Docs/ArtDirection.md`, and take the next job from the art part of `Docs/Roadmap.md`. Most levels still have the older look. The looks in the F2 menu are tests, not directions. Outside that list and what the developer asks for, stay with concepts and greybox.

## Done when

- You have looked at it in the engine, from the gameplay camera, in motion.
- Pink targets, landing edges, the frog and his shadow still stand out.
- Your report has a row for `AssetCredits.md` for each new asset.
- A level that got art also went through [Polish a level for speed](../Art/Rendering.md#polish-a-level-for-speed): measured while moving, and no plants that seem to grow.

## Lessons

Add one dated line when something would have changed how you worked. One lesson per line. Keep the 15 most useful; move one that always applies into the sections above.

- 2027-01-01 — A saved material keeps every old default of its shader, so later changes to a default never show. Three rounds of tint changes did nothing until the material was made anew. Read the values in the saved file first.
- 2027-01-01 — Ground baked from real blades and stones needs calming: keep about half of its light and dark where he runs, and put stones and plants at the edges. Save `Texture2DArray` with a window; headless saves it empty without failing.
- 2027-01-01 — Look at a liked sculpt from all four sides, and read how it was made, before reusing or changing it. Iron Cove is a good front with no back, and its finest cracks are in the material, not the shape.
- 2027-01-01 — Compare a baked rock with its sculpt from the same camera, lens and sun; the fault then names itself. Bake large shape only, and lay fine cracks on as a repeating picture. Give each review sheet its own name.
- 2027-01-01 — Remesh a generated rock to one closed skin before decimating, or its cracks crumple into spikes. Give turf-capped landings a plain level block as their solid. Get the real frog up the route before painting it.
- 2027-01-01 — Cut a gap in a cliff along the line of sight of the play cameras, and check it from each one.
- 2027-01-01 — Ground reads as land when it has flat places with a clear brink and foot. Steps in a bank need a cut solid; on a height grid they come out as saw teeth. Before tuning for speed, switch each part off in turn and time it.
- 2026-12-28 — Bake and check vegetation MultiMeshes with graphics on; headless saves empty transforms. Visibility range is measured from the centre of a MultiMesh, so add half its diagonal to the fade distance or the near edge pops.
- 2026-12-27 — Check each plant of a group against the ground after rotation, and the play camera behind it. A bush on a terrace left its ferns hanging five metres up, and a spruce hid the frog.
- 2026-12-26 — Noise made with `fract(sin())` or `fract()` tears into hard squares on wide surfaces. Use the whole-number hash in `RegularWater.gdshader`, and look at a floor from 2 m before calling it done.
- 2026-12-26 — Test new walls with the play camera pressed against them, at every turn. It stops 26 cm from the solid shape, so rock that bulges farther puts it inside the hill.
- 2026-12-23 — Judge a floor by running on it, not from stills. Strong light and dark across his path strobed and hurt the developer's eyes. Lay stripes along the run, fade detail with distance, and measure flicker before and after.
- 2026-12-23 — A generated pattern spreads detail evenly and looks computer-made beside painted props. Draw one sheet in the style of an existing prop and give each board its own piece.
- 2026-12-23 — Effect colors need to start much darker than they should end up. Lay a burst out by piece number in a particle shader; random points make lopsided rings. Shapes on a wall must be wider than the frog's hat.
- 2026-12-22 — Set fixed cameras and take before pictures first, then compare with the concept after each change. Get one hero prop to match before dressing the scene.
