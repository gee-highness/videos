# CLAUDE.md: PhotoGen

Local, offline, photorealistic character image generator. **Read `PLAN.md` first.** It is the source of truth for architecture, phases and acceptance criteria. Update its **Status** line and phase checkboxes as work progresses.

## Machine constraints (don't forget)
- Ryzen 3 3250U (2C/4T), **5.7 GB RAM** (~2 GB free normally), 11 GB swap, Vega 3 iGPU (unused). CPU-only inference.
- Project drive is **NTFS (fuseblk)** with ~15 GB free, so avoid symlinks and keep models within the ~9 GB budget. Root `/` has ~18 GB free.
- Python 3.14 (system). Arch Linux.

## User preferences
- **Install with pacman first**, then AUR via `yay`. A `--system-site-packages` venv only for packages that are in neither, and record it in `docs/INSTALL_LOG.md`. Don't use curl-pipe-sh installers (uv etc.).
- `sudo pacman` / `yay` commands need the user. Give them the exact command to run with the `!` prefix, then continue.
- Wants the **best possible UI/UX** and **full control before generating**. Never start a render they haven't explicitly approved.
- Photorealism over everything else. Slow is acceptable.
- Chose: SD 1.5 realistic stack now, designed to swap to SDXL/Flux on a GPU later. Both web app and Claude Code workflow.

## Generation workflow when the user asks for an image via Claude Code
1. **Identify people.** New photos go to `inbox/`. Run `photogen library match inbox/*`. For any face that's uncertain (0.35–0.55), unknown, or conflicting, **ask the user** who it is, showing crops (SendUserFile when remote). Never assign silently.
2. **Clarify.** Ask until every one of these is known or explicitly defaulted: which character(s); which reference is pose / location / outfit; location mode (inspiration vs exact place); framing (headshot / medium / full body); outfit; expression; lighting/time of day; aspect ratio and size; how many images. Batch the questions (AskUserQuestion, at most 4 per round). Don't ask about things the user already stated.
3. **Write the spec** to `specs/<id>.json` (schema in PLAN.md §6.3). Run `photogen check specs/<id>.json`. Every blocking question must be resolved with the user. Don't guess.
4. **Confirm.** Show a plain-English summary, the assembled prompt, and the time estimate. Wait for an explicit "go"/"yes".
5. **Draft first** (`photogen draft`) unless the user said to skip it. Send the draft and ask whether to proceed to the final.
6. **Final** (`photogen render`). Run it in the background, since it takes a long time. Send the result when it's done.
7. If the result is wrong, ask what's off and adjust the spec. Reuse the seed when only small changes are wanted.

## Engineering rules
- Peak RAM ≤ 3.5 GB: staged model loading, free after each stage (`del`, `gc.collect()`). Only one worker process.
- Runtime is offline (`HF_HUB_OFFLINE=1`). Only `photogen models install` touches the network.
- The web UI and CLI share `photogen.core`, so put logic in core, not in routes.
- The server must refuse render jobs without `confirmed: true` and a valid `spec_hash`.
- Embed the full spec in PNG metadata and in a sidecar JSON for every output.
- Frontend: Preact + htm vendored in `web/vendor/`, no npm build step.
- Tests: unit-test the spec checker, prompt assembler and face matching (pure logic). Smoke-test the pipeline at tiny size.

## Handoff
Read `HANDOFF.md` first in a new session; it has the current state and next steps.

## v_me / videos bridge
`photogen vme storyboard|refs|assemble|export` (see HANDOFF.md). Storyboards only write draft specs: every render still needs the user's confirmation. Exports to the public videos repo exclude saved people unless the user says all consented.

## Every video: picture-word sync and crew-grade 3D (hard rule)
Read `docs/SYNC.md` before scripting any video. What is on screen must match the words being spoken, in order (`[cue "words"]` pictures; `essay check` must show no `SYNC:` lines). Any keyword with no picture means building one in Blender (`essay/blender/kit.py`, cinema camera, physical sky, PBR materials, eased moves) and adding it to the library, never skipping it or using a generic picture. Applies to every video type.

