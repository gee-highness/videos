"""photogen CLI. Same core as the web app, so Claude Code and the browser behave identically."""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from . import config, service


def _jobs():
    from . import server
    from .jobs import JobManager
    from . import engines
    config.ensure_dirs()
    return JobManager(lambda n: engines.get_engine(n))


def _load(path: str) -> dict:
    return json.loads(Path(path).read_text())


def cmd_serve(a):
    from .server import serve
    if a.port:
        config.save_settings({"port": a.port})
    serve(open_browser=not a.no_browser)


def cmd_library_list(a):
    from .library import Library
    for c in Library().list():
        h = c["health"]
        print(f"{c['slug']:<18} {c['name']:<20} {h['usable']}/{h['faces']} usable faces  angles={','.join(h['angles']) or '-'}")
        for t in h["tips"]:
            print(f"    tip: {t}")
    if not Library().list():
        print("(library is empty)")


def cmd_library_rescan(a):
    """photogen library rescan [slug]: re-detect faces in the original photos (needs the real face model)."""
    from . import faces
    from .library import Library
    b = faces.get_backend()
    if b.name == "mock":
        raise SystemExit("The real face model (insightface) isn't available, so there is nothing to repair with: " + (faces.backend_error or "run ./photogen models install --group tools"))
    lib = Library()
    for c in lib.list():
        if a.slug and c["slug"] != a.slug:
            continue
        print(lib.redetect(c["slug"], b))


def cmd_library_match(a):
    """Detect + propose identities for photos. Add --add NAME=slug,... style via the web UI or
    `library add`. Prints JSON so Claude Code can ask about uncertain faces."""
    from .files import save_upload
    ids = []
    for p in a.images:
        ids.append(save_upload(Path(p).read_bytes(), Path(p).name)["id"])
    res = service.analyze_uploads(ids)
    for photo, src in zip(res, a.images):
        print(f"\n{src}  ({len(photo['faces'])} face(s), backend={photo['backend']})")
        for f in photo["faces"]:
            m = f["match"]
            best = f"{m['best']['name']} ({m['best']['score']:.2f})" if m["best"] else "no characters yet"
            flag = " CONFLICT" if f.get("conflict") else ""
            q = f"  quality={f['quality']:.2f}" + (f" [{', '.join(f['issues'])}]" if f["issues"] else "")
            print(f"  face {f['index']}: {m['decision'].upper()}{flag}  best={best}{q}  crop={f['crop_url']}  upload={photo['upload_id']}")


def cmd_library_add(a):
    """photogen library add <image> <face_index> <name>  (creates the character if new)."""
    from .files import save_upload
    from .library import Library
    uid = save_upload(Path(a.image).read_bytes(), Path(a.image).name)["id"]
    service.analyze_uploads([uid])
    lib = Library()
    from .files import slugify
    slug = slugify(a.name)
    res = service.commit_faces([{"upload_id": uid, "index": a.face, **({"slug": slug} if lib.exists(slug) else {"new_name": a.name})}])
    print(f"added face to {res['created'][0] if res['created'] else slug}")


def cmd_check(a):
    r = service.check(_load(a.spec))
    print(r["summary"], "\n")
    print("Prompt:", r["prompt"], "\n")
    for q in r["questions"]:
        print(f"[{q['severity'].upper():5}] {q['text']}")
        for i, o in enumerate(q["options"], 1):
            print(f"         {i}. {o['label']}")
    print(f"\nFinal est: {r['estimate']['final']['minutes']} min, peak RAM {r['estimate']['final']['peak_ram_gb']} GB | "
          f"Draft est: {r['estimate']['draft']['minutes']} min | engine: {r['engine']['label']}")
    print(f"spec_hash: {r['spec_hash']}  blocking: {r['blocking']}")
    if a.json:
        print(json.dumps(r, indent=2))
    sys.exit(1 if r["blocking"] else 0)


def _run(a, mode):
    spec = _load(a.spec)
    r = service.check(spec)
    print(r["summary"])
    if r["blocking"]:
        print(f"{r['blocking']} unresolved question(s); run `photogen check {a.spec}`.")
        sys.exit(1)
    if not a.yes:
        print(f"This will take {r['estimate'][mode]['minutes']} min. Re-run with --yes to confirm (the spec above is what will render).")
        sys.exit(2)
    jobs = _jobs()
    snap = service.submit(jobs, spec, mode, r["spec_hash"], confirmed=True)
    last = ""
    while True:
        j = next(x for x in jobs.list() if x["id"] == snap["id"])
        line = f"{j['status']:9} {j['stage']:<16} {j['step']}/{j['total']}"
        if line != last:
            print(line, flush=True)
            last = line
        if j["status"] in ("done", "error", "cancelled"):
            break
        time.sleep(1)
    if j["status"] == "error":
        print("ERROR:", j["error"])
        sys.exit(1)
    for o in j["outputs"]:
        print("saved:", config.ROOT / o["url"].replace("/files/outputs/", "outputs/"))


