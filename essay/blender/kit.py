"""Shared Blender kit for every video: physically based materials, real lighting, a cinema camera (lens, f-stop, focus, eased dolly,
handheld sway), volumetric haze, motion blur and a graded encode. Sets live in sets/*.py; each exposes build(S) and CAMERA/ANIM data.
Run:  python essay/blender/render.py <set> --draft|--final [--frames A-B]     (needs the bpy module, see README.md)"""
import bpy, math, random, os, subprocess
from mathutils import Vector

FPS = 24
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def ease(t): return t * t * (3 - 2 * t)                       # smoothstep: every camera move starts and stops softly
def lerp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))

# ---------- materials: never a flat colour; every surface has grain, bump and roughness variation ----------
def _mat(): m = bpy.data.materials.new("m"); m.use_nodes = True; return m, m.node_tree.nodes, m.node_tree.links
def _mix(nd, ln, a, b, blend="MULTIPLY", fac=1.0):
    n = nd.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = blend; n.inputs[0].default_value = fac
    if isinstance(a, tuple): n.inputs[6].default_value = (*a[:3], 1)
    else: ln.new(a, n.inputs[6])
    if isinstance(b, tuple): n.inputs[7].default_value = (*b[:3], 1)
    else: ln.new(b, n.inputs[7])
    return n.outputs[2]
def _noise(nd, ln, scale, detail=8, rough=0.55):
    tc = nd.new("ShaderNodeTexCoord"); n = nd.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
    ln.new(tc.outputs["Object"], n.inputs["Vector"]); return n.outputs["Fac"], tc
def _remap(nd, ln, fac, lo, hi):
    r = nd.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = lo; r.inputs["To Max"].default_value = hi; ln.new(fac, r.inputs["Value"]); return r.outputs["Result"]
def pbr(color, rough=0.55, metal=0.0, scale=6.0, tint=0.18, bump=0.15, emit=0.0, emit_color=None):
    m, nd, ln = _mat(); b = nd["Principled BSDF"]; n, _ = _noise(nd, ln, scale)
    g = _remap(nd, ln, n, 1 - tint, 1.0)
    gc = nd.new("ShaderNodeCombineColor"); [ln.new(g, gc.inputs[i]) for i in range(3)]
    ln.new(_mix(nd, ln, tuple(color), gc.outputs[0], "MULTIPLY"), b.inputs["Base Color"])
    ln.new(_remap(nd, ln, n, rough * 0.7, min(1, rough * 1.25)), b.inputs["Roughness"]); b.inputs["Metallic"].default_value = metal
    bp = nd.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.02; n2, _ = _noise(nd, ln, scale * 8, 6); ln.new(n2, bp.inputs["Height"]); ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    if emit: b.inputs["Emission Color"].default_value = (*(emit_color or color)[:3], 1); b.inputs["Emission Strength"].default_value = emit
    return m
