# The Trajectory engine: full development plan

Companion to `docs/LONGFORM.md` (the channel plan). This document is the build plan for everything the weekly 10 to 20 minute videos need, including things not yet asked for. Written 9 Dec 2026. Update the **Status** column in section 13 as work lands.

**Where it runs:** all building, testing and rendering happens in the owner's local laptop session (owner rule, 9 Dec 2026). The cloud session only plans and researches. Treat every 'smoke test in the cloud' mentioned below as a local test; keep media off git and off the cloud to save data.

## 0. Goals, limits and design principles
**Goal:** one command-driven pipeline that takes a topic on Monday and produces a researched, fact-labelled, voiced, scored, rendered, captioned, packaged video by Sunday, with a teaser short and cut-downs, in about 10 to 14 hours of the owner's time. The tools must also make video 20 cheaper than video 1.
**Hard limits (from the project):** the owner's laptop does all Eevee rendering (MX330: 3.4 s a final drawing; the cloud container cannot run Eevee, only Cycles previews and `check` runs); the cloud container does research, scripting, tooling and QA; text goes through git, big files (frames, audio, video) stay on the laptop; project drive is large-file-hostile (NTFS, ~15 GB free), so storage is a first-class concern.
**Principles**
1. **Truth first.** No claim reaches the screen without a label and a source in the data model, not just in the prose.
2. **One source of truth per video:** `video.json` (compiled from `script.md` + `research.json`). Everything downstream reads it; nothing parses prose twice.
3. **Idempotent and resumable.** Every stage can be re-run; outputs are keyed by content hash; a crash costs minutes, not hours.
4. **Check before you render.** Every error that can be caught in text is caught before the 3-hour render.
5. **Reuse beats rebuild.** Sets, cameras, charts, music cues, cards and templates are a library; each video should add to it.
6. **Shorts keep working.** The existing `essay.cjs` pipeline is not broken; the new engine shares modules and reuses its look, parser pieces and orchestra.
7. **Plain files, no servers.** Node and Python scripts, JSON/Markdown/CSV, git. No database, no services to keep alive. (A web dashboard is optional later.)
8. **Honest about uncertainty,** in the product and in the tools: estimates show ranges; Claude cannot hear audio or see Eevee, so the plan always has an owner review step.

## 1. Where we start (audit, Dec 2026)
| Piece | State | Reuse or change |
|---|---|---|
| `essay/essay.cjs` (512 lines: parse, check, plan, render, kit) | Built around 90 s vertical Reels; dense one-line parser; images as files; 1080p 16:9 render exists but untested for long videos | Extract a `core` (parser, timing, check rules) and add a long-form front end; keep shorts working |
| `orchestra/` (VSCO samples, 8 moods) | Works; one mood per cue; fixed length cues | Extend to long-arc composition, leitmotifs, a speculation mood, stems, loudness control |
| `essay/blender/` (kit, helpers, stills, animate, project loader, queue.py) | Vertical-only cameras; per-project scenes; 3.4 s/drawing; queue is 19 lines | Horizontal cameras, set library, data scenes, real render queue |
| `essay/media-kit.cjs`, `capture.cjs`, `docs/MEDIA.md` | Manual Termux flow for licensed media | Automate ingest, credits, licence database |
| `essay/tools/news.cjs`, `docs/STORIES.md` | Headlines only | Full topic scanner and scoring |
| `essay check` rules (SYNC, SPEECH, MUSIC, pacing) | Good for shorts | Add long-form and truth-system rules |
| Voices via Termux `voices.ps1` | Works (Edge TTS voices) | Batch by chapter, pronunciation dictionary, QC |
| Missing | Research data model, claim system, long timeline, chart builders, packaging, analytics, ledger, release gate | Everything below |

## 2. Architecture
```
 topic scan -> research.json -> script.md -> video.json -> assets -> renders -> assembly -> package -> publish -> analytics
   (A)          (B)            (C,D)         (compile)     (E,G,H)    (G,K)      (F)         (J)       (J)       (L)
                         gates (M) between every stage;  library (N);  orchestration (O) over all
```
**Repo layout (new, additive):**
```
traj/                       the engine (Node + Python), shares code with essay/
  cli.cjs                   `traj` command (also `./traj`)
  core/                     parser, schema validation, hashing, timing, paths, logging
  topic/  research/  script/  truth/  voice/  timeline/  visual/  audio/  captions/  package/  analytics/  qa/  library/  workflow/
  schemas/*.json            JSON Schemas for every data type (section 5)
projects/<id>/              one folder per video, same as now
  topic.md  research.json  research.md  script.md  video.json  score.md
  voices/  assets/  frames/  out/  package/  analytics/  qa/  state.json
library/                    shared across videos (text in git; heavy files local)
  sets/  cameras/  charts/  cards/  music/  sfx/  fonts/  brand/  glossary.json  pronunciations.json  sources.json  licences.json
docs/PREDICTIONS.md  docs/CORRECTIONS.md  docs/TRAJECTORY_ENGINE.md  docs/LONGFORM.md
```
**State machine per video (`state.json`):** `picked -> researched -> outlined -> scripted -> checked -> voiced -> scened -> drafted -> rendered -> assembled -> packaged -> reviewed -> scheduled -> live -> reviewed(7d) -> archived`. Each transition is gated by checks (section M) and recorded with a timestamp, so `traj status` shows exactly where the week stands and what is blocked.
**Content-hash cache:** every artefact (voice line, picture, clip, mix) is named by a hash of its inputs (script text, scene code, camera, seed, settings). Change one sentence and only that voice line, those pictures and the affected mix segment rebuild.

