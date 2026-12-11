"""Every picture of a project as a still, in one Blender session (no ffmpeg or Node needed).
   blender -b --factory-startup --python essay/blender/stills.py -- [--project es06] draft|final [ids...]     (default project: es02)
draft: 540x960 in projects/<id>/media/draft/<shot>.jpg
final: 1080x1920 graded stills written to the engine's names, projects/<id>/img/NN.jpg and NNa.jpg, NNb.jpg (cue pictures).
The scenes live in projects/<id>/blender/stills/ (see essay/blender/project.py)."""
import sys, os, time, traceback
import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import optimize
P, args = project.load(sys.argv)
PROJ, kit, helpers, SHOTS, engine_name = P.path, P.kit, P.helpers, P.SHOTS, P.engine_name
mode, only = args[0], set(args[1:])
final = mode == "final"
OUT = os.path.join(PROJ, "img") if final else os.path.join(PROJ, "media", "draft")
os.makedirs(OUT, exist_ok=True)


def grade(png, jpg, seed):
    """Bloom, vignette and grain."""
    im = bpy.data.images.load(png)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)[..., :3]
    bright = np.clip(a - 0.66, 0, None)
    small = bright[: h // 8 * 8, : w // 8 * 8].reshape(h // 8, 8, w // 8, 8, 3).mean((1, 3))
    for axis in (0, 1):
        for _ in range(3):
            small = sum(np.roll(small, s, axis) for s in range(-3, 4)) / 7
    glow = np.repeat(np.repeat(small, 8, 0), 8, 1)
    glow = np.pad(glow, ((0, h - glow.shape[0]), (0, w - glow.shape[1]), (0, 0)), mode="edge")
    a = 1 - (1 - a) * (1 - np.clip(glow * 1.0, 0, 1))
    y, x = np.mgrid[0:h, 0:w]
    r = np.hypot((x / w - 0.5) * 0.9, y / h - 0.5)
    a *= (1 - 0.3 * np.clip((r - 0.25) / 0.45, 0, 1) ** 2)[..., None]
    rng = np.random.default_rng(seed)
    a = np.clip(a + rng.normal(0, 0.008, (h, w, 1)), 0, 1)
    rgba = np.ones((h, w, 4), np.float32); rgba[..., :3] = a
    out = bpy.data.images.new("g", w, h, alpha=True)
    out.pixels.foreach_set(rgba.ravel())
    out.filepath_raw = jpg; out.file_format = "JPEG"
    out.save(quality=93)
    bpy.data.images.remove(im); bpy.data.images.remove(out)


failed = []
for n, (shot, build) in enumerate(SHOTS.items()):
    if only and shot not in only:
        continue
    t = time.time()
    try:
        kit.reset()
        P.reset()
        helpers.clear_cache()
        build()
        kit.configure_eevee(1080 if final else 540, 1920 if final else 960, 64 if final else 12, 1)
        sc = bpy.context.scene
        # 2 GB card at 1080x1920: coarse froxels and fewer shadow rays, or Blender dies with an access violation
        for key, value in (("volumetric_tile_size", "8"), ("volumetric_samples", 64), ("shadow_ray_count", 2), ("shadow_step_count", 8), ("fast_gi_ray_count", 2)):
            try: setattr(sc.eevee, key, value)
            except Exception: pass
        if sc.get("standard_view"): sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"   # brand colours stay true
        if not final:                                    # drafts: texture budget and level of detail make them 2-4x faster
            optimize.settings(sc); optimize.lod(sc); optimize.slim_textures()
        sc.render.use_motion_blur = False
        sc.frame_set(1)
        png = os.path.join(bpy.app.tempdir, shot + ".png")
        sc.render.image_settings.file_format = "PNG"
        sc.render.filepath = png
        sc.render.use_overwrite = True
        bpy.ops.render.render(write_still=True)
        grade(png, os.path.join(OUT, (engine_name(shot) if final else shot) + ".jpg"), n)
        print("STILL ok %s %.0fs" % (shot, time.time() - t), flush=True)
    except Exception:
        failed.append(shot)
        print("STILL FAILED", shot, flush=True)
        traceback.print_exc()
print("STILL done, failed:", failed or "none", flush=True)
