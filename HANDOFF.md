# HANDOFF: PhotoGen (read this first in a new session)

Updated 2026-11-29. Then read `CLAUDE.md` (rules and workflow) and `PLAN.md` (design; section 15 is the current engine plan).

## What this is
Local, offline, photorealistic image and video generator with a saved Character Library (face recognition), reference images (pose, location, outfit), a spec-review-then-confirm gate before any render, a web UI and a CLI. Built for a CPU-only laptop (Ryzen 3 3250U, 5.7 GB RAM, Vega 3 iGPU, no GPU). Stdlib server, vanilla JS UI, no build step.

## State
- Works end to end on the **demo engine** (placeholder images): `./photogen serve`. 24 tests pass, 1 skipped (MP4, because ffmpeg was broken on the laptop): `python3 -m pytest tests -q -p no:cacheprovider`.
- **Never run on real models:** `src/photogen/engines/sdcpp.py` (FLUX.2 klein / Z-Image via `sd-cli`), the Wan video modes, MP4 output, Real-ESRGAN, `./photogen bench`. Expect small fixes on first run (sd-cli flag names, progress regex, output paths). `./photogen doctor` is the first diagnostic.
- Engine auto priority: `sdcpp` > `sd15_cpu` > `mock`.
- Local data dirs (`models/`, `library/`, `inbox/`, `outputs/`, `.jobs/`, `settings.json`) are git-ignored and were removed for the copy. The app recreates them on start.

## Next steps
1. **Try the v_me bridge on real renders** once the engines work (see "v_me and videos"); then add a UI for it and real avatar-pose tracking.
2. On the laptop, in a normal terminal: `sudo pacman -Syu` (fixes ffmpeg: libjxl 0.12 vs 0.13), `bash install-deps.sh`, `./photogen models install --group klein`, `--group tools`, `./photogen doctor`, `./photogen bench`. Then debug the first real render.
3. Optional model groups: `--group zimage` (6.5 GB), `--group video` (about 10 GB). `PHOTOGEN_MODELS=/path` moves models to another disk.
4. Added: exact-place compositing, depth parallax (API only, no UI button yet), RIFE smoothing. All unrun on real models.

## v_me and videos (built 2026-11-29, `src/photogen/vme.py`, tests in `tests/test_vme.py`)
- **`v_me`** (local: `/run/media/gee/STUFF/Code/v_me`; origin `https://github.com/gdongorere/v_me.git`): Angular + three.js app with a VRM avatar and a walkable apartment. It acts scripted `*.vme.json` performances. The local copy has no `performer:render` script; the renderer is documented in the videos repo (`docs/v_me/PERFORMER_MODE.md`, `AI_SCRIPT_AUTHORING_GUIDE.md`) and is not run from here.
- **`videos`** (cloned at `photogen/code/videos` on the laptop; its docs say owner `gee-highness`, v_me's remote says `gdongorere`: check which is right). Start at its `CLAUDE.md`, `INDEX.md`, `docs/HANDOFF.md`.
- **All three links exist** (each is a `photogen vme ...` command):
  1. `vme refs room|pose <images>`: registers v_me stills as references named `v_me:room:<room>` / `v_me:pose:<gesture>`. Name the file after the room (`kitchen.png`) or gesture (`wave.png`).
  2. `vme storyboard <script.vme.json> [--character slug] [--max-shots N]`: reads the script with v_me's cursor timing, makes one draft spec per beat (framing, room, lighting, expression, gesture, spoken line, camera move) in `specs/`, attaches matching room/pose refs, and prints the v_me command that would render reference stills. **It renders nothing.** Check and confirm each spec as usual. Then `vme assemble specs/<name>.storyboard.json` joins the newest picture of each shot into one video with v_me's camera moves and crossfades (MP4 with ffmpeg, else animated WebP).
  3. `vme export <images> --videos <repo> --project <id>`: copies pictures into `projects/<id>/img/` as clean JPEGs (no prompt or names embedded) and appends an "AI-generated pictures" section to `image-credits.md`. It **refuses pictures that contain saved people** unless `--include-people`. It never runs git.
- **Not done:** no UI for any of this yet (CLI and Claude Code only); `say` length is estimated from word count (v_me measures real audio); motion between keyframes is camera moves and crossfades, not true per-frame avatar pose tracking (that needs v_me's renderer plus Wan/ControlNet, untested); v_me audio is not mixed in.
- **Confidentiality:** the videos repo is public. The channel host's look, photos and notes are private (`hosts/kuina/` in the private v_me repo). Never put them or a description of her appearance in anything committed.

## Rules to keep
- Never start a render the user has not approved; the server requires `confirmed:true` and a matching `spec_hash`.
- Install system packages with pacman first, then AUR via `yay`. No curl-pipe-sh. `sudo`/`yay` need the user's terminal.
- Only generate images of real people who consented; no sexual or degrading imagery of real people; nothing sexualising minors.
- Notes for the project owner: the project drive is NTFS (no symlinks; launch with `bash photogen`).

## Moving this folder into a git repo
- Copy everything **except `code/`**: it holds a nested clone of `videos` (about 117 MB, with its own `.git`). `code/` is listed in `.gitignore`, but plain `cp -r` does not honour that. Use `rsync -a --exclude code/ photogen/ <repo>/photogen/`.
- If the user wants this inside the `videos` repo, put it in its own folder (for example `tools/photogen/`) and add a line for it to that repo's `INDEX.md`.

## Added 2026-11-29 (demo-engine tested only)
- `photogen selftest` (checks every feature, real-model checks skip cleanly). Run it first on the real machine.
- Consent is now enforced: each person needs a consent record (People modal) before any render; export to the public videos repo needs publish consent (`--include-people` no longer overrides).
- Likeness auto-retry defaults to 2 for single finals with a saved person; all attempts show in the Queue. RAM guard blocks jobs that would swap. Queue persists in `.jobs/<id>/job.json`; a job running at shutdown becomes Interrupted and waits for Resume.
- Roadmap: `docs/ROADMAP.md`. CI: `.github/workflows/ci.yml`. Arch packages: `.github/workflows/arch-packages.yml`.
