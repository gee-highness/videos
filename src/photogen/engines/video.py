"""Video: from a still, or from text.

  pan_zoom : ffmpeg camera move over the still (push in, pull out, pan, drift). Instant, real, works today.
  wan_i2v  : Wan 2.2 TI2V 5B animates the still (sd.cpp). Hours on this CPU. Run it overnight.
  wan_t2v  : Wan 2.1 1.3B text-to-video (sd.cpp). Slowest per second of footage, lowest detail.

Optional smoothing re-times the clip to 30 fps with ffmpeg motion interpolation.
STATUS: pan_zoom + smoothing are real and tested. Wan modes are written from the upstream docs, not yet run here."""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field
from PIL import Image

from .. import config, models
from .base import Cancelled, JobContext
from . import sdcpp

NEG_WAN = "static, still image, blurry, low quality, jpeg artifacts, deformed, extra fingers, bad hands, bad face, watermark, text"
MOVES = {
    "push_in": ("Slow push in", "zoom='1+0.25*on/{n}'", "x='iw/2-(iw/zoom/2)'", "y='ih/2-(ih/zoom/2)'"),
    "pull_out": ("Slow pull out", "zoom='1.25-0.25*on/{n}'", "x='iw/2-(iw/zoom/2)'", "y='ih/2-(ih/zoom/2)'"),
    "pan_left": ("Pan left", "zoom='1.18'", "x='(iw-iw/zoom)*(1-on/{n})'", "y='ih/2-(ih/zoom/2)'"),
    "pan_right": ("Pan right", "zoom='1.18'", "x='(iw-iw/zoom)*on/{n}'", "y='ih/2-(ih/zoom/2)'"),
    "drift": ("Gentle drift", "zoom='1.12+0.05*sin(on/{n}*3.14159)'", "x='(iw-iw/zoom)*(0.5+0.35*sin(on/{n}*6.28318))'", "y='(ih-ih/zoom)*(0.5+0.25*cos(on/{n}*6.28318))'"),
}


import math

# (zoom(t), centre_x(t), centre_y(t)) with t in 0..1. centre is the window centre as a fraction of the image.
PY_MOVES = {
    "push_in": (lambda t: 1 + 0.25 * t, lambda t: 0.5, lambda t: 0.5),
    "pull_out": (lambda t: 1.25 - 0.25 * t, lambda t: 0.5, lambda t: 0.5),
    "pan_left": (lambda t: 1.18, lambda t: 0.5 + 0.5 * (1 - 1 / 1.18) * (1 - 2 * t) * -1 * -1, lambda t: 0.5),
    "pan_right": (lambda t: 1.18, lambda t: 0.5 - 0.5 * (1 - 1 / 1.18) * (1 - 2 * t) , lambda t: 0.5),
    "drift": (lambda t: 1.12 + 0.05 * math.sin(t * math.pi), lambda t: 0.5 + 0.08 * math.sin(t * 2 * math.pi), lambda t: 0.5 + 0.05 * math.cos(t * 2 * math.pi)),
}


class VideoSpec(BaseModel):
    id: str = ""
    source: str | None = None                 # gallery item id ("2026-11-28/name"); required except for wan_t2v
    mode: Literal["pan_zoom", "parallax", "wan_i2v", "wan_t2v"] = "pan_zoom"
    move: str = "push_in"                     # pan_zoom preset
    prompt: str = ""                          # wan: what moves ("she turns and smiles, hair moves in the wind")
    seconds: float = Field(3.0, ge=1, le=12)
    fps: int = Field(24, ge=8, le=30)
    smooth: bool = False                      # interpolate to 30 fps
    strength: float = Field(0.03, ge=0.005, le=0.08)   # parallax depth strength
    width: int = 480
    height: int = 832
    seed: int = 42
    notes: str = ""

    def hash(self) -> str:
        import hashlib, json
        d = self.model_dump(); d.pop("notes", None)
        return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()[:16]


_ff_cache: tuple[str | None, str] | None = None


