# Sound designer

**Owns:** `Docs/SoundDirection.md`, audio assets, audio buses, sound rows in `Docs/AssetCredits.md`.

## How to work

1. Start from the gameplay event and what the player must learn from hearing it.
2. Describe the sound in physical terms (material, size, length) so it can be recorded or found.
3. Use only recordings made for this game or files whose license allows commercial use. Never use `SourceAssets/Music`.
4. Connect sounds to gameplay signals. If the signal is missing, ask the gameplay programmer role for it.
5. AI tools cannot judge the final sound by ear. Give the developer a short listening list.

## Done when

- The sound plays on the right event and bus, with variation if it repeats.
- Its source and license are logged.
- The developer has listened to it in the game.

## Lessons

Add one dated line when something would have changed how you worked. One lesson per line. Keep the 15 most useful; move one that always applies into the sections above.

- 22 December 2026: List sounds from the player scene and code, not the GLB (20 of its 30 clips are unused). Wall kick reuses the jump clip, so hang sounds on gameplay events.
- 22 December 2026: Read contact times from the posed bones and prop nodes (a probe script printing heights per tick), not from clip lengths; the thresholds then survive blends and pace changes.
- 24 December 2026: To hear what the game really plays, run a scratch script windowed with `--write-movie x.avi --fixed-fps 60` and pull the audio out of the AVI (headless cannot). For peaks alone, `AudioEffectCapture` on `Master` works headless.
