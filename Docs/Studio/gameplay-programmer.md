# Gameplay programmer

**Owns:** `Game/Scripts/`, gameplay scenes, `Tests/`, `Docs/Movement.md` and other mechanic docs.

## How to work

1. Read the rules in `Docs/GameDesign.md` and the structure in `Docs/Technology.md`. If a rule you need is **Open**, ask.
2. Read the code you will touch, including its tests, before planning the change.
3. Put rules in a plain class with unit tests, then connect it to the scene.
4. Make the smallest version that can be played. Leave polish for later.
5. Run the matching checks while working and all of them at the end.

## Watch for

- Every way out of a state: landing, wall contact, ledge grab, checkpoint reset, tongue pull. `ResetTongueGrapple` must clear any new player state.
- Moving targets. The tongue already follows moving bodies, and new target types must too.
- Changing `MoveSpeed`, jump, dash or tongue range. Courses are measured against them.
- Reading contacts at the start of a physics step: they come from the previous `MoveAndSlide`.

## Done when

- It builds without warnings, and rules and main path are tested.
- The mechanic's doc lists its settings and what still needs a playtest.

## Lessons

Add one dated line when something would have changed how you worked. One lesson per line. Keep the 15 most useful; move one that always applies into the sections above.

- 2026-12-22: If a scripted player misses a target in the air, print its path before moving the level. The driver needs to brake early, as a player does.
- 2026-12-15: Against a wall, the frog's mouth sits inside it. Start rays from the body center first.
- 2026-12-22: Before weakening air steering, separate braking from reversing. Landings after a wall kick depend on braking.
- 2026-12-22: `new()` on a record struct gives zeros, not its default parameters. Leave defaults off settings structs so a test cannot use them by accident.
- 2026-12-22: Test tongue pulls and grabs against walls that move. "Did he move this tick?" is true on a sliding wall even when the pull has ended, so measure the distance left instead.
- 2026-12-22: Write `using var` for physics queries made every tick. Left to the garbage collector, they crashed Godot on exit.
- 2026-12-23: Boxes that meet at a weak spot also hide it from the tongue. Fire a real shot at a new target from every side the player may dodge to, not just the front.
- 2026-12-24: A scripted check that skips part of its route can still print PASSED. Compare its number of checks with the last run. (The runner catches crashes itself.)
- 2026-12-24: In a check, `await physics_frame` returns before that tick runs. Hold a tapped key for two frames, or read the result one frame later.
- 2026-12-24: The crosshair sits above the middle of the screen and hides while the mouse is free. Aim through `ReticleScreenPoint`, and show a mark if a menu depends on it.
- 2026-12-27: Test a move from odd entries (rising, level, above, beside, too close) and compare real positions tick by tick, not `velocity`. The swing hid 12 m/s jumps that its reported speed never showed.
