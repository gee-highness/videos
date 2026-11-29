"""Post-processing shared by every engine: upscaling and the likeness check."""
from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageFilter

from . import config
from .faces import get_backend
from .library import Library


def upscale(img: Image.Image, mode: str) -> Image.Image:
    """'1.5x' / '2x'. Uses Real-ESRGAN (ncnn-vulkan, runs on the iGPU) when installed, otherwise Lanczos + gentle sharpening."""
    if mode == "none":
        return img
    factor = 2.0 if mode == "2x" else 1.5
    target = (round(img.width * factor / 8) * 8, round(img.height * factor / 8) * 8)
    exe = shutil.which("realesrgan-ncnn-vulkan")
    if exe:
        try:
            with tempfile.TemporaryDirectory(prefix="pg-up-") as td:
                src, dst = Path(td) / "in.png", Path(td) / "out.png"
                img.save(src)
                subprocess.run([exe, "-i", str(src), "-o", str(dst), "-n", "realesrgan-x4plus", "-s", "4"], check=True, capture_output=True, timeout=3600)
                return Image.open(dst).convert("RGB").resize(target, Image.LANCZOS)
        except Exception:
            pass   # fall through to the plain resize
    return img.resize(target, Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=3))


def likeness(img: Image.Image, characters: list[dict]) -> list[dict] | None:
    """Similarity (cosine, 0..1) between each saved person and the closest face in the image.
    Returns None when no real face model is installed (the demo detector's numbers would mean nothing)."""
    backend = get_backend()
    if backend.name != "insightface":
        return None
    lib = Library()
    faces = backend.detect(img)
    out = []
    for c in characters:
        try:
            cen = lib.centroid(c["slug"])
            name = lib.get(c["slug"])["name"]
        except KeyError:
            continue
        if cen is None:
            continue
        best = max((float(f.embedding @ cen) for f in faces), default=0.0)
        out.append({"slug": c["slug"], "name": name, "score": round(best, 3), "faces_found": len(faces)})
    return out


def likeness_ok(scores: list[dict] | None) -> bool:
    if not scores:
        return True
    return all(s["score"] >= config.load_settings()["likeness_min"] for s in scores)
