# Game design

What we are building. **Decided** items came from the developer. **Proposed** items are starting points to test in greybox. **Open** items need the developer.

## The game in one paragraph

A single-player 3D platformer for Windows. A small frog explores bold, strange-looking zones. His tongue pulls him to walls and objects, swings him from hooks, and strikes enemies at close range. Each level holds several stars that take real work to reach, and more stars open more places.

## Pillars

Use these to settle arguments and cut ideas.

1. **The tongue does everything.** A new mechanic should use the tongue or change how you use it.
2. **Aim while moving.** The best moments chain a shot, a kick and another shot in the air.
3. **Dark look, fun game.** The style is moody and inked. The play, story and characters are energetic and fun, never scary.
4. **You can always read the jump.** Mood never hides where to land or what to shoot.

## Decided

| Topic | Decision |
| --- | --- |
| Hero | The frog. The ant is retired. |
| Core movement | Tongue first. No double jump. |
| Tongue on walls and objects | It attaches, and the frog flies to them. |
| Tongue on enemies | It pulls him to them. He lands on a small one, destroys it and bounces off, so enemies can be chained. Bigger ones are stunned first, so he can zip in or finish them. |
| First level | The [wharf](WharfLevel.md) |
| Water | For now, falling in returns him to the checkpoint. Swimming comes later. |
| Walls that refuse the tongue | Some walls cannot be attached to. |
| Tongue length | 7 m, about 4.7 times his body length. |
| Swing hooks | Rope play in the spirit of Donkey Kong. |
| Progress | Stars, as in Super Mario 64. Several per level; more stars open more places. |
| Health | Three hits. There are ways to get health back. |
| Defeat | The frog returns to the last checkpoint. No lives and no game over. |
| World structure | A simple overworld. Entering or using something in it loads a level, like the paintings in Super Mario 64 or the statues in Sunshine. |
| Zones | Each zone has its own theme (a fun zone or a Christmas zone, for example), all in the same visual style. The look is dark and stormy; the game is not scary or creepy. |
| Hero look | A Newfoundland frog: yellow sou'wester and red hand-knit sweater, as separate pieces over a bare body |
| Look | GameCube-style shapes and painted surfaces with the concept art's ink accents, set in a playful, larger-than-life Newfoundland. See [ArtDirection](ArtDirection.md). |
| Order of work | All mechanics in greybox first. |

## What the frog can do now

Run, jump with variable height, crouch, slide, long jump, turnaround skid into a side somersault, air dash, wall slide and wall kick, ledge grab and climb, and tongue pull. [Movement](Movement.md) covers part of this and is out of date in places; the values in `PlayerController.cs` and the player scene are the truth.

## Mechanics to build

### Tongue surfaces

What the tongue does depends on what it hits.

| Target | Result | Status |
| --- | --- | --- |
| Ordinary wall or object | Pulls the frog to it | Built |
| Slick wall | The tongue slips off. Put the solid shape in the group `tongue_slick` | Built; still needs its own sound, look and reticle |
| Swing hook | Attaches as a rope | To build |
| Small enemy | Pulls him to it; it is destroyed and he bounces off. Jump on the way in bounces higher | Built |
| Large enemy | Stun, opening it to a zip or finisher | To build |

Proposed: ordinary geometry stays attachable by default, so existing levels keep working and only slick surfaces need marking. The aim reticle should show which result the player will get before firing.

### Swing hooks

Proposed starting rules: hold the tongue button to stay on the rope; movement input pumps the swing; jump or release lets go and keeps the momentum; the air dash refreshes, as it does after a pull. Test rope length changes only after the basic swing feels good.

### Combat

Proposed starting rules for the first test:

- Same button and same aiming as movement. The target decides the result.
- Small enemy: one or two hits.
- Large enemy: a hit stuns it for about two seconds. During the stun, shooting it again zips the frog in, and landing on it does damage.
- Enemies clearly signal an attack before it lands.
- Stomping hurts weak enemies and bounces the frog up (decided).

The lineup of robots and animals is in [Enemies](Enemies.md).

### Health and defeat

Decided, not built yet:

