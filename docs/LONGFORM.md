# The Trajectory: long-form plan: one 15-minute video a week, plus one short that sells it

Decided by the owner, 9 Dec 2026: the channel is **The Trajectory** (chosen over Edge of Tomorrow, which is the title of a 2014 film and would be hard to find); Hybrid visuals; Brian narrates, Emma asks the questions (no host on screen); a **separate channel** from Kuina's Neighbourhood; **new video every Sunday**, hours as needed. This doc is the plan; build order is in section 12.
**Where it runs:** everything that makes media runs in the laptop session; the cloud is for planning, research and scripts only (owner rule, 9 Dec 2026).


## 1. The channel
**Idea:** "Where we stand, where it's heading." Each video takes a story people are talking about now, explains how we got here, and then looks forward: what the evidence says, what is a fair reading, and what is speculation. Documentary pace, podcast warmth, never a hot take with no receipts. Closest models: the Code Report (fast, news-driven, tech) crossed with a short documentary.
**Promise to the viewer:** every claim is marked as fact, reported, analysis or speculation, and speculation always comes with how close the evidence says we are.
**Name ideas (pick one; check the handle is free on YouTube, Instagram, TikTok before buying):**
1. **Signal Path** (the line from a signal today to a future)
2. **Fault Lines** (where the world is already cracking)
3. **The Trajectory**
4. **Next Likely** (honest about probability)
5. **Ahead of the Curve, Honestly**
My pick: **The Trajectory** (works for tech, policy, economy; the speculation meter below is its signature).

## 2. Format (every video)
- **Length:** 10 min floor, 15 min target, 20 max. At the engine's measured pace (about 116 words a minute with Brian) that is **1,200 words at 10 min, 1,750 at 15 min, 2,300 at 20**. `essay check` reports it.
- **Shape:** 16:9, 1920x1080 (Blender at 1280x720, upscaled), a Shorts-style vertical cut only for the teaser.
- **Structure (15 min):**
  1. **Cold open, 0:00 to 0:45.** The most striking moment, stated plainly. No logo, no "welcome". A question the video will answer.
  2. **Promise and map, 0:45 to 1:15.** What we will cover and what the stakes are, in two sentences.
  3. **Where we stand, 1:15 to 4:30.** The facts of the story, sourced. Chapter cards with a timestamp.
  4. **How we got here, 4:30 to 8:00.** History and precedent (what happened last time something like this did).
  5. **Where it's heading, 8:00 to 13:00.** Three scenarios: near (next 12 months, evidence strong), mid (2 to 5 years, evidence mixed), far (5 to 15, speculation). Each with its signal meter.
  6. **What would change our mind, 13:00 to 14:15.** Two or three signs to watch that would prove the forecast wrong.
  7. **Close, 14:15 to 15:00.** One-line takeaway, one question for the comments, sign-off.
- **Podcast layer:** Emma interrupts about every 90 seconds with the viewer's question ("But who actually pays for that?"). Brian answers. Never a joke for its own sake; keep the tone calm and curious.
- **Retention rules:** a new picture every 3 to 6 seconds; a pattern break (chart, quote, scale comparison, sound hit) every 30 seconds; no setup longer than 10 seconds without a payoff; say the next question before leaving a topic.

## 3. The truth system (the channel's signature)
Every claim in the script carries one of four labels, shown as a small tag on screen and spoken in a fixed phrase:

| Label | Means | Spoken cue | Tag colour |
|---|---|---|---|
| FACT | Two independent sources, or a primary document | "Here's what we know." | white |
| REPORTED | One credible source, not confirmed | "[Outlet] reports..." | grey |
| ANALYSIS | Our reasoning from facts | "Here's how I read that." | blue |
| SPECULATION | A forecast | "Now we're speculating." | amber, with the meter |

