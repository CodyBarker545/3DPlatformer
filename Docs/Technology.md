# Technology

## Stack

| Need | Tool | Notes |
| --- | --- | --- |
| Engine | Godot 4.7.2 .NET | Stay on this version through the greybox milestones |
| Game code | C#, .NET 8 | `Game/PlayerScene.csproj` |
| Physics | Jolt, 60 steps a second | |
| Renderer | Mobile on Direct3D 12 | See the limits below |
| Unit tests | xUnit, .NET 10 | `Tests/` |
| In-engine checks | GDScript | `Game/Tests/*Check.gd` |
| Scripts | Python 3 | `Tools/` |
| Greybox | CSG Blockout addon, or a Python builder | |
| Terrain and sky | Terrain3D and Sky3D addons | Installed; use only if a zone needs them |
| Modeling, rigging | Blender | Working files stay in `SourceAssets/`, which Git ignores: **back that folder up yourself** |
| Version control | Git and GitHub | |

New dependencies need a reason and an entry in [Decisions](Decisions.md).

### Renderer limits

The Mobile renderer suits the simple look and low-end PCs, but it has no SSAO, SSR, volumetric fog or SDFGI, and shaders cannot read the normal/roughness buffer. For the art style this means:

- Draw ink outlines with an inverted-hull material or paint them into textures. A screen-space outline that reads normals will not work.
- Paint contact shade, and use simple depth fog.

Change renderer only if the style test shows it is needed.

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

- **Keep rules apart from nodes.** `PlayerMovement` calculates movement without touching the scene, so unit tests can cover it. Do the same for star counts, doors, saves, damage and swinging.
- **Nodes connect, they don't decide.** `PlayerController` reads input, calls the rules, moves the body and drives animation. It is already large (over 1,600 lines across its partial files), so new mechanics get their own class, as `TongueGrapple` has.
- **Announce events.** Gameplay raises a signal such as `Landed` or `TongueHit`; effects, sound and UI listen. Gameplay code never starts particles or sounds itself.
- **Move in `_PhysicsProcess`.** Use `_Process` for visuals only.
- **Tune with `[Export]`.** Group settings and give them ranges, as `PlayerController` does.
- **No global managers until two scenes need the same thing.** The save and star service is the likely first one.

### Tongue targets

**Built:** `PlayerController.Health.cs` holds his health. `KnockBack` and `TakeFall` cost one. `Defeated` tells the level to put him back, which calls `Revive()`. `RobotReset` puts the robots back; `HealthRing` draws the circle. Checked by `HealthRuntimeCheck.gd`.

**Built:** `Heal()` gives health back. `HealPickup` is the jar. Robots pass themselves to `RobotTally.Add(this)` when destroyed, and `HealDrops` listens to that to leave jars; a new robot must do the same. `LevelFloor` finds floor to put something on. Checked by `HealingRuntimeCheck.gd`.

**Built:** `PlaygroundMenu.tscn`, the F4 debug menu for spawning robots, going to stations and comparing healing. It works in any level it is put in. See [BigPlayground](BigPlayground.md#menu). Taken keys: F1 to F4, F11, R and G. Checked by `PlaygroundMenuRuntimeCheck.gd`.

**Built:** `TongueGrapple` attaches to anything it hits, unless the collider has `ITongueTarget`. Then it calls `TakeTongueHit(direction)`: true means it holds and the frog zips to `TonguePerch`, false means it slips off. A solid shape in the group `tongue_slick` also makes it slip off. Enemies use this. They sit on physics layer 2, so the frog never stands on, grabs or kicks off them; the enemy decides what a touch means and calls `BounceUp` or `KnockBack` on the player.

**Built:** `SwingHook` (`Scenes/Interactables/SwingHook.tscn`, layer 2) holds the tongue and he swings under it. Move it or its parent and he comes along. See [Movement](Movement.md#tongue-swing).

**Proposed:** the reticle needs other answers, so grow it into this:

```csharp
public enum TongueResponse { Pull, Bounce, Swing, Strike }

public interface ITongueTarget
{
    TongueResponse RespondToTongue(Vector3 point, Vector3 direction);
}
```

Look for the interface on the collider. If it is missing, use `Pull`, which is today's behavior. The reticle needs the answer before the shot, so `RespondToTongue` must not change anything; damage and stun happen in a separate call on contact.

## Testing

| Layer | Use it for |
| --- | --- |
| Unit test | Rules and calculations |
| Engine check | The real player doing the thing in a real scene |
| Playtest | Feel, readability, difficulty, fun |

- New mechanics get unit tests for their rules and one engine check for the main path.
- Fixing a bug starts with a check that fails because of it.
- Name engine checks `<Thing>Check.gd` and exit non-zero on failure; the runner finds them automatically.
- The runner uses fixed 60 Hz steps, which run faster than real time. On 21 December 2026 it matched the real-time results on every check. Use `--realtime` if a result looks suspicious.
- Two older checks write reports to a fixed path under `D:/SoftwareEng/Platformer/Temp`; change that if the project moves.

## Frame rate

**Target: 60 frames a second** (developer, 24 December 2026), so everything in a frame gets 16.7 ms. `FrameRate.cs` shows it in the bottom right of every level in debug builds: the average, and `low`, the slowest single frame of the last two seconds. F3 hides it.

Measured that day in `WharfLevel.tscn` at 1920 x 1062 on the developer's PC (GTX 1660 Ti), while a model was being baked: 146 to 192 on average, 1% low 91 or better, graphics card 7.5 ms at worst. Single slower frames, up to 39 ms, showed up in three of the four spots.
