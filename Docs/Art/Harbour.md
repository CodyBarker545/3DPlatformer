# Harbour study

Where land and cliffs are tried before the bay. How cliffs are made in general: [How we make cliffs](CliffMethod.md). Older studies: [archive](../Archive/TerrainStudies.md).

## The full scene

The developer, 1 January 2027: the whole harbour gets finished, "so we can use to show how to make future levels". It is the **model level**: one place that shows each part done right, with the steps written down. Each stage ends with pictures for the developer.

| # | Stage | Done when |
| --- | --- | --- |
| 1 | Ground strip: road, grass, banks, beach | The four views hold up beside the target pictures |
| 2 | All cliffs in Iron Cove rock: west cliff, then east, then low shore walls | No plain or puffy rock left; no piece recognized twice |
| 3 | The climb up the west cliff, and the rest of the ground dressed | He can climb it, and the check passes |
| 4 | Water: clear shallows, wet rock, foam, reflections | It looks right from the beach, the road and the cliff top |
| 5 | Light: a sun, sky, shade and haze made for this harbour | Every view has clear near, middle and far layers |
| 6 | Movement: wind in grass, mist, spray, birds | The place feels alive, and nothing distracts from a jump |
| 7 | Speed and a play test | 12 ms or less at 1280x720 in every view; no popping; the developer has played it |
| 8 | The recipe: one page on how to build a level this way | Another tool can follow it for the bay |

The houses are stand-ins and stay as they are.

## Ground

Built and checked 1 January 2027, not judged by the developer yet.

[HarbourStudy.tscn](../../Game/Scenes/Levels/HarbourStudy.tscn), F6: the outline, road and six houses of the study above, with new cliffs. All land is playable, one corner of the west cliff is finished, the rest is grey on purpose. [Pictures](../Images/harbour-study.jpg). H shows everything in grey.

- **Ground** (second round, [pictures](../Images/harbour-ground.jpg)) is made of flat benches joined by short steep banks, in `Tools/art/harbour_ground.py`. A bench is a polygon with a height; high ground is worn back from every edge, so each bank has a clear brink and foot. Road, lanes, yards and beach are pressed in last. Bare beds of the cliffs' own stack stand out of the banks. 42 pieces, each in three densities.
- **Ways up** besides the road: ten level-topped rocks (`SPINE`) from the east end of the beach, past the orange house, to the field under the east cliff; and the western benches (`LANES`, West) from the tall red house to the foot of the climb.
- **Out of the sea:** the road's slipway and the cobble beach.
- **Back to the first ground:** set `HARBOUR_GROUND=dunes` in the environment and run the whole chain below.
- **Speed:** 11.0 to 11.5 ms at 1280x720 (was 11.3 to 13.6). Two shadow bands to 80 m, light far versions of loose stones and lupins, a light shadow shape for the spruces, far sea as a frame round the near sea, and `HarbourAir.tres`, the village air without SSIL. The builder copies that from `VillageAir.tres`.
- **Cliffs** are separate closed rocks, all cut by one tilted stack of beds, so the layers run on from rock to rock. Nine level ledges lead to the top: six steps of 1.4 to 1.5 m and three ledge grabs of 2.8 m.
- **Landings** stand on a plain level block under the turf. The drooping turf itself gives his hands no clean edge.
- **Rocks, ours or Meshy:** [side by side](../Images/harbour-rocks.jpg). Meshy's broken faces are crisper, but each rock has its own layers and about 768,000 triangles. Use it for a few lone rocks in front, not for the wall.

Rebuild, in this order, from the project folder. `G` is Godot, `B` is Blender. Steps 1 to 3 hand numbers on through `F:/PlatformerScratch/harbour`, which may be deleted afterwards.

```
python Tools/art/harbour_land_v2.py                 shapes: layout, cliff lines, LEDGES, PADS at the top
python Tools/art/harbour_ground.py                  optional: top-down picture, slopes in colour (red: too steep to run up)
python Tools/art/harbour_land_v2_scatter.py         loose rock, wall stones, plants, slope and pad measurements
B -b --factory-startup -P Tools/art/harbour_land_v2_blender.py -- save views=corner,top
B -b SourceAssets/Levels/Village/HarbourLand_v2.blend -P Tools/art/harbour_land_v2_export.py
G --headless --path Game --script ../Tools/art/harbour_land_v2_bake.gd
python Tools/art/build_harbour_study.py             overwrites HarbourStudy.tscn
python Tools/run_checks.py Harbour
```

Hand edits in the .blend reach the game from the export step on; the Blender step overwrites them, so save them under another name. `Tools/art/harbour_review.gd` takes the pictures and frame times.

## West cliff

Version 4, 1 January 2027. Three shapes built, waiting for the developer's pick.

![Three shapes for the west cliff](../Images/harbour-cliff-shapes.jpg)

Open `HarbourStudyCliff.tscn`. It is `HarbourStudy.tscn` with the old west cliff taken out as it opens; that scene and its files are unchanged. It starts in grey; **H** shows the baked color of the two rock sections. B is built now. The climb is only marked in Blender, not in the game.

