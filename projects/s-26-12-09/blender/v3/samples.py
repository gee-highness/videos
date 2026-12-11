"""Approval stills for the new es07 look: realistic phone, real app icons, the host's studio.
   blender -b --factory-startup --python projects/s-26-12-09/blender/v3/samples.py -- bed|apps|studio [half]
Writes projects/s-26-12-09/media/samples/<name>.png (not committed). The host file is private: HOST_VRM, else ../v_me/hosts/me/me.vrm."""
import math, os, queue, random, sys   # queue first: essay/blender/queue.py would shadow the standard module the glTF importer needs
import bpy, bmesh
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "essay", "blender"), os.path.join(ROOT, "essay", "blender", "lib")]
import kit, phone, host

args = sys.argv[sys.argv.index("--") + 1:]
NAME, HALF = args[0], "half" in args
CARDS = os.path.join(ROOT, "projects", "s-26-12-09", "media", "cards")
OUT = os.path.join(ROOT, "projects", "s-26-12-09", "media", "samples")
R90 = math.pi / 2


def link(o):
    bpy.context.scene.collection.objects.link(o); return o


def light(kind, loc, aim, energy, color=(1, 1, 1), size=1.0, angle=60):
    L = bpy.data.lights.new("l", kind); L.energy = energy; L.color = color
    if kind == "AREA": L.size = size
    elif kind == "SPOT": L.spot_size = math.radians(angle); L.spot_blend = 0.8; L.shadow_soft_size = size
    else: L.shadow_soft_size = size
    o = link(bpy.data.objects.new("l", L)); o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o


def camera(loc, look, lens, fstop, focus=None):
    c = bpy.data.cameras.new("c"); c.lens = lens; c.sensor_fit = "VERTICAL"; c.sensor_height = 36
    o = link(bpy.data.objects.new("c", c)); o.location = loc
    o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = (Vector(focus or look) - Vector(loc)).length
    bpy.context.scene.camera = o; return o


def cube_uv(o, per_metre):
    me = o.data
    uv = me.uv_layers.new() if not me.uv_layers else me.uv_layers[0]
    for p in me.polygons:
        n = p.normal; ax = max(range(3), key=lambda i: abs(n[i])); u, v = [i for i in range(3) if i != ax]
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (co[u] * per_metre, co[v] * per_metre)


