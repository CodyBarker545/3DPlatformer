# Prop recipe: up to the frog

How to bring one prop up to [the frog standard](FrogStandard.md). Tried on the lobster pot on 26 December 2026 ([before and after](../Images/lobster-pot-frog-standard.jpg)). The first try was turned down; this is about the second, made from the developer's photos. The developer said "i kinda like it", asked for more worn wood, got it, and then started the agents. So **this pot is the example to match.** It has not been judged in play.

## Pass or fail

Look at the bench sheet (below) and answer each. One "no" means another round.

1. **Named from its outline** at 10 m, without color.
2. **Three sizes of shape:** a chunky outline, 5 to 12 middle shapes, and only a few small ones (nails, one rope). If you cannot count the middle shapes, there are too many.
3. **Nothing thinner than 3 cm,** net cord aside (2.8 cm), and no see-through clutter. Make openings fewer and bigger; do not wall them up if they are what makes the thing itself (see the next part).
4. **Every edge rounded,** and nothing exactly straight or level except the landing.
5. **Materials differ** with the color taken away: dry wood, soft-lit rope, sharp metal.
6. **Wear with a reason, in big soft patches:** pale where the sun gets at it, dark in joints, damp at the foot. Painted things chip in two or three chosen places. Never fine scratches all over.
7. **Dark where things meet,** and a soft dark patch on the floor.
8. **The frog reads first in grey,** in sun and in shade. The bench prints both numbers: the prop must be lower.
9. **His feet touch what he sees.** Old size and landing height kept, scale 1 in the scene, solid shape inside the model.
10. **No red, yellow or bright green as large as he is.** Red boards beside his red sweater hid him. **Colors that mean something stay theirs:** pink for things to shoot (hooks are always pink), green trim for things that move, gold for checkpoints and rewards, pale polished sheet metal for the company.

## Start from photos of the real thing

The developer turned down the first pot: "before was way better". It was calm and chunky, but lined in dark it was a wooden chest, and muddy in shade. The second began from three photos of real pots. So, before building:

1. **Look at the real thing.** Use the developer's photos if there are any, then the drawings in `SourceAssets/Props/`. Never copy a stock photo into the project. Write down the few features that name the thing. For a pot: pale bleached laths, daylight between them, round dark bows, teal net, a float inside.
2. **Keep those, and exaggerate them.** Thicker, fewer, more crooked. Simplify everything else.
3. **Crooked in three ways:** each part has its own length, width and slant; one part is broken; then the whole leans and sags (`crook`). Only the middle of the landing stays level.
4. **One or two small bright spots,** here the net and the float. The world is bright and fun. If the old prop is more cheerful than the new one, it is not done.
5. **One prop first.** The coordinator shows the developer old and new side by side before you make more.

**Worn wood.** The developer liked the shape but missed the old pot's worn feeling. That is the surface, not the model. For bare wood left outdoors, pass `weathered=1.0` to `look()`, as `CarvedPot.py` does:

- Silver where the sun gets at it, brown beneath, grime in cracks and joints, pale split ends, a little rust by the nails, green low down. Each board ages by its own `tone`; a tone near 0 stays dark brown (the bows).
- Big soft patches, not fine scratches. Rust and moss stay faint: at full strength it looked like camouflage.
- Set `half_long` to half the length, `nails_at` to the rows of nails. The grain must run along x, or straight across it.
- Off by default. Painted wood uses `worn` instead.

## Which route

