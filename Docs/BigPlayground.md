# The big playground

One big greybox place to run around in with every move he has, where we work things out. Asked for by the developer on 23 and 24 December 2026. **Built and checked by a driven frog. The developer has played it, likes it and how it all connects.**

- **Play:** open `Game/Scenes/Levels/BigPlayground.tscn` and press F6. F4 opens the playground menu.
- **Change:** edit `Tools/build_big_playground.py`, then run it. It stops if Godot saved the scene since the last build.
- **Check:** `python Tools/run_checks.py BigPlayground` (about 40 s, two halves side by side), or `BigPlayground.gd` with `-- Swings` for one area. `-- Tower` runs its three ways. `release=25` lets go of every ring that early.
- **Feel:** a playground, not a corridor. He can see something cool from everywhere, go anywhere in any order, and a miss drops him on ground he can run on, not back to a loading spot.

![The playground from above, each area, and a view in the game](Images/big-playground.jpg)

Pink = shoot. Green = moves. Pale and shiny = the tongue slips. Gold = land, grab or checkpoint.

## Shape

An open green in the middle with a tall **Tower** on it, seen from everywhere. Six areas stand around the green like slices, each with its own height and outline so he knows where he is. Each area runs outward and up, then brings him back toward the Tower by a different way (a bridge, a swing, a slide), so areas join into chains without touching the ground.

| Area                   | Mechanics                                                                            | Concept it grows from                                     | Expanded how                                                                                                                |
| ---------------------- | ------------------------------------------------------------------------------------ | --------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| **Yard** (start) | Run, jump, crouch, slide, long jump, side somersault, dash, ledge, wall kick, tongue | Tutorial level                                            | A free practice yard. Has the **range row**: pink targets at 4, 6 and 8 m and one clearly too far, to teach his reach |
| **Stones**       | Jump, long jump, slopes, dash                                                        | Stepping Stones, Skipping Stone                           | Two lines over the same ground, small hops or fast skips, that cross and rejoin                                             |
| **Swings**       | Swing hooks, tongue in flight                                                        | Swing Yard                                                | A canyon with two heights of hooks: a row, a turn, a swing to a tongue shot, a swing onto a moving platform                 |
| **Works**        | Rides, lifts that throw, turning wheels, pushing blocks                              | All Change, Pinna Park, Tick Tock Clock, Whomp's Fortress | Parts that feed each other, so one ride hands him to the next                                                               |
| **Robots**       | Stomp, high and low bounce, zip chains, rings                                        | Robot Run                                                 | A chain in the air above an open pen. The pen is also the empty **arena** for spawned enemies                         |
| **Climb**        | Tongue, wall kick, slick walls, ledges                                               | Corkscrew, Click Clock Wood                               | Round the outside and the inside of one big trunk, crossing through it                                                      |
| **Tower** (goal) | Everything                                                                           | The Whole Kettle                                          | Three ways up, each mixing two or more areas' moves. The top looks over everything, with a long slide or dive home          |

## Beats

The green is 60 m across, the whole place about 140 m, the Tower 37 m high. "Driven" is the scripted frog with no mistakes, first pad to squeezebox and home; expect a person to take longer. Not driven: the Yard hill, and shooting wheel cars.

| Area                         | Main route                                                                                                    | Hard or fast way                                                                 | Home                                                                  | Driven               |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- | --------------------------------------------------------------------- | -------------------- |
| **Yard** (south)       | Step, high ledge, kick between two walls, jump and dash 8.5 m to the arch                                     | Hill to leap from. Range row at 4, 6, 8 and 13 m, jump marks on the floor        | One big swing to the Tower's foot                                     | 16 s, range included |
| **Stones** (southwest) | Seven small hops in an S over a pool, then two slope launches along the back                                  | A slope and one long leap do the first half in three moves, over the same ground | Broken road down, off a kicker onto the Tower's foot                  | 24 s                 |
| **Swings** (northwest) | One ring; three round a bend; up to a ledge; across onto a moving lift; pink edge                             | A ring on a trolley goes straight to the third island                            | Four rings in a row, 40 m, to the first ledge of the Tower's west way | 30 s                 |
| **Works** (north)      | Lift throws him, wheel carries him over, drawers become stairs, clock hand, lift throws him to the squeezebox | Shoot a wheel car from the ground                                                | A platform flies him to the Tower's east balcony                      | 46 s                 |
| **Climb** (northeast)  | Shelves round the trunk, in at the back, two pinks inside, out of a window, two trees, the crown              | Wet chimney to the door, kicks only                                              | Long slide to the Tower's east balcony                                | 28 s                 |
| **Robots** (southeast) | Spring off a Clocker, four Lookouts over the pen, a Stamper's ring and a bounce off him, four zips            | Two far-apart Lookouts straight to the squeezebox                                | Dive to the Tower's foot                                              | 23 s                 |
| **Tower, west**        | Pink and kick, ring, pink edge; then three rings round the Tower onto a lift that throws him to the roof      |                                                                                  | Dive off the roof to the white mark                                   | 16 s                 |
| **Tower, east**        | Lift throws him, a swaying stone; then a big wheel                                                            | Shoot the cars instead of riding                                                 |                                                                       | 19 s                 |
| **Tower, south**       | Bounce off a Stamper, four Lookouts; then three straight up and the pink edge                                 |                                                                                  |                                                                       | 18 s                 |

