# Outport village level

**Built in greybox and checked by a driven frog: the whole bay, goal 1 (the lighthouse climb) and goal 2 (the rooftop chain).** The developer has played part 1 once, and the chain was changed after that ([what happened](#the-first-playtest-25-december-2026)). The lighthouse has not been played. Planned with the developer on 25 December 2026, who said "Yes, greybox it".

**In one line:** a bright, crooked fishing village round a curved bay, where the roofs are the fast way round and a dark lighthouse calls from its own island.

- **Play:** open `Game/Scenes/Levels/Village.tscn` and press F6. F4 opens the menu; "Go to" jumps to Start, Roofs, Beach, Wharf, Island, Church, Hayfield, and LightDoor, LightWindow, LightGears or LightLamp up the tower. R goes back to the last gold pad.
- **Change:** edit `Tools/build_village.py`, then run it. It stops if Godot saved the scene since the last build. Places in it are map coordinates. The tower is in `Tools/build_village_lighthouse.py`, which also builds `VillageLighthouse.tscn`, the island alone, to work on it. After a change there run both.
- **Check:** `python Tools/run_checks.py Village` (about 90 s), or `VillageLevelCheck.gd` with `-- Chain` for one part. `late=20` shoots the last hook 20 ticks later, `release=25` lets go of every hook that early. `VillageLighthouseCheck.gd` drives the tower: `-- Gears` for one part, `-- village` in the whole village.
- **Finished look:** land, houses, light, sea and what moves lie over the greybox; he still stands on the greybox under the land and the rooftop route. [What each part is and where to change it](Art/FrogStandard.md#what-was-built).

## New layout: the bay (shape agreed 27 December 2026)

**The developer agreed the shape: "Yes, that's it".** It replaces the layout below. **Built in greybox and checked by a driven frog, not yet played by the developer:** `Game/Scenes/Levels/Bay.tscn`, press F6. The squeezebox places are still suggestions. What is below describes the village as it stands today.

![The bay from above](Images/bay-plan.png)

![The greybox: from above, the square, the town from the bay, the hill](Images/bay-greybox.jpg)

**From the developer:** a round, U-shaped bay with the feel of Open Hall. He walks along the beach, with houses up above it. One side leads to the wharf, which sticks out, with fishing boats around it. An iceberg sits farther out, with challenges on it. The water is full of things to jump on, so he can go from the wharf to any part of the beach, to the iceberg, and on to the lighthouse at the other side. The lighthouse can be reached from every side. At first at least 8 squeezeboxes plus one for all the flies, then more ("9 is small for modern game"), among them a hidden set across the level, a secret door to a hard, simple challenge room in space, a race, and fights.

**The town.** The developer found the first greybox too small behind the beach: "level needs to be bigger the bay and beach are fine use more of the ground space more its a small town remember". The bay stays 200 m across; the land is now 284 m wide and about 210 m deep: a lower town with a main street and square, an upper town with church and school, a hill, and farms and gardens on the two arms. Every gap on the six water routes is 8.5 m or less, and the driven frog makes each one both ways.

**Still open:** whether the iceberg is there from the start or drifts in later. Falling in the water costs one health today, which may be too harsh for a level played on the water.

**Landmarks,** so that each part is known from far away by its outline and makes him curious. The look follows [push the land further](ArtDirection.md#push-the-land-further). None is built for the bay yet.

| Where | Landmark | State |
| --- | --- | --- |
| Right, on the island | A very crooked lighthouse | On the map |
| Right | The sea arch, a huge one | On the map |
| Middle, out at sea | The iceberg | On the map |
| Left | The fishing stage at the wharf, perched on thin crooked stilts | Suggested |
| Behind the start | Bright houses climbing the hill | On the map |
| Back hill | Spruces all bent the same way by the wind | Suggested |
| Back hill, right | A waterfall down split red rock. It could be a slide | Suggested, the developer decides |

**Why the houses stand where they do.** The developer found a row too even: "more randomly placed but with purpose". Keep a reason for each group, and roof gaps he can jump.

| Group | Reason |
| --- | --- |
| Big red store and three crowded sheds | Work, on the way to the wharf |
| Teal house on stilts over the beach | Sees the boats come in. The rooftop run starts here |
| Yellow, red, plum and blue | Homes huddled round the lane from the beach |
| Orange and teal, corner to corner | They dry fish on the flake below |
| One red house alone on the hill | Would not move down |
| Two grey sheds and the yellow shack | Left empty; the shack keeps to itself by the arch |

**What works in the greybox:** the beach, ten slopes, the arch, all six water routes, the rooftop run with one swing (stilt house to the east end), seven light poles over the main street, the iceberg climb to a squeezebox, and the whole lighthouse climb moved over from the first village. Its raft now lands on the iceberg. The other goals are marked spots.

**Light poles.** The developer wanted fewer swings, farther apart, on the light poles. There were about 23 hooks 10 m apart; now seven, 19 m apart, at uneven heights. The driven frog reaches them all when he holds forward, at any let-go angle from 30 to 60 degrees, and falls short when he does not.

**Times, driven frog:** start to the lighthouse grass by land 18 s, to the iceberg over the water 15 s, to the end of the wharf 16 s, to the church 14 s. Square to the hilltop 20 s.

### Squeezebox ideas, to pick from

**The developer picked the first five on 27 December 2026: 1, 7, 9, 17 and 18.** 7, a slide down the hill, was taken out again for the slide inside the iceberg (14). They are built in greybox and driven by `BayChallengeCheck.gd`, not played yet. 13 and 15 were built before. The rest wait for a pick. Aim: about 15 plus the flies. The numbers are on the map.

![The slide in the ice cave, the race, the secret door and its room](Images/bay-challenges.jpg)

![The hole on top of the iceberg, the stage, the bends and the ring over the gap](Images/iceberg-slide.jpg)

| Built | How it goes now | Tune it in |
| --- | --- | --- |
| 1 Light the street | Each lamp lights as he swings on it, from any end. Touching ground or a roof puts them all out. With all seven lit they stay on, and the squeezebox turns up in the square | `StreetLights.cs`, places in `LIGHTS` |
| 14 Slide inside the iceberg | A hole in the top of the iceberg drops him into an ice cave, much bigger than the iceberg looks. 737 m of track: a corkscrew, a 10 m jump, open bends without walls, a ring over a 22 m gap, two hairpins. No clock: the squeezebox waits at the bottom and the door there comes out on the shore. A fall goes back to the top of the slide and costs health. The driver takes 47 s | `SLIDE` in `bay_layout.py`, `cave()`; the feel is **Chute** in F1 |
| 9 Race | Stand by the puffin for 3 s. It runs round the land in 24 s; the driven frog takes 17. Any way counts. Lose, and it waits on the beach again | `RaceRival.cs`, `RACE`, `RACE_SECONDS` |
| 17 Secret door | In the wall under the arch. Two hops, three rings, a moving ring that carries him 26 m, and a wall for the tongue. No checkpoints; a fall goes back to its start and costs health as everywhere | `SecretDoor.cs`, `secret()` |
| 18 Five lost mitts | Behind the barn, on the church tower (tongue only), behind a root cellar, on a garden roof, on an ice pan. The squeezebox turns up in the square | `LostSet.cs`, `MITTS` |

A squeezebox stays hidden until its challenge is done (`Challenge.cs`). **Placeholders for the developer to decide:** the rival is a puffin made of blocks, and the lost things are red mitts.

| # | Where | Idea | What the tongue does | Kind |
| --- | --- | --- | --- | --- |
| 1 | Main street | **Light the street.** Each pole lights as he swings on it. Touch the ground and they all go out. Light all seven | Seven swings in one breath | The developer's idea. Hard |
| 2 | Roofs | **Rooftop run.** From the stilt house to the last teal roof, no feet on the ground | Swing, pull to eaves, bounce off a robot | Run |
| 3 | Church | **Ring the bell.** Up the outside of the steeple, then yank the rope | Shoot, kick, shoot, kick | Climb |
| 4 | Churchyard | **Robot gang.** Beat six before the first one gets back up | Tongue from robot to robot without landing | Fight a bunch |
| 5 | School | **School's out.** Hit the bell and run: a trail of coins over desks, windows and roof before it stops ringing | Quick pulls round corners | Against the clock |
| 6 | Barn | **Up the barn.** Inside, from beam to beam to the loft | Short swings and wall kicks in a tight space | Climb inside |
| 8 | Gardens | **Return to sender.** Lost Stampers stamp the cabbages. Grab four parcels while their rings cross the ground | Snatch the parcels out of the air | Dodging |
| 9 | Beach to lighthouse | **Race** against one rival who comes back in every level | The water is the shortcut | Race |
| 10 | Wharf | **Big enemy on the wharf** | Its weak spot is only in reach of the tongue | Boss |
| 11 | Left of the bay | **Floaters.** Net floats sink a second after he lands | Pull to the next before it goes under | Jumping |
| 12 | Middle of the bay | **Catch the boats.** Three boats circle the bay. Ride all three without touching rock or shore | Shoot the mast as it goes by | Timing |
| 13 | Iceberg | **Iceberg climb** (built) | Pull to ledges | Reach the top |
| 14 | Iceberg | **Slide inside the iceberg** (built). Climb to the top, go in, slide down | A ring over the widest gap | The developer's idea, instead of a slide down the hill |
| 15 | Lighthouse | **The light's gone out** (built) | All of it | The big climb |
| 16 | Lighthouse to iceberg | **Long way down.** Leap from the lamp and pass five rings before the ice | Swing from rings while falling | Leap |
| 17 | Under the arch | **Secret door to space.** Simple platforms, no checkpoints, northern lights | A few hard moves in a row | Challenge room |
| 18 | Everywhere | **Five lost things,** hidden in town, farms, water and ice | Some only the tongue reaches | Collect a set |
| 19 | Everywhere | **All the coins** | Snapped up in passing | Collect all |

**Cut first,** if 15 is the limit: 5, 6 and 16, because others already cover their kind.

**New things the others need:** 11 sinking floats. The rest is built from pieces we have or have planned.

**To change it:** places are in `Tools/bay_layout.py`, used by the map and the level. Then run `Tools/draw_bay_plan.py` (and take a new picture of the SVG) and `Tools/build_bay.py`. Check with `python Tools/run_checks.py Bay`.

## The village as built

| From the start | The rooftops |
| --- | --- |
| ![The bay from the start](Images/village-grey-start.jpg) | ![Off the second robot: the last hook straight ahead, the chimney to the left, the yellow house behind](Images/village-grey-rooftops.jpg) |
| **Beach and wharf** | **Bridge and island** |
| ![The wharf, fish flakes and big red store](Images/village-grey-beach.jpg) | ![The rope bridge and the lighthouse](Images/village-grey-island.jpg) |

- **Lanes:** start to the end of the wharf in 15 s, without a jump. The upper lane goes to the hayfield, and a branch to the point and the ruin.
- **Road hooks:** five in a row from the start down to the village.
- **Roof road:** beach, two steps up the big red store, teal shed, orange, blue, plum shed, long teal roof, red roof. All jumps and ledges, no tongue needed.
- **Mind the Washing:** driven in 4 to 5 s, with a squeezebox on the yellow roof. Red roof, hook, robot, robot, hook, yellow roof. It works letting go of both hooks at 20, 40 or 60 degrees, with the last shot from 0 to 20 ticks (a third of a second) late. At 30 ticks he no longer gets over. Then the pink side of the chimney is ahead of him on the left: shoot it, climb up, and take the hook from its top.
- **A miss** at the last hook lands on the orange roof. Two hops west is the plum shed, from where the first robot is in reach: 5.4 s from the orange roof to the second robot. From the lane up to the red roof takes 8 s.
- **Island:** over the bridge, or rock to rock from the wharf. The tower stands on its east edge, so that the swings are over the sea.
- **Goals 3, 4 and 5** are a coloured disc and a sign, nothing more.
- Plain blocks, except the two root cellars. The house models were left out: plain roofs are easier to run on.

### The first playtest, 25 December 2026

From the developer's recording, two tries at the chain. Hook 1 and both robots went well. Then he flew past the chimney without a look, aimed at the last hook, came up short, and landed on the orange roof both times. The chimney's pink side faced away from him.

| Seen | Change |
| --- | --- |
| The line he saw was robot 2 to hook 2, but it was out of reach | Hook 2 now hangs 7 m straight on from robot 2, 7 m higher. From a plain bounce it is 7.9 m from his mouth at first, then 6.3 m. The tongue reaches 8.5 m |
| The chimney was not read | It is no longer needed. It stands left of that line with its pink side turned to him |
| Hook 2 is farther from the yellow house now | The house moved 2 m west and got a porch roof, 4.6 m deep, toward the hook |
| A long walk back | He can start again at robot 1 from the plum shed. That skips hook 1, on purpose |
| The healing jar filled the screen on the red roof | Robots over a deep drop left it where he took off. Here it now falls to the floor under the robot, up to 17 m down |
| Behind the church the camera shows mostly blank wall | Noted, not changed |

### Changed from the plan

| What | Plan | Built | Why |
| --- | --- | --- | --- |
| Whole chain, roof to roof | 52 m, with a chimney kick | 42 m straight, no kick | The playtest above |
| Hook 1 to robot 1 | 12 m | 13 m | Room for the last hook's swing |
| Heights over the lane | Robots 15 and 16, hook 2 at 22 | Robots 15 and 17, hook 2 at 24 | Swing room, and out of reach from the roofs below |
| Yellow house | 12 m high | 14 m, upper walls wet and shiny | Otherwise he shoots his way up from the lane |
| Awning under robot 1 | Easy version | Left out | It would let him start in the middle, from the lane |
| Church tower | Flat top | Steep spire, at the west end | From a flat top he could long jump to the squeezebox |
| Start | 14 m | On a ridge at 18 m | To see over the steps to the beach |
| Bridge hole | | 3.7 m | An easy running jump |

### Doubtful

- From the long teal roof robot 1 is in reach too (7.6 m), and from the blue one only for a perfect shot.
- Skips tried and closed: tongue on the yellow house from four sides, the last two road hooks, a long dive off the church. A player will find others.
- Frame rate at 1920 x 1080, frog standing still: 570 or more on average, slowest 1% 369.

## The lighthouse as built

| A, the stairs | B, the weights | C, the swings |
| --- | --- | --- |
| ![The smashed stairs and the pink end of the next piece](Images/village-light-outside.jpg) | ![On the first weight, the second hangs to the right](Images/village-light-weights.jpg) | ![Swinging to the painter's cradle over the sea](Images/village-light-window.jpg) |
| **D, the gears** | **E, the lamp** | |
| ![Three gears under the open top](Images/village-light-gears.jpg) | ![The lamp lit, its beam going round](Images/village-light-lamp.jpg) | |

| Part | One idea | What he does | A miss | Time |
| --- | --- | --- | --- | --- |
| A, 0 to 11 m, outside | Shoot, then climb | Four steps, the pink end of the broken stair 6 m on, a hop to a metal shelf, a ledge onto the balcony | The grass, or the sea at the last ledge | 7 s |
| B, 11 to 20 m, inside | Kick across | Ride the first weight up, jump to the wall, kick back onto the second one, ride, jump to the window | The floor of that room, 13 s back to the window | 6 to 13 s |
| C, 20 to 26.5 m, outside | Swing round | A hook to the painter's cradle, 3 m higher. A second one to the next balcony, 4 m higher | The sea, one health, back to the window | 5 s |
| D, 26.5 to 35 m, inside | Wait for the turn | A slow gear, one with four arms going the other way, a small quick one, a ledge out beside the lamp | The floor under the gears, 10 s back up | 5 to 7 s |
| E, the top | The reward | The squeezebox lights the lamp and its beam sweeps round (`LampLight.cs`). A green raft takes him down a line to the wharf | | 9 s down |

- **All of it in one go,** with the ride down: 46 s for the driven frog, who never hesitates.
- **Gold pads** at the door, the window, the way in to the gears, and the lamp.
- **Why he cannot skip up the outside:** over a red foot the company has clad the whole tower in its pale, shiny metal, inside and out, with the edges and undersides of the balconies. Shape alone did not hold: under a wooden balcony the driven frog shot its underside, kicked the wall beside it and was over the edge. Everything he can stand on is wood or green.
- **It is white, not striped,** for that reason, and the developer chose to keep it so on 25 December: red is only the foot, rails, door frames and cap. Red paint on slippery metal would break the rule for his tongue.
- **Camera,** measured with the real one: 7 to 10 m back nearly everywhere. Close at the first weight (5.0 m), on the first gear (4.4) and the second (4.1), where he looks across the room with the wall behind him. It never clips. Headroom is 6 m at the window and more elsewhere.
- **The raft** waits for him and goes back up. It is 43 m in 8 s, faster than 6 m/s in the middle; he stays on, and keeps his speed if he jumps off.

### Changed from the plan

- The rooms are 16 m wide at the weights and 15 m at the gears. The tower is 45 m to its tip, 5 m more, for a lamp room he can stand in with the camera behind him.
- The painter's hook does not move. Two hooks with a hanging cradle between them do the same job.
- The rescue line is a raft, not a hook: a moving platform waits for its rider, a hook does not.
- The rocks from the wharf lead to the island's north side now.

### Doubtful

- Is the gear room harder than the swings? For a driven frog it is not; a person has to read three turning things.
- The kick wall in B has only a coin to mark it.
- When he has ridden down, the raft goes up empty. If he jumps on as it leaves he rides it up again. That needs a finished climb first, so it is left in.

## The plan

Sizes come from the [cheat sheet](LevelCheatSheet.md). Where something below differs from what is described above, the part above is right.

![The plan from above, the rooftop chain from the side, and the lighthouse cut open](Images/village-map.jpg)

Redraw it with `python Tools/draw_village_map.py`. It still shows the plan, with the old chain and chimney.

## Decided by the developer

- **Open from the start.** The player picks a goal by its title, as in Mario 64, but the title is only a hint to where it is. He can go anywhere and find another one.
- **Five squeezeboxes.**
- **Landmark:** the white lighthouse with red trim (striped in the first plan), on its own small rocky island with a rope bridge or something like it. Several challenges up the tower, both outside and inside.
- **Beach and wharf** are in it: they matter to a small community.
- **Modeled on Open Hall,** Bonavista Bay, but with colorful houses.
- **Big moment:** a long tongue chain across the rooftops.
- **The company is hardly there yet:** a cheerful village with a few lost robots.
- **Variety:** sliding, flying, jumping, dodging, arcade and other mini-games. Some goals may change the level, case by case. For now all five are simply in it.

## The five goals (proposed)

| # | Title | Kind of play | What he does |
| --- | --- | --- | --- |
| 1 | **The Light's Gone Out** | Jumping | Over to the island, then up the lighthouse, outside and inside by turns, to light the lamp |
| 2 | **Mind the Washing** | Tongue chain | From the red house to the far yellow roof without touching the ground: hook, two flying robots, a chimney, hook. About 52 m |
| 3 | **Slippery as a Caplin** | Sliding | A long wet slide from the church down to the beach, where caplin really do roll ashore. Two forks and a jump. Reach the bottom before the gate shuts |
| 4 | **Return to Sender** | Dodging | Lost Stampers stamp the hayfield as if it were mail. Grab four parcels while their rings cross the grass |
| 5 | **Floaters** | Arcade | Painted net floats pop up on the fish flakes by the wharf. Snap enough of them with his tongue before the time is up |

Goal 1 could be the one that changes the level: the lamp stays lit and its beam sweeps the bay. **Flying** is not in here because he cannot fly yet; it needs its own test first.

## Shape

From the real bay ([satellite](https://www.google.com/maps/@48.5470,-53.4840,900m/data=!3m1!1e3), [street view](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=48.5487,-53.4848&heading=190)) and a photo the developer sent. The village is squeezed to about 150 x 125 m with the island. Real places guide the look; fun decides the layout.

| Real | In the level |
| --- | --- |
| The road comes over a hill from the east | **The start.** He sees the whole bay at once: beach, roofs, wharf, lighthouse island |
| Curved pebble beach | Safe, open, the end of the slide. A pink-grey strip under red rock |
| Wharf at the end of the shore road | Boats, fish stage, floats game, landing of the rescue line. A new, smaller wharf, not the first level |
| Rocky fingers on the point | Where the rope bridge leaves from |
| White church with a bell tower, set apart | Highest building. Top of the slide |
| Big dark-red stores right on the shore | One big red store, three floors: a way from the beach to the roofs |
| Grey sheds with bare rafters | One ruin to climb through on the point |
| Red rock pushing through the grass, big boulders | Steps and lookouts |
| Poles and wires along the road | Hooks to swing from, all the way from the start |
| Round hill of spruce and red rock | The back edge of the level |

- Four steps up: shore 0 m, then 4, 9 and 14 m. Two lanes climb through them, so nobody is stuck.
- **Two layers:** lanes are safe and slow, roofs are fast.
- **Falling costs little** in the village. Sea is only round the wharf, the bridge and the island.
- Each goal starts at a place, not a menu.
- **House colors:** red, yellow, teal, blue, orange, plum. The church stays white and the ruin grey, so the colors sing.

## The lighthouse

About 40 m to the top, taller than anything else. Its red rocks and sunkers (rocks just under the surface) are why it stands there.

**Getting over:** the rope bridge from the point, about 16 m, sagging, with a hole to jump. Or the hard way: a long jump from the wharf's end, or rock to rock.

| Part | Where | What he does | A miss |
| --- | --- | --- | --- |
| A, 0 to 11 m | Outside | The stairs are smashed. Tongue pull, then ledges to a door | The rocks |
| B, 11 to 21 m | Inside | The clock weights that drive the lamp go up and down. Ride one, kick off the wall, catch the next | The floor inside, with a way back up |
| C, 21 to 27 m | Outside | Out a window. Swing round the tower on the painter's hook, over the sea | A lower balcony, or the sea |
| D, 27 to 33 m | Inside | Hop the big gears that turn the lamp | A floor under the gears |
| E, 33 to 40 m | Top | Light the lamp, wake the squeezebox, ride the rescue line down to the wharf | |

A checkpoint at each door and window. Inside must be about 16 m wide, because the camera stands 10 m back. **Our lighthouse model is too small for that** (14 m wide with its base, lamp at 22 m) and is solid, so it needs a bigger, hollow version later. The greybox uses plain shapes.

## The rooftop chain

Distances as built, after the playtest.

| From | To | Distance | If he misses |
| --- | --- | --- | --- |
| Red roof edge | Hook 1, 7 m up | 5 m | The lane |
| Hook 1 | Robot 1 | 13 m, then a shot of up to 8.5 m | The lane |
| Robot 1 | Robot 2, 1.5 m up | 7 m | A roof or the lane |
| Robot 2 | Hook 2, 7 m up | 7.2 m | The chimney ahead on the left, or the orange roof |
| Hook 2 | Porch of the yellow house | 13 m to its middle | The lane |

Each hook and robot gives him his one air shot back, so the chain never runs dry if he keeps hitting.

## What we have and what is new

- **Ready:** the three saltbox houses (new colors are free), both root cellars, hooks and hangers, Clocker, Lookout, Stamper, slides, coins, squeezebox.
- **New, simple:** a countdown and gate (goals 3 and 5), pop-up floats, parcels to collect, fish flakes and fences, the rope bridge and the rescue line.
- **New buildings later:** church, big red store, fish stage, ruin, hollow lighthouse.

## Open

- Does he stay in the village after waking a squeezebox, or go back to pick a title?
- Titles and the village's name.
- Who lives here? Orca Girl could, or a new animal.
