# 3D Platformer (working title)

A 3D platformer about a frog whose tongue is both how he moves and how he fights. Built with Godot 4.7.2 .NET and C#.

**Current goal:** every core mechanic working and fun in greybox levels, before final art or story. See the [roadmap](Docs/Roadmap.md).

## Run it

1. Open `Game/project.godot` in Godot 4.7.2 .NET.
2. Press F5. The main scene is the movement playground, `Game/Scenes/Levels/test_level.tscn`.

In a level: F1 movement menu (debug builds), F3 frame counter, F4 playground menu (big playground), F11 or Alt+Enter full screen, R last checkpoint. F2 opens the art menu in `StyleTest.tscn` only. G spawns the last robot again in the playground.

Run every automated check:

```powershell
python Tools/run_checks.py
```

If Godot is somewhere else on your machine, set the `GODOT` environment variable to its `_console.exe` file.

## Find things

| Question | Document |
| --- | --- |
| What are we building? | [GameDesign](Docs/GameDesign.md) |
| What is next? | [Roadmap](Docs/Roadmap.md) |
| How is it built? | [Technology](Docs/Technology.md) |
| How do we design levels? | [LevelDesign](Docs/LevelDesign.md) |
| How does he move? | [Movement](Docs/Movement.md), [PlayerGroundShadow](Docs/PlayerGroundShadow.md), [FrogHero](Docs/FrogHero.md) |
| What levels exist? | [Big playground](Docs/BigPlayground.md), [Wharf](Docs/WharfLevel.md), [Outport village (greybox)](Docs/VillageLevel.md), [Tutorial](Docs/TutorialLevel.md), [Playground](Docs/Playground.md), [TongueGauntlet](Docs/TongueGauntlet.md), [Challenges](Docs/ChallengeCourses.md), [Retro challenges](Docs/RetroChallenges.md) |
| Enemies and the boss? | [Enemies](Docs/Enemies.md), [BossLobster](Docs/BossLobster.md) |
| Level pieces and reach in metres? | [LevelPieces](Docs/LevelPieces.md), [LevelCheatSheet](Docs/LevelCheatSheet.md) |
| Other characters and feel problems? | [OrcaGirl](Docs/OrcaGirl.md), [FeelIssues](Docs/FeelIssues.md) |
| What still needs making? | [AssetList](Docs/AssetList.md) |
| How should it look? | [ArtDirection](Docs/ArtDirection.md) and its pages in [Art](Docs/Art), [LevelConcepts](Docs/LevelConcepts/README.md) |
| How do impacts, dust and other small effects work? | [Effects](Docs/Effects.md) |
| How should it sound? | [SoundDirection](Docs/SoundDirection.md), [SoundPlan](Docs/SoundPlan.md) |
| Who does what, and how is work planned, checked and handed between Claude and Codex? | [Orchestrator](Docs/Studio/orchestrator.md) |
| Are the docs healthy? | [DocsAudit](Docs/DocsAudit.md) |
| What was in progress? | [Handoff](Docs/Handoff.md) |
| What should I playtest? | [Playtests](Docs/Playtests.md) |
| Why did we decide that? | [Decisions](Docs/Decisions.md) |
| What happened to the old ant game? | [Archive](Docs/Archive/README.md) |
| Where did an asset come from? | [AssetCredits](Docs/AssetCredits.md) |
| How do I work as a given role? | [Studio playbooks](Docs/Studio) |
