# The Trajectory: orchestral score plan (music that sells the emotion of each moment)

Status: **design brief for the laptop session to build and test** (owner rule, 9 Dec 2026: all generating, rendering and testing happens locally; the cloud session only plans; no big files go through git). Code is small text and travels by git; audio never does.
Related: `orchestra/orchestra.cjs` (engine, VSCO 2 CE samples, CC0), `essay/score.cjs` (wrapper), `essay/essay.cjs` (`[music mood | intent]`, `score.md`), `docs/LONGFORM.md` section 9, `docs/TRAJECTORY_ENGINE.md` section H.

## 1. What the music has to do
The score is the viewer's emotional guide. For every moment of the video it must make the viewer feel what the narration is about: unease before a privacy loss, awe at a breakthrough, grief for a loss, urgency in a crisis, calm during explanation, hope when the evidence points somewhere good, and the particular weightless shimmer of "now we are speculating". It must also never fight the voice, never be the same for two minutes, and never lie about the emotion (no triumph under a tragedy).
Today the engine has 10 moods (calm, glam, sneaky, tension, drama, triumph, island, sad, wonder, comedy) played as one loop per cue, no intensity control, no recurring themes, and key changes that jump between unrelated keys. A 15-minute video needs an arc.

## 2. The emotion palette (new moods, each a small composition in the same style as the existing ones)
Build these in `orchestra.cjs` (`MOODS`), reusing `pad`, `bass`, `melody`, `voice`, `near`, `c.each`, `c.lvl`. The recipes give instruments, tempo, mode and behaviour; the laptop session writes the bar-level notes.
| Mood | Feeling it sells | BPM, key, mode | Recipe |
|---|---|---|---|
| `dread` | creeping fear, something is coming (surveillance, breach, collapse) | 54, F#, minor | low cello and viola pad on a held root; contrabass sustained; tuba or bass trombone on the root every 2 bars; one soft deep timpani every 2 bars; from bar 2 high violin tremolo on a semitone cluster (root and root+1) that grows with `lvl`; low bassoon fragment; unresolved chords (`1, 7, 2:harm, 1, 6, 1, 5:harm, 1`) |
| `unease` | something is off but not yet frightening (data collected quietly, a policy slipping through) | 62, C#, minor | sparse: soft contrabass, irregular single harp notes, low clarinet line with long rests, soft high tremolo; no timpani, no pulse |
| `urgency` | a crisis, a deadline, "it's happening now" | 132, E, minor | spiccato violas and cellos in driving eighths, pizzicato contrabass on quarters, timpani on beats 1 and 3, horn and trumpet stabs on off-beats from bar 2, staccato clarinet figure |
| `awe` | scale, wonder at something enormous (a breakthrough, the size of a data centre, space) | 60, D, lydian/major | broad string pad, slow horn chorale, trombones joining at bar 4, slow harp, timpani roll swell at each 4-bar phrase, trumpet or horn melody on a long line; bigger and slower than `wonder` |
| `hope` | things could go well (a good scenario, a solved problem) | 76, G, major | rising harp arpeggios, warm string pad, flute melody that climbs, horn answer from bar 6, glockenspiel sparkle every 4 bars |
| `sad` (exists) | loss, regret | keep | keep; add a `grief` alias with `level` high (adds horn and a fuller pad) |
| `history` | "how we got here", archival warmth, memory | 58, A, dorian | solo oboe line over low strings, bassoon counter-line, a single harp note at the start of each bar, no percussion; feels like old film |
| `data` | thinking, numbers, analysis ("here's how I read that") | 104, D, dorian | pizzicato bass pulse, pizzicato violin arpeggio in eighths, glockenspiel accent every 2 bars, harp, light flute staccato; clear, forward, never emotional |
| `speculation` (the channel's signature) | "now we're speculating": looking into a possible future with the evidence behind it | 60, F, lydian | no pulse: floating string pad, slow harp arpeggios rising, sparse glockenspiel twinkles, high violin tremolo (the shimmer) from bar 2, a slow flute line with rests, one soft contrabass note per bar; unmistakably different from every other mood so the viewer learns the sound |
| `reveal` | the turn, the surprising fact, "and here's the twist" | 84, C, major | strings climbing under a swelling brass chorale, trumpet melody, cymbal swell and timpani roll every 4th bar, crash on the downbeat |
| `resolve` | calm confidence, the conclusion, "here's what to do" | 72, Bb, major | warm string chorale, horn melody, cello counter-melody, soft timpani on the first bar of a phrase, no crashes |
| `irony` | absurd, contradictory, "of course they did" | 100, G, minor | dry pizzicato bass walking root and fifth, staccato bassoon melody on off-beats, pizzicato viola on the off-beat, clarinet answer, one triangle tick per bar |
Keep `calm, tension, drama, triumph, wonder, sneaky, comedy, glam, island, none`. Total 21 plus `none`.
**Listening intent (what the owner should hear):** `dread` low and heavy; `awe` wide and slow; `speculation` weightless; `data` bright and tidy; `history` thin and old; `urgency` relentless; `hope` lifting; `unease` empty and wary; `irony` dry and smirking.

## 3. Emotion vocabulary (script words map to moods)
New module `orchestra/emotions.cjs`. A writer says what the viewer should feel; the engine picks the mood. Accepted in `[music <word> | intent]` (an alias resolves to a mood; the score sheet shows both).
| Word(s) | Mood |
|---|---|
| fear, alarm, threat, menace | dread |
| worry, suspicion, surveillance, uneasy | unease |
| crisis, race, deadline, panic, now | urgency |
| awe, vast, breakthrough, scale | awe |
| optimism, promise, relief, brighter | hope |
| loss, grief, sorrow, regret | sad (level 0.8) |
| memory, past, precedent, archive | history |
| analysis, numbers, logic, evidence | data |
| future, forecast, maybe, could | speculation |
| twist, shock, discovery, revelation | reveal |
| conclusion, advice, steady, takeaway | resolve |
| absurd, hypocrisy, of course | irony |
| anger, outrage, collapse, fall | drama |
| win, victory, success | triumph |
| secret, scheme, sneak | sneaky |
| joke, ridiculous | comedy |
`emotions.cjs` also exports `describe(mood)` (one-line feeling, instruments, what it is good for) so the script writer can choose well, and the `check` command prints a `MUSIC:` hint when the cue's intent contradicts the mood (for example a `triumph` cue on a shot labelled as a loss).

## 4. Intensity (how big the feeling is)
Syntax: `[music dread 0.8 | the breach is bigger than they said]` (second token = level 0 to 1; default 0.5 keeps today's behaviour).
Engine: `score(file, dur, cues, sfx, opts)` accepts `[from, mood, level]`. Level scales (a) note amplitude `amp *= 0.6 + 0.8 * level` (Stage.level, set per cue, reset to 0.5 before sound effects), (b) the build curve `lvl(t)` so a high level reaches full texture sooner, (c) which instruments enter (low levels play fewer parts: a level under 0.3 is pad and bass only).
Use level to shape the whole video: low under facts, rising under the stakes, peak at the turn, falling under the close; see section 8.

## 5. Transitions (the changes in feeling, not just the loops)
`emotions.cjs` function `transitions(cues, sfx)` adds hits automatically when the script has not already put one within 2 s. Energy rank: none 0; calm, history, data 1; unease, speculation, irony, sad, wonder, hope, resolve, sneaky, glam, island, comedy 2; tension, dread 3; urgency, awe, reveal, drama, triumph 4.
| Change | Hit | Why |
|---|---|---|
| up by 2 or more ranks | `riser` ending at the cue time; plus `boom` when entering drama, reveal, awe or triumph | build the entrance |
| down by 2 or more | `hush` at the cue time | let the air out |
| entering `speculation` | `chime` | an unmistakable "new kind of statement" |
| entering `sad` from rank 3 or 4 | `thud`, then a one-bar rest (cue starts 1 bar late) | the silence after the impact |
| entering `resolve` | none, but the old cue ends on its cadence | a feeling of landing |
| any change within 1 rank | none | a smooth crossfade |
Also add `[silence n]`: music drops to nothing for n seconds (used before a key quote or number), implemented as a gain envelope with 0.4 s fades; and `[sting]` aliases for an `orchestra.sting` on a claim.

## 6. Recurring themes (leitmotifs)
A 15-minute video should feel composed. Define motifs as scale-degree sequences (transposed into the key in effect, played by a solo instrument) in `emotions.cjs` and add `opts.motifs = [[t, name, instrument]]` plus a script directive `[motif name inst?]`.
| Motif | Degrees and beats | Meaning | Default instrument |
|---|---|---|---|
| `trajectory` (the channel theme) | 1, 5, 6, 8 with 1, 1, 1, 3 beats | a line that reaches upward and holds: "where it's heading" | oboe or horn, glockenspiel in the intro |
| `question` | 3, 5, 4, 2 with 1, 1, 1, 3 | ends open on the 2nd degree: Emma's questions and cliffhangers | clarinet or flute |
| `answer` | 5, 3, 2, 1 with 1, 1, 1, 3 | descends home: a settled conclusion | cello or horn |
| `warning` | 8, 7, 6, 5 with 1, 1, 1, 3 (minor) | descending minor line: the risk | horn or bassoon |
Usage rule: `trajectory` at the cold open (very soft), at the start of the forecast chapter, and at the close (full); `question` under each of Emma's `[ask]` lines (soft); `warning` once per chapter at most; `answer` at the end of each scenario. Each motif appears in the key that fits the current cue so it never sounds pasted on.

## 7. Key continuity and orchestration continuity
- **Key smoothing** (`opts.smoothKeys`, on for long videos): for each cue choose a key within 3 semitones of the mood's own key that minimises circle-of-fifths distance (relative major/minor treated as the same neighbourhood) from the previous cue, so changes of feeling do not also lurch in pitch.
- **Shared pedal:** where two adjacent cues share a tonic pitch class, keep the contrabass note sounding across the join (one long overlap) instead of two separate onsets.
- **Cadence into next:** the last bar of a cue ends on its mood's cadence; when the next cue is a lower rank, ritardando-style: stretch the last bar by 15 percent (render the cue's final bar with a slightly longer beat).
- **Instrument memory:** a video keeps one solo voice per role (the oboe stays the "history" voice; the flute is "future") so the viewer learns them.

## 8. The score map for a long video (planning method, done with the script)
1. Write the **emotion curve** first: one line per chapter and scenario, three columns: feeling in one word, level 0 to 1, what the viewer should do (understand, worry, hope, decide).
2. Choose the mood per beat from the vocabulary; check the curve has contrast (no more than two consecutive chapters on the same mood; at least one real drop to level under 0.3 and one peak over 0.8).
3. Place motifs (section 6) and `[silence]` before the two or three most important sentences.
4. `traj check` (or `essay check`) writes the full composition to `score.md`: time, mood, level, bars, intent, motif, hits, key; and plots the curve (text sparkline) so the owner sees the shape.
5. The owner listens to a **10-second audition per cue** (`node orchestra/audition.cjs <mood> [level]` renders 12 s) before the full render, and to a **whole-video audio-only preview** (`traj audio preview <id>`, music and voice, no picture) in about 2 minutes.
Typical 15-minute arc (adjust per topic):
| Time | Beat | Mood, level |
|---|---|---|
| 0:00 cold open | the striking moment | unease or dread, 0.5, trajectory motif softly |
| 0:45 promise | what we'll cover | data, 0.3 |
| 1:15 where we stand | facts | data, 0.35; unease to 0.5 as stakes show |
| 4:30 how we got here | history | history, 0.4 |
| 8:00 the near scenario | evidence strong | tension or urgency, 0.6 |
| 9:30 the mid scenario | mixed evidence | speculation, 0.45 |
| 11:00 the far scenario | speculation | speculation, 0.6 then awe or dread depending on the outlook, 0.8 |
| 13:00 what would change our mind | steady | data to resolve, 0.4 |
| 14:15 close | takeaway | resolve, 0.5 to hope, 0.6; trajectory motif full |

## 9. Mixing the music under the voice
- Current: bed about -21 LUFS, ducked with the existing mix step in `essay.cjs`. Keep.
- Add optional **voice-aware swell** (`opts.voice = [[start, end], ...]`, `opts.duck` default -7 dB, `opts.gap` default +2.5 dB for gaps over 0.8 s): music dips 0.25 s before speech and rises in the pauses, so the emotion lands between sentences. When used, the bed's own ducking in the mix step is turned off to avoid double ducking.
- **Stems:** render the score as four stems (strings, winds, brass, percussion) plus hits so that heavy sections can duck brass and percussion more than strings under speech and so the owner can mute one while auditioning.
- **Final mix targets:** voice about -16 LUFS short-term, programme -14 LUFS integrated, true peak at most -1 dBTP, music 12 to 18 dB under speech, measured with ffmpeg `ebur128` per chapter; `traj check audio` prints PASS or FAIL.
- **Room tone and sound design:** quiet bed (room tone) under every scene in the gaps; tag ticks and card flips from the sound library, kept under the music's level.

## 10. How we verify what we cannot hear
Claude cannot hear. So:
1. **Automated:** every mood and level renders without error; loudness within +/-1 LU of target; no clipping; no silence longer than 1.5 s unless `[silence]`; spectral balance within bounds (no more than a set energy above 4 kHz, no sub-30 Hz rumble); the envelope matches the requested level curve (RMS per 5 s window rises with level); note ranges inside the sample ranges; key plan has no jump over 2 fifths.
2. **Structural:** unit tests for the vocabulary, level scaling, key smoother, transition table, motif transposition; golden `score.md` for a sample script.
3. **Human (required):** the owner listens to the audition for each new mood (12 s each, 21 files, `orchestra/auditions/`) and rates **"feels like [word]"** yes or no; the notes go into `docs/PREFERENCES.md` under music; failed moods are revised and re-auditioned. Then the owner listens to the first full video's audio preview and marks sections where the feeling is wrong (a time and a word); those become tuning notes in `docs/MUSIC_NOTES.md`.
4. **Learning loop:** each week's retention data is compared with the emotion curve (where viewers leave) and the music notes updated.

## 11. Implementation steps (for the laptop session)
1. Pull main. Read `orchestra/orchestra.cjs`, `essay/score.cjs`, the cue code in `essay/essay.cjs` (lines about `mus = /^\[music...`, `cueSheet`, `musicProblems`, `score(raw, total, cuesM, sfx)`).
2. Add the 11 moods to `MOODS` (section 2). Render each for 24 s and 60 s with `node orchestra/orchestra.cjs out.wav <mood>`; fix any error; run loudness check.
3. Add `Stage.level` and the level multiplier; update `score()` to accept `[from, mood, level]` and `opts.smoothKeys`, `opts.voice`, `opts.motifs`, `opts.stems`.
4. Write `orchestra/emotions.cjs`: vocabulary, `describe`, `transitions`, motif table and `playMotif`.
5. Write `orchestra/audition.cjs` (12 s per mood and level, writes `orchestra/auditions/<mood>-<level>.mp3`, prints a text table of loudness) and run it; send the owner the list to listen to.
6. Update the parser in `essay.cjs`: `[music <word> [level] | intent]` with alias resolution; add `[motif name inst]`, `[silence n]`; pass levels, motifs and `smoothKeys` (when `format: long`) through `essay/score.cjs`; extend `cueSheet` (level, key, motif, curve sparkline) and `musicProblems` (alias, level range, contrast rules, intent contradiction hints).
7. Add tests under `orchestra/test/` (or `tests/`) for sections 3 to 7; wire into the engine's CI.
8. Update `docs/ESSAYS.md` (directives), `docs/PREFERENCES.md`, and `CLAUDE.md` (the music hard rule gains: plan an emotion curve; levels; motifs).
9. Re-score es06, es07 and es08 with the new palette (their scripts use calm, tension, drama, wonder, sneaky now) after the owner approves the auditions; compare `score.md` and listen.
10. Report to the owner: which moods pass, which need revision, loudness table, and what to listen to first.
**Acceptance:** all moods render and pass the automated checks; the owner approves at least 18 of 21 auditions as "feels right" (the rest queued for revision); `essay check` on es07 passes with level and alias syntax; a 15-minute test arc renders in under 25 minutes on the laptop (cache hits for repeated bars) and measures -14 LUFS with the voice; no existing short's `score.md` changes unless re-scored on purpose.

## 12. Things you may not have thought of
- **Intro and outro stingers** (3 to 5 s each, the channel theme: `trajectory` motif on glockenspiel and harp, full orchestra at the sign-off).
- **Chapter-card stings:** a short orchestral gesture per chapter title (rank-aware).
- **Sound of a claim label:** a soft tick for FACT, a warmer note for ANALYSIS, a shimmer for SPECULATION so the ear learns the labels too.
- **Silence as an instrument** (`[silence]`) before the most important line of the video.
- **A music-only "cinematic cut"** for the end of the video (30 s montage under the best visuals) usable as the teaser's backing.
- **Audio-only podcast mix** with a lighter score (level capped at 0.5) because there is no picture to carry emotion.
- **A licence record** for every sample (VSCO 2 CE, CC0) in the package for YouTube Content ID disputes.
- **Sample coverage report:** warn if a requested note is outside an instrument's recorded range (pitch-shifted too far sounds fake).
- **Humanisation:** tiny random timing and velocity variation per note, with a seed per video, so repeated bars never sound identical.
- **Per-video seed** stored in `video.json` so a re-render sounds the same, and a `--variation` flag to try another take of the same plan.
- **Tempo map aligned to speech:** cue lengths snapped to whole bars means the cadence can land after the sentence; offer `bars-to-fit` (adjust BPM within 8 percent so a cue ends exactly on the next cue).
