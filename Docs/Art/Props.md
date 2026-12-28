# Props and surfaces

> **Out of date since 25 December 2026 where it disagrees with the [art direction](../ArtDirection.md#the-look):** soft light, carved surfaces, different shines and rim light replace stepped light, brush strokes, an all-matte finish and outlines. This page describes how the levels look today.

**To make or improve a prop, use [the prop recipe](PropRecipe.md): its numbers win over the ones here.**

Part of the [art direction](../ArtDirection.md). **Decided:** chunky and very crooked, carved, with materials that clearly differ. New props match the frog and the lobster pot, not the old wharf. The numbers are **proposed**.

## Shape

| Do | Avoid |
| --- | --- |
| Thicken thin parts: rope, slats, handles, oars | True-to-life thin edges that vanish at a distance |
| Bend or lean one main line per prop | Perfect boxes, or bending every part at once |
| Round the corners and keep the landing edge crisp | Soft edges where he needs to judge a jump |
| Keep the top flat and wide where he lands | Loose detail sticking up into the landing |
| Use one clear outline you can name in black | A prop that needs its texture to be recognized |

Lean the sides, not the top. A tilted landing is a gameplay choice, so it goes through the level designer.

## Three sizes of detail

1. **Big, modeled:** the outline, thick lips, a boat's high bow.
2. **Medium, modeled only if he touches or passes close to it:** slats, handles, coils.
3. **Small, painted:** grain, knots, nails, rust, rope strands, netting.

## Surfaces

| Setting | Start with |
| --- | --- |
| Sharpness | 100 to 160 texture pixels per metre. The 10 m camera needs about 77; the old sheds have 9 to 16 |
| One family of props or buildings | One shared texture |
| Finish | Dry wood, soft-lit rope, sharp metal, glossy rubber. Pale polished sheet metal is only for the company |
| Wear | Broad edge wear and one or two story marks, such as a boot scuff or a painted name patch without words |
| Shade | Paint dark under lips and at the base, so props sit on the ground in any light |
| Filtering | Linear with mipmaps. Check long planks for shimmer while moving |

Mesh colors need **Vertex Color → Use as Albedo** on the Godot material.

## First wharf kit

**Built,** all but the oar. More pieces are in [Level pieces](../LevelPieces.md). Make each prop once and reuse it turned, stacked or repainted.

| Order | Prop | Job |
| --- | --- | --- |
| 1 | Wharf planks and edge beam | Ground |
| 2 | Fish box | Main platform |
| 3 | Lobster pot | Climbing stack |
| 4 | Rubber boot | Shows his size |
| 5 | Coil of rope | First step up |
| 6 | Small boat | Landmark and rocking area |
| 7 | Buoy | Pink when it is a tongue target; otherwise faded red and white |
| 8 | Oar | Bridge |

More ideas are in the [asset checklist](../LevelConcepts/NewfoundlandAssets.md).

## The new look, first corner

**Built, not approved.** `Game/Scenes/Levels/CornerTest.tscn` (F6): today's wharf on the left, the [new look](../ArtDirection.md#the-look) on the right, **C** swaps the new side between Calmer and Natural colors ([pictures](../Images/corner-test.jpg)).

| Piece | How it is made |
| --- | --- |
| Deck boards, box slats, house boards, trim | A rounded box in `carve.py`. The same numbers make a light mesh (100 to 350 triangles) and a dense one with gouges, knots, growth lines, knocked edges and a raised coat of paint |
| Mooring post | The same, rolled into a cylinder with its own end grain |
| Rope | Three modeled strands twisted along a path. No picture |
| Straps, bolts | Small rounded shapes in one dark, shiny metal. No picture |
| Boot, Clocker | Today's models with a new material |
| Floor shade under things | A flat plane with `CornerContact.gdshader` |

To add a wooden prop: in `build_corner.py` add its pieces with `add(name, length, thickness, width, seed, ...)`, put them together in `build_corner_props.py`, run the steps `bake` and `props`, then `make_corner_scene.py`. Baking takes about 20 seconds. All wood shares two 2048 pictures at 176 pixels per metre, about a fifth of it still free.

What we learned:

- **Gouges must be big:** 6 to 13 cm wide and 2 to 5 cm deep to read from 10 m. Round, even knots look like rubber stamps.
- **Our Mobile renderer has no automatic dark corners (SSAO) or screen reflections.** Dark corners come from the bake, from vertex color on the sides of boards, and from the shade planes. Reflection probes and light maps do work.
- **Don't use `blend_mul` on Mobile:** it darkens the whole plane, even where it is white.
- **The first reflection probe takes about 236 MB,** because Godot makes room for 64. Setting *Rendering > Reflections > Reflection Atlas > Reflection Count* to 4 brings that to almost nothing. Not changed yet.
- **Detail melts with distance** (`melt_from`, `melt_to`), or the floor shimmers.

## The village ground

**Built, not approved.** All the land in `Village.tscn` has the finished look the developer picked by the red house ([six views](../Images/village-ground.jpg)). It is one scene, `VillageGround.tscn`, laid over the greybox. The frog still stands on the greybox's own solid shapes; `VillageArt.cs` only hides how they look. **C** swaps Calmer and Natural.

| Piece | How it is made |
| --- | --- |
| Outlines, slopes, lanes, houses | `village_ground.py` listens while `build_village.py` lays out the level. Nothing is typed in twice |
| Turf, lanes, beach, flat rock | One nearly flat mesh and one shader. `Village_Mask` is the whole land from above, 12 pixels to a metre |
| Lip | Two round shoulders of turf over a dark seam, with short folded blades. By the sea the bare ground rolls over instead |
| Red rock (**old method**) | Tilted beds with broken shelves, in one long piece per wall. By Codex. Do not improve it further: [the rock kit](PropRecipe.md#the-rock-kit) replaces it in the bay. The hills use the same rock 2.4 times as big, with coarse triangles |
| Shadow of the rock | `VillageShade`, a plain unseen wall just behind it. The rock itself casts none, which saves about a million triangles |
| Boulders, sunkers, island | The same lip and rock, from the greybox outlines |
| Stones, spruces | Chips at the walls' feet, pebbles by the lanes. Simple spruces on the hills, to be replaced by [five or six bent ones](FrogStandard.md#the-plan) |
| Clumps, flowers | `village_plants.py`. `VillageGrowth.cs` scatters them from `Village_Grow` and draws fewer and simpler ones with distance |

**After the greybox land, a lane or a house moved,** run this (about a minute), then let Godot import:

`D:/Blender/blender.exe -b --factory-startup --python Tools/art/village_ground_mesh.py`

`village_plants.py` remakes the plants, `ground_textures.py` the shared textures (`shore` for sand and flat rock only). `measure_patch.gd` measures calm and load.

What we learned:

- **Rounded corners differ a little from the solid shape.** Within about 30 cm of a corner the turf and the greybox disagree. `VillageArtCheck` fails if a lip hangs farther out than that, if the ground has a hole, or if anything lies over 2.5 cm high.
- **A sharp fold between slope and level ground looks like a mistake** in this low sun. The light is softened over 1.2 m each side; the ground itself keeps its fold.
- **Flat colors glare in this light,** so what is left of the greybox shows at 70 percent (`GreyboxStrength`).
- **Own ground needs a physics body as its parent,** or `SeeThrough.cs` treats it as loose dressing and turns it clear.
- **Four times the pixels gives the same flicker,** so what is left is the picture moving past, not shimmer.

- **The camera keeps only 26 cm from the solid wall.** Rock that comes out farther than that swallows it. Still happens in places: at `(-32, 4, -14)`, turned to 150 degrees, he sees through the hill. Not solved.

| Measured 26 December, before the last small change to inside corners | Village | Same, ground art hidden |
| --- | --- | --- |
| Flicker along / across the lane / under the step | 4.22 / 4.46 / 5.83 | 3.20 / 3.38 / 4.85 |
| Graphics time at 1080p, middle / 99th percent | 2.68 / 3.50 ms | 1.70 / 3.78 ms |
| Most triangles, shadows included | 2.37 million | 1.64 million |

## The shared sheet: a test

**Not decided.** One picture for every wharf building, tried on the red shed first. Open `Game/Scenes/Levels/ShedTest.tscn` ([pictures](../Images/red-shed-shape.jpg)). The wharf still uses the old shed.

- **Layout:** [the labelled sheet](../Images/wharf-sheet-layout.png), 2048 x 2048. Its one source is `wharf_sheet.py`; the shed is built by `build_redshed_new.py`, both in `SourceAssets/Props/Wharf/scripts/`.
- **Strips** run the full width and repeat sideways, with the grain. **Blocks** along the bottom, such as board ends and glass, do not repeat.
- **Sharpness rule:** 130 pixels to a metre, so the sheet is 15.75 m wide. Stay between 100 and 150, and stretch nothing over 10 percent. The builder prints both.
- **Edges:** a wall board's lower edge always sits on its strip's lower edge, 4 pixels in. Wear painted there lands on the real edge. Tin ribs are 36 pixels apart and match the modeled ribs.
- **To paint it,** replace `Game/Assets/Materials/WharfSheet.png`. Running `wharf_sheet.py` with a second file name overwrites that file with the plain stand-in.

| Vertex color | Holds |
| --- | --- |
| Red | Open to the sky: 1 open, 0 hidden |
| Green | One random tone per board |
| Blue | Worn edge: 0 none, 1 worn |
| Alpha | 0 on window glass, which glows; 1 elsewhere |

The second UV is empty, kept for baked light. `WharfSheet.gdshader` reads the channels and uses the wharf's stepped light.

## Collision

- Use simple boxes and ramps, separate from the visible mesh.
- Fill netting and plank gaps so his feet and the tongue don't catch.
- Match the collision top to the painted top, or he floats or sinks.

## Making one

1. Greybox at the right size, tested in play.
2. Say which tool makes it. Meshy costs credits, so **ask the developer before every Meshy job.** Simple props such as boxes, planks and oars can be made in Blender for free.
3. Clean up in Blender, export GLB to `Game/Assets/`, and add a row to [AssetCredits](../AssetCredits.md).
4. Look at it in Godot from the gameplay camera, beside the frog. Blender shows both sides of a surface and Godot does not, so holes only appear in Godot.

## Houses and props in the village

**Village house trial, built for review.** Compare the wharf [before](../Images/houses-before.jpg) and [after](../Images/houses-after.jpg), then check the [lower lane](../Images/houses-lane.jpg). The developer rejected the small lofts perched on flat roofs. Judge the new [red house](../Images/rooflines-wharf.jpg) and [store](../Images/rooflines-store.jpg) by how the roof meets the walls and how the route plays.

- Keep the layered eaves, projecting sills, painted drip edges and shutter braces. Blue, Orange and TealLong use their earlier roof profiles again.
- Red�s clapboards run up to a full-width gable with a shuttered attic window. The rear deck gives the frog room to land and launch. The store has a long pitched roof above its loading doors with an open run behind it. See the [approach to Red](../Images/rooflines-route.jpg).
- `House.gable` cuts the horizontal courses to the slopes. `shape_roof` applies the Blender study�s ridge bends to the model and solid additions. Check the profile from the front, side and above, then run the roof chain both ways. Keep the store below the 12.4 m shortcut threshold.

- `VillageHouse.gdshader` softens the trim, varies paint with exposure and shades warm and cool glass under the lintels. The eight imported buildings and two edited copies have quieter materials from `build_dressing.py`. A fresh texture bake for the imported buildings remains outstanding.
- Review the apparent reach of the new trim on the rooftop chain before carrying this treatment into the bay.

`VillageDressing.tscn` lays houses, sheds, boats and wharf gear over the greybox. It sits in `Village.tscn` as "Dressing".

- **Place things** in `Tools/art/build_dressing.py`, then run `python Tools/art/build_dressing.py`. It overwrites the scene and its materials, so edit the script, not the scene. Map x is east, y is north.
- **The look** is `VillageProp.gdshader`: the model's own picture, smooth light, bumps, dark corners, windows that shine. No ink, no brush strokes.

**Add a house from a raw Meshy model**

1. Save it as `SourceAssets/Props/Village/NAME_Meshy.glb`, front toward -y in Blender.
2. Give NAME one entry in `Tools/art/new_models.py`: size in metres, triangles, and only if needed the color of its lit panes, `grooves` for a flat picture, or a change of shape or paint. The top of that file explains each.
3. `D:/Blender/blender.exe -b --factory-startup --python Tools/art/bake_depth.py -- NAME` (about two minutes). It writes the game model, its solid shape and three 2K pictures.
4. Import. The `_Normal` picture must be a normal map; copy the `.import` file of another house so all three have mipmaps.
5. One line in `build_dressing.py`: `new_house("NAME", x, y, height, turn, ["GreyHouse"])`. The grey house goes, with its solid shape. Add `"grey"` when he should keep standing on the grey one, as on the rooftop route: then the roofs must match within 10 cm.
6. Add it to `OWN` or `ROUTE` in `VillageDressingCheck.gd` and run the checks.

**Never run `bake_depth.py` on HouseTall, HouseWhite, HouseOrange, HouseHalves, HousePorch, Church, ShedTeal or StageRed again.** They were rebuilt on 28 December 2026 from clean boards measured on the raw Meshy model; the script would put the melted ones back. Its single Decimate, from about 1.5 million to 14,000 triangles, is what softened them. The scripts that made the new ones are in `SourceAssets/Props/Village/scripts/`, `tall/` and `halves/`; Git does not keep that folder.

**Rebuilding Red or Store changes their models.** The tear fix of 28 December is in `house_kit.py`, which all board houses share. Compare old and new before replacing either.

**Three kinds of house stand there now**

- **Built from boards by our own scripts**, to the exact size of the rooftop route: `village_houses.py` with the pieces in `house_kit.py`. All share one 2K picture. Run it with a house's name.
- **The small yellow and the long red house:** `village_cottages.py`, from the same boards. It takes only their solid shapes from `house_copies.py`.
- **New Meshy models**, as above.

**What each house on the rooftop route has to be.** Wide × deep and heights in metres; the eave is the height above sea level where the walkable roof begins, the ridge is how much higher its middle is. No chimney, balcony or ledge may stand where it blocks a jump or gives a way past the next roof.

| Grey house | Place | Turn | Wide × deep | Foot | Eave | Ridge |
| --- | --- | --- | --- | --- | --- | --- |
| Store | 21, -6.5 | -10 | 14 × 7.5 | 0 | 9.4 | +0.8 |
| Shed1 | 13.5, 2.2 | 0 | 3.5 × 3.5 | 0 | 9.6 | +0.3 |
| Orange | 9.5, 13.6 | 6 | 11 × 7.6 | 4 | 9.6 | +0.8 |
| Blue | -2.5, 12.6 | -12 | 7.7 × 7.6 | 4 | 7.6 | +0.6 |
| Shed2 | -10.5, 13 | 0 | 3.2 × 3.2 | 4 | 10.1 | +0.3 |
| TealLong | -25, 18 | -62 | 8.8 × 12 | 4 to 9 | 13 | +0.8, and a ramp 5 wide down to 9 |
| Red | -31, 4.5 | 12 | 7.7 × 7.6 | 4 | 16.3 | flat |
| Yellow | 25, 1.6 | -16 | 11.5 × 8.2 | 0 | 18 | +0.6; the wall slips from 9.4 to 17.3 |

- Red: nothing he can stand on within 5 m, and no ledge on it between 4.4 and 13 m, or he skips TealLong.
- Yellow's upper wall is company metal. Nothing else may be pale and shiny.
