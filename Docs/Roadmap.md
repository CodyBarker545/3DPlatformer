# Roadmap

What we are building and what comes after. Milestones are finished when their exit test passes, not on a date. Rewritten 23 December 2026 with the developer, because the old order no longer matched the work.

**How we pick work:** follow the fun. The developer brings what excites him that day, and the orchestrator keeps this page true around it. A swap is fine; losing track is not, so anything set aside goes under **Set aside**.

## Now: the big playground

Back to how the game feels. One big, cool greybox place holding every move and many platforming challenges, where new ideas get worked out. The [challenge](ChallengeCourses.md) and [retro](RetroChallenges.md) levels taught us the most, so it grows from what was fun there.

1. [ ] **Tongue swinging.** Built 24 December 2026 in `SwingYard.tscn` and the big playground. The developer finds it fun for a first try; close swings were fixed that day. **Must be in.** Rules are in [GameDesign](GameDesign.md), "Swing hooks".
2. [ ] **Healing.** A pickup and enemy drops, both built 24 December 2026; play both and keep what works.
3. [ ] **Enemy spawn menu.** Built 24 December 2026 as F4, waits for the developer to try it. Also goes to stations and compares the ways to heal.
4. [ ] **The place itself,** built and checked 24 December 2026 as [BigPlayground](BigPlayground.md). The developer likes it and how it all connects; the questions on its page are still open.

**Exit:** the developer messes around in it for ten minutes without being asked to, and swinging for its own sake is fun for five.

## Beside it

- **Outport village:** the next level. [The bay, the rooftop chain and the lighthouse climb](VillageLevel.md) are built in greybox and wait for a playtest. Then goals 3, 4 and 5.
- **[Feel issues](FeelIssues.md):** twelve things that get in the way of the fun, worst first. The camera and the facing after a fall are built and wait for a playtest.
- **Lobster boss:** the harder version is built and waits for a playtest. The 16 m model with moving parts is built and waits for the developer's eye. Putting it into the fight has not been started: the developer said "Not yet". See [BossLobster](BossLobster.md).
- **Effects:** the first four are liked and need improving. See [Effects](Effects.md).
- **Art:** the look is locked as modern GameCube, with depth ([ArtDirection](ArtDirection.md)). The wharf corner is built in it and waits for a color choice; the village is next, one patch at a time ([art plan](ArtPlan.md)). The new red shed's shape is approved and its paint waits.

## Next

- **Tongue surfaces:** a sound and look for slick walls. No crosshair feedback (tried and dropped).
- **Gamepad:** a control plan, then stick aiming.
- **Star loop:** a small overworld with a way into a level and back, a count, one door, save and load, pause menu.
- **Greybox verdict:** at least three people play without help. Keep, change or cut each mechanic.

## Set aside

- Wharf art: sunny water, the other test looks, and the gaps in [WhatsMissing](Art/WhatsMissing.md).
- Bell checkpoint and jam jar in 3D, bouncy things, breakable crates.
- Music, swimming, explosions, hurt and defeat animations.
- First polished level, then more zones.

**Squeezebox celebration:** when he wakes a squeezebox, he pulls out the ugly stick and plays along to a short jingle.
- A celebration clip that starts from the ugly stick idle he already has, 3 to 4 s, and skippable so it never slows a replay.
- The squeezebox opens and closes in time with the tune. It can already squeeze: set `open` through `LanternReward.cs`.
- One original jingle for accordion and ugly stick. Nothing from `SourceAssets/Music`.
- Decide then: does the camera turn to face him, and does each level get its own tune?

## Known check failures

- `PlaygroundTraversalCheck`: Sluice Crossing needs a 12 m tongue, and the normal length is 8.5 m. The check stops there, so the rest of that course is untested. On the upper spur he also grabs the tall plinth from the small offset landing, and the plinth itself needs a jump and ledge grab since wall kicks steer back less. It needs changes to the developer's own `test_level.tscn`.
- `RetroChallengesACheck`: in `Retro6_TickTockClock.tscn`, two swinging bobs lost their `SwingDegrees` (40 on `B1/Bob`, 24 on `B3/Bob`).
- `LobsterBossRuntimeCheck` fails now and then, at random.

## Not now

Shops, upgrades, more bosses (the [lobster](BossLobster.md) was moved up on 23 December 2026), cutscenes, extra characters, other platforms, multiplayer. Move one up only by recording it in [Decisions](Decisions.md).