## Where work runs (owner rule, 9 Dec 2026)
**Everything that generates or renders runs on the owner's laptop session** (voices, music, frames, video, thumbnails, tests that need samples or Eevee). The cloud session is for planning, research and small text files only; never push or pull big media through git or the cloud, to save the owner's data. Plans written in the cloud (`docs/LONGFORM.md`, `docs/TRAJECTORY_ENGINE.md`, `docs/MUSIC_PLAN.md`) are build briefs for the laptop session.

## Finding stories (read `docs/STORIES.md`)
News videos go out within 24 hours of the event (48 at the latest), picked for how far they can spread: pull live headlines with `node essay/tools/news.cjs`, score them as the doc says, offer one pick with backups, and re-check the facts just before posting.

## Every video is scored by the orchestra, composed in advance (hard rule)
Plan the music with the script, not after it. Front matter `music:` is an orchestra mood (never `pad`); the first shot and every `# Chapter` open with `[music mood | what it should do]`, plus a cue at every other change of feeling and `[sfx]` hits on the reveals. `node essay/essay.cjs check <id>` writes the whole composition to `projects/<id>/score.md` (times, mood, bars, intention, hits) and must show no `MUSIC:` lines; read the sheet before rendering. A render stops if the orchestra samples are missing (`bash orchestra/fetch.sh`); never ship the synth fallback. Claude cannot hear: measure loudness and ask the user to judge the sound.

## Every environment is designed first (hard rule)
Before building any set, complete its design brief as the matching specialist (architect, interior designer, city planner, vehicle designer, landscape architect): real research, plan and elevations in real dimensions, materials, 25+ props, lighting and camera plans. `docs/DESIGN.md`; `essay/blender/render.py` refuses a set without a finished brief. Use free CC0 assets (`essay/blender/assets.py`) before building anything by hand. Important assets that cannot be found are specified in `assets/blender-requests/` (spec .md + checkable .json) for the user to build via Claude Code + Blender MCP on their laptop; delivered files land in `assets/blender/<name>/` and must pass `essay/blender/check_asset.py`.

## Blender renders: Eevee, maximum realism (hard rule, all future videos)
**Every video's pictures are Blender, like the Warren Buffett video (es02). No exceptions (owner, 8 Dec 2026): never make flat illustrations or generated stills as the picture source, not even for a deadline. Plan the time for Blender (design briefs, then stills, then animation) at the start; if a deadline is too tight, tell the owner and ask, don't switch style. Existing illustration videos (es03 to es06 drafts) are to be redone in Blender.**

**Long videos (owner, 9 Dec 2026): hybrid.** The weekly 10-20 minute videos (`docs/LONGFORM.md`) use Blender hero scenes and data scenes plus credited licensed footage, screenshots, documents and cards. Never AI-generated stills or flat illustrations. ~~Shorts stay all-Blender.~~ Superseded (owner, 9 Dec 2026, later): shorts get the same treatment as long videos (next paragraph).

Every Blender render uses **Eevee** (`--engine eevee`, default; never Cycles unless the user asks). Realism is the target: real-world dimensions and bevelled edges, PBR materials with roughness variation and bump, HDRI or physical sky lighting, ray-traced reflections and fast GI, soft shadows, thin volumetrics, depth of field, motion blur, AgX filmic grade, grain, subtle imperfection (dust, wear, asymmetry). Follow `docs/DESIGN.md` and `essay/blender/kit.py::configure_eevee`.

**Animated videos:** follow `docs/PRODUCTION_GUIDE.md` (read it first for any new video). Its render-time-saving default replaces "native 24 fps, 1080x1920, motion blur": 12.5 drawings a second ("on twos"), rendered at 720x1280 and upscaled, no motion blur. The owner approved this style on 8 Dec 2026 from a rendered sample.

