"""Model manifest + installer. This is the ONLY code that touches the network (`photogen models install`).

Repo ids and filenames were checked against the Hugging Face API on 2026-11-28. `photogen models status` shows what is present on disk."""
from __future__ import annotations

import shutil
from dataclasses import dataclass, field
from pathlib import Path

from . import config


@dataclass
class Model:
    key: str
    label: str
    phase: int
    repo: str
    dest: str                       # folder under models/
    files: list[str] = field(default_factory=list)       # allow_patterns for snapshot_download
    approx_gb: float = 0.0
    license: str = ""
    kind: str = "hf"                # hf | insightface
    group: str = "sd15"             # install group: sd15 | klein | zimage | video | tools


MANIFEST = [
    Model("sd15_config", "SD1.5 config + tokenizer (tiny, for offline loading)", 1, "stable-diffusion-v1-5/stable-diffusion-v1-5", "sd15_config",
          ["model_index.json", "scheduler/*.json", "text_encoder/config.json", "tokenizer/*", "unet/config.json", "vae/config.json",
           "feature_extractor/*"], 0.01, "CreativeML OpenRAIL-M"),
    Model("base", "Realistic Vision V6.0 B1 (photoreal SD1.5, fp16)", 1, "SG161222/Realistic_Vision_V6.0_B1_noVAE", "realistic_vision",
          ["Realistic_Vision_V6.0_NV_B1_fp16.safetensors"], 2.0, "CreativeML OpenRAIL-M"),
    Model("vae", "sd-vae-ft-mse", 1, "stabilityai/sd-vae-ft-mse", "vae", ["config.json", "diffusion_pytorch_model.safetensors"], 0.35, "MIT"),
    Model("taesd", "TAESD live previews", 1, "madebyollin/taesd", "taesd", ["config.json", "diffusion_pytorch_model.safetensors"], 0.01, "MIT"),
    Model("lcm", "LCM-LoRA SD1.5 (fast drafts)", 1, "latent-consistency/lcm-lora-sdv1-5", "lcm_lora", ["pytorch_lora_weights.safetensors"], 0.14, "OpenRAIL++"),
    Model("openpose", "ControlNet v1.1 OpenPose", 1, "lllyasviel/control_v11p_sd15_openpose", "controlnet_openpose",
          ["config.json", "diffusion_pytorch_model.fp16.safetensors"], 0.73, "OpenRAIL"),
    Model("annotators", "OpenPose annotators (pose extraction)", 1, "lllyasviel/Annotators", "annotators",
          ["body_pose_model.pth", "hand_pose_model.pth", "facenet.pth"], 0.45, "see repo"),
    Model("insightface", "InsightFace buffalo_l (face detect + ID)", 1, "", "insightface", [], 0.28, "non-commercial", "insightface", group="tools"),
    Model("faceid", "IP-Adapter FaceID (SD1.5)", 2, "h94/IP-Adapter-FaceID", "ip_adapter_faceid",
          ["ip-adapter-faceid_sd15.bin", "ip-adapter-faceid_sd15_lora.safetensors"], 0.2, "non-commercial"),
    Model("inswapper", "inswapper_128 (identity lock)", 2, "ezioruan/inswapper_128.onnx", "inswapper", ["inswapper_128.onnx"], 0.55, "non-commercial"),
    Model("gfpgan", "GFPGAN v1.4 (face restore)", 2, "leonelhs/gfpgan", "gfpgan", ["GFPGANv1.4.pth"], 0.35, "Apache-2.0"),
    Model("depth", "ControlNet v1.1 Depth", 3, "lllyasviel/control_v11f1p_sd15_depth", "controlnet_depth",
          ["config.json", "diffusion_pytorch_model.fp16.safetensors"], 0.73, "OpenRAIL"),
    Model("inpaint", "Realistic Vision inpainting (fp16)", 3, "SG161222/Realistic_Vision_V6.0_B1_noVAE", "realistic_vision_inpaint",
          ["Realistic_Vision_V6.0_NV_B1_inpainting_fp16.safetensors"], 2.0, "CreativeML OpenRAIL-M"),
    # ---- sd.cpp engine (quantized GGUF; runs the "GPU-class" models on CPU/Vulkan) ----
    Model("klein", "FLUX.2 klein 4B (Q4, reference-image identity)", 1, "leejet/FLUX.2-klein-4B-GGUF", "klein", ["flux-2-klein-4b-Q4_0.gguf"], 2.46, "Apache-2.0", group="klein"),
    Model("klein_llm", "Qwen3 4B text encoder (Q4)", 1, "unsloth/Qwen3-4B-GGUF", "klein_llm", ["Qwen3-4B-Q4_K_M.gguf"], 2.5, "Apache-2.0", group="klein"),
    Model("klein_vae", "FLUX.2 VAE", 1, "Comfy-Org/flux2-klein-4B", "klein_vae", ["split_files/vae/flux2-vae.safetensors"], 0.34, "Apache-2.0", group="klein"),
    Model("zimage", "Z-Image-Turbo (Q4, maximum realism)", 2, "leejet/Z-Image-Turbo-GGUF", "zimage", ["z_image_turbo-Q4_0.gguf"], 3.68, "Apache-2.0", group="zimage"),
    Model("zimage_llm", "Qwen3 4B Instruct 2507 text encoder (Q4)", 2, "unsloth/Qwen3-4B-Instruct-2507-GGUF", "zimage_llm", ["Qwen3-4B-Instruct-2507-Q4_K_M.gguf"], 2.5, "Apache-2.0", group="zimage"),
    Model("zimage_vae", "FLUX.1 VAE (ae)", 2, "Comfy-Org/z_image_turbo", "zimage_vae", ["split_files/vae/ae.safetensors"], 0.34, "Apache-2.0", group="zimage"),
    Model("wan_t2v", "Wan 2.1 text-to-video 1.3B (fp16)", 3, "Comfy-Org/Wan_2.1_ComfyUI_repackaged", "wan_t2v", ["split_files/diffusion_models/wan2.1_t2v_1.3B_fp16.safetensors", "split_files/vae/wan_2.1_vae.safetensors"], 3.1, "Apache-2.0", group="video"),
    Model("wan_t5", "UMT5-XXL text encoder (Q3)", 3, "city96/umt5-xxl-encoder-gguf", "wan_t5", ["umt5-xxl-encoder-Q3_K_M.gguf"], 3.06, "Apache-2.0", group="video"),
    Model("wan_i2v", "Wan 2.2 image-to-video 5B (Q3)", 3, "QuantStack/Wan2.2-TI2V-5B-GGUF", "wan_i2v", ["Wan2.2-TI2V-5B-Q3_K_M.gguf"], 2.55, "Apache-2.0", group="video"),
    Model("wan_i2v_vae", "Wan 2.2 VAE", 3, "Comfy-Org/Wan_2.2_ComfyUI_Repackaged", "wan_i2v_vae", ["split_files/vae/wan2.2_vae.safetensors"], 1.4, "Apache-2.0", group="video"),
]


