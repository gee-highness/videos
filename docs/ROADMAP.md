# PhotoGen Roadmap: making it the best it can be

Companion to `PLAN.md` (§16 links here). Ordered by dependency: each phase unlocks the next.
**Status (2026-11-29):** steps 1–5 of "Order of work" are built and tested on the demo engine: selftest (R1.2/1.3), likeness retry on by default with candidates + worst-case time (R2.1, R3.5), consent gate (R6.1–6.3), approval card with worst-case time (R3.1), parallax mode + strength slider (R3.4, no live preview yet), draft/final fidelity test (R2.4), RAM guard (R4.1), persistent queue with Resume (R5.1), CI (R5.3). Everything needing the real machine (R1.1, R1.4, R1.5, R4.3, R4.4) and R2.2, R2.3, R3.2, R3.3, R4.2, R5.2, R5.4–5.6, R6.4–6.5 is still todo.

Status key: ☐ todo · ◐ partial · ☑ done. Size: S (<1 h) · M (half day) · L (1–2 days).
Rules from CLAUDE.md still apply: peak RAM ≤ 3.5 GB, offline runtime, logic in `photogen.core`, nothing renders without approval.

---

## R1. Prove it on real hardware (blocks everything)

Goal: every engine path has run once on the Ryzen 3250U and its result is recorded.

| # | Task | Files | Size |
|---|---|---|---|
| R1.1 | Install: `sudo pacman -Syu`, Arch packages from the `arch-packages` workflow artifact (`sudo pacman -U ./*.pkg.tar.zst`), `bash install-deps.sh`, models `--group klein`, `--group tools` | `docs/INSTALL_LOG.md` | S (user) |
| R1.2 | `photogen selftest`: one command, ordered checks, each **pass / fail / skipped (why)**, written to `jobs/selftest.json` and shown in Settings | `selftest.py` (new), `cli.py`, `web/views.js` | M |
| R1.3 | Selftest checks: sd-cli starts and every flag we use is in `--help` · klein 256×256 2-step render · zimage same · face detect + embed on a bundled test photo · likeness on the klein output · ffmpeg encode 10 frames · parallax 10 frames · pan_zoom · Real-ESRGAN 64 px · RIFE 3 frames · Wan i2v 9 frames at 256 px (opt-in, `--slow`) | `selftest.py` | M |
| R1.4 | Fix what breaks: sd-cli flag names, progress regex, output path, Wan output container | `engines/sdcpp.py`, `engines/video.py` | M |
| R1.5 | `photogen bench` writes real s/ktok/step into settings so estimates become accurate | `estimate.py`, `cli.py` | S |

**Accept:** `photogen selftest` is all pass or explained skips; estimates are within ±30% of the measured time on 3 renders.
**Tests:** selftest runs against the demo engine in CI with every real check reported as `skipped`.

---

## R2. Image quality

### R2.1 Likeness retry loop (M)
- In `jobs._render_images`: after each final image, `post.likeness()`. If any character < `likeness_min` and retries remain (`settings.likeness_retries`, default 2), re-render with `seed + 1000·k`; keep the best score.
- Every attempt is saved to the job as a "candidate"; the gallery shows the winner and lets you pick another.
- The confirmation summary states the worst-case time (`estimate × (1 + retries)`), so the user approves it up front.
- Drafts never retry (speed).
- **Accept:** on 5 test specs per character, ≥ 4 of 5 finals score ≥ 0.6 (PLAN Phase 2 criterion).
- **Tests:** a fake engine with scripted scores → retries stop at the first pass, the best is kept, the count is capped.

### R2.2 Face and hand detail pass (L)
- New post stage `detail_fix`: detect faces (InsightFace) and hands (MediaPipe-free: a bbox heuristic from the pose keypoints if present, else skip).
- Crop each with 30% margin → upscale the crop to 512 → img2img through sd.cpp klein at denoise 0.3 with the person's face as reference → paste back with a feathered mask (reuse `placement.feather_mask`).
- Toggle per spec: `output.fix_faces: bool` (default on for finals).
- **Accept:** blind A/B on 10 images, the user prefers the fixed one ≥ 7 times.

