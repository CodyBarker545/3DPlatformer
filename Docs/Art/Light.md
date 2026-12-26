# Light and readability

> **Out of date since 25 December 2026 where it disagrees with the [art direction](../ArtDirection.md#the-look):** soft light, carved surfaces, different shines and rim light replace stepped light, brush strokes, an all-matte finish and outlines. This page describes how the levels look today.

Part of the [art direction](../ArtDirection.md). **Decided:** ink lines on characters only, and light and weather change by zone. The wharf as it is now is the model ([art direction](../ArtDirection.md)).

## Order of importance

When things compete, the higher one wins:

1. The frog and his ground shadow
2. The next landing edge and tongue target
3. Enemies
4. The landmark
5. Everything else

## Ink lines

**Decided 25 December:** the frog and enemies get a dark outline 1 pixel thick (at 720 lines). Scenery gets none; the developer found it too intense.

- `Ink.gdshader` draws a slightly larger dark copy of the character, about one pixel thick at any distance.
- **Robots light their own paint** so they show in shade: `Emission Energy` in `ClockerPaint.tres`, `LookoutPaint.tres` and `StamperPaint.tres` (0.55), plus a cool rim in `RobotEdge.tres` (0.3). A new robot needs both, set on its view.
- Scenery is told apart by light and shade: pale tops, darker sides, violet folds. Don't paint outlines into new pictures.
- Real gaps between boards stay, dark but not black.
- Old scenery lines are switched off, not deleted: `InkScenery.tres` (`pixels` 0) and `InkLid.tres` (`shown` 0).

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
| Shiny and pale | Refuses the tongue. Company metal in new levels ([decided](../Decisions.md#24-december-2026-his-tongue-slips-off-company-metal)); the wharf still uses pale, wet tubs, buoys and legs |

Give each meaning its own shape as well, so nobody depends on color alone.

## Showing the way

- Show the next place to go from where he stands. The main route gets a broad surface; a shortcut gets height.
- Show a reward before the turn that leads to it.
- Give a missed jump a visible way back.
