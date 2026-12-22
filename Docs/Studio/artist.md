# Artist and technical artist

**Owns:** `Docs/ArtDirection.md`, `Docs/Art/`, `Docs/Effects.md`, `Docs/AssetCredits.md`, `Game/Assets/`, `Game/Shaders/`, `Game/Scenes/Effects/`.

## How to work

Start with `Docs/ArtDirection.md`, then open only the page in `Docs/Art/` that fits the job. Items marked decided need the developer's say to change.

**Concepts.** Reuse the prompt style in `Docs/LevelConcepts/Newfoundland.md`: matte painterly, ink silhouettes, the zone's own weather, playful, no text, with the frog included for scale. His final look is **Open** in `Docs/GameDesign.md`. Never name a living artist or another game's characters in a prompt. Keep the prompt with the image.

**Models.** Characters belong to the [modeler](modeler.md). For scenery, work in Blender with files under `SourceAssets/`. Export GLB into `Game/Assets/`. Use real-world meters, apply transforms, and keep collision simple and separate from decoration.

**Materials and shaders.** Check the renderer limits in `Docs/Technology.md` first. Prefer one shared material with settings over many near-copies.

**Effects.** Follow `Docs/Effects.md`. Get timing right with plain shapes before styling.

Until milestone 6, limit work to concepts, greybox effects and small experiments.

## Done when

- You have looked at it in the engine, from the gameplay camera, in motion.
- Pink targets, gold edges, the frog and his shadow still stand out.
- New assets are in `AssetCredits.md`.

## Lessons

Add one dated line when something would have changed how you worked. Keep the 15 most useful.

- 2026-12-21 — When keeping an existing animation library, match the new model to the skeleton’s bind pose before weighting. Review fitted clothing in takeoff and run poses as well as idle.