### R2.3 Upscale pipeline (M)
- Finals: Real-ESRGAN x4 → downscale to the target → optional tiled klein img2img at denoise 0.2 ("hires fix") when `output.upscale == "2x+detail"`.
- RAM guard: tile size from free RAM (R4.1).
- **Accept:** a 2× final shows no tile seams; peak RAM ≤ 3.5 GB.

### R2.4 Draft-to-final fidelity (S)
- Same seed, same references, same prompt; the draft differs only in size and steps. Assert this in code: `draft_spec = final_spec.with(size, steps)`; the spec hash covers both.
- Show "draft used seed N" on the draft card; the final button reuses it.
- **Tests:** draft and final commands differ only in `-W -H --steps`.

---

## R3. UI/UX (the user's stated priority)

| # | Task | Detail | Size |
|---|---|---|---|
| R3.1 | Approval card | One sticky panel before any render: plain-English summary, the exact prompt (editable → Advanced override), reference thumbnails with their roles, time estimate (incl. retries), RAM estimate, seed. The **Render** button is disabled until all blocking questions are answered; the server already enforces `confirmed` + `spec_hash` | M |
| R3.2 | Drag-to-place | On the location photo: drag a box, resize from the corners, a ghost silhouette scaled to the box, snap to the floor line. Writes `refs[i].box`. Keyboard: arrows move, Shift+arrows resize | M |
| R3.3 | Gallery compare + remix | Select 2 → side-by-side slider. "Remix" loads the spec into Create with the same seed and highlights what changed. "Vary" = same spec, new seed | M |
| R3.4 | Video tab | Mode chips: Camera move · **Parallax** · Animate (Wan) · From text. Parallax: strength slider + live 2-second preview (WebP, computed in a worker job) | S |
| R3.5 | Candidates strip | For R2.1: thumbnails of every attempt with its likeness score; click to promote | S |
| R3.6 | Progress that means something | Stage list with ETA from the bench numbers, a live TAESD/preview frame when sd.cpp emits one (`--preview` if the build supports it) | S |
| R3.7 | Accessibility + phone | Run the `design:accessibility-review` skill on each screen; fix contrast, focus order, 44 px targets. LAN toggle already exists, so check the phone layout at 375 px | M |

**Accept:** a headless Chromium click-through of add photos → place in location → approve → draft → final → compare → remix, with no console errors (extend the existing CDP driver).

---

## R4. Performance on this machine

| # | Task | Detail | Size |
|---|---|---|---|
| R4.1 | RAM guard | Before each stage: `MemAvailable` from `/proc/meminfo`. If the estimate exceeds the available memory plus a safe swap share, either downsize (offer 448 px / Q4 weights) or refuse with a clear message. Never start a job that will swap-thrash | M |
| R4.2 | Reference cache | Hash each prepared reference PNG (`face`, `pose`, …) → `cache/refs/<sha>.png`; reuse across renders. LRU, capped at 200 MB | S |
| R4.3 | Vulkan on the Vega 3 | Bench three runs: CPU only · Vulkan · Vulkan + `--offload-to-cpu`. Persist the fastest as `settings.sdcpp_backend`. Keep CPU as the automatic fallback if Vulkan errors | M |
| R4.4 | Quant + thread sweep | `photogen bench --sweep`: Q4_K / Q5_K / Q8 × threads 2/3/4; record time and likeness; recommend in Settings | M |
| R4.5 | One worker, strict | Already a single worker. Add a lockfile so a second `serve` or CLI render can't start a parallel model load | S |

**Accept:** the default settings after the sweep give the best time with likeness within 0.03 of the best; no OOM kill across a 10-job queue.

---

