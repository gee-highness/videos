"""Exact-place compositing: describe the placement box in words, match lighting, and blend the
rendered result back into the user's location photo so everything outside the box stays pixel-exact."""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageFilter


def box_phrase(box: list[float]) -> str:
    """[x, y, w, h] (0..1) -> 'in the left third, in the lower half, about 30% of the frame width'."""
    x, y, w, h = box
    cx, cy = x + w / 2, y + h / 2
    horiz = "left third" if cx < 0.34 else "right third" if cx > 0.66 else "centre"
    vert = "upper part" if cy < 0.34 else "lower part" if cy > 0.66 else "middle"
    return f"standing in the {horiz}, {vert} of the scene, filling about {round(w * 100)}% of the width and {round(h * 100)}% of the height of the frame"


def match_lighting(src: Image.Image, ref: Image.Image, strength: float = 0.6) -> Image.Image:
    """Shift src's per-channel mean/std toward ref's (Reinhard-style colour transfer)."""
    s = np.asarray(src.convert("RGB"), dtype=np.float32)
    r = np.asarray(ref.convert("RGB"), dtype=np.float32)
    sm, ss = s.mean((0, 1)), s.std((0, 1)) + 1e-3
    rm, rs = r.mean((0, 1)), r.std((0, 1)) + 1e-3
    out = (s - sm) / ss * rs + rm
    out = s * (1 - strength) + out * strength
    return Image.fromarray(np.clip(out, 0, 255).astype("uint8"))


def feather_mask(size: tuple[int, int], box: list[float], pad: float = 0.12, blur: float = 0.04) -> Image.Image:
    """White inside the (padded) box, soft edge. Pixels outside keep the original location."""
    W, H = size
    x, y, w, h = box
    x0, y0 = max(0.0, x - pad * w), max(0.0, y - pad * h)
    x1, y1 = min(1.0, x + w * (1 + pad)), min(1.0, y + h * (1 + pad))
    m = Image.new("L", size, 0)
    m.paste(255, (round(x0 * W), round(y0 * H), round(x1 * W), round(y1 * H)))
    return m.filter(ImageFilter.GaussianBlur(max(1, blur * min(W, H))))


def composite_into_location(result: Image.Image, location: Image.Image, box: list[float]) -> Image.Image:
    """Keep the render inside the box, the real photo everywhere else. Lighting of the render is nudged toward the photo."""
    result = result.convert("RGB")
    loc = location.convert("RGB").resize(result.size, Image.LANCZOS)
    result = match_lighting(result, loc, 0.35)
    return Image.composite(result, loc, feather_mask(result.size, box))
