# Vertical platforms: how every short and teaser is packaged

Owner decision, 9 Dec 2026: package for **every platform that plays vertical video**, built so it performs there and **points viewers to the YouTube channel and (for teasers) the long video**. Platform rules change often; **verify the current limits at upload time** (the numbers below are the plan, not a promise).
Everything is made on the laptop; one 9:16 master per short, then per-platform export and caption files.

## 1. One master, many exports
- **Master:** 1080x1920, 25 fps, H.264 High, CRF 18, AAC 192 kbps, loudness about -14 LUFS, true peak -1 dBTP, 8 to 90 s (owner rule: 90 s hard limit), captions burned in (style `pop`), important content inside the common safe area.
- **Common safe area:** keep text and faces inside the central 1080x1420 zone: leave about 250 px at the bottom (captions, username, buttons), 150 px at the top, and 140 px on the right (like/comment buttons). A single safe frame guards all platforms.
- **Hook:** the first 1.5 s must show the most striking picture and say the claim; the loop works if the last frame matches the first.
- **Variants per platform** (file name suffix): `-shorts`, `-reels`, `-tiktok`, `-fb`, `-snap`, `-x`, `-pin`, `-li`, `-threads`; same video file unless a platform needs a different length/size; the **caption, hashtags, call to action and link style** differ.

## 2. Platforms and how each handles links and calls to action
| Platform | Length plan | Link behaviour | Call to action |
|---|---|---|---|
| **YouTube Shorts** | up to 90 s | Shorts can attach a **related video** (the long video) and the channel's name is on screen; links in the description and the pinned comment work | "Full breakdown Sunday: tap the related video"; pinned comment with the long link and the source-wall link |
| **Instagram Reels** | up to 90 s | captions are not clickable; one link in the profile bio; stickers/links only in Stories | "Link in bio for the full video"; bio shows the current long video; a Story with the link sticker each week |
| **TikTok** | up to 90 s | captions are not clickable; link in bio (and a pinned comment text); TikTok allows a "playlist/link to video" feature on some accounts | "Full video on YouTube: The Trajectory (link in bio)" |
| **Facebook Reels** | up to 90 s | links in the post text are clickable on Pages | add the YouTube URL in the caption |
| **Snapchat Spotlight** | 10 to 60 s | no links in the caption (profile only) | "Search The Trajectory on YouTube" |
| **X (Twitter) video** | up to 140 s but keep 90 s | links are clickable; thread works | the first tweet has the video, the reply has the YouTube link and the source wall |
| **Threads** | video allowed | links clickable | post with the link in a reply |
| **Pinterest Idea Pins / video pins** | 15 to 60 s | each pin has a destination link | destination = the long video or the source-wall page |
| **LinkedIn video** | 30 to 90 s | links in the post body are clickable | professional framing; link to the long video |
| **Others (Kwai, Likee, regional apps)** | 90 s | varies | same master; add only if the audience data justifies it |
Each platform gets its own caption file in `package/<id>/captions/` (text, ready to paste): hook line, one sentence of context, the call to action, the link rule above, 3 to 5 hashtags (`#TheTrajectory` always), and the source-wall link where links are allowed.

## 3. Content shape that does well on all of them
- Plain, specific claim in the first second ("The UK just banned social media for under-16s"), not a greeting.
- A strong picture change every 2 to 3 s; bold word-by-word captions; one idea per short; a clear end ("Full breakdown Sunday on the channel").
- Label tags appear in shorts too (the 4-label system), because the label is the brand: FACT, REPORTED, ANALYSIS, SPECULATION with the amber shimmer sound.
- No platform-specific watermarks on exports; keep a **clean master** for each short.
- Consistent end card: the channel name and "Full video: YouTube" for 1.5 s.

## 4. The weekly shorts (6 a week, plus the Sunday long video)
See `docs/LONGFORM.md` section 16. Topic split (owner, 9 Dec 2026): about half the shorts come from the coming long video's stories and half are free-pick news; the ratio slides with the material available (section 18). Each short follows the existing shorts pipeline (`essay` with `limit: 90`), Blender scenes, orchestra score, `[low]` shots, `kit` for captions and covers.

## 5. Packaging tool (laptop)
`traj package <id> --platforms all` writes, under `package/<id>/`: `master.mp4`, the per-platform file names, `captions/*.txt`, `cover.jpg`, `hashtags.txt`, `post-checklist.md` (what to paste where, in what order, with the link rules), and `sources-line.txt`. Manual upload by the owner (no API connections needed).