## R5. Reliability

| # | Task | Detail | Size |
|---|---|---|---|
| R5.1 | Persistent queue | Jobs to `jobs/queue.jsonl` (spec, hash, state). On start: queued jobs reload as queued; a "running" one becomes "interrupted, resume?", never auto-restarted (approval rule) | M |
| R5.2 | Crash isolation | sd-cli is already a subprocess. Also run the Python post stages in a child process with a RAM rlimit so an OOM kills the child, not the server | M |
| R5.3 | CI | GitHub Actions on push: pytest, the demo-engine end-to-end, the headless UI test, `selftest` (demo). Arch container so the paths match the user's machine | S |
| R5.4 | PKGBUILD for PhotoGen itself | `packaging/arch/PKGBUILD`: installs `src/photogen`, `web/` and a `photogen` launcher to `/usr/lib/photogen`. Data stays in `~/.local/share/photogen`, with `PHOTOGEN_ROOT` respected. The `arch-packages` workflow also builds it, so `pacman -U` installs the app | M |
| R5.5 | Desktop entry + systemd user unit | `photogen.desktop` opens the browser; optional `photogen.service` (user) for always-on serve | S |
| R5.6 | Logs | Rotating `logs/photogen.log`; every sd-cli command line and the last 200 lines on failure; "Copy diagnostics" button in Settings | S |

**Accept:** kill -9 the server mid-render → restart → the job shows as interrupted, nothing re-runs by itself; `pacman -U photogen-*.pkg.tar.zst` then `photogen serve` works from a clean user.

---

## R6. Safety in code

| # | Task | Detail | Size |
|---|---|---|---|
| R6.1 | Consent per person | `profile.consent: {given: bool, by: str, date, scope: ["private", "publish"]}`. Set in People with a clear checkbox and note | S |
| R6.2 | Render gate | `check.py` adds a **blocking** question when a character has no consent record. The server refuses the submit, as for the spec hash | S |
| R6.3 | Export gate | `vme export` includes a person only when `scope` contains `publish`. This replaces the `--include-people` honour flag | S |
| R6.4 | Content guard | The prompt assembler rejects sexual terms when any saved real person is in the spec; the checker explains why. Unit-tested word list + the spec schema blocks `override` from bypassing it | M |
| R6.5 | Provenance | Already: spec in PNG metadata + sidecar. Add a visible "AI-generated" XMP/IPTC field (`DigitalSourceType = trainedAlgorithmicMedia`) | S |

**Tests:** no consent → blocked; consent private → render OK, export excludes; an override containing banned terms → refused.

---

## Order of work

1. **R1.2–R1.3 selftest** (here, against the demo engine) → user runs R1.1 → **R1.4 fixes** from the real output.
2. **R2.1 likeness retry** + **R3.5 candidates** (small, biggest quality win).
3. **R6.1–R6.3 consent** (small, should exist before anyone shares outputs).
4. **R3.1 approval card**, **R3.4 parallax button**, **R2.4 draft fidelity**.
5. **R4.1 RAM guard**, **R5.1 persistent queue**, **R5.3 CI**.
6. **R4.3–R4.4 Vulkan and quant sweeps** (needs real hardware).
7. **R2.2 detail pass**, **R2.3 upscale**, **R3.2 drag-to-place**, **R3.3 compare/remix**.
8. **R5.4–R5.6 packaging**, **R3.7 accessibility**, **R6.4–R6.5**.

Steps 1–5 can be built and tested in a cloud session on the demo engine. Steps 6–7 need the user's machine (Remote Control folder, or the user runs the commands and sends the output).

## Definition of "best"
- A saved person is recognisable in ≥ 80% of finals without manual re-rolls.
- No surprise renders, no surprise waits: every job was approved with an honest estimate.
- No OOM kills or lost jobs on a 5.7 GB machine.
- One `pacman -U` installs it; one `photogen selftest` says whether it works.
