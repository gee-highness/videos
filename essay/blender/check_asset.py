"""Acceptance check for a delivered Blender asset. Run inside Blender:
   blender -b path/asset.blend --python essay/blender/check_asset.py -- assets/blender-requests/<name>.json
   (or with the bpy module: python check_asset.py <asset.blend> <spec.json>). Exit 0 = pass."""
import bpy, sys, json, os
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
if a and a[0].endswith(".blend"): bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0])); a = a[1:]
spec = json.load(open(a[0])); fails = []; ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), None if c else fails.append(m))
us = bpy.context.scene.unit_settings; ok(us.system == "METRIC" and abs(us.scale_length - 1.0) < 1e-6, f"units metric, scale 1.0 (got {us.system}, {us.scale_length})")
col = bpy.data.collections.get(spec["collection"]); ok(col is not None, f"collection '{spec['collection']}' exists")
if col:
    objs = [o for o in col.all_objects]; meshes = [o for o in objs if o.type == "MESH"]; ok(len(meshes) > 0, f"{len(meshes)} mesh objects")
    dg = bpy.context.evaluated_depsgraph_get(); lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3); tris = 0
    for o in meshes:
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); tris += len(me.loop_triangles)
        for v in me.vertices:
            w = e.matrix_world @ v.co; lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
        e.to_mesh_clear()
    d = hi - lo; t = spec["tolerance"]; want = spec["dims_m"]
    for i, k in enumerate("xyz"): ok(abs(d[i] - want[k]) <= want[k] * t, f"size {k}: {d[i]:.3f} m vs {want[k]} m (+/-{int(t*100)} percent)")
    ok(abs(lo.z) <= max(0.02, 0.01 * want["z"]), f"origin on the ground (min z = {lo.z:.3f})")
    cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2; ok(abs(cx) <= 0.05 * max(d.x, 0.01) and abs(cy) <= 0.05 * max(d.y, 0.01), f"footprint centred on the origin (centre {cx:.3f}, {cy:.3f})")
    ok(tris <= spec["max_tris"], f"triangles {tris:,} <= {spec['max_tris']:,}")
    bad = [o.name for o in meshes if not o.data.materials or any(m is None for m in o.data.materials)]; ok(not bad, f"every mesh has a material (missing: {bad[:5]})")
    flat = [m.name for o in meshes for m in o.data.materials if m and m.use_nodes and not any(n.type in ("TEX_IMAGE", "TEX_NOISE", "TEX_VORONOI", "TEX_BRICK", "TEX_WAVE", "TEX_MUSGRAVE", "BUMP", "NORMAL_MAP", "TEX_GRADIENT", "TEX_MAGIC", "GROUP") for n in m.node_tree.nodes) and not any(n.type == "EMISSION" for n in m.node_tree.nodes)]
    ok(len(set(flat)) <= max(1, len({m.name for o in meshes for m in o.data.materials if m}) // 4), f"materials have texture or procedural detail (flat: {sorted(set(flat))[:5]})")
    sc = [o.name for o in meshes if any(abs(s - 1) > 1e-3 for s in o.scale) and o.parent is None]; ok(not sc, f"scale applied on root meshes (unapplied: {sc[:5]})")
    imgs = [i for i in bpy.data.images if i.source == "FILE" and i.filepath and not i.packed_file and i.users]; ok(not imgs, f"textures packed (unpacked: {[i.name for i in imgs][:5]})")
    out = [o.name for o in bpy.context.scene.objects if o.type == "MESH" and o not in meshes]; ok(not out, f"no stray meshes outside the collection ({out[:5]})")
print("RESULT", "FAIL" if fails else "PASS"); sys.exit(1 if fails else 0)
