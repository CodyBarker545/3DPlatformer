# How good cliffs and land are made, and what we should do

Researched 1 January 2027, for the harbour cliff and then the [bay](../BayChallenges.md). It adds to [Terrain](Terrain.md) and [Techniques](../Archive/Look/Techniques.md) and does not repeat them. The developer chose two kinds of rock the same day (C below); the rest is advice, not decided.

How to read the claims: **[number]** is a page we opened, listed at the end. **Not opened** means only a search summary was seen. **Measured** means we counted it in our own files. **Our guess** means no source gave an answer.

## The answer in short

- **Professionals** choose the big shape first, sculpt a few large rocks very well, and overlap them many times. They judge the rocks *as a group*, in the game, in grey.
- **AI builders** get good layouts and quick rough scenes. We found no shown example of an agent-made cliff that holds up close. Iron Cove, which agents here built with code, is our own best evidence that it can be done.
- **Why Iron Cove works and the harbour does not:** Iron Cove began as one lopsided mass, with each slab and crack placed on purpose. The harbour cliff is many box-shaped rocks that all follow the same rule.
- **So:** keep code for the layout, the joins and the game files. Use Iron Cove as the sculpted source. Spend a few hours of a person's hands on the big shapes.

## Recommended: the next cliff

Words used: a **section** is one cut piece of cliff. **Baking** saves the detail of a heavy model into pictures that a light model wears. **Beds** are the rock's layers. **Joints** are the cracks across them.

