# Docs audit, 23 December 2026

## Verdict

The docs were not wrecking the project, but several would have sent an agent the wrong way: old tongue lengths, a storm sky and gold edges that have since been dropped, and pages saying built things did not exist. Those are fixed outside the files listed below. The main risk left is `AGENTS.md`, which does not mention that the lobster boss is allowed to be eerie.

## Worst problems

| Problem | Fixed? |
| --- | --- |
| `AGENTS.md` allows one scary exception; the decisions give two (the boss too) | No, wording below |
| Movement said there is no air dash or ledge grab | Yes |
| Art pages: ink on key things only, gold edges, storm sky | Yes, except Effects |
| St. John's page: 12 m tongue. Level pages: 7 m reach | Yes |
| Playground: wall kick 6 m/s out (it is 9 out, 12.5 up) | Yes |
| Gauntlet needs 12 m, but walking in from the playground gives 8.5 m | Noted on the page; needs a level fix |
| Artist playbook: the frog's look is Open, and only concepts until milestone 6 | Yes |
| Tutorial brief repeated the tutorial page, with old plans | Yes, now a pointer |
| Sound agent and roadmap still wait for milestone 7 | Playbooks yes; agent files and Roadmap no |
| Roles and level pages missing from indexes | Yes |

## Still wrong in files this audit did not edit

- `Effects.md`: says gold means edge; still says "mote".
- `BossLobster.md`: says the 3D model is "later" and waits for the back's size. The developer asked for the model after the first playtest.
- `Roadmap.md`: does not show the wharf art or the boss as current work.
- `Handoff.md`: from 22 December; says nothing is half-finished. Replace it at the end of this session.
- `Tools/build_wharf_level.py`: its opening note still says 10.4 m reach (it is 11.9 m).

## Proposed wording

`AGENTS.md`:

- "The current goal is all core mechanics in greybox." becomes "The current goal is all core mechanics in greybox, plus the wharf art and boss work the developer asks for."
- "the dark, inked, stormy look is a visual style only" becomes "the dark, inked look is a visual style only".
- "One decided exception: eerie-looking robots and the story twist in `Docs/Enemies.md`." becomes "Two decided exceptions: eerie-looking robots and the story twist in `Docs/Enemies.md`, and the eerie lobster boss in `Docs/BossLobster.md`."
- Enemies row: "`Docs/Enemies.md`, `Docs/BossLobster.md` for the boss, then "Combat" in `Docs/GameDesign.md`".
- Levels row: "`Docs/Studio/level-designer.md`, `Docs/LevelDesign.md`, then only that level's page (listed in `README.md`)". Today it names nine pages, about 90 KB.

`.claude/agents/sound-designer.md` and `.codex/agents/sound-designer.toml`: "Full work starts at milestone 7." becomes "Sound effects are built; music waits for milestone 7."

No change needed to `CLAUDE.md`.

## Questions for the developer

1. Gold stripes are gone from the wharf. Should greybox courses keep them?
2. The Tongue Gauntlet and Sluice Crossing need 12 m. Rebuild them for 8.5 m, or give those areas a longer tongue?
3. Is "the little stuff is the level" now decided? The wharf is built on it.
4. Does the villain still need designing before the first boss, now that the boss is the lobster?

## Could merge or archive (proposal only)

| Pages | Why |
| --- | --- |
| `LevelConcepts/README.md` and its pictures to Archive | Dropped punk themes; easy to build from by mistake |
| `LookClassics`, `LookModern`, `LookInked` to Archive once the style is settled | About 107 KB of research |
| `ArtPlan` into `Art/StyleTest` | Both tell the story of the style test |
| `SoundDirection` into `SoundPlan` | Same subject twice |
| `ChallengeCourses` and `RetroChallenges` | Same kind of course, same rules |
| `Workflow` into the orchestrator playbook | Roles and models are listed twice with agent files |
