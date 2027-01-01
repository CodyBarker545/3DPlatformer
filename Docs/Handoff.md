# Handoff

What the next session needs to know. Replace the whole note each time; history lives in Git. How to use it: [orchestrator](Studio/orchestrator.md#switching-between-claude-and-codex).

**Updated 1 January 2027,** while the harbour cliffs are in work and after the docs were tidied. The Art director role is gone; the [artist](Studio/artist.md) has its job, and terrain and cliffs. In the bay, name a place by its map square, such as J9.

**Where things stand**

- **Claude has the harbour** (1 January 2027). The strip from start to cliff foot and beach is built and checked in `HarbourStudyCliff.tscn` ([pictures](Images/harbour-surfaces.jpg)), with Codex's nine shore pieces in it. Claude's art agent is now smoothing its land shape, beach flicker and foam. Codex is cutting six new cliff sections from Iron Cove in `F:\PlatformerScratch\assets\cliffkit`. The whole harbour is to be finished as the model level ([stages](Art/Harbour.md#the-full-scene)). After the strip: cliff shape B, its gap turned toward the road, then the east cliff. Codex: do not change `HarbourStudy*`, `HarbourCliff*` or `Tools/art/harbour_*` until this line is gone. The method is in [How we make cliffs](Art/CliffMethod.md).
- **Harbour land study** (1 January 2027): the ground is shaped and its check passes (road, benches, yards, shore, two new routes; about 11.5 ms a frame). The developer has not judged it. **The cliffs are not approved:** the painted west cliff is being redone to match the Iron Cove study, big grey shape first ([research and steps](Art/TerrainResearch.md)), and the other cliffs wait for that. The new one is in `HarbourStudyCliff.tscn`: three grey shapes in `HarbourCliff_v04.blend` ([pictures](Images/harbour-cliff-shapes.jpg); switch with `python Tools/art/build_harbour_cliff.py A`, `B` or `C`) and two baked Iron Cove sections. The developer saw an early picture of the rock: "look really good actually". The big shape is not approved. Next: fix the picked shape's faults, more rock sections, then ledges, then color and turf. Keep `F:\PlatformerScratch\cliff` until it is done; the quick rebuild needs it. Codex's first version is kept beside it; do not carry on from that one. Rebuild steps: [Harbour study](Art/Harbour.md). Spend no time on its houses; they are stand-ins for scale. After approval, bring the method to the bay.
- **Older cliff and lane trials** (Codex) can still be seen in [the isolated viewer](Archive/TerrainStudies.md#current-lighting-and-asset-review). The harbour study has taken over; do not extend them.
- **Four new robots** are in `EnemyYard.tscn`: Swivel, Stapler, Coffee Machine and Desk Fan. Built, their checks pass, not played. Six concepts are in [Enemies](Enemies.md).
- **The developer played on 29 December.** Their answers are sorted into the docs; the summary is in [Decisions](Decisions.md). On the 30th they said go for the bay greybox and its challenges; the rest is still planning.
- **Bay:** rebuilt to the new map with all its challenges in greybox: 16 squeezeboxes, the boss a stand-in (the lobster). Played once on 31 December, "plays okay". **Next: balance them one at a time with the [playtest sheet](BayPlaytest.md);** record each answer there, change the numbers, drive it again. They are numbered 1 to 15 now, and Caplin roll (3) is new and unplayed. Light the street (1) has 13 lamps and four house kicks now. The developer placed the lamps themselves on 31 December and likes it as it is, so leave them where they are. The sawmill is now a longer run in the woods; it saves a beaver, still made of blocks. [All challenges](BayChallenges.md). No finished art goes in before that layout is played.
- **Village:** its light and sea are liked, its land was turned down on 1 January. **The frame rate is not liked either;** that comes before the next art job ([art order](Roadmap.md#art-order)).
- **Wharf:** set aside. **Hooks:** no new models until they are rethought.
- **Houses:** all 15 of ours are rebuilt and liked. The red house and the store (Codex) still glow by day and have small roof holes.
- **Waiting for answers:** the [questions](Roadmap.md#questions-for-the-developer).

**Mostly not committed.** The robots are in `3f81f74` on `frog-and-studio`, not pushed. `git status` lists about 390 other entries from several jobs: village landscape, light and sea, the bay and its challenges, the harbour study, smaller test changes, and the docs. Offer to commit before starting anything large.

**Checks.** The robot session's full run on 1 January: 73 of 75 passed. The two failures, `PlaygroundTraversalCheck` and `RetroChallengesACheck`, are [known](Roadmap.md#known-check-failures). `VillageLevelCheck`, which failed on 29 December, passes again. `HarbourStudyCliff.tscn` has no check of its own yet.

**Half-finished, paused by the developer on 27 December.** Resume only when they say so. Agents follow the [asset maker](Studio/asset-maker.md); the work is in `F:\PlatformerScratch\assets`.

- **Stepped root cellar,** `cellarsteps/`: the room and open door are good. Round two was asked for chunkier, uneven stone steps and is unchecked.
- **Four hook hangers,** `hangers/` (Codex), now waiting for the hook rethink: round one is checked, `brief.md` holds round two. Run `bash Tools/run_codex_asset.sh F:/PlatformerScratch/assets/hangers`.

**Known faults in the village**

- The wharf float (`Buoy`) wears no baked shade: its bake comes out nearly black.
- In 5 of 420 tries beside a wall, the drawn rock is between him and the camera (measured before the new landscape).
- About 11 ms a frame standing still at 1080p on the developer's card, and it can dip under 60 fps while running over the fields ([measured](Art/AtmosphereBayLevel.md#forward-first)).
- Believed unused, to delete with the developer's yes: `Patch1*`, `GreyboxCut.gdshader`, `VillagePatch.cs`.

**Careful with**

- `test_level.tscn`, `main_level.tscn`, `WharfLevel.tscn` and `project.godot` have had the developer's own edits.
- The open Godot editor re-saves `Village.tscn`, `PlayerController.tscn`, `Dory.tres` and `Woodpile.tres`. Look at the diff before committing them: a re-saved `Village.tscn` lost the frog's setup.
- SimpleGrassTextured and its lines in `project.godot` belong with the bank grass; keep them together when committing.
- `SourceAssets/` is never in Git; the Meshy village models are also in `F:\PlatformerBackup\2026-12-26-village-meshy`.
- Rebuild order for the frog is in [FrogHero](FrogHero.md#sweater). How the village art is made: [VillageArt](Art/VillageArt.md).
