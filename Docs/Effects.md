# Effects

The small feedback that makes actions feel good: dust, stretch, flashes, shake, short pauses. An effect must tell the player something. If removing it loses no information or feeling, leave it out.

## Rules

1. **Answer within a frame or two.** Late feedback feels like lag.
2. **Match the size of the action.** A step gets a puff; a long-jump landing gets a ring of dust.
3. **Never hide the landing or the target.** Keep bursts low, brief, and clear of the reticle.
4. **Pink belongs to gameplay.** It means tongue target, so effects use the zone's other colors.
5. **Use shapes, not realism.** Chunky puffs, ink splats, stars, torn paper. A few large pieces beat many small ones.
6. **Get the greybox version working first.** Plain white shapes are enough to test timing.

## Built as a test: the first four

In `StyleTest.tscn` only, on at the start. F2, "Effects" turns them off and on ([off and on](Images/effects-first-four.jpg)). Waiting for the developer to play it. The real game does not have them.

| Effect | When | Size |
| --- | --- | --- |
| Landing dust | Falls faster than 4.5 m/s (a drop of about 0.3 m) | Grows with fall speed. A few puffs up to 17 m/s, a full ring from there, as the hard landing sound |
| Step puffs, scuffs | Foot plants above 7 m/s. Turnaround skids, and every 0.34 s of a slide | Small; scuffs are bigger |
| Tongue splat, droplets | Where the tongue sticks. Droplets where it slips or is blocked | The splat has a hole, so the target shows through |
| Hit star, hurt burst | Cream star on a stomp, a small one when the tongue catches a robot. Dark jagged burst when he is hit | Bouncing off a raised stamp gives dust, because it hurt nobody |

- `FrogEffects.tscn` listens to the frog and holds a small pool of each burst. Put it in a level after the player to have effects there. Sizes, speeds and gaps are its exported values.
- Steps, skids and landings come from `FrogSounds.Played`, so sound and picture agree. The tongue says where it hit with `TongueGrapple.Struck`.
- One scene per burst in `Game/Scenes/Effects/`. `Pieces.gdshader` lays the pieces out; `Shapes.gdshader` draws them. A new burst is a new scene with other numbers.
- They are lit by the level, so dust in shade goes grey.
- Measured on 23 December at 1080p on a GTX 1660 Ti: no GPU cost above the noise (about 2.4 to 2.7 ms either way). Flicker, off to on: running 2.95 to 2.96, hopping 6.15 to 6.32, sliding 2.06 to 2.27.
- `EffectsRuntimeCheck` also proves that his path is the same with them on and off.

## Planned effects

Timing values are starting points to tune by feel. Add matching sounds from [SoundDirection](SoundDirection.md).

| Moment | Visual | Camera or time | Priority |
| --- | --- | --- | --- |
| Tongue attaches | Small splat at the contact point, tongue snaps taut | — | 1 |
| Tongue bounces off slick wall | Sparks or droplets, tongue wobbles back | — | 1 |
| Tongue hits enemy | Enemy flash and squash, ink burst | Pause of 0.04–0.06 s | 1 |
| Robot blows up | Better than today's grey puffs and plain cubes: springs, cogs and punch cards, with its own sound. Asked for on 22 December, for later | Small shake, close up only | 2 |
| Enemy stunned | Loop above its head, clear pose change | — | 1 |
| Jump and landing | Dust, slight stretch and squash; stronger with fall speed | Small dip on heavy landings | 1 |
| Wall kick | Dust from the wall in the kick direction | — | 2 |
| Air dash | Short trail, frog stretches | Field of view up slightly, about 0.15 s | 2 |
| Slide and skid | Dust while moving | — | 2 |
| Swing | Tongue bends and tightens; streaks at top speed | Pulls back slightly with speed | 2 |
| Star collected | Burst, pose, short fanfare | Brief focus on the frog | 2 |
| Mote collected | Tiny pop toward the counter | — | 3 |
| Zone mood | Drifting fog, leaves, embers, paper | — | 3 |

The frog's ground shadow is already built: [PlayerGroundShadow](PlayerGroundShadow.md).

## How to build one

- Make one scene per effect in `Game/Scenes/Effects/`, started by a gameplay signal.
- Use `GPUParticles3D` for bursts with a set lifetime, and reuse scenes instead of creating one on every step.
- Squash and stretch `VisualRoot`, never the collision body. `PlayerController` resets the mesh's position and rotation each frame, so animate scale or add a child node.
- For a hit pause, freeze the frog's and enemy's animation. Do not change `Engine.TimeScale`, which would affect every system and the checks.
- Keep shake small, and give it a setting that turns it off. No flashing faster than three times a second. That includes stripes sweeping past as he runs: check new floors and walls with `Tools/measure_flicker.gd`.
- Check the frame rate with the busiest scene, not the effect alone.
