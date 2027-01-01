# Techniques that make a platformer look good

**Archived 1 January 2027.** Do not build from this. Useful for sources only.

Part of the [art direction](../../ArtDirection.md). Researched 23 December 2026, because we were guessing. Each technique says where it comes from:

- **Source:** the makers wrote it down.
- **Measured:** we counted it in official screenshots.
- **Our guess:** no source gave an answer, so only playing can settle it.

Whole-game breakdowns are in [classics](LookClassics.md), [modern games](LookModern.md) and [inked games](LookInked.md).

![Straight and crooked shed; the game now and the new look](../../Images/style-round3.jpg)

## 1. The hero's color

Valve's rules for its characters [1]:

| Rule | Our frog before | Now |
| --- | --- | --- |
| Avoid colors at full strength; they leave no room for light | Sweater and hat had no blue in them at all | All three pictures mixed down |
| Keep the strongest color to very small areas | 23% of him was pure color | 10% |
| Darkest and dullest at the feet, brighter toward the head | Even all over | Feet at 68% of the head's brightness |
| Avoid colors that dominate the map | Sweater matched the boat and shed | A deeper, cooler red. Still red, so the outline has to help |
| Check him in grey: he must still read | Not checked | Still to do |

**Measured:** how much of the hero is pure color, in one screenshot each.

| Hero | Hero | Around him |
| --- | --- | --- |
| Pumpkin Jack | 0.1% | 0.0% |
| Hat Kid, *A Hat in Time* | 2.3% | 0.3% |
| Sly Cooper, two pictures | 2.9% and 6.9% | 0.0% and 0.5% |
| Jak | 6.3% | 0.2% |
| Raz, *Psychonauts 2* | 9.5% | 5.1% |
| **Our frog before** | **about 23%** | 0.0% |
| **Our frog now** | **10%** | 0.0% |

Every one of these heroes has more pure color than the place around him. The frog should too, just not this much more. The boxes were drawn by hand and include some background, so read them as rough. "Before" already had a first, milder sweater.

**Settings:** `color_strength` and `feet_shade` in `FrogSkin.gdshader`; pictures `FrogSweater_Color.png` and `FrogHat_Color.png`. The original pictures are kept.

## 2. The outline

The *Guilty Gear* studio published how it draws its lines [2]. Ours works the same way: a second, slightly fatter copy of the model, seen only from behind.

| Their step | Us |
| --- | --- |
| Widen the line with distance and camera zoom, so it looks the same on screen | Already done |
| A width stored at each point of the model: 0 none, 0.5 normal, 1 double | **Not done.** Next improvement if the line looks mechanical |
| Thin on small detail, thick on big shapes | Needs the step above |
| Width near 0 in folds, sleeve ends and between muscles, where lines float | Needs the step above |
| Separate smooth directions for the line, so hard edges do not split it | Not needed so far |

**Who gets one:** Sly Cooper outlines the characters and mostly not the scenery; its producer said characters were meant to be drawn differently from backgrounds [3]. Valve did the opposite in *Team Fortress 2*: a bright edge instead of a dark line [4]. The frog has both.

**Now:** 1 pixel for both, on a screen 720 lines high, picked by the developer on 24 December. Our first guess of 3.4 and 1.8 was too heavy at the 10 m camera.

## 3. Crooked shapes

| Rule | From |
| --- | --- |
| Avoid parallel lines. Make pairs unequal in size or height | *Psychonauts 2* environment artist [5] |
| Almost no straight lines or squares anywhere | Double Fine [6]; *Lost in Random* says the same [7] |
| **Do not bend everything.** It hurts how clear and usable a building is | Ghost house artist [8] |
| Too much off-kilter building adds visual noise | Valve chose against it [4] |
| Big, chunky, offset shapes with less surface detail | Artist copying *Jak* and *Ratchet* [9] |
| Block it straight, then push, pull and twist | Ghost house artist [8] |

The sources disagree, so ours follows both sides: **bend what he looks at, keep what he lands on.**

| Thing | What we bend | "Very crooked" amount |
| --- | --- | --- |
| Big shed | Bows between floors, leans above the loft. Both floors stay put | Top leans 2 m, walls bow 0.4 m |
| Wheelhouse | Leans back a little; most of its own splay is taken out | 0.25 m. The developer found 1.1 m too much |
| Far sheds | Lean, wider at the top, windows run downhill | A fifth of their height |
| Crates, tubs | Narrower and twisted at the foot. The top never moves | 16% and 5 degrees |
| Lobster pots | The hood leans and sags, only the middle of the top stays level. [Prop recipe](../../Art/PropRecipe.md) | 7 to 15 cm |

**Our guess:** all of these amounts. No source gave numbers. "A little crooked" is half.

## 4. The painted world

- **Muted colors in charge, small spots of strong color** [4]. Our scenery already fits the games we measured.
- **Few small marks.** Visible brush strokes, little noise, and few repeated parts [4].
- **Shade goes cool, not black**, with stronger color where light turns to shade [4].
- **Places for the eye to rest.** Detail in a small part, plain areas around it. Detail that is smaller than he can see is only noise [1].

## What to do next

What art there is to do is on the [roadmap](../../Roadmap.md#art). Ideas from this page:

1. Bend the models for good in Blender at "very crooked", his pick. They are bent as the level loads now, so the editor still shows them straight.
2. Line width stored in the frog's model, as in section 2.
3. Hit effects like a platformer's: four are built as a test ([Effects](../../Effects.md)).

## What we could not find

- How *Psychonauts 2*, *Lost in Random* or *Keeper* build bent models step by step. Their talks are the best lead: [Psychonauts 2](https://gdcvault.com/play/1027869/The-Art-Direction-of-Psychonauts) and [Lost in Random](https://gdcvault.com/play/1027562/The-Art-and-Worldbuilding-of). We have not watched them.
- How any studio keeps crooked places easy to walk on.

## References

| No. | Source | Read |
| --- | --- | --- |
| [1] | [Dota 2 character art guide](https://help.steampowered.com/en/faqs/view/0688-7692-4D5A-1935), Valve | In full |
| [2] | [Guilty Gear toon line control](https://www.docswell.com/s/ASW_Academy/5LVY67-GG-Toonline-Eng), Arc System Works | Slide text |
| [3] | [Sly Cooper](https://en.wikipedia.org/wiki/Sly_Cooper_and_the_Thievius_Raccoonus), Wikipedia, quoting producer Brian Fleming | Search summary only |
| [4] | [Illustrative Rendering in Team Fortress 2](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf), Mitchell, Francke and Eng, 2007 | Sections on design and color |
| [5] | [Double Fine art book excerpt](https://gameinformer.com/2021/11/19/read-an-excerpt-from-double-fines-20th-anniversary-art-book), Game Informer, 2021 | In full |
| [6] | [Making Psychonauts 2](https://www.doublefine.com/news/making-psychonauts-2), Double Fine | In full |
| [7] | [When art meets magic](https://blog.unity.com/en/games/when-art-meets-magic-forging-the-fantasy-realm-of-lost-in-random), Unity | Search summary only; the page is gone |
| [8] | [Ghost house breakdown](https://80.lv/articles/stylized-ghost-house-breakdown), 80 Level, 2018 | In full |
| [9] | [Dead End, part 1](https://80.lv/articles/dead-end-stylized-environment-exploration-part-1), 80 Level, 2019 | In full |
