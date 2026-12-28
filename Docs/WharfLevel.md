# Wharf level

The first real level, now with its real props. **Built and checked. The developer has played it, also with the props** ([feel issues](FeelIssues.md), from a 23 December recording). Scene: `Game/Scenes/Levels/WharfLevel.tscn`, made by `Tools/build_wharf_level.py`, which overwrites it. The idea comes from the [proposed wharf route](LevelResearch.md#proposed-wharf-route).

![The wharf with its props](Images/wharf-props.png)

Before the props: [greybox picture](Images/wharf-greybox.png).

**The real harbour is only a reference for the look.** Fun platforming decides the layout.

Everything is about 10 times life size. The frog is 1.5 m tall with his hat on, 1.3 m without. The boot beside the start is 3.6 m. The floor is 84 x 80 m and the loft is 27 m up.

## The way up

| # | Place | What he does | Miss |
| --- | --- | --- | --- |
| 1 | Rope coil and three fish boxes | Running jumps, gaps of 3, 4 and 4.5 m | The deck |
| 2 | Lobster pots, 4 and 8 m | First needed tongue pull, on the pink tag | The deck |
| 3 | Plank to the boat's rail, 2.2 m wide | Hold a line over water, drop to the deck | Checkpoint |
| 4 | Boat deck | Two Clockers, and a Stamper on the hatch; squeeze past the wheelhouse, then over the stern rail from a box | |
| 5 | Between two wet tubs, 5 to 17 m | Wall kicks; the tongue slips off. A shelf half way is a rest | The boxes below |
| 6 | Two hanging buoys, then one that swings | Timed jumps; the tongue slips off | Boat or north deck |
| 7 | Hoist, 19 to 27 m | It waits for him, then rises to the loft door | North deck |
| 8 | Loft inside the red shed, under the wooden cod | The squeezebox he wakes, with [Orca Girl](OrcaGirl.md) waving beside it | |

## Harder ways

| Way | What it asks | Pays |
| --- | --- | --- |
| Two Lookouts over the water beside the pots (the developer took the middle one out) | Shoot, zip, bounce, twice, with jump on the first | Skips the pots and the plank; 2 coins |
| Second buoy to the shed's low roof | A long jump, then a tongue shot at the edge of its reach | Skips the swinging buoy and the hoist |
| Fish flume home, 95 m | A fast run with two gaps over the water | Shakes a plank loose that bridges the missing boards, so the tubs are seconds from the start |

## Rules the layout depends on

- **Dry wood holds the tongue. Only pale, wet things refuse it:** the tubs, buoys, flume and the shed's legs. Everything slick must wear the pale, shiny paint, or it feels like a bug. The legs are slick because the tongue comes back after every wall kick, so he could otherwise climb the shed from the ground and miss the level.
- **One skip is open on purpose:** from the second buoy, a long jump and a shot reaches the shed's low roof and misses the swinging buoy and the hoist. Tried and closed: boat rail to the shed (long jumps with and without a dash; the nearest dry wall is never closer than 8.9 m, and the tongue reaches 8.5 m), the wheelhouse roof, and one kick off a leg.
- **Nets, ropes and flags** come from `Tools/build_wharf_dressing.py`, which holds their places in level coordinates. If you move a rope post in the level builder, move its ropes there too. They are look only; the posts are solid. Ropes cast no shadow, so the frog's own shadow stays the clear one.
- **Buildings and props are bent as the level loads** by the `CrookedShapes` node; set `StartAmount` to 0 for straight. **The Godot editor shows them straight.** Tops and floors stay put, and the big shed, wheelhouse and far sheds get solid shapes bent to match. Crates keep a straight box, so he stops up to about 40 cm before the narrow foot of the biggest ones.
- **Sky, sun and sea** are `WharfClear.tres`, the `Sun` node and `RegularWater.tres`. The old storm (`WharfStorm.tres`, `HarbourWater.tres`) is kept for the prop yard and the art menu.
- **Lids, planks and shelves** wear broad tan boards with flaked teal, matched to the fish boxes under them (`PaintedWarmPlanks.tres`; the hoist uses `PaintedMoving.tres`). The developer asked for the match on 23 December, after smooth orange boards and then grey deck boards.
- **Puddles** are look only, dark on purpose, and kept off the landing spots.
- **Everything wears the painted look.** Colors live in `Tools/paint_wharf_props.py`; see [Rendering](Art/Rendering.md#painted-look). `BigShedSkin.glb` lays level lapped clapboard over the shed, up to 0.3 m out and look only. Side by side: `Docs/Images/wharf-look-7.png`.
- **The stepped shed** (`BigShed.glb`) replaced the one-box shed, which is now only a small far shed. It has real rooms. Its loft floor is at 27 m like before, so the hoist, porch, flume and star did not move. The loft doorway is 4.7 m wide and opens onto both the porch and the hoist.
- **Landing edges have no drawn line** since 25 December, when ink came off all scenery (`InkEdge.tres` and `InkLid.tres` are switched off). Gold, then pale straw, edges marked the main route until 23 December; the developer could not tell what they were for. The pots keep their pink tag, and the bright yellow squares are checkpoints.
- **Barrels** are built in Blender from separate staves, hoops and lid boards by `SourceAssets/Props/Wharf/scripts/build_barrel.py`, and wear the deck's board sheet. [Picture](Images/wharf-barrel.jpg).
- **Windows glow** with panes made by `SourceAssets/Props/Wharf/scripts/build_windows.py`. They are look only. Before and after: `Docs/Images/wharf-look-2.png`.
- **Editing in Godot:** the builder stops if the scene was saved by anything else since its last run, and `Tools/compare_scenes.gd` lists what changed. Carry real edits into the builder, then run it with `--replace`, which keeps the old scene in `Temp/`.
- **The far shore** (cliffs, spruce, sea rocks) is made by `SourceAssets/Props/Wharf/scripts/build_cliffs.py`. The cliffs are look only; the sea rocks are solid. Before and after: `Docs/Images/wharf-look-1.png`.
- **Water returns him to the checkpoint** for now. Swimming comes later. `FallHeight` on the level node sets the line.
- **The buoys are slick** because the boat's stern rail is close enough to shoot one and skip the tubs.
- **Most props are a look only,** laid over plain solid shapes, so a model can change without changing a jump. The boat and the big shed are the exceptions: he walks on the models themselves.
- **A fall shows a splash** for `SplashTime` before the checkpoint.
- Gulls (`Gulls.cs`) and mist are for looks and stay clear of the route.

`Game/Tests/WharfLevelCheck.gd` drives the real frog along all of it, including the harder ways, and tries the shortcuts that must stay closed. It shows the route can be finished, not that it is fun.

## Next

1. Work through the [feel issues](FeelIssues.md) with the developer.
2. Still plain: wet planks, baked light. See [Rendering](Art/Rendering.md).
3. Later: more stars on the same ground, such as high tide, something hidden in a lobster pot, and a timed run.
