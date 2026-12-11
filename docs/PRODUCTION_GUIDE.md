# Production guide: animated, directed, realistic videos

Written 8 Dec 2026. This is the starting point for any new video in this repo, in any format.
It records what the owner asked for, how the pipeline works, how to repeat it, and what is not built yet.

## 0. New session: start here

Paste this into a new session:

> Read `docs/PRODUCTION_GUIDE.md`, then `CLAUDE.md`, `docs/SYNC.md` and `docs/LESSONS.md`. Continue from section 12 ("State and next steps"). Rendering happens on the laptop (it has the GPU).

Where it can run:

| Task | Laptop | Cloud session (no GPU) |
|---|---|---|
| Research, scripts, direction plans, code | yes | yes |
| `essay check`, `--timing`, assembling the video from existing clips (ffmpeg, Node) | yes | yes |
| `animate.py ... check` (needs Blender or the `bpy` module) | yes | only if installed |
| Rendering pictures and clips | yes | no |

Rendered stills (`projects/<id>/img/*.jpg`) are in git. Frame folders are not. Commit finished `img/*.mp4` clips so a cloud session can assemble the video.

## 1. What the owner wants (in their words, condensed)

1. Videos that are **fully and smoothly animated**, like the orbital station docking animation: planned, directed and well scripted, "like the VME repo" (v_me).
2. **v_me's character animation and camera work**, together with **the realistic Blender look made for the Warren Buffett video (es02)**.
3. **Very optimised**: rendering must not take forever. The owner raised a lower-frame-rate art style as the possible default for the whole account.
4. Everything **repeatable for any future video format**, with instructions and examples.

Decided: points 1, 2 and 4, and the optimisation goal.
Proposed, not yet seen by the owner: animating "on twos" as the default (section 3). Show a rendered sample and ask.

## 2. The look: realistic Blender (reference: `projects/es02/img/`)

Open a few pictures there before making anything new (`01.jpg`, `04.jpg`, `10.jpg`, `12b.jpg`).

- **Engine:** Eevee only (never Cycles unless asked).
- **Scale:** real dimensions in metres, taken from research. Bevel every edge so it catches light.
- **Materials:** never a flat colour. Use `helpers.mat()` (grain, bump, roughness variation, optional clear coat), `wood`, `metal`, `brass`, `gold`, `glass`, `emit`.
- **Light:** a gradient sky (`helpers.sky`), a key, a cool fill, a warm rim, and practicals that really light the scene (lamps, windows, headlights). Thin volumetric haze for depth.
- **Camera:** vertical 36 mm sensor, 46 to 85 mm lenses, f/2.2 to f/4, focus on the subject (`helpers.cam`).
- **Composition for 9:16:** subject in the middle third; keep the lower fifth quiet for captions; foreground, middle and background in every picture.
- **Colour:** style `dusk-colour` in `essay/styles.json` (warm accent, gentle grade). `archive-noir` turns everything black and white.
- **Content rules:** no real faces or likenesses, no logos or readable brands. Real places and cars are depictions: say so.

## 3. The animation style: "on twos"

**12.5 drawings a second, each held for two frames of the 25 fps video.** The idea behind stop motion and the stylised look of films like *Into the Spider-Verse*. Here it suits the miniature-model feel of the sets, and it halves the number of renders.

Settings (`essay/blender/animate.py`):

| Profile | Render size | Samples | Use |
|---|---|---|---|
| `check` | nothing rendered | - | does every scene build and move? |
| `draft` | 360x640 | 8 | judge timing and movement |
| `final` | 720x1280, upscaled to 1080x1920 | 16 | the video |

Where the speed comes from, in order of effect:
1. Half the frames (on twos).
2. 2.25 times fewer pixels (720x1280, then a sharp upscale).
3. Identical drawings are rendered once and copied (locked-off shots are nearly free: es02 `01b` renders 1 of 27).
4. Materials and meshes are cached and instanced (`helpers.py`). This once cut a picture from 5 minutes to 20 seconds. Never create objects with `bpy.ops` in a loop.
5. Cheap volumetrics and shadows (tile size 8, 1 shadow ray), no motion blur.