def brick(color=(0.33, 0.14, 0.09), mortar=(0.45, 0.43, 0.4), scale=3.0):
    m, nd, ln = _mat(); b = nd["Principled BSDF"]; tc = nd.new("ShaderNodeTexCoord"); br = nd.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = scale; br.inputs["Mortar Size"].default_value = 0.018; br.inputs["Brick Width"].default_value = 0.5; br.inputs["Row Height"].default_value = 0.2
    br.inputs["Color1"].default_value = (*color, 1); br.inputs["Color2"].default_value = (color[0] * 0.7, color[1] * 0.7, color[2] * 0.7, 1); br.inputs["Mortar"].default_value = (*mortar, 1); br.inputs["Bias"].default_value = 0.0
    mp = nd.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (math.pi / 2, 0, 0); ln.new(tc.outputs["Object"], mp.inputs["Vector"]); ln.new(mp.outputs["Vector"], br.inputs["Vector"]); ln.new(br.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.85
    bp = nd.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.9; bp.inputs["Distance"].default_value = 0.03; ln.new(br.outputs["Fac"], bp.inputs["Height"]); ln.new(bp.outputs["Normal"], b.inputs["Normal"]); return m
def wood(color=(0.28, 0.15, 0.07), scale=3.0):
    m, nd, ln = _mat(); b = nd["Principled BSDF"]; tc = nd.new("ShaderNodeTexCoord"); w = nd.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = scale; w.inputs["Distortion"].default_value = 6.0; w.inputs["Detail"].default_value = 3
    ln.new(tc.outputs["Object"], w.inputs["Vector"]); g = _remap(nd, ln, w.outputs["Fac"], 0.55, 1.0); gc = nd.new("ShaderNodeCombineColor"); [ln.new(g, gc.inputs[i]) for i in range(3)]
    ln.new(_mix(nd, ln, tuple(color), gc.outputs[0], "MULTIPLY"), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.42
    bp = nd.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3; ln.new(w.outputs["Fac"], bp.inputs["Height"]); ln.new(bp.outputs["Normal"], b.inputs["Normal"]); return m
def metal(color=(0.6, 0.62, 0.65), rough=0.3): return pbr(color, rough, 1.0, scale=14, tint=0.25, bump=0.08)
def glass(color=(0.9, 0.95, 1.0), rough=0.02):
    m, nd, ln = _mat(); b = nd["Principled BSDF"]; b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.45; return m
def glow(color, strength=10.0):
    m, nd, ln = _mat(); b = nd["Principled BSDF"]; b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Emission Color"].default_value = (*color, 1); b.inputs["Emission Strength"].default_value = strength; return m

# ---------- geometry (everything beveled: real edges catch light) ----------
def _fin(o, m, smooth=True):
    o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o
def box(loc, s, m, rot=(0, 0, 0), bevel=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = s; bpy.ops.object.transform_apply(scale=True)
    if bevel: md = o.modifiers.new("b", "BEVEL"); md.width = min(bevel, min(s) * 0.45); md.segments = 3; md.harden_normals = False
    return _fin(o, m, False)
def cyl(loc, r, d, m, rot=(0, 0, 0), v=48): bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=loc, rotation=rot); return _fin(bpy.context.object, m)
def sph(loc, r, m, s=(1, 1, 1)): bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r, location=loc); o = bpy.context.object; o.scale = s; return _fin(o, m)
def cone(loc, r1, r2, d, m, rot=(0, 0, 0), v=32): bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=r2, depth=d, location=loc, rotation=rot); return _fin(bpy.context.object, m)
def torus(loc, R, r, m, rot=(0, 0, 0)): bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot); return _fin(bpy.context.object, m)
def plane(loc, s, m, rot=(0, 0, 0)): bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = (s[0], s[1], 1); return _fin(o, m, False)
def mesh(verts, faces, m, name="x"):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.data.materials.append(m)
    for p in me.polygons: p.use_smooth = False
    return o
def gable(x, y, w, d, z, h, m, overhang=0.35):                     # a real pitched roof: two sloped planes plus gable ends
    a, b = w / 2 + overhang, d / 2 + overhang
    v = [(x - a, y - b, z), (x + a, y - b, z), (x + a, y + b, z), (x - a, y + b, z), (x, y - b, z + h), (x, y + b, z + h)]
    return mesh(v, [(0, 1, 4), (2, 3, 5), (1, 2, 5, 4), (3, 0, 4, 5), (0, 3, 2, 1)], m, "roof")

# ---------- light, sky, haze ----------
def aim(o, target): o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()
def area(loc, target, energy, color=(1, 1, 1), size=3.0):
    l = bpy.data.lights.new("a", "AREA"); l.energy = energy; l.color = color; l.size = size; o = bpy.data.objects.new("a", l); bpy.context.collection.objects.link(o); o.location = loc; aim(o, target); return o
def point(loc, energy, color=(1, 1, 1), r=0.12): l = bpy.data.lights.new("p", "POINT"); l.energy = energy; l.color = color; l.shadow_soft_size = r; o = bpy.data.objects.new("p", l); bpy.context.collection.objects.link(o); o.location = loc; return o
def spot(loc, target, energy, color=(1, 1, 1), angle=55, blend=0.6):
    l = bpy.data.lights.new("s", "SPOT"); l.energy = energy; l.color = color; l.spot_size = math.radians(angle); l.spot_blend = blend; o = bpy.data.objects.new("s", l); bpy.context.collection.objects.link(o); o.location = loc; aim(o, target); return o
