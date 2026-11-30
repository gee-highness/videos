"""Bridge between photogen, the v_me avatar app and the videos repo.

  1. refs      : v_me stills (rooms, avatar poses) become photogen reference images ("v_me:room:kitchen").
  2. storyboard: a `.vme.json` performance script becomes keyframe specs (one per beat) with the framing,
                 room, lighting, expression, gesture and spoken line turned into a prompt. Nothing renders:
                 each spec goes through the normal check -> confirm gate.
  3. assemble  : approved keyframe stills become one video with v_me's camera moves and crossfades.
  4. export    : finished stills go into a videos-repo project (projects/<id>/img/) with a credits row.

STATUS: logic is tested on the demo engine. The v_me renderer itself (`npm run performer:render`) lives
outside this repo and has not been run from here; `stills_command` only prints the command."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from PIL import Image

from . import config, refs
from .engines.video import PY_MOVES, ffmpeg
from .files import slugify

WORDS_PER_SEC = 2.3                     # v_me's own planning figure for the default voice
GESTURE_SECS = {"wave": 2.4, "point": 2.2, "present": 2.4, "thumbsUp": 2.0, "think": 2.8, "clap": 2.0, "shrug": 2.0, "bow": 2.2, "nod": 1.4, "shake": 1.5}
BLOCKING = {"say", "wait", "walkTo", "walk"}

FRAMING_TEXT = {"closeup": "close-up portrait, head and shoulders", "halfbody": "medium shot, framed from the hips up",
                "fullbody": "full-length shot, whole body and floor visible"}
ROOM_TEXT = {"living-room": "in a modern apartment living room", "tv": "in a living room in front of a television", "kitchen": "in a kitchen",
             "bedroom": "in a bedroom", "dining": "at a dining table in an apartment", "apartment": "inside a modern apartment",
             "studio": "in a photo studio with a plain backdrop", "streamingRoom": "in a streamer's room with soft LED lights",
             "neonCity": "on a neon-lit city street at night", "nature": "outdoors in a green landscape", "greenScreen": "against a plain green backdrop", "none": ""}
LIGHT_TEXT = {"studioSoft": "soft even studio lighting", "neonCyberpunk": "magenta and cyan neon lighting", "dramaticWarm": "warm, moody, dramatic lighting"}
EXPR_TEXT = {"happy": "smiling warmly", "angry": "angry expression", "sad": "sad expression", "relaxed": "relaxed calm expression",
             "surprised": "surprised, eyebrows raised", "neutral": "neutral expression"}
GESTURE_TEXT = {"wave": "raising one hand in a friendly wave", "point": "pointing one arm forward", "present": "one arm out to the side, palm up",
                "thumbsUp": "giving a thumbs up", "think": "one hand on the chin, thinking", "clap": "clapping their hands", "shrug": "shrugging, both arms out",
                "bow": "bowing forward politely", "nod": "nodding", "shake": "shaking their head"}
POSE_TEXT = {"rest": "standing relaxed", "openArms": "arms open wide", "handsClasped": "hands clasped in front", "thinking": "thoughtful pose"}
MOVE_FOR = {"cut": None, "ease": "push_in", "dolly": "push_in", "orbit": "drift"}


class ScriptError(ValueError):
    pass


# ---------- 1. reading a script -------------------------------------------------------------------

def load_script(path: str | Path) -> dict:
    try:
        s = json.loads(Path(path).read_text())
    except (OSError, ValueError) as e:
        raise ScriptError(f"Cannot read {path}: {e}")
    errs = []
    if not isinstance(s, dict) or s.get("version") != 1:
        errs.append("`version` must be 1")
    if not isinstance(s.get("cues"), list) or not s.get("cues"):
        errs.append("`cues` must be a non-empty list")
    else:
        for i, c in enumerate(s["cues"]):
            if not isinstance(c, dict) or not isinstance(c.get("do"), str):
                errs.append(f"cue {i} needs a `do` field")
    if errs:
        raise ScriptError("; ".join(errs))
    return s


def _speech_secs(cue: dict, rate: float) -> float:
    words = len(re.findall(r"\S+", str(cue.get("text", ""))))
    return max(0.8, words / (WORDS_PER_SEC * (rate or 1.0)))


def timeline(script: dict) -> list[dict]:
    """Start/end for every cue using v_me's cursor model. `say` length is estimated from the word count
    (the real renderer measures the audio), so times are approximate."""
    rate = float((script.get("setup", {}).get("voice") or {}).get("rate") or 1.0)
    cursor, marks, out = 0.0, {}, []
    for i, c in enumerate(script["cues"]):
        do = c["do"]
        start = cursor
        if "after" in c and c["after"] in marks:
            start = marks[c["after"]]
        if "at" in c:
            start = float(c["at"])
        start += float(c.get("offset", 0) or 0)
        if do == "say":
            dur = _speech_secs(c, rate)
        elif do == "wait":
            dur = float(c.get("duration", 1))
        elif do in ("walkTo", "walk"):
            dur = float(c.get("duration", 3))
        elif do == "gesture":
            dur = float(c.get("duration") or GESTURE_SECS.get(c.get("name"), 2.0)) / float(c.get("speed", 1) or 1)
        else:
            dur = float(c.get("duration", 0) or 0)
        if do == "mark":
            marks[c.get("name", "")] = start
        out.append({"i": i, "do": do, "start": round(start, 2), "end": round(start + dur, 2), "cue": c})
        if do in BLOCKING or c.get("wait"):
            cursor = start + dur
    return out


# ---------- 2. storyboard --------------------------------------------------------------------------

def keyframes(script: dict, max_shots: int = 12, min_gap: float = 2.0) -> list[dict]:
    """One keyframe per beat: each spoken line, plus camera/background/lighting cuts. Beats closer than
    `min_gap` merge; if there are more than `max_shots` the shortest gaps merge first."""
    setup = script.get("setup", {})
    st = {"framing": setup.get("camera") if setup.get("camera") in FRAMING_TEXT else "closeup", "orbit": 0.0,
          "room": setup.get("background") or "living-room", "lighting": setup.get("lighting") or "studioSoft",
          "expression": None, "gesture": None, "pose": None, "move": None}
    tl = timeline(script)
    total = max((e["end"] for e in tl), default=0) or 1.0
    beats: list[dict] = []

    def snap(t: float, line: str = "") -> None:
        beats.append({"t": round(t, 2), "line": line, **{k: st[k] for k in ("framing", "orbit", "room", "lighting", "expression", "gesture", "pose", "move")}})

    snap(0.0)
    for e in tl:
        c, do = e["cue"], e["do"]
        if do == "camera":
            if c.get("preset") in FRAMING_TEXT:
                st["framing"] = c["preset"]
            elif c.get("rig") == "follow":
                st["framing"] = "fullbody"
            elif c.get("rig") == "selfie":
                st["framing"] = "closeup"
            if "orbit" in c:
                st["orbit"] = float(c["orbit"])
            st["move"] = MOVE_FOR.get(c.get("move", "ease"), "push_in")
            snap(e["start"])
            st["move"] = None
        elif do == "background":
            st["room"] = c.get("value") or st["room"]
            snap(e["start"])
        elif do == "lighting":
            st["lighting"] = c.get("value") or st["lighting"]
            snap(e["start"])
        elif do == "expression":
            st["expression"] = c.get("name")
        elif do == "gesture":
            st["gesture"] = c.get("name")
        elif do == "pose":
            st["pose"] = c.get("name")
        elif do == "say":
            if c.get("emotion"):
                st["expression"] = c["emotion"]
            snap(e["start"], str(c.get("text", "")))
            st["gesture"] = st["pose"] = None
        elif do in ("walkTo", "walk"):
            st["framing"] = "fullbody"
            snap(e["start"])
    # merge beats that are too close: keep the later state, keep any spoken line
    merged: list[dict] = []
    for b in beats:
        if merged and b["t"] - merged[-1]["t"] < min_gap:
            keep = merged[-1]
            keep.update({k: v for k, v in b.items() if k not in ("t", "line") and v is not None})
            keep["line"] = (keep["line"] + " " + b["line"]).strip()
        else:
            merged.append(dict(b))
    while len(merged) > max_shots:
        gaps = [(merged[i + 1]["t"] - merged[i]["t"], i) for i in range(len(merged) - 1)]
        _, i = min(gaps)
        a, b = merged[i], merged.pop(i + 1)
        a.update({k: v for k, v in b.items() if k not in ("t", "line") and v is not None})
        a["line"] = (a["line"] + " " + b["line"]).strip()
    for i, b in enumerate(merged):
        end = merged[i + 1]["t"] if i + 1 < len(merged) else total
        b["seconds"] = round(max(1.0, end - b["t"]), 2)
    return merged


def beat_prompt(b: dict) -> dict:
    """PromptParts fields for one keyframe."""
    subject = ", ".join(x for x in (EXPR_TEXT.get(b.get("expression") or ""), GESTURE_TEXT.get(b.get("gesture") or ""), POSE_TEXT.get(b.get("pose") or "")) if x)
    cam = FRAMING_TEXT.get(b["framing"], "")
    o = b.get("orbit") or 0
    if abs(o) >= 15:
        cam += f", camera angled to the subject's {'left' if o > 0 else 'right'}"
    return {"subject": subject, "scene": ROOM_TEXT.get(b["room"], ""), "camera": cam, "lighting": LIGHT_TEXT.get(b["lighting"], "")}


def _find_ref(prefix: str) -> dict | None:
    for r in refs.list_all():
        if r["name"].lower() == prefix.lower():
            return r
    return None


def out_size(script: dict) -> tuple[int, int]:
    f = script.get("meta", {}).get("format", {})
    w, h = int(f.get("width", 1080)), int(f.get("height", 1920))
    return (512, 896) if h > w else (896, 512) if w > h else (640, 640)


def storyboard(script_path: str | Path, character: str | None = None, name: str | None = None, max_shots: int = 12,
               out_dir: Path | None = None) -> dict:
    """Write one draft spec per keyframe plus `<name>.storyboard.json`. Specs still have to be checked and confirmed."""
    script = load_script(script_path)
    name = slugify(name or Path(script_path).stem.replace(".vme", ""))
    out_dir = out_dir or config.SPECS
    out_dir.mkdir(parents=True, exist_ok=True)
    w, h = out_size(script)
    kfs = keyframes(script, max_shots=max_shots)
    manifest = {"name": name, "script": str(script_path), "size": [w, h], "shots": []}
    for i, b in enumerate(kfs, 1):
        spec = {"id": f"{name}-{i:02d}", "title": f"{name} shot {i}", "prompt": beat_prompt(b), "output": {"width": w, "height": h, "count": 1}, "refs": []}
        if character:
            spec["characters"] = [{"slug": character}]
        room = _find_ref(f"v_me:room:{b['room']}")
        if room:
            spec["refs"].append({"id": room["id"], "role": "location_inspiration", "strength": 0.7})
        pose_key = b.get("gesture") or b.get("pose")
        pose = _find_ref(f"v_me:pose:{pose_key}") if pose_key else None
        if pose:
            spec["refs"].append({"id": pose["id"], "role": "pose", "strength": 0.8})
        spec["notes"] = f"v_me beat at {b['t']}s: {b['line'] or '(no line)'}"
        path = out_dir / f"{spec['id']}.json"
        path.write_text(json.dumps(spec, indent=2))
        manifest["shots"].append({**b, "spec": path.name, "id": spec["id"], "has_room_ref": bool(room), "has_pose_ref": bool(pose)})
    mp = out_dir / f"{name}.storyboard.json"
    mp.write_text(json.dumps(manifest, indent=2))
    manifest["manifest"] = str(mp)
    return manifest


def stills_command(script_path: str | Path, kfs: list[dict], vme_dir: str = "../v_me") -> str:
    """The v_me command that would render a reference still at each keyframe time (per v_me's PERFORMER_MODE docs)."""
    times = ",".join(str(max(0.1, b["t"] + 0.5)) for b in kfs)
    return f"cd {vme_dir} && npm run performer:render -- {script_path} --stills {times}"


# ---------- 3. reference import -------------------------------------------------------------------

def import_refs(paths: list[str | Path], kind: str) -> list[dict]:
    """Register v_me stills as reference images. `kind` is room | pose. The file stem is the key:
    kitchen.png -> "v_me:room:kitchen", wave.png -> "v_me:pose:wave"."""
    if kind not in ("room", "pose"):
        raise ScriptError("kind must be 'room' or 'pose'")
    out = []
    for p in paths:
        p = Path(p)
        r = refs.add(p.read_bytes(), name=f"v_me:{kind}:{p.stem}")
        if kind == "pose":
            r = refs.update(r["id"], {"people": 1, "body": "full"})
        out.append(r)
    return out


# ---------- 4. assemble stills into a video --------------------------------------------------------

def _segment_frames(img: Image.Image, move: str | None, seconds: float, fps: int, size: tuple[int, int]):
    zf, xf, yf = PY_MOVES.get(move or "", (lambda t: 1.0, lambda t: 0.5, lambda t: 0.5))
    w, h = img.size
    n = max(2, round(seconds * fps))
    for i in range(n):
        t = i / (n - 1)
        z = zf(t)
        cw, ch = w / z, h / z
        cx = min(max(xf(t) * w, cw / 2), w - cw / 2)
        cy = min(max(yf(t) * h, ch / 2), h - ch / 2)
        yield img.resize(size, Image.BICUBIC, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))


