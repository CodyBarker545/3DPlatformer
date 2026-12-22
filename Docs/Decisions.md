# Decisions

Newest first. Add an entry when a choice would be expensive to reverse or someone will ask why. Don't rewrite old entries; add a new one that replaces them.

## 22 December 2026: Wharf props and first playtest

Decided by the developer:

- **The boat is the red one,** design 1. All 16 wharf props were made in 3D with Meshy (560 credits).
- **The row of round mooring posts is gone** from the wharf. He didn't like that path.
- **A jump off something moving keeps its speed,** and a held ledge takes the frog along.
- **A little aim help near enemies,** "not too much": the shot bends onto an enemy up to 5 degrees off the reticle. `AimHelp` on the tongue, also in the F1 menu.

Chosen while building, easy to change: the hoist waits for him; a kick off a still wall ends the ride's speed.

## 22 December 2026: Sound effects start now

The developer asked for sound effects in the game, matched to the animations. This replaces "sound waits for milestone 7" for effects; music is still to come. The first set is synthesized by script and can be replaced by recordings file for file.

## 22 December 2026: The first level, and zipping to enemies

Decided by the developer:

- **The tongue pulls the frog to an enemy, and he can jump off it.** This gives the bounce for chaining enemies, and replaces the older rule that the tongue only hits them. Stomping also kills.
- **The wharf is the first level:** boot, boxes, pots, boat, wet tubs, buoys, hoist, star under the wooden cod. Greybox first.
- **Falling in the water returns him to the checkpoint for now.** Water gets coded later.
- **Wharf weather: the storm has just passed.**
- **Real places are only a reference for the look.** The level has to be fun to play first.
- **Meshy draws the wharf props, the developer picks, then Meshy makes them in 3D.**
- **Stapler: left design. Desk Fan: middle. Coffee Machine: left.** Models only; the developer comes up with their gameplay.

Chosen while building, easy to change: he bounces off by himself on arrival, and holding or tapping jump on the way in bounces him higher.

## 22 December 2026: After the first playtest

Decided by the developer:

- **Wall kicks commit him away from the wall,** like the long jump. Left and right are easy; going back is hard. One wall can't be climbed by kicking.
- **The run becomes a bounding hop-run:** springy strides with air between steps, upright but clearly a frog.
- **The main idle is tapping along to a tune.** Extras: a step dance, playing the spoons, and playing an ugly stick.
- **The sweater becomes one joined garment** with a few big sculpted folds.
- **The company turns animal people into robots,** and the player finds out gradually: stronger robots show more of the animal. Beaten robots blow up, and the ending asks how many the player destroyed. They can never be saved. This replaces the idea of a company taking the edge off music. The frog keeps his Newfoundland music and dances.
- **The "never creepy" rule now allows an eerie robot look and this dark turn in the story.** Acting and moment-to-moment play stay funny and energetic.
- **Minions are robots and animals, and the animals boss the robots.** Weak ones come in groups with trickier ones mixed in, and return later in harder versions. Stomping hurts weak ones. See [Enemies](Enemies.md).
- **The tongue reaches 7 m,** about 4.7 body lengths, settled in the Enemy Yard. It was 12 m.
- **Meshy makes the Clocker,** from the middle design on the second concept sheet. Plain shapes are only for testing.
- **Robots are the company's pointless little office objects, played as corporate slaves:** overworked, loyal and badly treated. The developer comes up with the gameplay for the new ones.
- **The Stamper is the right design on his sheet.** He smacks the ground so hard that his legs whip up flat and his feet dangle, then he drops back down. The smack sends out a shock wave to jump over.
- **The frog's hands get finger bones** so he can grip things.
- **The Lookout is the left design on his sheet:** the droopy hat-brim lamp with one sleepy eye, one bent propeller and a dangling plug. Meshy makes him in 3D.

Still open: how jumping and aiming share a gamepad.

## 22 December 2026: Art direction and how the studio runs

Decided by the developer:

- **A wharf corner replaces the puppet theater** as the art test.
- **Ink lines on key things only:** the frog, enemies and edges he can land on.
- **Light and weather change by zone.**
- **Props are chunky and slightly bent.**
- **Claude Code does most of the work; Codex is mainly for concept images.**
- **The orchestrator asks at key points:** design choices, credits, commits and playtests.
- **Only the developer calls something finished, after playing it.**
- **The orchestrator offers to commit after each checked job** and waits for a yes.

## 22 December 2026: The little stuff is the level

From the developer, as a direction to try:

- **Platform on the small things in a place,** such as fish boxes, boats, tools and lobster pots on a wharf. The place itself is the setting.

Still open: the scale of objects next to the frog, and whether the wharf is the first zone.

