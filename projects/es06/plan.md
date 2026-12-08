# es06: She Walked Out Dressed as Her Daughter (handoff for the next session)

## Deadline
The escape was Sunday 6 Dec, about 14:30 SAST. The owner's 48-hour limit for that is **today, Tuesday 8 Dec, mid-afternoon**; a development (arrest, new detail) buys more time. Ship fast: a good video today beats a better one tomorrow.

## Done
- Story chosen and checked (`research.md`), per `docs/STORIES.md`.
- Draft script with picture cues and a planned orchestra score (`script.md`, `score.md`); `check` shows no SYNC, SPEECH or MUSIC lines.
- Voices follow the owner's choice: Brian narrates (+15%), Emma asks the questions (+34%) (`docs/PREFERENCES.md`).

## To do, in order
1. **Re-check the story** (`node essay/tools/news.cjs 12 "prison swap daughter"`). If she has been caught, rewrite "The hunt" and the card.
2. **Ask the owner to approve the script.**
3. **Voices: done** (10 lines in `projects/es06/voice/`, made 8 Dec). If the script changes, delete the changed lines' mp3 files and run `voices.ps1` again.
4. **Pictures** (`prompts.md`, 9:16, `img/NN.png` with letters for cues). Two routes:
   - **Fast (recommended for today):** our own flat or soft-lit illustrations, as in `projects/es04/illustrations/make.cjs`. Works in a cloud session.
   - **Realistic Blender** (`docs/PRODUCTION_GUIDE.md`): needs design briefs (`docs/DESIGN.md`) for corridor, visiting room, exit, street and control room, then hours of rendering on the owner's laptop. Probably too slow for the deadline.
5. `bash orchestra/fetch.sh` once on a new machine, then `node essay/essay.cjs render es06 --vertical-only`.
6. Check frames at phone size, loudness (-16 LUFS), then `node essay/essay.cjs kit es06`.

## Care
- Never name or show the daughter; no real faces; the mother is not named.
- Say only what `research.md` supports; spokesperson and union lines are their words.
- Tone: astonishment at the how, never admiration for the escape. The conviction is for killing a person.
- First comment: sources, and the time the facts were checked.

## Open question for the owner
The series brand is "Kuina's Neighbourhood" (`docs/SERIES.md`), with an AI host in es04 and es05. This draft has no host, to save time. Add her if wanted.

## Update 8 Dec (owner)
All videos use Blender like es02. The illustrations in `img/` (made by `illustrations/make.cjs`) are a placeholder only. Rebuild every set from `production/PLAN.md` section 3 in Blender (hero shots 01, 04, 06c, 08, 10, 11 first), animated on twos per `docs/PRODUCTION_GUIDE.md`, on the owner's laptop. `animate.py`, `stills.py` and the batch files are hard-wired to es02: give them a project argument first.

## Blender build (8 Dec 2026)
All 30 scenes written (`blender/stills/`), design briefs in `essay/blender/sets/es06_*.design.md`, scripts are project-aware. Run it on the laptop: `projects/es06/blender/README.md`. The illustrations in `img/*.png` stay as placeholders until the Blender pictures exist.
