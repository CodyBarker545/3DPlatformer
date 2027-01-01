# Game design

What we are building. **Decided** items came from the developer. **Proposed** items are starting points to test in greybox. **Open** items need the developer.

## The game in one paragraph

A single-player 3D platformer for Windows. A small frog explores bold, strange-looking zones. His tongue pulls him to walls and objects, swings him from hooks, and strikes enemies at close range. Each level holds several squeezeboxes that take real work to reach, and more squeezeboxes open more places.

## Pillars

Use these to settle arguments and cut ideas.

1. **The tongue does everything.** A new mechanic should use the tongue or change how you use it.
2. **Aim while moving.** The best moments chain a shot, a kick and another shot in the air.
3. **Bright, fun world; eerie robots.** The world is colorful, chunky and crooked under a regular blue sky, and the play is energetic. The robots are cute with something a little wrong about them, and that is the only eerie part.
4. **You can always read the jump.** Mood never hides where to land or what to shoot.

## Decided

| Topic | Decision |
| --- | --- |
| Hero | The frog. The ant is retired. |
| Core movement | Tongue first. No double jump. |
| Tongue on walls and objects | It attaches, and the frog flies to them. |
| Tongue on enemies | It pulls him to them. He lands on a small one, destroys it and bounces off, so enemies can be chained. Bigger ones are stunned first, so he can zip in or finish them. |
| First level | The outport village, in its new [bay layout](BayChallenges.md). The wharf was the first one built and is set aside (29 December 2026) |
| Water | Salt water burns him, a freshwater frog, like lava: he leaps straight out and loses a third of his health. He goes back to the checkpoint only when all three are gone. Decided 29 December 2026, **not built**: today every fall in sends him back |
| Walls that refuse the tongue | Only shiny, pale company metal. Slime and ice hold ([LevelPieces](LevelPieces.md#the-wall-that-refuses-company-metal)). |
| Tongue length | 8.5 m, about 5.7 times his body length. |
| Swing hooks | His tongue sticks overhead and he swings on it, like a grapple beam. |
| Progress | Squeezeboxes (a placeholder for now), which work like the stars in Super Mario 64. Several per level; more squeezeboxes open more places. Older pages and research may still say "star". |
| Health | Three hits. There are ways to get health back. |
| Defeat | The frog returns to the last checkpoint. No lives and no game over. |
| World structure | A simple overworld. Entering or using something in it loads a level, like the paintings in Super Mario 64 or the statues in Sunshine. |
| Zones | **Only the first level is Newfoundland** (29 December 2026). Each zone has its own theme (a fun zone or a Christmas zone, for example), all in the same visual style. The look is bright, chunky and crooked, with no ink outlines; the game is not scary or creepy. |
| Rival | An ant who works for the company. The frog races him in every level (29 December 2026) |
| Hero look | A Newfoundland frog: yellow sou'wester and red hand-knit sweater, as separate pieces over a bare body |
| Look | A modern GameCube look: chunky, carved, crooked shapes, soft light and materials that clearly differ, in a playful, larger-than-life world. No ink. Locked 25 December 2026; see [ArtDirection](ArtDirection.md). |
| Order of work | All mechanics in greybox first. One agreed exception: finished art is tested in the village. |

## What the frog can do now

Run, jump (every press is a full jump, decided 24 December 2026), crouch, slide, long jump, turnaround skid into a side somersault, air dash, wall slide and wall kick, ledge grab and climb, and tongue pull. [Movement](Movement.md) covers most of this but not the air dash (Tab) or ledge grab; the values in `PlayerController.cs` and the player scene are the truth.

## Mechanics to build

### Tongue surfaces

What the tongue does depends on what it hits.

| Target | Result | Status |
| --- | --- | --- |
| Ordinary wall or object | Pulls the frog to it | Built |
| Slick wall | The tongue slips off. Put the solid shape in the group `tongue_slick` | Built, and the metal panels are modeled ([LevelPieces](LevelPieces.md#built-pieces)). Not yet in the levels, and still needs its own sound |
| Swing hook | Attaches as a rope | Built. Played 29 December: "Everything feels good now" |
| Small enemy | Pulls him to it; it is destroyed and he bounces off, high only if he jumps | Built |
| Large enemy | Stun, opening it to a zip or finisher | To build |

Proposed: ordinary geometry stays attachable by default, so existing levels keep working and only slick surfaces need marking. The crosshair stays one plain shape. A version that changed color and shape for sticks, enemy and out of reach was tried on 24 December 2026 and dropped by the developer as distracting: players should learn the range instead.

### Swing hooks

**Built 24 December 2026, played 29 December:** "Swing is fine", "Everything feels good now". Try it in `SwingYard.tscn`. Tuned values are in [Movement](Movement.md#tongue-swing).

**Decided 24 December 2026:** a plain swinging move that uses the tongue, like a grapple beam. The tongue is the rope. Feel references from the developer: [2D clip](https://www.youtube.com/shorts/JcBFIsp4LM4) (from 26 s), [3D clip](https://www.youtube.com/shorts/dVfgRBXflRM) (from 8 s).

**First version, keep it this simple:**

1. Aim at a hook overhead and fire. If it hits, the tongue sticks. **No holding the button** (developer).
2. He swings under it, carrying the speed he came in with. A shot from close by lets the tongue out to 6.5 m, so every swing is a big one (24 December 2026, after the developer found close swings stubby).
3. **Space (jump) lets go** (developer) and he flies off with the speed he has. The dash and tongue are ready again.

**Added 27 December 2026, asked for by the developer, built and played:**

- **Momentum:** the speed and direction he arrives with carry into the swing, also from the side or partway through.
- **Steering:** the way he moves speeds him up, against it slows him and turns him back, sideways turns the swing. With nothing held it just swings on.
- **Range, "for now":** left mouse held pulls him up, right mouse held lets him down.

The camera stays level.

**Ideas for later:** more things to swing from (beams, crane hooks, buoys, flying robots).

### Combat

Proposed starting rules for the first test:

- Same button and same aiming as movement. The target decides the result.
- Small enemy: one or two hits.
- Large enemy: a hit stuns it for about two seconds. During the stun, shooting it again zips the frog in, and landing on it does damage.
- Enemies clearly signal an attack before it lands.
- Stomping hurts weak enemies and bounces the frog up (decided). **Jump as he lands and he goes high; do not, and it is only a short bounce** (developer, 24 December 2026). The same goes for enemies his tongue pulled him to.

The lineup of robots and animals is in [Enemies](Enemies.md).

### Health and defeat

Decided. All built; healing is built to try and not approved:

- The frog has three health. Each hit takes one, and he is then safe for about 1.5 seconds.
- Falling out of the level costs one health and returns him to the last checkpoint. Water gets [its own rule](#decided).
- At zero health he returns to the last checkpoint with full health, and nearby enemies reset. Collected squeezeboxes are kept.
- On screen it is one simple circle in the top right corner, split in three. A hit takes a third away.
- Two ways to heal are being tried: a pickup, and drops from defeated enemies. Each gives back one third. Both are **built to try, not approved**, and only the big playground has them ([details](BigPlayground.md#healing)).

Built: a hit flashes him, then he blinks for exactly as long as he is safe, under three times a second (`HitBlink.cs`). Only the robot that landed the hit shows off about it.

Proposed: show health through the frog as well as on screen.

### Overworld and level entrances

Decided: levels are separate scenes entered from an overworld.

Proposed: every entrance works the same way underneath (a level to load, the squeezeboxes it needs, and where the frog returns), so its look can change late without rebuilding anything. Start with a plain greybox entrance. Once the premise is set, pick one that uses the tongue, such as shooting an object that pulls the frog into the level.

### Signature platforming

Decided: the most fun so far, from the greybox tests, is the chain **shoot a small target, wall kick, turn, find the next target, shoot again**. Levels should build toward sections like this.

Decided 29 December 2026: **the platforming gets a little harder,** because the tongue can grab almost any platform. Early challenges stay very easy, later ones ask more.

Decided: the tongue is also a safety net. A player who misses a jump can save himself with a good shot.

Decided: **one tongue shot each time he is in the air.** A wall kick gives it back, because the frog has pushed off something. This stops spamming and rewards the shot and the timing of the jump. The level still controls how forgiving a save is by what it leaves within reach.

| Event in the air | Tongue shot |
| --- | --- |
| Shot misses, or bounces off a slick wall | Used |
| Shot pulls the frog to a wall, even if fired from the ground | Used until he kicks off |
| Wall kick, landing, ledge grab, or being set down on top of something | Given back |
| Catching a swing hook | Given back |
| Shot hits an enemy | Given back, so hits can be chained (decided) |

With no shot left, a click gives a small hop of his hat and a dry pop; the crosshair never changes. **Open:** whether his body should show it before he tries. Also decide whether a tongue pull should keep refreshing the air dash, as it does today.

### Squeezeboxes, coins and places

Decided: **the small one is a company coin,** the same in every level, not a Newfoundland thing (27 December 2026, in place of a glowing fly). The developer: "its about company i think part of the story is he is out collecting money". That is a thought, not settled story. **On it is the company's own money sign:** a letter that starts in soft curves and ends in hard corners, with two short bars top and bottom. It hints at living things turned into machines; never explain it in the game. See [the coin](Images/coin-frog.jpg).

Decided: **the big one is a squeezebox** whose bellows light up. **Coins are hints, never a line to the end.** They lead players toward the objective, or a secret, without telling them: about three point at the next platform, one marks where to turn or look up, and there are none where the way is plain. He takes one by touch or by snapping it up with his tongue. The squeezebox needs a touch. It hangs shut and dark with flies circling it, they fly in, its bellows light up and open wide, and it stays lit and keeps breathing. **Later:** he pulls out his ugly stick and they play a short jingle together. What coins are worth is **Open**.

Decided: every squeezebox is the reward for beating a challenge, and harder sections should feel more rewarding. Challenge types so far: beat an enemy, find a secret, beat a platforming section. More can be added.

- Each squeezebox has a unique ID, counts once, and stays collected.
- Opening a place checks the total number of squeezeboxes earned. They are never spent.
- After a squeezebox, the player can keep playing. (Proposed)

## Open

| Question | Needed by |
| --- | --- |
| Premise and story. Decided: an evil company is secretly turning animal people into robots, and the player finds out gradually (see [Enemies](Enemies.md)). The earlier music idea is dropped. They can never be saved. Not settled: why the frog cares | Before the first polished level |
| The villain who runs the corporation. Style: a huge, vain, funny 1990s cartoon boss. Reference for type only: Lawrence Limburger from *Biker Mice from Mars*; ours must be an original design | Before the first boss |
| Final name | Before any public page |
| How big everyday objects are next to the frog. 10 to 1 is proposed; compare it with 6 to 1 in greybox | Before building a zone from objects |
| How jumping, holding jump and aiming share a gamepad | With the gamepad bindings |
| What the levels after the first are themed on; they are not Newfoundland. | Before the second level |
| What the big collectible is. **The squeezebox is a placeholder** (29 December 2026) and stays until there is a new design | Before its final art, sound or celebration |
| What the level entrances are | Before the style test; a greybox entrance is enough until then |
| Whether the player leaves the level after each squeezebox. How many: at least 8 plus one for all the coins; the bay aims for about 15 ([decided](Decisions.md) 27 December 2026) | When saving and the overworld get built |
| Upgrades and shops | Only if the game feels like it needs them |

## What remains of the old specification

[Dream_Platformer_SRS_v0.1.docx](Archive/Dream_Platformer_SRS_v0.1.docx) (1 November 2026) describes an ant, a Dream Bank hub, a missing girlfriend, Dreamworn enemies, and Cores and Fragments. All of that is dropped. These engineering requirements still apply:

- Playable offline, with no account.
- Gamepad and keyboard/mouse, with separate music and effects volume.
- Target 60 fps, with movement run in physics steps.
- Collectibles are never awarded twice. A failed save never destroys the last good one, and saves carry a version number.
- Never rely on color alone. No unavoidable strobing. Cutscenes can be skipped.
- Falling or losing never makes a squeezebox unobtainable.
