# Making the world look good

> **Out of date since 25 December 2026 where it disagrees with the [art direction](../ArtDirection.md#the-look):** soft light, carved surfaces, different shines and rim light replace stepped light, brush strokes, an all-matte finish and outlines. This page describes how the levels look today.

Part of the [art direction](../ArtDirection.md). What we use from the long list of rendering techniques, chosen for our Mobile renderer. This page covers how the wharf is drawn today; lists of what to add are proposed.

## In the wharf level now

| Technique | Why |
| --- | --- |
| Low warm sun and cool violet-blue fill | Shapes read, and shade has color |
| Regular blue sky (`RegularSky.gdshader`, in `WharfClear.tres`) | Picked 23 December. The painted storm sky (`StormSky.gdshader`) stays for the art menu |
| Depth fog | Lilac, so the far shore fades back instead of going grey. A small contrast and color boost sits on top |
| Cliff shader (`Cliff.gdshader`) | Painted lilac strokes on steep faces, grass wherever the ground is flat, dark and wet near the water |
| Filmic tone mapping (setting 2) and light glow | The low sun and lamp feel bright without washing out |
| Regular water (`RegularWater.gdshader`) | Picked 23 December |
| Window panes (`WindowGlow.gdshader`) and lantern glass (`LanternGlow.gdshader`) | Painted lamplight, with short-reach lamps so it falls on the walls too |
| Edge light on the frog (`EdgeLight.gdshader`) | A thin pale edge over skin, sweater and hat, strongest on top, in every level. Set by `EdgeLight` on the player; `strength` and `width` are on the material |
| Smoother, shinier wet surfaces | Tells slick from ordinary at a glance |

## Painted look

Built on the whole wharf, These shaders make the wharf as it looks today. The frog's skin has its own (`FrogSkin.gdshader`); his clothes and the robots use Godot's standard material. The outline is `Ink.gdshader`, on characters only: `InkScenery.tres` has `pixels` at 0 and `InkLid.tres` has `shown` at 0, so scenery gets no line. Raise those two to bring it back.

| Piece | Job |
| --- | --- |
| `PaintedStep.gdshaderinc` | The stepped light. Every painted material includes it |
| `PaintedPicture.gdshader` | A prop with its own full painting, shadows and all. The fish box, painted by `bake_fishbox.py` then `paint_fishbox.py` |
| `PaintedModel.gdshader` | Any other Meshy prop: snaps its picture to six paints, adds sharp strokes, baked shade and worn edges (`<name>_Shade.png` from `bake_shade.py`). `keep` lets the model's own detail through. `roof_above` draws overlapping tin sheets on every slope above that height (the big shed). `clapboard` draws level lapped boards on small far houses |
| `PaintedPlank.gdshader` | The wharf floor: real boards wearing the hand-painted sheet `WharfBoards.png`. Laid by `Tools/build_wharf_boards.gd` over a flat unseen floor |
| `PaintedLid.gdshader` | Lids, planks, shelves, the porch, the loft floor and the hoist: broad tan boards with flaked teal and rubbed edges, matched to the fish boxes, from the same painted sheet as the deck ([before and after](../Images/wharf-lids.jpg)) |
| `PaintedDeck.gdshader` | Posts and other plain blocks: separate boards with gaps, joints and nails, or metal sheets with rivets |
| `PaintedBoards.gdshader`, `RedShedSkin.glb` | Real clapboard on the big and red sheds, and roof sheets on the red one. The big shed's boards carry baked shade in their vertex color (`build_bigshed_skin.py`) |
| `HandMask.png`, `WoodMask.png`, `TinMask.png`, `WetMask.png` | The brushwork: tone, flaking and ink. `HandMask`, cut from the painted boards, is used for wood on the wharf. No color, so one picture paints anything |

- **To change a color,** edit `Tools/paint_wharf_props.py`, run it, then import. It writes the materials, so edits made in Godot to `*Painted.tres` and `Painted*.tres` are lost.
- **Close Godot before running it,** or reload the project after. On 23 December an open editor saved old copies over the new files and dropped the baked shade from eleven props without a word. `PaintedMaterialsCheck` now catches that.
- **The boat has no baked shade** on purpose: the developer likes it as it is.
- **A new prop** needs one line there: six colors found in its picture and the paint each becomes.
- **Slippery things** use `WetMask` with `shine`: pale, smooth, hard white shines. Nothing else gets `shine`.
- **Moving things** need `in_world = false`, or the paint slides across them.
- **The black line on a lid** is the lid's Material Overlay, `InkLid.tres`, so it follows when you resize the lid. Use it on any plain block. Its thickness is `across` and `drop` (0.03 and 0.02 m).
- Rebuild scripts: `paint_masks.py`, `paint_hand_mask.py`, `bake_shade.py` and `build_shed_skin.py` in `SourceAssets/Props/Wharf/scripts/`.

## Add next

The order of work is in the [art plan](../ArtPlan.md#next-in-this-order). Notes for when we get there:

1. **Sharp painted textures** on one shared sheet, with shade baked in under lips and at the base. Baked shade is on every wharf prop but the boat already; sharpness is what is missing.
2. **Baked light (LightmapGI)** for soft bounced light in still places. The hoist, buoys and robots stay on live light with light probes.
3. **One or two reflection probes** near the wet deck and water.
4. **Decals** for grime, boot scuffs and fish scales. At most 8 on one mesh.
5. **Simpler distant models.** Edge smoothing (4x MSAA) is on since 25 December.
6. **Color grading** last, one table per zone.

Already built: puddles, nets and flags in the wind, the ink outline.

Feel matters as much: coyote time, jump buffering, squash and stretch, camera smoothing, hit pause. Some are built; see [Effects](../Effects.md).

## Leave out

- **Not in our renderer:** SSAO, screen-space reflections, volumetric fog and real-time global illumination (SDFGI). They need Forward+, and the look does not need them.
- **Too costly or wrong for the look:** ray tracing, path tracing, Nanite-style geometry, FFT oceans, strand hair, film grain, motion blur, chromatic aberration, lens dirt.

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

Checked 25 December 2026 from their own pages; none is installed or tested here. We use the Mobile renderer, so ones that read the screen or depth picture need care.

| Shader | Licence | Use here | Watch out |
| --- | --- | --- | --- |
| [Grass wind, blades with gusts](https://godotshaders.com/shader/grass-wind-shader-swaying-blades-with-moving-gusts/) | MIT | Grass on cliffs and around the houses | Page says it looks the same on Mobile. Best first try |
| [Fluffy tree leaves](https://godotshaders.com/shader/stylized-fluffy-tree-leaves/) | CC0 | Bushes and trees | Needs a leaf picture from us |
| [Hex tiling](https://godotshaders.com/shader/stochastic-hex-tiling-mikkelsens-adaptation/) | MIT | Hides repeats on cliffs and big ground | Several texture reads a pixel; measure the time |
| [Parallax ice](https://godotshaders.com/shader/parallax-ice-for-fake-depth-to-plane-meshes/) | CC0 | Icebergs and frozen ponds | Written for Godot 3; best on flat faces |
| [Toon water, no textures](https://godotshaders.com/shader/toon-style-3d-water-shader-no-textures-needed/) | CC0 | Foam ideas for the harbour | Reads screen and depth. The developer chose regular water |

Not needed: general toon shaders ([Ultimate](https://godotshaders.com/shader/ultimate-toon-shader/), [Flexible](https://github.com/atzuk4451/FlexibleToonShaderGD-4.0)). Ours already do stepped light and color in the shade, and they would replace our paint.

Take only CC0 or MIT, keep the MIT notice in the file, never use a page's pictures, and add a row to [Asset credits](../AssetCredits.md).
