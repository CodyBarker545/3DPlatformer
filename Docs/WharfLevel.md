# Wharf level

The first real level, now with its real props. **Built and checked. The developer has played the greybox once, not this version.** Scene: `Game/Scenes/Levels/WharfLevel.tscn`, made by `Tools/build_wharf_level.py`, which overwrites it. The idea comes from the [proposed wharf route](LevelResearch.md#proposed-wharf-route).

![The wharf with its props](Images/wharf-props.png)

Before the props: [greybox picture](Images/wharf-greybox.png).

**The real harbour is only a reference for the look.** Fun platforming decides the layout.

Everything is about 10 times life size. The frog is 1.5 m tall with his hat on, 1.3 m without. The boot beside the start is 3.6 m. The floor is 84 x 80 m and the loft is 27 m up.

## The way up

| # | Place | What he does | Miss |
| --- | --- | --- | --- |
| 1 | Rope coil and three fish boxes | Running jumps, gaps of 3, 4 and 4.5 m | The deck |
| 2 | Lobster pots, 4 and 8 m | First needed tongue pull, on the pink tag | The deck |
| 3 | Plank to the boat's rail, 2.2 m wide | Hold a line over water, drop to the deck | Checkpoint |
| 4 | Boat deck | Two Clockers, and a Stamper on the hatch; squeeze past the wheelhouse, then over the stern rail from a box | |
| 5 | Between two wet tubs, 5 to 17 m | Wall kicks; the tongue slips off. A shelf half way is a rest | The boxes below |
| 6 | Two hanging buoys, then one that swings | Timed jumps; the tongue slips off | Boat or north deck |
| 7 | Hoist, 19 to 27 m | It waits for him, then rises to the loft door | North deck |
| 8 | Loft inside the red shed, under the wooden cod | The star (a big gold mote for now) | |

## Harder ways

| Way | What it asks | Pays |
| --- | --- | --- |
| Three Lookouts over the water beside the pots | Shoot, zip, bounce, three times | Skips the pots and the plank; 2 motes |
| Fish flume home, 95 m | A fast run with two gaps over the water | Shakes a plank loose that bridges the missing boards, so the tubs are seconds from the start |

## Rules the layout depends on

- **Slick things:** the tubs, buoys, flume, wheelhouse and shed. The tongue comes back after every wall kick, so any tall plain wall could be climbed past the route.
- **Water returns him to the checkpoint** for now. Swimming comes later. `FallHeight` on the level node sets the line.
- **The buoys are slick** because the boat's stern rail is close enough to shoot one and skip the tubs.
- **Most props are a look only,** laid over plain solid shapes, so a model can change without changing a jump. The boat and the red shed are the exceptions: he walks on the models themselves.
- **A fall shows a splash** for `SplashTime` before the checkpoint.
- Gulls (`Gulls.cs`) and mist are for looks and stay clear of the route.

`Game/Tests/WharfLevelCheck.gd` drives the real frog along all of it, including the harder ways, and tries the shortcuts that must stay closed. It shows the route can be finished, not that it is fun.

## Next

1. The developer plays it with the props in.
2. Still plain: nets and rope between posts, puddles on the deck, wet planks, baked light. See [Rendering](Art/Rendering.md).
3. Later: more stars on the same ground, such as high tide, something hidden in a lobster pot, and a timed run.
