# Level designer

**Read first:** `Docs/LevelDesign.md` for the level recipe, tongue rules and distances.

**Owns:** `Docs/LevelDesign.md`, `Game/Scenes/Levels/`, `Tools/build_*.py`, `Docs/Playground.md`, `Docs/TongueGauntlet.md`, `Docs/TutorialLevel.md`, `Docs/ChallengeCourses.md`, `Docs/RetroChallenges.md`, `Docs/BigPlayground.md`.

## How to work

For a new level, begin with a top-down sketch and a star list, and agree on both with the developer before building. If you need ideas and have a browser, study one or two levels in noclip using the steps in `Docs/LevelDesign.md`. Take ideas, never layouts or assets.

1. State what the space teaches or tests in one sentence.
2. Work out distances from the current movement values before placing anything. Leave a margin: a jump at the exact limit is a wall.
3. Teach in order: a safe try, a real use, then a twist or combination.
4. Keep the visual language: pink for tongue targets, gold stripe for greybox ledges (no gold rim on painted levels), gold pad for checkpoints. Pair color with shape.
5. Give every miss a short, clear way back.
6. Add an engine check that drives the real player along the main route.

Use a Python builder for measured courses and the CSG tools for loose spaces. Write down which one owns the scene, because running a builder overwrites hand edits.

## Done when

- The main route check passes, and intended skips and blocked shortcuts are both tested.
- The level's doc explains each challenge and why it can't be bypassed.
- You have listed what a playtester should be watched for.

## Lessons

Add one dated line when something would have changed how you worked. Keep the 15 most useful.

- 2026-12-22: Any tall plain wall can be climbed by shooting, kicking and shooting again, because a kick gives the tongue back. Put walls beside a route in the group `tongue_slick`.
- 2026-12-22: Swapping greybox for a model moves edges: the boat's rails came out 1 to 2.5 m higher than the grey ones, which opened a tongue shot past the tubs. Rerun the skip checks after every swap.
- 2026-12-22: A lift that stops 1 m short of its ledge drops the frog when he walks off slowly. Leave 0.25 m or less.
- 2026-12-15: A gold-striped lip catches the frog when it is 0.5 m deep and flush with the deck; deeper than about 1 m, he slides off.
- 2026-12-21: In noclip, an overhead view shows a level's structure fastest. With page scripting, set the position in `window.main.viewer.camera.worldMatrix` (elements 12–14) instead of flying there.
- 2026-12-21: In noclip, add `#<game>/<level>` to the address, hide menus with `window.main.ui.elem.style.display='none'`, and set the whole camera matrix to aim it. Indoor levels show a cutaway from far outside.
- 2026-12-21: A wall kick replaces velocity with a push straight out from the wall, so put a kick-to-platform landing across from the wall, not along it.
- 2026-12-21: The tongue sticks to everything and one wall can be climbed with repeated kicks (+2.3 m each). To make a jump the only answer, hang a fly with nothing solid near it; to stop a skip, use about 23 m of empty space, not a wall.
- 2026-12-22: Ledge grabs now hold on moving platforms, and a jump keeps the platform's speed, so leave room to land past a ride's front edge. In a check, wait 3 physics frames after pressing Space before reading the kick.
- 2026-12-22: A pull becomes a ledge grab only within about 0.5 m of the top, and only if the face and top are one solid piece. Make pink edge strips 0.7 m tall and 0.6 m deep (`lip` in `build_tutorial_level.py`).
- 2026-12-22: To measure in noclip, draw a grid on a canvas laid over the page, projected with the camera's position matrix and `fovY` at a known height, then read distances off a screenshot. Changing `location.hash` switches levels without losing page scripts' stored text. Mario 64 DS is drawn about 1.5 times the original's coordinates.
- 2026-12-22 — Never run a level builder just to look. It overwrote a scene the developer had just saved in Godot; the wharf builder now refuses, the other builders do not yet.
- 2026-12-22 — Never mark a dry-looking wall slick just to close a skip. Close it with distance or a wet-looking piece, because players read a refusal on dry wood as a bug.
- 2026-12-22: In a check, a key press reaches the frog on the next tick, so releasing it that tick cancels it. Read pad places from the scene and drive the whole route without resets, printing the frog's position every tick when it fails: `ChallengeCourseCheck.gd` with `-- 3 trace`.
- 2026-12-22: Height stretches a leap: from a beam 15 m up, a long jump came within 3 m of a deck 29 m away. Keep a goal that far down about 40 m off, and test it by steering a real leap all the way down, not only near the edge.
- 2026-12-22: Flies are hints, not a line along the route. Put about three pointing at the next platform, one at a turn or a look up, and none where the way is plain. The developer rejected a fly every 5 m.
- 2026-12-23: A 1.8 m step beside a 4.5 m table needs about 2 m of open air between them. Closer, he jumps up into the underside of the slab and falls between. In a check, set him down beside a pointed cap, not on its tip, where he balances.
- 2026-12-24: Build each area of a big level inside a turned Node3D, written as if it faced north, and turn places and directions with it in the check. A tower with a walkable foot must look wet, or start its first dry piece over 12 m up: he can jump and shoot to anything lower.
- 2026-12-24: Two colors in one plane flicker as the camera moves, and a still picture can hide it. Let a colored skin or edge stand 2 cm proud on every side, the underside too. Hide floating signs closer than 6 m: they cover the view.
