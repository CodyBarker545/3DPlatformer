# Older terrain and cliff studies

**Archived 1 January 2027.** The developer turned these down or the [harbour study](../Art/Harbour.md) replaced them. Do not build from this. "Playable village" still describes how the land now in `Village.tscn` was made.

## Red house comparison

Run `python Tools/art/preview_level.py --study` for the [continuous bank](../Images/scale-bank.png) beside the red house. Hold B for the [same view without it](../Images/bank-original.png). Keys 1–3 select viewpoints. Add `--capture` for stills. The preview uses the full west hillside from the Blender export, its planting transforms and a Godot rock material. It omits the beach and water. It overlaps the existing back wall, has no collision and is too dense for general use. The edges still need fitting. Check the planted diagonal shelves against the [Blender reference](../Images/fracture-ledge.png) before cutting or simplifying any more rock.

## Playable village

Run `Game/Scenes/Levels/Village.tscn`. Press O to toggle the landscape. The fitted meshes replace the ground at startup. CoveBanks adds collision on the raised faces over the original terraces. O restores the original ground and disables that extra collision. Switch on level ground. The separate Blender master [VillageCoast.blend](../../SourceAssets/Levels/Village/VillageCoast.blend) is an earlier composition study. Its materials and western bank preview differ from the game.

[Whole village](../Images/ground-village.png) · [House footings](../Images/ground-house.png) · [Cottage lane](../Images/ground-cottages.png) · [Upper road](../Images/ground-upper.png) · [Wharf ramp](../Images/ground-wharf.png) · [Meadow](../Images/ground-meadow.png)

- The 40 remeshed tiles follow broad slopes and smaller folds sampled from the Blender meadow. The rise map peaks at 2.87 m. Banks taper at doors, checkpoints, roof takeoffs and exposed rims. VillageArtCheck samples the new collision and checks the base terraces where the old floor remains exposed. Inspect the [hayfield](../Images/ground-fields.png) and [ridge](../Images/ground-ridge.png) at running height.
- Four cuts of WestCut follow the wall runs. The outer headland reuses an intermediate mesh. The coastal and flower meshes have distance reductions. Grass retains its height. Rock fragments and bent grass follow the planting map around houses.
- Review the wall joins, stretched areas of the sloped wharf bank and repeated shapes across the inlet. The standalone Blender shots show earlier art direction and are not performance evidence.
- Run `python Tools/art/preview_level.py` for six free camera views using 1–6, WASD, Q/E and the arrow keys. Use Shift to move faster and Esc to close. It pauses gameplay. Use the actual village for playtesting.
- For live camera measurements run Godot with `--path Game --resolution 1280x720 --disable-vsync --script ../Tools/art/review_ground.gd`. It warms up for 24 frames then measures 100 frames of movement per view. The eight views measured 8.72–9.30 ms median and 10.03–10.97 ms p95 on the GTX 1660 Ti in Forward+.

### Rebuild the fitted terrain

1. Run the graphical Godot .NET executable with `--path Game --script ../Tools/art/settlement.gd`. This reads original mesh data and world placements. Headless export loses MultiMesh transforms.
2. Run `D:/Blender/blender.exe -b --factory-startup SourceAssets/Levels/Village/IronCoveMinerals.blend -P Tools/art/export_village_scale.py`. The evaluated study is cached under `Temp/VillageScale`.
3. Run `python Tools/art/fit_village_terrain.py` with NumPy, SciPy and Pillow. Then run Godot with `--headless --path Game --script ../Tools/art/bake_cove_terrain.gd`. This replaces `Game/Assets/Props/OpenHall/CoveTerrain.res`. Restart the game to reload.
4. Run `python Tools/run_checks.py Village` and the integrated lighthouse route. Review all eight moving cameras before expanding or changing heights.

## Western headland trial

### Shore materials and prebuilt assets

The current Blender study is [IronCoveMinerals.blend](../../SourceAssets/Levels/Village/IronCoveMinerals.blend). Open **Iron coast**. Compare [Beach minerals](../Images/mineral-stones.png), [Low tide](../Images/mineral-low.png), [Wrack line](../Images/mineral-wrack.png) and [Shingle strand](../Images/mineral-beach.png). The [placement pass](../../Tools/art/cove_tide.py) uses [prebuilt assets](../../SourceAssets/Levels/Village/ShoreKit/README.md) for driftwood, kelp, pebbles and two tide pools. The [material pass](../../Tools/art/cove_minerals.py) varies iron staining, grain, pits and quartz across the existing stones, adjusts the pool rims and adds shallow water transparency. The beach is a static Blender review. The materials still need a game version. Keep the Shuriken source files out of asset bundles.

