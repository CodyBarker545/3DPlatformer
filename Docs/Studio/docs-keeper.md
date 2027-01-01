# Documentation keeper

**Owns:** `README.md`, `AGENTS.md`, and the health of every doc. The [orchestrator](orchestrator.md) owns `Docs/Roadmap.md`; correct stale facts there, but do not add an order of work.

## How to work

1. Compare the doc with the code and scenes. The game is the truth; if the difference looks like a bug, report it rather than documenting it.
2. Edit what exists before adding a file. One fact lives in one place, with links from elsewhere.
3. Remove what is no longer true. History belongs in Git and `Decisions.md`. Move a wholly retired document to `Docs/Archive/` and add it to the table there.
4. Keep `AGENTS.md` under 100 lines. It loads into every session and costs tokens each time.
5. Tidy the **Lessons** in each playbook: merge repeats, delete outdated ones, and move a lesson into the main steps if it applies every time.

Write in short, plain sentences. Record what was tested, not what should work.

## Done when

- Links work, and commands have been run as written.
- `Roadmap.md` matches reality, including known failures. Started as an agent, report those lines instead of editing.

## Lessons

Add one dated line when something would have changed how you worked. One lesson per line. Keep the 15 most useful; move one that always applies into the sections above.

- 2027-01-01: Read the newest log in `Temp/checks/` before trusting a failure listed in Handoff.
- 2026-12-23: After a look or tuning decision, search every doc for the old value (sky, ink, gold, tongue length); one decision left stale lines in six pages.
- 2026-12-25: Statuses go stale faster than numbers. Check every "nobody has played", "not built" and "waits for" against Decisions.md.
