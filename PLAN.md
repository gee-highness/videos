# PhotoGen: Local Photorealistic Character Image Generator

**Status (2026-11-28):** App fully built and tested with the demo engine (24 tests + headless-browser click-through). The real engines (sd.cpp: FLUX.2 klein / Z-Image / Wan, and the older diffusers SD1.5 route) are written but never run: nothing is installed yet. Read §15 first: it supersedes the engine choices in §5/§6.6/§11. Gate: `sudo pacman -Syu`, `bash install-deps.sh`, `./photogen models install --group klein`, `./photogen bench`.
**Owner:** gee
**Goal:** Generate photorealistic images offline on this laptop. A saved character keeps their exact face, and the user can supply pose, location and outfit references. The app asks questions before rendering, so a long render is never spent on the wrong image.

---

## 1. Requirements (from the user, verbatim intent)

| # | Requirement | How this plan meets it |
|---|---|---|
| R1 | Runs locally, offline, no content filters, slow is OK | Open-weight models run on the CPU. No safety checker and no network calls at generation time |
| R2 | Photorealistic output | Realistic Vision (SD 1.5 photoreal fine-tune), a face-swap identity pass, then face restoration |
| R3 | Upload photos of several people (e.g. 3 women). It tells them apart by face | InsightFace embeddings plus a Character Library. Faces are matched automatically, and it asks when unsure |
| R4 | Saved characters are reused, and their face appears on every generation | Per-character embedding bank, IP-Adapter FaceID while generating, and an inswapper "identity lock" afterwards |
| R5 | References for location, pose and other things | ControlNet OpenPose for pose, location as loose inspiration (IP-Adapter) or as an exact place (inpaint into the photo) |
| R6 | Asks when it doesn't understand, full control before Generate | Ambiguity checker, a Spec Review screen, a fast low-res preview, and an explicit Generate button |
| R7 | Saves images | Gallery with the full spec embedded, so any image can be reopened, edited and re-rendered |
| R8 | Install with pacman | pacman first, then AUR via `yay`. A venv only for leftovers that are neither (see §4) |
| R9 | Best UI/UX everywhere | Dedicated local web app, polished design, live progress, keyboard-friendly (see §7) |
| R10 | Also works through Claude Code | `CLAUDE.md` workflow: Claude asks questions, writes the spec, confirms, runs the CLI |
| R11 | Can upgrade later | Engine backends are pluggable. The spec format doesn't depend on the engine (see §10) |

---

## 2. Hardware Reality Check

| Resource | Value | Consequence |
|---|---|---|
| CPU | Ryzen 3 3250U, 2C/4T, AVX2 | All inference runs on the CPU |
| GPU | Radeon Vega 3 (Raven2), iGPU | Not useful for diffusion: shares system RAM and is weaker than the CPU path |
| RAM | 5.7 GB total, ~2 GB free normally, 11 GB swap | **Binding constraint.** Models load in stages and are freed between stages. Close the browser while rendering |
| Disk (project, NTFS/fuseblk) | 15 GB free | Model budget ≤ 9 GB (see §5) |
| Disk (root `/`) | 18 GB free | System packages (torch ≈ 1.5 GB) go here |
| Python | 3.14.7 (system) | Use Arch-packaged libs. Check the AUR packages build on 3.14 |

**Expected speed (estimates, measured in Phase 0):**
- Preview, 384×576, LCM 6 steps: **~1–3 min**
- Final, 512×768, 25 steps + ControlNet + FaceID: **~12–30 min**
- Identity lock + face restore: **~10–40 s**
- Optional 1.5× hires/upscale pass: **+10–25 min**

---

## 3. Architecture

```
                ┌────────────────────────── Web UI (browser, localhost:7860) ──────────────────────────┐
                │ Library │ Compose │ Spec Review │ Preview │ Queue/Progress │ Gallery │ Settings       │
                └──────────────────────────────────────┬───────────────────────────────────────────────┘
                                                       │ HTTP + SSE
Claude Code ──► photogen CLI ──┐                       ▼
                               ├──────►  photogen.core (Python package, FastAPI server)
                               │          ├── library/   character store, face matching
                               │          ├── refs/      pose extraction, location handling
                               │          ├── spec/      GenerationSpec schema + ambiguity checker
                               │          ├── jobs/      queue, single worker process, cancel, progress
                               │          └── engines/   Engine interface
                               │                ├── sd15_cpu   (Phase 1, default)
                               │                └── sdxl_* / flux_* (future, GPU)
                               └──────►  same core, no server needed
```