## Commands (once built)
```
./photogen serve                 # web app on localhost:7860
./photogen library match <imgs>  # recognize/assign faces
./photogen library list
./photogen check <spec.json>     # ambiguity checker
./photogen draft <spec.json>     # fast LCM preview
./photogen render <spec.json>    # final
./photogen models install --phase N
```

## Responsible use
Only generate images of real people who consented. Refuse sexual or degrading imagery of real identifiable people without consent, and anything sexualizing minors.

## Current state (2026-11-28, second pass)
- **Built and tested on the demo engine** (placeholder images): `./photogen serve`. 24 tests pass (`python3 -m pytest tests -q -p no:cacheprovider`), 1 skipped (MP4 end-to-end, because ffmpeg is broken here).
- **Read PLAN.md §15.** Main engine is now `sdcpp` (FLUX.2 klein takes the saved faces/pose/location as reference images; Z-Image-Turbo for text-only realism; Wan for video). The diffusers SD1.5 engine (`sd15_cpu`) is the lighter fallback.
- **Nothing real is installed.** User must run, in a normal terminal (sudo/yay need a TTY): `sudo pacman -Syu` (fixes the broken ffmpeg: libjxl 0.12 vs 0.13), `bash install-deps.sh`, `./photogen models install --group klein`, `./photogen models install --group tools`, `./photogen doctor`, `./photogen bench`.
- **Never run yet:** `engines/sdcpp.py`, Wan modes, MP4 path, real-ESRGAN, `bench`. Expect small fixes on first run (sd-cli flags, progress regex `N/M - x s/it`, output path). `doctor` lists any `sd-cli` flag that is not in `--help`.
- Server/CLI stdlib-only; UI vanilla JS (`web/app.js` shell + Create, `web/views.js` People/Queue/Gallery/Video/Settings). Video falls back to animated WebP when ffmpeg is unusable.
- Test the UI headlessly with Chromium (`/usr/bin/chromium`, driver pattern: CDP over WebSocket from Node) against a throwaway data dir: `PHOTOGEN_ROOT=<tmp> PYTHONPATH=src python3 -m photogen serve --no-browser --port 7861`.
- Gotchas: NTFS project drive (no symlinks; `bash photogen`). `config.WEB` always points at the project's `web/`. Never `pkill -f`/`pgrep -f` a pattern that appears in your own command (kills the shell); use `ss -ltnp`. `PHOTOGEN_MODELS` moves models to another disk.
- Added (untested on real models): exact-place compositing (`placement.py`), depth parallax mode (`parallax.py`), RIFE smoothing (needs `rife-ncnn-vulkan` on PATH, else ffmpeg minterpolate). Not built: parallax UI button, depth model download.

- 2026-11-29: see HANDOFF.md 'Added 2026-11-29' (selftest, consent gate, RAM guard, persistent queue). 36 tests.

**UI/UX (standing rule from the user):** every video has the best UI and UX it can: captions and stickers big enough to read on a phone, inside safe areas, never overlapping faces or key content; clear hierarchy and consistent layout between shots; strong contrast; pacing a first-time viewer can follow; and the 9:16 version designed for the phone, not just cropped. Check every shot of both formats at phone size (frames) before sending, and fix what looks cramped, small or cluttered.

**Reel limit and edit (standing rule from the user):** every upload is a Reel with a hard limit of 90 seconds (set `limit:` in the script front matter; confirm the platform cap with the user). Plan the time before writing: if the story needs more, split it into two uploads with `[part 2]` (part 1 ends on a cliffhanger end card) or cut the least relevant material (mark it `[low]`; the renderer drops `[low]` shots when a part runs over). `node essay/essay.cjs check <id>` reports each part's length. Edits must follow what is said and shown: a new picture on the key word (`[cut word img]`, 1.5 to 3 s per picture), a tag, source chip or card where it helps (`[tag]`, `[src]`, `[card]`), a whoosh on every cut, bold word-by-word captions (style `pop`), and a host who varies (tight, point, present, nod). Never ship a static grey sequence. After every render run `node essay/essay.cjs kit <id>` for the captions, pinned comment, hashtags and cover frame.