Further options if still too slow: a still picture with a 2D zoom for quiet beats (the engine already does this for any `.jpg`); fewer animated shots; 480x854 for far, hazy shots.

**Numbers (es02, 31 pictures, 83 s of clips):** 1,025 drawings to render (counted by `check`). **Measured 8 Dec 2026 (MX330): draft 1.0 to 1.6 s a drawing; final 3.4 s (vault shot).** The figures that follow were written before that: Guess 3 to 8 s, so about 1 to 2.5 hours; the same video at 24 fps and 1080x1920 would be roughly 6 to 11 hours. For scale, the docking animation takes about 13 s a frame at 1080p. Measure with the first `final` clip (the log prints seconds per drawing) and write the real figure here.

**If the owner rejects the look:** set `DRAWINGS = 25` in `animate.py` (smooth, twice the time).

## 4. Pipeline, start to finish

PowerShell, from the repo root. First, in every new terminal:

```powershell
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
```

| Step | Command or file |
|---|---|
| 1. Research (real people or events) | `.claude/skills/research-desk/SKILL.md` → `projects/<id>/research.md` |
| 2. Plan and script | `essay/templates/plan.md` → `projects/<id>/plan.md`, `script.md` (section 6) |
| 3. Direction sheet | `projects/<id>/production/` (section 5) |
| 4. Check pacing and picture-word sync | `node essay/essay.cjs check <id>` (no `SYNC:` lines) |
| 5. Voices | `node essay/essay.cjs plan <id>` writes the voice commands → `voice/NN.mp3` (`pip` package `edge-tts`) |
| 6. Timing | `node essay/essay.cjs render <id> --timing` → `production/timing.json` (seconds per picture) |
| 7. Build the sets | section 7 |
| 8. Stills (look approval) | `.\essay\blender\stills-all.ps1` |
| 9. Animate | `check`, then `draft`, then `final` (below) |
| 10. Assemble | `node essay/essay.cjs render <id> --vertical` → `out/<id>-9x16.mp4` |
| 11. Check | contact sheet, loudness, section 10 |

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b --factory-startup --python essay\blender\animate.py -- check
```
```powershell
.\essay\blender\animate-all.ps1 draft 01 04 06
```
```powershell
.\essay\blender\animate-all.ps1 final
```

**How clips and stills mix:** for each picture name (`01`, `01a`, `01b`...) the engine uses `img/<name>.mp4` if it exists, else the still. So a video can be animated a shot at a time. A clip shorter than its slot holds its last drawing.

**Names:** the shot list calls a shot's pictures `03, 03b, 03c`; the engine files are `03, 03a, 03b`. `shots.engine_name()` converts. `animate.py` takes shot-list ids.

**Any project (done 8 Dec 2026):** `stills.py`, `animate.py` and both `.ps1` files take a project: `-- --project es06 draft|final|check [ids]` and `-Project es06`. A project keeps `projects/<id>/blender/stills/shots.py` (`SHOTS = {picture name: build function}`, optional `engine_name`, `reset`), `motion.py` (`CAMERA`, `ACTION`) and `projects/<id>/blender/shots.txt` (the picture list for the batch files). The shared building blocks are `essay/blender/helpers.py`; `essay/blender/project.py` loads a project. es06 is the second project (`projects/es06/blender/README.md`); es02 is the default. `essay/blender/render.py` and `queue.py` do not run under `blender.exe` (their argument parser reads Blender's own arguments).

**Testing scenes without Blender or a graphics card:** `python3.11 -m venv v && v/bin/pip install bpy numpy`, then run `animate.py` under that Python (`runpy.run_path`, `sys.argv = ['x','--','--project','es06','check']`). It builds every scene and plays every move. For a look at composition, render a tiny Cycles preview (QA only; final renders are Eevee).

## 5. Direction: plan before building

A video is directed on paper first. One row per picture:

| id | words (the cue) | seconds | size and lens | camera move | what happens | sound |
|---|---|---|---|---|---|---|
| 01 | "Warren Buffett" | 3.4 | wide, 46 mm | slow push | porch lamps warm up | quiet pad |
| 04 | "So where does" | 3.9 | low, 52 mm | slow push | vault door swings open on an empty room | - |
| 06 | "Even in his eighties" | 2.8 | side, 50 mm | slow track | sedan pulls away, wheels turning | - |
| 14b | "Same front door" | 2.2 | medium, 55 mm | push-in | porch lamp fades | hush |

(Full es02 version: `projects/es02/production/01-style-bible.md` and `02-shotlist.md`.)

Rules that make it feel directed:
- **One idea per picture:** one camera move and at most one action.
- **The action lands on the word:** the engine cuts about 0.1 s before the cue words.
- **Ease everything:** nothing starts or stops abruptly. Anticipation before big moves.
- **Vary scale:** wide, then close, then insert. Never three same-size shots in a row.
- **Callbacks:** repeat a framing at the end with one change (es02: the lit house, then the dark house).
- **Rest:** a locked-off shot or a held beat before the biggest line.

Camera moves (same names as v_me, see `docs/v_me/AI_SKILL.md`), set per picture in `motion.py`:

| Move | Use it for |
|---|---|
| `push-in` / `push` | attention, realisation |
| `pull-out` | endings, loneliness, scale |
| `crane-up` / `crane-down` | revealing size; arriving in a place |
| `arc-left` / `arc-right` | showing off an object or a hero moment |
| `whip` | a sharp comparison ("almost double") |
| `dolly-zoom` | once per video at most: dread or shock |
| `side` / `rise` | travelling shots |
| `shake` | handheld, documentary feeling |
| none | a held beat |

## 6. Scripting

Script shape: the promise (hook in the first 10 s) → the turn → the authority → the number → the open loop → body → counterpoint → twist → callback. Spoken English: short sentences, plain words, about 145 words a minute. All directives: `docs/ESSAYS.md`.

Example (from es02):

```
# The house
[img] a small brick house on a quiet Omaha street at dusk, one window lit {move:in}
[cue "He was ninety-six"] the same house, the upstairs light now out {move:hold}
Warren Buffett died on the first of December. He was ninety-six.

