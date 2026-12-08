# Finding the next story

Goal: videos that spread. A story that is early and has a strong hook beats a better-made video about last week.

## Timing (the owner's rule, 8 Dec 2026)
- Aim for something that happened **4 to 8 hours ago**.
- Publish **within 24 hours** of the event; 48 hours at the latest.
- An older story is fine only if it is clearly still going viral.

## 1. Pull the feeds
```
node essay/tools/news.cjs              # last 10 hours: trending (ZA NG US GB), top news, "viral"
node essay/tools/news.cjs 48 "words"   # how widely one story is being carried
```
General web searches ("viral story today") mostly return old or undated pages, so start with the feeds and use web search to check a candidate.

## 2. Score each candidate
| Test | A good answer |
|---|---|
| **One-sentence hook** | Someone would repeat it to a friend ("She walked out of prison dressed as her daughter.") |
| **Spread** | Many major outlets within hours (search its keywords with the second command) |
| **Argument** | People will take sides or ask "how?" in the comments |
| **Still moving** | An open ending gives a part 2 |
| **Our audience** | South African, Nigerian and diaspora Facebook viewers care, or anyone anywhere would |
| **We can show it** | Our own Blender or illustrated pictures, or public-domain material (NASA); no real faces or borrowed footage needed |
| **Can ship today** | One script, a few sets, mostly reused assets |

## 3. Drop or handle with care
- Rumour, one weak source, or nothing confirmed: wait, or say "reportedly" and name the outlet.
- Children: never name or show a child involved in a crime or harm.
- Fresh violent deaths and private people's tragedies: skip, unless the owner asks and it can be told with care.
- Real people: no likenesses; no claims beyond what outlets report; no mocking.
- Scam and safety warnings are welcome: useful stories get shared.

## 4. Offer, then build
Give the owner **one recommendation and one or two backups**, each with its hook line, how old it is, who is carrying it and the main risk. Once chosen:
1. Research with the `research-desk` skill (`projects/<id>/research.md`).
2. Script, voices, planned score (`CLAUDE.md`), pictures.
3. **Re-check the story just before posting** (an arrest, a correction, a new detail) and note the time checked.

## Log
| Date | Picked / offered | Why | Result |
|---|---|---|---|
| 8 Dec 2026 | Offered: Belgian prison clothes swap (first), Roman telescope's first images, a South African prepaid-electricity scam | Widest spread and strongest hook; backups visual and useful | prison swap chosen; scripted as `projects/es06` |
| 8 Dec 2026 | Offered: UK under-16 social media ban (first), Woolworths second cyber incident, AfD | Ban spreads widest to parents; Woolworths is fast-moving and relatable | ban and Woolworths both chosen; `projects/es07`, `projects/es08` |

Add how each video performed when the owner reports it, and adjust the tests above.