## 22 December 2026: Music builds up as you play well

Decided by the developer:

- **The band joins in.** One looping tune, split into parts. More instruments join as the frog moves faster and chains tongue moves, and drop out when he slows down. This is option A in the [sound plan](SoundPlan.md).

- **Sound work waits.** No effects or music are made for now; it stays at milestone 7 in the [roadmap](Roadmap.md).

Not decided: original or traditional tunes, and whether tongue hits also add musical licks.

## 22 December 2026: The hand-built frog is rejected

Decided by the developer:

- **`FrogGameCube` is not used.** The hat and sweater lost their feel and he no longer felt like the same character.
- **Meshy makes the game's 3D models.** Blender is for cleanup, fitting, rigging, baking and simple pieces. Ask the developer before spending credits.
- **The frog's hat is his original hat, rebuilt at higher detail in Blender,** with an anchor badge. Meshy's two hat pictures missed its shape.
- **Generate the new frog with Meshy,** true to the original `FrogHero`, which also came from Meshy.
- **Give him real frog skin:** ridges, wrinkles and a wet, glossy finish, sculpted and baked in Blender. Normal and roughness maps are now allowed on him.

Still wanted: separate clothes, a real mouth and jaw, up to about 8,000 triangles.

## 21 December 2026: Newfoundland replaces punk/metal

Decided by the developer:

- **The Newfoundland direction covers the whole game,** not only the frog. Punk and metal are dropped as a theme because they were hard to design for. This replaces "punk/metal details" in the studio setup entry.

Still true: GameCube shapes, ink accents, the stormy palette, and a fun tone. Specific places, enemies and music are proposals until the developer picks them.

## 21 December 2026: The Newfoundland frog

Decided by the developer:

- **The hero is the Newfoundland frog,** with the yellow hat and red sweater. The punk frog is no longer used. This replaces "Two frog designs continue side by side".
- **Raise him to late-GameCube detail,** with clothes separate from the body and a real mouth and jaw that hides the tongue.

The punk frog's files stay on disk. Nothing was deleted.

## 21 December 2026: Tone

Decided by the developer:

- **The dark look is only a look.** The game is not scary or creepy. This replaces any earlier wording about an eerie game.

Leading story idea: an evil corporation is trying to take the edge away from music.

## 21 December 2026: Tongue shots and stars

Decided by the developer:

- **Every star rewards beating a challenge:** an enemy, a secret, a platforming section and so on.
- **Hitting an enemy in the air gives the tongue shot back,** so hits can be chained.

Leading choice, to confirm in greybox: one tongue shot per time in the air, given back by a wall kick. It stops spamming.

## 21 December 2026: Health, defeat and overworld

Decided by the developer:

- **Three hits, with ways to regain health.** The classic, simple choice.
- **A hit is followed by about 1.5 seconds of safety.**
- **Falling out of the level costs one hit.** Check in playtests that this isn't too harsh on the tongue courses, which hang over a void.
- **Defeat returns the frog to a checkpoint.** Health refills, nearby enemies reset and stars are kept. No lives and no game over.
- **Try two ways to heal:** a pickup, and drops from defeated enemies.
- **A simple overworld where entering or using something loads a level,** like Mario 64's paintings or Sunshine's statues. What the entrances look like is still open.
- **Two frog designs continue side by side.** The one that works best stays.

## 21 December 2026: Studio setup

Decided by the developer:

- **The ant and Dream Bank story are dropped.** Start fresh with the frog; the premise is decided later.
- **Tongue first, no double jump.**
- **The tongue pulls the frog to walls and objects but strikes enemies.** Hits damage small enemies and stun big ones. Add walls it cannot attach to, and swing hooks for rope play.
- **Stars open new places, as in Mario.** Details settle as the story develops. Upgrades and shops depend on how the game feels.
- **Themed zones in one eerie style.** The puppet theater was an example of the art direction, not the setting.
- **Blend the two art references:** GameCube shapes and painted surfaces with the concepts' ink accents, palette and punk/metal details.
- **All mechanics in greybox before a polished level.**
- **Sound has not started.** Ignore the recordings in `SourceAssets/Music`.
- **Part-time, using free tools** and the $20 Claude and Codex plans.
- **Split Claude and Codex by strength and token cost,** based on research. See [Workflow](Workflow.md).

Chosen during setup, easy to change:

- Shared instructions live in `AGENTS.md`, which Codex reads directly and `CLAUDE.md` imports.
- Role knowledge lives in `Docs/Studio/`, so both tools learn from the same files.
- Engine checks run in fixed-step mode by default. Results matched real time, and the full run fell from 128 to 21 seconds.