def present(m: Model) -> bool:
    """True only when every declared file is on disk. (snapshot_download creates `.cache/` bookkeeping files
    as soon as it starts, so a half-finished download must not count.)"""
    d = config.MODELS / m.dest
    if m.kind == "insightface":
        return any((d / "models" / "buffalo_l").glob("*.onnx"))
    if not d.is_dir():
        return False
    if not m.files:
        return any(f.is_file() for f in d.rglob("*") if ".cache" not in f.relative_to(d).parts)
    return all(any(f.is_file() and ".cache" not in f.relative_to(d).parts for f in d.glob(pat)) for pat in m.files)


def status() -> list[dict]:
    return [{"key": m.key, "label": m.label, "phase": m.phase, "gb": m.approx_gb, "installed": present(m), "license": m.license, "group": m.group}
            for m in MANIFEST]


def find(dest: str, pattern: str) -> Path | None:
    """Locate a downloaded file under models/<dest> (hub downloads keep sub-folders like split_files/)."""
    hits = sorted(f for f in (config.MODELS / dest).rglob(pattern) if f.is_file() and ".cache" not in f.parts)
    return hits[0] if hits else None


def install(phase: int, only: list[str] | None = None, log=print, group: str | None = None) -> None:
    try:
        from huggingface_hub import snapshot_download
    except ImportError:
        raise SystemExit("huggingface_hub is not installed. Run: sudo pacman -S python-huggingface-hub")
    free_gb = shutil.disk_usage(config.MODELS).free / 1e9
    if group == "realistic":                       # SD 1.5 photoreal checkpoint + VAE only, for sd-cli (not the whole diffusers stack)
        only = ["base", "vae"]
        group = None
    if group == "identity":                        # face swap model only (same face on FLUX and Realistic Vision output)
        only = ["inswapper"]
        phase = 99                                  # inswapper is a phase-2 model: do not let the default phase filter skip it
        group = None
    todo = [m for m in MANIFEST if (m.group == group if group else (m.phase <= phase and m.group in ('sd15', 'tools'))) and (not only or m.key in only) and not present(m)]
    need = sum(m.approx_gb for m in todo)
    log(f"Models to download: {len(todo)}  (~{need:.1f} GB, {free_gb:.1f} GB free)")
    if need > free_gb - 1:
        raise SystemExit("Not enough free disk space.")
    for m in todo:
        log(f"==> {m.label}")
        dest = config.MODELS / m.dest
        if m.kind == "insightface":
            _install_insightface(dest, log)
        else:
            snapshot_download(m.repo, local_dir=str(dest), allow_patterns=m.files or None)
    log("Done. Run `photogen doctor` to verify.")


def _install_insightface(dest: Path, log) -> None:
    import io, urllib.request, zipfile
    url = "https://github.com/deepinsight/insightface/releases/download/v0.7/buffalo_l.zip"
    target = dest / "models" / "buffalo_l"
    target.mkdir(parents=True, exist_ok=True)
    log(f"   downloading {url}")
    with urllib.request.urlopen(url) as r:
        zipfile.ZipFile(io.BytesIO(r.read())).extractall(target)
