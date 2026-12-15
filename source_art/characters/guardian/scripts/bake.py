"""Textures the shield-bearer in Blender 5.2: unwraps every low (game) mesh, gives the high meshes procedural materials
per palette tag, and bakes high -> low in Cycles into shared texture sets, then gives each low its set's material.

    python -I source_art/characters/guardian/scripts/blender_run.py source_art/characters/guardian/scripts/bake.py [fast] [set ...]

Words, not "--" flags (Cycles parses the arguments after "--" too). Sets: armour, cloth, shield, staff, mirror (default:
all). "fast" bakes at a quarter of the size with few samples, to check seams and ray distances quickly. Every run
starts from the clay file, so a set left out stays clay; export_wip.py refuses a fast bake or one missing a set.

Sets (docs/GUARDIAN_MODEL_SPEC.md "Textures"): armour 2048² (helmet, cuirass and shoulder guards, skirt, their cords),
cloth 2048² (garments, shoes, knee ties), and 1024² for each prop. The body keeps its MakeHuman UVs and its skin
material (no high to bake from; skin comes later). Per set, three maps go to _cache/work/textures/ and into the saved
files: T_guardian_<set>_albedo (sRGB), _normal (OpenGL, tangent space) and _orm (R = AO, G = roughness, B = metallic,
the glTF / Godot layout).

How:
- Lows: n-gons triangulated (the glTF exporter drops tangents on meshes with n-gons; triangles keep the bake's and
  the game's tangent space the same). Faces sorted (classify): BURIED (inside a piece or under another layer of the
  set: nothing sees them), INNER (looking at the body / garments within INNER_REACH), OUTER.
- UVs: Smart UV Project (islands split at 60 deg), cut at a CELL world grid (long strips pack badly whole), island
  scale averaged across the set, inner islands at INNER_SCALE, buried at BURIED_SCALE, packed into one 0-1 tile.
  Prints each set's density in px/m (outer faces against the set's aim; every face must reach 512).
- Materials: every face of a high keeps its clay_<tag> slot; bake_<tag> replaces it, a procedural Principled-free
  emission shader: palette base colour with large calm value blocks (noise at metre scale), edge wear from a Bevel-
  node convexity mask (8-12 mm wide, so it survives the painterly filter), crevice darkening (iron: rust; bronze:
  dark patina) from a short-range AO node. The design notes are in docs/design/guardians/guardian_production_BRIEF.md
  ("Armour finish": dark blued iron, edges worn bright, rust only in crevices; gilt-bronze rims).
- Bake: the set's lows are joined into one temporary target (so the margin pass never paints over a neighbour) and
  every high is a source (Selected to Active, cage extrusion EXTRUDE, rays MAX_RAY); only the highs are rendered.
  Passes: EMIT white (coverage mask), NORMAL, AO (the body and, in the assembly, the other set's highs occlude it
  too), EMIT albedo, EMIT roughness/metallic. Texels no ray reached are filled by pull-push from the baked ones, so
  mipmaps carry island colours instead of black. The ORM is packed in numpy.
- Output: each low gets one material guardian_<set> (albedo, normal map, ORM wired for the glTF exporter: base colour,
  normal, metallic/roughness from the ORM's G/B, occlusion from its R through the glTF Material Output group).
  Saves _cache/work/assembly_baked.blend (from assembly.blend) and _cache/work/pieces/props_baked.blend (from
  props.blend), each with scene["guardian_bake"] (fast, sets, the source's mtime) for export_wip.py to check.
  assembly.blend and props.blend are only read.
Self-checks print "BAKE check" lines: UVs inside 0-1, no zero-area UV faces, density >= 512 px/m, and, sampled at
every visible face, under BAD_SHARE of the surface missed by the rays or baked with an inverted normal (a ray that
started inside the high); black AO is reported. A failure still saves, then exits 1.
"""
import json
import math
import os
import shutil
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gkit import geo, preview  # noqa: E402
from gkit.shapes import Checker  # noqa: E402

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FAST = "fast" in ARGS
check = Checker("bake")
T0 = time.time()

TEXTURES = os.path.join(geo.WORK, "textures")
ASSEMBLY, ASSEMBLY_BAKED = os.path.join(geo.WORK, "assembly.blend"), os.path.join(geo.WORK, "assembly_baked.blend")
PROPS, PROPS_BAKED = os.path.join(geo.PIECES, "props.blend"), os.path.join(geo.PIECES, "props_baked.blend")

