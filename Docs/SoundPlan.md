# Sound plan

**Status: a first set of effects is built (22 December 2026); music is still research and proposals.** `SourceAssets/Music` holds screen recordings: do not use, copy, analyze or imitate them for the game. Licence and engine facts were read on the linked pages unless marked "excerpt" (seen only in a search result, so open the page before relying on it).

## What is built

Checked by `Game/Tests/AudioRuntimeCheck.gd` and `SwingSoundCheck.gd` (swinging); the developer listened on 29 December: "pretty cool", nothing tiring, but "very basic", so all of them "100% need to be updated". Gameplay only raises signals; these listeners play the sounds.

| Listener (`Game/Scripts/Audio/`) | Lives in | Plays, and when |
| --- | --- | --- |
| `FrogSounds` | player scene | Steps when a toe comes down while running; taps for step-dance feet; ugly-stick thump when the stick lands and clack when the beater falls; jump, long jump, flip, wall kick (`Jumped` signal); soft or hard landing (split at 17 m/s); skid, air dash, ledge catch, ledge climb (on the kick, `LedgeKicked` signal); slide and wall-slide loops; tongue shot, stick, rising pull loop, miss, slip, swallow, zip to an enemy; stomp bounce and hit |
| `FrogSounds` (`FrogSounds.Swing.cs`) | player scene | Swinging: see [below](#swinging) |
| `RobotSounds` | each robot scene, 3D | Clocker: notice, a tick per waddle step. Lookout: propeller hum that rises with fright, startle. Stamper: heave, smack, shock wave, clonk on a blocked hit. All three: springs-and-bolts burst |
| `MoteSound` | mote scene, 3D | Spoon tick, climbing in pitch within 4 s of the last |
| `LevelSounds` | player scene | Squeeze-box when the checkpoint changes; water and wind loops in scenes named in `AmbienceLevels` (`WharfLevel`) |

- **Files:** `Game/Assets/Audio/Sfx/`, `<name>_<take>.wav` or `<name>_loop.wav`. `python Tools/make_sfx.py` rewrites all of them. To use a recording instead, replace the file and remove that sound from the script.
- **Mix:** `Game/default_bus_layout.tres` has `Sfx` and `Ambience` under `Master`. Volumes and pitch ranges are exports on each listener; loudness between sounds is set by the peaks in the script. Each one-shot has at most two voices. `Master` ends in a hard limiter at -0.5 dB.
- **Not yet:** music, surfaces (everything is wood), release from a pull (the swing has its own release), ledge drop, crouch squeak, moving-platform creak, respawn, gulls, squeezebox, ducking, volume settings.

### Swinging

Built 24 December 2026. Levels and pitches are under **Swing** on `FrogSounds`. A recorded run (a hang, then four rings in a chain, then a landing) is `SourceAssets/Audio/swing_demo.wav`.

| Sound | When | Level and pitch |
| --- | --- | --- |
| `swing_catch` (wet slap) and `swing_twang` (rubber band, G) | The tongue sticks to a ring | `CatchDb` -3, `TwangDb` -4 |
| Chain | Each new ring caught without coming down raises the twang: G, A, B, D, E, then G an octave up, where it holds. The same ring again keeps its note. A floor, a ledge or a respawn starts over | Not random |
| `swing_stretch` loop | While the tongue lets out by more than 0.2 m | `StretchDb` -4; 0.8, rising 0.12 a metre |
| `swing_whoosh` loop | While he swings; follows his speed | Silent at 2 m/s, `WhooshDb` -8 at 16 m/s; pitch 0.75 to 1.3. After 6 s on one ring, 7 dB quieter |
| `swing_creak` | Each turn-around past 15 degrees | `CreakDb` -5, softer for small swings and after a long hang |
| `swing_release` (boing) and `swing_fly` (air) | Space lets go | From 8 to 20 m/s: boing -10 to -5 dB and pitch 1.15 to 0.92; air -21 to -5 dB |

The loops also stop, with no release sound, on a hit, a respawn, a landing or a ring that disappears. `Master` has a hard limiter at -0.5 dB, because a stomp on top of the swing sounds can pass full scale.

### For later: his moves play a tune

**Asked for by the developer, 24 December 2026. Not built.** They like that the hit sound goes up a note with each link in a chain.

1. **One chain for everything.** Wall kicks, tongue grabs, enemy bounces and rings all raise the same note. Today only the rings climb (G, A, B, D, E, G); landing, a ledge or a respawn starts over.
2. **Then try the notes of "I'se the B'y"** in place of the plain climb: each link plays the next note, so a long chain plays the song.

To work out when building it:

- Give each move its own sound but the same note, so a kick and a grab still sound different.
- A tune does not always go up, and the climb is what feels good. Try the real melody against a version that moves up a step each time it comes round.
- The player sets the rhythm, so test whether people recognize it. The first notes matter most, since most chains are short.
- The band music must share its key.
- The song is traditional. Play the tune ourselves, never from a recording, and check the [copyright notes](#copyright) for this song before release.

## Direction

A Newfoundland kitchen party that the frog is the life of: button accordion out front, fiddle answering, feet and homemade percussion underneath. Loud, handmade, a bit rough, always cheerful. Movement is wet, rubbery and small. The tongue is the signature sound. Bright sound: no drones, stings or dread.

- **Frog:** rubbery, wet, small, and barefoot. Stomping boots belong to the band, not to him.
- **World:** creaking wharves, gulls, slapping water. Keep the foghorn comic and short, or it reads as gloomy.
- **Enemies:** each has a sound that identifies it before it is seen.
- **Music (decided 22 December 2026):** the band joins in. One original tune in layers: instruments join with speed, tongue chains and fights, and drop out when he slows. Layers follow energy, not danger. Zone themes come after one tune works.
- **Write "singles" (2/4) as well as jigs and reels.** They are a big part of what sets the local style apart.

### Rules

1. Gameplay sounds come first in the mix: tongue, landing, enemy warning, squeezebox.
2. Each tongue result (attach, bounce, hit, swing) must be recognizable with eyes closed.
3. Repeated sounds need three or more variations, or small random pitch changes.
4. Leave space. A short drop in the music makes the next big moment hit harder.
5. Anything important that is heard is also shown on screen.

### Build notes

- Buses today: `Sfx` and `Ambience` under `Master`. Music and Interface are still to add, with separate volume settings for music and effects.
- `AudioStreamPlayer3D` for things in the world, `AudioStreamRandomizer` for variations, `AudioStreamSynchronized` for layered music, `AudioStreamInteractive` for changes between sections.
- WAV for short effects, Ogg Vorbis for music and long ambience.
- Sounds listen to the same gameplay signals as effects.

## What makes it sound Newfoundland

| Point | Detail | Source |
| --- | --- | --- |
| Lead | By the mid-1900s the accordion, mostly button accordion, was the main dance instrument. "Fiddler" can mean an accordion player. | [Heritage NL](https://www.heritage.nf.ca/articles/society/traditional-instrumental-music.php) |
| Others | Fiddle, guitar, spoons, bones, comb and paper, jew's harp, saw, ugly stick, "chin music" (mouth music). Fiddlers such as Rufus Guinchard beat time with their feet. | [Heritage NL](https://www.heritage.nf.ca/articles/society/traditional-instrumental-music.php) |
| Ugly stick | A pole with bottle caps, cans and bells, thumped and struck with a stick. It likely became widely familiar only in the early 1980s, so don't call it ancient. | [Heritage NL](https://www.heritage.nf.ca/articles/society/traditional-instrumental-music.php) (1980s date: excerpt) |
| Tune types | Singles in 2/4 or 4/4 at a moderate tempo, jigs in 6/8 often very fast, reels in 4/4 fast. "Doubles" and "triples" name dance steps more than metre. | [MacEdward Leach archive](https://www.mun.ca/folklore/leach/songs/instrumental.htm) (excerpt) |
| Feel | Fast and driving, few ornaments, strong even pulse with little swing. Many "crooked" tunes with extra or missing beats. | [Breslin, Shima 11(2)](https://www.shimajournal.org/issues/v11n2/p.-Breslin-Shima-v11n2.pdf) |
| Against Irish | Much comes from Irish tunes, reshaped locally; some players insist it is distinct. Straighter, plainer playing is the usual contrast. | Same |

Mandolin, tin whistle and bodhrán are fine colours, but I found no source making them central.

**Tempo.** I found no sourced Newfoundland BPM figures. Starting guesses to tune by ear: single 2/4 at 120 to 130, jig 6/8 at 115 to 125 (dotted quarter), waltz 3/4 for a calm overworld.

**Handle with care.**

- "Newfie" is a friendly nickname to some and a slur to others, especially from outsiders ([McMaster research](https://news.mcmaster.ca/newfie-friendly-nickname-or-ethnic-slur/)). Proposed: say "Newfoundland" in anything the public sees.
- Play it straight and well. Laugh with the place, not at it. No parody accents.
- Ask a Newfoundland musician to listen before release.

## Copyright

Three separate things can each be protected. This is not legal advice.

| Thing | Meaning | What to do |
| --- | --- | --- |
| Tune (composition) | The melody | Old anonymous tunes are likely free. In Canada a known composer's work lasts [life plus 70 years](https://uwaterloo.ca/copyright-at-waterloo/news/copyright-term-changes-life-plus-70-years) (excerpt); authors who died in 1971 or earlier stay public domain. |
| Arrangement | Someone's version: chords, variations, parts | Can be [protected on its own](https://www.elsewhere.org/journal/archives/2016/09/20/the-original-tune-is-public-domain/) (excerpt). Make your own; don't copy a tune book setting or a band's. |
| Recording | One performance | [Has its own term](https://laws-lois.justice.gc.ca/eng/acts/C-42/section-23.html) (excerpt). Never sample or re-use one without a licence. |

So tunes by Émile Benoit (d. 1992) or Rufus Guinchard (d. 1990) are **not** free. Other countries' rules differ.

| Candidate | Evidence | Status |
| --- | --- | --- |
| "I's the B'y" | Traditional; [transcribed 1951, possibly from the 1880s, author uncertain](https://www.cshf.ca/song/is-the-by/) (excerpt) | Likely public domain, **unverified** |
| "Mussels in the Corner" | Same melody as the Irish polka ["Maggie in the Woods", recorded 1925](https://tunearch.org/wiki/Annotation:Maggie_in_the_Woods) (excerpt) | Likely public domain, **unverified** |

Simplest and safest: **write original tunes** in the single, jig and reel forms. Use a traditional one only after checking it.

## Music options

How others do it: Super Mario World [adds bongos when Mario rides Yoshi](https://mariowiki.com/Yoshi_Athletic_BGM) (excerpt); Banjo-Kazooie [raises and lowers music channels by area](https://kotaku.com/i-love-how-banjo-kazooie-s-music-changes-as-i-play-1845544436) (excerpt); Rayman Legends [built whole levels on a musical grid](https://designingsound.org/2017/12/06/rayman-fun-sound-music-an-interview-with-francois-dumas/) (excerpt); Super Mario Galaxy [timed some effects to the score](https://www.nintendo.com/en-gb/Iwata-Asks/Iwata-Asks-Super-Mario-Galaxy/Volume-3-The-Sound-Team/1-Why-Use-an-Orchestra-/1-Why-Use-an-Orchestra-205026.html) (excerpt).

| Option | How it works | Good | Cost |
| --- | --- | --- | --- |
| **A. The kitchen fills up** | One looping tune in stems: feet, accordion, fiddle, ugly stick and spoons. Stems fade in with momentum and chains, out when idle. `AudioStreamSynchronized`. | Rewards good movement; never breaks the beat | Stems must match exactly and sound good in every mix |
| **B. Change the set** | A tune with parts for calm, running and fighting, switched on the next bar. `AudioStreamInteractive`. | Clear changes for fights | More writing; crooked tunes and bar switching don't mix easily; [open bugs](#known-problems) |
| **C. The frog plays along** | One plain loop. Tongue hits and chains add short accordion or spoon licks in the tune's key, rising with the chain. The idle jig brings its own tune. | Cheapest, very characterful | Licks can clash or tire if long |

**Chosen by the developer, 22 December 2026: A.** C's licks are still only a suggestion.

**Recommendation: A, with C's licks on top,** reached in steps: one mixed loop, then stems. Keep B for a boss. Don't force jumps or footsteps onto the beat; movement must answer at once.

## Sound effects

The player plays 18 clips. **13 need their own sounds.** Five need none: `idle/Sway`, `Jump_Rise`, `Long_Jump_Rise`, `Falling`, `Long_Falling` (a shared fall-wind loop could come later).

Unused GLB clips, no sounds: `Run`, `Walking`, `Jumping_Down`, `fall_in_air`, `All_Night_Dance`, `Fighting_pull`, `hurt`, `In_air`, `Jig`, `Jigs`, `jump`, `Jump`, `jump_in_air`, `landing`, `Reel`, `Tongue`, `Tongue_hang`, `winning`, and the embedded `Ledge_Hang` and `Wall_Slide` (the game uses the `action/` versions). `hurt` and `winning` may be wanted when health and stars are built. The game's jig is the clip named `Idle`.

Variations (Var) means separate takes, plus slight random pitch. Priority: **1** first, **2** later, **3** polish.

### Animation sounds

| Clip | Moment | Sound in character | Make it free | Var | Pri |
| --- | --- | --- | --- | --- | --- |
| `Running` | Each foot touches down | Bare padded slap, a bit wet | Damp fingers or cloth slapped on a board | 6 per surface | 1 |
| `Jump_Start` | Jump | Springy "boip", small effort grunt | Mouth pop plus rubber-band twang | 4 | 1 |
| `Jump_Start` (reused) | Wall kick | Sharp two-foot slap and a higher "hup" | Two hand slaps on wood | 3 | 1 |
| `Long_Jump_Start` | Long jump | Stretchier, lower spring and whoosh | Longer rubber twang, stick swish | 3 | 2 |
| `Landing` | Touchdown | Soft splat and thump, heavier with fall speed | Wet cloth dropped, fist on table | 4 light, 3 heavy | 1 |
| `Idle` (jig) | After 8 s standing still; stops on any input | Short accordion jig with foot taps | Own tune, sampled accordion, hand taps | 1 (more later) | 2 |
| `TakeoffCompression` | Crouch; slide while moving | Rubber squeak down; wet slide loop | Balloon rub; hand dragged on wet tray | 3 squeaks, 1 loop | 2 |
| `Turnaround_Skid` | Skid | Short wet squeak | Wet finger on glass or tile | 3 | 2 |
| `Side_Somersault` | Flip launch | Spinning whoosh with a cheeky "wheep" | Cord swung past phone, tin whistle slide | 3 | 2 |
| `Air_Dash_Dive` | Dash | Quick whoosh and sweater flap | Snap a wool sleeve or towel | 3 | 1 |
| `Tongue_Shot` | Shot | See tongue table | | | 1 |
| `Tongue_Pull` | Being pulled | See tongue table | | | 1 |
| `Wall_Slide` | Contact, only about 0.24 s | Feet and hands squeaking down | Damp rubber glove on a smooth panel | 3 | 2 |
| `Ledge_Hang` | Catch; climb; drop | Grab slap; small heave; soft release | Glove slap, mouth grunt | 3, 2, 1 | 2 (catch 1) |

### Tongue

Flight is very short (8.5 m at 70 m/s is about 0.12 s), so shot and flight share one sound.

| Sound | Moment (code) | Character | Make it free | Var | Pri |
| --- | --- | --- | --- | --- | --- |
| Shot and coin | `ShotCount` rises | Wet "thwip" with a rising stretch | Tongue click plus rubber glove snap | 4 | 1 |
| Stick | Grapple becomes attached | Fat suction "splock" | Cheek pop, sink plunger | 4 | 1 |
| Pull | While attached | Creaking stretched rubber, rising pitch | Balloon stretched and rubbed | 1 loop | 1 |
| Miss | Retracts without attaching | Floppy, descending "fwub" | Loose lips, wet strap flick | 3 | 1 |
| Return and swallow | Tongue back in the mouth | Tiny slurp and lip smack | Slurp through a straw | 3 | 1 |
| No shot left | `EmptyCount` rises | Small dry lip pop (`tongue_empty`) | Lip pop | 2 | 1 |
| Release | Lets go after a pull | Soft unstick | Peel wet fingers off glass | 2 | 2 |

A reset (R or a fall) clears the tongue silently.

### Mechanics without their own clip

| Sound | Built? | Character | Var | Pri |
| --- | --- | --- | --- | --- |
| Wood and stone steps and landings | Movement yes; **surface tagging no** | Wood knocks, stone smacks | 6 steps, 4 landings each | 1 wood, 2 stone |
| Wet deck, sweater rustle, fall wind | No tagging | Splashy; soft knit; airy | 3 to 6 | 3 |
| Moving platform (`ShuttlePlatform`) | Yes | Rope and timber creak loop, knock at the dock | 1 loop, 3 knocks | 2 |
| Checkpoint | Yes | Bright accordion two-note; play only when it changes | 1 | 2 |
| Respawn and return pad | Yes | Quick squeeze-box "wheeze-pop" | 2 | 2 |
| Coin pickup | Yes | Spoon tick, rising in a chain | 3 | 2 |
| Squeezebox fanfare | No | Short full-band flourish, music dips | 1 | 2 |
| Hurt, low health, heal | Hurt yes; low health and heal no | Squawk-ribbit; comic, never painful | 4, 1, 2 | 2 |
| Enemy hit, stun, defeat, attack warning | Yes for the three robots; no stun yet | Ugly-stick clonk; dizzy jew's harp; pop; a distinct call per enemy | 3 each | 2 |
| Tongue slips off a slick wall | Yes (`tongue_slip`); company metal has no sound of its own | Squeaky "boing-skid", unmistakable | 3 | 1 |
| Swing ring catch, swing and release | Yes, [above](#swinging) | Wet slap, rubber twang, whoosh, boing | 3 to 4 | 1 |
| Wharf ambience, gulls, water | Water and wind yes; gulls no | Cheerful harbour | 1 bed, 6 gulls | 3 |

## Building it in Godot 4.7

### Files and buses

- `Game/Assets/Audio/Sfx` today; add `Music` and `Ambience` when needed.
- Buses: `Sfx` and `Ambience` exist under `Master`; `Music` and `UI` are still to add. Separate music and effects volume is already a requirement.
- Short effects as WAV; music and long loops as Ogg Vorbis ([import guide](https://docs.godotengine.org/en/4.7/tutorials/assets_pipeline/importing_audio_samples.html)). Trim silence from the start of every effect.
- One [`AudioStreamRandomizer`](https://docs.godotengine.org/en/4.7/classes/class_audiostreamrandomizer.html) resource per sound. It avoids immediate repeats and varies pitch and volume. Its `random_pitch` is a multiplier, so keep it near 1.05.
- Frog one-shots: one non-positional player with [`AudioStreamPolyphonic`](https://docs.godotengine.org/en/4.7/classes/class_audiostreampolyphonic.html) so sounds overlap. A plain player has [`max_polyphony`](https://docs.godotengine.org/en/4.7/classes/class_audiostreamplayer.html) 1 by default, so each sound cuts the last.
- World things (platforms, enemies, the stick point): [`AudioStreamPlayer3D`](https://docs.godotengine.org/en/4.7/tutorials/audio/audio_streams.html). Test distances, since the camera is the listener.
- Ducking: a [compressor on `Music` with sidechain](https://docs.godotengine.org/en/4.7/classes/class_audioeffectcompressor.html) set to a bus for big moments (give squeezeboxes their own child bus of `SFX`). Don't duck on every footstep.

### How to trigger

| Way | Use for | Why |
| --- | --- | --- |
| **Gameplay events from code** | Jump, wall kick, long jump, dash, land, skid, flip, slide, ledge, tongue, pickups, checkpoint | The code knows what happened. Wall kick reuses the jump clip, and landing needs fall speed and surface. |
| **Foot contact read from the skeleton** | Footsteps | Running speed changes and blends with idle. Fire when a foot bone comes down, above a minimum speed. |
| [Method tracks](https://docs.godotengine.org/en/4.7/tutorials/animation/animation_track_types.html) | Possibly the jig's taps | Frame exact, but most clips live inside an imported GLB, and blended clips can both fire ([forum report](https://forum.godotengine.org/t/multiple-call-methods-in-animation-player-while-using-blendspace/47232), excerpt). |
| Audio tracks | Not recommended | Hard to vary by surface or speed, and blend with the animation. |

Built as `FrogSounds` and the other listeners in [What is built](#what-is-built). Surfaces are not tagged yet: a group or metadata on level colliders, wood if unmarked.

### Music

| Class | Use | Limits |
| --- | --- | --- |
| [`AudioStreamSynchronized`](https://docs.godotengine.org/en/4.7/classes/class_audiostreamsynchronized.html) | Stems (option A) | Up to 32. Set all stems before playing; fade their volumes from code. |
| [`AudioStreamInteractive`](https://docs.godotengine.org/en/4.7/classes/class_audiostreaminteractive.html) | Section changes (option B) | Switches on beat, bar or clip end. Set BPM and beat count on import. |
| [`AudioStreamPlaylist`](https://docs.godotengine.org/en/4.7/classes/class_audiostreamplaylist.html) | A run of tunes, like a kitchen set | Up to 64, loops by default. |

For licks in time with the music (option C), use [Godot's sync method](https://docs.godotengine.org/en/4.7/tutorials/audio/sync_with_audio.html) to find the beat. All stems need the same length, tempo and loop point.

### Known problems

Open on Godot's tracker today, not tested here:

- [Synchronized stops if a stem is swapped while playing](https://github.com/godotengine/godot/issues/101400); [play and seek can set a wrong position](https://github.com/godotengine/godot/issues/100570).
- Interactive: [clips don't loop as expected](https://github.com/godotengine/godot/issues/110216), [pops and mistiming in seamless changes](https://github.com/godotengine/godot/issues/94538), [no-fade changes leave the old clip running](https://github.com/godotengine/godot/issues/117855), [modifying while playing breaks it](https://github.com/godotengine/godot/issues/99384).
- [`pitch_scale` does nothing on Interactive and Playlist](https://github.com/godotengine/godot/issues/105810).

**Web and mobile.** The target is Windows. Godot 4 [C# projects cannot export to web](https://docs.godotengine.org/en/4.7/tutorials/export/exporting_for_web.html). Phones [are not a goal](Decisions.md).

## Free ways to make it

| Tool or source | Use | Licence | Note |
| --- | --- | --- | --- |
| [Audacity](https://www.audacityteam.org/faq/) | Record, trim, export | GPL, free | Main effects tool |
| [LMMS](https://lmms.io/) | Write and mix music | [GPLv2](https://raw.githubusercontent.com/LMMS/lmms/master/LICENSE.txt) | Don't use its bundled samples: provenance is [unclear](https://lmms.io/forum/viewtopic.php?p=80087) (excerpt) |
| [FreePats Button Accordion HN](https://github.com/freepats/button-accordion-HN) | Accordion (SFZ, a real Hohner) | CC0 | 17 samples, B3 to G6. Check it loads in your music tool |
| [VSCO 2 CE](https://versilian-studios.com/vsco-community/) ([files](https://github.com/sgossner/VSCO-2-CE)) | Solo violin as fiddle | CC0 | Classical tone; expect work to sound like a fiddle |
| [VCSL](https://github.com/sgossner/VCSL) | Frame drum (bodhrán stand-in), woodblock, ratchet, tambourine, harmonica | CC0 | No spoons, mandolin or tin whistle seen |
| [Freesound](https://freesound.org/help/faq/) | Gulls, water, extras | Per file | Take CC0 (or CC BY with credit). **No NC.** Needs a free account |
| [Kenney audio](https://www.kenney.nl/assets/rpg-audio) | Placeholder steps and hits | CC0 (excerpt) | Check the licence file in the pack |
| [Sonniss GDC bundle](https://sonniss.com/gdc-bundle-license/) | Pro effects | Royalty-free, not CC0 | No passing files on as sound effects, so **don't commit them to a public repository** |

Recording with a phone (general advice):

- A small soft room, such as a closet full of clothes. Airplane mode. WAV if the recorder offers it.
- About a hand's width from small sounds. Leave a second of quiet first for noise removal.
- Do ten takes and keep the best. Name files `tongue_stick_01.wav`.
- Spoons, taps, mouth sounds and a homemade ugly stick are all worth recording yourself.
- A friend who plays accordion or fiddle beats any sample. Get written permission to use the recording.

Every file gets a row in [AssetCredits](AssetCredits.md) with source and licence. Nothing from `SourceAssets/Music`.

## Next steps

The first effects are built, synthesized rather than recorded; see [What is built](#what-is-built). Recording your own is still the way to replace them. Then: surfaces and world sounds, one 16 to 32 bar loop, stems.

## Open questions

1. ~~Do the first sounds now, or wait for milestone 7?~~ Answered 22 December 2026: effects now.
2. ~~Which music option?~~ Answered: A. Should tongue hits also add short licks (C)?
3. "Newfie" or "Newfoundland" in anything public?
4. Original tunes only, or traditional ones too once checked?
5. Does the frog have a voice (grunts, ribbits), and will it be yours?
6. Do you play anything, or know someone who does?
7. Settled 22 December 2026: the music premise is dropped. The Newfoundland soundtrack stays, but the story and enemies are not about music.
8. Is the repository, or will it be, public? That affects which sound libraries can be committed.
