"""Shared building blocks for the es02 still scenes (Blender 5.x, Eevee). Metres everywhere."""
import math, random
import bpy, bmesh
from mathutils import Vector, Matrix
from essay_kit import plane, mesh, area, point, spot, aim, haze

R90 = math.pi / 2


# ---------- speed: share materials and primitive meshes (Eevee compiles every material; bpy.ops slows with object count) ----------
_CACHE = {}


def cached(fn):
    def wrap(*a, **k):
        key = (fn.__name__, repr(a), repr(sorted(k.items())))
        if key not in _CACHE: _CACHE[key] = fn(*a, **k)
        return _CACHE[key]
    return wrap


def clear_cache(): _CACHE.clear()


def _place(me, m, loc, rot, scale=(1, 1, 1), smooth=False):
    o = bpy.data.objects.new("o", me); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.scale = scale
    if m is not None:
        o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m
    return o


def _shared(key, build, smooth):
    if key not in _CACHE:
        bm = bmesh.new(); build(bm)
        me = bpy.data.meshes.new(key[0]); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = smooth
        if smooth: me.set_sharp_from_angle(angle=math.radians(40))
        me.materials.append(None)
        _CACHE[key] = me
    return _CACHE[key]


def box(loc, s, m, rot=(0, 0, 0), bevel=0.02):
    me = bpy.data.meshes.new("box")
    x, y, z = s[0] / 2, s[1] / 2, s[2] / 2
    me.from_pydata([(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], [],
                   [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    me.materials.append(m)
    o = _place(me, None, loc, rot)
    if bevel:
        md = o.modifiers.new("b", "BEVEL"); md.width = min(bevel, min(s) * 0.45); md.segments = 3
    return o


def cyl(loc, r, d, m, rot=(0, 0, 0), v=48):
    me = _shared(("cyl", r, d, v), lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=v, radius1=r, radius2=r, depth=d), True)
    return _place(me, m, loc, rot)


def cone(loc, r1, r2, d, m, rot=(0, 0, 0), v=32):
    me = _shared(("cone", r1, r2, d, v), lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=v, radius1=r1, radius2=r2, depth=d), True)
    return _place(me, m, loc, rot)


def sph(loc, r, m, s=(1, 1, 1)):
    me = _shared(("sph",), lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0), True)
    return _place(me, m, loc, (0, 0, 0), (r * s[0], r * s[1], r * s[2]))


def torus(loc, R, r, m, rot=(0, 0, 0)):
    def build(bm):
        n, k = 48, 12
        vs = [[bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
               for b in (2 * math.pi * j / k for j in range(k))] for a in (2 * math.pi * i / n for i in range(n))]
        for i in range(n):
            for j in range(k): bm.faces.new((vs[i][j], vs[(i + 1) % n][j], vs[(i + 1) % n][(j + 1) % k], vs[i][(j + 1) % k]))
    return _place(_shared(("torus", R, r), build, True), m, loc, rot)


