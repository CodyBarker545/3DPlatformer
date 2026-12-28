# Tutorial level

A plain greybox course of ten short lessons, ending at a goal tower you can see from the start. The easy path crosses everything. Each beat also has a harder option with a coin in plain sight.

- **Play it:** open `Game/Scenes/Levels/TutorialLevel.tscn` in Godot and press F6. R or a fall returns you to the last gold pad.
- **Change it:** edit `Tools/build_tutorial_level.py` and run it. The builder overwrites the scene, so hand edits are lost.
- **Check it:** `python Tools/run_checks.py Tutorial`. Built for the 8.5 m tongue. The checks run it at 8.5 m, and again at 8 m so no shot sits at the limit. His tongue can snap them up, except the one over the lift in beat 5, where the jump is the lesson.

## Sketch

Top-down, north up. The frog climbs from 0 m at the start to 40 m at the goal.

```
 3 SHAFT --4 RIDE--> 5 LIFT --6 TINY PADS (pink posts)--> 7 MOVING
 |                                                        TARGET
 CLIFF                                                      \
 2 TONGUE                                                    v
 |                         last pads --> GOAL            8 KICK TO
 1 JUMP                       ^          TOWER             THE RIDE
 |                            |                              |
 |                         ferry 2                           |
 |                            ^                              v
 START                     ferry 1 <-10 FINALE<- 9 WALL GATES
```

## Colors

Pink = shoot it. A pink strip along an edge means shoot it and you grab on. Gold stripe = ledge you can grab. Gold pad = checkpoint. **Green = moves.** White = goal, and the pad on it that sends you back to the start.

## Beats

| # | Asks for | Easy | Hard, with a coin | Skipping it |
| --- | --- | --- | --- | --- |
| 1 Jump | Run, jump, grab | Steps of 1, 1.5 and 1.7 m, then gaps of 3, 4 and 5 m | 8.5 m long jump to a side deck | Open: the ground runs beside it to the cliff |
| 2 Tongue pull | Aim, shoot, arrive | Pink strip on the edge of a cliff 4.4 m up | Small high ledge, in reach only from the top of a running jump | A jump and grab reaches 3.7 m, so the cliff needs the tongue. A side somersault may clear it (not tested) |
| 3 Shaft | Kick between inner walls | Walls 4 m apart, 8 m up, rest ledge halfway | Walls 6 m apart, 10.5 m up, no rest | Open: one pull reaches the gold edge |
| 4 Ride | Standing on a platform | Ferry, 10 m, step off at the far dock | Jump 5.5 m to a ledge as you pass | Open: tongue or a climb from the floor |
| 5 Lift | Jumping while it rises | Ride 6 m up, walk off | Coin hanging above the lift | Lift open to a pull. The coin needs the rising jump, or a side somersault |
| 6 Tiny pads | Precision; the tongue as a safety net | Five 1.5 m pads, two pink posts | Four 1 m pads, 5 m apart, no post | Decks are 28 m apart. Post to post is an expert line |
| 7 Moving target | Shooting something that moves, then riding it | Jump, shoot a pink sail, ride it 15 m, hop off | Kick off the wall, then shoot a small lip overhead | The pier ends 20 m from the next deck; the sail's shelf is 3.9 m up. The pier runs on under it, so a bad pull is safe |
| 8 Kick to the ride | Side wall onto a platform | Kick when the ride is beside you. It carries you up 6 m and on 17 m | Kick, then shoot the sail on a small ride 6.5 m up | Next deck is 19 m on and 9.9 m up. The ride sits 3.9 m up, over a jump and grab. A pull can board it |
| 9 Wall gates | Leave a ride and land back on it | Jump a 1.5 m gate, then kick off the side wall over a 4 m one | Kick, then shoot a block overhead. The pull goes through the coin, and he comes down past the high gate | Decks are 25 m apart. Pulling to the side wall and kicking on is an expert line |
| 10 Finale | All of it | Shaft, kick onto ferry 1, jump 5 m to ferry 2, three pads with a post | Pull to ferry 2 a little early (no coin); a tongue ladder of two small tops, 4.2 m apart, then a long jump down to the goal (coin) | Tower is at least 23 m from every deck before it |

"Can't be skipped" means one leap plus one tongue pull is not enough. The tongue sticks to every surface, so clever chains stay possible. One wall can no longer be climbed with repeated kicks, so each hard route gives one kick and then a shot.

## Numbers worth keeping

- **Pull to a ledge:** he grabs only if the shot lands within about 0.5 m of the top. Lower, and he ends up sliding down the wall. That is why the pink strips are 0.7 m tall and sit at the very edge.
- **Pull onto a shelf:** a short tongue pulls steeply, so his feet clip the front of a deep shelf. Shooting from the top of a jump, or keeping the shelf to about 1.3 m in front of the sail, fixes it.
- **Beat 7 range:** a jump shot works from 4.7 m back from the sail's face. From 6 m back it is too far.
- **Lift:** 6 m in 1.7 s, peak 5.3 m/s. Feet reach 16.2 m from a standing jump at the top, and up to 17.2 m from a jump during the rise. The coin needs about 16.6 m. That leaves a jump window of roughly half a second.
- **Why the lift prize hangs in the air:** any ledge a jump can reach is also in tongue range, and in the test room the tongue caught one 10 m up from a still lift. With nothing solid near the coin there is nothing to pull to.
- **Kick to the ride:** worked for about 2.25 s of each 16 s cycle, with or without steering.
- **High gate:** 80 of 80 kicks landed back on the ride with steering, across two speeds and two widths. Holding forward the whole time overshot in most tries, so the ride is 7 m long and runs at 3 m/s. Kick from its middle or back, then ease off.
- **Waits:** after a ride leaves, the longest wait is 11.5 s for the ferries, 12.5 s for the sail, 14.5 s for beat 8 and 15.2 s for the gate ride. The last three are over the 12 s guideline.

## Checked, and not checked

The checks drive the real frog, with real inputs, through the easy path and the hard route of all ten beats at both tongue lengths. Each beat starts from its own checkpoint. They also prove:

- the coin in beat 5 stays out of reach of a standing jump, a dash, the top deck and the tongue
- a jump alone can't board the ride in beat 8 or pass the high gate in beat 9
- one leap plus one pull can't skip beats 6 to 10, from sampled moments of a long jump and a jump with dash

Not checked by driving: the expert lines above, a full run without stopping, and any route using a side somersault.

## Watch for in a playtest

1. Do new players find the wall kick in beat 3, or just pull to the top?
2. Beat 6: from the far side of a pad, the pad blocks the pull until the frog drops about 2.5 m. Does that feel unfair?
3. Beat 9: do players overshoot after the kick, or jump the low gate before the ride has moved under the far side?
4. Beats 8 and 10: the camera is squeezed when the frog's back is to the kick wall (3 m or closer, 10 m normally).
5. Are the 14 to 15 s waits in beats 8 and 9 boring after a miss?
6. Falling from the top takes about a second and a half before the reset. Too long?
7. Does anyone notice that the lift throws them?
