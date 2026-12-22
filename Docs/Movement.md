# Crouch, slide and long jump

## Controls and transitions

- Hold **Left Shift** while stationary or below slide entry speed: enter **Crouching**. Movement input cannot accelerate the player; existing momentum brakes with normal deceleration. Release Shift to return to **Normal**.
- Hold Left Shift at or above **4 m/s**: enter **Sliding**, preserving the exact horizontal velocity and visual facing on entry. Steering turns the velocity gradually; the character's facing stays fixed. On subsequent ticks, friction reduces speed on flat ground.
- At **0.75 m/s** or less, sliding becomes crouching while Shift remains held. Releasing Shift exits to Normal with velocity preserved on that frame; normal acceleration/braking resumes on the next physics tick.
- From the ground, press **Shift + direction + Space** to long-jump. A slide supplies its current travel direction. From a stationary crouch, the direction comes from WASD. Launch speed is 17 m/s horizontally and 5.8 m/s upward. Uphill, the launch follows the slope; see [Slopes](#slopes).
- In LongJump, steering turns velocity at up to 60 degrees/second within 35 degrees of the original launch direction. With no input, horizontal momentum is retained. Collision-adjusted speed is used on subsequent ticks, so hitting a wall does not restore launch speed.
- LongJump ends on a wall jump, when the tongue begins pulling, or on the first grounded movement tick after landing. Normal movement brakes or steers the remaining momentum; holding Shift on landing can instead enter a new slide. Existing Landing animation starts on the contact edge.
- Leaving a ledge while sliding exits Sliding. The ordinary jump still accepts input within the existing ledge grace period.
- Press Space again during airborne wall contact to jump up and away from the wall. Space also buffers briefly before contact. The wall jump ends long jumps and active tongue pulls, then briefly locks steering. See [Wall kick](#wall-kick) for steering afterwards.
- If Shift and Space are pressed together at valid slide-entry speed, slide entry happens first and the player long-jumps. If Shift is released together with Space during a slide, release exits the slide first and Space performs a normal jump.

Shift is assigned to crouch/slide. The earlier dash request was interrupted before implementation; there is no dash binding or dash mechanic. No ledge-grab mechanic was found.

## New exported settings

All settings are exposed on PlayerController.

| Parameter | Initial value | Purpose |
| --- | --- | --- |
| SlideFriction | 12 m/s² | Ground slide deceleration; stops from full running speed in about 0.7 s |
| SlideMinimumEntrySpeed | 4 m/s | Minimum speed to begin sliding |
| SlideMinimumExitSpeed | 0.75 m/s | Slide-to-crouch threshold |
| SlideSteeringDegrees | 60 degrees/s | Maximum slide steering rate |
| LongJumpHorizontalSpeed | 17 m/s | Fixed horizontal launch speed |
| LongJumpVerticalVelocity | 5.8 m/s | Upward launch speed |
| LongJumpSteeringDegrees | 60 degrees/s | Maximum long-jump steering rate |
| LongJumpMaximumSteeringAngle | 35 degrees | Steering cone around launch direction |
| LongJumpGravityScale | 0.75 | Gravity multiplier during LongJump only |
| LongJumpSlopeLift | 1 | How closely an uphill long jump follows the slope; 0 launches level |
| LongJumpSlopeLiftLimit | 8 m/s | Most upward speed a slope can add; steeper slopes slow the launch instead |
| SlopeTiltRate | 14 | How fast the drawn body tilts to a slope in a slide or crouch; 0 keeps it upright |
| WallJumpKeptSpeed | 8 m/s | Most speed along the wall that a kick keeps |
| WallKickBraking | 55 m/s² | How hard he can slow his flight away from a kicked wall |
| WallReturnAcceleration | 8 m/s² | Once stopped, how hard he can head back to that wall |
| HideBodyDistance (camera) | 1 m | Closer to his body than this, only his shadow is drawn; 0 turns it off |

The long jump has an ideal apex of **0.93 m**, same-height airtime of **0.59 s**, and range of **10.1 m**, including faster gravity on descent. Tapping Space gives the full low arc. An undirected jump from a stationary crouch uses the normal jump.

Current normal tuning is preserved: MoveSpeed 10, Acceleration 55, Deceleration 65, JumpVelocity 10, Gravity 24, TurnSpeed 16, AirAcceleration 55. Wall jumps start at 12.5 m/s upward and 9 m/s outward. Their control lock, recontact cooldown, wall-angle limit and input buffer are adjustable under **Wall Jump** on PlayerController.

## Wall kick

After a kick, steering along or away from the wall is normal and he can brake, but heading back to that wall is weak. This lasts until he lands, touches a different wall, grabs a ledge or is pulled by the tongue.

- **One flat wall cannot be climbed.** Steering straight back returns him about 5.7 m lower each time (it used to gain 2.25 m). He also cannot kick the same wall again from above his last kick, which covers an air dash back. Neighbouring colliders in one plane count as one wall.
- A dash back can still reach a ledge on that wall.
- Two facing walls climb as before. Touching the side wall of an inside corner counts as a different wall.
- Keep WallKickBraking at 45 or more. At 36 he overshoots the top of the 6 m wide shaft in the tutorial, and at 28 the narrower finale shaft too.

## Slopes

An uphill long jump runs along the slope at 17 m/s plus the usual 5.8 m/s upward, so he always leaves the surface with the same low arc. Flat and downhill launches are unchanged.

| Slope | Forward | Up | Time in the air | Rise above takeoff |
| --- | --- | --- | --- | --- |
| Flat | 17 | 5.8 | 0.60 s | 1.0 m |
| 10° | 16.7 | 8.8 | 0.63 s | 2.2 m |
| 20° | 16.0 | 11.6 | 0.65 s | 3.9 m |
| 30° | 13.9 | 13.8 | 0.65 s | 5.3 m |
| 40° | 9.5 | 13.8 | 0.65 s | 5.3 m |

The slope is read 0.4 m ahead of his center. A jump from flat ground further back than that still launches level and lands on the ramp early.

On the ground, leftover upward speed is dropped each tick. Godot refuses to snap to the floor while velocity points up, which used to make the slide flicker after a long jump was caught by a ramp.

## Camera

With a wall close behind him the camera sits about 0.3 m from his center, inside the model. ThirdPersonCamera then draws only his shadow, and shows him again 0.2 m further out than HideBodyDistance. The tongue stays visible.

## Tuning menu

Press **F1** in any level to change movement while playing. Debug builds only.

- It lists every exported number on the player, tongue and camera, so a new export appears by itself. Animation-only groups can be hidden with `HiddenGroups`.
- The top shows how far each move goes with the current values. `MovementReach.cs` runs the real movement rules, and matched the measured player to within 5 cm.
- **Tongue length** buttons set the range in frog lengths of 1.5 m: 0.5x, 1x, 2x, 3x, 5x and the normal 7 m.
- Click the game to play with the menu open, and press Esc to get the mouse back.
- **Save** keeps one set of changes on this computer and **Load saved** brings it back. Changes also survive a level reload, but not closing the game.
- **Copy changes** lists old and new values. The menu never edits the project: make a value permanent in the script or scene, then rerun the checks.

Code: `Game/Scripts/Debug/`. Checks: `MovementMenuRuntimeCheck.gd` and `MovementReachTests.cs`.

## Integration and scope

PlayerMovement owns gameplay state and velocity calculations independently of scene nodes and animation states. PlayerController still reads camera-relative input, assigns Velocity and calls MoveAndSlide. Ground movement faces travel velocity, normal airborne movement faces directional input, and long jumps face their constrained travel. Slides preserve their previous facing behavior.

The capsule and character appearance are unchanged. Because standing and crouching use the same capsule, no separate stand-up clearance query is required. Crouching does not let the character fit through lower gaps in this version.

CrouchEnter takes one sixth of a second. CrouchIdle holds its final pose and CrouchExit reverses it. Quick toggles reverse from the current transition pose. The slide plays over this sequence and blends back to the same held crouch as the frog brakes from 4 to 0.75 m/s at default settings. Jumping interrupts the pose immediately. See [FrogHero](FrogHero.md) for the clips and rebuild steps.

## Files

- `Game/Scripts/Player/PlayerController.cs`: exported tuning, input and gameplay integration, grounded-only visual rotation.
- `Game/Scripts/Player/PlayerMovement.cs`: testable gameplay states, momentum, steering, jumping and recovery.
- `Game/project.godot`: physical Left Shift crouch action; no input conflict found.
- `Tests/Player/CrouchSlideLongJumpTests.cs`: 18 new xUnit cases.
- `Game/Tests/MovementRuntimeCheck.gd` and `.tscn`: opt-in runtime checks with the real player, input map, floor collision and physics. They do not alter the project's main scene.
- `Tests/Player/WallKickAndSlopeTests.cs`: wall return, slope launch and leftover upward speed.
- `Game/Tests/WallJumpRuntimeCheck.gd`, `SlopeSlideRuntimeCheck.gd`, `CameraHideRuntimeCheck.gd`: the same with real input.
- `Docs/Movement.md`: this handoff.

## Verification

- `dotnet build Game/PlayerScene.csproj --no-restore --disable-build-servers`: passed, zero warnings/errors.
- `dotnet test Tests/Platformer.Tests.csproj --no-restore --disable-build-servers`: **85 passed, 0 failed, 0 skipped**. The sandboxed test runner stalled; running outside the sandbox completed successfully.
- Godot MCP ran `res://Tests/MovementRuntimeCheck.tscn` in Godot **4.7.2 Mono**. The Godot log reported **MOVEMENT RUNTIME CHECK PASSED**, with no errors. This checks the physical Left Shift mapping, stationary crouch, running, slide entry/deceleration, long-jump launch velocities, airborne facing, landing recovery and sliding off a ledge. The test exits automatically.

Manual playtesting is still needed for the subjective feel of slide friction, steering and jump range. This implementation is ready for review; animation work is intentionally deferred.

## Midair directional control

Normal jumps and falling turn VisualRoot toward the current camera-relative movement input, using the existing TurnSpeed smoothing. The existing AirAcceleration continues to steer horizontal travel. Releasing all direction buttons retains the last airborne facing. The long jump retains its momentum and steering limits; the long-jump model follows its constrained travel direction. Ground slides retain their previous facing behavior.

AirControlTests covers facing selection and physical air steering; MovementRuntimeCheck presses left and then right during a jump and verifies both velocity and model facing while preserving jump/slide/long-jump checks.

## Moving platforms

- **Leaving one keeps its speed** until he lands, touches a wall that stops it, or the tongue pulls him. Upward speed adds to the jump; a sinking platform takes nothing away. `CarryPlatformSpeed` in `PlayerController.cs`.
- **A held ledge takes him along,** and he can climb, drop or kick off while it moves. `RideLedge` in `PlayerController.Ledge.cs`. Only sliding is followed, not turning.
- `MovingPlatformRuntimeCheck` covers both. `ShuttlePlatform.WaitsForRider` makes a lift wait for him.
