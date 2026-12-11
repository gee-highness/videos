"""Picks the project a Blender run is for, so stills.py and animate.py work for any video.
   blender -b --factory-startup --python essay/blender/stills.py -- [--project es06] draft|final [shot ids...]
A project keeps its scenes in projects/<id>/blender/stills/ with:
   shots.py   SHOTS = {"01": build_function, ...}  (keys are the engine's picture names: 01, 01a, 01b ...)
              optional: engine_name(shot) -> picture file name (es02 renames 03b to 03a); reset() -> clear module state between pictures
   motion.py  CAMERA = {"01": dict(push=0.1)}, ACTION = {"01": f(t, u)}   (see projects/es02/blender/stills/motion.py)
Shared building blocks (materials, boxes, lathe, sky, cameras) are in essay/blender/helpers.py. Default project: es02."""
import os, sys, types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


def load(argv):
    """Returns (project namespace, remaining arguments). Imports kit as essay_kit, as the scene code expects."""
    args = argv[argv.index("--") + 1:] if "--" in argv else []
    project = "es02"
    if "--project" in args:
        i = args.index("--project"); project = args[i + 1]; del args[i:i + 2]
    proj = os.path.join(ROOT, "projects", project)
    if not os.path.isdir(proj): proj = os.path.join(ROOT, "projects", "test", project)   # old projects live in projects/test
    stills = os.path.join(proj, "blender", "stills")
    if not os.path.isdir(stills):
        raise SystemExit("no scenes for project %s: expected %s" % (project, stills))
    sys.path[:0] = [HERE, stills]
    import kit; sys.modules["essay_kit"] = kit
    import helpers, shots
    motion = None
    try:
        import motion
    except ImportError:
        pass
    ns = types.SimpleNamespace(
        id=project, path=proj, kit=kit, helpers=helpers, SHOTS=shots.SHOTS,
        engine_name=getattr(shots, "engine_name", lambda s: s),
        reset=getattr(shots, "reset", lambda: None),
        CAMERA=getattr(motion, "CAMERA", {}), ACTION=getattr(motion, "ACTION", {}))
    # long videos (front matter `format: long`) are 16:9; shorts are 9:16. ASPECT=16:9 forces landscape for a test.
    head = open(os.path.join(proj, "script.md"), encoding="utf-8").read(2000) if os.path.exists(os.path.join(proj, "script.md")) else ""
    ns.landscape = os.environ.get("ASPECT") == "16:9" or any(l.strip() == "format: long" for l in head.splitlines())
    return ns, args
