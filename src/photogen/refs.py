"""Reference images (pose / location / outfit). Roles are chosen by the user, never guessed."""
from __future__ import annotations

import json
import time
from pathlib import Path

from PIL import Image, ImageDraw

from . import config
from .files import load_image, new_id, url_for

BODY = ("unknown", "full", "half", "head")


def _meta_path(rid: str) -> Path:
    return config.REFS / f"{rid}.json"


def add(data: bytes, name: str = "") -> dict:
    img = load_image(data)
    rid = new_id("r")
    config.REFS.mkdir(parents=True, exist_ok=True)
    img.save(config.REFS / f"{rid}.jpg", quality=94)
    meta = {"id": rid, "name": name or rid, "width": img.width, "height": img.height,
            "people": 0, "body": "unknown", "created": time.time()}
    _meta_path(rid).write_text(json.dumps(meta))
    return get(rid)


def get(rid: str) -> dict:
    try:
        m = json.loads(_meta_path(rid).read_text())
    except (OSError, ValueError):
        raise KeyError(rid)
    m["url"] = url_for(config.REFS / f"{rid}.jpg")
    return m


def exists(rid: str) -> bool:
    return _meta_path(rid).exists()


def list_all() -> list[dict]:
    out = []
    for p in sorted(config.REFS.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True):
        try:
            out.append(get(p.stem))
        except KeyError:
            pass
    return out


def update(rid: str, patch: dict) -> dict:
    m = get(rid)
    m.pop("url", None)
    if "people" in patch:
        m["people"] = max(0, min(6, int(patch["people"])))
    if "body" in patch and patch["body"] in BODY:
        m["body"] = patch["body"]
    if "name" in patch:
        m["name"] = str(patch["name"])[:80]
    _meta_path(rid).write_text(json.dumps(m))
    return get(rid)


def delete(rid: str) -> None:
    for p in (config.REFS / f"{rid}.jpg", _meta_path(rid), config.REFS / f"{rid}.pose.png"):
        p.unlink(missing_ok=True)


def image_path(rid: str) -> Path:
    return config.REFS / f"{rid}.jpg"


def skeleton(people: int, width: int, height: int, mirror: bool = False) -> Image.Image:
    """Schematic OpenPose-style stick figures (one per person, spread left to right).
    Used for the composition board and by the demo engine. The real engine extracts true
    skeletons from the reference photo."""
    img = Image.new("RGB", (width, height), (0, 0, 0))
    d = ImageDraw.Draw(img)
    n = max(1, people)
    colors = [(255, 85, 85), (85, 255, 120), (90, 150, 255), (255, 210, 70), (220, 100, 255), (80, 230, 230)]
    lw = max(3, width // 90)
    for i in range(n):
        cx = width * (i + 0.5) / n
        fig_h = min(height * 0.82, width / n * 2.1)
        top = height * 0.5 - fig_h / 2
        s = fig_h
        pts = {
            "head": (cx, top + 0.07 * s), "neck": (cx, top + 0.15 * s),
            "ls": (cx - 0.11 * s, top + 0.17 * s), "rs": (cx + 0.11 * s, top + 0.17 * s),
            "le": (cx - 0.15 * s, top + 0.32 * s), "re": (cx + 0.15 * s, top + 0.32 * s),
            "lw": (cx - 0.14 * s, top + 0.46 * s), "rw": (cx + 0.14 * s, top + 0.46 * s),
            "lh": (cx - 0.07 * s, top + 0.50 * s), "rh": (cx + 0.07 * s, top + 0.50 * s),
            "lk": (cx - 0.08 * s, top + 0.73 * s), "rk": (cx + 0.08 * s, top + 0.73 * s),
            "la": (cx - 0.08 * s, top + 0.97 * s), "ra": (cx + 0.08 * s, top + 0.97 * s),
        }
        bones = [("neck", "ls"), ("neck", "rs"), ("ls", "le"), ("le", "lw"), ("rs", "re"), ("re", "rw"),
                 ("neck", "lh"), ("neck", "rh"), ("lh", "rh"), ("lh", "lk"), ("lk", "la"), ("rh", "rk"), ("rk", "ra"),
                 ("neck", "head")]
        col = colors[i % len(colors)]
        for a, b in bones:
            d.line([pts[a], pts[b]], fill=col, width=lw)
        for p in pts.values():
            r = lw * 0.9
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(255, 255, 255))
    return img.transpose(Image.FLIP_LEFT_RIGHT) if mirror else img


def pose_image(rid: str, width: int, height: int, mirror: bool = False) -> Image.Image:
    """Pose control image for the generator: cached extracted skeleton if present, else schematic."""
    cached = config.REFS / f"{rid}.pose.png"
    if cached.exists():
        img = Image.open(cached).convert("RGB").resize((width, height), Image.LANCZOS)
        return img.transpose(Image.FLIP_LEFT_RIGHT) if mirror else img
    return skeleton(get(rid)["people"] or 1, width, height, mirror)
