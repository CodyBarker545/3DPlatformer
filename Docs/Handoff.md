# Handoff

What the next session needs to know. Replace the whole note each time; history lives in Git. How to use it: [orchestrator](Studio/orchestrator.md#switching-between-claude-and-codex).

**Updated:** 27 December 2026, by Claude Code

**Village art** — The village becomes a [U-shaped bay](VillageLevel.md#new-layout-the-bay-shape-agreed-27-december-2026). `Bay.tscn` is its greybox, built by `Tools/build_bay.py` and waiting for the developer to judge the size. No art goes in before that. Its land gets [pushed further](ArtDirection.md#push-the-land-further), starting with a rock kit and one test cliff ([plan](Art/FrogStandard.md#the-plan)). Do not polish the old layout or its script-made cliffs any more. The [roadmap](Roadmap.md) holds the other picks and playtests.

**Coast verification** — Godot refreshed the rock and turf meshes. The lane corner now passes. The [bank planting trial](Art/FrogStandard.md#what-was-built) uses the developer's enabled SimpleGrassTextured plug-in. The [Outport scenery trial](Art/FrogStandard.md#what-was-built) adds a reusable sea arch, a short cliff and planting via VillageGround. The bay layout is still pending. All 44 village art checks passed headless. Keep the plug-in and its project settings together with the new bank script when committing.

**Half-finished, paused by the developer on 27 December.** Resume only when they say so. Agents follow the [asset maker](Studio/asset-maker.md); the work is in `F:\PlatformerScratch\assets`.

- **Stepped root cellar,** `cellarsteps/`: the room and open door are good. Round two was asked for chunkier, uneven stone steps and is unchecked.
- **Four hook hangers,** `hangers/` (Codex): round one is checked, `brief.md` holds round two. Run `bash Tools/run_codex_asset.sh F:/PlatformerScratch/assets/hangers`.

**The village.** `Village.tscn` is the greybox with `VillageGround.tscn`, `VillageDressing.tscn`, `VillageLife.tscn` and `VillageAir.tres` laid over it ([what each does](Art/FrogStandard.md#what-was-built)). Known faults:

- The wharf float (`Buoy`) wears no baked shade: its bake comes out nearly black.
- In 5 of 420 tries beside a wall, the drawn rock is between him and the camera.
- 1.9 to 2.5 million triangles in view, aim 1.5. It still runs at about 250 frames a second at 1080p on the developer's card.
- Unused, to delete with the developer's yes: `Patch1*`, `GreyboxCut.gdshader`, `VillagePatch.cs`.

**Saved to Git:** `frog-and-studio`, up to `1a37d30`, is on GitHub. The new fishing boat and the docs cleanup came after it. `SourceAssets/` is never in Git; the Meshy village models are also in `F:\PlatformerBackup\2026-12-26-village-meshy`.

**Careful with**

- `test_level.tscn`, `main_level.tscn`, `WharfLevel.tscn` and `project.godot` have had the developer's own edits.
- The open Godot editor re-saves `Village.tscn`, `PlayerController.tscn`, `Dory.tres` and `Woodpile.tres`. Look at the diff before committing them: a re-saved `Village.tscn` lost the frog's setup.
- Rebuild order for the frog is in [FrogHero](FrogHero.md#sweater).