def box(loc, s, m, rot=(0, 0, 0), bevel=0.01, per_metre=1.0, soft=0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    me = bpy.data.meshes.new("b"); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = link(bpy.data.objects.new("b", me)); o.location = loc; o.rotation_euler = rot
    cube_uv(o, per_metre)
    if bevel:
        md = o.modifiers.new("bv", "BEVEL"); md.width = bevel; md.segments = 4
        for p in me.polygons: p.use_smooth = True
    if soft:
        md = o.modifiers.new("sub", "SUBSURF"); md.levels = md.render_levels = soft
    return o


def cloth(loc, w, d, m, folds=0.05, seed=1, res=220, per_metre=2.2, dent=None):
    """A rumpled sheet: layered noise folds, with an optional soft hollow under something lying on it."""
    verts, faces, uvs = [], [], []
    for j in range(res + 1):
        for i in range(res + 1):
            x = (i / res - 0.5) * w; y = (j / res - 0.5) * d
            p = Vector((x * 3.1 + seed, y * 3.1, seed * 0.37))
            z = noise.noise(p) * folds + noise.noise(p * 2.7) * folds * 0.45 + abs(noise.noise(Vector((x * 5 + y * 3, y * 1.2, seed)))) * folds * 0.6 + noise.noise(p * 9) * folds * 0.07
            if dent:
                dx, dy, r, depth = dent
                k = max(0.0, 1 - math.hypot(x - dx, (y - dy) * 0.6) / r); k = k * k * (3 - 2 * k)
                z = z * (1 - k) - depth * k
            verts.append((x, y, z)); uvs.append((x * per_metre, y * per_metre))
    for j in range(res):
        for i in range(res):
            a = j * (res + 1) + i; faces.append((a, a + 1, a + res + 2, a + res + 1))
    me = bpy.data.meshes.new("cloth"); me.from_pydata(verts, [], faces); me.materials.append(m)
    uv = me.uv_layers.new()
    for p in me.polygons:
        p.use_smooth = True
        for li in p.loop_indices: uv.data[li].uv = uvs[me.loops[li].vertex_index]
    o = link(bpy.data.objects.new("cloth", me)); o.location = loc; return o


def tinted(tex, tint, scale=1.0, rough=None):
    """A Poly Haven surface multiplied by a colour."""
    m = kit.tex_mat(tex, "1k", scale, rough)
    nd, ln = m.node_tree.nodes, m.node_tree.links; b = nd["Principled BSDF"]
    src = b.inputs["Base Color"].links[0].from_socket
    mix = nd.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs[0].default_value = 1.0
    ln.new(src, mix.inputs[6]); mix.inputs[7].default_value = (*tint, 1); ln.new(mix.outputs[2], b.inputs["Base Color"])
    return m


def solid(color, rough=0.5, metal=0.0, emit=0.0, coat=0.0):
    m = bpy.data.materials.new("s"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if emit: b.inputs["Emission Color"].default_value = (*color, 1); b.inputs["Emission Strength"].default_value = emit
    return m


# ------------------------------------------------------------------ 1. the hook: a phone on the bed at night
def bed():
    kit.hdri_world("studio_small_08", "2k", 0.06, 120)
    duvet = tinted("cotton_jersey", (0.18, 0.25, 0.5), 1.0, 0.92)
    cloth((0, 0, 0), 1.8, 2.2, duvet, 0.085, 3, dent=(0.0, -0.02, 0.2, 0.004))
    for x, rz in ((-0.34, 0.12), (0.42, -0.08)):
        o = box((x, 0.72, 0.09), (0.62, 0.40, 0.15), tinted("cotton_jersey", (0.75, 0.76, 0.82), 2.0, 0.9), (0.05, 0, rz), bevel=0.06, per_metre=2, soft=2)
    box((0, 1.02, 0.25), (1.9, 0.08, 0.8), kit.tex_mat("wood_table_001", "1k", 1.0), bevel=0.012)
    phone.make("p", "home_banned.png", (0.0, -0.02, 0.022), (math.radians(2), math.radians(-1.5), math.radians(9)), scale=1.25, glow=1.25)
    light("AREA", (-1.0, 0.25, 0.42), (0, 0.15, 0), 17, (0.42, 0.55, 1.0), 0.35)
    light("AREA", (0.85, 0.45, 0.4), (0, 0.2, 0), 9, (1.0, 0.6, 0.3), 0.18)
    kit.load_model("ClassicNightstand_01", (0.78, 0.66, -0.42), (0, 0, 0), 1.0)
    kit.load_model("desk_lamp_arm_01", (0.74, 0.62, 0.16), (0, 0, math.radians(200)), 0.8)
    light("POINT", (0.62, 0.6, 0.45), (0.5, 0.4, 0), 5, (1.0, 0.62, 0.3), 0.05)
    light("AREA", (0.0, -0.05, 0.22), (0, -0.02, 0), 0.35, (0.55, 0.6, 1.0), 0.12)
    camera((0.06, -0.47, 0.34), (0.0, 0.10, 0.075), 47, 4.5, (0.0, -0.035, 0.025))


# ------------------------------------------------------------------ 2. which apps: the real icons as solid objects
def apps():
    kit.hdri_world("brown_photostudio_02", "2k", 0.22, 40)
    floor = tinted("wood_table_001", (0.35, 0.3, 0.3), 1.2, 0.22)
    box((0, 0.6, -0.03), (3, 3, 0.04), floor, bevel=0, per_metre=1)
    box((0, 1.25, 0.8), (3, 0.05, 1.8), tinted("blue_plaster_wall", (0.12, 0.14, 0.3), 1.0), bevel=0)
    rows = (("youtube", "tiktok"), ("snapchat", "instagram"), ("facebook", "x"), ("reddit", "twitch"))
    for r, pair in enumerate(rows):
        for c, app in enumerate(pair):
            x = (c - 0.5) * 0.125 + (0.004 if r % 2 else -0.004)
            z = 0.435 - r * 0.118
            phone.icon_tile(app, 0.096, (x, 0.0, z), (R90 + math.radians(-3), 0, math.radians((c - 0.5) * -14)), glow=0.95)
    light("AREA", (-0.7, -0.7, 0.8), (0, 0, 0.25), 11, (1.0, 0.9, 0.8), 0.7)
    light("AREA", (0.8, -0.2, 0.5), (0, 0, 0.25), 7, (0.45, 0.6, 1.0), 0.4)
    light("AREA", (0.2, 0.8, 0.7), (0, 0, 0.2), 14, (1.0, 0.45, 0.6), 0.5)
    bpy.context.scene["standard_view"] = True
    camera((0.08, -1.30, 0.25), (0.0, 0.0, 0.175), 70, 2.8, (0, -0.01, 0.3))


# ------------------------------------------------------------------ 3. the studio and the host
def flat_card(path, w, h, loc, tilt, pin=True, depth=0.0025):
    root = link(bpy.data.objects.new("card", None)); root.location = loc; root.rotation_euler = (0, tilt, 0)
    backing = box((0, 0.001, 0), (w, depth, h), solid((0.8, 0.78, 0.72), 0.8), bevel=0.0006); backing.parent = root
    m = phone.picture(os.path.join(CARDS, path), glow=0.0, rough=0.75)
    b = m.node_tree.nodes["Principled BSDF"]; tex = next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE")
    m.node_tree.links.new(tex.outputs["Color"], b.inputs["Base Color"]); m.node_tree.links.new(tex.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.06
    s = phone.sheet("face", w, h, 0.002, m, root, (0, -depth / 2 - 0.0002, 0)); s.rotation_euler = (R90, 0, 0)
    if pin:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.011, location=(0, 0, 0))
        p = bpy.context.object; p.parent = root; p.location = (0, -0.012, h / 2 - 0.012); p.data.materials.append(solid((0.6, 0.02, 0.03), 0.18, coat=1.0))
        for f in p.data.polygons: f.use_smooth = True
    return root


def string(a, b, m, sag=0.02, r=0.0028):
    cu = bpy.data.curves.new("str", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r
    sp = cu.splines.new("POLY"); n = 16; sp.points.add(n)
    for i in range(n + 1):
        t = i / n; p = Vector(a).lerp(Vector(b), t); p.z -= sag * 4 * t * (1 - t); sp.points[i].co = (*p, 1)
    cu.materials.append(m); return link(bpy.data.objects.new("str", cu))


def pose_host():
    path = os.environ.get("HOST_VRM") or os.path.join(ROOT, "..", "v_me", "hosts", "me", "me.vrm")
    h = host.Host(os.path.abspath(path))
    host.reshade(h, "cinema", {}, lift=0.05)
    h.arm.rotation_mode = "XYZ"
    h.arm.location = (0.43, -0.55, 0.0); h.arm.rotation_euler = (0, 0, math.pi - 0.28)
    def arm(side, low, fwd, bend, twist, wrist=0.1):
        sx = -1 if side == "L" else 1
        h.turn(h.bone(side + "_UpperArm"), ("Y", sx * low), ("X", fwd))
        h.turn(h.bone(side + "_LowerArm"), ("X", twist), ("Z", sx * bend))
        h.turn(h.bone(side + "_Hand"), ("Y", sx * wrist))
    arm("L", 1.27, 0.06, 0.18, 0.0)
    arm("R", 1.0, 0.15, 0.4, -0.2)
    bpy.context.view_layer.update()
    target = link(bpy.data.objects.new("reach", None)); target.location = (0.17, -0.28, 1.43)
    pole = link(bpy.data.objects.new("pole", None)); pole.location = (0.5, -0.9, 0.7)
    ik = h.bone("R_LowerArm").constraints.new("IK"); ik.target = target; ik.chain_count = 2
    h.turn(h.bone("C_Head"), ("X", -0.03), ("Z", 0.18)); h.turn(h.bone("C_Neck"), ("Z", 0.07))
    for side in ("L", "R"):
        for finger, curl in (("Middle", 0.9), ("Ring", 1.0), ("Little", 1.1), ("Index", 0.1 if side == "R" else 0.35)):
            for i in (1, 2, 3):
                try: h.turn(h.bone(f"{side}_{finger}{i}"), ("Y", (1 if side == "R" else -1) * curl * (0.8 if side == "R" else 0.35)))
                except KeyError: pass
    h.set_face({"fun": 0.35, "a": 0.18}, 1)
    return h


def prop(id, *a):
    try: return kit.load_model(id, *a)
    except OSError: print("MISSING model", id)


def studio():
    kit.hdri_world("brown_photostudio_02", "2k", 0.18, 200)
    r = random.Random(5)
    box((0, 0.22, 1.5), (5.0, 0.1, 3.4), tinted("blue_plaster_wall", (0.16, 0.24, 0.34), 1.0), bevel=0, per_metre=0.8)
    box((0, -1.6, -0.03), (5.0, 3.8, 0.06), kit.tex_mat("wood_floor", "1k", 1.0), bevel=0, per_metre=0.7)
    # the pin board: linen in an oak frame
    wood = kit.tex_mat("wood_table_001", "1k", 1.0)
    BX = -0.18
    box((BX, 0.15, 1.52), (1.12, 0.04, 1.62), tinted("hessian_230", (0.72, 0.55, 0.36), 1.0, 0.95), bevel=0.004, per_metre=3)
    for size, l in (((1.22, 0.07, 0.06), (BX, 0.13, 2.36)), ((1.22, 0.07, 0.06), (BX, 0.13, 0.68)), ((0.06, 0.07, 1.74), (BX - 0.59, 0.13, 1.52)), ((0.06, 0.07, 1.74), (BX + 0.59, 0.13, 1.52))):
        box(l, size, wood, bevel=0.01)
    flat_card("headline.png", 0.88, 0.38, (BX, 0.115, 2.07), math.radians(-1.5))
    for i, app in enumerate(("youtube", "tiktok", "snapchat", "instagram", "facebook", "x")):
        col, row = i % 3, i // 3
        flat_card(f"app_{app}.png", 0.255, 0.30, (BX - 0.30 + col * 0.30, 0.112 - 0.002 * i, 1.67 - row * 0.33), math.radians(r.uniform(-4, 4)))
    flat_card("date.png", 0.34, 0.225, (BX - 0.355, 0.11, 0.97), math.radians(3))
    flat_card("fine.png", 0.34, 0.225, (BX + 0.01, 0.108, 0.95), math.radians(-3))
    flat_card("ages.png", 0.31, 0.17, (BX + 0.325, 0.106, 1.02), math.radians(4))
    # work desk in front with a laptop, lamp, notes and a plant; shelves and lamp to the side
    desk_top = kit.tex_mat("wood_table_001", "1k", 1.0)
    box((-0.62, -0.62, 0.72), (0.82, 0.46, 0.045), desk_top, bevel=0.01)
    for x in (-0.98, -0.26):
        for y in (-0.80, -0.44): box((x, y, 0.35), (0.05, 0.05, 0.70), solid((0.02, 0.02, 0.022), 0.35, 0.9), bevel=0.006)
    kit.load_model("desk_lamp_arm_01", (-0.86, -0.50, 0.743), (0, 0, math.radians(-30)), 0.7)
    phone.make("deskphone", "home_banned.png", (-0.36, -0.76, 0.752), (0, 0, math.radians(-18)), scale=1.0, glow=0.9)
    prop("office_notepads", (-0.60, -0.62, 0.743), (0, 0, math.radians(8)), 0.8)
    kit.load_model("potted_plant_02", (0.78, -0.12, 0.0), (0, 0, 0.6), 1.5)
    kit.load_model("wooden_display_shelves_01", (1.05, 0.02, 0.0), (0, 0, 0), 1.0)
    # ON AIR box above the board
    box((-0.45, 0.12, 2.54), (0.46, 0.09, 0.17), solid((0.012, 0.012, 0.016), 0.35), bevel=0.015)
    cu = bpy.data.curves.new("t", "FONT"); cu.body = "ON AIR"; cu.size = 0.11; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.font = bpy.data.fonts.load(os.path.join(ROOT, "essay", "fonts", "Anton-Regular.ttf")); cu.materials.append(solid((1.0, 0.04, 0.02), 0.5, emit=1.8))
    t = link(bpy.data.objects.new("onair", cu)); t.location = (-0.45, 0.07, 2.54); t.rotation_euler = (R90, 0, 0)
    pose_host()
    light("AREA", (-1.4, -2.0, 2.6), (0, 0, 1.3), 42, (1.0, 0.88, 0.74), 0.9)
    light("AREA", (1.8, -1.8, 1.5), (0.2, -0.3, 1.3), 13, (0.7, 0.82, 1.0), 1.6)
    light("AREA", (1.15, -0.05, 2.5), (0.45, -0.5, 1.45), 22, (1.0, 0.6, 0.28), 0.35)
    light("AREA", (0.1, -2.2, 1.75), (0.45, -0.5, 1.5), 7, (1.0, 0.95, 0.92), 0.8)
    light("SPOT", (-0.2, -0.7, 2.9), (-0.25, 0.15, 1.7), 30, (1.0, 0.86, 0.66), 0.1, 70)
    camera((0.05, -4.55, 1.50), (0.0, -0.1, 1.33), 59, 2.4, (0.4, -0.5, 1.55))


bpy.ops.wm.read_factory_settings(use_empty=True)
def library():
    kit.hdri_world("studio_small_08", "2k", 0.9, 30)
    base = os.path.expanduser("~/.cache/videos-assets/model")
    ids = [i for i in sorted(os.listdir(base)) if os.path.exists(os.path.join(base, i, "1k", i + "_1k.blend"))]
    cols = 5; rows = math.ceil(len(ids) / cols); cell = 1.0
    for n, i in enumerate(ids):
        before = set(bpy.data.objects)
        kit.load_model(i)
        bpy.context.view_layer.update()
        new = [o for o in bpy.data.objects if o not in before]
        root = link(bpy.data.objects.new("hold", None))
        for o in new:   # every loose part moves with the model, not only the ones under its root
            if o.parent not in new: m = o.matrix_world.copy(); o.parent = root; o.matrix_world = m
        bpy.context.view_layer.update()
        pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" and not o.hide_render for c in o.bound_box]
        if not pts: continue
        lo = Vector(map(min, zip(*pts))); hi = Vector(map(max, zip(*pts)))
        k = 0.78 * cell / max((hi - lo).x, (hi - lo).z, (hi - lo).y, 1e-3)
        x = (n % cols - (cols - 1) / 2) * cell; z = -(n // cols) * cell * 1.12
        mid = (lo + hi) / 2
        root.scale = (k,) * 3; root.location = (x - mid.x * k, -mid.y * k, z - mid.z * k)
        cu = bpy.data.curves.new("t", "FONT"); cu.body = i.replace("_", " "); cu.size = 0.075; cu.align_x = "CENTER"; cu.materials.append(solid((0.02, 0.02, 0.03), 0.9))
        t = link(bpy.data.objects.new("n", cu)); t.location = (x, -0.4, z - 0.53); t.rotation_euler = (R90, 0, 0)
    midz = -(rows - 1) * 0.56
    box((0, 1.0, midz), (cols * 1.3, 0.05, rows * 1.4), solid((0.55, 0.56, 0.6), 0.9), bevel=0)
    light("AREA", (-3, -4, midz + 3), (0, 0, midz), 250, (1, 0.95, 0.9), 3)
    for o in bpy.context.scene.objects:
        if o.type == "LIGHT": o.data.use_shadow = False
    c = camera((0, -20, midz), (0, 0, midz), 100, 22)
    c.data.type = "ORTHO"; c.data.ortho_scale = max(rows * 1.12 + 0.1, (cols + 0.1) * 16 / 9)
    print("LIBRARY", len(ids), "models")


{"bed": bed, "apps": apps, "studio": studio, "library": library}[NAME]()
kit.configure_eevee(540 if HALF else 1080, 960 if HALF else 1920, 24 if HALF else 64, 1)
sc = bpy.context.scene
for key, value in (("volumetric_tile_size", "8"), ("shadow_ray_count", 2), ("shadow_step_count", 8), ("fast_gi_ray_count", 2)):   # 2 GB graphics card
    try: setattr(sc.eevee, key, value)
    except Exception: pass
sc.render.use_motion_blur = False; sc.frame_set(1)
if sc.get("standard_view"): sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
os.makedirs(OUT, exist_ok=True)
sc.render.image_settings.file_format = "PNG"; sc.render.filepath = os.path.join(OUT, NAME + ("-half" if HALF else "") + ".png")
sc.render.use_overwrite = True
bpy.ops.render.render(write_still=True)
print("SAMPLE ok", NAME)
