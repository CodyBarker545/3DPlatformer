# Making the world look good

Part of the [art direction](../ArtDirection.md). What we use from the long list of rendering techniques, chosen for our Mobile renderer. **Proposed** until the developer approves the look.

## In the wharf level now

| Technique | Why |
| --- | --- |
| Low warm sun and cool violet-blue fill | Shapes read, and shade has color |
| Regular blue sky (`RegularSky.gdshader`, in `WharfClear.tres`) | Picked 23 December. The painted storm sky (`StormSky.gdshader`) stays for the art menu |
| Depth fog | Lilac, so the far shore fades back instead of going grey. A small contrast and color boost sits on top |
| Cliff shader (`Cliff.gdshader`) | Painted lilac strokes on steep faces, grass wherever the ground is flat, dark and wet near the water |
| ACES tone mapping and light glow | The low sun and lamp feel bright without washing out |
| Regular water (`RegularWater.gdshader`) | Picked 23 December |
| Window panes (`WindowGlow.gdshader`) and lantern glass (`LanternGlow.gdshader`) | Painted lamplight, with short-reach lamps so it falls on the walls too |
| Edge light on the frog (`EdgeLight.gdshader`) | A thin pale edge over skin, sweater and hat, strongest on top, in every level. Set by `EdgeLight` on the player; `strength` and `width` are on the material |
| Smoother, shinier wet surfaces | Tells slick from ordinary at a glance |

## Painted look

Built on the whole wharf, waiting for the developer's playtest. What it does for the look, and what is left: [Art direction](../ArtDirection.md#how-close-are-we-to-the-wharf-painting).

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

## Add next, in this order

1. **Painted textures with dark shade baked in** under lips and at the base. This does the work of ambient occlusion and matters most.
2. **Baked light (LightmapGI)** for soft bounced light in still places. The hoist, buoys and robots stay on live light with light probes.
3. **One or two reflection probes** near the wet deck and water.
4. **Wet planks and puddles:** a mask that lowers roughness and darkens the color.
5. **Decals** for grime, boot scuffs and puddles. At most 8 on one mesh.
6. **Wind** on nets and rope ends with a simple vertex shader.
7. **Ink outline** on the frog and enemies: built, see [Light](Light.md).
8. **MSAA**, and simpler distant models once real props are in.
9. **Color grading** last, one table per zone.

Feel matters as much: coyote time, jump buffering, squash and stretch, camera smoothing, hit pause. Some are built; see [Effects](../Effects.md).

## Leave out

- **Not in our renderer:** SSAO, screen-space reflections, volumetric fog and real-time global illumination (SDFGI). They need Forward+. Compare the two in the [style test](StyleTest.md) before deciding to switch.
- **Too costly or wrong for the look:** ray tracing, path tracing, Nanite-style geometry, FFT oceans, strand hair, film grain, motion blur, chromatic aberration, lens dirt.

## Water

**The old storm water** (`HarbourWater.gdshader`, not in the wharf now): four added-up waves, painted in flat greens that follow the swell, torn white patches on the crests, foam where it meets things, and low shine. Spray bursts against the sea rocks and the boat. Far waves are color only, because real bumps line up into a grid at a distance. It is only a picture; falling in returns him to the checkpoint.

**Clear and sunny, a test (F2 in `StyleTest.tscn`):** the same four waves, see-through in the shallows over a real sandy floor (`Seabed.tscn`), a painted web of light, a bright far band, and foam rings where things break the surface. Files: `SunnyWater.gdshader`, `Seabed.gdshader`, `WaterWeb.png`. It costs the same as the regular water: 2.2 ms a frame at 1080p, against 2.1 to 2.2. Flicker is the same too: 2.84 along the deck and 8.52 across, against 2.85 and 8.45. It is not in the real wharf.

**Physics, later, in this order:**

1. **One wave rule in two places.** A small C# class adds up the same four waves as the shader, from the same numbers and clock, and answers "how high is the water here?" The waves only move up and down, so the answer is exact. True Gerstner waves also slide sideways, which makes that question harder.
2. **Floating things** ask at four points and rise or tilt to match. Start with the boat's picture only and keep its solid shape still, because ledge grabs don't hold on moving things.
3. **The frog swims on the surface:** paddle, jump out, climb out at a ladder or low plank. Diving is a separate decision.
4. **Splash, rings and a wet shine** on the frog.

## Sources

- [Godot: overview of renderers](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html)
- [Endless ocean with buoyancy, Godot forum](https://forum.godotengine.org/t/endless-ocean-with-buoyancy-all-renderes-supported/144369)
- [Ocean3D](https://codeberg.org/alvlp/Ocean3D), an example of waves shared by shader and code
