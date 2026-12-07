"""python render.py <set> [--draft|--final] [--frames N] [--out DIR] [--still]   e.g. python essay/blender/render.py house --draft"""
import sys, os, importlib, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "sets"))
import kit; sys.modules["essay_kit"] = kit
ap = argparse.ArgumentParser(); ap.add_argument("set"); ap.add_argument("--final", action="store_true"); ap.add_argument("--draft", action="store_true"); ap.add_argument("--frames", type=int); ap.add_argument("--out", default=os.getcwd()); ap.add_argument("--still", action="store_true"); a = ap.parse_args()
brief = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sets", a.set + ".design.md")
if not os.path.exists(brief) or "TODO" in open(brief).read(): sys.exit(f"No completed design brief: write {brief} from templates/design-brief.md (docs/DESIGN.md). Design first, build second.")
kit.reset(); S = importlib.import_module(a.set); S.build(); n = a.frames or S.FRAMES
dev = kit.configure(*((1080, 1920, 160) if a.final else (360, 640, 16)), n)
import bpy
sc = bpy.context.scene
if a.still: sc.frame_start = sc.frame_end = int(n * 0.6); sc.render.filepath = os.path.join(a.out, a.set + "_still.png"); bpy.ops.render.render(write_still=True); print("device", dev, "still"); sys.exit()
if not a.final: sc.frame_step = 2
print("device", dev, flush=True); out = kit.render_sequence(a.out, a.set + ("_final" if a.final else "_draft"), fps=24 if a.final else 12); print("wrote", out)
