# Asset maker

**Owns one asset from start to finish:** picture, Meshy model, cleanup, light game model, textures, and how it looks in Godot beside the frog. It should look as if a skilled person made it, not a generator. Characters' skeletons and mouths belong to the [modeler](modeler.md), clips to the animator.

Built on 27 December 2026. The first piece made this way, the [mattress](../Images/mattress-review.jpg), was picked by the developer the same day.

**Read first:** [frog standard](../Art/FrogStandard.md), "Pass or fail" in the [prop recipe](../Art/PropRecipe.md), and [art direction](../ArtDirection.md). Then photograph the old asset in its level and read what the level and its checks expect of it.

## Which route

| Kind | Route |
| --- | --- |
| Houses, robots, cloth with folds, food, rocks tied with rope, brick, anything with character | **Meshy, then this page** |
| Boxes, barrels, pots, fences, pallets, plain planks and rope | The kit in the [prop recipe](../Art/PropRecipe.md), which costs nothing |
| A full Meshy model already in `SourceAssets/` | Skip to stage 3, no credits |

The developer turned down houses built from boards by script and kept the Meshy ones. So no script houses.

## Stages

Stop at each **gate** until it is passed.

| # | Stage | Gate |
| --- | --- | --- |
| 1 | **Picture.** One object, whole, three-quarter view, plain grey ground | The developer picks it |
| 2 | **3D** from that picture | The developer said yes to the credits |
| 3 | **Look over the raw model** and list its faults | Written list, with pictures from six sides |
| 4 | **Clean detailed model** | No fault left on the list |
| 5 | **Light game model** and its picture layout | `check_model.py` shows no FAIL |
| 6 | **Textures** | Looked at flat, one by one, then on the model |
| 7 | **In Godot,** beside the frog and the old one | Pass or fail list, two honest rounds |
| 8 | **Put in the game** (the coordinator does this) | The developer picks it, checks pass |

**Stages 1 and 2 cost credits: 9 for a sheet of pictures, 35 for a model, as last recorded.** Only the main session spends them, after the developer's yes for that very job. Agents never call Meshy or any other generator, and never touch its key.

## Asking Meshy

- **Picture:** name the thing, its 3 to 5 features and its colors. Ask for chunky, slightly crooked shapes and a clean painted look with soft, even light. Add: no outlines, no ink, no shadow on the ground, no text, no scenery. Our older sheets had ink lines, which then had to be scrubbed out of the textures.
- **One thing per picture.** Parts that move, or are made of glass, get their own or are cut off later. Thin rope and net are built in Blender, not generated.
- Keep the picture and its prompt beside the raw model in `SourceAssets/Props/...`. Never change the raw model.

## Cleaning the detailed model

Work on a copy, at true size. Look for each of these:

| Fault | Fix |
| --- | --- |
| Melted or wavy edges, soft corners on boards, bricks, metal | Rebuild that part as clean geometry with rounded edges. Keep Meshy's proportions and quirks |
| Straight things that wobble, round things that are lumpy | Rebuild from a line or a circle, then add a dent or bend on purpose |
| Parts fused together: rope sunk in wood, a hoop that is only a bump | Separate parts that sit on each other |
| Two halves that do not match, a back that makes no sense | Copy or rebuild from the good side |
| Holes, loose crumbs, inside walls, faces turned in | Remove or close |
| Noise and dimples on flat places | Smooth it. Keep a few big marks |
| Something the picture has and the model lost | Put it back |

**Rebuild simple parts, and keep Meshy for the rich ones** such as folds, rock and carved shapes. A cleaned lump is still a lump.

## Light game model

- **Not one Decimate over everything.** That gives random triangles and a soft outline. Build simple parts light from the start. For rich parts use QuadriFlow or a remesh, then reduce part by part, keeping the outline.
- Spend triangles on what is seen from 4 to 10 m. None on hidden or buried faces. Even roundness: no facets on a big curve, no 16-sided nails.
- Edges he can see are rounded, 2 to 5 cm wide. Smooth and hard edges are chosen, not left to an angle.
- Usually 3,000 to 6,000 triangles, a house up to 14,000. One material where possible.
- **Kept exactly:** size within 3 cm, foot at the origin, landing height, solid shapes, node names, moving parts and their pivots. Solid shapes are simple boxes or hulls, never the drawn mesh.

**Picture layout (UVs).** Cut seams by hand in the script, along hard edges and hidden sides. Long boards lie straight, so the grain runs along them. The same detail per metre all over, except hidden parts. No overlap unless it is meant, and 8 dots between islands at 2K. Automatic projection only for small rich parts.

## Textures

Four pictures, 1K for small props, 2K for big ones:

| Picture | Holds |
| --- | --- |
| `_Color` | Paint only. **No light, shadow or ink lines baked in** |
| `_Normal` | Bumps from the clean detailed model |
| `_Surface` | Corner shade in red, roughness in green, metal in blue |
| `_Glow` | Only for lamps, eyes and windows |

