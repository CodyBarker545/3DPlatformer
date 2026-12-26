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

- **Same amount of detail everywhere.** Today the lobster pot is intricate, the barrel realistic, the deck clean and the rock smooth.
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
| 0 | Finish the village's props and terrain | Both agents were paused on 26 December; see [Handoff](../Handoff.md). Rooftop route first, then the nine new Meshy models. Terrain adds the middle shapes and grass colors above |
| 1 | **Light** | Try calmer settings first: `WharfClear.tres` has saturation 1.3 and contrast 1.22, and the wharf uses it too, so test on a copy. Softer, colored shade. A light of his own for the frog, so yellow and red hold in shade. Then test baked light (LightmapGI) on this section only |
| 2 | **Materials** | House, deck, barrel, rope and lobster pot agree with each other and with the frog |
| 3 | **Terrain** | Cliff outlines, grass color patches |
| 4 | **Composition** | A clear route and a good view behind it |
| 5 | **Life** | Washing line, chimney smoke with the wind, rocking boats, foam round rocks, a few gulls |
| 6 | More props for the scenes, made to this standard | Meshy makes them. Pictures first, and the developer's yes before credits |

The first wharf is not rebuilt until this section works.

**Baked light needs:** second texture coordinates on every baked model, real meshes in place of greybox shapes, light probes for the frog and robots, and a layout that has stopped moving. A changed layout means baking again.

## Where the review meets earlier decisions

- **Camera closer in quiet parts:** the developer chose 10 m after playing. Ask before trying it.
- **Stacked lobster pots:** fine as scenery beside a shed. Pots he jumps on stay single.
- **Sweater detail at a distance:** through texture filtering only; the design stays.
