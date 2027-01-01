# Technology

## Stack

| Need | Tool | Notes |
| --- | --- | --- |
| Engine | Godot 4.7.2 .NET | Stay on this version through the greybox milestones |
| Game code | C#, .NET 8 | `Game/PlayerScene.csproj` |
| Physics | Jolt, 60 steps a second | |
| Renderer | Forward+ on Direct3D 12 | Since 29 December 2026, with [savings to hold 60 fps](Art/AtmosphereBayLevel.md#forward-first) |
| Unit tests | xUnit, .NET 10 | `Tests/` |
| In-engine checks | GDScript | `Game/Tests/*Check.gd` |
| Scripts | Python 3 | `Tools/` |
| Greybox | CSG Blockout addon, or a Python builder | |
| Terrain and sky | Terrain3D and Sky3D addons | Installed; use only if a zone needs them |
| Modeling, rigging | Blender | Working files stay in `SourceAssets/`, which Git ignores: **back that folder up yourself** |
| Version control | Git and GitHub | |

New dependencies need a reason and an entry in [Decisions](Decisions.md).

### Renderer

Forward+ gives contact shade (SSAO), bounced light (SSIL), screen reflections and volumetric fog, but on the GTX 1660 Ti not all at once at full quality.

- **Project-wide savings:** SSAO and SSIL at half size and low quality, 2x edge smoothing, simpler models sooner (LOD threshold 3). Measure before raising one.
- **Each level's environment switches the effects on.** Only `VillageAir.tres` does.
- Shaders can now read the normal and roughness picture. No ink outlines: the look has none.

## Where things go

| Folder | Contents |
| --- | --- |
| `Game/Scripts/<Area>/` | C# by area: Player, Levels, Enemies, Combat, Effects, Audio, Styles, Debug; later Progress |
| `Game/Scenes/<Area>/` | Scenes |
| `Game/Assets/` | Only assets the game uses |
| `Game/Tests/` | In-engine checks |
| `Tests/<Area>/` | Unit tests |
| `Tools/` | Level builders, asset import, `run_checks.py` |
| `SourceAssets/` | Blender files and originals, not in Git |
| `Temp/` | Logs, captures and throwaway exports, not in Git |

## Code structure

- **Keep rules apart from nodes.** `PlayerMovement` calculates movement without touching the scene, so unit tests can cover it. Do the same for squeezebox counts, doors, saves, damage and swinging.
- **Nodes connect, they don't decide.** `PlayerController` reads input, calls the rules, moves the body and drives animation. It is already large (over 1,800 lines across its partial files), so new mechanics get their own class, as `TongueGrapple` has.
- **Announce events.** Gameplay raises a signal such as `Landed` or `TongueHit`; effects, sound and UI listen. Gameplay code never starts particles or sounds itself.
- **Move in `_PhysicsProcess`.** Use `_Process` for visuals only.
- **Tune with `[Export]`.** Group settings and give them ranges, as `PlayerController` does.
- **No global managers until two scenes need the same thing.** The save and squeezebox service is the likely first one.

### Tongue targets

**Built:** `PlayerController.Health.cs` holds his health. `KnockBack` and `TakeFall` cost one. `Defeated` tells the level to put him back, which calls `Revive()`. `RobotReset` puts the robots back; `HealthRing` draws the circle. Checked by `HealthRuntimeCheck.gd`.

**Built:** `Heal()` gives health back. `HealPickup` is the jar. Robots pass themselves to `RobotTally.Add(this)` when destroyed, and `HealDrops` listens to that to leave jars; a new robot must do the same. `LevelFloor` finds floor to put something on. Checked by `HealingRuntimeCheck.gd`.

**Built:** `PlaygroundMenu.tscn`, the F4 debug menu for spawning robots, going to stations and comparing healing. It works in any level it is put in. See [BigPlayground](BigPlayground.md#menu). Taken keys: F1 to F4, F11, R and G. Checked by `PlaygroundMenuRuntimeCheck.gd`.

**Built:** `TongueGrapple` attaches to anything it hits, unless the collider has `ITongueTarget`. Then it calls `TakeTongueHit(direction)`: true means it holds and the frog zips to `TonguePerch`, false means it slips off. A solid shape in the group `tongue_slick` also makes it slip off. Enemies use this. They sit on physics layer 2, so the frog never stands on, grabs or kicks off them; the enemy decides what a touch means and calls `BounceUp` or `KnockBack` on the player.

**Built:** `IBlastTarget`, for anything a Coffee Machine's burst takes along. Every robot has it; a new one needs it too.

**Built:** `PlayerController.Blow(wind)` shoves him for one tick on top of his own movement; call it every tick. Ledges and the tongue hold him.

**Built:** `SwingHook` (`Scenes/Interactables/SwingHook.tscn`, layer 2) holds the tongue and he swings under it. Move it or its parent and he comes along. See [Movement](Movement.md#tongue-swing).

## Testing

| Layer | Use it for |
| --- | --- |
| Unit test | Rules and calculations |
| Engine check | The real player doing the thing in a real scene |
| Playtest | Feel, readability, difficulty, fun |

- New mechanics get unit tests for their rules and one engine check for the main path.
- Fixing a bug starts with a check that fails because of it.
- The runner also fails a check whose log has a `SCRIPT ERROR`, because a crashed check can still print PASSED.
- Name engine checks `<Thing>Check.gd` and exit non-zero on failure; the runner finds them automatically.
- The runner uses fixed 60 Hz steps, which run faster than real time. On 21 December 2026 it matched the real-time results on every check. Use `--realtime` if a result looks suspicious.
- Two older checks write reports to a fixed path under `D:/SoftwareEng/Platformer/Temp`; change that if the project moves.

## Frame rate

**Target: 60 frames a second** (developer, 24 December 2026), so everything in a frame gets 16.7 ms. `FrameRate.cs` shows it in the bottom right of every level in debug builds: the average, and `low`, the slowest single frame of the last two seconds. F3 hides it.

Measured that day in `WharfLevel.tscn` at 1920 x 1062 on the developer's PC (GTX 1660 Ti), while a model was being baked: 146 to 192 on average, 1% low 91 or better, graphics card 7.5 ms at worst. Single slower frames, up to 39 ms, showed up in three of the four spots.