### Shingle beach

Open [IronCoveShingle.blend](../../SourceAssets/Levels/Village/IronCoveShingle.blend) in **Iron coast**. Compare [Shingle strand](../Images/shingle-beach.png) with the [previous strand](../Images/iron-beach.png). Check [Low tide](../Images/shingle-low.png) for the wet band and [Tide pools](../Images/shingle-tide.png) for the shape of the cove. The [beach study](../../Tools/art/cove_shingle.py) hides the original cobble meshes, tucks two rock ribs into the bank and fits a static foam line to the sampled shore. The 4,538 stones use one mesh with 189,040 triangles and three materials. The contact test checks each stone against the bank. This is a Blender detail study. The game still needs a lower-cost distance version.

### Three sculpting tests

Open [IronCoveFractures.blend](../../SourceAssets/Levels/Village/IronCoveFractures.blend) in the Iron coast scene. Select **WestCut** and open **Object Data Properties → Shape Keys**. The three sliders start at 1. Set them all to 0 for the weathered original. Set just one to 1 to isolate it. F12 renders the active camera.

| Control | What to check on Split shelf |
| --- | --- |
| [Planar breaks](../Images/fracture-grey-planes.png) | Light across the broad faces and chipped ends |
| [Directional joints](../Images/fracture-grey-joints.png) | Tapered cross fractures that stop at adjacent beds |
| [Differential erosion](../Images/fracture-grey-erosion.png) | Shadows beneath the stronger projecting layers |

Compare the [original grey shelf](../Images/clay-detail.png) with [all three in grey](../Images/fracture-grey-detail.png), then check [colour](../Images/fracture-detail.png), [the front](../Images/fracture-ledge.png) and [the skyline](../Images/fracture-coast.png). The [shape key script](../../Tools/art/cove_fractures.py) keeps the original topology, tests triangle orientation through the slider range and checks all 186 stone contacts at full strength. This is a Blender sample. Apply the chosen mix to a separate export copy before making game meshes.

### Iron Cove Blender review

Open [IronCoveWeather.blend](../../SourceAssets/Levels/Village/IronCoveWeather.blend) for the latest material study. Compare [Split shelf](../Images/weather-detail.png) with [the unpainted shelf](../Images/clay-detail.png), then [Stone to turf](../Images/weather-ledge.png) with [the unpainted front](../Images/clay-ledge.png). Check the [side](../Images/weather-side.png) and [whole cliff](../Images/weather-coast.png) for excessive contrast at a distance. The [weathering pass](../../Tools/art/cove_weather.py) adds the shared **Cove | mineral weathering** node group to both rock materials. Flaking follows the dip, iron streaks run vertically and small olive and ochre patches favour dry upward faces. The group preserves the existing turf and wet toe. This is Blender shading. Bake the detail or recreate it in a Godot material before comparing in game.

The underlying sculpt is [IronCoveStrata.blend](../../SourceAssets/Levels/Village/IronCoveStrata.blend). Compare [Split shelf](../Images/strata-detail.png), [Stone to turf](../Images/strata-ledge.png), [Outer shoulder](../Images/strata-side.png) and [Cliff study](../Images/strata-coast.png). The [strata pass](../../Tools/art/cove_strata.py) follows the tilted beds across the front. Two faults offset the seams. The 17 protruding lips and 169 broken stones share one mesh with 7,068 triangles. The contact check verifies that each piece intersects WestCut. The pilot remains in Blender.

The previous sample is [IronCoveRidge.blend](../../SourceAssets/Levels/Village/IronCoveRidge.blend). Review [the skyline](../Images/ridge-coast.png), [frontal cuts](../Images/ridge-ledge.png) and [side profile](../Images/ridge-side.png). The [ridge pass](../../Tools/art/cove_ridge.py) trims exposed stone, steps back the section ends and carries the planting with the new crest. Keep the shoreline fixed. This is an isolated study. Fit its new boundaries to neighbouring terrain before expanding. WestCut has 506 inherited zero-area triangles to clean up before production export.

