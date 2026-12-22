# Effects

The small feedback that makes actions feel good: dust, stretch, flashes, shake, short pauses. An effect must tell the player something. If removing it loses no information or feeling, leave it out.

## Rules

1. **Answer within a frame or two.** Late feedback feels like lag.
2. **Match the size of the action.** A step gets a puff; a long-jump landing gets a ring of dust.
3. **Never hide the landing or the target.** Keep bursts low, brief, and clear of the reticle.
4. **Pink and gold belong to gameplay.** Pink means tongue target and gold means edge or reward, so effects use the zone's other colors.
5. **Use shapes, not realism.** Chunky puffs, ink splats, stars, torn paper. A few large pieces beat many small ones.
6. **Get the greybox version working first.** Plain white shapes are enough to test timing.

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
- Keep shake small, and give it a setting that turns it off. No flashing faster than three times a second.
- Check the frame rate with the busiest scene, not the effect alone.
