# Antenna Blast

Left mouse button now performs a short antenna attack using the `attack` Input Map action. One fresh press produces one blast; holding never repeats and presses during attack/cooldown are consumed without queuing. Movement remains controlled by the existing PlayerController, with no attack speed stop or camera aiming.

## Configuration

Select Player/AntennaAttack in Scenes/Player/PlayerController.tscn. Exported defaults:

| Setting | Default |
| --- | --- |
| Range | 2.5 metres |
| Width | 2.2 metres full diameter at maximum reach |
| Damage | 25 existing damage units |
| Cooldown | 1 second, measured from accepted press |
| Windup | 0.06 seconds |
| Recovery | 0.20 seconds |
| Expansion / fade | 0.12 / 0.12 seconds |
| Temporary lean | 6 degrees |

Width/range derive the cone half-angle (about 23.75 degrees), keeping the reused visual and hitbox synchronized. Test enemies still convert 25 damage units to one of their 3 HP. Cooldown never becomes shorter than the lean/recovery sequence. An edge released between physics ticks still starts an attack.

## Modular implementation

AntennaAttack owns input, timing and emission as a separate player child. AntennaAttackState is native-engine-independent C# for edges, cooldown and lean envelope. AntennaAttackPose is a temporary Godot SkeletonModifier3D: it applies a small additive rotation to the existing Spine2 bone, then blends its influence back to zero. Locomotion continues underneath; no animation keys, skin weights or rest bones change. There are no independent antenna bones to keyframe, so this head/spine cue and a small antenna glow serve as the replaceable prototype animation.

The emitter follows the existing HeadTop_End bone, near the antenna tips, with a small exported offset. Its position follows the final skeleton update; its forward axis is the normalized horizontal +Z of VisualRoot. The camera never supplies attack direction. The short mesh pulse follows this emitter and character turns throughout its lifetime.

The existing DreamPulseBlast mesh/shader and DreamPulseHitbox are reused. Supporting particle emitters are disabled for this attack. The hitbox retains physics broadphase, sphere/capsule/box volume tests, wall raycasts, shooter exclusion, per-target once-per-blast registry and IDamageable damage. The same physics-owned pulse Age/CurrentReach drives the visual and hitbox. Finished art can replace the reused pulse mesh/material and temporary lean without changing movement or damage architecture.

## Gun removal and preservation

The active imported DreamAnt.glb was restored from the verified pre-gun backup. Before replacement, all eight locomotion animation definitions, character nodes/meshes/skins and the original binary prefix were verified equal to the current character. The gun model, glass, muzzle/grip attachment hierarchy and Weapon_Fire/Weapon_Hold_Pose clips are gone from the active import. The character's geometry, UVs, rig and original motion clips are unchanged.

Removed runtime components: WeaponAnimationState, WeaponAimModifier, DreamPulseVFX gun spawner/scene, gun-specific state tests and WeaponAnimationRuntimeCheck. Removed AnimationTree branches: Carry/WeaponHold, CrouchCarry, WeaponFire, FireSeek and FireClock, including their bone filters. The original Movement state machine resource and its transitions are byte-for-byte unchanged; its existing MovementClock remains for jump-apex holds. PlayerController contains only movement/locomotion again. The movement physics code through MoveAndSlide is verified unchanged.

Gun assets and retired code are archived outside the Godot project at SourceAssets/Characters/DreamAnt_Armed/RetiredGunAttack. Original Blender files remain untouched. The preservation report is Temp/antenna_character_preservation.json.

Preserved clips: Idle, Running, Jump_Start, Jump_Rise, Falling, Landing, CrouchIdle, CrouchToStand. Existing slide and long-jump behavior continue using their original locomotion setup.

## Practice level

The test level still starts facing down the -Z course. Red targets were moved into antenna range with separation for knockback: front (-0.05,0.02,-1.3), edge (-0.9,0.02,-1.9), outside (-2.3,0.02,-1.7), covered (1.15,0.02,-2.3). Cover is at (0.7,1.05,-1.8), size (0.35,2.1,0.3). Three clicks from spawn defeat front and edge enemies; outside and covered enemies remain unharmed. Removing cover in the automated check makes the covered enemy hittable, verifying that the barrier is responsible.

## Validation

- C# build: 0 warnings/errors.
- xUnit: 141 passed. Obsolete gun-state cases were replaced with antenna press/hold, short-tap, busy input, cooldown boundary, timing, recovery, cardinal facing and width/range tests. Existing locomotion and hit-detection geometry tests pass.
- AntennaBlastRuntimeCheck: passed headless and Godot MCP rendered/Mobile. Eight attacks/eight damage events; four directions; camera-independent facing; antenna-origin attachment; held/busy input; no spray; pose recovery; short-range rejection; running, jump/fall, crouch, slide and long jump; cleanup; gun model and clip removal.
- Existing MovementRuntimeCheck, CrouchAnimationRuntimeCheck and DreamPulseHitboxRuntimeCheck: passed.
- Adapted TestEnemyRuntimeCheck: passed headless and rendered. Three-hit death, knockback, stationary unhit targets, higher-origin cover blocking, damage after cover removal, and ground/wall collisions.
- Runtime reports/captures are in Temp/antenna_* and Temp/test_enemy_*.

Limitations: the lean/glow are temporary, not a finished authored animation. The reused ideal cone still has documented volume-contact and single-ray occlusion approximations; see DreamPulseCombat.md. The prototype remains a single short attack with no inventory, projectiles, combos or enemy AI.

## Changed files

Created: Game/Scripts/Combat/AntennaAttack.cs, AntennaAttackState.cs, AntennaAttackPose.cs; Tests/Combat/AntennaAttackStateTests.cs; Game/Tests/AntennaBlastRuntimeCheck.gd/.tscn; Docs/AntennaBlast.md.

Modified: Game/Assets/Characters/DreamAnt/DreamAnt.glb; Game/Scripts/Player/PlayerController.cs; Game/Scripts/Effects/DreamPulseBlast.cs (source-anchor terminology); Game/Scenes/Player/PlayerController.tscn; Game/project.godot; Game/Scenes/Levels/test_level.tscn; Game/Tests/TestEnemyRuntimeCheck.gd; Game/Tests/DreamPulseVFXRuntimeCheck.gd (compatibility entry point to antenna test); Docs/DreamPulseCombat.md, DreamPulseVFX.md, WeaponAnimation.md and TestEnemy.md.

Removed from active project: Game/Scripts/Player/WeaponAnimationState.cs; Game/Scripts/Player/WeaponAimModifier.cs; Game/Scripts/Effects/DreamPulseVFX.cs; Game/Scenes/Effects/DreamPulseVFX.tscn; Tests/Player/WeaponAnimationStateTests.cs; Game/Tests/WeaponAnimationRuntimeCheck.gd/.tscn and corresponding UIDs. Godot generates new script UID/import/build files.

