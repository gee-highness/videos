# es02 style bible: "He Died Worth $160 Billion. Look at the House."
Format 9:16, 1080x1920, 24 fps, ~75 s. Voice (13 lines, already recorded, unchanged) drives every cut.

## Look in one line
Cinematic, grounded realism with warmth: a documentary shot like a prestige drama. Modest places photographed as if they mattered. No faces, no logos, no readable brand names anywhere.

## Colour script (hex, dominant / accent)
| Act | Shots | Mood | Dominant | Accent | Light temp |
|---|---|---|---|---|---|
| 1 The house | 01-04 | quiet dusk, then cold | #1F2A44 blue hour, #D9C8A5 stucco | #FFB45A window | key 3200K window, ambient 9000K |
| 2 The habits | 05-07 | warm, ordinary, funny | #C9A66B, #7A4B2A | #F2E2B8 | 4500K morning, 5600K office |
| 3 The engine | 08-10 | rising, gold and glass | #E0B04A gold, #2B3A55 | #FFF1C9 | 2800K to 5000K growing |
| 4 The twist | 11-14 | hush, then release | #0E1220, #F6C56B lanterns | #FFFFFF | 2400K practicals only |
Rule: every frame has one warm light source against a cool ambient. Max 5 colours per frame.

## Camera language
- Lens 28 mm (establishing), 40 mm (story), 65-85 mm (details). Sensor: Super35 equivalent. Aperture f/2.0 to f/2.8; focus is pulled to the thing being named.
- Every shot has an eased move (smoothstep 0-1): dolly-in = tension/intimacy, crane-up = release, orbit = discovery, lock-off + rack focus = comedy. Handheld sway 0.015-0.03 m only on ordinary-life shots (05-07).
- Framing: rule of thirds, leading lines to the subject, foreground element in front of the lens in 70% of shots (fence, door frame, plant) for depth.
- Cuts land on the spoken word (`[cue]`), preceded by 0.1 s, 0.2 s dissolve; hard cut allowed for the joke at 07 and the callback at 14.

## Lighting vocabulary
Physical sky/HDRI for ambient; one key; one cool rim from behind; every practical (window, lamp, headlight) is a real light with the colour temp above; volumetric haze 0.008-0.012 density on exteriors; contact shadows soft (area light >= 1.5 m). Bloom and film grain in the encode.

## Animation principles
Anticipation, ease in/out, overlap, secondary motion. Things that move: lamp warming (01), vault door (04), phone flip (07), page turn/ink (08), coin towers growing (09), lanterns rising (12), window light going out (14). Spring/settle on props; no linear motion.

## Render spec
Cycles, 1080x1920, 24 fps, AgX Medium High Contrast, OIDN denoise, motion blur shutter 0.5, final 160+ samples with adaptive threshold 0.01 (GPU machine); draft 360x640 / 16 samples. Encode CRF 16 with `kit.GRADE`. Every clip is a straight 24 fps H.264 file named `projects/es02/media/<shot><letter>.mp4`.

## Hard rules
No real faces or likenesses (people are never shown: hands, silhouettes, empty chairs only). No logos or readable brands (generic cups/bags/cars badge-less or period-correct plain). Real places depicted accurately from sources in the briefs. Every number on screen matches `research.md`.