## 3. Workstreams (what to build, in detail)

### A. Topic intelligence (Monday's job in 15 minutes)
- **Sources:** news RSS (BBC, Reuters via public feeds, AP via syndicators, The Verge, Ars Technica, Wired, TechCrunch, MIT Tech Review, Nature News), Hacker News API, Reddit (hot, rising) via public JSON, YouTube trending and search suggestions (public pages; no key needed for suggestion API), Google Trends rising (via RSS/daily trends feed), Wikipedia current events, GitHub trending, arXiv listing counts, policy trackers (UK Parliament, EU, US Congress feeds), company filings (SEC RSS), CVE/security feeds, app store charts. Each source is a small adapter with a cache and a rate limit; one failing source never fails the scan.
- **Clustering:** group items about the same event (title/keyword similarity + shared entities), count distinct outlets and total engagement per cluster, track growth hour over hour.
- **Scoring:** the six criteria in `docs/LONGFORM.md` section 5 as computed + manual sliders. Output a ranked table (`topic/scan-YYYY-MM-DD.md`) with the score breakdown, the best existing explainers (title, channel, views, age, what they miss), controversy and risk flags, and "forecastability" (are there scheduled dates, votes, launches, earnings in the next 12 months).
- **Competitor and gap view:** top 5 existing videos for each candidate (title, views, upload date, length) and a one-line "gap" the owner can accept or reject. Titles that already have a perfect video score lower.
- **Watchlist and calendar:** a list of slow-burn stories (elections, launches, court dates, standards deadlines, earnings, conferences, regulatory deadlines) with dates, so the channel can publish a day before a known event; `traj calendar` shows the next 90 days.
- **Evergreen bank:** topics tagged evergreen with a "freshness" decay so the banked video stays current.
- **Dedup and memory:** every picked and rejected topic is recorded (`docs/STORIES.md` stays the human log; `library/topics.json` is the machine copy) so we never repeat a topic by accident or forget a follow-up.
- **Command:** `traj topic scan`, `traj topic show <n>`, `traj topic pick <n>`.

### B. Research system
- **`research.json` schema:** `sources[]` (key, url, title, outlet, date, tier 1-4, archived-url, retrieved-at, paywalled?), `facts[]` (id, text, label FACT/REPORTED/ANALYSIS, source keys, date of event, confidence), `quotes[]` (verbatim text, speaker, role, source key, date, context line, verified-against-primary?), `numbers[]` (value, unit, date, source, is_forecast, comparable baseline), `timeline[]`, `precedents[]` (what happened, when, outcome, source), `actors[]` (organisations and people with role, never private individuals), `counterarguments[]`, `open_questions[]`, `corrections[]`.
- **Gates:** FACT needs 2 independent sources or a primary document; REPORTED needs 1 credible source; every quote needs a speaker, date and source; every number needs unit, date, source; the "steelman" and "precedents" sections must be non-empty before scripting.
- **Source archiving:** each URL is saved to the Wayback Machine (or stored as text and a screenshot) so the evidence still exists if a page changes or disappears; the video description links the archived version.
- **Source quality database** (`library/sources.json`): outlets with a tier, bias notes, track record, past corrections found; used to rank the list in the description and to warn when too many facts rest on one outlet.
- **Primary-source finder:** helpers for official documents (legislation.gov.uk, congress.gov, EUR-Lex, SEC EDGAR, court dockets, arXiv, company blog posts, press releases, standards bodies). The script must prefer these to commentary.
- **Claim extraction:** after scripting, extract every factual sentence and match it to a fact id; unmatched sentences are flagged (the main defence against invented facts).
- **Recheck on release day:** `traj research recheck` re-fetches the top facts' sources and flags changed text, new corrections, retractions, or news after the research date.
- **Interview or reaction material (future):** quote requests, permissions log, off-the-record handling (none for now).
- **Web fetching in the cloud container uses the web-fetch agent and WebSearch;** the research brief templates live in `traj/research/templates/`.

### C. Script language and compiler
**Front matter:** `format: long`, `limit`, `target`, `series`, `labels: on`, `music`, `voice map`, `thumbnail`, `topic id`.
**New directives (additive to the shorts language):**
| Directive | Effect |
|---|---|
| `# Chapter title` | chapter card, YouTube timestamp, music cue anchor |
| `[claim fact\|reported\|analysis\|spec id]` | labels the next sentence; draws the tag; links to a `research.json` id |
| `[evidence YYYY-MM \| source key \| text]` | evidence card with date and source chip |
| `[meter n \| counter-signal]` | signal meter for a speculation; needs 3 evidence cards before it |
| `[scenario near\|mid\|far \| title]` | opens a scenario block with its own meter and timeframe |
| `[ask]` | Emma's interjection (different voice, picture, small speaker tag) |
| `[recap]` / `[callback id]` | recurring structures that reuse earlier pictures |
| `[chart type \| data file \| title]` | data scene from `library/charts` |
| `[map ...]`, `[timeline ...]`, `[compare a \| b]` | maps, timelines, scale comparisons |
| `[quote] SPEAKER \| "words"` | existing, with a verified-source check |
| `[footage file \| in-out \| credit]` | licensed clip with credit |
| `[screen file \| crop]` | screenshot or document with highlight box |
| `[define term \| meaning]` | glossary pop-up (also adds to `library/glossary.json`) |
| `[pause n]`, `[beat]`, `[sfx name]`, `[music mood \| intent]`, `[say voice:... rate:... pitch:...]` | existing |
| `[sponsor]` / `[disclosure ...]` | future-proof slots, off by default |
| `[end]` | end screen block (last 20 s) |
**Compiler output (`video.json`):** shots with time, text, speaker, label, claim id, pictures (cues), music cue, sfx, overlays, chapter, source chips; plus a warnings list. It is the contract every other module reads.
**Lint rules (`traj check`):** every sentence has a label (or inherits one), every FACT/REPORTED links to a research id, every SPECULATION has 3 evidence cards, a counter-signal and a meter, no "will" in a sentence labelled FACT about the future, no unlabeled numbers, quotes match research verbatim, word and time budget (10 to 20 min), pacing (a picture change every 3 to 6 s, a pattern break every 30 s, Emma every 60 to 120 s), no sentence over 28 words, reading-ease score band, repeated phrase and filler detection, rule-of-three overuse, sources named on screen when a number appears, SYNC rule for long form (every named keyword has a picture), speech rules (existing), banned-claims list (medical, legal, investment advice; named living persons accused of crimes), sensitive-topic flags, music rules (cue at every chapter and speculation, arc coverage), and `SUBSTITUTE` coverage.
**Templates:** `traj new <id> --template explainer|forecast|postmortem|history|called-it|teardown|debate` generating an outline with the chapter structure and prompts to fill, so no video starts from a blank page.
**Dev notes:** the parser must be a proper tokenizer (not a regex per line like `essay.cjs`), with line numbers in every error, so a 2,000-word script is debuggable. Round-trip tests protect it.

