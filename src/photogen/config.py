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
    "sdcpp_sec_per_ktok_step": 361.0,  # sd.cpp DiT speed: seconds per 1000 image tokens per step. Measured 2026-11-30 on the Ryzen 3250U; `photogen bench` recalibrates
    "sdcpp_backend": "cpu",         # sd-cli --backend; "" lets sd-cli pick (it picks the iGPU, which crashes here)
    "sdcpp_mmap": True,             # sd-cli --mmap: the 2.46 GB FLUX weights do not fit the RAM cap otherwise
    "sdcpp_weights_on_disk": False,  # sd-cli --params-backend disk. Do NOT enable: this build then refuses to run when free RAM < model size
    "likeness_min": 0.45,        # face similarity below this counts as "doesn't look like them"
}

_lock = threading.Lock()


def ensure_dirs() -> None:
    for d in (MODELS, CHARS, REFS, INBOX, SPECS, OUTPUTS, JOBS, DOCS):
        try:
            d.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            raise SystemExit(f"photogen: cannot create {d} ({e.strerror}). Check PHOTOGEN_ROOT / PHOTOGEN_MODELS.")


def load_settings() -> dict:
    s = dict(DEFAULT_SETTINGS)
    try:
        s.update(json.loads(SETTINGS_FILE.read_text()))
    except (OSError, ValueError):
        pass
    return s


ENGINE_CHOICES = ("auto", "mock", "sd15_cpu", "sdcpp")
_LIMITS = {"threads": (1, 64), "port": (1, 65535), "match_auto": (0, 1), "match_ask": (0, 1), "min_face_quality": (0, 1),
           "likeness_min": (0, 1), "sec_per_step_mp": (0.1, 100000), "sdcpp_sec_per_ktok_step": (0.1, 100000)}


def _coerce(key: str, value):
    """Cast to the default's type and reject values that would break the app (bad engine name, 0 threads...)."""
    default = DEFAULT_SETTINGS[key]
    if isinstance(default, bool):
        return value if isinstance(value, bool) else str(value).lower() in ("1", "true", "yes", "on")
    v = type(default)(value)
    if key == "engine" and v not in ENGINE_CHOICES:
        raise ValueError(f"engine must be one of {', '.join(ENGINE_CHOICES)}")
    if key == "dtype" and v not in ("bf16", "fp32"):
        raise ValueError("dtype must be bf16 or fp32")
    if key in _LIMITS and not _LIMITS[key][0] <= v <= _LIMITS[key][1]:
        raise ValueError(f"{key} must be between {_LIMITS[key][0]} and {_LIMITS[key][1]}")
    return v


def save_settings(patch: dict) -> dict:
    with _lock:
        s = load_settings()
        for k, v in patch.items():
            if k in DEFAULT_SETTINGS:
                s[k] = _coerce(k, v)
        SETTINGS_FILE.write_text(json.dumps(s, indent=2))
        return s


def go_offline() -> None:
    """Runtime is offline. Only `photogen models install` may touch the network."""
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["DIFFUSERS_OFFLINE"] = "1"
