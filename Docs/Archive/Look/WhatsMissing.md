# What is missing in our game

Part of the [art direction](../../ArtDirection.md). Researched 23 December 2026 from fresh pictures of the wharf, taken with the game's own camera. **Nothing here is decided.**

**Since then (25 December):** dust, splats and hit stars were built in `StyleTest.tscn` only ([Effects](../../Effects.md)). The robots' paint and light for the frog in shade were tried in test looks, not in the game. The orca girl now stands near the squeezebox. The rest is still missing. What comes next is in the [art plan](../../Art/FrogStandard.md).

## The verdict

The place looks good. What is missing is **life and answer**. The frog lands from 9 m and nothing puffs. He finishes the level and just stands there. The robots are small and grey, so they get lost. Apart from the frog and the robots, nobody lives on the wharf and little moves but the sea. Meanwhile the loudest things on screen are leftovers from greybox: yellow squares and floating words. We have spent our effort on surfaces. Another round of paint, sky or ink would help least. The next gains are in what happens when he **does** something.

## The gaps, biggest first

Sizes are guesses: small is an evening or two, medium one to two weeks, large more.

### 1. His moves leave no mark

![Landing with no dust, and a robot bursting into grey balls](../../Images/missing-impact.jpg)

- **What we saw:** no dust on running, jumping or a 9 m landing. A beaten robot becomes plain grey balls and cubes. In the code, only a robot bursting, the Stamper's ring, a splash in the water and his blink when hurt show anything. No camera shake or change of view was found.
- **We already knew:** [Effects](../../Effects.md) lists landing dust, tongue splat and hit flash as "priority 1". They were never built.
- **Why it matters:** you do these things hundreds of times. This is where "fun and bouncy" is felt.
- **Who solved it:** *Super Mario Odyssey*. Its effects artist says effects are the glue between things that touch: a small white puff as Mario runs, stars when his cap hits. The closer to Mario, the more cartoon the effect; the farther away, the more real [1][2].
- **What we would do:** flat, ink-edged puffs in cream and violet-grey. A small one per jump, a ring for a hard landing, dust for a skid, a splat where the tongue sticks, and a star shape on a hit. Robots burst into springs, cogs and punch cards. Use `CPUParticles3D` scenes started by signals from the player (he already sends one for a jump and one for a bounce), plus a squash of the frog's picture, never of his solid shape. Shake only on the biggest hits, with an off switch.
- **Size:** medium; the first four effects are small.
- **You would see:** every landing has weight, and you can tell a hop from a big drop with the sound off.

### 2. The robots do not stand out

![Small grey robots on the deck and boat](../../Images/missing-robots.jpg)

- **What we saw:** blur the picture and the frog stays, but the robots vanish. On the main deck the Clocker and his shadow cover about 0.2% of the screen; the frog covers 1.3%. On the boat a robot's brightness is 0.24 and the shade behind him 0.34, both grey. Only a small yellow eye helps, and yellow is also the flies and the windows.
- **Why it matters:** they are the joke and the danger. You liked the Clocker up close, but at playing distance nobody sees him.
- **Who solved it:** *Team Fortress 2*. Each character was checked as a plain black shape, and the world is mostly muted with small spots of strong color [3].
- **What we would do:** keep the models. Paint the bodies a paler office enamel, make the eye bigger and brighter, and give each kind one clear part that sticks out. Then try them 1.3 times larger. Being larger changes how they play, so test it apart.
- **Size:** small for paint and eye, medium for size.
- **You would see:** you spot a robot, and which kind, from across the deck.

### 3. The wharf stands still, and nobody lives there

![Orange marks everything that changed in one second](../../Images/missing-life.jpg)

- **What we saw:** standing still for one second, only 2 to 5% of the picture changed in these three views, and part of that was the frog himself. Flags, nets, gulls and spray do move, but they are small or far away. The boat, lamps and two of the three buoys are frozen. There is no person, animal or sign of work half done.
- **Why it matters:** a fun place feels busy before you touch it.
- **Who solved it:** *Astro Bot Rescue Mission* made nearly every object answer a touch or a punch [4]. *Spyro Reignited* gave its dragons jobs and stories, and its grass moves with his tail [5]. *Odyssey*'s artist says petals on the wind turn a still picture into time passing [2].
- **What we would do, cheapest first:** laundry on a line, smoke from the far sheds and gulls that sit on posts and fly off when he comes near. Next, lamps, buckets and ropes that swing when he bumps or licks them. The boat should rock in looks only, because he walks on it. Then one or two animals doing a job, such as a puffin mending a net. Cloth and birds can move by shader, which is cheap [6].
- **Size:** small for the first three, medium for bumping, large for animals.
- **You would see:** stand still for five seconds and there is something to smile at.