**Key design rules**
1. **One spec, two front-ends.** The web UI and Claude Code both produce the same `GenerationSpec` JSON, which then goes to the same job runner.
2. **Single worker process.** Only one heavy model set is in RAM at a time. Jobs queue up.
3. **Staged loading.** Each stage loads its model, runs, frees it and calls `gc.collect()`. The stages are face analysis → CLIP image encoder → text encoder → UNet + ControlNet → VAE → swapper → restorer. Peak RAM target: **≤ 3.5 GB**.
4. **Nothing runs without explicit confirmation.** The server rejects a render job unless the spec has `confirmed: true` and a matching `spec_hash`.
5. **Fully offline at runtime.** `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`. Models are only downloaded by `photogen models install`.

---

## 4. Installation Strategy (pacman-first)

### 4.1 pacman (official repos, all verified available on 2026-11-28)
```bash
sudo pacman -S --needed \
  python-pytorch python-torchvision python-safetensors python-numpy python-scipy \
  python-pillow python-opencv python-scikit-image python-tqdm python-requests \
  python-huggingface-hub python-onnx python-onnxruntime-cpu \
  python-fastapi uvicorn python-jinja python-pip
```
Use the CPU `python-pytorch`, not `-cuda`/`-rocm`, because the Vega 3 is unsupported by ROCm and isn't worth it.

### 4.2 AUR via `yay` (installed on this machine)
Not in the official repos: `python-diffusers`, `python-transformers`, `python-accelerate`, `python-tokenizers`, `python-insightface`, `python-peft`.
```bash
yay -S --needed python-transformers python-tokenizers python-accelerate python-diffusers python-peft python-insightface
```
Review each PKGBUILD before building. If an AUR package is missing, stale, or fails on Python 3.14, use 4.3 for **that package only**.

### 4.3 Fallback: project venv layered on system packages
```bash
python -m venv --system-site-packages .venv
.venv/bin/pip install <only the packages that failed in 4.2>
```
torch, numpy, opencv and onnxruntime keep coming from pacman. The venv only adds pure-Python leftovers. Record every fallback in `docs/INSTALL_LOG.md`.

### 4.4 Frontend
No npm build step. Vendored ES-module libraries live in `web/vendor/`: Preact + htm (UI), plus a small icon set. They are downloaded once at install, so the UI works fully offline.

### 4.5 Cleanup from the earlier attempt
- `engine/sd.zip` is a partial 9 MB download of a stable-diffusion.cpp binary that isn't needed. Delete `engine/`.

---

## 5. Models (disk budget ≤ 9 GB)

All models live in `models/`. `photogen models install` downloads them with checksums. `models/manifest.json` records the source, sha256 and license of each one.

| Purpose | Model | Size (fp16) | Phase |
|---|---|---|---|
| Base, photoreal | Realistic Vision V6.0 B1 (SD 1.5), noVAE, single safetensors | ~2.0 GB | 1 |
| VAE | sd-vae-ft-mse | ~0.16 GB | 1 |
| Live previews during sampling | TAESD (tiny autoencoder) | ~5 MB | 1 |
| Fast drafts | LCM-LoRA SD1.5 | ~0.13 GB | 1 |
| Pose | ControlNet v1.1 OpenPose SD1.5 | ~0.72 GB | 1 |
| Pose detection from ref photo | DWPose (onnx) or OpenPose body model | ~0.2 GB | 1 |
| Face detect + ID embedding | InsightFace `buffalo_l` | ~0.28 GB | 1 |
| Identity during generation | IP-Adapter FaceID PlusV2 SD1.5 (+ LoRA) | ~0.21 GB | 2 |
| Image encoder for IP-Adapter | CLIP ViT-H/14 image encoder | ~1.26 GB | 2 |
| Identity lock (post) | inswapper_128.onnx | ~0.55 GB | 2 |
| Face restore | CodeFormer (or GFPGAN 1.4) | ~0.37 GB | 2 |
| Location layout | ControlNet v1.1 Depth SD1.5 + Depth-Anything-V2-Small | ~0.82 GB | 3 |
| Exact-place inpaint | Realistic Vision V6.0 B1 **inpainting** | ~2.0 GB | 3 |
| **Total** | | **~8.7 GB** | |

