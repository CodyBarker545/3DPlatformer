# Level research: how players move

How the player travels through 16 levels from other games, and what that means for ours. [LevelDesign](LevelDesign.md) holds our recipe and says what these levels look like.

Researched 22 December 2026. **Nothing here was played or watched as video.** Start with [Movement patterns for us](#movement-patterns-for-us) and [What this changes](#what-this-changes-in-our-plans).

## How to read it

**Facts are marked by where they came from:**

- **Seen:** looked at in [noclip](https://noclip.website/), from a camera placed on or near the route.
- **Read:** from the linked page. Most were read as summaries, not word for word.
- **Guess:** our reading of the two. Test before relying on it.

**Sizes are in heroes (h).** One hero is that game's hero standing up. Multiply by 1.5 for frog metres.

| Game | Units per hero | How sure |
| --- | --- | --- |
| Mario 64 | 160 | Read: the default hit height in the [decompiled code](https://github.com/n64decomp/sm64/blob/master/src/game/mario.c) |
| Mario 64 DS in noclip | 240 | Worked out: noclip draws it about 1.5 times larger, from matching the start, cannon and summit to the [original coordinates](https://github.com/n64decomp/sm64/blob/master/levels/bob/script.c). Good to about 5% |
| Sunshine | 160 | Estimate. Its [run and jump values](https://github.com/doldecomp/sms/blob/main/src/Player/MarioInit.cpp) are close to Mario 64's |
| Banjo-Kazooie | 130 | Estimate, could be 25% off. Based on [run speed](https://gitlab.com/banjo.decomp/banjo-kazooie/-/blob/master/src/core2/bs/walk.c) and jump height |
| Galaxy | 160 | Rough guess. Use its numbers only to compare |

**The frog is close to Mario.** Mario runs about 6 h a second and the frog 6.7. Mario's standing jump is about 1.4 h, the same as the frog's. Mario also has higher jumps (up to about 3.7 h); the frog has the tongue instead. (Speeds and jumps are worked out at 30 frames a second and 4 units of gravity, which we remember rather than looked up.) So Mario distances carry over well.

**Accuracy.** Distances come from a measured grid drawn over the noclip view. Route lengths are traced by hand from above and are good to about 20%. Running time means running without stopping; real play takes longer. Cycle times of moving parts were not measured.

## At a glance

| Level | Footprint | Climb | Main route | Straight line | Running time, their hero | As frog metres |
| --- | --- | --- | --- | --- | --- | --- |
| Whomp's Fortress | 45 × 60 h | 21 h | 157 h | 39 h | 26 s | 236 m, climbing 31 m |
| Bob-omb Battlefield | 110 × 110 h | 26 h | 300 h | 102 h | 50 s | 450 m, climbing 40 m |
| Tall, Tall Mountain | 50 × 55 h | 43 h | 300 h | 36 h | 50 s | 450 m, climbing 65 m |
| Tiny-Huge Island (huge) | 80 × 80 h | about 42 h | 300 h | 73 h | 50 s | 450 m, climbing 63 m |
| Ricco Harbor, mission 1 | 170 h end to end | 6 h | 225 h | 168 h | 37 s | 340 m |
| Bianco Hills to the windmill | 240 h end to end | not measured | 420 h | 242 h | 71 s | 640 m |
| Pinna Park, gate to wheel | not measured | 26 h at the wheel | 135 h | 104 h | 22 s | 200 m |
| Hillside Cave secret | one line | 11 h | 124 h | 124 h | 21 s | 186 m |
| Castle grounds, start to door | not measured | small | 32 h | 31 h | 5 s | 48 m |

**Main finding:** the mountain levels fold a long path into a small space. Their routes are 3 to 8 times the straight line from start to top.

# The harbour levels

## Ricco Harbor (Sunshine)

The most useful level for our wharf. [Our sketch](Images/route-ricco-harbor.svg), drawn for the first mission.

![Route sketch of Ricco Harbor](Images/route-ricco-harbor.svg)

| # | Step | What it asks | What pulls you on |
| --- | --- | --- | --- |
| 1 | Cross the quay, 20 h | Run | Seen: a sloping gangway straight ahead, with a big arrow sign beside it |
| 2 | Up the gangway, about 10 h long and 3 h up | Run | Seen: the ship's fences and red funnel |
| 3 | Along the deck | Jump on and climb a wire fence | Seen: the deck is a shallow trench full of fences, so nets are met over solid floor |
| 4 | Off the right side to a green pad, about 20 h from the ship | Read: ride a platform carried by a crane | Seen: a large arrow painted on the pad |
| 5 | Through a cage of nets, 19 × 22 h and 9 h tall | Climb, find the way, flip gates | Seen: the next orange arrow pad shows through the mesh |
| 6 | Orange pad, then a wide red platform | Jump, look | Seen: the yellow submarine lies ahead |
| 7 | Raise the submarine and run along it, about 20 h | Read: spray its propeller or a fan, then cross | Seen: a long yellow walkway pointing at the town |
| 8 | Lift and net up to the town wall, about 6 h above the submarine | Ride, climb | Seen: the wall blocks the view of the town, so the top is a small reveal |
| 9 | Across the plaza to the boss, about 55 h | Run | Read: tentacles stick out of a pile of crates |

Route and boss: [Super Mario Wiki](https://www.mariowiki.com/Gooper_Blooper_Breaks_Out), [iMore](https://www.imore.com/super-mario-3d-all-stars-how-get-all-120-shines-super-mario-sunshine/2).

- **Three heights, all visible.** Seen: water at 0, decks and pads at 3 to 5 h, a first set of beams at about 17 h, and more at 27 to 32 h. The gap from pads to beams is about 12 h, or 18 m for the frog. You walk under the later route on your first visit.
- **Widths.** Overhead beams are about 2 h wide. Pads are about 6 h. The quay is 20 h or more.
- **Straight or winding.** A bent line with few forks in mission 1. Step 5 is the only place to get turned around.
- **Shortcuts.** Read: from the ship's funnel, a high jump and hover reaches an overhead beam that runs to the plaza. A triple jump and hover, or a wall jump off the town wall, also skips steps 4 to 8. A repeat visitor skips almost the whole middle.
- **Mission 3 reuses the space upward.** Read: arrows lead over cranes, nets and beams to a caged goal, and a rocket under the cage skips it all. [Super Mario Wiki](https://www.mariowiki.com/The_Caged_Shine_Sprite), iMore as above. Seen: the cage top is about 48 h above the water and shows from the start. New ships and gear replace the net cage.
- **Falls.** You land in water. Read: black goop hurts but can be swum under. Seen: a net on the ship's side runs from below the surface to above the deck, about 6 h tall and 2 h wide. Guess: that is the way back, and it costs the climb plus the swim.
- **Rest and pace.** Easy quay, busy deck, slow cage, calm submarine, then an open run to a fight.
- **Way back to the start.** None seen for a finished mission: you leave when you take the goal.

**Take:** real gear makes the route when each piece points somewhere. Arrows, gangways and long boats do the guiding. Every water section needs a way out that you can see.

## Rusty Bucket Bay (Banjo-Kazooie)

A dirty dock with one big ship in the middle.

1. **Quay.** Seen: a stone quay with crates. Read: you must not linger in the water, because its oil drains air even at the surface. [FAQ](https://www.cheathappens.com/text/banjon64faq.zip.txt)
2. **Gangway.** Seen: one sloping walkway, about 10 h long, 2 h wide and 4 h up, with a line of notes on it. We saw no other from the quay.
3. **Deck.** Seen: about 104 h long. Two funnels, two cranes and a stack of crates break it into rooms.
4. **Up the funnels.** Seen: ladders on the funnels and two walkways between them, the upper one about 18 h above the deck. Read: ladders and bridges lead to a prize on the front funnel. [PC Games](https://www.pcgames.de/Banjo-Kazooie-Spiel-18565/Tipps/Komplettloesung-Jinjo-Mumbo-Puzzleteile-1387798/4/)
5. **Crane.** Read: climb the rope holding a crate, run along the arm and drop off the far side. (same guide)
6. **Inside.** Read: the engine room has moving platforms and turning shafts. (same guide)

- **At the decision points.** The funnels show from everywhere. The notes on the gangway mark the way up.
- **Shape.** A ring of quay and water around the ship. All jobs branch off the deck, so it works like a small hub.
- **Falls.** Off the ship means the water. Seen: a ladder hangs from the quay into it. Guess: you then run back round to the gangway, which could take half a minute or more. That is the level's main tax.
- **Crates are taller than the hero,** about 3 to 5 h. Seen: small ones sit beside big ones as steps.

**Take:** crates three heroes tall already work in a real game, which supports our 10 to 1 scale. Give the boat more than one way back aboard.

# The mountain levels

## Whomp's Fortress (Mario 64 DS)

The best size match for us. [Our sketch](Images/route-whomps-fortress.svg).

![Route sketch of Whomp's Fortress](Images/route-whomps-fortress.svg)

1. **Lawn.** Turn and run to a ramp, 10 h. The tower fills the view.
2. **Ramp.** Up 5 h over 20 h. The path ahead is hidden until the top.
3. **Pushing walls.** A ledge about 3.5 h wide with sky on one side. Three walls push out of it, 6.4 h apart, so one comes up every second at a run. Wait, then go.
4. **Corner.** A turn hides the next danger: a block that slams down.
5. **Stairs back the other way,** past a second slamming block.
6. **Fork.** Down to the pool and cannon, or on past a biting plant.
7. **Falling bridge, then a turning plank.** Look, wait, cross.
8. **West ramp,** with slow heavy enemies.
9. **Top.** The boss on the first visit, a small tower to climb afterwards.

Steps 1 to 5 were seen; the enemies' behavior, forks and later visits were read: [Super Mario Wiki](https://www.mariowiki.com/Whomp%27s_Fortress), [Goomba Stomp](https://goombastomp.com/super-mario-64l-course-2-whomps-fortress/). Spacing is from the [original coordinates](https://github.com/n64decomp/sm64/blob/master/levels/wf/script.c).

- **Pace.** The first real test comes about 5 seconds in, then a new one every 1 to 4 seconds of running.
- **Falls.** Outer edges are fatal. Inner edges drop you to the pool or a lower ledge.
- **Repeat visitor.** Read: an owl in the first tree flies to the top, a hidden warp near the slamming blocks goes up a level, and the cannon helps skilled players.
- **Rest.** The lawn, the corner, and the pool area.

**Take:** one and a half turns around a tower gives 236 frog metres of path on a floor of about 68 × 90 m.

## Bob-omb Battlefield (Mario 64 DS)

[Our sketch](Images/route-bob-omb-battlefield.svg).

![Route sketch of Bob-omb Battlefield](Images/route-bob-omb-battlefield.svg)

1. **Start field.** The mountain and a floating island show at once. The path leads right.
2. **Bridge 1,** about 11 h long and 4 h wide. Falling means a short walk back.
3. **Bend round the gully.** The mountain slides out of view, then returns.
4. **Bridge 2,** about 10 h long and 2.7 h wide. Read: it tips, so keep moving.
5. **North field** to the mountain's foot. Read: cannonballs roll down the path from here on.
6. **Spiral,** wide and turning left the whole way. Dodge to the inside.
7. **Bridge 3,** about 7 h long and only 1.5 h wide, across a notch in the spiral.
8. **Summit** and the boss.

Read: [Super Mario Wiki](https://www.mariowiki.com/Bob-omb_Battlefield), [Goomba Stomp](https://goombastomp.com/super-mario-64-level-bob-omb-battlefield/).

- **Pace.** About 5 seconds to bridge 1, 8 more to bridge 2, 9 more to the mountain. Open ground between is the rest.
- **Falls.** Read: missing bridge 3 costs health and part of the climb. Seen: the turn below would catch you.
- **Shortcuts.** Read: a switch opens a gate from the start to the north field, and holes where the balls come out hide warps up the mountain. The race mission rewards finding them.
- **Repeat visitor.** Skips the two lower bridges by the gate. The reviewer wishes it stayed open for good.

**Take:** the same skill three times, each narrower, with the punishment growing too.

## Tall, Tall Mountain (Mario 64 DS)

1. Start on a wide shelf by a pond. The whole mountain is above you. (seen)
2. Past three walkers to two long-jump gaps. The first miss is safe and the second is fatal. (read)
3. A garden of tall mushrooms, then ledges with rock throwers. (read; mushrooms seen)
4. A path with bombs, a bridge, and a rolling log across a gap. Jog to stay on. (log seen, rest read)
5. A slope of rolling balls, **or** a longer path around it. They rejoin at a long-jump gap. (read)
6. A cloud that blows you off, a grassy field that shortens jumps, then a narrow bridge over the waterfall to the peak. (read)

Read: [Super Mario Wiki](https://www.mariowiki.com/Tall,_Tall_Mountain), [Goomba Stomp](https://goombastomp.com/?p=101678).

- **Widths.** The lower path is nearly 10 h wide, so the drop is scary but rarely the problem.
- **Shortcuts.** Read: a rising wind left of the start skips steps 2 and 3. The cannon near the start must first be unlocked halfway up.
- **Falls.** No checkpoints. The reviewer calls the re-climb long and tedious, and says most later goals repeat it.

**Take:** at 300 h with no checkpoint, a good climb becomes a chore. Gap sizes were not measured.

## Tick Tock Clock (Mario 64 DS)

A shaft about 30 h across. The top goal is 76 h above the start.

1. Start on a broad floor at the bottom. (seen)
2. Pendulums, a conveyor and flipping blocks along the wall. (read; parts seen)
3. A caged goal, a small lift and a pole. (read)
4. **Fork:** pendulums and a side goal to the left, lifts to the right. (read)
5. Rejoin at a large central platform. (read)
6. Ride a clock hand to the last ledge and goal. (read)

Read: [Super Mario Wiki](https://www.mariowiki.com/Tick_Tock_Clock), [Goomba Stomp](https://goombastomp.com/super-mario-64-course-14-tick-tock-clock/).

- **Layers.** Seen: something to stand on roughly every 5 to 6 h of height, with larger floors between clusters.
- **Falls.** A lower floor may catch you. If not, you start again. Read: hearts and extra lives act as the rest stops.
- **Camera.** Read: fine while the route hugs the wall, poor in the middle of the shaft near the top.
- **Repeat visitor.** Read: chooses the speed by when they enter.

**Take:** keep the climb on the walls so the camera can sit in the open middle.

## Tiny-Huge Island (Mario 64 DS)

The same island twice, once 3.3 times larger ([from its coordinates](https://github.com/n64decomp/sm64/blob/master/levels/thi/script.c)). Route for the huge one:

1. Small field with giant enemies. The nearest ledges are too high, so take the doorway. (seen and read)
2. A long beach by a lake, with a big fish in the water. (read)
3. Up to windy platforms. One gust lifts you, others push you off. (read)
4. Bridge, valley, then a hill with rolling balls. (read)
5. **Fork:** left up to the peak, right to a field. (read)

Read: [Super Mario Wiki](https://www.mariowiki.com/Tiny-Huge_Island), [Goomba Stomp](https://goombastomp.com/super-mario-64-course-13-tiny-huge-island/), [a flow essay](https://stiemannkj1.gitlab.io/mario-64s-flowing-level-design).

- **How it shows size.** Seen: the first doorway is about two heroes high in a wall more than ten times his height. Known enemies are bigger than he is.
- **Falls and pace.** Read: one reviewer finds the beach slow, the wind unfair and the path too much of a line. Another likes how secrets found while huge are used again while tiny.
- **Shortcuts.** Read: a cannon reaches higher platforms, and pipes swap sizes partway up.

**Take:** show size with things people know, right at the start. Don't pay for it with long empty walks.

# The open levels

## Bianco Hills (Sunshine)

1. Follow the stream path up a valley, about 90 h. Seen: hills on both sides frame the windmill in the gap.
2. Reach the village wall. **Read: on the first mission the gate is shut.** Go over the wall by roofs and ropes, or walk along it and under the waterwheel. [Super Mario Wiki](https://www.mariowiki.com/Road_to_the_Big_Windmill)
3. Down the white path, past rolling enemies, to a small boss that blocks the windmill bridge. (read)
4. Cross the bridge and spiral up the windmill hill. (seen; read for later missions)

- **At the decision point.** The path runs into a wall while the goal still shows above it. The player has to look sideways.
- **Falls.** The lake lies beside the last stretch. (seen; way back not checked)
- **Repeat visitor.** Read: can skip the boss by bouncing off a water insect.
- **Rest.** The village sits exactly halfway.

**Take:** block the plain path and offer two ways around, one up and one low.

## Pinna Park (Sunshine, Runaway Ferris Wheel)

1. Enter from the beach and take steps down into the park. Seen: the coaster track and the broken wheel both show from here.
2. Cross about 105 h of open plaza between rides.
3. **Fork.** Read: a green ramp to the top, or the machine's back, up nets and flip panels past electric enemies.
4. Top: knock the big one off, and the wheel slows to a ride. (read)

Read: [Super Mario Wiki](https://www.mariowiki.com/The_Runaway_Ferris_Wheel). Seen: the climbing side is a recessed wall about 26 h tall, open on one side for the camera.

- **Falls.** Guess: down to the path at the bottom, so a miss costs the climb so far.
- **Take:** the safe crossing is long and the climb is dense. Beating the climb changes the machine from a danger into a ride.

## Hillside Cave secret (Sunshine)

A straight course over nothing. Seen, in order:

1. Island start with trees.
2. Six slabs stepping up. Read: some slide from side to side.
3. One tall solid block, about 8 h long: a rest.
4. Many small yellow cubes, about 3 h each, at uneven heights.
5. A bridge about 37 h long and 2.6 h wide. Read: four big cubes sweep across it.
6. A square rest pad, 5 h wide.
7. Two spinning star pads, about 7 h across, with a gap of roughly 3 h before them.
8. Goal island.

Read: [Super Mario Wiki](https://www.mariowiki.com/The_Hillside_Cave_Secret).

- **Pace.** Hard, rest, hard, hard, rest, hard. No forks.
- **Falls.** Seen: nothing below. Guess: you restart the course.
- **Take:** the goal is in line from the start, and each section is about 3 to 6 seconds of running.

# The ring and star levels

## Click Clock Wood, summer (Banjo-Kazooie)

1. Enter along a sunken path between banks. Seen: it frames the trunk and opens onto a field.
2. Reach the ring path, about 10 h above the lowest ground, by a root ramp.
3. Walk the ring round the trunk, which is 32 h thick. Areas open outward.
4. Climb by ledges on the trunk to a first broad shelf (about 28 h up), then planks to a second level with a nest and treehouse (about 38 to 42 h).
5. A last perch near 54 h.

Steps 1 to 5 were seen. Read: in summer, leaves form a side route, and the treehouse has gaps to cross. [PC Games](https://www.pcgames.de/Banjo-Kazooie-Spiel-18565/Tipps/Komplettloesung-Jinjo-Mumbo-Puzzleteile-1387798/5/)

- **Falls.** Read: falling makes you redo the climb, which some fans dislike. [GMTK](https://gmtk.substack.com/p/the-world-design-of-banjo-kazooie)
- **Loop.** The ring always brings you back to where you started.
- **Repeat visitor.** Read: comes back in other seasons to the same climb.
- **Take:** a ring is hard to get lost on. The trunk hides the next area until you round it.

## Mad Monster Mansion (Banjo-Kazooie)

1. Enter a small walled yard. Seen: the lit house stands straight ahead, about 20 h away.
2. Choose: around the house, or through gaps to a hedge maze, church, well or swamp. Each is about 40 h from the middle.
3. Climb the house. Read: gutters lead to the roof, and the chimney drops you inside.
4. Break lit windows to enter rooms. (read)

Read: [PC Games](https://www.pcgames.de/Banjo-Kazooie-Spiel-18565/Tipps/Komplettloesung-Jinjo-Mumbo-Puzzleteile-1387798/4/), [FAQ](https://www.cheathappens.com/text/banjon64faq.zip.txt).

- **Shape.** A hub and spokes, about 100 × 75 h. You cross the middle between jobs.
- **Falls.** Seen: solid ground under the house, so a fall costs only the climb.
- **Take:** light marks a way in. Warm windows would do the same job on our shed.

## Good Egg Galaxy and Gusty Garden Galaxy (Galaxy)

**Good Egg:** home disc, rolling-boulder planet, bean, bitten apple, a climb, then the boss. Launch stars and vines link them, and some planets ask for a small job before the link appears. Read: [Super Mario Wiki](https://www.mariowiki.com/Good_Egg_Galaxy). Seen: the home disc is about 24 h wide, with its launcher on the highest point.

**Gusty Garden:**

1. Start on a flower island about 22 h wide. Seen: the next island sits straight ahead, about 45 h off.
2. Read: grab a floating seed and glide there on the wind. A second glide follows.
3. Read: bean planets that wind can't reach, so beat a plant and climb the vine it leaves.
4. Read: one tougher plant opens a launch star to a cube, where you chase a rabbit.

Read: [Super Mario Wiki](https://www.mariowiki.com/Bunnies_in_the_Wind).

- **Pace.** Action on each island, then a few seconds of flight with nothing to do but look at the next one.
- **Falls.** Not confirmed for these missions, apart from a fatal black hole in Good Egg.
- **Take:** travel itself can be the rest, if it shows you what is next. A hook swing could do this for us.

# The changing level

## Wet-Dry World (Mario 64 DS)

1. Start low among stone blocks. Seen: most platforms hang far overhead.
2. Touch a tap. The water rises to its height and floating platforms rise with it. (read)
3. Climb or swim to the next layer, or be tossed up by an enemy. (read)
4. Cage lift, or blocks and planks, to the top layer. (seen; use read)
5. Gap, planks and a spinning platform to the high goal. (read)
6. A flooded tunnel leads to a second area, a small town. (read)

Read: [Super Mario Wiki](https://www.mariowiki.com/Wet-Dry_World), [Goomba Stomp](https://goombastomp.com/super-mario-64-course-11-wet-dry-world/).

- **Tap heights.** The upper four sit 4.8 h apart, or 7.2 frog metres, from the [original coordinates](https://github.com/n64decomp/sm64/blob/master/levels/wdw/script.c).
- **Falls.** Water makes low falls soft, and less so when drained. (guess)
- **Repeat visitor.** Read: picks the water level by how high they jump into the painting, and can long-jump past the arrow lifts.
- **Take:** one change makes the same ground a new route. For a wharf, that is the tide.

# The hubs

## Delfino Plaza (Sunshine)

[Our sketch](Images/route-delfino-plaza.svg).

![Route sketch of Delfino Plaza](Images/route-delfino-plaza.svg)

1. Return to the middle, by the big statue. (guess for the exact spot)
2. Look around. Seen: from the statue, the volcano stands behind it, with palms and streets to each side.
3. Pick a landmark and run. Statue to the gate is about 78 h (13 s for Mario), and to the lighthouse about 97 h (16 s).
4. Enter by portal, cannon, pipe or by looking up at the sun. (read)
5. The level puts you back in the plaza. (read)

Read: [Super Mario Wiki](https://www.mariowiki.com/Delfino_Plaza).

- **Size.** The town is about 105 × 105 h.
- **Layers.** Sewers, streets and canal, then roofs. Read: one entrance is on a roof, and later tools open walls and high places.
- **Falls.** Streets or shallow canals, so nothing is lost.
- **Repeat visitor.** Straight across the middle or over the roofs. (guess)

## Peach's Castle grounds (Mario 64 DS)

1. Start on a path facing the castle. Seen: the door is 32 h ahead, 5 seconds at a run.
2. Over a stone bridge and in.
3. Or wander: trees, a hill, a moat, a lake, and a path round the side.

Read: [Super Mario Wiki](https://www.mariowiki.com/Castle_Grounds), [Source Gaming](https://sourcegaming.info/2017/06/21/15864/).

- **Falls.** Into the moat, where you swim out. That practice is safe is the point.
- **Changes later.** Read: draining the moat opens a new entrance, and a cannon to the roof is the last reward.
- **Take:** the way on is short and obvious. Everything else is a playground that never blocks it.

# Movement patterns for us

Numbers are changed to frog metres and seconds at 10 m/s. All are starting points for greybox.

| # | Pattern | Our numbers | From |
| --- | --- | --- | --- |
| 1 | **Fold the path.** Wrap a long route around a small space | Route 3 to 4 times the straight line. For an 80 × 80 m level: 160 to 250 m of path, 16 to 25 s without stopping | Whomp's, Bob-omb |
| 2 | **Climb steadily** | About 1 m up for every 7 to 11 m travelled | Whomp's, Bob-omb, Tall Mountain |
| 3 | **Show it, hide it, show it again.** The goal leaves view at a bend and returns closer | Goal back in view at every rest place | Bob-omb, Bianco, Whomp's |
| 4 | **Same crossing, narrower** | 6 m wide, then 4 m, then 2.2 m. Raise the cost of a miss with it | Bob-omb |
| 5 | **Beat of moving things** | One every 8 to 10 m on a path 5 m wide, three in a row, each with a place to wait | Whomp's |
| 6 | **Test, then rest** | 3 to 6 s of running per test. A flat, safe place at least 7 m wide after one or two | Hillside, Whomp's |
| 7 | **Heights that link or lock** | The frog reaches about 11.9 m up (2.1 jump + 1.3 mouth + 8.5 tongue). Under 8 m apart links two layers; over 12 m keeps them apart. Kicks and high ground add to it | Ricco's stacked layers |
| 8 | **Gear points the way** | Planks, boats, booms and coils aim at the next stop. A line of small pickups on each ramp | Ricco, Rusty Bucket |
| 9 | **Short falls, visible way back** | Back to the failed spot in 10 s or less. In water, a way out in view within 5 s | Praise and complaints: Ricco, Tall Mountain, Click Clock |
| 10 | **Earn a permanent shortcut** | After the first star, start to final climb in 10 s or less | Bob-omb's gate, Tall Mountain's missing one |
| 11 | **Split and rejoin** | Two ways, one visible join. Safe and longer, or hard and quick | Tick Tock, Tall Mountain, Pinna |
| 12 | **Block the plain road** | Goal visible over a barrier, one way over it and one around | Bianco |
| 13 | **Change one thing** | A new water level about 7 m from the last | Wet-Dry |
| 14 | **Hub distances** | First door 5 s from arrival. Any door 10 s or less, 15 s at most | Castle, Delfino |

Patterns 9 and 10 set our own limits. The games show the problem but not those numbers.

# What this changes in our plans

## How far the camera stands

Distance alone misleads, because a wide view makes the hero smaller. Compare the share of the screen's height he fills: `height / (2 * distance * tan(view angle / 2))`.

| Game and camera | Distance | Hero heights away | View angle | Share of the screen |
| --- | --- | --- | --- | --- |
| Super Mario 64, close | 800 units | 5 | 45° | 24% |
| Super Mario 64, open levels | 1,000 | 6.3 | 45° | 19% |
| Super Mario 64, zoomed out | 1,200 | 7.5 | 45° | 16% |
| Super Mario 64, Mario camera zoomed out | 1,400 | 8.8 | 45° | 14% |
| Ours at first | 5 m | 3.3 | 70° | 21% |
| Ours before | 7 m | 4.7 | 70° | 15% |
| **Ours** | **10 m** | **6.7** | **70°** | **11%** |

Read from the fan-decoded source on 24 December 2026: distances and angle in [camera.c](https://github.com/n64decomp/sm64/blob/master/src/game/camera.c), and Mario's 160-unit collision height in [mario.c](https://github.com/n64decomp/sm64/blob/master/src/game/mario.c). The shares are our arithmetic for a hero in the middle of the screen. Banjo-Kazooie's view angle is 40° ([viewport.c](https://github.com/n64decomp/banjo-kazooie/blob/master/src/core1/viewport.c)) and Super Mario Galaxy's default is 45° ([Luma's Workshop](https://lumasworkshop.com/wiki/Cameras)), both narrower than ours. No trustworthy distance was found for Sunshine, Odyssey, Spyro or A Hat in Time.

## Our level recipe

| Recipe line | Verdict |
| --- | --- |
| 80 × 80 m, 30 to 40 m tall | **Keep.** Whomp's is about 68 × 90 m and climbs 31 m |
| "Something to do every few seconds" | **Make it exact:** a new thing every 3 to 6 s of running, and a rest after one or two |
| A loose loop with a quick way down | **Keep, but it is our own idea.** Most of these levels end at the goal and never walk you back. It needs its own playtest |
| Path length | **Add:** 160 to 250 m, or three to four times the straight line |
| Three layers | **Add:** spacing. Under 8 m links, over 12 m locks |
| Falls land on a lower layer | **Keep, and add a limit:** 10 s or less to get back. Whomp's breaks this rule and gets away with it because the climb is short |
| Four to six stars on the same ground | **Add:** each needs a new way through, or a shortcut past the old one. Repeating the whole climb is the main complaint |
| Landmark visible most of the time | **Loosen:** hiding it at a bend is good if every rest place shows it |

Several older numbers in the design guide were still built on the 12 m tongue. They have been corrected there.

## The tutorial course

[TutorialLevel](TutorialLevel.md) is a teaching line, so it need not fold or loop. It already does pattern 3 (tower in view) and pattern 6 (one idea at a time). Nothing in it was changed. Suggestions, cheapest first:

1. **Shorten the three waits over 12 s** (12.5, 14.5 and 15.2 s). These are the longest empty moments, and they come right after a mistake.
2. **Try beat 6 as a narrowing series.** All five easy pads are 1.5 m. Pads of 3, 2.2 and 1.5 m would raise one skill at a time.
3. **Check rest and view at each checkpoint.** Each pad should be a wide place that faces the next task and the tower.
4. **Consider catch floors later in the course.** Beats 6 to 10 are mostly over the void. Each has a checkpoint, so this matters less than in a real level.

# Proposed wharf route

**Now built in greybox, with changes: see [WharfLevel](WharfLevel.md).** It tests [the little stuff is the level](ArtDirection.md#the-little-stuff-is-the-level) at 10 to 1. The ideas are borrowed, the layout is ours.

![Proposed wharf route](Images/route-wharf-proposed.svg)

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
7. **Boat motion.** Ledge grabs don't hold on moving platforms, so either the boat rocks without moving its collision, or nothing on it needs a grab.

# Limits of this research

- **Looked at from near player height, with a grid:** Ricco Harbor most closely, then Rusty Bucket Bay, Whomp's Fortress, Bob-omb Battlefield and Delfino Plaza.
- **A few route views each:** Tall Mountain, Bianco Hills, Pinna Park, Wet-Dry World, Tiny-Huge Island, Click Clock Wood, castle grounds.
- **Mostly overall views plus reading:** Tick Tock Clock, Hillside Cave, Mad Monster Mansion (very dark), Good Egg and Gusty Garden.
- **Overhead view only:** Rainbow Ride, so it has no section.
- **Not viewed:** Noki Bay and Gelato Beach.
- **Not measured anywhere:** cycle and wait times, most jump gaps, and how long real players take. Watching play footage would fill this.
- **One source or a weak one:** Rusty Bucket Bay, Click Clock Wood and Mad Monster Mansion. Better guides refused our tools.
