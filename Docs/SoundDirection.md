# Sound direction

**Status:** a first set of sound effects is built (22 December 2026, see the [sound plan](SoundPlan.md)); no music yet. The rest of this page is direction, and is proposed.

`SourceAssets/Music` holds screen recordings. Ignore them: do not use, copy, analyze or imitate them for the game.

## Direction

Energetic, rowdy and fun: a Newfoundland kitchen party. Fiddle, button accordion, bodhrán, stomping boots and the ugly stick, a homemade percussion instrument often built from a mop handle, bottle caps and a boot. Rough, loud, handmade and physical. Write original tunes. The look is dark, but the sound is not scary.

- **Frog:** rubbery, wet, small. The tongue is the signature sound, so make it first and make it satisfying.
- **World:** creaking wharves, gulls, slapping water, a foghorn.
- **Enemies:** each has a sound that identifies it before it is seen.
- **Music (decided 22 December 2026):** the band joins in. One tune in layers: instruments join with speed and tongue chains, and drop out when he slows. Start with one tune; zone themes come later. Details in the [sound plan](SoundPlan.md).

## Rules

1. Gameplay sounds come first in the mix: tongue, landing, enemy warning, star.
2. Each tongue result (attach, bounce, hit, swing) must be recognizable with eyes closed.
3. Repeated sounds need three or more variations, or small random pitch changes.
4. Leave space. A short drop in the music makes the next big moment hit harder.
5. Anything important that is heard is also shown on screen.

## Later

- **His moves play a tune:** every chained move raises one shared note, and a long chain could play "I'se the B'y". Developer's idea, 24 December 2026; [details](SoundPlan.md#for-later-his-moves-play-a-tune).

## Build notes

- Buses: Master, with Music, Effects, Ambience and Interface under it. Music and Effects get separate volume settings.
- Use `AudioStreamPlayer3D` for things in the world and `AudioStreamRandomizer` for variations.
- Use `AudioStreamSynchronized` for layered music and `AudioStreamInteractive` for changes between sections.
- WAV for short effects, Ogg Vorbis for music and long ambience.
- Sounds listen to the same gameplay signals as effects.

## Getting sounds for free

Record your own first: mouth sounds, rubber bands and wet cloth suit this frog. Edit in Audacity, and use LMMS for music. For libraries, prefer CC0 (public domain) sounds. Licenses on Freesound differ per file, so check each one and avoid anything marked non-commercial. Log every file in [AssetCredits](AssetCredits.md) when you add it.

## First list (most effects are now built, see the sound plan)

Tongue shoot, attach, bounce and hit; jump; landing on two surfaces; footsteps on two surfaces; wall kick; air dash; swing creak; fly; squeezebox; one enemy; one ambience loop; one zone theme.