**Media (standing rule from the user):** for every video, get as much relevant, licensed media as possible (images and short video) with `essay/media-kit.cjs` (guide `docs/MEDIA.md`): write a media brief, give the user the Termux download block, ingest the zip, look at the contact sheets, then use the best material as word-timed cuts and credited cutaways. Always credit; keep borrowed footage short.

**Channel brand:** The Trajectory (decided 9 Dec 2026, `docs/LONGFORM.md`); shorts under the same name unless the owner says otherwise. The old show name and host were dropped on 8 Dec 2026: use neither. The host is the owner's own character: never describe or commit the avatar file or its look (private, `v_me/hosts/me`).

**Loft only (owner, 9 Dec 2026):** every video is shot inside the studio loft and nowhere else. No shot is ever outside the loft: no street, no exterior, no doorstep, no other room, no empty table or hallway set. Every camera sits inside the loft; objects, maps, money, icons and cards appear on its desks, walls, screens and floor, and the window shows only a soft city view behind. Each topic is shown with the loft's own zones (story wall, news desk, lounge, research desk, window) and with props, cards and screens placed in the loft. The exterior (`lib/exterior.py`) stays only as the view through the window. Existing es07 street and reused wall shots are to be redone inside the loft. 

**Host-led videos and the studio (owner, 9 Dec 2026):** the host presents from the studio loft (`essay/blender/lib/hq.py`, brief `essay/blender/sets/studio_hq.design.md`: story wall, news desk, lounge, research desk, window) (loft only, see the rule above). Use `lib/studio.py` (`Performer`: lip sync, pointing, sitting, waving, lifelike idle) and `lib/stage.py` helpers; words trigger things inside one held picture with `[beat "words"]` (`production/beats.json`). Pictures stay at least 2 s (`min_picture`). Example: `projects/es07/blender/stills/shots.py`.

**Render speed (hard rule for every render):** `animate.py` calls `lib/optimize.py` (static batching, level of detail, texture budget, cheaper effects, 8 samples). Never run two Blender renders at once; watch `nvidia-smi`. Long videos (`format: long`) render 16:9 (1280x720, finished 1920x1080) automatically.

**Music (owner, 9 Dec 2026):** 21 moods plus aliases and levels: `[music fear 0.8 | why]`, `docs/MUSIC_PLAN.md`; auditions with `node orchestra/audition.cjs`. The owner judges the sound; the 11 new moods wait for that listening.

**Shorts = long-video treatment (owner, 9 Dec 2026):** every short follows the same recipe as the weekly long video: the host on screen in the loft for 20 to 50% of the running time (prepared, researched), the rest credited real images, screenshots and short clips of the topic being discussed plus motion graphics and loft 3D, generated natural voices, orchestra score, source chips. Shorts that are news keep the 24 to 48 hour rule and the 90 s limit. es07 (already rendered all-Blender) is the last one in the old style.

**B-roll creativity and the reusable library (owner, 9 Dec 2026, late):** every video's B-roll follows `docs/BROLL_STYLE.md` (the owner's reference: a new picture every 2 to 4 s, each matched to its phrase as literal object, mood or detail; date, place and name chips on the words; screens inside pictures; shallow focus; no real faces). Every clip and approved image we use is saved for reuse in `assets/stock/` (`essay/stock.cjs get|search|add|harvest|seed`, index.json with credit and licence, media git-ignored); **source order: topic-specific real media first** (Nvidia story = Nvidia-related images and clips, accurate to what is being said), then library clips of the exact subject, and **generic stock only as a fallback**; whenever a fallback is used (say, an airplane), save it to the library for later videos (`docs/BROLL_STYLE.md`, "Source order"); never let a collected clip stay only inside one project (`media-kit.cjs ingest` harvests automatically).

