# Bring the world up to the frog

From an art review of 15 in-game views, which the developer pasted on 26 December 2026: "we should use this, we need to bring the assets up to the frog". The verdict: the frog is the strongest asset and stays as he is; the wharf has character but needs restraint; the village has the right base but mixes several levels of detail. **Consistency first, then light, then what draws the eye.** No new style experiments.

## The standard

Every model is judged beside the frog, from the play camera, in sun and in shade.

| Material | Should look like |
| --- | --- |
| Frog skin | Smooth, wet highlights, subtle bumps |
| Sweater | Soft, chunky knit |
| Sou'wester, rubber | Deep color, broad reflections |
| Wood | Rounded edges, little grain, wear in chosen places: salt, damp, sun bleach, chipped paint. Not clean new toy wood |
| Metal | Sharper highlights, worn edges |
| Rock | Broad colored planes with carved breaks |
| Grass | Soft color masses with some solid clumps |

- **Same amount of detail everywhere.** The review found the lobster pot intricate, the barrel realistic, the deck clean and the rock smooth. The pot is redone and sets the level for the rest.
- **Three sizes of shape.** Large outline, middle shapes (shelves, overhangs, broken parts), small cracks and flowers. Our cliffs lack the middle.
- **Brightness in order:** frog, next landing, target or enemy, goal, scenery. Check in gray. Calm far windows and busy textures.
- **Nothing floats.** Shade, plants and wear where houses, posts and barrels meet the ground.
- **Broad color changes in grass:** cooler green, olive, straw, darker by the houses. Not lime all over.
- **Something in the distance:** headland, rocks offshore, rows of spruce, a livelier sea.
- **Avoid:** heavy outlines, brush strokes, photo surfaces, strong bloom, lots of screen effects.

## The plan

One finished section first: the red house, its slope, the path to the wharf and a piece of water. It then sets the standard for the rest.

| # | Job | Notes |
| --- | --- | --- |
| 0 | Finish the village's props and terrain | Built |
| 1 | **Light** | Try calmer settings first: `WharfClear.tres` has saturation 1.3 and contrast 1.22, and the wharf uses it too, so test on a copy. Softer, colored shade. A light of his own for the frog, so yellow and red hold in shade. Then test baked light (LightmapGI) on this section only |
| 2 | **Materials** | House, deck, barrel, rope and lobster pot agree with each other and with the frog |
| 3 | **Terrain** | Cliff outlines, grass color patches |
| 4 | **Composition** | A clear route and a good view behind it |
| 5 | **Life** | Washing line, chimney smoke with the wind, rocking boats, foam round rocks, a few gulls |
| 6 | Every other prop to this standard | Under way, with [the prop recipe](PropRecipe.md). Mostly our own scripts; Meshy only with the developer's yes before credits |

The first wharf is not rebuilt until this section works.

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
| Terrain | Bays and buttresses in the far hills, bays only in the cliff he walks under; earth streaks, lichen, wet foot | `sandstone()` in `village_ground_mesh.py`, `Bedding.gdshader` |
| Contact | Soft dark ground round the foot of every house | `FootShade.tres` |
| Composition | Three capes, rocks offshore, spruces in clumps, a moving sea with foam | `Tools/art/village_far.py`, `VillageSea.tres` |
| Life | Washing, smoke, boats on the swell, gulls, pots stacked by the teal shed, a leaning fence | `VillageLife.tscn` |
| Props | The lobster pot, made new to this standard and placed nine times ([before and after](../Images/lobster-pot-frog-standard.jpg)). **How to do the others: [the prop recipe](PropRecipe.md)** | `Tools/art/props/CarvedPot.py`, `CarvedProp.gdshader` |
| Contact | A soft dark patch under a prop on a level floor, for props that ask for it | `PropShade.tres`, `shade` in `build_dressing.py` |

**Not done:** baked light, and the light probes that go with it.

**Baked light needs:** second texture coordinates on every baked model, real meshes in place of greybox shapes, light probes for the frog and robots, and a layout that has stopped moving. A changed layout means baking again.

## Where the review meets earlier decisions

- **Camera closer in quiet parts:** the developer chose 10 m after playing. Ask before trying it.
- **Stacked lobster pots:** fine as scenery beside a shed. Pots he jumps on stay single.
- **Sweater detail at a distance:** through texture filtering only; the design stays.
