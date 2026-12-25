# Tongue Gauntlet

A tongue-aiming course west of the playground meadow. Walk off the meadow's west edge at x = -32 onto the trailhead deck. It treats platforms as targets: you aim, zip, kick, turn, and aim again, mostly in mid-air over a void. Falling below y = -6 returns you to the last checkpoint, and R does the same.

- Scene: `Game/Scenes/Levels/TongueGauntlet.tscn`, instanced at the end of `test_level.tscn`.
- Builder: `Tools/build_tongue_gauntlet.py`. Edit the builder and rerun it; it overwrites the scene.
- Check: `Game/Tests/TongueGauntletCheck.gd` drives the real player through every challenge.

## Visual language

| Look | Meaning |
| --- | --- |
| Pink (glowing) | Shoot this. |
| Gold stripe on a pink lip | Aim here to catch the ledge. Lower shots slide off. |
| Gold floor pad | Checkpoint. Pads are visual only, so they never block a ledge grab. |
| Floating number | Order of targets in the current challenge. |

## Challenges

| # | Name | What it asks | Why it can't be skipped |
| --- | --- | --- | --- |
| 1 | Lily Hops | Shoot the tops of four pink pads in a row, then the landing. Pad 3 drifts north/south (1.6 s each way), so lead the shot. | 7 m gaps from 2.6 m pads with each top 1 m higher. A jump-plus-dash might sneak one; the tongue is the intended route. |
| 2 | Slalom | Zip a wall, kick (Space), whip the camera about 90°, and shoot the next wall on the opposite side at the top of the kick. Repeat for five walls, then shoot the landing. | Opposite rows are 12 m apart, so the next wall is 12.7–13.2 m from the wall you're stuck to. Kicking toward it brings it to about 9–10 m. |
| 3 | Over the Top | Zip high on the pink wall and kick back. At the peak of the kick, shoot the hidden gold-striped lip behind the wall, then climb. | The wall hides the lip from the landing and from the wall itself. The lip is also 14+ m from the landing. Only the kick apex gives both line of sight and range. |
| 4 | Ricochet Shaft | Panels alternate south, north, south, rising 8 m each, then the summit lip. Every kick needs a 180° camera turn to see the next panel. | Each next panel is 13.7 m away from the one you're on, and 12.6 m from the deck. A kick apex puts it about 8 m away. |
| — | Long Way Home | A 19° walkable ramp from the summit back to the meadow, offset north so it never blocks shots. | — |

Checkpoints: GauntletStart, LilyHops, Slalom, OverTheTop, Summit. Flies: one floats mid-Slalom (fly through it on the kick off wall 3), one sits on top of the blind wall (ledge-grab it), and one is on the summit.

## Movement budget used

These are the current controller values; the course was laid out against them.

- Tongue: 12 m range from the mouth, set in `TongueGauntletPlay.tscn` and the check (the normal length is 8.5 m, which is what you get walking in from `test_level.tscn`), 70 m/s out, 20 m/s pull. Arrival zeroes momentum. Each pull refreshes the air dash.
- Wall kick: 12.5 m/s up and 9 m/s out, for about 3.3 m of rise and 4.7 m of push-out at the apex (about 0.5 s). The wall-slide window to press Space after a tongue lands you on a wall is 0.24 s.
- Ledge grab from a tongue pull: lips are 0.5 m deep and butted against the deck front, with the top flush. It catches when the tongue tip is about 0.3 m under the top. A tongue tip 0.8 m or more lower slides off, and so does a lip deeper than about 1 m.

## Player fix made while building this

`TongueGrapple.Fire` used to start the shot at the mouth. When the frog was pressed against a wall, the mouth sat about 1 cm inside that wall, so the ray ignored it and the tongue passed straight through. That let you shoot through any wall you were hugging. The shot now checks the segment from the body centre to the mouth first. If a wall is in the way, the tongue starts just in front of it.

## Ideas this course would benefit from

- **Slick surfaces** (built since: group `tongue_slick`). Mixing them with sticky pink would force kicks in places where a zip would otherwise do.
- **Moving and rotating targets** on longer paths. `ShuttlePlatform` already handles attaching to moving bodies.
- **Swing hooks** for when swinging lands. The Slalom gaps and the shaft are natural places to swap a wall for a hook.
- A **timer** from GauntletStart to Summit, to make the course a speedrun.