def assemble(manifest: dict, stills: dict[str, Path], fps: int = 24, fade: float = 0.3, out: Path | None = None) -> Path:
    """Stills keyed by shot id -> one video. Each shot gets v_me's camera move (or a gentle push when none), neighbours
    crossfade. MP4 with ffmpeg, otherwise an animated WebP at 12 fps. Returns the file saved in outputs."""
    use_ff = bool(ffmpeg())
    fps = fps if use_ff else min(fps, 12)
    size = tuple(manifest["size"])
    shots = [s for s in manifest["shots"] if s["id"] in stills]
    if not shots:
        raise ScriptError("None of the storyboard shots has a still yet. Render and approve at least one.")
    fade_n = max(0, round(fade * fps))
    with tempfile.TemporaryDirectory(prefix="pg-vme-") as td:
        tmp = Path(td)
        idx, tail = 0, []
        webp: list[Image.Image] = []
        for s in shots:
            img = Image.open(stills[s["id"]]).convert("RGB").resize(size)
            frames = list(_segment_frames(img, s.get("move") or "push_in", s["seconds"], fps, size))
            for k, fr in enumerate(frames[:fade_n]):                      # crossfade the head with the previous tail
                if tail:
                    fr = Image.blend(tail[min(k, len(tail) - 1)], fr, (k + 1) / (fade_n + 1))
                frames[k] = fr
            body, tail = frames[:-fade_n] if fade_n else frames, frames[-fade_n:] if fade_n else []
            for fr in body:
                (webp.append(fr) if not use_ff else fr.save(tmp / f"f{idx:06d}.png"))
                idx += 1
        for fr in tail:
            (webp.append(fr) if not use_ff else fr.save(tmp / f"f{idx:06d}.png"))
            idx += 1
        raw = tmp / ("raw.mp4" if use_ff else "raw.webp")
        if use_ff:
            subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(tmp / "f%06d.png"), "-c:v", "libx264", "-crf", "16",
                            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(raw)], check=True)
        else:
            webp[0].save(raw, save_all=True, append_images=webp[1:], duration=round(1000 / fps), loop=0, quality=85, method=4)
        from . import outputs
        spec = {"id": manifest["name"] + "-sequence", "source_shots": [s["id"] for s in shots], "script": manifest.get("script", "")}
        return outputs.save_video(raw, spec, "vme-assemble", 0)


