"""Saving generated images (spec embedded in PNG + sidecar JSON) and the gallery index."""
from __future__ import annotations

import json
import time
from pathlib import Path

from PIL import Image
from PIL.PngImagePlugin import PngInfo

from . import config
from .files import slugify, url_for


def save_image(img: Image.Image, spec: dict, mode: str, engine: str, index: int, seconds: float = 0.0, likeness: list | None = None) -> Path:
    day = config.OUTPUTS / time.strftime("%Y-%m-%d")
    (day / "thumbs").mkdir(parents=True, exist_ok=True)
    base = f"{slugify(spec.get('id') or 'image')}_{mode}_{index + 1}_{int(time.time()) % 100000}"
    path = day / f"{base}.png"
    info = PngInfo()
    info.add_text("photogen_spec", json.dumps(spec))
    img.save(path, pnginfo=info)
    thumb = day / "thumbs" / f"{base}.jpg"
    t = img.copy()
    t.thumbnail((420, 420), Image.LANCZOS)
    t.convert("RGB").save(thumb, quality=85)
    side = {"file": path.name, "thumb": f"thumbs/{thumb.name}", "spec": spec, "mode": mode, "engine": engine,
            "created": time.time(), "favourite": False, "seconds": round(seconds), "width": img.width, "height": img.height,
            "kind": "image", "likeness": likeness}
    path.with_suffix(".json").write_text(json.dumps(side))
    return path


def save_video(src: Path, spec: dict, engine: str, seconds: float = 0.0) -> Path:
    import shutil, subprocess
    day = config.OUTPUTS / time.strftime("%Y-%m-%d")
    (day / "thumbs").mkdir(parents=True, exist_ok=True)
    base = f"{slugify(spec.get('id') or 'video')}_video_{int(time.time()) % 100000}"
    mp4 = day / f"{base}{src.suffix.lower() or '.mp4'}"      # .mp4, or .webp when ffmpeg was unavailable
    shutil.copy(src, mp4)
    thumb = day / "thumbs" / f"{base}.jpg"
    ff = shutil.which("ffmpeg")
    w = h = 0
    if mp4.suffix == ".webp":
        with Image.open(mp4) as im:
            first = im.convert("RGB")
            first.thumbnail((420, 420))
            first.save(thumb, quality=85)
            w, h = first.size
    elif ff:
        subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=420:-2", str(thumb)], check=False)
        try:
            with Image.open(thumb) as t:
                w, h = t.size
        except OSError:
            pass
    side = {"file": mp4.name, "thumb": f"thumbs/{thumb.name}", "spec": spec, "mode": "video", "kind": "video", "engine": engine,
            "created": time.time(), "favourite": False, "seconds": round(seconds), "width": w, "height": h}
    mp4.with_suffix(".json").write_text(json.dumps(side))
    return mp4


def _media_suffix(side_path: Path, d: dict) -> str:
    if d.get("kind") != "video":
        return ".png"
    return d["file"][d["file"].rfind("."):]


def _entry(side_path: Path) -> dict | None:
    try:
        d = json.loads(side_path.read_text())
    except (OSError, ValueError):
        return None
    png = side_path.with_suffix(_media_suffix(side_path, d))
    if not png.exists():
        return None
    d.setdefault("kind", "image")
    d["id"] = f"{side_path.parent.name}/{side_path.stem}"
    d["url"] = url_for(png)
    d["thumb_url"] = url_for(side_path.parent / d["thumb"])
    return d


def gallery() -> list[dict]:
    items = [e for p in config.OUTPUTS.glob("*/*.json") if not p.parent.name.startswith(".") and (e := _entry(p))]
    return sorted(items, key=lambda e: -e["created"])


def _resolve(item_id: str) -> Path:
    day, stem = item_id.split("/", 1)
    p = (config.OUTPUTS / day / f"{stem}.json").resolve()
    p.relative_to(config.OUTPUTS.resolve())
    if not p.exists():
        raise KeyError(item_id)
    return p


def set_favourite(item_id: str, value: bool) -> dict:
    p = _resolve(item_id)
    d = json.loads(p.read_text())
    d["favourite"] = value
    p.write_text(json.dumps(d))
    return _entry(p)


def delete(item_id: str) -> None:
    p = _resolve(item_id)
    d = json.loads(p.read_text())
    trash = config.OUTPUTS / ".trash"
    trash.mkdir(exist_ok=True)
    for f in (p, p.with_suffix(_media_suffix(p, d)), p.parent / d["thumb"]):
        if f.exists():
            f.rename(trash / f"{f.parent.name}__{f.name}")


def restore(item_id: str) -> None:
    day, stem = item_id.split("/", 1)
    trash = config.OUTPUTS / ".trash"
    (config.OUTPUTS / day / "thumbs").mkdir(parents=True, exist_ok=True)
    for f in trash.glob(f"{day}__{stem}*"):
        dest = config.OUTPUTS / day / ("thumbs" if f.suffix == ".jpg" else "") / f.name.split("__", 1)[1]
        f.rename(dest)