- The frog has three health. Each hit takes one, and he is then safe for about 1.5 seconds.
- Falling out of the level costs one health and returns him to the last checkpoint. Today it costs nothing.
- At zero health he returns to the last checkpoint with full health, and nearby enemies reset. Collected stars are kept.
- Two ways to heal will be tried: a pickup, and drops from defeated enemies.

Proposed: flicker the frog while he is safe, without fast flashing, and show health through the frog as well as on screen, so it reads without color.

### Overworld and level entrances

Decided: levels are separate scenes entered from an overworld.

Proposed: every entrance works the same way underneath (a level to load, the stars it needs, and where the frog returns), so its look can change late without rebuilding anything. Start with a plain greybox entrance. Once the premise is set, pick one that uses the tongue, such as shooting an object that pulls the frog into the level.

### Signature platforming

Decided: the most fun so far, from the greybox tests, is the chain **shoot a small target, wall kick, turn, find the next target, shoot again**. Levels should build toward sections like this.

Decided: the tongue is also a safety net. A player who misses a jump can save himself with a good shot.

Leading choice, to confirm in greybox: **one tongue shot per time in the air.** A wall kick gives it back, because the frog has pushed off something. This stops spamming and makes each shot matter. The level still controls how forgiving a save is by what it leaves within reach.

Proposed details:

| Event in the air | Tongue shot |
| --- | --- |
| Shot misses, or bounces off a slick wall | Used |
| Shot pulls the frog to a wall | Used until he kicks off |
| Wall kick, landing or ledge grab | Given back |
| Letting go of a swing hook | Given back |
| Shot hits an enemy | Given back, so hits can be chained (decided) |

The frog should show whether his shot is ready, on his body as well as on the reticle. Also decide whether a tongue pull should keep refreshing the air dash, as it does today.

### Stars and places

Decided: every star is the reward for beating a challenge, and harder sections should feel more rewarding. Challenge types so far: beat an enemy, find a secret, beat a platforming section. More can be added.

- Each star has a unique ID, counts once, and stays collected.
- Opening a place checks the total number of stars earned. Stars are never spent.
- After a star, the player can keep playing. (Proposed)

## To try

- **Platforming on everyday objects.** The frog is frog-sized and the clutter of a place is the level, such as fish boxes, boats, tools and lobster pots on a wharf. See [ArtDirection](ArtDirection.md#the-little-stuff-is-the-level). Keep or drop it after a greybox test.

## Open

| Question | Needed by |
| --- | --- |
| Premise and story. Decided: an evil company is secretly turning animal people into robots, and the player finds out gradually (see [Enemies](Enemies.md)). The earlier music idea is dropped. They can never be saved. Not settled: why the frog cares | Before the first polished level |
| The villain who runs the corporation. Style: a huge, vain, funny 1990s cartoon boss. Reference for type only: Lawrence Limburger from *Biker Mice from Mars*; ours must be an original design | Before the first boss |
| Final name | Before any public page |
| How big everyday objects are next to the frog. 10 to 1 is proposed; compare it with 6 to 1 in greybox | Before building a zone from objects |
| How jumping, holding jump and aiming share a gamepad | With the gamepad bindings |
| Which Newfoundland places come after the wharf. Ideas are in [Zones](Art/Zones.md) | Before the style test |
| What the level entrances are | Before the style test; a greybox entrance is enough until then |
| Stars per level, and whether the player leaves after each | Star loop milestone |
| Whether the gold motes stay, and what they are for | After the star loop is playable |
| Upgrades and shops | Only if the game feels like it needs them |

## What remains of the old specification

[Dream_Platformer_SRS_v0.1.docx](Archive/Dream_Platformer_SRS_v0.1.docx) (1 November 2026) describes an ant, a Dream Bank hub, a missing girlfriend, Dreamworn enemies, and Cores and Fragments. All of that is dropped. These engineering requirements still apply:

- Playable offline, with no account.
- Gamepad and keyboard/mouse, with separate music and effects volume.
- Target 60 fps, with movement run in physics steps.
- Collectibles are never awarded twice. A failed save never destroys the last good one, and saves carry a version number.
- Never rely on color alone. No unavoidable strobing. Cutscenes can be skipped.
- Falling or losing never makes a star unobtainable.