Notes:
- Store everything as fp16 safetensors. Compute in fp32 on CPU, casting per stage. Test bf16 in Phase 0 because it halves RAM if it's fast enough.
- inswapper and some InsightFace models carry **non-commercial licenses**. They're fine for personal use, and the license is recorded in the manifest.
- If disk runs short, Phase 3 can skip the separate inpainting checkpoint and use the base model with mask blending instead (lower quality).

---

## 6. Core Features in Detail

### 6.1 Character Library (R3, R4)

**Storage** (`library/characters/<slug>/`):
```
profile.json      name, aliases, notes, appearance tags (hair, eyes, skin tone, build, age range),
                  default outfit tokens, negative tokens, created/updated
refs/             original uploaded photos (never modified)
faces/            aligned 512px face crops, one per ref, with quality score
embeddings.npy    N×512 ArcFace embeddings
centroid.npy      normalized mean embedding (used for matching)
cover.jpg         best-quality crop, shown in UI
```

**Upload and recognition flow**
1. The user drops in one or more photos, which can contain several people.
2. InsightFace detects every face and scores each one: blur, size, pose angle, occlusion. Faces under the quality bar are flagged with the reason (e.g. "too blurry", "face turned away").
3. Each face embedding is compared with every character's centroid by cosine similarity:
   - **≥ 0.55**: auto-assigned, shown as "Looks like **Maya** (92%)" with a one-click change.
   - **0.35–0.55**: **ask**: "Is this Maya or Lena, or someone new?"
   - **< 0.35**: **ask**: "New person, what's their name?"
4. A conflict check: if two faces in the same photo match the same character, the app asks which one is really them.
5. The user confirms the assignments and the library updates. Centroids are recomputed with outliers (> 2σ) excluded.
6. A **health badge** per character shows the number of usable refs and the angle coverage (front, ¾, profile). It suggests "add a profile shot to improve likeness."

**Library screen:** card grid with cover, name and ref count. Clicking a card opens the detail view with refs, crops, editable appearance tags, merge/split, and a "test likeness" button that renders a quick headshot preview.

Thresholds are tuned in Phase 1 with the user's real photos.

### 6.2 References (R5)

Every reference image gets a **role** that the user picks, so nothing is guessed silently:

| Role | Engine use | User controls |
|---|---|---|
| **Pose** | Skeleton extracted (DWPose) → ControlNet OpenPose | Skeleton overlay preview. If several people are detected, map each skeleton to a character, set strength 0–1, and optionally mirror |
| **Location: inspiration** | IP-Adapter (non-face) conditioning plus auto-caption hints | Strength. The output resembles the place but isn't that exact spot |
| **Location: exact place** (Ph3) | Person generated with pose → inpainted into the location photo with a mask from the pose | Placement box (drag/resize on the photo), lighting-match toggle |
| **Location: same layout** (Ph3) | Depth map → ControlNet Depth | Strength |
| **Outfit / style** | IP-Adapter on a cropped region, plus text tags | Crop box, strength |
| **Face** | Always comes from the Character Library, never from a stray image | n/a |

### 6.3 Generation Spec (single source of truth)

`specs/<id>.json`, also embedded in the PNG output metadata:
```json
{
  "id": "2026-11-28_1530_maya-beach",
  "engine": "sd15_cpu",
  "characters": [{"slug": "maya", "pose_slot": 0, "identity_strength": 0.8}],
  "prompt": {
    "subject": "woman in a white linen dress, laughing",
    "scene": "beach at golden hour",
    "camera": "35mm photo, eye level, medium shot, shallow depth of field",
    "lighting": "warm backlight, soft fill",
    "extra": "",
    "negative": "cartoon, painting, 3d render, deformed hands, extra fingers, blurry"
  },
  "refs": [
    {"file": "refs/pose_01.jpg", "role": "pose", "strength": 0.9},
    {"file": "refs/beach.jpg", "role": "location_inspiration", "strength": 0.5}
  ],
  "output": {"width": 512, "height": 768, "count": 1},
  "sampling": {"sampler": "dpmpp_2m_karras", "steps": 25, "cfg": 5.5, "seed": 123456789},
  "post": {"identity_lock": true, "face_restore": "codeformer", "restore_fidelity": 0.7, "upscale": "none"},
  "estimate": {"minutes": 18, "peak_ram_gb": 3.2},
  "confirmed": false,
  "spec_hash": null
}
```
The final prompt is assembled from the structured fields plus the character's appearance tags, so the face description never contradicts the reference. The UI shows the assembled prompt read-only, and the user can override it in "Advanced".

