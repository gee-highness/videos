# es06 handoff (8 Dec 2026, 12:30 SAST)

## State
- 3D scenes rebuilt in `blender/stills/` (clothes, car, van, lighting, compositions). All 30 draft stills pass.
- The owner chose the full animation over stills (8 Dec), knowing it misses the 48-hour limit. It is rendering on the laptop (`animate-all.ps1 -Project es06 final`), about 20 to 24 s per drawing on the first shot, 1,103 drawings. No `img/*.mp4` is on main yet; the clips are pushed when the render finishes.
- The video is not assembled, and `kit es06` has not been run.
- Blender renders only happen on the laptop.

## To finish (once the pictures are on main)
1. `bash orchestra/fetch.sh` (a render stops without the samples; never use `--synth`).
2. `node essay/essay.cjs check es06`, then `render es06 --vertical-only`, then `kit es06`.
3. Check every shot at phone size and the loudness (-16 LUFS).
4. Re-check the news for an arrest before posting. None was reported in headlines pulled at 12:25 SAST.

## Timing
The 48-hour limit was about 14:30 SAST on 8 Dec; the owner accepted missing it.
