# Handoff

What the next session needs to know. Replace the whole note each time; history lives in Git. How to use it: [orchestrator](Studio/orchestrator.md#switching-between-claude-and-codex).

**Updated:** 26 December 2026, night, by Claude Code

**Goal right now:** finish the props and terrain of the [outport village](VillageLevel.md), then [bring the world up to the frog](Art/FrogStandard.md#the-plan): light first, on one section by the red house, then more props for the scenes to the same standard.

**Half-finished**

- **The village is one scene now, `Village.tscn`** (25 December): Codex's ground (`VillageGround.tscn`), which the developer picked, and the houses and props (`VillageDressing.tscn`) over the greybox. The two test scenes are removed; copies are in `F:\PlatformerBackup\2026-12-25-village-tests`.
- **Paused for the night, both parts half done** ([how it looks](Images/village-paused.jpg)). `VillageLevelCheck` fails one step of 336 and `VillageDressingCheck` eight; the other village checks pass. **Next, in this order:**
  1. Rebake the nine Meshy models and buoy, woodpile, dory, wheelbarrow. They have black blotches, because the game model shaded the original; `Tools/art/bake_depth.py` is fixed since. The list runs from `F:\PlatformerScratch\props\bake.sh`, about 20 minutes.
  2. Import settings: pictures of Church, HouseOrange, HouseTall, HouseWhite and HousePorch need mipmaps, and the `_Normal` ones must be normal maps.
  3. The church: "a long dive off the church does not reach the yellow roof" fails since the Meshy church went in. Likely its new solid shape, not confirmed.
  4. Solid shapes of HouseTall, RedLong and YellowSmall; roof seams of TealLong; the check's own samples for Shed1 and Shed2 and its step count.
  5. Look at every roof, lane and the wharf from the play camera. None of the Meshy models has been judged in the village yet.
  6. Terrain: the camera still gets inside the rock in places, such as at `(-32, 4, -14)` turned to 150 degrees. Test it along all walls (`F:\PlatformerScratch\terrain\cam.gd`). Then the flat hilltops, the beach's red ledge, middle-sized rock shapes and grass colors from the frog standard. Rebuild the ground after the houses are final: it reads their places.
  7. Whole view is 2.4 million triangles; the aim was 1.5. It still runs at about 290 fps. Flicker under the step is 5.8, aim 5.7.
  8. Unused, to delete with the developer's yes: `Patch1*`, `GreyboxCut.gdshader`, `VillagePatch.cs`. The plum and teal-high houses made in Blender were deleted; `Tools/art/house_copies.py` can rebuild them.
- The wharf corner in the new look, `CornerTest.tscn`, is built and waits for a color choice.
- The new red shed's shape is approved (`ShedTest.tscn`); its paint waits.
- The lobster's model is built but not in the fight. The developer said "Not yet".

**Waiting for the developer,** most useful first

1. Walk round the village once the list above is done.
2. Play the village: the rooftop chain and the lighthouse climb.
3. Play `CornerTest.tscn` and pick Calmer or Natural.
4. The questions in [DocsAudit](DocsAudit.md#questions-for-the-developer) and the open rules in [GameDesign](GameDesign.md#open).

**Saved to Git** on 26 December on `frog-and-studio`, not pushed: the branch has no online copy. `SourceAssets/` is never in Git; the Meshy village models are also in `F:\PlatformerBackup\2026-12-26-village-meshy`.

**Careful with**

- `test_level.tscn`, `main_level.tscn`, `WharfLevel.tscn` and `project.godot` have had the developer's own edits.
- Rebuild order for the frog is in [FrogHero](FrogHero.md#sweater).
