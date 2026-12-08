# Video tracker

Every video, its status and where its files live. Update this file whenever a video moves on.

Status: `idea` → `scripted` → `voiced` (voice files in) → `images` (all images in) → `rendered` → `checked` (frames and sound checked) → `posted` (add date and link tag).

## Video essays (documentary style, `essay/`)

| ID | Title | Style | Length | Status | Next step | Notes |
|---|---|---|---|---|---|---|
| es01 | The Real Housewives of London: How a Mews House Became the Most Famous Read of 2026 | london-glam | 10:08 | voiced (Ava, 67 lines in); pictures in (60 Creative Commons photos, credited in image-credits.md); final render | optional: 4 post screenshots, 3 Hayu clips | First full demo: chapters, cards, quote cards, mood music, sound effects, press screenshots and Hayu clips. Facts in `research.md`; media in `media.md` and `media-notes.md` |
| es03 | The Bride, the DJ and the Missing Song (Facebook Reel, 9:16, one upload) | pop | ~80 s | v3 rewrite scripted: fast cuts, tags, source chip, cuter host; pictures and TV card made | the user's voices (`projects/es03/termux-v3.sh`, 12 lines), then 3 host clips, `render es03 --vertical-only`, `kit es03` | The delivered v2 file is the old plain cut; old voices are in `voice-v2-old/`. Single source (GhPage): "reportedly" |
| es04 | Chief Pete Edochie: The Voice That Carried a Culture (tribute, 2 uploads under 90 s, 9:16) | pop-soft | ~65 s + ~55 s | v2 rewrite scripted: word-timed cuts, tags, source chips, softer edit style; pictures, cut pictures and TV card made | the user's voices (`projects/es04/termux-v2.sh`, 13 lines), then 3 host clips, `render es04 --vertical-only`, `kit es04` | He died 25 Nov 2026 (family statement); no faces, symbols only. Research in `research.md` |
| es05 | Two Stories, One Road: The Westville Dog Attack + two cartoon skits (Facebook Reel, 9:16 only) | archive-noir | 2:38 | checked (v2 with the updated host look; voices in, skits rendered, host clips lip-synced, frames and loudness measured; user to listen) | user listens; re-check fundraiser total and police status on posting day; post with `post.md` | Skits use fictional characters only. The two skits are also in the zip as stand-alone vertical clips. Facts in `research.md` |
| es00 | The AI Takeover Quietly Stalled (pipeline pilot) | retro-office | ~2.2 min | scripted | voices and images | Check every figure against the MIT NANDA 2025 report before posting |
| es02 | He Died Worth $160 Billion. Look at the House. (Buffett) | archive-noir | ~1:17 | rendered (vertical 9x16 and wide, 72 s; Blender 3D sets) | listen to the audio, then post | News hook: died 1 Dec 2026. Facts in `research.md` |

| es06 | She Walked Out Dressed as Her Daughter (Belgian prison swap, 9:16) | dusk-colour | ~65 s | scripted (draft v1, 8 Dec), URGENT: news story | read `projects/es06/plan.md`: re-check the story, owner approves, voices, pictures, render | Child never named or shown; mother not named. Facts in `research.md` |

### Essay ideas (pick, then I script them)
| Working title | Angle | Style |
|---|---|---|
| Why Everything Became a Subscription | how software, cars and even printers moved to rent-forever, who wins | retro-office |
| The Office Was Never About Work | what the open-plan office was really for, and why companies keep it | retro-office |
| The Year Phones Stopped Getting Better | why new phones feel the same, and where the money went instead | retro-office |
| How Free Apps Actually Make Money | ads, data, and attention as the product | retro-office |
| The Quiet Death of the Personal Website | how social platforms swallowed the open web | archive-noir |
| Why Every Company Wants to Be a Bank | payments, wallets and "buy now, pay later" | archive-noir |

## Cartoon shorts (ink cartoons, `toons/`)

| ID | Title | Brand | Length | Status | Notes |
|---|---|---|---|---|---|
| gs01 | Blessed Tuesday | GSS-LMS (Cartoon High) | 37.2 s | checked | principal |
| gs02 | Report week | GSS-LMS | 35.7 s | checked | principal and teachers |
| gs03 | From: Mom | GSS-LMS | 31.6 s | checked | bursar |
| gs04 | One whiteboard | GSS-LMS | 42.2 s | checked | deputy |
| gs05 | Date of birth: Yes | GSS-LMS | 32.2 s | checked | registrar |
| gs06 | The other bag | GSS-LMS | 34.6 s | checked | teacher |
| gs07 | Stuff | GSS-LMS | 34.5 s | checked | parent |
| gs08 | The letter | GSS-LMS | 32.1 s | checked | parent |
| gs09 | 1998 | GSS-LMS | 30.3 s | checked | learner |
| gs10 | School News | GSS-LMS | 33.3 s | checked | everyone |

Cartoon High plan and captions: `toons/PLAN-gss-cartoon-high.md`, `toons/captions-gss-cartoon-high.md`. Posting results go in `.claude/skills/cartoon-studio/references/feedback.md`.