[img] a front door with a plain brass number, evening light {move:in}
[sfx thud]
[cue "in 1958"] a 1958 deed on a desk with a typewriter
[cue "thirty-one thousand dollars"] a cheque for 31,500 dollars
And he still lived in the house he bought in 1958, for thirty-one thousand dollars.
[pause 0.6]
```

Never insert a narrated shot into a script whose voices exist: the files are numbered by shot. Save `script.md` as UTF-8 **without** a byte-order mark, or the engine cannot read the header (PowerShell 5.1 `Set-Content -Encoding utf8` adds one).

### Standing rules for uploads (added by the owner, see `CLAUDE.md`, `docs/PREFERENCES.md`, `docs/SERIES.md`)

- Every upload is a Reel of **90 s at most**: set `limit:` in the header; split with `[part 2]`; mark droppable shots `[low]`.
- After every render run `node essay/essay.cjs kit <id>` (captions, pinned comment, hashtags, cover).
- `--vertical-only` renders just the 9:16 version, in about half the time.
- Voice choice: read `docs/PREFERENCES.md` and `docs/VOICE.md` first.
- Licensed photos and clips: `essay/media-kit.cjs` (`docs/MEDIA.md`).
- Documentary essays without the host (es02) use realistic Blender.

Two kinds of picture change, which can be used together:

| Directive | Picture file | Change | Can be an animated clip |
|---|---|---|---|
| `[cue "exact words"] description` | `img/NNa.jpg` or `.mp4` | 0.2 s dissolve | yes |
| `[cut word name]` (also `[tag]`, `[src]`) | `img/name.png` or `.jpg` | hard cut with a short push | no |

## 7. Building a set and animating it

Design brief first (`docs/DESIGN.md`). Then a function per picture in `projects/<id>/blender/stills/`:

```python
from helpers import *

def lamp_on_desk():
    sky((0.01, 0.012, 0.02), (0.03, 0.03, 0.04))
    box((0, 0, -0.03), (1.6, 0.9, 0.06), wood((0.2, 0.1, 0.05)), bevel=0.01)      # desk top at z = 0
    sph((0.3, 0.1, 0.32), 0.04, emit((1.0, 0.7, 0.4), 12))
    point((0.3, 0.1, 0.30), 12, (1.0, 0.68, 0.38), 0.04)                          # the practical really lights it
    area((-1.2, -1.0, 1.1), (0, 0, 0), 14, (0.55, 0.68, 1.0), 0.8)                # cool fill
    cam((0.1, -1.35, 0.55), (0.05, 0.0, 0.12), lens=60, fstop=2.4)