The preceding study is [IronCoveHeadland.blend](../../SourceAssets/Levels/Village/IronCoveHeadland.blend). Compare [Stone to turf](../Images/headland-ledge.png), [Outer shoulder](../Images/headland-side.png) and the [whole cliff](../Images/headland-coast.png). The [Blender pass](../../Tools/art/headland_planes.py) works on the exposed faces in IronCoveFlowers. It aligns adjoining faces, cuts the outer shoulder along the dip of the rock and tapers displacement around triangles at risk of folding. The vertex and triangle counts stay fixed. The earlier files remain available for comparison.

Open [IronCoveFlowers.blend](../../SourceAssets/Levels/Village/IronCoveFlowers.blend) for [Lupin bank](../Images/flora-flowers.png), [Lane bend](../Images/flora-lane.png) and [Stone to turf](../Images/flora-ledge.png). The [flower pass](../../Tools/art/cove_flowers.py) hides the script-built blooms in both scenes. It places linked instances of [three prebuilt Mint models](../../SourceAssets/Levels/Village/Wildflowers/README.md) with local colours and varied heights. The original GLBs are high-detail study assets. Review at gameplay distance before making game meshes.

The preceding grass study is [IronCoveMeadow.blend](../../SourceAssets/Levels/Village/IronCoveMeadow.blend). In **Iron coast**, compare the [new ledges](../Images/summer-ledge.png) with the [whole section](../Images/summer-coast.png). In **Meadow lane**, render [Summer verge](../Images/summer-meadow.png) and [Lane bend](../Images/summer-lane.png) with F12. Solid shading shows the rectangular supports behind the transparent grass texture.

The [second pass](../../Tools/art/iron_meadow.py) runs on a clean IronCove file. It hides the original roadside clumps, packs FabinhoSC’s CC0 grassbushcc008 texture from SimpleGrassTextured and adds curved blades with oat seed heads. The Godot plugin itself does not run in Blender. The dense grass is a look study only. The cliff planting and the playable village are unchanged.

Open [IronCove.blend](../../SourceAssets/Levels/Village/IronCove.blend). Switch scenes using the selector at the top right. Use a camera's active camera icon in the Outliner and press F12 for the lit view.

- **Iron coast** has [Stone to turf](../Images/iron-ledge.png), [Shingle strand](../Images/iron-beach.png) and [Cliff study](../Images/iron-coast.png). Follow the tilted seams across the face, the crossing fractures and the transition from angular bedrock to rounded shingle.
- **Meadow lane** has [Lane bend](../Images/iron-lane.png) and [Summer verge](../Images/iron-meadow.png). The four-metre lane keeps its original ground profile. Ochre grass sweeps across the banks outside the route.

These are separate art samples. The [Blender study script](../../Tools/art/iron_cove.py) appends WestCliffGame and UpperLane into a fresh session and requires a free output name. This study has no Godot export or collision. The seed tests below still use the earlier mesh.

The [reference archive](../../SourceAssets/Levels/Village/References/README.md) holds the original images for future passes.

### Seeded terrain and performance

Use the [generator](../../Tools/art/generate_headland.py) with Python and NumPy after building CoastGame and UpperLane below. Each seed produces a variation of the same authored section. Keep the original Blender cliff intact, including split normals, painted colours, outcrops and small stone. Seeds vary grass colour, flower size, lane shoulders and roadside planting. The generated Godot preview brings out mineral cracks and cooler recesses while the source preview keeps its original lighting and material for comparison. Keep seed outputs separate from hand edits. Rerunning a seed replaces its files in `SourceAssets/Levels/Village/Generated/<seed>`.

```powershell
python Tools/art/generate_headland.py --seed 47
python Tools/art/generate_headland.py --seed 81
python Tools/art/check_generated_headland.py
python Tools/art/preview_village.py ledge --seed 47
python Tools/art/preview_village.py lane --seed 47
python Tools/art/preview_village.py overview --seed 47 --bench
```

Compare [seed 47](../Images/generated-headland.png), its [rock faces](../Images/generated-ledge.png) and [road](../Images/generated-lane.png) with [seed 81](../Images/generated-variant.png). Omit `--seed` to use the full source mesh. Review the crest and individual ledges as well as the wide shot. Check any new seed for grass breaking through stone, floating rubble and folded overhangs before using it.

The offline export simplifies the sea grid, lane surface and curved grass ribbons. It packs colours only on simplified surfaces and lane assets. The viewer batches repeated flowers and shrubs by species in 10 m cells. The lane retains the four-metre clear route. The [checks](../../Tools/art/check_generated_headland.py) compare all five rock meshes to the source vertex for vertex, including normals, colours and indices. They also check route height, plant centres and distinct outputs for the two seeds. They do not test collision, path connectivity or joins between sections.

