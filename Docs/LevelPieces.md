# Level pieces

What every piece means to the player, and what we still need to make. The rule: **a thing means the same in every level, whatever it is made of.** Sizes are in the [cheat sheet](LevelCheatSheet.md).

Written 24 December 2026. Making anything with Meshy needs a yes first: 9 credits a drawing, 35 a 3D model. Blender costs nothing.

## What everything means

| It is | Player reads | Looks like | Now |
| --- | --- | --- | --- |
| Any ordinary wall | My tongue sticks | Dry wood, brick, stone, cloth, rope, rust | Built |
| **The wall that refuses** | My tongue slips off | Pale, shiny company metal, bolted on | Built, not in the levels yet |
| **Swing hook** | Shoot it and swing | Pink, hanging from something: jigger, pulley or killick | Built, levels still use the pink ring |
| Tongue target | Shoot here to go on | Pink and round, fixed to a wall: a painted net float | Pink patch |
| Moving thing | It will carry me | Green trim, and a rope or rail that shows where it goes | Green shape |
| Checkpoint | I come back here | Brass bell | Drawn, flat gold pad in the game |
| Healing | I get a third back | Jam jar | Drawn, plain shape in the game |
| Bouncy thing | It throws me up | Sags in the middle: mattress, net | Modeled, does not bounce yet |
| Breakable thing | I can smash it | Cracked, crooked boards | Modeled, does not break yet |
| Deadly floor | Back to the checkpoint | Sea | Built |
| Coin | Go this way | Small warm light | Built |
| Squeezebox | The prize | Black and gold, glowing | Built |

Pink is only for things to shoot. Green trim is only for things that move.

## The wall that refuses: company metal

**Decided by the developer, 24 December 2026.** Shiny, pale enamel metal panels that the evil company bolts over the old walls. His tongue slips off them in every level. Old Newfoundland wood, brick and stone hold him; company metal does not. It looks neat and wrong next to crooked wood, so it hints at the story without a word. Slime and ice were the other ideas.

## The swing hook

**To rethink** (developer, 29 December 2026): they like the pink, but "you like aim it for the thing instead of the hook", and why would a frog use hooks like that? Bring two or three ideas where the pink spot is plainly what his tongue holds and the object makes sense in the village. Make no more hook models or hangers before a pick.

**Decided by the developer, 24 December 2026: all three.** A cod jigger (a lead fish with big hooks), a pulley block, and a killick (a homemade stone anchor). They work the same and are always painted pink, so he knows any of them swings. Each hangs from something made in Blender: crane arm, pole with a bracket, clothesline, ship's boom, roof beam.

## Built pieces

Built 24 December 2026, waiting for a playtest. All of them stand in `Game/Scenes/Levels/PieceYard.tscn`; `PieceYardCheck.gd` drives the frog over every one. Sizes are width x depth x height in metres.

![Every piece in the game with the frog beside it](Images/pieces-built.jpg)

| Piece | Size | Triangles | Good for |
| --- | --- | --- | --- |
| `JiggerHook`, `PulleyHook`, `KillickHook` | 1.0 to 1.7 wide, 2.1 to 2.7 tall | 3,964 / 3,900 / 3,983 | Swinging. Same script and swing as `SwingHook` |
| `CompanyMetal2x2`, `2x4`, `4x4`, `4x4B`, `1x4` | As named, 0.4 deep | 938 to 2,612 | Tongue slips off. Origin is bottom centre of the back |
| `CraneArm`, `PoleBracket`, `LinePosts`, `BeamBracket` | Hook 7.5 up; the beam hangs one 2.25 under a ceiling | 1,196 to 3,772 | Put a hook on the `HookPoint` marker |
| `HouseRed` | 7.7 x 7.6 x 12.0 | 6,476 | Run under it (2.6 clear), roof, chimney |
| `HouseYellow` | 11.5 x 8.2 x 9.7 | 8,472 | Porch, outside stairs to 4.5, plain back wall for the tongue |
| `HouseTeal` | 8.8 x 17.4 x 8.8 | 6,411 | Run up the back roof from the ground |
| `CellarRound` | 9.5 x 8.3 x 4.7 | 7,305 | Low hill to stand on. The door does not open |
| `CellarSteps` | 9.6 x 9.3 x 4.3 | 4,893 | Stone steps to the top, a small room inside |
| `Lighthouse` | 14.2 x 15.2 x 29.4 | 14,887 | Walk the stairs to the lamp at 22 |
| `IcebergArch` | 16.7 x 18.2 x 15.2, 4.8 more under water | 4,953 | Run through, stand on the slopes |
| `IcebergSlide` | 20 x 19.5 x 14.1, 6.5 more under water | 6,867 | Slide from 8.7 down to the sea, or run up it |
| `Wheelbarrow` | 1.2 x 2.5 x 1.25 | 2,400 | Small step up |

