"""Paths, settings and offline switches."""
from __future__ import annotations

import json
import os
import threading
from pathlib import Path

ROOT = Path(os.environ.get("PHOTOGEN_ROOT") or Path(__file__).resolve().parents[2])
# Models can live on another disk (the project drive is small): export PHOTOGEN_MODELS=/path
MODELS = Path(os.environ["PHOTOGEN_MODELS"]) if os.environ.get("PHOTOGEN_MODELS") else ROOT / "models"
LIBRARY = ROOT / "library"
CHARS = LIBRARY / "characters"
REFS = LIBRARY / "refs"
INBOX = ROOT / "inbox"
SPECS = ROOT / "specs"
OUTPUTS = ROOT / "outputs"
JOBS = ROOT / ".jobs"
WEB = Path(__file__).resolve().parents[2] / "web"   # UI assets always come from the project, even if data lives elsewhere
DOCS = ROOT / "docs"
SETTINGS_FILE = ROOT / "settings.json"

DEFAULT_SETTINGS = {
    "engine": "auto",            # auto | mock | sd15_cpu
    "host": "127.0.0.1",
    "port": 7860,
    "threads": 4,
    "dtype": "bf16",             # bf16 | fp32 (see docs/BENCHMARKS.md)
    "match_auto": 0.55,          # cosine >= this: auto-assign to a character
    "match_ask": 0.35,           # between ask and auto: ask the user
    "min_face_quality": 0.35,    # faces below this are not used for matching/generation
    "sec_per_step_mp": 76.0,     # CPU speed: seconds per denoise step per megapixel (calibrated by benchmark)
    "notify": True,
    "sdcpp_sec_per_ktok_step": 52.0,  # sd.cpp DiT speed: seconds per 1000 image tokens per step (calibrated by bench)
    "likeness_min": 0.45,        # face similarity below this counts as "doesn't look like them"
}

_lock = threading.Lock()


def ensure_dirs() -> None:
    for d in (MODELS, CHARS, REFS, INBOX, SPECS, OUTPUTS, JOBS, DOCS):
        d.mkdir(parents=True, exist_ok=True)


def load_settings() -> dict:
    s = dict(DEFAULT_SETTINGS)
    try:
        s.update(json.loads(SETTINGS_FILE.read_text()))
    except (OSError, ValueError):
        pass
    return s


def save_settings(patch: dict) -> dict:
    with _lock:
        s = load_settings()
        for k, v in patch.items():
            if k in DEFAULT_SETTINGS:
                s[k] = type(DEFAULT_SETTINGS[k])(v) if not isinstance(DEFAULT_SETTINGS[k], bool) else bool(v)
        SETTINGS_FILE.write_text(json.dumps(s, indent=2))
        return s


def go_offline() -> None:
    """Runtime is offline. Only `photogen models install` may touch the network."""
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["DIFFUSERS_OFFLINE"] = "1"