**Signal meter (speculation only), 1 to 5:** how much of the path to this future already exists today. 1 = a thought experiment; 3 = prototypes and policy proposals exist; 5 = already starting, only scale is uncertain. Each speculation shows 3 to 5 pieces of **evidence cards** (dated, sourced) that point toward it, and one **counter-signal** that points away. A different orchestra mood (a slow, rising shimmer) plays only under speculation, so the viewer hears the change.
**Prediction ledger:** every speculation is saved to `docs/PREDICTIONS.md` with a date and what would count as right. Revisit every quarter in a "We called it / we missed it" video: this builds trust and gives free content.
**Rules:** never present speculation as news; no forecast with a date unless the evidence names the date; no claims about named living people beyond their own recorded words; every number has a source on screen; corrections go in a pinned comment and the next video.

## 4. Weekly calendar (SUPERSEDED by section 16) (Monday to Sunday, about 40 hours of machine time, about 10 to 14 of your own)
| Day | Work | Output | You (h) |
|---|---|---|---|
| **Mon** | Topic scan and pick (1.2), research brief begins, short scene list | pick approved, `research.md` started | 1 |
| **Tue** | Research finished and fact-checked (3 sources per FACT); outline with chapters and scenarios | `research.md` done, outline | 1 |
| **Wed** | Script written (podcast layer, tags, cues, music cues); `check` clean; voice plan made | `script.md`, `voices.ps1` | 2 |
| **Thu** | You voice (Brian + Emma via Termux); sets and charts built; footage ingested; **teaser short posted at 18:00** from the previous video | voices, scenes | 3 |
| **Fri** | Blender draft renders to check timing and exposure; fix; start final renders overnight | drafts approved | 2 |
| **Sat** | Finals finish; assembly, music, loudness; captions, thumbnail, description; you review the whole cut | `out/<id>.mp4` | 3 |
| **Sun** | Final fact re-check (news can move), schedule or publish at the chosen hour, pinned comment, community post, the short **teaser for the next week** drafted | live video | 1 |
Buffer rule: keep **one finished evergreen video in the bank** (a topic that will not date) so a bad week never skips a Sunday.

## 5. Choosing the topic (Monday)
**Inputs (use all):** `node essay/tools/news.cjs` headlines; YouTube Trending and the top results for tech and news searches; Google Trends rising queries; Hacker News and Reddit front pages; the previous week's comments; the prediction ledger (follow-ups).
**Score each candidate 1 to 5, add up (max 30):**
1. **Heat now** (are people searching and talking this week)
2. **Staying power** (will it still matter in 3 months; evergreen scores high)
3. **Forecast depth** (is there a real "where this goes" with evidence)
4. **Explainer gap** (is the best existing video shallow, or wrong)
5. **Visual feasibility** (can we show it with a few strong 3D sets, charts and licensed footage)
6. **Low risk** (no defamation, no live legal case where we would guess)
Pick the top score; keep a backup. A topic under 18 total is not good enough. Log the picks in `docs/STORIES.md`.
**Pilot candidates from this week (not researched yet):**
- *The age-check internet:* the UK under-16 ban, Australia, and what proving who you are does to anonymity (scenarios: ID-wallet, platform-level checks, VPN arms race).
- *Your loyalty card is a data leak waiting:* Woolworths and the pattern of retail data breaches; what happens to the data economy next.
Offer the owner one pick with backups each Monday, as the stories doc says.

## 6. Research standard
Use the research-desk skill for every video. Extra rules for long-form:
- **Source tiers:** primary (documents, filings, laws, papers, official statements) > wire services and major outlets > specialist press > everything else (never alone).
- **Dated evidence log** in `research.md` (`date | what | source key | tier | label`), so the speculation cards can cite it directly.
- **Steelman section:** the best argument against our forecast, with a source.
- **History section:** at least two real precedents with dates, sourced.
- **Numbers:** unit, date, source, and whether it is a forecast.
- **Recency rule:** re-check the top five facts on Sunday morning before release.

## 7. Script and voice
- Front matter: add `format: long`, `limit: 1200` (seconds), `labels: on`. Chapters with `# Chapter` (also YouTube chapter timestamps).
- New directives to build (section 12): `[claim fact|reported|analysis|spec | n]` tags a sentence and draws the tag; `[evidence date | source | text]` an evidence card; `[meter n | counter-signal]` the signal meter; `[ask]` marks an Emma interjection.
- **Voice:** Brian en-US-BrianMultilingualNeural at +10% (a bit slower than shorts for 15 minutes), Emma en-US-EmmaMultilingualNeural for questions. Vary pace; short sentences for facts, longer for analysis. `docs/VOICE.md` rules apply: no list of three more than once a minute, read-aloud check, `SPEECH:` clean.
- **Disclosure:** state in the description that the narration is synthetic voices and the images are 3D renders and licensed footage; this follows YouTube's altered-or-synthetic content rules.