```

Give anything that moves a **named handle** (an empty its parts are parented to), as the vault has `door` and the car has `car` and `wheel` (see `outdoor.py`).

Register it in `shots.py`, then direct it in `motion.py`:

```python
CAMERA = {"15": dict(push=0.10, shake=0.3)}

def _lamp_flickers_on(t, u):                 # t = seconds, u = eased 0..1
    level = 0.0 if t < 0.4 else (0.3 if t < 0.5 else 1.0)
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "POINT": o.data.energy = 12 * level
    return level                             # return the state: unchanged drawings are not re-rendered

ACTION = {"15": _lamp_flickers_on}
```

An action must be a pure function of time (no accumulation), so any drawing can be rendered alone and a crashed run resumes.

**Actions so far:** `01` porch lamps warm up, `04` vault door swings, `06` sedan pulls away. Every other picture has a camera move only.
**Worth adding next (from the shot list):** `01b` one window flickers out; `07` flip phone closes; `07b` calendar page turns; `09` coin towers rise; `10b` windows light up; `11b` wax seal presses; `12` coins pour; `12b`/`12c` lanterns rise; `14b` porch lamp fades.

## 8. Characters and camera from v_me

v_me (private repo `gee-highness/v_me`, cloned on the laptop to `D:\Code\v_me`) already has acting that is better than anything worth rewriting. **Use it; do not re-create it in Python.**

What it provides (paths under `src/app/performer/`):

| File | Job |
|---|---|
| `performance-timeline.ts` | turns a `.vme.json` script into an exact, repeatable timeline |
| `pose-library.ts` | named gestures and poses on standard humanoid bones |
| `motion.ts`, `procedural.ts` | idle life: breathing, weight shifts, gaze, blinks, speech beats, fidgets |
| `gait.ts`, `leg-rig.ts` | walking with planted feet (no sliding) |
| `posture.ts`, `interaction-driver.ts` | sitting, leaning, lying, using objects |
| `lipsync.ts` | mouth shapes from the voice audio |
| `camera-director.ts` | shot presets, rigs and moves around the character |

How to direct it (the script format) is public here: `docs/v_me/AI_SCRIPT_AUTHORING_GUIDE.md` and `AI_SKILL.md`. Example:

```json
{ "version": 1,
  "meta": { "title": "Where does it go?", "format": { "aspect": "9:16", "width": 1080, "height": 1920, "fps": 25 } },
  "setup": { "scene": "studio", "camera": "halfbody", "voice": { "engine": "file" },
             "animation": { "personality": "calm", "energy": 0.5 } },
  "cues": [
    { "do": "camera", "preset": "halfbody", "move": "push-in", "duration": 3 },
    { "do": "gesture", "name": "shrug", "offset": 0.6 },
    { "do": "say", "text": "So where does a hundred and sixty billion dollars go?", "audio": "voice/04.wav" },
    { "do": "wait", "seconds": 0.5 }
  ] }
```

### The bridge to Blender (NOT BUILT: the main next job)

v_me's renderer steps to any exact time (`window.vme.renderFrame(t)` in the `?performer=1` page; see `scripts/render-performance.mjs`). So Blender can copy the performance rather than imitate it:

1. **Bake** (`essay/vme-bake.cjs`, to write): load the script in headless Chromium as `render-performance.mjs` does; for each drawing time `t = i / 12.5`, call `renderFrame(t)`, then read every humanoid bone's rotation, the hips position, the avatar root, the face weights (expressions, mouth shapes, blink) and the camera's position, aim and field of view. Write `projects/<id>/motion/<name>.json`.
2. **Play** (in `animate.py`): import the character model into the set (a `.vrm` is a glTF file), apply drawing `i` from the JSON to its bones and shape keys, and take the camera from the JSON, offset and rotated to where the character stands in the set.
3. **Render** with the same profiles as everything else.

Setup needed once: `npm install` in `D:\Code\v_me` (not done), and Chromium for `playwright-core` (or point `VME_CHROMIUM` at an installed Chrome).

Suggested JSON:

```json
{ "fps": 12.5, "frames": [
  { "t": 0.0, "root": [0, 0, 0, 0], "hips": [0, 0.94, 0],
    "bones": { "head": [0, 0, 0, 1], "rightUpperArm": [0, 0, -0.6, 0.8] },
    "face": { "aa": 0.2, "blink": 0.0, "happy": 0.4 },
    "camera": { "pos": [0, 1.4, 2.5], "look": [0, 1.3, 0], "fov": 30 } } ] }
