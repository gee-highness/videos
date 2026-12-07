"""Ambiguity checker. Runs on every spec change. Blocking questions keep Generate disabled.

Each question carries ready-made answers (`options`), each a list of {path, value} patches the
UI (or Claude) can apply to the spec with one click."""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field

from . import refs as refs_mod
from .estimate import estimate, system_ram
from .library import Library
from .spec import Spec

PERSON_WORDS = re.compile(r"\b(woman|women|man|men|girl|girls|boy|boys|person|people|lady|ladies|guy|couple|"
                          r"model|she|he|her|his|portrait|selfie)\b", re.I)
COLORS = ("black", "brown", "blonde", "blond", "red", "auburn", "ginger", "gray", "grey", "white", "silver",
          "pink", "blue", "green", "purple", "hazel", "dark", "brunette")


@dataclass
class Question:
    id: str
    severity: str                    # block | warn
    text: str
    target: str = ""                 # UI focus target
    options: list[dict] = field(default_factory=list)   # [{label, patch:[{path,value}]}]

    def to_dict(self) -> dict:
        return asdict(self)


def _opt(label: str, *patch: tuple[str, object]) -> dict:
    return {"label": label, "patch": [{"path": p, "value": v} for p, v in patch]}


def _prompt_text(spec: Spec) -> str:
    p = spec.prompt
    return " ".join([p.subject, p.scene, p.camera, p.lighting, p.extra, p.override]).strip()


def _color_words(text: str, noun: str) -> set[str]:
    return {m.group(1).lower() for m in re.finditer(rf"\b({'|'.join(COLORS)})\W+(?:\w+\W+)?{noun}\b", text, re.I)}