## 8. Visuals: the hybrid (approved for long videos only)
A 15-minute video is about 180 pictures. Pure Blender at the measured 3.4 s a drawing on twos would be about 10 hours of rendering, so:
| Share of runtime | Source | Notes |
|---|---|---|
| 35% | **Blender hero scenes** from a reusable library | Each set built once, then re-shot from new cameras (control room, server hall, data centre, boardroom, lab, factory floor, city street at dusk, newsroom, courtroom, home office, phone desk, parliament). 3 to 5 pictures per set per video. |
| 15% | **Blender data scenes** | 3D charts, maps, timelines, scale comparisons (the signature look): bars rising out of a table, a line crossing a city. Built in `kit.py` chart helpers. |
| 30% | **Licensed footage, screenshots, documents** | CC0 and licensed via `essay/media-kit.cjs`: slow push or pan, credited on screen. Short clips only. |
| 15% | **Cards** | Quotes, evidence cards, signal meter, chapter title. Typeset in the series style. |
| 5% | Archive and public-domain | Old footage for the "how we got here" chapter. |
**Render budget:** Blender share = 50% of 900 s = 450 s, at 12.5 drawings a second is about 5,600 drawings, but held shots, repeated cameras and static data scenes cut that to about 3,000 real renders: **about 3 hours at 3.4 s**. Run finals Friday night.
**Rule update:** the "every picture is Blender" rule stays for shorts. For long videos each shot must still be an original Blender render, footage with credit, or a data scene; never an AI-generated still or flat illustration. `docs/DESIGN.md` still applies to every set.
**Library plan:** build the 12 core sets over the first six weeks (two a week, tied to the topics), tag them in `essay/blender/sets/`, and store set + camera presets so a new video reuses them in minutes.

## 9. Sound
- Orchestra scored in advance (hard rule): an arc for the whole video, not one mood per chapter. Moods: calm (facts), tension (stakes), wonder (the future), **speculation** (new mood: slow shimmer, plays only on SPECULATION), triumph and none.
- Music sits at about -21 LUFS under the voice; final mix at **-14 LUFS integrated**, true peak -1 dB. Measure with ffmpeg; ask the owner to judge the sound.
- Sound design: chapter whoosh, tag tick, evidence-card page sound, meter rising tone, quiet room tone under scenes.

## 10. The companion short (and cut-downs) (SUPERSEDED by section 16 and docs/PLATFORMS.md)
- **One teaser each week**, 60 to 75 seconds, vertical, posted on **Thursday 18:00** (three days before Sunday) with a link to the premiere page.
- Built from the video's best three moments: the cold-open line, the most surprising fact, and the boldest speculation with its meter. Ends on an unresolved question and "Full breakdown Sunday".
- **After release:** three 20 to 40 second cut-downs from the chapters (Mon, Wed, Fri) pointing to the long video; pinned comment on each. Use the existing short pipeline (`essay` with `[part]`, `limit: 75`); the teaser is a short with its own script (`<id>-teaser`).
- Same Blender scenes: the teaser costs about 20 extra minutes of rendering because it reuses the long video's pictures re-framed vertically (add vertical cameras to the sets).

