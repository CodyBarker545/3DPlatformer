# How we make cliffs

The method behind the harbour's new west cliff. The developer saw the rock on 1 January 2027: "look really good actually". The rock is liked; the big shape, color, turf and climb are not approved yet. Use this way for any new cliff. Why it works, with sources: [Terrain research](TerrainResearch.md).

![Godot on the left, the Blender sculpt on the right, first color at the bottom](../Images/harbour-cliff-test.jpg)

**Look for this rock:** [the picture the developer liked](../Images/harbour-cliff-liked-1.jpg). **The target:** [Iron Cove](../Images/fracture-ledge.png) and the photos in `SourceAssets/Levels/Village/References`.

## The idea

Ground comes from a height map. Cliffs never do: a height map has one height per spot, so steep rock stretches like cloth. A cliff is separate rock, cut from one good sculpt, standing on the ground.

| What we tried | How it looked |
| --- | --- |
| One sheet pushed up into cliffs | Draped cloth |
| Many generated blocks, all cut and rounded by one rule | Puffy cushions in columns |
| **Sections cut from the Iron Cove sculpt, detail baked** | Broken rock. Use this |

## The steps

Do them in this order. Judge each one in Godot, in grey, before the next.

1. **Big shape.** 10 to 15 plain wedges in Blender, each one named object. Unequal widths and heights, a deep gully, an uneven top, a wider foot. It must read as a headland at thumbnail size and from the play camera.
2. **Cut sections** from the front of the sculpt, 6 to 10 m wide, along its own cracks. Close the sides with broken rock, never a straight cut.
3. **Make light meshes.** Remesh to one closed skin first, then reduce. About 42,000 triangles near, 16,800 from 30 m, 5,000 from 75 m.
4. **Bake** shape, shade and color from the original sculpt at 2048 pixels. Shelves that change the outline stay real geometry.
5. **Match the color under the level's own sun.** The bake was right and the warm sun made it orange; `sun_balance` in the shader takes that back.
6. **Do not bake fine cracks.** They blur into speckle. The shader lays our crack picture (`WestMineral.png`) along the beds instead.
7. **Place at least two sections together** and overlap them. All beds keep one tilt (0.245 m up per metre east). Never mirror a piece: its beds would tilt the other way.
8. **Compare** with the sculpt from the same camera, lens and sun. Mark the [checklist](TerrainResearch.md#what-makes-it-read). Any "no" in the first five sends you back to shape, not paint.
9. **Ledges** as separate, level, quiet pieces. Only ledges he can use are level.
10. **Color and grass.** Green on upward faces, real turf over the lips, then blades and plants, then loose stone and dirt where rock meets ground.

Stop after three rounds of fixes without a clear gain and ask the developer.

**Two kinds of rock:** red layered rock on the sea cliffs, rounder grey-brown rock on the hills and low shore. Change over at a gully, beach or meadow.

## The files

| File | Does |
| --- | --- |
| `SourceAssets/Levels/Village/IronCoveFractures.blend` | The sculpt. Only read, never saved |
| `SourceAssets/Levels/Village/HarbourCliff_v04.blend` | The big wedges, to move by hand. One collection per shape |
| `Tools/art/harbour_cliff_rock.py` | Melts the wedges into one lump and breaks it along the beds |
| `Tools/art/harbour_cliff_cut.py` | Cuts, closes, reduces and bakes the sections |
| `Tools/art/harbour_cliff_pack.py` | Places the sections and keeps one tilt |
| `Tools/art/harbour_cliff_bake.gd` | Writes the Godot files and the scene |
| `Tools/art/harbour_cliff_match.py`, `harbour_cliff_review.gd` | The same view in Blender and Godot; frame times |
| `Game/Assets/Props/HarbourCliff/HarbourCliff.gdshader` | The rock's look |
| `Tools/art/build_harbour_cliff.py` | Runs it all. Add `A`, `B` or `C` for the shape, `cut` to cut and bake again |

Result: `Game/Scenes/Levels/HarbourStudyCliff.tscn`, F6. H switches grey and color. Details of this cliff are in the [harbour study](Harbour.md). The ground is made by `Tools/art/harbour_ground.py`, on the same page.

`SourceAssets/` is not in Git. The sculpt and the reference photos are only on the developer's drive.

## Before you work on it

- **Check [Handoff](../Handoff.md) for who has the harbour.** One tool at a time. Work on a new cliff in new files.
- Keep older versions: number a copy, do not overwrite.
- Still weak: the grey rock between the baked sections is soft and plain, so the joins show; the climb is not built.