- **Switch shape:** `python Tools/art/build_harbour_cliff.py A` (sea cliff), `B` (headland, the default) or `C` (Battery hill), then reload the scene.
- **Change a shape:** open `SourceAssets/Levels/Village/HarbourCliff_v04.blend`. Each shape has its own collection. Move a wedge with G, turn it with R then Z, save, and run the same command. The rock sections follow their wedge. The thin lines are the clefts. Yellow discs mark a possible nine-step climb. The discs and "Broken rock" are from when the file was made and do not follow a moved wedge.
- **How it is made:** `harbour_cliff_rock.py` melts the wedges into one lump, breaks it along one pile of tilted beds and cuts the clefts. `harbour_cliff_shapes.py` made the Blender file; its `start` writes the file anew, so do not run it again.
- **Two rock sections** are cut from Iron Cove along its own middle crack and closed with built sides. Add the word `cut` to cut and bake them again, about five minutes.
- **One bed tilt:** beds rise 0.245 m a metre to the east. The pack script corrects a turned section, so its beds keep that tilt.
- **Fine cracks are not baked.** At 2048 pixels they blurred to dark speckle. The shader lays Iron Cove's own crack picture, `WestMineral.png`, along the beds.
- **Color:** the bake was right; the harbour's warm sun turned it orange. `sun_balance` in `HarbourCliff.gdshader` takes that back.
- **Known faults:** in B the cleft cannot be seen from the road. In C the smooth hill swells through the shelves. A scrap of a section pokes out of the grey rock behind the corner. Nobody has played the climb lines.
- `harbour_cliff_review.gd` takes the pictures and `harbour_cliff_match.py` renders Iron Cove from the same camera. Kept to compare against: [the sheet the developer liked](../Images/harbour-cliff-liked-1.jpg) and [the version 3 test](../Images/harbour-cliff-test.jpg).

## The first study (Codex)

The developer rejected both the fitted terraces and the continuous Iron Cove piece placed against the red house. The new direction starts by composing the whole harbour in Blender. [First clay view](../Images/harbour-bay.png) shows why the repeating joints were dropped. Keep the playable village intact while testing the new shapes.

The first study is in SourceAssets/Levels/Village/HarbourStudy.blend. The newer [outcrop study](../../SourceAssets/Levels/Village/HarbourOutcrop.blend) uses the six existing buildings as scale references. The terrain is one editable mesh, including the road and shore. This layout can change. Keep the uphill route open, leave a low saddle between the two main rock masses and read the shelves from the ground before planting. Check the west face in clay and the road with base colour.

Tools/art/harbour_form.py builds the study in a separate background Blender process with factory defaults using Temp/settlement.json and Temp/settlement.bin from the [old survey](../Archive/TerrainStudies.md#rebuild-the-fitted-terrain). Save manual sculpt changes to a separate file before rebuilding. There are no gameplay surfaces, collision, vegetation, or performance measurements for this art study.

## Ground surfaces

Built and checked, waiting for the developer's look. Only in `HarbourStudyCliff.tscn`, node `Surfaces`. H still shows grey. Before and after: [picture](../Images/harbour-surfaces.jpg).

Eight small squares of real blades, stones, roots and rock are modelled in Blender, photographed from above (color, direction, height, shade) and laid over the whole harbour by height. Blades, plants, loose stones and rocks stand only in the strip from the start to the west cliff and along the beach.

### Files to tune and reuse

All in `Game/Assets/Props/HarbourSurfaces/`.

| File | What it does |
| --- | --- |
| `HarbourSurface.gdshaderinc` | Shared by all: size, tint and contrast (`LOUD`) of each patch, grass colors, the wet line and how wet stone shines |
| `HarbourGround2` | Ground: road with ruts, turf, meadow, banks, beach |
| `HarbourStone`, with `Grey`, `Red` and `Mass` materials | Plain rock: hills and shore, east cliff, west cliff outside its baked sections |
| `HarbourCarved` | Codex's shore rocks and turf edges (`turf` on) |
| `HarbourBlade`, `HarbourPebble`, `HarbourFibre` | Grass and plants, loose stones, root threads |
| `HarbourSea2` | Water: clear depth, colors, foam and how far it reaches |
| `HarbourAir2.tres` | Sky, light bounce, glow, and the haze that turns far layers pale and blue |
| `HarbourMist` | Low mist cards; where they lie is on the `Surfaces` node |
| `HarbourSurfaces.gd`, on the node | `small_detail`, `color_calm`, and the distances where plants and stones thin out |

Tune the `.tres` files in the editor. A bake keeps those values; `-- looks` makes the materials and the air anew from the shaders' own defaults. Changing a default in a shader does nothing to a saved material without it.

### Build order

Work files go to `F:/PlatformerScratch/surf`.

1. `harbour_patch_stones.py`, then `harbour_patches.py -- Dirt` (Blender, one patch at a time)
2. `harbour_shore_drift.py`: kelp
3. `harbour_surface_pack.py`: the pictures
4. `harbour_rocks.py` (Blender): broken rock, boulders, Codex's pieces and their solid shapes
5. `harbour_surface_survey.gd`, then `harbour_rock_places.py`: where rocks and turf edges stand
6. `harbour_surface_bake.gd`, the survey again so plants avoid the rocks, `harbour_surface_maps.py`, and the bake again. Bake with a window, not headless. `-- places` skips the big pictures

To dress more of the harbour, widen the area in `harbour_surface_maps.py` and add rocks to the lists in `harbour_rock_places.py`.

### Checks

`python Tools/run_checks.py Harbour` runs the old scene's check and `HarbourCliffCheck`. `harbour_flicker.gd` measures flicker and sudden jumps at a run; `harbour_cliff_review.gd` takes the fixed views and, with `bench`, times them.

### Known weak spots

- The old land has small steps of 30 to 80 cm. On banks they show as square-edged gaps of earth in the grass, for example near (-12, 23). That needs a new land shape, not paint.
- Turf edges still show a straight back edge in a few places when seen from above.
