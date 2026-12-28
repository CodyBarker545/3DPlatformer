# Level cheat sheet

Everything the frog can do, in metres. Measured by driving the real frog in the game on 24 December 2026. One grid square in Godot is 1 m.

**The frog:** 1.5 m tall, runs 10 m/s. His body is 0.8 m wide and 1.8 m high, so make openings at least 1 m wide and 2 m high. Crouching does not make him lower.

## How high

![Heights to scale](Images/reach-height.jpg)

- **Wall kick** and **robot** heights count from where he kicks, or from the robot's head. The kick's 4.9 is taken from the robot jump, which goes up at the same speed.
- **Side somersault:** run, turn back sharply, jump during the skid. Easy to miss, so keep it for shortcuts and secrets.
- **Tongue:** best from 5 to 6 m away from the wall. The camera cannot look up any steeper, so close to the wall he gets less: 5.2 m from 2 m away.
- **Anything up to 3.7 m is a ledge he can grab.** To block him on foot, go over 5.6 m. To block the tongue too, make the wall slick or go over 10 m.

## How far

![Gaps to scale](Images/reach-gap.jpg)

![His real arcs](Images/reach-arcs.jpg)

How far he lands from the edge when the far side is higher or lower. For a far edge he can grab, use the second table.

| Lands on his feet | 2 m up | 1 m up | Level | 2 m down | 5 m down | 10 m down |
| --- | --- | --- | --- | --- | --- | --- |
| Running jump | 5.2 | 6.8 | 7.8 | 9.2 | 10.7 | 12.7 |
| Running jump + dash | 5.4 | 8.2 | 9.6 | 11.3 | 12.8 | 14.8 |
| Long jump | no | no | 10.3 | 14.0 | 17.4 | 21.6 |
| Side somersault | 4.8 | 5.3 | 5.6 | 6.2 | 7.0 | 7.9 |
| Wall kick | 8.0 | 9.0 | 9.6 | 10.8 | 12.3 | 14.1 |
| Robot + jump | 8.5 | 9.3 | 10.0 | 11.2 | 12.7 | 14.5 |

| Grabs the far edge | 3 m up | 2 m up | 1 m up | Level |
| --- | --- | --- | --- | --- |
| Standing jump | 6.2 | 7.5 | 8.2 | 9.0 |
| Running jump | 7.0 | 8.2 | 9.0 | 9.7 |
| Running jump + dash | 7.5 | 9.2 | 10.7 | 11.7 |
| Long jump | no | 9.7 | 12.2 | 14.0 |
| Side somersault | 5.7 | 6.2 | 6.5 | 6.7 |

## What to build

The numbers above are the most a perfect player gets. These are our starting sizes; only playing tells you if they feel right.

| | Easy | Normal | Hard |
| --- | --- | --- | --- |
| Step up | 1.2 | 1.6 | 2.0 |
| Ledge to grab | 2.8 | 3.2 | 3.6 |
| Gap, running jump | 4.5 | 6 | 7.5 |
| Gap, jump + dash | 6 | 8 | 9 |
| Gap, long jump | 6 | 8 | 10 |
| Tongue target | 5 | 6.5 | 8 |
| Swing to a platform | 12 | 14 | 17 |
| Space between rings | 14 | 17 | 20 |
| Kick shaft, wall to wall | 5 | 6 | 7.5 |
| Platform size | 5 | 3 | 1.5 |

**Is it the tongue's job?** If a gap is over 12 m, a jump and dash cannot cross it. A long jump still grabs the far edge up to 14 m, so give him no run-up, or make the far side higher or slick.

## Tongue

- **Reach:** 8.5 m from his mouth, in any direction the camera can look.
- **One shot in the air.** He gets it back from a wall kick, a ring, a robot, a ledge or landing. A pull to a wall uses it, even from the ground.
- **So a wall is shoot, kick, shoot, kick.** After a pull he has about a quarter of a second to kick.
- **Sticks to everything** except things in the group `tongue_slick`. Make those pale and shiny.
- **Kick between two walls:** 7.4 m apart gains 3 m a kick, 8.8 m gains 2 m, and past 10.4 m he loses height. Worked out from his kick, not tested as shafts.
- **A chain of walls, shot after each kick:** 8 to 9 m apart is comfortable, about 12 m the most. Worked out, not measured.
- **One flat wall** cannot be climbed by kicks alone.

## Swinging

Shoot the ring, swing, press Space to fly off. Hang the ring about **7 m above the platform he leaves and 5 m past its edge.**

| He arrives with | Lands past the edge, letting go at the best moment |
| --- | --- |
| Standing jump | 17 m |
| Running jump | 20 to 21 m |
| Long jump | 22 m |

- **Rings in a row,** level with each other: 14 m apart works with nothing held. Up to 20 m he has to hold forward. 22 m also needs a late let-go, 24 m only just works. The dash adds nothing. Measured 27 December 2026 with the steered swing.
- **To a higher platform:** 3.5 m up and 11 m away works, with the ring 8 m up.
- **Room below:** leave 8 m under the ring. With less, the tongue shortens and the swing is smaller.
- **Room to swing:** nothing solid within 7 m in front of or behind the ring.

## Moving platforms

- He rides fine up to **6 m/s**, sideways or up.
- **He keeps the platform's speed when he jumps.** Off a lift rising at 3 m/s he gets 3.7 m up, at 6 m/s 5.6 m.
- He can grab and hang from a moving ledge.
- Never ask for a kick off a wall that moves away from him.

## Slopes

- He runs up slopes to **45°**. Steeper is a wall.
- **A long jump up a slope is a launch:** 20° throws him 3.9 m up, and 30° or more 5.3 m.

## Robots

| Robot | Does | Give it |
| --- | --- | --- |
| **Clocker** (walks) | Sees him at 6 m, rushes at 3.2 m/s, gives up at 11 m | A flat floor, 8 m or more across |
| **Lookout** (flies) | Hovers in place and sees him at 12 m. A stepping stone in the air | 6 to 7 m between them for tongue chains |
| **Stamper** (stamps) | Sees him at 10 m. Each stamp sends out a ring 0.5 m high, 9 m out | 9 m of floor all round, so he has to jump the ring |

Tongue a robot and he flies to it, bounces and has his shot back. Pressing jump as he lands gives the high bounce.

## Camera

It stands **10 m behind him** and shows about 11% of the screen as frog.

- **Ceilings:** 4 m or more to jump under, and 6 m or more so the camera is not squeezed.
- Leave open space behind him where he has to turn and aim.
- Put the next target close to where he is already facing. Save big turns for hard parts.

## Rules

- **Three hits** and he goes back to the checkpoint. Falling out or in the water costs one.
- **Falling never hurts,** from any height, if there is ground below.
- **Checkpoint** right before every hard part.
- **Colors:** pink = shoot, green = moves, pale and shiny = tongue slips, gold = land, grab or checkpoint.
- **Coins** show the way. **The squeezebox** is the prize.
- Teach each idea somewhere safe, then make it harder, then twist it, then test it.

## If his moves change

Changing anything in F1 for good makes this page wrong. Run `Game/Tests/ReachBench.gd` and `SwingBench.gd`, then `Tools/draw_reach.py`. How to plan a whole level is in [LevelDesign](LevelDesign.md).
