# How games with a similar feel get their look

**Read with care:** written when the game was meant to look dark and stormy. That was dropped on 24 December 2026; the techniques still hold, the comparisons with "our dark look" do not.

Part of the [report](LookReport.md) for step 1 of the [art plan](../../Art/FrogStandard.md). Written 23 December 2026. **This is research, not a decision.** The classic 3D platformers are studied separately.

**Jump to:** [Five lessons](#the-five-most-useful-lessons) · [Side by side](#all-twelve-side-by-side) · [Where our wharf stands](#where-our-wharf-stands)

| He said these feel close | Added to widen the choice |
| --- | --- |
| [Borderlands](#1-borderlands) · [Arcane](#2-arcane-tv-series) · [Spider-Verse](#3-spider-verse-films) · [Psychonauts 2](#4-psychonauts-2-platformer) · [Sea of Thieves](#5-sea-of-thieves) · [No More Heroes](#6-no-more-heroes) | [Hi-Fi Rush](#7-hi-fi-rush) · [Team Fortress 2](#8-team-fortress-2) · [Guilty Gear Xrd](#9-guilty-gear-xrd) · [Pumpkin Jack](#10-pumpkin-jack-platformer) · [A Hat in Time](#11-a-hat-in-time-platformer) · [Dishonored 2](#12-dishonored-2) |

## How to read this

| Mark | Means |
| --- | --- |
| [maker said] | Someone who made it said so, in a paper, talk or interview |
| [measured] | Worked out from finished pictures or frames, by others or by us |
| [seen] | I looked at official pictures myself |
| [guess] | My own reading. Check before relying on it |

Numbers like [5] point to the reference list at the end of that title's section. Only pages I opened are listed. For articles, slides and papers I read the words, not always the pictures; the screenshots linked straight to an image are the ones I studied. Many were read through a tool that summarizes the page, so check the page itself before quoting it.

**Cost for one part-time developer:** small is a few evenings, medium is a few weeks, large is months or never finished. All costs are guesses.

**Words used**

| Word | Meaning |
| --- | --- |
| Shader | A small program that decides the color of a surface |
| Toon ramp | A strip of colors that says how light turns to shade, in steps or smoothly |
| Baked in | Painted or calculated once into the picture on the model, so it costs nothing while playing |
| Normal | The direction a surface faces. Light is worked out from it |
| Back-face shell | A slightly larger dark copy of a model, showing only its far side, so a rim peeks out as an outline. Also called an inverted hull. The frog's ink works this way |
| Edge detection | A pass over the finished picture that draws lines where depth, facing or color jumps |
| Rim light | A bright edge around a shape |
| Halftone, hatching | Shade made from printed dots, or from drawn lines |
| On twos | A pose held for two film frames, so 12 poses a second instead of 24 |
| Post-processing | Changes made to the whole finished picture |

### What our renderer allows

| We can use | We cannot use |
| --- | --- |
| Depth, so outlines and foam **from depth** work [1] | Facing and roughness of the screen, so outlines **from facing** do not [1] |
| Glow, light baked into still scenery (LightmapGI), extra full-screen passes, edge smoothing (MSAA, FXAA, SMAA) [1] | SSAO (automatic dark corners), SSR (screen reflections), volumetric fog (light shafts in air) [1] |
| Up to 8 decals (pictures projected onto surfaces) on one mesh [1] | More than 8 lamps and 8 spotlights on one mesh [1] |
| Our own light steps, with a `light()` function in the shader [2] | Subsurface scattering (light through skin or wax) [3] |
| Back-face shell with Grow, or the newer stencil outline [3]. Stencil is marked experimental, so keep our shell [2] | |

### References used throughout

| No. | Source | Supports |
| --- | --- | --- |
| [1] | [Overview of renderers](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html), Godot docs, current stable | What Mobile can and cannot do |
| [2] | [Spatial shaders](https://docs.godotengine.org/en/stable/tutorials/shaders/shader_reference/spatial_shader.html), Godot docs, current stable | `light()`, depth reading, experimental stencil |
| [3] | [Standard Material 3D](https://docs.godotengine.org/en/stable/tutorials/3d/standard_material_3d.html), Godot docs, current stable | Grow and stencil outlines, subsurface limit |
| [4] | Our own measurement, 23 December 2026. [Method](#the-numbers) | Darkest tones, color strength and fine detail in official screenshots |

---

## 1. Borderlands

**The look:** a comic artist's ink drawing wrapped around ordinary 3D models.

| Dial | How it is done |
| --- | --- |
| Shape | Chunky machines, strong outlines, slightly large hands and heads [seen]. The third game's art director puts silhouette, shape and form first [7] [maker said] |
| Surface | Ink strokes, wrinkles, stains and color accents are **painted by hand into the color picture**. Realistic bumps (a normal map) sit underneath to add form [5] [maker said] |
| Line | Two systems. **Inside lines** are painted; the third game's inking is described as all done by hand [7] [maker said]. **Outside lines** are made by the engine around characters and objects [5] [maker said]. In the second game they change weight and strength with distance [6] [maker said] |
| Light | Clear shadows from one sun replaced muddy baked light. The change from light to shade is cut short where it suits, and live ambient occlusion seats objects on the ground [5] [maker said] |
| Color | Each area has its own full-screen color setting, blended as you walk. The second game holds color strength back so it does not turn sugary [6] [maker said] |
| Finish | Bright explosions and blue or purple powers against rusty scenery [seen] |

**Standing out:** a heavy outline lifts a shape off the background [5][6] [maker said]. Characters differ in how much inside line they get: Lilith little, Brick a lot [5] [maker said].

**What makes it work:** the drawing is on the model, so it stays put when the camera moves. The first game changed style about three years in; the prototype took a few weeks and the new technology about six [5] [maker said].

**What clashes with ours:** the mood is grimy and violent, and ink covers *everything*. Fine detail is among the highest we measured: 0.037 in the third game against our 0.029 [4] [measured]. Its plank floor is full of dark streaks [seen], the thing that hurt the developer's eyes.

**Myth check:** many pages say the outline is a "Sobel" filter, a kind of edge detection. I found no maker or frame breakdown that proves it. The 2009 article says only that the lines are made by the engine and wrap the shape [5].

**For us in Godot Mobile**

| Useful part | How | Cost |
| --- | --- | --- |
| Ink painted into each prop | Our fish box method: dark strokes under lips, in joints and at worn corners, thick to thin | **Medium.** Every prop needs its own painting |
| Outline that thins with distance | `Ink.gdshader` already does this for the frog and robots | **Done** |
| One color setting per zone | Environment adjustments, blended between areas | **Small** |
| Outline on the whole screen | From depth only. It will miss creases and may shimmer on thin rope and far rails [guess] | Small to try, **not advised** |

**Look at this**

- [Borderlands 3, wooden town](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/397540/ss_6f1836277ffe8733503a9446d51b8c7eb3d20d5f.1920x1080.jpg): ink on skin and cloth is broken and tapered. Compare the floor, which is too busy for us.
- [Borderlands 3, Claptrap and poster](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/397540/ss_9868ee40f39749a4c8222502cf86525ee32c1bef.1920x1080.jpg): a bright, simple robot against dull boards, and black collected in the joints.
- [Borderlands 2, snow fight](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/49520/ss_c20610ab476bfe99172df77fe84f579d91e45a2b.1920x1080.jpg): far cliffs go pale and lose their ink.

| No. | Source | Supports |
| --- | --- | --- |
| [5] | [A Fine Line](https://www.cgw.com/Publications/CGW/2009/Volume-32-Issue-11-Nov-2009-/A-Fine-Line.aspx), Computer Graphics World, 2009 | Painted ink, engine outlines, bumps, light, time taken |
| [6] | [Interview: Borderlands 2 art director Cooke](https://gamedeveloper.com/art/interview-em-borderlands-2-em-art-director-cooke-brings-color-to-the-desert), Game Developer, year not shown to me | Color settings, line weight by distance |
| [7] | [Talking Borderlands 3](https://www.thesixthaxis.com/2019/05/01/borderlands-3-interview-bosses-promethea-4k-hdr/), Dom Leighton with Scott Kester, TheSixthAxis, 2019 | Hand inking, silhouette first |

---

## 2. Arcane (TV series)

**The look:** a moving oil painting, with light and shade brushed onto 3D characters.

| Dial | How it is done |
| --- | --- |
| Shape | Realistic bodies with sharp, simplified planes on faces [seen]. The studio spent a year on the shapes, colors and materials of one city [9] [maker said] |
| Surface | Paint is projected onto a plain 3D set, using brushes close to real ones [8] [maker said]. Highlights and shade are reported to be painted into the textures [10], a journalist's account |
| Line | Freehand lines on backgrounds, left slightly shaky [8] [maker said]. No even outline in the stills I saw [seen] |
| Light | Dark scenes alternate with high-contrast ones on purpose [9] [maker said]. Figures are often dark shapes against one glowing color [seen] |
| Color | One strong color family per scene: acid green on black, or aqua against dull red [seen] |
| Finish | Smoke and fire are handled as 2D drawings [9] [maker said]. Reported at 12 drawings a second while characters move at 24 [10], a journalist's account |

**Standing out:** areas nobody touches are softened; things characters handle are sharpened and detailed [8] [maker said].

**What makes it work:** painters choose where every bit of light goes, one shot at a time.

**What does not carry over to a game**

- Projected backgrounds only work from near the planned camera. Our player looks everywhere, so paint must be made for all sides.
- Light painted for one shot is wrong when the frog walks around the prop. Paint only shade that is *always* true: under lips, inside gaps, at the base.
- Soft-focus backgrounds would hide the next jump.

**What clashes with ours:** it is sad, violent and grown-up. Take the paint, not the mood.

**For us in Godot Mobile**

| Useful part | How | Cost |
| --- | --- | --- |
| Always-true shade painted in | `bake_shade.py`, then broad strokes over the top, as on the fish box | **Medium** |
| Sharp where he plays, soft elsewhere | Full painting on props he touches; two or three flat tones on far sheds and cliffs. This also saves work | **Small**, and it saves time |
| Drawn smoke and splash | A few painted puffs on flat cards, held for a moment each, small and brief | **Small to medium** |
| Everything repainted at this quality | A whole studio's work | **Large. Do not try** |

**Look at this**

- [VFX Voice article with stills](https://vfxvoice.com/riot-games-and-fortiche-get-revolutionary-with-arcane-season-2/): in the green-smoke still, five people read at once as black shapes, and the smoke is flat, drawn puffs.
- [How the backgrounds are painted](https://80.lv/articles/arcane-artists-show-how-they-combine-traditional-art-3d-for-backgrounds): a short piece with the studio's video. Notice how plain the 3D is before the paint. I read the page and did not watch the video.
- [Official trailer](https://www.youtube.com/watch?v=fXmAurh012s): pause on any wall and count the brush sizes. I checked the link and did not watch it for this report.

| No. | Source | Supports |
| --- | --- | --- |
| [8] | [Arcane artists show how they combine traditional art and 3D](https://80.lv/articles/arcane-artists-show-how-they-combine-traditional-art-3d-for-backgrounds), Gloria Levine, 80 Level, 2025 | Projected paint, shaky lines, soft and sharp areas |
| [9] | [Riot Games and Fortiche get revolutionary](https://vfxvoice.com/riot-games-and-fortiche-get-revolutionary-with-arcane-season-2/), Trevor Hogg, VFX Voice, 2025 | 2D smoke and fire, contrast planning, a year on one city |
| [10] | [Why Netflix's Arcane looks so good](https://www.redsharknews.com/why-netflixs-arcane-looks-so-good-how-fortiche-ramped-up-the-animation-pipeline), David Winter, RedShark News, 2024 | Painted light, 12 a second. **Does not quote the makers** |

---

## 3. Spider-Verse (films)

**The look:** a printed comic page that moves, with dots for light, lines for shade and no blur.

Mostly about *Into the Spider-Verse* (2018).

| Dial | How it is done |
| --- | --- |
| Shape | Stylized but fairly natural people in a dense city [seen] |
| Surface | A rule against smooth blends of color. Dots and steps do that job [11] [maker said] |
| Line | Lines were drawn as part of the animation, not as a texture [11] [maker said]. Lines fixed in a texture slid out of place as heads turned, notably at the jaw. A learning tool guessed the lines and artists fixed them, starting from about 600 frames per character [13] [maker said] |
| Light | Light is built from dots and shade from lines that taper thick to thin [12] [maker said] |
| Color | Violet shade against orange light, with strong red and blue on the hero [seen] |
| Finish | No motion blur: repeated, stepped images and drawn smears instead [11][12] [maker said]. Out-of-focus areas split into shifted colors, like bad printing [11] [maker said]. Glows are dots [12][14] [maker said]. Explosions reuse a library of hand drawings [11] [maker said] |

**On twos:** mostly, with some shots faster or slower [11] [maker said]. They animated smoothly first, then removed every second pose. Hair and cloth were still simulated smoothly, or they jumped [12] [maker said]. Smears last one or two frames only [12] [maker said].

**What makes it work:** every effect copies something from printing, so the tricks feel like one idea.

**What does not carry over to a game**

- The look was made almost entirely after rendering, with more than 25 tools, shot by shot [14] [maker said]. A game cannot fix each shot.
- The film knows where the camera is. Ours turns freely, so screen dots would crawl over surfaces [guess].
- Our rule is no flicker. Dots and hatching over large areas while running are the biggest risk in this report.
- Poses on twos would make jumps feel late if they touched the frog's movement [guess].

**What clashes with ours:** city neon, glitches and flashing cuts.

**For us in Godot Mobile**

| Useful part | How | Cost |
| --- | --- | --- |
| Drawn splash, dust and hit bursts | A small set of flat, hard-edged shapes that grow, hold and vanish | **Small to medium** |
| Violet shade against warm light | Already in `PaintedStep.gdshaderinc`. Push it further | **Small** |
| Hatching at the edge of shade | Painted into the prop, never over the screen, and only close up | **Medium, risky.** Test for flicker first |
| Robots posed on twos | Hold poses on robots only; movement and hits stay smooth. It suits clockwork | **Small** to try |
| Screen dots, split colors | Possible, but split colors are already on our leave-out list | **Not advised** |

**Look at this**

- [Goblin fight still](https://www.cartoonbrew.com/wp-content/uploads/2018/12/SpiderVerse_arf120.1045_lm_v2.jpg): the explosion is flat puffs in about four colors, with yellow rays broken into dashes. We could build that.
- [Miles in his bedroom](https://www.cartoonbrew.com/wp-content/uploads/2018/12/SpiderVerse_ias330.1071_lm_v1.jpg): a calm frame. Dots show only near the window; the rest is big quiet shapes.
- [Official trailer](https://www.youtube.com/watch?v=g4Hbz2jLxvQ): step through a swing to see held poses. I checked the link and did not watch it for this report.

| No. | Source | Supports |
| --- | --- | --- |
| [11] | [If it's not broke, break it](https://www.cartoonbrew.com/feature-film/if-its-not-broke-break-it-sony-imageworks-renegade-approach-to-spider-man-into-the-spider-verse-167321.html), Ian Failes with Danny Dimian, Cartoon Brew, 2018 | Dots, hatching, twos, misprint blur, drawn explosions |
| [12] | [How Into the Spider-Verse got its mind-blowing look](https://creativebloq.com/features/how-into-the-spider-verse-got-its-mind-blowing-look), Nadia Stefyn, Creative Bloq, year not shown, marked sponsored | Dots for light, lines for shade, how twos were made |
| [13] | [Ink lines and machine learning](https://www.fxguide.com/?p=246246), Mike Seymour with Pav Grochola, fxguide, 2019 | Why texture lines failed on faces, the learning tool |
| [14] | [Rule book rewrite](https://www.foundry.com/insights/film-tv/graphic-look-in-comp-spiderman), Foundry with Sony Imageworks, year not shown | Look made after rendering, 25-plus tools, dot glows |

---

## 4. Psychonauts 2 (platformer)

**The look:** a crooked toy theater where every level is painted by a different mind.

**I could not find a technical breakdown by the makers,** so most of this is from pictures.

| Dial | How it is done |
| --- | --- |
| Shape | The house rule is "wonk": nothing symmetrical, sizes mismatched, all slightly off [15] [maker said]. Huge heads, thin limbs [seen] |
| Surface | Real materials on odd shapes: stitched leather, knitted hats, brass goggles [seen]. Characters were painted by hand in Substance 3D Painter [16] [maker said] |
| Line | No outline on Raz in ordinary scenes. One psychedelic level uses glowing colored edges on a monster [seen] |
| Light | Theatrical: one warm key light on faces, dark cool surroundings [seen] |
| Color | Each mind has its own few colors: yellow and green, hot pink, or deep teal with a yellow moon [seen] |
| Finish | Fog, glow, blurred distance and some color fringing [seen] |

**Standing out:** Raz is brown and orange with red goggles, and stays readable in green, blue and teal places [seen]. In the yellow level he runs over a blue rug that sets him off [seen]. Useful surfaces such as swings and trampolines share a design language within a world; I saw this only in a search result for a GamePro interview.

**What makes it work:** shape carries the style, so light and color can change completely between levels and it is still the same game.

**What clashes with ours:** the fringing and blur soften the picture, and some levels are visually loud. Little else: this is the closest match in tone, funny and odd without being cruel [guess].

**For us in Godot Mobile**

| Useful part | How | Cost |
| --- | --- | --- |
| A "crooked rule" for scenery | Lean and taper sheds, posts and windows, but keep landings level, as [Props](../../Art/Props.md) says. Bend models in Blender | **Small per prop** |
| Few colors per zone | Fill in the [mood sheet](../../Art/Zones.md#mood-sheet), then cut to three color families | **Small** |
| Quiet patch behind the hero | Plain, contrasting ground on the main path | **Small** |
| Cloth, leather and brass as real materials | More modeling and texture work than flat paint, and would pull away from our brushwork | **Large** |

**Look at this**

- [Yellow and green level](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/607080/ss_842ea7e52cdff28d9c7ee04ed65897a4b23fb33d.1920x1080.jpg): a very busy place, but the floor is plain and the path is one bright color.
- [Night camp](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/607080/ss_1b156e3250ef88e8a561c43e99a62cbbf5c6f26f.1920x1080.jpg): stormy teal sky with one orange glow. It is dark, funny and not scary, which is our target mood.
- [Pink dental level](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/607080/ss_6dc34a4d2eeb251e8263aa119bb0970e290b949d.1920x1080.jpg): one color family holds a strange place together.

| No. | Source | Supports |
| --- | --- | --- |
| [15] | [Psychonauts 2 interview](https://gamerant.com/psychonauts-2-interview-double-fine-mental-health-empathy-brand/), Christian Harrison with Lisette Titre-Montgomery, Game Rant, 2021 | The "wonk" rule |
| [16] | [Bringing the Psychonauts to life](https://www.doublefine.com/news/bringing-the-psychonauts-to-life), Harper Jay Harper, Double Fine, 2022 | Hand-painting characters. Page includes the talk's video, which I did not watch |
| [17] | [The Art Direction of 'Psychonauts 2'](https://gdcvault.com/play/1027869/The-Art-Direction-of-Psychonauts), Lisette Titre-Montgomery, GDC, 2022 | Description only: each level had its own approach. **Best talk to watch next** |

---

## 5. Sea of Thieves

**The look:** big simple shapes and clean painted wood under the best stylized sea in games.

| Dial | How it is done |
| --- | --- |
| Shape | Thick timber, chipped corners, fat rope, sagging lines [seen] |
| Surface | Broad planks with a few scratches, little fine grain [seen] |
| Line | No outline. Dark gaps between planks do that job [seen] |
| Light | Realistic soft light and shadow, warm sun and blue-green shade [seen] |
| Color | Strong sea and sky; faded wood; bright sails and lamps [seen] |
| Finish | Water, clouds, ropes and weather carry the scene. See below |

**The sea** [18] [maker said]

- Waves come from a standard ocean simulation (called FFT).
- Color blends from a **deep color** to a **lit-through color** by view angle, sun direction and how near a wave peak it is.
- Foam appears on peaks and around anything touching the water, using depth. It is blurred as it spreads, then mixed with **foam painted by artists**.
- Storms get more foam; calm water only gets foam around objects.

**The clouds** are solid models with simple light, not costly fog. They are drawn separately, blurred and given a wobbly edge. Far clouds get a hard, cartoon edge [18] [maker said].

**The ropes** are not simulated. A formula gives the sagging curve and a shader bends a tube to fit [18] [maker said].

**What makes it work:** the behavior is believable first, then stylized on top. Rare says so about its water [19] [maker said].

**What clashes with ours:** soft realistic light and no ink. Its wood is plainer than ours and it relies on wide sea views.

**For us in Godot Mobile**

| Useful part | How | Cost |
| --- | --- | --- |
| Lit-through wave tops | In `HarbourWater.gdshader`, blend to a brighter green near the peak and toward the sun. We already have four waves to ask for height | **Small.** Best value in this section |
| Two kinds of foam, both painted | Depth foam around posts and hulls, crest foam from wave height, one hand-painted foam picture | **Small to medium** |
| Hard-edged far clouds | Already in our sky shader. Keep them | **Done** |
| Modeled clouds | A few painted cloud shapes drifting slowly | **Medium** |
| Sagging ropes | Bend a tube once in Blender or a script. No need to calculate it live unless both ends move | **Small** |
| Ocean simulation | Too much for a backdrop, and on our leave-out list | **Large. Skip** |

**Look at this**

- [Fleet at sea](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1172620/ss_ec623c77d75dfa098c622b547b1ab21ad4cae0a8.1920x1080.jpg): the water is dark and quiet with only small foam patches. Ours has larger white patches.
- [Painted hull](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1172620/ss_1d1989435afbc1ff8d8ec4d61283e41a30208337.1920x1080.jpg): teal and cream planks, close to our boat. Detail is one dark gap and a few chips per plank.
- [Stone pier](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1172620/de2eb59caf773847bb3906602295ce5c180879f7/ss_de2eb59caf773847bb3906602295ce5c180879f7.1920x1080.jpg): large blocks and clear outlines against a plain sky.

| No. | Source | Supports |
| --- | --- | --- |
| [18] | [The Technical Art of Sea of Thieves](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf), Ang, Catling, Cifariello Ciardi and Kozin, Rare, SIGGRAPH, 2018. Read in full | Water, foam, clouds, ropes, lightning |
| [19] | [Sea of Thieves started with photorealistic water](https://mcvuk.com/development-news/rares-sea-of-thieves-started-with-photorealistic-water/), MCV, quoting Mark Lucas of Rare, year not shown to me | Real behavior first, style on top |

---

## 6. No More Heroes

**The look:** cheap, punky and flat, with hard black shadows and an old arcade game for a menu.

| Dial | How it is done |
| --- | --- |
| Shape | Lanky, fashion-drawing people in plain, boxy places [seen] |
| Surface | Simple photo-like or flat textures with little detail in the first game; shinier, realistic materials in the third [seen] |
| Line | No steady outline that I could see [seen] |
| Light | Shade falls as a nearly solid dark shape on people and ground in the first game [seen] |
| Color | Dull world, then one hot color: a glowing sword, red or pink bursts [seen] |
| Finish | Chunky pixel hearts, meters and tigers on screen; bursts of square bits [seen] |

**From the makers:** the first game used cel shading (flat steps of light) as a nod to their earlier *Killer7*, and made it grittier so it would not look the same [20] [maker said].

**Standing out:** the glowing sword is the brightest thing on screen [seen].

**What makes it work:** the plain world is a stage for a few loud, confident graphic ideas.

**What clashes with ours:** blood, bare streets and a cynical tone. Hard black shade would also break our rule that shade keeps its color.

**Ask the developer:** which part feels close? The heavy shadows, the pixel menus, the attitude or the bursts? They lead to different styles.

**For us in Godot Mobile**

| Useful part | How | Cost |
| --- | --- | --- |
| Bold solid shade | Deep violet-navy shade shapes. Fewer steps, darker low end | **Small** |
| A menu with its own personality | Painted tin signs, net floats or stamped fish-box lettering | **Medium** |
| One loud color for attacks | Pink is already kept for the tongue. Make the hit burst bolder | **Small** |

**Look at this**

- [First game, by the beach](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1420290/ss_dc06d5650b80fd0e30c1ab7611e70f1d2ec2512f.1920x1080.jpg): the hero is nearly a black cut-out against pale ground.
- [First game, black and white scene](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1420290/ss_0f664e8ae5a12155c59a5631d2627e10785365bc.1920x1080.jpg): shape and shade do all the work without color.
- [Third game, boss fight](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1744330/ss_08fbe05ec6c788b3782af259f5d153c9c797e4bc.1920x1080.jpg): two colors and square bits. Bold, but far too much flashing for us.

| No. | Source | Supports |
| --- | --- | --- |
| [20] | [No More Heroes devs reflect on the game's creation](https://nintendoeverything.com/no-more-heroes-devs-reflect-on-the-games-creation/), Brian, quoting Takashi Kasahara, Nintendo Everything, 2015 | Cel shading, *Killer7*, the grittier look |

The pictures of the first game are from its 2021 PC version, not the Wii original.

---

## 7. Hi-Fi Rush

**The look:** a Saturday-morning cartoon in full 3D, crisp and bright, where even shadows are drawn.

| Dial | How it is done |
| --- | --- |
| Shape | Clean angular shapes, big readable props [seen] |
| Surface | Flat color with a few darker patches; the floor is almost empty [seen] |
| Line | Thin dark lines on characters and scenery [seen]. An outline pass runs over the finished picture [22], from a reader's notes on the talk |
| Light | Two tones only: lit and shade [23], notes on the talk. Scenery and characters are lit by separate systems [23], same |
| Color | A strong color family per area, with the hero in yellow and red [seen] |
| Finish | Comic bursts with lettering on big hits [seen]. **Dots** for fog, glow and bounced light; **hatching** for shadows and dark corners [22], notes on the talk |

**Technical points worth knowing** (from detailed notes on the makers' 2024 talk [22][23])

- Lamps project a **cut-out pattern** instead of a soft falloff. The art director made seven patterns.
- Dots on *surfaces* are fixed to the world, not the screen. Only glow and fog dots are fixed to the screen.
- Face shadows use a painted map that says when each part of the face goes dark as the light turns.
- Far characters get cheap blob shadows made of simple capsules.

The makers confirm toon shading on the whole world, characters and scenery, at 60 frames a second [21] [maker said].

**What makes it work:** *everything* follows the same drawing rule, including shadows, fog and lamps.

**What clashes with ours:** squeaky-clean city, thin even lines and no brushwork. Much of it relies on a heavily changed Unreal Engine.

**For us in Godot Mobile**

| Useful part | How | Cost |
| --- | --- | --- |
| Quiet floor under a detailed world | Two or three close tones per plank and few dark gaps | **Small** |
| Painted-edge lamp pools | A brushy light shape as a decal or projector picture under each lantern. At most 8 decals per mesh | **Small** |
| Hero lit apart from the world | We have rim light on the frog. Add a steady minimum brightness so he never sinks into shade | **Small** |
| Same rule for shadows | A ragged brushed edge on cast shadows, held still in the world | **Medium** |
| Full toon renderer | Their version needs data our renderer does not have | **Large. Skip** |

**Look at this**

- [Lava area](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1817230/ss_8a13650ffe930da77593dae80f0118588c46a5ca.1920x1080.jpg): **the best picture here for our floor.** Wild background, nearly empty ground, hero found at once.
- [City view](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1817230/ss_7dfaee4616fbed65b2b0fcb82d55dc0a957fd8a5.1920x1080.jpg): distance fades to blue, so a crowded view still reads.
- [Big hit](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1817230/ss_3e17ba9ca8dd57d0911881995e5a3e2ab7dd31f1.1920x1080.jpg): a drawn burst. Fun, but too large and bright to copy whole.

| No. | Source | Supports |
| --- | --- | --- |
| [21] | [3D Toon Rendering in 'Hi-Fi RUSH'](https://gdcvault.com/play/1034330/3D-Toon-Rendering-in-Hi), Kosuke Tanaka and Takashi Komada, Tango Gameworks, GDC, 2024 | Description only: whole world toon shaded, 60 frames a second |
| [22] | [Notes on the talk, part 1](https://www.gcores.com/articles/181912) (Chinese), Hakumen, GCORES, 2024 | Dots, hatching, face shadows, outline pass |
| [23] | [Notes on the talk, part 2](https://www.gcores.com/articles/182264) (Chinese), Hakumen, GCORES, 2024 | Two-tone light, cut-out lamps, separate character light |

---

## 8. Team Fortress 2

**The look:** an early 20th-century magazine illustration, with clear people in front of quiet painted buildings.

The best-documented look here. Everything marked [24] comes from the makers' paper, which I read.

| Dial | How it is done |
| --- | --- |
| Shape | Nine classes you can tell apart as pure black shapes. Clothing folds repeat the outline. Buildings avoid being too crooked or repeating too much [24] [maker said] |
| Surface | Hand-painted color with loose, visible brush strokes and little fine detail. Early textures were watercolor on canvas, scanned; later ones were photos filtered and brushed over [24] [maker said] |
| Line | **None.** Bright rims mark the edges [24] [maker said] |
| Light | Never fully dark on the far side. A painted strip maps light to color: grey-white in light, a **thin reddish band** at the border, then **cool shade, not black** [24] [maker said] |
| Color | Near real, but stronger. Red team: warm, wood, angles. Blue team: cool, metal, square. Mostly muted, with small strong spots [24] [maker said] |
| Finish | The far background is modeled with less detail so it does not distract [24] [maker said] |

**Two ideas worth stealing**

- Strokes belong **on the object**, not on the screen, because then they hold still as you move [24] [maker said]. That is our no-flicker rule.
- Rim light is stronger on surfaces facing **up**, because people expect light from above [24] [maker said]. Our frog already does this.

**What makes it work:** detail is removed so the important things can be seen in a hurry.

**What clashes with ours:** no ink, and soft, rounded light rather than hard steps.

**For us in Godot Mobile**

| Useful part | How | Cost |
| --- | --- | --- |
| Warm band where light meets shade | A narrow warm tint between our steps in `PaintedStep.gdshaderinc`. "Coloured edges" in our [light test](../../Images/light-options.jpg) tried a version; it was subtle alone | **Small** |
| Painted light strip | Replace the numbers in our shader with a small strip picture that he can repaint | **Small** |
| Black-shape test | Fill the frog and each robot with black and check that each can be named | **Small** |
| Bounced light on characters | Light probes with baked light | **Medium** |

**Look at this**

- [Heavy firing](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/440/0000002579.1920x1080.jpg): red boards behind him are plain. He is dark with a bright edge.
- [Coal company roof](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/440/0000002575.1920x1080.jpg): old wood shown with broad tone changes, not grain.
- [Figures 5 to 7 in the paper](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf): the brushed texture, each light layer and the actual color strip.

| No. | Source | Supports |
| --- | --- | --- |
| [24] | [Illustrative Rendering in Team Fortress 2](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf), Mitchell, Francke and Eng, Valve, 2007. Read as text | Everything marked above |

---

## 9. Guilty Gear Xrd

**The look:** 3D models that pass for hand-drawn anime.

| Dial | How it is done |
| --- | --- |
| Shape | Drawn proportions, remade by hand. About 500 bones per character let animators bend them for each pose [25, 30:42] [maker said] |
| Surface | Two color pictures: one for lit areas, one for shaded areas, so artists choose the exact shade color [25, 22:04] [maker said]. No bump textures [25, 14:35] [maker said] |
| Line | **Outside:** back-face shell [25, 23:16] [maker said]. Artists paint its width point by point: 0 is no line, half is normal, 1 is double [26, slides 49–50] [maker said]. **Inside:** drawn in the texture, laid out so they stay sharp up close [25, 27:15] [maker said] |
| Light | Lit or shaded, nothing between. Artists paint which parts fall into shade sooner [25, 54:05 and 56:53], and adjust facing directions by hand [25, 18:57] [maker said] |
| Color | Strong, clean character colors before duller, softer stages [seen] |
| Finish | Poses held like drawn animation rather than gliding [25, 29:21] [maker said]. Hit effects are drawn pictures that switch each frame [25, 47:28] [maker said] |

**Standing out:** each character has a private light that does not change between stages, so shadows never mislead [25, 51:43–52:27] [maker said].

**What makes it work:** nothing is left to the computer. Every shade shape is chosen.

**What clashes with ours:** its makers note the fixed light suits a fixed camera [25, 52:49]. The surfaces are clean cel color, not paint. The hand work per character is enormous.

**For us in Godot Mobile**

| Useful part | How | Cost |
| --- | --- | --- |
| Ink width painted by hand | Read a vertex color (a value stored on each point) in `Ink.gdshader`: thick under the hat and jaw, thin on fingers, none in the mouth | **Small.** One line of shader, an evening of painting |
| No gaps in the shell at hard corners | Store smooth directions just for the outline [26, slides 57–61] | **Small to medium** |
| A chosen shade color | A shade picture for the frog, so green turns blue-green and red turns wine | **Small** for one character |
| Forced shade areas | Paint "always dark" under the hat brim and sweater hem | **Small** |
| Held poses on the frog | Would fight our smooth, responsive movement | **Not advised** for him |

**Look at this**

- [Character close-up](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/520440/ss_64b32bcbaff2a6d4bd2edf6883273792b53b3ccc.1920x1080.jpg): line width changes along the hand and face. Shade is a warm color, never grey.
- [Versus screen](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/520440/ss_a2d3c6b596b950fe25eb295df12ac45954203635.1920x1080.jpg): inside lines at belts and folds.
- [The makers' GDC talk](https://www.youtube.com/watch?v=yhGjCzxJV3E): start at 22:04 for shade colors, 23:16 for outlines and 29:21 for held poses.
- [Outline lecture slides](https://docswell.com/s/ASW_Academy/5LVY67-GG-Toonline-Eng): slides 20–28 show the shell. Slides 71–76 show how to fix ugly gaps.

| No. | Source | Supports |
| --- | --- | --- |
| [25] | [Guilty Gear Xrd's Art Style: the X factor between 2D and 3D](https://www.youtube.com/watch?v=yhGjCzxJV3E), Junya Motomura, Arc System Works, GDC, 2015. **I read a [machine-made summary](https://videohighlight.com/v/yhGjCzxJV3E), not the whole talk, so times are approximate** | Shade picture, shell, inside lines, private lights, held poses |
| [26] | [Toon line control techniques](https://docswell.com/s/ASW_Academy/5LVY67-GG-Toonline-Eng), Arc System Works Academy, year not shown | Line width values, fixes at corners and gaps |
| [27] | [GDC 2015 report](https://www.famitsu.com/news/201503/08073525.html) (Japanese), Yoichi Furuya, Famitsu, 2015 | A second account: texture lines looked jagged, private lights, 400 to 600 bones |

---

## 10. Pumpkin Jack (platformer)

**The look:** simple PlayStation 2-style models made rich by colored fog and glowing light.

**The most relevant to our situation:** made essentially by one person, who started weak at 3D and learned Unreal from online lessons [28] [maker said]. He names *Jak and Daxter* and *MediEvil* as his models [28][29] [maker said]. It took him about four years by March 2020 [29] [maker said].

| Dial | How it is done |
| --- | --- |
| Shape | Chunky, crooked sheds, posts and trees; one big pumpkin head [seen] |
| Surface | Plain, soft textures with broad wood grain. Little detail survives in the fog [seen] |
| Line | None [seen] |
| Light | A few strong glows against a dark, colored haze [seen] |
| Color | Two or three per scene: violet and green, violet and orange, or red and yellow [seen]. Strongest color of the eleven games measured, 0.68 against our 0.27 [4] [measured] |
| Finish | Thick colored fog, glow, sparks, flat white dust puffs [seen]. Each level has 6 or 7 distinct moods [28] [maker said] |

**Standing out:** the head glows orange, the warmest thing in a cool scene [seen].

**What makes it work:** the fog hides simple models and turns them into clean shapes. It has the least fine detail of the eleven games measured, about half ours (0.014 against 0.029), yet looks full [4] [measured].

**What clashes with ours:** Halloween ghosts and skeletons, heavy purple, and light shafts that may use effects our renderer lacks [guess]. No ink or brushwork.

**For us in Godot Mobile**

| Useful part | How | Cost |
| --- | --- | --- |
| Bold color per area | Stronger fog, sky and sun colors, saved as one Environment each | **Small. Best value in this report** |
| Layers of distance | Depth fog plus two or three flat, pale layers of sheds and cliffs | **Small** |
| Fake light shafts and haze | Soft see-through cards near lamps and gaps. Real volumetric fog is not available to us | **Small to medium** |
| Flat dust puffs | Solid pale shapes that shrink rather than fade | **Small** |

**Look at this**

- [Village and rail](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1186640/ss_ed285dd77e6639f44485095fa1456f36390c3ab9.1920x1080.jpg): wooden towers, very like a wharf, in only about three tones. Notice the solid white dust.
- [Moonlit boss](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1186640/ss_135333cd5edb17ed08117173573905528c8e6d5c.1920x1080.jpg): foreground, middle and back are three separate colors.
- [Graveyard fight](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1186640/ss_4745f3354893cbc1977f652250adc50bbbb53272.1920x1080.jpg): simple models, lots of mood, and an orange head you cannot lose.

| No. | Source | Supports |
| --- | --- | --- |
| [28] | [Pumpkin Jack interview](https://www.actugaming.net/interview-pumpkin-jack-agfd-351740) (French), Florian with Nicolas Meyssonnier, ActuGaming, 2020 | Solo work, learning online, 6 or 7 moods, influences |
| [29] | [Pumpkin Jack interview](https://goombastomp.com/pumpkin-jack-interview/), Campbell Gill, Goomba Stomp, 2020 | Four years, simple *Jak* look |

I found no maker's account of his lighting or materials.

---

## 11. A Hat in Time (platformer)

**The look:** a bright toy box with simple shapes, crisp shadows and glossy edges.

| Dial | How it is done |
| --- | --- |
| Shape | Big heads, big hats, tiny legs [seen]. The heroine began as a ball, a block and a top hat [31] [maker said] |
| Surface | Ranges from flat color to stretched wood grain; not always consistent [seen] |
| Line | None [seen] |
| Light | Three parts: **hard cast shadows, a blend from light to shade with a sharp boost, and a bright outer edge**. The maker says it looks a bit like plastic [30] [maker said] |
| Color | Very strong and changing by chapter: blue and orange harbor, violet void, red and green night [seen] |
| Finish | Glow, soft puffs, stars, speed lines [seen] |

**Standing out:** the three-part light gives characters more tones than the scenery and helps separate them [30] [maker said]. The yellow cape and purple hat work almost everywhere [seen].

**What makes it work:** character, color and charm. Players forgive plain scenery.

**A useful story:** the team first chose cel shading because it hid weak modeling, seams and thin textures [30][31] [maker said]. They moved on once they could do better. Style can cover weak spots.

**What clashes with ours:** the plastic shine is close to the "smooth, generic" look he dislikes. Its harbor floor has strong orange stripes, which he would not enjoy.

**For us in Godot Mobile**

| Useful part | How | Cost |
| --- | --- | --- |
| More tones on the frog than on scenery | Three steps and a rim on him; two steps on scenery | **Small** |
| Color changes by area | As in Pumpkin Jack | **Small** |
| Simple models with one good idea each | A hat, a belly or a crank that names the character from far away | **Small per model** |

**Look at this**

- [Harbor town](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/253230/ss_eb442a7301b8a0d8e94c4064575ebe68d77deb12.1920x1080.jpg): a wharf like ours. The characters read well, but the floor stripes are a warning.
- [Violet void](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/253230/ss_1b984b79fb64d3b91a79c185d760c90f9f7ff60a.1920x1080.jpg): a stormy brushed sky and a dark villain, still playful. Close to our mood with very little in it.
- [Scooter jump](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/253230/ss_40164f47cf9968dca15a1e70547bf286b32b93c1.1920x1080.jpg): a plain sky behind the hero makes the jump readable.

| No. | Source | Supports |
| --- | --- | --- |
| [30] | [Jonas Kaerlev talks A Hat in Time](https://zeldauniverse.net/2014/05/25/exclusive-jonas-kaerlev-talks-a-hat-in-time-and-his-inspirations-from-zelda-2/), Reece Heather, Zelda Universe, 2014 | Three-part light, hidden seams. Three years before release, so the final game may differ |
| [31] | [An in-depth interview with Jonas Kaerlev](https://goombastomp.com/?p=102577), Kyle Rogacion, Goomba Stomp, 2017 | Cel shading hid mistakes, first block model |

---

## 12. Dishonored 2

**The look:** a 19th-century oil painting you can walk through, made by taking detail *away*.

Useful for how to paint surfaces. The tone is wrong for us.

| Dial | How it is done |
| --- | --- |
| Shape | Slightly exaggerated faces and hands; tall, heavy buildings [seen] |
| Surface | Painted by hand in Photoshop with **one shared set of brushes**. The main aim was to **remove noise**. Medium-size detail does the work; very fine detail weakened the style [32] [maker said] |
| Line | None [seen] |
| Light | Realistic, low sun and strong window light, deep shade [seen] |
| Color | Browns, golds and dull greens, with red as the accent [seen]. Real 19th-century paintings were used as reference [32] [maker said] |
| Finish | Haze in the distance and light shafts [seen] |

**How they paint a surface** [32] [maker said]

1. An in-house tool makes a rough start, then an artist paints over it.
2. Automatic wear on metal edges was too noisy, so they **erased parts by hand**.
3. Busy areas are set beside calm ones, so wear never looks even.
4. One grey picture plus a mask lets the engine recolor the same prop.

**What makes it work:** every surface has somewhere for the eye to rest.

**What clashes with ours:** grim, realistic, no ink, slow and stealthy. It also leans on modern realistic light.

**For us in Godot Mobile**

| Useful part | How | Cost |
| --- | --- | --- |
| Fewer brushes, used everywhere | Choose three strokes: broad, dry edge, ink. Use only those in our paint scripts | **Small** |
| Busy next to calm | On each prop, leave about half the area nearly plain [guess at the amount] | **Small** |
| Hand-erase automatic wear | After `bake_shade.py`, remove most worn edges and keep two or three big ones | **Small per prop** |
| Recolor one prop | Already possible with our six-paint method | **Done** |

**Look at this**

- [Sunset over the bay](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/403640/ss_29982f240a3bca5bcf7f4a2150b88ea7de240df0.1920x1080.jpg): cliffs, haze and water in a few brown and gold tones, with the detail kept to the foreground.
- [How they made the materials](https://80.lv/articles/asset-material-production-in-dishonored-2/): the best practical painting article in this report. Look at where wear is *missing*.
- [Wall materials](https://80.lv/articles/the-wall-materials-of-dishonored-2): the same approach on old walls. I read the text only.

| No. | Source | Supports |
| --- | --- | --- |
| [32] | [Asset and material production in Dishonored 2](https://80.lv/articles/asset-material-production-in-dishonored-2/), 80 Level, year not shown to me | Shared brushes, removing noise, wear, recoloring, references |
| [33] | [The wall materials of Dishonored 2](https://80.lv/articles/the-wall-materials-of-dishonored-2), 80 Level, year not shown to me | Hand-painted base, shared material library |

---

## All twelve side by side

| Title | Shape | Surface | Line | Light | Color | Finish |
| --- | --- | --- | --- | --- | --- | --- |
| Borderlands | Chunky | Ink painted in | Painted inside, engine outside | Clear sun shadows | Rust plus bright powers | Color setting per area |
| Arcane | Real, simplified | Brushed light and shade | Shaky, few | Dark shapes on glow | One family per scene | Drawn smoke and fire |
| Spider-Verse | Natural, stylized | Dots, no blends | Drawn per shot | Dots and hatching | Violet and orange | On twos, no blur |
| Psychonauts 2 | Crooked | Real materials | None, usually | Stage light | New set per mind | Fog, glow, blur |
| Sea of Thieves | Thick, simple | Clean broad planks | None | Soft, real | Strong sea and sky | Water and clouds |
| No More Heroes | Lanky, boxy | Plain | None seen | Solid dark shade | Dull plus one hot color | Pixel menus |
| Hi-Fi Rush | Clean, angular | Flat | Thin, everywhere | Two tones | Bright, by area | Dots, hatching, bursts |
| Team Fortress 2 | Named by outline | Loose brush, low detail | None; rim light | Warm to cool strip | Muted plus spots | Simple far scenery |
| Guilty Gear Xrd | Drawn, posed by hand | Lit and shade pictures | Shell, hand-set width | Hard, hand-placed | Clean, strong | Held poses |
| Pumpkin Jack | Chunky, crooked | Plain | None | Glows in haze | Two or three, strongest | Thick fog |
| A Hat in Time | Big head, tiny legs | Simple, mixed | None | Hard shadow, rim | Very strong | Glow, puffs |
| Dishonored 2 | Heavy, exaggerated | Painted, noise removed | None | Real, low sun | Brown, gold, red | Haze |
| **Our wharf** | Chunky, fairly straight | Brushed; fish box best | Thin, on nearly everything | Two steps, pale violet shade | Many mid tones, soft | Light lilac fog |

### The numbers

Middle value across each game's official store screenshots, shrunk to 600 × 338 [4] [measured].

| Game | Pictures | Darkest tones | Middle tone | Brightest tones | Color strength | Fine detail |
| --- | --- | --- | --- | --- | --- | --- |
| Psychonauts 2 | 14 | 0.08 | 0.29 | 0.76 | 0.49 | 0.017 |
| Sea of Thieves | 8 | 0.07 | 0.31 | 0.71 | 0.51 | 0.019 |
| Borderlands 2 | 17 | 0.08 | 0.35 | 0.81 | 0.36 | 0.029 |
| Borderlands 3 | 8 | 0.05 | 0.24 | 0.66 | 0.41 | 0.037 |
| No More Heroes | 5 | 0.12 | 0.45 | 0.69 | 0.22 | 0.025 |
| Hi-Fi Rush | 5 | 0.11 | 0.31 | 0.85 | 0.51 | 0.038 |
| Team Fortress 2 | 15 | 0.04 | 0.29 | 0.68 | 0.30 | 0.024 |
| Guilty Gear Xrd | 16 | 0.09 | 0.39 | 0.91 | 0.43 | 0.032 |
| Pumpkin Jack | 9 | 0.08 | 0.27 | 0.57 | 0.68 | 0.014 |
| A Hat in Time | 20 | 0.07 | 0.31 | 0.75 | 0.63 | 0.018 |
| Dishonored 2 | 8 | 0.06 | 0.22 | 0.63 | 0.44 | 0.025 |
| **Our wharf now** | 4 | **0.26** | **0.59** | 0.79 | **0.27** | 0.029 |
| Our target painting | 1 | 0.17 | 0.51 | 0.79 | 0.25 | 0.043 |

- **Tones** run from 0 (black) to 1 (white). Darkest is the level that 5% of the picture falls below; brightest is the level that 95% falls below.
- **Color strength** is 0 for grey and 1 for pure color. **Fine detail** is the average jump between neighboring dots.
- **Be careful with these.** Store pictures are chosen to sell and some include menus or night scenes. Ours are four daytime views cut from [wharf-repaint.jpg](../../Images/wharf-repaint.jpg). The large gap in dark tones is trustworthy; small differences are not. Fine detail here is not the same measure as in [Art direction](../../ArtDirection.md).

## Where our wharf stands

**Already as good as the reference games**

- **A sense of place.** The red shed, boat, cliffs and brushed sky are ours and not generic.
- **Paint that holds still.** Strokes sit on the objects, as in Team Fortress 2.
- **Shade with a color.** Violet shade is what the best-documented games do.
- **The frog.** Yellow, red and green with ink and a rim light: he is found in a second.

**Behind them**

| Gap | Evidence | Why it matters |
| --- | --- | --- |
| **No real darks.** Our darkest tones are 0.26; every game here is 0.04 to 0.12 | [4] [measured] | The game is meant to look dark and inked, but it looks pale and misty. This is the biggest gap |
| **Everything is a middle tone.** Our middle is 0.59; most are 0.22 to 0.39 | [4] [measured] | Boat, floor, cliffs and sky compete |
| **Weak color.** 0.27, below all but No More Heroes | [4] [measured] | It looks washed out rather than stormy. Our target painting is also soft (0.25), so contrast comes first |
| **Detail spread evenly.** Floor, sheds, cliffs and sky all carry strokes | [seen] | The eye has nowhere to rest. Hi-Fi Rush and Psychonauts 2 empty the floor |
| **Thin ink on nearly everything** | [seen] | Ink no longer says "this matters", though we decided to use it on key things only |
| **Straight buildings and long level lines** | [seen] | Psychonauts 2 and Pumpkin Jack get character from leaning shapes |
| **Uneven finish.** The fish box is painted; the robots look like plain grey shapes | [seen] | One good prop makes the others look unfinished |
| **Flat sea with big white patches** | [seen] | It pulls the eye off the path |

**Why the five light tests looked the same:** all five kept the same pale shade, middle tones and colors [guess]. Moving the border between light and shade does little if the shade itself is still pale.

**The likely cause of the pale shade:** `WharfStorm.tres` adds a strong pale violet light everywhere (color 0.70, 0.64, 0.88 at strength 0.75), then lilac fog on top. That is good for color and bad for darks. **Tested since:** the fog matters more than the fill light. See the [report](LookReport.md#our-biggest-gap-the-wharf-is-not-dark) [measured].

## The five most useful lessons

1. **Get real darks first.** This is our largest measured gap and the cheapest to try. Lower the light that fills the shade, and paint deep violet-navy under lips, decks and eaves. Aim for darkest tones near 0.10 to 0.15, never pure black, with landings kept bright. *Cost: small. Seen in all eleven games measured.*
2. **Give the eye a rest: quiet floor, quiet distance, rich props.** Save the full painting for what he climbs, grabs or fights. Plain floors also protect the developer's eyes. *Cost: small, and it saves work. Hi-Fi Rush, Team Fortress 2, Dishonored 2, Arcane.*
3. **Paint the drawing onto the object, not the screen.** Ink, shade and brush marks belong in each prop's own picture, as on the fish box. They then hold still, which the screen tricks in Spider-Verse would not. *Cost: medium, per prop. Borderlands, Team Fortress 2.*
4. **Give each area two or three strong colors and layers of fog.** This is how one person made simple models look rich. *Cost: small. Pumpkin Jack, Psychonauts 2, A Hat in Time.*
5. **Make ink mean something, and vary its width.** Thick and thin ink on the frog, robots and grab points; little or none on scenery. *Cost: small. Guilty Gear Xrd shows how; Borderlands shows the price of inking everything.*

**A sixth for the sea:** brighter, lit-through wave tops and smaller painted foam, from Sea of Thieves. *Cost: small.*

### What this suggests for the three style tests

Only suggestions. The developer picks.

| Style in the plan | Borrow most from | Make sure it differs by |
| --- | --- | --- |
| Full painting | Arcane, Dishonored 2, Team Fortress 2 | No outlines on scenery; deep painted shade; soft far scenery |
| Clean and chunky | Pumpkin Jack, Psychonauts 2, A Hat in Time | Crooked shapes, few flat colors, thick colored fog, almost no strokes |
| Inked comic | Borderlands, Guilty Gear Xrd, Hi-Fi Rush | Bold shade shapes, thick and thin ink, a nearly empty floor |

Fix the darks in **all three**, or they may look alike again.

## Questions for the developer

1. No More Heroes: is it the shadows, the menus, the attitude or the bursts?
2. Should the wharf be clearly darker, or do you like it pale and misty?
3. Which of these two is closer to the game in your head: [Pumpkin Jack's village](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1186640/ss_ed285dd77e6639f44485095fa1456f36390c3ab9.1920x1080.jpg) or [Borderlands 3's town](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/397540/ss_6f1836277ffe8733503a9446d51b8c7eb3d20d5f.1920x1080.jpg)?

## What I could not confirm

- **Psychonauts 2:** how its light and materials are built. The 2022 talk is the place to look; I read only its description.
- **Borderlands:** exactly how the outside line is drawn, in any of the games.
- **No More Heroes:** anything technical beyond cel shading. No maker describes the third game's rendering in what I found.
- **Hi-Fi Rush:** I read another person's notes on the talk, not the slides.
- **Guilty Gear Xrd:** times come from a machine-made summary. The makers' own handout did not load.
- **Arcane:** the claim of 12 drawings a second for effects comes from a journalist, not the studio.
- **Pumpkin Jack:** no account of how its fog and light are made.
- **Motion:** I studied still pictures, not video. Check movement by watching or playing.
- **Pages that refused to open:** the Unreal Engine features on Hi-Fi Rush and Psychonauts 2, ArtStation's pages on Borderlands 3 and Sea of Thieves, and an Animation World interview on Arcane.
