# Boss: the lobster

The first boss. A walking iron factory that has grown over a living lobster. **He is not a lobster wearing armor: the machine has taken him.** No human body, chest, shoulders or arms.

![The picked design](Images/boss-lobster.jpg)

**Picked by the developer: the cathedral.** A dark iron factory with tall windows and crooked smokestacks, riding on a living lobster. Its claws hang from crane arms. A furnace gate burns where the mouth was, and one tired eye looks out above it.

**The 3D model** came from Meshy on 24 December 2026 and matches the drawing from every side ([before cutting](Images/boss-lobster-3d.jpg)). **Decided 24 December 2026: about 16 m tall.** The game model with moving parts is **built** and needs the developer's eye. It is not in the fight yet: the fight still uses the grey boxes, sized for 11 m, so its claws, reach and arena need another pass.

![The game model in Godot beside the real frog](Images/boss-lobster-model.jpg)

- **Look at it:** open `Game/Scenes/Enemies/LobsterPreview.tscn` and press F6. 1, 2 and 3 play Idle, SlamLeft and TailSnap, 0 rests, drag the left mouse button to turn, wheel to zoom.
- **Use it:** `Game/Scenes/Enemies/LobsterModel.tscn` is the model only, no collision and no fight. `LobsterModel.cs` has the knobs: arm reach, cable, claw swing, fingers, body, feet, eyelid, furnace and window glow. Cranes, tail plates and hatch turn as nodes. The clips are tests, not final animation.
- **Reach:** three hidden sections slide out of each arm, so a claw lands from 5 m to 15 m from his middle.
- **Safe ranges:** crane turn 25 degrees in to 90 out, arm tilt 15 back to 62 forward (minus is back), fingers -7 to 30, hatch 0 open to -90 shut, eyelid -20 to 40, first two tail plates 0 to 6 up, the rest up to 17 up and 9 (third plate) to 22 (fan) down. Below his resting pose the fan goes through the floor.
- **His tail as the way up (proposal):** the good footing across each plate's top narrows from 2.5 m at the factory to 0.9 m above the fan, and the lower half is too steep to walk (58 to 62 degrees; the frog's limit is 45). Holding the tail out, by raising its last four joints 10, 15, 10 and 10 degrees, brings every plate to 33 degrees or less, and the frog can grab the fan at 3.3 m. A frog-sized test capsule then went from the fan to the back deck in three jumps and under 3 seconds; walking alone stops at the plate rims, and at rest it slid off. No reshaping needed. The factory's roofs are too steep to stand on (48 to 56 degrees). The best spot is the back deck behind the tall hall, 8.1 m up, about 1.8 by 1 m.
- **Rebuild:** four scripts in `SourceAssets/Enemies/Lobster/scripts/`, run in the order each one's first lines say. About 15 minutes.

Still to do: smoke, collision, and joining him to the fight. Joining him has not been started; the developer picked it on 27 December 2026.

**First reaction to aim for:** "What is that, and why would they make it?" He is about 16 m tall, in the middle of the arena, claws raised before each slam. Fear comes from size, weight and a blank machine face, never gore. The joke is that something this terrible is only worried about paperwork. Decided 23 December 2026 ([Decisions](Decisions.md)). Every number here is a **starting guess** until the developer plays it.

## What the developer said after playing

29 December 2026, the harder version: "cool", and "I still wanted it to be more hard".

- **Harder still, and more moves.** Think again about the timing.
- **The real model goes in first:** "we kind of need that model rig to be able to understand how these fights can be". Then new moves, then balance. How many pots he drops is part of that balance.
- The bay gets a boss room in a broken construction zone, not on a wharf. Whether this boss is the one in it is open; his arena is a dock today.

## The fight

He never leaves the arena, and the frog runs and jumps around him. His shell refuses the tongue. Only the **pink joint** that opens when his claw is stuck takes a shot.

1. He aims a claw. A mark on the floor follows the frog, then stops.
2. The frog gets off the mark. The claw comes down, smashes what is there and **jams**.
3. The pink joint shows. The tongue zips the frog onto it for the stomp. Stomping it directly counts too.
4. He tears free and answers at once with a tail snap or a sweep, so the frog has to get clear.

| Attack | What the player sees | What to do | Guess |
| --- | --- | --- | --- |
| Claw slam | Claw high, mark on the floor: yellow follows, red has stopped | Move, then punish | 3.2 m radius. The mark stops 0.9 s before it lands, 0.8 s from round 2 |
| Double slam (from round 2) | The claw bounces up with no pink joint | Move again; the second one jams | Half of all slams, second warning 20% shorter |
| Floor sweep | Claw laid out to one side, its path red on the floor | Jump it, or be up high | Safe above 1.1 m |
| Tail snap | Leans, stands his tail straight up | He shoots backward; jump the ring he sends out | Ring 11 m/s and 0.5 m high |
| Lobster pots | Up to three floor marks | Get off the marks. Most pots stay as platforms, every third spills a Clocker | In the air 0.9 s |

From round 2 the slam mark runs ahead of a running frog. Running on is hit; stopping or turning back is safe.

