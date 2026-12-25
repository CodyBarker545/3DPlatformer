# Retro challenge courses

Six more greybox gauntlets, easy to hard, each inspired by a level in [LevelResearch](LevelResearch.md). The names are working titles for our own greybox, not names for the game. We took ideas only: no layout, measurement or asset is copied. **Built, checked by a driven frog, and the developer likes the challenge levels** (22 December 2026): quick, good concepts, cool platforming. The first six are in [ChallengeCourses](ChallengeCourses.md), and the colours mean the same here.

- **Play:** open `Game/Scenes/Levels/Challenges/Retro1_...` to `Retro6_...` and press F6.
- **Change:** edit `Tools/build_retro_challenges.py` and run it with the course number. It stops if a scene was saved by anything else since its last build. Then run `python Tools/record_challenge_trails.py retro 3` and build again, so the flies follow the new path.
- **Check:** `python Tools/run_checks.py RetroChallenges TurningPlatform` (about 20 s), or `RetroChallenges.gd` with `-- 3` for one course.

![The six courses from above, 1 to 6, left to right and top to bottom](Images/retro-challenges.png)

## The six

"Driven" is the scripted frog, start to squeezebox in one go, with no hit or fall. The guess for a person who knows the course is one and a half to two times that.

| # | Course | What we took | What we changed | Driven | Guess |
| --- | --- | --- | --- | --- | --- |
| 1 | **Whomp's Fortress** | A path folded round a small block; walls that push on a beat; a goal that hides at a bend and comes back closer | The pushing blocks become the stairs. All wet stone, so it is legs only | 41 s | 60-80 s |
| 2 | **Ricco Harbor** | Layers of beams seen from the first step; gear that points the way; a way out of the lower layer | The tongue hoists him up crates. It ends with a dive off the crane, 24 m down | 38 s | 55-75 s |
| 3 | **Click Clock Wood** | A ring round a trunk too thick to see past; the climb brings you back over the start | One tunnel through the trunk, kicks off neighbouring trees, and leaves that carry him round | 29 s | 45-60 s |
| 4 | **Pinna Park** | A long easy crossing, then a dense climb on a big wheel; the runaway ride | Two wheels hand him over, and the last one throws him | 53 s | 80-100 s |
| 5 | **Hillside Cave** | Islands in a straight line over nothing; hard, rest, hard, hard | Our own shapes: planks, rollers, turning bars, crosses, plates | 40 s | 60-80 s |
| 6 | **Tick Tock Clock** | A shaft of moving works with a floor every few links | Every part is ours to ride: hands, pendulums, weights, plates that turn over | 59 s | 90-115 s |

## Beats

A checkpoint follows every beat marked •.

| # | Beats in order | Skills |
| --- | --- | --- |
| 1 | One block shoves across the way, on a floor •. Three on a ledge, every other one out •. A Stamper guards the ramp: hop his ring, run past •. Three blocks come out together as stairs, for 2.4 s •. Two faster ones on a slope, round the last corner, two hops to the roof | Timing, waiting, then going |
| 2 | Shoot a crate's rim and climb on, twice, then the cab •. Two narrow beams 17 m up •. A crate swings him across •. A second one with nothing beyond it but a crate to shoot •. Out along the crane, over the pulley, dive to the squeezebox | Tongue to a ledge, balance, swinging |
| 3 | Three shelves round the bend, then a leaf that sways •. Through the trunk, out over the start •. Kick off the next tree back to this one, twice •. Ride a leaf round the back, hop the branch, get off, three steps to the crown | Jumps on a curve, kick, reading what comes round the corner |
| 4 | Ride a small wheel over its top •. Down the coaster at full speed, jump one cart, dodge two •. Shoot a car, change from wheel to wheel •. Shoot the fast wheel and let it throw him to the squeezebox | Moving platforms, tongue on a moving target, platform speed |
| 5 | Planks on edge, across and along. Rollers: two push him back, one runs away •. Skip over three turning bars on a narrow bridge. Two crosses that turn against each other •. Three plates: shoot, kick, left and right over nothing •. A fast plank and a fast roller | One new shape at a time |
| 6 | Hand, pendulum, two plates that turn over •. Shoot a moving weight and kick to the middle, hand, two plates •. Weight to a drawer in step with it, pendulum, weight, squeezebox | All of it, on things that move |

## Falls

- **1, 2, 3 and 6 often catch him.** The moat, the barge, the start deck and the clock's floors cost no health. The barge has a lift straight back to the beams.
- **4 and 5** are over nothing. A net under the wheels ends the fall early.
- The longest wait for a moving part to come round again is just under 7 s, for a swinging crate or the blocks that become stairs. The clock's hands and plates take at most 4 s.

## Skips

Checked as closed, with a long jump and with a jump and dash, steering all the way:

- **1:** every ledge is wet, and higher or further than his legs reach (5.4 m up with a side somersault and a grab).
- **2:** the squeezebox from the quay, the raft and every deck before the crane, also as a dive; the barge from the raft; the last crate from the pier.
- **3:** the tunnel's exit from the start and the first shelf; the nest from the start and the second shelf; the leaves from the exit.
- **4:** the first deck from below; the wheels, by leaping past; the squeezebox from the last deck, and from the fast wheel when it stands still.
- **5:** every stretch from island to island; the last plate from the island.
- **6:** each floor from the one below; the moving works by tongue, because they are polished.

Left open:

- **3:** from the first or second high shelf, a shot at a passing leaf should skip the second tree. It looks like fun, so it stays until someone plays it. Not driven.
- **1:** from the last slope, a side somersault may reach the roof without the two hops. Not driven.
- **4:** shooting cars from below is quicker than riding, on purpose.

## The turning platform

`Game/Scripts/Levels/TurningPlatform.cs` moves a platform round a point or swings it. All tuning is in the Inspector: pivot, axis, seconds per turn, swing, phase, ticking stops, and whether it stays level. `TurningPlatformCheck.gd` rides a wheel car, a swinging crate, a ticking hand and a roller, jumps off the top car (a jump straight up carries him 3.8 m at 4.7 m/s) and hangs from a rising car.

## Watch for in a playtest

1. Which one would you play again, and which felt like work?
2. Course 1: do you see that the blocks have become stairs?
3. Course 2: is the dive clear and safe-looking from the end of the crane? Do you find the lift after a fall?
4. Course 3: can you turn and aim at the next tree in time? Does the camera cope with the trunk and the tunnel?
5. Course 4: is it clear when to change wheels, and that the last one throws you? Is riding ever dull?
6. Course 5: do the turning bars read as "jump over", and are the rollers fun or annoying?
7. Course 6: is it too much? The check aims and times perfectly. 