### D. The truth system (the channel's signature)
- **Labels** (FACT, REPORTED, ANALYSIS, SPECULATION) as data on every sentence; renders a 3-letter tag in the series style, with the colour system in LONGFORM.md.
- **Signal meter (1 to 5):** rubric file `library/meter-rubric.md` with examples per level so scoring is consistent; compiler refuses a meter without evidence; display shows five dots plus a short phrase ("Prototypes exist", "Law proposed", "Already starting").
- **Evidence cards:** dated, sourced, colour-coded for/against; reusable components with 3 sizes.
- **Scenario blocks:** near (≤12 months), mid (2 to 5 years), far (5 to 15) with a probability band (not a false-precise number): "unlikely / possible / likely / very likely", mapped to ranges documented in the rubric.
- **"What would change our mind":** required section, with 2 to 3 observable signals and a date to check.
- **Prediction ledger:** `docs/PREDICTIONS.md` plus `library/predictions.json` (id, video, date, claim, scenario, band, resolve-by date, resolution criteria, status open/hit/miss/partial/expired, evidence for resolution). `traj ledger due` lists items to review; `traj ledger report` draws a calibration chart (are "likely" predictions right about 70%?). A quarterly "We called it / we missed it" template reads straight from the ledger.
- **Corrections:** `docs/CORRECTIONS.md` and `traj correct <video> <claim>`: updates the data, regenerates the pinned comment and description note, and creates a correction card for the next video. A visible corrections policy appears on the channel page.
- **Confidence language guide** for the script writer: fixed phrases per label and per band, so tone is consistent (and an automatic scan for hedge-words that blur labels).
- **Source-credit overlays** (the chip with outlet and date) driven from the data, never typed by hand.

### E. Voice
- **Voices:** Brian (narrator), Emma (questions); a role table in front matter so a future guest voice or quote reader is one line.
- **Batching:** `traj voice plan` writes `voices.ps1` and `termux.sh` per chapter (100 to 180 lines per batch), each with a manifest of expected file names; `traj voice ingest <zip>` verifies counts, durations, silence and clipping, and names missing lines.
- **Pronunciation dictionary** (`library/pronunciations.json`): names, brands, acronyms, numerals (years, currencies), units, with SSML phoneme or respelling; automatic substitution at plan time; owner adds new entries from listening notes.
- **Delivery control:** per-sentence `rate`/`pitch`, pause rules by punctuation and by label (a half-second pause before SPECULATION; faster on lists), emphasis words, breath gaps; SSML where the voice supports it.
- **QC:** duration vs expected (words/rate), leading and trailing silence trim, loudness normalise per line, detect clipping, compare transcript to script (if a local speech-to-text model is available, e.g. whisper.cpp; otherwise skip and rely on listening), flag takes that differ from the median pace.
- **Retake loop:** `traj voice redo <line>` regenerates one line; the cache hash invalidates only the affected timeline segment.
- **Own-voice option** (future): the owner's recorded voice with the same QC chain.
- **Disclosure and rights:** a record of the voice service terms and a standard description line.

### F. Timeline and edit engine
- **EDL (edit decision list):** `timeline.json` built from `video.json`: tracks for voice, music, sfx, picture, overlays, captions; every item has start, duration, source hash, fade, ease.
- **Long-form timing:** picture durations follow the words (cue times from the voice files, not estimates); minimum 3 s, maximum 8 s for a hero shot; automatic hold or slow push to fill; "breather" shots with room tone between heavy chapters.
- **Transitions library:** hard cut (default), whip, dissolve, dip to black for chapter changes, match cut helper, J and L cuts (audio leads or lags picture) for the podcast feel.
- **Overlays:** chapter cards, lower thirds (source chips), claim tags, meter, evidence cards, quote cards, counters (numbers that tick up), progress bar for long chapters, a subtle watermark; all on a 16:9 safe-area grid (title-safe 90%) and checked against important picture regions.
- **Emma layer:** small speaker tag and question card; consistent placement; sound sting.
- **Chapter system:** timestamps exported to the description and to a `chapters.txt`; chapter thumbnails for playlists.
- **Assembly with ffmpeg:** filter-graph generated from the EDL, rendered in segments (per chapter) and concatenated, so one change re-renders one chapter; 1920x1080 25 fps (or 30 fps if analytics say so), CRF 18, AAC 320 k, faststart; 9:16 teaser built from the same EDL with vertical re-framing rules.
- **Preview:** `traj preview` builds a low-res (640x360) full cut in minutes for the owner's pacing review before final renders.
- **Fallbacks:** if ffmpeg is broken on the laptop (known issue in CLAUDE.md), the tool detects it and prints the exact fix.

