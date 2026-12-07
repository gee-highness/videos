"""GenerationSpec: the single source of truth shared by the web UI, the CLI and Claude Code."""
from __future__ import annotations

import hashlib
import json
import random
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

DEFAULT_NEGATIVE = (
    "cartoon, anime, painting, illustration, 3d render, cgi, plastic skin, airbrushed, "
    "deformed, disfigured, bad anatomy, extra fingers, missing fingers, extra limbs, "
    "blurry, lowres, jpeg artifacts, watermark, text, logo"
)
QUALITY_TAGS = "RAW photo, photorealistic, natural skin texture, detailed skin pores, sharp focus, 8k uhd, dslr, film grain"

RefRole = Literal["pose", "location_inspiration", "location_exact", "location_layout", "outfit"]
SAMPLERS = ("dpmpp_2m_karras", "euler_a", "ddim")
ModelChoice = Literal["auto", "klein", "zimage", "sd15", "realistic"]


class CharSel(BaseModel):
    slug: str
    pose_slot: int | None = None
    identity_strength: float = Field(0.8, ge=0, le=1)


class PromptParts(BaseModel):
    subject: str = ""
    scene: str = ""
    camera: str = ""
    lighting: str = ""
    extra: str = ""
    negative: str = DEFAULT_NEGATIVE
    override: str = ""          # if set, replaces the assembled positive prompt (Advanced)


class RefUse(BaseModel):
    id: str
    role: RefRole | None = None
    strength: float = Field(0.8, ge=0, le=1)
    box: list[float] | None = None   # location_exact placement [x, y, w, h], normalized 0..1
    mirror: bool = False


class Output(BaseModel):
    width: int = 512
    height: int = 768
    count: int = Field(1, ge=1, le=8)

    @field_validator("width", "height")
    @classmethod
    def _round(cls, v: int) -> int:
        return max(256, min(1024, int(round(v / 8) * 8)))


class Sampling(BaseModel):
    sampler: str = "dpmpp_2m_karras"
    steps: int = Field(25, ge=4, le=60)
    cfg: float = Field(5.5, ge=1, le=15)
    seed: int = Field(default_factory=lambda: random.randint(0, 2**31 - 1))
    fast: bool = False          # LCM-LoRA, ~8 steps: roughly 3x faster, slightly less fine detail


class Post(BaseModel):
    identity_lock: bool = True
    face_restore: Literal["none", "codeformer", "gfpgan"] = "codeformer"
    restore_fidelity: float = Field(0.7, ge=0, le=1)
    upscale: Literal["none", "1.5x", "2x"] = "none"
    verify_likeness: bool = True      # score the face against the saved person after rendering
    auto_retry: int = Field(2, ge=0, le=2)   # re-render with a new seed if the likeness score is too low


class Spec(BaseModel):
    id: str = ""
    title: str = ""
    characters: list[CharSel] = []
    prompt: PromptParts = PromptParts()
    refs: list[RefUse] = []
    output: Output = Output()
    sampling: Sampling = Sampling()
    post: Post = Post()
    model: ModelChoice = "auto"
    allow_anonymous: bool = False
    notes: str = ""
    expressions: list[str] = Field(default_factory=list)   # one image per expression, same seed and scene, identity lock applied to each

    @field_validator("expressions")
    @classmethod
    def _expr(cls, v):
        out = []
        for e in v:
            e = " ".join(str(e).split())[:40]
            if e and e.lower() not in [x.lower() for x in out]:
                out.append(e)
        return out[:12]

    @model_validator(mode="after")
    def _expr_count(self):
        if self.expressions:
            self.output.count = len(self.expressions)
        return self

    def hash(self) -> str:
        d = self.model_dump(mode="json")
        for k in ("title", "notes"):
            d.pop(k, None)
        return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()[:16]


def draft_size(width: int, height: int) -> tuple[int, int]:
    """Draft renders use ~0.75x linear size so composition is the same but it is ~2x faster."""
    s = 0.75
    return max(256, int(round(width * s / 8) * 8)), max(256, int(round(height * s / 8) * 8))


def describe_character(profile: dict) -> str:
    t = profile.get("tags", {}) or {}
    bits = [t.get("age", ""), t.get("gender", "") or "person", ]
    desc = " ".join(b for b in bits if b).strip()
    extras = [t.get("hair", ""), t.get("eyes", ""), t.get("skin", ""), t.get("build", "")]
    extras = [e for e in extras if e]
    return ", ".join(["a " + desc, *extras]) if desc else ", ".join(extras)


def assemble_prompt(spec: Spec, profiles: dict[str, dict]) -> str:
    """Build the positive prompt. Character appearance tags come from the library so text never
    contradicts the face reference."""
    if spec.prompt.override.strip():
        return spec.prompt.override.strip()
    p = spec.prompt
    who = [describe_character(profiles[c.slug]) for c in spec.characters if c.slug in profiles]
    who = [w for w in who if w]
    subject = p.subject.strip()
    if who:
        subject = (" and ".join(who) + (", " + subject if subject else "")).strip(", ")
    parts = [p.camera, subject, p.scene, p.lighting, p.extra, QUALITY_TAGS]
    return ", ".join(x.strip().strip(",") for x in parts if x and x.strip())
