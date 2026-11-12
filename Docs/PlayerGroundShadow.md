# Player ground-location shadow

PlayerController.tscn now contains an independent GroundShadow child using PlayerGroundShadow.cs. It projects a soft elliptical blob straight down onto the actual surface under the ant, providing a landing-location cue during jumps. It does not change movement, animations, combat, lighting or camera behavior.

Each physics tick after MoveAndSlide, one ray finds the nearest world body under the player's feet (up to 25 m). Player collision RIDs are excluded and areas/enemy layer 2 are ignored. The projection follows the hit point and surface normal, rather than inheriting the player's jump height or facing rotation. No eligible ground means the marker hides.

The visible marker is a native Godot Decal with one shared procedural 128x128 radial alpha texture. It clips naturally at mesh edges and gaps, follows raised/moving platforms, and aligns to slopes. A thin projection volume and normal fading avoid painting vertical surfaces. It becomes slightly larger/softer with height while remaining visible. Existing directional-light shadows are retained.

Configure Player/GroundShadow:

- Enabled: true
- Radius: 0.5 m (slightly elliptical)
- Opacity: 0.65
- ProjectionDistance: 25 m
- GroundMask: physics layer 1 (world; own colliders excluded)
- ReceiverMask: visual layer 1

The projector uses [Godot Decal](https://docs.godotengine.org/en/stable/classes/class_decal.html), supported by the project's Mobile renderer. Compatibility renderer does not draw native decals. The cue is visible when the landing surface is in the camera view; the camera itself was not changed.

Validation: C# build has 0 warnings/errors; all 155 xUnit tests pass. PlayerGroundShadowRuntimeCheck passes headless and rendered: standing, self-exclusion, ordinary jump, shadow remaining at ground level, horizontal following, raised and moving platforms, slope alignment, gaps, disabling/re-enabling. A rendered on/off pixel comparison without directional-light shadows measures a clear ground darkening (about 0.24 luminance). The fixture tilts the existing camera downward for ground inspection; normal gameplay camera settings are unchanged. MovementRuntimeCheck also passes.

Artifacts: Temp/PlayerGroundShadow_Jump.png, Temp/PlayerGroundShadow_ComparisonOff.png, Temp/ground_shadow_render_report.json and Temp/ground_shadow_headless_report.json.

Created: Game/Scripts/Player/PlayerGroundShadow.cs, Game/Tests/PlayerGroundShadowRuntimeCheck.gd/.tscn, Docs/PlayerGroundShadow.md. Modified: Game/Scenes/Player/PlayerController.tscn. Godot may generate normal script UID/import sidecars.
