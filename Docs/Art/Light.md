# Light and readability

Part of the [art direction](../ArtDirection.md). **Decided:** ink lines, on scenery too, and light and weather change by zone. The settings are **proposed** until the [wharf style test](StyleTest.md).

## Order of importance

When things compete, the higher one wins:

1. The frog and his ground shadow
2. The next landing edge and tongue target
3. Enemies
4. The landmark
5. Everything else

## Ink lines

| Strongest ink | Thin ink | No ink |
| --- | --- | --- |
| The frog and enemies | Scenery, props, landing edges | Water, sky, small detail inside a texture |

- Ink is dark blue-black, thicker on the outside of a shape than inside it.
- The renderer can't draw outlines from screen normals. **Built:** `Ink.gdshader` draws a slightly larger dark copy of the frog and the robots, about two pixels thick at any distance. A new robot calls `Ink.Outline(this)` in its view script. See [Technology](../Technology.md).
- Landing edges get the same thin ink line as everything else, with no gold or straw rim. They are painted by `EdgePaint.gdshader`, through `edged()` in the wharf builder, and are look only.
- Never run ink across a flat join between two floors. It reads as a drop.

## Light

- **One main light and one accent.** A soft cool fill everywhere, and warm light on the place he should go next.
- **Keep playable edges steadily lit.** Lightning, lamps and passing clouds may change the background, not the landing.
- **Check the brightness in grey.** Turn the screenshot black and white: the landing must still stand out from what is behind it.
- **Dark areas still show color.** Shadows are violet, blue or green, never black.

## Fog and distance

- Fog is light and colored. It separates near from far and hides the edge of the level.
- The next landing and the landmark must show through it.
- Put plain fog, sky or water behind important targets.

## Color code

| Color | Means |
| --- | --- |
| Pink | Shoot this with the tongue |
| Gold | Checkpoint or reward; ledge stripes in greybox courses only |
| Green | Moves (greybox levels only, for now) |
| Shiny and wet, pale | Refuses the tongue (decided and built) |

Give each meaning its own shape as well, so nobody depends on color alone.

## Showing the way

- Show the next place to go from where he stands. The main route gets a broad surface; a shortcut gets height.
- Show a reward before the turn that leads to it.
- Give a missed jump a visible way back.
