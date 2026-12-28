# The style test: looks and skies

**The answer, 25 December 2026: "the game now is still the best."** The look in the real wharf stays ([art direction](../../ArtDirection.md)). Everything else on this page is a record of tests, kept for what it taught us. Do not build new art to match these looks. Only the [four surfaces](#newest-four-surfaces) still wait to be seen, and sunny water was never answered.

**Round 1, what the developer said:**

- **C. Inked comic stands out.** The next round searches around it.
- **B. Crooked and colorful is out.** "All just blends together."
- **A. Storybook night** looks the same as the game now; the night was really the only difference.

**Then, after playing C longer:** it looks cool, but strains his eyes the more he plays. See [round 2](#round-2).

**Try it:** open `Game/Scenes/Levels/StyleTest.tscn` in Godot and press F6. **F2** opens the art menu, where you pick the look, sky and shapes.

It is the real wharf with the same jumps. The looks are put on while the game runs, so no wharf file changes.

---

## Cartoon, detailed

25 December. **Not picked:** "Keep the game now". The problem with Cartoon was lost texture detail: it swaps every picture for a simpler copy. This one keeps the game's own pictures and shaders on scenery and changes only the light.

| From the game | From Cartoon | New |
| --- | --- | --- |
| All scenery textures, sky and sea, his skin spots and sweater knit | One clean edge between light and shade, the teal robots, a frog who lights his own shade, no scenery ink | Calmer color: scenery at 0.8, the whole picture at 1.05 instead of 1.3 |

Try it: `StyleTest.tscn`, F6, F2, Look **Cartoon, detailed**. The **Color strength** slider turns color up or down in any look. Sharper models in the game will show here too, because it uses the same pictures. Files: `CartoonDetail.tres` and `Game/Assets/Styles/CartoonDetail/`.

## Newest: four surfaces

Built 25 December, waiting for his pick. He asked: is the hand painting bringing us down? F2, Look, **Painted comic**, then the **Surface** row. Only the marks on the scenery change. Light, line, shapes, sky, water, frog and robots stay.

| Surface | What is on it | Floor from 10 m | Flicker, along / across the deck | Drawing time |
| --- | --- | --- | --- | --- |
| **Painted** | Painted comic as it is | A little | 2.04 / 5.63 | 2.4 to 2.9 ms |
| **Flat** | One color per board or part. Only seams stay | Nothing | 1.58 / 4.69 | 2.3 to 2.5 ms |
| **Graphic** | A few big curves, knots, nails and paint chips | A few big shapes | 1.83 / 5.25 | 2.4 to 2.5 ms |
| **Natural** | Wood grain, drying cracks, pitted metal, rope fibre, broken stone. Bumps catch the sun; metal shines | The most, all the way out | 2.59 / 5.81 | 2.5 to 2.8 ms |

The game now is 2.88 / 7.92.

![Painted, flat, graphic, natural](../../Images/surface-test.jpg)

**Fair test:** in five views the average color of the surfaces is within 6 steps of 255, mostly within 3. The marks are drawn in metres at one sharpness on every prop. The model pictures only say which part has which color, except in Painted.

**So, is the hand painting the problem?** Not by itself.

- **Marks change little from the play camera.** Swapping all of them changes the deck view by 4 to 6 steps of 255. Colored shadows alone changed it by 8, and going from Inked comic to our own colors and light by 22. Close up, at 2 to 3 m, marks matter much more: 16 to 18 on the fish box.
- **Blur is a problem, and it is in the model pictures.** The big shed has 9 texture pixels per metre, the frog's skin 885 ([the breakdown](../../Art/LookBreakdown.md)). Even in Flat, the borders between colors on the boat and shed trim are ragged for that reason.
- **Some pictures have light painted in.** We compared brightness in each picture with where the model faces up and where it is open. 0 means no link, 1 a full one. Rope coil 0.54 and lobster pot 0.46 follow the open parts; boat 0.60 follows up-facing parts, though part of that is simply its cream deck over a red hull. Sheds and tubs are near 0. So it is real on a few props, not on all.
- **The models are the limit on some props.** The lobster pot looks almost the same in all four. It needs a new model or cleaner parts, not new paint.

**Left out:** rope coil, rope handles, boot and pot frame keep some blur, because their picture is the only thing that says where a part ends. Nets, flags, spruces, signs, small sheds on the far shore and the sea do not change. Paint chips on the fish box sit in the same places in all four.

**For a shared sheet** (the new red shed):

| Surface | What the sheet needs |
| --- | --- |
| Painted | About six different painted boards, plus trim, tin and door, or the strokes repeat. The most drawing |
| Flat | Only a color per strip and clean seams. It needs rounded edges on the model, or it looks unfinished |
| Graphic | Three or four boards with one or two big shapes each, and one chip. Small, and the shapes must stay whole on a board |
| Natural | Color, bumps and shine: three pictures. Long strips, so the grain does not repeat |

**How it works:** `surface` in `PaintedComic/Comic.gdshaderinc`. `Tools/paint_surfaces.py` draws `Bold.png`, `Grain.png` and `Rough.png`.

## Before that: Painted comic

Built 25 December. **Not picked.** He asked for something between the game now, Cartoon and Inked comic, with the frog's outline at 1. F2, Look, **Painted comic**; **The game now** flips back and gives the shapes their old bend.

- **From the game:** old wood, chipped teal, red shed and boat, regular sky and water. Shapes start very crooked.
- **From Cartoon:** the robots, the frog who lights his own shade, the quiet floor.
- **From Inked comic:** solid shadows with one edge, dark gaps, and a line on near props that swells, tapers and is gone by 26 m.
- **New:** drawn wood (long strokes, knots, nails, chipped edges), and one color family per material: grey floor, warm boxes, pale lids, blue-grey posts, iron hoops.

**What was missing in Inked comic?** Four parts were built one at a time. The numbers are the average change in the picture, in steps of 255, over three views.

| Part | Menu switch | Change | What it does |
| --- | --- | --- | --- |
| Own color for each material, drawn wood | None, it is the paint | 25 (with the light, robots and frog) | Boxes, lids and floor come apart |
| Shade full of blue and violet | **Colored shadows** | 10 | Nothing goes dead or muddy. The biggest of the three switches |
| A cool line of light down the shaded side | **Sky light on edges** | 3 | Props look rounder. Mostly seen close up |
| Tapered strokes where light meets shade | **Brushed shadow edge** | 1 | A small finish. Hard to see from the play camera |

**Comic ink** is one slider, 0 to 1, starting at 0.6. It thickens the line on near props and the dark in cracks, and never touches the floor.

| Look | Flicker along the deck | Flicker across it | Slower flashing, along / across | Drawing time |
| --- | --- | --- | --- | --- |
| The game now | 2.88 | 7.92 | 21.8 / 38.6 | 2.0 to 2.1 ms |
| Inked comic, with its own sky and water | 1.99 | 6.47 | 16.3 / 36.9 | 2.1 to 2.2 ms |
| Painted comic, ink 0.6 | 2.05 | 5.63 | 16.0 / 31.1 | 2.3 to 2.4 ms |
| Painted comic, ink 1 | 2.07 | 5.74 | 16.1 / 31.6 | not measured |

Our aim was 2.1 and 6.5 or less.

![The game now, Inked comic, Painted comic; then the parts one by one; then the ink slider](../../Images/painted-comic.jpg)

**How it works:** `Game/Assets/Styles/PaintedComic/` stands in for the game's shaders, as Cartoon does, and borrows Cartoon's robots and pictures (`LookStyle.SharedPaint`). `Tools/paint_comic.py` draws `Marks.png`, the strokes, in metres.

**Weak:** the marks are sharp, but the models' own pictures under them are blurry, worst on the sheds and boat. The rope coil and handles, boot and pots still show their old marks. The slider is subtle from the play camera.

## Before that too: Cartoon

Built 24 December. **Not picked.** It is the test asked for in [the cartoon look](CartoonLook.md). F2, Look, **Cartoon**; **The game now** flips back.

- **Lines:** only the frog and robots keep the 1 px outline. Scenery has none, and no thin drawn strokes. Light tops, darker sides and shade carry the shapes.
- **Scenery:** big soft brush marks instead of grain, nails and scratches. The floor is the quietest thing. Far things are simpler and paler.
- **Frog:** flat strong color in two tones, and much lighter in shade. Sheds and the boat move to barn red, so his sweater stands apart.
- **Robots:** smooth mint enamel, white shine, clear amber eye. Company metal is glossy; wood is matte.
- **Sky:** cartoon clouds and a warm horizon. The menu's skies, waters, crooked amounts and outline sliders still work with it.
- **Checkpoint mats** are a little paler, so the frog on top wins.

| Look | Flicker along the deck | Flicker across it | Slower flashing, along / across | Drawing time |
| --- | --- | --- | --- | --- |
| The game now | 2.88 | 8.48 | 21.8 / 40.8 | 2.1 to 2.7 ms |
| Cartoon | 1.66 | 5.37 | 15.0 / 32.2 | 2.5 to 3.2 ms |

![The game now on the left, Cartoon on the right](../../Images/cartoon-look.jpg)

**How it works:** a look can own a folder (`LookStyle.OwnPaint`, here `Game/Assets/Styles/Cartoon/`). A shader or picture in it stands in for the game's file of the same name; `Frog`, `Robot` and `Thing` dress the rest. `Tools/paint_cartoon.py` makes the pictures by cleaning ours. If a model gets a new picture, run it again, or this look keeps the old one.

**Weak:** the models are the same, so chunky shapes are missing. The cleaned pictures are not repainted: boat, boot and fish box sides still show patches of the old marks, and the lobster pots stay busy. Wood is close in color to the floor.

## Added after round 3: cel shading

Asked for by the developer. **Not picked.** Two looks in the F2 menu:

- **Cel shaded, clean:** flat colors, no brush strokes on built things, one crisp edge between light and shade, an even black line.
- **Cel shaded, painted:** the same light, but the painted detail stays, settled into four clean levels.

Both use `Cel.gdshaderinc`, the regular sky and the regular water. Models painted by Meshy, such as the boat, keep some of their own marks even in the clean one.

| Look | Flicker along the deck | Flicker across it | Drawing time |
| --- | --- | --- | --- |
| The game now | 2.85 | 8.45 | 2.2 ms |
| Cel shaded, clean | 1.89 | 6.53 | 2.2 ms |
| Cel shaded, painted | 2.71 | 8.89 | 2.2 ms |

![The game now, cel shaded clean, cel shaded painted](../../Images/cel-shaded.jpg)

The plain cliffs in "Crooked and colorful" were pink by mistake. The same fix made them grey-lilac.

## Added after round 3: sunny water

Water "Clear and sunny" is in the F2 menu, never answered. Left is the sea in the wharf now, right is the sunny one.

![The sea now on the left, clear and sunny on the right](../../Images/sunny-water.jpg)

---

## Round 3

**His pick:** the game now, regular blue sky, regular water, very crooked, outline 2. All of it is in the real wharf, so "The game now" in the menu shows it. To see the old wharf again, pick sky 1, painted water and straight.

![Straight and crooked; the game now and the new look](../../Images/style-round3.jpg)

**What he said after round 2:** the game with no ink is the closest. Keep an outline on the character so nobody loses him, lower his bright red, and try crooked shapes.

- **F2 opens the art menu.** Pick any look, sky or shape directly; F3 and F4 are gone. It also has sliders for the crooked amount, both outlines and his skin color, a switch for his old bright colors, and **Copy settings** to paste a favorite back to Claude. It forgets everything when the level closes.
- **New look: Painted, outlined characters.** No ink on scenery, a strong line on the frog, a thinner one on robots.
- **Crooked shapes** bend the wharf: straight, a little crooked, very crooked, or any amount. They work with any look and sky.
- **Regular sky and water**, as he asked, to compare with the painted ones: skies 6 (blue) and 7 (cloudy), and three kinds of water: painted, regular, and regular with small waves. The new ones have no brush strokes and cost about the same to draw (2.6 to 3.2 ms a frame against 2.8 to 2.9). Their flicker is not measured.
- **The frog's calmer colors are in the real game**, not only here.

Why each was done this way, with sources, is in [Techniques](../../Art/Techniques.md).

**Checked:** the test frog finishes the whole wharf at "very crooked", 50 of 50 steps, and the shortcuts that must stay closed still are. Flicker is 2.55 along the deck and 7.74 across, slightly calmer than the game now (2.71 and 8.03).

![Painted sky and water on the left, regular on the right](../../Images/regular-sky-water.jpg)

**Known limits:** the solid shape under crates stays a straight box, so he stops up to about 40 cm before the narrow foot of the biggest ones. Bending takes about half a second. Under looks A to E his skin and clothes use that look's own paint, so the skin slider works a little differently there.

---

## Round 2

![No ink, inked comic, bold ink, comic night](../../Images/style-round2.jpg)

Every look from both rounds is in the art menu.

### What the developer picked from other games' pictures

| Question | His answer |
| --- | --- |
| What worked in look C | Dark shade, thick lines, how the frog pops out |
| How much black | Between Void Bastards and Sable |
| Line | Borderlands 3: pen lines inside shapes too |
| Surface | Soft paint, curious about watercolor |
| Color | Loud everywhere, like Hi-Fi Rush |
| Shape | Crooked storybook, like Lost in Random |
| Floor | What we have, leaning toward Okami |
| Hero | More detail than the world, like Psychonauts 2 |
| Hits | None of the four. "Platformer like effects", needs research |
| Kind of dark | Comic book night, like The Wolf Among Us |
| No More Heroes | "I might have been wrong about that" |
| Favorites | Borderlands 3, Keeper, Lost in Random |
| Never | Sable, Big Hops, South of Midnight, Mullet MadJack, Darkest Dungeon II |

### The looks

| Look | What it does | From his answers |
| --- | --- | --- |
| **No ink** | The game now with outlines, edge lines and drawn seams taken off. Dark strokes in the paint itself stay | He asked to see it |
| **C. Inked comic** | As before, with a calmer floor and less contrast | Still a contender once it is easy on the eyes |
| **D. Bold ink** | Small brush marks melt into clean shapes. Folds and shade turn solid black. Loud teal, red and gold | Black, color, Borderlands |
| **E. Comic night** | A cool moon on one side, hot pink light on the other, black where neither reaches | Comic book night |

**Dropped: ink and watercolor.** With paper grain it looked like fuzz, his word. Without grain it looked like cow patches. Real washes would have to be painted into each picture.

### The frog and the robots

![Frog and robots in each look](../../Images/style-round2-cast.jpg)

He asked for a different style for each. This works in C, D and E.

- **Frog:** the cleanest, brightest thing on screen. Pure color, a warm edge, ink only in his deepest creases, and a light of his own that follows the camera.
- **Robots:** cold metal in a few hard steps, black in every joint, one hard glint. Eyes and lamps keep their color.

### What we learned

- **Ink needs clean shapes first.** Inking our raw paint turned every speck into a mark, which he called fuzz. Clean first, then ink.
- **Gaps between floor boards cause most of the flicker.** Anything you walk on gets soft gaps and less contrast. Bold ink stays on props, walls and characters.

| Measured | Now | No ink | C | D | E |
| --- | --- | --- | --- | --- | --- |
| Flicker running along the deck (lower is calmer) | 2.71 | 2.63 | 1.92 | 1.72 | 1.93 |
| Flicker running across the deck | 8.03 | 7.75 | 6.39 | 5.15 | 5.59 |
| Slower flashing across the deck (C was 43.1) | 38.8 | 37.4 | 37.0 | 31.4 | 31.6 |
| Graphics time per frame, 1080p | 2.0–2.2 ms | 3.0 ms | 4.6 ms | 3.2 ms | 3.1 ms |

Measured with each look's own sky. Graphics times vary between runs, so read them as "all cheap": 60 frames a second allows 16.7 ms. The numbers cannot prove a look is comfortable; only playing can.

### Still missing

- Crooked shapes: this needs new or bent models. No look changes the shape of anything near you.
- Hit effects: his answer was "none of these", so that needs its own research.

---

# Round 1

| Look | In one line | Inspired by |
| --- | --- | --- |
| [A. Storybook night](#a-storybook-night) | An inked frog in a soft, dark, painted world with warm lamps | Sly Cooper, Spyro, Arcane |
| [B. Crooked and colorful](#b-crooked-and-colorful) | Plain strong color, bent shapes, thick colored distance | Pumpkin Jack, Jak and Daxter, Psychonauts 2 |
| [C. Inked comic](#c-inked-comic) | Near-black shade, ink lines with a hand in them, a quiet floor | Borderlands, Guilty Gear Xrd, Hi-Fi Rush |

Where a line says what a game does, the proof and the maker's own words are in the full notes linked beside it. We copy methods, never their art.

---

## A. Storybook night

![Storybook night on the wharf](../../Images/style-night.jpg)

### Inspiration

- **Sly Cooper** (2002) is the main one. The hero is nearly flat color with a dark outline, and the world is softly painted with almost no lines. That difference is why you find him at once. The night is violet and blue, never dead black, and only windows and lamps are warm. [Picture](https://image.api.playstation.com/vulcan/ap/rnd/202405/2121/3ced73d82d3da8d7d16bd294ddcbcd93b0f6d0a2eacccb00.jpg) · [Full notes](LookClassics.md#sly-cooper-and-the-thievius-raccoonus)
- **Spyro** (1998). Soft, quiet surfaces under strongly colored light. [Look around Twilight Harbor](https://noclip.website/#Spyro1/75) · [Full notes](LookClassics.md#spyro-the-dragon)
- **Arcane** (series). Light and shade look brushed on, and one color family holds each scene. We take the paint, not the sad mood. [Full notes](LookModern.md#2-arcane-tv-series)

### What we did

| Part | Change |
| --- | --- |
| Light | The sun became a cool moon. Light now rolls softly over things instead of stopping at a hard step |
| Lamps | Up to four times stronger and reaching further, so they throw warm pools |
| Surface | Our hand-painted wood stays as it is |
| Line | Ink only on the frog and robots. All lines on scenery are gone |
| Frog | Flatter color, a stronger bright edge, crisp wet streaks on his skin |
| Sky and water | Deep blue, with dark blue fog |

### What it cannot show yet

Lamps are where they were. In a finished version, each lamp would be placed to lead you to the next jump.

---

## B. Crooked and colorful

![Crooked and colorful on the wharf](../../Images/style-crooked.jpg)

### Inspiration

- **Pumpkin Jack** (2020) is the main one, and the closest to your situation: made mostly by one person. Simple models look rich because thick colored fog turns the distance into clean shapes. It had the least fine detail of the games we measured. [Picture](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1186640/ss_ed285dd77e6639f44485095fa1456f36390c3ab9.1920x1080.jpg) · [Full notes](LookModern.md#10-pumpkin-jack-platformer)
- **Jak and Daxter** (2001). Fat, bent, leaning shapes. A barrel is fun before any effect is added. [Picture](https://image.api.playstation.com/vulcan/ap/rnd/202411/2222/f057263ee0eb8d30fcb28b985accc0bd35a5376808d1bf74.jpg) · [Full notes](LookClassics.md#jak-and-daxter-the-precursor-legacy)
- **Psychonauts 2** (2021). Its rule is that nothing is straight or even. The shapes carry the style, so color can change completely between levels. [Picture](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/607080/ss_1b156e3250ef88e8a561c43e99a62cbbf5c6f26f.1920x1080.jpg) · [Full notes](LookModern.md#4-psychonauts-2-platformer)

### What we did

| Part | Change |
| --- | --- |
| Surface | Brush strokes removed. Each part is close to one plain color, made stronger |
| Distance | Thick violet fog, so far cliffs and sheds become flat shapes |
| Shape | Far cliffs and sheds lean and stand taller. Nothing you can stand on moved |
| Line | No ink anywhere, not even on the frog |
| Light | One soft-edged step, with violet shade |
| Sky and water | Teal and peach sky, strong teal water |

### What it cannot show yet

This is the least finished of the three. The style lives on fat, bent props, and ours are still the old shapes with the paint smoothed off. If you like the idea, judge the color and distance here, and expect new models.

---

## C. Inked comic

![Inked comic on the wharf](../../Images/style-comic.jpg)

### Inspiration

- **Borderlands** (2009 on). Ink is painted by hand into each object's picture, and the engine adds an outline around it. Its floors are too busy for us; stripes like that hurt your eyes. [Picture](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/397540/ss_6f1836277ffe8733503a9446d51b8c7eb3d20d5f.1920x1080.jpg) · [Full notes](LookModern.md#1-borderlands)
- **Guilty Gear Xrd** (2014). Things are lit or shaded, with nothing between, and the line swells and thins as if drawn. [Picture](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/520440/ss_64b32bcbaff2a6d4bd2edf6883273792b53b3ccc.1920x1080.jpg) · [Full notes](LookModern.md#9-guilty-gear-xrd)
- **Hi-Fi Rush** (2023). A wild background over a nearly empty floor, so the hero is found at once. [Picture](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1817230/ss_8a13650ffe930da77593dae80f0118588c46a5ca.1920x1080.jpg) · [Full notes](LookModern.md#7-hi-fi-rush)

### What we did

| Part | Change |
| --- | --- |
| Light | One hard edge between light and near-black shade |
| Surface | Colors drop into a few clean levels, like a printed comic |
| Line | Thicker ink on the frog and robots. A new line on scenery is heavy underneath, thin on top, and swells along the way |
| Floor | About half its strokes are calmed, so it stays quiet |
| Sky and water | Fewer, stronger tones: dark green, cream and gold |

### What it cannot show yet

Ink drawn into each prop's own picture, as Borderlands does. That means painting props one at a time, as we did with the fish box.

---

## The five skies

![Every sky with every look](../../Images/sky-test.jpg)

Across: the game now, A, B, C. Down: the five skies.

### Inspiration

You asked for this test because of the Spyro artists. They wrote that changing the sky changed the whole level. Their rules, from [their own color lesson](https://sn005.k12.sd.us/Classes/Game-IT/Unit%201/09%20-%20Lessons%20in%20Color%20Theory%20for%20Spyro%20the%20Dragon.pdf):

- Shade picks up the sky's color.
- Two or three main colors per level, plus a small touch of a contrasting one.
- Strong ground goes with a soft sky, and a strong sky with quiet ground. When both are strong, the picture goes flat and players get lost.

### What we did

Each sky brings its own sun, shade, fog and water. The look keeps its lines, surfaces and depth of shade.

| Sky | Feeling | Watch for |
| --- | --- | --- |
| 1. Green storm | The game's sky now | The one to compare the others with |
| 2. Moonlit night | Deep blue, warm windows stand out | Is it too dark to see landings? |
| 3. Fire sunset | Purple and orange | The loudest. We cooled the sun so the floor stays quieter |
| 4. Foggy morning | Pale, soft, very Newfoundland | Fog hides distance. We thinned it so the shed still shows |
| 5. Clear after rain | Bright blue | Cheerful, but far from the stormy look |

---

## What we learned so far

- **The sky does more than we thought.** Under the same sky, A looks almost like the game now. Most of A is its night.
- **B and C stay different under every sky,** so those two are real changes of style.
- **You can mix.** For example, C's ink under A's night.

| Measured | Now | A | B | C |
| --- | --- | --- | --- | --- |
| Flicker running along the deck (lower is calmer) | 2.72 | 2.06 | 1.35 | 2.37 |
| Flicker running across the deck | 8.06 | 6.29 | 4.87 | 7.54 |
| Slower flashing across the deck | 38.9 | 30.8 | 29.3 | 43.1 |
| Graphics time per frame, 1080p, your PC | 3.4–3.6 ms | 3.4 ms | 3.4 ms | 4.7 ms |

60 frames a second allows 16.7 ms. These were measured with each look's own sky, not with the separate skies.

## What to tell us

For each look: one thing you like, one thing you don't. Then your favorite sky. "C's lines, A's lamps, sunset sky" is a perfect answer.

## To change a look

Settings are in `Game/Assets/Styles/`: `PaintedOutlined.tres`, `NoInk.tres`, `Comic.tres` (C), `Scratch.tres` (D) and `NeonNight.tres` (E), `Night.tres` (A) and `Crooked.tres` (B) for the looks; and files starting with `Sky` for the F3 skies. Click one in Godot and change its values in the Inspector.
