# Art direction

**A fun, bright GameCube-era 3D platformer, painted and crooked, set in a larger-than-life Newfoundland, seen from frog height.**

This page is the whole look at a glance. Open the page below that fits the job.

| Working on | Read |
| --- | --- |
| Props, scenery, textures, materials | [Props](Art/Props.md) |
| A zone's theme, colors, weather, enemies | [Zones](Art/Zones.md) |
| Sky, water, reflections, which effects to use | [Rendering](Art/Rendering.md) |
| Lighting, fog, ink lines, making jumps readable | [Light and readability](Art/Light.md) |
| Finding the final style: **being tested** | [Art plan](ArtPlan.md), [how other games do it](Art/LookReport.md) |
| What our game is still missing, biggest gap first (research, not decided) | [What is missing](Art/WhatsMissing.md) |
| Techniques with sources: hero color, outlines, crooked shapes | [Techniques](Art/Techniques.md) |
| Proving the look in the game | [Wharf style test](Art/StyleTest.md) |
| The frog himself | [Frog hero](FrogHero.md) |
| Dust, flashes, shake | [Effects](Effects.md) |

## Decided

From the developer. Change these only with their say, recorded in [Decisions](Decisions.md).

1. **Bright and fun.** Colorful, energetic and warm. Not dark, stormy or moody: that direction was tried and dropped on 24 December 2026. Only the robots and the lobster boss are a little eerie.
2. **Newfoundland, exaggerated with affection.** Laugh with the place, never at it.
3. **Chunky, bent shapes.** Thick, slightly crooked props with big painted detail.
4. **Ink lines, on scenery too.** The frog and robots have the strongest outline, so they are never lost. ([23 December](Decisions.md#23-december-2026-regular-sky-regular-water-crooked-wharf))
5. **Painted, mostly matte surfaces.** Broad brushstrokes, not photo textures.
6. **Weather and light change by zone.** Every zone fills in the same [mood sheet](Art/Zones.md#mood-sheet).
7. **Pink means "shoot this".** Gold is for checkpoints and rewards. No straw or gold rim on landing spots (greybox courses still use gold stripes).

**Being tried:** [the little stuff is the level](#the-little-stuff-is-the-level). Keep or drop it after a greybox test.

**Newest pick, 23 December:** the wharf has a [regular blue sky, regular water and very crooked shapes](Decisions.md#23-december-2026-regular-sky-regular-water-crooked-wharf), with today's paint, ink and outline ([picture](Images/wharf-clear.jpg)). Where the notes below aim for the painting's storm sky and painted sea, this pick wins.

## How close are we to the wharf painting?

The target is [wharf.png](LevelConcepts/wharf.png). On 22 December the developer said "I feel we are on the way", then "I am really liking the art direction now". Use this look for new levels and props. Latest side by side: [wharf-look-7.png](Images/wharf-look-7.png). How each part works: [Rendering](Art/Rendering.md#painted-look).

**What got us here, most useful first**

1. **Stepped light.** Light falls in flat steps with a brushed edge, and shade turns violet instead of grey.
2. **Sharp repeating brushwork** in place of one blurry picture stretched over each model.
3. **Snapped colors.** Each prop's soft colors snap to six clean paints, so borders look brushed, not smeared.
4. **Real separate boards and tin sheets** on the shed, with dark ink gaps.
5. **A quiet background.** Sky and cliff colors were read off the painting, so red, pink and gold stand out.
6. **Warm windows and lanterns,** thin ink outlines, nets, ropes and torn flags. Gold and pale straw landing edges were both tried and dropped.
7. **A stepped shed with four roofs** in place of one box.

Fine line detail, measured the same way in both: painting 0.039, wharf before 0.017 to 0.028, wharf now 0.031 to 0.033.

**Built 23 December, waiting for the developer to play it: the big shed brought up to the boat** ([before and after](Images/shed-before-after.jpg)).

1. **Light:** baked shade under the eaves, porch and decks.
2. **Roof:** painted tin sheets with ribs, nails and small rust, and wall boards cut to the roof line.
3. **Lids** match the fish boxes. **Walls** bend less, above all the wheelhouse.

**Next: a Super Mario Sunshine-style sea,** asked for by the developer on 23 December. Built as a test, waiting for the pick: in `StyleTest.tscn`, F2, water "Clear and sunny" ([beside the current sea](Images/sunny-water.jpg)). It has a sandy floor, light lines that cross, a bright far band and foam where things break the surface. Same drawing cost (2.2 ms) and flicker as the current sea. How it works: [Sunshine notes](Art/LookClassics.md#super-mario-sunshine), `SunnyWater.gdshader`, `Seabed.gdshader`. Swimming is a separate, later job.

**What would bring us closer, biggest first**

1. **Waves.** The painting has big curling crests and spray up the posts. Ours is flat with white patches.
2. ~~**Deeper darks.**~~ Dropped with the dark look. History: on 23 December the developer chose a darker wharf, so fog, fill light and contrast in `WharfStorm.tres` changed ([picture](Images/wharf-darker.jpg)). The painting still has more under eaves, decks and beams. Paint or bake shade into those places.
3. **Heavier timber.** Thick bent posts and a big crane beam with rope wrapped around it.
4. **Paint the last smooth things:** hanging ropes, checkpoint pads, puddles, lanterns and the flies.
5. **Sky strokes** are long and even. The painting's are shorter, torn and more mixed.

**Rule for houses, from the developer:** boards run level and each laps over the one below, like old Newfoundland clapboard. Never upright, even though the painting shows them that way.

**Watch:** with ink on scenery, check the frog still stands out against the red shed, because his sweater is red too.

## The little stuff is the level

The frog is frog-sized. The level is the ordinary clutter around him: fish boxes, lobster pots, boats, tools and rope on a wharf, not a wharf built as a giant obstacle course.

- **The place is the backdrop, the objects are the platforms.** Sheds, cliffs and the harbour set the scene and give bearings.
- **Everything is there for a reason.** Pots are stacked for the season, a boat is half unloaded, a net is hung to dry. Tilt or stack things to make a route, but keep it believable.
- **One scale for the whole level.** When a jump doesn't work, change the arrangement, not the size of the object.
- **Show his size at the start.** Put something everyone knows, such as a rubber boot, beside the first path.

Object sizes are in the [level design guide](LevelDesign.md#building-from-everyday-objects-ours).

## Quick test for any picture or screenshot

Look at it from the normal gameplay camera, at a quarter of its size. If any answer is no, fix it before adding detail.

1. Can you find the frog in one second?
2. Can you see where to go next, and where he can land?
3. Is pink only on tongue targets?
4. Would someone guess the place without a caption?
5. Does it look fun rather than creepy?

## Where the look comes from

- **Shapes and surfaces:** [Bianco Hills](https://noclip.website/#sms/bianco0) for painted terrain and terraces, [Bob-omb Battlefield](https://noclip.website/#sm64ds/6) for a clear view from the start, [Mad Monster Mansion](https://noclip.website/#bk/1B) for warm light in the dark. Study them; never copy their assets.
- **Line, color and place:** the [Newfoundland paintings](LevelConcepts/Newfoundland.md).
- **Real places:** [Scouting St. John's](LevelConcepts/StJohns.md).
