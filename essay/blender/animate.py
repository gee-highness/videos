"""Animate a project's pictures "on twos": 12.5 drawings a second, each held for two frames of the 25 fps video.
   blender -b --factory-startup --python essay/blender/animate.py -- [--project es06] check|draft|final [<id>...]     (no ids = every picture; default project es02)
check: builds each scene and plays every movement without rendering (no graphics card needed): finds broken scenes fast.
draft: 360x640, 8 samples, to check the timing and the movement.  final: 720x1280, 16 samples, upscaled to 1080x1920.
Writes projects/<id>/img/NN.mp4 (final) or media/draft/<id>.mp4. essay.cjs prefers the .mp4 over the still of the same name.
Finished drawings are kept, so a run that crashes continues where it stopped (use animate-all.ps1).
Lengths come from production/timing.json (node essay/essay.cjs render <id> --timing)."""
import sys, os, json, math, time, shutil, subprocess
import bpy
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import optimize
P, args = project.load(sys.argv)
PROJ, kit, helpers, SHOTS, engine_name, CAMERA, ACTION = P.path, P.kit, P.helpers, P.SHOTS, P.engine_name, P.CAMERA, P.ACTION

DRAWINGS = 12.5
PROFILE = {"check": (360, 640, 8), "draft": (360, 640, 6), "final": (720, 1280, 8)}       # 8 samples looks like 16 on a phone
if P.landscape:                                              # long videos: 16:9, drawn at 1280x720 and finished at 1920x1080
    PROFILE = {k: (h, w, s) for k, (w, h, s) in PROFILE.items()}
# bloom and vignette in RGB; no grain (it bloats the file)
GRADE = ("scale=" + ("1920:1080" if P.landscape else "1080:1920") + ":flags=lanczos,unsharp=5:5:0.5,format=gbrp,split[a][b];"
         "[b]lutrgb=r='max(val-170,0)':g='max(val-170,0)':b='max(val-170,0)',gblur=sigma=22[g];"
         "[a][g]blend=all_mode=screen,vignette=PI/6,format=yuv420p")

mode, ids = args[0], args[1:]
width, height, samples = PROFILE[mode]
timing_file = os.path.join(PROJ, "production", "timing.json")
timing = json.load(open(timing_file, encoding="utf-8")) if os.path.exists(timing_file) else {}


def ease(u):
    return u * u * (3 - 2 * u)


def camera_pose(move, u, k, t, start, target, forward, right, up, dist):
    """Where the camera is for one drawing. u = eased progress, k = linear progress, t = seconds.
    The names under "name" are the same as v_me's camera moves (docs/v_me/AI_SKILL.md). Returns (position, lens factor)."""
    pos = start + dist * u * (forward * move.get("push", 0) + right * move.get("side", 0) + up * move.get("rise", 0))
    lens = 1.0
    name = move.get("name")
    if name == "push-in":
        pos = pos.lerp(target, 0.22 * u)
    elif name == "pull-out":
        pos = pos.lerp(target, -0.30 * (1 - u))
    elif name == "crane-up":
        pos = pos + up * dist * 0.16 * (u - 0.35)
    elif name == "crane-down":
        pos = pos + up * dist * 0.16 * (0.65 - u)
    elif name in ("arc-left", "arc-right", "whip"):
        if name == "whip":
            degrees = (1 - k ** 0.35) * 35          # fast swing that lands on the framing
        else:
            degrees = (-9 + 18 * u) * (1 if name == "arc-left" else -1)
        pos = target + Matrix.Rotation(math.radians(degrees), 3, "Z") @ (pos - target)
    elif name == "dolly-zoom":
        pos = pos.lerp(target, 0.30 * u)             # move in while the lens widens: the subject keeps its size
        lens = 1 - 0.30 * u
    shake = move.get("shake", 0)
    if shake:                                        # handheld sway, the same on every run
        wobble = lambda p: math.sin(t * 2.3 + p) * 0.6 + math.sin(t * 5.1 + p * 3) * 0.4
        pos = pos + (right * wobble(1.0) + up * wobble(2.6)) * dist * 0.006 * shake
    return pos, lens