def run_checks(spec: Spec, lib: Library, settings: dict, engine_available: bool = True) -> list[Question]:
    qs: list[Question] = []
    profiles = lib.profiles()
    text = _prompt_text(spec)
    low = text.lower()
    sel = spec.characters
    sel_slugs = [c.slug for c in sel]

    # --- nothing described ---
    if not text and not spec.refs and not sel:
        qs.append(Question("empty", "block", "Nothing is described yet. Pick a character and say what the image should show.", "prompt"))

    # --- characters ---
    for c in sel:
        if c.slug not in profiles:
            qs.append(Question(f"missing:{c.slug}", "block", f"Character “{c.slug}” no longer exists in the library.", "characters",
                               [_opt("Remove from this image", ("characters", [x.model_dump() for x in sel if x.slug != c.slug]))]))
        elif profiles[c.slug]["health"]["usable"] == 0:
            qs.append(Question(f"noface:{c.slug}", "block",
                               f"{profiles[c.slug]['name']} has no usable face photo, so the face can't be reproduced. Add a clear photo in the Library.",
                               "characters", [_opt("Remove from this image", ("characters", [x.model_dump() for x in sel if x.slug != c.slug]))]))
        elif profiles[c.slug]["health"]["usable"] < 3:
            qs.append(Question(f"fewfaces:{c.slug}", "warn",
                               f"{profiles[c.slug]['name']} has only {profiles[c.slug]['health']['usable']} usable photo(s). Likeness is better with 3+ varied photos."))

    for c in sel:
        p = profiles.get(c.slug)
        if p and not (p.get("consent") or {}).get("given"):
            qs.append(Question(f"consent:{c.slug}", "block",
                               f"{p['name']} has no consent recorded. Only generate real people who agreed to it: open People, tick the consent box for them, then continue.",
                               "characters"))

    if not sel and not spec.allow_anonymous and PERSON_WORDS.search(low):
        opts = [_opt(f"Use {p['name']}", ("characters", [{"slug": p["slug"], "pose_slot": None, "identity_strength": 0.8}]))
                for p in list(profiles.values())[:4]]
        opts.append(_opt("An anonymous person is fine", ("allow_anonymous", True)))
        qs.append(Question("no_character", "block", "The prompt mentions a person but no saved character is selected. Who should it be?", "characters", opts))

    for slug, p in profiles.items():
        names = [p["name"], *p["aliases"]]
        if slug not in sel_slugs and any(re.search(rf"\b{re.escape(n.lower())}\b", low) for n in names if n):
            qs.append(Question(f"named:{slug}", "block", f"The prompt mentions “{p['name']}” but they aren't selected for this image.", "characters",
                               [_opt(f"Add {p['name']}", ("characters", [x.model_dump() for x in sel] + [{"slug": slug, "pose_slot": None, "identity_strength": 0.8}]))]))

    # --- references ---
    pose_ref = None
    for r in spec.refs:
        if not refs_mod.exists(r.id):
            qs.append(Question(f"refgone:{r.id}", "block", "A reference image was deleted.", "refs",
                               [_opt("Remove it", ("refs", [x.model_dump() for x in spec.refs if x.id != r.id]))]))
            continue
        if r.role is None:
            qs.append(Question(f"norole:{r.id}", "block", f"What is “{refs_mod.get(r.id)['name']}” for?", "refs", [
                _opt("Pose", ("_ref_role", {"id": r.id, "role": "pose"})),
                _opt("Location (inspiration)", ("_ref_role", {"id": r.id, "role": "location_inspiration"})),
                _opt("Location (exact place)", ("_ref_role", {"id": r.id, "role": "location_exact"})),
                _opt("Outfit / style", ("_ref_role", {"id": r.id, "role": "outfit"}))]))
        if r.role == "pose" and pose_ref is None:
            pose_ref = (r, refs_mod.get(r.id))
        if r.role == "location_exact" and not r.box:
            qs.append(Question(f"nobox:{r.id}", "block", "Where in the location photo should the person stand? On the composition board, drag the blue box (or drag anywhere to draw one).", "refs"))

    pose_people = pose_ref[1]["people"] if pose_ref else 0
    if pose_ref:
        meta = pose_ref[1]
        if meta["people"] == 0:
            qs.append(Question("pose_people", "block", "How many people are in the pose reference?", "refs",
                               [_opt(str(n), ("_ref_people", {"id": meta["id"], "people": n})) for n in (1, 2, 3)]))
        else:
            n, m = meta["people"], len(sel)
            if m < n and not spec.allow_anonymous:
                opts = [_opt(f"Add {p['name']}", ("characters", [x.model_dump() for x in sel] + [{"slug": s, "pose_slot": None, "identity_strength": 0.8}]))
                        for s, p in profiles.items() if s not in sel_slugs][:3]
                opts.append(_opt(f"The other {n - m} can be anonymous", ("allow_anonymous", True)))
                qs.append(Question("pose_count", "block", f"The pose has {n} people but only {m} character(s) are selected.", "characters", opts))
            elif m > n:
                qs.append(Question("pose_count", "block", f"{m} characters are selected but the pose has only {n} person/people.", "characters",
                                   [_opt(f"Keep first {n}", ("characters", [x.model_dump() for x in sel][:n])),
                                    _opt(f"The pose has {m} people", ("_ref_people", {"id": meta["id"], "people": m}))]))
            if n >= 2 and sel:
                slots = [c.pose_slot for c in sel]
                if any(s is None for s in slots) or len(set(slots)) != len(slots):
                    auto = [{**c.model_dump(), "pose_slot": i} for i, c in enumerate(sel)]
                    qs.append(Question("slots", "block", "Which character stands where in the pose? (Left to right.)", "characters",
                                       [_opt("In the order listed: " + ", ".join(profiles[c.slug]["name"] for c in sel if c.slug in profiles), ("characters", auto)),
                                        _opt("Reverse order", ("characters", [{**c.model_dump(), "pose_slot": len(sel) - 1 - i} for i, c in enumerate(sel)]))]))
            cam = spec.prompt.camera.lower() + " " + low
            if meta["body"] == "full" and re.search(r"close-?up|headshot|head shot", cam):
                qs.append(Question("framing", "warn", "The pose reference is full body but the prompt asks for a close-up. The pose will be cropped or ignored."))
            if meta["body"] in ("half", "head") and re.search(r"full[- ]body|head to toe", cam):
                qs.append(Question("framing", "warn", "The prompt asks for full body but the pose reference only shows part of the body."))
            ra, oa = meta["width"] / meta["height"], spec.output.width / spec.output.height
            if abs(ra - oa) / oa > 0.12:
                h = round(spec.output.width / ra / 8) * 8
                qs.append(Question("aspect", "warn", f"The pose photo is {meta['width']}×{meta['height']} but the output is {spec.output.width}×{spec.output.height}. It will be stretched or padded.", "output",
                                   [_opt(f"Match the pose ({spec.output.width}×{h})", ("output.height", min(1024, max(256, h))))]))

    # --- character prompt conflicts ---
    for c in sel:
        p = profiles.get(c.slug)
        if not p:
            continue
        for noun in ("hair", "eyes"):
            tag = p["tags"].get(noun, "").lower()
            if tag and (set_p := _color_words(low, noun)) and not (set_p & set(re.findall(r"[a-z]+", tag))):
                qs.append(Question(f"override:{c.slug}:{noun}", "warn",
                                   f"The prompt says {', '.join(sorted(set_p))} {noun} but {p['name']} has “{tag}”. The prompt wins for this image only."))

    # --- similar faces blend ---
    for i, a in enumerate(sel_slugs):
        for b in sel_slugs[i + 1:]:
            if a in profiles and b in profiles and lib.similarity(a, b) > 0.45:
                qs.append(Question(f"similar:{a}:{b}", "warn", f"{profiles[a]['name']} and {profiles[b]['name']} look alike to the face model, so faces may blend. Check the result."))

    # --- model choice ---
    if spec.model == "zimage" and (sel or any(r.role in ("pose", "outfit") for r in spec.refs)):
        qs.append(Question("zimage_refs", "block", "Z-Image can't use face, pose or outfit references, so the saved face would not appear. Use FLUX.2 klein for this image, or remove the people and references.", "output",
                           [_opt("Switch to FLUX.2 klein", ("model", "klein"))]))
    if spec.model in ("klein", "zimage", "realistic"):
        from .engines import sdcpp
        ok, why = sdcpp.recipe_ready(spec.model)
        if not ok and sdcpp.binary():
            qs.append(Question("model_missing", "block", f"The {sdcpp.RECIPES[spec.model]['label']} model isn't downloaded yet. In a terminal, run: ./photogen models install --group "
                               f"{spec.model if spec.model != 'realistic' else 'realistic'}  (then reload this page).", "output",
                               [_opt("Use Automatic instead", ("model", "auto"))]))
    if spec.model == "realistic":
        from . import swap
        if sel and not (spec.post.identity_lock and swap.available()):
            qs.append(Question("realistic_face", "warn", "Realistic Vision can't copy your saved face photos, so the face will be loose. To put their real face on every image "
                               "(the same face as FLUX), run once: ./photogen models install --group identity  and keep Identity lock on."))
        bare = [c.slug for c in spec.characters if c.slug in profiles and not any((profiles[c.slug].get("tags") or {}).values())]
        for slug in bare:
            qs.append(Question("realistic_nodesc", "warn", f"{profiles[slug]['name']} has no description yet, so Realistic Vision has nothing to keep them consistent. "
                               "Open People, choose them and press \"Describe from photos\", then correct the fields."))
        if any(r.role for r in spec.refs):
            qs.append(Question("realistic_refs", "warn", "This model ignores pose, location and outfit photos. Describe them in words instead, or use FLUX.2 klein."))
    if spec.model in ("klein", "auto"):
        n_refs = len(sel) + sum(1 for r in spec.refs if r.role)
        if n_refs > 4:
            qs.append(Question("many_refs", "warn", f"{n_refs} reference images make this render much slower and can confuse the model. 3 or fewer works best."))
        if len(sel) >= 3:
            qs.append(Question("crowd", "warn", f"{len(sel)} people in one image is at the limit of what the model keeps apart reliably. Check each face in the result."))
    if spec.post.auto_retry and not spec.post.verify_likeness:
        qs.append(Question("retry_needs_verify", "warn", "Auto-retry needs the likeness check turned on.", "output", [_opt("Turn on likeness check", ("post.verify_likeness", True))]))

    # --- resources ---
    est = estimate(spec, "final", pose_people, settings)
    ram = system_ram()
    if ram["total_gb"] and est["peak_ram_gb"] > ram["total_gb"] * 0.85:
        qs.append(Question("ram", "block", f"This needs about {est['peak_ram_gb']} GB RAM but the machine has {ram['total_gb']} GB. It would crash or freeze.", "output",
                           [_opt("Use a smaller size (448×640)", ("output.width", 448), ("output.height", 640))]))
    elif ram["available_gb"] and est["peak_ram_gb"] > ram["available_gb"]:
        qs.append(Question("ram_tight", "warn", f"Needs about {est['peak_ram_gb']} GB RAM, only {ram['available_gb']} GB is free right now. Close your browser tabs and other apps before rendering (swap will be used)."))
    if est["minutes"] > 30:
        qs.append(Question("slow", "warn", f"The final render is estimated at {est['minutes']:.0f} minutes. Consider a quick draft first."))
    if not engine_available:
        qs.append(Question("engine", "warn", "The real image engine isn't installed yet, so the demo engine will make a placeholder picture. Run `photogen doctor` to see what's missing."))
    return qs


def summarize(spec: Spec, profiles: dict[str, dict], est: dict) -> str:
    """Plain-English summary shown on the review screen (and by Claude Code)."""
    who = ", ".join(profiles[c.slug]["name"] for c in spec.characters if c.slug in profiles) or "an anonymous person"
    bits = [who]
    if spec.prompt.subject:
        bits.append(spec.prompt.subject)
    if spec.prompt.scene:
        bits.append("in " + spec.prompt.scene)
    roles = {r.role for r in spec.refs if r.role}
    if "pose" in roles:
        bits.append("in the pose from the pose reference")
    if "location_exact" in roles:
        bits.append("placed into the location photo")
    elif roles & {"location_inspiration", "location_layout"}:
        bits.append("in a place like the location reference")
    out = spec.output
    return (", ".join(bits) + f". {out.width}×{out.height}, {out.count} image(s), seed {spec.sampling.seed}. "
            f"Estimated {est['minutes']:.0f} min on this machine.")