### 6.4 Ambiguity Checker: "ask before you burn 20 minutes" (R6)

This is a deterministic rule engine that runs on every spec change. Each rule produces either a **blocking question** (Generate stays disabled) or a **warning** (dismissible).

**Blocking**
- No character selected, and the prompt mentions a person or uses a name.
- The prompt names someone ("Lena") who isn't in the library, or who matches 2+ aliases.
- The pose ref has N people but M characters are selected (N ≠ M), and the slots aren't mapped.
- A character has 0 usable face refs.
- A reference has no role assigned.
- Exact-place location with no placement box.
- Estimated peak RAM over available RAM plus a safe swap margin. Suggests closing apps or lowering the size.

**Warnings**
- The pose ref shows a body region (e.g. full body) that conflicts with the framing ("close-up headshot").
- The prompt sets hair or eye colour different from the character's profile ("Override Maya's hair to red for this image?").
- Aspect ratio of the pose ref ≠ the output. Offers crop, pad, or match.
- Character only has front-facing refs while the pose is profile. Warns that likeness may be weaker.
- Several characters with similar centroids (similarity > 0.45). Warns that faces may blend.
- Estimate > 30 min. Suggests running a preview first.

In the **Claude Code** path, Claude runs the same checker (`photogen check spec.json`) and adds its own natural-language questions on top (see `CLAUDE.md`).

### 6.5 Preview before final (R6)

1. **Instant (seconds):** the composition board shows the pose skeleton over an output-sized canvas, the location thumbnail, character face chips at their slots, and the assembled prompt.
2. **Draft (~1–3 min):** LCM-LoRA, 6 steps, 384px, same seed, ControlNet and FaceID on, identity lock off. Answers "is the pose, framing and scene right?"
3. **Final:** only after the user clicks **Generate final** on the confirmed spec. Same seed, so the final matches the draft's composition.

Drafts can be skipped, but the confirm dialog always shows the time estimate.

### 6.6 Generation Pipeline (sd15_cpu engine)

```
1  Face stage       load buffalo_l → embeddings for selected characters (cached) → free
2  Image-enc stage  load CLIP ViT-H → IP-Adapter image embeds (face crops + location/outfit refs) → free
3  Text stage       load CLIP text encoder → prompt embeds (+ negative) → free
4  Control stage    pose skeleton image(s) (cached from ref upload)
5  Denoise stage    load UNet (+FaceID LoRA, +LCM LoRA if draft) + ControlNet(s) → sample
                    every 2 steps: TAESD decode → JPEG → SSE to UI (live preview) → free UNet/ControlNet
6  Decode stage     load VAE → decode → free
7  Identity lock    inswapper: swap each detected face with the mapped character's best embedding
                    (multi-person: match faces to pose slots by position) → free
8  Restore          CodeFormer at fidelity 0.7, blended only in the face mask → free
9  Save             PNG with spec in metadata + sidecar JSON + thumbnail → gallery
```
Cancel works at any stage boundary and between denoise steps.

### 6.7 Gallery and History (R7)

- Saved to `outputs/YYYY-MM-DD/<spec-id>_<n>.png`, plus `.json` sidecar and `thumbs/`.
- Grid filtered by character, date and favourite. A lightbox shows a before/after slider for identity lock.
- Per image: **Remix** reopens the spec in Compose, **Vary seed**, **Re-render final** from a draft, **Upscale**, **Delete** (with an undo toast), and **Open folder**.

---

## 7. UI/UX Design (R9)

