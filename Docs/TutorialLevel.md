# Tutorial level

A plain greybox course of ten short lessons, ending at a goal tower you can see from the start. The easy path crosses everything. Each beat also has a harder option with a dream mote in plain sight.

- **Play it:** open `Game/Scenes/Levels/TutorialLevel.tscn` in Godot and press F6. R or a fall returns you to the last gold pad.
- **Change it:** edit `Tools/build_tutorial_level.py` and run it. The builder overwrites the scene, so hand edits are lost.
- **Check it:** `python Tools/run_checks.py Tutorial`. One check uses the current 12 m tongue, the other the proposed 10 m.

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

Pink = shoot it. Gold stripe = ledge you can grab. Gold pad = checkpoint. **Green = moves.** White = goal, and the pad on it that sends you back to the start.

## Beats

| # | Asks for | Easy | Hard, with a mote | Skipping it |
| --- | --- | --- | --- | --- |
| 1 Jump | Run, jump, grab | Steps of 1, 1.5 and 1.7 m, then gaps of 3, 4 and 5 m | 8.5 m long jump to a side deck | Open: the ground runs beside it to the cliff |
| 2 Tongue pull | Aim, shoot, arrive | Big panel on a 2.4 m cliff, 7.3 m away | Small high panel, in reach only from the top of a running jump | Open to experts: the cliff can be climbed with wall kicks |
| 3 Shaft | Kick between inner walls | Walls 4 m apart, 8 m up, rest ledge halfway | Walls 6 m apart, 10.5 m up, no rest | Open: one pull reaches the gold edge |
| 4 Ride | Standing on a platform | Ferry, 10 m, step off at the far dock | Jump 5.5 m to a ledge as you pass | Open: tongue or a climb from the floor |
| 5 Lift | Jumping while it rises | Ride 6 m up, walk off | Mote hanging above the lift | Lift open to a pull. The mote needs the rising jump, or a side somersault |
| 6 Tiny pads | Precision; the tongue as a safety net | Five 1.5 m pads, two pink posts | Four 1 m pads, 5 m apart, no post | Decks are 28 m apart. Post to post is an expert line |
| 7 Moving target | Shooting something that moves, then riding it | Pull to a pink sail, ride it 12 m, hop off | Two kicks up a wall, then shoot a small lip overhead | Decks are 22.5 m apart; the sail's shelf is 3.3 m up |
| 8 Kick to the ride | Side wall onto a platform | Kick when the ride is beside you. It carries you up 6 m and on 17 m | Two kicks, then catch a 3 x 3 m ride mid-travel | Next deck is 19 m on and 9.9 m up. The ride sits 3.9 m up, over a jump and grab. A pull can board it |
| 9 Wall gates | Leave a ride and land back on it | Jump a 1.5 m gate, then kick off the side wall over a 4 m one | Kick twice for a mote between the gates | Decks are 25 m apart. Pulling to the side wall and kicking on is an expert line |
| 10 Finale | All of it | Shaft, kick onto ferry 1, jump 5 m to ferry 2, three pads with a post | Pull to ferry 2 early (no mote); tongue-only targets past the pads (mote) | Tower is at least 23 m from every deck before it |

"Can't be skipped" means one leap plus one tongue pull is not enough. The tongue sticks to every surface and any wall can be climbed with repeated kicks, so clever chains stay possible.

## Numbers worth keeping

- **Lift:** 6 m in 1.7 s, peak 5.3 m/s. Feet reach 16.2 m from a standing jump at the top, and up to 17.2 m from a jump during the rise. The mote needs about 16.6 m. That leaves a jump window of roughly half a second.
- **Why the lift prize hangs in the air:** any ledge a jump can reach is also in tongue range, and in the test room the tongue caught one 10 m up from a still lift. With nothing solid near the mote there is nothing to pull to.
- **Kick to the ride:** worked for about 2.25 s of each 16 s cycle, with or without steering.
- **High gate:** 80 of 80 kicks landed back on the ride with steering, across two speeds and two widths. Holding forward the whole time overshot in most tries, so the ride is 7 m long and runs at 3 m/s. Kick from its middle or back, then ease off.
- **Waits:** after a ride leaves, the longest wait is 11.5 s for the ferries, 12.5 s for the sail, 14.5 s for beat 8 and 15.2 s for the gate ride. The last three are over the 12 s guideline.

## Checked, and not checked

The checks drive the real frog, with real inputs, through the easy path and the hard route of all ten beats at both tongue lengths. Each beat starts from its own checkpoint. They also prove:

- the mote in beat 5 stays out of reach of a standing jump, a dash, the top deck and the tongue
- a jump alone can't board the ride in beat 8 or pass the high gate in beat 9
- one leap plus one pull can't skip beats 6 to 10, from sampled moments of a long jump and a jump with dash

Not checked by driving: the expert lines above, a full run without stopping, and any route using a side somersault.

## Watch for in a playtest

1. Do new players find the wall kick in beat 3, or just pull to the top?
2. Beat 6: from the far side of a pad, the pad blocks the pull until the frog drops about 2.5 m. Does that feel unfair?
3. Beat 9: do players overshoot after the kick, or jump the low gate before the ride has moved under the far side?
4. Beats 8 and 10: the camera is squeezed when the frog's back is to the kick wall (3 m or closer, 5 m normally).
5. Are the 14 to 15 s waits in beats 8 and 9 boring after a miss?
6. Falling from the top takes about a second and a half before the reset. Too long?
7. Does anyone notice that the lift throws them?
