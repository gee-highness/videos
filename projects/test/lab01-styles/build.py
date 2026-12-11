"""Five channel looks, one 12-second script. Each look is built, saved as its own .blend and rendered in Eevee on twos.
  blender -b --factory-startup --python projects/lab01-styles/build.py -- <style> save            (blend/<style>.blend)
  blender -b --factory-startup --python projects/lab01-styles/build.py -- <style> still 1.5 4.5    (media/stills/)
  blender -b --factory-startup --python projects/lab01-styles/build.py -- <style> anim             (media/frames/<style>/, resumable)
  blender -b --factory-startup --python projects/lab01-styles/build.py -- <style> host             (out/<style>-host.png, transparent)
Styles: comic cinema clay neon toy"""
import bpy, bmesh, math, json, os, sys, random, time, wave, array
from mathutils import Vector, Matrix, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vrm

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
FONT = os.path.join(REPO, "essay", "fonts", "Anton-Regular.ttf")
FPS = 12.5
W, H = 720, 1280
SET_X = {"money": 0.0, "house": 30.0, "ask": 60.0, "give": 90.0}
PI = math.pi

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["comic", "save"]
STYLE, MODE, ARGS = argv[0], argv[1], argv[2:]
MY_HOST = os.environ.get("HOST_VRM")          # a private character file; its renders go to <style>-me

# ------------------------------------------------------------------ looks (colours are linear RGB)
def rgb(h):
    h = h.lstrip("#")
    return tuple(((int(h[i:i + 2], 16) / 255) / 12.92 if int(h[i:i + 2], 16) <= 10 else (((int(h[i:i + 2], 16) / 255) + 0.055) / 1.055) ** 2.4) for i in (0, 2, 4))

LOOKS = {
    "comic": dict(sky=("#2a1b6b", "#ff3d81"), ground="#3b2a8c", gold="#ffd21f", gold2="#ff9e1b", wall="#ff5a4e", roof="#231a52", door="#12c2c9", window="#fff2a8",
                  trim="#fff8ee", leaf="#12c2c9", trunk="#5a2f6e", vault="#6c7cff", dark="#150f33", text="#fff8ee", accent="#ffd21f",
                  skin="#c98a5e", hair="#1d1238", top="#ffd21f", top2="#ff3d81", eye="#ffffff", pupil="#120a24", lip="#6b1030"),
    "clay": dict(sky=("#f3d9b8", "#9cc6d6"), ground="#8fb277", gold="#e9b13a", gold2="#cf8f2c", wall="#c9644a", roof="#4f5d7a", door="#2f7a72", window="#ffe7a3",
                 trim="#f2ead9", leaf="#5f9a55", trunk="#7a4f33", vault="#8793a0", dark="#2c2a2e", text="#f7f0e2", accent="#d1495b",
                 skin="#e3a684", hair="#cfd3d6", top="#3f6f8f", top2="#d1495b", eye="#fbf7f0", pupil="#231a16", lip="#8a3a36"),
    "cinema": dict(sky=("#1d2b52", "#f08a4b"), ground="#454b5c", gold="#d9a036", gold2="#b57a22", wall="#8e3f2c", roof="#262b33", door="#1f4a4a", window="#ffb64d",
                   trim="#cfc4b0", leaf="#2f4a2c", trunk="#3d2a1e", vault="#59626d", dark="#14131a", text="#fff1d6", accent="#e8602c",
                   skin="#8a5a3c", hair="#141014", top="#b8742a", top2="#333a4a", eye="#ffffff", pupil="#100c0a", lip="#5a2420"),
    "neon": dict(sky=("#02030a", "#101236"), ground="#05060d", gold="#ffb000", gold2="#ff6a00", wall="#0b0f24", roof="#12061f", door="#00e5ff", window="#ff2bd6",
                 trim="#00e5ff", leaf="#12ff9c", trunk="#0b1a22", vault="#101a35", dark="#030409", text="#eaffff", accent="#ff2bd6",
                 skin="#c9d3e6", hair="#00e5ff", top="#1a2140", top2="#ff2bd6", eye="#00f0ff", pupil="#001018", lip="#00f0ff"),
    "toy": dict(sky=("#bfe9ff", "#ffe3ef"), ground="#a8e6a1", gold="#ffcb3d", gold2="#ffab2e", wall="#ff8f7a", roof="#6c7bff", door="#2ec4b6", window="#fff6b7",
                trim="#ffffff", leaf="#46c67c", trunk="#b9805a", vault="#9fb1d9", dark="#3a3555", text="#ff3f7d", accent="#ff3f7d",
                skin="#f0782c", hair="#fff3e6", top="#2ec4b6", top2="#ff5d8f", eye="#ffffff", pupil="#231b2e", lip="#7a2741"),
}
P = {k: (tuple(rgb(c) for c in v) if isinstance(v, tuple) else rgb(v)) for k, v in LOOKS[STYLE].items()}
FLAT = 1.0

# ------------------------------------------------------------------ materials
_MC = {}
def _new(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links

def _out(nd):
    return next(n for n in nd if n.type == "OUTPUT_MATERIAL")

def flat(color, strength=1.0, cull=False):
    m, nd, ln = _new("flat"); nd.remove(nd["Principled BSDF"])
    e = nd.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*color, 1); e.inputs["Strength"].default_value = strength
    ln.new(e.outputs[0], _out(nd).inputs["Surface"])
    if cull:
        m.use_backface_culling = True
        for a in ("use_backface_culling_shadow", "use_backface_culling_lightprobe_volume"):
            try: setattr(m, a, True)
            except Exception: pass
    return m

def toon(color, dots=True):
    """Cel shading in two tones with screen-space Ben-Day dots in the shadow, the printed-comic look."""
    m, nd, ln = _new("toon"); nd.remove(nd["Principled BSDF"])
    d = nd.new("ShaderNodeBsdfDiffuse"); s = nd.new("ShaderNodeShaderToRGB"); bw = nd.new("ShaderNodeRGBToBW")
    ln.new(d.outputs[0], s.inputs[0]); ln.new(s.outputs[0], bw.inputs[0])
    def math_(op, a, b=None):
        n = nd.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: ln.new(v, n.inputs[i])
        return n.outputs[0]
    tc = nd.new("ShaderNodeTexCoord"); sep = nd.new("ShaderNodeSeparateXYZ"); ln.new(tc.outputs["Window"], sep.inputs[0])
    px, py = math_("MULTIPLY", sep.outputs[0], W / 9.0), math_("MULTIPLY", sep.outputs[1], H / 9.0)
    u, v = math_("MULTIPLY", math_("ADD", px, py), 0.707), math_("MULTIPLY", math_("SUBTRACT", py, px), 0.707)
    fu, fv = math_("SUBTRACT", math_("FRACT", u), 0.5), math_("SUBTRACT", math_("FRACT", v), 0.5)
    dist = math_("SQRT", math_("ADD", math_("MULTIPLY", fu, fu), math_("MULTIPLY", fv, fv)))
    shade = math_("LESS_THAN", bw.outputs[0], 0.30)       # 1 in shadow
    half = math_("MULTIPLY", math_("LESS_THAN", bw.outputs[0], 0.62), math_("SUBTRACT", 1.0, shade))
    dot = math_("MULTIPLY", math_("LESS_THAN", dist, 0.34 if dots else 0.0), half)
    k = math_("MINIMUM", math_("ADD", shade, dot), 1.0)
    mix = nd.new("ShaderNodeMix"); mix.data_type = "RGBA"
    ln.new(k, mix.inputs[0]); mix.inputs[6].default_value = (*color, 1)
    mix.inputs[7].default_value = (color[0] * 0.38, color[1] * 0.24, color[2] * 0.55 + 0.012, 1)   # shadows drift to violet
    e = nd.new("ShaderNodeEmission"); ln.new(mix.outputs[2], e.inputs["Color"]); ln.new(e.outputs[0], _out(nd).inputs["Surface"])
    return m

def surface(color, rough=0.5, metal=0.0, scale=7.0, tint=0.14, bump=0.1, dist=0.02, emit=0.0, coat=0.0):
    """Principled surface with colour mottling and a noise bump: never a dead flat colour."""
    m, nd, ln = _new("pbr"); b = nd["Principled BSDF"]
    tc = nd.new("ShaderNodeTexCoord"); n = nd.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 6
    ln.new(tc.outputs["Object"], n.inputs["Vector"])
    r = nd.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 0.3; r.inputs["From Max"].default_value = 0.7
    r.inputs["To Min"].default_value = 1 - tint; r.inputs["To Max"].default_value = 1 + tint * 0.5; ln.new(n.outputs["Fac"], r.inputs["Value"])
    vm = nd.new("ShaderNodeVectorMath"); vm.operation = "SCALE"; vm.inputs[0].default_value = color; ln.new(r.outputs["Result"], vm.inputs["Scale"])
    ln.new(vm.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.12
    n2 = nd.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = scale * 3.5; n2.inputs["Detail"].default_value = 4; ln.new(tc.outputs["Object"], n2.inputs["Vector"])
    bp = nd.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = dist
    ln.new(n2.outputs["Fac"], bp.inputs["Height"]); ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1); b.inputs["Emission Strength"].default_value = emit
    return m