### 4. Greybox leftovers are the loudest things

![Yellow squares, floating words, and ropes tied to nothing](../../Images/missing-placeholders.jpg)

- **What we saw:** in the blur test the flat yellow checkpoint square beats the frog. Signs are words floating in the air, and they slide past his face as he jumps. The counter is plain white text that is lost against clouds and the pale tubs. The buoys hang on ropes that end in empty sky, and the flume floats with no posts.
- **Why it matters:** they say "unfinished" in every picture, however good the paint is.
- **Who solved it:** *Sea of Thieves* moved to almost no screen text, so players look at the world instead [7]. That is a studio article, not advice on lettering. The rest is our own reading.
- **What we would do:** a small painted checkpoint, such as a lamp on a post that lights up. Hand-painted boards for signs. A fly picture and a number in the same cream-and-ink as the life circle. A crane beam for the buoys and posts under the flume, which must not open a shortcut.
- **Size:** small each, medium together.
- **You would see:** no flat yellow, no floating words, and the eye goes to the frog.

### 5. The frog loses his color in shade

![The hat in sun, on the boat, and between the pots](../../Images/missing-shade.jpg)

- **What we saw:** in sun his hat is bright yellow (255, 229, 54). In shade it is olive (116, 108, 37), less than half as bright. His sweater turns brown. Much of the route is in shade: the boat, between the pots, the flume.
- **Our old note was too kind:** it said he is always found in a second. That was true in sun.
- **Who solved it:** *Team Fortress 2* lights its characters by special rules so they stay clear in difficult light, and lets shade go cool instead of black [3].
- **What we would do:** for the frog only, make shade lighter and keep more of its color. One or two settings in his own shaders. The wharf's shade stays as you picked it.
- **Size:** small.
- **You would see:** a yellow hat everywhere.

### 6. The best view is hidden, and the middle of the deck is empty

![The main deck, the start, and the start with the camera tilted up](../../Images/missing-stage.jpg)

- **What we saw:** the start has a wonderful picture: the giant cod on the tall red shed. The camera's usual tilt cuts the cod off, and a sign has to tell you about it. On the main deck, half the screen is bare boards. From the shed's porch, the view beyond the wharf is empty sea.
- **Who solved it:** *Ghost of Tsushima* used tall landmarks, with smoke or birds to draw the eye, and cleared trees that blocked them. Players should see something that calls them at least every 30 seconds [8].
- **What we would do:** start the level with the camera tilted up at the cod, then let it settle. Add gulls or a flag around the cod. Put clutter in groups along the **edges** of the deck, never as pattern on the floor, because a quiet floor protects your eyes. Give the porch something to look at: a lighthouse, an iceberg or another boat.
- **Size:** small for the camera, medium for the rest.
- **You would see:** you know where you are going before you read a word.

### 7. Winning feels like nothing

![He touches the squeezebox and stands there](../../Images/missing-reward.jpg)

- **What we saw:** the squeezebox wakes nicely. The frog stands with his back to us in an empty room. No dance, no burst, no camera move.
- **Who solved it:** *Astro Bot Rescue Mission* ends its levels with the bots celebrating, both cute and cheeky [4].
- **What we would do:** the camera swings round to his face and he plays the ugly stick he already has. The flies burst out and the loft windows light up. Three seconds, and you can skip it. The [roadmap](../../Roadmap.md) already asks for this clip. Dress the loft so it looks like somewhere a party could happen.
- **Size:** medium.
- **You would see:** a reason to do it again.

## Almost free: smooth the jagged ink

![Jagged ink now, and with smoothing on](../../Images/missing-jagged.jpg)

(Fixed 25 December: smoothing is on.) Edge smoothing (MSAA) was off, so every ink line has stair steps. The picture on the right is our game with 4x smoothing on, and nothing else changed. It cost 0.5 ms a frame at 1080p on this PC (2.0 to 2.5 ms; 60 frames a second allows 16.7). [Rendering](../../Art/Rendering.md) listed it and it was never done. It may also calm the shimmer that bothers your eyes, but we have not measured that. It does not smooth cut-out pictures such as the nets [9].

