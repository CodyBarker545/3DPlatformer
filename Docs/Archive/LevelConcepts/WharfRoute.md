# Wharf route and tutorial notes

**Archived 1 January 2027.** From the level research of 22 December 2026. Both levels are built.

## The tutorial course

`TutorialLevel.tscn` is a teaching line, so it need not fold or loop. It already does pattern 3 (tower in view) and pattern 6 (one idea at a time). Nothing in it was changed. Suggestions, cheapest first:

1. **Shorten the three waits over 12 s** (12.5, 14.5 and 15.2 s). These are the longest empty moments, and they come right after a mistake.
2. **Try beat 6 as a narrowing series.** All five easy pads are 1.5 m. Pads of 3, 2.2 and 1.5 m would raise one skill at a time.
3. **Check rest and view at each checkpoint.** Each pad should be a wide place that faces the next task and the tower.
4. **Consider catch floors later in the course.** Beats 6 to 10 are mostly over the void. Each has a checkpoint, so this matters less than in a real level.

## Proposed wharf route

**Now built in greybox, with changes: see `WharfLevel.tscn`.** It tests [the little stuff is the level](../../ArtDirection.md#the-little-stuff-is-the-level) at 10 to 1. The ideas are borrowed, the layout is ours.

![Proposed wharf route](../../Images/route-wharf-proposed.svg)

**In one sentence:** climb the gear on a messy wharf, cross a half-unloaded boat, and ride the shed's hoist to the loft under the big wooden cod.

Heights are above the wharf deck. The water is 4 m below it. The floor is 84 × 80 m, the climb is 27 m and the route is about 160 m plus the climbs. Guess: 60 to 90 s on a first try.

| # | Step | Asks for | Sees next | A miss costs |
| --- | --- | --- | --- | --- |
| 1 | **Rubber boot.** Start beside it, 3.5 m tall | Run | The red shed and cod across the water, far corner. A rope coil ahead | Nothing |
| 2 | **Rope coil,** up 2 m in two loops of 1 m, then onto a box at 3 m | Jump | A row of fish boxes | 2 s |
| 3 | **Three fish boxes,** tops at 3 m, gaps of 3 and 4 m, then 4.5 m to the pots | Running jumps | The lobster pots, with a pink tag on the top edge | 5 s, deck below |
| 4 | **Lobster pots,** one at 4 m, the next at 8 m | Hop, then the first needed pull | **Rest.** The boat, the plank to it and the hoist moving behind | 5 s |
| 5 | **Plank to the boat,** 25 m long, 2.2 m wide, sloping down to 5 m | Hold a line over water | The open deck | The water; see below |
| 6 | **Boat deck,** half unloaded, rocking gently | A small fight, a run past buckets and thwarts | Two tall stacks of wet tubs past the bow | **Rest** after the fight |
| 7 | **Between the tubs.** Hop 3 m to a stack of boxes at 5 m, then up a gap 4 m wide to 17 m, with a shelf at 11 m | Wall kicks. Wet tubs refuse the tongue | Red buoys against the sky | Back to the shelf or the boxes |
| 8 | **Three hanging buoys,** 3 m across, tops at 17, 18 and 19 m, about 5 m between edges | Jumps, with the tongue as a save | The hoist passing | About 12 s, by the boat or the deck |
| 9 | **The hoist.** A fish box rises from 19 to 27 m | Wait, board, ride | Warm light in the loft door | Box returns in 12 s or less |
| 10 | **Loft door.** Star under the cod | Walk in | The whole route below | |
| 11 | **Fish flume.** A wooden trough down the west side, 27 to 15 m, about 95 m long | Run down, about 10 s, then drop to the start | The boot | |

**Why this shape:** steps 1 to 4 teach over solid deck. The plank is the first real risk, the boat is the rest, and steps 7 to 9 are the exam.

**Repeat visits.** The west side has 22 m of missing boards. Running down the flume the first time shakes a plank loose, which bridges them for good. The tub climb is then a few seconds from the start.

**Other stars on the same ground:** high tide (raise the water about 7 m, so the boat floats up and new gear drifts in), a fight on the boat, something hidden inside a lobster pot, and a timed run from boot to loft.

**Before building, settle or test:**

1. **Water:** settled. Falling in returns him to the checkpoint for now; swimming comes later.
2. **Scale.** Test 10 to 1 against 6 to 1 first, as the design guide says.
3. **Slick tubs and the hoist.** Slick walls are built (group `tongue_slick`).
4. **Skips.** Can a jump and pull from the boat catch the underside of a buoy? By the numbers it can touch one, so they may need to be higher or wet. Also check the 18 m of water beside the plank and the 22 m gap in the boards.
5. **Flume end.** It stops at 15 m so nobody can climb in from the boot, which allows about 14 m. Check that the drop feels fine.
6. **Camera** between the tubs, which are 4 m apart, and under the buoys.
7. **Boat motion.** Settled: ledge grabs now hold on moving platforms.
