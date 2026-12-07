# What the user likes (voices and video form). Read before scripting or voicing any video; update when they say so.
Public repo: never describe the host's appearance here (private look lives in `gee-highness/v_me`, `hosts/kuina/`). Mirror this file there if v_me keeps its own copy.

## Voices (Edge TTS, made by the user in Termux or PowerShell)
- Standing: natural over polished. 2026-12-07: Andrew (`en-US-AndrewMultilingualNeural`) sounded not natural enough for the Buffett video (es02); wants "a different voice that sounds more natural".
- Main narrator (woman): **Ava** `en-US-AvaMultilingualNeural` (the user's earlier choice, most natural Edge voice); British alternative `en-GB-SoniaNeural`.
- Male candidates under audition for es02 (`projects/es02/voices-audition.ps1`): Brian, Christopher, Ryan (GB), William (AU), plus Ava and Emma. Winner: **TBD, record it here**.
- Andrew sometimes returns empty files (the scripts retry). Slow the rate a few percent (`--rate=-4%`) for a calmer, more natural read.

## Video form with Kuina (the host)
- Show: **Kuina's Neighbourhood**, Reels for now (`docs/SERIES.md`): the story told fairly and sourced, then the street (cartoon cast on her TV) reacts. At most 90 s per part, 9:16.
- Style `pop` (word-timed cuts, big captions, fast pictures), not plain grey documentary; the host changes outfit/look per video, never static.
- Set: the v_me default apartment; skits play on the apartment TV.
- Fixed sign-off: "Dream big. Check your sources. See you in the next one."
- Facts sourced on screen; cartoon characters fictional; no jokes about victims.
- Documentary essays without the host (like es02 Buffett): Blender 3D, Eevee, maximum realism, picture-word sync (`docs/SYNC.md`, `docs/DESIGN.md`).
- Replies: Jarvis voice, short.
