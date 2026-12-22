# Level design guide

**How players move through these levels,** with measured distances, patterns and a proposed wharf route: [LevelResearch](LevelResearch.md).

How to turn our mechanics into 3D levels. **Studied** sections come from the levels and articles listed at the end. **Ours** sections are proposals to test in greybox.

## What good levels share (studied)

Levels viewed in noclip on 21 December 2026, from their opening views and from above or outside. The opening view may not be the game's start point. The table holds what was seen and our idea from it; article facts are listed below it.

| Level | What it does | What we take |
| --- | --- | --- |
| **Bob-omb Battlefield** (Mario 64 DS) | Roughly square. You start in one corner and the mountain fills the opposite one. A path winds between them, past a gully, bridges and side fields. From the start you can see the mountain, the next bridge and a floating island. | Put the start and the main goal at opposite ends. Show places the player can't reach yet. |
| **Whomp's Fortress** (Mario 64 DS) | A tower on a small floating base. Ramps and ledges wrap around it to the top, so the level is tall rather than wide. | A small footprint is enough when the climb wraps around. This suits the tongue best. |
| **Bianco Hills** (Sunshine) | A walled village, then a white path and bridge to a windmill on its own hill. Water and hills form the edges, and posts give small high places to stand. | One landmark, natural borders, and high points above the path. On the first mission the village gate is shut, so the path forks over or around the wall. |
| **Tick Tock Clock** (Mario 64 DS) | One tall narrow shaft. Small floors, grids and gears are stacked up the walls, with long coloured poles running beside them. | A shaft reads well when each floor has its own shape. Good for wall chains. |
| **Tall, Tall Mountain** (Mario 64 DS) | A cone-shaped mountain with ledges and bridges wound around it and a waterfall down one face. The peak shows from the bottom. | Wrap the path around the landmark. One vertical stripe helps players keep their bearings. |
| **Pinna Park** (Sunshine, Runaway Ferris Wheel) | A compact island park. A coaster track loops over everything, with paved ground, a central pool and separate attractions below. | One tall, thin structure can tie a fairground together and be seen from anywhere. |
| **Hillside Cave secret** (Sunshine) | A nearly straight line of small pieces over empty space: stepped blocks, a patch of tiny tiles, a narrow bridge with cubes, then star-shaped pads. | A challenge course needs nothing but shapes, each section unlike the last. |
| **Good Egg Galaxy** (Galaxy) | A disc-shaped home island with small, separate bodies around it, joined by drawn paths. The others are visible from home. | Small separate spaces can each hold one idea, if the next one is in sight. |
| **Click Clock Wood, Summer** (Banjo-Kazooie) | A giant trunk in the middle, a ring path around its foot and areas off the ring with different ground: yellow field, grey rock, leaves, a house. | A solid center gives bearings and blocks shots across the level. Color the ground by area. |
| **Mad Monster Mansion** (Banjo-Kazooie) | A mansion in the middle with separate areas around it: a hedge maze, a church and garden plots. The lit windows stand out from the dark. | A center with distinct areas around it. In a dark style, light shows the way. |

Lessons from the articles:

