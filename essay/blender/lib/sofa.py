"""Arthero-style one-seat sofa (the owner's furniture site, arthero.vercel.app, hero "pit sofa" modules, 9 Dec 2026).

Same build as the site's modular pieces: a dark recessed plinth on four short feet (no legs showing), a two-layer
fabric base with a seam between, wide square track arms, a back slab, a puffed seat cushion and a tilted pillow back
cushion, all in one chenille. Proportions come from the site's armchair modules (1.0 x 1.0 m, arms both sides),
lowered a little so the host's seated pose sits on the cushion.

    sofa.armchair((x, y), turn)        turn in radians, same sense as the host's mark (0 = facing the front camera)
"""
import math
import bmesh, bpy
from mathutils import Matrix, Vector

STYLE = dict(w=0.98, d=0.96, armH=0.58, armT=0.20, backH=0.76, backT=0.20, baseH=0.22, cushionH=0.17, radius=0.07)
STORM_GREY = (0.19, 0.205, 0.225)        # Arthero "Storm Grey" #8b9097, a shade deeper so it holds up under the loft lights


def chenille(color=STORM_GREY):
    """The site's chenille: very rough, soft sheen, a fine woven bump."""
    m = bpy.data.materials.new("chenille"); m.use_nodes = True
    nd, ln = m.node_tree.nodes, m.node_tree.links; b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = 0.95
    b.inputs["Sheen Weight"].default_value = 0.5; b.inputs["Sheen Roughness"].default_value = 0.5
    b.inputs["Sheen Tint"].default_value = (0.85, 0.87, 0.9, 1)
    tc = nd.new("ShaderNodeTexCoord")
    weave = nd.new("ShaderNodeTexWave"); weave.wave_type = "BANDS"; weave.inputs["Scale"].default_value = 160
    weave.inputs["Distortion"].default_value = 2.0; weave.inputs["Detail"].default_value = 3
    weave2 = nd.new("ShaderNodeTexWave"); weave2.wave_type = "BANDS"; weave2.bands_direction = "Y"; weave2.inputs["Scale"].default_value = 160
    noise = nd.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 70; noise.inputs["Detail"].default_value = 6
    mix = nd.new("ShaderNodeMath"); mix.operation = "MULTIPLY"
    mix2 = nd.new("ShaderNodeMath"); mix2.operation = "ADD"
    bump = nd.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25; bump.inputs["Distance"].default_value = 0.002
    for w in (weave, weave2, noise): ln.new(tc.outputs["Object"], w.inputs["Vector"])
    ln.new(weave.outputs["Fac"], mix.inputs[0]); ln.new(weave2.outputs["Fac"], mix.inputs[1])
    ln.new(mix.outputs[0], mix2.inputs[0]); ln.new(noise.outputs["Fac"], mix2.inputs[1])
    ln.new(mix2.outputs[0], bump.inputs["Height"]); ln.new(bump.outputs["Normal"], b.inputs["Normal"])
    # a touch of colour variation so the fabric is not flat
    var = nd.new("ShaderNodeMix"); var.data_type = "RGBA"; var.blend_type = "MULTIPLY"; var.inputs[0].default_value = 0.25
    big = nd.new("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = 6
    ln.new(tc.outputs["Object"], big.inputs["Vector"]); ln.new(big.outputs["Color"], var.inputs[7])
    var.inputs[6].default_value = (*color, 1); ln.new(var.outputs[2], b.inputs["Base Color"])
    return m


def dark():
    m = bpy.data.materials.new("plinth"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.012, 0.012, 0.014, 1); b.inputs["Roughness"].default_value = 0.55
    return m


def _rounded(sx, sy, sz, r, cuts=18, puff=0.0, pillow=False):
    """A rounded box (the site's RoundedBoxGeometry). puff raises the middle of the top face (seat cushion);
    pillow thins the edges towards the middle depth (back cushion, depth along y)."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    r = max(5e-4, min(r, hx - 1e-4, hy - 1e-4, hz - 1e-4))
    for v in bm.verts:
        p = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        inner = Vector((max(-hx + r, min(hx - r, p.x)), max(-hy + r, min(hy - r, p.y)), max(-hz + r, min(hz - r, p.z))))
        d = p - inner
        if d.length > 1e-9: p = inner + d.normalized() * r
        if puff:
            u = max(0.0, p.z / hz)
            p.z += puff * u * u * max(0.0, 1 - (p.x / hx) ** 2) * max(0.0, 1 - (p.y / hy) ** 2)
        if pillow:
            a, c = p.x / hx, p.z / hz
            u = math.sqrt(max(0.0, 1 - a ** 4)) * math.sqrt(max(0.0, 1 - c ** 4))
            p = Vector((p.x * (1 - 0.05 * c * c), p.y * (0.18 + 0.82 * u), p.z * (1 - 0.05 * a * a)))
        v.co = p
    me = bpy.data.meshes.new("sofa"); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    return me


def armchair(at, turn=0.0, color=STORM_GREY, name="arthero_armchair", s=STYLE):
    """One-seat Arthero piece standing on the floor at `at` (x, y), front facing the camera when turn is 0."""
    fab, blk = chenille(color), dark()
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    root.location = (at[0], at[1], 0.0); root.rotation_euler = (0, 0, turn)
    w, d = s["w"], s["d"]

    def part(me, m, loc, rot=None):
        me.materials.append(m); o = bpy.data.objects.new(name + "_part", me)
        bpy.context.scene.collection.objects.link(o); o.parent = root; o.location = loc
        if rot: o.rotation_euler = rot
        return o

    # plinth and feet: dark, set in from the edges so the sofa seems to float (the site's legless modules)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.026, radius2=0.03, depth=0.06)
            me = bpy.data.meshes.new("foot"); bm.to_mesh(me); bm.free()
            part(me, blk, (sx * (w / 2 - 0.1), sy * (d / 2 - 0.1), 0.03))
    part(_rounded(w - 0.1, d - 0.1, 0.06, 0.01, 4), blk, (0, 0, 0.08))
    # base: two stacked slabs with a hairline gap, like an upholstered seam
    lift = 0.11; slab = (s["baseH"] - lift - 0.006) / 2
    part(_rounded(w, d, slab, 0.025, 10), fab, (0, 0, lift + slab / 2))
    part(_rounded(w, d, slab, 0.025, 10), fab, (0, 0, s["baseH"] - slab / 2))
    # back slab (back of the piece is +y: away from the camera)
    bh = s["backH"] - s["baseH"]
    part(_rounded(w, s["backT"], bh, 0.07, 14), fab, (0, d / 2 - s["backT"] / 2, s["baseH"] + bh / 2))
    # track arms, from the back slab to the front edge
    front, back_in = -d / 2, d / 2 - s["backT"]
    ah = s["armH"] - s["baseH"]; alen = back_in - front
    for side in (-1, 1):
        part(_rounded(s["armT"], alen, ah, min(0.08, s["armT"] * 0.4), 14), fab,
             (side * (w / 2 - s["armT"] / 2), (front + back_in) / 2, s["baseH"] + ah / 2))
    # seat cushion between the arms, puffed on top
    sw = w - 2 * s["armT"]; sd = back_in - front
    rad = min(s["radius"] * 1.3, s["cushionH"] * 0.45)
    part(_rounded(sw - 0.014, sd - 0.014, s["cushionH"], rad, 20, puff=0.018), fab, (0, (front + back_in) / 2, s["baseH"] + s["cushionH"] / 2))
    # pillow back cushion, leaning back
    top = s["baseH"] + s["cushionH"]; ch = min(0.52, s["backH"] - top + 0.14)
    part(_rounded(sw - 0.04, 0.28, ch, 0.12, 20, pillow=True), fab,
         (0, back_in - 0.13, top + ch / 2 - 0.05), (-0.22, 0, 0))
    for o in [root, *root.children]:
        if o.type == "MESH":
            o.visible_shadow = True
    return root