**Principles**
- Every step can be undone. Nothing expensive starts without an explicit, clearly labelled button and a time estimate.
- The UI always shows what will be generated (composition board plus assembled prompt), never hiding it behind settings.
- Progressive disclosure: simple by default, with an **Advanced** drawer for sampler, CFG, steps, seed and strengths.
- Questions appear inline next to the thing they're about, as amber cards with direct-answer buttons, not modal popups.

**Visual design:** calm dark-first theme with a light toggle and neutral greys, one accent colour, 8px spacing grid, Inter or system font, generous image areas. Responsive enough to use from a phone on the LAN (opt-in).

**Screens**
1. **Library**: character cards, a drop zone for "Add photos", and a recognition review sheet (face crops with suggested names and confirm/change chips).
2. **Compose** (main workspace, three columns)
   - Left: **Who**. Character chips (drag onto pose slots), identity strength sliders.
   - Center: **Composition board**. Output canvas with pose skeleton, slot labels and location backdrop. Aspect presets (portrait 2:3, square, landscape 3:2).
   - Right: **What**. Structured prompt fields (subject, scene, camera, lighting), quick-pick chips ("golden hour", "35mm", "studio softbox"), references list with role dropdowns.
   - Bottom bar: open questions counter → **Review** button.
3. **Spec Review**: a plain-English summary ("Maya, standing in the pose from *pose_01*, on a beach like *beach.jpg*, golden hour, 512×768, ~18 min"), the assembled prompt, open questions (must be resolved), then **Draft preview** and **Generate final** (disabled until questions are resolved).
4. **Queue/Progress**: current job with stage timeline, live TAESD preview updating every 2 steps, ETA, RAM gauge, and Cancel. Queued jobs can be reordered. A browser notification fires on completion.
5. **Gallery**: as in §6.7.
6. **Settings**: model status/manifest, thresholds, default negatives, performance (threads, bf16 toggle, close-browser reminder), LAN access toggle, and **Engine** selector (future GPU engines).

**Keyboard:** `G` Generate (after review), `D` draft, `Esc` cancel dialog, `←/→` gallery navigation, `/` focus prompt.

**Launch:** `./photogen` starts the server and opens the browser. A `.desktop` launcher is optional.

---

## 8. Claude Code Workflow (R10)

Defined in `CLAUDE.md`. In summary:
1. The user drops images into `inbox/` and describes what they want.
2. Claude runs `photogen library match inbox/*` and asks about any uncertain faces.
3. Claude asks clarifying questions until every spec field is known or has an agreed default.
4. Claude writes `specs/<id>.json`, runs `photogen check`, and shows the user a plain-English summary plus the estimate.
5. On explicit approval, Claude runs a draft and sends it to the user, then the final if approved.
6. Results are sent to the user (SendUserFile when on a remote device).

---

## 9. Project Layout

```
photogen/
├── PLAN.md                 this document
├── CLAUDE.md               instructions for Claude Code
├── photogen                launcher script (CLI entry: serve | library | check | draft | render | models)
├── pyproject.toml
├── src/photogen/
│   ├── cli.py
│   ├── server.py           FastAPI app, SSE progress
│   ├── config.py           paths, thresholds, offline env
│   ├── library/            store.py, faces.py, match.py
│   ├── refs/               pose.py, location.py, depth.py
│   ├── spec/               schema.py (pydantic), assemble.py (prompt), check.py (ambiguity rules), estimate.py
│   ├── jobs/               queue.py, worker.py (separate process), progress.py
│   ├── engines/            base.py (Engine protocol), sd15_cpu.py, stages/
│   └── post/               swap.py, restore.py, upscale.py, metadata.py
├── web/                    index.html, app.js (Preact+htm), styles.css, vendor/
├── models/                 weights + manifest.json        (git-ignored)
├── library/characters/     character data                 (git-ignored)
├── inbox/                  drop zone for new images        (git-ignored)
├── specs/                  generation specs
├── outputs/                generated images               (git-ignored)
├── tests/                  unit tests (spec checker, matching, assembly) + smoke test
└── docs/                   INSTALL_LOG.md, BENCHMARKS.md
```

---

## 10. Upgrade Path (option 3)

