"""The 15-second test script, voiced once and shared by every style. Writes audio/lines.json (lines, words, times).
Run from the repo root:  py projects/lab01-styles/voice.py"""
import asyncio, json, os, ssl, subprocess
import edge_tts
import edge_tts.communicate

# Trust the Windows certificate store (still fully verified): antivirus HTTPS scanning uses a root that Python's own bundle lacks.
edge_tts.communicate.SSL_CTX = ssl.create_default_context()

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "audio")
BRIAN = ("en-US-BrianMultilingualNeural", "+15%", "-2Hz")
EMMA = ("en-US-EmmaMultilingualNeural", "+34%", "+1Hz")
LINES = [  # (beat, speaker, voice, text, pause after in seconds)
    ("money", "host", BRIAN, "Warren Buffett was worth a hundred and sixty billion dollars.", 0.25),
    ("house", "host", BRIAN, "And he still lived in the house he bought in nineteen fifty-eight.", 0.35),
    ("ask", "copilot", EMMA, "Wait. So where does all that money go?", 0.25),
    ("give", "host", BRIAN, "He promised to give almost all of it away.", 0.9),
]


async def say(path, text, voice, rate, pitch):
    c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    words = []
    with open(path, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append((ch["text"], ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7))
    return words


async def main():
    os.makedirs(OUT, exist_ok=True)
    t, lines = 0.15, []
    for i, (beat, who, v, text, pause) in enumerate(LINES):
        mp3, wav = os.path.join(OUT, f"{i + 1}.mp3"), os.path.join(OUT, f"{i + 1}.wav")
        words = await say(mp3, text, *v)
        # trim the silence the service leaves at both ends, keeping word times in step
        start = max(0.0, words[0][1] - 0.04)
        end = words[-1][2] + 0.12
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ss", f"{start:.3f}", "-to", f"{end:.3f}",
                        "-ar", "44100", "-ac", "1", wav], check=True)
        d = end - start
        lines.append({"beat": beat, "who": who, "text": text, "wav": f"{i + 1}.wav", "start": round(t, 3), "end": round(t + d, 3),
                      "words": [[w, round(t + a - start, 3), round(t + b - start, 3)] for w, a, b in words]})
        t += d + pause
    json.dump({"duration": round(t, 3), "lines": lines}, open(os.path.join(OUT, "lines.json"), "w"), indent=1)
    print("duration", round(t, 2), "s")
    for ln in lines:
        print(ln["beat"], ln["start"], ln["end"])


asyncio.run(main())