**Isolated Forward+ measurements.** GTX 1660 Ti, D3D12, VSync off. Each pass warms up for 60 frames then measures 240 moving frames. Compare the same path and resolution within each row. Frame time includes the viewer. This does not predict a complete level with gameplay.

| Sample | Source median / p95 | Seed 47 median / p95 | Mean draw calls, source → generated |
| --- | --- | --- | --- |
| Cliff 1280 × 900 | 14.89 / 17.32 ms | 12.07 / 14.11 ms | 1,084 → 106 |
| Lane 1280 × 800 | 5.64 / 7.15 ms | 4.97 / 5.90 ms | 46 → 50 |

The original cliff also measured 24.17 ms median on an earlier run. Recheck under consistent system load before budgeting a full village. Seed 47 reduces the cliff GLB from 107.6 to 58.4 MB and from 2.64 to 1.92 million placed triangles. Additional lane shrub batches raised its draw count slightly. Both seeds kept the lane mesh within 1.25 cm of the reference height and all scattered blade and flower centres outside the central four metres.

### Current lighting and asset review

The isolated Godot viewer uses the VillageAir environment and the village sun in the sample's local frame. Run from the project root with the project Godot .NET executable configured as in `Tools/run_checks.py`.

```powershell
python Tools/art/preview_village.py
python Tools/art/preview_village.py lane
```

In the cliff viewer press 1 for the whole section, 2 for the ledge, 3 for the shrubs, 4 for the meadow and 5 for the waterline. WASD moves the camera, Q/E lowers or raises it and Escape exits. The lane has one camera. For a still use `python Tools/art/preview_village.py shrub --capture Temp/shrub.png`.

| Study | Blender | Godot Forward+ |
| --- | --- | --- |
| Whole cliff | [Overview](../Images/west-game-blender.png) | [Overview](../Images/west-game-godot.png) |
| Stone and turf | [Ledge](../Images/west-game-ledge.png) | [Ledge](../Images/west-game-godot-ledge.png) |
| Crowberry and flowers | [Close](../Images/west-game-shrub.png) | [Close](../Images/west-game-godot-shrub.png) |
| Upper lane | [Bend](../Images/upper-lane.png) | [Bend](../Images/upper-lane-godot.png) |

Open `SourceAssets/Levels/Village/WestCliffGame.blend` and choose Z → Rendered. The [lighting rig](../../Tools/art/west_game_light.py) approximates sky fill and sun. The Blender camera uses +1.18 stops of exposure. In Godot the [preview shader](../../Tools/art/west_game_relief.gdshader) restores surface relief from WestMineral and the village ground textures. The two renderers differ in ambient lighting, foliage and water. The cliff is static. The separate upper lane uses native plant meshes, materials and wind in six MultiMeshes.

The **UpperLane** study samples the 4 m bend at village coordinates (−16, 24), height 9 m. It tests grassy shoulders, a worn centre and low stone spills. The isolated surface uses an idealised bend. The lane and cliff have no new collision or player controller. Check the shape against the actual route and measure frame times before integration. Keep the production village unchanged during this review.

**31 December review.** Godot 4.7.2 Forward+ on the GTX 1660 Ti rendered the cliff, ledge, shrubs and lane. Both viewer modes started successfully. Godot still shows warmer, smoother sandstone in direct sun. The foreground grass and the sea have different highlights. Check these in motion and test shrub LOD switching before repeating the section. The cliff study has about 2.64 million triangles counting the placements. The lane uses 3,458 grass clumps and 297 flowers in six batches. The largest absolute height offset measured on the centre of the lane mesh was 1.31 cm, excluding loose stones. These are visual checks only.

### Local rebuild

These files live outside Game. Preserve manual edits in another file before running the builders. Starting with the saved Blooms study, run in order from the project root.

```powershell
blender -b SourceAssets/Levels/Village/WestCliffBlooms.blend --python-exit-code 1 --python Tools/art/west_game_study.py
blender -b --factory-startup --python-exit-code 1 --python Tools/art/west_shrub_lods.py
blender -b SourceAssets/Levels/Village/WestCliffGame.blend --python-exit-code 1 --python Tools/art/export_coast_kit.py
blender -b --factory-startup --python-exit-code 1 --python Tools/art/upper_lane.py
```

