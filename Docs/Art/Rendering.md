# Making the world look good

How the old wharf was painted is in the [archive](../Archive/Look/WharfArt.md).

Part of the [art direction](../ArtDirection.md). The game runs on [Forward+](AtmosphereBayLevel.md#forward-first) since 29 December 2026. Lists of what to add are proposed.

## Add next

What art there is to do is on the [roadmap](../Roadmap.md#art). Notes for when we get there:

1. **Sharp painted textures** on one shared sheet, with shade baked in under lips and at the base. Baked shade is on every wharf prop but the boat already; sharpness is what is missing.
2. **Baked light (LightmapGI)** for soft bounced light in still places. The hoist, buoys and robots stay on live light with light probes.
3. **One or two reflection probes** near the wet deck and water.
4. **Decals** for grime, boot scuffs and fish scales.
5. **Simpler distant models.** Edge smoothing is 2x MSAA since the move to Forward+.
6. **Color grading** last, one table per zone.

Already built: puddles, nets and flags in the wind.

Feel matters as much: coyote time, jump buffering, squash and stretch, camera smoothing, hit pause. Some are built; see [Effects](../Effects.md).

## Polish a level for speed

Do this whenever a level gets its art, and again before calling it done. **Keep the detail near the camera and save far away.** Aim: 60 fps while moving, so slow frames under 16.7 ms.

1. **Measure first,** with the game and editor closed. The tool lists the heaviest meshes and times a glide through the level:
   `Godot --path Game --script ../Tools/measure_level.gd -- SCENE START END LOOK` (example at the top of `Tools/measure_level.gd`). A still camera hides the slow frames.
2. **Anything placed many times needs simpler versions for far away.** Look for "NO" beside a mesh of several hundred triangles or more. Import settings make them ("Generate LODs"); script-built meshes need them baked.
3. **Lower `lod_bias` on repeated scenery,** not on the frog, hooks, landings or enemies. In the village: rock faces 0.2, spruce 0.3. Compare the same view at 4, 8, 14, 22 and 40 m: no difference at 4 m, and no visible jump when walking up to it.
4. **Small plants cast no shadow** and stop at a distance: ferns 26 m, bushes 48 m, grass and flowers about 56 m.
5. **Plants must never seem to grow.** Keep their full height and fade pixels in (32 to 56 m in the village). Never scale them with distance. Keep a patch alive until its nearest plant has faded (`finish_bed` in `BankGrass.gd`), and match the ground color to the grass. Check by running across open ground both ways.
6. **Then look at light and effects.** In the village these cost more than any group of models: contact shade and bounced light take about 3 ms, all props and houses at most 0.7. Settings are in [Light and atmosphere](AtmosphereBayLevel.md#forward-first).
7. **Measure again,** check shimmer, run the level's checks, and write the new times on the level's page.

## Leave out

- **Changed 29 December 2026:** ambient occlusion, indirect light, screen reflections and volumetric fog are back in play. The game now runs on Forward+; the village uses the first two ([details](AtmosphereBayLevel.md#forward-first)). SDFGI stays out.
- **Too costly or wrong for the look:** SDFGI, ray tracing, path tracing, Nanite-style geometry, FFT oceans, strand hair, film grain, motion blur, chromatic aberration, lens dirt.

## Water

**The old storm water** (`HarbourWater.gdshader`, not in the wharf now): four added-up waves, painted in flat greens that follow the swell, torn white patches on the crests, foam where it meets things, and low shine. Spray bursts against the sea rocks and the boat. Far waves are color only, because real bumps line up into a grid at a distance. It is only a picture; falling in returns him to the checkpoint.

**Clear and sunny, a test that was never picked or turned down (F2 in `StyleTest.tscn`):** the same four waves, see-through in the shallows over a real sandy floor (`Seabed.tscn`), a painted web of light, a bright far band, and foam rings where things break the surface. Files: `SunnyWater.gdshader`, `Seabed.gdshader`, `WaterWeb.png`. It costs the same as the regular water: 2.2 ms a frame at 1080p, against 2.1 to 2.2. Flicker is the same too: 2.84 along the deck and 8.52 across, against 2.85 and 8.45. It is not in the real wharf.

**Physics, later, in this order:**

1. **One wave rule in two places.** A small C# class adds up the same four waves as the shader, from the same numbers and clock, and answers "how high is the water here?" The waves only move up and down, so the answer is exact. True Gerstner waves also slide sideways, which makes that question harder.
2. **Floating things** ask at four points and rise or tilt to match. Start with the boat's picture only and keep its solid shape still, because ledge grabs don't hold on moving things.
3. **The frog swims on the surface:** paddle, jump out, climb out at a ladder or low plank. Diving is a separate decision.
4. **Splash, rings and a wet shine** on the frog.

## Sources

- [Godot: overview of renderers](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html)
- [Endless ocean with buoyancy, Godot forum](https://forum.godotengine.org/t/endless-ocean-with-buoyancy-all-renderes-supported/144369)
- [Ocean3D](https://codeberg.org/alvlp/Ocean3D), an example of waves shared by shader and code

## Free shaders worth borrowing

Checked 25 December 2026 from their own pages; none is installed or tested here. We used the Mobile renderer then, so ones that read the screen or depth picture need care.

| Shader | Licence | Use here | Watch out |
| --- | --- | --- | --- |
| [Grass wind, blades with gusts](https://godotshaders.com/shader/grass-wind-shader-swaying-blades-with-moving-gusts/) | MIT | Grass on cliffs and around the houses | Page says it looks the same on Mobile. Best first try |
| [Fluffy tree leaves](https://godotshaders.com/shader/stylized-fluffy-tree-leaves/) | CC0 | Bushes and trees | Needs a leaf picture from us |
| [Hex tiling](https://godotshaders.com/shader/stochastic-hex-tiling-mikkelsens-adaptation/) | MIT | Hides repeats on cliffs and big ground | Several texture reads a pixel; measure the time |
| [Parallax ice](https://godotshaders.com/shader/parallax-ice-for-fake-depth-to-plane-meshes/) | CC0 | Icebergs and frozen ponds | Written for Godot 3; best on flat faces |
| [Toon water, no textures](https://godotshaders.com/shader/toon-style-3d-water-shader-no-textures-needed/) | CC0 | Foam ideas for the harbour | Reads screen and depth. The developer chose regular water |

Not needed: general toon shaders ([Ultimate](https://godotshaders.com/shader/ultimate-toon-shader/), [Flexible](https://github.com/atzuk4451/FlexibleToonShaderGD-4.0)). Ours already do stepped light and color in the shade, and they would replace our paint.

Take only CC0 or MIT, keep the MIT notice in the file, never use a page's pictures, and add a row to [Asset credits](../AssetCredits.md).
