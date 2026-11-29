"""Demo engine: runs the full workflow (stages, live previews, cancel) and draws a placeholder.
Lets the entire app be used and tested before any model is installed."""
from __future__ import annotations

import random
import time

from PIL import Image, ImageDraw, ImageFilter

from .. import config, refs
from ..spec import Spec, draft_size
from ..library import Library
from .base import JobContext


class MockEngine:
    name = "mock"
    label = "Demo engine (placeholder images)"
    capabilities = {"pose", "faceid", "location_inspiration", "location_exact", "location_layout", "outfit"}

    def available(self) -> tuple[bool, str]:
        return True, "always available"

    def render(self, spec: dict, mode: str, ctx: JobContext) -> list[tuple[Image.Image, float]]:
        s = Spec.model_validate(spec)
        w, h = draft_size(s.output.width, s.output.height) if mode == "draft" else (s.output.width, s.output.height)
        steps = 6 if mode == "draft" else 8 if s.sampling.fast else s.sampling.steps
        rng = random.Random(s.sampling.seed)
        lib = Library()
        out = []
        for n in range(s.output.count):
            t0 = time.time()
            ctx.stage("Preparing faces", f"image {n + 1}/{s.output.count}")
            time.sleep(0.4)
            ctx.stage("Loading models")
            time.sleep(0.5)
            ctx.stage("Sampling")
            a = tuple(rng.randint(40, 200) for _ in range(3))
            b = tuple(rng.randint(40, 200) for _ in range(3))
            base = _gradient(w, h, a, b)
            base = _compose(base, s, lib)
            for i in range(steps):
                time.sleep(0.12 if mode == "draft" else 0.08)
                if i % 2 == 1 or i == steps - 1:
                    k = (i + 1) / steps
                    noisy = Image.blend(base.filter(ImageFilter.GaussianBlur(14 * (1 - k))),
                                        Image.effect_noise((w, h), 40 * (1 - k)).convert("RGB"), 0.35 * (1 - k))
                    ctx.progress(i + 1, steps, noisy)
                else:
                    ctx.progress(i + 1, steps, None)
            ctx.stage("Decoding")
            time.sleep(0.2)
            if mode != "draft":
                ctx.stage("Identity lock", "demo: no face swap")
                time.sleep(0.3)
                ctx.stage("Face restore", "demo: skipped")
                time.sleep(0.3)
            ctx.stage("Saving")
            d = ImageDraw.Draw(base)
            d.text((12, h - 22), f"DEMO ENGINE · {mode} · seed {s.sampling.seed}", fill=(255, 255, 255))
            out.append((base, time.time() - t0))
        return out


def _gradient(w: int, h: int, a, b) -> Image.Image:
    top = Image.new("RGB", (1, 2))
    top.putpixel((0, 0), a)
    top.putpixel((0, 1), b)
    return top.resize((w, h), Image.BICUBIC)


def _compose(img: Image.Image, s: Spec, lib: Library) -> Image.Image:
    w, h = img.size
    loc = next((r for r in s.refs if r.role and r.role.startswith("location") and refs.exists(r.id)), None)
    if loc:
        bg = Image.open(refs.image_path(loc.id)).convert("RGB").resize((w, h), Image.LANCZOS)
        img = Image.blend(img, bg, 0.75)
    pose = next((r for r in s.refs if r.role == "pose" and refs.exists(r.id)), None)
    n = max(1, len(s.characters))
    if pose:
        sk = refs.pose_image(pose.id, w, h, pose.mirror).convert("L").point(lambda v: 255 if v > 40 else 0)
        img.paste(Image.new("RGB", (w, h), (255, 255, 255)), mask=sk.filter(ImageFilter.GaussianBlur(1)).point(lambda v: int(v * 0.55)))
    d = ImageDraw.Draw(img)
    ordered = sorted(enumerate(s.characters), key=lambda t: t[1].pose_slot if t[1].pose_slot is not None else t[0])
    for i, (_, c) in enumerate(ordered):
        cx, cy, r = int(w * (i + 0.5) / n), int(h * 0.3), int(min(w / n, h) * 0.17)
        try:
            prof = lib.get(c.slug)
            fid = max(prof["faces"], key=lambda f: f["quality"])["file"]
            face = Image.open(config.CHARS / c.slug / "faces" / fid).convert("RGB").resize((2 * r, 2 * r))
            m = Image.new("L", (2 * r, 2 * r), 0)
            ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
            img.paste(face, (cx - r, cy - r), m)
            d.text((cx - r, cy + r + 4), prof["name"], fill=(255, 255, 255))
        except Exception:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255), width=3)
    caption = (s.prompt.subject or s.prompt.scene or "")[:60]
    d.text((12, 12), caption, fill=(255, 255, 255))
    return img
