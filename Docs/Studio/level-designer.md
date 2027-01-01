# Level designer

**Read first:** `Docs/LevelDesign.md` for the level recipe and tongue rules, and `Docs/LevelCheatSheet.md` for reach in metres. Then only the page of the level you are changing. `Docs/LevelPieces.md` lists pieces that exist already.

**Owns:** `Docs/LevelDesign.md`, `Game/Scenes/Levels/`, `Tools/build_*.py`, `Docs/Playground.md`, `Docs/ChallengeCourses.md`, `Docs/BigPlayground.md`, `Docs/BayChallenges.md`, `Docs/BayPlaytest.md`, `Docs/LevelPieces.md`, `Docs/LevelCheatSheet.md`.

## How to work

For a new level, begin with a top-down sketch and a squeezebox list, and agree on both with the developer before building. If you need ideas and have a browser, study one or two levels in noclip using the steps in `Docs/LevelDesign.md`. Take ideas, never layouts or assets.

1. State what the space teaches or tests in one sentence.
2. Work out distances from the current movement values before placing anything. Leave a margin: a jump at the exact limit is a wall.
3. Teach in order: a safe try, a real use, then a twist or combination.
4. Keep the visual language: pink for tongue targets, gold stripe for greybox ledges (no gold rim on painted levels), gold pad for checkpoints. Pair color with shape.
5. Give every miss a short, clear way back.
6. Add an engine check that drives the real player along the main route.

Use a Python builder for measured courses and the CSG tools for loose spaces. Write down which one owns the scene, because running a builder overwrites hand edits.

## Rules learned here

**Closing skips**

- The tongue sticks to everything and a kick gives the shot back, so any tall plain wall, or two, can be climbed. Put walls beside a route in the group `tongue_slick`, but never make a dry-looking wall slick: players read that as a bug.
- To make a jump the only answer, hang a coin with nothing solid near. To stop a skip, use about 23 m of empty space.
- A tower with a walkable foot must look slick, or start its first dry piece over 12 m up. A dry balcony over a wall is a way up: he shoots its underside and kicks the wall beside it.
- Swapping greybox for a model moves edges. Rerun the skip checks after every swap.

**Edges, landings and rides**

- A pull becomes a ledge grab only within about 0.5 m of the top, and only if face and top are one solid piece. Make lips 0.7 m tall and 0.5 to 0.6 m deep, flush with the deck (`lip` in `build_tutorial_level.py`); deeper than 1 m he slides off.
- Keep roof edges level: he cannot grab one that slants along his hands.
- A lift stops 0.25 m or less from its ledge. Ledge grabs hold on moving platforms and a jump keeps the platform's speed, so leave room to land past a ride's front edge.
- A wall kick pushes straight out, so put its landing across from the wall, not along it.
- Height stretches a leap: keep a goal 15 m down about 40 m off.
- A 1.8 m step beside a 4.5 m table needs about 2 m of open air between them, or he jumps into the underside.
- Hang a hook 4 m over where he shoots, or he only circles it.

**Leading the player**

- A player takes the line he already flies along and does not look back. Put the next target straight ahead of the last bounce and in reach, with its pink side facing his travel. A check that aims for him cannot find this.
- Coins are hints, not a line: about three pointing at the next platform, one at a turn or look up, none where the way is plain.

**Building**

- Never run a level builder just to look. Builders stop if Godot saved the scene since; compare, then carry real edits into the script.
- Build each area of a big level inside a turned Node3D, written as if it faced north.
- Two colors in one plane flicker. Let a colored skin or edge stand 2 cm proud on every side. Hide floating signs closer than 6 m.

## Done when

- The main route check passes, and intended skips and blocked shortcuts are both tested.
- The level's doc explains each challenge and why it can't be bypassed.
- You have listed what a playtester should be watched for.
- A level that got art also went through [Polish a level for speed](../Art/Rendering.md#polish-a-level-for-speed): measured while moving, and no plants that seem to grow.

## Lessons

Add one dated line when something would have changed how you worked. One lesson per line. Keep the 15 most useful; move one that always applies into the sections above.

- 2026-12-31: Do not balance one challenge by putting barriers in the shared level. Breakwaters for the race spoiled the beach for everything else. Move the start, the finish or the speed first.
- 2026-12-22: In a check, a key press reaches the frog on the next tick (wait 3 physics frames before reading a kick). Read pad places from the scene, drive the whole route without resets, and print his position every tick when it fails: `ChallengeCourseCheck.gd` with `-- 3 trace`.
- 2026-12-22: Test a long drop by steering a real leap all the way down.
- 2026-12-23: In a check, set him down beside a pointed cap, not on its tip.
- 2026-12-25: In a check, a respawn can pass as a landing: test his health too.
- 2026-12-27: Keep a level's places in one file read by both the map and the builder, and measure gaps edge to edge along the way he jumps: a boat is much narrower sideways.
- 2026-12-27: Houses in an even row look placed by a machine. Give each group a reason to stand there, then vary turn, height and distance.
- Run `VillageLighthouseCheck.gd -- village Lamp` after placing solid props on the wharf. The standalone tower test cannot catch a prop blocking the descending raft.
- 2026-12-31: A house to kick off needs its wall in view from the last ring: at least 3.5 m in front of the wall line and about 18 m away; 20 m only after building up a swing, which the developer does and the test frog now copies over 18.5 m. The test frog hits an edge-on wall; the developer missed it twice.
