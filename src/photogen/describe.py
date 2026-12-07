"""Describe a saved person from their photos, offline, so the text prompt carries the same look every time.

Models that ignore reference images (Realistic Vision) depend on this text. Age and gender come from insightface's
genderage model; hair and skin colour are measured from pixels. Eyes and build can't be read reliably, so they are
left for the user. Every result is a suggestion: only empty fields are filled unless overwrite=True."""
from __future__ import annotations

import colorsys
from pathlib import Path

import numpy as np
from PIL import Image

from . import config


def _med(img: Image.Image, box) -> np.ndarray | None:
    w, h = img.size
    x0, y0, x1, y1 = [int(v) for v in box]
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
    if x1 - x0 < 4 or y1 - y0 < 4:
        return None
    return np.median(np.asarray(img.crop((x0, y0, x1, y1)).convert("RGB"), dtype=np.float32).reshape(-1, 3), axis=0)


def skin_word(rgb) -> str:
    r, g, b = [float(v) / 255 for v in rgb]
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return ("very fair skin" if lum > 0.78 else "fair skin" if lum > 0.66 else "light olive skin" if lum > 0.55 and g > b * 1.15 and r - b < 0.28
            else "light tan skin" if lum > 0.55 else "tan skin" if lum > 0.42 else "brown skin" if lum > 0.28 else "dark brown skin")


def hair_word(rgb) -> str:
    r, g, b = [float(v) / 255 for v in rgb]
    hh, ss, vv = colorsys.rgb_to_hsv(r, g, b)
    if vv < 0.2:
        return "black hair"
    if ss < 0.12:
        return "grey hair" if vv < 0.8 else "white hair"
    hue = hh * 360
    if (hue < 25 or hue > 340) and ss > 0.5 and vv > 0.3:
        return "auburn hair" if vv < 0.6 else "red hair"
    if vv > 0.62 and ss > 0.25 and 30 < hue < 65:
        return "blonde hair"
    if vv > 0.5:
        return "light brown hair"
    return "dark brown hair" if vv < 0.33 else "brown hair"


def _sample(img: Image.Image, bbox) -> dict:
    x0, y0, x1, y1 = bbox
    w, h = x1 - x0, y1 - y0
    cheeks = [_med(img, (x0 + .15 * w, y0 + .50 * h, x0 + .38 * w, y0 + .70 * h)), _med(img, (x1 - .38 * w, y0 + .50 * h, x1 - .15 * w, y0 + .70 * h))]
    cheeks = [c for c in cheeks if c is not None]
    hair = _med(img, (x0 + .25 * w, y0 - .22 * h, x1 - .25 * w, y0 + .04 * h)) if y0 - .22 * h >= 0 else None
    return {"skin": np.mean(cheeks, axis=0) if cheeks else None, "hair": hair}


def describe(lib, slug: str, backend, overwrite: bool = False) -> dict:
    """Return {"tags": {...filled}, "notes": [...], "photos": n}. Saves filled tags to the profile."""
    prof = lib.get(slug)
    emb = lib._embeddings(slug)
    ages, sexes, skins, hairs = [], [], [], []
    best = sorted(enumerate(prof["faces"]), key=lambda t: -t[1]["quality"])[:8]       # the 8 clearest photos are plenty and keep this fast
    for i, f in best:
        ref = lib._dir(slug) / "refs" / f.get("ref", "")
        if not ref.is_file() or i >= len(emb):
            continue
        img = Image.open(ref).convert("RGB")
        found = backend.detect(img)
        if not found:
            continue
        me = max(found, key=lambda x: float(np.dot(x.embedding, emb[i])))   # the face that is this person, not a bystander
        if float(np.dot(me.embedding, emb[i])) < 0.6 and len(found) != 1:      # can't tell who is who: skip rather than describe a bystander
            continue
        if me.age:
            ages.append(me.age)
        if me.gender:
            sexes.append(me.gender)
        s = _sample(img, me.bbox)
        if s["skin"] is not None:
            skins.append(s["skin"])
        if s["hair"] is not None:
            hairs.append(s["hair"])
    out: dict[str, str] = {}
    notes: list[str] = []
    if sexes:
        out["gender"] = max(set(sexes), key=sexes.count)
    if ages:
        a = int(round(float(np.median(ages))))
        if a < 18:
            notes.append(f"The age estimate is {a}. Age was not filled in: confirm this person is an adult before using them.")
        else:
            out["age"] = f"{a} year old"
    if skins:
        out["skin"] = skin_word(np.median(skins, axis=0))
    if hairs:
        out["hair"] = hair_word(np.median(hairs, axis=0))
    notes.append("Eyes and build can't be read from photos reliably. Fill them in yourself.")
    notes.append("Colours depend on the lighting in each photo. Check every field.")
    cur = prof["tags"]
    patch = {k: v for k, v in out.items() if overwrite or not cur.get(k)}
    if patch:
        lib.update(slug, {"tags": patch})
    return {"tags": patch, "found": out, "notes": notes, "photos": len(ages) or len(hairs) or len(skins)}