### G. Visual systems
**G1. Horizontal Blender pipeline**
- `cam()` gains `aspect="16:9"` (sensor fit horizontal, 36 mm wide); `project.py` and `animate.py` profiles: draft 640x360 8 samples, final 1280x720 16 samples, upscaled 1920x1080; the `--project` mechanism stays. Both aspects from one scene: the set defines a **camera pair** (16:9 and 9:16) so the teaser reuses everything.
- Eased camera move library extended: push, pull, pan, tilt, arc, crane, rack focus, dolly zoom, handheld, parallax slide; per-move presets for 16:9.
- Depth of field and motion-blur policy per shot class (hero shots: DoF; data scenes: crisp).
**G2. Set library (the big time saver)**
- Catalogue (`library/sets/index.json`): id, name, design brief path, build function, dimensions, camera presets (name, lens, position, aim, 16:9 and 9:16), prop slots (screens, posters, signs can be changed per video), light rigs (day, dusk, night), tags, render cost, last used.
- **Core sets to build in the first six weeks (each with a design brief):** control room, server hall, data centre aisle, home office, phone desk, boardroom, parliament and committee room (exists in es07), newsroom, lab, factory floor, city street at dusk, courtroom, hospital corridor, airport hall, classroom, street market, stock exchange floor (generic), orbit/space scene, ocean/shipping lane, farmland and power grid. Each is designed once, parametrised for variants.
- **Props library:** screens with changeable generic content, documents, folders, phones (existing), laptops, servers, cables, drones, robots (generic, faceless), vehicles, sign blanks, banknotes, graphs-in-a-room.
- **Search:** `traj sets find "server"`; `traj sets preview <id>` renders a Cycles contact sheet of every camera preset; `traj sets add` scaffolds a brief and a build file with the 8-section template.
- **Design briefs** remain mandatory (CLAUDE.md); the library tool refuses a set without one.
**G3. Data scenes (the signature visual)**
- **Chart builders in 3D** (`kit.py` and a new `charts.py`): bars rising from a surface, lines drawn as light trails, area fills as translucent glass, stacked slabs, pie as a tiered disc, scatter as floating spheres, treemap as city blocks, heat as glowing grid, waterfall, Sankey as flowing ribbons, gauge/meter dials, radar; axis, ticks, labels in a real font, units, source chip; animate in with eased growth; camera moves along the data.
- **Maps:** country and region polygons from Natural Earth (public domain), extruded; routes as arcs; pins; heat; satellite style; camera fly-throughs. Cached geometry in `library/geo`.
- **Timelines:** a physical timeline (track with dated blocks) the camera travels along; used for "how we got here".
- **Scale comparisons:** objects at true size side by side (a datacentre vs a football pitch, a phone vs a pile of notes) with the numbers; a miniature-diorama style.
- **Number counters and tickers:** 3D text counting up with units.
- **Data pipeline:** `[chart ...]` reads CSV/JSON from the project (`assets/data/`); the research.json `numbers[]` can feed charts directly; every chart displays source and date; a lint blocks axes that mislead (truncated baseline without a marker, mixed units, a forecast not styled as a forecast: dashed, amber).
- **Style rules:** one colour per series for the whole video; amber only for speculation; red only for alarm; no 3D tricks that distort values.
**G4. Cards and typography**
- A card renderer (Blender or a Python/Skia-like renderer) for chapter cards, quote cards, evidence cards, claim tags, meter, lower thirds, end screens, thumbnails; fonts in `essay/fonts` with a brand kit (colours, spacing, motion) in `library/brand/`.
- Cards are data-driven so the same component renders the video version, the teaser version (vertical) and the thumbnail.
**G5. Footage, screenshots, documents**
- `traj media brief` writes the media shopping list from the script (what is needed, where, licence); `traj media ingest <zip>` adds files with licence, author, URL, date and credit to `library/licences.json`; contact sheets; automatic on-screen credit; clips trimmed to a max length per source; slow push/pan with a safe crop; screenshot tooling to annotate (highlight box, redaction blur for personal data, arrows), and **document callouts** (zoom on a paragraph of a law or filing, with the page visible).
- Sources: Wikimedia Commons, Openverse, NASA, ESA, NOAA, USGS, Library of Congress, Internet Archive (public domain), Pexels/Pixabay-type CC0 where licence permits, official press kits when terms allow, Getty (licensed via the connected account, with confirmation before any license).
- **Never:** AI-generated stills, faces of private individuals, copyrighted news clips beyond fair use with a logged justification.
**G6. Render orchestration (laptop)**
- **Plan from `video.json`:** list of pictures to render with estimated cost (from a measured cost table per set and camera), total hours, per-night schedule.
- **Queue:** `traj render run [--until 07:00]` reads a persistent queue (SQLite-free JSON lines), renders drawings in priority order (hero shots first), writes a per-drawing log, resumes after crash or sleep, honours a time window, and is safe to Ctrl-C.
- **Skip work:** reuse identical drawings (existing), reuse frames across cues that share a set with the same camera, render held frames once, render static scenes as a single frame with a Ken Burns applied at assembly (huge saving for data scenes where nothing moves).
- **Smart levels:** `draft` (360x640 / 640x360, 8 samples) for timing, `proof` (half-size final) for owner review of problem shots, `final`.
- **Monitor:** ETA, drawings per minute, GPU temperature check, memory use (the 2 GB card settings), crash counter, a progress file the cloud session can read after a push; notifies when finished (Todoist task or a plain log).
- **Thumbnail frames:** a pass renders one still per thumbnail concept at 1920x1080 high samples.
- **Cost learning:** every render logs seconds per drawing per set; the planner improves its estimates.
**G7. Visual QA (automated and human)**
- Auto: black frames, frozen frames longer than expected, over/under-exposure histograms, clipping, text legibility (contrast ratio), overlap of overlays with the safe area, banding detection, missing-picture check, resolution check.
- Human: contact sheets (per chapter) and the "look at every shot at phone size" rule from CLAUDE.md, adapted to 16:9 laptop and phone sizes.

