# Stationary red test enemy

Scenes/Enemies/TestEnemy.tscn is a reusable CharacterBody3D using Scripts/Enemies/TestEnemy.cs and the existing IDamageable interface. It has a bright red CapsuleMesh and matching CapsuleShape3D, both 1.8 m tall with a 0.4 m radius (same as the player's capsule). The root is at the feet; mesh/collision centres are Y=0.9.

Default health is 3 HP. The existing Antenna Blast damage remains 25; DamageUnitsPerHP defaults to 25 on this test enemy, so one normal pulse removes one HP. This is configurable on the enemy and respects the incoming AttackHit.Damage. No damage interface, hitbox, firing control or per-shot hit registry was replaced or duplicated. Existing hitbox deduplication supplies one damage event per blast.

Each successful hit flashes white for 0.12 seconds and adds a 3 m/s horizontal knockback velocity away from the attack origin. GroundDrag=14 slows it to rest; Gravity=24 and MoveAndSlide retain normal collision. At zero HP the enemy stops accepting damage, shrinks/tips its visual mesh for 0.3 seconds, then frees the entire scene. The collision capsule stays unchanged during the reaction. There is no AI, pursuit, wandering, shooting or new final character model.

Collision layer 2 makes enemies visible to the existing Antenna Blast TargetMask. Collision mask 3 checks world/player layer 1 and other enemies on layer 2. Existing player masks remain unchanged. The enemy supports ground/wall collisions during knockback and never moves itself toward a target.

## Test-level layout

Four red instances replace the two pink practice instances in Scenes/Levels/test_level.tscn. The earlier reusable DreamPulseTestTarget scene remains available and is still used by combat tests. Enemy root positions:

| Instance | Position | Purpose |
| --- | --- | --- |
| TestEnemyFront | (-0.05, 0.02, -1.3) | Directly in the initial firing direction |
| TestEnemyEdge | (-0.9, 0.02, -1.9) | Collision volume at the cone edge |
| TestEnemyOutside | (-2.3, 0.02, -1.7) | Outside the cone |
| TestEnemyCovered | (1.15, 0.02, -2.3) | Behind a solid cover panel |

EnemyTestCover is a layer-1 StaticBody3D at (0.7,1.05,-1.8), size (0.35,2.1,0.3). All instances rest on the existing starting platform. Only this level's VisualRoot spawn-facing override points the ant down the -Z course, making the targets visible through the existing camera and directly testable from spawn. The base player scene, movement code, camera and animations are untouched.

Stand at spawn and click three times, waiting for the existing firing recovery between clicks. Front and edge capsules each lose one HP per accepted shot, flash and move slightly back; the third shot removes them. Outside and covered capsules stay at 3 HP. Reload the level to respawn enemies.

## Validation

- dotnet build Game/PlayerScene.csproj --no-restore: 0 warnings, 0 errors.
- dotnet test Tests/Platformer.Tests.csproj --no-restore: 141 passed.
- TestEnemyRuntimeCheck passed headless and through Godot MCP/Mobile rendering. It loads the real test level and fires the real player via the existing input/animation path. It verifies all four spawns are grounded; capsule height and red material; health 3 -> 2 -> 1 -> 0; one event per shot; flash; knockback direction and settling; ground collision; death reaction and removal; outside and occluded immunity; and no autonomous motion. A separate existing-hitbox shot checks knockback against a solid wall.
- Existing DreamPulseHitboxRuntimeCheck, DreamPulseVFXRuntimeCheck, MovementRuntimeCheck and CrouchAnimationRuntimeCheck all passed. AntennaBlastRuntimeCheck verifies the new head-origin attack.
- Temp/test_enemy_render_report.json and Temp/test_enemy_headless_report.json record zero failures. Screenshots: Temp/TestEnemy_Before.png, TestEnemy_Hit.png and TestEnemy_After.png.

## Changed files

Created:
- Game/Scenes/Enemies/TestEnemy.tscn
- Game/Scripts/Enemies/TestEnemy.cs
- Game/Tests/TestEnemyRuntimeCheck.gd and .tscn
- Docs/TestEnemy.md

Modified:
- Game/Scenes/Levels/test_level.tscn
- Docs/DreamPulseCombat.md

Godot generates script UID sidecars and import/build artifacts. Existing combat code, weapon assets, PlayerController and firing animations are unchanged.
