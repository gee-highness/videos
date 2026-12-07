"""Application logic shared by the web server and the CLI."""
from __future__ import annotations

import time

from PIL import Image

from . import __version__, config, files, models, outputs, refs
from . import engines as engines_mod
from .check import run_checks, summarize
from .estimate import estimate, system_ram
from .faces import get_backend
from .files import slugify, upload_path, url_for
from .library import Library
from .spec import Spec, assemble_prompt
from .engines.video import VideoSpec, available_modes, estimate_video


class Refused(Exception):
    """A request the app deliberately will not run (unconfirmed / unresolved questions / stale review)."""


_analysis: dict[str, tuple[Image.Image, list]] = {}


# ---- state ---------------------------------------------------------------------------------
def state(jobs) -> dict:
    s = config.load_settings()
    eng = engines_mod.get_engine(s["engine"])
    return {
        "version": __version__,
        "characters": Library().list(),
        "refs": refs.list_all(),
        "engine": {"active": eng.name, "label": eng.label, "demo": eng.name == "mock",
                   "available": engines_mod.describe(), "capabilities": sorted(eng.capabilities)},
        "face_backend": get_backend().name,
        "face_backend_error": __import__("photogen.faces", fromlist=["x"]).backend_error,
        "engine_problem": engines_mod.pinned_problem(s["engine"]),
        "ram": system_ram(),
        "models": models.status(),
        "settings": s,
        "models_ready": {"klein": dict(zip(("ready", "reason"), __import__("photogen.engines.sdcpp", fromlist=["x"]).recipe_ready("klein"))),
                         "zimage": dict(zip(("ready", "reason"), __import__("photogen.engines.sdcpp", fromlist=["x"]).recipe_ready("zimage"))),
                         "realistic": dict(zip(("ready", "reason"), __import__("photogen.engines.sdcpp", fromlist=["x"]).recipe_ready("realistic"))),
                         "sd15": dict(zip(("ready", "reason"), engines_mod.get_engine("sd15_cpu").available())),
                         "sdcpp_binary": bool(__import__("photogen.engines.sdcpp", fromlist=["x"]).binary())},
        "video_modes": {k: {"ready": a, "reason": b} for k, (a, b) in available_modes().items()},
        "jobs": jobs.list(),
    }


# ---- spec ----------------------------------------------------------------------------------
def _set_path(obj: dict, path: str, value) -> None:
    keys = path.split(".")
    for k in keys[:-1]:
        obj = obj.setdefault(k, {})
    obj[keys[-1]] = value


def apply_patch(spec: dict, patch: list[dict]) -> dict:
    """Apply one answer option (a list of {path, value}) to a spec dict."""
    spec = Spec.model_validate(spec).model_dump(mode="json")
    for p in patch:
        path, value = p["path"], p["value"]
        if path == "_ref_role":
            for r in spec["refs"]:
                if r["id"] == value["id"]:
                    r["role"] = value["role"]
                    if value["role"] == "location_exact" and not r.get("box"):
                        r["box"] = [0.3, 0.4, 0.4, 0.5]      # a visible starting box the user can move and resize
        elif path == "_ref_people":
            refs.update(value["id"], {"people": value["people"]})
        else:
            _set_path(spec, path, value)
    return Spec.model_validate(spec).model_dump(mode="json")


def _engine_prompt(eng, spec: Spec, profiles: dict) -> str:
    """What the engine will really be given, not a generic prompt: FLUX.2 gets a sentence naming each reference image."""
    try:
        if eng.name == "sdcpp":
            return eng.preview_prompt(spec, profiles)
    except Exception:
        pass
    return assemble_prompt(spec, profiles)


