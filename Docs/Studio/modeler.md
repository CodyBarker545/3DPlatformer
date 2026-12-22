# 3D modeler

**Owns:** character and prop models: their Blender files in `SourceAssets/`, exported GLBs in `Game/Assets/`, topology, UVs, textures, skin weights, and mouth and jaw rigs. The animator owns the clips.

## GameCube target

| | Triangles | Source |
| --- | --- | --- |
| Mario, Super Mario Sunshine | about 1,500 | [forum list](https://polycount.com/discussion/comment/1655607), approximate |
| Link, The Wind Waker | about 2,800 | [graphics analysis](https://medium.com/@gordonnl/wind-waker-graphics-analysis-a0b575a31127) |
| Link, Twilight Princess | about 6,900 | same forum list, approximate |
| **Our hero, fully dressed** | **up to 8,000** | Our choice: late GameCube detail |

- Spend triangles on the silhouette, face, hands, feet and joints. Paint stitches, folds, pockets and warts.
- Rounded shapes, smooth shading and a few deliberate hard edges. No visible facets on the head.
- The frog's skin is wet and glossy, with ridges and wrinkles sculpted at high detail and baked to normal and roughness maps. Clothes and props stay matte and painted.
- Few materials: one for the body, one for the eyes and mouth, one per outfit.

## How to work

1. Read `Docs/ArtDirection.md` and `Docs/FrogHero.md` (for props, `Docs/Art/Props.md`), and look at the current frog. The hero is the Newfoundland frog; the `PunkDrummer` art and `Punk*` files are no longer used.
2. Work in Blender through the MCP tools, in a new file. Never save over an original. Check `bpy.data.filepath` and `bpy.data.is_dirty` before switching files, confirm the path before every save, and reopen the developer's file when done.
3. Get the silhouette right first, from the front, side and back, then the face, then details, then paint.
4. Give elbows, knees, shoulders, hips and mouth corners enough loops to bend cleanly.
5. Keep the 32 Mixamo bones, their names and rest poses exactly, so every clip still plays. New bones may only be added, such as `Jaw` under the head.
6. Clothes are separate objects on the same skeleton. Each can be hidden without leaving a hole in the body. Copy weights from the body, then fix clipping.
7. Meshy makes our 3D models; Blender does cleanup, fitting, rigging, baking and simple pieces. Say what each Meshy step costs and get the developer's yes before spending credits. No other paid generators or cloud renders unless the developer asks.
8. Order for a Meshy model: pictures first (cheap to redo), then matching front, side and back views, then 3D, then a light game version. Check that the views agree, especially which way the feet point. References and prompts are in `Concept_Art/MeshyReference/`.
9. Never print, copy or save the Meshy key. It stays in the Blender add-on's settings and goes only to Meshy.

## Done when

- Triangle counts per part are reported and inside the target.
- It was viewed beside the concept art and the previous model, and from the gameplay camera.
- Every clip plays without tearing, and clothes don't clip badly in idle, run, jump, crouch, tongue pull, wall slide and ledge hang.
- The body looks complete with all clothes hidden.
- `Docs/AssetCredits.md` and `Docs/FrogHero.md` are updated.

## Lessons

Add one dated line when something would have changed how you worked. Keep the 15 most useful.

- 2026-12-21: Both frog bodies have many open edges, probably split along texture seams. Merge by distance before cutting, or the lips will tear.
- 2026-12-21: Set the armature to Rest Position before parenting anything to a bone, and update the view layer before exporting. Otherwise the current pose is baked in and the eyes land on his chin.
- 2026-12-22: The developer rejected the hand-built `FrogGameCube`: smoothing away the hat's hard folds and the chunky knit removed his character. Match the original's shapes and quirks first, then add detail.
- 2026-12-22: Give Meshy a picture of the piece by itself. Shown on the head, the hat came back as a leather bucket hat, then a wizard hat. Raising the detail on the original mesh kept its character for free.
- 2026-12-22: Warp a new sculpt onto the existing skeleton's rest joints before reducing it. The proportions then match and the old clips play without retargeting.
- 2026-12-22: Blender's weighted Decimate collapses everything outside the kept area. Reduce one body region at a time, then cut the mouth afterwards.
- 2026-12-22: Weight clothes by where the cloth sits, not by copying the old clothes, and look at real clips from behind too. Keep arm weights off the side of the body: spreading the shoulder bend there turned raised arms into one solid block with no armholes. Sculpted sleeves that hang from a low armpit still stretch into a flat triangle when raised; build separate tubes centred on the arm bones instead.
- 2026-12-22: Look at the tongue from close up at several shot angles after changing the head or mouth. The checks passed while it was coming out through the snout.
- 2026-12-22: Look for holes in Godot, not Blender. Godot hides the back of a surface, so a notch that Blender filled with the far side showed as a pale speck in play. Painting skin, wool and background in flat colors and playing real moves finds every one.
- 2026-12-22: Build a sweater as one grid whose ribs run from collar to hem and cuff, not as tubes joined to a body. Welded wool webs from waist to elbow when the arms go up, so give each raised-arm pose its own shape key, and test it from a clean start.
- 2026-12-22: Meshy props come as one welded piece. Raycast a front depth map to find the seams, cut moving parts out with booleans, then bake one shared texture. `build_clocker.py` does this in under a minute and can be copied for the next robot.
- 2026-12-22: A glossy surface looks dull when nothing is there to mirror. Paint a small sky in the shader. Bake fine detail from 3D patterns, so it crosses UV islands without seams.
- 2026-12-22: To let hands hold things, add finger bones that only take weight from the hand, then compare the old and new GLB: every other bone, shape and clip should differ by 0. Put a fingertip bone through the middle of the pad, not at the farthest point.
- 2026-12-22: New bones renumber the skeleton. A `BoneAttachment3D` edited in a level saves `bone_idx`, so the tongue fired from his hand in two levels until the code set the bone by name. Run all checks after any skeleton change.
