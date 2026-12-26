# Art plan

**Where we are, 25 December 2026:** the [look](ArtDirection.md#the-look) is locked: a modern GameCube game, with depth. The [wharf corner](Images/corner-test.jpg) is built in it and waits for the developer's color choice. The developer then said the village greybox "might be the best place to test my art direction". Greybox level design does not wait for any of this.

**Since 26 December the order of work is in [Bring the world up to the frog](Art/FrogStandard.md#the-plan).** The table below is the longer list behind it.

## Next, in this order

| # | Job | Why |
| --- | --- | --- |
| 1 | Developer plays `CornerTest.tscn` and picks **Calmer** or **Natural** | Only they approve a look. Until then new work uses Calmer, which they wanted to try first |
| 2 | **Village art, patch by patch** (below) | The first place with ground, buildings, plants, sea and a far view together |
| 3 | The rest of the village, once its layout is settled | Never dress a layout that is still moving |
| 4 | The first wharf: boards, boxes, pots, then the boat and big shed | It has the most old-look pieces to redo |
| 5 | Baked soft light, dust and hit stars in real levels | Finish |

More techniques, with costs: [look breakdown](Art/LookBreakdown.md#what-we-are-not-using-best-value-first).

## The village art, patch by patch

Approved 25 December: "I like to use this stage for my art direction now, we need to start small and work our way up". It lives in `Village.tscn` itself: finished ground and houses laid over the greybox, which stays underneath as what he stands on. The developer walks on each patch before the next one starts.

| Patch | What | How |
| --- | --- | --- |
| 1, about 14 x 14 m, by the red house. **Built 25 December, not approved** ([pictures](Images/village-art-1.jpg), [how](Art/Props.md#the-village-ground)) | The ground: grass top with a thick rounded lip over red rock, dirt lane, a few pebbles, grass clumps, flowers (lupins, buttercups, daisies), new light | Blender, carved like the corner's boards. Collision stays as flat as the greybox. Clumps scattered by a script, moved by the free wind shader in [Rendering](Art/Rendering.md) |
| 2, **houses and wharf gear placed 25 December, not approved** ([pictures](Images/village-art-houses.jpg), [how](Art/Props.md#houses-and-props-in-the-village)). Fence and washing line still to do | The red house, a fence, the washing line | Our model, rounded and with depth baked from the detailed original |
| 3 | Down to the beach edge and the start of the wharf | The corner's boards, post, box and boot, new pebbles and red rocks |
| 4 | Sea, sky, far hill, spruce, lighthouse | Spruce from Meshy only if ours looks poor. Ask before credits |

**Must hold:** 60 fps with room to spare, calm when running (grass can shimmer, so it is short, thick and thins out far away), ledges readable from 10 m, no grass hiding a landing or an edge, the green frog easy to find on green ground.

**Terrain3D: not for the ground he plays on.** Version 1.1.0 is installed and supports our Godot and our renderer ([platforms](https://terrain3d.readthedocs.io/en/stable/docs/platforms.html), [releases](https://github.com/TokisanGames/Terrain3D/releases)). But it is a height map: no overhangs, and upright walls stretch. The village is made of upright steps with thick lips. Its grass painter works on its own ground, not on our models. Worth another look for a big open zone with rolling hills.

## Waiting for the developer

- **Clearing out the test looks** in the F2 menu. Nothing is removed. A copy is in `F:\PlatformerBackup\2026-12-25-looks`; it does not have "Cartoon, detailed".

## Rules

- Tests stay out of real levels until the developer approves. Compare pictures, not only settings.
- Improve one real thing, put it beside the old one, and let the developer choose.
- Keep flicker near the wharf now: 2.80 along the deck, 8.16 across, measured 25 December without scenery ink (`Tools/measure_flicker.gd`).
- Meshy costs credits. Ask every time.

## How we got here

| When | What happened |
| --- | --- |
| 22 December | Painted boards and stepped light brought the wharf near its painting: "I am really liking the art direction now" |
| 23 December | Three rounds of looks. Pick: the look we had, with a regular sky and water, very crooked |
| 24 December | The dark mood was dropped. "Stylised 3D Art is where I think we are headed". Outline set to 1 |
| 24 and 25 December | Cartoon, then Painted comic, between the game, Cartoon and Inked comic |
| 25 December | "The game now is still the best", then the real problem: "the flatness of everything". Modern GameCube, with depth |

What each look did and what he said: [style test](Art/StyleTest.md). Pictures of older tries: [mock-ups](Images/style-options.jpg), [fish box](Images/fishbox-painted-test.jpg), [repainted wharf](Images/wharf-repaint.jpg), [light](Images/light-options.jpg).
