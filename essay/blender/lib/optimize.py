"""Render speed tricks borrowed from games and VFX, for Eevee on a small graphics card.
   optimize.merge_static(scene, action, seconds)   static batching: everything that never moves becomes a few big meshes
Used by animate.py. Nothing here changes how a picture looks; it changes how much work each drawing is."""
import bpy


def _state(o):
    return (tuple(round(v, 4) for row in o.matrix_world for v in row), o.hide_render)


def moving(scene, action, seconds, steps=24):
    """Play the whole picture without rendering and note everything that changes, shows, hides or is driven."""
    objs = list(scene.collection.all_objects)
    layer = bpy.context.view_layer
    first = None
    changed = set()
    for i in range(steps + 1):
        if action: action(seconds * i / steps, i / steps)
        layer.update()
        now = {o: _state(o) for o in objs}
        if first is None: first = now
        else: changed.update(o for o in objs if now[o] != first[o])
    for o in objs:
        if o.animation_data or (o.type == "MESH" and o.data.shape_keys) or any(m.type == "ARMATURE" for m in getattr(o, "modifiers", [])):
            changed.add(o)
        if o.type == "CURVE" and (o.data.animation_data or o.data.bevel_factor_end < 0.999):
            changed.add(o)                                                  # marker lines that draw themselves
    return changed


def merge_static(scene, action, seconds):
    """Join every mesh that never moves into one object per shading group. Returns (objects before, objects after)."""
    changed = moving(scene, action, seconds)
    before = len(scene.collection.all_objects)
    static = [o for o in scene.collection.all_objects
              if o.type in ("MESH", "CURVE", "FONT") and o not in changed and not o.hide_render and not o.children
              and not any(p in changed for p in _parents(o))]
    if len(static) < 8: return before, before
    if bpy.context.object and bpy.context.object.mode != "OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    for o in static: o.select_set(True)
    bpy.context.view_layer.objects.active = static[0]
    bpy.ops.object.make_single_user(object=True, obdata=True)
    bpy.ops.object.convert(target="MESH")                                    # applies bevels, text and curves
    static = [o for o in bpy.context.selected_objects if o.type == "MESH"]
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    # a few groups by place, so Eevee can still skip what the camera does not see
    groups = {}
    for o in static:
        p = o.matrix_world.translation
        groups.setdefault((int(p.x // 4), int(p.y // 4), int(p.z // 4)), []).append(o)
    for members in groups.values():
        if len(members) < 2: continue
        bpy.ops.object.select_all(action="DESELECT")
        for o in members: o.select_set(True)
        bpy.context.view_layer.objects.active = members[0]
        bpy.ops.object.join()
    bpy.context.view_layer.update()
    return before, len(scene.collection.all_objects)


def _parents(o):
    p = o.parent
    while p:
        yield p
        p = p.parent


def lod(scene, most=14000):
    """Level of detail: soil, pebbles and other dense meshes nobody can see are simplified (never the host)."""
    cut = 0
    done = {}
    for o in scene.collection.all_objects:
        if o.type != "MESH" or o.name.startswith("host_") or o.data.shape_keys or len(o.data.polygons) <= most:
            continue
        if o.data not in done:
            ratio = 0.06 if any(k in o.name for k in ("dirt", "pebbles", "soil")) else max(0.25, most / len(o.data.polygons))
            m = o.modifiers.new("lod", "DECIMATE"); m.ratio = ratio
            cut += int(len(o.data.polygons) * (1 - ratio)); done[o.data] = True
    return cut


def slim_textures(size=512):
    """Texture budget: the 2 GB card holds the set's textures at half size. The host, cards, screens and icons stay sharp."""
    n = 0
    for img in bpy.data.images:
        path = img.filepath.replace("\\", "/")
        if "videos-assets" not in path or "/apps/" in path or not img.size[0]:
            continue
        w, h = img.size
        target = size * 2 if path.lower().endswith(".hdr") else size
        if max(w, h) > target:
            k = target / max(w, h)
            img.scale(max(1, int(w * k)), max(1, int(h * k))); n += 1
    return n


def settings(scene):
    """Cheaper versions of the effects, at settings where the eye cannot tell on a phone."""
    ev = scene.eevee
    def put(target, name, value):
        try: setattr(target, name, value)
        except Exception: pass
    put(ev, "shadow_pool_size", "256")
    put(ev, "shadow_resolution_scale", 0.5)
    put(ev, "fast_gi_resolution", "4")
    put(ev, "volumetric_samples", 32)
    opts = getattr(ev, "ray_tracing_options", None)
    if opts: put(opts, "resolution_scale", "4")
    scene.render.image_settings.compression = 1                              # frames are temporary: write them fast
    scene.render.use_persistent_data = True


def prepare(scene, action, seconds):
    """Everything, in order, after a picture is built and before it is rendered."""
    settings(scene)
    cut = lod(scene)
    textures = slim_textures()
    before, after = merge_static(scene, action, seconds)
    return "objects %d -> %d, %d faces simplified, %d textures slimmed" % (before, after, cut, textures)
