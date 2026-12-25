# Asset list

**Newest plan, 24 December 2026:** [LevelPieces](LevelPieces.md) has what every piece means and the next batch to make.

What the game still needs beyond the wharf, most useful first. Written 22 December 2026 as a **proposal**; the developer picks what gets made. Meshy costs 9 credits for a concept sheet and 35 for a 3D model, and every spend needs the developer's yes. Things marked "own work" cost nothing.

## 1. Every level needs these

Today these are plain shapes or missing.

| Asset | Why | Made with | Depends on |
| --- | --- | --- | --- |
| The squeezebox, the big collectible | The main reward. Its bellows glow once the flies go in. Black and gold, picked by the developer and in the game (`LanternReward.tscn`) | Meshy, 22 December 2026. One piece; a shader squeezes the bellows | Built, waiting for a playtest |
| Orca Girl, who waves beside the squeezebox in the loft | A friendly face at the reward. See [Orca Girl](OrcaGirl.md) | The developer's own model, readied in Blender, no credits | Built, waiting for the developer to look and to be placed |
| The fly, the small collectible | A trail that leads players toward the objective without telling them. Built from simple shapes (`Fly.tscn`) | Own work | Nothing |
| Healing pickup | Nothing refills the life circle except a defeat | Meshy, or own work if simple | Which food or object |
| Checkpoint | Today a flat gold pad | Meshy | Nothing |
| Swing hook | Planned move with no object yet | Own work | The swing being coded |
| Tongue target | Pink patches today. One clear object that means "shoot me" | Own work | Nothing |
| Moving platform, and its rail or rope | Players must read that it moves, and where to | Own work | Nothing |
| Bounce object | A springy thing for height | Meshy | Whether bounce pads are wanted |
| Signs and arrows | Replace the floating text | Own work | Nothing |
| Star door and level entrance | The overworld loop | Meshy | What entrances are (open) |

## 2. The frog

| Asset | Why | Made with |
| --- | --- | --- |
| Hurt and tumble clips | A hit has a sound and nothing else to see | Animator, own work |
| Defeat and get-up clips | Same, for the last hit | Animator, own work |
| Got-a-star dance | The reward moment. The step dance could be reused | Animator, own work |
| Swing and swim clips | When those moves are coded | Animator, own work |

## 3. Enemies

Built: Clocker, Lookout, Stamper. Modeled only: stapler, fan, coffee machine.

- **Shutter:** drawings are done and wait for a pick. It teaches "the tongue bounces off".
- **Sorter:** needs drawings.
- **Rat clerk:** the first animal, and the first boss of robots. It needs a skeleton, so it is more work than a robot.
- **One large enemy** to stun and finish. Then the villain, once designed.

## 4. A reusable building kit

Painted in the same way as the wharf, so new levels go faster.

- Plank walkways: straight, corner, ramp, broken end, narrow beam
- Posts, braces, railings, ladder, stairs
- Rocks to jump on: small, tall, flat-topped, arch
- Cliff pieces and ground with a grass edge
- Roofs and wall panels he can climb and kick between
- Barrels, crates and sacks that break
- Trees, bushes, grass clumps

### Platform objects for any level

Drawn 22 December 2026, one design each, 36 credits: `Docs/Images/platform-concepts.jpg`, sheets and prompts in `SourceAssets/Props/Platforms/`. **The four Meshy ones are built** (22 December 2026) in `Game/Assets/Props/Platforms/`, with collision and paint; try them in `Game/Scenes/Levels/PropYard.tscn`. Dory 6 m long and 1.8 m high, mattress 4 x 2.9 m and 1.3 m high, woodpile 6.5 m high, chimney 7 m high. **The Blender ones are built too**, by `build_simple.py`, as single objects: the developer does not want stacks. The four that ride are scenes in `Game/Scenes/Props/`; set their travel, time or swing there. Wood paint sits in vertex colours, so a new colour is one line in the script. Give each a fixed size that fits his jumps, so it can replace a grey block.

| Use | Meshy, 35 credits each | Blender, own work |
| --- | --- | --- |
| Stand on | Upturned dory | Big crate, single pallet, cable spool, single lobster pot |
| Ride | | Cargo platform on a hook, barrel raft, rail cart, plank swing |
| Climb and kick | Woodpile, brick chimney | Pile up the single pots and crates in the level |
| Bounce and break (not coded yet) | Mattress | Net trampoline, single tire, cracked crate |

Mostly own work in Blender. Meshy is better kept for objects with character.

## 5. Effects

| Effect | Used for |
| --- | --- |
| Landing and running dust, skid dust | Weight |
| Hit star | Bumps and stomps |
| Tongue splat, and a slip spark on wet things | Shows hold or refuse |
| Star and pickup sparkle | Reward |
| Better robot explosion: springs, bolts, smoke | Asked for earlier |
| Waves and spray | A livelier sea |

All own work.

## 6. On screen

Done: the life circle. Still to come: fly and squeezebox count in the same inked style, a reticle that shows hold or refuse before he fires, pause menu, title screen, screen fade for a defeat, button pictures for keyboard and gamepad.

## 7. Sound

Have: frog, tongue, robots, wharf wind and water. Missing: footsteps by surface, last-hit and refill sounds, star fanfare, menu clicks, moving platform creaks, and all music.

## Suggested first batch

**Drawn, waiting for a pick (checkpoint and healing; the star became the squeezebox):** three designs each in `SourceAssets/Props/General/`, shown together in `Docs/Images/rewards-concepts.png`.

Star, checkpoint and healing pickup. They appear in every level, and the star loop and the life circle both wait on them. Pictures are 27 credits, then 105 for the three models.
