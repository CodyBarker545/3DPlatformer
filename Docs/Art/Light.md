# Light and readability

Part of the [art direction](../ArtDirection.md). **Decided:** ink on key things only, and light and weather change by zone. The settings are **proposed** until the [wharf style test](StyleTest.md).

## Order of importance

When things compete, the higher one wins:

1. The frog and his ground shadow
2. The next landing edge and tongue target
3. Enemies
4. The landmark
5. Everything else

## Ink lines

| Gets ink | Stays soft |
| --- | --- |
| The frog | Sheds, cliffs, water, sky |
| Enemies | Props he can't use |
| Edges he can land on or grab | Small detail inside a texture |

- Ink is dark blue-black, thicker on the outside of a shape than inside it.
- The renderer can't draw outlines from screen normals. Use a slightly larger dark copy of the mesh for the frog and enemies, and paint edge ink into prop textures. See [Technology](../Technology.md).
- Gold still marks a lip he must catch. Ink alone means "solid edge".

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
| Gold | Ledge to grab, checkpoint or reward |
| Green | Moves (greybox levels only, for now) |
| Shiny and wet, pale | Refuses the tongue (proposed; build with slick walls) |

Give each meaning its own shape as well, so nobody depends on color alone.

## Showing the way

- Show the next place to go from where he stands. The main route gets a broad surface; a shortcut gets height.
- Show a reward before the turn that leads to it.
- Give a missed jump a visible way back.