| Kind | Route | State |
| --- | --- | --- |
| Boxes, pots, barrels, tubs, fences, posts, carts, crates, pallets | **Kit:** new model from code, `prop_kit.py` | Pot built; a bucket tried in one go |
| Rope, coils on things, nets | Kit: `rope` from 5 cm thick, `cord` for nets | Built on the pot |
| Bands, nails, hooks, plain hoops | Kit: `strap`, `nail`, `turned` | Tried on the bucket |
| Cloth, sails, flags | Kit: two `sheet` layers a few centimetres apart with folds, `label="cloth"`; colors `CLOTH` to `CLOTH_D` | Built on the washing line, `CarvedWashing.py` |
| Rubber, floats, bottles | Kit: `turned` with `RUBBER`. The boot is good already in `CornerRubber.tres` | Tried |
| Anchor, coil of rope, killick, wheelbarrow, boats: a good Meshy shape with a noisy picture | **Calm:** same model, new look, `CalmPicture.gdshader` | Tried on anchor, coil, barrow, dory and boat; not placed in a level |
| Meshy models with messy or thin shapes | Kit, using the old one only for its size | As the pot |
| Houses | They have their own kit, `house_kit.py` | See [Props](Props.md#houses-and-props-in-the-village) |
| Bare wood left outdoors | Kit with `weathered=1.0`. Upright boards need the third grain mark, see `upright()` in `CarvedBarrel.py`; rusty hoops need `rusty` | Pot, barrel, crate, wheelbarrow |
| Lone rocks, sea stacks | [The rock kit](#the-rock-kit). Cliffs are made [another way](CliffMethod.md) | The sea stack is built, `make_searock.py` |
| Robots | Not the kit. Repaint on the old layout, with worn edges read from the Meshy original and separate roughness and metal; `SourceAssets/Enemies/Clocker/scripts/worn/`. Judge it on `Tools/art/robot_bench.gd`, which keeps the eye's own material | Built on the Clocker |
| Worn iron | `rough_iron=1.0` in `look()`, and edges broken up in the model: `band()` and `bolt()` in `CarvedPost.py`. Compare it with the old anchor. Not tried on anything as big as an anchor: its rust sits in blotches that may repeat | Mooring post |
| Things that move | `fixed_wear=True` in `look()`, or the wear crawls over them. What he rides needs bright boards, a dead-level top and rays to prove it | Cargo platform, `CarvedCargo.py` |
| Things to shoot at | Keep one big calm patch of pink. A strap or rope across it breaks the target up at 10 m | Tried on the pulley hook |

**Why code and not Meshy for wood:** the shape can be counted and thinned, the size is exact, all wood shares one picture, and a change takes seconds to see.

## The rock kit

**For lone rocks only since 1 January 2027.** Cliffs put together from such blocks looked puffy and stacked; they now come from [a sculpt](CliffMethod.md).

Agreed 27 December 2026. The [Outport trial](VillageArt.md) tests three borrowed boulders on one bank and a sea arch. The full custom kit below remains to build. Separate rocks, put together by hand into cliffs, in place of one long wall with a rock surface.

| Piece | For |
| --- | --- |
| Large rounded block | The body of a cliff |
| Tilted slab | Layers and overhangs |
| Tall split rock | Height in the outline |
| Broken wedge | Corners, and hiding joins |
| Rounded boulder | Ground, foot of a cliff |
| Mossy rock | Where rock meets plants |
| Grass-capped rock | Edges he stands on; flat top |
| Shore rock | The tide line, dark and wet at the foot |

- **Start from what we have:** `SeaStack`, `SeaBoulder` and `SeaFang` in `SourceAssets/Props/Shore/`, with `make_searock.py`. Ask before spending Meshy credits on more.
- **Shape:** a few broad, sculpted planes, big round edges, two or three deep cracks. No fine cracks all over. It must look different from each side, so that turning it gives a new rock.
- **Paint the big colors onto the model** (vertex color): warm and cool faces, dark underside and foot, pale worn upper edges, moss where it is sheltered. Judge it once with the detail texture off; it should still look good.
- **Putting them together:** overlap them, sink them into each other, leave real recesses. Mix sizes. No two the same way round side by side.
- **Solid shapes:** the camera stops 26 cm from what is solid. A rock that comes out farther than that needs its own simple solid shape, or the camera ends up inside it. Then check that nobody can climb where they should not: he grabs anything up to 3.7 m.
- **Count the cost:** the village already draws 1.9 to 2.5 million triangles, aim 1.5. One material for the whole kit, and lighter versions far away.

## Numbers that worked

| What | Value |
| --- | --- |
| Boards | Pot laths 5.5 cm thick, 12 to 13 cm wide, eleven of them, one snapped. Floor boards 8 and 25 cm |
| Bent bows | 8.5 cm thick, 12 cm wide, cut every 12 cm, under the laths |
| Gaps | About half a lath, open: you see through |
| Edges and carving | Come with the pieces: edges 4 to 7 cm round, gouges 6 to 12 cm wide and 2 to 5 cm deep. `depth` 1.6 |
| Lean | 7 to 15 cm over the whole prop, 2 to 5 cm slant per lath |
| Rope / net cord / nails | 6.6 cm, cut every 4 cm or it turns jagged / 2.8 cm, 20 cm apart / 4 cm across and dark |
| Triangles | 2,500 to 6,000. The pot has 8,092, over the aim because its laths are seen from both sides: wood 5,168, rope 1,152, net 1,000, nails 360, float 280. The bucket needed about 2,300 |
| Texture | 158 pixels per metre (at least 77 needed at 10 m); one material, one draw |
| Roughness | Bare wood 0.80, paint 0.55, rope 0.72, iron 0.30 on edges to 0.46, cloth 0.95, rubber 0.26, damp 0.42 |
| Colors | Wood `694f39`, weathered `938d80` over `735a44`, net `23917f`, float `d2662a` |
| Brightness at 10 m (0 to 255) | Frog 136 to 142 in sun, 121 in shade. Pot 132 to 134, and 80. Aim: wood 105 to 130, metal 85 to 100, rope up to 125 |

No far model: Godot already makes lighter versions on import.

## Make one

`$godot` is `DEFAULT_GODOT` in `Tools/run_checks.py`; `$mine` is your own folder in `F:/PlatformerScratch`.

1. **Measure** the old prop in the level: size, landing height, solid shape.
2. **Copy** `Tools/art/props/CarvedPot.py` to `Tools/art/props/NAME.py`. Outline first, then middle shapes, then the few small ones. End with `solid_box`, `finish()` and `look()`.
3. **Build into your folder,** 3 seconds: `D:/Blender/blender.exe -b --factory-startup --python Tools/art/props/NAME.py -- $mine`
4. **Look,** 6 to 10 seconds, no import needed: `& $godot --fixed-fps 60 --path Game --script ../Tools/art/prop_bench.gd -- out=$mine/bench "OLD.glb@OLD.tres@2.2,0.95,1.4" "$mine/NAME.glb@$mine/NAME.tres"`. Read `sheet.png` and `sheet_NAME_close.png`. Turn it with `turn=200` to see its back.
5. **Repeat** 3 and 4. The pot took about six rounds; expect two or three now.
6. **Build into the game:** step 3 without the folder. It writes `Assets/Props/Carved/NAME.glb` and `Assets/Materials/Carved/NAME.tres`.
7. **Place it** (the coordinator does this when agents work side by side) in `Tools/art/build_dressing.py` with `carved("Pot1", "CarvedPot", x, y, height, turn)`, `shade=False` if it stands on another prop. Run that script, then import: `& $godot --headless --path Game --import`.
8. **Check:** `VillageDressingCheck`, `VillageArtCheck`, and `VillageLevelCheck -- Lanes`. Look again in the level: against the sun, colors differ from the bench.

**The calm route** skips 2 and 3: `python Tools/art/calm_look.py NAME paint=PICTURE bake=Assets/Props/VillageArt/NAME out=$mine calm=0.8 rough=0.42 metal=0.55`. It needs `_Normal` and `_Dark` pictures; if they are missing, make them with `bake_depth.py` (about two minutes, 4 threads). Calm 0.8 for one material, **0.4 for painted things:** higher bleeds colors into each other across the picture's islands. Iron also wants `strength=1.25 edges=0.5`.

Many of the same prop: `mixed=1.0` gives each one of three paints or bare wood, by where it stands. So bench it several times in a row, or you see only one of the four.

## Three agents at once

- **Yours alone:** your files in `Tools/art/props/`, your models and looks, your scratch folder. The bench can run three at a time (tested).
- **Shared, one person at a time:** `build_dressing.py` and the scene it writes, `VillageDressing.cs`, `AssetCredits.md`, both shaders in `Materials/Carved/`, `prop_kit.py`. Hand your placement lines to the coordinator, who puts them in together. Need a new part? Write it in your own prop file.
- **Never run `house_wood.py`:** it moves the wood on every house.
- **Import once,** at the end, by one person. Two imports at once can clash.
- **Background Blender only.** There is one live Blender and it is the developer's.
- Names must be new: search `Game/Assets` first. The old models stay, as the wharf still uses them.

## What did not work

- A wheel of cords round a ring: it looked like a wagon wheel. Crossing cords read as a net at once.
- Closing the pot with a dark lining: calmer, but no longer a pot.
- Eight wide laths: a ladder. Eleven narrower ones: a pot.
- Painted laths: real pots are bare, bleached wood.
- Pale, even wood (`7d6a57` and up): new cardboard, and as bright as the deck.
- Testing a face at its middle only when removing hidden ones: half-covered boards lost their open half. Fixed in the kit.

## Time, and what needs Meshy

The pilot took about 13 minutes with the kit, bench and two shaders. **Guesses** for the next ones, by an agent: calm route 1 to 2 minutes, simple kit prop 3 to 5, hard one with bends and rope 5 to 8, a robot's look unknown. A bake adds two minutes.

Better with a paid Meshy model, with the developer's yes: a chunkier anchor and small boat, cloth with real folds (sail, oilskins, mattress), fish and vegetables, and anything with a face.
