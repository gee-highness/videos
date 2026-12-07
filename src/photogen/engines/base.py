"""Engine interface. The UI, spec, library and checker never depend on a specific model stack,
so a GPU engine (SDXL/Flux) can be dropped in later without touching anything else."""
from __future__ import annotations

import time
from typing import Callable, Protocol

from PIL import Image


class Cancelled(Exception):
    pass


class JobContext:
    """Progress + cancellation channel handed to an engine."""

    def __init__(self, on_stage: Callable, on_progress: Callable, is_cancelled: Callable[[], bool]):
        self._stage, self._progress, self._cancelled = on_stage, on_progress, is_cancelled

    def stage(self, name: str, detail: str = "") -> None:
        self.check()
        self._stage(name, detail)

    def progress(self, step: int, total: int, preview: Image.Image | None = None) -> None:
        self.check()
        self._progress(step, total, preview)

    def check(self) -> None:
        if self._cancelled():
            raise Cancelled()


class Engine(Protocol):
    name: str
    label: str
    capabilities: set[str]

    def available(self) -> tuple[bool, str]: ...

    def render(self, spec: dict, mode: str, ctx: JobContext) -> list[tuple[Image.Image, float]]:
        """Return [(image, seconds)] per output. `mode` is 'draft' or 'final'."""
        ...


def stages_for(mode: str, engine: str = "mock", spec: dict | None = None, kind: str = "image") -> list[str]:
    """Stage names shown in the queue timeline. They must match what the engine reports."""
    spec = spec or {}
    if kind == "video":
        return ["Preparing", "Rendering"] + (["Smoothing"] if spec.get("smooth") else []) + ["Saving"]
    post = spec.get("post", {}) or {}
    final = mode != "draft"
    st = ["Preparing faces", "Loading models", "Sampling", "Decoding"]
    if final and engine != "sdcpp":
        st += ["Identity lock", "Face restore"]
    elif final and spec.get("characters") and post.get("identity_lock", True):
        st.append("Identity lock")
    if final and post.get("upscale", "none") != "none":
        st.append("Upscaling")
    if final and post.get("verify_likeness") and spec.get("characters") and spec.get("model") != "realistic":
        st.append("Checking likeness")
    return st + ["Saving"]


def now() -> float:
    return time.time()