`engines/base.py` defines:
```python
class Engine(Protocol):
    name: str
    capabilities: set[str]          # {"pose", "faceid", "location_inspiration", "inpaint", "depth"}
    def estimate(self, spec) -> Estimate: ...
    def draft(self, spec, progress) -> Image: ...
    def render(self, spec, progress) -> list[Image]: ...
```
Future engines that need an NVIDIA GPU (≥ 12 GB VRAM recommended):
- `sdxl_instantid`: RealVisXL + InstantID + ControlNet. Much stronger likeness.
- `flux_pulid`: Flux.1-dev + PuLID. The best realism currently available.

The spec, library, UI, checker and post-processing are reused unchanged. Only the engine and the model manifest change. The UI hides controls that the active engine doesn't list in `capabilities`.

---

## 11. Implementation Phases and Acceptance Criteria

### Phase 0: Install and benchmark (gate)
- Install packages (§4), delete `engine/`, create the skeleton, `photogen models install --phase 1`.
- Benchmark: plain Realistic Vision 512×768 at 20 steps, fp32 vs bf16. Measure s/step and peak RSS.
- ✅ **Gate:** a single image renders without OOM. Numbers go in `docs/BENCHMARKS.md`. If peak RAM is over 4 GB or it takes more than 60 s/step, stop and re-plan with the user (options: 448px base + upscale, or switch the engine to stable-diffusion.cpp with quantized weights).

### Phase 1: Library, Pose, Spec, CLI
- Character library with recognition and ask flow (CLI first), pose extraction, spec schema, assembler, checker, estimator, staged sd15 pipeline with ControlNet OpenPose, TAESD previews, LCM drafts.
- ✅ Upload 3 people's photos → the CLI correctly groups them and asks about uncertain faces. A spec with pose renders a draft and a final that match the skeleton. Checker unit tests pass.

### Phase 2: Identity
- IP-Adapter FaceID PlusV2, inswapper identity lock with multi-person slot mapping, CodeFormer restore.
- ✅ For each of the 3 characters, the final output's face embedding has cosine ≥ 0.6 to the character centroid in at least 4 of 5 test renders, and the user confirms the likeness by eye.

### Phase 3: Web App (full UX)
- All screens in §7, job queue with SSE, gallery, remix, settings.
- ✅ End-to-end in the browser: add photos → confirm faces → compose with pose + location → questions shown and resolved → draft → final → gallery → remix.

### Phase 4: Locations
- Exact-place inpainting with placement box and lighting match, depth layout, outfit refs.
- ✅ A character can be placed into a user-supplied location photo at a chosen spot with a believable scale and lighting match.

### Phase 5: Polish
- Upscale pass, desktop launcher, LAN/phone access toggle, performance tuning (threads, `torch.compile` if it helps on CPU), docs.

---

## 12. Risks and Mitigations

| Risk | Likelihood | Mitigation |
|---|---|---|
| RAM exhaustion and swap thrash | High | Staged loading, peak-RAM estimator blocks the job, close-browser reminder, 448px fallback, sd.cpp quantized engine as a plan B |
| AUR packages fail on Python 3.14 | Medium | Per-package venv fallback (§4.3), logged |
| SD 1.5 likeness not good enough | Medium | inswapper identity lock is strong regardless of the base model. More, varied refs per character. Future GPU engine |
| Very long renders | Certain | Drafts, the same seed for draft and final, queue + notifications, run overnight |
| Hands and anatomy artifacts (SD 1.5) | Medium | Negative prompt defaults, OpenPose with hands, optional later inpaint-fix tool |
| Disk fills up (15 GB) | Medium | ~8.7 GB budget, outputs size shown in Settings, Phase 3 model optional |
| NTFS (fuseblk) quirks: exec bits, symlinks | Low | Avoid symlinks in the project. Launcher invoked via `python -m photogen` if exec fails |

---

## 13. Responsible Use

All generation is local and unfiltered. The tool is for consenting subjects: use photos of people who agreed to it. Claude won't help produce sexual or degrading images of real, identifiable people without their consent, or any sexualized image of a minor.

---

## 14. Implementation Status and Deviations (updated 2026-11-28)

Built without installing anything, because the user asked to defer package installs. The app runs on the standard library plus numpy/Pillow/pydantic already on the system, with a **demo engine** that produces placeholder images. Everything except the real image model is real and tested (12 pytest tests plus a headless-browser click-through).