### H. Audio and music
- **Arc composer:** the orchestra moods exist (calm, glam, sneaky, tension, drama, triumph, island, wonder, none); add **speculation** (slow shimmer, harp/celesta/strings), **history** (low strings, archival warmth), **data** (light pulse, mallets), **reveal** (brass swell), **breath** (sparse). A 15-minute video needs an arc, so the planner builds a score map from chapters and labels: music rises into scenarios, drops out for key quotes, returns on callbacks.
- **Leitmotifs:** each recurring idea (the channel theme, "where we stand", "where it's heading") has a short motif that returns transposed, so the video feels composed, not looped.
- **Stems and ducking:** render music as stems (strings, winds, brass, percussion) so the mixer can duck the busy stems under speech and bring them up in gaps; sidechain-style ducking driven by the voice track; automatic quiet before key statements.
- **Mix targets:** voice at about -16 LUFS short-term, programme -14 LUFS integrated, true peak ≤ -1 dBTP, music 12 to 18 dB under voice, no clipping; the QA command measures with ffmpeg `ebur128` and reports per chapter; the owner listens (Claude cannot).
- **SFX library:** tags ticks, chapter whooshes, card flips, meter rise, number tick-up, notification, camera shutter, page turn, keyboard, server hum, crowd murmur, wind, street, room tone beds; each with licence; `[sfx]` and automatic mapping (every claim tag gets a soft tick, off if too busy).
- **Room tone** under every scene for realism; no dead silence.
- **Audio-only export:** the same mix without picture, with chapter markers, as a **podcast episode** (RSS feed, Spotify and Apple); costs almost nothing and doubles the reach.
- **Sample licence check:** a record of the sample licences (VSCO CC0) in the package.

### I. Captions, accessibility, localisation
- Word-timed captions from the voice timings: `.srt` and `.vtt` for upload (not burned in on the long video), burned-in "pop" style for the teaser.
- Chapter titles and descriptions double as accessible navigation; alt text for key visuals in the description of the community post.
- Colour-blind-safe palette checks (contrast and distinguishability of label colours); never colour-only meaning (labels have text and shape).
- Translation pipeline (future): script → subtitles in 5 languages (human check for key phrases), later dubbed voices; the schema keeps text separate from timing so this is a pure add-on.
- Flesch/CEFR readability report; the target is plain English so non-native viewers follow.

### J. Packaging and publishing
- **Titles:** generator produces 10 candidates under 60 characters from the claim; scored for specificity, curiosity gap without lying, keywords; owner picks three for A/B.
- **Thumbnails:** one Blender frame + 1 to 3 words; 3 concepts per video with a contrast and legibility check (grayscale, small-size preview) and a face-free rule; A/B with Test & Compare.
- **Description generator:** hook, chapters, sources (archived URLs), the prediction summary, corrections note, disclosure (synthetic voice, 3D renders, licensed footage, credits), links, hashtags; length and link rules.
- **Tags, hashtags, categories, language, thumbnails, end screens, cards, playlists** in `package/metadata.json`; the Termux/Studio paste blocks for the owner.
- **Pinned comment**, **community post**, and a **poll** from the scenarios ("Which future is likeliest?").
- **Teaser and cut-downs:** `traj teaser` picks the hook line, the most surprising fact, and the boldest speculation with its meter (a scoring pass over labelled shots), builds a 60 to 75 s vertical edit via the EDL, adds the "Sunday" tag and a Shorts-friendly caption; `traj cutdowns` builds 3 clips of 20 to 40 s from chapter peaks. All use the same pictures re-framed with vertical cameras.
- **Repurposing:** a blog/newsletter post and thread from the script and research (sources included), a transcript page, an audio feed; hosted as a static site (Vercel is connected) with the **source wall** (every fact and link per video), **the prediction ledger** (public), and a corrections page. Public accountability helps trust and SEO.
- **Publishing:** YouTube upload via the Data API is optional (OAuth needed, requested only if the owner wants it); default is a ready-to-upload folder (video, thumbnail, captions, metadata, description) and a checklist. Scheduling with a premiere on Sunday.
- **Release checklist** (`traj release check`): all gates green, loudness in range, captions present, sources archived, disclosure included, final fact recheck done, thumbnail chosen, teaser scheduled, pinned comment ready.

### K. Analytics and learning loop
- **Ingest** YouTube Studio exports (CSV) weekly into `projects/<id>/analytics/`: impressions, CTR, views, watch time, average view duration, audience retention curve (per second), traffic sources, returning vs new, subs gained, comments.
- **Retention mapping:** map the retention curve onto `timeline.json` so drop-offs point to a shot, chapter and claim ("42% left at 3:10, during the history chapter"); a heatmap per chapter; compare with the pacing rules.
- **Experiments log:** each video records what changed (title style, thumbnail, intro length, Emma frequency, music) so effects are attributable; `traj learn` summarises after 4+ videos what works.
- **Topic performance:** which topic types, scores and lengths do best; feed back into the topic scorer weights.
- **Weekly report:** one page on Monday (what worked, what to change, next topic suggestion).
- **Comment mining:** top questions and corrections requests become next-video topics and ledger evidence; a moderation list of recurring errors.
- **Dashboard (optional):** a simple local HTML report.

