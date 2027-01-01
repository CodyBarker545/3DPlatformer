# What makes each look: the full breakdown

**Archived 1 January 2027.** Do not build from this.

Part of the [art direction](../../ArtDirection.md). Written 25 December 2026 from our own shaders, settings and measurements. "Measured" means we counted it. "My read" is an opinion. Advice here is **proposed**, not decided.

**Since then:** the developer picked [the game now](../../ArtDirection.md) over the other looks. The breakdown and the list of unused techniques still hold. What art there is to do is on the [roadmap](../../Roadmap.md#art).

## The short answer

1. **Hand painting is not what holds us back. Uneven sharpness probably is.** The frog's skin has about 885 texture pixels per metre. The big shed has 9. The same picture holds razor-sharp and very blurry things.
2. **Shade decides the mood more than texture does.** The looks differ most in how dark shade is, what color it is, and how hard its edge is.
3. **Fine marks and dark floor gaps cause the flicker.** The calmest looks have the fewest of both.
4. **Best next step:** one shared set of sharp, simple wood, tin and paint pictures for every building, at one size. Then baked soft light, then rounded edges.

## How a picture is made in our game

| Layer | What it does | What goes wrong when it is off |
| --- | --- | --- |
| 1. Shape | The outline of things, crooked or straight | Dull, even with good paint |
| 2. Texture | Color and marks on the surface | Too few marks looks like plastic. Too many looks like noise |
| 3. Sharpness | Texture pixels per metre | Blurry next to crisp, so things look pasted together |
| 4. Sunlight | Which side is lit, and how hard the edge is | Soft looks real, hard looks drawn |
| 5. Shade | Color and brightness where the sun does not reach | Black kills color. Pale goes flat |
| 6. Line | Dark edge round things | None: soft. Everywhere: busy and tiring |
| 7. Sky and fog | Sets the color of shade and pushes far things back | Everything looks equally close |
| 8. Final color | Contrast and strength over the whole picture | Washed out, or neon |

## Every look, part by part

"Shade fill" is the light shade gets. Lower is darker.

| Look | Texture | Sunlight | Shade | Line | Final color |
| --- | --- | --- | --- | --- | --- |
| **The game now** | Hand-painted strokes, chips, baked dark corners | Two steps with a ragged, brushed edge | Violet-blue, fill 0.43 | On scenery, drawn seams too | Contrast 1.22, color 1.3 |
| **Painted, no ink** (two versions) | Same | Same | Same | None on scenery. One version keeps it on characters | Same |
| **A. Storybook night** | Same | Soft roll, no step, cool moon | Deep blue, fill 0.5 | Characters only | Contrast 1.12, color 1.05 |
| **B. Crooked and colorful** | None: one plain color per part | One soft step and a gentle rise | Violet, fill 0.6, very thick fog | None at all | Contrast 1.06, color 1.12 |
| **C. Inked comic** | Same paint, pressed into 5 levels | One hard step | **Near black, fill 0.22** | Thick, swelling, on everything | Contrast 1.05, color 1.12 |
| **D. Bold ink** | Small marks melted away on screen | One hard step | Solid black in folds, fill 0.36 | Thick, plus lines inside shapes | Contrast 1.04, color 1.25 |
| **E. Comic night** | As D | Cool moon, strong pink lamps | Black between two lights, fill 0.42 | Thick | Contrast 1.15, color 1.2 |
| **Cel shaded, clean** | Flat on built things | One crisp step | Blue lean | Even black line | As the game now |
| **Cel shaded, painted** | Paint pressed into 4 levels | One crisp step | Blue lean | Even black line | As the game now |
| **Cartoon** | A few broad soft marks, tops pale and sides dark | One step and a soft rise | Lilac, fill 0.62 | Frog and robots only, 1 pixel | Contrast 1.18, color 1.2 |
| **Painted comic** (tried, not picked) | Drawn grain, knots, nails, sharp chips | One step with brushed strokes across it | **Violet-blue**, cool edge light | Near props only, gone by 26 m | Contrast 1.22, color 1.22 |

## What causes what

| You said | Look | Cause |
| --- | --- | --- |
| "Looks fuzz" | Ink and watercolor | Lines were drawn round every speck of paint. Clean shapes have to come first |
| "Very bad effect on my eyes", "eye strain" | The game, then C | Dark gaps between floor boards flash past as he runs. C also flashes slowly, 43 against 39 for the game then, because its light and shade are so far apart |
| "All just blends together" | B | No line, no texture and thick fog, all at once. Nothing was left to separate things but color |
| "Losing texture detail" | Cartoon | Its pictures are cleaned copies of blurry ones. There was no sharp detail to keep |
| "Something is missing" | C | Shade gets half the light the game now gives it, so its color dies. No second light, and all wood turned the same tan |
| "I like the robots" | Cartoon | They ignore the world's shade and carry their own: mint body, a hard white window shine, an eye that is always lit |
| "The game now without ink is the closest" | Painted, no ink | The paint and light were already good. The line was the noise |

**Flicker, measured (lower is calmer):**

| Look | Running along the deck | Across it |
| --- | --- | --- |
| The game now | 2.88 | 8.48 |
| Cel shaded, painted | 2.71 | 8.89 |
| Cel shaded, clean | 1.89 | 6.53 |
| C. Inked comic, calmer floor | 1.92 | 6.39 |
| D. Bold ink | 1.72 | 5.15 |
| Cartoon | 1.66 | 5.37 |
| **Painted comic** | 2.05 | 5.63 |

The two cel looks have the same light and line. Only the texture differs, so **the texture's small marks add most of that flicker.** Measured on different days, so small differences mean nothing.

## The big finding: sharpness

At the 10 m camera, one metre of the wharf covers about 77 screen pixels. A texture needs at least that many per metre to look crisp, and about 260 when the camera is 3 m away.

| Thing | Texture pixels per metre | At 10 m |
| --- | --- | --- |
| Big shed, long shed | 9 | Very blurry |
| Red shed | 12 | Very blurry |
| Teal shed | 16 | Very blurry |
| **Boat** | 22 | Blurry |
| Lobster pot, rope coil | 41 to 42 | Soft |
| Tub, anchor, buoy | 50 to 64 | Slightly soft |
| Fish box, hand painted | 108 | Crisp |
| Robots | 179 to 335 | Crisp |
| Frog's skin | 885 | Far more than you can see |
| Frog's sweater | 1,725 | Far more than you can see |

- **We hide it today** by laying sharp repeating brush strokes over the blurry picture, and by building real boards on the big and red sheds. That is clever, but the strokes do not know what they are on. A plank, a door and a window frame get the same marks.
- **It explains the fish box.** You approved it, and it is the only big prop painted by hand at a proper size.
- **Meshy cuts a model's picture into hundreds of tiny scraps.** Much of the picture is wasted, and nobody can paint a whole board across scraps.
- **Some light is already painted in.** The boat's picture has dark hollows on its hull. Those stay dark even when the sun is on them, which argues with the real sun. The lobster pot and red shed look less affected.

## What we already do well

- Stepped sunlight with a brushed edge, and colored shade
- Dark corners and worn edges baked per prop
- Outline that keeps its width at any distance
- Crooked shapes, far fog, painted cliffs, sky-matched light
- Real boards on the floor and the two main sheds

## What we are not using, best value first

Sizes are guesses. "Free" means no Meshy credits.

| # | Technique | What it does for us | Size |
| --- | --- | --- | --- |
| 1 | **Shared material sheets** ("trim sheets") | One picture holds sharp planks, trim, tin, rope and doors. Every building uses it, so all wood matches and stays crisp at any size | Large, free. **Try on one shed first** |
| 2 | **One sharpness rule** | Every prop gets about 100 to 150 pixels per metre, the frog more | Comes with 1 |
| 3 | **Edge smoothing (MSAA)** | Takes the stair steps off lines and roofs. It is off now. Measured cost about 0.5 ms of the 16.7 we have | Tiny |
| 4 | **Baked soft light** | Red shed glows onto the floor, shade gets lighter near bright walls. The main thing that makes simple textures look rich | Medium. Moving things need separate care |
| 5 | **Rounded edges on models** | Chunky corners catch a bright line of sun, so shapes read without ink | Medium, a few props at a time |
| 6 | **Light made for the frog** | He keeps his color in shade in every look, as in Cartoon. His hat turns olive in shade today | Small |
| 7 | **Second light on edges** | Cool rim on the dark side. Tried in Painted comic. A small change | Built as a test |
| 8 | **Hand-set shading direction** | We tell the light how to fall on his face, so shade makes clean shapes and not blotches | Medium |
| 9 | **Line that swells by hand** | Thick on the outside, thin on fingers and folds | Medium |
| 10 | **Cloud shadows** | Big soft shapes drift over the deck. Life and contrast, no texture needed | Small, but may tire the eyes |
| 11 | **Reflections in wet spots** | Puddles and company metal show the sky and shed | Small to medium |
| 12 | **Decals** | Fish scales, rope marks, painted signs and tar, only where they tell a story | Small each |
| 13 | **Color chart per zone** | One final color recipe per place. Wait for a second zone | Small, later |
| 14 | **Bump maps on props** | Grain that catches light. Useful for the "Natural" texture test. It would fight a clean comic look | Medium |

**Leave alone:** ray tracing, film grain, motion blur, lens dirt and very detailed models. They fight the look or your eyes, or cost far too much.

## What to do, in order

In short: prove a sharp, shared texture sheet on the red shed before repainting anything else.

## How sure we are

- **Measured:** sharpness on the real wharf (the middle value over each model, with its picture at full size), flicker, light and color settings.
- **My read:** the link between uneven sharpness and "something is off". It fits what you liked and disliked, but only the shed test can prove it.
- **From general knowledge and our earlier studies**, not new research: what the unused techniques do. Sources are in [Techniques](Techniques.md), [classics](LookClassics.md) and [modern games](LookModern.md).
