# traj: The Trajectory engine

Run from the repo root: `bash trajectory <command>` (Node only, no installs). Plan: `docs/TRAJECTORY_ENGINE.md`.

| Command | What it does |
|---|---|
| `new [id] --type=long\|short\|teaser` | script template + state |
| `status [id]`, `next <id>` | where each video stands, what is next |
| `check script <id>` | parse + lint (FAIL blocks); `check research <id>`; `check audio <id>` (needs voices, ffprobe) |
| `research init <id> [--long]` | research.json template (sources, facts, quotes, numbers) |
| `ledger add\|due\|resolve\|report` | prediction ledger |
| `package <id>` | titles, description, chapters, captions for 9 platforms, checklist |
| `review audio <id>` / `review check <id>` | review.html (must-listen lines, spot-check, 1.25x pass) and the gate |
| `finalize <id>` | validates claims, quotes, numbers, sources, credits; writes `sources/<id>.json` |
| `links <id> youtube=URL ...` | add live links, rebuild the source wall |
| `correct <id> <claim> <note>` | public correction |
| `site [backfill es01 ...]` | build `site/dist` (static source wall) |
| `topic score <json>` / `topic scan` | score a story; scan HN (optional) |
| `podcast <id> [mix.wav cover.jpg]` | notes, and MP3 with chapters (laptop, ffmpeg) |

Tests: `node --test traj/test/run.test.cjs`. Heavy work (voices, renders, ffmpeg) runs on the laptop.
