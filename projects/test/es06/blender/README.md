# es06 in Blender (run on the laptop)

All 30 pictures are built in code (`stills/sets.py`, `stills/parts.py`), directed in `stills/motion.py`. Design briefs: `essay/blender/sets/es06_*.design.md`; the shot table is in `projects/es06/production/PLAN.md`.
Shot ids are the engine's picture names (`01`, `01a`, `01b` ...), so the files land as `projects/es06/img/NN.jpg` / `NN.mp4`.
`07 07a 12 12a 13 13a` belong to the three `[low]` shots; the engine drops them when the part runs over 90 s, so do them last (they are last in `shots.txt`).

## Order (PowerShell, repo root; first run `$env:Path = ...` as in docs/PRODUCTION_GUIDE.md section 4)
1. Timing from the real voices (already in `production/timing.json`; repeat after any voice change):
   `node essay/essay.cjs render es06 --timing`
2. Check every scene builds and moves (no graphics card needed; prints drawings to render):
   `& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b --factory-startup --python essay\blender\animate.py -- --project es06 check`
3. Look first: still pictures (the look approval), about 1 to 2 minutes each on the MX330:
   `.\essay\blender\stills-all.ps1 -Project es06 -Mode draft` then `... -Mode final`
4. Animate (resumable; one Blender at a time):
   `.\essay\blender\animate-all.ps1 -Project es06 draft 01 02 06c 08`
   `.\essay\blender\animate-all.ps1 -Project es06 final`
5. Assemble: `node essay/essay.cjs render es06 --vertical-only`, then `node essay/essay.cjs kit es06`.
The engine uses `img/NN.mp4` if it exists, else `img/NN.jpg`, else the placeholder `img/NN.png` from `illustrations/make.cjs`. Delete the placeholders when the Blender pictures are done.

## What moves (actions)
- `06a` the red second hand sweeps; `06c` the exit doors slide open on "already open"; `08` the hatchback accelerates away (22 m/s, wheels roll).
- Every other picture: one slow camera move (see `motion.py`), `05a` and `14` hold.

## Status (8 Dec 2026)
- Every scene builds and every move runs (`check`: all 30 pictures, 1,100 drawings at the voice timing, fewer once the three `[low]` shots are skipped).
- Composition and exposure were checked with quick Cycles previews in a cloud session (`bpy` 5.0); **Eevee itself has not been run on these scenes**, so expect small exposure and volumetric tweaks on the first laptop render (the scripts already use the 2 GB card settings).
- Materials are procedural PBR; no Poly Haven assets were downloaded (no network assets in the cloud session). The jackets, the car and the people-free "silhouette" posters are simple built shapes: look at the stills first and say what to improve.
- Never shown: faces, names, readable text, real logos. The car is a generic hatchback; the prison is generic, not Haren.