## 11. Packaging and growth
- **Title:** a specific claim or question, under 60 characters ("Why Age Checks Could End Anonymous Browsing"). Write three options; choose the one that promises the most without lying.
- **Thumbnail:** one Blender frame, one subject, at most three words, strong contrast, no faces. Make two versions and A/B test with YouTube's Test & Compare.
- **First 30 seconds:** the retention graph decides everything; review it weekly.
- **Description:** hook line, chapters with timestamps, source list, disclosure, the evidence and prediction links, hashtags.
- **Pinned comment:** top sources and the signal meter summary. **End screen:** next video + playlist. **Playlists:** by theme (AI, privacy, money, power).
- **Community:** one poll per week ("which future do you think is likeliest?") that feeds the next video.
- **Metrics (review every Monday):** click-through (aim 5%+), average view duration (aim 40%+ or 6+ min), first-30-second retention (aim 70%+), teaser to long-video conversion, subs per video, comments per 1,000 views. Keep what moves them; drop formats that don't after 4 videos.
- **Monetisation:** needs 1,000 subscribers and 4,000 public watch hours in 12 months. Plan for about 12 to 16 weeks before it matters. Original, researched, well-made content avoids the "repetitious content" policy; vary the structure each week and keep real analysis in every video.

## 12. What has to be built (in this order)
| # | Tool | Why |
|---|---|---|
| 1 | **Long-form mode in the essay engine** (`format: long`, 16:9-native, chapter cards, timestamp output) | the engine is built around 90-second vertical Reels |
| 2 | **Horizontal cameras** in `essay/blender/helpers.py` and `animate.py` (sensor fit horizontal, 1280x720 profile) | current `cam()` is vertical-only |
| 3 | **Claim tags and the signal meter** (`[claim]`, `[evidence]`, `[meter]`) plus `essay check` rules (every sentence tagged; every SPECULATION has 3 evidence and 1 counter-signal) | the channel's signature |
| 4 | **Chart and map builders in Blender** (`kit.py`: bars, lines, maps, scale comparisons) | the data scenes |
| 5 | **Resumable render queue** with a nightly run and a time estimate | 3 hours of finals must survive a crash |
| 6 | **Footage ingest and credits** (extend `media-kit.cjs`) | the 30% licensed share |
| 7 | **Thumbnail, description and chapter generator** (extend `essay kit`) | the packaging step |
| 8 | **Prediction ledger** (`docs/PREDICTIONS.md` and a quarterly review script) | trust and recurring content |
| 9 | **Topic scanner** (extend `news.cjs`: trends, scores, a ranked table) | Monday's pick in minutes |
Weeks 1 and 2 ship with whatever exists (manual steps); tools 1 to 3 land before video 1, the rest as the weeks require.

## 13. Six-week start
| Week | Video | Tooling and sets |
|---|---|---|
| 0 (setup) | none | decide name, build tools 1 to 3, 2 sets |
| 1 | Pilot, 10 to 12 min (age-check internet) | control room, home office, phone desk, parliament |
| 2 | Second video (data-leak economy) | data centre, server hall, retail street |
| 3 | Third (AI topic of the week) | lab, boardroom |
| 4 | Fourth | factory, newsroom |
| 5 | Fifth, first "we called it" mini-segment | thumbnail tests |
| 6 | Review: metrics, formats, cut what does not work | library complete |

## 14. Risks and answers
- **Render and build time:** the library and the hybrid mix cap it. If a week runs late, publish the banked evergreen video, never a rushed one.
- **Factual error or defamation:** three-source rule, labels, Sunday re-check, no guessing at live legal matters, a corrections process.
- **Speculation reads as news:** the labels, spoken cue, colour and sound change are the guard.
- **Synthetic voice and AI policy:** disclose it; keep varied structure and original analysis.
- **Burnout:** the banked video, a fixed weekly calendar, and the rule that tools get built once, not per video.
- **Copyright:** short clips, credit on screen, licensed or public-domain sources only; log every source.

## 15. Decisions still open
- Check that the @TheTrajectory handle is free on YouTube, Instagram and TikTok (and the domain); fall back to @TheTrajectoryShow.
- Whether the teaser goes out Thursday or the day before release.
- Whether Emma's question segments are marked on screen (a small speaker tag) or only heard.
- First pilot topic (the age-check internet is the recommendation).