- `CoastClean` has separate crowberry and juniper GLBs, each with 5,200 triangles up close and 1,000 in its LOD1 file. Check switching distances before using the lighter meshes in play.
- `CoastGame` contains the combined high-detail review GLB plus separate land, stone, sea and plant exports. Its manifest stores camera matrices, object names and counts. The export uses Paint for display. Preserve Cavity and procedural materials in the Blender source. The full review export is too heavy to repeat throughout the game.
- `UpperLane.blend` and `UpperLane.glb` contain the full road sample. The viewer uses `LaneBase.glb` with `LanePlants.json` to reuse the game's plants. The compact pair requires those assets in Game.

### Flat planes study (Claude, 31 December, awaiting review)

[Before on the left, v03 on the right](../Images/claude-cliff-v03.png), same cameras and light. Open `SourceAssets/Levels/Village/WestCliff_Claude_v03.blend` and use Z → Rendered. It is a separate copy; the Codex files are unchanged. `WestCut` is hidden inside it for comparison.

**Why the cliff looked melted:** the slabs placed by hand in `west_bluff.py` had clear planes ([carved clay](../Images/bluff-carved.png)). The sine warps in `west_coast.py` and `west_transition.py` then bent every face. The later game light also has softer contrast than the earlier study light, which hides what shape is left. This study uses the earlier light, so Godot will look flatter until its light is matched.

[west_planes.py](../../Tools/art/west_planes.py) breaks a few blocks away along the beds, flattens nearly flat faces while keeping corners, cuts sheltered seams deeper and turns the stone toward dusky rose. Turf stays put. The dials are at the top. Run it on a copy; it takes over three minutes and replaces only `WestCut | planes`.

The mesh is about 3.1 million triangles, for review only. It needs a light game mesh with baked normals. Nothing has been exported or tried in Godot.

**For generating cliffs later:** place 15 to 20 big slabs by hand or by rule first, then small stones, then run the plane pass **last**, after any bending. A cliff built only from generated blocks was tried and rejected ("looks worse"): it read as bricks, then as planks.

### Earlier Blender studies

Open `SourceAssets/Levels/Village/WestCliffBlooms.blend` in Rendered shading. Check the [ledge](../Images/bluff-flowers-ledge.png), [meadow](../Images/bluff-flowers-bank.png) and [whole section](../Images/bluff-flowers.png). The village Lupin and Daisy GLBs share one mesh per species across their placements. Their static preview uses the Natural material palettes. Irises, pitcher plants and yellow flowers still use the study meshes. The grass follows the turf and slope at each root. Bare ledges stay clear.

Rebuild with `blender -b SourceAssets/Levels/Village/WestCliffTransition.blend --python-exit-code 1 --python Tools/art/west_blooms.py`. The [script](../../Tools/art/west_blooms.py) reads the earlier study's stem topology and petal colours, so run it before manually editing those meshes. It replaces the Blooms study and three renders only.

Start with the [hillside transition](../Images/bluff-transition.png), [angled ledge view](../Images/bluff-seam.png) and [upper slope](../Images/bluff-transition-close.png). Open `SourceAssets/Levels/Village/WestCliffTransition.blend` and use Z → Rendered. The **Stone to turf** camera looks along the exposed beds. Toggle **Stone chips | slope pockets** separately to inspect the bank underneath.

The [transition script](../../Tools/art/west_transition.py) shapes the existing bank and its planting together. Short rock beds taper into the slope, with soil collecting in the gully and turf on upward-facing shelves. Run `blender -b SourceAssets/Levels/Village/WestCliffCoast.blend --python-exit-code 1 --python Tools/art/west_transition.py` to replace the transition copy and its three renders. Keep manual edits separate. This is still one Blender sample.

Review the [coastal study](../Images/bluff-coast.png), [upper bank](../Images/bluff-coast-close.png) and [tide pools](../Images/bluff-tide.png) in `SourceAssets/Levels/Village/WestCliffCoast.blend` with Z → Rendered. The first two cameras match the ground study. The third looks across the low rock shelves. Plants, stone, seaweed and foam stay fixed in this lighting study. A sky gradient suggests haze on the horizon.

Rebuild with `blender -b SourceAssets/Levels/Village/WestCliffGround.blend --python-exit-code 1 --python Tools/art/west_coast.py`. The [coast script](../../Tools/art/west_coast.py) replaces the coastal copy and those three renders. Save manual changes separately. The water surface uses distances to the sample rocks at build time. Rebuild the foam after changing their position. No Godot scene uses this study yet.

