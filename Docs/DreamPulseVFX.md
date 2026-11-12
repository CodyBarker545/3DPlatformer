# Reused dream-energy pulse visual

The mesh/shader in Scenes/Effects/DreamPulseBlast.tscn is now used by [Antenna Blast](AntennaBlast.md), with range, full width, damage and timing configured on Player/AntennaAttack. It emits near the head/antennae, follows character facing and has no active supporting particle spray.

The old DreamPulseVFX gun/muzzle spawner and scene are removed. The reusable mesh pulse, IDamageable and cone hitbox remain; see DreamPulseCombat.md for physics geometry and occlusion limits.
