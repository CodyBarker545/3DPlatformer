# Props and surfaces

Part of the [art direction](../ArtDirection.md). **Decided:** chunky and slightly bent, painted, mostly matte. The numbers are **proposed** until the [wharf style test](StyleTest.md).

## Shape

| Do | Avoid |
| --- | --- |
| Thicken thin parts: rope, slats, handles, oars | True-to-life thin edges that vanish at a distance |
| Bend or lean one main line per prop | Perfect boxes, or bending every part at once |
| Round the corners and keep the landing edge crisp | Soft edges where he needs to judge a jump |
| Keep the top flat and wide where he lands | Loose detail sticking up into the landing |
| Use one clear outline you can name in black | A prop that needs its texture to be recognized |

Lean the sides, not the top. A tilted landing is a gameplay choice, so it goes through the level designer.

## Three sizes of detail

1. **Big, modeled:** the outline, thick lips, a boat's high bow.
2. **Medium, modeled only if he touches or passes close to it:** slats, handles, coils.
3. **Small, painted:** grain, knots, nails, rust, rope strands, netting.

## Surfaces

| Setting | Start with |
| --- | --- |
| Repeating surfaces | 256 px, painted |
| One family of small props | One shared 512 px texture |
| Finish | Matte wood, canvas, rope, stone. Shine only on wet things, glass and enamel |
| Wear | Broad edge wear and one or two story marks, such as a boot scuff or a painted name patch without words |
| Shade | Paint dark under lips and at the base, so props sit on the ground in any light |
| Filtering | Linear with mipmaps. Check long planks for shimmer while moving |

Mesh colors need **Vertex Color → Use as Albedo** on the Godot material.

## First wharf kit

Build only what the [style test](StyleTest.md) needs, then add more. Make each prop once and reuse it turned, stacked or repainted.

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

## Collision

- Use simple boxes and ramps, separate from the visible mesh.
- Fill netting and plank gaps so his feet and the tongue don't catch.
- Match the collision top to the painted top, or he floats or sinks.

## Making one

1. Greybox at the right size, tested in play.
2. Say which tool makes it. Meshy costs credits, so **ask the developer before every Meshy job.** Simple props such as boxes, planks and oars can be made in Blender for free.
3. Clean up in Blender, export GLB to `Game/Assets/`, and add a row to [AssetCredits](../AssetCredits.md).
4. Look at it in Godot from the gameplay camera, beside the frog. Blender shows both sides of a surface and Godot does not, so holes only appear in Godot.
