"""A rigged 3D host in Blender from a VRM avatar (v_me's CC0 VRoid models): import, re-shade for a look, pose by bone, drive the face.
The model is copied to assets/ so the project stands on its own. CC0 (VRoid Project): free to use, change and publish."""
import bpy, json, os, shutil, struct, tempfile
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))


def _vrm_json(path):
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n])


class Host:
    def __init__(self, name):
        path = name if name.endswith(".vrm") else os.path.join(HERE, "assets", name + ".vrm")
        name = os.path.splitext(os.path.basename(path))[0]
        meta = _vrm_json(path)
        before = set(bpy.data.objects)
        tmp = os.path.join(tempfile.gettempdir(), name + ".glb")
        shutil.copyfile(path, tmp)
        bpy.ops.import_scene.gltf(filepath=tmp)
        new = [o for o in bpy.data.objects if o not in before]
        for o in list(new):                                   # collider helpers and the importer's bone-shape meshes
            if o.type == "MESH" and not any(m.type == "ARMATURE" for m in o.modifiers):
                new.remove(o); bpy.data.objects.remove(o)
        self.arm = next(o for o in new if o.type == "ARMATURE")
        self.meshes = [o for o in new if o.type == "MESH"]
        for o in new:
            o.name = "host_" + o.name
        self.roots = [o for o in new if o.parent not in new]
        # face presets: blendShapeMaster binds (mesh index, morph index, weight 0..100)
        self.face = {}
        for g in meta["extensions"]["VRM"]["blendShapeMaster"]["blendShapeGroups"]:
            key = (g.get("presetName") or g.get("name") or "").lower()
            binds = []
            for b in g.get("binds", []):
                mesh_name = meta["meshes"][b["mesh"]]["name"]
                obj = next((o for o in self.meshes if o.data.name.startswith(mesh_name) or mesh_name in o.name), None)
                if obj and obj.data.shape_keys and b["index"] + 1 < len(obj.data.shape_keys.key_blocks):
                    binds.append((obj.data.shape_keys.key_blocks[b["index"] + 1], b["weight"] / 100))
            if binds:
                self.face[key] = binds
        self.rest = {pb.name: pb.bone.matrix_local.to_quaternion() for pb in self.arm.pose.bones}
        for pb in self.arm.pose.bones:
            pb.rotation_mode = "QUATERNION"

    def bone(self, short):
        for pb in self.arm.pose.bones:
            if pb.name.endswith(short):
                return pb
        raise KeyError(short)

    def head_of(self, short):
        return self.arm.matrix_world @ self.bone(short).bone.head_local

    def turn(self, pb, *turns):
        """Rotate a bone by (axis, angle) steps given in the model's own axes (applied in order), relative to its parent."""
        from mathutils import Quaternion
        q = Quaternion()
        for axis, angle in turns:
            q = Quaternion({"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[axis], angle) @ q
        r = self.rest[pb.name]
        pb.rotation_quaternion = r.inverted() @ q @ r

    def set_face(self, weights, frame):
        keys = {}
        for preset, binds in self.face.items():
            for kb, w in binds:
                keys[kb] = keys.get(kb, 0.0) + w * weights.get(preset, 0.0)
        for kb, v in keys.items():
            kb.value = max(0.0, min(1.0, v))
            kb.keyframe_insert("value", frame=frame)


def _texture(mat):
    if not mat.use_nodes:
        return None
    imgs = [n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
    return imgs[0].image if imgs else None


def reshade(host, style, tints, lift=0.0):
    """Keep each part's painted texture, but light it the way the look lights everything else."""
    for o in host.meshes:
        for slot in o.material_slots:
            old = slot.material
            img = _texture(old)
            if img is None:
                continue
            kind = next((k for k in ("SKIN", "HAIR", "CLOTH", "EYE", "FACE") if old.name.upper().endswith(k) or f"_{k}" in old.name.upper()), "CLOTH")
            tint = tints.get("Tops" if "Tops" in old.name else kind, (1, 1, 1))
            if "Mouth" in old.name:
                tint = tints.get("MOUTH", (1, 1, 1))
            m = bpy.data.materials.new(style + "_" + old.name)
            m.use_nodes = True
            nd, ln = m.node_tree.nodes, m.node_tree.links
            nd.remove(nd["Principled BSDF"])
            out = next(n for n in nd if n.type == "OUTPUT_MATERIAL")
            tex = nd.new("ShaderNodeTexImage"); tex.image = img
            mul = nd.new("ShaderNodeVectorMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = tint
            ln.new(tex.outputs["Color"], mul.inputs[0])
            flat_part = kind in ("EYE", "FACE")
            if style == "comic":
                d = nd.new("ShaderNodeBsdfDiffuse"); s2r = nd.new("ShaderNodeShaderToRGB"); bw = nd.new("ShaderNodeRGBToBW")
                ln.new(d.outputs[0], s2r.inputs[0]); ln.new(s2r.outputs[0], bw.inputs[0])
                lt = nd.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.0 if flat_part else 0.36
                ln.new(bw.outputs[0], lt.inputs[0])
                shade = nd.new("ShaderNodeVectorMath"); shade.operation = "MULTIPLY"; shade.inputs[1].default_value = (0.5, 0.36, 0.72)
                ln.new(mul.outputs[0], shade.inputs[0])
                mix = nd.new("ShaderNodeMix"); mix.data_type = "RGBA"
                ln.new(lt.outputs[0], mix.inputs[0]); ln.new(mul.outputs[0], mix.inputs[6]); ln.new(shade.outputs[0], mix.inputs[7])
                surf = nd.new("ShaderNodeEmission"); ln.new(mix.outputs[2], surf.inputs["Color"])
                shader = surf.outputs[0]
            else:
                b = nd.new("ShaderNodeBsdfPrincipled")
                ln.new(mul.outputs[0], b.inputs["Base Color"])
                b.inputs["Roughness"].default_value = 0.8 if "Locs" in old.name else {"SKIN": 0.55, "HAIR": 0.38, "CLOTH": 0.85, "EYE": 0.12, "FACE": 0.6}[kind]
                if kind == "SKIN":
                    b.inputs["Subsurface Weight"].default_value = 0.12; b.inputs["Subsurface Scale"].default_value = 0.012
                if kind == "SKIN" and lift:                    # deep skin under a warm sun: matt, and lifted a little
                    b.inputs["Roughness"].default_value = 0.8; b.inputs["Specular IOR Level"].default_value = 0.18
                    ln.new(mul.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = lift
                if kind == "EYE":                              # eyes stay readable in a dark scene
                    ln.new(mul.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.25
                if style == "clay" and kind != "EYE":           # modelling clay: matt, with thumbed unevenness
                    b.inputs["Roughness"].default_value = 0.66
                    tc = nd.new("ShaderNodeTexCoord"); height = nd.new("ShaderNodeBump"); fine = nd.new("ShaderNodeBump")
                    for bump, scale, strength, dist in ((height, 38, 0.55, 0.006), (fine, 260, 0.3, 0.0015)):
                        nz = nd.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 3
                        ln.new(tc.outputs["Object"], nz.inputs["Vector"]); ln.new(nz.outputs["Fac"], bump.inputs["Height"])
                        bump.inputs["Strength"].default_value = strength; bump.inputs["Distance"].default_value = dist
                    ln.new(height.outputs["Normal"], fine.inputs["Normal"]); ln.new(fine.outputs["Normal"], b.inputs["Normal"])
                elif kind == "CLOTH":
                    nz = nd.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 420
                    bp = nd.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; bp.inputs["Distance"].default_value = 0.002
                    tc = nd.new("ShaderNodeTexCoord"); ln.new(tc.outputs["Object"], nz.inputs["Vector"])
                    ln.new(nz.outputs["Fac"], bp.inputs["Height"]); ln.new(bp.outputs["Normal"], b.inputs["Normal"])
                shader = b.outputs[0]
            clear = nd.new("ShaderNodeBsdfTransparent"); amix = nd.new("ShaderNodeMixShader")
            cut = nd.new("ShaderNodeMath"); cut.operation = "GREATER_THAN"; cut.inputs[1].default_value = 0.35
            ln.new(tex.outputs["Alpha"], cut.inputs[0])
            ln.new(cut.outputs[0], amix.inputs[0]); ln.new(clear.outputs[0], amix.inputs[1]); ln.new(shader, amix.inputs[2])
            ln.new(amix.outputs[0], out.inputs["Surface"])
            slot.material = m


def outline(host, thickness, ink):
    """Comic ink line round the silhouette (not the face parts, which would turn muddy)."""
    for o in host.meshes:
        names = [s.material.name for s in o.material_slots if s.material]
        if any("FACE" in n or "EYE" in n for n in names):
            continue
        o.data.materials.append(ink)
        md = o.modifiers.new("ink", "SOLIDIFY")
        md.thickness = thickness; md.offset = 1.0; md.use_flip_normals = True; md.use_rim = False
        md.material_offset = len(o.data.materials) - 1
        md.material_offset_rim = md.material_offset