def mat(role, glow=0.0):
    """The one place where a look decides what a surface is."""
    key = (role, glow)
    if key in _MC: return _MC[key]
    c = P[role]
    if STYLE == "comic":
        m = flat(c, 1.0) if glow else toon(c, dots=role not in ("eye", "pupil", "lip"))
    elif STYLE == "clay":
        m = surface(c, rough=0.62, scale=3.2, tint=0.12, bump=0.55, dist=0.035, emit=glow * 0.5)
    elif STYLE == "cinema":
        if glow: m = flat(c, 2.4 if role == "window" else 1.6)
        elif role in ("gold", "gold2"): m = surface(c, rough=0.24, metal=1.0, scale=18, tint=0.25, bump=0.12)
        elif role in ("wall", "roof"): m = surface(c, rough=0.82, scale=22, tint=0.35, bump=0.8, dist=0.03)
        elif role == "vault": m = surface(c, rough=0.36, metal=0.85, scale=30, tint=0.22, bump=0.1)
        else: m = surface(c, rough=0.62, scale=11, tint=0.22, bump=0.3)
    elif STYLE == "neon":
        if glow or role in ("eye", "lip"): m = flat(c, max(glow, 1.0) * 4.0)
        elif role == "trim": m = flat(c, 1.6)
        elif role in ("gold", "gold2"): m = surface(c, rough=0.25, metal=1.0, tint=0.2, bump=0.04, emit=0.35)
        else: m = surface(tuple(v * 2.2 + 0.012 for v in c), rough=0.3, metal=0.35, tint=0.25, bump=0.04, emit=0.12)
    else:  # toy: glossy vinyl
        m = surface(c, rough=0.32, scale=9.0, tint=0.05, bump=0.025, coat=0.6, emit=glow * 0.5)
    _MC[key] = m
    return m

INK = None
def ink_mat():
    global INK
    if INK is None:
        INK = flat(rgb("#0b0620"), 1.0, cull=True)
    return INK

# ------------------------------------------------------------------ geometry (rotation and size are baked in the mesh; objects only carry a location)
ALL = []
def _obj(name, bm, m, loc=(0, 0, 0), parent=None, smooth=True, bevel=0.0, outline=None, rot=None, role_flat=True):
    if rot: bmesh.ops.transform(bm, matrix=Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X"), verts=bm.verts)
    if FLAT != 1.0 and role_flat:
        for v in bm.verts: v.co.y *= FLAT
    if STYLE == "clay" and name != "ground":           # hand-made: no surface is perfectly true
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True) if len(bm.verts) < 60 else None
        bm.normal_update()
        for v in bm.verts:
            v.co += v.normal * noise.noise(v.co * 4.0 + Vector(loc)) * 0.022
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if parent: o.parent = parent
    me.materials.append(m)
    smooth = smooth and STYLE != "toy" or (STYLE == "toy" and name.startswith("host"))
    for p in me.polygons: p.use_smooth = smooth
    if smooth:
        try: me.set_sharp_from_angle(angle=math.radians(45))
        except Exception: pass
    if bevel:
        md = o.modifiers.new("bevel", "BEVEL"); md.width = bevel * (2.2 if STYLE == "clay" else 1.0); md.segments = 3 if STYLE != "toy" else 1; md.limit_method = "ANGLE"
    use_line = outline if outline is not None else STYLE == "comic"
    if use_line and name != "ground":
        me.materials.append(ink_mat())
        so = o.modifiers.new("ink", "SOLIDIFY"); so.thickness = 0.018
        so.offset = 1.0; so.use_flip_normals = True; so.material_offset = 1; so.use_rim = False; so.use_even_offset = True
    ALL.append(o)
    return o

def box(name, size, m, loc, **kw):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    kw.setdefault("bevel", 0.025); kw.setdefault("smooth", False)
    return _obj(name, bm, m, loc, **kw)

def cyl(name, r, h, m, loc, r2=None, seg=None, **kw):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg or (10 if STYLE == "toy" else 28), radius1=r, radius2=r if r2 is None else r2, depth=h)
    return _obj(name, bm, m, loc, **kw)

def ball(name, rx, ry, rz, m, loc, **kw):
    bm = bmesh.new()
    if STYLE == "toy" and not name.startswith("host"): bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    else: bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=18, radius=1.0)
    bmesh.ops.scale(bm, vec=(rx, ry, rz), verts=bm.verts)
    return _obj(name, bm, m, loc, **kw)

def torus(name, R, r, m, loc, arc=2 * PI, start=0.0, **kw):
    """A ring (or arc) in the X-Z plane, facing the viewer."""
    bm = bmesh.new(); nu = max(8, int(48 * arc / (2 * PI))); nv = 12; closed = arc >= 2 * PI - 1e-3
    rings = []
    for i in range(nu if closed else nu + 1):
        a = start + arc * i / nu
        rings.append([bm.verts.new(((R + r * math.cos(2 * PI * j / nv)) * math.cos(a), r * math.sin(2 * PI * j / nv), (R + r * math.cos(2 * PI * j / nv)) * math.sin(a))) for j in range(nv)])
    for i in range(nu):
        a, b = rings[i], rings[(i + 1) % len(rings)]
        for j in range(nv):
            bm.faces.new((a[j], a[(j + 1) % nv], b[(j + 1) % nv], b[j]))
    if not closed:
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm, m, loc, **kw)

def prism(name, pts, depth, m, loc, **kw):
    """Extrude an X-Z polygon toward +/-Y."""
    bm = bmesh.new()
    f = [bm.verts.new((x, -depth / 2, z)) for x, z in pts]
    b = [bm.verts.new((x, depth / 2, z)) for x, z in pts]
    bm.faces.new(f); bm.faces.new(b[::-1])
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((f[j], f[i], b[i], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kw.setdefault("smooth", False); kw.setdefault("bevel", 0.02)
    return _obj(name, bm, m, loc, **kw)

def capsule(name, a, b, r, m, r2=None, loc=(0, 0, 0), **kw):
    a, b = Vector(a), Vector(b); r2 = r if r2 is None else r2
    bm = bmesh.new(); d = b - a
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=20, radius1=r, radius2=r2, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ q)
    for c, rr in ((a, r), (b, r2)):
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=rr, matrix=Matrix.Translation(c))
    return _obj(name, bm, m, loc, **kw)

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o

def text3d(name, body, size, m, loc, extrude=0.08, parent=None, outline=None):
    face = _text(name, body, size, m, loc, extrude, parent, 0.0)
    if STYLE == "cinema" and name in ("bignum", "gave"):          # crisp headlines: lit fronts, dark sides
        face.data.materials[0] = flat(P["text"], 0.95)
        face.data.materials.append(flat(rgb("#3a2012"), 1.0))
        for p in face.data.polygons:
            if p.normal.y > -0.9: p.material_index = len(face.data.materials) - 1
    if (outline if outline is not None else STYLE in ("comic", "cinema", "toy", "clay")):
        back_ = _text(name + "_edge", body, size, flat(rgb("#0b0620")), (0, extrude * FLAT * 0.9 + 0.02, 0), extrude * 0.6, face, size * 0.018)
    return face