def cmd_models(a):
    from . import models
    if a.action == "status":
        for m in models.status():
            print(f"{'✓' if m['installed'] else '·'} {m['group']:<7} {m['label']:<50} {m['gb']:>5.2f} GB  {m['license']}")
    else:
        models.install(a.phase, a.only.split(",") if a.only else None, group=a.group)


def cmd_doctor(a):
    import importlib.util as iu
    from . import engines, models
    from .estimate import system_ram
    print("Python packages:")
    for m in ["numpy", "PIL", "pydantic", "torch", "diffusers", "transformers", "accelerate", "safetensors",
              "insightface", "onnxruntime", "huggingface_hub", "controlnet_aux", "gfpgan"]:
        print(f"  {'ok     ' if iu.find_spec(m) else 'MISSING'} {m}")
    print("Models:")
    for m in models.status():
        print(f"  {'ok     ' if m['installed'] else 'MISSING'} {m['label']} (phase {m['phase']})")
    from .engines.video import ffmpeg_status
    from .engines import sdcpp
    ff, problem = ffmpeg_status()
    print(f"  {'ok     ' if ff else 'BROKEN '} ffmpeg" + ("" if ff else f"  -> {problem}"))
    print(f"  {'ok     ' if sdcpp.binary() else 'MISSING'} sd-cli (stable-diffusion.cpp)" + ("" if sdcpp.binary() else "  -> yay -S stable-diffusion.cpp-vulkan-bin"))
    for tool in ("realesrgan-ncnn-vulkan",):
        import shutil as _sh
        print(f"  {'ok     ' if _sh.which(tool) else 'optional'} {tool}" + ("" if _sh.which(tool) else "  (better upscaling: yay -S realesrgan-ncnn-vulkan)"))
    if sdcpp.binary():
        want = ["--diffusion-model", "--llm", "--vae", "-r", "--steps", "--cfg-scale", "--offload-to-cpu", "--seed", "-M", "--video-frames", "--t5xxl", "--flow-shift"]
        miss = [f for f in want if not sdcpp.supports(f)]
        print("  sd-cli flags:", "all present" if not miss else "NOT found in --help: " + ", ".join(miss) + "  (engine may need adjusting)")
    print("RAM:", system_ram())
    for e in engines.describe():
        print(f"Engine {e['name']}: {'READY' if e['available'] else 'not ready - ' + e['reason']}")
    print("Active engine:", engines.get_engine().name)


def cmd_selftest(a):
    from . import selftest
    print("PhotoGen selftest (real-model checks skip when the model or binary is missing):")
    r = selftest.run(a.only)
    print(f"\n{r['passed']} passed, {r['failed']} failed, {r['skipped']} skipped. Saved to {config.JOBS / 'selftest.json'}")
    raise SystemExit(1 if r["failed"] else 0)


def cmd_bench(a):
    """Phase 0 benchmark: time one small real render and calibrate the time estimates."""
    from . import engines
    from .engines import sdcpp
    from .engines.base import JobContext
    from .spec import Spec
    t = {}
    ctx = JobContext(lambda n, d="": t.setdefault(n, time.time()), lambda st, tot, p: t.__setitem__("last", (st, tot, time.time())), lambda: False)
    if sdcpp.binary() and sdcpp.recipe_ready("klein")[0]:
        eng, key = engines.get_engine("sdcpp"), "sdcpp_sec_per_ktok_step"
        spec = Spec(id="bench", model="klein", allow_anonymous=True, prompt={"subject": "portrait photo of a woman", "camera": "85mm"},
                    output={"width": 512, "height": 512}, post={"verify_likeness": False, "face_restore": "none"}).model_dump(mode="json")
    else:
        eng, key = engines.get_engine("sd15_cpu"), "sec_per_step_mp"
        ok, why = eng.available()
        if not ok:
            print("No real engine ready:", why, "\nRun ./photogen doctor")
            sys.exit(1)
        spec = Spec(id="bench", model="sd15", allow_anonymous=True, prompt={"subject": "portrait photo of a woman", "camera": "85mm"},
                    output={"width": 512, "height": 512}, sampling={"steps": 6, "seed": 1}, post={"identity_lock": False, "face_restore": "none"}).model_dump(mode="json")
    print(f"Benchmarking {eng.label} (one 512x512 image)...")
    t0 = time.time()
    img, secs = eng.render(spec, "final", ctx)[0]
    total = time.time() - t0
    if "last" not in t or "Sampling" not in t:
        print(f"Rendered in {total:.0f}s but could not read per-step timing; estimates unchanged.")
    else:
        steps_done, steps_total, t_end = t["last"]
        per_step = (t_end - t["Sampling"]) / max(1, steps_total)
        value = per_step / (1024 / 1000) if key == "sdcpp_sec_per_ktok_step" else per_step / (512 * 512 / 1e6)
        config.save_settings({key: round(value, 1)})
        print(f"total {total:.0f}s | sampling {per_step:.1f}s/step ({steps_total} steps) -> {key} = {value:.1f}")
    img.save(config.ROOT / "docs" / "bench.png")
    print("wrote docs/bench.png (look at it: this is the first real image from this machine)")