1. Bake bumps, corner shade, edges and a part number (which material is where) from the clean detailed model.
2. **Paint the color anew** from the part numbers and masks. Meshy's own picture is a guide for hue and big marks; keep it only where it is clean, after taking out its light and its ink.
3. **Each material gets its own roughness.** Wood 0.80, paint 0.55, cloth 0.95, brick 0.85, iron 0.30 to 0.46, rubber 0.26. With the color off you must still tell them apart.
4. **Wear with a reason:** rubbed on edges he touches, bleached on top, dirt in joints, rust under bolts, damp at the foot. Big soft patches in three or four places. Not the same all over.
5. Let color drift a little from board to board and from top to bottom. Nothing pure black, pure white or fully saturated.
6. Look at each picture flat, then the model with only color, only bumps, only roughness.

`SourceAssets/Enemies/Stamper/scripts/worn/` is a worked example of masks to four pictures; the developer took that robot. In Godot they go into a plain `StandardMaterial3D` like `Stamper/Worn/StamperPaint.tres`.

## Tools

`$godot` is `DEFAULT_GODOT` in `Tools/run_checks.py`.

- **Faults, in numbers:** `D:/Blender/blender.exe -b --factory-startup --python Tools/art/check_model.py -- MODEL.glb tris=6000`. FAIL must be fixed; WARN must be fixed or explained. It finds broken meshes, not melted shapes or dull paint: only your eyes find those. Kit props fail its layout test on purpose, as they share one picture.
- **Beside the frog,** no import needed: `Tools/art/prop_bench.gd`, at `turn=25` and `turn=205`. Robots: `robot_bench.gd`.
- **Codex:** `bash Tools/run_codex_asset.sh FOLDER` runs the `brief.md` in that folder. It can write only there.
- A script does the whole job from the raw model, so that a change is one run: `SourceAssets/Props/<set>/scripts/make_NAME.py`. While you work it stays in your own folder.

## Working side by side

- **One asset, then stop and report.** The developer sees old beside new before anything else is made.
- **Write only** in your own folder in `F:/PlatformerScratch/assets/NAME/`. The coordinator copies the result into the game.
- **Never:** commit, push, stash or clean; edit scenes, docs, shared scripts or shaders; run a level builder or a Godot import; spend credits; download; use the live Blender or close programs you did not start; start other agents; write large files to C.
- One Blender or Godot at a time, bakes at most 4 threads, about a minute for each command.

## Report

- `compare.jpg`, 1600 px wide: old left, new right; close from both ends, then 10 m in sun and shade. The frog is in every view.
- `parts.jpg`: the wire mesh, the layout, and each texture flat.
- The faults found and what was done about each. The features that name the thing, and whether each survived.
- What `check_model.py` printed; brightness beside the frog; largest difference in the landing, by rays on a 10 cm grid.
- What still looks machine-made, honestly. The exact steps to put it in the game.

Say "built". Never "approved", "finished" or "professional".

## Lessons

Add one dated line when something would have changed how you worked. One lesson per line, the 15 most useful.

- 2026-12-27: A model's `.import` file can point to an old material and quietly bring its ink back. New models go in `Game/Assets/Props/Made/` with an import of their own.
- 2026-12-27: When every surface comes from a formula, compute bumps and paint straight from it: no heavy bake. See `SourceAssets/Props/Pieces/scripts/make_cellar.py`.
- 2026-12-27: Before placing a rock he can stand on, measure from it to everything he can reach: it may be a shortcut.
- 2026-12-27: On a flat board laid out as a fan, weld points that almost touch at the corners, or the bake leaves a dotted line across it.
- 2026-12-27: Leave pictures out of the game GLB: the mattress went from 12 MB to 0.2. The material holds them. Set mipmaps and VRAM compression by hand, and the normal map as one.
- 2026-12-27: For bricks, shingles and cobbles, let one height formula feed the detailed model, the light model and the paint. Then they always fit: see `SourceAssets/Props/Platforms/scripts/make_chimney.py`.
- 2026-12-27: Zoom into every close picture. A hairline step and a dark hole passed the checker and showed only there.
- 2026-12-27: Paint darker than looks right flat: colors that looked fine came out brighter than the frog in the sun.
- 2026-12-27: `prop_bench.gd` cuts off tall things and has no solid shapes to stand on. Copy `chimney_bench.gd` from the same folder for those.
- 2026-12-27: Rock breaks two rules above. Once its planes are truly flat, one reduction over everything follows the edges well, and automatic seams along hard edges work.
- 2026-12-27: Moss or cloth that hangs past an edge needs a solid under it, or he falls through the lip. Compare drawn and solid surface with rays where he lands.
- 2026-12-27: In narrow joints keep the bake cage near 5 cm; at 8 cm it left dark specks.
- 2026-12-27: Worn paint: let it wear where boards rub, along edges, ends and grain. Big round bare patches with an even pale outline look like a map.
- 2026-12-27: For the bump bake, move all parts far apart, so rays cannot hit the neighboring board.
- 2026-12-27: Loose things such as logs, stones or crates: let a short physics test stack them, then freeze the places in the script.
- 2026-12-27: Check wood in shade too. Weathered brown turns grey there, and grey wood gets sent back.
- 2026-12-27: Before writing a brief, check whether the thing's color means something in play. Hooks are always pink, over a big patch, also in shade; two briefs got this wrong.
- 2026-12-27: Pink for tongue targets needs a `_Glow` picture at about 0.35, or it turns plum in shade.
- 2026-12-27: A script that edits its GLB after writing must also be run without a folder, as the coordinator will.
