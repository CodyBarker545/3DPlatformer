# Movement playground

The active main scene is `Game/Scenes/Levels/test_level.tscn`. The former linear course is preserved outside the import tree at `SourceAssets/Levels/test_level_before_playground.tscn`; the earlier `playground.tscn` remains available unchanged.

## Layout and controls

The 64 x 68 metre playground uses a central teal hub with visible north, east and south entrances. Routes reconnect through ramps, bridges and lower recovery ground. WASD moves, Space jumps from the ground and kicks off walls while airborne, Shift crouches/slides, Shift + direction + Space long-jumps, and R returns to the last checkpoint.

| Section | Tests |
| --- | --- |
| Hub and green north garden | Running, braking, ordinary jumps, accessible ramp traversal and route choice. |
| Violet upper loop | East switchbacks, narrow bridge, three 0.8 m lookout steps, precision landings and deliberate drops. |
| Northern advanced spur | 1.8 m gaps with 0.7–1 m rises, a +2.6 m wall-jump plinth, then descending pads back to the middle route. |
| Orange lower momentum loop | Run-up, slide timing arch, 6 m long-jump gap and optional 6.8 m gap to a +0.3 m landing. A southern return and eastern ramp reconnect to the hub. |
| Middle terrace | Two moving gates with a safe edge bypass, plus the existing slow ferry connecting the western islands and dock. |
| Western courtyard and meadow | Hidden exploration pocket, stairs, landing recovery and ramps back to upper routes. |

Nine glowing flies mark optional exploration locations. They use a small session-only Area3D pickup because no collectible system existed. Collection updates the HUD once; there is no inventory or persistent progression. Four existing checkpoints preserve recovery progress. A broad floor at Y=-2 catches missed jumps; only falls below Y=-6 reset automatically.

## Movement budgets

These are the current controller values, not new tuning. No player, camera script, rig or animation was changed for this level.

- Run speed 10 m/s; acceleration 55, braking 65 and air acceleration 55 m/s².
- Ordinary jump: initial vertical speed 10 m/s, gravity 24 m/s². Ideal rise 2.08 m; same-height flight 0.833 s and full-speed travel 7.08 m.
- Wall jump: 12.5 m/s upward and 9 m/s horizontally away from the contacted wall. Steering back to the same wall is weak since 22 December, so the advanced plinth now needs a jump and ledge grab; its sign still says to steer back.
- Tongue: 8.5 m. The Sluice Crossing route still needs 12 m; see the known failure in the [roadmap](Roadmap.md).
- Long jump: 17 m/s horizontally and 5.8 m/s upward. Ideal rise is 0.93 m and level travel is 10.1 m. The raised advanced landing allows about 9.3 m of travel before descending through its top.
- Slide entry requires 4 m/s, friction is 12 and steering is 60 degrees/second. Long-jump steering is 60 degrees/second within 35 degrees of launch.
- Crouch and slide retain the 1.8 m capsule. The slide arch deliberately has 2.25 m clearance; it exercises timing/momentum without pretending that crouching enables low tunnels.

The level reuses `Playground.cs` checkpoints and `ShuttlePlatform.cs` motion. The level manager counts collected rewards. The old east climbing blocks were omitted to clear the return lane. The precision spur supplies climbing practice.

## Editing and validation

`Tools/build_movement_playground.py` rebuilds the active scene from the preserved earlier playground. Named root groups separate MomentumLoop, PrecisionSpur, MovingGates and ExplorationRewards. `Docs/MovementPlaygroundLayout.json` records added geometry and movement budgets. Edit the builder for reproducible layout changes; editing the scene directly is also possible, but rerunning the builder replaces those edits.

`Game/Tests/PlaygroundTraversalCheck.tscn` drives the real player through the walking loops, precision jumps, wall jumps, long jumps, recovery ramps, ferry, checkpoints and pickups. It emits a JSON report in Temp and captures overview/map images on rendered runs.

Manual playtesting is still needed for first-time navigation, camera comfort beneath overhead routes, landing difficulty, ferry boarding/pacing, moving-gate timing, sign readability and the feel of sliding while steering. Automated reachability proves sampled routes with controlled inputs; it does not measure how forgiving they feel to a player.

## Files changed for this iteration

- `Game/Scenes/Levels/test_level.tscn`: active interconnected layout, checkpoints, gates and pickups.
- `Game/Scripts/Levels/Playground.cs`: optional pickup counter added to the existing manager.
- `Game/Scripts/Levels/ExplorationMarker.cs` and `Game/Scenes/Collectibles/ExplorationMarker.tscn`: reusable temporary marker.
- `Game/Tests/PlaygroundTraversalCheck.gd` and `.tscn`: real-player route validation and rendered captures.
- `Tools/build_movement_playground.py`: reproducible scene builder.
- `Docs/MovementPlaygroundLayout.json` and this document: layout/tuning reference.
- `SourceAssets/Levels/test_level_before_playground.tscn`: preserved previous course.
