"""photogen selftest: every feature, one command. Each check returns pass / fail / skip (with the reason).
Real-model checks skip cleanly when the model or binary is missing, so the same command works in CI (demo only)
and on the real machine (everything)."""
from __future__ import annotations

import json
import tempfile
import time
import traceback
from pathlib import Path

from PIL import Image

from . import config

PASS, FAIL, SKIP = "pass", "fail", "skip"


class Skip(Exception):
    pass


def _tiny_spec(model: str = "auto", seed: int = 7) -> dict:
    return {"id": "selftest", "prompt": {"subject": "a lighthouse at dusk"}, "allow_anonymous": True, "model": model,
            "output": {"width": 256, "height": 256, "count": 1}, "sampling": {"seed": seed, "steps": 4},
            "post": {"verify_likeness": False, "auto_retry": 0, "upscale": "none"}}


def _noise(w: int = 96, h: int = 128) -> Image.Image:
    return Image.effect_noise((w, h), 60).convert("RGB")


class _Ctx:
    """Minimal JobContext for engines."""
    def __init__(self):
        from .engines.base import JobContext
        self.ctx = JobContext(lambda *a: None, lambda *a: None, lambda: False)


# ---- checks ---------------------------------------------------------------------------------
def c_spec_gate():
    from . import service
    from .spec import Spec
    s = Spec.model_validate(_tiny_spec())
    assert s.hash() == Spec.model_validate(_tiny_spec()).hash()
    r = service.check(_tiny_spec())
    assert r["spec_hash"] and "estimate" in r
    class J:
        def submit(self, *a, **k): raise AssertionError("must not start")
    try:
        service.submit(J(), r["spec"], "draft", r["spec_hash"], False)
    except service.Refused:
        return "unconfirmed submit refused"
    raise AssertionError("an unconfirmed render was accepted")


def c_demo_render():
    from .engines.mock import MockEngine
    from .engines.base import JobContext
    out = MockEngine().render(_tiny_spec(), "draft", JobContext(lambda *a: None, lambda *a: None, lambda: False))
    assert out and out[0][0].size[0] > 0
    return f"{out[0][0].size[0]}x{out[0][0].size[1]}"


def c_placement():
    from . import placement
    out = placement.composite_into_location(Image.new("RGB", (64, 64), "red"), Image.new("RGB", (64, 64), "blue"), [0.4, 0.4, 0.2, 0.2])
    assert out.getpixel((0, 0)) == (0, 0, 255)
    return "box composite ok"


def c_parallax():
    from . import parallax
    fr = list(parallax.frames(_noise(), 6))
    assert len(fr) == 6
    return "6 frames"


def c_pan_zoom():
    from .engines.video import VideoEngine, VideoSpec
    from .engines.base import JobContext
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "s.png"
        _noise(160, 240).save(src)
        v = VideoSpec(mode="pan_zoom", seconds=1, fps=8, width=160, height=240)
        out = Path(td) / "o.webp"
        VideoEngine()._pan_zoom_webp(v, src, out, JobContext(lambda *a: None, lambda *a: None, lambda: False))
        assert out.stat().st_size > 0
    return "webp ok"


def c_ffmpeg():
    from .engines.video import ffmpeg_status
    path, problem = ffmpeg_status()
    if not path:
        raise Skip(problem)
    return path


def c_upscale():
    from . import post
    out = post.upscale(_noise(64, 64), "2x")
    assert out.size == (128, 128)
    import shutil
    return "Real-ESRGAN" if shutil.which("realesrgan-ncnn-vulkan") else "Lanczos fallback (Real-ESRGAN not installed)"


def c_ram():
    from .estimate import system_ram
    r = system_ram()
    if not r["total_gb"]:
        raise Skip("cannot read /proc/meminfo")
    return f"{r['available_gb']} GB free of {r['total_gb']} GB"


def c_sdcli_flags():
    from .engines import sdcpp
    if not sdcpp.binary():
        raise Skip("sd-cli not installed")
    need = ["--diffusion-model", "--llm", "--vae", "-r", "--cfg-scale", "--steps", "--seed", "-o"]
    missing = [f for f in need if not sdcpp.supports(f)]
    assert not missing, "sd-cli does not know: " + ", ".join(missing)
    return "all flags present"


def _real_render(model: str):
    from .engines import sdcpp
    ok, why = sdcpp.SDCpp().available()
    if not ok:
        raise Skip(why)
    ready, why = sdcpp.recipe_ready(model)
    if not ready:
        raise Skip(why)
    from . import ramguard
    ok, why = ramguard.require_free(ramguard.SDCPP_MIN_FREE_GB, "A real render")
    if not ok:
        raise Skip(why)
    from .engines.base import JobContext
    t = time.time()
    out = sdcpp.SDCpp().render(_tiny_spec(model), "draft", JobContext(lambda *a: None, lambda *a: None, lambda: False))
    img = out[0][0]
    assert img.size[0] >= 128 and img.getextrema() != ((0, 0),) * 3, "output is empty or black"
    return f"{img.size[0]}x{img.size[1]} in {time.time() - t:.0f}s"


def c_klein():
    return _real_render("klein")


def c_realistic():
    return _real_render("realistic")


def c_zimage():
    return _real_render("zimage")


def c_faces():
    from .faces import get_backend
    b = get_backend()
    if b.name != "insightface":
        raise Skip("InsightFace not installed (demo detector in use)")
    return "insightface ready"


def c_rife():
    import shutil
    if not shutil.which("rife-ncnn-vulkan"):
        raise Skip("rife-ncnn-vulkan not installed (ffmpeg minterpolate is used)")
    return "found"


def c_wan():
    from .engines.video import available_modes
    ok, why = available_modes()["wan_i2v"]
    if not ok:
        raise Skip(why)
    raise Skip("Wan render only runs with --slow")


CHECKS = [("Spec gate refuses unconfirmed renders", c_spec_gate), ("Demo engine render", c_demo_render), ("RAM readable", c_ram),
          ("Exact-place compositing", c_placement), ("Depth parallax frames", c_parallax), ("Pan & zoom (WebP)", c_pan_zoom),
          ("ffmpeg starts", c_ffmpeg), ("Upscaler", c_upscale), ("Face recognition backend", c_faces), ("sd-cli flags", c_sdcli_flags),
          ("FLUX.2 klein tiny render", c_klein), ("Z-Image tiny render", c_zimage), ("Realistic Vision tiny render", c_realistic), ("RIFE interpolation", c_rife), ("Wan image-to-video", c_wan)]


def run(only: str | None = None, log=print) -> dict:
    results = []
    for name, fn in CHECKS:
        if only and only.lower() not in name.lower():
            continue
        t = time.time()
        try:
            note, state = fn() or "", PASS
        except Skip as e:
            note, state = str(e), SKIP
        except Exception as e:
            note, state = f"{type(e).__name__}: {e}", FAIL
            note += " | " + traceback.format_exc().strip().splitlines()[-3].strip()
        results.append({"name": name, "state": state, "note": note, "seconds": round(time.time() - t, 1)})
        log(f"  {'PASS' if state == PASS else 'FAIL' if state == FAIL else 'skip'}  {name}: {note}")
    summary = {"when": time.strftime("%Y-%m-%d %H:%M:%S"), "results": results,
               "passed": sum(r["state"] == PASS for r in results), "failed": sum(r["state"] == FAIL for r in results),
               "skipped": sum(r["state"] == SKIP for r in results)}
    try:
        config.JOBS.mkdir(parents=True, exist_ok=True)
        (config.JOBS / "selftest.json").write_text(json.dumps(summary, indent=2))
    except OSError:
        pass
    return summary