Start with the [ground and stone close-up](../Images/bluff-ground-close.png) and [full cliff](../Images/bluff-ground.png). Open `SourceAssets/Levels/Village/WestCliffGround.blend` in Rendered shading. The original meadow cameras, plants and bank shape are preserved. The turf mask controls the fine ground relief. `Bank | outcrops` and `Scree and flakes` carry the smaller tilted beds, worn edges and fallen chips.

Run `blender -b SourceAssets/Levels/Village/WestCliffMeadow.blend --python-exit-code 1 --python Tools/art/west_ground.py` to replace the ground study and its two renders. The [script](../../Tools/art/west_ground.py) expects the original meadow's 18 vertices per loose stone. Save manual edits separately. These Blender materials still need a game-ready version before expanding.

The [upper meadow study](../Images/bluff-meadow.png) adds wind-shaped turf, low scrub, exposed stone and flower patches. Compare the [bank close-up](../Images/bluff-upland.png) with the earlier cliff below. Open `SourceAssets/Levels/Village/WestCliffMeadow.blend` and use Z → Rendered. The five objects starting with `Bank |` can be hidden separately. Rebuild this variant by appending `-- --meadow` to the Blender command below. This overwrites the meadow copy and its two renders, leaving the earlier study intact. Both are isolated Blender samples.

Review the earlier cliff in `SourceAssets/Levels/Village/WestCliffDetail.blend`. Compare the [carved clay](../Images/bluff-carved.png), [wet stone and turf](../Images/bluff-weathered.png) and [planted cliff](../Images/bluff-detail.png) from the same camera. The [shelf close-up](../Images/bluff-shelf.png) uses the second camera. Hide the scree, grass, shrubs, roots and flowers individually in the Outliner to inspect their placement.

Rebuild with `blender -b SourceAssets/Levels/Village/WestCliffReview.blend --python-exit-code 1 --python Tools/art/west_detail.py`. This replaces the detail study and all four renders. Save manual edits separately first. The dense sculpt and static planting are for Blender review only. The master and Godot comparison below still show the earlier version.

Start with the [Blender clay render](../Images/bluff-clay.png) to judge the broken edges and the [colour study](../Images/bluff-iron.png) to judge the rock and grass. The isolated local file is `SourceAssets/Levels/Village/WestCliffReview.blend`. Rebuild this copy with background Blender, factory startup and [west_studio.py](../../Tools/art/west_studio.py). The flat blue plane marks sea level. The Blender material approximates the colours. The living plants and moving water appear in Godot.

Open [VillageWestStudy.tscn](../../Game/Scenes/Levels/VillageWestStudy.tscn) and run with F6. B compares the new section with the old crags. V cycles through shore, roof, harbour, detail and the player camera. O also compares the cliff in this scene. The regular Village keeps its original O behaviour.

[Before](../Images/west-cut-before.jpg) · [New face](../Images/west-cut-face.jpg) · [Roof](../Images/west-cut-roof.jpg) · [Harbour](../Images/west-cut-harbour.jpg) · [Detail](../Images/west-cut-detail.jpg) · [Earlier bank trial](../Images/bank-house.jpg)

The revised study frames the central 15 m of bedrock with a sloping shoulder and broken stone at the tide line. The whole test spans 30 m along the coast and hides ten old crags in the comparison view. Look for long dipping slabs, upright splits, warm iron stains, cooler recesses and a grassy slope carrying loose rock. Vertex colours store contact shade, mineral variation and turf coverage. The planting bake placed 541 grass clumps, 56 shrubs and two spruce. The adjoining walls still use the original art. Check the transition from the roof before expanding. The separate meadow test, full rock kit and playable surface changes remain outside this sample.

### Rebuild the trial

The local master at `SourceAssets/Levels/Village/VillageMaster.blend` is outside Git. Keep a backup before resculpting. The scene is named `Village | west cut`. The 448 greybox shapes, 61 markers and metre grid of the western slope are reference geometry. The reference is a snapshot of the CSG and markers, not a complete collision or dressed prop export.