| Area | Status |
|---|---|
| Spec schema, prompt assembler, estimator, ambiguity checker (`spec.py`, `estimate.py`, `check.py`) | Done, tested |
| Character library, matching/ask thresholds, merge, health tips (`library.py`) | Done, tested. Face *detection* uses the demo backend until InsightFace is installed |
| Reference handling, schematic skeleton (`refs.py`) | Done. True pose extraction needs `controlnet_aux` (see below) |
| Job queue, live progress, cancel, SSE (`jobs.py`) | Done, tested |
| Submit gate (confirmed + no open questions + matching spec hash) | Done, tested |
| Web server + UI: Create, People, Queue, Gallery, Settings | Done, verified in headless Chromium, no console errors |
| CLI (`serve`, `library`, `check`, `draft`, `render`, `models`, `doctor`, `bench`) | Done |
| Demo engine | Done |
| **Real engine `sd15_cpu`** (ControlNet pose, FaceID, inswapper lock, restore) | **Written, never executed** (packages missing). Phase 0 validates and fixes it |
| Phase 4 (exact-place inpainting, depth layout) | Not started. The placement-box UI exists; the engine does not use it yet |

Deviations from the plan above, and why:
1. **Server is stdlib `http.server`, not FastAPI**, and the UI is dependency-free vanilla JS, not Preact. It runs with zero installs and works offline with nothing to vendor.
2. **Flat module layout** (`spec.py`, `check.py`, ...) instead of sub-packages.
3. **`confirmed` and `spec_hash` live in the job request, not in the spec file.** The server recomputes the hash and refuses stale or unconfirmed requests.
4. **Checker answers are one-click patches** (`options[].patch`) so both the UI and Claude can resolve questions.
5. **Single pipeline load** (UNet + ControlNet + text encoder + VAE together, ~3 GB in bf16) rather than fully separate stages. Post stages (swap, restore) still load and free separately. Revisit if Phase 0 shows RAM trouble.
6. **FaceID inside the sampler is only used for a single character.** With several characters, identity comes from the inswapper lock stage, matched left to right by pose slot.
7. **Pose extraction** needs `controlnet_aux`, which is probably not in pacman or the AUR. Fallback: `python -m venv --system-site-packages .venv && .venv/bin/pip install controlnet-aux`. Without it the engine uses the schematic skeleton built from the user-entered person count.
8. **Model repo ids** in `models.py` are best-known public sources and must be verified on first install. `inswapper_128` and the GFPGAN weights are the most likely to need a different source.
9. **fp32 will not fit in RAM** (the UNet alone is 3.4 GB). The default is bf16. The benchmark decides whether bf16 is fast enough on this CPU (Zen+ has no native bf16, so it may be slow).

### Next steps (Phase 0)
1. `bash install-deps.sh` (needs sudo; run in a normal terminal)
2. `./photogen models install --phase 1`
3. `./photogen doctor`, then `./photogen bench`. If one 512x512 step takes more than ~60 s, or RAM exceeds ~4 GB, stop and re-plan (smaller base resolution plus upscale, or a quantized stable-diffusion.cpp engine).
4. Fix whatever the first real render exposes, then `./photogen models install --phase 2`.

---

## 15. Second-generation plan: "GPU-class" models on this hardware (added 2026-11-28)

Research finding: `stable-diffusion.cpp` (ggml, runs quantized GGUF weights on CPU or Vulkan) now supports FLUX.2 klein, Z-Image, Qwen-Image, Wan and LTX video. Those are current, GPU-class models, and the quantized small ones fit in 5.7 GB RAM (slowly). It is packaged in the AUR as `stable-diffusion.cpp-vulkan-bin` (so it satisfies "install with pacman/AUR"). `realesrgan-ncnn-vulkan` and `rife-ncnn-vulkan` are in the AUR too.

