"""A more lifelike surface for a VRM host, applied after host.reshade(): skin that lets light in, with pores and uneven
sheen; wet eyes that catch the lights; woven cloth with creases; hair that is rough, not plastic."""
import bpy


def _noise(nd, ln, coords, scale, detail=3.0):
    n = nd.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
    ln.new(coords, n.inputs["Vector"]); return n.outputs["Fac"]


def _bump(nd, ln, height, strength, distance, below=None):
    b = nd.new("ShaderNodeBump"); b.inputs["Strength"].default_value = strength; b.inputs["Distance"].default_value = distance
    ln.new(height, b.inputs["Height"])
    if below is not None: ln.new(below, b.inputs["Normal"])
    return b.outputs["Normal"]


def _range(nd, ln, value, lo, hi):
    r = nd.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 0.3; r.inputs["From Max"].default_value = 0.7
    r.inputs["To Min"].default_value = lo; r.inputs["To Max"].default_value = hi
    ln.new(value, r.inputs["Value"]); return r.outputs["Result"]


def upgrade(host):
    done = set()
    for o in host.meshes:
        for slot in o.material_slots:
            m = slot.material
            if not m or m.name in done or not m.use_nodes: continue
            done.add(m.name)
            nd, ln = m.node_tree.nodes, m.node_tree.links
            b = next((n for n in nd if n.type == "BSDF_PRINCIPLED"), None)
            if b is None: continue
            tc = nd.new("ShaderNodeTexCoord").outputs["Object"]
            name = m.name
            if "Brow" in name or "Eyeline" in name or "Eyelash" in name:
                b.inputs["Roughness"].default_value = 1.0; b.inputs["Specular IOR Level"].default_value = 0.0
            elif "EyeWhite" in name or "EyeIris" in name:
                b.inputs["Roughness"].default_value = 0.18; b.inputs["Specular IOR Level"].default_value = 0.2
                b.inputs["Coat Weight"].default_value = 0.0; b.inputs["Coat Roughness"].default_value = 0.02
                b.inputs["Emission Strength"].default_value = 0.08
            elif "SKIN" in name:
                b.inputs["Subsurface Weight"].default_value = 0.35
                b.inputs["Subsurface Radius"].default_value = (1.0, 0.45, 0.25)
                b.inputs["Subsurface Scale"].default_value = 0.007
                b.inputs["Specular IOR Level"].default_value = 0.26
                ln.new(_range(nd, ln, _noise(nd, ln, tc, 55.0), 0.55, 0.74), b.inputs["Roughness"])
                fine = _bump(nd, ln, _noise(nd, ln, tc, 900.0), 0.30, 0.0007)
                ln.new(_bump(nd, ln, _noise(nd, ln, tc, 220.0), 0.18, 0.0012, fine), b.inputs["Normal"])
            elif "HAIR" in name or "Locs" in name:
                b.inputs["Roughness"].default_value = 0.62; b.inputs["Specular IOR Level"].default_value = 0.22
                ln.new(_bump(nd, ln, _noise(nd, ln, tc, 650.0, 2.0), 0.6, 0.0015), b.inputs["Normal"])
            elif "CLOTH" in name:
                denim = "Bottoms" in name
                b.inputs["Roughness"].default_value = 0.82
                b.inputs["Sheen Weight"].default_value = 0.04 if denim else 0.18; b.inputs["Sheen Roughness"].default_value = 0.5
                weave = _bump(nd, ln, _noise(nd, ln, tc, 1100.0 if denim else 800.0, 1.0), 0.45, 0.0009)
                creases = _bump(nd, ln, _noise(nd, ln, tc, 22.0, 2.0), 0.2, 0.014, weave)
                ln.new(_bump(nd, ln, _noise(nd, ln, tc, 7.0, 1.0), 0.12, 0.02, creases), b.inputs["Normal"])
