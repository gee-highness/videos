from __future__ import annotations

from .. import config
from ..spec import Spec
from .mock import MockEngine
from .sd15_cpu import SD15CPU
from .sdcpp import SDCpp
from .video import VideoEngine

_ENGINES = {"mock": MockEngine(), "sd15_cpu": SD15CPU(), "sdcpp": SDCpp(), "video": VideoEngine()}
PRIORITY = ["sdcpp", "sd15_cpu"]          # best first; the demo engine is the last resort


def get_engine(name: str | None = None, spec: dict | None = None):
    """'auto' picks the best fully installed engine. A spec's own model choice wins over the setting:
    klein/zimage need sd.cpp, sd15 needs the diffusers engine."""
    name = name or config.load_settings()["engine"]
    choice = (spec or {}).get("model", "auto")
    if name not in _ENGINES:                 # a stale or hand-edited setting must never take the app down
        name = "auto"
    if name not in ("auto", "mock", "video") and not _ENGINES[name].available()[0]:
        name = "auto"                        # pinned engine is not installed: use the best one that is (see pinned_problem)
    if name != "mock":
        if choice in ("klein", "zimage", "realistic") and _ENGINES["sdcpp"].available()[0]:
            return _ENGINES["sdcpp"]
        if choice == "sd15" and _ENGINES["sd15_cpu"].available()[0]:
            return _ENGINES["sd15_cpu"]
    if name == "auto":
        for n in PRIORITY:
            if _ENGINES[n].available()[0]:
                return _ENGINES[n]
        return _ENGINES["mock"]
    return _ENGINES[name]


def pinned_problem(name: str | None = None) -> str:
    """Non-empty when the saved engine setting names an engine that cannot run (so another one is used instead)."""
    name = name or config.load_settings()["engine"]
    if name in ("auto", "mock", "video"):
        return ""
    if name not in _ENGINES:
        return f"The saved engine setting “{name}” is unknown."
    ok, why = _ENGINES[name].available()
    return "" if ok else f"The engine is set to “{_ENGINES[name].label}” but it is not ready ({why})."


def describe() -> list[dict]:
    out = []
    for e in (x for x in _ENGINES.values() if x.name != "video"):
        ok, why = e.available()
        out.append({"name": e.name, "label": e.label, "available": ok, "reason": why, "capabilities": sorted(e.capabilities)})
    return out