```

Things to get right:
- three.js is Y-up and Blender Z-up: convert positions and rotations once, in one function, and test with a raised right arm and a head turned left.
- Bake **normalised** humanoid bones: they carry over to any humanoid rig.
- Done means: the same gesture side by side in v_me and Blender looks the same; planted feet do not slide; the mouth matches the voice.

**A style question to put to the owner first.** v_me's bundled avatars are anime-style (VRoid) with flat toon shading. Inside the photo-real es02 sets they may look pasted in. Options: (a) keep the avatar and give it realistic materials (cheapest); (b) a realistic CC0 human (for example MakeHuman/MPFB) driven by the same baked bone motion; (c) keep people as silhouettes, hands and backs. Render one test of (a) before choosing.

Until the bridge exists, v_me characters can be used as separate clips: `essay/host-vme.cjs` renders `[host]` shots in v_me itself.

## 9. Other formats

| Format | What changes |
|---|---|
| 9:16 short (default) | everything above; 45 to 90 s; hook in 3 s; captions about 24 characters a line |
| 16:9 long essay | build cameras for a horizontal sensor and render 1280x720; the engine's 16:9 pass crops portrait pictures badly, so do not reuse 9:16 renders |
| Presenter / host | `[host]` directives (`docs/ESSAYS.md`), `essay/host-vme.cjs`; the host's files are private (see `hosts/`) |
| Story with characters | write the `.vme.json` first (it is the blocking), build the set to match, then bake (section 8) |
| Space / sci-fi piece | the docking animation is the model: 4 shots (establishing, chase, point of view, payoff), real scale, one subject in motion; smooth 24 fps is fine for short pieces |
| Cartoon | the separate SVG engine in `toons/` (`cartoon-studio` skill); do not mix with the realistic look in one video |
| Ad or product | same direction sheet; product named = product shown (`docs/SYNC.md`) |

Rules in `INDEX.md` (music from the orchestra, the v_me house, the host) were written for earlier series. es02 uses neither host nor house. Ask which applies to a new series.

## 10. Quality check before showing a video

- [ ] `essay check`: nothing missing, no `SYNC:` lines.
- [ ] Contact sheet and frames from several shots viewed at phone size: nothing cropped, readable, not too dark.
- [ ] Every clip watched: no popping shadows, no sliding feet or wheels, no half-built objects.
- [ ] Loudness about -16 LUFS, true peak under -1 dB. Claude cannot listen: ask the owner.
- [ ] Facts re-checked for anything about real people or events.
- [ ] No real faces, logos, private host material or personal data (**this repo is public**).

## 11. Machine and traps (laptop: MX330 2 GB, i7-1065G7, 12 GB RAM, Windows 11)

- Installed: Blender 5.3 (`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`), Git, Python 3.12 with `edge-tts`, FFmpeg, Node 26.
- **One Blender render at a time.** The card crashes (`EXCEPTION_ACCESS_VIOLATION`) on long batches, heavy volumetrics or two renders at once. Use one process per picture with retries (the `.ps1` scripts).
- Keep the laptop plugged in and awake during renders.
- After changing a scene or a move, delete `projects/<id>/media/frames/<profile>/<shot>/`, or old drawings are reused.
- The orchestra scores every video from a planned cue sheet (`score.md`, see `CLAUDE.md`). A render stops if the samples are missing (`orchestra/fetch.sh`).

## 12. State and next steps (8 Dec 2026)

**Done and verified**
- es02: 31 realistic stills; assembled 72 s 9:16 video from them (not yet listened to by the owner).
- Engine plays `img/*.mp4` in place of stills (tested with a throwaway clip and still).
- `render --timing` writes picture lengths.
- `animate.py ... check`: all 31 es02 scenes build and every move runs.

**Written but never rendered**
- `animate.py` `draft` and `final`, `animate-all.ps1`, the three actions, the turning wheels. The GPU was busy. Expect small fixes on the first run.

**Merge with the other session's work (8 Dec 2026)**
- Both sides had used one list for `[cue]` and `[cut]`, so neither Buffett nor `[cut]` scripts could render. Fixed and tested with both in one script.
- The Westville reel (now es05) had left copies of its pictures and voices inside `projects/es02`, which would have replaced Buffett pictures. They are in `projects/es02/_westville-leftovers/`; nothing was deleted. Ask the owner before removing the folder.

**Open for es02:** the owner found the Andrew voice not natural enough (`docs/PREFERENCES.md`). Run `projects/es02/voices-audition.ps1`, record the winner, re-make the voices, then `--timing` again **before** rendering clips (clip lengths depend on the voice).

**Next, in order**
0. Settle the es02 voice.
1. `.\essay\blender\animate-all.ps1 draft 01 04 06`; watch the clips in `projects/es02/media/draft/`; fix.
2. Render one `final` clip, note seconds per drawing in section 3, show the owner, get a yes or no on "on twos".
3. Render all of es02, assemble, review.
4. Add the remaining actions (section 7).
5. Build the v_me bridge (section 8), starting with the style test.
6. ~~Make the scripts take a project id~~ done (es06 is the second project).

## 13. Turning this into an app (asked 8 Dec 2026; not started)

**The constraint:** rendering needs Blender, FFmpeg, Node and a graphics card. A browser or phone cannot do that. So the app is **a screen** (works everywhere) plus **a worker** (runs on the laptop, later perhaps a rented GPU machine).

**Recommended shape:** one web app, installable as a PWA, talking to a small local worker.

| Stage | What you get | Notes |
|---|---|---|
| 1. Local studio | open `http://localhost:...` on the laptop: project list, script editor, `check`, voices, render queue with progress, video preview | a small Node server that runs the commands in section 4; one render at a time; resume after crashes |
| 2. Phone (Android and iOS) | install as a PWA; write and edit scripts, start renders, watch results; the laptop does the work | installing needs HTTPS: for example Tailscale's `serve`, which also keeps it private |
| 3. Desktop installer | Electron wrapper that starts the worker itself | only when stage 1 is liked |
| 4. Public website | others can use it | needs sign-in, rented GPU machines and storage, so real running costs |

**Build it inside v_me, not from scratch.** `docs/STUDIO_PLAN.md` already plans this, and v_me already has an Angular app, a service worker, an Electron folder, an Android (Capacitor) project and Vercel settings. There is no iOS project there; the PWA covers iPhone. This repo stays the engine that the app calls. `src/photogen/` has a reusable pattern: a small server, a job queue, and "confirm before rendering".

**Before building**
- Never expose the worker to the open internet: it runs programs on the laptop. Require a password and a private network.
- Edge voices come through an unofficial route (`edge-tts`): fine for personal use, not a base for a product sold to others. Replace them first.
- Blender and FFmpeg are GPL/LGPL: calling installed copies is simple; bundling them in an installer has licence duties.
- Host files stay private; this repo is public.

**First milestone:** stage 1 with four buttons (check, timing, animate, assemble) for one project, plus the queue.

## Render speed (laptop, 2 GB card): measured 9 Dec 2026
`animate.py` runs `essay/blender/lib/optimize.py` on every picture: static batching (everything that never moves is joined),
level of detail for dense unseen meshes, set textures at 512 (host, cards, screens and icons stay full), cheaper shadow, ray and
GI resolution, and 8 samples for finals. Measured per drawing, before and after: studio loft 12 s to 2.5 s, exterior 6.5 s to
2.1 s, story wall 4.5 s to 1.4 s, simple scenes 2.1 s to 1.1 s, with no visible difference at phone size.
Rules that keep it fast: the card's memory is the limit (watch `nvidia-smi`, stay under 1.9 GB); more samples cost linearly;
a cropped render does not help (the cost is geometry, not pixels). When an action moves something, move the object or hide it:
`merge_static` finds moving things by playing the picture first.