### L. Companion content and cross-platform
- Teaser short, cut-downs, a still-image carousel of the best evidence cards, a thread/newsletter, an audio podcast; each with a template and checklist; platform specs (Reels, TikTok, Shorts, X, Instagram) in `library/platforms.json`.
- Brand consistency: a single brand kit and a tiny "cover" generator.

### M. Quality gates and test suites
**Gates by stage:** `traj check research|script|voice|scenes|draft|final|package|release`. Each prints PASS, WARN or FAIL, writes a report in `projects/<id>/qa/`, and `traj status` refuses to advance on FAIL.
**Checks:** the lint list in section C; research gates in B; audio loudness and QC in E and H; visual QA in G7; caption sync (words vs audio within 150 ms); chapter timestamps match timeline; no missing credits; licence completeness; every link resolves; no orphan assets; storage headroom; spelling and name consistency; a "does this say anything legally risky" review list (named people, allegations, medical or investment advice, unverified claims about companies); a "does it sound like a person" read-aloud scan.
**Engine tests:** unit tests for the parser, claim linker, label rules, meter rules, timeline math, hashing, cost estimates; golden-file tests (a sample script compiles to an expected `video.json`); a tiny end-to-end smoke test (3-chapter, 60 s video at draft size) that runs in the cloud with Cycles previews and `animate.py check`; regression renders (a handful of key sets compared by image diff after library changes); CI via a GitHub Action running tests on every push.

### N. Assets, storage and backups
- **Storage plan (important):** 15 GB free is tight. Approx sizes: 3,000 final drawings at 1280x720 PNG ≈ 3 to 5 GB; so: render to PNG, assemble per chapter, keep only the assembled chapter clips (≈ 300 MB each) and delete frames after verification; keep a "keep list" of reusable shots; archive finished videos (final MP4, project JSON, thumbnails) to external storage; `traj clean` shows what is safe to delete and how much it frees.
- **Backups:** git for text (scripts, research, briefs, JSON, library indexes), cloud storage or external drive for media; a nightly `traj backup` that creates a manifest; never store secrets or private data in the public repo (the videos repo is public).
- **Provenance:** every asset has a record (source URL, licence, date, checksum); a `traj licence audit` fails the release if any asset lacks a credit.
- **Naming and versions:** content-hash filenames for caches, human-readable names for deliverables, `v1` `v2` for retakes.

### O. Orchestration and the weekly workflow
- **`traj` CLI:** `traj week start` (creates the video folder with the calendar and checklists), `traj status`, `traj next` (what to do now and how long it takes), `traj topic ...`, `traj research ...`, `traj script ...`, `traj check`, `traj voice ...`, `traj scenes ...`, `traj render ...`, `traj assemble`, `traj package`, `traj release check`, `traj publish`, `traj learn`, `traj ledger ...`, `traj correct`, `traj clean`.
- **Task integration:** create a Todoist project "The Trajectory" with the weekly tasks and due times (the connector exists); update tasks as stages complete; calendar entries for Thursday teaser and Sunday release.
- **Handoff between cloud and laptop:** the cloud session does research, scripts, scenes (code), design briefs and QA and pushes to git; the laptop session pulls, runs voices, drafts, finals, assembly; a `HANDOFF` block in `state.json` says exactly what the other side should do next, in the same style as `projects/es06/blender/README.md`.
- **Parallelism:** while renders run overnight, the cloud session writes the next video's research; a scheduled task creates the Monday scan automatically.

### P. Legal, policy and ethics (build into the tools, not just a document)
- Defamation: the engine refuses (or flags for review) sentences that assert wrongdoing by a named person or company without a FACT label with a primary source; right-of-reply note for companies when stories are critical.
- No private individuals; children never named or shown; no medical, legal or investment advice (a standard disclaimer slot, and lint on advice phrasing).
- Elections and sensitive events: neutral wording check, two-sided sourcing; extra delay and review for breaking tragedies; no graphic imagery.
- Copyright: fair-use log (purpose, amount, effect), only short clips, credit always; Content ID risk list; music only from the licensed orchestra samples.
- YouTube policy: synthetic voice and altered content disclosure (the toggle and description line), "reused content" and "inauthentic content" avoidance through original analysis and structure variety, advertiser-friendly wording lint, no misleading thumbnails.
- Privacy and security: no personal data from the repo in outside requests; keys never in the repo; the public repo contains no private material.
- Ethics note in the channel "About": how we label, how we correct, how we use AI voices.

### Q. Extensibility (so you never hit a wall)
- **Segment plugins:** a small API (`traj/plugins/<name>.cjs` exporting `parse`, `validate`, `plan`, `render`) so new things like an interactive-style "choose a future" segment, a debate with two voices, a viewer-question segment, a live reaction card, a quiz, or a recurring "Signal of the week" can be added without touching the core.
- **Series templates:** explainer, forecast, post-mortem ("what we got wrong"), history deep dive, product teardown, policy tracker, "called it" review, interview/roundtable (voices only), "one chart" short, and a Q&A of the month.
- **Theming:** seasonal or topic looks (a lighter palette for science, darker for security) by changing brand tokens.
- **Config:** one `traj.config.json` (channel name, voices, release day and hour, loudness targets, safe areas, label colours, hosts, paths, platform list) so changes are one-line.
- **Versioning:** `video.json` has a `schema` field; migrations written when the schema changes.