| # | Step | Who | Check before going on | Likely failure |
| --- | --- | --- | --- | --- |
| 1 | Save three fixed views: play camera at 10 m, foot of the climb, whole cliff. Render Iron Cove in grey from matching angles | Agent | Same sun, same lens, side by side | Comparing a sunny render with a shaded game view |
| 2 | Grey mass from a few big wedges: two or three buttresses of clearly different width, one or two deep upright gullies, a broken top | Agent, in Blender | At thumbnail size the outline is a headland, not a wall | Equal widths and a flat top |
| 3 | **Developer moves the big wedges,** or draws over a printed view | Developer, 30 to 60 minutes | "That is the cliff" | Skipping it because it is only grey |
| 4 | Cut three or four sections, 6 to 10 m wide, from Iron Cove's **front only**. Cut along its own cracks, never on a straight grid | Agent, in Blender | Each has closed, rock-like sides | Flat cut sides and open backs |
| 5 | Build what Iron Cove lacks: one outside corner, one gully side, one broken crown. Place each slab on purpose, with the same tilt | Agent, in Blender | Beds run on across every join | Going back to random blocks |
| 6 | Put the **first two** sections together in Godot, overlapping 1 to 2 m, before making more | Agent | Grey view passes the [checklist](#what-makes-it-read) | Each rock is good, the group is not |
| 7 | **Sculpt by hand:** big planes, the crown line, the worst two joins | Developer, 2 to 3 hours | Broad lit faces and a few deep shadows | Polishing small cracks instead |
| 8 | Light game meshes, bake shape, shade and color | Agent | Grey game view matches the grey Blender view | Bumps alone; the outline goes smooth |
| 9 | Add level ledges as their own quiet pieces, then simple collision | Agent | Route checks; a new player points to the way up | Natural shelves that look climbable |
| 10 | Color, turf, plants, loose rock, mist | Agent, then the developer judges | Still reads in grey and at quarter size | Plants hiding weak rock |

**Stop rule:** after three rounds of agent fixes without clear gain, ask the developer. A study of a planning, building and judging agent saw quality level off or drop after about three rounds [13].

**Meshy:** only a few loose rocks in front. Our test gave 768,000 triangles and layers that did not match ([picture](../Images/harbour-rocks.jpg)).

## Recommended: the bay

1. **Keep the greybox as the truth.** Landings, run-ups and routes do not move.
2. **Agent code shapes the ground** from flat benches, banks, gullies and paths, as the harbour does now. A height map is fine for meadow and far hills, not for cliffs.
3. **Make the cliff kit from the approved harbour cliff.** Start with about 12 pieces (our guess): four large faces, two corners, two gully sides, two crowns, two low shore slabs. Add separate level ledges and loose stones.
4. **Agent places the big pieces; the developer moves the ones in the main views.** Agent code then removes faces nobody can see.
5. **Order of dressing:** water line, big rock, ground against rock, paths, loose stone, bushes, grass, flowers.
6. **One area at a time:** grey, play, sculpt joins, paint, play again. Measure time and flicker after each.

Check after step 3: one kit makes two cliffs that look different in grey. Check after step 4: no face repeats twice in one view. Likely failure: the same front repeated round the whole bay, or a kit built before the first cliff is liked.

## Where a person beats the agents

- **Choosing the big shape.** Which buttress leads, where the gully bites, what gets left plain.
- **Joining rocks** so they look broken from one mass.

**Smallest useful amount (our guess):** one evening, 3 to 4 hours, for one cliff. First move 10 to 15 big wedges. Then sculpt the crown and two joins. Do no cracks, pebbles or texture painting: code does those well enough. If that is still too much, drawing ten lines over a grey picture is the next best thing.

## Is the current plan right?

**Yes, for one test cliff: cutting and baking Iron Cove keeps what the developer likes.** But it is a front, not a kit. Measured in `IronCoveFractures.blend`:

| Fact | What it means |
| --- | --- |
| The rock is an open sheet, about 30 m wide and 32 m high | No back, and smooth sides. Pieces cannot simply be turned round |
| The last crack pass covers only about 12 m by 16 m of the front | Little first-class rock to cut from |
| About 230 triangles per square metre on the front, so steps of about 10 cm | Finer cracks in the picture come from the **material**, not the shape |
| No texture layout (UVs); 506 empty triangles by the project's own notes | Clean and unwrap before baking |
| It leans back like a steep hillside | Standing it upright would change what makes it good |

**Five changes that matter most**

1. **Settle the big shape first,** with two or three unequal buttresses and real gullies. Do not wrap sections round the harbour's present wall.
2. **Cut along cracks, and build closed corners and gully sides.** Keep one tilt of beds. Do not mirror pieces in one cliff: the beds would dip the other way.
3. **Bake the material's fine bumps, shade and color too,** not only the shape. Keep every shelf that changes the outline as real geometry. Our guess: anything over about 10 cm.
4. **Test two sections together in Godot, in grey, under one light,** before cutting the rest. Ask the developer there.
5. **Make ledges separate and level, and quiet the rock around them.** Retire the harbour's block builder for walls; it may still make loose stones.

## What makes it read

A page for judging a render. Use the 10 m play view, in grey first. Mark each **yes** or **no**. Any "no" in the first five means go back to shape, not to paint.

**Big shape**
1. At thumbnail size, is it clearly a headland with a leading part, a lower part and a gap?
2. Are the main masses clearly unequal? No two neighbours the same width or height.
3. Does at least one deep gully or overhang make a large dark shape?
4. Does it look broken from **one** mass, not stacked from parts?
5. Is the top line uneven, and does the foot widen into slabs or fallen rock?

**Layers and cracks**

6. Do all beds share one tilt across every join?
7. Are beds uneven: some thick, some thin, some fading out? No groove runs the whole width.
8. Do most cracks stop at a bed, instead of making tall columns?
9. Are fresh breaks crisp and worn faces softer? An even round edge everywhere reads as puffy.
10. Is there a broad, calm face beside each busy patch?

**Joining the land**

11. Does turf roll over the top and run down into pockets, instead of sitting like a lid?
12. Does loose rock lie below where it could have fallen, big pieces nearest?
13. Is there a dark wet foot by the sea, and plants only in cracks, shelves and soil?

**Color and light**

14. Do lit faces, shaded faces and deep gaps form three clear tones?
15. Does color follow cause: lichen on top, streaks down, damp below?

**Play**

16. Can a new player point to the next ledge within two seconds?
17. Are there no level, bright shelves he cannot use?
18. Is the frog the clearest thing in the picture?

### How our pictures score

| Picture | What we see |
| --- | --- |
| New photos | Few large masses. The gully photo is split by tall dark clefts. The lighthouse headland is rounded blocks with grass rolling between them. The Battery hill is one dome with steep diagonal cracks, and houses on its shelves |
| Older red cliff photos | Steeply tilted thin beds, cut into steps by cross cracks. Turf thins out over the edge |
| Iron Cove | Passes 4, 6, 7, 10 and 11 well. Weak on 1 and 3: a broad lump with no gully. Its darkest shadows are pale |
| Harbour cliff | Passes 6. Fails 2, 4, 7, 8 and 9: near-black grooves run round every rock, rocks stand in columns, edges are rounded alike |
| Game pictures in the library | Simple cliff masses frame a path. Detail is strong near the top and sides, and the path stays plain |

**In the harbour code:** beds vary from about 0.8 to 6 m, so size is not the fault. Every soft layer is cut far back on every side of every rock, and corners are rounded by about 17 to 24 cm. Both follow the same rule everywhere. That is what reads as stacked cushions.

## Showing where to climb

Naughty Dog's lead designer Emilia Schatz wrote the clearest rules we found [1]. They worked on climbing in natural rock.

| Their finding [1] | For the frog (our proposal, to playtest) |
| --- | --- |
| Small level lines in rock near real ledges confused players; artists removed them | No level shelf within 2 m of a route ledge unless he can use it |
| Square shapes say "usable", pointed and slanted ones say "not usable" | Everything in the cliff tilts about 14°. **Only real ledges are level** |
| A band of heights was banned, so no ledge was unclear | He grabs up to 3.7 m. Keep route ledges at 3.2 m or less, and none from 3.5 to 4 m |
| No walkable slopes near the limit | He runs up to 45°. Avoid rock from 40 to 50° near a route |
| Painted signs are a fallback | Use shape and light first. No bright gold edges: the developer dislikes them |

- Give a ledge a clean lip, a plain face below and a little worn turf on top. Keep flowers off it.
- Uncharted 4 first pushed the natural look too far and it hurt movement; playtests brought it back [2].
- Nintendo's *Breath of the Wild* designers used triangle shapes in three sizes: landmarks, view blockers, and small ones for pace [3]. A slope to climb or go round is also a choice.
- *Ghost of Tsushima* artists list clear cliffs for navigation as a goal, with over 100 sculpted rocks. **Not opened.** [Rock page](https://tsmith3d.artstation.com/projects/yk42A3).

## Which rock: answered, C

**The conflict.** Iron Cove, confirmed today, has rose-red rock in thin, jagged, tilted beds. The new photos show grey, tan and brown rock, rounder jointed headlands and smooth low slabs.

**It is smaller than it looks.** Measured on small hand-picked patches, so read it as rough:

| Rock | Hue | Strength of color |
| --- | --- | --- |
| Iron Cove | 16° | 43% |
| Lighthouse headland, new | 21° | 46% |
| Low slabs, new | 18° | 32% |
| Harbour cliff in the game | 8° | 51% |
| Battery rock, new, in blue shade | 199° | 69% |

Iron Cove already sits beside the brown photos. The harbour in the game is redder and stronger than both.

| Choice | Form | Color |
| --- | --- | --- |
| A. Iron Cove everywhere | Thin tilted beds | Dusty rose |
| B. Iron Cove's beds, photo colors | Thin tilted beds | Grey-brown, a little rose |
| **C. Different rock in different places** (our pick) | Big masses and gullies from the new photos. Iron Cove's beds on the sea cliffs; rounder rock on hills and low slabs | Dusty rose on sea cliffs, easing to warm grey-brown on hills and shore slabs |

**Ask:** "Should the red layered rock stay on the sea cliffs, with rounder grey-brown rock on the hills and low shore?" C gives the bay places that look different. Change the rock at a gully, beach or meadow, not in the middle of a face. The next cliff stays Iron Cove in any case.

## What professionals do

| Step | Shown by | Use for us |
| --- | --- | --- |
| Study real rock, then sculpt | *The Witness*: Luis Antonio tried repeating textures on cliffs first and called the results "terrible". He then carved the shapes, following the flow of sandstone references [4] | Our stretched sheet failed the same way |
| Big layout, then pockets of interest, then small dressing | Brian Recktenwald, Naughty Dog [2] | The first three steps above |
| Spend longest on the rough stage | Stone pillar artist: blockout was the longest single step [5] | Developer time goes here |
| Few cliff pieces, repeated | Zehra Khan: four cliff meshes, with small rocks pushed in to hide repeats [6]. Alen Vejzovic: five or six rocks, 500 to 5,000 triangles each, with strong outlines, large flat areas and little noise [7] | Few good pieces beat many dull ones |
| A kit in a stylized game | *Survival Kids*: eight meshes of cliff sides and corners per cliff block, overlapped; a tool then deletes hidden ones. One shared material. Baked shade grounds the objects [8] | The nearest match to the bay |
| Test rocks as a group early | A waterfall artist skipped this; his first rocks looked random and did not read as a cliff [9] | Step 6 |
| Sculpt big to small; leave tiny detail to repeating textures | Michał Baca [10]; also upright and lying versions for composition | Baked shape plus one shared fine texture |
| Bevel large edges, lighten them a little | Sebastian Vomvas, ex-intern at Rare, in a personal project. No normal maps at all [11] | Wear belongs on chosen edges, not all |
| Let form and light do the work | Eric Anderson on *The Witness* [12] | Grey test before paint |
| Grass color on upward faces; foliage straight after the rocks | Khan [6] | It also showed her layout was too symmetrical |
| Fog and light to part near, middle and far | Recktenwald [2], Vomvas [11] | Thin mist behind the cliff. Keep the world bright |

**Same family:** *Star Wars Battlefront* built one kit per planet from a few generic pieces [14]. An *Ocarina of Time* fan scene, Zora's Domain, used rock pieces with detail on all sides so each could be reused, plus painted moss and wetness [15].

**Pixels (our sum):** at 10 m with our 70° lens, one metre is about 51 pixels at 720 lines. A 2 cm crack is one pixel. A 1024 picture over 8 m is enough at that distance; use 2048 only beside the route.

## What AI builders are really getting

| Shown | Result | By hand, or failing |
| --- | --- | --- |
| A 1 km fantasy region from one prompt, Blender and generated textures, 20 to 25 minutes [16] | Good at a glance | Its maker called the separate models "trash"; it fell apart up close. We read a summary, not the post |
| A low-poly island written as Blender code [17] | One finished picture, no hand modeling, by its maker's account | Two or three revisions a piece; a person judges the look. The page sells training |
| An office park with an eight-angle render check [18] | The check found ten faults | Patching broke the mesh; rebuilding from code was quicker |
| Meshy fish cleaned by an agent for Godot [19] | Later models in about 10 minutes, by the author's count | The judging model miscounted; a person supervises |
| A tower defense game in Godot [20] | Playable | The art was a ready-made free pack |
| LL3M, agents writing Blender code [21] | About 10 minutes an object, and edits that stay local | Parts stayed disconnected; the judge missed them |
| BlenderGym test [22] | Top models lagged far behind people at shaping geometry. **2025 models;** newer ones may do better | The judge agreed with people less than people agreed with each other |

We read these write-ups and did not inspect the models.

- **The same pattern in most of them:** strong at layout, repeats, scripts, export and counting. Weak at natural form, parts touching, and seeing its own faults.
- **Image to 3D for rock:** we found sellers' pages, and no independent test on cliffs.
- **Height maps by AI:** *Terrain Diffusion* is real, open work, but one pixel covers 90 m [23]. Useless for a 30 m cliff.
- **Render and judge loops help** if the judge has fixed views, a yes or no list and a real reference. That is why the checklist exists.

## The pasted advice, tested

| Advice | For us |
| --- | --- |
| AI for maps, layouts or as an agent, not a one-click mesh | **Holds.** Loose rocks are the exception |
| Push a grid up with a height map | **Only** meadow and far hills. The premiumbeat page is about a still picture and says nothing of cliffs or games [24] |
| Triplanar (texture projected from three sides) or separate meshes for walls | **Separate meshes.** Triplanar stops stretching but adds no shape. Godot warns it is much slower and poor for crisp detail [25]. Use it for a faint shared grain only |
| Slope and height masks | **Holds** as a first pass. Add turf and wear by hand or baked masks; slope alone gives stripes |
| Break repeats, add corner shade | **Holds,** but hide repeats with shape first |
| Water before plants | **Holds.** Fix the shore before loose stone too |
| A real erosion pass | **Mostly no.** It makes gullies in hills. It cannot make tilted broken beds in a wall. Draw our few gullies on purpose |
| Check Geometry Nodes export | **Holds.** Export plain meshes with UVs, and baked pictures or vertex colors. Godot does not run Blender's nodes |

Mixar's page says plainly that it has no erosion, and shows a diagram, not a finished result [26]. The uxdesign page would not open. We did not watch the videos.

## Free tools worth a try

None was installed or run. All are second to the cliff itself.

| Tool | Licence | No screen needed? | Verdict |
| --- | --- | --- | --- |
| Our Python and Blender 5.2 | Ours; GPL | Yes, already in use | **Use first.** Baking is built in |
| [erodr](https://github.com/henrikglass/erodr), water erosion | MIT | Yes, `--no-ui`. Needs building on Windows; reads `.pgm` pictures | Best small try, for far hills |
| [Landlab](https://github.com/landlab/landlab), land science in Python | MIT | Yes, it is a library | Strong, but more than we need |
| [rock-fracturing](https://github.com/aparis69/rock-fracturing), research code that breaks rock into blocks | MIT | Writes OBJ files. Lacks the step that lays blocks on a cliff | Worth reading for crack ideas |
| A.N.T. Landscape, Blender add-on with erosion | GPL 2 or later | **Not confirmed.** Not in our install; its page would not open | Skip for cliffs |
| [Infinigen](https://github.com/princeton-vl/infinigen), nature scenes in Blender | BSD | Built for batches; Windows **not confirmed** | Too heavy for us |
| [Gaea](https://quadspinner.com/Order/) Community | Free to 1K. Sale of a game made with it **not confirmed**; sources disagree | No sign of it in the free version | Leave out until the terms are clear |

## Not confirmed

- No maker's account of cliffs found for *A Hat in Time*, *Psychonauts 2*, *Ratchet & Clank*, *Mario Odyssey*, *Kena*, *It Takes Two* or *Spyro*. *Sea of Thieves* has an [art talk](https://80.lv/articles/gdc18-visual-adventures-on-sea-of-thieves) we have not watched.
- No source gives rules for turning and overlapping pieces. Our 1 to 2 m overlap and piece counts are guesses.
- Whether the baked Iron Cove holds 60 fps. Only a test in Godot will tell.
- Whether Blender's normal bake catches the whole weathering material in one go. Test one section.

## Sources

All opened on 1 January 2027, through a page reader that summarizes. So check the page itself before quoting it.

| No. | Page |
| --- | --- |
| [1] | [Defining environment language](https://80.lv/articles/defining-environment-language-for-video-games/), Emilia Schatz, 2017 |
| [2] | [Environments creation](https://80.lv/articles/brian-recktenwald-environments-creation), Brian Recktenwald |
| [3] | [Nintendo's CEDEC 2017 talks, translated](https://gist.github.com/idbrii/e39fe96279aa1670319bfa521d907399), fan notes |
| [4] | [The Witness, Symmetry Island](https://www.artofluis.com/3d-work/the-art-of-the-witness/soon-symmetry-island-and-glass-factory/), Luis Antonio |
| [5] | [Huge stone pillars](https://80.lv/articles/creating-huge-stone-pillars-in-blender-unreal-engine-substance-3d) |
| [6] | [Stylized elven valley](https://80.lv/articles/breakdown-stylized-fantasy-valley-where-elves-live/), Zehra Khan |
| [7] | [Vegetation and rocks](https://80.lv/articles/organic-environment-art-vegetation-rocks), Alen Vejzovic, personal project |
| [8] | [Survival Kids levels and terrain](https://unity.com/blog/level-layout-and-terrain-workflows-in-survival-kids), Unity |
| [9] | [Waterfall bridge](https://80.lv/articles/waterfall-bridge-asset-workflow-in-zbrush-for-environment-art) |
| [10] | [Japanese fantasy environment](https://80.lv/articles/004adk-crafting-a-japanese-fantasy-environment), Michał Baca |
| [11] | [Scale and mood](https://80.lv/articles/simple-stylized-environment-scale-and-mood/), Sebastian Vomvas |
| [12] | [World building](https://80.lv/articles/world-building-with-the-artist-of-the-witness-obduction/), Eric Anderson |
| [13] | [Planner, actor, critic](https://arxiv.org/html/2601.05016v1); three small tests, no scores given |
| [14] | [Battlefront slides](https://www.slideshare.net/slideshow/photogrammetry-and-star-wars-battlefront/60185500), DICE, part read |
| [15] | [Zora's Domain in Unreal](https://80.lv/articles/building-zelda-ocarina-of-time-in-unreal-engine-4), Michael Eurek |
| [16] | [Fantasy region by agent](https://go.tabbit.ai/model/claude-fable-5-1/prompts/reddit-blender-mcp-world-region-generation), second-hand |
| [17] | [Low-poly island](https://www.aitraining2u.com/ai-3d-game-assets-blender-mcp-2026.html), seller's page |
| [18] | [Office park journey](https://pavankumart18.github.io/ai-blender-design-journey) |
| [19] | [Photo to game model](https://dev.to/aleksandr_kossarev_e23623/ai-orchestrated-3d-asset-pipeline-from-jpeg-to-game-ready-glb-without-touching-blender-1akf) |
| [20] | [Tower defense in Godot](https://dev.to/salvo10f/an-ai-agent-built-a-complete-3d-tower-defense-in-godot-heres-how-lpd), by the tool's maker |
| [21] | [LL3M](https://arxiv.org/html/2508.08228v1) |
| [22] | [BlenderGym](https://arxiv.org/html/2504.01786v1) |
| [23] | [Terrain Diffusion](https://arxiv.org/html/2512.08309v3) |
| [24] | [Terrain without plug-ins](https://www.premiumbeat.com/blog/3d-terrain-blender-without-plugins/) |
| [25] | [Godot material reference](https://docs.godotengine.org/en/stable/classes/class_basematerial3d.html) |
| [26] | [Mixar terrain agent](https://www.mixar.app/blender-agent/terrain) |
