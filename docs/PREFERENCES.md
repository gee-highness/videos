# What the user likes (voices and video form). Read before scripting or voicing any video; update when they say so.
Public repo: never describe the host's appearance here (private looks stay out of this repo). Mirror this file there if v_me keeps its own copy.

## Voices (Edge TTS, made by the user in Termux or PowerShell). Only what is actually written in the repos:
- **Cartoon narrator (Venda Khona / Servo): Ryan** `en-GB-RyanNeural`, chosen 16 Nov 2026 after auditioning Andrew, Brian, Ava, Emma, Ryan, Sonia, Chilemba, Asilia, Abeo, Ezinne (`docs/toons/PLAN-venda-khona-copy.md`). Anchor Nomsa: Emma. Extras: Andrew was only a spare fourth voice and Chef Musa.
- **Video essays:** `docs/ESSAYS.md` says Andrew at `-4%` (alternative Ryan). This was a default written by Claude, not a recorded choice by the user. No second male voice preference is written anywhere.
- 2026-12-07: Andrew sounded not natural enough for the Buffett video (es02); the user wants a different, more natural voice. Candidates: `projects/es02/voices-audition.ps1`. Winner: see the next line.
- **2026-12-08, chosen by the user for video essays: main narrator Brian** `en-US-BrianMultilingualNeural` **20% faster** (`rate: +15%`, which is 20% over the old -4%). **Co-pilot: Emma** `en-US-EmmaMultilingualNeural` **40% faster** (`rate: +34%`). **Extras, if needed:** Ryan, Christopher, William, Ava at 20 or 30% faster (`+15%` or `+25%`), either is fine. A second voice on one shot: `[say voice:... rate:...]`.
- Andrew sometimes returns empty files (the scripts retry). The user found `-4%` too slow (2026-12-08): use the speeds above.

## Video form
- No show name or host yet (`docs/SERIES.md`). At most 90 s per part, 9:16.
- Style `pop` (word-timed cuts, big captions, fast pictures), not plain grey documentary; the host changes outfit/look per video, never static.
- Set: the v_me default apartment; skits play on the apartment TV.
- Fixed sign-off: "Dream big. Check your sources. See you in the next one."
- Facts sourced on screen; cartoon characters fictional; no jokes about victims.
- Documentary essays without the host (like es02 Buffett): Blender 3D, Eevee, maximum realism, picture-word sync (`docs/SYNC.md`, `docs/DESIGN.md`).
- Replies: Jarvis voice, short.
- Research on making voices natural (punctuation as pacing, small rate/pitch, spoken numbers, separate clips for pauses, SSML limits): `docs/VOICE.md`.
- **All videos use Blender 3D (Eevee, realistic) like the Buffett video es02, never flat illustrations** (owner, 8 Dec 2026). Set designs first (`docs/DESIGN.md`).

- Long videos: one a week (Sundays), 10-20 min, Brian narrates and Emma asks questions, hybrid visuals, separate channel (named The Trajectory, 9 Dec 2026), plus one teaser short. See docs/LONGFORM.md.
- 2026-12-09 (owner): the weekly long video has the host on screen (podcast, fully prepared, shows she did the research), one host for now with Emma as the off-camera second voice; voices are generated and must sound as natural as possible; the weekly video covers every topic (all areas of the news). See `docs/LONGFORM.md` section 17.
- 2026-12-09 (owner): the host is on screen only 20 to 50% of the weekly long video; the rest is B-roll (3D space) and motion graphics.
- 2026-12-09 (owner): weekly long video B-roll = images, screenshots and short videos of the topic being discussed (credited), plus motion graphics.
- 2026-12-09 (owner): shorts get the same everything as the long video (host 20 to 50%, credited image/screenshot/clip B-roll, motion graphics, loft 3D, generated natural voices).