def ffmpeg_status() -> tuple[str | None, str]:
    """(path, problem). The binary must actually start: on Arch a partial upgrade can leave ffmpeg
    installed but unable to load a library, which would otherwise fail deep inside a render."""
    global _ff_cache
    if _ff_cache is None:
        path = shutil.which("ffmpeg")
        if not path:
            _ff_cache = (None, "ffmpeg is not installed (sudo pacman -S ffmpeg)")
        else:
            try:
                r = subprocess.run([path, "-version"], capture_output=True, text=True, timeout=20)
                if r.returncode == 0:
                    _ff_cache = (path, "")
                else:
                    err = (r.stderr or r.stdout).strip()
                    lib = re.search(r"loading shared libraries: (\S+?):", err)
                    why = f"it can't load the library {lib.group(1)}" if lib else err.splitlines()[-1][:100] if err else "it won't start"
                    _ff_cache = (None, f"ffmpeg is installed but broken: {why}. Fix: sudo pacman -Syu")
            except Exception as e:
                _ff_cache = (None, f"ffmpeg could not run: {e}")
    return _ff_cache


def ffmpeg() -> str | None:
    return ffmpeg_status()[0]


def wan_frames(seconds: float, fps: int = 16) -> int:
    """Wan wants 4k+1 frames."""
    n = max(5, round(seconds * fps))
    return (n // 4) * 4 + 1


def estimate_video(v: VideoSpec, settings: dict | None = None) -> dict:
    s = settings or config.load_settings()
    if v.mode == "parallax":
        n = v.seconds * v.fps
        return {"seconds": round(10 + n * 0.15), "minutes": round((10 + n * 0.15) / 60, 1), "peak_ram_gb": 0.8, "frames": round(n), "note": "2.5D depth move: a minute or less"}
    if v.mode == "pan_zoom":
        secs = 5 + v.seconds * v.fps * 0.05 + (v.seconds * 30 * 0.25 if v.smooth else 0)
        return {"seconds": round(secs), "minutes": round(secs / 60, 1), "peak_ram_gb": 0.5, "frames": round(v.seconds * v.fps), "note": "ffmpeg camera move: seconds, not minutes"}
    frames = wan_frames(v.seconds)
    lat = (frames - 1) / 4 + 1
    tok = (v.width / 16) * (v.height / 16) * lat
    params_b, steps, cfg_mult = (5.0, 20, 2) if v.mode == "wan_i2v" else (1.3, 25, 2)
    per_ktok = s["sdcpp_sec_per_ktok_step"] * params_b / 4
    secs = 120 + (tok / 1000) * per_ktok * steps * cfg_mult
    if v.smooth:
        secs += v.seconds * 30 * 0.25
    return {"seconds": round(secs), "minutes": round(secs / 60, 1), "peak_ram_gb": 4.2 if v.mode == "wan_i2v" else 3.9, "frames": frames, "tokens": round(tok),
            "note": "Rough estimate. Wan is very slow on a CPU: queue it and leave it running."}


def available_modes() -> dict[str, tuple[bool, str]]:
    ff, problem = ffmpeg_status()
    out = {"pan_zoom": (True, "ready" if ff else f"{problem}. Meanwhile it makes an animated WebP instead of an MP4")}
    out["parallax"] = (True, "ready (uses a depth model if installed, otherwise an estimate)")
    have_cli = bool(sdcpp.binary())
    for mode, keys in (("wan_i2v", ("wan_i2v", "wan_i2v_vae", "wan_t5")), ("wan_t2v", ("wan_t2v", "wan_t5"))):
        miss = [k for k in keys if not models.present(next(m for m in models.MANIFEST if m.key == k))]
        out[mode] = (have_cli and not miss, "ready" if have_cli and not miss else ("sd-cli not installed" if not have_cli else f"missing models: {', '.join(miss)} (photogen models install --group video)"))
    return out


class VideoEngine:
    name = "video"
    label = "Video (ffmpeg camera moves, Wan via sd.cpp)"
    capabilities = {"video"}

    def available(self) -> tuple[bool, str]:
        ok = available_modes()["pan_zoom"]
        return ok

    def render(self, spec: dict, mode: str, ctx: JobContext) -> list[tuple[Path, float]]:
        v = VideoSpec.model_validate(spec)
        t0 = time.time()
        with tempfile.TemporaryDirectory(prefix="pg-vid-") as td:
            tmp = Path(td)
            src = self._source(v, tmp) if v.source else None
            raw = tmp / ("raw.webp" if (v.mode in ("pan_zoom", "parallax") and not ffmpeg()) else "raw.mp4")
            if v.mode == "parallax":
                self._parallax(v, src, raw, tmp, ctx)
            elif v.mode == "pan_zoom":
                ctx.stage("Preparing")
                self._pan_zoom(v, src, raw, ctx)
            else:
                self._wan(v, src, raw, tmp, ctx)
            final = tmp / ("final" + raw.suffix)
            if v.smooth and raw.suffix == ".mp4":
                ctx.stage("Smoothing")
                self._smooth(raw, final, ctx)
            else:
                shutil.copy(raw, final)
            ctx.stage("Saving")
            keep = config.JOBS / ("video-last" + raw.suffix)
            keep.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(final, keep)
        return [(keep, time.time() - t0)]

    def _source(self, v: VideoSpec, tmp: Path) -> Path:
        day, stem = v.source.split("/", 1)
        png = (config.OUTPUTS / day / f"{stem}.png").resolve()
        png.relative_to(config.OUTPUTS.resolve())
        out = tmp / "src.png"
        Image.open(png).convert("RGB").save(out)
        return out

    def _run(self, cmd: list[str], ctx: JobContext, progress_re: str | None = None, total: int | None = None) -> str:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        tail: list[str] = []
        try:
            for line in proc.stdout:
                tail = (tail + [line.rstrip()])[-30:]
                if progress_re:
                    m = re.search(progress_re, line)
                    if m:
                        ctx.progress(int(m.group(1)), int(m.group(2)) if m.lastindex and m.lastindex >= 2 else (total or 100), None)
                ctx.check()
        except Cancelled:
            proc.terminate()
            try:
                proc.wait(10)
            except subprocess.TimeoutExpired:
                proc.kill()
            raise
        if proc.wait() != 0:
            raise RuntimeError(f"{Path(cmd[0]).name} failed. Last output:\n" + "\n".join(tail[-8:]))
        return "\n".join(tail)

    def _pan_zoom(self, v: VideoSpec, src: Path | None, out: Path, ctx: JobContext) -> None:
        if not src:
            raise RuntimeError("Pan & zoom needs a picture to move over. Pick one from the gallery.")
        if not ffmpeg():
            return self._pan_zoom_webp(v, src, out, ctx)
        label, z, x, y = MOVES.get(v.move, MOVES["push_in"])[0:4]
        n = max(2, round(v.seconds * v.fps))
        with Image.open(src) as im:
            w, h = im.size
        w, h = (w // 2) * 2, (h // 2) * 2
        vf = f"scale={w * 2}:{h * 2}:flags=lanczos,zoompan={z.format(n=n)}:{x.format(n=n)}:{y.format(n=n)}:d={n}:s={w}x{h}:fps={v.fps},format=yuv420p"
        ctx.stage("Rendering", label)
        self._run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(src), "-vf", vf, "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-movflags", "+faststart", str(out)],
                  ctx)
        ctx.progress(n, n, None)

    def _parallax(self, v: VideoSpec, src: Path | None, out: Path, tmp: Path, ctx: JobContext) -> None:
        if not src:
            raise RuntimeError("Parallax needs a picture. Pick one from the gallery.")
        from .. import parallax
        n = max(2, min(360, round(v.seconds * v.fps)))
        depth = models.find("depth", "*.png") if any(m.key == "depth" for m in models.MANIFEST) else None
        ctx.stage("Rendering", "Depth parallax")
        fr = []
        for i, f in enumerate(parallax.frames(Image.open(src), n, depth, v.strength)):
            fr.append(Image.fromarray(f))
            ctx.progress(i + 1, n, None)
            ctx.check()
        if not ffmpeg():
            fr[0].save(out, save_all=True, append_images=fr[1:], duration=round(1000 / v.fps), loop=0, quality=88, method=4)
            return
        d = tmp / "pf"
        d.mkdir()
        for i, f in enumerate(fr):
            f.save(d / f"{i:04d}.png")
        w, h = fr[0].size
        self._run([ffmpeg(), "-y", "-loglevel", "error", "-framerate", str(v.fps), "-i", str(d / "%04d.png"), "-vf", f"scale={(w // 2) * 2}:{(h // 2) * 2},format=yuv420p",
                   "-c:v", "libx264", "-crf", "16", "-movflags", "+faststart", str(out)], ctx)

    def _pan_zoom_webp(self, v: VideoSpec, src: Path, out: Path, ctx: JobContext) -> None:
        """No working ffmpeg: render the same camera move with Pillow into an animated WebP (plays in any browser)."""
        zf, xf, yf = PY_MOVES.get(v.move, PY_MOVES["push_in"])
        n = max(2, min(240, round(v.seconds * v.fps)))
        img = Image.open(src).convert("RGB")
        w, h = img.size
        ctx.stage("Rendering", f"{MOVES.get(v.move, MOVES['push_in'])[0]} (animated WebP, ffmpeg unavailable)")
        frames = []
        for i in range(n):
            t = i / (n - 1)
            z = zf(t)
            cw, ch = w / z, h / z
            cx = min(max(xf(t) * w, cw / 2), w - cw / 2)
            cy = min(max(yf(t) * h, ch / 2), h - ch / 2)
            frames.append(img.resize((w, h), Image.BICUBIC, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)))
            ctx.progress(i + 1, n, None)
        frames[0].save(out, save_all=True, append_images=frames[1:], duration=round(1000 / v.fps), loop=0, quality=88, method=4)

    def _wan(self, v: VideoSpec, src: Path | None, out: Path, tmp: Path, ctx: JobContext) -> None:
        i2v = v.mode == "wan_i2v"
        if i2v and not src:
            raise RuntimeError("Image-to-video needs a picture. Pick one from the gallery.")
        ok, why = available_modes()[v.mode]
        if not ok:
            raise RuntimeError(f"{v.mode} unavailable: {why}")
        dif = models.find("wan_i2v", "*.gguf") if i2v else models.find("wan_t2v", "wan2.1_t2v*.safetensors")
        vae = models.find("wan_i2v_vae", "wan2.2_vae.safetensors") if i2v else models.find("wan_t2v", "wan_2.1_vae.safetensors")
        t5 = models.find("wan_t5", "*.gguf")
        frames = wan_frames(v.seconds)
        w, h = (v.width // 16) * 16, (v.height // 16) * 16
        threads = str(int(config.load_settings()["threads"]))
        outp = tmp / "wan.mp4"
        cmd = [sdcpp.binary(), "-M", "vid_gen", "--diffusion-model", str(dif), "--vae", str(vae), "--t5xxl", str(t5), "-p", v.prompt or "gentle natural motion",
               "-n", NEG_WAN, "--cfg-scale", "6.0", "--sampling-method", "euler", "--flow-shift", "3.0", "-W", str(w), "-H", str(h),
               "--video-frames", str(frames), "--seed", str(v.seed), "-o", str(outp), "-t", threads, "-v"]
        if i2v:
            cmd += ["-i", str(src)]
        for flag in ("--offload-to-cpu", "--vae-tiling", "--temporal-tiling", "--diffusion-fa"):
            if sdcpp.supports(flag):
                cmd.append(flag)
        ctx.stage("Rendering", f"{frames} frames at {w}x{h}: this takes a long time")
        self._run(cmd, ctx, progress_re=r"(\d+)\s*/\s*(\d+)\s*-\s*[\d.]+\s*(?:s/it|it/s)")
        produced = outp if outp.exists() else next(iter(sorted(tmp.glob("wan*.*"), key=lambda p: p.stat().st_mtime, reverse=True)), None)
        if not produced or not produced.exists():
            raise RuntimeError("Wan finished but no video file was found")
        if produced.suffix.lower() != ".mp4" and ffmpeg():          # sd.cpp may write .avi/.webm: normalise to mp4
            self._run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(produced), "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(out)], ctx)
        else:
            shutil.copy(produced, out)

    def _smooth(self, src: Path, out: Path, ctx: JobContext) -> None:
        if not ffmpeg():
            shutil.copy(src, out)
            return
        rife = shutil.which("rife-ncnn-vulkan")
        if rife:                                   # neural interpolation (Vulkan): far cleaner than minterpolate
            try:
                d = out.parent / "rife"
                (d / "in").mkdir(parents=True, exist_ok=True)
                (d / "out").mkdir(exist_ok=True)
                self._run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(src), str(d / "in" / "%05d.png")], ctx)
                n = len(list((d / "in").glob("*.png")))
                self._run([rife, "-i", str(d / "in"), "-o", str(d / "out"), "-n", str(n * 2)], ctx)
                fps = 48                                   # RIFE doubles the frame count; the filter below resamples to 30 fps
                self._run([ffmpeg(), "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(d / "out" / "%08d.png"), "-vf", "fps=30,format=yuv420p",
                           "-c:v", "libx264", "-crf", "16", "-movflags", "+faststart", str(out)], ctx)
                return
            except Exception:
                pass                                # fall back to minterpolate
        self._run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(src), "-vf", "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,format=yuv420p",
                   "-c:v", "libx264", "-crf", "16", "-movflags", "+faststart", str(out)], ctx)
