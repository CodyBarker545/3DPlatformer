# How other games get their look: the report

23 December 2026. Step 1 of the [art plan](../../Art/FrogStandard.md). **Research, kept for its lessons.** The developer has since locked [a direction](../../ArtDirection.md), so the three styles and the like-or-no list below are closed.

| Part | Covers |
| --- | --- |
| **This page** | What it all means for us, and the like-or-no list |
| [Classic 3D platformers](LookClassics.md) | Banjo-Kazooie and Tooie, Spyro, Sunshine, Jak and Daxter, Sly Cooper, Wind Waker, Mario 64, Conker, Crash, Ratchet & Clank, Psychonauts, Mario Galaxy |
| [Games and shows with a similar feel](LookModern.md) | Borderlands, Arcane, Spider-Verse, Psychonauts 2, Sea of Thieves, No More Heroes, Hi-Fi Rush, Team Fortress 2, Guilty Gear Xrd, Pumpkin Jack, A Hat in Time, Dishonored 2 |

Each title has its full breakdown (shape, surface, line, light, color, finish), what to do in Godot, the cost, picture links and numbered references.

## The short answer

**No single trick makes a style.** Every one of these 24 picks a few rules and applies them to everything. Four rules come up again and again:

1. **Real darks and a few strong colors per place.** Spyro, Sly Cooper, Pumpkin Jack, Psychonauts 2.
2. **The hero follows different rules from the world,** so you find him at once. Sly, Spyro, Crash, Galaxy, Guilty Gear.
3. **Detail in a few places, calm everywhere else.** Sunshine, Team Fortress 2, Dishonored 2, Arcane.
4. **Paint goes on the object, not over the screen.** Borderlands, Team Fortress 2, Jak.

## Our biggest gap: the wharf is not dark

**Out of date:** the dark look was dropped on 24 December 2026. Kept as history.

The goal is a dark, inked look. Measured the same way from screenshots, 0 is black and 1 is white:

| | Darkest parts | Middle | Color strength |
| --- | --- | --- | --- |
| Our wharf | 0.26 | 0.59 | 0.27 |
| 11 similar games | 0.04 to 0.12 | mostly 0.22 to 0.39 | 0.22 to 0.68 |
| Our own wharf painting | 0.16 to 0.17 | 0.51 | 0.21 to 0.25 |

**What causes it,** tested on 23 December without changing the game:

| Change | Darkest parts | Color strength |
| --- | --- | --- |
| Now | 0.26 | 0.26 |
| Less violet fill light only | 0.23 | 0.27 |
| No fog only | 0.19 | 0.31 |
| A little less fog, deeper fill light, more contrast and color together | **0.15** | **0.39** |

**The developer chose the last row for the wharf.** Fog is the biggest single cause. The last row reaches the depth of our own painting with only scene settings: [now and darker, side by side](../../Images/darks-test.jpg). It is still well short of the games above, which also paint darks into the props. Store screenshots are picked to look good, so trust the big gap and not small differences.

## What each game is best at teaching us