**Shorts topic split (owner, 9 Dec 2026, late):** of the weekly shorts about half are "tied" to the stories in the coming Sunday long video and about half are free-pick engaging news; the split slides with how much material exists (e.g. 5 tied if the week is rich, 1 tied if thin; the Thursday teaser is always tied). Set the week's split in `projects/<id>/news-log.md` ("Shorts plan"); `docs/LONGFORM.md` section 18.

**Weekly long video (owner, 9 Dec 2026):** a podcast-style news round-up of the whole week, every topic area, host on screen in the loft looking fully prepared for 20 to 50% of the running time (the rest is credited real images, screenshots and short clips of the topic, plus motion graphics and loft 3D), generated natural voices, Emma only as an off-camera second voice (`docs/LONGFORM.md` section 17, `projects/lv01/news-log.md`).

**Private studio app:** `D:\Code\v_me_studio` (no git remote, never push) drives all of this: script, voices, drafts, render queue with an Approve click, MCP `vme-studio`. Notes in its `STUDIO.md`; to-do list in `D:\Code\TODO.md`.

## Preferences
Voices and the video form the user likes: `docs/PREFERENCES.md` (read first; update when they state a new preference).

**Natural-sounding scripts (standing rule from the user):** every script must sound like a person talking once the voice is made. Follow the checklist in `docs/VOICE.md`, use `[say ...]` for per-shot delivery, and run `node essay/essay.cjs check <id>` until it shows no `SPEECH:` lines before voices are made. **The main host must also carry the owner's own way of talking** (plain, run-on-then-blunt, "I want", "so", "kind of"; about 150 words per minute): see the memory note `videos-host-speech-style`; Evie keeps her own style.

**Media is never committed (owner, 8 Dec 2026):** pictures, frames, clips, voices, finished videos, 3D files and downloaded assets stay on the laptop (see `.gitignore`; downloaded assets live in `~/.cache/videos-assets`). Commit code and text only.

**Enforcement (owner asked, 9 Dec 2026):** `node essay/essay.cjs check <id>` and `bash trajectory check script <id>` now report `LOFT:` (a shot outside the loft or not naming where in it), `HOST:` (host share outside 20 to 50%) and `BROLL:` (screenshot or clip without a credit, a clip outside 3 to 8 s, AI-made or illustration pictures) through `essay/treatment.cjs`; front matter `treatment: legacy` skips them (es07). `animate-all.ps1 final` refuses to run unless the studio's Approve click (or `RENDER_APPROVED=1` after the owner's yes in chat) is present.

**Full context (owner, 9 Dec 2026):** long videos never tell a story as a bare headline: each segment gives the background going back as far as needed, explains key terms, then this week's news, how it connects to the other stories, and where it is heading (`docs/LONGFORM.md` section 17). Shorts carry as much background as the 90 s allow, and say what the long video covers.

**Project folder names (owner, 9 Dec 2026):** `projects/s-YY-MM-DD` for shorts and `projects/l-YY-MM-DD` for long videos, dated by the day the video is published. Today's: `s-26-12-09` (UK under-16 social media ban, was es07), `s-26-12-10` (Thursday teaser, was lv01-teaser), `l-26-12-13` (Sunday long video, was lv01). Undated older work (es00 to es06, es08, es09, lab01-styles) lives in `projects/test/`; the engines, `traj` and the studio find a project by id in either place. Docs and notes still use the old nicknames es07, lv01 and lv01-teaser for these three.

**Data-driven videos and AI packs (owner, 9 Dec 2026):** new projects describe their pictures in `projects/<id>/plan.json` (shot scenes by loft zone, cards, photo wishlist) instead of hand-written Blender code: `essay/blender/lib/plan_scenes.py` builds the scenes, `lib/plan_cards.py` prints the cards, `essay/tools/commons.cjs` fetches credited photos. A whole video can come from any AI as one JSON pack written to `D:\Code\v_me_studio\docs\AI_GUIDE.md` and imported in V-Me Studio (or MCP `pack_import`); prefer this format when making new videos so the owner can edit everything in the studio. Hand-made `shots.py` projects keep working.