def check(spec_dict: dict) -> dict:
    s = Spec.model_validate(spec_dict)
    if not s.id:
        s.id = time.strftime("%Y-%m-%d_%H%M") + "_" + slugify(s.title or s.prompt.subject or "image")[:40]
    settings = config.load_settings()
    lib = Library()
    eng = engines_mod.get_engine(settings["engine"], spec_dict)
    questions = run_checks(s, lib, settings)
    pin = engines_mod.pinned_problem(settings["engine"])
    if pin:
        from .check import Question
        questions.append(Question("engine_pinned", "warn", pin + f" Using {eng.label} instead. Change it in Settings."))
    if eng.name == "mock" and not any(e["available"] for e in engines_mod.describe() if e["name"] != "mock"):
        from .check import Question
        questions.append(Question("engine", "warn", "No real image engine is installed yet. The demo engine will make a placeholder picture "
                                  "instead of a photo. Run `photogen doctor` to see what's missing."))
    pose = next((refs.get(r.id) for r in s.refs if r.role == "pose" and refs.exists(r.id)), None)
    people = pose["people"] if pose else 0
    profiles = lib.profiles()
    est_final, est_draft = estimate(s, "final", people, settings), estimate(s, "draft", people, settings)
    if eng.name != "mock":
        from . import ramguard
        from .check import Question, _opt
        peak = est_final.get("peak_ram_gb", 0)
        ok, msg = ramguard.check(peak)
        w, h = ramguard.smaller_size(s.output.width, s.output.height)
        smaller = [_opt(f"Use {w}x{h}", ("output.width", w), ("output.height", h))]
        if not ok and not ramguard.over_ceiling(peak):
            questions.append(Question("ram", "block", msg, "output", smaller))           # really not enough RAM + swap
        elif ramguard.over_ceiling(peak):
            # The peak figure is an estimate (not yet calibrated by `photogen bench`) and swap exists: warn, never block on it alone.
            questions.append(Question("ram_ceiling", "warn", f"Estimated peak {peak:.1f} GB, above the {ramguard.HARD_CEILING_GB} GB comfort limit. "
                                      "It should still run (slowly, using swap). Close the browser first, or use a smaller size.", "output", smaller))
    retries = s.post.auto_retry if (s.post.verify_likeness and s.characters and s.output.count == 1) else 0
    est_final["worst_case_seconds"] = round(est_final["seconds"] * (1 + retries))
    est_final["max_retries"] = retries
    blocking = [q for q in questions if q.severity == "block"]
    return {
        "spec": s.model_dump(mode="json"),
        "spec_hash": s.hash(),
        "questions": [q.to_dict() for q in questions],
        "blocking": len(blocking),
        "prompt": _engine_prompt(eng, s, profiles),
        "negative_used": eng.name != "sdcpp",           # FLUX / Z-Image run at cfg 1: they ignore a negative prompt
        "summary": summarize(s, profiles, est_final),
        "estimate": {"final": est_final, "draft": est_draft},
        "engine": {"name": eng.name, "label": eng.label, "demo": eng.name == "mock"},
    }


def submit(jobs, spec_dict: dict, mode: str, spec_hash: str, confirmed: bool) -> dict:
    """The gate: a render only starts if the user confirmed THIS exact spec and nothing is unresolved."""
    if mode not in ("draft", "final"):
        raise Refused("mode must be 'draft' or 'final'")
    if not confirmed:
        raise Refused("Not confirmed. Review the spec and confirm before generating.")
    r = check(spec_dict)
    if r["blocking"]:
        raise Refused(f"{r['blocking']} question(s) still need an answer before generating.")
    if r["spec_hash"] != spec_hash:
        raise Refused("The spec changed after you reviewed it. Review it again.")
    spec = r["spec"]
    eng = engines_mod.get_engine(config.load_settings()["engine"], spec)
    (config.SPECS / f"{spec['id']}.json").write_text(Spec.model_validate(spec).model_dump_json(indent=2))
    job = jobs.submit(spec, mode, eng, r["estimate"][mode])
    return job.snapshot()


# ---- faces ---------------------------------------------------------------------------------
def analyze_uploads(upload_ids: list[str]) -> list[dict]:
    lib, backend = Library(), get_backend()
    result = []
    for uid in upload_ids:
        path = upload_path(uid)
        img = Image.open(path).convert("RGB")
        faces = backend.detect(img)
        _analysis[uid] = (img, faces)
        items = lib.analyze(img, backend)
        for it, f in zip(items, faces):
            crop = img.crop(f.bbox)
            crop.thumbnail((256, 256))
            cp = config.INBOX / f"{uid}_f{it['index']}.jpg"
            crop.save(cp, quality=90)
            it["crop_url"] = url_for(cp)
        result.append({"upload_id": uid, "url": url_for(path), "width": img.width, "height": img.height,
                       "backend": backend.name, "faces": items})
    return result


