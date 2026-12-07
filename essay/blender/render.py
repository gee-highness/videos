"""python render.py <set> [--draft|--final] [--frames N] [--out DIR] [--still]   e.g. python essay/blender/render.py house --draft"""
import sys, os, importlib, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "sets"))
import kit; sys.modules["essay_kit"] = kit
ap = argparse.ArgumentParser(); ap.add_argument("set"); ap.add_argument("--final", action="store_true"); ap.add_argument("--draft", action="store_true"); ap.add_argument("--frames", type=int); ap.add_argument("--out", default=os.getcwd()); ap.add_argument("--still", action="store_true"); ap.add_argument("--shot"); ap.add_argument("--cls", default="A", choices=["A", "B", "C"]); ap.add_argument("--engine", default="eevee", choices=["eevee", "cycles"]); ap.add_argument("--device", default="cpu", choices=["cpu", "gpu"]); ap.add_argument("--samples", type=int); ap.add_argument("--res", type=int, default=1080); ap.add_argument("--res-anim", type=int, default=0); a = ap.parse_args()
brief = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sets", a.set + ".design.md")
if not os.path.exists(brief) or "TODO" in open(brief).read(): sys.exit(f"No completed design brief: write {brief} from templates/design-brief.md (docs/DESIGN.md). Design first, build second.")
kit.reset(); S = importlib.import_module(a.set); n = a.frames or (S.build(a.shot) if a.shot and hasattr(S, "SHOTS") else S.build()) or S.FRAMES   # a set may expose build(shot) returning the frame count
EV = a.engine == "eevee"; a.res_anim = a.res_anim or (1080 if EV else 720)
dev = kit.configure(*(((a.res if a.cls == "C" else a.res_anim), round((a.res if a.cls == "C" else a.res_anim) * 16 / 9), a.samples or ((128 if EV else 96) if a.cls == "C" else (96 if EV else 64))) if a.final else (360, 640, a.samples or 16)), n, device=a.device, engine=a.engine)
import bpy
sc = bpy.context.scene
if a.cls == "C": a.still = True
if a.still: sc.frame_start = sc.frame_end = int(n * 0.6); sc.render.filepath = os.path.join(a.out, (a.shot or a.set) + ".png"); bpy.ops.render.render(write_still=True); print("device", dev, "still"); sys.exit()
if (not a.final) or (a.cls in ("A", "B") and not EV): sc.frame_step = 2
print("device", dev, flush=True); out = kit.render_sequence(a.out, (a.shot or a.set) + ("" if a.final else "_draft"), fps=12 if (not EV or not a.final) else 24, interp=bool(a.final and not EV)); print("wrote", out)
