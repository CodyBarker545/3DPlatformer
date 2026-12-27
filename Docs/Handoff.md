# Handoff

What the next session needs to know. Replace the whole note each time; history lives in Git. How to use it: [orchestrator](Studio/orchestrator.md#switching-between-claude-and-codex).

**Updated:** 26 December 2026, late night, by Claude Code

**Goal right now:** the developer walks round the [outport village](VillageLevel.md) and says whether the red house section is up to the frog. If yes, [more props to that standard](Art/FrogStandard.md#the-plan).

**Half-finished**

- **The village is built and every check on it passes** ([the red house section](Images/village-red-house.jpg)). `Village.tscn` is the greybox with this laid over it: `VillageGround.tscn` (land, sea, the frog's own light), `VillageDressing.tscn` (houses and props), `VillageLife.tscn` (washing, smoke, rocking boats, gulls, the land across the bay) and `VillageAir.tres` (light and sky, the village's own). What each does: [frog standard, what was built](Art/FrogStandard.md#what-was-built).
- **Left on it:**
  1. The wharf float (`Buoy`) wears no baked shade: its bake comes out nearly black.
  2. In 5 of 420 tries beside a wall, the drawn rock is between him and the camera, by 0.4 to 9.5 m.
  3. 1.9 to 2.5 million triangles in view, aim 1.5. It runs at about 250 frames a second at 1080p on the developer's card.
  4. The crooked lobster pot is the example for the other props ([decision](Decisions.md)). Barrel, crate, wheelbarrow and the Clocker's look followed by [its recipe](Art/PropRecipe.md) and are in ([what the developer chose](Decisions.md)). Fence and washing line are in too. **Next:** sea rocks (the first try was turned down; a Blender rock add-on is the idea), now three Meshy rocks are being cleaned up. The Lookout, Stamper, mooring posts, cargo platform, pallet, fish box, net trampoline, salt tubs, tire, mattress, cable spool, chimney, sea stack, barrel raft, rail cart, rail track, plank swing, cracked crate, dory, woodpile, killick, jigger, pulley hook and round root cellar are in. Agents follow the [asset maker](Studio/asset-maker.md); their work is in `F:\PlatformerScratch\assets`. New purple, white and tall houses were turned down (scripts in `F:\PlatformerScratch\frogstd`): remake no houses until the developer says what they want. Finished in scratch, waiting for the developer's pick: fishing boat (`Docs/Images/boat-review.jpg`). Paused by the developer on 27 December, both halfway through a second round: stepped root cellar (`cellarsteps/`: chunkier steps, room is good) and the four hook hangers (Codex, `hangers/brief.md`; round 1 in `compare_round1.jpg`). Not started: sea boulder and fang (use `make_searock.py`). The wharf level still has the old pots.
  5. Baked light (LightmapGI) is not tried. It needs the Godot editor and second texture coordinates on every model.
  6. The lighthouse, hooks and the company's stack still wear greybox shapes, in finished wood or plain white.
  7. Unused, to delete with the developer's yes: `Patch1*`, `GreyboxCut.gdshader`, `VillagePatch.cs`.
- The wharf corner in the new look, `CornerTest.tscn`, is built and waits for a color choice.
- The new red shed's shape is approved (`ShedTest.tscn`); its paint waits.
- The lobster's model is built but not in the fight. The developer said "Not yet".

**Waiting for the developer,** most useful first

1. Walk round the village, starting at the red house.
2. Play the village: the rooftop chain and the lighthouse climb.
3. Play `CornerTest.tscn` and pick Calmer or Natural.
4. The questions in [DocsAudit](DocsAudit.md#questions-for-the-developer) and the open rules in [GameDesign](GameDesign.md#open).

**Saved to Git** up to `e7717fc`, which is on GitHub as `frog-and-studio`. The work on the village after it is not committed. `SourceAssets/` is never in Git; the Meshy village models are also in `F:\PlatformerBackup\2026-12-26-village-meshy`.

**Careful with**

- `test_level.tscn`, `main_level.tscn`, `WharfLevel.tscn` and `project.godot` have had the developer's own edits.
- Rebuild order for the frog is in [FrogHero](FrogHero.md#sweater).
