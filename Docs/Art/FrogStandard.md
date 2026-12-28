# Bring the world up to the frog

The developer liked the [handcrafted Newfoundland direction](../ArtDirection.md#a-handcrafted-newfoundland-adventure) and the plan below on 27 December 2026. The frog stays as he is. The strongest props already work beside him. The next test is how they fit together during play.

## The standard

Every model is judged beside the frog, from the play camera, in sun and in shade.

| Material | Should look like |
| --- | --- |
| Frog skin | Smooth, wet highlights, subtle bumps |
| Sweater | Soft, chunky knit |
| Sou'wester, rubber | Deep color, broad reflections |
| Wood | Rounded edges, little grain, wear in chosen places: salt, damp, sun bleach, chipped paint. Not clean new toy wood |
| Metal | Sharper highlights, worn edges |
| Rock | Separate chunky blocks and slabs. Broad colored planes, big round edges, a few deep cracks, dark undersides |
| Grass | Soft color masses with some solid clumps, on a thick rounded cap |
| Trees | Wind-shaped evergreen profiles in loose groups, with gaps for landmark views |
| Shrubs | Low overlapping crowns, dark green interiors and lighter tips, with sparse blooms and ferns at the base |

- **Consistent materials, selective detail.** Match the pot's scale of wear and carving on nearby gear. Simplify background shapes and keep floors quiet. Give the frog room to stand out.
- **Three sizes of shape.** Large outline, middle shapes (shelves, overhangs, broken parts), small cracks and flowers. Our cliffs lack the middle.
- **Brightness in order:** frog, next landing, target or enemy, goal, scenery. Check in gray. Calm far windows and busy textures.
- **Nothing floats.** Shade, plants and wear where houses, posts and barrels meet the ground.
- **Broad color changes in grass:** cooler green, olive, straw, darker by the houses. Not lime all over.
- **Something in the distance:** headland, rocks offshore, rows of spruce, a livelier sea.
- **Avoid:** heavy outlines, brush strokes, photo surfaces, strong bloom, lots of screen effects.

## The plan

The agreed [bay layout](../VillageLevel.md#new-layout-the-bay-shape-agreed-27-december-2026) replaces the old village layout. Reuse the successful foliage trial and develop the remaining landscape parts independently while the bay greybox is tested. The following is the recommended art work order.

| # | Job | Notes |
| --- | --- | --- |
| 1 | **Rock kit and cliff** | Highest art priority. [Eight pieces](PropRecipe.md#the-rock-kit), using existing rock assets. Build a genuinely sculpted 15 m cliff with rounded edges, overlapping slabs, recesses, uneven silhouette and broad painted planes. Compare with StageBank and get feedback before scaling up. |
| 2 | **Turf and grass** | Thick rounded caps over rock, soft green/olive/straw transitions, sparse SimpleGrassTextured beds and clear landing edges. |
| 3 | **Bay landforms** | After greybox review, give individual hills, headlands, terraces and paths distinct rolling contours. Test scenery exaggerated 25 to 40 percent while preserving playable dimensions and checking camera clearance. |
| 4 | **Foliage reuse** | Adapted MegaKit trees are a promising fit. Revised shrubs are a promising baseline. Reuse their materials, retain airy tree groupings and sparse flowers, check roots and lane clearance. Refine trunk and canopy shapes where needed. |
| 5 | **Water and shoreline** | Broad color areas, chunky broken foam, wet rock feet, ripples round posts and hulls. |
| 6 | **Composition and atmosphere** | Frame landmarks with planting, establish distinct distant hills, and test subtle coastal haze, gulls and wind-driven details. |
| 7 | **Ground contact, lighting and reactions** | After layout settles, test contact shade and baked lighting on a small section, and [things that react](../Effects.md#the-world-reacts). |

**The land has its own page now:** [Terrain](Terrain.md) details rows 1 to 4, 6 and 7, with a small test place to do first.

**Review in play:** the same views in sun, shade, a run and a jump, in gray at quarter size, then flicker and frame rate. The developer plays it before it becomes the reference for other levels.

**Repeatable camera checks.** Use [take_picture.gd](../Studio/orchestrator.md#take-a-picture-from-the-game) with `Village`. At `at=-28,0.4,2.5 turn=40` the slope hid the frog. At `at=-26.5,0.2,11.4 turn=-127` it covered his legs. At `at=-32,16.45,-5.6 turn=-83` the yellow roof barely showed. These were forced views. Check them during normal movement too.

**Starting ridge sample.** Run Village, face the lighthouse and press O to compare the [existing view](../Images/hall-before.jpg) with [the revised meadow](../Images/ridge-coast.jpg) and [side view](../Images/ridge-side.jpg). O toggles the whole preview. Only a 12 × 12 m area gets extra planting. Pink and violet lupins stand in for fireweed among daisies, buttercups and grass. The [first planting](../Images/hall-start.jpg) kept its flowers. Curved blades with dark roots now grow over broken green and straw patches. The near wall has tilted seams and lichen. Across the bay overlapping slabs break up the Terrain3D slope and the sea arch. All added scenery is visual only. Keep the sample opt-in pending review.

`VillageGround/RidgePreview` loads `OpenHall.tscn` on demand. To regenerate the backdrop, run `python Tools/art/open_hall.py` then Godot .NET with `--path Game --rendering-method gl_compatibility --script ../Tools/art/bake_open_hall.gd` from the project root. This overwrites the generated regions and spruce, including any brush changes.

**Terrain tools.** The finished rock look comes from the rock kit, no longer from a script that bends one long wall. The village mesh and grass masks stay for the ground he walks on. [TerraBrush](https://godotengine.org/asset-library/asset/2700) uses a heightmap, so undercuts would still need separate meshes.

## What was built

Built and checked on 26 December 2026. The developer has seen the lobster pot, not yet judged the rest in play. It covers the whole village, because the light, ground and wood are shared.

| Job | What | Where to change it |
| --- | --- | --- |
| Light | The village's own air: contrast 1.08, saturation 1.12, softer blue shade, light haze. `WharfClear.tres` is untouched | `Game/Scenes/Levels/VillageAir.tres` |
| Light | The frog's own light: only he is on its layer. 0.15 in the sun, 1.3 in shade | `FrogFill` in `VillageGround.tscn` |
| Light | Windows glow half as much | `glow` in `Tools/art/build_dressing.py` and `VillageHouse.gdshader` |
| Materials | Grey posts, hook stands and planks wear weathered timber, matched by the name of the greybox color | `Finished` on `Ground` in `VillageGround.tscn` |
| Materials | The wharf floor has salt and damp in broad patches. Both are off by default in the shared shader | `VillageDeck.tres` |
| Terrain | Grass in cool green, olive and straw patches; a duller lip | `Turf.gdshader` |
| Terrain | Broken sandstone faces, fallen stones at the banks, low rocks in the tide and tufted turf edges. The greybox still supplies collision. | `sandstone()` and `lip()` in `Tools/art/village_ground_mesh.py`. Use `-- coast` to rebuild `VillageRock.glb` and `VillageLips.glb` together or `-- rock` for rock alone. |
| Contact | Soft dark ground round the foot of every house | `FootShade.tres` |
| Composition | Three capes, rocks offshore, spruces in clumps, a moving sea with foam | `Tools/art/village_far.py`, `VillageSea.tres` |
| Life | Washing, smoke, boats on the swell, gulls, pots stacked by the teal shed, a leaning fence | `VillageLife.tscn` |
| Props | The lobster pot, made new to this standard and placed nine times ([before and after](../Images/lobster-pot-frog-standard.jpg)). **How to do the others: [the prop recipe](PropRecipe.md)** | `Tools/art/props/CarvedPot.py`, `CarvedProp.gdshader` |
| Contact | A soft dark patch under a prop on a level floor, for props that ask for it | `PropShade.tres`, `shade` in `build_dressing.py` |

**Coast trial, 27 December.** The developer liked the improvement from the [old wall](../Images/red-slope-before.jpg) to the [first slabs](../Images/red-slope-after.jpg) but wanted more. The second pass varies the size and pitch of the stone faces across the village, cools the shale and breaks up the turf. See [the wharf](../Images/coast-wharf.jpg), [running up to the bank](../Images/coast-run.jpg) and [the tide line](../Images/coast-beach.jpg). The waterline rocks are scenery. Check that they do not suggest a safe landing. The two obstructed camera angles above still need separate attention.

**Outport scenery trial.** See the [start](../Images/outport-start.jpg), [arch](../Images/outport-arch.jpg), [wharf run](../Images/outport-run.jpg), [shore](../Images/outport-shore.jpg) and [house](../Images/outport-house.jpg). In `VillageGround.tscn`, `Land/Trees` now instances `Assets/Props/Outport/OutportNature.tscn`. Wind-bent pines frame the lighthouse. Low shrubs use overlapping crowns with outward-facing normals, dark centres and lighter tips. Only some groups flower. Keep them off the dirt lane and check the view from under the red house. `NeedleGate.tscn` is a distant sea arch. `StageBank.tscn` fits eight sandstone slabs against 15 m of the wharf bank. Both are reusable scenery with no collision. Keep the existing playable ground underneath the bank. The new materials keep their colours in both C modes.

**Review outcome.** The developer liked the trees fairly well, wanted the original bushes improved, then said "looking better" after the bush revision. The [red-house path](../Images/outport-house.jpg) and [wharf run](../Images/outport-run.jpg) are the working foliage references. The final shrub pass passed all 44 village art checks with graphics enabled. Full landscape approval remains pending.

The game uses baked resources. To rebuild from the Standard archive, run Godot with `--headless --path Game --script ../Tools/art/build_outport_kit.gd -- "<path to zip>"`. For placement changes edit `Tools/art/lay_outport.gd` and run it with the same flags without the zip argument. This overwrites the three Outport scenes. Recheck planting heights when moving to the new bay.

**Bank planting trial.** [Under the house](../Images/bank-house.jpg), [on the run](../Images/bank-run.jpg) and [from the beach](../Images/bank-beach.jpg). In `VillageGround.tscn`, `Land/BankGrass` uses [SimpleGrassTextured 2.1.2](https://github.com/IcterusGames/SimpleGrassTextured) for bent grass, taller seed heads and broad dock leaves. Lupins use the village flower material. The grass moves in wind only. The hanging turf is still part of the cliff lip.

`BankGrass.gd` chooses groups from the same tested sites as `VillageGrowth`. Change density, height, stiffness and fade distances on the node. Play the slope in both directions to check for shimmer and loss of the landing edge before extending the planting to other areas.

**Not done:** baked light, and the light probes that go with it.

**Baked light needs:** second texture coordinates on every baked model, real meshes in place of greybox shapes, light probes for the frog and robots, and a layout that has stopped moving. A changed layout means baking again.

## Where the review meets earlier decisions

- **Camera closer in quiet parts:** the developer chose 10 m after playing. Ask before trying it.
- **Stacked lobster pots:** fine as scenery beside a shed. Pots he jumps on stay single.
- **Sweater detail at a distance:** through texture filtering only; the design stays.

## Rules for art work

- Improve one real thing, put it beside the old one from the play camera, and let the developer choose. Only they approve a look.
- The village is the agreed exception for testing art over a moving greybox. Keep other experiments in test scenes until the developer picks them.
- Finished ground and houses are laid over the greybox, which stays underneath as what he stands on.
- **Must hold in every level:** 60 fps with room to spare, calm when running, ledges readable from 10 m, no grass hiding a landing or an edge, the green frog easy to find on green ground.
- **Flicker:** keep it near the wharf's 2.80 along the deck and 8.16 across (25 December 2026, `Tools/measure_flicker.gd`).
- **Terrain3D is not for the ground he plays on.** Version 1.1.0 works with our Godot, but it is a height map: no overhangs, and upright walls stretch. Worth another look for a big open zone with rolling hills. **Being looked at again** for the bay's meadow and hills, never for cliffs: [the test](Terrain.md#terrain3d-test-it-then-decide).
- Meshy costs credits. Ask every time.

## How we got to this look

| When | What happened |
| --- | --- |
| 22 December | Painted boards and stepped light brought the wharf near its painting: "I am really liking the art direction now" |
| 23 December | Three rounds of looks. Pick: the look we had, with a regular sky and water, very crooked |
| 24 December | The dark mood was dropped. "Stylised 3D Art is where I think we are headed". Outline set to 1 |
| 24 and 25 December | Cartoon, then Painted comic, between the game, Cartoon and Inked comic |
| 25 December | "The game now is still the best", then the real problem: "the flatness of everything". Modern GameCube, with depth |
| 26 December | "We need to bring the assets up to the frog" |

What each test look did: [style test](../Archive/Look/StyleTest.md), in the archive. They are still in the F2 menu of `StyleTest.tscn`; clearing them out waits for the developer. A copy is in `F:\PlatformerBackup\2026-12-25-looks`, without "Cartoon, detailed".
