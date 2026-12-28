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

Nine coins mark optional exploration locations. They use a small session-only Area3D pickup because no collectible system existed. Collection updates the HUD once; there is no inventory or persistent progression. Four existing checkpoints preserve recovery progress. A broad floor at Y=-2 catches missed jumps; only falls below Y=-6 reset automatically.

## Movement budgets

These are the current controller values, not new tuning. - Run speed 10 m/s; acceleration 55, braking 65 and air acceleration 55 m/s².
- Ordinary jump (a full jump on every press): initial vertical speed 10 m/s, gravity 24 m/s². Ideal rise 2.08 m; same-height flight 0.833 s and full-speed travel 7.08 m.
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

## Tongue Gauntlet

A tongue-aiming course over a void, west of the meadow: walk off its west edge at x = -32. Aim, zip, kick, turn and aim again, mostly in the air. Falling below y = -6 goes back to the last checkpoint.

- **Scene:** `Game/Scenes/Levels/TongueGauntlet.tscn`, placed at the end of `test_level.tscn`. To play it alone, open `TongueGauntletPlay.tscn`; the bare course has no camera.
- **Change:** edit `Tools/build_tongue_gauntlet.py` and rerun it. It overwrites the scene.
- **Check:** `Game/Tests/TongueGauntletCheck.gd` drives the real player through every challenge.
- **It needs a 12 m tongue,** set in `TongueGauntletPlay.tscn` and the check. Walking in from the playground gives the normal 8.5 m, so the course cannot be finished that way.

| # | Challenge | What it asks |
| --- | --- | --- |
| 1 | Lily Hops | Shoot the tops of four pink pads in a row, 7 m apart and each 1 m higher, then the landing. Pad 3 drifts, so lead the shot |
| 2 | Slalom | Zip to a wall, kick, turn about 90 degrees, shoot the next wall on the other side. Five walls, rows 12 m apart |
| 3 | Over the Top | Kick back off the pink wall and, at the top of the kick, shoot the hidden lip behind it |
| 4 | Ricochet Shaft | Walls on alternating sides, 8 m higher each time. Every kick needs a 180 degree turn |
| - | Long Way Home | A 19 degree ramp back to the meadow |

**Learned here:** a ledge lip 0.5 m deep with a flush top catches a tongue pull when the tip lands about 0.3 m under the top. At 0.8 m under, or with a lip deeper than about 1 m, he slides off.
