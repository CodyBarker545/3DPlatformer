# Light and atmosphere

**A beautiful summer afternoon in Newfoundland: a childhood memory of home, built as a crafted 3D platformer.** From an art review the developer passed on, 29 December 2026. Its main point: light and air now make a bigger difference than more assets.

This page is the plan. Rules for readable jumps stay in [Light and readability](Light.md); the ground itself is in [Terrain](Terrain.md). It is for the village and the [bay](../BayChallenges.md). Other zones keep [their own weather](Zones.md#mood-sheet).

**The biggest gap is contact.** Good new assets still look placed on top of the world.

## Forward+ first

**Wanted: version 4,** Forward+ together with the new sun and haze (developer, 29 December 2026). In the project since that day. **Played 29 December:** "New light looks cool", bright and not too dark, but "I still feel like there's an FPS issue. Maybe we need to tone down the light". Before, it used Godot's lighter "Mobile" renderer. Phones [are not a goal](../Decisions.md), so nothing ties us to it.

| | Mobile | Forward+, now |
| --- | --- | --- |
| Glow, color grading, reflection probes, baked light, 4x MSAA | Yes | Yes |
| Decals | 8 on one surface | No such limit |
| Contact shade (SSAO), bounced light (SSIL), screen reflections (SSR) | No | Yes |
| Volumetric fog, which gives real sun shafts | No | Yes |
| Sun shadows that soften with distance; TAA for far plants | No | Yes |

From Godot's [renderer page](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html).

**First try, 29 December 2026,** in a copy of the project: [the pictures](../Images/renderer-compare.jpg). Graphics time at 1920 x 1080 on the GTX 1660 Ti, middle and slow (99th percent) frames. 60 fps allows 16.7 ms for everything.

| Version | Village from the lighthouse | From a roof | Meadow |
| --- | --- | --- | --- |
| 1. Today, Mobile | 7.6 / 10.8 ms | 6.9 / 10.0 | 9.8 / 13.1 |
| 2. Mobile, new sun and haze | 7.9 / 11.1 | 7.1 / 10.1 | 10.1 / 13.6 |
| Forward+, nothing changed | 11.2 / 14.2 | 9.5 / 12.2 | 10.2 / 13.5 |
| 3. Forward+, new sun and haze, contact shade | 12.7 / 16.3 | 11.2 / 14.4 | 12.2 / 15.8 |
| 4. The same with bounced light and soft shadows | 16.0 / 20.2 | 13.2 / 16.5 | 14.5 / 17.5 |

- **Changing the renderer alone changes almost nothing** you can see. It opens the door to the rest.
- **The new sun and thinner haze are the biggest step,** cost next to nothing and work in both.
- **Version 4 at full quality misses 60 fps.** With savings it fits:

| Version 4 | Village from the lighthouse | From a roof | Meadow |
| --- | --- | --- | --- |
| Full quality | 15.8 / 16.2 ms | 14.6 / 15.0 | 17.3 / 17.8 |
| Contact shade and bounced light at half size, low quality | 13.8 / 14.3 | 12.2 / 12.6 | 13.3 / 13.8 |
| **The same, plus 2x edge smoothing (MSAA) and simpler models sooner (LOD 3)** | **11.0 / 11.2** | **10.4 / 10.7** | **11.3 / 11.6** |

- **[Side by side](../Images/forward-plus-savings.jpg) they are hard to tell apart** in a still picture. 2x smoothing may shimmer more in motion: measure that first.
- **Where the time goes,** measured 29 December in three village views: hiding every rock face saves about 0.6 ms, all spruce 0.7, all grass 0.3 to 1.0, all props and houses 0.0 to 0.7. **Props are 6 percent of the village's 10.5 million triangles.** Most of the 11 ms is paid per pixel, by light and effects.
- **While the camera moves over the fields,** with the editor also open: 12.0 ms a frame, slow frames 19.0, so it can dip under 60 fps. Without bounced light and contact shade 9.2 and 16.4. The processor's drawing takes about 2 ms.
- **In the game since 29 December:** far rock faces (`lod_bias` 0.2) and spruce (0.3) turn simpler sooner, for about 0.5 ms. At 4 m nothing changes; at 40 m under 2 percent of the picture differs clearly.
- **What a frame goes to** (1080p, GTX 1660 Ti, still camera, editor open, 8.9 to 10.4 ms in all): contact shade and bounced light together 1.9 to 3.6 ms, sun shadows 1.2 to 1.5, edge smoothing 1.0 to 1.3, ground materials 0.5 to 2.4, glow 0.7, sea 0.4 to 1.8. Most of it grows with the number of pixels: at half size the picture is 4.6 to 4.9 ms faster.
- **Tested, not in the game:** 3D at 77 percent sharpened with FSR, plus SMAA instead of MSAA, saves 2.5 to 2.9 ms. Stills look close to today; shade is slightly grainier. Shimmer while moving is not checked. A smaller shadow map and fewer glow levels save nothing useful.
- Fewer or nearer sun shadows saved nothing.
- **Version 2 can be the low graphics setting.** It needs a restart, because Godot picks the renderer at launch.
- Still to do: flicker, the frog in play, reflections, volumetric fog, and a full look at the older levels (nine starting views look the same in both). The camera stood still, and each version was timed once or twice.

**To compare,** start Godot with `--rendering-method mobile`. To go back for good, set the renderer to Mobile in the project settings. The new sun and haze work in both.

## The showcase, three versions

Around the red house, the wharf and the cliffs beside them. Water, plants, houses, rock, wood and the frog are all there.

| Version | What it is |
| --- | --- |
| **A** | The village as it is. The baseline |
| **B, painted coastal sunshine** | Warmer sun, bluer shade, painted contact shade, layered air. Works in both renderers |
| **C, premium** | B in Forward+, with contact shade, bounced light and reflections from the renderer |

- **Five fixed cameras,** the same for all three: the lane below the red house, the wharf toward the lighthouse, the foot of a cliff, the water's edge, and a roof on the rooftop run.
- **For each, a picture, a grey picture, graphics time and flicker.** Then run it with the real frog.
- **Leaning to C,** with B as the low setting.
- **To switch for good,** Forward+ must look clearly better from the play camera, hold 60 fps with room to spare in the busiest view, keep flicker no worse, and leave every shader and older level working.

## 1. Sun, shade and contact

| Wanted | Today | To do |
| --- | --- | --- |
| Warm sun on grass, roofs and cliffs | A nearly white sun, `Village.tscn` | Warmer and a little lower; keep whites from burning out |
| Cool blue-violet shade | Even lilac fill, so shade is flat | Less fill and bluer. Shade keeps its color, never black |
| Contact shade | Under houses and some props (`FootShade`, `PropShade`) | Under trees, bushes, rocks, posts and fences, and where grass meets a wall |
| Dark corners under eaves and between rocks | Baked into most houses and the rose ledge | The rest: baked in B, SSAO in C |
| Bounced light | None | Green under trees, warm beside painted walls: by hand in B, SSIL in C |
| Soft shadow edges | Godot's defaults, 120 m reach | Better filtering, sharper near the frog |

## 2. Air and distance

The lighthouse view shows the problem: the whole village behind the tower is pale, not only the horizon.

| Layer | Look |
| --- | --- |
| Near | Rich color, crisp, deep shade. No haze at all |
| Middle | A little cooler, with clear outlines |
| Far | Soft blue-lavender haze |
| Horizon | Islands and headlands as simple shapes, each paler than the last |

- **Give the far land its own color and contrast first,** then add haze. Haze on pale hills makes them paler.
- **Cloud shadows** drift slowly over hills, sea and open meadow. On the route they are very faint: landings stay steadily lit.

## 3. The sea

**One of the game's signatures.** It should feel alive when the frog stands still.

| Wanted | Today |
| --- | --- |
| Turquoise shallows into deep Atlantic blue | Two close blue-greens. The see-through test, `SunnyWater.gdshader`, was never picked or turned down: start there |
| Foam that gathers and draws back round rocks | A steady band |
| Small waves breaking on cliffs, now and then a burst of spray | None in the village |
| Dark wet rock at the waterline | The red rock has it; posts, hulls and other rocks to do |
| Broken sun sparkle | Weak |
| Light patterns on the bottom, in the shallows only | In the see-through test |
| Reflections of the houses and lighthouse | Sky only. A blurred probe in B, SSR in C |

**Built in the village, 29 December 2026** ([before and after](../Images/new-sea.jpg)), liked by the developer ("The sea looks cool"): turquoise shallows, darker channels, broken glints, foam that comes and goes, mirrored houses and boats, and waves that strike 105 places on the rocks (`SeaSpray.tscn`).

- `VillageSea.gdshader` reads the distance to land from `ShoreMap.png`. **Redraw the map when the coast moves,** with `Tools/art/shore_map.gd` and then `shore_map.py`.
- Graphics time in five sea views: 7.1 to 12.0 ms, slow frames 13.1 at most.
- Shimmer when he moves past it at 10 m/s: 2.76 before, 3.48 now. The meadow is at 7.5.
- Still to do: a sound for the waves.

**Sparkle stays broken and away from the route.** Water that glitters everywhere hides the frog, the hooks and the coins.

## 4. Plants in light and wind

| Wanted | Today |
| --- | --- |
| Tips that glow with the sun behind them | Some light through the leaves; make it show |
| Sunny yellow-green outside, deep green inside | On bushes and the new spruce |
| Gusts that cross a whole meadow | Built for grass, flowers and washing |
| **Everything in one breeze** | Not yet. Grass and washing share one wind; bushes, new spruce, wharf flags and smoke each have their own numbers. Make one shared wind, with its own delay for each kind |
| Grass that bends round the frog | [Planned](../Effects.md#the-world-reacts) |
| Loose petals and grass in a gust | None. A few, in flower patches |
| Darker ground under thick plants | Partly |

Trees on the far hills stay still, so nothing shimmers far away.

## 5. A living place

The list of small things and where each belongs is in [Effects](../Effects.md#the-coast-is-alive). **Few and in the right place.** No particles over every square metre.

## 6. Materials that catch light differently

| Material | Aim |
| --- | --- |
| Cliffs | Small mineral glints on ledges, dark recesses |
| Wood | Warm grain, worn edges smoother than the middle |
| Metal | Small bright highlights on **dark, rusty or painted** metal. Pale, polished sheet metal stays the company's: it means "the tongue slips" |
| Windows | A soft blue piece of sky. No orange glow by day; the red house and store still have it |
| Grass | Soft and scattered, never glossy |
| Wet things | Darker, richer and shinier |
| Frog | Slightly stronger highlights on skin and eyes. **Show him beside today's frog before changing him** |

## 7. Last touches

Small, one at a time, after the rest: glow on the brightest spots only, light color grading, better edges on far plants, soft sun glare when he faces the sun. Sun shafts through trees and a very faint vignette are tests; drop them if nobody misses them.

**Left out:** motion blur, heavy glow, chromatic aberration, and blur over anything he can reach.

## Rules that win over beauty

- **Bright and fun.** Richer shade is not darker mood. No storm, no gloom.
- **Order of importance:** frog, next landing, hook, enemies, landmark, everything else. Test in grey.
- **Pink means shoot, gold means reward.** Golden light may fall on things; pollen, sparkle and petals are cream, white or violet.
- **60 fps with room to spare,** and [flicker](Light.md) no worse than before.
- **Effects are only a picture.** Nothing here changes what he stands on.

## When each job is done

**The order is in the [roadmap](../Roadmap.md#art-order);** this table says when each job is done. From a second review of the pictures, 29 December 2026. Its first rule: **protect the look the village now has; exaggerate, don't chase realism.**

| Job | Done when |
| --- | --- |
| Version 4's light in the village, with the savings | The developer has played it at a steady 60 fps |
| **Sea and shoreline** | It holds up for a minute with the frog standing still |
| **Movement and weather:** cloud shadows, one shared wind, spray, petals, smoke that follows the wind | A gust can be followed from the grass to the trees |
| **One kind of cliff everywhere.** The big pink cliffs across the water are smooth beside the village's own ([Terrain](Terrain.md)) | Near and far cliffs look like the same rock |
| **Plant color:** blue-green spruce, lighter new growth, dark forest insides, a little golden-green | No two neighbouring clumps are the same green |
| **Signs of life between the houses:** nets on racks, stacked firewood, fish flakes, gardens, worn fences, footpaths | Each spot tells who works there |
| Materials, color grading, speed and last touches | 60 fps in the busiest view of the village and the bay |

**Work on it in the village; carry it to the bay** once picked. Numbers go in shared materials and one environment file, so the bay gets them without redoing the work.
