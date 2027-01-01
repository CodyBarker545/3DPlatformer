# Bring the world up to the frog

The developer liked the [handcrafted Newfoundland direction](../ArtDirection.md#a-handcrafted-newfoundland-adventure) on 27 December 2026. The frog stays as he is. The strongest props already work beside him. The next test is how they fit together during play.

## The standard

Every model is judged beside the frog, from the play camera, in sun and in shade.

| Material | Should look like |
| --- | --- |
| Frog skin | Smooth, wet highlights, subtle bumps |
| Sweater | Soft, chunky knit |
| Sou'wester, rubber | Deep color, broad reflections |
| Wood | Rounded edges, little grain, wear in chosen places: salt, damp, sun bleach, chipped paint. Not clean new toy wood |
| Metal | Sharper highlights, worn edges |
| Rock | Separate chunky blocks and slabs. Broad colored planes, big round edges, a few deep cracks, dark undersides. Cliffs follow Iron Cove instead: crisp fresh breaks, softer worn faces |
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

**What comes next, and in which order, is in one place: [Art order](../Roadmap.md#art-order) in the roadmap.** This page only says what "good" means.

- The village is where the finished look is tested. The [bay](../BayChallenges.md) replaces it, and gets the look once its greybox has been played.
- How each part of the village was made, and how to rebuild it: [How the village art is built](VillageArt.md).

**Review in play:** the same views in sun, shade, a run and a jump, in gray at quarter size, then flicker and frame rate. The developer plays it before it becomes the reference for other levels.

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
