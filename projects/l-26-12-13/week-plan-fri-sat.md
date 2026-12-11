# lv01 week plan: Friday 11 Dec and Saturday 12 Dec (built from the Sunday video, drafted Thu 10 Dec)

Rules that apply (LONGFORM sections 16 to 18): a short every day, 90 s limit, host 20 to 50% in the loft, credited real media, Brian and Emma (not the owner's trained voice until the owner approves it), every number from `research.md`, finals wait for the owner's Approve click, one Blender job at a time on the 2 GB GPU.

## What Sunday covers (the long video, 13 Dec)
Stories in the scoreboard order: Nvidia and the chip case (the Thursday teaser already tells it), the Fed hike, the US funding deadline, the Iran war and Gulf, Anthropic's delay, Israel's new government. Ahead: the G20 in Miami on 14 and 15 Dec.
Thursday's teaser already used Nvidia, Anthropic, Israel, funding, Iran and the Fed. Friday and Saturday must not repeat it: they go deeper on one story each and point to Sunday.

## Friday 11 Dec: Short 5, tied, fresh news (24 to 48 hour rule)
**Topic: "Does the government shut down tonight?"** The funding deadline is end of Friday. Facts so far (FACT, 9 Dec): the House passed a stopgap 344 to 74 to 19 March; the Senate's bigger package failed 45 to 50; Senate Democrats want limits on Iran war funding; a shutdown would start Saturday 12 Dec.
- Written Friday morning once the Senate has voted; two script versions kept ready: "it passed" and "it did not" (like `variants.md`).
- Loft: the story wall funding clock card, the host at the news desk, the video wall showing the vote tally, one credited screenshot of the bill page.
- Ends: "What it means for you, and the other five stories: full breakdown Sunday."
- Machine: voices at 10:00, draft by 12:00, post at 18:00 only if the Approve click is done by 15:00; if the final cannot finish, post the draft-quality phone copy is NOT allowed: skip to Saturday's slot.
- Fallback if the Senate acts after 18:00: post the "what is at stake" version and say so on screen.

## Friday evening: the long video (the big job)
- "Update the long video": final pick of 6 to 8 stories, about 1,750 words, script with truth labels, `[beat]` cues, `check` clean. Needs the owner's yes on the story list.
- Voices overnight (Brian and Emma). Do not start the training run at the same time as renders.

## Saturday 12 Dec: Short 6, evergreen, "one chart" or prediction check
**Topic: "Where interest rates are heading"**, cut from the Fed research: the Fed raised to 4.00 to 4.25% on 9 Dec (FACT); the policymakers' median points to about 4.6% by the end of 2027, roughly two more quarter-point rises (REPORTED by several outlets, check the Fed's own projections page before scripting).
- One chart on the video wall (rate path), one line on what a rise does to loans, one on what would change the forecast, ends on Sunday.
- It can be built Friday night because it does not depend on Saturday's news; this is the slot to drop first if the week is heavy.
- Saturday daytime is for the long video: finals 3 to 4 h, assembly, package, source wall, podcast render.

## Order of work and the one-Blender rule
| When | Job | GPU |
|---|---|---|
| Thu night | teaser final (after the owner's Approve) | Blender |
| Fri 10:00 | Friday short: voices, drafts | Blender |
| Fri 15:00 | Friday short: final after Approve | Blender |
| Fri night | long video voices and scenes | CPU for voices; Blender queue |
| Sat early | Saturday short drafts and final | Blender |
| Sat day | long video finals | Blender |
Voice training resumes only in gaps and overnight, never while Blender runs.
