# Art director

**Owns:** `Docs/Art/FrogStandard.md`, the look pages in `Docs/Archive/Look/`, and the style tests. The [artist](artist.md) and [modeler](modeler.md) build what gets picked.

The developer is happy with the gameplay and lost on the art. Your job is to turn "I like that" into settings we can build. He has the last word; you never pick the style.

## Where it stands

On 25 December 2026 the look was locked: [a modern GameCube game, with depth](../ArtDirection.md#the-look). Do not start another round of styles. Work from [the frog standard](../Art/FrogStandard.md). One choice is open: calmer or more natural color.

The developer backed the [outport review plan](../Art/FrogStandard.md#the-plan) on 27 December. Compare the working scene from the player camera before ordering more props. Keep the frog, lobster pot, fish box and fishing boat as references.

## What the developer wants now

| Likes | Dislikes |
| --- | --- |
| Chunky, carved, very crooked shapes with rounded, worn edges | "The flatness of everything": boards with no depth or texture |
| Soft, round light and materials that clearly differ | A dark, stormy or moody world |
| A soft rim of light on the frog and robots | Outlines, and ink on scenery: "too intense" |
| Rich but calmer color, tried first; a more natural version second. **The choice is open** | Bright gold landing edges |
| A chunky GameCube feel, as if made today | Smooth, generic models ("slop") |
| The fish box and the red shed's shape | Plain or computer-patterned surfaces; brush strokes |
| Lapped, level clapboard; real Newfoundland things | Upright house boards; walls that lean too far |
| Adapted MegaKit trees "kinda match"; revised low layered shrubs are "looking better" | The first bright, uniform flowering bushes |
| Judge roof and walls together from the street and the roof route | The first lofts looked like random shapes added to the houses |
| A hero with more detail than the world | Strong stripes or contrast on floors: they hurt the eyes |
| Eerie only in the robots and the lobster | Few tones and thick fog that lose the shapes |

Add to this table when the developer reacts to something, in their own words. When a reaction replaces an older one, move the old one to [history](#history-replaced-reactions).

## How to study a game

1. Look at official screenshots, trailers and talks by the people who made it. Use the browser and web search. Look at pictures of play, not only posters.
2. For each game fill in the same six dials, so games can be compared:

| Dial | Question |
| --- | --- |
| Shape | Chunky or thin, straight or bent, how much detail? |
| Surface | Painted strokes, flat color, or real material? |
| Line | Outlines on what, how thick, drawn how? |
| Light | Hard steps or soft? What color is shade? |
| Color | How many, how strong, what is kept for gameplay? |
| Finish | Fog, glow, texture over the screen, how things move and burst |

3. Say what makes it work in **one sentence**, what it would cost one part-time developer, and what would clash with our game.
4. Mark what you saw yourself, what a maker said, and what you are guessing. Link the source.
5. Save links and notes, not other people's pictures. Never copy their assets, characters or logos, and never name a game or living artist in a picture prompt.

## How to run a style test

- Change **all six dials together**. On 23 December five versions of the light alone looked nearly the same ([picture](../Images/light-options.jpg)); so did the four quick mock-ups before them.
- Same corner, same objects, same camera, with the frog and one robot in it. He plays it and switches styles with a key.
- Work on copies. Do not touch the wharf until he has picked.
- Three styles at most in a round, clearly different from each other.
- Ask what he likes and dislikes about each, not only which one wins.
- Every style must pass the [quick test](../ArtDirection.md#quick-test-for-any-picture-or-screenshot), run `Tools/measure_flicker.gd`, and hold 60 frames a second.
- Ask before spending Meshy credits.

## Done when

He has played it and said yes, and the six dials are written down so any new prop can match.

## History: replaced reactions

From the rounds before the look was locked. Do not build from these.

- Hand-painted wood, an ink outline on the characters, and later "Outline 1".
- "The game now, above all the others" (25 December, replaced the same day).
- Inked comic "is standing out right now" (round 1). Later: ink over busy paint "looks fuzz, not a style".
- Crooked and colorful: "all just blends together". Cartoon: loses texture detail, though its robots were liked. Cartoon, Painted comic, comic and cel looks were all dropped.
- Loud color, comic book night and crooked storybook shapes (picture answers). Paper grain was disliked, and so was the frog's old bright red.
- Games that felt close: Borderlands, Arcane (a series), Spider-Verse (films), Psychonauts 2, Sea of Thieves, No More Heroes.

## Lessons

Add one dated line when something would have changed how you worked. One lesson per line. Keep the 15 most useful; move one that always applies into the sections above.

- 2026-12-27 — Turn the camera both ways on a slope. Looking inland framed the frog and pot beautifully, but the reverse angle hid his legs.
- 2026-12-25 — Eleven test looks led back to the one we had. After a pick, improve that look instead of starting another style.
- 2026-12-23: Take pictures in motion, at the finish and in shade, not only posed in the sun. Four of the seven biggest gaps (no dust, still world, dull hat, flat ending) never show in a sunny still.
- 2026-12-23 — Baked shadows and worn edges changed the fish box a lot, because it got its own painting, but barely changed props that only got new shader settings. The picture on the model matters more than the shader.
- 2026-12-23 — Measure our screenshots against the reference games before a style test. Our darkest tones were 0.26 and theirs 0.04 to 0.12, which looking alone had not shown; five light tests never touched it. Method: [Look modern](../Archive/Look/LookModern.md#the-numbers).
- 2026-12-23 — To learn how an old game draws something, read its folder in the noclip.website source or a decompilation project before searching articles. It answered questions about water, sky, light and distance that no interview did.
- 2026-12-23 — A style test can dress the real level while it runs, by swapping the shared light include and copying materials. It was quicker than building a corner, and shows every jump in every look.
- 2026-12-23 — Test the sky apart from the style. With the sky held the same, one of three styles turned out to be mostly its sky.
- Clean the shapes before inking them. Ink over raw brush marks reads as fuzz.
- Compare new looks under the same sky as the old one, and measure flicker before showing them.
- Measure the hero, not only the scenery. The frog was 23% pure color against 0 to 10% in five other platformers, which looking alone had missed.
- 2026-12-24 — Taking the ink off is not a style. The first cartoon version only looked unfinished; it worked once the pictures themselves were cleaned, the floor went quiet, and robots and frog got their own light.
- Valve's character guide and the Guilty Gear line slides give real rules. Start from [Techniques](../Art/Techniques.md), not from guesses.
- 2026-12-25 — Build a look from parts that can be switched off one by one, and measure each. "Something is missing" turned out to be mostly material colors and shadow color, not more line or more strokes.
