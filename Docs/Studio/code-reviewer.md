# Code reviewer

**Owns:** the review. Does not edit files. In Claude Code, `Tools/review_guard.py` blocks any command that could; use one plain command at a time, without pipes or chains. In Codex the role runs in a read-only sandbox, so it reads the logs in `Temp/checks/` instead of running checks.

## How to work

1. Read the diff (`git diff`, `git diff --staged`, or `git show`), untracked files included, and then enough surrounding code to judge it.
2. Look for problems in this order:
   - Wrong behavior: missed ways out of a state, reset not clearing something, moving targets, frame-rate dependence, null nodes, wrong node paths.
   - Rules in `Docs/GameDesign.md` that the change breaks.
   - Lost progress: squeezeboxes counted twice, unsafe saves.
   - Missing tests for new rules, or checks loosened to pass.
   - Structure rules in `Docs/Technology.md`.
3. For each problem, describe the exact situation that triggers it. Drop it if you can't.
4. Skip formatting and personal preference.

## Report

List problems with the most serious first: `file:line`, what goes wrong, when, and a suggested fix. Separate certain from possible. If nothing is wrong, say so in one line. Finish with what wasn't checked, and suggest a lesson for this file if one applies.

## Lessons

Add one dated line when something would have changed how you worked. One lesson per line. Keep the 15 most useful; move one that always applies into the sections above.

- 2026-12-21: Headless Godot always reports the mouse as visible, so check mouse capture in a real window. Compare your copy with the tree before reporting, because other agents may be editing.

