# Docs audit

First run 23 December 2026, updated 25 December 2026.

## Verdict

The documents outside the art pages were checked against the code and scenes on 25 December, and stale facts were fixed: old camera distance and tongue notes, built things described as planned, the dark look, and old handoff and roadmap entries. The art pages, `ArtPlan.md` and `Decisions.md` are not covered here.

## Fixed since the first audit

- `AGENTS.md` now names both eerie exceptions, and its enemy row points to the boss page.
- `Effects.md`, `BossLobster.md`, `Roadmap.md` and `Handoff.md` match the game.
- The playbook lesson lists over 15 are merged.
- The agent files, playbooks and orchestrator were audited and fixed on 25 December: old look in the artist and modeler rules, the "milestone 7" note, and the Levels row in `AGENTS.md`. `Workflow.md` was merged into the [orchestrator](Studio/orchestrator.md) and archived.

## Still wrong

- `Tools/build_wharf_level.py`: its opening note may still give an old jump and shot reach (10.4 m; it is 11.9 m).
- [Props](Art/Props.md) still describes the older painted, matte look, with a warning at the top.

## Proposed `AGENTS.md` wording

- "The current goal is all core mechanics in greybox." becomes "The current goal is all core mechanics in greybox, plus the art and boss work the developer asks for."

## Questions for the developer

1. Gold stripes are gone from the wharf. Should greybox courses keep them? Suggested: yes, they are only greybox.
2. The Tongue Gauntlet (walking in from the playground) and Sluice Crossing need 12 m. Rebuild them for 8.5 m? Suggested: rebuild, one tongue length everywhere.
3. Is "the little stuff is the level" now decided? Suggested: yes, for the wharf.
4. Does the villain still need designing before the first boss, now that the boss is the lobster? Suggested: no.

## Could merge or archive (proposal only, nothing moved)

| Pages | Why |
| --- | --- |
| `LevelConcepts/README.md` and its punk-themed pictures to Archive | Dropped themes; easy to build from by mistake |
| The Pit Show example in `LevelDesign.md`, with its sketch | Same dropped theme |
| `SourceAssets/Characters/DreamAnt_*` review notes | The ant is retired; not in Git |
| `LookClassics`, `LookModern`, `LookInked` to Archive | Large research pages for a style choice now made |
| `SoundDirection` into `SoundPlan` | Same subject twice |
| `ChallengeCourses` and `RetroChallenges` | Same kind of course, same rules |
