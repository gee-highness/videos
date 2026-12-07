"""Overnight render queue (system Python, no bpy). Reads a render manifest, renders every missing item through Blender, resumable.
   python essay/blender/queue.py projects/es02/production/render-manifest.json [--device gpu|cpu] [--only 04,07] [--res 1080]
Blender is found via $BLENDER, PATH, or C:\\Program Files\\Blender Foundation\\Blender *\\blender.exe. Outputs go to projects/<id>/media/<shot>.mp4 (A, B) or .png (C)."""
import json, os, sys, glob, shutil, subprocess, time, argparse
ap = argparse.ArgumentParser(); ap.add_argument("manifest"); ap.add_argument("--device", default="cpu"); ap.add_argument("--only", default=""); ap.add_argument("--res", default="1080"); ap.add_argument("--engine", default="eevee"); a = ap.parse_args()
def find():
    for c in [os.environ.get("BLENDER"), shutil.which("blender")] + sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"), reverse=True):
        if c and os.path.exists(c): return c
    sys.exit("Blender not found: set the BLENDER environment variable to blender.exe")
B = find(); here = os.path.dirname(os.path.abspath(__file__)); man = json.load(open(a.manifest)); proj = os.path.abspath(os.path.join(os.path.dirname(a.manifest), ".."))
media = os.path.join(proj, "media"); os.makedirs(media, exist_ok=True); only = set(filter(None, a.only.split(","))); log = open(os.path.join(proj, "production", "render-log.txt"), "a")
todo = [m for m in man["items"] if (not only or m["id"] in only)]; done = 0
for m in todo:
    out = os.path.join(media, m["id"] + (".png" if m["cls"] == "C" else ".mp4"))
    if os.path.exists(out): done += 1; continue
    if not os.path.exists(os.path.join(here, "sets", m["set"] + ".py")): print(f"skip {m['id']}: set module {m['set']}.py not built yet"); continue
    t = time.time(); cmd = [B, "-b", "-P", os.path.join(here, "render.py"), "--", m["set"], "--shot", m["id"], "--cls", m["cls"], "--final", "--device", a.device, "--engine", a.engine, "--res", a.res, "--out", media]
    print(" ".join(cmd), flush=True); r = subprocess.run(cmd); line = f"{time.strftime('%F %T')} {m['id']} {m['set']} cls={m['cls']} frames={m['frames']} rc={r.returncode} {time.time() - t:.0f}s"; print(line, flush=True); log.write(line + "\n"); log.flush()
print(f"{done} already rendered; log: {log.name}")