| Want | Learn from | Cost for us |
| --- | --- | --- |
| Dark but fun | [Sly Cooper](LookClassics.md#sly-cooper-and-the-thievius-raccoonus), [Psychonauts 2](LookModern.md#4-psychonauts-2-platformer) | Small: fog, fill light, warm lamps |
| Color that sets a level's mood | [Spyro](LookClassics.md#spyro-the-dragon), [Pumpkin Jack](LookModern.md#10-pumpkin-jack-platformer) | Small: sky first, then two or three colors |
| Props with character | [Jak and Daxter](LookClassics.md#jak-and-daxter-the-precursor-legacy), [Psychonauts](LookClassics.md#psychonauts-2005) | Small per prop: bend and fatten before painting |
| Inked drawing on models | [Borderlands](LookModern.md#1-borderlands), [Guilty Gear Xrd](LookModern.md#9-guilty-gear-xrd) | Medium: each prop painted, as the fish box was |
| Painted wood without noise | [Dishonored 2](LookModern.md#12-dishonored-2), [Team Fortress 2](LookModern.md#8-team-fortress-2) | Small: fewer brushes, remove wear by hand |
| Water | [Wind Waker](LookClassics.md#zelda-the-wind-waker), [Sunshine](LookClassics.md#super-mario-sunshine), [Sea of Thieves](LookModern.md#5-sea-of-thieves) | Small: white line around posts, distance bands, green wave tops |
| A calm floor in a wild place | [Hi-Fi Rush](LookModern.md#7-hi-fi-rush) | Small |
| Making it alone | [Pumpkin Jack](LookModern.md#10-pumpkin-jack-platformer) | One person, about four years |

**Leave alone:** screen dots and split colors (Spider-Verse), ocean simulation (Sea of Thieves), eight-color time of day (Jak), repainting everything like Arcane. They flicker, need more than our renderer has, or need a studio.

**The two halves disagree with what we do now:** nearly every game puts no black line on scenery. We are trying thin ink on ours. Test the corner with and without it.

## Three styles to test

Clearer versions of the three in the plan. All three get real darks, or they will look alike again. (Dropped 24 December 2026 with the dark look.)

| Style | In one line | Borrows from | Line | Surface |
| --- | --- | --- | --- | --- |
| **A. Storybook night** | Flat, inked frog in a dark, soft, painted world with warm lamps | Sly Cooper, Spyro, Arcane | Frog and robots only | Painted, calm |
| **B. Crooked and colorful** | Fat bent shapes, few flat colors, thick colored fog | Pumpkin Jack, Jak, Psychonauts 2 | None on scenery | Nearly plain |
| **C. Inked comic** | Heavy shade shapes, thick and thin lines, quiet floor | Borderlands, Guilty Gear, Hi-Fi Rush | On everything that matters, varied width | Ink painted into each prop |

## Like or no: the developer's part

Open each picture for a few seconds. Say like or no, and **which part**: shapes, surfaces, lines, light or color.

| # | Picture | Style it leans to |
| --- | --- | --- |
| 1 | [Sly Cooper on the casino table](https://image.api.playstation.com/vulcan/ap/rnd/202405/2121/8d792c518899994e499ac5e71b487cebdb15f95cf7e83f6f.jpg) | A |
| 2 | [Sly Cooper, Carmelita on the rooftop](https://image.api.playstation.com/vulcan/ap/rnd/202405/2121/3ced73d82d3da8d7d16bd294ddcbcd93b0f6d0a2eacccb00.jpg) | A |
| 3 | [Spyro, Twilight Harbor](https://noclip.website/#Spyro1/75) | A |
| 4 | [Pumpkin Jack, village and rail](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1186640/ss_ed285dd77e6639f44485095fa1456f36390c3ab9.1920x1080.jpg) | B |
| 5 | [Jak and Daxter, village roof](https://image.api.playstation.com/vulcan/ap/rnd/202411/2222/f057263ee0eb8d30fcb28b985accc0bd35a5376808d1bf74.jpg) | B |
| 6 | [Psychonauts 2, night camp](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/607080/ss_1b156e3250ef88e8a561c43e99a62cbbf5c6f26f.1920x1080.jpg) | A or B |
| 7 | [Borderlands 3, wooden town](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/397540/ss_6f1836277ffe8733503a9446d51b8c7eb3d20d5f.1920x1080.jpg) | C |
| 8 | [Hi-Fi Rush, lava area](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1817230/ss_8a13650ffe930da77593dae80f0118588c46a5ca.1920x1080.jpg) | C |
| 9 | [Sea of Thieves, painted hull](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1172620/ss_1d1989435afbc1ff8d8ec4d61283e41a30208337.1920x1080.jpg) | B, and water |
| 10 | [Banjo-Tooie, Jolly Roger's Lagoon](https://noclip.website/#bt/1A7) | The place itself |

Then one question: which part of No More Heroes feels close: shadows, menus, attitude or bursts?

## How far to trust this

- **Checked twice.** The orchestrator reopened 14 key sources and found the claims taken from them: Team Fortress 2, Sea of Thieves, Dishonored 2, A Hat in Time, Arcane, Pumpkin Jack, Borderlands 2, Spyro, Sly Cooper's code, Wind Waker's sea code, Sunshine's water, Crash, Jak's color blending and Godot's renderer limits. It looked for the main claims, not every line. The rest was read once, by the art director.
- **Partly checked:** for Spider-Verse, dots yes, "on twos" not found by the quick check. For Jak, the blended color sets yes, the number eight not.
- **Could not reopen:** the 2009 Borderlands article, so its painted-ink details rest on one reading.
- **Weakest:** Sly Cooper's exact outline method, Psychonauts 2's and No More Heroes' technique, and Hi-Fi Rush, which comes from someone's notes on the makers' talk. Each part lists its own doubts.
- **No videos were watched.** Costs are guesses.
