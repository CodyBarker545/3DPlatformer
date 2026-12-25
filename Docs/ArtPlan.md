# Art plan: find the style, then stop changing it

**Now:** the developer picked from the art menu on 23 December: [today's look, regular sky and water, very crooked, outline 2 (1 since 24 December)](Decisions.md#23-december-2026-regular-sky-regular-water-crooked-wharf). It is in the real wharf, waiting to be played. The rules behind it are in [Techniques](Art/Techniques.md).

**Newest lead, 24 December:** the developer leans to stylised 3D and sent 1990s cartoons. What they share: [the cartoon look](Art/CartoonLook.md). The test is built and waits for him: F2, Look, **Cartoon** ([pictures and numbers](Art/StyleTest.md#newest-cartoon)). The game itself has not changed.

**Read first:** [the style test](Art/StyleTest.md), with the inspiration and what was done for each look.

**Status:** step 3 built on 23 December: open `Game/Scenes/Levels/StyleTest.tscn`, run it (F6) and press **F2** for the art menu, which picks the look ([picture](Images/style-test.jpg)) and the sky ([every pairing](Images/sky-test.jpg)). It is the whole real wharf, not a corner, so every jump can be judged. The developer skipped ahead to see all three; his likes from step 1 are still wanted.

Step 1 was researched on 23 December. Next: the developer's [like or no](Art/LookReport.md#like-or-no-the-developers-part) in the [report](Art/LookReport.md). The [art director](Studio/art-director.md) runs it.

**The problem:** the game plays well, but the look keeps changing one piece at a time: floor, then boxes, then light. No single change can answer "is this the style?"

**The idea:** test whole styles on one small corner of the wharf, by playing them. Pick one, write it down as rules, then build only that.

## Steps

| Step | What the art director does | What the developer does |
| --- | --- | --- |
| 1. Look | Studies about eight games, films and series near our look, using the same [six dials](Studio/art-director.md#how-to-study-a-game) | Says like or no to each, and which part of it |
| 2. Choose three | Turns the likes into three clearly different styles for our wharf, on one page | Agrees the three, or swaps one |
| 3. Build the corner | Builds one small playable corner in all three styles | Plays it, switching style with a key |
| 4. Mix | Makes one more round from the best parts | Picks the style |
| 5. Write it down | Turns the pick into rules, with one finished example each of a prop, a building, a floor, a robot and the frog | Approves the examples |
| 6. Roll out | Hands the rules to the artist and modeler, who repaint the wharf | Plays the wharf |

**The corner:** a piece of floor, a fish box, a barrel, a lobster pot, a bit of boat, one shed wall, water, sky, the frog and one robot, with a few jumps and something to grab with the tongue.

## First list to look at

- **He agreed these feel close:** Borderlands, Arcane, Spider-Verse, Psychonauts 2, Sea of Thieves.
- **He brought it up:** No More Heroes.
- **To widen the choice:** two platformers with a strong simple look, picked by the art director.

## Likely three styles

Guesses to argue with, not decisions. Step 1 may change them.

| Style | In short | Main cost |
| --- | --- | --- |
| Full painting | Every prop gets its own painting, as the fish box did | Most work per prop |
| Clean and chunky | Simple shapes, few flat colors, painted sky and cliffs behind | Least work; plain if shapes are weak |
| Inked comic | Heavy black shadows, drawn lines, few strong colors | Must not get busy or hard on the eyes |

## The style test

| Look | What changes | What it cannot show yet |
| --- | --- | --- |
| A Storybook night | Moonlight, warm lamp pools, soft light over the paint, ink on the frog and robots only | Lamps placed to guide the player |
| B Crooked and colorful | Plain color, thick violet distance, no ink, far sheds and cliffs lean | Fat, bent props. The real ones would need new models |
| C Inked comic | One hard step to near-black shade, few color levels, ink that swells and thins, quieter floor | Ink drawn into each prop's own picture |

**Skies.** The developer asked to try skies with every style, following the Spyro artists: [choose the sky first](Art/LookClassics.md), and keep the ground quiet when the sky is strong. There are five: green storm, moonlit night, fire sunset, foggy morning, clear after rain. Each brings its own sun, shade, fog and water; the style keeps its lines, surfaces and depth of shade. First finding, from pictures only: under the same sky, A looks almost like the game now. Most of A is its night sky. B and C stay different under every sky.

Settings are in `Game/Assets/Styles/` (`Night.tres`, `Crooked.tres`, `Comic.tres`, each with its own `...Sky.tres`; the skies are `Sky*.tres`). `Scripts/Styles/StyleSwitcher.cs` dresses the level while it runs and puts it all back; no wharf file changes. `StyleSwitcherCheck` proves that, and that nothing solid moves.

Flicker while running along / across the deck (lower is calmer): now 2.72 / 8.06, A 2.06 / 6.29, B 1.35 / 4.87, C 2.37 / 7.54. In the slower flashing measure C is a little above now across the deck (43.1 against 38.9). Graphics time a frame at 1080p on the developer's PC: 3.4 to 3.6 ms now, A and B 3.4, C 4.7.

## Rules

- No repainting of the real wharf until step 6. Levels can go on in greybox meanwhile, so art never holds up the fun part.
- Two rounds of testing at most, then pick. A finished good style beats a perfect one never finished.
- Costs nothing except Meshy pictures, asked for each time.
- The frog is tested in every style too. His skin and sweater have their own shaders and may need changing to fit.

## Already tried

- [Four quick mock-ups](Images/style-options.jpg): hand-painted, clean cartoon, comic print, soft toy.
- [The painted fish box](Images/fishbox-painted-test.jpg): approved for use.
- [The wharf repainted with the same method](Images/wharf-repaint.jpg): clear on the boxes, small elsewhere.
- [Five versions of the light](Images/light-options.jpg): differences are small, which is why the plan changes everything together.
