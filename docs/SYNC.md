# Picture-word sync and cinema-grade 3D (applies to EVERY video, every type)

## Rule 1: what is on screen is what is being said, in the order it is said
Every script is written beat by beat. For each noun or event the narrator names (a mansion, his cars, a private jet, a vault, a phone) the viewer sees that thing at the moment the word is spoken, and the next thing when the next word comes. Never leave a generic picture under a specific noun.
- In `script.md`, put the first picture on the shot's `[img]`, then one `[cue "exact words"] <picture>` line for each later thing in the same narration. Order is automatic: the engine sorts cues by where the words fall in the line. Pictures are `img/NN.jpg` (the shot) and `img/NNa.jpg`, `NNb.jpg`... (the cues, in spoken order).
- The cut lands about 0.1 s before the words and dissolves for 0.2 s. Timing is proportional to the characters in the voice line, so keep a line to one breath (one or two sentences) for tight sync.
- `essay check` prints `SYNC:` when a sentence lists two or more things and has no cues. Fix every SYNC line before rendering.
- Context decides the picture: ask "what would a camera crew shoot for exactly this word, in this story?" (a CEO's "cars" = the actual car, "the market" = a trading floor, "a promise" = a handshake or a signed page). Real places beat illustrations; use a 3D set when there is no real picture.
- Works for any type: essays, cartoons (a beat per cue), ads (product named = product shown), news, explainers, shorts.

## Rule 2: a keyword with no picture is a gap to fill, never to skip
1. Look in `essay/blender/sets/` and `essay/blender/assets.md` (the keyword index) for an existing set or prop.
2. If none, build it in Blender (kit below), add it to the library and the index so the next video has it.
3. For real people or places only: Commons/Getty or the user's media, per `docs/MEDIA_SOURCES.md`.

## Rule 3: Blender work looks crewed, not generated (`essay/blender/kit.py`)
- Camera: real lens (35 to 50 mm), f/1.8 to 2.8 with the focus pulled to the subject, an eased dolly or crane move on every shot, a touch of handheld sway, motion blur on.
- Light: a physical sky (dusk, dawn, noon), practicals (lamps, windows, headlights) that actually light the scene, one key, one fill, one rim; volumetric haze for depth.
- Materials: never a flat colour. `pbr`, `brick`, `wood`, `metal`, `glass` have grain, bump and roughness variation; every edge is bevelled so it catches light.
- Set dressing: foreground, middle and background in every frame; scale cues (a fence, a lamp, a car); imperfections.
- Animation: things move with easing and anticipation (a door swings, a light warms up, a car rolls with suspension bounce). No static pictures when a move can tell the story.
- Grade: bloom, film grain, vignette, slight desaturation, applied in the encode (`kit.GRADE`).
- Quality profiles: `--draft` (here, CPU, quick) and `--final` (1080x1920, 160 samples; uses the GPU automatically on a machine that has one). Final renders should run on a GPU machine: `blender -b -P essay/blender/render.py -- house --final` (or the bpy venv).
- Final clips go into `projects/<id>/media/` and are used with `[clip]`. Stills for cue pictures come from `render.py <set> --still`.
