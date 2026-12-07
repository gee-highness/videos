# HANDOFF: PhotoGen (read this first in a new session)

**Working on videos (animation, scripts, Blender)? Read `docs/PRODUCTION_GUIDE.md` instead.** The rest of this file is about PhotoGen.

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

## Audit and fixes 2026-11-30 (46 tests; `tests/test_fixes.py`)
- Root cause of "Real engine unavailable: missing torch...": the installed copy's `~/.local/share/photogen/settings.json` had `engine: sd15_cpu`. `get_engine` now falls back to auto when the saved engine is unknown or not ready (`engines.pinned_problem()` explains why; shown in Settings and as a warning in the spec check). `save_settings` rejects bad values (unknown engine, 0 threads...).
- Job worker thread no longer dies when an engine lookup fails; sd-cli is always terminated on any error; clearing the queue deletes job folders.
- sd.cpp engine: FIRST REAL RENDER WORKS (klein, 256x256, 2 steps, 487 s incl. load). `--params-backend disk` makes this sd-cli abort with "RAM weight capacity exceeded" when free RAM < model size; the engine now always passes `--params-backend cpu`. RAM guard refuses only under 1.0 GB free.
- `models.present()` ignores huggingface `.cache` bookkeeping, so an aborted download is no longer shown as installed; `find()` ignores it too.
- Face backend: the demo fallback is no longer cached forever (installing buffalo_l works without a restart); the reason InsightFace is off shows in Settings.
- Server: rejects foreign Host/Origin (DNS rebinding, cross-site POST), supports HTTP Range (video seeking), closes the connection after a 413.
- Still unverified on real models: sdcpp engine, Wan, MP4, Real-ESRGAN, bench. Installed copy in /usr/lib/photogen must be rebuilt: `cd packaging/arch && makepkg -df` then `sudo pacman -U photogen-*.pkg.tar.zst`.

## UI/UX audit 2026-11-30 (headless Chromium, 48 tests)
Drove every view (Create, People, Queue, Gallery, Settings, Video modal) at 1280px and 390px, light and dark, plus the main flows. No console errors, failed requests or sideways scrolling anywhere. Fixed:
- Exact-place box: choosing "Location (exact place)" from a question created no box, so nothing could be dragged. The server now creates a default box and you can also draw one by dragging on the board.
- Review screen showed the SD1.5 prompt ("RAW photo... 8k uhd") plus an "Avoid" list even for FLUX.2. It now shows the prompt the engine really sends (`SDCpp.preview_prompt`) and says FLUX ignores an avoid list.
- Failed or cancelled jobs now have "Edit & try again" (reopens the spec in Create).
- Keyboard: Enter/Space work on the drop zone and other role=button tiles; Esc closes the person picker.
- Accessible names added to every unlabelled field (`nameFields()` in app.js).
- Touch targets 40px on phones; the sticky action bar went from 157px to 89px tall on a phone.
- Settings: typing in a number field no longer re-renders the page and drops focus; empty field is ignored; bad values show the server's message; the performance row follows the active engine (tokens/step for sd.cpp, per-megapixel for SD1.5).
Driver scripts used for this are not in the repo (they lived in the session scratchpad).
- Second sweep ("similar issues"): with the real engine active, a plain person+pose+location job was blocked by the uncalibrated 4.7 GB peak estimate (now a warning; only really-not-enough RAM+swap blocks). Controls FLUX ignores (sampler, steps, CFG, avoid list, fast mode, identity lock, face cleanup, per-reference influence) are hidden when sd.cpp is the active engine. Run `photogen bench` to calibrate the estimates.

## Final verification 2026-11-30 (package photogen 0.1.0-2)
- Real renders verified on this machine: klein text-only (256x256, 2 steps, 487 s) and klein with a face + location reference (256x288 draft, 1225 s, correct photo, no errors). A real 512x768 final with 3 references has NOT been run; extrapolating from the two timings it may take over an hour with a browser open (swap thrash at ~230 MB free RAM). Close other apps, and run `photogen bench` to calibrate.
- Estimator defaults changed: model load 300 s fixed + 361 s per 1000 tokens per step (from those timings). An existing settings.json keeps its own value (`sdcpp_sec_per_ktok_step`).
- Known quirk: `draft_size` clamps both sides to >= 256, so tiny specs (< 342 px wide) draft with a distorted aspect. Irrelevant at normal sizes.
- Install: `sudo pacman -U packaging/arch/photogen-0.1.0-2-any.pkg.tar.zst`. The launcher sets PHOTOGEN_MODELS to the project's models folder.

## Realistic Vision model (added 2026-11-30, package 0.1.0-3)
- New model choice `realistic` = Realistic Vision V6 (SD 1.5) through `sd-cli` (`RECIPES["realistic"]`, `kind: sd15`): `-m checkpoint --vae`, negative prompt, sampler/steps/CFG from the spec, 12 steps for drafts. Chosen because FLUX.2 klein is not trained for nudity. Fictional adult characters only; the consent gate still applies.
- Install: `./photogen models install --group realistic` (checkpoint + VAE only, ~2.4 GB). The download was started in the session but the link ran at ~50-120 KB/s; it resumes if re-run. The file must be at `models/realistic_vision/Realistic_Vision_V6.0_NV_B1_fp16.safetensors`.
- NOT RUN ON REAL WEIGHTS yet. Risk: sd-cli must accept the diffusers-format VAE (`models/vae/diffusion_pytorch_model.safetensors`); if it refuses, switch the recipe to the original-format `vae-ft-mse-840000-ema-pruned.safetensors`. Run `photogen selftest` (new "Realistic Vision tiny render" check).
- No face reference: the look comes from the People description tags; likeness scoring and auto-retry are skipped for this model; pose/location/outfit photos are ignored (the checker warns).

## Same face on every model (2026-12-01)
- `swap.py`: after any final sd.cpp render (FLUX or Realistic Vision) with `post.identity_lock`, inswapper puts the person's real face (mean embedding of their best saved crops, re-measured with insightface, since stored library embeddings can come from the demo backend) onto the drawn face. Needs `./photogen models install --group identity` (inswapper_128.onnx, 0.55 GB, non-commercial); skips with a stage note when missing. Untested on real weights.
- `describe.py` + People "Describe from photos": age/gender (insightface genderage) and hair/skin colour (pixels) from the 8 clearest photos; only fills empty fields.
- Settings engine radios are disabled when the engine can't run (the old "Realistic Vision SD1.5 (CPU)" radio kept getting picked by mistake).
- Expressions: `Spec.expressions` (Create > Expressions chips) renders one image per expression with the same seed; count follows. The swap keeps the base render's expression, so expressions are set before the swap.
- `photogen library rescan [slug]` (People > Re-scan photos) re-detects faces in the ORIGINAL photos with insightface and rebuilds crop, quality, angle and fingerprint; backup in `<person>/.backup-before-rescan`. People saved under the demo backend had fixed centre-box fake faces (all 'front 100%'). Ran 2026-12-01 on amara/kuina/kunesha. Angle now comes from detector landmarks (`faces.angle_from_kps`).
- A failed face swap keeps the unswapped render instead of losing it.
- Realistic estimate recalibrated (`REALISTIC_SEC_PER_STEP_MP=160`, +90 s when the face swap will run). Measured: 512x640x25 = 47 min while swapping.
- UI smoke test (headless CDP, 2026-12-01): Create renders, 10 expression chips toggle, no script errors.