- From the project root run Godot with `--path Game --script ../Tools/art/survey_village.gd`. It reads Village and writes `Temp/village_survey.json`.
- For a fresh master only, run [village_master.py](../../Tools/art/village_master.py) and [sculpt_west.py](../../Tools/art/sculpt_west.py) in the same Blender session. The first refuses to replace a master. The second builds the original study. The intermediate [split face](../../Tools/art/west_beds.py) is superseded and overwrites the master if run.
- The revised source is `SourceAssets/Levels/Village/VillageBluff.blend`. To regenerate from VillageMaster, run [west_bluff.py](../../Tools/art/west_bluff.py) in Blender. It writes VillageBluff, exports the selected rock and runs [west_roots.py](../../Tools/art/west_roots.py) against the new faces. Back up any manual edits first. Run `python Tools/art/west_mineral.py` with NumPy, SciPy and Pillow to rebuild the seamless relief map. Keep mipmaps on and colour compression off.
- For an edited master, save it and run [export_west.py](../../Tools/art/export_west.py) as the main script, then regenerate roots. Only the named WestCut object goes into the game. The scale witness stays in Temp. Reimport in Godot.
- Run Godot with `--headless --path Game --script ../Tools/art/check_west_scale.gd` for uncompressed source coordinates. Run `--path Game --script ../Tools/art/west_review.gd` with graphics to capture both versions and measure the same 720p camera glide. Compare GPU times separately from full gameplay frame times.

Use [Village](../Art/VillageArt.md) for the first trial. Keep `Bay.tscn` in greybox until the developer has played its layout. Give Bay its own measured reference when it is ready. Reuse the village's materials and models, not its coordinates. The [art order](../Roadmap.md#art-order) sets priorities. This page describes how to carry out the work.

## What belongs where

| Blender master scene | Godot level |
| --- | --- |
| Locked copy of the layout, waterline, routes and camera reference points | Authoritative collision, water height, movement, checkpoints and camera |
| Cliffs, meadow contours, banks, paths, rock formations and distant silhouettes | Terrain3D where retained, terrain materials, visibility and distance handling |
| Houses, wharves, fences, fishing gear and other static scenery | Doors, moving platforms, triggers, enemies, squeezeboxes and tongue targets |
| Tree and shrub arrangements, flower colonies, grass density and exclusion masks | Instanced plants, wind, interaction and distance transitions |
| UVs, painted colour, baked normals and contact shading | Sun, haze, water, lighting, weather, particles and final material response |

An interactive prop can have a Blender model. Keep its moving parts separate, give them useful pivots and attach the behaviour and collision in Godot. A wharf crate can be decorative and still obstruct a landing.

## Bring the measured level into Blender

- Record the source scene and its revision. Capture the current view at frog height, from the roofs and from across the harbour. Keep the camera positions and lighting for comparison.
- For Village, [the existing survey](../../Tools/art/village_ground.py) reads the outlines from [the level builder](../../Tools/build_village.py). Compare those outlines with the saved Godot scene. Bring in a reference-only export of any changed geometry or missing landmarks, including the lighthouse and routes added at runtime.
- Bring across simple proxies for walkable ground, ramps, rooftops, the wharf, waterline, jump gaps, target positions, moving-platform travel and camera space. Include a frog-sized stand-in. Keep game scripts and triggers in Godot.
- Work in metres at the same world origin. Let glTF handle the axis conversion once. Round-trip a marked 10 m span, a landing height and an asymmetric landmark before sculpting. Check for a mirrored coastline, shifted origins and scale errors in Godot.
- Lock the reference collection and exclude it from every art export. When a route changes, refresh that collection and review the affected sections before re-exporting.

## Organize the master scene

Keep editable sculpt detail and reusable assets outside `Game/`. Use Blender MCP to work in the master and keep repeatable import and export steps in project tools.

| Collection | Contents |
| --- | --- |
| `00_Reference` | Locked greybox, route clearances, water and scale markers |
| `10_Land` | Meadow, paths, terrace tops and shore |
| `20_Cliffs` | Outer walls, inland cuts, sea arches and exposed bedrock |
| `30_Settlement` | Houses, fishing stages, wharf and static props |
| `40_Planting` | Linked plant instances, distribution masks and clear zones |
| `50_Background` | Distant ridges, islands and forest silhouettes |
| `90_Export` | Game meshes, stable section origins and placement data |

Blender's sculpt tools and Multiresolution are enough for the cliff trial. [A.N.T. Landscape](https://extensions.blender.org/add-ons/antlandscape/) is optional for distant headlands. Geometry Nodes can help preview planting. Test that placement data survives export before scattering a whole forest.

## First sample in Village

