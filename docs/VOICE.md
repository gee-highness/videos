# Making Edge voices sound natural (research, 2026-12-07)
Sources at the bottom. Vendor blogs and forum answers, not controlled studies. **No independent listening test ranking Brian, Andrew, Ava, Ryan or Christopher was found**: pick by audition (`projects/es02/voices-audition.ps1`).

## What the engine accepts
- `edge-tts` sends one `<voice>` with one `<prosody>`: only `--rate`, `--pitch`, `--volume` work. Custom SSML (`<break>`, `<emphasis>`, `mstts:express-as`) is not accepted by the Edge service (secondary source; upstream issue #173 on `<break>` not read). Do not rely on it.
- Full SSML (breaks, emphasis, styles, say-as, lang) needs real Azure Speech (free F0 tier: 0.5 M characters a month for standard neural voices; HD voices not included; commercial rights on free-tier audio are disputed, check the Product Terms). Not set up; the user would need to supply a key via `request_credential`.
- Tags that are supported vary by voice, and some voices ignore them. HD and multilingual voices support fewer.

## What works through edge-tts (use these)
1. **Punctuation is the pacing control.** Period = full stop, comma = breath, em dash or ellipsis = short beat, no end punctuation = rushed. Put a comma where a narrator would breathe; end every line with a period.
2. **Write for the ear.** Short and long sentences mixed (short = urgent, long = flowing). No stacked clauses. Read the script aloud first.
3. **Spell out numbers, money, dates, abbreviations** the way they are spoken ("a hundred and sixty billion dollars", "nineteen fifty-eight"); mispronunciation is most common there.
4. **Small prosody only.** Rate -4 to -6 %, pitch -2 to -4 Hz for a calmer documentary read; 5-10 % changes are plenty, big swings sound artificial. Vary rate and volume a little per line (slightly slower on the key line, +/-2 %) instead of one flat setting.
5. **Make pauses with separate clips.** Generate each beat as its own file and join with real silence (0.25 s after a comma-thought, 0.5 s after a full stop, 0.8 s before the reveal). The essay engine already trims Edge's long end pauses and sets the shot length from the voice, so the pause is added in the shot, not the audio.
6. **Pick the voice first.** No text tuning rescues a voice whose range does not fit the content. Audition on the actual opening line.
7. **Iterate by listening** on short lines before the full script; keep a retry for 0-byte files.

## Local alternatives (not installed; need the user's laptop)
- Kokoro: most-cited natural open model, light, runs faster than realtime on a CPU, permissive licence. Chatterbox: most expressive (exaggeration control), wants a GPU. Piper: lowest quality on long passages. Compare against Edge by ear before switching.

## Sources
- Azure SSML voice and sound: https://learn.microsoft.com/azure/ai-services/speech-service/speech-synthesis-markup-voice
- Azure SSML structure: https://learn.microsoft.com/azure/ai-services/speech-service/speech-synthesis-markup-structure
- Azure pronunciation/pacing Q&A: https://learn.microsoft.com/en-us/answers/questions/5729867/pronunciation-issue-when-generating-audio-from-ssm
- SSML prosody guide: https://dev.to/stanlymt/ssml-prosody-the-secret-to-natural-ai-speech-2cd6
- Write for the ear: https://dev.to/stanlymt/write-for-the-ear-not-the-eye-4fid
- ElevenLabs on less robotic TTS: https://elevenlabs.io/en/blog/how-to-make-text-to-speech-sound-less-robotic
- Inworld best practices: https://docs.inworld.ai/docs/tts/best-practices/generating-speech
- Sarvam TTS best practices: https://docs.sarvam.ai/creative-tts-best-practices
- edge-tts: https://github.com/rany2/edge-tts ; single-prosody limitation (fork README): https://github.com/liunix61/edge-tts
- Open TTS comparison: https://localaimaster.com/blog/kokoro-vs-xtts-vs-chatterbox
- Azure Speech pricing: https://azure.microsoft.com/en-gb/pricing/details/cognitive-services/speech-services/