def _text(name, body, size, m, loc, extrude, parent, grow):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.space_character = 1.14; cu.space_word = 1.1
    cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.extrude = extrude; cu.offset = grow; cu.bevel_depth = 0.0 if grow else size * 0.012; cu.bevel_resolution = 2
    tmp = bpy.data.objects.new(name + "_c", cu); bpy.context.scene.collection.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    bm = bmesh.new(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bmesh.ops.transform(bm, matrix=Matrix.Rotation(PI / 2, 4, "X"), verts=bm.verts)
    return _obj(name, bm, m, loc, parent=parent, smooth=False, outline=False, role_flat=True)

# ------------------------------------------------------------------ the four pictures (each about 3 units tall, 4 wide, centred on its own x)
A = {}            # animated things
rnd = random.Random(7)

def coin(name, loc, r=0.3, h=0.09, role="gold"):
    return cyl(name, r, h, mat(role), loc, bevel=0.015)

def set_money(x):
    heights = [3, 6, 9, 13, 18]
    A["coins"] = []
    k = 0
    for i, n in enumerate(heights):
        cx, cy = x - 1.36 + i * 0.68, 0.2 - 0.12 * (i % 2)
        for j in range(n):
            o = coin(f"coin{i}_{j}", (cx + rnd.uniform(-.015, .015), cy, 0.05 + j * 0.094), role="gold" if (j + i) % 2 else "gold2")
            A["coins"].append((o, 0.06 + i * 0.17 + j * 0.045, o.location.z)); k += 1
    A["bignum"] = text3d("bignum", "$160 BILLION", 0.9, mat("text", glow=1.0 if STYLE in ("neon", "comic", "cinema") else 0.0), (x, 0.55, 2.9), extrude=0.09)
    for i, (dx, dz) in enumerate(((-1.7, 1.55), (1.75, 2.0), (-1.55, 3.15), (1.55, 3.2))):
        o = cyl(f"floatcoin{i}", 0.22, 0.06, mat("gold"), (x + dx, 0.95, dz), rot=(PI / 2, 0, 0), bevel=0.012)
        t = text3d(f"floatsign{i}", "$", 0.28, mat("dark"), (0, -0.045 * FLAT, 0), extrude=0.008, parent=o, outline=False)
        A.setdefault("float", []).append((o, o.location.copy(), i))

def house(x, y, s, name, wall="wall", lit=True):
    box(name + "_walls", (1.8 * s, 1.2 * s, 1.25 * s), mat(wall), (x, y, 0.625 * s))
    prism(name + "_roof", [(-1.08 * s, 0), (1.08 * s, 0), (0, 0.85 * s)], 1.36 * s, mat("roof"), (x, y, 1.25 * s))
    box(name + "_chim", (0.2 * s, 0.2 * s, 0.55 * s), mat("trim"), (x + 0.55 * s, y + 0.1, 1.85 * s))
    fy = y - 0.61 * s * FLAT - (0.03 if FLAT != 1 else 0)
    box(name + "_doorframe", (0.46 * s, 0.05, 0.76 * s), mat("trim"), (x, fy, 0.38 * s))
    box(name + "_door", (0.36 * s, 0.06, 0.68 * s), mat("door"), (x, fy - 0.03, 0.34 * s))
    ball(name + "_knob", 0.028 * s, 0.028 * s, 0.028 * s, mat("gold"), (x + 0.11 * s, fy - 0.08, 0.34 * s))
    for dx in (-0.55, 0.55):
        box(name + f"_wf{dx}", (0.42 * s, 0.05, 0.46 * s), mat("trim"), (x + dx * s, fy, 0.68 * s))
        box(name + f"_w{dx}", (0.32 * s, 0.06, 0.36 * s), mat("window", glow=1.2 if lit else 0), (x + dx * s, fy - 0.025, 0.68 * s))
        box(name + f"_wbar{dx}", (0.025 * s, 0.07, 0.36 * s), mat("trim"), (x + dx * s, fy - 0.035, 0.68 * s), outline=False)
        box(name + f"_sill{dx}", (0.48 * s, 0.12, 0.05 * s), mat("trim"), (x + dx * s, fy - 0.04, 0.43 * s))
    cyl(name + "_attic", 0.15 * s, 0.07, mat("window", glow=1.0 if lit else 0), (x, y - 0.69 * s * FLAT, 1.55 * s), rot=(PI / 2, 0, 0))

def tree(x, y, s, name):
    cyl(name + "_t", 0.07 * s, 0.7 * s, mat("trunk"), (x, y, 0.35 * s))
    for i, (dx, dz, r) in enumerate(((0, 1.05, 0.42), (-0.22, 0.82, 0.3), (0.24, 0.85, 0.28))):
        ball(name + f"_l{i}", r * s, r * s * 0.9, r * s, mat("leaf"), (x + dx * s, y - 0.02 * i, dz * s))

def set_house(x):
    house(x, 0.2, 1.12, "home")
    tree(x - 1.62, 0.55, 1.15, "treeL"); tree(x + 1.68, 0.8, 0.95, "treeR")
    for i in range(13):
        fx = x - 1.8 + i * 0.3
        if abs(fx - x) < 0.35: continue
        box(f"picket{i}", (0.09, 0.05, 0.36), mat("trim"), (fx, -0.75, 0.18), bevel=0.012)
    for i in range(4):
        box(f"path{i}", (0.42 - i * 0.02, 0.22, 0.03), mat("trim"), (x, -0.65 - i * 0.32, 0.015), role_flat=False, outline=False)
    A["year"] = text3d("year", "1958", 1.15, mat("accent", glow=1.0 if STYLE in ("neon", "cinema") else 0.0), (x, 0.35, 3.05), extrude=0.09)

def set_ask(x):
    box("safe", (2.5, 0.9, 2.3), mat("vault"), (x - 0.1, 0.55, 1.15), bevel=0.12)
    cyl("hole", 0.9, 0.06, mat("dark"), (x - 0.1, 0.07 if FLAT == 1 else 0.45, 1.15), rot=(PI / 2, 0, 0))
    torus("rim", 0.93, 0.07, mat("trim"), (x - 0.1, 0.05 if FLAT == 1 else 0.4, 1.15))
    for i in range(14):
        a = 2 * PI * i / 14
        ball(f"rivet{i}", 0.04, 0.04, 0.04, mat("gold2"), (x - 0.1 + 1.09 * math.cos(a), 0.09 if FLAT == 1 else 0.4, 1.15 + 1.09 * math.sin(a)), outline=False)
    hinge = empty("hinge", (x - 1.05, -0.02 if FLAT == 1 else 0.25, 1.15))
    cyl("door", 0.86, 0.2, mat("vault"), (0.86, 0, 0), rot=(PI / 2, 0, 0), parent=hinge, bevel=0.04)
    torus("wheel", 0.36, 0.045, mat("gold"), (0.86, -0.17 if FLAT == 1 else -0.06, 0), parent=hinge)
    for i in range(4):
        a = PI / 4 + i * PI / 2
        capsule(f"spoke{i}", (0.86, -0.17 if FLAT == 1 else -0.06, 0), (0.86 + 0.4 * math.cos(a), -0.17 if FLAT == 1 else -0.06, 0.4 * math.sin(a)), 0.035, mat("gold"), parent=hinge)
    A["hinge"] = hinge
    A["moth"] = []
    for i, sgn in enumerate((-1, 1)):
        w = prism(f"moth{i}", [(0, 0), (sgn * 0.17, 0.1), (sgn * 0.15, -0.08)], 0.015, mat("trim"), (x - 0.1, -0.2, 1.2), bevel=0)
        A["moth"].append((w, sgn))
        if i == 0: capsule("mothbody", (0, 0, 0.07), (0, 0, -0.06), 0.028, mat("dark"), parent=w, outline=False)
    A["q"] = text3d("qmark", "?", 1.35, mat("accent", glow=1.0 if STYLE == "neon" else 0.0), (x + 1.35, -0.3, 2.45), extrude=0.16)

def set_give(x):
    box("chest", (1.1, 0.7, 0.62), mat("trunk"), (x, 0.3, 0.31), bevel=0.06)
    box("band", (1.14, 0.72, 0.1), mat("gold2"), (x, 0.3, 0.5), bevel=0.02)
    box("lid", (1.1, 0.12, 0.62), mat("trunk"), (x, 0.74, 0.9), bevel=0.06)
    box("lock", (0.16, 0.08, 0.2), mat("gold"), (x, -0.07 if FLAT == 1 else 0.2, 0.42))
    for i, (dx, s) in enumerate(((-1.55, 0.42), (1.55, 0.46))):
        house(x + dx, 0.25, s, f"nb{i}", wall=("door", "accent")[i])
    house(x - 1.05, 1.3, 0.36, "nb2", wall="gold2"); house(x + 1.05, 1.3, 0.34, "nb3", wall="leaf")
    A["fly"] = []
    targets = [(-1.55, 0.85), (1.55, 0.95), (-1.05, 0.75), (1.05, 0.72), (-1.8, 2.0), (1.85, 2.15)]
    for i in range(30):
        tx, tz = targets[i % len(targets)]
        o = cyl(f"gift{i}", 0.14, 0.045, mat("gold" if i % 2 else "gold2"), (x, 0.1, 0.7), rot=(PI / 2, 0, 0), bevel=0.01)
        A["fly"].append((o, i * 0.085, x + tx + rnd.uniform(-.15, .15), tz + rnd.uniform(-.12, .12), 2.1 + rnd.uniform(-.35, .5)))
    A["gave"] = text3d("gave", "99% GIVEN AWAY", 0.7, mat("text", glow=1.0 if STYLE in ("neon", "comic", "cinema") else 0.0), (x, 0.4, 2.65), extrude=0.08)

def environment():
    """A street with real depth: paving, road, buildings, lamps, trees, hills and sky objects. Built once, instanced behind each picture."""
    before = set(bpy.context.scene.collection.objects)
    er = random.Random(21)
    glowing = STYLE in ("neon", "cinema", "comic")
    ground = surface(P["ground"], rough=0.08, metal=0.4, tint=0.1, bump=0.02) if STYLE == "neon" else mat("ground")
    box("ground", (90, 110, 0.3), ground, (0, 30, -0.2), bevel=0)
    for ix in range(-6, 7):                                      # paving with relief under the picture
        for iy in range(-12, 3):
            box(f"slab{ix}_{iy}", (0.6, 0.6, 0.05 + er.random() * 0.03),
                ground if STYLE == "neon" else mat("ground"), (ix * 0.64, iy * 0.64 + 0.1, -0.03), bevel=0.02, outline=False)
    for i in range(8):                                           # a crossing in front of the picture
        box(f"zebra{i}", (0.28, 1.0, 0.012), mat("trim"), (-2.1 + i * 0.6, -3.1, 0.06), bevel=0.004, outline=False)
    for side in (-1, 1):
        for k in range(3):
            cyl(f"bollard{side}{k}", 0.09, 0.5, mat("accent"), (side * 2.7, -2.4 - k * 1.3, 0.25), bevel=0.02)
            ball(f"bollcap{side}{k}", 0.1, 0.1, 0.07, mat("gold"), (side * 2.7, -2.4 - k * 1.3, 0.52))
    box("road", (3.4, 60, 0.04), mat("dark"), (0, 33, -0.03), bevel=0, outline=False)
    for i in range(26):
        box(f"dash{i}", (0.1, 0.9, 0.02), mat("trim", glow=0.6 if STYLE == "neon" else 0.0), (0, 4.2 + i * 2.1, 0.0), bevel=0, outline=False)
    walls = ["wall", "door", "gold2", "vault", "accent", "roof"]
    for side in (-1, 1):
        y = 2.4
        i = 0
        while y < 40:
            w, d, h = er.uniform(1.6, 2.4), er.uniform(1.7, 2.6), er.uniform(1.4, 3.2) + min(y, 30) * 0.06
            x = side * (3.7 + w / 2 + er.uniform(0, 0.6))
            role = walls[(i + (side > 0) * 3) % len(walls)]
            body = surface(tuple(c * 0.10 for c in P["door"]), 0.3, 0.5) if STYLE == "neon" else mat(role)
            box(f"bld{side}{i}", (w, d, h), body, (x, y + d / 2, h / 2), bevel=0.05)
            if i % 2:
                prism(f"roof{side}{i}", [(-w / 2 - 0.1, 0), (w / 2 + 0.1, 0), (0, 0.7)], d + 0.1, mat("roof"), (x, y + d / 2, h))
            else:
                box(f"cap{side}{i}", (w + 0.14, d + 0.14, 0.14), mat("trim"), (x, y + d / 2, h + 0.06))
                box(f"tank{side}{i}", (0.5, 0.5, 0.4), mat("trunk"), (x - side * 0.3, y + d / 2, h + 0.32))
            lit_col = ("window", "door", "accent")[i % 3] if STYLE == "neon" else "window"
            for row in range(int((h - 0.4) / 0.62)):
                z = 0.62 + row * 0.62
                for col in (-0.28, 0.28):
                    lit = er.random() < (0.6 if glowing else 0.25)
                    wm = mat(lit_col, glow=0.7) if lit else mat("dark")
                    # one window on the face towards the camera, one on the face towards the road
                    box(f"wf{side}{i}{row}{col}", (0.3, 0.07, 0.34), wm, (x + col * w, y - 0.02, z), bevel=0.012, outline=False)
                    box(f"ws{side}{i}{row}{col}", (0.07, 0.3, 0.34), wm, (x - side * (w / 2 + 0.02), y + d / 2 + col * d, z), bevel=0.012, outline=False)
                box(f"ledge{side}{i}{row}", (w + 0.08, d + 0.08, 0.05), mat("trim"), (x, y + d / 2, z - 0.25), bevel=0.01, outline=False)
            y += d + er.uniform(0.25, 0.7)
            i += 1
        for k in range(6):                                       # street lamps
            ly = 3.0 + k * 5.2
            cyl(f"pole{side}{k}", 0.05, 2.4, mat("dark"), (side * 2.15, ly, 1.2))
            capsule(f"larm{side}{k}", (0, 0, 0), (-side * 0.4, 0, 0.12), 0.035, mat("dark"), loc=(side * 2.15, ly, 2.38))
            ball(f"lamp{side}{k}", 0.13, 0.13, 0.1, mat("window", glow=1.8), (side * 1.72, ly, 2.46), outline=False)
        for k in range(7):                                       # trees between the lamps
            tree(side * (2.75 + er.uniform(-.15, .2)), 5.4 + k * 4.4, er.uniform(0.8, 1.15), f"etree{side}{k}")
        bush_y = -1.2
        for j, r in enumerate((0.3, 0.22, 0.17)):                 # something close to the lens for parallax
            ball(f"bush{side}{j}", r, r, r * 0.85, mat("leaf"), (side * (2.55 + j * 0.28), bush_y - j * 0.35, r * 0.6))
    for i in range(11):                                          # far hills, faded toward the sky
        hx = -36 + i * 7.2 + er.uniform(-2, 2)
        hh = er.uniform(4, 9)
        haze = tuple(a * 0.45 + b * 0.55 for a, b in zip(P["leaf" if STYLE in ("clay", "toy") else "roof"], P["sky"][1]))
        hm = flat(haze) if STYLE in ("comic", "cinema") else surface(haze, 0.9, bump=0.1)
        cyl(f"hill{i}", er.uniform(5, 8), hh, hm, (hx, 50 + er.uniform(-4, 6), hh / 2 - 0.2), r2=0.3, seg=9 if STYLE in ("toy", "comic") else 24, outline=False)
    if STYLE == "neon":
        for i in range(90):
            ball(f"star{i}", 0.05, 0.05, 0.05, flat((0.7, 0.85, 1), 3), (er.uniform(-30, 30), 55, er.uniform(5, 30)), outline=False)
        for i in range(4):
            box(f"gridx{i}", (8.0, 0.014, 0.006), mat("door", glow=0.15), (0, -2.4 + i * 1.9, 0.055), bevel=0, outline=False)
        for side in (-1, 1):
            box(f"kerb{side}", (0.06, 50, 0.04), mat("window" if side > 0 else "door", glow=1.2), (side * 1.78, 28, 0.02), bevel=0, outline=False)
    else:
        for i in range(9):
            cx, cy, cz = er.uniform(-18, 18), er.uniform(22, 44), er.uniform(7, 14)
            cm = flat(tuple(c * 0.5 + 0.5 * v for c, v in zip(P["sky"][1], (1, 1, 1)))) if STYLE in ("comic", "cinema") else mat("trim")
            for j, (ex, ez, r) in enumerate(((-1.1, 0, 0.8), (0, 0.35, 1.2), (1.2, 0, 0.9), (0.4, -0.2, 0.9))):
                ball(f"cloud{i}{j}", r, r * 0.7, r * (0.55 if STYLE == "cinema" else 0.75), cm, (cx + ex, cy, cz + ez), outline=False)
    made = [o for o in bpy.context.scene.collection.objects if o not in before]
    coll = bpy.data.collections.new("environment")
    for o in made:
        bpy.context.scene.collection.objects.unlink(o); coll.objects.link(o)
    for beat, x in SET_X.items():
        inst = empty(f"environment_{beat}", (x, 0, 0))
        inst.instance_type = "COLLECTION"; inst.instance_collection = coll

# ------------------------------------------------------------------ hosts (waist-up, about 1.3 units tall, facing -Y)
HOST = {}

def eyes(head, z, dx, y, r, shape="round"):
    out = []
    for s in (-1, 1):
        pivot = empty(f"host_eyep{s}", (s * dx, y, z), head)
        if shape == "led":
            box(f"host_eye{s}", (r * 1.5, 0.03, r * 1.7), mat("eye", glow=1.4), (0, 0, 0), parent=pivot, bevel=r * 0.5, outline=False)
        else:
            ball(f"host_eye{s}", r, r * 0.55, r * 1.12, mat("eye"), (0, 0, 0), parent=pivot)
            ball(f"host_pupil{s}", r * 0.52, r * 0.3, r * 0.58, mat("pupil"), (-s * r * 0.06, -r * 0.52, -r * 0.04), parent=pivot, outline=False)
            ball(f"host_glint{s}", r * 0.15, r * 0.1, r * 0.15, flat((1, 1, 1)), (r * 0.12, -r * 0.82, r * 0.22), parent=pivot, outline=False)
        out.append(pivot)
    return out

def arm(root, s, shoulder, sleeve, hand, thick=0.085, mitt=0.095, length=0.62):
    piv = empty(f"host_arm{s}", (s * shoulder[0], shoulder[1], shoulder[2]), root)
    capsule(f"host_upper{s}", (0, 0, 0), (s * 0.12, -0.02, -length * 0.5), thick * 1.12, sleeve, r2=thick, parent=piv)
    elbow = empty(f"host_elbow{s}", (s * 0.12, -0.02, -length * 0.5), piv)
    capsule(f"host_fore{s}", (0, 0, 0), (0, -0.02, -length * 0.44), thick, sleeve, r2=thick * 0.85, parent=elbow)
    ball(f"host_hand{s}", mitt, mitt * 0.75, mitt * 1.1, hand, (0, -0.02, -length * 0.55), parent=elbow)
    capsule(f"host_thumb{s}", (0, 0, 0), (-s * 0.06, -0.02, -0.07), mitt * 0.3, hand, loc=(-s * mitt * 0.6, -0.04, -length * 0.54), parent=elbow)
    return piv, elbow

def build_host(parent):
    root = empty("host", parent=parent)
    body = empty("host_body", (0, 0, 0), root)
    head = empty("host_head", (0, 0, 0.9), root)
    HOST.update(root=root, body=body, head=head, brows=[], mouth=None, bars=[], ears=[], jaw=None)
    mouth_at = None
    if STYLE in ("comic", "cinema") or MY_HOST:          # a rigged 3D character (v_me's CC0 VRoid avatar)
        h = vrm.Host(MY_HOST or "hair-male")
        skin = (0.60, 0.40, 0.30)
        tints = {} if MY_HOST else {"SKIN": skin, "MOUTH": (0.75, 0.5, 0.45), "Tops": (1.0, 0.62, 0.04) if STYLE == "comic" else (0.30, 0.36, 0.55)}
        vrm.reshade(h, STYLE, tints, lift=0.13 if MY_HOST and STYLE == "cinema" else 0.0)
        if STYLE == "comic": vrm.outline(h, 0.0042, ink_mat())
        h.arm.rotation_mode = "XYZ"; h.arm.parent = root; h.arm.rotation_euler = (0, 0, PI)
        h.arm.scale = (1.62,) * 3; h.arm.location = (0, 0, -1.008 * 1.62 + 0.04)
        HOST.update(vrm=h, eyes=[], arms=[], head=None, body=None)
        return root
    if STYLE == "clay":       # a kindly older storyteller in a cardigan and round glasses
        capsule("host_torso", (0, 0, -0.22), (0, 0, 0.46), 0.37, mat("top"), r2=0.27, parent=body)
        prism("host_shirt", [(-0.13, 0.2), (0.13, 0.2), (0, -0.14)], 0.05, mat("trim"), (0, -0.3, 0.47), parent=body)
        for i in range(3): ball(f"host_button{i}", 0.03, 0.02, 0.03, mat("gold"), (0, -0.37 - 0.004 * i, 0.3 - i * 0.1), parent=body)
        for s in (-1, 1): prism(f"host_bow{s}", [(0, 0), (s * 0.13, 0.07), (s * 0.13, -0.07)], 0.06, mat("top2"), (0, -0.31, 0.63), parent=body)
        ball("host_bowknot", 0.035, 0.04, 0.035, mat("top2"), (0, -0.33, 0.63), parent=body)
        ball("host_skull", 0.31, 0.29, 0.32, mat("skin"), (0, 0, 0.12), parent=head)
        for s in (-1, 1):
            ball(f"host_ear{s}", 0.07, 0.05, 0.09, mat("skin"), (s * 0.31, 0.01, 0.1), parent=head)
            for i, (hx, hz, r) in enumerate(((0.27, 0.22, 0.1), (0.29, 0.12, 0.08), (0.2, 0.34, 0.085))):
                ball(f"host_curl{s}{i}", r, r, r, mat("hair"), (s * hx, 0.07, hz), parent=head)
        HOST["eyes"] = eyes(head, 0.17, 0.11, -0.265, 0.055)
        for s in (-1, 1): torus(f"host_glass{s}", 0.09, 0.012, mat("dark"), (s * 0.11, -0.325, 0.17), parent=head)
        capsule("host_bridge", (-0.025, 0, 0), (0.025, 0, 0), 0.01, mat("dark"), loc=(0, -0.325, 0.19), parent=head)
        ball("host_nose", 0.075, 0.075, 0.065, mat("skin"), (0, -0.305, 0.06), parent=head)
        for s in (-1, 1): capsule(f"host_stache{s}", (0, 0, 0), (s * 0.13, 0.02, -0.025), 0.042, mat("hair"), r2=0.018, loc=(s * 0.005, -0.3, -0.005), parent=head)
        mouth_at = (0, -0.275, -0.085)
        HOST["brows"] = [capsule(f"host_brow{s}", (-0.06, 0, 0), (0.06, 0, 0), 0.028, mat("hair"), loc=(s * 0.11, -0.285, 0.29), parent=head) for s in (-1, 1)]
        HOST["arms"] = [arm(body, s, (0.33, 0, 0.5), mat("top"), mat("skin"), thick=0.1, mitt=0.11) for s in (-1, 1)]
    elif STYLE == "neon":     # a virtual presenter: a screen face on a sleek body
        capsule("host_torso", (0, 0, -0.22), (0, 0, 0.48), 0.27, mat("top"), r2=0.3, parent=body)
        torus("host_core", 0.085, 0.018, mat("door", glow=1.5), (0, -0.31, 0.42), parent=body)
        ball("host_coredot", 0.035, 0.02, 0.035, mat("window", glow=1.5), (0, -0.315, 0.42), parent=body)
        for s in (-1, 1): capsule(f"host_seam{s}", (s * 0.19, -0.21, 0.55), (s * 0.15, -0.24, 0.12), 0.01, mat("door", glow=1.0), parent=body)
        torus("host_collar", 0.13, 0.03, mat("skin"), (0, -0.02, 0.66), parent=body)
        capsule("host_neck", (0, 0, 0.62), (0, 0, 0.78), 0.065, mat("skin"), parent=body)
        box("host_skull", (0.62, 0.46, 0.5), mat("skin"), (0, 0, 0.14), bevel=0.17, parent=head, smooth=True)
        box("host_screen", (0.5, 0.06, 0.38), surface((0.002, 0.004, 0.01), 0.08, 0.2), (0, -0.226, 0.14), bevel=0.1, parent=head, smooth=True)
        for s in (-1, 1):
            cyl(f"host_pod{s}", 0.095, 0.07, mat("top"), (s * 0.33, 0, 0.14), rot=(0, PI / 2, 0), parent=head, bevel=0.015)
            torus(f"host_podring{s}", 0.055, 0.01, mat("window", glow=1.2), (0, 0, 0), parent=empty(f"host_pr{s}", (s * 0.372, 0, 0.14), head), rot=(0, 0, PI / 2))
        capsule("host_aerial", (0, 0, 0.39), (0.05, 0, 0.52), 0.012, mat("skin"), parent=head)
        ball("host_tip", 0.035, 0.035, 0.035, mat("window", glow=2.0), (0.05, 0, 0.54), parent=head)
        HOST["eyes"] = eyes(head, 0.2, 0.11, -0.262, 0.055, shape="led")
        HOST["bars"] = [box(f"host_bar{i}", (0.026, 0.02, 0.03), mat("lip", glow=1.4), ((i - 3) * 0.042, -0.262, 0.045), bevel=0.008, parent=head) for i in range(7)]
        HOST["arms"] = [arm(body, s, (0.34, 0, 0.52), mat("top"), mat("skin"), thick=0.07, mitt=0.085) for s in (-1, 1)]
    else:                     # toy: a vinyl fox mascot with a scarf
        capsule("host_torso", (0, 0, -0.22), (0, 0, 0.46), 0.3, mat("skin"), r2=0.22, parent=body)
        ball("host_belly", 0.19, 0.12, 0.3, mat("hair"), (0, -0.215, 0.27), parent=body)
        torus("host_scarf", 0.17, 0.07, mat("top"), (0, 0, 0.66), parent=body, rot=(PI / 2, 0, 0))
        prism("host_scarftail", [(-0.07, 0), (0.07, 0), (0.1, -0.3), (-0.02, -0.32)], 0.05, mat("top"), (0.09, -0.25, 0.62), parent=body)
        capsule("host_tail", (0.2, 0.2, 0.08), (0.52, 0.22, 0.42), 0.13, mat("skin"), r2=0.09, parent=body)
        ball("host_tailtip", 0.11, 0.1, 0.12, mat("hair"), (0.55, 0.22, 0.46), parent=body)
        ball("host_skull", 0.36, 0.3, 0.3, mat("skin"), (0, 0, 0.14), parent=head)
        for s in (-1, 1):
            e = prism(f"host_ear{s}", [(s * 0.1, 0.34), (s * 0.34, 0.66), (s * 0.37, 0.22)], 0.12, mat("skin"), (0, 0.02, 0), parent=head, bevel=0.035); HOST["ears"].append(e)
            prism(f"host_earin{s}", [(s * 0.18, 0.36), (s * 0.31, 0.55), (s * 0.32, 0.31)], 0.02, mat("top2"), (0, -0.055, 0), parent=head)
            ball(f"host_cheek{s}", 0.17, 0.12, 0.1, mat("hair"), (s * 0.15, -0.19, 0.035), parent=head)
        ball("host_muzzle", 0.13, 0.16, 0.085, mat("hair"), (0, -0.26, 0.06), parent=head)
        ball("host_nose", 0.052, 0.042, 0.036, mat("pupil"), (0, -0.415, 0.095), parent=head)
        HOST["eyes"] = eyes(head, 0.2, 0.125, -0.26, 0.062)
        mouth_at = (0, -0.37, 0.0)
        HOST["brows"] = [capsule(f"host_brow{s}", (-0.045, 0, 0), (0.045, 0, 0), 0.017, mat("pupil"), loc=(s * 0.125, -0.28, 0.315), parent=head) for s in (-1, 1)]
        HOST["arms"] = [arm(body, s, (0.27, 0, 0.5), mat("skin"), mat("pupil"), thick=0.075, mitt=0.085) for s in (-1, 1)]
    if mouth_at:
        HOST["mouth"] = ball("host_mouth", 0.095, 0.032, 0.072, mat("lip"), mouth_at, parent=head, outline=False)
    return root

# ------------------------------------------------------------------ world, lights, camera
def build_world():
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    nd, ln = w.node_tree.nodes, w.node_tree.links
    bg = nd["Background"]; tc = nd.new("ShaderNodeTexCoord"); sep = nd.new("ShaderNodeSeparateXYZ"); r = nd.new("ShaderNodeMapRange"); ramp = nd.new("ShaderNodeValToRGB")
    ln.new(tc.outputs["Generated"], sep.inputs[0]); ln.new(sep.outputs[2], r.inputs["Value"])
    r.inputs["From Min"].default_value = -0.02; r.inputs["From Max"].default_value = 0.2 if STYLE == "cinema" else 0.38
    ln.new(r.outputs["Result"], ramp.inputs[0])
    lo, hi = P["sky"][1], P["sky"][0]
    if STYLE in ("clay", "toy"): lo, hi = P["sky"][0], P["sky"][1]
    ramp.color_ramp.elements[0].color = (*lo, 1); ramp.color_ramp.elements[1].color = (*hi, 1)
    ln.new(ramp.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = {"neon": 1.0, "clay": 0.55, "toy": 0.6, "cinema": 0.6, "comic": 1.0}[STYLE]

def light(kind, name, energy, color, loc, rot=(0, 0, 0), size=1.0, parent=None, shadow=True, angle=0.1):
    L = bpy.data.lights.new(name, kind); L.energy = energy; L.color = color
    if kind == "AREA": L.size = size
    if kind == "SUN": L.angle = angle
    L.use_shadow = shadow
    o = bpy.data.objects.new(name, L); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o

def build_lights(cam):
    sun = {"comic": (2.6, (1, 0.97, 0.92), (50, 0, -38), 0.05), "clay": (2.6, (1, 0.86, 0.68), (48, 0, -35), 0.35),
           "cinema": (2.4, (1, 0.62, 0.36), (68, 0, -52), 0.08), "neon": (0.35, (0.4, 0.55, 1), (55, 0, 40), 0.1), "toy": (2.1, (1, 0.93, 0.84), (45, 0, -40), 0.2)}[STYLE]
    light("SUN", "sun", sun[0], sun[1], (0, 0, 8), tuple(math.radians(a) for a in sun[2]), angle=sun[3])
    if STYLE in ("clay", "toy"):
        light("SUN", "fill", 0.5, (0.7, 0.82, 1), (0, 0, 8), (math.radians(65), 0, math.radians(55)), shadow=False, angle=0.5)
    if STYLE == "neon":
        for beat, x in SET_X.items():
            light("AREA", f"neonL_{beat}", 220, (0, 0.85, 1), (x - 2.8, -0.8, 2.4), (math.radians(80), 0, math.radians(-70)), size=1.2)
            light("AREA", f"neonR_{beat}", 220, (1, 0.12, 0.75), (x + 2.8, -0.3, 2.0), (math.radians(80), 0, math.radians(75)), size=1.2)
        # rim lights that travel with the camera so the host always reads against the dark
        light("AREA", "hostrimL", 16, (0, 0.85, 1), (-1.5, -0.5, -4.1), (0, math.radians(-90), 0), size=0.5, parent=cam, shadow=False)
        light("AREA", "hostrimR", 16, (1, 0.12, 0.75), (0.8, -0.4, -4.1), (0, math.radians(90), 0), size=0.5, parent=cam, shadow=False)
        light("AREA", "hostkey", 18, (0.85, 0.9, 1), (0.5, 0.3, -2.4), (0, 0, 0), size=1.0, parent=cam, shadow=False)
    elif STYLE == "cinema":
        light("SUN", "fill", 1.1, (0.4, 0.58, 1.0), (0, 0, 8), (math.radians(60), 0, math.radians(50)), shadow=False, angle=0.6)
        light("AREA", "hostkey", 10, (1, 0.86, 0.72), (-1.5, 0.2, -2.6), (0, math.radians(-35), 0), size=1.0, parent=cam, shadow=False)
        light("AREA", "hostrim", 14, (1, 0.55, 0.25), (0.9, 0.4, -4.7), (math.radians(180), math.radians(-35), 0), size=0.4, parent=cam, shadow=False)
    if STYLE == "cinema" and MY_HOST:                  # a soft neutral fill from the lens side, for the face
        light("AREA", "facefill", 7, (1, 0.95, 0.92), (-0.1, -0.3, -2.3), (0, 0, 0), size=1.1, parent=cam, shadow=False)
    elif STYLE not in ("comic", "cinema", "neon"):
        light("AREA", "hostkey", {"clay": 9, "toy": 8}[STYLE], (1, 0.95, 0.88), (-1.3, 0.2, -2.6), (0, math.radians(-30), 0), size=1.2, parent=cam, shadow=False)

CAM_Z, AIM_Z, DIST = 1.75, 0.2, 11.6

def build_camera():
    c = bpy.data.cameras.new("cam"); o = bpy.data.objects.new("cam", c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o
    c.sensor_fit = "VERTICAL"; c.sensor_height = 36; c.lens = 50; c.clip_end = 200
    if STYLE in ("clay", "toy", "cinema"):           # host and picture sharp, the street soft
        c.dof.use_dof = True; c.dof.focus_distance = 6.2; c.dof.aperture_fstop = 5.6
    return o

def setup_render():
    sc = bpy.context.scene
    eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items if "EEVEE" in e.identifier]
    sc.render.engine = eng[0] if eng else "BLENDER_EEVEE"
    samples = {"comic": 8, "cinema": 16, "clay": 16, "neon": 16, "toy": 16}[STYLE]
    ev = sc.eevee
    for k, v in dict(taa_render_samples=samples, use_shadows=True, use_raytracing=STYLE == "neon", ray_tracing_method="SCREEN",
                     use_fast_gi=STYLE in ("clay", "neon", "cinema"), shadow_ray_count=2, shadow_step_count=8, bokeh_max_size=60.0, use_taa_reprojection=False).items():
        try: setattr(ev, k, v)
        except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
    sc.render.fps = 25; sc.render.fps_base = 2.0
    sc.render.filter_size = 1.1 if STYLE == "comic" else 1.4
    sc.view_settings.view_transform = "Standard" if STYLE in ("comic", "toy") else "AgX"
    if STYLE in ("clay", "neon", "cinema"):
        for look in ("AgX - Medium High Contrast", "Medium High Contrast"):
            try: sc.view_settings.look = look; break
            except Exception: pass
    sc.view_settings.exposure = {"toy": -0.25, "clay": 0.15, "cinema": 0.7, "neon": 0.45}.get(STYLE, 0.0)
    sc.render.image_settings.file_format = "PNG"

# ------------------------------------------------------------------ animation
def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

def back(t):          # overshoot then settle
    t = max(0.0, min(1.0, t)); s = 1.9; t -= 1
    return t * t * ((s + 1) * t + s) + 1

def envelope(lines, n):
    env = [0.0] * n
    for line in lines["lines"]:
        if line["who"] != "host": continue
        with wave.open(os.path.join(HERE, "audio", line["wav"])) as w:
            sr = w.getframerate(); data = array.array("h", w.readframes(w.getnframes()))
        hop = int(sr / FPS)
        for i in range(n):
            t = i / FPS - line["start"]
            a = int(t * sr)
            if 0 <= a < len(data):
                chunk = data[a:a + hop]
                env[i] = math.sqrt(sum(v * v for v in chunk) / max(1, len(chunk))) / 32768
    peak = max(env) or 1
    return [min(1.0, (e / peak) ** 0.7 * 1.15) if e > peak * 0.08 else 0.0 for e in env]

FRAME = [1]
def key(o, *paths):
    for p in paths: o.keyframe_insert(p, frame=FRAME[0])

def animate(cam, lines):
    n = int(math.ceil(lines["duration"] * FPS))
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, n
    env = envelope(lines, n)
    L = lines["lines"]
    cuts = [0.0] + [ln["start"] - 0.12 for ln in L[1:]] + [lines["duration"]]
    beats = [ln["beat"] for ln in L]
    for f in range(1, n + 1):
        t = (f - 1) / FPS
        FRAME[0] = f
        b = max(i for i in range(len(beats)) if t >= cuts[i])
        beat, t0, t1 = beats[b], cuts[b], cuts[b + 1]
        u, bt = (t - t0) / (t1 - t0), t - t0
        # camera: orbit and dolly round the picture, with a punch-in on the cut
        x = SET_X[beat]
        yaw0, yaw1, z0, z1 = {"money": (0.46, 0.08, 3.0, 3.6), "house": (-0.50, -0.10, 4.3, 3.0), "ask": (0.08, 0.48, 3.1, 3.6), "give": (-0.36, 0.26, 3.0, 4.6)}[beat]
        yaw = yaw0 + (yaw1 - yaw0) * ease(u)
        d = DIST * (1.04 - 0.12 * ease(u)) * (1.0 + 0.08 * max(0, 1 - bt / 0.32))
        lift = 0.7 if STYLE == "toy" else 0.0
        aim = Vector((x, 0.0, AIM_Z + 0.15))
        pos = Vector((x + d * math.sin(yaw), -d * math.cos(yaw), z0 + (z1 - z0) * ease(u) + lift))
        shake = Vector((0, 0, 0))
        if STYLE == "comic" and bt < 0.3 and t > 0.3: shake = Vector((rnd.uniform(-.05, .05), 0, rnd.uniform(-.05, .05)))
        cam.location = pos + shake
        quat = (aim - pos).to_track_quat("-Z", "Y")
        eul = quat.to_euler()
        if STYLE == "comic":
            roll = {"money": 0.05, "house": -0.045, "ask": 0.07, "give": -0.03}[beat]
            eul = (quat.to_matrix() @ Matrix.Rotation(roll, 3, "Z")).to_euler()
        cam.rotation_euler = eul
        key(cam, "location", "rotation_euler")
        # pictures
        for o, delay, z in A["coins"]:
            p = (t - delay) / 0.3
            o.location.z = z + (1 - back(p)) * 1.4 if p > 0 else z + 40
            key(o, "location")
        for o, base, i in A["float"]:
            o.location = base + Vector((0, 0, 0.09 * math.sin(t * 2.4 + i * 1.7))); o.rotation_euler = (0, 0, 0.55 * math.sin(t * 2.0 + i)); key(o, "location", "rotation_euler")
        for name, start in (("bignum", L[0]["words"][4][1] - 0.1), ("year", L[1]["words"][-2][1] - 0.1), ("gave", L[3]["words"][4][1] - 0.15)):
            o = A[name]; p = back((t - start) / 0.4) if t > start else 0.001
            o.scale = (max(0.001, p),) * 3; o.rotation_euler = (0, 0, yaw * 0.85); key(o, "scale", "rotation_euler")
        q0 = L[2]["start"]
        A["q"].scale = (max(0.001, back((t - q0 - 0.5) / 0.45) if t > q0 + 0.5 else 0.001),) * 3
        A["q"].rotation_euler = (0, 0.16 * math.sin(t * 5), yaw * 0.85 + 0.25 * math.sin(t * 2.2)); key(A["q"], "scale", "rotation_euler")
        swing = ease((t - q0 - 0.1) / 0.9)
        A["hinge"].rotation_euler = (0, 0, -swing * math.radians(112)) if FLAT == 1 else (0, 0, 0)
        if FLAT != 1: A["hinge"].location.x = SET_X["ask"] - 1.05 - swing * 0.85
        key(A["hinge"], "rotation_euler", "location")
        for w, s in A["moth"]:
            a = max(0, t - q0 - 0.6)
            w.location = (SET_X["ask"] - 0.1 + 0.3 * math.sin(a * 3.1) * min(1, a), -0.35 if t > q0 + 0.6 else 0.9, 1.15 + a * 0.45)
            w.rotation_euler = (0, 0, s * (0.15 + 0.9 * (f % 2))); key(w, "location", "rotation_euler")
        g0 = L[3]["start"]
        for o, delay, tx, tz, peak in A["fly"]:
            p = (t - g0 - delay) / 0.9
            if p <= 0: o.scale = (0.001,) * 3; o.location = (SET_X["give"], 0.3, 0.5)
            else:
                p = min(1, p)
                o.scale = (1, 1, 1)
                o.location = (SET_X["give"] + (tx - SET_X["give"]) * ease(p), 0.05, 0.7 + (tz - 0.7) * p + (peak - 0.7) * 4 * p * (1 - p) * 0.6)
                o.rotation_euler = (0, 0, p * 9 if FLAT == 1 else 0)
                if p >= 1: o.location.z = tz + 0.06 * math.sin(t * 4 + delay * 9)
            key(o, "location", "scale", "rotation_euler")
        # host
        rt, head, body = HOST["root"], HOST.get("head"), HOST.get("body")
        talk = env[f - 1]
        enter = back(t / 0.55)
        rt.location = (-0.27, -1.74 - (1 - enter) * 1.2, -4.0)
        pop = 1.0
        if STYLE == "comic" and bt < 0.09 and b: pop = 1.07
        rt.scale = (pop * (0.92 if "vrm" not in HOST else 1.06),) * 3
        key(rt, "location", "scale")
        if "vrm" in HOST:
            animate_vrm(HOST["vrm"], f, t, beat, bt, talk, lines, b)
            continue
        breathe = 1 + 0.012 * math.sin(t * 2.6)
        body.scale = (1, 1, breathe); body.rotation_euler = (0, 0.02 * math.sin(t * 1.7), 0.1 * math.sin(t * 0.9)); key(body, "scale", "rotation_euler")
        tilt = {"money": 0.03, "house": -0.07, "ask": 0.2, "give": -0.04}[beat] * ease(bt / 0.35)
        turn = {"money": 0.1, "house": 0.2, "ask": -0.08, "give": 0.12}[beat] * ease(bt / 0.45)
        nod = -0.07 * talk * math.sin(t * 7.0)
        head.rotation_euler = (0.04 * math.sin(t * 1.9) + nod, tilt + 0.03 * math.sin(t * 2.3), turn)
        head.location = (0, 0, 0.9 + 0.012 * talk + 0.008 * math.sin(t * 2.6)); key(head, "rotation_euler", "location")
        blink = (f % 37) in (0, 1) or f == int((q0 + 0.2) * FPS)
        wide = 1.18 if beat == "ask" and bt < 0.9 else 1.0
        for e in HOST["eyes"]:
            e.scale = (wide, 1, 0.1 if blink else wide); key(e, "scale")
        for i, br in enumerate(HOST["brows"]):
            br.location.z = (0.29 if STYLE == "clay" else 0.315) + (0.045 if beat == "ask" else 0.012 * talk); key(br, "location")
        if HOST["mouth"]:
            HOST["mouth"].scale = (1.0 - 0.18 * talk, 1.0, 0.24 + 0.9 * talk); key(HOST["mouth"], "scale")
        if HOST["jaw"]:
            HOST["jaw"].location.z = 0.045 - 0.055 * talk; key(HOST["jaw"], "location")
        for i, bar in enumerate(HOST["bars"]):
            shape = (0.45, 0.7, 0.95, 1.0, 0.9, 0.7, 0.5)[i]
            bar.scale = (1, 1, 0.45 + talk * 3.6 * shape * (0.65 + 0.35 * math.sin(f * 2.3 + i * 1.9))); key(bar, "scale")
        for i, e in enumerate(HOST["ears"]):
            e.rotation_euler = (0, (0.05 if i else -0.05) * math.sin(t * 3.1 + i) + (0.09 if i else -0.09) * (beat == "ask"), 0); key(e, "rotation_euler")
        # gestures: left arm rests, right arm presents the picture; both lift for the question and the giving
        k = back(bt / 0.4)
        pose = {"money": ((0.05, 0.05), (-1.85, -0.5)), "house": ((0.1, 0.15), (-1.5, -0.85)), "ask": ((0.45, 1.5), (-0.55, -1.5)), "give": ((0.5, 0.7), (-0.85, -0.6))}[beat]
        prev = {"money": ((0.1, 0.1), (-0.1, -0.1)), "house": ((0.1, 0.1), (-1.85, -0.5)), "ask": ((0.1, 0.15), (-1.5, -0.85)), "give": ((0.75, 1.35), (-0.75, -1.35))}[beat]
        for side_i, (piv, elbow) in enumerate(HOST["arms"]):
            a = prev[side_i][0] + (pose[side_i][0] - prev[side_i][0]) * k
            e = prev[side_i][1] + (pose[side_i][1] - prev[side_i][1]) * k
            bob = 0.07 * talk * math.sin(t * 9 + side_i * 2)
            scale = 1.0
            piv.rotation_euler = (-0.12 - 0.1 * (beat != "money"), a * scale + bob, 0); elbow.rotation_euler = (-0.25, e * scale + bob, 0)
            key(piv, "rotation_euler"); key(elbow, "rotation_euler")
    return n

VOWEL = {"a": "a", "e": "e", "i": "i", "o": "o", "u": "u", "y": "i"}

def mouth_shape(lines, t):
    for line in lines["lines"]:
        if line["who"] != "host": continue
        for word, a, z in line["words"]:
            if a - 0.03 <= t <= z + 0.03:
                vowels = [VOWEL[c] for c in word.lower() if c in VOWEL] or ["e"]
                return vowels[min(len(vowels) - 1, max(0, int((t - a) / max(0.01, z - a) * len(vowels))))]
    return "a"

POSE = {  # per arm: (lowered, forward, elbow bend, forearm twist); "show" is the arm on the picture's side
    "money": {"show": (0.82, 0.55, 1.45, -0.5), "rest": (1.28, 0.06, 0.18, 0.0)},
    "house": {"show": (0.98, 0.75, 1.20, -0.9), "rest": (1.25, 0.12, 0.35, 0.0)},
    "ask":   {"show": (1.12, 0.35, 1.55, -1.2), "rest": (1.12, 0.35, 1.55, -1.2)},
    "give":  {"show": (0.80, 0.50, 0.85, -1.0), "rest": (0.92, 0.40, 0.90, -1.0)},
}
ORDER = ["money", "house", "ask", "give"]

def animate_vrm(h, f, t, beat, bt, talk, lines, b):
    k = back(bt / 0.45)
    prev_beat = ORDER[b - 1] if b else "money"
    nod = math.sin(t * 7.0) * talk
    for side in ("L", "R"):
        sx = -1 if side == "L" else 1                     # model faces +Y, so its left arm is on -X
        role = "show" if side == "L" else "rest"
        p0 = POSE[prev_beat][role] if b else (1.28, 0.05, 0.15, 0.0)
        p1 = POSE[beat][role]
        low, fwd, bend, twist = (a + (z - a) * k for a, z in zip(p0, p1))
        beatb = 0.09 * nod * (1 if side == "L" else 0.5)
        upper, lower, hand = h.bone(side + "_UpperArm"), h.bone(side + "_LowerArm"), h.bone(side + "_Hand")
        h.turn(upper, ("Y", sx * low), ("X", fwd + beatb * 0.5))
        h.turn(lower, ("X", twist), ("Z", sx * (bend + beatb)))
        h.turn(hand, ("Y", sx * 0.1), ("Z", sx * 0.12 * math.sin(t * 3.3 + sx)))
        for pb in (upper, lower, hand): key(pb, "rotation_quaternion")
    tilt = {"money": 0.02, "house": -0.07, "ask": 0.17, "give": -0.05}[beat] * ease(bt / 0.35)
    look = {"money": -0.14, "house": -0.20, "ask": 0.06, "give": -0.10}[beat] * ease(bt / 0.45)
    head, neck, chest, spine = h.bone("C_Head"), h.bone("C_Neck"), h.bone("C_Chest"), h.bone("C_Spine")
    h.turn(head, ("X", -0.05 * nod - 0.02 * math.sin(t * 1.9)), ("Y", tilt + 0.025 * math.sin(t * 2.3)), ("Z", look))
    h.turn(neck, ("Y", tilt * 0.4), ("Z", look * 0.4))
    h.turn(chest, ("X", 0.022 * math.sin(t * 1.6)), ("Z", look * 0.3 + 0.03 * math.sin(t * 0.8)))
    h.turn(spine, ("Y", 0.018 * math.sin(t * 1.1)))
    for pb in (head, neck, chest, spine): key(pb, "rotation_quaternion")
    face = {"fun": 0.35}
    if talk > 0:
        face[mouth_shape(lines, t)] = min(1.0, 0.25 + talk)
        face["fun"] = 0.15
    if (f % 41) in (0, 1) or f in (int((lines["lines"][2]["start"] + 0.2) * FPS),):
        face["blink"] = 1.0
    if beat == "ask":
        face["fun"] = 0.0
        face["o"] = max(face.get("o", 0), 0.18)
    if beat == "give" and bt > 1.4:
        face["joy"] = 0.45
    h.set_face(face, f)

def add_sound():
    wav = os.path.join(HERE, "audio", f"{STYLE}-mix.wav")
    if not os.path.exists(wav): return
    sc = bpy.context.scene
    sc.sequence_editor_create()
    ed = sc.sequence_editor
    strips = getattr(ed, "strips", None) or getattr(ed, "sequences", None)
    try: strips.new_sound("mix", wav, 1, 1)
    except Exception as e: print("no sound strip:", e)

# ------------------------------------------------------------------ main
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup_render(); build_world()
    lines = json.load(open(os.path.join(HERE, "audio", "lines.json")))
    environment()
    for beat, fn in (("money", set_money), ("house", set_house), ("ask", set_ask), ("give", set_give)):
        fn(SET_X[beat])
    cam = build_camera(); build_lights(cam)
    root = build_host(None)
    root.parent = cam; root.rotation_euler = (-PI / 2, 0, 0)
    n = animate(cam, lines)
    sc = bpy.context.scene
    for i, (beat, ln) in enumerate(zip([l["beat"] for l in lines["lines"]], lines["lines"])):
        sc.timeline_markers.new(beat, frame=1 if i == 0 else int((ln["start"] - 0.12) * FPS) + 1)
    sc.frame_set(1)
    return n

n = build()
t_start = time.time()
sc = bpy.context.scene
if MODE == "save":
    add_sound()
    path = os.path.join(HERE, "blend", f"{STYLE}{'-me' if MY_HOST else ''}.blend")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
    print("SAVED", path)
elif MODE == "still":
    for a in ARGS:
        sc.frame_set(min(n, int(float(a) * FPS) + 1))
        sc.render.filepath = os.path.join(HERE, "media", "stills", f"{STYLE}{'-me' if MY_HOST else ''}-{a}.png")
        t = time.time(); bpy.ops.render.render(write_still=True)
        print("STILL", STYLE, a, round(time.time() - t, 1), "s")
elif MODE == "host":
    sc.frame_set(int(1.5 * FPS))
    for o in sc.collection.objects:
        if o.type == "MESH" and not o.name.startswith("host"): o.hide_render = True
    for o in sc.collection.objects:
        if o.instance_type == "COLLECTION": o.instance_type = "NONE"          # the instanced street, too
    sc.render.film_transparent = True; sc.camera.data.dof.use_dof = False
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.filepath = os.path.join(HERE, "out", f"{STYLE}{'-me' if MY_HOST else ''}-host.png")
    bpy.ops.render.render(write_still=True)
    print("HOST", STYLE)
elif MODE == "anim":
    nohost = "nohost" in ARGS
    if nohost:
        for o in sc.collection.objects:
            if o.type == "MESH" and o.name.startswith("host"): o.hide_render = True
    out = os.path.join(HERE, "media", "frames", STYLE + ("-nohost" if nohost else "-me" if MY_HOST else ""))
    os.makedirs(out, exist_ok=True)
    done = 0
    for f in range(1, n + 1):
        p = os.path.join(out, "%04d.png" % f)
        if os.path.exists(p): continue
        sc.frame_set(f); sc.render.filepath = p
        bpy.ops.render.render(write_still=True); done += 1
        if done % 20 == 0: print("PROGRESS", STYLE, f, "/", n, round((time.time() - t_start) / done, 1), "s each", flush=True)
    print("ANIM ok", STYLE, n, "drawings,", done, "rendered in", round(time.time() - t_start), "s")
