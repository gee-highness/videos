# B-roll style: one picture per idea, matched to the words (owner reference, 9 Dec 2026)

**Reference watched:** a 30 s true-crime explainer the owner sent (landscape, orange monospace captions on black boxes, small channel logo top right). Its B-roll is the level of creativity we want in every video, long and short. What it does, shot by shot:

| Words | Picture | The idea |
|---|---|---|
| "It was March 18th, 2023 in Ocala, Florida" | drone shot over a city, lower-third chip **MARCH 18, 2023** with a small icon | place and date shown, not only said |
| a person's name | portrait with a name chip (we do **not** copy this: no photos of real or private people) | the chip names the person on the word |
| "set up their camera with big smiles" | a couple at a tripod, the camera's flip screen showing them (a screen inside the picture) | the picture is built from the words' own objects |
| "audience" | commuters on a train looking at phones, blurred foreground | an audience is shown as ordinary people, not a stadium |
| "the last video the couple ever made" | a couple waving goodbye in front of a tripod | the mood of the line (a farewell) |
| "investigators had to piece together" | a phone filming two people in a kitchen, shallow focus | the phone is the evidence |
| "content creators who built their channel around one thing" | camera viewfinder close-up | the object that the line is about |

What makes it work (the rules we follow):
1. **A new picture every 2 to 4 seconds**, each tied to a phrase; never one clip across a whole sentence. Hold only a mood clip (like the train) while the line carries it.
2. **Three layers of meaning per line:** the literal object (camera), the metaphor or mood (audience as commuters, goodbye wave), and the detail (a screen inside the screen). Write all three options in the shot list and pick the one that adds something the words do not say.
3. **Shallow depth of field, people from behind, hands, objects, screens.** Faces are never needed, so no private person is shown; for real people use name chips, documents, places and objects.
4. **Chips carry the facts:** date chip, place chip, name chip, source chip, number counter; each appears on its word (`[tag]`, `[src]`, `[card]`).
5. **Screens inside pictures:** when a clip shows a phone, laptop, TV or viewfinder, composite the real screenshot (article, filing, post) or the next clip into that screen. Also use the loft's wall screens and desk laptops the same way (3D).
6. **Moves and light:** slow push-in or drift on every still, rack focus where the clip has it, cut on the key word, whoosh on every cut.
7. **Captions:** bold word-by-word captions as designed (style `pop`); keep captions out of the lower-third chip area.

## Source order for every picture (owner rule, 9 Dec 2026, late)
1. **Topic-specific media first, accurate to the context being discussed.** If the line is about Nvidia, the picture is Nvidia-related: its own official images and video (press kit, keynote, product shots, headquarters, earnings pages), credited news pages and documents about it (headline and filing screenshots, the indictment page, hearing pages), licensed or public-domain material about that exact subject (Commons, government and official channels, official trailers). The same for every story: the Fed building and its statement page, the Riyadh tower, the court, the water plant, the match, the film. Match the specific event, not just the theme.
2. **Library clips that show the exact subject** (search `assets/stock/` by name and place before anything else).
3. **Generic stock only as a fallback**, when nothing specific exists or can be cleared. Use it for mood and detail (hands on a keyboard, a crowd, an airport) and never to stand in for a named company, person or event.
4. **When a fallback is used, grow the library:** save the stock clip or image with `essay/stock.cjs get|add` (credit, licence, tags) so the next video that needs "an airplane" or "a courtroom" already has it. If a topic-specific item had to be found by hand (a company's official clip, a Commons video), save it too, tagged with the subject (`nvidia`, `fed`, `kingdom-tower`), so later stories on the same subject reuse it.
5. Say in `media-brief.json` and the shot list which tier each picture is (`specific`, `library`, `fallback`) so the owner can see the order was followed.

## Building a shot list for a story (do this before the script is final)
For each sentence of the script write: `words | literal | mood | detail | chip`. Search the library first (`node essay/stock.cjs search <words>`), then download what is missing (`node essay/stock.cjs get <term>`), look at the contact sheet, and place clips on the words (`[clip]`, 2.5 to 8 s, credited). Anything with no suitable clip is built in the loft (3D) or as a motion graphic, never a generic picture.

## The reusable library (owner rule, 9 Dec 2026: every asset is saved for reuse)
- `assets/stock/` holds every clip we ever use: `clips/` (media, git-ignored), `index.json` (title, description, source, licence, credit, tags, size, length), `sheets/` (contact sheets to look at). Tool: `essay/stock.cjs` (`get`, `seed`, `add`, `harvest`, `search`, `list`, `sheet`, `use`). `node essay/stock.cjs seed` fills it from the standing vocabulary in `essay/stock-terms.txt` (105 terms: people and media, screens and tech, money, politics and law, conflict, health, climate, sport, culture, society); add terms to that file as stories need them.
- Sources used: Mixkit (free licence, commercial use, no attribution required; we credit anyway), Wikimedia Commons and public-domain archives via `essay/media-kit.cjs`. Never a clip without its credit and licence in the index (`add` refuses).
- `essay/media-kit.cjs <id> ingest` now harvests every collected clip into the library automatically (flagged `needs_review` until the licence is confirmed).
- Blender-made assets (props, set pieces, rigs) are already reusable under `essay/blender/lib` and `assets/blender/`; motion-graphic templates go to `essay/templates/`; images the owner approves are copied to `assets/stock/images/` with the same index fields. Nothing is made once and thrown away.
- Pick clips that carry no brand names, logos, readable private details or recognisable faces; clips are commentary under the narration (2.5 to 8 s), never the content.
