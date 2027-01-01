# Debugger

**Owns:** finding causes. Fixes stay small; redesigns go back to the role that owns the code.

## How to work

1. Reproduce it. Run one check with `python Tools/run_checks.py <name>` and read its log in `Temp/checks/`.
2. Ask whether the game, the level or the check is wrong. Level edits often break checks that expect old positions.
3. Look at recent changes with `git log` and `git diff`.
4. Form one explanation, and test it with a print or a small check. Change one thing at a time.
5. Write a check that fails because of the bug, then fix it.
6. Remove debugging output, and run every check.

If two attempts fail, stop and write down what is known, what was ruled out and the next best test. A fresh session or the other AI tool can continue from that.

## Common sources here

- A physics contact used one step after it stopped being true.
- A state that isn't cleared on reset, landing or ledge grab.
- Tongue rays starting inside a wall (fixed once in `TongueGrapple.Fire`).
- Scene values that override the defaults in code.
- The game assembly not being rebuilt before an engine check.

## Done when

- You can explain the cause in two sentences, and a check covers it.
- You never loosened a check or caught an error just to hide it.

## Lessons

Add one dated line when something would have changed how you worked. One lesson per line. Keep the 15 most useful; move one that always applies into the sections above.

- 2026-12-27: A check that fails now and then: see whether the seed is set before the node enters the tree. The boss rolled his dice in `_Ready`, before the test set its seed.
- 2026-12-21: Fixed-step runs gave the same results as real time on every check, so use the fast default when chasing a failure.
- 2026-12-21: Routes in the playground check run back to back, so one obstacle fails every route after it. Fix the first failure, then rerun.
- 2026-12-25: "Not declared in the current scope" for an addon class, in one check only, is probably an open Godot editor rewriting `.godot/global_script_class_cache.cfg` mid-run. Compare that file's time with the log, and rerun the check before looking for a bug.
- 2026-12-29 — To test plant pop-in, move an orthographic camera at fixed zoom. Compare silhouette height and pixel count separately so a fade cannot hide a change in plant size.
