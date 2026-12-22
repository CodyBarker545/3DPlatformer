# Making the world look good

Part of the [art direction](../ArtDirection.md). What we use from the long list of rendering techniques, chosen for our Mobile renderer. **Proposed** until the developer approves the look.

## In the wharf level now

| Technique | Why |
| --- | --- |
| Low warm sun and cool violet-blue fill | Shapes read, and shade has color |
| Painted sky shader (`StormSky.gdshader`) | Storm breaking up. Also lights the scene and shows in wet surfaces |
| Depth fog | Pushes the far shore back |
| ACES tone mapping and light glow | The low sun and lamp feel bright without washing out |
| Water shader (`HarbourWater.gdshader`) | See below |
| Smoother, shinier wet surfaces | Tells slick from ordinary at a glance |

## Add next, in this order

1. **Painted textures with dark shade baked in** under lips and at the base. This does the work of ambient occlusion and matters most.
2. **Baked light (LightmapGI)** for soft bounced light in still places. The hoist, buoys and robots stay on live light with light probes.
3. **One or two reflection probes** near the wet deck and water.
4. **Wet planks and puddles:** a mask that lowers roughness and darkens the color.
5. **Decals** for grime, boot scuffs and puddles. At most 8 on one mesh.
6. **Wind** on nets and rope ends with a simple vertex shader.
7. **Ink outline** on the frog and enemies, as a slightly larger dark shell.
8. **MSAA**, and simpler distant models once real props are in.
9. **Color grading** last, one table per zone.

Feel matters as much: coyote time, jump buffering, squash and stretch, camera smoothing, hit pause. Some are built; see [Effects](../Effects.md).

## Leave out

- **Not in our renderer:** SSAO, screen-space reflections, volumetric fog and real-time global illumination (SDFGI). They need Forward+. Compare the two in the [style test](StyleTest.md) before deciding to switch.
- **Too costly or wrong for the look:** ray tracing, path tracing, Nanite-style geometry, FFT oceans, strand hair, film grain, motion blur, chromatic aberration, lens dirt.

## Water

**Built:** four added-up waves, darker with depth, foam where it meets things, small wind ripples. It is only a picture; falling in returns him to the checkpoint.

**Physics, later, in this order:**

1. **One wave rule in two places.** A small C# class adds up the same four waves as the shader, from the same numbers and clock, and answers "how high is the water here?" The waves only move up and down, so the answer is exact. True Gerstner waves also slide sideways, which makes that question harder.
2. **Floating things** ask at four points and rise or tilt to match. Start with the boat's picture only and keep its solid shape still, because ledge grabs don't hold on moving things.
3. **The frog swims on the surface:** paddle, jump out, climb out at a ladder or low plank. Diving is a separate decision.
4. **Splash, rings and a wet shine** on the frog.

## Sources

- [Godot: overview of renderers](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html)
- [Endless ocean with buoyancy, Godot forum](https://forum.godotengine.org/t/endless-ocean-with-buoyancy-all-renderes-supported/144369)
- [Ocean3D](https://codeberg.org/alvlp/Ocean3D), an example of waves shared by shader and code