def sky(sun_elevation_deg=-2.0, sun_rotation_deg=200, strength=1.0, dust=1.5):    # a physical sky: a true dusk gradient, not a flat colour
    w = bpy.data.worlds.new("w"); w.use_nodes = True; bpy.context.scene.world = w; nd, ln = w.node_tree.nodes, w.node_tree.links; s = nd.new("ShaderNodeTexSky")
    s.sky_type = "MULTIPLE_SCATTERING"; s.sun_elevation = math.radians(sun_elevation_deg); s.sun_rotation = math.radians(sun_rotation_deg); s.sun_intensity = 1.0
    bg = nd["Background"]; bg.inputs["Strength"].default_value = strength; ln.new(s.outputs["Color"], bg.inputs["Color"])
def flat_world(color, strength=1.0): w = bpy.data.worlds.new("w"); w.use_nodes = True; bpy.context.scene.world = w; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*color, 1); bg.inputs[1].default_value = strength
def haze(center, size, density=0.012, color=(0.8, 0.85, 1.0), aniso=0.45):  # volumetric fog: light shafts and depth
    bpy.ops.mesh.primitive_cube_add(size=1, location=center); o = bpy.context.object; o.scale = size; m = bpy.data.materials.new("fog"); m.use_nodes = True; nd, ln = m.node_tree.nodes, m.node_tree.links
    for n in list(nd): nd.remove(n)
    v = nd.new("ShaderNodeVolumePrincipled"); v.inputs["Density"].default_value = density; v.inputs["Color"].default_value = (*color, 1); v.inputs["Anisotropy"].default_value = aniso; out = nd.new("ShaderNodeOutputMaterial"); ln.new(v.outputs["Volume"], out.inputs["Volume"])
    o.data.materials.append(m); o.display_type = "WIRE"; return o

# ---------- the camera: real lens, aperture, focus pull, eased moves, handheld sway ----------
class Cam:
    def __init__(self, lens=35, fstop=2.4): self.d = bpy.data.cameras.new("c"); self.d.lens = lens; self.d.sensor_fit = "VERTICAL"; self.d.dof.use_dof = True; self.d.dof.aperture_fstop = fstop
    def shoot(self, keys, frames, sway=0.0, focus_key=None):
        """keys: [(t0..1, cam_loc, look_at, focus_distance_or_None)], interpolated with smoothstep; sway = handheld amplitude in metres."""
        o = bpy.data.objects.new("c", self.d); bpy.context.collection.objects.link(o); t = bpy.data.objects.new("t", None); bpy.context.collection.objects.link(t)
        c = o.constraints.new("TRACK_TO"); c.target = t; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"; self.d.dof.focus_object = t; bpy.context.scene.camera = o
        rnd = random.Random(11); ph = [rnd.uniform(0, 6.28) for _ in range(6)]
        for f in range(frames + 1):
            u = ease(f / max(1, frames)); seg = min(len(keys) - 2, int(u * (len(keys) - 1))); lu = u * (len(keys) - 1) - seg; a, b = keys[seg], keys[seg + 1]; e = ease(lu)
            sw = lambda k: sway * (math.sin(f * 0.11 + ph[k]) * 0.6 + math.sin(f * 0.27 + ph[k + 3]) * 0.4)
            o.location = Vector(lerp(a[0], b[0], e)) + Vector((sw(0), sw(1), sw(2) * 0.6)); t.location = Vector(lerp(a[1], b[1], e)) + Vector((sw(1) * 0.4, sw(2) * 0.4, sw(0) * 0.3))
            o.keyframe_insert("location", frame=f + 1); t.keyframe_insert("location", frame=f + 1)
        return o, t
def keyframe(obj, frame, **props):
    for k, v in props.items(): setattr(obj, k, v); obj.keyframe_insert(k, frame=frame)

