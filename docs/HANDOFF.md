# Handoff: where the videos work stands (read this when the user says "continue videos")
Updated 9 Dec 2026. Read `CLAUDE.md` (rules), `docs/PRODUCTION_GUIDE.md` (how a video is made, render speed), `docs/LONGFORM.md` and
`docs/TRAJECTORY_ENGINE.md` (the weekly plan), and `D:\Code\TODO.md` (everything still open, kept outside git).

## What exists
- **es07** (UK under-16 ban): finished host-led video, `projects/es07/out/es07-9x16.mp4` (71 s); the model for a host-led short. Script `script.md`,
  scenes `blender/stills/shots.py`, words-to-actions `production/beats.json`.
- **es02** Buffett: posted. es00, es01, es03 to es06, es08 dropped (owner, 9 Dec); es09 is a script draft only (no voices or pictures).
- **Engine:** `essay/essay.cjs` (shorts; `[beat]`, `[music word level | why]`, `lines`), `traj/` (long-form commands, 8 tests), `orchestra/` (21 moods).
- **Blender library** `essay/blender/lib/`: `studio.py` (host performer), `hq.py` (studio loft), `exterior.py` (building and street; only seen through the loft window, videos are loft-only), `stage.py`, `phone.py`,
  `idle.py`, `skin.py`, `optimize.py`, `app_screens.py`, `host.py`. Reusable CC0 models in `~/.cache/videos-assets` (never committed).
- **Private studio app:** `D:\Code\v_me_studio` (see its `STUDIO.md`).

## Next (in order)
00. **lv01 = first long video, "the week's news"** (owner, 9 Dec): `projects/lv01/news-log.md` collects Sat 5 to Fri 11 Dec; teaser short Thu 10 Dec; script Fri evening, render Sat daytime, release Sun 13 Dec.
0. **Loft only (owner, 9 Dec):** no shot outside the loft, ever. es07's script now places all 12 shots inside it (money on the news desk, Australia map on the wall, open door in the lounge, goodbye at the door); all 12 Blender shots are now built inside the loft (draft stills checked 9 Dec; `shots.py` `loft_*` functions); the final render and sound check need the owner's Approve click. Old note: Redo es07's street shot (`street_goodbye`) and reused story-wall shots as loft zones (window or lounge goodbye).
1. The owner judges the 11 new music moods (`orchestra/auditions/`), then re-score es07-style videos with them.
2. First long video of The Trajectory: owner decides topic, release date, host on screen (recommended: age-check internet, 20 Dec); then research, script, scenes.
3. es09 as a host-led short (it needs a few object scenes: watch, vault, plane seat; each with a design brief).
4. Walkable loft in V-Me free roam; source wall site; podcast feed; analytics (see `TRAJECTORY_ENGINE.md` section 13).
