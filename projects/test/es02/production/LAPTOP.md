# es02 on the laptop (Windows PowerShell, Blender 5.3, Eevee). Everything is generated there: voices, pictures, clips, final video.
Paste into the laptop Claude Code session (the one with Blender control):

> Read `docs/PRODUCTION_GUIDE.md`, `docs/VOICE.md`, `docs/PREFERENCES.md`, `projects/es02/production/LAPTOP.md`. Pull `main`. Run the steps in order, one at a time, report each result, and fix what breaks. Do not reuse old pictures or old voices.

## 0. One-off
`git pull` then `py -m pip install edge-tts` (once). Plug in the laptop, sleep off, one Blender at a time (the MX330 crashes on parallel renders).

## 1. Settle the voice (2 minutes)
```powershell
powershell -ExecutionPolicy Bypass -File projects\es02\voices-audition.ps1
```
Listen to the six files in `Downloads\es02-audition`, tell Claude the winner. It goes in `docs/PREFERENCES.md` and the script's `voice:` line. The script defaults to `en-GB-RyanNeural` (the narrator you chose on 16 Nov) until you decide.

## 2. Run (each step re-runnable; use `-Voice <name>` on step voices to override)
```powershell
.\projects\es02\production\laptop-run.ps1 -Step voices -Voice en-GB-RyanNeural
.\projects\es02\production\laptop-run.ps1 -Step timing
.\projects\es02\production\laptop-run.ps1 -Step stills
.\projects\es02\production\laptop-run.ps1 -Step draft -Only 01,04
.\projects\es02\production\laptop-run.ps1 -Step final
.\projects\es02\production\laptop-run.ps1 -Step assemble
.\projects\es02\production\laptop-run.ps1 -Step check
```
`-Step all` runs voices, timing, stills, final, assemble, check in order. Voices must precede timing (clip lengths depend on the voice) and timing must precede clips.

## 3. What changed in this version
- Narration rewritten to be spoken: contractions and a direct question, spoken numbers ("nineteen fifty-eight", "thirty-one thousand, five hundred dollars"), commas where a narrator breathes, short and long sentences mixed. Facts unchanged (research.md).
- New `[say rate:-6% pitch:-3Hz]` line before a shot's narration adjusts only that shot's voicing (opening, reveal and last line are slower). `essay plan` writes both `termux.sh` and the Windows `voices.ps1`.
- Voice rules and sources: `docs/VOICE.md`.

## 4. Checks after assembling
Contact sheet at phone size, no `SYNC:` lines, loudness about -16 LUFS, first 3 seconds, the 90 s Reel limit (currently ~59 s of narration plus holds). Listen once and report any word that sounds wrong; fix it by respelling in the script (e.g. "McDonald's") and re-running that line.