def animate(shot):
    t0 = time.time()
    name = engine_name(shot)
    seconds = timing.get(name, 4.0)
    count = max(2, math.ceil(seconds * DRAWINGS))
    out = os.path.join(PROJ, "img" if mode == "final" else os.path.join("media", "draft"))
    frames = os.path.join(PROJ, "media", "frames", mode, shot)
    os.makedirs(out, exist_ok=True)
    os.makedirs(frames, exist_ok=True)

    kit.reset(); P.reset(); helpers.clear_cache()
    SHOTS[shot]()
    kit.configure_eevee(width, height, samples, count)
    sc = bpy.context.scene
    # settings that keep a 2 GB card alive (see stills.py)
    for key, value in (("volumetric_tile_size", "8"), ("volumetric_samples", 48), ("shadow_ray_count", 1), ("shadow_step_count", 6), ("fast_gi_ray_count", 2)):
        try: setattr(sc.eevee, key, value)
        except Exception: pass
    if sc.get("standard_view"): sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"   # brand colours stay true
    sc.render.use_motion_blur = False        # drawings held for two frames stay crisp
    sc.render.use_overwrite = True
    sc.render.image_settings.file_format = "PNG"

    bpy.context.view_layer.update()
    cam = sc.camera
    start = cam.location.copy()
    q = cam.rotation_euler.to_quaternion()
    forward, right, up = q @ Vector((0, 0, -1)), q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
    dist = cam.data.dof.focus_distance if cam.data.dof.use_dof else 5.0
    target = start + forward * dist
    focal = cam.data.lens
    move = CAMERA.get(shot, {})
    action = ACTION.get(shot)

    if mode != "check":                      # game and VFX tricks: batching, level of detail, texture budget (lib/optimize.py)
        print("OPTIMIZE", optimize.prepare(sc, action, seconds), flush=True)

    previous_state = previous_file = None
    rendered = held = 0
    for i in range(count):
        t = i / DRAWINGS
        k = i / (count - 1)
        u = ease(k)
        cam.location, lens = camera_pose(move, u, k, t, start, target, forward, right, up, dist)
        cam.data.lens = focal * lens
        look = target - cam.location
        cam.rotation_euler = look.to_track_quat("-Z", "Y").to_euler()
        if cam.data.dof.use_dof:
            cam.data.dof.focus_distance = look.length
        value = action(t, u) if action else None
        state = (tuple(round(v, 4) for v in cam.location), round(cam.data.lens, 3), value)
        path = os.path.join(frames, "f_%04d.png" % i)
        if mode == "check":
            if state == previous_state: held += 1
            else: rendered += 1
        elif not os.path.exists(path):
            if state == previous_state:
                shutil.copyfile(previous_file, path); held += 1
            else:
                # render to a temporary name first: a crash must not leave half a drawing behind
                sc.render.filepath = path[:-4] + "_part.png"
                bpy.ops.render.render(write_still=True)
                os.replace(sc.render.filepath, path); rendered += 1
        previous_state, previous_file = state, path

    if mode == "check":
        print("ANIM check %s: %d drawings, %d to render, %d held" % (shot, count, rendered, held), flush=True)
        return rendered
    mp4 = os.path.join(out, (name if mode == "final" else shot) + ".mp4")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is not on PATH")
    subprocess.run([ffmpeg, "-v", "error", "-y", "-framerate", str(DRAWINGS), "-i", os.path.join(frames, "f_%04d.png"),
                    "-vf", GRADE, "-r", "25", "-c:v", "libx264", "-crf", "18", "-preset", "medium", mp4], check=True)
    took = time.time() - t0
    print("ANIM ok %s: %d drawings (%d rendered, %d held) in %.0f s, %.1f s each" % (shot, count, rendered, held, took, took / max(1, rendered)), flush=True)


totals = [animate(shot) for shot in (ids or SHOTS)]
if mode == "check":
    print("ANIM check total: %d drawings to render" % sum(totals), flush=True)
