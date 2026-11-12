# Dream Pulse cone hitbox

The active attack is now [Antenna Blast](AntennaBlast.md). A fresh `attack` press starts a brief Godot lean/glow and emits the reused DreamPulseBlast from the existing head-tip bone after a 0.06-second windup. The gun-based event/spawner and firing clips are retired.

## Shared visual and damage timing

Player/AntennaAttack exports range (2.5 m), full width (2.2 m), damage (25) and cooldown (1 s). Width/range derive the shared cone half-angle. The active pulse expands over 0.12 s and fades over 0.12 s. Its physics-owned Age/CurrentReach drives both mesh and hitbox; damage ends after expansion. The reusable standalone pulse scene keeps its existing defaults for generic combat fixtures, while AntennaAttack overrides them per instance.

The hitbox uses the same live antenna emitter transform as the visual and follows character facing, independent of camera direction. It retains a launch snapshot for hit information. There is no movement slowdown or separate damage timer.

## Geometry and physics

A Godot IntersectShape query uses an oriented box enclosing the current finite cone. It finds candidate body and area colliders, with a configurable maximum of 128 shape results per step. A one-time warning identifies saturation. Shape owners map each result to the actual CollisionShape3D, rather than testing the enemy node origin.

The narrow phase alternates closest-point projections onto the mathematical cone and target volume, up to 24 iterations with a 2 mm contact skin. Cone projection reduces the rotationally symmetric finite cone to a 2D axial/radial triangle (sloping side and flat end cap). SphereShape3D, CapsuleShape3D, and rotated BoxShape3D volumes are supported. Capsule/box dimensions and the CollisionShape3D world transform are used. A contact can count even when the target centre lies just outside the cone angle or past the end cap, if its collision volume overlaps. Volumes centred behind the apex are deliberately rejected.

The accepted volume contact supplies a physics ray endpoint from the current muzzle. World bodies block it, including when the ray begins inside a solid shape. The shooter collision RIDs and target collider are excluded. Damageables are resolved on the collider or its nearest IDamageable ancestor; a registry keyed by that ancestor's instance ID prevents multiple body parts/colliders and later physics frames from receiving duplicate damage in one blast. Every new blast owns a fresh registry and unique ShotId.

## Collision layers

- Existing layer 1 (bit mask 1): World and Player. Existing collision layers/masks are unchanged; this is only a descriptive name. ObstacleMask defaults to 1.
- Layer 2 (bit mask 2): Damageable. TargetMask defaults to 2. Queries include bodies and areas.
- Practice targets are nonblocking Area3D nodes on layer 2 with mask 0, so they do not alter player movement.
- All shooter/weapon collision descendants are explicitly excluded. A damageable is also rejected if it is the shooter or belongs to its subtree.

Physics broadphase and ray behavior use Godot's [direct-space queries](https://docs.godotengine.org/en/stable/classes/class_physicsdirectspacestate3d.html) and [ray exclusions](https://docs.godotengine.org/en/stable/classes/class_physicsrayqueryparameters3d.html).

## Damage and practice targets

IDamageable exposes CanReceiveDamage and ReceiveDamage(in AttackHit). AttackHit carries damage, unique shot ID, attacker, current cone origin, normalized direction and volume contact point. Damage is an export on Player/AntennaAttack, default 25, passed into DreamPulseBlast/Hitbox; it is not stored in PlayerController.

DreamPulseTestTarget remains a reusable stationary 100-health fixture with a health label and hit flash. Combat tests still use it. The main test level now uses four red CharacterBody3D TestEnemy instances, replacing its two pink practice instances. These have 3 HP, white hit flash, collision-safe knockback and a temporary death/removal reaction. The existing 25 weapon damage units correspond to one test-enemy HP via a configurable DamageUnitsPerHP=25. See [TestEnemy.md](TestEnemy.md) for layout, spawn facing, controls and validation.

## Debugging

Enable DebugDraw on the Hitbox child in DreamPulseBlast.tscn to draw the actual expanding logical cone in cyan, with depth testing disabled for inspection. It hides after the damaging expansion. DebugLogging prints target name, shot ID, damage and contact per successful hit. Both settings default off. Practice target health and flashes remain visible in normal play.

## Validation

- dotnet build Game/PlayerScene.csproj --no-restore: 0 warnings, 0 errors.
- dotnet test Tests/Platformer.Tests.csproj --no-restore: 141 passed after replacing obsolete gun-state tests with antenna timing/facing cases.
- DreamPulseHitboxRuntimeCheck: passed. Multiple targets and duplicate colliders; volume-edge contact, rotated box and capsule; rear/angle/range rejection; shooter exclusion; wall occlusion on two shots; once-per-shot damage and re-hit on a new shot; expansion arrival; no fade-only damage; cleanup; debug drawing.
- DreamPulseVFXRuntimeCheck: passed. All seven real animation-marker-driven player shots damage a target exactly once. Existing four-direction, running, jumping, follow-character, click/hold, no-queue, filter and cleanup checks pass.
- MovementRuntimeCheck and CrouchAnimationRuntimeCheck: passed.
- The graphical player fixture isolates its scripted controls from native focus/key/mouse input; this prevents captures or desktop interaction from manufacturing extra presses during held-input checks. The normal game window is unaffected.
- Godot MCP rendered the hitbox scenario; Temp/DreamPulseHitbox_debug.png shows the debug volume and target health feedback. Logs/reports are in Temp/hitbox_*.log, Temp/hitbox_runtime_report.json and Temp/mesh_blast_headless_report.json.

## Limitations

Closest-point iteration is an approximation at grazing contacts; the 2 mm skin can accept near-boundary contacts. Unsupported shape types (concave/custom convex mesh, cylinder, etc.) are skipped. Use sphere/capsule/box hit volumes on enemies. Uniform positive physics shape scale is recommended; nonuniform scaled primitives do not guarantee a nearest Euclidean projection. Very large shapes centred behind the muzzle are rejected even if an edge crosses the apex.

LOS uses one representative contact ray per collider. Partial exposure can be conservatively blocked when that point is covered. The logical shape is an ideal flat-capped cone, matching the visual axis, expansion, range and half-angle; shader ripple, rounded tip and translucent edges are cosmetic. Queries are discrete physics samples, not continuous collision sweeps. Candidate count is capped and tunable. These limits are explicit rather than relying on collisions with the visual mesh.

## Changed files

Created:
- Game/Scripts/Combat/DreamPulseCone.cs
- Game/Scripts/Combat/ShotHitRegistry.cs
- Game/Scripts/Combat/IDamageable.cs
- Game/Scripts/Combat/DreamPulseHitbox.cs
- Game/Scripts/Combat/DreamPulseTestTarget.cs
- Game/Scenes/Combat/DreamPulseTestTarget.tscn
- Game/Tests/DreamPulseHitboxRuntimeCheck.gd and .tscn
- Tests/Combat/DreamPulseConeTests.cs
- Docs/DreamPulseCombat.md

Modified:
- Game/Scripts/Effects/DreamPulseBlast.cs
- Game/Scripts/Effects/DreamPulseVFX.cs
- Game/Scenes/Effects/DreamPulseBlast.tscn
- Game/Scenes/Levels/test_level.tscn
- Game/project.godot
- Game/Tests/DreamPulseVFXRuntimeCheck.gd
- Docs/DreamPulseVFX.md
- Docs/WeaponAnimation.md

Godot generates script UID sidecars and normal import/build artifacts.
