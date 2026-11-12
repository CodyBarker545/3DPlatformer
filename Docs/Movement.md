# Crouch, slide and long jump

## Controls and transitions

- Hold **Left Shift** while stationary or below slide entry speed: enter **Crouching**. Movement input cannot accelerate the player; existing momentum brakes with normal deceleration. Release Shift to return to **Normal**.
- Hold Left Shift at or above **4 m/s**: enter **Sliding**, preserving the exact horizontal velocity and visual facing on entry. Steering turns the velocity gradually; the character's facing stays fixed. On subsequent ticks, friction reduces speed on flat ground.
- At **0.75 m/s** or less, sliding becomes crouching while Shift remains held. Releasing Shift exits to Normal with velocity preserved on that frame; normal acceleration/braking resumes on the next physics tick.
- Press **Space during a grounded slide**: enter **LongJump**. Launch uses the normalized current slide velocity, regardless of current WASD input or camera orientation. Horizontal velocity is set to 11 m/s, never added to existing speed; upward velocity is set to 7 m/s.
- In LongJump, steering turns velocity at up to 60 degrees/second within 35 degrees of the original launch direction. With no input, horizontal momentum is retained. Collision-adjusted speed is used on subsequent ticks, so hitting a wall does not restore launch speed.
- LongJump ends when a double jump is accepted or on the first grounded movement tick after landing. Normal movement brakes or steers the remaining momentum; holding Shift on landing can instead enter a new slide. Existing Landing animation starts on the contact edge.
- Leaving a ledge while sliding exits Sliding. It cannot trigger a long jump in midair. The ordinary one-use air jump remains available.
- Press Space again during either a normal jump or a long jump to double-jump. This ends LongJump, restores normal gravity, applies the existing 7 m/s upward boost and horizontal braking, and limits horizontal movement until landing. Only one double jump is available per airtime; further presses are ignored until landing. Just-pressed jump input prevents holding Space from retriggering jumps.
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
| LongJumpHorizontalSpeed | 11 m/s | Fixed horizontal launch speed |
| LongJumpVerticalVelocity | 7 m/s | Upward launch speed |
| LongJumpSteeringDegrees | 60 degrees/s | Maximum long-jump steering rate |
| LongJumpMaximumSteeringAngle | 35 degrees | Steering cone around launch direction |
| LongJumpGravityScale | 0.8 | Gravity multiplier during LongJump only |

With the requested launch values, a gravity scale of 0.8 gives an ideal apex of approximately **1.28 m**, same-height airtime **0.73 s**, and range **8.02 m**. Current normal jumps have ideal apex **2.08 m**, airtime **0.83 s**, and full-speed range **7.08 m**. Actual results depend on discrete physics, collisions and takeoff position. The long jump is lower, with greater horizontal range; normal gravity remains 24 m/s².

Current normal tuning is preserved: MoveSpeed 8.5, Acceleration 55, Deceleration 65, JumpVelocity 10, Gravity 24, TurnSpeed 16, AirAcceleration 55. Existing air-jump tuning remains upward velocity 7 and horizontal factor 0.1.

## Integration and scope

PlayerMovement owns gameplay state and velocity calculations independently of scene nodes and animation states. PlayerController still reads camera-relative input, assigns Velocity and calls MoveAndSlide. Ground movement faces travel velocity, normal airborne movement faces directional input, and long jumps face their constrained travel. Slides preserve their previous facing behavior.

The capsule and character appearance are unchanged. Because standing and crouching use the same capsule, no separate stand-up clearance query is required. Crouching does not let the character fit through lower gaps in this version.

The existing Locomotion, JumpStart, JumpRise, Falling and Landing states remain intact. Crouching and sliding both play CrouchEnter (CrouchToStand backward), looping CrouchIdle, and CrouchExit (CrouchToStand forward). Entry starts immediately when a running slide begins, with a 0.22-second transition. Quick toggles reverse from the current transition pose. Jumping interrupts crouch immediately; landing finishes before entering crouch. LongJump uses the existing jump/falling/landing sequence, starting JumpStart once on launch. Dedicated slide/long-jump clips remain future work. See `CrouchAnimations.md` for the imported crouch clips and validation.

## Files

- `Game/Scripts/Player/PlayerController.cs`: exported tuning, input and gameplay integration, grounded-only visual rotation.
- `Game/Scripts/Player/PlayerMovement.cs`: testable gameplay states, momentum, steering, jumping and recovery.
- `Game/project.godot`: physical Left Shift crouch action; no input conflict found.
- `Tests/Player/CrouchSlideLongJumpTests.cs`: 18 new xUnit cases.
- `Game/Tests/MovementRuntimeCheck.gd` and `.tscn`: opt-in runtime checks with the real player, input map, floor collision and physics. They do not alter the project's main scene.
- `Docs/Movement.md`: this handoff.

## Verification

- `dotnet build Game/PlayerScene.csproj --no-restore --disable-build-servers`: passed, zero warnings/errors.
- `dotnet test Tests/Platformer.Tests.csproj --no-restore --disable-build-servers`: **85 passed, 0 failed, 0 skipped**. The sandboxed test runner stalled; running outside the sandbox completed successfully.
- Godot MCP ran `res://Tests/MovementRuntimeCheck.tscn` in Godot **4.7.2 Mono**. The Godot log reported **MOVEMENT RUNTIME CHECK PASSED**, with no errors. This checks the physical Left Shift mapping, stationary crouch, running, slide entry/deceleration, long-jump launch velocities, airborne facing, double jumping from a long jump, landing recovery, ordinary double jumping and sliding off a ledge. The test exits automatically.

Manual playtesting is still needed for the subjective feel of slide friction, steering and jump range. This implementation is ready for review; animation work is intentionally deferred.

## Midair directional control

Normal jumps, falling and air jumps now turn VisualRoot toward the current camera-relative movement input, using the existing TurnSpeed smoothing. The existing AirAcceleration continues to steer horizontal travel. Releasing all direction buttons retains the last airborne facing. Jump heights/gravity, air-jump braking and long-jump momentum/steering limits are unchanged; the long-jump model follows its constrained travel direction. Ground slides retain their previous facing behavior. The antenna blast follows the character when turning in a jump.

AirControlTests covers facing selection and physical air steering; MovementRuntimeCheck presses left and then right during a jump and verifies both velocity and model facing while preserving jump/slide/long-jump checks.