Use the smooth outer wall behind the red house as the proposed location. Follow the [terrain test](../Art/Terrain.md#order-of-work) with a **30 × 30 m** working area and **one 15 m sculpted cliff**. Show the result beside the StageBank trial. Use the [rose ledge](../Images/rose-front.jpg) for surface detail and the [meadow](../Images/village-meadow.jpg) for colour. Keep the existing ground test separate so the layout stays playable.

**Shape first.** Reshape the wall itself into connected iron-red bedrock. Give it a broken skyline, broad tilted beds, deep splits and a few recessed shelves. Check the silhouette in plain light before adding texture. Use the [rock kit](../Art/PropRecipe.md#the-rock-kit) for broken ends, fallen stone and transitions. Avoid covering a smooth wall with repeated boulders.

**Surface next.** Carry burgundy fractures, iron red, weathered terracotta and pale worn edges across the near and distant rock. Bake high-resolution detail onto the game mesh. Keep grain at a consistent scale. Blend thick turf, exposed roots and dark soil across the rim. Use moss in sheltered seams and wet stone near the tide line. Let fragments settle into the ground at the foot.

**Plant by habitat.** Match the ground colour to the vegetation above it. Preserve broad quiet areas so the flower colonies stand out.

| Place | Planting |
| --- | --- |
| Paths and landings | Short grass, worn soil and clear edges |
| Cottage meadows | Sweeps of purple, pink and white lupins with smaller groups of daisies, asters and yellow flowers |
| Damp hollows | Blue flag iris, sedges and occasional pitcher plants |
| Exposed headlands | Wind-bent grass, straw tips, low scrub and tuckamore |
| Sheltered slopes | Blue-green spruce, dark interiors, lighter new growth, young trees and ferns |

Keep tree colours in related groups, with variation within each crown. Leave windows through the trees toward the harbour, lighthouse and next landing. Check the planting from the moving camera so blades and flowers hold their height as the frog approaches.

## Protect the route

| Area | Allowed changes |
| --- | --- |
| Takeoffs, landings, grabbable edges and rooftops | Match the tested surfaces and widths. Treat any change to collision as a separate gameplay change. |
| Walls beside routes | Keep the frog, spring arm, tongue shots and moving platforms clear. Check corners from both directions. |
| Inaccessible scenery | Push silhouettes and overhangs further. Avoid flat shelves that look like reachable platforms unless they are playable. |

Keep the current collision active while testing. If the new art appears to offer a landing that has no collision, reshape it or explicitly design and test that landing. Check the lighthouse raft's full descent and wharf exit whenever nearby props move.

## Export and integrate

- Export selected collections as GLB sections by area and asset type. Start with the village's existing 24 m ground grid where it fits. Keep shared border positions, normals and texture scale aligned. Use stable names and transforms so one section can be replaced in place.
- Export a reusable plant mesh once, with instance transforms or masks for Godot. Keep grass and repeated foliage in spatially grouped MultiMeshes. Avoid baking thousands of copies into a single mesh.
- Give each visible surface one owner. Where a Blender cliff replaces an old wall, turn off the covered visual section. Where Terrain3D meets the mesh, match the rim and check for gaps, overlapping surfaces and flicker.
- Instance the imported sections under a dedicated art branch in a test scene. Keep scripts, collision and gameplay nodes outside imported files. Preserve the original view for comparison. The existing Village **O** toggle compares OpenHall with the earlier ground.
- Re-export one revised section as a test. Confirm that adjacent pieces, gameplay nodes, materials and plant positions survive. Track import metadata and record new assets and licences in [AssetCredits](../AssetCredits.md).

## Review before expanding

- [ ] Compare the same three cameras in the original and revised scenes under identical light. Look for a continuous rock formation from across the harbour and convincing detail beside the frog.
- [ ] Run both directions, jump along the rim, swing past the wall and press the camera against each corner. Check clear landings, rooted plants, shadows, seams and distant silhouettes.
- [ ] Run `python Tools/run_checks.py Village` and the integrated lighthouse route with `VillageLighthouseCheck.gd -- village` when the wharf or island changes. Record failures without weakening the checks.
- [ ] Compare frame times on the same route, renderer and resolution using the [rendering guide](../Art/Rendering.md). Aim for 60 fps, about 16.7 ms per frame. Look for spikes and visible grass or mesh transitions while moving.
- [ ] Show the developer the sample and collect play feedback. **Wait for the developer's approval before expanding beyond the sample.**

After approval, reuse the same process section by section. Keep a playable greybox and an editable Blender source throughout production.