## 16. Decisions of 9 Dec 2026 (version 2 of the weekly plan; this section wins over sections 4 and 10)
**Decided by the owner:** manual uploads (the owner sets titles and descriptions; the engine supplies drafts); a public source wall (`docs/SOURCE_WALL.md`) for every short and long video, updated at every finalize; the podcast feed starts in week 1; no speech-to-text (the owner reviews audio, with the tools below to keep that review honest); final video at **25 fps** (24 allowed), drawn at 12.5 a second ("on twos"); teasers and shorts packaged for **all** vertical platforms (`docs/PLATFORMS.md`) and pointing to the YouTube channel and the long video; **a short every day**, plus the long video on Sunday.
### The weekly publishing schedule
| Day | Publish | Type | Purpose |
|---|---|---|---|
| Mon | Short 1 | news (fresh, within 24 to 48 h of the event) | reach |
| Tue | Short 2 | forecast or explainer short (evergreen, from this week's long-video research) | builds the "where it's heading" identity |
| Wed | Short 3 | news or evidence card of the week | reach and trust |
| **Thu** | **Short 4 = the teaser for Sunday** | the long video's best moments, ends on "Sunday" | funnel to the long video |
| Fri | Short 5 | news or "what would change our mind" mini | reach |
| Sat | Short 6 | prediction check or "one chart" short | trust, a reason to return |
| **Sun** | **Long video + podcast episode + source wall update** | 10 to 20 min | the main product |
All shorts follow the 90 second hard limit, the same treatment as the long video (host 20 to 50%, B-roll of real images, screenshots and clips plus motion graphics; section 17, owner 9 Dec), the orchestra rule and the source-wall rule. Post times: pick two windows from the analytics after the first month (default 12:00 and 18:00 local, long video Sunday 17:00); the same short is posted to every platform on the same day within the same two hours.
### Production schedule (the work behind the publishing)
The shorts and the long video share one week of research, so the topic of the week feeds both. The owner's time is the scarce resource; the machine runs overnight.
| Day | Owner (hours) | Machine (laptop, overnight where long) |
|---|---|---|
| **Sun (after release)** | 1: Monday topic decision from the scan; review last week's numbers | scan, research starts for next long video and for Monday's short |
| **Mon** | 3: Monday short reviewed and posted; Tue/Wed short scripts; voices for Mon and Tue | draft and final renders for Tuesday and Wednesday shorts overnight |
| **Tue** | 3: Tuesday short posted; long video outline and script; Wed short review | Thursday teaser can't be finished before the long video: it is rendered from the long video's scenes on Thu morning |
| **Wed** | 3: Wednesday short posted; long script done and `check` clean; long voices | long video draft renders |
| **Thu** | 3: teaser built from the long video's drafts, reviewed, posted; audio review of the long video | long video finals start (3 to 4 h) |
| **Fri** | 2: Friday short; long video assembly review | finals finish; assembly |
| **Sat** | 3: Saturday short; final watch of the long video; package; source wall finalize; podcast episode | podcast render |
| **Sun** | 1: premiere, pinned comment, links pasted into the source wall | |
Total owner time: about 18 to 22 hours a week for a full week, less as tools and the set library mature. If a week is too heavy, drop Saturday's short first, then Tuesday's (the order of least value), never the Sunday long video or the Thursday teaser.
**Shorts topics (see section 18: about half are tied to the week's long-video stories, half free-pick, the ratio slides with how much material exists):** Mon, Wed and Fri shorts chase fresh news (Stories scoring in `docs/STORIES.md`, within 24 to 48 hours); Tue and Sat shorts are evergreen pieces cut from the week's research (forecast, explainer, prediction check), which means they can be made in advance in batches and bank the week's slack; Thursday is the teaser.
**Shorts brand:** open decision (section 16.5): all daily shorts under **The Trajectory**, or keep Kuina's Neighbourhood shorts alongside. The plan assumes The Trajectory, with the same engine.
### The podcast (week 1)
- Each long video ships an **audio episode** the same Sunday: the narrated mix without picture, a lighter score (level capped at 0.5), chapter markers in the MP3 (ID3 CHAP), the cover art (3000x3000), show notes with the sources link, and a transcript page on the source wall.
- Hosting: the owner uploads the MP3 to a free podcast host (Spotify for Creators or similar) that generates the RSS feed and distributes to Spotify, Apple Podcasts and others; manual, consistent with manual uploads. Alternative later: self-hosted RSS on the site.
- Setup in week 1: choose the host, create the show with the same name, cover art, description and category (News / Technology), submit once to Apple Podcasts and Spotify; later episodes need only the MP3 and notes.
- Tool: `traj podcast <id>` writes `package/<id>/podcast/episode.mp3`, `notes.md`, `chapters.txt`, `cover.jpg`.
### Audio review that cannot be lazy (no speech-to-text)
The owner's ear is the only checker for wrong words and pronunciations, so the tool structures that review:
1. `traj review audio <id>` builds a local `review.html`: the audio player plus the script as sentences with timestamps; click a sentence to jump to it; each has a checkbox (OK / wrong / redo).
2. **Must-listen lines** are flagged in red and listed first: every number, year, currency, name, acronym, quote, label change, and any word in the pronunciation dictionary. The release gate fails until every must-listen line is ticked.
3. A **second pass** plays the whole video at 1.25x with the picture, for rhythm and sync.
4. A random **spot-check of 10 percent** of the remaining lines is selected each time (so the habit of skimming does not match a pattern).
5. Automated checks that need no speech recognition: line duration vs expected (words and rate), clipping, silence, loudness per line and per chapter, repeated take detection, and mismatch of audio length to the script's line count.
6. The tool stores who reviewed what and when in `projects/<id>/qa/audio-review.json`; the source wall never shows it, but the release gate reads it.
### Frame rate
Drawings at 12.5 a second, final video at **25 fps** (two frames per drawing). Teasers and shorts also 25 fps. ffmpeg flag `-r 25`. Keep 24 fps as an alternative only if a platform requires it.
### Packaging for manual upload
`traj package <id>` produces a folder: master video(s), per-platform files, a **draft** title list (3 options) and description for each platform, hashtags, thumbnail concepts, chapters (long), `sources-line.txt`, the pinned comment, and a `post-checklist.md` in the order the owner will do things; the owner edits and uploads by hand.
### Updated open decisions
- 16.1 Check @TheTrajectory is free (YouTube, Instagram, TikTok, X); fallback @TheTrajectoryShow.
- 16.2 Which podcast host (Spotify for Creators recommended).
- 16.3 Source wall domain (use the Vercel `.vercel.app` address first).
- 16.4 First two weeks' topics (the age-check internet and the data-leak economy are candidates).
- 16.5 Shorts brand: all under The Trajectory (default), or keep Kuina's Neighbourhood for a series.
- 16.6 Post times (default 12:00 and 18:00, Sunday 17:00).

## 17. Decisions of 9 Dec 2026 (evening): the weekly long video is a news podcast with the host on screen (this section wins over earlier "no host on screen")
- **Host on screen 20 to 50% of the running time (owner, 9 Dec, later), not all of it.** The rest is B-roll of the topic being discussed: **real images, screenshots (articles, filings, posts, apps, documents) and short video clips**, each credited on screen with a source chip, placed on the words that name them (`[cut word img]`, `[clip]`, `[src]`; `docs/MEDIA.md`); plus motion graphics (charts, maps, timelines, truth cards, number counters, lists) and 3D inside the loft (wall screens, desk objects, camera moves) where no real picture exists. Every story segment gets its own B-roll set, gathered with `essay/media-kit.cjs` (Commons, Openverse, NASA, government and official sources, press-kit and official trailers, screenshots of the public page we are citing); clips stay short (about 3 to 8 s) and are commentary on the narration, never the content; no news-agency photos or private people; no AI-made pictures. Plan the cut as host segments (intro, story transitions, analysis, Emma exchanges, close) around B-roll that shows what is being said; `essay check` should report the host share and warn outside 20 to 50%. The loft-only rule still holds for every 3D shot; motion graphics are flat screens, never a place. It is a normal long-form podcast: the host (the owner's private character, one host for now) sits or stands in the studio loft and presents. She looks fully prepared: she has done the research and is about to share what she found (research desk with papers and a laptop, the story wall filled with the week's cards, notes in hand, glances at the notes, pins and points as she names things, walks between loft zones: story wall, news desk, research desk, lounge, window). All shots are inside the loft; no shot outside it.
- **Voices: generated, as natural as possible** (docs/VOICE.md, `[say]` delivery, no recording by the owner). Host = Brian or the chosen narrator voice as in PREFERENCES. **Emma is the off-camera second voice** ("talking from behind the camera"): she asks the viewer's questions every ~90 s; the host answers to the camera. A second on-screen host will be added later (owner), so write Emma's lines so they can move on screen later; never show Emma.
- **Topics: every topic that exists.** The weekly video covers the whole week across all areas, not only tech: world and conflict, politics, economy and markets, tech and AI, science and health, climate and energy, business, law and crime, sport, culture and entertainment, Africa (South Africa, Nigeria), and "what to watch next week". Keep a coverage checklist in `projects/<id>/news-log.md`; a topic is skipped only if nothing noteworthy happened, and the log says so. Because of the breadth, each item gets a short, sourced segment with its own loft zone, card and where-it-is-heading line; the longest segments go to the highest-scoring stories.
- **Shorts get the same everything (owner, 9 Dec 2026, later):** host share 20 to 50%, B-roll of the topic (credited images, screenshots, short clips), motion graphics, loft 3D, generated natural voices, same music and source rules. Only length (90 s) and the vertical 9:16 layout differ.
- **Full context for every story (owner, 9 Dec 2026, later).** The viewer must be able to make informed connections, so no story is told as a bare headline. Every segment has a **Background** block before the news: how we got here, going back as far as the story needs (months, years or decades: the origin of the dispute, the earlier rulings, laws, deals, wars, prices, people and their previous positions), the key terms explained once in plain words, and what was decided or promised last time. Then **What happened this week**, then **How it connects** (the other stories of the week and the longer trends it touches: say the link out loud, e.g. chip export rules to the China trade fight to markets), then **Where it's heading**. Research for each story therefore has a background timeline (dated, sourced, FACT/CLAIM/UNVERIFIED like the rest) in `research.json` and `news-log.md`; the news log gets a `Background to gather` line per story. Recurring threads (the Iran war since 28 Feb 2026, the Nvidia chip rules, the Fed's path, Israel's election, AI safety limits) get a short "previously on" recap with dates each time they appear. A cross-story link map goes on the story wall in the loft and in a motion graphic near the end. Longer length is fine (up to the 20-minute ceiling); if the context will not fit, cut the number of low-scoring stories, never the context of the ones kept.

## 18. Decision of 9 Dec 2026 (late): the daily shorts split between the long video's stories and free-pick news (this section wins over the topic rules in sections 16 and PLATFORMS.md section 4)
- **Default split about 50/50:** of the 6 weekly shorts (Mon to Sat; Thursday is the teaser), about **3 are "tied"**: built from the stories the coming Sunday's long video covers (a story's research is already done, so each tied short is that story's fast version, ending with where to see the full context: "full video Sunday"); about **3 are "free"**: the most engaging news of the day from anywhere (`docs/STORIES.md` scoring, `node essay/tools/news.cjs`), as the channel has been doing, whether or not the long video covers it.
- **The split slides, it is not fixed (owner).** Each Sunday the plan for the week sets the ratio from how much material there is: lots of strong, shareable stories in the long video's research gives more tied shorts (up to 5 of 6, keeping at least one free slot for a breaking story); a thin or already-covered week gives more free shorts (down to 1 tied: the teaser counts as one tied short, which is the floor). Break ties by engagement score, not by the ratio. Record the week's split and why in `projects/<id>/news-log.md` ("Shorts plan") and tell the owner.
- **Rules that stay:** a tied short that is also news keeps the 24 to 48 hour rule (if the event is older than 48 h, make it a "where this is heading" short instead); a free short from a story that also appears in the long video is counted as tied; the same treatment applies to both kinds (section 17); the Thursday teaser is always tied.
- **Why tied shorts help:** the research (background timelines, sources, B-roll) is shared, so a tied short costs less than a free one and each one points viewers to the long video; free shorts keep reach and let the channel react to what is trending.
- **Week 1 (lv01, 7 to 13 Dec) plan:** es07 (UK under-16 ban, free, uploaded by the owner on 9 Dec), Thu 10 Dec tied (teaser), the rest decided when the owner asks for the update on Friday and from the scoreboard in `projects/lv01/news-log.md`.