### R. Observability and cost
- Structured logs per stage with durations; `traj report` prints time spent per stage across the last 10 videos (where the week actually goes); render cost table; storage trend; failure counts; an error catalogue with fixes (like the Eevee crash notes in the production guide).
- Budget view: hours (machine and owner) and money (none today; Getty licences, domain, hosting later) per video.

## 4. Things you may not have thought of (included on purpose)
1. **Corrections and retractions** as a product feature, with a public page.
2. **Archived sources** so evidence survives link rot or deleted pages.
3. **The prediction ledger and calibration chart**, which become recurring content and proof of honesty.
4. **Audio podcast feed** from the same mix: almost free reach.
5. **A source-wall website** (Vercel): every claim, source and prediction public and searchable.
6. **Release-day recheck** because news moves between Wednesday and Sunday.
7. **Teaser built from labelled shots**: the engine knows which sentences are the boldest speculation or most surprising fact.
8. **Retention-to-shot mapping** so analytics tell you which shot lost people.
9. **Evergreen bank and freshness decay** so a bad week never breaks the Sunday habit.
10. **Pronunciation dictionary** (names and acronyms are the first thing that sounds fake).
11. **Storage and cleanup tools** because 3,000 frames a week will fill the drive within a month.
12. **Render planner and overnight queue** with temperature and memory guards on a 2 GB card.
13. **Comment mining** for topics and for corrections.
14. **Watchlist calendar** of known future dates, so forecasts attach to real events.
15. **Competitor gap analysis** per topic.
16. **Brand kit as data** so thumbnails, cards and teasers always match.
17. **Sponsor and affiliate disclosure slots** ready but off.
18. **Language and accessibility** as data (captions, readability, colour-blind safety).
19. **Legal risk lint** for named people and companies.
20. **A one-command "release check"** that replaces memory with a checklist.
21. **Todoist and calendar integration** to run the week.
22. **A "bad week" playbook** (publish the banked video, slip the premiere, or ship a shorter 10-minute cut) with a tool that makes the short version of any video by dropping `[low]` chapters.
23. **Series arcs and callbacks** (`[callback id]`) so the channel builds a universe of recurring ideas.
24. **A glossary** that pops up the first time a term appears and that new viewers can read on the website.
25. **Live-update videos**: "Update: what changed since we published" mini-episodes generated from the ledger and the research log.
26. **Voice and cost resilience:** if the TTS provider changes terms, the voice layer is an adapter, so a different engine can replace it.
27. **Accessibility of the owner's workflow:** every long step has a command that prints exactly what to do next.

## 5. Data schemas (first versions; full JSON Schemas in `traj/schemas/`)
```
video.json     { schema, id, title, series, format, chapters[{id,title,start,end,music}], shots[{id,time,text,speaker,label,claim,pictures[],music,sfx,overlays[],chapter}], warnings[], metrics{words,seconds} }
claim          { id, text, label, sources[], research_id, timeframe, band?, meter?, evidence[], counter }
evidence       { id, date, source, text, tier, direction(for|against) }
prediction     { id, video, date, text, scenario, band, resolve_by, criteria, status, resolution_evidence }
scene          { id, set, camera, preset, props{}, light, seconds, cost_est, cost_actual, hash }
asset          { id, type, path, source_url, licence, author, credit, checksum, retrieved }
timeline.json  { tracks{voice[],music[],sfx[],picture[],overlay[],caption[]}, fps, duration }
state.json     { id, stage, history[{stage,when,ok}], blockers[], next_action, handoff }
```

## 6. Command design (examples)
```
traj week start 2026-12-14            # creates the folder, tasks, calendar, templates
traj topic scan && traj topic pick 2
traj research check                   # gates
traj script new --template forecast   # outline with prompts
traj check script                     # lints, writes score.md and video.json
traj voice plan && traj voice ingest voices.zip
traj scenes plan                      # sets needed, costs, missing briefs
traj render run --until 07:00
traj assemble && traj preview
traj package && traj release check
traj teaser && traj cutdowns
traj learn && traj ledger due
```

