"""Depth parallax: a 2.5D camera move. Depth comes from an optional model-made map; otherwise a
heuristic (centre-weighted, detail/sharpness-weighted, lower = nearer) so it works with no extra install."""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageFilter


def heuristic_depth(img: Image.Image) -> np.ndarray:
    """0 = far, 1 = near. Sharp, central, lower-in-frame regions count as nearer."""
    g = img.convert("L").resize((256, round(256 * img.height / img.width)), Image.BILINEAR)
    a = np.asarray(g, dtype=np.float32) / 255
    gy, gx = np.gradient(a)
    detail = np.asarray(Image.fromarray(np.uint8(np.clip(np.hypot(gx, gy) * 8, 0, 1) * 255)).filter(ImageFilter.GaussianBlur(10)), dtype=np.float32) / 255
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w]
    centre = 1 - np.clip(np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)), 0, 1)
    low = yy / h
    d = 0.4 * centre + 0.35 * low + 0.25 * detail / (detail.max() + 1e-6)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    return np.asarray(Image.fromarray(np.uint8(d * 255)).resize(img.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(4)), dtype=np.float32) / 255


def load_depth(img: Image.Image, depth_path=None) -> np.ndarray:
    if depth_path:
        d = np.asarray(Image.open(depth_path).convert("L").resize(img.size, Image.BICUBIC), dtype=np.float32) / 255
        return (d - d.min()) / (d.max() - d.min() + 1e-6)
    return heuristic_depth(img)


def frame(img_arr: np.ndarray, depth: np.ndarray, t: float, strength: float = 0.03, zoom: float = 1.08) -> np.ndarray:
    """Frame at t in 0..1: near pixels shift more than far ones (horizontal sweep + slight vertical), with a gentle push in."""
    h, w = depth.shape
    sx = np.sin(t * 2 * np.pi - np.pi / 2) * 0.5 + 0.5 - 0.5       # -0.5..0.5, starts and ends centred
    sx = np.sin(t * np.pi * 2) * 0.5
    z = 1 + (zoom - 1) * t
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2, h / 2
    shift = (depth - 0.5) * strength
    mx = (xx - cx) / z + cx - shift * w * sx * 2
    my = (yy - cy) / z + cy - shift * h * sx
    mx = np.clip(mx, 0, w - 1)
    my = np.clip(my, 0, h - 1)
    x0, y0 = mx.astype(np.int32), my.astype(np.int32)
    x1, y1 = np.minimum(x0 + 1, w - 1), np.minimum(y0 + 1, h - 1)
    fx, fy = (mx - x0)[..., None], (my - y0)[..., None]
    a = img_arr
    top = a[y0, x0] * (1 - fx) + a[y0, x1] * fx
    bot = a[y1, x0] * (1 - fx) + a[y1, x1] * fx
    return np.clip(top * (1 - fy) + bot * fy, 0, 255).astype(np.uint8)


def frames(img: Image.Image, n: int, depth_path=None, strength: float = 0.03):
    img = img.convert("RGB")
    d = load_depth(img, depth_path)
    arr = np.asarray(img, dtype=np.float32)
    for i in range(n):
        yield frame(arr, d, i / max(1, n - 1), strength)