Each Tower way has a balcony with a checkpoint half way, so a miss higher up costs only half. Finishing Works or Climb puts him on the east balcony, and Swings on the first west ledge: a finished area is a head start.

## Changed from the plan

- **Swings, one part of Works and the edges** are over the sea. A fall there costs one health and takes about a second.
- **The way back up** after a harmless fall is R, to the last gold pad. Lifts back up would have skipped the climbs.
- **Hard bits** are other ways over the same area, not separate dead ends.
- **The Tower is pale and wet all over** except for its pink. Dry walls anywhere on it let him climb straight past everything.
- **The sea and sky are bright.** The older courses' dark void did not suit it.

## Skips

Tried by the driven frog, and closed:

- **The tongue slips on** the Yard arch; the Works shed, desk and squeezebox slab; the Climb window; the Robots walls, squeezebox deck and Stamper top; and on the Tower the west ledges and lift, the east shelf, stone and balcony, and the first south ledge.
- **Too far or too high:** Stones squeezebox from the pool and the meeting deck; Swings squeezebox from the green, the first and the third island; Works, shed to the last throw; Climb, ground to window and window to crown; all three Tower balconies from its foot.
- **Too high on legs alone,** by measured height only, not tried: the first Robots wall (5.6 m) and the first south ledge. He reaches 5.4.

These are the skips we thought of. A player will find others.

Left open:

- **Yard:** the house is dry, so the tongue can replace the kicks.
- **Works:** the wheel can be shot from the ground, missing out the first lift. Not driven.
- **Stones:** from the pool, a jump and shot should reach the second slope. Not driven.
- **Tower:** the south balcony is close to the wheel, so changing ways there should work. Not driven.
- **Beacons and legs** are not solid. He runs through them.

## Frame rate

24 December, real window at 1920 x 1080, no frame limit, camera turned once right round, GTX 1660 Ti:

| Place      | Average | Slowest 1% |
| ---------- | ------- | ---------- |
| Green      | 254     | 123        |
| Tower roof | 269     | 143        |
| Start      | 267     | 135        |

The single worst frame was 53 to 69. Not measured with many spawned enemies.

## Watch for in a playtest

1. Where do you run first, and do you ever not know where to go next?
2. Which area would you do again at once, and which felt like work?
3. Do you link areas without touching the ground? Does the way home feel like a reward?
4. Tower, west: can you find the next ring in time as they go round the corner? The check aims perfectly.
5. Climb: does the camera cope inside the trunk?
6. Works: is the wait for the drawers or the hand dull? Is the ride home too fast or too long?
7. Is the Tower too crowded with things to read? Are 53 coins too many?
8. Is all the pale wet stone clear, or does it feel like the game says no too often?

## Rules for it

- One squeezebox per area, seven in all, the Tower's on top. Each one is the end of a real challenge. About three coins per hint, never a line.
- Each area has an easy way in, a harder middle, and one hard thing off to the side.
- Teach reach: early targets are clearly inside 8.5 m or clearly outside it. Nothing sits near the edge until the hard parts.
- Falls land on the green or a lower path in most places. Only Swings and one part of Works sit over a drop.
- A harmless fall costs seconds: R goes back to the last gold pad.
- Healing pickups stand at the start of hard parts, so healing can be judged.
- Bright and open. No horror. Greybox materials only, for now.
- Must hold 60 frames a second.

## How the parts meet

The level and the menu are built separately and meet here only:

- Each area has a `Marker3D` directly in the group `playground_station`, named as the area (`Yard`, `Stones`, ...), standing where he should land, its -Z the way to look. The menu lists them.
- The empty pen has a `Marker3D` in the group `enemy_arena` at its middle, on the floor.
- The menu is `Game/Scenes/Debug/PlaygroundMenu.tscn`, one node put in the level.
- The healing pickup is `Game/Scenes/Collectibles/HealPickup.tscn`, origin on the floor.

## Menu

**Built, waiting for the developer to judge it.** [Picture](Images/playground-menu.jpg). `PlaygroundMenu.cs`, debug builds only.

- **F4** opens and closes it. **G** spawns the last kind again, menu open or not. Click the game to play with it still open; Esc frees the mouse.
- **Spawn:** Clocker, Lookout, Stamper or loose claw; 1, 3 or 5; at the crosshair (a gold + while the mouse is free) or in the arena. With no good floor there, it goes in front of him. The claw works without the boss but can only be flipped, never destroyed, so "Clear all spawned" removes it.
- **Go to** lists the stations. Falls and R then bring him back to that station until he touches a checkpoint.
- Settings on the node: `ReturnDelay`, `PickupsAtStart`, `DropsAtStart`, `DropChance`, `SureDropAfter`.

## Healing

**Built to try, not approved.** Both ways start on here, and the F4 menu switches each one off to compare.

- **Pickup** (`HealPickup.tscn`): a jam jar. Gives back one third, stays put when he is full, and returns after `ReturnTime` (15 s; 0 means once).
- **Drop:** a destroyed robot leaves a jar 1 time in 4, and every fourth robot in a row without one always does (`HealDrops.cs`). About one in three overall. It lands on still floor under or beside the robot, or on the last solid ground he stood on when there is none within 6 m. Hurt and within 3 m, it flies to him. It lasts 10 s and blinks for the last 3.
- A level has drops only if it holds the menu node, so every other level is unchanged.