# ---------- materials ----------
@cached
def mat(color, rough=0.55, metal=0.0, scale=8.0, var=0.16, bump=0.1, dist=0.01, stretch=(1, 1, 1), coat=0.0, spec=0.5):
    m = bpy.data.materials.new("m"); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links
    b = nd["Principled BSDF"]
    geo = nd.new("ShaderNodeNewGeometry")
    mp = nd.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch
    ln.new(geo.outputs["Position"], mp.inputs["Vector"])

    def noise(s, detail):
        n = nd.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = s; n.inputs["Detail"].default_value = detail
        ln.new(mp.outputs["Vector"], n.inputs["Vector"]); return n.outputs["Fac"]

    def remap(sock, lo, hi):
        r = nd.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 0.3; r.inputs["From Max"].default_value = 0.7
        r.inputs["To Min"].default_value = lo; r.inputs["To Max"].default_value = hi
        ln.new(sock, r.inputs["Value"]); return r.outputs["Result"]

    big = noise(scale, 6)
    ramp = nd.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.32; ramp.color_ramp.elements[1].position = 0.68
    ramp.color_ramp.elements[0].color = (*[c * (1 - var) for c in color], 1)
    ramp.color_ramp.elements[1].color = (*[min(1, c * (1 + var)) for c in color], 1)
    ln.new(big, ramp.inputs["Fac"]); ln.new(ramp.outputs["Color"], b.inputs["Base Color"])
    ln.new(remap(noise(scale * 2.7, 4), rough * 0.75, min(1.0, rough * 1.25)), b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if coat:
        b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.08
    if bump:
        bp = nd.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = dist
        ln.new(noise(scale * 9, 5), bp.inputs["Height"]); ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def wood(color=(0.16, 0.075, 0.03), along="x", rough=0.34):
    s = {"x": (1.2, 22, 22), "y": (22, 1.2, 22), "z": (22, 22, 1.2)}[along]
    return mat(color, rough, scale=1.6, var=0.55, bump=0.05, dist=0.004, stretch=s, coat=0.25)


def metal(color=(0.55, 0.56, 0.6), rough=0.3, scale=18): return mat(color, rough, 1.0, scale=scale, var=0.12, bump=0.03, dist=0.002)
def brass(rough=0.26): return metal((0.78, 0.52, 0.18), rough)
def gold(rough=0.24): return metal((0.9, 0.62, 0.19), rough, 40)


@cached
def emit(color, strength=2.0):
    m = bpy.data.materials.new("e"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Specular IOR Level"].default_value = 0.0
    b.inputs["Emission Color"].default_value = (*color, 1)
    b.inputs["Emission Strength"].default_value = strength
    return m


@cached
def glass(tint=(0.85, 0.93, 0.95), alpha=0.16, rough=0.03):
    """Thin glass that stays bright in Eevee: mostly see-through, with sharp reflections."""
    m = bpy.data.materials.new("g"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*tint, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha; b.inputs["Specular IOR Level"].default_value = 1.0
    b.inputs["Coat Weight"].default_value = 1.0
    try: m.surface_render_method = "BLENDED"
    except Exception: pass
    return m


# ---------- sky ----------
def sky(zenith, horizon, ground=(0.02, 0.02, 0.025), strength=1.0, band=0.35):
    w = bpy.data.worlds.new("w"); w.use_nodes = True; bpy.context.scene.world = w
    nd, ln = w.node_tree.nodes, w.node_tree.links
    tc = nd.new("ShaderNodeTexCoord"); sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(tc.outputs["Generated"], sep.inputs[0])
    mr = nd.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.2; mr.inputs["From Max"].default_value = 0.8
    ln.new(sep.outputs["Z"], mr.inputs["Value"])
    ramp = nd.new("ShaderNodeValToRGB"); els = ramp.color_ramp.elements
    els[0].position = 0.0; els[0].color = (*ground, 1); els[1].position = 0.2; els[1].color = (*horizon, 1)
    mid = els.new(0.2 + band * 0.5); mid.color = (*[(a + b) / 2 for a, b in zip(horizon, zenith)], 1)
    top = els.new(0.2 + band); top.color = (*zenith, 1)
    ln.new(mr.outputs["Result"], ramp.inputs["Fac"])
    bg = nd["Background"]; ln.new(ramp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength


# ---------- geometry ----------
def obj(name, me, m=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    if m and not me.materials: me.materials.append(m)
    return o


def lathe(profile, m, loc=(0, 0, 0), rot=(0, 0, 0), seg=64, flute=0.0, flutes=0, smooth=True):
    """Revolve a list of (radius, height) points around Z."""
    bm = bmesh.new(); rings = []
    for r, z in profile:
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            k = r * (1 + flute * (0.5 + 0.5 * math.cos(a * flutes))) if flutes else r
            ring.append(bm.verts.new((k * math.cos(a), k * math.sin(a), z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            f = bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i])); f.smooth = smooth
    me = bpy.data.meshes.new("l"); bm.to_mesh(me); bm.free()
    me.set_sharp_from_angle(angle=math.radians(40))
    return obj("lathe", me, m, loc, rot)


def prism(points, depth, m, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, taper=None, axis="y"):
    """Extrude a 2D outline (u, z) along Y (or X). taper(z) -> half-depth factor."""
    bm = bmesh.new(); half = depth / 2
    def v(u, z, s):
        k = taper(z) if taper else 1.0
        return bm.verts.new((u, s * half * k, z) if axis == "y" else (s * half * k, u, z))
    a = [v(u, z, -1) for u, z in points]; b = [v(u, z, 1) for u, z in points]
    bm.faces.new(a); bm.faces.new(list(reversed(b)))
    n = len(points)
    for i in range(n): bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("p"); bm.to_mesh(me); bm.free()
    o = obj("prism", me, m, loc, rot)
    if bevel:
        md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 4; md.limit_method = "ANGLE"
        for p in me.polygons: p.use_smooth = True
        o.modifiers.new("n", "WEIGHTED_NORMAL")
    return o


def inst(src, loc, rot=(0, 0, 0), scale=(1, 1, 1)):
    o = src.copy(); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.scale = scale
    return o


def text(s, loc, size, m, rot=(0, 0, 0), align="CENTER", extrude=0.0002, spacing=1.0):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.size = size; c.align_x = align; c.align_y = "CENTER"
    c.extrude = extrude; c.space_character = spacing
    c.materials.append(m)
    o = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    return o


def tube(points, radius, m, smooth=True):
    c = bpy.data.curves.new("w", "CURVE"); c.dimensions = "3D"; c.bevel_depth = radius; c.bevel_resolution = 5; c.use_fill_caps = True
    sp = c.splines.new("BEZIER" if smooth else "POLY")
    pts = sp.bezier_points if smooth else sp.points
    pts.add(len(points) - 1)
    for p, co in zip(pts, points):
        if smooth: p.co = co; p.handle_left_type = p.handle_right_type = "AUTO"
        else: p.co = (*co, 1)
    c.materials.append(m)
    o = bpy.data.objects.new("w", c); bpy.context.collection.objects.link(o)
    return o


def cam(loc, look, lens=50, fstop=2.8, focus=None, shift_y=0.0):
    """Vertical 9:16 camera with a 36 mm tall sensor, focused on `focus` (a point) or the look target."""
    d = bpy.data.cameras.new("c"); d.lens = lens; d.sensor_fit = "VERTICAL"; d.sensor_height = 36
    d.shift_y = shift_y; d.clip_start = 0.01; d.clip_end = 3000
    o = obj("cam", d, loc=loc); aim(o, look)
    d.dof.use_dof = fstop is not None
    if fstop:
        d.dof.aperture_fstop = fstop
        d.dof.focus_distance = (Vector(focus if focus else look) - Vector(loc)).length
    bpy.context.scene.camera = o
    return o


def coin_mesh(r=0.012, t=0.0022, m=None):
    """A struck coin: raised rim, reeded edge, central relief ring."""
    h = t / 2
    prof = [(0.0001, -h * 0.7), (r * 0.86, -h * 0.7), (r * 0.9, -h), (r * 0.98, -h), (r, -h * 0.75), (r, h * 0.75), (r * 0.98, h),
            (r * 0.9, h), (r * 0.86, h * 0.65), (r * 0.62, h * 0.65), (r * 0.58, h * 0.85), (r * 0.5, h * 0.65), (0.0001, h * 0.65)]
    o = lathe(prof, m or gold(), seg=48)
    me = o.data
    bpy.data.objects.remove(o)
    return me