### Engines (best first; `Settings.engine = auto` picks the first that is fully installed)
| Engine | Models | Why |
|---|---|---|
| `sdcpp` | **FLUX.2 klein 4B Q4** (2.5 GB) + Qwen3-4B Q4 (2.5 GB) + FLUX.2 VAE (0.3 GB) | **Reference-image identity**: the saved face photos, pose photo, location photo and outfit photo are passed as `-r` references. No face-swap hack, no ControlNet. Apache-2.0. Est. 7 to 13 min per 512x768 final |
| `sdcpp` | **Z-Image-Turbo Q4** (3.7 GB) + Qwen3-4B-Instruct Q4 (2.5 GB) + ae VAE | Maximum photorealism from text. Cannot take face refs (the checker blocks that combination and offers klein) |
| `sd15_cpu` | Realistic Vision + ControlNet + inswapper (diffusers) | Light fallback; the original plan. Needs the PyTorch stack |
| `video` | ffmpeg camera moves (instant); **Wan 2.2 TI2V 5B Q3** image-to-video; Wan 2.1 1.3B text-to-video | Hours per clip for Wan: queue and leave it |
| `mock` | none | Demo/testing |

Spec field `model`: auto | klein | zimage | sd15. Install groups: `photogen models install --group klein|zimage|video|tools|sd15`. Models may live on another disk: `PHOTOGEN_MODELS=/path`.

### New features built
- **Likeness check + auto-retry** (`post.py`, `jobs._render_images`): score the output face against the saved person (cosine); if below `likeness_min` (0.45) re-render with a new seed, up to `post.auto_retry` times, keep the best. Needs the real face model; with the demo detector it is skipped.
- **Upscale** `1.5x`/`2x` for every engine (`post.upscale`): Real-ESRGAN (Vulkan) if installed, else Lanczos + unsharp.
- **Video** (`engines/video.py`, UI "Make a video" in the lightbox): camera moves (push, pull, pan, drift) via ffmpeg, **or an animated WebP made with Pillow if ffmpeg is unusable**; optional 30 fps motion smoothing; Wan modes via `sd-cli -M vid_gen`. Same confirm gate as images (`/api/video/check`, `/api/video`).
- Model picker in Create, checker rules for model/reference combinations, per-engine timeline stages, `doctor` verifies every `sd-cli` flag the engine uses against `sd-cli --help`.

### Honest status
- **Tested for real:** spec/checker/library/queue/gate, the UI, camera-move video via the Pillow fallback, upscale fallback, retry logic, command construction.
- **Written from the upstream docs but never executed:** `engines/sdcpp.py` (klein/zimage), Wan modes, real-ESRGAN call, MP4 path (blocked by the broken ffmpeg below), `bench` calibration. First real render will likely need small fixes (flag names, progress-line regex, output paths). `doctor` is the first diagnostic.
- **Estimates** (`sdcpp_sec_per_ktok_step = 52`) are physics-based guesses (4B params, ~150 GFLOPS CPU). `bench` replaces them. Vulkan on the Vega 3 iGPU might be faster or slower than the 2 CPU cores: benchmark both (the binary picks Vulkan by default).
- **System issue found:** `ffmpeg 9.0.2-1` is installed but cannot start (`libjxl.so.0.12` missing; libjxl was upgraded to 0.13). A partial upgrade. Fix: `sudo pacman -Syu`. The app detects this and says so.

### Disk budget (project drive 15 GB free, root 18 GB free)
klein group 5.3 GB, tools 0.3 GB, zimage 6.5 GB, video 10 GB, sd15 (everything) 7.8 GB. Recommended: klein + tools first (5.6 GB). Zimage and video only if space allows, preferably via `PHOTOGEN_MODELS` on the roomier disk.

### Ideas researched but not built
- Z-Image to Klein two-stage (maximum realism, then inject identity via edit): doubles the time.
- Qwen-Image-Edit / FLUX.2 klein 9B / LTX video: too large for 5.7 GB RAM, even quantized.
- Remote GPU worker (opt-in, breaks "offline"): would make everything 10x to 50x faster; the Engine interface already allows it.
- Depth parallax video, RIFE (Vulkan) interpolation instead of ffmpeg `minterpolate`.

---

## 16. Roadmap to "best possible" (added 2026-11-29)

See `docs/ROADMAP.md`: R1 real-hardware proof (selftest), R2 quality (likeness retry, detail pass, upscale), R3 UI/UX, R4 performance, R5 reliability and packaging, R6 consent and safety in code. Its "Order of work" section is the build order.
