# Production design: every environment is designed before it is built (hard rule, every video)

Nothing is modelled until its design brief (`essay/blender/templates/design-brief.md`, saved as `essay/blender/sets/<set>.design.md`) is complete. `render.py` refuses a set whose brief still contains "TODO".
We work as the specialist who would design the real thing:

| What is on screen | Think and work as | Must be in the brief |
|---|---|---|
| A building outside | **Architect** | the real style/era/region, a site plan and elevations with real dimensions, roof type and pitch, a window and door schedule, materials per surface, how it sits on its lot (setbacks, path, driveway, trees) |
| A room | **Interior designer** | a floor plan with furniture drawn to real sizes, circulation, focal wall, material and colour schedule, layered lighting, personal props that say who lives there |
| A street, neighbourhood or city | **City planner** | street grid and widths (lane 3.5 m, sidewalk 2 m), block and lot sizes, building heights and uses, street furniture spacing, signage, traffic, trees, era-correct details |
| A car, plane, boat, machine | **Vehicle/industrial designer** | the real model or a real-world reference, true dimensions (wheelbase, track, height), silhouette and stance, panel lines, glass, lamps, wheels and tyres, paint and wear |
| A garden, park, landscape | **Landscape architect** | layout of paths, beds, trees by species and size, season, ground cover |
| A hero object | **Prop designer** | real dimensions, materials, wear, how it is held/used |

## Method (in order)
1. **Research the real thing** (research-desk rules). A real place, era or model beats invention. Record the facts and sources in the brief.
2. **Write the brief** (all 8 sections). The plan and elevations are numbers in metres from `essay/blender/dims.py`, not guesses.
3. **Gather assets**: free CC0 first (`essay/blender/assets.py`: Poly Haven HDRIs, PBR textures, props; ambientCG textures). Build only what does not exist. Credit ids in `projects/<id>/image-credits.md`.
4. **Block out** at real scale, then check proportions from two angles before detailing.
5. **Dress** the set: at least 25 purposeful props in three depth layers for a hero shot.
6. **Light** to the lighting plan, **frame** to the camera plan, **animate** the beats.
7. **Review** against the checklist at the bottom of the brief, from a phone-sized thumbnail too.
8. Add the finished set, its keywords and the real-world source to `essay/blender/assets.md` so later videos reuse it.

## Quality bar
Realism where the story is factual (a real house looks like that house); stylisation only when the video's style calls for it, and then consistently. If a result looks like primitives, flat colours or a single light, it is not finished.
Honest limit: the studio-grade look needs assets and compute a CPU container does not have; final renders go to a GPU machine.

## Laptop budget (render machine: NVIDIA 2 GB VRAM, 12 GB RAM, i7 10th gen)
Keep every set renderable in 12 GB RAM and, for GPU use, under about 1.5 GB VRAM: textures 2k maximum, HDRI 2k, heavy assets (house, car, tower) instanced once, tris under the request budget, volumetrics thin. Default engine is **Eevee** on the GPU (`--engine eevee`, 24 fps native, 1080x1920); Cycles is the fallback (`--engine cycles`, CPU). Always render resumable (`use_overwrite = False`) and measure s/frame before queuing a whole video.


## Render engine and realism (hard rule)
All Blender renders use Eevee. Realism checklist per shot: true scale, bevels on every hard edge, roughness/bump variation, wear and dust, asymmetry, physical sky or HDRI, ray-traced reflections, fast GI, soft shadows, thin volumetrics, DOF with a real lens and f-stop, motion blur, AgX plus grain.