**It is not a fix for eye strain.** Measured with `Tools/measure_flicker.gd`, smoothing lowered flicker by only 1% along the deck (2.82 to 2.79) and 4% across it (8.50 to 8.14). It makes lines cleaner. The clean cel shaded look lowers flicker far more.

## Already working: do not touch

- **The red boat,** and the shed beside it.
- **The painted wood, worn teal and rope.** They hold up even close to the camera.
- **The frog's shape and outline.** In the sun he is the first or second thing you see.
- **Near, middle and far.** Pale cliffs sit behind strong props, and they stay apart in black and white too.
- **The crooked shapes, blue sky and quiet floor.** You picked them.
- **Sunny water** makes the boat and plank stand out more than the dark sea does, to our eye. It is still your pick.

## Ignore for now

- **More styles, skies or ink.** Two rounds were the limit, and you picked.
- **Making the whole wharf darker.** Our old notes called this the biggest gap. It is not any more: the darkest tones went from 0.26 to about 0.20. The middle is still light (about 0.60), but that comes with the sunny sky you chose. The two were measured a little differently, so read them as rough.
- **Big curling waves, baked light, reflections and a new renderer.** Much work, little seen while playing.
- **Color grading.** Wait until there is a second zone to tell apart.
- **More detail on props.** They are ahead of everything else.

## First step: one before-and-after test

**Four effects on one key.** Landing dust, running and skid dust, a tongue splat and a hit star, in `StyleTest.tscn`, with a key that turns them all on and off. The wharf itself does not change.

1. Run, jump, drop off the boxes, lick the pots and stomp the Clocker with effects **off**. Then do the same with them **on**.
2. Ask: does he feel heavier and bouncier? Do you miss them when they go off? Does anything hide the landing or tire your eyes?

If you miss them within a minute, we build the rest. If not, we stop, having spent little. Turning on the edge smoothing can go in the same menu.

## How we checked

- 14 places on the route, 4 with sunny water, 45 pictures in motion, and extra views. All pictures: `F:\PlatformerScratch\art_missing`.
- Each was looked at normally. Eight were also blurred and turned grey. Robot sizes come from hiding them and comparing.
- **Not checked:** how it feels to play, sound together with picture, the other levels, the boss arena, and other games in motion. Shake and squash were searched for in the code, not felt.
- We found no maker's advice on lettering for a 3D platformer, or on how big enemies should be on screen.

## Sources

| No. | Source | Read |
| --- | --- | --- |
| [1] | [Odyssey's effects artist, Junki Ikeuchi](https://nintendoeverything.com/super-mario-odyssey-dev-on-blending-the-games-art-styles-and-visual-effects/), translated by Nintendo Everything | Through a page summarizer |
| [2] | [The Japanese original](https://www.nintendo.co.jp/jobs/keyword/61.html), Nintendo | Through a page summarizer |
| [3] | [Illustrative Rendering in Team Fortress 2](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf), Valve, 2007 | The passages on shapes, color and shade |
| [4] | [Inside the art of Astro Bot Rescue Mission](https://blog.playstation.com/2019/01/24/astro-bot-rescue-mission-inside-the-art-and-animation-of-japan-studios-ps-vr-hit/), Nicolas Doucet, 2019 | Through a page summarizer |
| [5] | [Visual storytelling in Spyro Reignited](https://news.xbox.com/en-us/2018/11/13/visual-storytelling-spyro-reignited-trilogy-xbox-one/), Toys for Bob, 2018 | Through a page summarizer |
| [6] | [Animating thousands of fish](https://docs.godotengine.org/en/stable/tutorials/performance/vertex_animation/animating_thousands_of_fish.html), Godot | Through a page summarizer |
| [7] | [Miracle on the Sea of Thieves](https://news.xbox.com/en-us/2023/03/20/miracle-on-the-sea-of-thieves/), Xbox Wire, 2023 | Through a page summarizer; the writer's words, not a designer's |
| [8] | [The landmarks of Ghost of Tsushima](https://gamedeveloper.com/design/a-taxonomy-of-weenies-the-landmarks-that-define-i-ghost-of-tsushima-i-), report on Parker Hamilton's 2021 talk | Through a page summarizer |
| [9] | [3D antialiasing](https://docs.godotengine.org/en/stable/tutorials/3d/3d_antialiasing.html), Godot | Through a page summarizer |

What each game did comes from its source. **Everything under "what we would do" is our own idea.**
