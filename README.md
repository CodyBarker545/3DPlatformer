# 3D Platformer (working title)

A 3D platformer about a frog whose tongue is both how he moves and how he fights. Built with Godot 4.7.2 .NET and C#.

**Current goal:** every core mechanic working and fun in greybox levels, before final art or story. See the [roadmap](Docs/Roadmap.md).

## Run it

1. Open `Game/project.godot` in Godot 4.7.2 .NET.
2. Press F5. The main scene is the movement playground, `Game/Scenes/Levels/test_level.tscn`.

Run every automated check (about 20 seconds):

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
| How should it look? | [ArtDirection](Docs/ArtDirection.md) and its pages in [Art](Docs/Art), [LevelConcepts](Docs/LevelConcepts/README.md) |
| How do impacts, dust and other small effects work? | [Effects](Docs/Effects.md) |
| How should it sound? | [SoundDirection](Docs/SoundDirection.md) |
| Who does what? | [Workflow](Docs/Workflow.md) |
| How is work planned, checked and handed between Claude and Codex? | [Orchestrator](Docs/Studio/orchestrator.md) |
| What was in progress? | [Handoff](Docs/Handoff.md) |
| What should I playtest? | [Playtests](Docs/Playtests.md) |
| Why did we decide that? | [Decisions](Docs/Decisions.md) |
| What happened to the old ant game? | [Archive](Docs/Archive/README.md) |
| Where did an asset come from? | [AssetCredits](Docs/AssetCredits.md) |
| How do I work as a given role? | [Studio playbooks](Docs/Studio) |
