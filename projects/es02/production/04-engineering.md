# What must be built before final renders (ordered)
0. **Hero assets built on the user's laptop** via Claude Code + Blender MCP from `assets/blender-requests/` (12 specs, `HANDOFF-PROMPT.md`, status in `REQUESTS.md`), delivered to `assets/blender/<name>/` and accepted by `essay/blender/check_asset.py`. Sets then use `kit.load_local(name)`.
1. **Kit loaders** (`essay/blender/kit.py`): `tex_mat(id)` (box-projected PBR image textures, no UVs needed), `hdri_world(id)`, `load_model(id)` + `place()` (linked instances). Est. 1 session.
2. **Engine: `[cue]` pictures may be mp4 clips** (today stills only) and the per-shot mp4 plays at the shot's time slice. Est. 1 session. Until then each cue is a still from the same set at the planned camera position.
3. **Set modules** `essay/blender/sets/<set>.py` for the 9 briefs, built in this order: dundee_house, study_desk, giving_night, omaha_tower_night, compounding_gallery, vault_room, breakfast_table, boyhood_desk_1941, dundee_street_drive (the car is the hardest: a lofted sedan body needs reference photos).
4. **Text in 3D** for the numerals required by the story (31,500; 2006; 2020) using a bundled font.
5. **Animatic** (`render.py <set> --animatic`): 360x640, 8 samples, rendered for every shot, assembled with the real voice to check every cue lands on its word before any final frame is rendered.
6. **Final renders on the user's laptop** (NVIDIA MX330 2 GB, 12 GB RAM, i7 10th gen). The MX330 (384 CUDA cores, about 1 TFLOP) is no faster than the i7 for Cycles and cannot hold hero sets, so **all final rendering is CPU**; the GPU only helps the Blender viewport. The manifest plans 31 pictures as 388 frames: class A animated beats (7 pictures, 226 frames) and class B camera moves (5 pictures, 143 frames) rendered at 12 fps, 720x1280, 64 samples, motion-interpolated to 24 fps and upscaled to 1080x1920; class C stills (19 pictures) rendered at 1080x1920, 96 samples, with the engine adding the push. Estimate: 90 s/frame = about 10 hours, 150 s = 16 hours, 240 s = 26 hours; measure on a real shot first (`render-all.ps1 -Only 04`). Run plugged in on the high-performance power plan with sleep disabled, close other apps (Blender needs 3-6 GB of the 12 GB), and cool the laptop: a 15 W i7 throttles in long renders. Levers if slow: samples 64 to 48, class B to 540x960, merge more class A into C.
7. **Assemble** with `essay render es02 --vertical` using the clips; check frames, loudness; user listens.

## Gates (nothing proceeds without them)
G0 this plan signed off; G1 set blockout stills approved per set; G2 animatic synced; G3 final frame review.

## Rendering budget
Per-shot time-in-frame estimates are in `02-shotlist.md`; if the GPU is slower than planned, drop samples to 96 with adaptive threshold 0.02 before dropping resolution.
