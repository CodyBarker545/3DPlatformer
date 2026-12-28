# How the classic 3D platformers get their look

**Read with care:** written when the game was meant to look dark and stormy. That was dropped on 24 December 2026; the techniques still hold, the comparisons with "our dark look" do not.

Research, 23 December 2026. Part of the [report](LookReport.md) for step 1 of the [art plan](../../Art/FrogStandard.md). Nothing here is a decision; the developer picks. Newer games are in [LookModern](LookModern.md). How players move through levels is in [LevelResearch](../../LevelResearch.md).

**Short on time?** Read [the five lessons](#five-lessons-for-our-wharf) and [the table](#all-games-side-by-side), then Spyro and Sly Cooper.

Jump to: [Banjo-Kazooie](#banjo-kazooie-and-banjo-tooie) · [Spyro](#spyro-the-dragon) · [Sunshine](#super-mario-sunshine) · [Jak](#jak-and-daxter-the-precursor-legacy) · [Sly Cooper](#sly-cooper-and-the-thievius-raccoonus) · [Wind Waker](#zelda-the-wind-waker) · [Mario 64](#super-mario-64) · [Conker](#conkers-bad-fur-day) · [Crash](#crash-bandicoot) · [Ratchet](#ratchet--clank) · [Psychonauts](#psychonauts-2005) · [Galaxy](#super-mario-galaxy)

## How to read this

**Marks**

| Mark | Means |
| --- | --- |
| [maker said] | Someone who worked on the game said it |
| [measured] | Found by taking the game apart, or in viewer code that copies how the game draws |
| [seen] | I looked at pictures and am describing them |
| [guess] | My reasoning. Argue with it |

**References.** Numbers like [2] point to the list at the end of the same game's section. Every listed page was opened. *Summary* means I read it through a tool that summarises pages, so exact wording was not checked. *Direct* means I read the text, code or picture itself. Things found only in search results are kept separate and say so.

**Pictures.** noclip.website is a free viewer that shows real game levels in a browser. It is a viewer, not a screenshot: characters, effects and sometimes the sky are missing, and pictures are sharper than on the old console.

**Cost** is my guess for one part-time developer: small is about a day, medium is several days, large is weeks.

**Words used below**

| Word | Means |
| --- | --- |
| Vertex color | A color stored on each corner of a model, blended smoothly between corners. It tints whatever texture is there and costs almost nothing |
| Baked light | Light worked out once and stored, rather than calculated while playing |
| Tile | A small picture repeated over a big surface |
| Mipmaps | Smaller copies of a texture that the graphics chip swaps in with distance |
| Level of detail | Simpler models shown far away |
| Toon ramp | A tiny strip picture that turns smooth light into a few flat steps |
| Light map | A second texture that holds baked light |

---

## Banjo-Kazooie and Banjo-Tooie

Rare, Nintendo 64, 1998 and 2000.

**In one sentence:** small painted-looking pictures on simple shapes, with colored light tinted into every corner so nothing feels flat.

### The six dials

| Dial | What they did |
| --- | --- |
| Shape | Chunky and simple: thick posts, sagging roofs, fat stone arches [seen: A, B]. I found no trustworthy polygon counts |
| Surface | Textures up to 64 by 64 pixels. Bigger pictures were cut by hand into pieces and laid edge to edge, which left some seams [maker said][1]. Some were made by rendering detailed models with light on them, then using that picture as the texture [maker said][1]. In Tooie, textures were also blended over large surfaces to hide the repeat [maker said][2] |
| Line | No outlines. Dark cracks between stones and planks are in the picture itself [seen: A, C] |
| Light | Vertex color does most of the work. One pipe texture can turn yellow or blue just from tint [measured][3]. Viewer code also shows vertex colors that flicker, pulse, ripple and flash like lightning [measured][4] |
| Color | One strong mood per world: violet and green at night, rust and murky yellow in the harbour [seen: A, B]. Collectibles are bright, saturated and floating |
| Finish | Painted cloud skies, see-through water that shows the posts below, low mist in the mansion [seen: A, C] |

**Tricks to dodge limits**

- Where two textures meet, see-through vertex colors fade one into the other, so grass melts into dirt [measured][3].
- They chose 30 frames a second to afford the detail, and did not always hold it [maker said][1].
- Tooie loads the next area while you swim through a long tunnel [maker said][2].

**What Tooie changes:** bigger places and more texture blending, with frame rate trouble when a lot was on screen [maker said][2].

### What works, and what would clash

- **Works:** at night the mansion windows glow warm against blue and violet, and it is spooky without being grim [seen: A]. That is close to our "dark but fun".
- **Dated:** blur, and busy stone and roof patterns that fight for attention. The striped tin roofs in Rusty Bucket Bay are the kind of pattern our developer finds hard on the eyes [seen: B].
- **Clash:** Banjo is as detailed as his world. Ours needs the frog clearer than that [guess].

### In Godot 4.7 Mobile

| Useful part | How | Cost |
| --- | --- | --- |
| Colored tint in the corners | Paint vertex colors in Blender, or have the level builder write them. In the shader, multiply `ALBEDO` by `COLOR.rgb` | Small for the shader, medium to paint the wharf |
| Fading one surface into another | Mix two brush textures by `COLOR.a` | Small, for moss, wet and grime |
| Lamp flicker on nearby wood | Keep lamplight in one vertex color channel and make its strength wobble | Small. Keep it off landing edges, which must stay steady |

Vertex colors only look good if the model has enough corners. A deck made of one big box has nowhere to put them.

### Look at this

- A. [Mad Monster Mansion](https://noclip.website/#bk/1B): warm windows, violet fence, green hedge. Notice that no shadow is plain grey.
- B. [Rusty Bucket Bay](https://noclip.website/#bk/31): their harbour. Notice the red hull holding the whole picture together, and how tiring the striped roofs are.
- C. [Treasure Trove Cove](https://noclip.website/#bk/07): the little jetty. Notice the dark gaps between planks and the posts showing through the water.
- D. [Jolly Roger's Lagoon, Tooie](https://noclip.website/#bt/1A7): red roofs, mossy quay, grey cliffs. The nearest match to our wharf in this report. Notice how green is blended up the cliff.

### References

1. [20 Years After The Release Of Banjo-Kazooie](https://www.nintendolife.com/news/2018/12/feature_20_years_after_the_release_of_banjo-kazooie_we_speak_to_the_guys_who_made_it), Kyle Campbell, Nintendo Life, 2018. Steve Mayles on 64-pixel textures, cutting them up and rendering them from detailed models; Chris Sutherland on 30 frames a second. *Summary.*
2. [Banjo-Tooie Turns 20](https://www.nintendolife.com/news/2020/11/feature_banjo-tooie_turns_20_-_the_rare_team_tells_the_story_of_bombs_bugs_and_bottles?page=2), Nintendo Life, 2020. Steven Hurst and others on blending, memory and loading tunnels. *Summary.*
3. [Banjo-Kazooie graphics article](https://kbrecordzz.com/2022/12/17/banjokazooie), kbrecordzz, 2022. A fan breakdown of blending and color tint. *Summary.*
4. [Banjo-Kazooie drawing code](https://github.com/magcius/noclip.website/blob/master/src/BanjoKazooie/render.ts), noclip.website project. Vertex color, animated color, texture animation. *Summary of the code.*

---

## Spyro the Dragon

Insomniac, PlayStation, 1998.

**In one sentence:** soft, quiet textures under strongly colored light, with a sky that sets the mood of the whole level.

This is the best source in the report: two of the artists wrote down their rules [1].

### The six dials

| Dial | What they did |
| --- | --- |
| Shape | Solid, joined-up masses such as hills, castle walls and cliffs, which also hide what is behind them. Flared bases and chunky turrets repeat everywhere. Big walls were broken up with buttresses so they didn't dwarf Spyro [maker said][1] |
| Surface | Deliberately soft. Their tests showed detailed art turned into visual noise, so they avoided hard outlines, high contrast and too much detail in any one tile [maker said][1]. Tiles are 32 by 32 pixels in the first game's data [measured][2] |
| Line | None. Edges are shown by a change of color or brightness [maker said][1] |
| Light | Colored vertex shading, painted by area: one valley sunlit, the next in shade. Shade picks up the sky's color [maker said][1] |
| Color | Two or three base colors per level, plus small touches of a contrasting one. Characters are bright, often mostly smooth-shaded color with little texture [maker said][1] |
| Finish | No fog [maker said][1]. The sky is a colored mesh with no texture at all [measured][2] |

**Tricks to dodge limits**

- The sky is only vertex colors, which gives large smooth color bands cheaply [measured][2].
- Each piece of ground also has a simple far version with color but no texture [measured][2]. At a distance the color carries the picture, so nobody misses the texture [guess].
- Base textures are kept a bit dull on purpose. Colored light on top adds strength, and strong plus strong looks garish [maker said][1].

**Making things stand out**

- Spyro was first green and vanished into the grass. They tried over a dozen colors before purple [maker said][1].
- Gems move and sparkle, so they are always the brightest thing around [maker said][1].
- Landmarks appear once per level, and look-alike caves get different colored light [maker said][1].
- If the ground is strong in color, the sky is softer, and the other way round. When both match, the picture goes flat and players get lost [maker said][1].

### What works, and what would clash

- **Works:** each level reads from its colors alone. Twilight Harbor is just orange sky, purple water and brown stone, with dark painted around every base where it meets the water [seen: A].
- **Dated:** large plain fields of grass, and textures that swim and wobble on the real console.
- **Clash:** their rule was light, Camelot-style brightness [maker said][1]. We want the same *method* with a stormy palette.
- **Watch out for us:** a green frog has Spyro's first problem. Grass, moss and green water all hide him. His red sweater and hat have to do the work, and the red shed hides the sweater [guess].

### In Godot 4.7 Mobile

| Useful part | How | Cost |
| --- | --- | --- |
| Dark, colored bases | In our shared painted shader, tint toward violet near the waterline, using world height. No model changes | Small |
| Light painted by area | Vertex colors, as for Banjo | Medium |
| Three colors per zone, sky first | Fill in the [mood sheet](../../Art/Zones.md#mood-sheet) and try three skies on the same corner | Small |
| Color-only distance | Drop brush detail with distance in the shader, or swap to simple models with [visibility ranges][3] | Small in the shader, medium for models |

### Look at this

- A. [Twilight Harbor](https://noclip.website/#Spyro1/75): three colors, dark water edges. The most useful single link here.
- B. [Stone Hill](https://noclip.website/#Spyro1/13): pale trim along the top of every wall. Notice that it shows you the edge without an outline.
- C. [Dark Hollow](https://noclip.website/#Spyro1/15): a darker level, from memory. I did not open this one.

### References

1. [Lessons in Color Theory for Spyro the Dragon](https://sn005.k12.sd.us/Classes/Game-IT/Unit%201/09%20-%20Lessons%20in%20Color%20Theory%20for%20Spyro%20the%20Dragon.pdf), by Insomniac artists; a production design section is by John Fiorito. This is a school's copy with no date. A search result for Gamasutra's art page credits Craig Stitt and John Fiorito, but I did not find the original. Supports every [maker said] above. *Direct, all but the last lines.*
2. [Spyro viewer code](https://github.com/magcius/noclip.website/tree/master/src/Spyro), noclip.website project, which credits Kly_Men_COmpany's Spyro World Viewer. Tile sizes, far models without texture, sky made of colors. *Direct.*
3. [Visibility ranges](https://docs.godotengine.org/en/stable/tutorials/3d/visibility_ranges.html), Godot documentation. The page does not say which renderers are covered; test it. *Summary.*

**Search result only:** a GamesRadar piece on Spyro's 25th anniversary describes near and far as almost two engines. The page would not load, so I rely on [2] instead.

---

## Super Mario Sunshine

Nintendo, GameCube, 2002.

**In one sentence:** clean, rounded, sun-bleached shapes with soft painted grass, blue-violet shade, and water that is a clever flat picture.

### The six dials

| Dial | What they did |
| --- | --- |
| Shape | Big simple domes and curved walls, with rounded tops. Small props are plain [seen: A] |
| Surface | Soft, cloudy painted textures. Walls are nearly bare, with patches of stone or brick showing only near the bottom [seen: A] |
| Line | None. A pale top edge on walls does that job [seen: A] |
| Light | Bright and warm in sun, lavender-blue in shade. White walls make the shade color obvious [seen: A] |
| Color | Strong green, white and sky blue; the goop is dark so it reads as wrong at once [seen: A, B] |
| Finish | Big soft clouds, sea to the horizon, and a separate pass that bends the picture behind it [measured][2] |

**How the water works** [measured][1]

1. One 64 by 64 wavy grey picture scrolls over the water.
2. A second copy slides over the first another way. Where they line up, moving patterns appear, like sunlight on water.
3. The mipmaps are not smaller copies. Each holds a *different* picture: empty close up, medium waves next, brightest in the far band. The chip swaps them with distance, which gives clear water at your feet and glitter further out, for free.
4. Middle brightness values are thrown away, leaving crisp shapes instead of soft blur.
5. Real moving waves are only a small mesh around Mario.

### What works, and what would clash

- **Works:** calm surfaces. Detail is saved for edges and bases, so routes and Mario stay clear.
- **Works:** Ricco Harbor is a working harbour made into a climbing frame: cranes, crates, pontoons and girders [seen: B].
- **Dated:** Ricco's thin wire girders flicker and turn to clutter far away [seen: B]. Our heavy timber is the better choice.
- **Clash:** the holiday sunshine. Take the shade color and the water, not the sky.

### In Godot 4.7 Mobile

| Useful part | How | Cost |
| --- | --- | --- |
| Water in distance bands | We already have distance in `HarbourWater.gdshader`. Use it to choose three looks: clear and dark near, torn strokes in the middle, one pale band far off | Small |
| Crisp glitter | Two sliding copies of one brush picture, then keep only the brightest with a hard cut | Small |
| Bare walls, busy bases | Brush strength changes with height: patches and wear near the floor, calm above | Small |

Skip the mipmap trick itself. It was tuned for the GameCube's screen size and breaks at others [measured][1]. Distance in the shader does the same job.

### Look at this

- A. [Bianco Hills](https://noclip.website/#sms/bianco0): notice the lavender shade on white walls and brick only at the bottom.
- B. [Ricco Harbor](https://noclip.website/#sms/ricco0): notice what is easy to read (chunky buildings, helipad) and what is not (thin girders).

### References

1. [Deconstructing the water effect in Super Mario Sunshine](http://blog.mecheye.net/2018/03/deconstructing-the-water-effect-in-super-mario-sunshine), Jasper St. Pierre, 2018. All five water steps. *Summary.*
2. [Sunshine viewer code](https://github.com/magcius/noclip.website/blob/master/src/j3d/sms_scenes.ts), noclip.website project. Separate sky and picture-bending passes. *Direct, parts only.*

I found no interview where the makers explain the visuals.

---

## Jak and Daxter: The Precursor Legacy

Naughty Dog, PlayStation 2, 2001.

**In one sentence:** a hand-built cartoon world with fat bent shapes and richly painted wood, whose light changes through the day.

### The six dials

| Dial | What they did |
| --- | --- |
| Shape | The most exaggerated here: swooping roofs, leaning towers, barrels fatter in the middle, thick rope bindings [seen: A] |
| Surface | Painted planks with dark seams, grain and rivets drawn in; mossy rock, tufty grass [seen: A, C] |
| Line | No outline pass seen. Dark seams between planks do the job [seen: C] |
| Light | Colored and moody. Every background color has eight versions, blended by time of day [measured][2, 3] |
| Color | Strong and mixed: red tiles, orange rock, violet sky; night turns everything blue [seen: A, C] |
| Finish | Long views, soft sky, glowing pickups and beams [seen: A] |

**Tricks to dodge limits**

- **Time of day from color sets.** Eight colors are stored for each spot. Eight weights say how much of each to use now, and the result is added up [measured][2, 3]. Fog, sun and shadow colors blend the same way through a 24-hour table [measured][4]. No light is calculated for the ground.
- **Several ways to simplify far things**, chosen by type and distance. The base was a system that reduces mesh detail smoothly, first built for Crash Team Racing. The farthest scenery is flat pictures [maker said][1].
- **Different drawing code for different jobs**, each with its own building rules for artists [maker said][1].

### What works, and what would clash

- **Works:** shape and paint do the work together. A barrel is fun before any effect is added.
- **Works:** the plank and rivet painting is close to our wharf floor and fish box [seen: C].
- **Dated:** Jak's thin limbs and sharp ears next to a chunky world; very bright grass.
- **Clash:** busy everywhere. Small detail on every surface would hide our route on a stormy level [guess].
- **Warning:** their artists were slowed badly by hard-to-use tools and building rules, and early time estimates were far too short [maker said][1]. Big worlds in this style took a full studio.

### In Godot 4.7 Mobile

| Useful part | How | Cost |
| --- | --- | --- |
| Fat, bent props | Taper, bulge and lean each prop in Blender before texturing | Small per prop |
| Dark painted seams | Already in our floor and fish box. Use the same strength on every plank | Medium, spread over props |
| Two weather moods | Keep two tints per zone, such as "squall" and "break in the clouds", and blend tint, fog and sky together | Medium. Do this with whole-scene colors, not eight color sets |
| Full time of day | Leave it out | Large, and no gameplay needs it |

### Look at this

- A. [Village with red spiral roof](https://image.api.playstation.com/vulcan/ap/rnd/202411/2222/f057263ee0eb8d30fcb28b985accc0bd35a5376808d1bf74.jpg): official. Notice the two barrels in front: fat, bound and slightly crooked.
- B. [Flying over grass and rock](https://image.api.playstation.com/vulcan/ap/rnd/202411/2222/896a3a5ccccfa911cbe53ea6019f3dd31d376fe3bd32de45.jpg): official. Notice a grey sky that still feels like an adventure, because the ground is bright.
- C. [Jak at night on planks and metal](https://image.api.playstation.com/vulcan/ap/rnd/202411/2222/47daa8d768b32f7ce30cb21ad58b6209d30820b1fa8d33fa.jpg): official. Notice painted seams and rivets, and blue light over all of it.
- D. [Store page](https://store.playstation.com/en-us/concept/10010137): the rest of the official set.

### References

1. [Postmortem: Naughty Dog's Jak and Daxter](https://www.gamedeveloper.com/design/postmortem-naughty-dog-s-i-jak-and-daxter-the-precursor-legacy-i-), Stephen White, Game Developer, 2002. Level of detail, flats, drawing rules, tool trouble. *Summary.* It does not discuss textures or lighting.
2. [Porting tfrag](https://opengoal.dev/docs/porting-info/drawable_and_tfrag/porting_tfrag), OpenGOAL project. Eight color groups and weights. *Summary.*
3. [Background drawing code](https://github.com/open-goal/jak-project/blob/master/game/graphics/opengl_renderer/background/background_common.cpp), OpenGOAL project. The blend itself. *Summary of the code.*
4. [mood.gc](https://github.com/open-goal/jak-project/blob/master/goal_src/jak1/engine/gfx/mood/mood.gc), OpenGOAL project, from the game's decompiled code. Fog, sun and shadow over 24 hours. *Summary of the code.*

Pictures are from the 2024 PlayStation 4 and 5 release, which is sharper than the PlayStation 2.

---

## Sly Cooper and the Thievius Raccoonus

Sucker Punch, PlayStation 2, 2002.

**In one sentence:** a flat, inked cartoon hero in a soft, dark, painted night, with warm windows and lamps to pull you along.

**The closest match to our goal in this report** [guess]: dark and stylish, but playful and never scary.

### The six dials

| Dial | What they did |
| --- | --- |
| Shape | Angular and lopsided: leaning buildings, crooked windows, big hands and feet [seen: A, B] |
| Surface | Two treatments. Characters are nearly flat color; the world has soft painted texture [seen: A, B]. The producer compared it to animated films, where flat characters stand on detailed backgrounds [maker said, second hand][1] |
| Line | Dark outlines on characters, thin and slightly uneven. Scenery mostly has none [seen: A, B] |
| Light | Characters show clear steps of shade [seen: B]. The decompiled code gives every light separate settings for highlight, midtone and shadow [measured][2] |
| Color | Violet, navy and teal world; warm orange windows; Sly in strong blue with yellow gloves [seen: A, B, C] |
| Finish | Glowing lamps, light shafts, light mist [seen: A] |

**How the outline is drawn**

- "Cel border" is its own step, drawn after solid things. See-through things have a separate one [measured][3].
- Outline color is stored per object, and outline shapes are built from the moving model [measured][4].
- So it is geometry on chosen objects, not a filter over the screen [guess]. The code project is unfinished and does not explain exactly how lines are found.

**Making things stand out:** places Sly can use, such as ledges, are marked with blue-violet sparkles [seen: C]. One mark, used everywhere, that belongs to the world.

### What works, and what would clash

- **Works:** hero and world are painted by different rules, so he is found at once even in the dark.
- **Works:** the dark is violet and blue with warm lights. It never goes black and dead.
- **Dated:** hard corners on round things, such as the big red posts in A [seen: A].
- **Clash:** little. Our world is more textured, and the frog's green and red are less rare in our palette than Sly's blue is in his [guess].

### In Godot 4.7 Mobile

| Useful part | How | Cost |
| --- | --- | --- |
| Outline on chosen things | Built: `Ink.gdshader`. This game backs up our rule of ink on key things only | Done |
| Outline color per object | Let each object set its line color: blue-black on the frog, dark plum on robots. Test it | Small |
| Flatter hero | Lower the brush detail on the frog's skin and sweater, and keep his light steps crisper than the world's | Small to medium |
| One "you can use this" mark | A small sparkle on tongue targets. Must be pink or gold to follow our color code | Small |
| Warm lights leading the way | Place lanterns and windows at the next goal | Small |

### Look at this

- A. [Sly on a casino table](https://image.api.playstation.com/vulcan/ap/rnd/202405/2121/8d792c518899994e499ac5e71b487cebdb15f95cf7e83f6f.jpg): official. Notice inked, flat Sly against soft wood with no lines.
- B. [Carmelita on a rooftop](https://image.api.playstation.com/vulcan/ap/rnd/202405/2121/3ced73d82d3da8d7d16bd294ddcbcd93b0f6d0a2eacccb00.jpg): official. Notice that the night is purple, and only the windows are warm.
- C. [Sly on a ledge](https://image.api.playstation.com/vulcan/ap/rnd/202405/2121/73fbcfe2e3f51fdb5fa96189d908f5f1467d7894a798b1dd.jpg): official. Notice the violet sparkles along the ledge.
- D. [Store page](https://store.playstation.com/en-us/concept/10010296): the rest of the official set.

### References

1. [Sly Cooper and the Thievius Raccoonus](https://en.wikipedia.org/wiki/Sly_Cooper_and_the_Thievius_Raccoonus), Wikipedia. Quotes Brian Fleming from Official U.S. PlayStation Magazine. I could not open that interview or the Armchair Empire one, so this is second hand. *Summary.*
2. [light.h](https://github.com/TheOnlyZac/sly1/blob/master/include/light.h), Sly 1 decompilation project. Highlight, midtone and shadow settings. *Direct.*
3. [render.h](https://github.com/TheOnlyZac/sly1/blob/master/include/render.h), same project. Order of drawing steps. *Direct.*
4. [glob.h](https://github.com/TheOnlyZac/sly1/blob/master/include/glob.h), same project. Outline color and outline building. *Direct.* Many entries are marked "unknown" by its authors.

---

## Zelda: The Wind Waker

Nintendo, GameCube, 2002.

**In one sentence:** flat colors in two tones, tiny textures and bold graphic shapes for wind, foam and smoke.

### The six dials

| Dial | What they did |
| --- | --- |
| Shape | Simple with big heads and hands. Link is 2,802 triangles [measured][1]. Low detail suits it, because sharp corners look drawn |
| Surface | Mostly flat color. Link's whole hair takes its color from a single spot of a tiny picture [measured][1]. Rocks and walls have soft painted strokes [seen: B] |
| Line | No black outlines on the islands [seen: A, B]. Eyes and brows are drawn over the hair, like manga [measured, second hand][2] |
| Light | Two tones with a slightly soft edge on characters [measured, from a fan recreation][3]. The viewer hands two shared ramp pictures, named "toon", to the models [measured][4] |
| Color | Few colors, changed by time and weather. Characters, ground, sea, sky, clouds and fog each have their own set, blended through the day [measured][5] |
| Finish | White lines around everything in the water [seen: A, B]. Shoreline waves use at least seven layers [measured, second hand][2] |

**How the sea works** [measured][6]

- A patch of 64 by 64 squares follows the player. Flat sheets carry on to the horizon.
- Its height is **four waves added together**. The same table tells boats how high the water is.
- Waves fade to flat at the edge of the patch, and near islands.
- One foam picture is used at two sizes, with a second picture that wobbles it.

**Our water already does this:** four added waves that go flat far off, with one wave rule planned for floating things. The part we lack is the bold drawn line.

**Why they did it:** the art lead said realistic looks made it hard to tell what moves and what you can touch, and a simpler style makes those parts stand out [maker said][7].

### What works, and what would clash

- **Works:** it hardly ages, because it never tried to look real.
- **Works:** effects are drawn shapes with a clear outline, not soft clouds of dots.
- **Dated:** very little; some bare ground.
- **Clash:** its surfaces are much plainer than the painted wood our developer likes. Going fully this way means giving up most of the brushwork.

### In Godot 4.7 Mobile

| Useful part | How | Cost |
| --- | --- | --- |
| White line around posts, rocks and boat | We already read depth for foam. Turn some of it into one or two thin, broken, moving lines with hard edges | Small |
| Drawn swirls for splash, dust and wind | One hand-drawn picture per effect, cut hard, scaled and faded | Small to medium |
| Two-tone light | Built as `PaintedStep.gdshaderinc`. Try only two tones on the frog | Small |
| Color set per zone | One resource per zone with sun, shade, sea, sky and fog colors | Medium |

### Look at this

- A. [Outset Island](https://noclip.website/#zww/Room44.arc): notice the white broken line all around the beach.
- B. [Windfall Island](https://noclip.website/#zww/Room11.arc): notice a jetty with a thin white waterline, and broad soft strokes on the walls. Both loaded in a dim, cloudy evening for me, which is useful: the style holds up in gloom.
- C. [The Ocean](https://medium.com/@gordonnl/the-ocean-170fdfd659f1): Nathan Gordon's remake, with moving examples.

### References

1. [Link's Expressions](https://medium.com/@gordonnl/links-expressions-eb7beae2c62c), Nathan Gordon, 2017. Triangle count, hair color, face parts. *Direct.*
2. [Summary of Warby's Wind Waker analysis](https://gigazine.net/gsc_news/en/20140617-legend-of-zelda-analysis-texture), GIGAZINE, 2014. Seven wave layers, eyes over hair. *Summary, and second hand:* the [original thread](https://forums.polycount.com/discussion/104415/zelda-wind-waker-tech-and-texture-analysis-picture-heavy) (Warby, Polycount, 2012) opened, but its picture notes did not come through.
3. [bevy_wind_waker_shader](https://docs.rs/bevy_wind_waker_shader). Two tones, slightly soft edge. Its bright rim is from Breath of the Wild, not this game. *Summary.*
4. [Wind Waker viewer code](https://github.com/magcius/noclip.website/blob/master/src/ZeldaWindWaker/Main.ts), noclip.website project. Two toon pictures. *Direct, parts only.*
5. [d_kankyo.ts](https://github.com/magcius/noclip.website/blob/master/src/ZeldaWindWaker/d_kankyo.ts), same project. Color sets by time and weather. *Summary of the code.*
6. [d_a_sea.ts](https://github.com/magcius/noclip.website/blob/master/src/ZeldaWindWaker/d_a_sea.ts), same project. The sea. *Summary of the code.*
7. [Iwata Asks: The Wind Waker HD](https://iwataasks.nintendo.com/interviews/wiiu/wind-waker/0/0), Nintendo, 2013. Takizawa on readable parts. *Summary.*

---

## Super Mario 64

Nintendo, Nintendo 64, 1996.

**In one sentence:** plain colored shapes, used so clearly that you always know what everything is.

| Dial | What they did |
| --- | --- |
| Shape | Very simple blocks, slopes and cones [seen: A, B] |
| Surface | Mario is mostly plain color per body part. Textures are saved for small things such as his eyes, moustache, cap badge and buttons [measured][1] |
| Line | None |
| Light | One light color and one shade color per part. Shade is just the same color at about half strength [measured][1] |
| Color | Primary colors, green ground, blue sky |
| Finish | The sky is one picture cut into small tiles, and only the few in view are drawn, behind everything [measured][2] |

**Works:** instant reading. **Dated:** blur, repeated grass, empty walls. **Clash:** shade that is only darker looks dull; ours turns violet, which is better for storm light.

**In Godot:** save detail for the face. Let the frog's eyes, mouth and hat carry the picture, and keep the rest calm. Small.

**Look at this**

- A. [The castle, original game](https://images.nintendolife.com/screenshots/10931/large.jpg): notice that Mario is the only red on green.
- B. [Bob-omb Battlefield](https://noclip.website/#sm64ds/6): this is the later DS remake, so textures are cleaner. Notice one path, one hill, one goal.

**References**

1. [Mario model data](https://github.com/n64decomp/sm64/blob/master/actors/mario/model.inc.c), Super Mario 64 decompilation. Colors and texture names. *Summary, first part of the file only.*
2. [skybox.c](https://github.com/n64decomp/sm64/blob/master/src/game/skybox.c), same project. How the sky is drawn. *Summary.*

---

## Conker's Bad Fur Day

Rare, Nintendo 64, 2001.

**In one sentence:** Banjo's methods pushed as far as the machine would go, with colored lights and very lively faces.

| Dial | What they did |
| --- | --- |
| Shape | Rounder characters, some with separate fingers [review, second hand][1] |
| Surface | Richer, sharper textures than most N64 games, by reviews of the time [second hand][1] |
| Line | None [seen: A] |
| Light | One programmer spent four months rewriting low-level graphics code to allow four lights at once [maker said, second hand][1]. Moving shadows were also noted in reviews [1] |
| Color | Orange Conker in a blue top, bright against browns [seen: A] |
| Finish | Long views without fog, noted by reviewers [1]. Conker's tail moves by code, and there is a system for facial expressions [maker said][2] |

**Works:** the face and tail carry the character. **Dated:** dark, muddy rooms. **Clash:** its adult, gross humour is not ours.

**In Godot:** put effort into expressions and loose parts such as the hat brim, sweater hem and tongue. Medium, and it belongs to the [animator](../../Studio/animator.md). Four months on lights is the warning: do not chase technology.

**Look at this**

- A. [Conker on a warm ledge](https://images.nintendolife.com/screenshots/16733/large.jpg): tiny picture. Notice orange and blue against dull rock.
- B. [All twelve pictures](https://www.nintendolife.com/games/n64/conkers_bad_fur_day): very small, so I trust them for color only.

**References**

1. [Conker's Bad Fur Day](https://en.wikipedia.org/wiki/Conker%27s_Bad_Fur_Day), Wikipedia. Cites a 2013 interview with Seavor, Pile and Marlow, and 2001 reviews. *Summary, first half of the page.*
2. [Conker's Bad Fur Day programmer discusses cult classic](https://www.splicetoday.com/digital/conker-s-bad-fur-day-programmer-discusses-cult-classic), Splice Today, 2017. Chris Marlow on the tail and face code. *Summary.*

---

## Crash Bandicoot

Naughty Dog, PlayStation, 1996.

**In one sentence:** a cartoon hero with almost no texture, in dense scenery that only had to look right from one camera path.

| Dial | What they did |
| --- | --- |
| Shape | Big head, no neck, big hands and shoes, because he was only 40 to 60 pixels tall. Thin tails, straps and stripes were cut because they would flicker [maker said][1] |
| Surface | 512 triangles of plain shaded color; only his spots and shoelaces have texture [maker said][2] |
| Line | None. Black gloves and a light chest keep his parts apart [maker said][1] |
| Light | Color painted into corners stands in for texture on characters [maker said][2] |
| Color | Orange, chosen against the forests, deserts and beaches planned. Lava levels were avoided because he got lost in them [maker said][1] |
| Finish | Faces are stretched by moving the points directly, for cartoon extremes [maker said][2] |

**Trick:** which triangles are visible from each spot was worked out ahead of time, so about 800 on screen in the first game looked like far more [maker said][2].

**Works:** choosing the hero's color against the real level list. **Dated:** the corridor view. **Clash:** our camera is free, so scenery can't be faked from one side.

**In Godot:** a five-minute test. Look at the frog at real play size, turned grey, against each zone. Remove anything thinner than about two pixels. Small.

**Look at this**

- A. [Toad Village, Crash Warped (1998)](https://noclip.website/#CrashWarped/b): a later game in the series. Notice the pale flat castle behind, the dark painted path edges, and how the crates pop.
- B. [Making Crash Bandicoot, part 2](https://all-things-andy-gavin.com/2011/02/03/making-crash-bandicoot-part-2/): the makers explain the design, step by step.

**References**

1. [Making Crash Bandicoot, part 2](https://all-things-andy-gavin.com/2011/02/03/making-crash-bandicoot-part-2/), Andy Gavin and Jason Rubin, 2011. Size, color and flicker. *Summary.*
2. [Making Crash Bandicoot, part 3](https://all-things-andy-gavin.com/2011/02/04/making-crash-bandicoot-part-3/), same authors, 2011. Triangle counts, shading, visibility, animation. *Summary.*

---

## Ratchet & Clank

Insomniac, PlayStation 2, 2002.

**In one sentence:** huge views and shiny machinery, with every object type simplified in its own way as it gets further off.

| Dial | What they did |
| --- | --- |
| Shape | Rounded, riveted cartoon machinery [guess, from memory of the game] |
| Surface | Textures times corner color [measured][2] |
| Line | None |
| Light | Corner colors plus directional lights picked per piece [measured][2] |
| Color | Set by planet |
| Finish | Fog, plus a sky built in layers, with a flat pale city painted on it [measured][2][seen: A] |

**Trick:** ground has three detail levels, repeated objects melt from detailed to simple, and small plants fade out [measured][2]. A level could hold about 500,000 triangles, never all in view. The system for backgrounds was shared by Naughty Dog [maker said][1].

**Works:** depth. **Dated:** plain ground up close. **Clash:** clean sci-fi metal.

**In Godot:** a flat painted skyline is the bargain. Two or three pale cut-outs of cliffs and houses behind the harbour give depth for almost nothing. Small.

**Look at this**

- A. [Metropolis, Kerwan](https://noclip.website/#RatchetAndClank1/3): the view opens on the sky. Notice that the far city is a flat, pale picture. Fly down for the level.
- B. [Jowai Resort, Pokitaru](https://noclip.website/#RatchetAndClank1/11): a seaside level. I did not open this one.

**References**

1. [Postmortem: Insomniac Games' Ratchet & Clank](https://www.gamedeveloper.com/game-platforms/postmortem-insomniac-games-i-ratchet-clank-i-), Game Developer. Shared technology and level size. *Summary.*
2. [Ratchet viewer code](https://github.com/magcius/noclip.website/tree/master/src/RatchetAndClank), noclip.website project. Detail levels, fog, light, sky. *Direct, parts only.*

This is my thinnest section: I only saw one view.

---

## Psychonauts (2005)

Double Fine, Xbox and PC. The sequel is in [LookModern](LookModern.md).

**In one sentence:** crooked drawings turned into 3D, where nothing is straight and every mind has its own rules.

| Dial | What they did |
| --- | --- |
| Shape | Bent trunks, trees like stacked hats, wobbly bridges [seen: A, B]. Artist Scott Campbell made hundreds of loose sketches, which modelers turned into 3D [maker said][1] |
| Surface | Painted, with broad streaks and few details [seen: A] |
| Line | None as an effect; painted rings and streaks look drawn [seen: B] |
| Light | Light maps on some surfaces, vertex color on others [measured][2] |
| Color | Orange, olive and dark brown at the camp; different in each mind [seen: A, B] |
| Finish | Not judged. The viewer shows no sky |

**Works:** you know it from its outline alone. **Dated:** muddy browns, dim night areas. **Clash:** it gets odd and uneasy; keep our bends friendly.

**A useful mistake:** designers and artists worked over each other's files, until one group owned both layout and looks [maker said][1]. Our plan, greybox first and then art, avoids that.

**In Godot:** draw each prop's outline crooked on paper first. If the outline is dull, paint won't save it. Small per prop.

**Look at this**

- A. [Boathouse and Beach, night](https://noclip.website/#psychonauts/CABH_NIGHT): a crooked jetty in warm light. Notice the glowing walkway in a dark scene, which leads the eye.
- B. [Campgrounds](https://noclip.website/#psychonauts/CAMA): notice how few straight lines there are.

**References**

1. [Classic Postmortem: Double Fine's Psychonauts](https://gamedeveloper.com/audio/classic-postmortem-double-fine-s-i-psychonauts-i-), Caroline Esmurdoc, Game Developer, 2005, republished 2015. Sketches and teamwork. *Summary.* It says nothing on lighting or textures.
2. [Psychonauts viewer code](https://github.com/magcius/noclip.website/blob/master/src/psychonauts/render.ts), noclip.website project. Light maps and vertex color. *Direct, parts only.* Its author notes he is unsure how vertex color is used.

---

## Super Mario Galaxy

Nintendo, Wii, 2007.

**In one sentence:** toy-like little worlds, each a clear shape against space, with soft light and careful glow.

| Dial | What they did |
| --- | --- |
| Shape | Rounded islands and planets with thick undersides [seen: A] |
| Surface | Clean painted wood and grass; fuzzy surfaces are built from stacked layers [measured][1] |
| Line | None. Grass tops have a lighter rim [seen: A] |
| Light | Each area has separate light settings for the player, for strongly lit things and for weakly lit things [measured][2] |
| Color | Bright objects on deep blue [seen: A] |
| Finish | Glow made by picking bright parts, blurring them and adding them back [measured][3] |

**Works:** the player has his own light, so he reads anywhere. The makers also wanted the next place to go to be visible on screen [maker said][4]. **Dated:** very little. **Clash:** glossy and cheerful all over; too clean for our wharf.

**In Godot:** put the frog on his own light layer with one gentle light that only touches him, set per zone. It works alongside the edge light he already has. Small. Skip layered fur.

**Look at this**

- A. [Honeyhive Galaxy](https://noclip.website/#smg/HoneyBeeKingdomGalaxy): notice the light grass rim against the dark underside. It says "edge" with no outline.

I link only one place because I looked at only one.

**References**

1. [Fur.ts](https://github.com/magcius/noclip.website/blob/master/src/SuperMarioGalaxy/Fur.ts), noclip.website project. Fur layers. *Direct, parts only.*
2. [LightData.ts](https://github.com/magcius/noclip.website/blob/master/src/SuperMarioGalaxy/LightData.ts), same project. Player, strong and weak lights. *Direct, parts only.*
3. [ImageEffect.ts](https://github.com/magcius/noclip.website/blob/master/src/SuperMarioGalaxy/ImageEffect.ts), same project. Glow steps. *Direct, parts only.*
4. [Iwata Asks: Super Mario Galaxy](https://iwataasks.nintendo.com/interviews/wii/super_mario_galaxy/1/1), Nintendo, 2007. Making the next step visible. *Summary.*

---

## All games side by side

Details and references are in each section. "Fit" is my guess at how close it sits to our dark, inked, fun wharf.

| Game | Shape | Surface | Line | Light and shade | Color | Finish | Fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Banjo** | Chunky, sagging | Small detailed pictures, blended | Dark gaps in the picture | Tint in every corner | One mood per world | Mist, painted sky | High |
| **Spyro** | Solid masses, flared bases | Soft, low contrast | None; pale trim | Tint by area, taken from the sky | 2 or 3 per level | Color-only sky, no fog | High, as a method |
| **Sunshine** | Rounded, bare | Soft and cloudy; detail at the base | None | Warm sun, lavender shade | Green, white, blue | Layered water | Medium |
| **Jak** | Fattest and most bent | Painted seams, grain, rivets | Dark seams | Eight blended color sets | Strong, mixed | Long views | High for props |
| **Sly Cooper** | Angular, crooked | Flat hero, painted world | Ink on characters | Highlight, middle, shadow | Violet night, warm lamps | Glow, light shafts | Highest |
| **Wind Waker** | Simple, bold | Nearly flat | No black lines; white at water | Two tones | Few, by time and weather | Drawn foam and smoke | Medium; high for water |
| **Mario 64** | Plain blocks | Plain color | None | Same color, darker | Primary | Tiled sky picture | Low |
| **Conker** | Rounder | Richer Banjo | None | Up to four colored lights | Orange hero, brown world | Lively face and tail | Low |
| **Crash** | Big head, no thin parts | Hero nearly untextured | None | Corner color | Orange hero, chosen against the levels | Cartoon stretch | Medium for the hero |
| **Ratchet** | Rounded machines | Texture times tint | None | Tint plus directional lights | Per planet | Layered sky, fog | Low |
| **Psychonauts** | Crooked everywhere | Broad painted streaks | None | Light maps and tint | Orange and olive camp | Not judged | High for shape |
| **Galaxy** | Clear islands | Clean, some fuzz | None; pale rim | Hero has his own light | Bright on dark blue | Glow | Medium |

**What most share:** no black outlines on scenery, few colors per place, color in the shade, and a hero made differently from the world.

## Five lessons for our wharf

These are ideas to test in the [style corner](../../Art/FrogStandard.md), not changes to make now.

1. **Tint the world, not just the props.** Banjo, Spyro and Jak put colored light into large areas: dark at the bottom, warm near lamps, cool in shade. Ours comes from one sun and one shade color, so it looks even. Deep violet toward the waterline and under decks also answers our "deeper darks" gap. **First try:** a height tint in the shared painted shader. Small.
2. **Make the frog by different rules from the wharf.** Sly, Spyro and Crash are flatter, cleaner and stronger in color than what is behind them. **First try:** calmer skin and sweater, crisp light steps, ink on him, and none on scenery. This speaks against the thin scenery ink now being tried, so compare the two side by side.
3. **Choose the sky first, then two or three colors.** Spyro's artists found that changing the sky changed the whole level. If the sky is strong, keep the ground quiet. **First try:** the same corner under three different skies. Small, and it makes three styles look truly different.
4. **Calm middles, busy edges.** Sunshine leaves walls nearly bare with detail at the base; Spyro banned harsh detail inside tiles; Jak puts its darkest paint in the seams. This fits the developer's dislike of strong floor stripes. **First try:** less contrast in the middle of planks, more at ends, bases and seams. Small to medium.
5. **Draw the water as a picture.** Sunshine uses distance bands and hard-cut glitter. Wind Waker puts bold white lines around everything. Both barely move the surface. **First try:** three distance bands and one broken white line around posts, rocks and boat. Small. Big curling waves are a separate, larger job.

**If only one thing is tried,** do lesson 1 and lesson 3 together. They change the whole picture, which single prop tweaks have not.

## What I am least sure of

- **Sly's outlines.** The code names an outline step and a line color per object. That it is geometry on chosen objects is my reading. No maker explains it anywhere I could open.
- **Sly and Conker maker claims** come through Wikipedia, not the interviews.
- **Wind Waker's two tones** come from a fan recreation. The seven wave layers come from a news summary of a forum post.
- **Ratchet and Galaxy** rest on one picture each, plus viewer code.
- **"Small, medium, large"** and every "First try" are untested in our project.

**Could not find:** trustworthy polygon counts for Banjo, Spyro, Sunshine or Sly; texture sizes for Jak, Sly, Ratchet or Psychonauts; any maker's talk on how Sunshine, Sly or Galaxy were drawn; time stamps for talks, because no video was watched.

## Godot facts used

- [Renderers](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html): Mobile has glow, depth and height fog, depth and screen textures, decals and light maps. It has no SSAO and no normal/roughness buffer. *Summary.*
- [Spatial shaders](https://docs.godotengine.org/en/stable/tutorials/shaders/shader_reference/spatial_shader.html): `COLOR` holds vertex color, limited to 0 to 1, so vertex colors can darken or tint but not brighten unless the shader multiplies them up. *Summary.*
