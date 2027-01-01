# Terrain

**The ground is part of the artwork, not a smooth surface with decorations on it.** From an art review the developer passed on, 28 December 2026: "update the art so we know what we have to do". It says how to do "Push the land further" in the [art direction](../ArtDirection.md#push-the-land-further). For the [bay](../BayChallenges.md); do not polish the old village's layout.

**The biggest gap is shape.** Flowers and grass have personality now, but what the frog runs on is still flat.

## Surfaces

Eight, made as one set. Each has color, bumps, roughness and height. Broad painted shapes, never photo surfaces.

| Surface | Looks like | Today |
| --- | --- | --- |
| Coastal grass | Rich green, broad painted variation | Built: cool, olive and straw patches in `Turf.gdshader`. Needs height |
| Wild meadow | Longer grass, yellow-green highlights | Blades in the ridge sample only. No ground surface |
| Moss | Deep, soft green round rocks | Missing |
| Worn footpath | Warm earth, stones set in it | Partly: earth with flat, painted stones |
| Exposed bedrock | Pink and purple sandstone | Partly: flat red rock |
| Cliff face | Broken, layered, mineral stains | Partly: `Bedding.gdshader`, on the old long wall |
| Shoreline | Wet stone, pebbles, dark seaweed | Partly: sand and pebbles; a weed band exists, switched off by default |
| Dry grass | Straw-gold on exposed hills | Color only |

## Shape

10 to 40 cm is enough to change how the land looks.

- Gentle rolls and shallow hollows; raised grassy shoulders beside paths.
- Bedrock breaking through; boulders sunk a third to a half into the ground.
- Uneven cliff edges with turf growing over them.
- Shallow drainage channels that run downhill through the meadow and end at the shore.

**So that the jumps survive:**

- **The bumps go into what he stands on, not only the picture.** Otherwise his feet float or sink. The village check allows 2.5 cm of difference.
- **Run-ups, landings, ledges and robot patrols stay level.** Put the shape beside the route, and where he only runs.
- No step he can trip on or grab by accident. Test one rolling patch with the real frog first: run, jump, long jump, crouch slide, ground shadow, camera.
- After each change of the land, rerun that level's route checks.

## Blending

| Technique | What it does | Today |
| --- | --- | --- |
| Height blending | Grass grows between stones instead of fading over them | Only a rough version at the lane's edge |
| Triplanar mapping | No stretched rock on steep faces | Missing. For rock only |
| Macro variation | Large areas of different ground color | Built for turf, missing for earth and rock |
| Detail bumps | Texture close to the frog, gone farther off | Built: fades from 2.8 to 11 m. Keep the fade, or the floor flickers |
| Distance blending | Hides repeats | Missing |
| Slope painting | Rock shows by itself where the land is steep | In the far hills only |
| Contact shade | Dark, soft ground under plants, rocks and houses | Houses and some props. Plants and rocks missing |

## Cliffs

How to build them: [How we make cliffs](CliffMethod.md). How to judge them: [Terrain research](TerrainResearch.md). Red layered rock on the sea cliffs, rounder grey-brown rock on the hills and low shore.

**The developer, 29 December:** "the cliffs are getting there", but "I still want more like modeled cliffs instead of just like textured". The measure is the way up to Death Mountain in the *Ocarina of Time* remake: the shape is modeled, and the paint only helps. Study it, never copy it.

Cut from a sculpt with its detail baked, not built from a bent wall, a height map or stacked blocks. Rose sandstone in tilted shelves, deep plum crevices, muted ochre lichen, moss on the crown, a dark wet foot.

**Test:** take every texture off. The outline must still say which cliff it is.

## Plants

| Have | Add |
| --- | --- |
| Daisies, buttercups, lupins, ferns, wind-bent spruce, low shrubs, bent grass | Fireweed, beach grass, low blueberry bushes, coastal scrub |

**Rocks carry plants too** (the developer, 28 December): moss on top, ferns and grass in the cracks, flowers at the foot. Leave the places he lands on bare.

Plant in uneven communities with different heights and densities. Leave open ground for running. Nothing tall within a stride of a landing or an edge.

## Light

Its own plan since 29 December: [Light and atmosphere](AtmosphereBayLevel.md).

## Rules it must respect

- **Pink means "shoot this".** Fireweed and lupins near a hook compete with it: the ridge sample already has pink lupins in one view with pink hooks. Keep fireweed purple-magenta and away from hooks and tongue targets.
- **Gold means checkpoint or reward.** Dry grass stays straw, lichen stays ochre; neither shines.
- **Landings stay steadily lit.** Cloud shadows are faint, or stay off the route.
- **Contact shade** is painted, baked or a soft patch where SSAO from [Forward+](AtmosphereBayLevel.md#forward-first) is not enough.
- **Calm floor, 60 fps.** Measure flicker and graphics time before and after. The village ground was at 2.68 ms.
- Calmer or Natural color is still the developer's choice.

## Terrain3D: test it, then decide

The review asks for a Terrain3D material library. Our rule was that Terrain3D is [not for the ground he plays on](FrogStandard.md#rules-for-art-work), because a height map has no overhangs and stretches on upright walls. Both can hold:

| Part | Way |
| --- | --- |
| Meadow, hills, paths, hollows | Terrain3D, **to be tested**. It blends by height and packs color with height, and bumps with roughness |
| Cliffs, overhangs, turf lips | Separate meshes, always: [sections cut from a sculpt](CliffMethod.md) |
| Lone rocks, sea stacks | [The rock kit](PropRecipe.md#the-rock-kit) |
| Far hills | Terrain3D, already tried across the bay in the ridge sample |

If the test misses on his footing, time or flicker, the same eight surfaces go into our own ground shader instead. No painting is lost.

## Order of work

The steps inside this one job. Where it sits among the other art jobs is in the [roadmap](../Roadmap.md#art-order).

One test place first, about 30 × 30 m: a path through meadow, a patch of bedrock, one cliff edge and a bit of shore. A scene of its own, so the bay's greybox can keep moving.

| # | Job | Done when |
| --- | --- | --- |
| 1 | Rolling ground in plain grey, 10 to 40 cm | The developer has run on it and it feels good |
| 2 | Three surfaces, coastal grass, footpath and bedrock, with height blending | Grass grows between the stones; flicker and time are measured |
| 3 | One cliff by [our cliff method](CliffMethod.md), no textures | The outline alone reads as Newfoundland |
| 4 | The other five surfaces, slope painting, triplanar rock | No stretching or visible repeats from 4, 10 and 40 m |
| 5 | Plant communities with fireweed, beach grass, blueberry and scrub, with contact shade | Nothing hides a landing or a hook |
| 6 | The picked [light](AtmosphereBayLevel.md) on it | Frog, landing and hook still stand out in grey |
| 7 | The developer compares it with the ridge sample and picks | Then it goes to the bay, area by area |

**Tested so far, 28 December, waiting for the developer's pick:** new grass and bedrock beside today's ground. Shapes come from two free CC0 sets, [Stylized Grass 002](https://3dtextures.me/2020/07/28/stylized-grass-002/) and [Stylized Cliff Rock 005](https://3dtextures.me/2024/08/21/stylized-cliff-rock-005/); the colors are ours, and grass grows into the cracks by height. Flicker and cost are not measured, and nothing is in the game. The files are on the portable drive, `F:/PlatformerScratch/textures/`: `SHORTLIST.md` for all candidates, `test/` for the shader and film script.

**Start from** Codex's [ridge sample](VillageArt.md#the-landscape) (press O in the village): [the meadow](../Images/ridge-coast.jpg), [from the side](../Images/ridge-side.jpg). It already has the tilted seams, lichen, mixed flowers and far hills. It does not change the ground's shape.
