# es06 production plan: sets and video in full

Decisions (owner, 8 Dec): script approved; Kuina hosts. Owner voices and merges `voice/NN.mp3` to main.
**Voices must be made from the NEW `voices.ps1` / `termux.sh` (14 shots, regenerated after the script grew). Older copies are stale.**

## 1. The video at a glance
- 9:16 Reel, style `pop`, orchestra score (`score.md`), Brian narrates (+15%), Emma asks (+34%), Kuina on screen.
- Full script 104 s; the renderer drops the three `[low]` shots (07 car at gate, 12 November, 13 investigation), leaving **87 s** (limit 90). Part 2 not needed.
- Tone: astonishment at the how; the conviction is for killing a person; no admiration for the escape.
- Care: no faces, no names, the daughter is never shown (coats, chairs, doors only); the mother is not named. Pictures are depictions of a generic prison, **never claimed to be Haren**.

## 2. Two routes for the pictures
| | A. Illustrated (ships today) | B. Realistic Blender (upgrade) |
|---|---|---|
| Look | our own soft-lit illustrations, `dusk-colour` palette, as `projects/es04/illustrations/make.cjs` | Eevee, PBR, physical sky, DOF, AgX, grain (`docs/DESIGN.md`) |
| Where | cloud session, about 1 to 2 h | owner's laptop, several hours |
| Status | **recommended for the 48-hour deadline** (a recorded exception to the Blender hard rule, per `plan.md`) | briefs in section 3 are complete so building can start at once; stills replace route A by file name (`img/NN.png` to `NN.jpg`) with no script change |

Do A now. Post. Then B for the hero shots only (01, 04, 06c, 08, 10, 11) if the owner wants a v2.

## 3. Set design briefs (each as its specialist)
Dimensions are design values for a typical modern prison, **not measurements of Haren**. Facts used from `research.md`: opened 2022, Belgium's largest, 19 buildings, over 1,000 inmates (F10); car found in Couvin ~115 km south, 90 min later (F7).
Palette (all sets, dominant / accent / contrast): cool slate-blue dusk / warm amber practical / one muted coral for the "clothes" story objects. Shape language: hard rectangles, repeated doors (institutional, tense).

| Set | Specialist | Shots | Plan and elevation (m) | Materials | Props (25+ for the hero; at least 8 for inserts) | Light and camera |
|---|---|---|---|---|---|---|
| **S1 Corridor and cell** | Architect | 01, 01a | corridor 2.4 wide, 2.7 high, 30 long; steel doors 0.9 x 2.1; cell door 0.8 x 2.0 with 0.4 x 0.15 window; one door left open | polished sealed concrete, painted CMU (pale grey-green), stainless | ceiling grilles, cameras, door numbers, floor line, mop bucket, key cabinet, fire sign, scuffs on kick plates | cold fluorescent strip key, warm daylight spilling from the open door; 28 mm, f/4, slow push to the open door |
| **S2 Visiting room** | Interior designer | 04, 04a, 04b, 05, 05a, 01b | 3.5 x 4.5 room, table 1.2 x 0.8 x 0.75, four chairs (seat 0.45), one window 1.2 x 1.0, door 0.9 x 2.1 with glass slit | laminate table, vinyl floor, painted wall, fabric chairs | four chairs (two pulled out), two folded clothing piles (one grey sweatshirt, one pale hooded jacket), paper cups, child drawing, wall clock, camera dome, window blind | soft daylight from the window, warm lamp spill; 35 mm f/2.8; arc to the occupied chair; **no people** |
| **S3 Security lobby and exit** | Architect | 02, 06, 06a, 06b, 06c, 14 | desk 2.4 long, 1.1 counter; monitor bank of 4; sliding exit door 1.6 opening, glass; clock 0.4 dia at 13:30 | brushed steel, frosted glass, grey laminate | monitors showing hallways, badge reader, tray, two identical jackets on hooks, key hooks, intercom, log book, visitor lockers, door-open lamp | cool interior, warm daylight outside the door as the reveal; 40 mm, push through the open door; hooks callback in 14 |
| **S4 Control room** | Interior designer | 10a, 11 | 5 x 6 m, 6 monitors on a curved desk, one chair pushed back | carpet tile, dark laminate | screens with floor plans and door states (no readable text), headset, cold coffee, keypad doors, wall map | screen glow only, cyan rim; 50 mm f/2; slow pull-out from the empty chair |
| **S5 Prison complex at dusk** | City planner | 10 | 19 blocks around a ring road (we show 8), perimeter wall 5 high, lit courtyards | render of concrete, wet tarmac, sodium lamps | towers, fence, car park, perimeter lamps, a distant car, birds, road markings | blue hour with warm windows; crane down from a high angle |
| **S6 Road and car** | Vehicle designer + planner | 07, 07a, 08, 08a | motorway lane 3.5, shoulder 3; generic hatchback (not a real model), 4.1 long; small-town street with kerb and shutters | wet asphalt, painted lines, car paint with grime | tail lights, wiper streaks, road signs (blank), distant trucks; abandoned car with door slightly ajar | dusk, red tail-light streaks, 55 mm tracking from behind; 08a locked off |
| **S7 Small desks** | Prop designer | 01b, 03, 03a, 03b, 12a, 13, 13a | all inserts 1:1 scale on a table | wood, paper, brass, glass | courtroom bench with closed folder and gavel; doctor's desk with notepad and lamp; wall calendar; case file stack; folders | one practical lamp; 85 mm, f/2; push-ins |
| **S8 Map and notice board** | Prop designer | 08b, 09 | cork board 1.2 x 0.9, blank silhouette poster, road map with marker | cork, paper | pins, string, blank posters, tape | flat top light; slow zoom; card text lands on "most wanted" |
| **S9 Kuina (host)** | n/a | 01, 02, 14 | bust overlay lower third, safe area clear of captions | from `hosts/kuina/dress.png` | `tight`, `point`, `nod` poses | pop captions stay in the middle third |

