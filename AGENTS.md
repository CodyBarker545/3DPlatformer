# Project instructions

3D platformer in Godot 4.7.2 .NET with C#. The hero is a frog; his tongue is both movement and weapon. One part-time developer, free tools. The goal is all core mechanics in greybox first. One agreed exception: finished art is tested in the village. The collectible is a squeezebox; "star" in older pages means the same.

These rules apply to every AI tool working here. Keep this file under 100 lines: it loads into every session. Detail belongs in the linked docs.

**Tone:** a bright, painted, crooked world and a fun, energetic platformer, not a dark, scary or creepy one. Do not add horror, scares or dread to gameplay, story, enemies or sound. Two decided exceptions: eerie-looking but cute robots with the story twist in `Docs/Enemies.md`, and the eerie lobster boss in `Docs/BossLobster.md`.

## Read only what the task needs

| Task | Read |
| --- | --- |
| Rules, mechanics, collectibles | `Docs/GameDesign.md` |
| Enemies | `Docs/Enemies.md` (boss: `Docs/BossLobster.md`), then "Combat" in `Docs/GameDesign.md` |
| Code | `Docs/Technology.md`, then the mechanic's own doc such as `Docs/Movement.md` |
| Levels | `Docs/Studio/level-designer.md`, `Docs/LevelDesign.md`, `Docs/LevelCheatSheet.md` (reach in metres), then only that level's own page, listed in `README.md`. For a new level, also `Docs/LevelResearch.md` (how players move) |
| Polishing a level, slow frames, plants popping in | "Polish a level for speed" in `Docs/Art/Rendering.md` |
| Planning, handing out work, switching tools | `Docs/Studio/orchestrator.md`, `Docs/Handoff.md` |
| Cliffs and terrain | `Docs/Studio/artist.md`, `Docs/Art/CliffMethod.md`. For the harbour or its ground, also `Docs/Art/Harbour.md` |
| Rebuilding or changing the village's art | `Docs/Art/VillageArt.md` |
| Which art job comes next | "Art order" in `Docs/Roadmap.md`, the only ordered list |
| Models, textures, light, zones | `Docs/ArtDirection.md`, then the one page in `Docs/Art/` it points to |
| Questions about the art style | `Docs/ArtDirection.md`, `Docs/Art/FrogStandard.md` |
| Meshy asset: picture, 3D, cleanup, textures, into the game | `Docs/Studio/asset-maker.md` |
| Prop built from our own scripts | `Docs/Art/PropRecipe.md`, `Docs/Art/FrogStandard.md`, `Docs/Studio/artist.md` |
| Character models | `Docs/Studio/modeler.md`, `Docs/FrogHero.md` |
| Character animation | `Docs/Studio/animator.md`, `Docs/FrogHero.md` |
| Particles, shake, impact feedback | `Docs/Effects.md` |
| Audio | `Docs/SoundPlan.md` |
| What to work on, assets still needed | `Docs/Roadmap.md` |

Each role has a playbook in `Docs/Studio/`. When working in a role, read its playbook first. The main session is the orchestrator; read its playbook for anything bigger than a small fix.

`Docs/Archive/` holds documents from the earlier ant and Dream Bank game, and pages since replaced. Do not read or build from it unless asked. `Docs/GameDesign.md` lists the few requirements that still apply.

## Commands

- All checks: `python Tools/run_checks.py`
- Unit tests plus matching engine checks: `python Tools/run_checks.py Ledge WallJump`
- Build only: `dotnet build Game/PlayerScene.csproj`
- Picture from the gameplay camera: `Tools/take_picture.gd`, explained in `Docs/Studio/orchestrator.md`

Logs go to `Temp/checks/`. Known failures are listed in `Docs/Roadmap.md`; do not add to them, and do not loosen a check to make it pass.

## Rules

- Settle nothing marked **Open** in `Docs/GameDesign.md` on your own. Ask the developer, then record the answer in `Docs/Decisions.md`.
- Put tuning values in `[Export]` properties. Changing a movement value can break levels built around it, so rerun the traversal checks.
- `Tools/build_*.py` scripts overwrite the scenes they build. Level builders stop if the scene was saved since the last build; carry those edits into the script before using `--replace`. `build_movement_playground.py` always drops later edits to `test_level.tscn`. Read a builder and check `git diff` before running it.
- The Godot editor may be open. Tell the developer which scenes you changed on disk so they reload them instead of saving over them.
- Commit `.uid` and `.import` files with the files they belong to. Never edit `Game/.godot/`.
- Do not edit `Game/addons/`; it is third-party code.
- Every asset that enters `Game/` gets a row in `Docs/AssetCredits.md`. Nothing from `SourceAssets/Music` may be used.
- Started as an agent? Do not edit `Roadmap.md`, `Handoff.md`, `Decisions.md` or `AssetCredits.md`, even where a playbook says to update them. Put the exact lines in your report; the main session adds them.
- Do not commit, push, or delete assets without the developer's yes. Offer to commit once a job is checked.
- Keep drive C clear; it is nearly full. Files the game needs go in this project on D. Everything else large, such as test copies, renders, captures and downloads, goes in `F:\PlatformerScratch`; delete your own when done. F is a portable drive: if it is missing, use the project's `Temp/`.

## Finish a task

1. Run the relevant checks and report real results, including failures.
2. If it needs a human playtest, tell the developer, and add one line under "To play" in `Docs/Roadmap.md`. Keep that list at ten or fewer. Say "built" or "checked"; only the developer approves.
3. Update the doc that describes what you changed.
4. If you learned something that would have changed how you worked, add one line under **Lessons** in the role's playbook.
