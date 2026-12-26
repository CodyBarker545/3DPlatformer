# Feel issues

What gets in the way of the fun, worst first. Started from the developer's 92 second wharf recording, 23 December 2026. He said running around is already fun; this list is about protecting that. Tick a line only after the developer has played the fix.

![The six worst moments](Images/feel-issues.jpg)

| # | Issue | Seen at | Likely cause | Fix to try |
| --- | --- | --- | --- | --- |
| 1 | [ ] **Camera.** Looking up shoves it into the frog's back. In the loft the frog vanishes. It goes inside the anchor, flags and squeezebox | 79.8, 43.9, 48.8, 72.0, 37.2 | It jumps to any distance at once, starts only 1.26 m up, and only avoids things that have collision | **Built, waiting for a playtest** ([camera](Movement.md#camera); the camera also moved out to 10 m) |
| 2 | [ ] **Hint text floats through the view.** "Hard: shoot, bounce, shoot" fills the screen in the middle of the hardest jump. Hints stay after they were followed | 7.3 to 7.5, 2.0, 10.8, 52.4 | It is text standing in the world | Fade out close up; hide once done |
| 3 | [ ] **A close tongue shot misses.** The tongue goes past the second robot and he falls in | 8.0 to 8.4 | Not proven. Aim help is measured as an angle, so it is tiny up close | Give near robots help measured in metres; test by replaying this jump |
| 4 | [ ] **After a fall you face the wrong way** and must turn around first | 9.6, 56.8 | The camera keeps its old direction | **Built, waiting for a playtest** |
| 5 | [ ] **Nothing happens when he wakes the squeezebox.** He bounces around the loft for 15 s, then leaves | 35.6 to 51.2 | The celebration is not built | Jingle, ugly stick, then a clear way out |
| 6 | [ ] **No way to heal.** One hit left from 56 s to the end | 56.4 on | Built to try, only in the big playground | Judge it there first ([healing](BigPlayground.md#healing)) |
| 7 | [ ] **The flume, "Way home", gets skipped.** Jumping off beside it is quicker, and 11 flies are never found | 58.4 to 60.4 | Falling far costs nothing | Make the way home the fun way, not the forced way |
| 8 | [ ] **The gap between boat and dock looks like dock** from above, in shade | 54.8 to 56.0 | Dark water next to dark planks | Foam or a light edge along the dock |
| 9 | [ ] **Tongue seems to come out of his hat** when he shoots upward | 59.0, 62.0, 79.9 | Seen from behind, head does not tip back enough | The hat now flips back when he fires (24 December); check it in play |
| 10 | [ ] **Dust fills the screen** when the camera is low | 79.9 to 80.1 | Puffs have no size limit near the camera | Fade puffs near the camera |
| 11 | [ ] **He goes dark when the sun is ahead** | 72.4 to 80.0 | His back is in shade | More fill light on the frog only |
| 12 | [ ] **Top-left text is unreadable** on bright sky | all through | White, small, no edge | Ink edge, or drop it for icons |

## What already works, keep it

- The robot chain at 87 to 90 s: shoot, bounce, turn, three in a row onto the boat. This is the best moment in the recording.
- Jumping off the back dock, dashing and catching the ledge at 64 to 66 s.
- The buoys up to the hoist flow without a stop, 28 to 31 s.

## Not judged from this recording

How buttons feel, sound timing, and anything on a gamepad. Only frames were looked at, not sound.
