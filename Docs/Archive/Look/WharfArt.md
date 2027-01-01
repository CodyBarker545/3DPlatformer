# How the old wharf was painted

**Archived 1 January 2027.** The wharf is set aside. Read this only when asked to change the wharf itself; new work follows the [art direction](../../ArtDirection.md).

## In the wharf level now

| Technique | Why |
| --- | --- |
| Low warm sun and cool violet-blue fill | Shapes read, and shade has color |
| Regular blue sky (`RegularSky.gdshader`, in `WharfClear.tres`) | Picked 23 December. The painted storm sky (`StormSky.gdshader`) stays for the art menu |
| Depth fog | Lilac, so the far shore fades back instead of going grey. A small contrast and color boost sits on top |
| Cliff shader (`Cliff.gdshader`) | Painted lilac strokes on steep faces, grass wherever the ground is flat, dark and wet near the water |
| Filmic tone mapping (setting 2) and light glow | The low sun and lamp feel bright without washing out |
| Regular water (`RegularWater.gdshader`) | Picked 23 December |
| Window panes (`WindowGlow.gdshader`) and lantern glass (`LanternGlow.gdshader`) | Painted lamplight, with short-reach lamps so it falls on the walls too |
| Edge light on the frog (`EdgeLight.gdshader`) | A thin pale edge over skin, sweater and hat, strongest on top, in every level. Set by `EdgeLight` on the player; `strength` and `width` are on the material |
| Smoother, shinier wet surfaces | Tells slick from ordinary at a glance |

## Painted look

Built on the whole wharf. These shaders make the wharf as it looks today. The frog's skin has its own (`FrogSkin.gdshader`); his clothes and the robots use Godot's standard material. The outline is `Ink.gdshader`, on characters only: `InkScenery.tres` has `pixels` at 0 and `InkLid.tres` has `shown` at 0, so scenery gets no line. New work gets no outline at all.

| Piece | Job |
| --- | --- |
| `PaintedStep.gdshaderinc` | The stepped light. Every painted material includes it |
| `PaintedPicture.gdshader` | A prop with its own full painting, shadows and all. The fish box, painted by `bake_fishbox.py` then `paint_fishbox.py` |
| `PaintedModel.gdshader` | Any other Meshy prop: snaps its picture to six paints, adds sharp strokes, baked shade and worn edges (`<name>_Shade.png` from `bake_shade.py`). `keep` lets the model's own detail through. `roof_above` draws overlapping tin sheets on every slope above that height (the big shed). `clapboard` draws level lapped boards on small far houses |
| `PaintedPlank.gdshader` | The wharf floor: real boards wearing the hand-painted sheet `WharfBoards.png`. Laid by `Tools/build_wharf_boards.gd` over a flat unseen floor |
| `PaintedLid.gdshader` | Lids, planks, shelves, the porch, the loft floor and the hoist: broad tan boards with flaked teal and rubbed edges, matched to the fish boxes, from the same painted sheet as the deck ([before and after](../../Images/wharf-lids.jpg)) |
| `PaintedDeck.gdshader` | Posts and other plain blocks: separate boards with gaps, joints and nails, or metal sheets with rivets |
| `PaintedBoards.gdshader`, `RedShedSkin.glb` | Real clapboard on the big and red sheds, and roof sheets on the red one. The big shed's boards carry baked shade in their vertex color (`build_bigshed_skin.py`) |
| `HandMask.png`, `WoodMask.png`, `TinMask.png`, `WetMask.png` | The brushwork: tone, flaking and ink. `HandMask`, cut from the painted boards, is used for wood on the wharf. No color, so one picture paints anything |

- **To change a color,** edit `Tools/paint_wharf_props.py`, run it, then import. It writes the materials, so edits made in Godot to `*Painted.tres` and `Painted*.tres` are lost.
- **Close Godot before running it,** or reload the project after. On 23 December an open editor saved old copies over the new files and dropped the baked shade from eleven props without a word. `PaintedMaterialsCheck` now catches that.
- **The boat has no baked shade** on purpose: the developer likes it as it is.
- **A new prop** needs one line there: six colors found in its picture and the paint each becomes.
- **Slippery things** use `WetMask` with `shine`: pale, smooth, hard white shines. Nothing else gets `shine`.
- **Moving things** need `in_world = false`, or the paint slides across them.
- **The black line on a lid** is the lid's Material Overlay, `InkLid.tres`, so it follows when you resize the lid. Use it on any plain block. Its thickness is `across` and `drop` (0.03 and 0.02 m).
- Rebuild scripts: `paint_masks.py`, `paint_hand_mask.py`, `bake_shade.py` and `build_shed_skin.py` in `SourceAssets/Props/Wharf/scripts/`.

## First wharf kit

**Built,** all but the oar. More pieces are in [Level pieces](../../LevelPieces.md). Make each prop once and reuse it turned, stacked or repainted.

| Order | Prop | Job |
| --- | --- | --- |
| 1 | Wharf planks and edge beam | Ground |
| 2 | Fish box | Main platform |
| 3 | Lobster pot | Climbing stack |
| 4 | Rubber boot | Shows his size |
| 5 | Coil of rope | First step up |
| 6 | Small boat | Landmark and rocking area |
| 7 | Buoy | Pink when it is a tongue target; otherwise faded red and white |
| 8 | Oar | Bridge |

More ideas are in the [asset checklist](../LevelConcepts/NewfoundlandAssets.md).

## The shared sheet: a test

**Not decided.** One picture for every wharf building, tried on the red shed first. Open `Game/Scenes/Levels/ShedTest.tscn` ([pictures](../../Images/red-shed-shape.jpg)). The wharf still uses the old shed.

- **Layout:** [the labelled sheet](../../Images/wharf-sheet-layout.png), 2048 x 2048. Its one source is `wharf_sheet.py`; the shed is built by `build_redshed_new.py`, both in `SourceAssets/Props/Wharf/scripts/`.
- **Strips** run the full width and repeat sideways, with the grain. **Blocks** along the bottom, such as board ends and glass, do not repeat.
- **Sharpness rule:** 130 pixels to a metre, so the sheet is 15.75 m wide. Stay between 100 and 150, and stretch nothing over 10 percent. The builder prints both.
- **Edges:** a wall board's lower edge always sits on its strip's lower edge, 4 pixels in. Wear painted there lands on the real edge. Tin ribs are 36 pixels apart and match the modeled ribs.
- **To paint it,** replace `Game/Assets/Materials/WharfSheet.png`. Running `wharf_sheet.py` with a second file name overwrites that file with the plain stand-in.

| Vertex color | Holds |
| --- | --- |
| Red | Open to the sky: 1 open, 0 hidden |
| Green | One random tone per board |
| Blue | Worn edge: 0 none, 1 worn |
| Alpha | 0 on window glass, which glows; 1 elsewhere |

The second UV is empty, kept for baked light. `WharfSheet.gdshader` reads the channels and uses the wharf's stepped light.