- **Stars teach the space.** In Bob-omb Battlefield, a climb, a race and scattered coins send the player over the same ground in different ways. [Goomba Stomp](https://goombastomp.com/super-mario-64-level-bob-omb-battlefield/)
- **Raise one skill at a time.** Its three bridges get narrower toward the top. (same article)
- **Compact levels replay well.** Whomp's Fortress is one mountain climbed again and again. [Goomba Stomp](https://goombastomp.com/super-mario-64l-course-2-whomps-fortress/)
- **A secret needs a clue.** The same review calls two of its stars unfair because nothing hints at them.
- **Teach, develop, twist, master.** Nintendo's Koichi Hayashida describes building levels in these four steps. [Nintendo Life](https://www.nintendolife.com/news/2012/04/super_mario_3d_land_director_shares_level_design_inspirations)
- **Dense beats big.** One critic prefers New Donk City because it fits more kinds of challenge into less space, built around the main moves. [Game Developer](https://www.gamedeveloper.com/design/the-level-design-of-super-mario-odyssey-s-best-stage)

From articles about the newer six:

- **Tick Tock Clock:** the clock's minute hand when you enter sets the speed of the moving parts, including stopped. The route splits halfway and rejoins. The same review faults the camera on the small upper pieces and the long retries. [Goomba Stomp](https://goombastomp.com/super-mario-64-course-14-tick-tock-clock/)
- **Tall, Tall Mountain:** of two early long-jump gaps, a miss on the first drops you to the ground and a miss on the second costs a life. An upward wind gives a shortcut back up. [Super Mario Wiki](https://www.mariowiki.com/Tall,_Tall_Mountain)
- **Pinna Park:** five rides, and several episodes are each built on one of them, such as climbing a runaway Ferris wheel. [Super Mario Wiki](https://www.mariowiki.com/Pinna_Park)
- **Hillside Cave:** the water pack is taken away, leaving only jumps over sliding platforms, a bridge with spinning cubes and spinning star pads. [Super Mario Wiki](https://www.mariowiki.com/The_Hillside_Cave_Secret)
- **Good Egg Galaxy:** each mission leaves the same home planet by a different launcher. [Super Mario Wiki](https://www.mariowiki.com/Good_Egg_Galaxy)
- **Click Clock Wood:** the season depends on the hub switch used to enter, and some actions pay off in a later season. It took about twice as long to make as other levels, and some players find the repeated climb tiring. [GMTK](https://gmtk.substack.com/p/the-world-design-of-banjo-kazooie)

## Our level recipe (ours)

1. **One landmark** in the far corner or the center, visible from the start and most of the level. Reaching it is the first star.
2. **A loose loop, not a line.** The main path climbs to the landmark, and a quick way down returns to the start.
3. **Three to five areas**, each with its own shape, job and challenge.
4. **Three layers:**
   - **Ground:** safe, wide, easy to walk. Beginners and lost players live here.
   - **Middle:** the main path, with jumps, enemies and simple tongue shots.
   - **High:** small targets, long chains and shortcuts for skilled players.
5. **Falls usually land on a lower layer,** not in a void. Falling out costs a hit, so save the void for star challenges with a checkpoint just before them.
6. **Four to six stars**, using at least one fight, one secret and one platforming challenge. Each uses the space differently.

**Starting size:** about 80 × 80 m and 30–40 m tall. The current playground's 64 × 68 m is a close comparison. At 10 m/s the frog crosses 80 m in about 8 seconds, so keep something to do every few seconds. Grow it only if playtests feel cramped.

## Designing for the tongue (ours)

The tongue reaches 7 m in any direction (decided 22 December 2026), which changes the usual rules.

- **It can skip things.** Any attachable wall within 7 m is a path. Check every spot a player can stand or kick from. Where a shortcut would ruin a challenge, use distance, a blocker or a slick wall.
- **One shot per time in the air makes walls valuable.** Place them in pairs: one to kick from, the next to shoot at.
- **The next target must be findable during the kick.** The kick rises for about half a second. Put the next target near the direction the player is already facing for beginners. Ask for bigger turns later, up to a full turn.
- **Frame targets.** Put a small target against a plain, contrasting background. Never put two similar targets side by side unless both are correct.
- **Give the camera room.** Leave open space behind the player in turning sections. Tight shafts need camera tests.
- **Place rescue points on purpose.** Easy sections have a wall below the path to catch a missed jump. Hard ones have one or two.

### Distances to build with

Measured by driving the real player in Godot on 21 December 2026. Press F1 in the game to see these numbers update as you [change values](Movement.md#tuning-menu). Recheck if any value changes.

| Move | Limit | Comfortable |
| --- | --- | --- |
| Jump height | 2.1 m | 1.5 m |
| Running jump, same height | 7.9 m; 10 m with an air dash | 5 m |
| Long jump, same height | 10.4 m; a dash adds nothing | 8 m |
| Wall kick | 3.4 m up; 9.6 m far, or 12 m with an air dash | 8 m |
| Tongue shot | 7 m | 5–6 m |
| Next wall in a chain | About 12 m wall to wall, firing 0.5 s after the kick (worked out from the 8 m figure, not measured) | 8–9 m |
| Time to kick after a pull | 0.24 s | Test a longer time with new players |
| Jump from a rising lift | 3.68 m up at 3 m/s; 5.57 m at 6 m/s (2.17 m standing) | About 3 m at 3 m/s |

On `ShuttlePlatform`, also measured with the real player: the frog stays on at up to 6 m/s, sideways or up, and a jump keeps the platform's velocity. Wall kicks work off walls sliding past, rising or approaching at 3 m/s; the kick is always 12.5 m/s up and 9 m/s out and does not take the wall's speed. He **loses contact** with a wall moving away at 3 m/s, so never require that. With one pull each, he landed on a platform crossing in front and missed one moving away, so never require the second.

### How long the tongue should be

The tongue is added to a jump or kick, so judge the whole move. A gap only needs the tongue when it is wider than a kick plus dash (12.0 m). It is fair when a player who takes half a second to turn and aim can still reach.

| Tongue | Kick, then farthest wall at 0.5 s | Room between "needs the tongue" and "can't reach" | Jump, then farthest wall at 0.5 s |
| --- | --- | --- | --- |
| 8 m | 13.1 m | 1 m | 13.4 m |
| 10 m | 15.1 m | 3 m | 15.4 m |
| 12 m (old) | 17.1 m | 5 m | 17.4 m |

These are level shots. A target higher or lower than the mouth is a little closer. At 10 m the Tongue Gauntlet needs changes at slalom wall 2, the hidden lip and shaft panel 1. At 8 m most of it does.

**Decided:** 7 m. At that length the tongue barely out-reaches a kick plus dash on the level, so use it for height, for turning corners, for moving targets and for enemies, not to make wide gaps possible.

### Teaching the chain across a level

| Step | Section |
| --- | --- |
| Teach | One big target above solid ground |
| Develop | Two walls facing the same way, with a ledge below |
| Twist | A moving target, a slick wall or an enemy to bounce from |
| Master | A star: four or five small targets over a drop, checkpoint first |

## Building from everyday objects (ours)

For the [little stuff is the level](ArtDirection.md#the-little-stuff-is-the-level) direction. The frog stands 1.5 m in the game. **Proposed scale: 10 to 1,** which makes him about 15 cm tall in the real world. Real sizes below are rough estimates, and nothing here is tested.

| Object | Real size | In the game | Use |
| --- | --- | --- | --- |
| Coil of rope | 20 cm high | 2 m | First step up; just inside a full jump |
| Fish box | 80 × 45 × 30 cm | 8 × 4.5 × 3 m | Main platform. Too tall to jump, so stagger stacks, lean a plank or use the tongue |
| Lobster pot | 90 × 50 × 40 cm | 9 × 5 × 4 m | Climbing stack, with a hollow inside for a secret |
| Bucket or rubber boot | 35 cm high | 3.5 m | Shows his size; something to climb into |
| Buoy | 30 cm across | 3 m | Swing hook when hung, bobbing step when afloat |
| Oar or plank | 2.5 m long | 25 m | Narrow bridge or ramp |
| Hammer or gaff | 35 cm or more | 3.5 m or more | Small bridge, ledge or handle to grab |
| Small boat | 5 m long | 50 m | An area of its own, rocking gently |

What follows from that scale:

- **A small corner is a whole level.** The 80 × 80 m starting size is only 8 × 8 m of real wharf: one boat, one stack of pots and one shed door.
- **Most objects are taller than his 2.1 m jump.** Climbing needs steps of about 1.5 m, wall kicks or the tongue. A smaller scale, such as 6 to 1, puts more box tops within a jump.
- **Clutter gives the tongue targets everywhere.** Check for skips, and keep the camera clear between stacks.
- **Wet or icy things can refuse the tongue:** fish tubs, ice blocks, a tarred hull.

Test the scale first, with plain boxes: one stack of pots, one boat and one oar bridge at 10 to 1 and at 6 to 1.

## Example: The Pit Show

A sketch to test the recipe, not a final level.

![Top-down sketch of The Pit Show](Images/pit-show-layout.svg)

- **Landmark:** the coaster's lift hill, in the far corner.
- **Center:** the mosh pit. Every area connects to it, so players always know where they are.
- **Loop:** gate, tents, mosh pit, supports, lift hill, then slide the coaster track back to the gate.

| # | Star | Type | What it teaches or tests |
| --- | --- | --- | --- |
| 1 | Top of the Lift Hill | Platforming | The main path and the whole layout |
| 2 | King of the Pit | Fight | Moving while fighting; chained air hits |
| 3 | The Locked Booth | Secret | Looking up: the way in is through the roof. The candlelight and an open hatch, visible from the tents, are the clues |
| 4 | Broken Track | Platforming, hard | The full chain: shoot, kick, turn, find, shoot |
| 5 | Loose Bolts | Fight and platforming | Knocking enemies off the supports on the way up |
| 6 | Carousel | Platforming | Timing shots at moving targets |

| Area | Layer | Job |
| --- | --- | --- |
| Gate and booth | Ground | Safe start, view of the lift hill, first secret in plain sight |
| Tents | Ground to middle | First tongue shots, onto big canvas poles |
| Mosh pit | Ground | Arena and crossroads |
| Carousel | Middle | Moving targets |
| Coaster supports | Middle to high | Vertical climb with enemies |
| Lift hill and broken track | High | Main goal, hardest chain, fast ride down |

## Challenge patterns (ours)

Ideas taken from the levels above, resized for the tongue. All sizes are untested starting points for greybox.

| Pattern (from) | What it is | How the tongue changes it | Rough sizes |
| --- | --- | --- | --- |
| **Shaft with rest floors** (Tick Tock Clock) | Climb up facing walls, with a safe floor every few links | Kick, turn around, shoot across. A miss costs only the links since the last floor | Walls 10–11 m apart: a kick alone crosses 9.6 m, and kick plus shot about 12 m. An air dash also crosses, so test this; 3–4 m gained per link; a floor every 3 links |
| **Wrapped climb** (Tall, Tall Mountain) | A path spirals up the landmark | The tongue can jump a turn of the spiral. Offer that as a marked skip; elsewhere use a slick overhang | 4–5 m wide path; where no skip is wanted, use a slick overhang or keep turns at least 12 m apart in height (jump 2.1 m + mouth height 1.3 m + 7 m of tongue = 10.4 m) |
| **Drop, then die** (Tall, Tall Mountain) | A new jump is first met over ground, then again over a drop | The first one also teaches the save shot: put a wall under it | Long jump 8 m both times; save wall within 5–6 m |
| **One new shape per island** (Hillside Cave) | A straight course over a void, one idea per section | A long jump plus a shot covers a lot of ground, so check every island for skips | Islands 6 × 6 m; gaps 8–10 m to targets; checkpoint every 2 sections |
| **Speed you choose** (Tick Tock Clock) | A lever at the entrance sets how fast the moving parts run | Slow is safe aiming practice, fast is a skill star, stopped opens a secret | Moving targets at least 2 × 2 m; try 0, 2 and 4 m/s |
| **Climb the ride** (Pinna Park) | A big turning machine is the challenge for one star | Shoot a car, ride it, kick to the next. The tongue already remembers its hit point on a moving surface; the kick from one needs testing | Wheel 14–16 m across; cars 5–6 m from the next perch, or up to 10 m after a jump |
| **Center blocks the shot** (Click Clock Wood) | Areas ring a thick trunk or tent | No shortcut across, and each area can be its own lesson. The high path can pierce it as a reward | Center at least 14 m across; ring path 5 m wide |
| **Visible next island** (Good Egg Galaxy) | Small separate spaces, linked by a launcher | A big pink anchor is the launcher. A jump and shot reaches about 12 m, so longer hops need a new mechanic or a moving carrier | Spaces 15–20 m across; 10 m or less between until a launcher exists |
| **Same ground, one change** (Click Clock Wood, Tick Tock Clock) | A later star changes one thing and reuses the route | New slick walls, targets that move, or raised water make an old chain fresh | No new space needed |

Greybox first: **Shaft with rest floors** (tests the signature chain and the camera), **Drop, then die** (cheap, tests the tongue as a safety net) and **Center blocks the shot** (tests the shortcut rule for a whole level).

## Courses for teaching, rides and wall kicks (studied)

Read on 21 December 2026 from wiki pages, one article and search summaries. None were played or watched, so there are no measurements or cycle lengths here.

| Level | What it does (read) | What we take (ours) |
| --- | --- | --- |
| **Cakewalk Flip** (3D World) | Flipping panels recur through the course, with a flag after the slope section and extra stars to the side or through a pipe. The first panels sit over safe ground. [Super Mario Wiki](https://www.mariowiki.com/Cakewalk_Flip), [TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/VideoGame/SuperMario3DWorld) (search summary) | Meet each new thing over floor. Put the optional prize beside the path, in sight. |
| **Beep Block Skyway** (3D World) | Opens with rows of blocks that swap to the music, then climbs them as stairs and later slides them. A flag follows the first climb. [Super Mario Wiki](https://www.mariowiki.com/Beep_Block_Skyway) | One rhythm, learned flat, then used harder. A steady, audible cycle makes timing fair. |
| **The Shell's Secret** (Sunshine) | No water pack: spinning platforms, blocks that slide in and out of a wall (reached with a wall jump off the right wall), a wooden climb, long rotating logs. [Super Mario Wiki](https://www.mariowiki.com/The_Shell%27s_Secret) | A wall beside moving pieces is a second route onto them. |
| **Ricco Tower secret** (Sunshine) | Rotating logs, a still platform with two tall walls (wall jump for a 1-Up), then gears that travel sideways while turning. [Super Mario Wiki](https://www.mariowiki.com/The_Secret_of_Ricco_Tower) | Rest the player between moving sections and hang an optional wall climb there. |
| **Rainbow Ride** (Mario 64) | Carpets start when stepped on and carry you past obstacles. [Super Mario Wiki](https://www.mariowiki.com/Rainbow_Ride). One critic faults a carpet that vanishes when left, which can strand you. [WhatCulture](https://whatculture.com/gaming/10-final-levels-that-ruined-great-video-games?page=8) (search summary) | A missed ride must always come back. |
| **Flip-Out Galaxy** (Galaxy 2) | A spin moves walls in and out while you wall jump between them; one star rewards using a wall in an unusual way. [Super Mario Wiki](https://www.mariowiki.com/Flip-Out_Galaxy) | The same walls can hold the easy climb and a clever extra. |
| **Blue Time Rifts** (A Hat in Time) | Optional single-path block courses over a void, with lantern checkpoints. [A Hat in Time Wiki](https://ahatintime.wiki.gg/wiki/Time_Rift) | Harder content can be opt-in, with close checkpoints. |
| **Castle Sansa and Sansa Keep** (Pseudoregalia) | Early areas are built for few moves, so the abilities can be found in any order. [Hardcore Gaming 101](https://www.hardcoregaming101.net/pseudoregalia/) | An early room can hold a shortcut for a later skill. |

## Moving platform and wall kick patterns (ours)

Untested as level pieces. Speeds are peak speeds and our estimates. `ShuttlePlatform` eases in and out, so its peak is 1.5 times its average, reached mid-travel. Today it moves 4.5 m in 4 s with a 1.5 s dock pause (from its code).

| Pattern | What it is | Why it is fun | What keeps it fair |
| --- | --- | --- | --- |
| **Ride and step off** | Board at a dock, leave at a ledge partway or at the far dock | Choosing the moment is the whole challenge | The far dock always works; the ledge is a bonus |
| **Lift jump** | Jump while a platform rises to reach a ledge a standing jump cannot | The ride becomes a launcher you time | Fastest mid-travel, so the ledge sits there; a miss lands back on the lift |
| **Catch the ride** | Jump, kick or pull onto a platform already moving | A moving landing feels like a catch | Platform at least 3 x 3 m, crossing or approaching, with end pauses |
| **Wall gate** | A wall crosses the ride's deck; kick up and over it, or off a side wall, and land back on | Leave and rejoin in one move | The first stops short of the deck, so there is a safe way past |
| **Kick to the passing ride** | Slide on a side wall, kick out as the platform goes by | Read, wait, commit | The kick leaves straight out from the wall, so the lane runs across from it, 4-6 m away |
| **Ferry to ferry** | Two platforms pass; jump or pull between them | A rhythm you can learn | They pause together when closest |

Rules for all of them: every cycle is steady and returns, the player can watch a cycle from a safe spot, the worst wait is about 12 s or less, and a miss costs one section.

## Tutorial level brief (ours)

**Built.** [TutorialLevel](TutorialLevel.md) describes the real level and wins where the two differ. Main changes from this brief:

- Every beat has a checkpoint, not five of them. Beats 1 and 2 sit 4.2 m above the floor.
- Beat 5: the ledge became a hanging mote, because the tongue reaches any ledge a jump can. The lift is faster and shorter (6 m, peak 5.3 m/s).
- Beat 7: the panel is a sail you ride, moving diagonally, because a fixed ledge could be shot directly.
- Beats 8 and 9 move faster (peak about 4 and 3 m/s) so waits stay near 15 s. The gate ride is 7 m long and gate 2 is 4 m high.
- Beat 10: the ferries needed no start offset. Ferry 2 simply starts from its far end.

A plain greybox course for the next build. Sizes are our estimates, taken from [Distances to build with](#distances-to-build-with) at no more than about 85% of a maximum on the easy path: running jump up to 6.5 m, long jump 8.5 m, jump height 1.7 m, kick 8 m far and 2.9 m up, tongue 8.5 m (so it works at 10 m). Agree a top-down sketch with the developer first, as the [playbook](Studio/level-designer.md) asks.

**Shared rules.** A checkpoint pad before beats 3, 4, 6, 8 and 10. Beats 1-4 sit over a floor 3 m down with a walk back; later beats are over the void (reset below y = -6). Pink marks targets, a gold stripe marks ledges. Hard routes end in an optional mote in plain sight and rejoin the path. Each beat says whether it is **new** or based on something already built; 5 of 10 are new.

1. **Jump** (based on the playground's precision climb). Teaches run, jump and ledge grab.
   - Layout: wide yard, three steps of 1, 1.5 and 1.7 m, then gaps of 3, 4 and 5 m.
   - Easy: 6 x 6 m decks. Hard: a side deck 8.5 m away, long jump only.
   - Miss: trench floor and ramp. Camera: along the path to the goal tower.
2. **Tongue pull** (based on the Tongue Gauntlet's first shots). Teaches aim, shoot, arrive.
   - Layout: a 9 m gap (over jump range) with a 3 x 3 m pink panel 8 m from the takeoff, ledge under it.
   - Easy: shoot from standing. Hard: a small high target to the side, shot at the top of a jump.
   - Miss: floor below. Camera: panel centred against empty sky.
3. **Shaft** (based on the playground's wall kicks). Teaches kicking between inner walls.
   - Layout: two facing walls 4 m apart and 5 m long, 8 m climb (about three kicks) to a gold lip.
   - Easy: a rest ledge halfway. Hard: a second shaft 6 m apart with no ledge.
   - Miss: the shaft floor. Camera: from the open side, both walls visible without turning.
4. **Ride and leave** (based on the playground ferry). Teaches that platforms carry you.
   - Layout: one 4 x 4 m shuttle, 10 m travel, peak 3 m/s.
   - Easy: step off at the far dock. Hard: jump 5 m to a side ledge as it passes.
   - Miss: floor with a ramp to the near dock. Camera: whole track and both docks.
5. **Lift jump** (new). Teaches that a jump keeps the platform's motion.
   - Layout: a 4 x 4 m lift rising 8 m at peak 3 m/s. A side ledge sits 3 m above the lift's mid-travel height.
   - Easy: ride to the top and walk off. Hard: jump from the lift as it rises to the ledge and its mote.
   - Miss: back onto the lift. Camera: far enough back to show the ledge before boarding.
   - Check that the ledge cannot be reached by a standing jump plus ledge grab.
6. **Tiny pads, tongue save** (new). Teaches precision, and that the tongue rescues a miss.
   - Layout: five 1.5 x 1.5 m pads, 3-4 m apart, rises up to 1 m. A tall pink post within 8 m of every pad.
   - Easy: hop the pads. Hard: a branch of 1 x 1 m pads, 5 m apart, with no post.
   - Miss: void, but the post catches it. Camera: behind and above, ground shadow visible on each pad.
7. **Moving target** (based on Lily Hops' drifting pad and Grapple Works' tongue shuttle). Teaches leading a shot.
   - Layout: a 10 m gap; a 3 x 3 m pink panel crosses 6 m sideways at peak 1.5 m/s, never more than 8.5 m from the takeoff. A ledge under it leads on.
   - Easy: it pauses 1.5 s at each end. Hard: a 2 x 2 m panel higher up, shot after a kick.
   - Miss: void, checkpoint right behind. Camera: square on to the panel's travel.
8. **Kick to the passing ride** (new). Combines side wall and platform.
   - Layout: a side wall beside the path; a 4 x 4 m shuttle crosses 5 m out and 1.5 m up, peak 2 m/s.
   - Easy: its end pause is directly across from the wall. Hard: a 3 x 3 m one, caught mid-travel.
   - Miss: a catch ledge under the lane leads back. Camera: wall and lane in one view from behind the takeoff.
9. **Wall gates** (new). Combines ride and kick.
   - Layout: a 4 x 6 m platform, peak 1.5 m/s, carries you along a side wall past two walls that cross its deck.
   - Easy: gate 1 is 1.5 m high (jump it); gate 2 is 3 m, kick off the side wall, clear it and land back on.
   - Hard: a mote high between them, needing two kicks. Miss: void; the platform returns. Camera: side on, slightly ahead.
10. **Finale** (new combination). Shaft, rest ledge, kick onto a crossing platform, jump or pull to a second ferry, three tiny pads with one save post, goal tower.
    - Easy: the ferries pause together at their closest, 5 m apart; checkpoint after them. Hard: leave early and pull to a pink face on the second as it approaches, or a small-target line past the pads.
    - Miss: the last checkpoint. Camera: goal tower in view throughout.

**Check before and during the build.**

- `ShuttlePlatform` has no start offset, so the finale's two ferries (and any beat that should start in step) need a phase value added. Straight-line motion is enough here.
- Not yet tested: kick then land back on the same moving platform (beat 9), and whether the lift ledge in beat 5 is blocked without the lift. Prove both in a test room first.
- One tongue shot per air time is not built; design and playtest as if it were.
- Nothing stops the tongue except distance, so check beats 5-10 for pulls that skip a section.

## Hub and level entrances (options, not decided)

Studied: Delfino Plaza and the castle's main foyer were viewed in noclip. The plaza is an open town on the water with a lighthouse, a tall gate and a mountain behind, so places can be found by landmark. The foyer is one room with doors on two floors and a staircase leading the eye to the highest one.

- In Delfino Plaza, entrances are painted portals, a cannon and pipes, which appear after events and star counts. [Super Mario Wiki](https://www.mariowiki.com/Delfino_Plaza)
- In Mario 64, levels are mostly paintings in rooms. Some rooms sit behind doors needing 1 or 3 stars (30 and 70 for later big doors), and a few entrances are hidden behind fake walls or in a floor marking. [Super Mario Wiki](https://www.mariowiki.com/Mushroom_Castle_%28Super_Mario_64%29)

All three options fit the shared entrance rule in [GameDesign](GameDesign.md#overworld-and-level-entrances).

| Option | How it works | For | Against |
| --- | --- | --- | --- |
| **A. Gate room** | One compact space; each entrance shows the number of stars it needs | Cheapest to build and clearest. Easy to add levels | Little to do there; progress feels like a menu |
| **B. Growing town** | An open hub where entrances appear or light up on landmarks as stars are earned | The world visibly changes; room for secrets | Most art and scripting; players can get lost or miss what changed |
| **C. Tongue routes** | Every entrance is visible from the start, high up; star counts open the anchor that leads there | Teaches and practises the core move; shows what is coming | A hard route can annoy players who only want to replay a level |

## How to study a level in noclip

[noclip](https://noclip.website/) lets you fly through game levels in a browser: drag to look, WASD to move, Shift to go faster, Z to hide the menus.

1. Stand at the start at player height. What do you see first? What can't you reach yet?
2. Fly straight up and look down. Find the start, landmark, loop and areas.
3. Follow the main path at player height. Note each new challenge and safe spot.
4. Drop from the hardest part. Where would you land, and how do you get back?
5. Write down one idea to use and how the tongue changes it.

To jump straight to a level, add its ID to the address, such as `#sm64ds/27` or `#sms/pinnaParco2`.

Good next levels to study: Rainbow Ride (moving carriers, for rides; only its overhead view has been seen), Noki Bay, Banjo-Tooie's Witchyworld (a fairground with distinct zones, for The Pit Show) and Galaxy 2's Clockwork Ruins (timing).

Study layouts for ideas only. Don't copy a level's layout, and never extract or trace its models, textures or music.