## 13. Phased roadmap (what to build, in what order, with acceptance tests)
Effort in "sessions" (one focused working session each; the weekly cadence runs in parallel and is helped by each phase).
| Phase | Deliverables | Acceptance test | Sessions | Status |
|---|---|---|---|---|
| **0. Foundations** | `traj` CLI skeleton, config, logging, hashing, schemas, project folder scaffolding, state machine, tests harness and CI | `traj new demo` creates a folder; `traj status` runs; tests pass in CI | 1 | todo |
| **1. Script language and compiler** | tokenizer-based parser, long directives, claim/meter model, `video.json`, lint rules (labels, speculation, pacing, words), templates, `traj check script` | Pilot-sized sample compiles to golden `video.json`; every rule has a passing and a failing test | 2 | todo |
| **2. Research system** | `research.json` schema, gates, source tiers, archiving, claim extraction and matching, recheck command | A sample research file with a missing source fails; a complete one passes; recheck flags a changed page | 2 | todo |
| **3. Truth UI components** | label tags, evidence cards, meter, scenario cards, quote and chapter cards (card renderer), brand kit | Contact sheet of every component at 16:9 and 9:16 reviewed by the owner | 1 to 2 | todo |
| **4. Horizontal Blender and library v1** | 16:9 cameras and profiles, camera pairs, set index, 4 core sets (control room, home office, phone desk, server hall) with briefs | `animate.py check` for a 16:9 sample; Cycles previews of every preset; owner approves a draft | 2 | todo |
| **5. Timeline, assembly, preview** | EDL, per-chapter ffmpeg assembly, overlays, transitions, preview render, captions SRT/VTT | A 3-minute test video assembles from draft frames with correct sync and captions | 2 | todo |
| **6. Voice and audio** | voice plan/ingest/QC, pronunciation dictionary, arc composer with speculation mood, stems, ducking, loudness meter | Measured -14 LUFS, TP ≤ -1; owner listens and approves | 2 | todo |
| **7. Render orchestration** | cost table, queue, resume, window, thermal and memory guards, held-frame and static-scene shortcuts, progress file | A simulated crash mid-run resumes without redoing drawings; ETA within 20% | 1 to 2 | todo |
| **8. Data scenes** | chart, map, timeline, scale and counter builders; `[chart]`/`[map]` directives; data lints | Each chart type from CSV with source and date; misleading-axis lint works | 2 to 3 | todo |
| **9. Media and licences** | brief generator, ingest, licence DB, credits overlay, screenshot/document callout tools | Licence audit fails on a missing credit and passes when fixed | 1 | todo |
| **10. Packaging and teaser** | titles, thumbnails, description, chapters, pinned comment, teaser and cut-down builders, release check | Complete package folder for the pilot; teaser auto-built and reviewed | 2 | todo |
| **11. Topic intelligence** | scanner adapters, clustering, scoring table, calendar, competitor gap | Monday scan produces a ranked table with sources in under 5 minutes | 1 to 2 | todo |
| **12. Ledger, corrections, site** | predictions DB, calibration report, corrections flow, static source-wall site on Vercel | Pilot predictions listed publicly; a correction updates description and site | 1 to 2 | todo |
| **13. Analytics loop** | CSV ingest, retention-to-shot mapping, experiments log, weekly report | A sample CSV produces a shot-level drop-off report | 1 | todo |
| **14. Library growth and plugins** | 8 more sets, plugin API, extra templates, podcast feed, repurposing outputs | A new segment type added as a plugin without core changes | ongoing | todo |
**Critical path to the pilot video:** phases 0, 1, 2, 3, 4 (one or two sets), 5, 6 and 7 in minimal form; phases 8 to 13 can follow in weeks 2 to 6, because the pilot can use manual steps for packaging and analytics. Estimate: about 12 to 14 sessions to a smooth pilot week, and about 8 more across the next six weeks.
**Pilot week plan:** build phases 0 to 2 in the first sitting while topic research for the pilot runs; script with the new compiler; build the two or three sets the topic needs; use manual packaging; record every manual step as a future tool.

## 7. Testing and quality for the engine itself
- Unit tests for every module; golden files for compiler and timeline; schema validation in CI; a smoke video (60 s, 3 chapters) rendered end-to-end in the cloud with Cycles previews and `check` runs, and on the laptop with Eevee drafts weekly; performance tests (compile a 2,500-word script in under 2 s; a queue with 5,000 drawings plans in under 5 s); fuzz tests on the parser with random punctuation; "break it" tests (missing files, corrupted voices, empty research) to make sure errors are readable.
- Every bug found in a real week gets a regression test and an entry in `docs/LESSONS.md`.

## 8. Risks and answers
| Risk | Answer |
|---|---|
| Engine work eats the weekly schedule | Pilot uses a minimal path; every phase has a time box; manual fallbacks documented |
| Eevee cannot run in the cloud | Cloud does everything but Eevee; laptop does the finals; smoke tests use Cycles and `check` |
| Disk fills with frames | Per-chapter assembly then delete frames; `traj clean`; archive to external drive |
| TTS or music licence changes | Voice and music behind adapters; samples are CC0 (VSCO) |
| Parser complexity grows | Proper tokenizer, schema, golden tests, strict errors with line numbers |
| Fact errors | Research gates, claim matching, release recheck, corrections system |
| Burnout | `traj next`, banked video, bad-week playbook, tools replace memory |
| Policy changes at YouTube | Policy lint list is data, updated when rules change |

## 9. Decisions (resolved by the owner, 9 Dec 2026) and what is still open
1. Big files stay on the laptop (and the owner's own external storage); nothing media goes through git or the cloud. Backup: an external drive, the owner's choice.
2. **Manual upload** (no YouTube API). The engine writes the folder, drafts and checklist (`traj package`).
3. **Public source wall: yes**, for every short and long video, updated at each finalize: `docs/SOURCE_WALL.md`.
4. **Podcast feed from week 1** (audio episode each Sunday): `docs/LONGFORM.md` section 16.
5. **No speech-to-text.** Replaced by the structured audio review tool and automated non-STT checks: `docs/LONGFORM.md` section 16.
6. **25 fps** final (24 allowed), 12.5 drawings a second.
7. **All vertical platforms** packaged: `docs/PLATFORMS.md`.
8. **A short every day**, Thursday's is the teaser, Sunday is the long video: `docs/LONGFORM.md` section 16. This raises the weekly load, so the engine's first priorities now include the shorts packaging tool (`traj package`), the finalize/source-wall step and the audio review tool.
Still open: the podcast host, the source-wall domain, the shorts brand (The Trajectory vs Kuina's Neighbourhood), post times, and whether to add Todoist tasks for the weekly schedule.
**Engine priorities updated:** phase 0 CLI + state; phase 1 compiler; phase 2 research; then **phase 10a (package + platforms)**, **phase 12a (finalize + source wall)** and **audio review** move up before data scenes, because they are needed every single week from week 1.
