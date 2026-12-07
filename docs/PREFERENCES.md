# What the user likes (voices and video form). Read before scripting or voicing any video; update when they say so.
Public repo: never describe the host's appearance here (private look lives in `gee-highness/v_me`, `hosts/kuina/`). Mirror this file there if v_me keeps its own copy.

## Voices (Edge TTS, made by the user in Termux or PowerShell). Only what is actually written in the repos:
- **Kuina's voice and the channel narrator: Ava** `en-US-AvaMultilingualNeural`, normal speed (v_me `hosts/kuina/HOST.md`).
- **Cartoon narrator (Venda Khona / Servo): Ryan** `en-GB-RyanNeural`, chosen 16 Nov 2026 after auditioning Andrew, Brian, Ava, Emma, Ryan, Sonia, Chilemba, Asilia, Abeo, Ezinne (`docs/toons/PLAN-venda-khona-copy.md`). Anchor Nomsa: Emma. Extras: Andrew was only a spare fourth voice and Chef Musa.
- **Video essays:** `docs/ESSAYS.md` says Andrew at `-4%` (alternative Ryan). This was a default written by Claude, not a recorded choice by the user. No second male voice preference is written anywhere.
- 2026-12-07: Andrew sounded not natural enough for the Buffett video (es02); the user wants a different, more natural voice. Candidates: `projects/es02/voices-audition.ps1`. Winner: **TBD, record it here and in docs/ESSAYS.md**.
- Andrew sometimes returns empty files (the scripts retry). A few percent slower (`--rate=-4%`) reads calmer.

## Video form with Kuina (the host)
- Show: **Kuina's Neighbourhood**, Reels for now (`docs/SERIES.md`): the story told fairly and sourced, then the street (cartoon cast on her TV) reacts. At most 90 s per part, 9:16.
- Style `pop` (word-timed cuts, big captions, fast pictures), not plain grey documentary; the host changes outfit/look per video, never static.
- Set: the v_me default apartment; skits play on the apartment TV.
- Fixed sign-off: "Dream big. Check your sources. See you in the next one."
- Facts sourced on screen; cartoon characters fictional; no jokes about victims.
- Documentary essays without the host (like es02 Buffett): Blender 3D, Eevee, maximum realism, picture-word sync (`docs/SYNC.md`, `docs/DESIGN.md`).
- Replies: Jarvis voice, short.
- Research on making voices natural (punctuation as pacing, small rate/pitch, spoken numbers, separate clips for pauses, SSML limits): `docs/VOICE.md`.