def latest_stills(manifest: dict, final_only: bool = False) -> dict[str, Path]:
    """Newest rendered picture for each storyboard shot id (finals beat drafts)."""
    ids = {s["id"] for s in manifest["shots"]}
    best: dict[str, tuple[int, float, Path]] = {}
    for side in config.OUTPUTS.glob("*/*.json"):
        if side.parent.name.startswith("."):
            continue
        try:
            d = json.loads(side.read_text())
        except (OSError, ValueError):
            continue
        sid = (d.get("spec") or {}).get("id")
        if d.get("kind") != "image" or sid not in ids or (final_only and d.get("mode") != "final"):
            continue
        key = (1 if d.get("mode") == "final" else 0, d.get("created", 0), side.parent / d["file"])
        if sid not in best or key[:2] > best[sid][:2]:
            best[sid] = key
    return {k: v[2] for k, v in best.items()}


# ---------- 5. export to the videos repo ------------------------------------------------------------

class ExportRefused(RuntimeError):
    pass


def _sidecar(img_path: Path) -> dict:
    try:
        return json.loads(img_path.with_suffix(".json").read_text())
    except (OSError, ValueError):
        return {}


def export_to_videos(images: list[str | Path], videos_repo: str | Path, project: str, include_people: bool = False, start: int | None = None) -> list[Path]:
    """Copy finished stills into <videos>/projects/<project>/img/ as clean JPEGs (no embedded spec, so no prompts or
    character names reach a public repo) and add rows to image-credits.md. Never runs git: the owner commits."""
    repo = Path(videos_repo)
    proj = repo / "projects" / project
    if not (repo / "projects").is_dir():
        raise ExportRefused(f"{repo} does not look like the videos repo (no projects/ folder).")
    img_dir = proj / "img"
    img_dir.mkdir(parents=True, exist_ok=True)
    from .library import Library
    lib, blocked = Library(), []
    for p in images:
        for c in _sidecar(Path(p)).get("spec", {}).get("characters", []) or []:
            try:
                ok = lib.has_consent(c["slug"], "publish")
            except KeyError:
                ok = False
            if not ok:
                blocked.append(f"{Path(p).name} ({c['slug']})")
    if blocked:
        raise ExportRefused("The videos repo is public and these people have no publish consent recorded: " + ", ".join(sorted(set(blocked))) +
                            ". Tick 'may be published' for them in People first. (--include-people no longer overrides this.)")
    taken = [int(m.group(1)) for f in img_dir.glob("*.jpg") if (m := re.match(r"(\d+)", f.stem))]
    n = start if start is not None else (max(taken, default=0) + 1)
    done, rows = [], []
    for p in images:
        p = Path(p)
        dest = img_dir / f"{n:02d}.jpg"
        with Image.open(p) as im:
            im.convert("RGB").save(dest, quality=92)
        side = _sidecar(p)
        rows.append(f"| {n:02d} | AI-generated picture (photogen, {side.get('engine', 'local')}), {time.strftime('%Y-%m-%d')} | generated locally for this video | not a photograph; no licence needed | none |")
        done.append(dest)
        n += 1
    credits = proj / "image-credits.md"
    head = "\n## AI-generated pictures\n\nThese were generated on the owner's own computer. They are not photographs and do not show real events.\n\n| Shot | Picture | By | Licence | Source |\n|---|---|---|---|---|\n"
    text = credits.read_text() if credits.exists() else f"# Picture credits: {project}\n"
    if "## AI-generated pictures" not in text:
        text += head
    text = text.rstrip("\n") + "\n" + "\n".join(rows) + "\n"
    credits.write_text(text)
    return done
