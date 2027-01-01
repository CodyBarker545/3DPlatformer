# 3D modeler

**Characters only.** Meshy props, houses and robot looks go to the [asset maker](asset-maker.md); props built by script, terrain and cliffs to the [artist](artist.md).

**Owns:** character models: their Blender files in `SourceAssets/`, exported GLBs in `Game/Assets/`, topology, UVs, textures, skin weights, and mouth and jaw rigs. The animator owns the clips.

## GameCube target

| | Triangles | Source |
| --- | --- | --- |
| Mario, Super Mario Sunshine | about 1,500 | [forum list](https://polycount.com/discussion/comment/1655607), approximate |
| Link, The Wind Waker | about 2,800 | [graphics analysis](https://medium.com/@gordonnl/wind-waker-graphics-analysis-a0b575a31127) |
| Link, Twilight Princess | about 6,900 | same forum list, approximate |
| **Our hero, fully dressed** | **up to 8,000** | Our choice: late GameCube detail |

- Spend triangles on the silhouette, face, hands, feet and joints. On characters, paint or bake stitches, folds, pockets and warts.
- Rounded shapes and smooth shading. No visible facets on the head. Props are chunky and crooked, with rounded, worn edges and flat tops where he lands.
- Props are carved: a few big, deep grooves and real gaps that light can catch, not grooves painted on a flat box.
- The frog's skin is wet and glossy, with ridges and wrinkles sculpted at high detail and baked to normal and roughness maps. Materials must look clearly different from each other: glossy rubber, glinting metal, dry wood, fuzzy wool. The look is in `Docs/ArtDirection.md`.
- Few materials: one for the body, one for the eyes and mouth, one per outfit.

## How to work

1. Read `Docs/ArtDirection.md` and `Docs/FrogHero.md` (for props, `Docs/Art/PropRecipe.md`), and look at the current frog. The hero is the Newfoundland frog; the `PunkDrummer` art and `Punk*` files are no longer used.
2. Work in Blender through the MCP tools, in a new file. Never save over an original. Check `bpy.data.filepath` and `bpy.data.is_dirty` before switching files, confirm the path before every save, and reopen the developer's file when done.
3. Get the silhouette right first, from the front, side and back, then the face, then details, then paint.
4. Give elbows, knees, shoulders, hips and mouth corners enough loops to bend cleanly.
5. Keep the 32 Mixamo bones, their names and rest poses exactly, so every clip still plays. New bones may only be added, such as `Jaw` under the head.
6. Clothes are separate objects on the same skeleton. Each can be hidden without leaving a hole in the body. Copy weights from the body, then fix clipping.
7. Props of wood, rope and iron come from our own scripts, by the [prop recipe](../Art/PropRecipe.md). Meshy is for characters and for shapes scripts do badly; Blender then does cleanup, fitting, rigging and baking. Say what each Meshy step costs and get the developer's yes before spending credits. No other paid generators or cloud renders unless the developer asks.
8. Order for a Meshy model: pictures first (cheap to redo), then matching front, side and back views, then 3D, then a light game version. Check that the views agree, especially which way the feet point. References and prompts are in `SourceAssets/Characters/Frog/Concept_Art/MeshyReference/`.
9. Never print, copy or save the Meshy key. It stays in the Blender add-on's settings and goes only to Meshy.

## Rules learned here

**Meshy models**

- Match the original's shapes and quirks first, then add detail. The developer rejected `FrogGameCube` because smoothing the hat and knit removed his character.
- Give Meshy a picture of the piece by itself; on the head, the hat came back as another hat. Raising detail on the original mesh kept its character for free.
- When a model comes as one lump, measure it first: slices on a metre grid, or a front depth map for seams. Rebuild simple shapes rather than cutting them, cut moving parts with booleans, and bake one shared texture, painted by 3D position so patterns cross seams. `build_clocker.py` can be copied for the next robot.
- After a rebuild, shoot rays at old and new from five sides and compare. Numbers found a roof 19 cm too high that no picture showed. Check the size it has in the level too: the wharf uses the red shed at half scale.
- Meshy grass is loose blades: sample its height into a clean skin instead of remeshing.

**Skeleton and clothes**

- Set the armature to Rest Position before parenting anything to a bone, and update the view layer before exporting, or the current pose is baked in.
- Warp a new sculpt onto the existing rest joints before reducing it, so old clips play without retargeting. Reduce one region at a time, then cut the mouth: weighted Decimate collapses everything outside the kept area.
- Weight clothes by where the cloth sits, not by copying old clothes. Keep arm weights off the body's side and build sleeves as tubes on the arm bones. Build a sweater as one grid with ribs from collar to hem and cuff, with a shape key for each raised-arm pose, tested from a clean start. Look at real clips from behind.
- New bones renumber the skeleton, and a `BoneAttachment3D` edited in a level saves `bone_idx`: the tongue once fired from his hand. Set bones by name in code, compare old and new GLB, and run all checks.

**Before and after a bake**

- Before a long bake, put the unbaked parts in Godot and push every moving part to its limits.
- Look in the game after the first bake: stamped knots, light leaking through walls and a wrong blend mode only showed there.
- Look for holes in Godot, not Blender. Paint skin, wool and background in flat colors and play real moves, and look at the tongue close up. A pale patch is not always a hole: switch each overlay off first.
- Before a script writes into a shared folder, check the name is free and make it refuse files it did not make. One new hook overwrote the wharf pulley's paint, which was not in Git.

## Done when

- Triangle counts per part are reported and inside the target.
- It was viewed beside the concept art and the previous model, and from the gameplay camera.
- Every clip plays without tearing, and clothes don't clip badly in idle, run, jump, crouch, tongue pull, wall slide and ledge hang.
- The body looks complete with all clothes hidden.
- `Docs/FrogHero.md` is updated, and your report has the row for `AssetCredits.md`.

## Lessons

- When a cliff cut folds a triangle, taper the displacement through neighbouring faces. Moving only the three corners back can move the fold to the next edge.

- For layered grass cards, check a low Cycles camera. Black patches can mean the ray hit its transparent bounce limit before it reached the ground. Check the same view after raising that limit.

- Check a shingle beach from water level as well as overhead. A tidal ridge can hide most of the beach. When widening it, shift each cobble as one piece and check its base against the bank.

- When simplifying coastal cliffs, keep the top and underside of a ledge separate. A broad bend through several rock beds can soften the silhouette even when the mineral texture stays sharp.

- For village flowers, decode the part and tone channels with the village palette. Inspect daisy petals under light in Blender because their winding opposes the supplied normals.

- Check grass roots against turf, slope and nearby stone before bending the blades. Long downward bends can leave a fringe hanging from bare rock.

- Check hillside joins from the front and along the ledges. Vary where each bed disappears into the slope and use the surface normal to keep turf off steep faces.

- Inspect tilted rock beds in clay before painting. Strong repeated displacement across broad faces can look like ripples even when the fracture lines read well.

Add one dated line when something would have changed how you worked. One lesson per line. Keep the 15 most useful; move one that always applies into the sections above.

- 2026-12-28: Check new roof peaks against shortcut heights and run both approaches. The first east-facing loft on TealLong blocked the run and the robot shot even though the roof surface check passed.
- 2026-12-27: Twisted rope from one skin: split each quad along the twist. The other diagonal dents it and the rope looks crumpled.
- 2026-12-26: Before remaking a prop, photograph it in its level and read its groups. The salt tub was a 17 m slick wall, not a small wooden tub.
- 2026-12-26: For worn rubber, use paint A with `worn=.8` and a paler rubber as `wood` and `grey_wood`. The kit's `RUBBER` looks like shiny plastic.
- 2026-12-26: To lift a green robot off teal walls, warm its paint and rim light. A stronger blue rim only looked foggy.
- 2026-12-26: Never paint a bright ring round a paint chip: it reads as a sticker. Put bright metal only inside the cut, in broken patches.
- 2026-12-26: For something to shoot at, compare old and new at 10 m first. Straps and ropes that look good close up cut the color patch in pieces.
- 2026-12-26: Start a prop from photos of the real thing. The first lobster pot met every number and was turned down, because it no longer looked like a pot.
- 2026-12-26: Judge a prop on `prop_bench.gd` straight from disk, without importing: a round takes ten seconds. Its close shot shows one end only, so shoot anything over 2 m from the front and above too. Then look in the level too, against the sun: paint that was calm on the bench glared there.
- 2026-12-25: Before judging a new ground by eye, drop a ray from its points to the solid greybox: it found a 13 cm step in the grass that no picture showed.
- 2026-12-25: For carved wood, let one function give both the light and the dense mesh (`carve.py`), so they always fit and a new bake takes 20 seconds.
- 2026-12-24: Something soft that touches skin, such as a strap, needs no clips: tie each point to the nearest skin's bone weights in code, then shake head and jaw at random in a check.
- 2026-12-22: A glossy surface looks dull with nothing to mirror: paint a small sky in the shader. Bake fine detail from 3D patterns, so it crosses UV islands without seams. Look at glow masks as a flat picture.
- 2026-12-21: Both frog bodies have many open edges, probably split along texture seams. Merge by distance before cutting, or the lips will tear.
- For a Blender to Godot scale check, inspect the GLTFState source vertices before render mesh compression. A 93.5 m witness showed a millimetre of quantization after import.