# name: (file, size, which lows, density aim px/m for the outer faces; every face must reach 512)
SETS = {
    "armour": ("assembly", 2048, lambda o: o.get("piece") in ("helmet", "cuirass", "skirt"), 1024),
    "cloth": ("assembly", 2048, lambda o: o.get("piece") == "cloth", 512),
    "shield": ("props", 1024, lambda o: o.name == "props_shield_low", 512),
    "staff": ("props", 1024, lambda o: o.name == "props_staff_low", 512),
    "mirror": ("props", 1024, lambda o: o.name == "props_mirror_low", 512),
}
WANTED = [s for s in SETS if s in ARGS] or list(SETS)
EXTRUDE, MAX_RAY = 0.012, 0.03  # cage: lows pushed out 12 mm along their normals, rays up to 30 mm back in
INNER_REACH, INNER_SCALE = 0.08, 0.7  # faces looking at the body/garments within 8 cm: islands at 0.7x (half the texels)
BURIED_REACH, BURIED_SCALE = 0.05, 0.1  # faces inside a piece (see classify): islands at 0.1x
ENCLOSED_REACH = 1.5  # m: a face whose whole hemisphere is shut in by the set's lows this close is buried
# Of the visible surface: most that may miss or bake an inverted normal. Not 0: small faces where pieces butt into
# each other (the shield's grip ends against their mounts, the mirror's knob) start their cage rays inside the high;
# the first full bake measured armour 0.54%, cloth 0.47%, shield 1.33%, mirror 1.52%, staff 0%.
BAD_SHARE = 0.02
CELL, ISLAND_GAP = 0.35, 0.002  # UV islands cut at a 0.35 m world grid; gap between islands (4 px at 2048)
MARGIN = 16  # px of edge padding at 2048 (scaled with the size), so mipmaps don't bleed the background in
SAMPLES = {"NORMAL": 4, "AO": 64, "EMIT": 32}
if FAST:
    SAMPLES = {k: max(1, v // 8) for k, v in SAMPLES.items()}

# Per tag: base (linear RGB, from the palette), edge-wear colour, crevice colour, roughness base/edge/crevice,
# metallic base/crevice, how strongly edges wear (0-1), value-block noise amplitude.
P = geo.PALETTE
LOOK = {
    # Dark oiled/blued iron (brief "Armour finish"): low, blue-leaning metal colour and a satin roughness, so it
    # reads dark with a cold sheen instead of mirroring the sky; edges worn to bare bright steel; rust in crevices.
    "iron": dict(base=(0.11, 0.13, 0.17), edge=(0.50, 0.50, 0.52), crev=(0.20, 0.10, 0.05),
                 rough=(0.52, 0.30, 0.85), metal=(1.0, 0.0), wear=1.0, noise=0.18),
    "bronze": dict(base=P["bronze"], edge=(0.80, 0.62, 0.34), crev=(0.20, 0.14, 0.07),
                   rough=(0.32, 0.18, 0.60), metal=(1.0, 0.6), wear=0.8, noise=0.12),
    "leather": dict(base=P["leather"], edge=(0.42, 0.31, 0.21), crev=(0.13, 0.09, 0.06),
                    rough=(0.45, 0.60, 0.75), metal=(0.0, 0.0), wear=0.7, noise=0.15),
    "rope": dict(base=P["rope"], edge=(0.86, 0.81, 0.66), crev=(0.38, 0.33, 0.24),
                 rough=(0.90, 0.85, 0.95), metal=(0.0, 0.0), wear=0.4, noise=0.10),
    "cloth": dict(base=P["cloth"], edge=(0.29, 0.34, 0.40), crev=(0.12, 0.15, 0.19),
                  rough=(0.88, 0.85, 0.95), metal=(0.0, 0.0), wear=0.6, noise=0.12),
    "cloth2": dict(base=P["cloth2"], edge=(0.38, 0.40, 0.42), crev=(0.17, 0.18, 0.20),
                   rough=(0.88, 0.85, 0.95), metal=(0.0, 0.0), wear=0.6, noise=0.12),
    "wood": dict(base=P["wood"], edge=(0.52, 0.41, 0.29), crev=(0.17, 0.12, 0.08),
                 rough=(0.70, 0.60, 0.85), metal=(0.0, 0.0), wear=0.7, noise=0.15),
    "soot": dict(base=P["soot"], edge=(0.12, 0.10, 0.09), crev=(0.05, 0.045, 0.04),
                 rough=(0.92, 0.90, 0.95), metal=(0.0, 0.0), wear=0.3, noise=0.10),
    "skin": dict(base=P["skin"], edge=P["skin"], crev=(0.40, 0.28, 0.22),
                 rough=(0.55, 0.55, 0.65), metal=(0.0, 0.0), wear=0.0, noise=0.05),
}
assert set(LOOK) >= set(P), f"LOOK lacks {set(P) - set(LOOK)}"


# ---------------------------------------------------------------------------------------------------------- materials
def _node(nt, kind, loc=(0, 0), **inputs):
    n = nt.nodes.new(kind)
    n.location = loc
    for k, v in inputs.items():
        if hasattr(n, k):
            setattr(n, k, v)
        else:
            n.inputs[k].default_value = v
    return n


def _math(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation, n.use_clamp = op, clamp
    for i, x in enumerate((a, b)):
        if x is None:
            continue
        if isinstance(x, (int, float)):
            n.inputs[i].default_value = x
        else:
            nt.links.new(x, n.inputs[i])
    return n.outputs[0]


def _mix(nt, fac, a, b):
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "RGBA"
    for sock, x in (("Factor", fac), ("A", a), ("B", b)):
        s = n.inputs[sock] if sock == "Factor" else [i for i in n.inputs if i.name == sock and i.type == "RGBA"][0]
        if isinstance(x, tuple):
            s.default_value = (*x, 1.0) if len(x) == 3 else x
        elif isinstance(x, (int, float)):
            s.default_value = x
        else:
            nt.links.new(x, s)
    return [o for o in n.outputs if o.type == "RGBA"][0]


def _masks(nt, tag):
    """Edge (convex, worn) and crevice (occluded) masks, 0-1, plus a calm value-block noise around 0."""
    look = LOOK[tag]
    geo_n = _node(nt, "ShaderNodeNewGeometry")
    bevel = _node(nt, "ShaderNodeBevel", samples=8, Radius=0.010)
    dot = nt.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    nt.links.new(bevel.outputs["Normal"], dot.inputs[0])
    nt.links.new(geo_n.outputs["Normal"], dot.inputs[1])
    ao = _node(nt, "ShaderNodeAmbientOcclusion", samples=16, only_local=True, Distance=0.025)
    # Convexity: bevelled normal departs from the true normal at edges; occluded spots (inside corners) excluded.
    bend = _math(nt, "SUBTRACT", 1.0, dot.outputs["Value"])
    edge = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", bend, 18.0, clamp=True),
                 _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", ao.outputs["AO"], 0.75), 4.0, clamp=True), clamp=True)
    # Break the wear up so it isn't an even outline: large blotches let some edges stay dark.
    tex = _node(nt, "ShaderNodeTexCoord")
    blot = _node(nt, "ShaderNodeTexNoise", Scale=9.0, Detail=3.0, Roughness=0.6)
    nt.links.new(tex.outputs["Object"], blot.inputs["Vector"])
    blot_m = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", blot.outputs["Fac"], 0.35), 3.0, clamp=True)
    edge = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", edge, blot_m), look["wear"], clamp=True)
    crev = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", 0.85, ao.outputs["AO"]), 2.2, clamp=True)
    calm = _node(nt, "ShaderNodeTexNoise", Scale=3.0, Detail=1.5, Roughness=0.4)
    nt.links.new(tex.outputs["Object"], calm.inputs["Vector"])
    value = _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", calm.outputs["Fac"], 0.5), 2.0 * look["noise"])
    fine = _node(nt, "ShaderNodeTexNoise", Scale=140.0, Detail=4.0, Roughness=0.6)
    nt.links.new(tex.outputs["Object"], fine.inputs["Vector"])
    if tag == "wood":  # grain: long bands along the plank (Z), stretched by noise
        wave = _node(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="X", Scale=55.0, Distortion=6.0,
                     Detail=3.0)
        mapping = _node(nt, "ShaderNodeMapping")
        mapping.inputs["Scale"].default_value = (1.0, 1.0, 0.06)
        nt.links.new(tex.outputs["Object"], mapping.inputs["Vector"])
        nt.links.new(mapping.outputs["Vector"], wave.inputs["Vector"])
        value = _math(nt, "ADD", value, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", wave.outputs["Fac"], 0.5), 0.35))
    return edge, crev, value, fine.outputs["Fac"]


def bake_material(tag, kind):
    """bake_<tag>_<kind>: an emission shader giving the albedo (kind "albedo") or (0, roughness, metallic) ("rm")."""
    name = f"bake_{tag}_{kind}"
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    look = LOOK[tag]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = _node(nt, "ShaderNodeOutputMaterial", target="CYCLES")
    emit = _node(nt, "ShaderNodeEmission", Strength=1.0)
    nt.links.new(emit.outputs[0], out.inputs["Surface"])
    edge, crev, value, fine = _masks(nt, tag)
    if kind == "hit":
        emit.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        return mat
    if kind == "albedo":
        shade = _math(nt, "ADD", 1.0, value)
        base = _node(nt, "ShaderNodeRGB")
        base.outputs[0].default_value = (*look["base"], 1.0)
        scaled = nt.nodes.new("ShaderNodeVectorMath")
        scaled.operation = "SCALE"
        nt.links.new(base.outputs[0], scaled.inputs[0])
        nt.links.new(shade, scaled.inputs["Scale"])
        col = _mix(nt, crev, scaled.outputs[0], look["crev"])
        col = _mix(nt, edge, col, look["edge"])
        nt.links.new(col, emit.inputs["Color"])
    else:
        r0, r_edge, r_crev = look["rough"]
        rough = _math(nt, "ADD", r0, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", fine, 0.5), 0.12))
        rough = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", crev, r_crev - r0))
        rough = _math(nt, "ADD", rough, _math(nt, "MULTIPLY", edge, r_edge - r0), clamp=True)
        m0, m_crev = look["metal"]
        metal = _math(nt, "ADD", m0, _math(nt, "MULTIPLY", crev, m_crev - m0), clamp=True)
        comb = _node(nt, "ShaderNodeCombineColor")
        nt.links.new(rough, comb.inputs[1])
        nt.links.new(metal, comb.inputs[2])
        nt.links.new(comb.outputs[0], emit.inputs["Color"])
    return mat


def gltf_output_group():
    """The "glTF Material Output" node group the glTF exporter reads occlusion from."""
    ng = bpy.data.node_groups.get("glTF Material Output")
    if ng is None:
        ng = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
        ng.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
        ng.interface.new_socket("Thickness", in_out="INPUT", socket_type="NodeSocketFloat")
    return ng


def set_material(name, images):
    """guardian_<set>: albedo, normal and ORM images wired the way the glTF exporter maps them."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = _node(nt, "ShaderNodeOutputMaterial", (600, 0))
    bsdf = _node(nt, "ShaderNodeBsdfPrincipled", (300, 0))
    nt.links.new(bsdf.outputs[0], out.inputs["Surface"])
    tex = {}
    for i, (k, img) in enumerate(images.items()):
        t = _node(nt, "ShaderNodeTexImage", (-400, 300 - 300 * i))
        t.image = img
        tex[k] = t
    nt.links.new(tex["albedo"].outputs["Color"], bsdf.inputs["Base Color"])
    nmap = _node(nt, "ShaderNodeNormalMap", (0, -300))
    nt.links.new(tex["normal"].outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    sep = _node(nt, "ShaderNodeSeparateColor", (0, -600))
    nt.links.new(tex["orm"].outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    grp = nt.nodes.new("ShaderNodeGroup")
    grp.node_tree, grp.location = gltf_output_group(), (300, -600)
    nt.links.new(sep.outputs["Red"], grp.inputs["Occlusion"])
    return mat


# --------------------------------------------------------------------------------------------------------------- UVs
OUTER, INNER, BURIED = 0, 1, 2


def _tree(objs):
    """One BVH over the evaluated, world-space triangles of objs."""
    dg = bpy.context.evaluated_depsgraph_get()
    verts, tris = [], []
    for ob in objs:
        m = ob.evaluated_get(dg).to_mesh()
        base = len(verts)
        verts += [ob.matrix_world @ v.co for v in m.vertices]
        m.calc_loop_triangles()
        tris += [[base + i for i in t.vertices] for t in m.loop_triangles]
        ob.evaluated_get(dg).to_mesh_clear()
    return BVHTree.FromPolygons(verts, tris) if tris else None


def _fan(n, count=16):
    """count directions spread over the hemisphere around n (Fibonacci spiral, 6 deg above the surface at least)."""
    t = n.orthogonal().normalized()
    b = n.cross(t)
    out = []
    for i in range(count):
        z = 0.1 + 0.9 * (i + 0.5) / count
        r, a = math.sqrt(1 - z * z), i * 2.39996
        out.append((n * z + t * (r * math.cos(a)) + b * (r * math.sin(a))).normalized())
    return out


def classify(lows, under):
    """{low name: OUTER | INNER | BURIED per face}, from each face's centre:
    BURIED when a ray along the normal hits the back of the set's lows within BURIED_REACH (it starts inside something,
    or under another layer), or when every ray of a fan over its hemisphere hits the set's lows within ENCLOSED_REACH
    (nothing can see it: rim walls flush on the planks, faces inside the plank sandwich). Almost no texels for them.
    INNER when it hits `under` (body, garments) within INNER_REACH: plate backs, the helmet's inside, sleeve insides,
    seen only through gaps; they get INNER_SCALE. OUTER otherwise."""
    own, cover = _tree(lows), _tree(under)
    out = {}
    for o in lows:
        rot = o.matrix_world.to_3x3()
        kinds = []
        for p in o.data.polygons:
            n = (rot @ p.normal).normalized()
            centre = o.matrix_world @ p.center
            start = centre + n * 1e-4
            hit = own.ray_cast(start, n, BURIED_REACH)
            if (hit[0] is not None and hit[1].dot(n) > 0) or all(
                    own.ray_cast(start, d, ENCLOSED_REACH)[0] is not None for d in _fan(n)):
                kinds.append(BURIED)
            elif cover and cover.ray_cast(start, n, INNER_REACH)[0] is not None:
                kinds.append(INNER)
            else:
                kinds.append(OUTER)
        out[o.name] = kinds
    return out


def unwrap(lows, kinds):
    """One UV map per low, islands scaled evenly across the set (inner faces at INNER_SCALE, buried ones at
    BURIED_SCALE) and packed into one 0-1 tile."""
    bpy.ops.object.mode_set(mode="OBJECT") if bpy.context.object and bpy.context.object.mode != "OBJECT" else None
    for o in bpy.context.view_layer.objects:
        o.select_set(o in lows)
    bpy.context.view_layer.objects.active = lows[0]
    for o in lows:
        while o.data.uv_layers:
            o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.reveal()
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0, area_weight=0.0, correct_aspect=True,
                             scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    for o in lows:  # cut islands at a world grid: long thin strips (rims, rope, staff) pack badly whole
        uvl = o.data.uv_layers.active.data
        for p, kind in zip(o.data.polygons, kinds[o.name]):
            cell = [math.floor(v / CELL) for v in o.matrix_world @ p.center] + [kind]
            # any distinct offset splits them (the kind too, so a shrunk face never shares an island with a full one)
            shift = 3.0 * ((cell[0] * 7 + cell[1] * 13 + cell[2] * 31 + cell[3] * 101) % 997)
            for li in p.loop_indices:
                uvl[li].uv.x += shift
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    scale = {INNER: INNER_SCALE, BURIED: BURIED_SCALE}
    for o in lows:  # shrink inner and buried islands, each (cell) group about its own centre: shapes stay apart
        uvl = o.data.uv_layers.active.data
        groups = {}
        for p, kind in zip(o.data.polygons, kinds[o.name]):
            if kind != OUTER:
                key = (kind, math.floor(uvl[p.loop_indices[0]].uv.x / 3.0 + 0.5))
                groups.setdefault(key, []).extend(p.loop_indices)
        for (kind, _), loops in groups.items():
            c = sum((uvl[li].uv for li in loops), uvl[loops[0]].uv * 0) / len(loops)
            for li in loops:
                uvl[li].uv = c + (uvl[li].uv - c) * scale[kind]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, rotate_method="ANY", scale=True,
                            merge_overlap=False, margin_method="FRACTION", margin=ISLAND_GAP, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")


def density(lows, size, kinds):
    """Texel density (px/m) of the outer and the inner faces, sqrt(UV area / surface area) x size, and the UV coverage.
    Buried faces don't count."""
    uv_area = surf = 0.0
    part = {k: [0.0, 0.0] for k in (OUTER, INNER, BURIED)}
    degenerate = 0
    for o in lows:
        me = o.data
        uv = np.zeros(len(me.loops) * 2)
        me.uv_layers.active.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        for p, kind in zip(me.polygons, kinds[o.name]):
            idx = list(p.loop_indices)
            pts = uv[idx]
            x, y = pts[:, 0], pts[:, 1]
            a = 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))
            uv_area += a
            surf += p.area
            part[kind][0] += a
            part[kind][1] += p.area
            degenerate += a < 1e-10 and p.area > 1e-5  # slivers under 10 mm² can't show; Smart Project collapses some
        check(f"{o.name} UVs inside 0-1", uv.min() >= -1e-4 and uv.max() <= 1 + 1e-4,
              f"range {uv.min():.3f}..{uv.max():.3f}")
    check("no zero-area UV faces over 10 mm²", degenerate == 0, f"{degenerate} faces")
    px = {k: size * math.sqrt(a / s) if s else None for k, (a, s) in part.items()}
    print(f"BAKE faces: buried {part[BURIED][1] / surf:.1%} of the surface")
    return px[OUTER], px[INNER], uv_area


# -------------------------------------------------------------------------------------------------------------- bake
def new_image(name, size, non_color, fill):
    img = bpy.data.images.get(name)
    if img:
        bpy.data.images.remove(img)
    img = bpy.data.images.new(name, size, size, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "Non-Color" if non_color else "sRGB"
    img.generated_color = (*fill, 1.0)
    return img


def fill(px, mask):
    """Pull-push: every texel outside `mask` takes the average of the nearest baked texels (coarser and coarser), so
    the empty space carries island colours instead of black into the mipmaps."""
    levels = [(px * mask[..., None], mask.astype(np.float32))]
    while levels[-1][1].shape[0] > 1:
        c, w = levels[-1]
        h = c.shape[0] // 2
        c = c[:2 * h, :2 * h].reshape(h, 2, h, 2, -1).sum((1, 3))
        w = w[:2 * h, :2 * h].reshape(h, 2, h, 2).sum((1, 3))
        levels.append((c, w))
    col = levels[-1][0] / np.maximum(levels[-1][1], 1e-8)[..., None]
    for c, w in reversed(levels[:-1]):
        up = np.repeat(np.repeat(col, 2, 0), 2, 1)[:c.shape[0], :c.shape[1]]
        here = c / np.maximum(w, 1e-8)[..., None]
        col = np.where((w > 0)[..., None], here, up)
    return np.where(mask[..., None], px, col)


def bake_set(set_name, lows, size, kinds, extra):
    """Bakes the set's highs onto its lows. extra: objects that only occlude the AO (the body, the other set)."""
    sc = bpy.context.scene
    preview._cycles(sc, 16)
    sc.cycles.use_denoising = False
    prefs = bpy.context.preferences.addons["cycles"].preferences
    print(f"BAKE device {sc.cycles.device} {prefs.compute_device_type}", [d.name for d in prefs.devices if d.use])
    sc.render.bake.use_selected_to_active, sc.render.bake.use_cage = True, False
    sc.render.bake.cage_extrusion, sc.render.bake.max_ray_distance = EXTRUDE, MAX_RAY
    sc.render.bake.margin, sc.render.bake.margin_type = max(2, MARGIN * size // 2048), "EXTEND"
    sc.render.bake.use_clear = True
    sc.world.light_settings.distance = 0.15  # AO bake reach: crevices and plate overlaps, not the whole body

    highs = []
    for lo in lows:
        hi = bpy.data.objects.get(lo.name[:-4] + "_high")
        check(f"{lo.name} has a high", hi is not None)
        if hi:
            highs.append(hi)
    # Temporary target: copies of the lows joined (so one margin pass covers every island), modifiers applied.
    dg = bpy.context.evaluated_depsgraph_get()
    target_me = bpy.data.meshes.new(f"bake_target_{set_name}")
    import bmesh
    bm = bmesh.new()
    for lo in lows:
        m = lo.evaluated_get(dg).to_mesh()
        m.transform(lo.matrix_world)
        bm.from_mesh(m)
        lo.evaluated_get(dg).to_mesh_clear()
    bm.to_mesh(target_me)
    bm.free()
    target = bpy.data.objects.new(target_me.name, target_me)
    sc.collection.objects.link(target)
    target_me.materials.clear()
    tmat = bpy.data.materials.new(f"bake_target_{set_name}")
    tmat.use_nodes = True
    tnode = tmat.node_tree.nodes.new("ShaderNodeTexImage")
    tmat.node_tree.nodes.active = tnode
    target_me.materials.append(tmat)
    for p in target_me.polygons:
        p.material_index = 0
    # Only the highs may be hit: the lows sit on the highs' surfaces and would occlude the AO and the shader masks.
    render_state = {o.name: o.hide_render for o in bpy.data.objects}
    for ob in bpy.data.objects:
        ob.hide_render = ob not in highs and ob is not target
    for ob in highs:
        ob.hide_set(False)
    for attr in ("visible_diffuse", "visible_glossy", "visible_shadow", "visible_transmission",
                 "visible_volume_scatter"):
        setattr(target, attr, False)

    # High materials: remember the clay slots, swap per pass.
    clay = {hi.name: [m.name if m else None for m in hi.data.materials] for hi in highs}

    def use(kind):
        for hi in highs:
            for i, n in enumerate(clay[hi.name]):
                tag = n[len("clay_"):] if n and n.startswith("clay_") else "iron"
                hi.data.materials[i] = bake_material(tag, kind) if kind else bpy.data.materials.get(n)

    def run(kind, bake_type, img, occluders=()):
        for ob in occluders:
            ob.hide_render = False
        tnode.image = img
        for o in bpy.context.view_layer.objects:
            o.select_set(o in highs or o is target)
        bpy.context.view_layer.objects.active = target
        sc.cycles.samples = SAMPLES["EMIT" if bake_type == "EMIT" else bake_type]
        t = time.time()
        bpy.ops.object.bake(type=bake_type, normal_space="TANGENT", normal_r="POS_X", normal_g="POS_Y",
                            normal_b="POS_Z", margin=sc.render.bake.margin, use_selected_to_active=True,
                            cage_extrusion=EXTRUDE, max_ray_distance=MAX_RAY, target="IMAGE_TEXTURES")
        print(f"BAKE {set_name} {kind} {bake_type} {size}px {time.time() - t:.0f} s")
        for ob in occluders:
            ob.hide_render = True

    imgs = {
        "normal": new_image(f"T_guardian_{set_name}_normal", size, True, (0.5, 0.5, 1.0)),
        "ao": new_image(f"_ao_{set_name}", size, True, (1.0, 1.0, 1.0)),
        "albedo": new_image(f"T_guardian_{set_name}_albedo", size, False, (0.5, 0.5, 0.5)),
        "rm": new_image(f"_rm_{set_name}", size, True, (0.0, 0.5, 0.0)),
        "hit": new_image(f"_hit_{set_name}", size, True, (0.0, 0.0, 0.0)),
    }
    use("hit")
    run("hit", "EMIT", imgs["hit"])  # white wherever a ray found a high (plus the margin): the coverage mask
    use(None)
    run("normal", "NORMAL", imgs["normal"])
    run("ao", "AO", imgs["ao"], extra)
    use("albedo")
    run("albedo", "EMIT", imgs["albedo"])
    use("rm")
    run("rm", "EMIT", imgs["rm"])
    use(None)

    px = {k: np.array(img.pixels[:], dtype=np.float32).reshape(size, size, 4) for k, img in imgs.items()}
    mask = px["hit"][..., 0] > 0.5
    check_faces(set_name, lows, kinds, px, size)
    for k in ("normal", "ao", "albedo", "rm"):
        px[k] = fill(px[k], mask)
    imgs["normal"].pixels.foreach_set(px["normal"].ravel())
    imgs["albedo"].pixels.foreach_set(px["albedo"].ravel())
    orm = np.ones((size, size, 4), np.float32)
    orm[..., 0] = px["ao"][..., 0]
    orm[..., 1] = px["rm"][..., 1]
    orm[..., 2] = px["rm"][..., 2]
    orm_img = new_image(f"T_guardian_{set_name}_orm", size, True, (1.0, 1.0, 1.0))
    orm_img.pixels.foreach_set(orm.ravel())

    os.makedirs(TEXTURES, exist_ok=True)
    out = {}
    for key, img in (("albedo", imgs["albedo"]), ("normal", imgs["normal"]), ("orm", orm_img)):
        path = os.path.join(TEXTURES, f"T_guardian_{set_name}_{key}.png")
        img.filepath_raw, img.file_format = path, "PNG"
        img.save()
        img.pack()
        out[key] = img
    for k in ("ao", "rm", "hit"):
        bpy.data.images.remove(imgs[k])
    for name, hidden in render_state.items():
        bpy.data.objects[name].hide_render = hidden
    bpy.data.objects.remove(target, do_unlink=True)
    bpy.data.meshes.remove(target_me)
    bpy.data.materials.remove(tmat)
    return out


def check_faces(set_name, lows, kinds, px, size):
    """Samples the maps at the UV centre of every visible (not buried) face: share of surface, area-weighted, where
    the ray found no high, or the normal points into the surface (a ray started inside the high). Each must stay under
    BAD_SHARE. Black AO is reported, not checked: next to the body or under the other set it is real contact shadow."""
    total = 0.0
    bad = {"missed": 0.0, "AO black": 0.0, "normal inverted": 0.0, "flat normal": 0.0}
    for o in lows:
        uvl = o.data.uv_layers.active.data
        for p, kind in zip(o.data.polygons, kinds[o.name]):
            if kind == BURIED:
                continue
            u = sum(uvl[li].uv.x for li in p.loop_indices) / p.loop_total
            v = sum(uvl[li].uv.y for li in p.loop_indices) / p.loop_total
            y, x = min(size - 1, int(v * size)), min(size - 1, int(u * size))
            total += p.area
            bad["missed"] += p.area * (px["hit"][y, x, 0] < 0.5)
            bad["AO black"] += p.area * (px["ao"][y, x, 0] < 0.02)
            bad["normal inverted"] += p.area * (px["normal"][y, x, 2] < 0.5)
            bad["flat normal"] += p.area * bool(np.all(np.abs(px["normal"][y, x, :3] - [0.5, 0.5, 1.0]) < 0.004))
    print(f"BAKE {set_name} visible faces with black AO: {bad['AO black'] / total:.2%}")
    for k in ("missed", "normal inverted"):
        check(f"{set_name} visible faces: {k} < {BAD_SHARE:.0%}", bad[k] / total < BAD_SHARE, f"{bad[k] / total:.2%}")
    check(f"{set_name} normal map has detail", bad["flat normal"] / total < 0.98, f"{bad['flat normal'] / total:.0%} flat")


def give_material(lows, mat):
    for lo in lows:
        lo.data.materials.clear()
        lo.data.materials.append(mat)
        for p in lo.data.polygons:
            p.material_index = 0


# -------------------------------------------------------------------------------------------------------------- main
def run_file(src, dst, set_names):
    tmp = os.path.join(tempfile.mkdtemp(), os.path.basename(src))
    src_mtime = os.path.getmtime(src)
    shutil.copyfile(src, tmp)  # a copy: a build writing src at the same time can't be caught half-way
    bpy.ops.wm.open_mainfile(filepath=tmp)
    for img in bpy.data.images:  # "//" paths are relative to the original, not the copy
        if img.source == "FILE" and img.filepath.startswith("//"):
            img.filepath = bpy.path.abspath(img.filepath, start=os.path.dirname(src))
    import bmesh
    for name in set_names:
        _, size, pick, target = SETS[name]
        size = size // 4 if FAST else size
        lows = sorted((o for o in bpy.data.objects if o.type == "MESH" and o.get("level") == "low" and pick(o)),
                      key=lambda o: o.name)
        check(f"{name} has lows", bool(lows))
        if not lows:
            continue
        for lo in lows:  # n-gons: the glTF exporter drops tangents for them; triangles keep bake and game in one basis
            bm = bmesh.new()
            bm.from_mesh(lo.data)
            ngons = [f for f in bm.faces if len(f.verts) > 4]
            if ngons:
                bmesh.ops.triangulate(bm, faces=ngons)
                bm.to_mesh(lo.data)
            bm.free()
        under = [bpy.data.objects["guardian_body"]] if "guardian_body" in bpy.data.objects else []
        if name == "armour":  # the plates also cover the garments
            under += [o for o in bpy.data.objects if o.get("level") == "low" and o.get("piece") == "cloth"]
        kinds = classify(lows, under)
        unwrap(lows, kinds)
        outer_px, inner_px, cover = density(lows, SETS[name][1], kinds)
        floor_px = min(x for x in (outer_px, inner_px) if x)
        check(f"{name} texel density >= 512 px/m everywhere (at full size)", floor_px >= 512,
              f"outer {outer_px:.0f} px/m (aim {target}), inner {inner_px or 0:.0f} px/m, UV coverage {cover:.0%}")
        extra = []  # AO only: in the assembly the body and the other set's highs sit over / under this set
        if SETS[name][0] == "assembly":
            extra = [o for o in bpy.data.objects if o.get("level") == "high" and o.get("piece") != "props"
                     and not pick(bpy.data.objects.get(o.name[:-5] + "_low") or o)]
            extra += [bpy.data.objects[n] for n in ("guardian_body_culled",) if n in bpy.data.objects]
        images = bake_set(name, lows, size, kinds, extra)
        give_material(lows, set_material(f"guardian_{name}", images))
    # What export_wip.py checks before shipping this file: a full-size bake of every set, from this very source.
    bpy.context.scene["guardian_bake"] = json.dumps({"fast": FAST, "sets": set_names, "src_mtime": src_mtime})
    bpy.ops.wm.save_as_mainfile(filepath=dst, check_existing=False, compress=True)
    print("BAKE saved", dst)


asm = [s for s in WANTED if SETS[s][0] == "assembly"]
props = [s for s in WANTED if SETS[s][0] == "props"]
if asm:
    run_file(ASSEMBLY, ASSEMBLY_BAKED, asm)
if props:
    run_file(PROPS, PROPS_BAKED, props)
print(f"BAKE done in {time.time() - T0:.0f} s, {len(check.fails)} failed check(s)")
if check.fails:
    sys.exit(1)