# ---------- render and encode ----------
def configure_eevee(w, h, samples, frames):
    """Eevee (real-time) profile for the laptop (MX330, 2 GB VRAM): ray-traced reflections, fast GI, virtual shadows, volumetrics, DOF, motion blur.
    Every setting is guarded: names differ slightly between Blender versions. Engine id is BLENDER_EEVEE (5.x) or BLENDER_EEVEE_NEXT (4.2-4.5)."""
    sc = bpy.context.scene; eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items if "EEVEE" in e.identifier]; sc.render.engine = eng[0] if eng else "BLENDER_EEVEE"
    ev = sc.eevee
    def S(**kw):
        for key, v in kw.items():
            try: setattr(ev, key, v)
            except Exception: pass
    S(taa_render_samples=samples, use_raytracing=True, ray_tracing_method="SCREEN", use_shadows=True, shadow_ray_count=3, shadow_step_count=12, use_fast_gi=True, fast_gi_method="GLOBAL_ILLUMINATION",
      fast_gi_ray_count=4, fast_gi_step_count=16, gi_diffuse_bounces=4, volumetric_samples=96, volumetric_tile_size="2", use_volumetric_shadows=True, volumetric_shadow_samples=24, bokeh_max_size=100.0, motion_blur_steps=6, use_taa_reprojection=False)
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, frames + 1
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5; sc.render.filter_size = 1.0; sc.view_settings.view_transform = "AgX"; sc.render.use_overwrite = False
    for look in ("AgX - Medium High Contrast", "AgX - Punchy", "Medium High Contrast"):
        try: sc.view_settings.look = look; break
        except Exception: pass
    return "EEVEE"
def configure(w, h, samples, frames, motion_blur=True, device="cpu", engine="cycles"):
    if engine == "eevee": return configure_eevee(w, h, samples, frames)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8
    try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, frames + 1
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02; sc.cycles.sample_clamp_indirect = 10.0; sc.cycles.texture_limit_render = "2048"; sc.render.use_persistent_data = True; sc.render.use_overwrite = False   # laptop profile: 2 GB VRAM, resumable
    sc.render.use_motion_blur = motion_blur; sc.render.motion_blur_shutter = 0.5; sc.view_settings.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "AgX - Punchy", "Medium High Contrast"):
        try: sc.view_settings.look = look; break
        except Exception: pass
    if device == "cpu": sc.cycles.device = "CPU"; return "CPU"
    try:
        dev = bpy.context.preferences.addons["cycles"].preferences; dev.refresh_devices()
        for t in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
            try:
                dev.compute_device_type = t; dev.refresh_devices()
                if any(d.type != "CPU" for d in dev.devices): [setattr(d, "use", True) for d in dev.devices]; sc.cycles.device = "GPU"; return t
            except Exception: continue
    except Exception: pass
    sc.cycles.device = "CPU"; return "CPU"
GRADE = ("split[a][b];[b]gblur=sigma=26:steps=2,eq=brightness=-0.06[bl];[a][bl]blend=all_mode=screen:all_opacity=0.30,"
         "eq=contrast=1.07:saturation=0.82,vignette=PI/5,noise=alls=6:allf=t,format=yuv420p")
