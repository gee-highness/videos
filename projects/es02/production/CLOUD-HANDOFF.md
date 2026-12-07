# es02: handoff to a cloud session (2026-12-07)

**Update 8 Dec 2026:** animation is now the goal and the engine accepts clips. See `docs/PRODUCTION_GUIDE.md` section 12.

## State: video assembled, waiting for the user to watch and listen
- All 31 pictures are new 3D stills at 1080x1920 in `../img/` (NN.jpg, NNa.jpg ... for cues). `essay check` reports none missing.
- Scenes: `../blender/stills/` (indoor.py, outdoor.py, helpers.py); renderer `essay/blender/stills.py`; batch `essay/blender/stills-all.ps1`.
- `../script.md` has the `[cue]` lines and `style: dusk-colour` (the earlier `archive-noir` style turns everything black and white).
- Voices are in `../voice/`.
- Assembled on the laptop: `../out/es02-9x16.mp4`, 72 s, -16 LUFS, true peak -1.4 dBFS. Frames were checked from a contact sheet (`../out/es02-sheet.jpg`).
  mp4 files are git-ignored, so rebuild with `node essay/essay.cjs render es02 --vertical` (needs ffmpeg and Node).
  The command also writes a 16:9 `es02.mp4`; it crops the portrait pictures badly, so use the 9:16 one.
- Music is the built-in synth: the orchestra samples were unavailable on the laptop.
- The death of Warren Buffett on 1 Dec 2026 was re-checked against ABC News and CNBC on 7 Dec 2026.

## Possible next steps (none requested yet)
- Animated clips in place of stills (the shot list plans them; the engine takes stills for cue pictures today).
- Compare the house, car and tower with reference photos: they are depictions, not surveys.

## Notes
- The repo's own set modules in `essay/blender/sets/` were left unchanged and are not used for these pictures.
- Rendering is Eevee and needs a GPU; the 2 GB card crashed on long batches, hence one Blender process per picture.