def cmd_vme(a):
    from . import vme
    try:
        if a.sub == "storyboard":
            m = vme.storyboard(a.script, a.character, a.name, a.max_shots)
            print(f"{len(m['shots'])} keyframe specs written to {config.SPECS} (size {m['size'][0]}x{m['size'][1]}). Nothing has rendered.")
            for s in m["shots"]:
                refs = ("room " if s["has_room_ref"] else "") + ("pose" if s["has_pose_ref"] else "")
                print(f"  {s['id']}  t={s['t']:>5}s  {s['seconds']}s  {s['framing']:<8} {s['room']:<12} refs: {refs or 'none'}  {s['line'][:50]}")
            print("\nNext: `photogen check specs/<id>.json`, then render each with --yes once you approve.")
            print("Reference stills from v_me:", vme.stills_command(a.script, m["shots"]))
        elif a.sub == "refs":
            for r in vme.import_refs(a.images, a.kind):
                print(f"{r['id']}  {r['name']}")
        elif a.sub == "assemble":
            m = json.loads(Path(a.manifest).read_text())
            stills = vme.latest_stills(m, a.final_only)
            missing = [s["id"] for s in m["shots"] if s["id"] not in stills]
            if missing:
                print("No picture yet for:", ", ".join(missing), "(they are left out)")
            print("saved:", vme.assemble(m, stills, a.fps))
        elif a.sub == "export":
            for p in vme.export_to_videos(a.images, a.videos, a.project, a.include_people):
                print("copied:", p)
            print("Review, then commit in the videos repo yourself (I did not run git).")
    except (vme.ScriptError, vme.ExportRefused) as e:
        print("ERROR:", e)
        sys.exit(1)


def main(argv=None):
    config.ensure_dirs()
    ap = argparse.ArgumentParser(prog="photogen")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("serve", help="start the web app"); p.add_argument("--port", type=int); p.add_argument("--no-browser", action="store_true"); p.set_defaults(fn=cmd_serve)
    lib = sub.add_parser("library"); ls = lib.add_subparsers(dest="sub", required=True)
    ls.add_parser("list").set_defaults(fn=cmd_library_list)
    p = ls.add_parser("rescan"); p.add_argument("slug", nargs="?"); p.set_defaults(fn=cmd_library_rescan)
    p = ls.add_parser("match"); p.add_argument("images", nargs="+"); p.set_defaults(fn=cmd_library_match)
    p = ls.add_parser("add"); p.add_argument("image"); p.add_argument("face", type=int); p.add_argument("name"); p.set_defaults(fn=cmd_library_add)
    p = sub.add_parser("check"); p.add_argument("spec"); p.add_argument("--json", action="store_true"); p.set_defaults(fn=cmd_check)
    for mode in ("draft", "render"):
        p = sub.add_parser(mode); p.add_argument("spec"); p.add_argument("--yes", action="store_true", help="confirm: start the render")
        p.set_defaults(fn=(lambda a, m=("draft" if mode == "draft" else "final"): _run(a, m)))
    p = sub.add_parser("models"); p.add_argument("action", choices=["status", "install"]); p.add_argument("--phase", type=int, default=1); p.add_argument("--only"); p.add_argument("--group", choices=["sd15", "klein", "zimage", "video", "tools", "realistic", "identity"]); p.set_defaults(fn=cmd_models)
    v = sub.add_parser("vme", help="v_me avatar scripts and the videos repo"); vs = v.add_subparsers(dest="sub", required=True)
    p = vs.add_parser("storyboard"); p.add_argument("script"); p.add_argument("--character"); p.add_argument("--name"); p.add_argument("--max-shots", type=int, default=12); p.set_defaults(fn=cmd_vme)
    p = vs.add_parser("refs"); p.add_argument("kind", choices=["room", "pose"]); p.add_argument("images", nargs="+"); p.set_defaults(fn=cmd_vme)
    p = vs.add_parser("assemble"); p.add_argument("manifest"); p.add_argument("--fps", type=int, default=24); p.add_argument("--final-only", action="store_true"); p.set_defaults(fn=cmd_vme)
    p = vs.add_parser("export"); p.add_argument("images", nargs="+"); p.add_argument("--videos", required=True); p.add_argument("--project", required=True); p.add_argument("--include-people", action="store_true"); p.set_defaults(fn=cmd_vme)
    sub.add_parser("doctor").set_defaults(fn=cmd_doctor)
    p = sub.add_parser("selftest", help="check every feature end to end"); p.add_argument("--only", help="run checks whose name contains this"); p.set_defaults(fn=cmd_selftest)
    sub.add_parser("bench").set_defaults(fn=cmd_bench)
    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
