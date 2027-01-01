# Challenge courses

Six separate greybox gauntlets, easy to hard. Each has one idea of what makes a section hard, so they can be compared and the good ones reused in real levels. **Built, checked by a driven frog, and played by the developer,** who likes them: "nice quick", "some really cool platforming". Six more, the retro challenges, are built by `Tools/build_retro_challenges.py`.

- **Play:** open a scene in `Game/Scenes/Levels/Challenges/` and press F6. The white light marks the squeezebox. The white pad beside it goes back to the start.
- **Coins:** small hints, not a line. Three point at the first jump of each section, one marks a turn or a high step, and there are none where the way is plain. After moving anything, run `python Tools/record_challenge_trails.py 3`, then rebuild that course.
- **Change:** edit `Tools/build_challenges.py`, then run it with the course number. It stops if a scene was saved by anything else since its last build.
- **Check:** `python Tools/run_checks.py ChallengeCourse`, or run `ChallengeCourseCheck.gd` with `-- 3` for one course (about 5 s each).

![The six courses from above, 1 to 6, left to right and top to bottom](Images/challenge-courses.png)

Pink = shoot. Gold = land, grab or checkpoint. Pale and shiny = the tongue slips. Green = moves.

## The six

"Driven" is the time the scripted frog took, with no mistakes and little hesitation. The guess for a person who knows the course is one and a half to two times that.

| # | Course | What makes it hard | Difficulty | Driven | Guess |
| --- | --- | --- | --- | --- | --- |
| 1 | **Stepping Stones** | One move, the jump. Stones get smaller, higher, further apart and lower | Easy | 32 s | 45-60 s |
| 2 | **Skipping Stone** | Speed. Long jumps chained through slides, and slopes that throw him | Easy to medium | 26 s | 40-50 s |
| 3 | **All Change** | Other things set the timing. He waits, reads and commits | Medium | 69 s | 75-90 s |
| 4 | **Robot Run** | The robots are the only road | Medium to hard | 30 s | 45-60 s |
| 5 | **Corkscrew** | Aim, kick, quarter turn, aim. Straight up, 61 m | Hard | 28 s | 45-60 s |
| 6 | **The Whole Kettle** | Every beat joins two skills, with no practice first | Hardest | 40 s | 60-80 s |

## Beats

A checkpoint follows every beat marked •.

| # | Beats in order | Skills |
| --- | --- | --- |
| 1 | Three wide stones over a floor. The same hop, smaller, over the drop •. Zigzag stairs •. Long jumps of 7, 8 and 8 m, then two drops •. Split: small hops, or two long jumps •. Test: short, short, long, twice | Jump, long jump, steering a fall |
| 2 | Two long jumps over a floor. First slope launch, 12 m •. Skip across three islands without letting go of Shift •. Two slopes in a row, climbing •. Broken road downhill •. Test: skip, skip, slope, star | Long jump, slide, slopes |
| 3 | Ferry over a floor •. Three sliders passing each other •. Lift that throws him to a ledge •. Train past four hurdles: jump, dodge, dodge, jump •. Two lifts that swap •. Test: two trains, a small shuttle, star | Moving platforms and the speed they pass on |
| 4 | Lead a Clocker to the wall and bounce off him •. Stairs of four Lookouts •. Jump a Stamper's ring from a step below, then zip and bounce •. Four zips from side to side •. Test: Clocker, ledge, two Lookouts, Stamper, star | Stomp, high bounce, zip, timing |
| 5 | One shot and kick over a floor. Two, with a quarter turn •. Slick chimney, kicks only •. Four pinks round a tower •. A sign that slides past •. Test: round the other way with smaller pinks, then the star's ledge | Tongue, wall kick, turning the camera |
| 6 | Two skips onto a slider •. Ferry into a slick chimney •. Two lamps, quarter turn, pink, kick •. Pads round a Stamper whose ring rolls over them all •. Test: slope launch, two lamps, pink, kick, star | All of it |

The squeezebox ("star" in the tables) is in view from the start in courses 1 and 2. In 3 to 6 it is high overhead, so the start shows the next target, and the star comes into view later.

## Where each section could go

| Section | Real use |
| --- | --- |
| Stones that shrink (1) | The first path over water; the same crossing again later, narrower |
| Two ways that rejoin (1) | Any main path that should suit beginners and speedrunners |
| Skips and slopes (2) | The way home after a star, a race star, a boat deck or roofs |
| Sliders and swapping lifts (3) | Cranes, hoists and ferries: a harbour, a factory or a ride |
| Hurdle train (3) | A conveyor or cart ride with a fixed length, so a good set piece |
| Lift throw (3) | An optional ledge above a lift that is already there |
| Clocker springboard (4) | A high secret in a room with enemies in it. The clue is the robot |
| Lamp stairs and zigzag (4) | A shortcut over a big gap, beside a slower path |
| Stamper as a lift (4) | A guarded door or tower: fighting him well is the way up |
| Corkscrew (5) | Inside a lighthouse, silo or chimney. Falls land on a floor, so it can be hard and stay fair |
| Sliding sign (5) | One moving target at the top of a climb |
| Pads round a Stamper (6) | A star of its own, or a small arena |
| Slope, lamps, pink, kick (6) | The last ten seconds before a level's hardest star |

## Falls and health

A fall costs one of three health and returns him to the last checkpoint. High sections have an invisible net underneath that ends the fall early (0.4 to 0.8 s in the checks). The net drops him to the level's fall height, so health and checkpoints work as normal. In Corkscrew most misses land on a floor and cost only the climb. Robots come back after 2 s, so a missed chain can be tried again.

## Skips

Checked as closed: a long jump, or jump and dash, plus one tongue shot across the main gaps; the lift's ledge from a lift at rest; both kinds of robot ledge by jump or tongue; the slick walls; the second pink in course 5 from the floor; the star in course 6 from the last lamp.

Left open on purpose, or not driven:

- **1:** a long jump can miss out some small stones.
- **3:** from the floor under the swapping lifts, a shot at the second lift should skip the first.
- **5:** a good shot can miss out a pink in the tower.
- **6:** crossing by the Stamper's island instead of the pads.
- **4:** the robot ledges are 5.2 to 5.7 m up. A side somersault with a grab may just reach the two 5.2 m ones.

## Watch for in a playtest

1. Which course would you play again, and which felt like work?
2. Course 5: can you turn and aim inside the tower in time, and does the camera get in the way? The check aims perfectly.
3. Course 4: is "lead him to the wall" clear, and does he come quickly enough?
4. Course 3: are the waits dull after a miss? The two lifts take 8 s to come round.
5. Course 2: do you find out that holding Shift lets you skip?
6. Course 6: is the ring over the small pads fair when a hit usually means a fall, so two health at once?
