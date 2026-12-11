"""A believable modern smartphone, reusable in any video. Real size (71.6 x 147.6 x 8 mm): rounded titanium frame, edge-to-edge
glass with a thin black border, pill-shaped camera cut-out, side buttons, rear camera plate with three lenses.
   import phone;  root = phone.make("p1", screen="home.png", loc=(0, 0, 1), rot=(math.pi / 2, 0, 0))
The phone is built lying face up (+Z), top edge towards +Y; rot=(90 deg, 0, 0) stands it up facing the camera (-Y).
`screen` is a texture name from app_screens.py (or a full path); None gives a switched-off screen."""
import math, os
import bpy

TEX = os.path.expanduser("~/.cache/videos-assets/apps/textures")
W, H, T, R = 0.0716, 0.1476, 0.0080, 0.0118
_MATS = {}


def _outline(w, h, r, seg=14):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        pts += [(cx + r * math.cos(math.radians(a0 + 90 * i / seg)), cy + r * math.sin(math.radians(a0 + 90 * i / seg))) for i in range(seg + 1)]
    return pts


def _obj(name, verts, faces, mat, parent, loc=(0, 0, 0), smooth=True, bevel=0.0):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    me.materials.append(mat)
    if smooth:
        for p in me.polygons: p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(50))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc
    if bevel:
        md = o.modifiers.new("bevel", "BEVEL"); md.width = bevel; md.segments = 5; md.limit_method = "ANGLE"; md.angle_limit = math.radians(40)
        md.harden_normals = False
    return o


def slab(name, w, h, r, t, mat, parent, loc=(0, 0, 0), bevel=0.0):
    pts = _outline(w, h, r); n = len(pts)
    verts = [(x, y, -t / 2) for x, y in pts] + [(x, y, t / 2) for x, y in pts]
    faces = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return _obj(name, verts, faces, mat, parent, loc, bevel=bevel)


def sheet(name, w, h, r, mat, parent, loc):
    """A flat rounded face with 0..1 UVs (screens, icon tiles)."""
    pts = _outline(w, h, r)
    o = _obj(name, [(x, y, 0) for x, y in pts], [tuple(range(len(pts)))], mat, parent, loc, smooth=False)
    uv = o.data.uv_layers.new()
    for i, (x, y) in enumerate(pts): uv.data[i].uv = (x / w + 0.5, y / h + 0.5)
    return o


def solid(name, color, rough, metal=0.0, coat=0.0, spec=0.5):
    if name not in _MATS or _MATS[name].name not in bpy.data.materials:
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
        b.inputs["Specular IOR Level"].default_value = spec; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.03
        _MATS[name] = m
    return _MATS[name]


def picture(path, glow=1.15, coat=1.0, rough=0.05):
    """A lit display or print: the picture glows by itself and the glass over it still catches reflections."""
    m = bpy.data.materials.new("pic_" + os.path.basename(path)); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links; b = nd["Principled BSDF"]
    t = nd.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True); t.extension = "EXTEND"
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.25; b.inputs["Coat Weight"].default_value = 0.0
    ln.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = glow
    return m


def make(name="phone", screen="home.png", loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, glow=1.15, frame=(0.36, 0.35, 0.33)):
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    root.location = loc; root.rotation_euler = rot; root.scale = (scale,) * 3
    titanium = solid(f"titanium{frame}", frame, 0.30, 1.0)
    black = solid("bezel", (0.003, 0.003, 0.004), 0.06, 0.0, 0.6)
    glass_black = solid("lens", (0.004, 0.005, 0.01), 0.02, 0.0, 1.0, 1.0)
    slab(name + "_frame", W, H, R, T, titanium, root, bevel=0.0021)
    slab(name + "_front", W - 0.0016, H - 0.0016, R - 0.0008, 0.0006, black, root, (0, 0, T / 2 + 0.0001), bevel=0.0002)
    sw, sh = W - 0.0050, H - 0.0050
    if screen:
        path = screen if os.path.isabs(screen) else os.path.join(TEX, screen)
        sheet(name + "_screen", sw, sh, R - 0.0025, picture(path, glow), root, (0, 0, T / 2 + 0.00055))
    else:
        sheet(name + "_screen", sw, sh, R - 0.0025, glass_black, root, (0, 0, T / 2 + 0.00055))
    slab(name + "_island", 0.0205, 0.0062, 0.0031, 0.0003, black, root, (0, H / 2 - 0.0085, T / 2 + 0.0007))
    slab(name + "_selfie", 0.0034, 0.0034, 0.0017, 0.0002, glass_black, root, (0.0062, H / 2 - 0.0085, T / 2 + 0.0009))
    for x, y, length in ((-W / 2, 0.030, 0.011), (-W / 2, 0.015, 0.011), (-W / 2, 0.048, 0.006), (W / 2, 0.022, 0.020)):
        slab(name + "_button", 0.0016, length, 0.0007, 0.0030, titanium, root, (x, y, 0), bevel=0.0006)
    back = solid("backglass", (0.16, 0.155, 0.15), 0.35, 0.0, 0.4)
    slab(name + "_back", W - 0.0020, H - 0.0020, R - 0.001, 0.0005, back, root, (0, 0, -T / 2 - 0.0001))
    slab(name + "_plate", 0.032, 0.033, 0.008, 0.0018, back, root, (W / 2 - 0.020, H / 2 - 0.021, -T / 2 - 0.0009), bevel=0.0006)
    for dx, dy in ((0.007, 0.0075), (0.007, -0.0075), (-0.0075, 0.0)):
        p = (W / 2 - 0.020 + dx, H / 2 - 0.021 + dy, -T / 2 - 0.0024)
        slab(name + "_ring", 0.0128, 0.0128, 0.0064, 0.0016, titanium, root, p, bevel=0.0004)
        slab(name + "_glass", 0.0100, 0.0100, 0.0050, 0.0004, glass_black, root, (p[0], p[1], p[2] - 0.0009))
    return root


def icon_tile(app, size=0.06, loc=(0, 0, 0), rot=(0, 0, 0), glow=0.9, name=None):
    """A 3D app icon: a thick rounded block with the real icon on its face (facing +Z, like the phone)."""
    name = name or "icon_" + app
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.location = loc; root.rotation_euler = rot
    side = solid("iconside", (0.55, 0.55, 0.57), 0.22, 1.0)
    r = size * 0.225
    slab(name + "_body", size, size, r, size * 0.16, side, root, bevel=size * 0.025)
    sheet(name + "_face", size * 0.985, size * 0.985, r * 0.985, picture(os.path.join(TEX, f"icon_{app}.png"), glow), root, (0, 0, size * 0.081))
    return root