Blender naming: `essay/blender/sets/<set>.design.md` (copy these rows when route B starts; `render.py` refuses TODOs).

## 4. Shot-by-shot direction (engine ids = timing.json keys)
| Id | Words (cue) | s | Picture | Move | Host | Music / sfx |
|---|---|---|---|---|---|---|
| 01 | "A convicted murderer just walked out" | 0.9 | S1 corridor, open door | push | tight, tag BRUSSELS · SUNDAY | sneaky enters |
| 01a | "murderer" | 5.3 | cell door | push | - | - |
| 01b | "her daughter's clothes" | 2.6 | hooded jacket on chair | push | - | - |
| 02 | "Wait. How does that even work?" | 3.3 | empty doorway, daylight | push | point | Emma voice |
| 03 | "She's forty-four" | 2.3 | courtroom bench | push | - | tension |
| 03a | "psychiatrist" | 8.3 | doctor's desk | push | - | - |
| 03b | "thirty years" | 1.9 | calendar | pull | - | - |
| 04 | "Her boyfriend and two daughters" | 1.7 | visiting room | pan right | - | src chip AP, 7 Dec |
| 04a | "two daughters" | 5.0 | four chairs, two pulled out | push | - | - |
| 04b | "private room" | 2.1 | closed door | push | - | - |
| 05 | "she swapped clothes" | 4.8 | two folded piles | push | - | - |
| 05a | "stayed behind" | 3.1 | grey sweatshirt on chair | hold | - | - |
| 06 | "Meticulously planned" | 0.6 | security desk | push | - | riser |
| 06a | "meticulously planned" | 4.1 | clock at 13:30 | push | - | - |
| 06b | "very much alike" | 5.4 | two identical jackets | push | - | - |
| 06c | "already open" | 1.7 | exit door sliding open | pull | - | - |
| 07, 07a | boyfriend (low, dropped) | - | car at gate | - | - | - |
| 08 | "Ninety minutes later" | 4.8 | car on wet motorway | push | - | drama + boom |
| 08a | "Couvin" | 1.7 | abandoned car | push | - | - |
| 08b | "French border" | 4.1 | road map | push | - | - |
| 09 | "most wanted" | 4.9 | notice board + card | push | - | - |
| 10 | "Here's the awkward part" | 3.4 | prison at dusk | pull | - | wonder |
| 10a | "high-tech" | 5.3 | control room | push | - | - |
| 11 | "A union leader" | 9.6 | empty guard chair | push | - | - |
| 12, 12a, 13, 13a | November / investigation (low, dropped) | - | - | - | - | - |
| 14 | "Would you have spotted the swap?" | 9.3 | jackets on hooks | hold | nod | sneaky returns; sign-off line |

Rules applied: one idea per picture; the picture lands on the cue word; vary scale (wide, insert, wide); callback (jackets in 06b and 14); rest on the final hold.

## 5. Sound
- Orchestra from `score.md` (6 cues, hits: riser 0:36, boom 0:52); -21 LUFS bed ducked under the voice; whoosh on every cut; final master -16 LUFS.
- Voices: Brian +15%, -2 Hz narration; Emma +34%, +1 Hz for shots 02 and 14. Both voice scripts are in this folder.

## 6. Captions and UI
Style `pop`, word by word, middle third, large; chips `[tag]`, `[src]` and one `[card]` (MOST WANTED); host bust never over a caption; checked at phone size for every shot.

## 7. Timeline today (deadline: mid-afternoon SAST, Tue 8 Dec)
| # | Step | Who | Done when |
|---|---|---|---|
| 1 | Re-check the story: `node essay/tools/news.cjs 12 "Lancini arrested OR caught"` | me, just before render | no recapture (last check: none); if caught, rewrite "The hunt" |
| 2 | Make voices from the new `voices.ps1` / `termux.sh`, merge to main | owner | `voice/01..14.mp3` on main |
| 3 | Put `hosts/kuina/` on the render machine (private repo `v_me`; not in this repo) | owner | `hosts/kuina/dress.png` exists |
| 4 | Pull main, write `illustrations/make.cjs`, render 28 pictures (14 shots + cues, 9:16 safe) | me | `img/*.png`, `essay check` clean |
| 5 | `bash orchestra/fetch.sh`, then `node essay/essay.cjs render es06 --vertical-only` | me | `out/es06-9x16.mp4` |
| 6 | Contact sheet at phone size, loudness -16 LUFS, no face, no name | me | checklist ticked |
| 7 | `node essay/essay.cjs kit es06` (captions, pinned comment with sources and the time checked, hashtags `#KuinasNeighbourhood`, cover) | me | `kit.md` |
| 8 | Owner posts; I re-check the story once more beforehand | owner | posted |

## 8. Risks
- Host files are private: without them there is no Kuina. Fallback: render hostless (remove the three `[host]` lines).
- Voices not merged in time: silent render only for review, not for posting.
- Story moves (arrest): rewrite shots 08 to 09 and the card; update `research.md`.
- Sources for the first comment: `research.md` (AP via ABC Australia and ABC7, Al Jazeera, ABC Australia); spokesperson and union lines are their words.

## 9. Review checklist (before posting)
- [ ] Picture matches the word at every cut (`essay check`: no SYNC lines)
- [ ] No face, no name, daughter never shown; mother not named
- [ ] Only facts in `research.md`; claims attributed
- [ ] 90 s or less; captions inside safe areas; readable on a phone
- [ ] -16 LUFS; score ducks under voice
- [ ] First comment has sources and the time the facts were checked
