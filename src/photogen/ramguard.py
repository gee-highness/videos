"""RAM guard: never start a job that will thrash swap on this 5.7 GB machine."""
from __future__ import annotations

from .estimate import system_ram

SWAP_SHARE = 0.4          # only this share of free swap counts as headroom: swap is slow
HARD_CEILING_GB = 3.5     # CLAUDE.md rule: peak RAM <= 3.5 GB


def check(peak_gb: float, ram: dict | None = None) -> tuple[bool, str]:
    """(ok, message). ok=False means refuse/downsize before starting."""
    ram = ram or system_ram()
    if not ram.get("total_gb"):
        return True, ""                                   # cannot read /proc/meminfo: do not block
    headroom = ram["available_gb"] + SWAP_SHARE * ram.get("swap_free_gb", 0)
    if peak_gb > HARD_CEILING_GB + 0.3:
        return False, f"This job needs about {peak_gb:.1f} GB at peak, above the {HARD_CEILING_GB} GB limit. Use a smaller size or fewer references."
    if peak_gb > headroom:
        return False, (f"This job needs about {peak_gb:.1f} GB but only {headroom:.1f} GB is free (RAM + safe swap share). "
                       "Close the browser and other apps, or use a smaller size.")
    return True, ""


def over_ceiling(peak_gb: float) -> bool:
    return peak_gb > HARD_CEILING_GB + 0.3


def smaller_size(width: int, height: int, factor: float = 0.75) -> tuple[int, int]:
    return max(256, round(width * factor / 8) * 8), max(256, round(height * factor / 8) * 8)


SDCPP_FULL_GB = 2.7       # free RAM at which sd-cli can keep the 2.46 GB FLUX weights resident
SDCPP_MIN_FREE_GB = 1.0   # below this even streaming the weights from disk will thrash: refuse


def require_free(min_gb: float, what: str = "This render", ram: dict | None = None) -> tuple[bool, str]:
    """Plain available RAM only (no swap share). Refuses only when there is really no room."""
    ram = ram or system_ram()
    if not ram.get("total_gb") or ram["available_gb"] >= min_gb:
        return True, ""
    return False, (f"{what} needs at least {min_gb:.1f} GB of free RAM but only {ram['available_gb']:.1f} GB is free. "
                   "Close the browser and other big apps, then try again.")


def stream_weights(ram: dict | None = None) -> bool:
    """True when free RAM is too low to hold the model, so sd-cli should stream weights from disk (slower, but it runs)."""
    ram = ram or system_ram()
    return bool(ram.get("total_gb")) and ram["available_gb"] < SDCPP_FULL_GB
