# How the village art is built

What stands over the greybox in `Village.tscn`, where to change it and how to rebuild it. Open this page only to change the village's art. What good looks like is in the [frog standard](FrogStandard.md); what to do next is in the [roadmap](../Roadmap.md#art-order).

**Nothing here is approved until the developer has played it.** Newer parts have their own pages: [light, haze and sea](AtmosphereBayLevel.md), [ground and houses](Props.md#the-village-ground).

## The landscape

**The developer turned this land down on 1 January 2027** ("no formation"). It stays in the village until the [harbour study](CliffMethod.md) gives a better way. Do not extend it.

**Iron Cove terrain in Village.** [Current game views and rebuild instructions](../Archive/TerrainStudies.md#playable-village). Coast.gd swaps all 40 walking meshes at runtime and adds CoveBanks collision to raised terrain. O restores the original floors. Trees and ground cover follow the same rise map. The field has wind-shaped bands of grass around a clear landing. Landscape.gd fits four cuts of the Blender sculpt to the terrace walls and one sloped section to the wharf approach. The upper lane and house verges use the growth map, reduced Mint flowers, SimpleGrassTextured grass and loose stone. Bay keeps its own ground.

**Village landscape.** Village starts with OpenHall enabled. Press O to compare with the old ground. [Ridge](../Images/village-ridge.jpg) · [Red house](../Images/village-meadow.jpg) · [Village green](../Images/village-green.jpg) · [Wharf](../Images/village-wharf.jpg) · [Upper terrace](../Images/village-high.jpg) · [Fields](../Images/village-fields.jpg). Landscape.gd adds staggered grass across plantable ground, grouped flowers on sheltered soil and low scrub at tree bases and banks. Leave dirt, exposed edges and bare ground clear. The distant Terrain3D woods remain lightweight. The 103 wall runs use shallow relief along playable walls and deeper outcrops on hills and shores. Rebuild WallRuns.tres after changing the land outlines by running Tools/art/village_wall_runs.py in Blender.

**Ridge spruce.** On the lower shelf, face the cliff. [Gameplay](../Images/spruce-play.jpg) · [Cliff](../Images/spruce-front.jpg) · [West](../Images/spruce-coast.jpg) · [East](../Images/spruce-east.jpg). Five trees use the wind-bent SaltSpruce and straighter GlenSpruce at different ages. Roots spread into the turf and the green tips move in the wind. Each tree has 11,960 triangles. The same two models now dress the village with automatically reduced distance meshes. Run `Tools/art/ridge_spruce.py` through Blender MCP in this checkout, then Godot with `--headless --path Game --script ../Tools/art/bake_spruce.gd` to regenerate the two mesh resources.

**Earlier rose ledge study.** In Village, drop to the lower shelf beneath the starting flowers. Look north from (74.8, 14, 2.3). [Gameplay](../Images/rose-play.jpg) · [Full face](../Images/rose-front.jpg) · [Detail](../Images/rose-detail.jpg) · [Side](../Images/rose-west.jpg). This 10 m section is the reference for the rest of the village. Its projecting shelves have no collision and need a readability test. The closest mesh has 25,740 triangles and gets simpler with distance. Run `Tools/art/rose_ledge.py` in Blender from this checkout, then Godot with `--headless --path Game --script ../Tools/art/bake_village_face.gd` to rebuild the mesh and seam planting points. Rebuilding overwrites the local source and mesh.

**Starting ridge sample.** Run Village, face the lighthouse and press O to compare the [existing view](../Images/hall-before.jpg) with [the revised meadow](../Images/ridge-coast.jpg) and [side view](../Images/ridge-side.jpg). O toggles all landscape additions together. The 15 × 20 m [bend](../Images/shelf-bend.jpg) and [overlook](../Images/shelf-bay.jpg) use the existing walkable route. Shelf.gd adds low turf banks, SimpleGrassTextured seed heads, rock shoulders, ferns, spruce and pressed gravel. The lower shelf has decorative rocks without collision. Pink and violet lupins stand in for fireweed among daisies, buttercups and grass. The [first planting](../Images/hall-start.jpg) kept its flowers. Curved blades with dark roots now grow over broken green and straw patches. The near wall has tilted seams and lichen. Across the bay overlapping slabs break up the Terrain3D slope and the sea arch. All added scenery is visual only.

`VillageGround/RidgePreview` loads `OpenHall.tscn` at startup. To regenerate the backdrop, run `python Tools/art/open_hall.py` then Godot .NET with `--path Game --rendering-method gl_compatibility --script ../Tools/art/bake_open_hall.gd` from the project root. This overwrites the generated regions and spruce, including any brush changes.

**Terrain tools.** New cliffs are made [this way](CliffMethod.md), not with a script that bends one long wall. The village mesh and grass masks stay for the ground he walks on. [TerraBrush](https://godotengine.org/asset-library/asset/2700) uses a heightmap, so undercuts would still need separate meshes.

## Camera checks to repeat

**Repeatable camera checks.** Use [take_picture.gd](../Studio/orchestrator.md#take-a-picture-from-the-game) with `Village`. At `at=-28,0.4,2.5 turn=40` the slope hid the frog. At `at=-26.5,0.2,11.4 turn=-127` it covered his legs. At `at=-32,16.45,-5.6 turn=-83` the yellow roof barely showed. These were forced views. Check them during normal movement too.

## The first pass, 26 December 2026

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

## Trials, 27 December 2026

**Coast trial, 27 December.** The developer liked the improvement from the [old wall](../Images/red-slope-before.jpg) to the [first slabs](../Images/red-slope-after.jpg) but wanted more. The second pass varies the size and pitch of the stone faces across the village, cools the shale and breaks up the turf. See [the wharf](../Images/coast-wharf.jpg), [running up to the bank](../Images/coast-run.jpg) and [the tide line](../Images/coast-beach.jpg). The waterline rocks are scenery. Check that they do not suggest a safe landing. The two obstructed camera angles above still need separate attention.

**Outport scenery trial.** See the [start](../Images/outport-start.jpg), [arch](../Images/outport-arch.jpg), [wharf run](../Images/outport-run.jpg), [shore](../Images/outport-shore.jpg) and [house](../Images/outport-house.jpg). In `VillageGround.tscn`, `Land/Trees` now instances `Assets/Props/Outport/OutportNature.tscn`. Wind-bent pines frame the lighthouse. Low shrubs use overlapping crowns with outward-facing normals, dark centres and lighter tips. Only some groups flower. Keep them off the dirt lane and check the view from under the red house. `NeedleGate.tscn` is a distant sea arch. `StageBank.tscn` fits eight sandstone slabs against 15 m of the wharf bank. Both are reusable scenery with no collision. Keep the existing playable ground underneath the bank. The new materials keep their colours in both C modes.

**Review outcome.** The developer liked the trees fairly well, wanted the original bushes improved, then said "looking better" after the bush revision. The [red-house path](../Images/outport-house.jpg) and [wharf run](../Images/outport-run.jpg) are the working foliage references. The final shrub pass passed all 44 village art checks with graphics enabled. Full landscape approval remains pending.

The game uses baked resources. To rebuild from the Standard archive, run Godot with `--headless --path Game --script ../Tools/art/build_outport_kit.gd -- "<path to zip>"`. For placement changes edit `Tools/art/lay_outport.gd` and run it with the same flags without the zip argument. This overwrites the three Outport scenes. Recheck planting heights when moving to the new bay.

**Bank planting trial.** [Under the house](../Images/bank-house.jpg) and [on the run](../Images/bank-run.jpg). In `VillageGround.tscn`, `Land/BankGrass` uses [SimpleGrassTextured 2.1.2](https://github.com/IcterusGames/SimpleGrassTextured) for bent grass, taller seed heads and broad dock leaves. Lupins use the village flower material. The grass moves in wind only. The hanging turf is still part of the cliff lip.

`BankGrass.gd` chooses groups from the same tested sites as `VillageGrowth`. Change density, height, stiffness and fade distances on the node. Play the slope in both directions to check for shimmer and loss of the landing edge before extending the planting to other areas.

## Baked light

**Not done:** baked light, and the light probes that go with it.

**Baked light needs:** second texture coordinates on every baked model, real meshes in place of greybox shapes, light probes for the frog and robots, and a layout that has stopped moving. A changed layout means baking again.