def sc_res_low(): return bpy.context.scene.render.resolution_x < 1080
def render_sequence(outdir, name, fps=FPS, grade=GRADE, interp=False):
    if sc_res_low(): grade = "scale=1080:1920:flags=lanczos,unsharp=5:5:0.6," + grade
    if interp: grade = "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1," + grade   # class B: rendered at 12 fps, motion-interpolated to 24
    sc = bpy.context.scene; fr = os.path.join(outdir, name + "_frames"); os.makedirs(fr, exist_ok=True); sc.render.image_settings.file_format = "PNG"; sc.render.filepath = os.path.join(fr, "f_")
    bpy.ops.render.render(animation=True)
    want = range(sc.frame_start, sc.frame_end + 1, sc.frame_step)
    if any(not os.path.exists(os.path.join(fr, "f_%04d.png" % f)) for f in want):   # GPU ran out of its 2 GB: finish on the CPU, keeping finished frames
        print("some frames missing: continuing on CPU", flush=True); sc.cycles.device = "CPU"; bpy.ops.render.render(animation=True)
    mp4 = os.path.join(outdir, name + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", os.path.join(fr, "f_%04d.png"), "-vf", grade, "-c:v", "libx264", "-crf", "16", "-preset", "medium", mp4], check=True); return mp4

# ---------- repo assets (built on the laptop via the Blender MCP, delivered to assets/blender/<name>/<name>.blend) ----------
ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "blender")
_LOADED = {}
def load_local(name, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """Instance a delivered asset (collection `name`) at loc/rot/scale; returns the instance empty. Call again for many copies (coins, houses)."""
    if name not in _LOADED:
        path = os.path.abspath(os.path.join(ASSET_DIR, name, name + ".blend"))
        with bpy.data.libraries.load(path, link=False) as (src, dst): dst.collections = [name]
        _LOADED[name] = dst.collections[0]
    e = bpy.data.objects.new(name + "_inst", None); e.instance_type = "COLLECTION"; e.instance_collection = _LOADED[name]
    e.location = loc; e.rotation_euler = rot; e.scale = (scale,) * 3; bpy.context.collection.objects.link(e); return e

# ---------- Poly Haven (CC0) loaders: fetch first with assets.py / fetch_es02_assets.py ----------
_PH = os.path.expanduser("~/.cache/videos-assets")
def hdri_world(id, res="2k", strength=1.0, rot_deg=0.0):
    """Image-based world lighting from a cached Poly Haven HDRI."""
    p = os.path.join(_PH, "hdri", f"{id}_{res}.hdr"); w = bpy.data.worlds.new("w"); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    t = nt.nodes.new("ShaderNodeTexEnvironment"); t.image = bpy.data.images.load(p); m = nt.nodes.new("ShaderNodeMapping"); m.inputs["Rotation"].default_value[2] = math.radians(rot_deg)
    c = nt.nodes.new("ShaderNodeTexCoord"); b = nt.nodes.new("ShaderNodeBackground"); b.inputs["Strength"].default_value = strength; o = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(c.outputs["Generated"], m.inputs["Vector"]); nt.links.new(m.outputs["Vector"], t.inputs["Vector"]); nt.links.new(t.outputs["Color"], b.inputs["Color"]); nt.links.new(b.outputs["Background"], o.inputs["Surface"]); bpy.context.scene.world = w; return w
def tex_mat(id, res="2k", scale=1.0, rough=None):
    """PBR material from a cached Poly Haven texture set (diffuse, normal, roughness, optional AO); scale = tiles per metre."""
    d = os.path.join(_PH, "tex", id, res); m, nd, ln = _mat(); bsdf = nd["Principled BSDF"]; co = nd.new("ShaderNodeTexCoord"); mp = nd.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3; ln.new(co.outputs["UV"], mp.inputs["Vector"])
    def img(name, cs="sRGB"):
        fs = [f for f in os.listdir(d) if f.startswith(name + ".")] if os.path.isdir(d) else []
        if not fs: return None
        t = nd.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(d, fs[0])); t.image.colorspace_settings.name = cs; ln.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    a = img("diff"); r = img("rough", "Non-Color"); n = img("nor", "Non-Color"); ao = img("ao", "Non-Color")
    if a:
        if ao: mx = nd.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0; ln.new(a.outputs["Color"], mx.inputs[6]); ln.new(ao.outputs["Color"], mx.inputs[7]); ln.new(mx.outputs[2], bsdf.inputs["Base Color"])
        else: ln.new(a.outputs["Color"], bsdf.inputs["Base Color"])
    if r: ln.new(r.outputs["Color"], bsdf.inputs["Roughness"])
    if n: nm = nd.new("ShaderNodeNormalMap"); ln.new(n.outputs["Color"], nm.inputs["Color"]); ln.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if rough is not None: bsdf.inputs["Roughness"].default_value = rough
    return m
def load_model(id, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, res="1k"):
    """Append a cached Poly Haven model (all objects), parent under one empty at loc/rot/scale; returns the empty."""
    p = os.path.join(_PH, "model", id, res, f"{id}_{res}.blend")
    with bpy.data.libraries.load(p, link=False) as (src, dst): dst.objects = list(src.objects)
    root = bpy.data.objects.new(id, None); bpy.context.collection.objects.link(root)
    for o in dst.objects:
        if o is not None and o.type in ("MESH", "CURVE", "LIGHT", "EMPTY") and o.type != "LIGHT":
            bpy.context.collection.objects.link(o)
            if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = rot; root.scale = (scale,) * 3; return root
