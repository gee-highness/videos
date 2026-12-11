"""Small set-building helpers shared by every video: lights, a vertical-sensor camera, bevelled boxes, cloth, materials,
printed cards, hand-drawn marker lines, and pop-in animation.  import stage"""
import math, os
import bpy, bmesh
from mathutils import Vector, noise
import essay_kit as kit
import phone

R90 = math.pi / 2


def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o


def empty(name="e", loc=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new(name, None), parent); o.location = loc; return o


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


def _cube_uv(o, per_metre):
    me = o.data; uv = me.uv_layers.new()
    for p in me.polygons:
        n = p.normal; ax = max(range(3), key=lambda i: abs(n[i])); u, v = [i for i in range(3) if i != ax]
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (co[u] * per_metre, co[v] * per_metre)


def box(loc, s, m, rot=(0, 0, 0), bevel=0.01, per_metre=1.0, soft=0, parent=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    me = bpy.data.meshes.new("b"); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = link(bpy.data.objects.new("b", me), parent); o.location = loc; o.rotation_euler = rot
    _cube_uv(o, per_metre)
    if bevel:
        md = o.modifiers.new("bv", "BEVEL"); md.width = bevel; md.segments = 4
        for p in me.polygons: p.use_smooth = True
    if soft:
        md = o.modifiers.new("sub", "SUBSURF"); md.levels = md.render_levels = soft
    return o


def cyl(loc, r, d, m, rot=(0, 0, 0), parent=None, seg=48, bevel=0.002):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d)
    me = bpy.data.meshes.new("c"); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(40))
    o = link(bpy.data.objects.new("c", me), parent); o.location = loc; o.rotation_euler = rot
    if bevel:
        md = o.modifiers.new("bv", "BEVEL"); md.width = bevel; md.segments = 3; md.limit_method = "ANGLE"
    return o


def cloth(loc, w, d, m, folds=0.05, seed=1, res=200, per_metre=2.2, dent=None, rot=(0, 0, 0)):
    """A rumpled sheet or a curtain: layered noise folds, with an optional soft hollow under something lying on it."""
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
    o = link(bpy.data.objects.new("cloth", me)); o.location = loc; o.rotation_euler = rot; return o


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


def printed(path, lift=0.06, rough=0.75, alpha=False):
    """Paper with a picture printed on it: lit like paper, never glowing like a screen."""
    m = phone.picture(path, glow=lift, rough=rough)
    b = m.node_tree.nodes["Principled BSDF"]; tex = next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE")
    m.node_tree.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    if alpha: m.node_tree.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    return m


def card(path, w, h, loc, tilt=0.0, pin=True, depth=0.0025, parent=None):
    """A cut-out card facing -Y, held by a red pin."""
    root = empty("card", loc, parent); root.rotation_euler = (0, tilt, 0)
    box((0, 0.001, 0), (w, depth, h), solid((0.8, 0.78, 0.72), 0.8), bevel=0.0006, parent=root)
    s = phone.sheet("face", w, h, 0.002, printed(path), root, (0, -depth / 2 - 0.0002, 0)); s.rotation_euler = (R90, 0, 0)
    if pin:
        cyl((0, -0.008, h / 2 - 0.016), 0.012, 0.010, solid((0.6, 0.02, 0.03), 0.18, coat=1.0), (R90, 0, 0), root, bevel=0.004)
    return root


def text(body, size, mat, loc, font, rot=(R90, 0, 0), extrude=0.0, bevel=0.0, parent=None):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.font = bpy.data.fonts.load(font, check_existing=True); cu.extrude = extrude; cu.bevel_depth = bevel; cu.bevel_resolution = 3
    cu.materials.append(mat)
    o = link(bpy.data.objects.new("t", cu), parent); o.location = loc; o.rotation_euler = rot; return o


class Line:
    """A marker line through control points. draw(u) puts it on the paper; at(u) is where the pen tip is."""
    def __init__(self, ctrl, color=(0.55, 0.01, 0.015), radius=0.006):
        P = [Vector(p) for p in ctrl]; P = [P[0]] + P + [P[-1]]; self.pts = []
        for i in range(1, len(P) - 2):
            for j in range(10):
                t = j / 10
                self.pts.append(0.5 * (2 * P[i] + (P[i + 1] - P[i - 1]) * t + (2 * P[i - 1] - 5 * P[i] + 4 * P[i + 1] - P[i + 2]) * t * t
                                       + (3 * P[i] - P[i - 1] - 3 * P[i + 1] + P[i + 2]) * t ** 3))
        self.pts.append(P[-2])
        cu = bpy.data.curves.new("line", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = radius; cu.bevel_resolution = 3; cu.use_fill_caps = True
        cu.bevel_factor_mapping_end = "SPLINE"
        sp = cu.splines.new("POLY"); sp.points.add(len(self.pts) - 1)
        for p, co in zip(sp.points, self.pts): p.co = (*co, 1)
        cu.materials.append(solid(color, 0.4, emit=0.25))
        self.o = link(bpy.data.objects.new("line", cu))

    def at(self, u):
        return self.pts[int(clamp(u) * (len(self.pts) - 1))]

    def draw(self, u):
        self.o.data.bevel_factor_end = clamp(u); self.o.hide_render = u <= 0.001


def clamp(t): return max(0.0, min(1.0, t))
def ease(t):
    t = clamp(t); return t * t * (3 - 2 * t)
def back(t):
    """Overshoots a little and settles: for things that pop in."""
    t = clamp(t) - 1; s = 1.6
    return t * t * ((s + 1) * t + s) + 1


def tree(o):
    yield o
    for c in o.children: yield from tree(c)


def show(o, on):
    for x in tree(o): x.hide_render = not on


def pop(o, t, t0, dur=0.35, drop=0.0, size=1.0, home=None):
    """Hidden until t0, then grows to full size with a small bounce, falling `drop` metres into place."""
    show(o, t >= t0)
    k = back((t - t0) / dur)
    o.scale = (max(0.001, size * k),) * 3
    if home is not None: o.location = Vector(home) + Vector((0, 0, drop * (1 - ease((t - t0) / dur))))