def commit_faces(assignments: list[dict]) -> dict:
    """assignments: [{upload_id, index, slug | new_name | skip}]"""
    lib = Library()
    added, created = [], []
    new_by_name: dict[str, str] = {}
    for a in assignments:
        if a.get("skip"):
            continue
        uid, idx = a["upload_id"], int(a["index"])
        if uid not in _analysis:
            analyze_uploads([uid])
        img, faces = _analysis[uid]
        slug = a.get("slug")
        if not slug:
            name = (a.get("new_name") or "").strip()
            if not name:
                raise ValueError("A face was assigned to nobody. Give it a name or skip it.")
            if name.lower() not in new_by_name:
                new_by_name[name.lower()] = lib.create(name)["slug"]
                created.append(new_by_name[name.lower()])
            slug = new_by_name[name.lower()]
        lib.add_face(slug, img, faces[idx], source_name=uid)
        added.append(slug)
    return {"added": len(added), "created": created, "characters": lib.list()}


# ---- video ---------------------------------------------------------------------------------
def video_check(vdict: dict) -> dict:
    from .check import Question
    v = VideoSpec.model_validate(vdict)
    if not v.id:
        v.id = time.strftime("%Y-%m-%d_%H%M") + "_video"
    modes = available_modes()
    qs: list[Question] = []
    ok, why = modes[v.mode]
    if not ok:
        qs.append(Question("mode", "block", f"This video mode isn't ready: {why}", "mode",
                           [{"label": "Use pan & zoom instead", "patch": [{"path": "mode", "value": "pan_zoom"}]}] if v.mode != "pan_zoom" and modes["pan_zoom"][0] else []))
    if v.mode != "wan_t2v":
        if not v.source:
            qs.append(Question("source", "block", "Pick the picture this video starts from (open an image in the gallery and choose Make video)."))
        else:
            try:
                day, stem = v.source.split("/", 1)
                if ".." in v.source or not (config.OUTPUTS / day / f"{stem}.png").exists():
                    raise FileNotFoundError
            except (ValueError, FileNotFoundError):
                qs.append(Question("source_gone", "block", "The source picture no longer exists."))
    if v.mode == "wan_t2v" and not v.prompt.strip():
        qs.append(Question("prompt", "block", "Describe what should happen in the video.", "prompt"))
    est = estimate_video(v)
    from .estimate import system_ram
    ram = system_ram()
    if ram["total_gb"] and est["peak_ram_gb"] > ram["total_gb"] * 0.85:
        qs.append(Question("ram", "block", f"This needs about {est['peak_ram_gb']} GB RAM but the machine has {ram['total_gb']} GB."))
    if v.mode != "pan_zoom" and est["minutes"] > 120:
        qs.append(Question("long", "warn", f"Estimated {est['minutes'] / 60:.1f} hours. Shorter clips (2 to 3 seconds) are far more practical on this machine."))
    if v.mode == "wan_i2v" and not v.prompt.strip():
        qs.append(Question("noprompt", "warn", "No motion description: the model will pick its own movement. Say what should move for better control."))
    blocking = sum(1 for q in qs if q.severity == "block")
    return {"spec": v.model_dump(), "spec_hash": v.hash(), "questions": [q.to_dict() for q in qs], "blocking": blocking, "estimate": est,
            "modes": {k: {"ready": a, "reason": b} for k, (a, b) in modes.items()}}


def video_submit(jobs, vdict: dict, spec_hash: str, confirmed: bool) -> dict:
    if not confirmed:
        raise Refused("Not confirmed. Review the video settings and confirm before rendering.")
    r = video_check(vdict)
    if r["blocking"]:
        raise Refused(f"{r['blocking']} question(s) still need an answer.")
    if r["spec_hash"] != spec_hash:
        raise Refused("The video settings changed after you reviewed them. Review again.")
    job = jobs.submit(r["spec"], "final", engines_mod.get_engine("video"), r["estimate"], kind="video")
    return job.snapshot()