| Round | Moves | Arena |
| --- | --- | --- |
| 1 | Slam, sweep. Teaches both | Everything standing |
| 2 | Answers with a tail snap. Adds pots, double slams and overlaps: a sweep starts while pots fall, or pots fall while the ring spreads | Low pieces he smashed are gone; new ones rise |
| 3 | Answers with a sweep. One claw left. The loose claw crawls after the frog at 5.5 m/s and goes round boxes; a hit only flips it over for 2.5 s | Fewest pieces, plus what his pots leave |

| Seconds | Round 1 | Round 2 | Round 3 |
| --- | --- | --- | --- |
| Slam warning | 1.35 | 1.1 | 0.85 |
| Sweep warning | 1.2 | 1.0 | 0.75 |
| Tail snap warning | 1.0 | 0.8 | 0.65 |
| Pots warning, before the throw | 1.1 | 0.9 | 0.7 |
| Rest between moves | 0.8 | 0.65 | 0.5 |
| Claw stuck | 3.2 | 2.4 | 2.4 |

No warning goes below 0.6 s, whatever the settings say. After any hit the frog is safe for 1.5 s.

There must always be a way to win: he always slams again, and round 3 always has at least two unbreakable high spots.

**Acting:** checks his watch, stamps forms, yells at his robots. In greybox this is a line of text over his head.

## What makes him eerie

**Decided:** all in on the factory. **Proposed answers to "why is this a thing?":** he is a whole factory that stood up and walked. Crates go in at the mouth on a belt, and finished little robots come out at the tail. Nobody runs it. Nobody seems able to turn it off.

- **No friendly face.** No cartoon mouth, teeth or expression. A furnace gate for a mouth, and one real, tired eye that follows the frog.
- **Too much of everything.** Too many legs, stacks and arms, stacked up until it should fall over.
- **Still working.** Belts move and lights go on and off in rooms inside him, even while he fights.
- **Calm.** He never roars. A shift bell rings before each attack.
- The robots he makes tie him to the story twist. The game shows it and never explains it here.

## Crane lobster: he is a platform too

**Decided:** more crane machine, cranes used in the fight, and he is partly a platform. **Everything below is a proposal to try in greybox.**

The harbour in St. John's works with mobile harbour cranes: a heavy body on spread feet, a tall tower with a glass cab, and one long lattice arm with a hook. On him:

| Crane part | On the lobster | In the fight |
| --- | --- | --- |
| Tower | The tall hall and smokestacks on his back | The goal of the climb |
| Long lattice arms | One for each claw | Swing out and drop the claw; a lowered arm is a ramp |
| Hook | Left swinging when a claw breaks off | A tongue target that lifts the frog up |
| Spread feet | His spiked legs | Plant hard before a slam, as a warning |
| Containers | Roofs of the factory halls | Steps to climb |

**How the rounds change**

1. **From the floor.** A crane arm swings out and drops its claw. It jams in the dock, the pink joint shows, the frog zips to it.
2. **Up the crane.** The jammed claw drags its crane arm down, so the arm is a ramp. Run up it onto the roofs and stomp the pink winch between the smokestacks. He shakes first, then bucks: hold on behind a stack.
3. **The cable snaps.** One claw breaks off its cable and crawls after the frog. The empty hook still swings: catch it for a ride to the highest roof, and stomp the last pink spot at the foot of the tallest stack.

**Rules:** only his roofs, the lowered crane arm and the jammed claw can be stood on. The drawing is spiky, so the greybox decides how wide the roofs must be before the 3D model. He never moves in a way that throws the frog without a warning. Falling off his back lands on the dock, not in the water. His wet shell refuses the tongue; dry iron and the hook hold it.

**Order of work:** the harder version of the current fight first, then round 2's ramp, then round 3's crane. Each can be played before the next.

## Arena

A round dock in the water, 23 m radius, with the boss in the middle. Three heights: floor, about 1.8 m (one jump), about 4.5 m (tongue or two steps). Falling in the water costs a third and returns the frog to the edge. Losing all health returns him to the pier and restarts the fight.

- **Start:** a pier 26 m out. It can break, or it would be a safe place to wait.
- **Round 1:** 8 low crates and tubs, 4 high tables. The two dark iron tables can't be broken.
- **Round 2:** teal pieces rise on an inner ring. **Round 3:** six purple steps rise, three hops around each iron table.
- **After a fall** he is safe from hits for the usual 1.5 s, in this arena only. Before that, a frog standing still was hit within a second in 48 of 216 test falls.
- **Over the water:** three pink buoys that can save a fall. Pink is otherwise kept for his weak joint.
- `Tools/build_boss_arena.py` owns the scene. It refuses to overwrite edits saved in Godot unless given `--replace`.

## How the pieces join

- The arena scene is `Game/Scenes/Levels/BossArena.tscn`. It places `Game/Scenes/Enemies/LobsterBoss.tscn` at its origin, on the floor at height 0.
- Anything he can break, or that rises later, is an `AnimatableBody3D` with `SmashPlatform.cs`: `Size`, `FromRound` (0 to 2) and `Unbreakable`. Its origin is its center.
- Losing all health starts the whole fight over.

## Open

Name, which level he belongs to, whether the frog gets a checkpoint between rounds, and what beating him gives.
