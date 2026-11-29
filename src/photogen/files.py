"""Safe image upload/storage helpers."""
from __future__ import annotations

import io
import re
import time
import uuid
from pathlib import Path

from PIL import Image, ImageOps

from . import config

MAX_SIDE = 2048
ALLOWED_ROOTS = {
    "library": config.LIBRARY,
    "outputs": config.OUTPUTS,
    "inbox": config.INBOX,
    "jobs": config.JOBS,
}


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "item"


def new_id(prefix: str = "") -> str:
    return f"{prefix}{time.strftime('%y%m%d')}-{uuid.uuid4().hex[:8]}"


def load_image(data: bytes) -> Image.Image:
    """Decode user bytes into an upright RGB image, capped at MAX_SIDE (protects RAM)."""
    img = Image.open(io.BytesIO(data))
    img.load()
    img = ImageOps.exif_transpose(img).convert("RGB")
    if max(img.size) > MAX_SIDE:
        img.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    return img


def save_upload(data: bytes, name: str = "") -> dict:
    img = load_image(data)
    uid = new_id("u")
    config.INBOX.mkdir(parents=True, exist_ok=True)
    path = config.INBOX / f"{uid}.jpg"
    img.save(path, quality=95)
    return {"id": uid, "name": name or path.name, "width": img.width, "height": img.height}


def upload_path(uid: str) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", uid):
        raise ValueError("bad upload id")
    p = config.INBOX / f"{uid}.jpg"
    if not p.exists():
        raise FileNotFoundError(uid)
    return p


def url_for(path: Path) -> str | None:
    """Map a project path to its /files/ URL (None if outside served roots)."""
    path = Path(path).resolve()
    for key, root in ALLOWED_ROOTS.items():
        try:
            rel = path.relative_to(root.resolve())
        except ValueError:
            continue
        return f"/files/{key}/{rel.as_posix()}"
    return None


def resolve_url_path(key: str, rel: str) -> Path | None:
    root = ALLOWED_ROOTS.get(key)
    if root is None:
        return None
    p = (root / rel).resolve()
    try:
        p.relative_to(root.resolve())
    except ValueError:
        return None
    return p if p.is_file() else None
