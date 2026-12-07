"""Time and RAM estimates for the real (CPU) engine. Shown before every render."""
from __future__ import annotations

from . import config
from .spec import Spec, draft_size

# parameter counts (millions) for SD1.5-class components
UNET_M, CONTROLNET_M, TEXT_M, VAE_M = 860, 361, 123, 84


def system_ram() -> dict:
    info = {}
    try:
        for line in open("/proc/meminfo"):
            k, v = line.split(":")
            info[k] = int(v.split()[0]) / 1024 / 1024  # GB
    except OSError:
        pass
    return {
        "total_gb": round(info.get("MemTotal", 0), 2),
        "available_gb": round(info.get("MemAvailable", 0), 2),
        "swap_free_gb": round(info.get("SwapFree", 0), 2),
    }


def estimate_sdcpp(spec: Spec, mode: str, n_refs: int, settings: dict) -> dict:
    """DiT cost is dominated by image tokens: target image + every reference image all go through attention."""
    from .engines.sdcpp import RECIPES, pick_model
    name = pick_model(spec)
    draft = mode == "draft"
    w, h = draft_size(spec.output.width, spec.output.height) if draft else (spec.output.width, spec.output.height)
    steps = 3 if (draft and name == "klein") else RECIPES[name]["steps"]
    tok = (w / 16) * (h / 16)
    ref_tok = n_refs * (0.7 if draft else 1.0) ** 2 * (384 / 16) ** 2        # refs are capped near 384px
    secs_step = (tok + ref_tok) / 1000 * settings["sdcpp_sec_per_ktok_step"]
    load = 300 + 10 * n_refs                                                 # measured: ~5 min to map and warm the models from disk
    secs = (load + secs_step * steps) * spec.output.count
    peak = 2.6 + 0.4 + 0.8 * (tok + ref_tok) / 1500                          # quantized DiT, offloaded encoder, activations
    return {"mode": mode, "seconds": round(secs), "minutes": round(secs / 60, 1), "peak_ram_gb": round(peak, 1), "size": [w, h],
            "steps": steps, "model": name, "refs": n_refs, "stages": {"load": round(load), "sampling": round(secs_step * steps), "post": 0}}


REALISTIC_SEC_PER_STEP_MP = 160.0


def estimate_realistic(spec: Spec, mode: str, settings: dict) -> dict:
    """SD 1.5 UNet through sd-cli: cost scales with pixels x steps; no references, identity lock or face restore."""
    draft = mode == "draft"
    w, h = draft_size(spec.output.width, spec.output.height) if draft else (spec.output.width, spec.output.height)
    mp, steps = w * h / 1e6, 12 if draft else spec.sampling.steps
    load = 150                                                                # map ~2 GB of weights from disk
    # Measured 2026-12-01: 512x640, 25 steps took 47 min while the machine was swapping (~300 s/step/MP); ~160 s/step/MP with free RAM.
    secs = (load + REALISTIC_SEC_PER_STEP_MP * mp * steps) * spec.output.count
    if not draft and spec.characters and spec.post.identity_lock:
        from . import swap
        if swap.available():
            secs += 90 * spec.output.count                                    # load the face models, swap, paste back
    if not draft and spec.post.upscale != "none":
        secs += 60 * spec.output.count
    return {"mode": mode, "seconds": round(secs), "minutes": round(secs / 60, 1), "peak_ram_gb": round(2.4 + 1.2 * mp, 1), "size": [w, h],
            "steps": steps, "model": "realistic", "refs": 0, "stages": {"load": load, "sampling": round(secs - load), "post": 0}}


def estimate(spec: Spec, mode: str = "final", pose_people: int = 0, settings: dict | None = None) -> dict:
    s = settings or config.load_settings()
    if spec.model == "realistic":
        return estimate_realistic(spec, mode, s)
    if spec.model in ("klein", "zimage") or (spec.model == "auto" and _sdcpp_ready()):
        n_refs = (len(spec.characters) + sum(1 for r in spec.refs if r.role)) if (spec.model != "zimage") else 0
        return estimate_sdcpp(spec, mode, n_refs, s)
    draft = mode == "draft"
    w, h = draft_size(spec.output.width, spec.output.height) if draft else (spec.output.width, spec.output.height)
    mp = w * h / 1e6
    fast = (not draft) and spec.sampling.fast
    steps = 6 if draft else 8 if fast else spec.sampling.steps
    n_cn = 1 if pose_people > 0 else 0
    has_faceid = (not draft) and len(spec.characters) == 1
    spstep = s["sec_per_step_mp"] * mp
    spstep *= 0.55 if (draft or fast) else 1.0  # LCM runs without classifier-free guidance
    spstep *= 1 + 0.35 * n_cn
    spstep *= 1.12 if has_faceid else 1.0
    sample = spstep * steps * spec.output.count
    load = 45 + 15 * n_cn
    post = 0.0
    if not draft:
        faces = max(1, len(spec.characters))
        if spec.post.identity_lock and spec.characters:
            post += 25 * faces * spec.output.count
        if spec.post.face_restore != "none":
            post += 30 * faces * spec.output.count
        if spec.post.upscale != "none":
            post += spstep * 12 * spec.output.count
    secs = load + sample + post
    bytes_per = 2 if s["dtype"] == "bf16" else 4
    peak = ((UNET_M + n_cn * CONTROLNET_M + TEXT_M + VAE_M) * 1e6 * bytes_per) / 1e9
    peak += 0.35 + 1.4 * mp                    # activations + python/runtime overhead
    return {
        "mode": mode,
        "seconds": round(secs),
        "minutes": round(secs / 60, 1),
        "peak_ram_gb": round(peak, 1),
        "size": [w, h],
        "steps": steps,
        "stages": {"load": round(load), "sampling": round(sample), "post": round(post)},
    }


def _sdcpp_ready() -> bool:
    try:
        from .engines import get_engine
        return get_engine(config.load_settings()["engine"]).name == "sdcpp"
    except Exception:
        return False


def fmt_duration(minutes: float) -> str:
    if minutes < 1:
        return "under a minute"
    if minutes < 60:
        return f"about {round(minutes)} min"
    h, m = divmod(round(minutes), 60)
    return f"about {h} h {m:02d} min"