Hook scenes are in `Game/Scenes/Interactables/`, metal and hangers in `Game/Scenes/Props/Pieces/`, the rest are `Game/Assets/Props/Pieces/*.glb` with their collision inside. Rebuild with the scripts in `SourceAssets/Props/Pieces/scripts/`, then `Tools/build_piece_yard.py`.

**Open:** should ice refuse the tongue too? It sticks for now, so company metal stays the only wall that refuses.

## Places

Which places become levels is still open. Each needs one big landmark, a few of its own pieces, and the shared blocks.

| Place | Landmark | Its own pieces | Good for |
| --- | --- | --- | --- |
| **Outport village** | Saltbox house on stilts | Root cellar in a hill, picket fences, wells, clotheslines, church bell | Roofs, running, swinging on lines |
| **Lighthouse point** | Striped lighthouse | Fog horn, keeper's stairs, giant lamp | One tall climb |
| **Iceberg bay** | A leaning iceberg with an arch | Ice pans that tip, frozen boats, sled | Sliding, long jumps, slippery walls |
| **Little railway** | Narrow old steam train | Trestle bridge, water tower, handcar, boxcars | Moving platforms, chasing a train |
| **Whale bone beach** | Whale skeleton half in the sand | Rib arches, jawbone gate, driftwood, tide pools | Swinging rib to rib |
| **Kitchen party** | Huge wood stove and kettle | Giant spoons, teacups, quilt, fiddle, bread | Bouncing, everything oversized |
| **The mine** | Headframe wheel over the shaft | Ore carts, ladders, lanterns, beams | Going down instead of up |

## Building blocks

**Meshy, things with character:**

- Saltbox house, root cellar, lighthouse, iceberg, steam train, whale skeleton, wood stove
- Puffin, moose or goat to stand about and make the place alive

**Blender, free, simple shapes used everywhere:**

- Fish flake: the slatted drying racks on poles. Our natural platform, in three sizes
- Boardwalk set: straight, corner, ramp, broken end, narrow beam
- Stairs, ladder, picket fence, railing, trestle
- Clapboard wall and roof panels, door, window
- Stacked stone wall, flat-topped rock, ice pan
- Company panel, in small, wide and tall
- Things for the hook to hang from
- Tongue target float, and rope or rail for moving things

## First batch

Drawn 24 December 2026, 54 credits. **Picked by the developer the same day;** the eleven models came out of Meshy for 385 credits ([before any cleanup](Images/pieces-raw.jpg)). Full-size sheets and prompts are in `SourceAssets/Props/Pieces/`.

![Six sheets with three designs each](Images/pieces-concepts.jpg)

| Sheet | Picked | In the game as |
| --- | --- | --- |
| 1. Swing hook | All three | `Jigger`, `Pulley`, `Killick`. Any of them can be the hook, always pink |
| 2. Slippery wall | Left, company metal | Built in Blender, free, in several sizes |
| 3. Saltbox house | All three | `HouseRed`, `HouseYellow`, `HouseTeal` |
| 4. Root cellar | Left and right | `CellarRound`, `CellarSteps` |
| 5. Lighthouse | Left, the striped one | `Lighthouse` |
| 6. Iceberg | Left and middle | `IcebergArch`, `IcebergSlide` |
