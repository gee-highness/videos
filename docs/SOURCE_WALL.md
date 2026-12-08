# The Source Wall: a public site with the sources of every video

Owner decision, 9 Dec 2026: build it. It lists the sources for **every video we release, shorts and long form**, and is updated every time a video is finalized. It builds trust, proves the labels (FACT / REPORTED / ANALYSIS / SPECULATION), carries the prediction ledger and corrections, and gives viewers somewhere to go from a short or a pinned comment.
Where it runs: the site is generated and checked **on the laptop**; only small text files (JSON, Markdown, HTML) go through git; Vercel builds from the repository on push (no media uploaded by the owner).

## 1. What the site shows
| Page | Content |
|---|---|
| Home | newest videos (shorts and long), search box, how to read the labels, link to the channel and podcast |
| Video page `/v/<id>` | title, date, type (short, teaser, long), links (YouTube, Shorts/Reels where the owner pastes them, podcast), the **chapter list**, every claim with its label and source chips, quotes with speaker and date, numbers with unit/date/source, the evidence cards, speculation meters with the counter-signal, archived copies of each source, corrections history, licences and credits for media used |
| Claims `/claims` | every claim ever made, filterable by label, topic, status (still true, updated, corrected) |
| Predictions `/predictions` | the ledger: prediction, band, date made, resolve-by date, status (open / hit / miss / partial), calibration chart |
| Corrections `/corrections` | every correction, what was wrong, what changed, when |
| Sources `/sources` | an index of all outlets and documents we used, tier, number of times used |
| Method `/method` | the labels, the 1 to 5 signal meter rubric, source tiers, how we correct, AI voice and 3D render disclosure |
| About | the channel, contact, licence of the data |
| RSS / JSON | `feed.xml` (new videos and corrections) and `/data/<id>.json` for each video |
Design: plain, fast, accessible, mobile-first (most viewers arrive from a phone); the series colours for labels (never colour-only: each label has text and an icon); no tracking cookies, privacy-friendly analytics only if the owner wants numbers.

## 2. Data model (text files in git)
```
sources/<video-id>.json     one file per video, generated from research.json and video.json at finalize
{ "schema": 1, "id": "es07", "type": "short|teaser|long", "title": "...", "published": "2026-12-12", "links": {"youtube":"", "reels":"", "tiktok":"", "podcast":""},
  "claims": [ {"id","time","text","label","sources":["k1","k2"], "checked":"2026-12-11"} ],
  "quotes": [ {"speaker","role","text","date","source"} ],
  "numbers": [ {"value","unit","date","source","forecast":false} ],
  "sources": { "k1": {"title","outlet","url","archive_url","date","tier","retrieved"} },
  "predictions": ["p-2026-014"], "corrections": [], "media_credits": [ {"asset","author","licence","url"} ] }
site/                       the generator (static HTML, no framework needed) and templates
site/dist/                  build output (not committed if Vercel builds it)
library/predictions.json    the ledger (shared)
docs/CORRECTIONS.md         human log; library/corrections.json machine copy
```
Videos made before this system (es01 to es08) are back-filled from their `research.md` files (one script reads the FACT/CLAIM/UNVERIFIED lists and the sources table), marked "back-filled".

## 3. The finalize step (update on every release)
Part of the release gate, run on the laptop: `traj finalize <id>` (or `node essay/essay.cjs finalize <id>` until the engine exists):
1. Builds `sources/<id>.json` from the final `research.json` + `video.json` (only claims actually spoken in the final cut; nothing left over from drafts).
2. Fails if: a spoken claim has no source, a source has no date, a quote lacks a speaker/date/source, a number lacks a unit/date, any media asset lacks a credit, a source is not archived (or flagged "archive failed").
3. Adds new predictions to the ledger and corrections to the corrections page.
4. Rebuilds the site locally (`site/dist`), prints a link-check report (every URL resolves or has an archive).
5. Commits the small text changes; the owner pushes (or the session does when asked); Vercel deploys.
6. After upload, the owner pastes the live links (YouTube/Reels/TikTok/podcast) with `traj links <id> youtube=<url> ...`, and the site's video page gets them.
7. Adds the site link to the description and pinned comment drafts ("Every source for this video: <site>/v/<id>").
The video is not "finalized" until step 2 passes. A release checklist item is "source wall updated" (section J of the engine plan).

## 4. Corrections and updates
`traj correct <id> <claim-id> "what changed"`: updates the claim's status, adds an entry to the corrections page, regenerates the pinned-comment text and adds a "Correction" note to the video page and the RSS feed. The video page keeps the original claim visible with the correction beside it (never silently rewritten).

## 5. Hosting and privacy
- Static site on **Vercel** (a free-tier project connected to this repository, root `site/`), or any static host later; custom domain when the owner picks one (the channel handle's name, e.g. `thetrajectory.<tld>`; to buy, owner's decision).
- Public repository rule: the repo is public, so the site data contains **nothing private** (no names of private individuals, no unreleased scripts; drafts stay in a git-ignored `drafts/` or local-only branch until released). The generator only publishes videos whose state is `live`.
- Source archives: use Wayback "Save Page Now" links (text only) so no big files are stored.
- Costs: free tier; page weight under 200 KB; no images except small card previews (optional).

## 6. Build plan (laptop session)
1. Write `traj/site/` generator (Node, no dependencies): reads `sources/*.json`, `library/*.json`, writes pages and `feed.xml`.
2. Write the finalize validator and the back-fill script; back-fill es01 to es08.
3. Add search (client-side JSON index, under 100 KB), the label legend, print stylesheet.
4. Link in all packages (description, pinned comment, short captions' "sources" line, podcast show notes).
5. Connect Vercel (`vercel` CLI or dashboard) to the repository, set the root directory to `site/`; test a preview deploy.
6. Acceptance: es06, es07, es08 pages live; a deliberately broken claim fails finalize; a correction appears on the page, the corrections page and the feed.
