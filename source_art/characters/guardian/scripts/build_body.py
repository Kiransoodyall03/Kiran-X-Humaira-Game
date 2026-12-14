"""Builds the shield-bearer base body with MPFB 2.0.18 in Blender 5.2.

    python -I source_art/characters/guardian/scripts/blender_run.py source_art/characters/guardian/scripts/build_body.py [--lookdev]

An East Asian man of about 32 with a strong infantry build (about 75 kg, crotch at 0.80 m), 1.750 m from the soles to
the crown, skinned to MPFB's game_engine rig (53 bones, "Root" at the origin as the pelvis's parent; at most 4 bone
weights per vertex, normalised). Three faces on one mesh: the basis is variant A, and shape keys variant_B and
variant_C hold the other two; the eyes, brows, lashes and teeth carry the same keys so they follow each face. All
three share one skull, so one helmet fits them. The rest pose is a T-pose matched to the UAL clip skeleton (arms level
along +-X, palms down, legs straight, fingers straight), so the UAL clips retarget with Overwrite Axis.

Writes, under source_art/characters/guardian/_cache/work/ (gitignored): body.blend, body_landmarks.json and the
Workbench previews/*.png. --lookdev also renders, in Cycles, previews/face_<A|B|C>_cycles.png (1.5 m, 85 mm lens,
front, 3/4 and profile, with the eye, brow and lash materials) and body_<front|side>_cycles.png, which take a few
minutes and are not byte-stable on the GPU. (Not "--cycles": the Cycles add-on reads the arguments after "--" too.) Everything else is deterministic; every run overwrites its outputs. Blender units are metres,
Z up, he faces -Y, his left is +X, origin at the feet.
"""
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gkit import geo, mpfb, preview  # noqa: E402

svc = mpfb.services()
import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Quaternion, Vector, geometry  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
from bl_ext.user_default.mpfb.entities.objectproperties import HumanObjectProperties as HOP  # noqa: E402

HS, T, A, O, CS = svc.HumanService, svc.TargetService, svc.AssetService, svc.ObjectService, svc.ClothesService
BLEND = os.path.join(geo.WORK, "body.blend")
LANDMARKS = os.path.join(geo.WORK, "body_landmarks.json")
PREVIEWS = os.path.join(geo.WORK, "previews")
UAL = os.path.join(geo.GUARDIAN, "_cache", "ual", "UAL1_Standard.glb")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
HEIGHT = 1.750
BODY = 13380  # hm08: vertices below this index are the body; the rest are helper geometry and joint cubes
NAVEL = 4121  # hm08 body vertex at the centre of the navel

# Age 0.5538 = 32 years (MakeHuman: 0.5 = 25, 1.0 = 90). Muscle 0.85 rather than 0.95, which ran the trapezius
# from the skull down (the neck targets in SHARED do the rest); the bulk comes from the waist, trunk and leg targets
# in SHARED, not from the weight macro, which also fattens the faces.
MACROS = dict(gender=1.0, age=0.5538, muscle=0.85, weight=0.65, proportions=0.5)
RACE = {"asian": 1.0, "caucasian": 0.0, "african": 0.0}  # MPFB never normalises race: keep the sum at 1


def both(name, weight):
    """A sided MPFB target on both sides (l- is his left, +X)."""
    return {"l-" + name: weight, "r-" + name: weight}


# Body and skull targets every face shares, so they land in the basis and the bones fit to them. Legs shortened to
# put the crotch at about 0.80 m (46 % of height), with the length given to the torso (torso-scale-vert) rather than
# to the height macro, which would also enlarge the head and lengthen the arms. Thicker waist, trunk, hips, thighs and
# calves: an infantryman of about 75 kg, not a V-tapered athlete. A shorter, wider skull (about 196 x 156 mm, index
# about 80, typical of East Asian men) that one helmet fits on all three faces. A firm under-chin and a taller chin
# (chin-height also moves the base of the throat, below the neck joint, so it can't differ between faces).
SHARED = {
    "upperlegs-height-decr": 0.17, "lowerlegs-height-decr": 0.17, "torso-scale-vert-incr": 0.43,
    "measure-waist-circ-incr": 0.6, "torso-scale-depth-incr": 0.45, "measure-calf-circ-incr": 0.15,
    # Broad shoulders, chest and back over the thick waist; thighs thick front to back rather than side to side, so
    # the inner thighs clear each other in the T-pose (hips-circ and a big thigh-circ made them overlap 12 cm deep;
    # upperleg-muscle 0.7 overlaps too)
    "measure-shoulder-dist-incr": 0.15, "torso-scale-horiz-incr": 0.2, "torso-muscle-pectoral-incr": 0.4,
    "torso-muscle-dorsi-incr": 0.15, "buttocks-volume-incr": 0.3, **both("upperarm-muscle-incr", 0.4),
    "measure-thigh-circ-incr": 0.15, **both("upperleg-muscle-incr", 0.5), **both("upperleg-scale-horiz-decr", 0.4),
    **both("upperleg-scale-depth-incr", 0.45),
    # No bull neck: muscle 0.85 and shoulder breadth in the deltoids (not shoulder-dist and dorsi, which pile up into
    # the neck) drop the trapezius away from the skull; a slightly longer neck helps. The column itself stays a strong
    # man's (about 0.38-0.40 m round): thinning it read lanky in review round 2
    "neck-scale-vert-incr": 0.15, "measure-neck-height-incr": 0.15, "measure-neck-circ-incr": 0.25,
    **both("upperarm-shoulder-muscle-incr", 0.3),
    **both("hand-fingers-diameter-incr", 0.4),  # the stock hands are slender for a spearman
    "head-back-scale-depth-decr": 0.52, "head-scale-horiz-incr": 0.32,
    "neck-double-decr": 0.5, "chin-height-incr": 0.3,
}
# Face target sets (MPFB detail targets, 0..1). Only head and face targets: shape keys can't move bones, and the
# skull must stay put so one helmet fits all three. A is the basis; B and C become shape keys.
FACE = {
    "A": {  # 30-35, lean and stern: square jaw, strong chin, lean cheeks, long narrow straight nose, thin lips
        "head-age-incr": 0.55,
        "chin-prominent-incr": 0.6, "chin-bones-incr": 0.4,
        **both("cheek-bones-incr", 0.4), **both("cheek-volume-decr", 0.5),
        "nose-scale-vert-incr": 0.3, "nose-scale-horiz-decr": 0.3, "nose-point-width-decr": 0.3,
        "nose-flaring-decr": 0.3,
        "mouth-upperlip-volume-decr": 0.3, "mouth-lowerlip-volume-decr": 0.1, "mouth-angles-down": 0.2,
        **both("eye-height2-decr", 0.3),
        "eyebrows-trans-down": 0.2,
        **both("ear-flap-decr", 0.4),
    },
    "B": {  # broad and heavy: the breadth is in the jaw, cheeks and cheekbones; flat nose, full lips, hooded eyes
        "head-age-incr": 0.4, "head-fat-incr": 0.35,  # widens the lower face as one mass; skull 2.7 mm (limit 3)
        # No chin-jaw-drop: it notches the jaw corner and creases the cheek (so does chin-width above about 0.6)
        "chin-width-incr": 0.6, "chin-bones-incr": 0.8,
        **both("cheek-bones-incr", 0.8), **both("cheek-volume-incr", 0.2),
        "nose-scale-horiz-incr": 0.35, "nose-flaring-incr": 0.35, "nose-nostrils-width-incr": 0.3,
        "nose-point-width-incr": 0.35, "nose-scale-vert-decr": 0.3, "nose-scale-depth-decr": 0.3,
        "mouth-lowerlip-volume-incr": 0.3, "mouth-upperlip-volume-incr": 0.2, "mouth-scale-horiz-incr": 0.4,
        **both("eye-scale-decr", 0.2), **both("eye-epicanthus-in", 0.6),  # big round eyes read childlike
        "eyebrows-trans-forward": 0.1,
        **both("ear-flap-incr", 0.2), **both("ear-lobe-incr", 0.2),
    },
    "C": {  # the camp's veteran, about 45: craggy, hooked drooping nose, folds, eye bags, hollow cheeks, thin mouth
        "head-age-incr": 0.65,
        "chin-prominent-incr": 0.5, "chin-triangle": 0.4, "chin-bones-decr": 0.3,
        **both("cheek-bones-incr", 0.6), **both("cheek-volume-decr", 0.6),
        "nose-hump-incr": 0.7, "nose-scale-vert-incr": 0.4, "nose-point-down": 0.5, "nose-width2-decr": 0.3,
        "mouth-laugh-lines-out": 0.65, "mouth-angles-down": 0.6,
        "mouth-upperlip-volume-decr": 0.6, "mouth-lowerlip-volume-decr": 0.4,
        **both("eye-bag-incr", 0.6), **both("eye-bag-height-incr", 0.5), **both("eye-corner2-down", 0.4),
        **both("eye-eyefold-down", 0.4), **both("eye-height2-decr", 0.2),
        "eyebrows-angle-down": 0.2,
        **both("ear-lobe-incr", 0.4),
    },
}
PARTS = {  # MPFB asset type -> MakeHuman system assets pack fragment (CC0)
    "eyes": "high-poly/high-poly.mhclo",
    "eyebrows": "eyebrow009/eyebrow009.mhclo",  # straight and thick; the old eyebrow012 was thin and arched
    "eyelashes": "eyelashes01/eyelashes01.mhclo",  # the pack's mildest; trimmed by trim_lashes()
    "teeth": "teeth_base/teeth_base.mhclo",  # decimated: only a glimpse shows between the closed lips
}
BROW_GAP = (0.0006, 0.0014)  # brow card vertices sit this far off the skin (m); the check allows 0.5-1.5 mm
LASH_KEEP = 0.6  # upper lashes keep this fraction of their length; the lower row is deleted
TEETH_TRIS = 1000
EYE_COLOUR = {"2c12f43b-1303-432c-b7ce-d78346baf2e6": "materials/brownlight.mhmat"}  # the pack's "brown" is oxblood
ARM = ("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")


def co(seq):
    """(N, 3) coordinates of mesh vertices or shape-key points."""
    a = np.empty(len(seq) * 3, np.float32)
    seq.foreach_get("co", a)
    return a.reshape(-1, 3).astype(np.float64)


def mix(obj):
    """The mesh with every shape key mixed in at its current value."""
    if not obj.data.shape_keys:
        return co(obj.data.vertices)
    kb = obj.shape_key_add(name="__mix", from_mix=True)
    a = co(kb.data)
    obj.shape_key_remove(kb)
    return a


def set_face(human, face):
    for kb in human.data.shape_keys.key_blocks[1:]:
        if not kb.name.startswith("$md"):
            kb.value = face.get(kb.name, 0.0)


def solve_height(human, target, tol=0.0002):
    """Bisects the height macro. The height curve has 5-7 mm steps, so a straight-line solve misses."""
    def height(value):
        HOP.set_value("height", value, entity_reference=human)
        T.reapply_macro_details(human)
        z = mix(human)[:BODY, 2]
        return float(z.max() - z.min())

    lo, hi = 0.0, 1.0
    assert height(lo) < target < height(hi), "target height is outside the macro range"
    for _ in range(40):
        mid = (lo + hi) / 2
        got = height(mid)
        if abs(got - target) < tol:
            break
        lo, hi = (mid, hi) if got < target else (lo, mid)
    return mid, got


def ual_rest():
    """World-space rest positions of the UAL clip skeleton's joints (bone heads), read from the clip glb."""
    bpy.ops.import_scene.gltf(filepath=UAL)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    pts = {("head" if b.name == "Head" else b.name): arm.matrix_world @ b.head_local for b in arm.data.bones}
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for action in list(bpy.data.actions):
        bpy.data.actions.remove(action)
    bpy.data.orphans_purge(do_recursive=True)
    return pts


def rest_match(rig, U):
    """Poses the rig so each arm, hand, finger and leg bone points as UAL's does at rest (head to child head), with
    the palm twisted to UAL's knuckle line. The feet keep their flat rest orientation. Spine, neck, head and
    clavicles stay as MPFB fitted them, so the face looks straight ahead."""
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    P, update = rig.pose.bones, bpy.context.view_layer.update

    def turn(pb, q):
        update()
        h = pb.head.copy()
        pb.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ pb.matrix
        update()

    def aim(bone, tip, want):
        update()
        turn(P[bone], (tip() - P[bone].head).rotation_difference(want))

    for s in ("l", "r"):
        for a, b in (("upperarm", "lowerarm"), ("lowerarm", "hand"), ("hand", "middle_01")):
            aim(f"{a}_{s}", lambda b=b: P[f"{b}_{s}"].head, U[f"{b}_{s}"] - U[f"{a}_{s}"])
        hand = P[f"hand_{s}"]
        update()
        axis = (P[f"middle_01_{s}"].head - hand.head).normalized()
        cur = P[f"pinky_01_{s}"].head - P[f"index_01_{s}"].head
        want = U[f"pinky_01_{s}"] - U[f"index_01_{s}"]
        cur, want = cur - axis * cur.dot(axis), want - axis * want.dot(axis)
        turn(hand, Quaternion(axis, cur.angle(want) * (1 if axis.dot(cur.cross(want)) > 0 else -1)))
        for f in ("thumb", "index", "middle", "ring", "pinky"):
            for i in (1, 2, 3):
                bone, child = f"{f}_0{i}_{s}", f"{f}_0{i + 1}_{s}"
                tip = (lambda c=child: P[c].head) if i < 3 else (lambda b=bone: P[b].tail)
                aim(bone, tip, U[child if i < 3 else f"{f}_04_leaf_{s}"] - U[bone])
        for a, b in (("thigh", "calf"), ("calf", "foot")):
            aim(f"{a}_{s}", lambda b=b: P[f"{b}_{s}"].head, U[f"{b}_{s}"] - U[f"{a}_{s}"])
        foot = P[f"foot_{s}"]
        update()
        foot.matrix = Matrix.Translation(foot.head) @ rig.data.bones[f"foot_{s}"].matrix_local.to_3x3().to_4x4()
        update()

    def level(a, b):
        return math.degrees(math.asin((P[b].head - P[a].head).normalized().z))

    report = {}
    for s in ("l", "r"):
        k = P[f"index_01_{s}"].head - P[f"pinky_01_{s}"].head  # palm down = knuckle line level
        report[s] = {"upperarm_deg": level(f"upperarm_{s}", f"lowerarm_{s}"),
                     "lowerarm_deg": level(f"lowerarm_{s}", f"hand_{s}"),
                     "palm_roll_deg": math.degrees(math.atan2(k.z, -k.y))}
    bpy.ops.object.mode_set(mode="OBJECT")
    return report


def posed(obj):
    """The mesh as the armature currently deforms it."""
    ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    a = co(ev.to_mesh().vertices)
    ev.to_mesh_clear()
    return a


def set_variant(meshes, v):
    for obj in meshes:
        for kb in obj.data.shape_keys.key_blocks[1:]:
            kb.value = 1.0 if kb.name == f"variant_{v}" else 0.0
    bpy.context.view_layer.update()


def write_shapes(obj, shapes):
    """Makes shapes["A"] the mesh and its Basis, with shapes["B"] / ["C"] as keys variant_B / variant_C."""
    if obj.data.shape_keys:
        obj.shape_key_clear()
    obj.data.vertices.foreach_set("co", shapes["A"].astype(np.float32).ravel())
    obj.data.update()
    obj.shape_key_add(name="Basis", from_mix=False)
    for v in ("B", "C"):
        kb = obj.shape_key_add(name=f"variant_{v}", from_mix=False)
        kb.data.foreach_set("co", shapes[v].astype(np.float32).ravel())
        kb.value = 0.0


def group_weights(obj):
    W = np.zeros((len(obj.data.vertices), len(obj.vertex_groups)), np.float32)
    for v in obj.data.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    return W, {g.name: g.index for g in obj.vertex_groups}


def edge_array(me):
    e = np.empty(len(me.edges) * 2, np.int32)
    me.edges.foreach_get("vertices", e)
    return e.reshape(-1, 2)


def islands(me):
    """Vertex index arrays of the mesh's connected parts (label propagation over the edges)."""
    e, label = edge_array(me), np.arange(len(me.vertices))
    while True:
        low, new = np.minimum(label[e[:, 0]], label[e[:, 1]]), label.copy()
        np.minimum.at(new, e[:, 0], low)
        np.minimum.at(new, e[:, 1], low)
        if (new == label).all():
            return [np.flatnonzero(label == k) for k in np.unique(label)]
        label = new


def trim_lashes(part, shapes, skin, keep):
    """Deletes the lower lash rows and shortens each upper lash toward its root to `keep` of its length: the pack's
    lashes read as mascara on a man. An upper card is a quad grid; its root row is the long boundary row nearest the
    skin (skin: BVH of the body, face A) and every vertex follows its column's root. Returns the trimmed shapes."""
    me, A = part.data, shapes["A"]
    faces_at = np.bincount([i for p in me.polygons for i in p.vertices], minlength=len(me.vertices))
    use = {}
    for p in me.polygons:
        for k in p.edge_keys:
            use[k] = use.get(k, 0) + 1
    nbr, border = {}, {}
    for (a, b), n in use.items():
        for d in (nbr, border) if n == 1 else (nbr,):
            d.setdefault(a, []).append(b)
            d.setdefault(b, []).append(a)
    drop, root = [], {}
    for side in (1, -1):
        upper, lower = sorted((g for g in islands(me) if A[g, 0].mean() * side > 0), key=lambda g: -A[g, 2].mean())
        drop.append(lower)
        rows = []
        for c in (i for i in upper if faces_at[i] == 1):  # the grid's corners; walk the border to the next corner
            for nxt in border[c]:
                row = [c, nxt]
                while faces_at[row[-1]] != 1:
                    row.append(next(v for v in border[row[-1]] if v != row[-2]))
                rows.append(row)
        longest = max(map(len, rows))
        base = min((r for r in rows if len(r) == longest),
                   key=lambda r: np.mean([skin.find_nearest(Vector(A[i]))[3] for i in r]))
        layer = list(base)
        root.update({i: i for i in base})
        while layer:  # breadth-first, row by row away from the roots: each vertex takes its column's root
            nxt = []
            for i in layer:
                for j in nbr[i]:
                    if j not in root:
                        root[j] = root[i]
                        nxt.append(j)
            layer = nxt
        assert all(int(i) in root for i in upper), "lash card is not a quad grid"
    idx = np.array(sorted(root))
    roots = np.array([root[i] for i in idx])
    kept = np.ones(len(A), bool)
    kept[np.concatenate(drop)] = False
    out = {}
    for v, P in shapes.items():
        P = P.copy()
        P[idx] = P[roots] + keep * (P[idx] - P[roots])
        out[v] = P[kept]
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.flatnonzero(~kept)], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    assert np.abs(co(me.vertices) - A[kept]).max() < 1e-6, "vertex order changed"
    return out


def settle(P, skin, gap):
    """Moves each point along the skin normal until it sits gap[0]..gap[1] m off the skin (skin: BVH of the body)."""
    P = P.copy()
    for _ in range(4):  # the nearest skin face can change after a move
        for i, p in enumerate(P):
            loc, n, _, _ = skin.find_nearest(Vector(p))
            d = (Vector(p) - loc).dot(n)
            if not gap[0] <= d <= gap[1]:
                P[i] = loc + n * min(max(d, gap[0]), gap[1])
    return P


def decimate(part, shapes, max_tris):
    """Collapse-decimates part, mirrored in X, to at most max_tris triangles. The mesh is face A; the B and C shapes
    follow each new vertex through its nearest original triangle. Returns the new shapes."""
    me = part.data
    me.calc_loop_triangles()
    tris = [tuple(t.vertices) for t in me.loop_triangles]
    tree = BVHTree.FromPolygons([tuple(c) for c in shapes["A"]], tris)
    mod = part.modifiers.new("decimate", "DECIMATE")
    mod.ratio, mod.use_symmetry, mod.symmetry_axis = 0.98 * max_tris / len(tris), True, "X"
    with bpy.context.temp_override(object=part):
        bpy.ops.object.modifier_move_to_index(modifier=mod.name, index=0)
        bpy.ops.object.modifier_apply(modifier=mod.name)
    assert sum(len(p.vertices) - 2 for p in me.polygons) <= max_tris
    out = {"A": co(me.vertices), "B": [], "C": []}
    for p in out["A"]:
        t = tris[tree.find_nearest(Vector(p))[2]]
        for v in ("B", "C"):
            out[v].append(geometry.barycentric_transform(Vector(p), *(Vector(shapes["A"][i]) for i in t),
                                                         *(Vector(shapes[v][i]) for i in t)))
    return {v: np.array(P, np.float64) for v, P in out.items()}


def tidy_weights(obj, rig, centres, radius, passes=20, keep=4):
    """Smooths the bone weights within radius of each centre, fading out to the edge (the T-pose creased the back of
    the armpit and the top of the shoulder), then keeps the `keep` largest bone weights of every vertex, normalised:
    a glTF skin carries 4."""
    W, gidx = group_weights(obj)
    bones = [b.name for b in rig.data.bones if b.use_deform and b.name in gidx]
    B = W[:, [gidx[b] for b in bones]].astype(np.float64)
    V, e = co(obj.data.vertices), edge_array(obj.data)
    d = np.min([np.linalg.norm(V - np.array(c), axis=1) for c in centres], axis=0)
    f = 0.5 * np.clip(1 - (d / radius) ** 2, 0, 1)[:, None] ** 2
    deg = np.bincount(e.ravel(), minlength=len(V))[:, None]
    for _ in range(passes):
        S = np.zeros_like(B)
        np.add.at(S, e[:, 0], B[e[:, 1]])
        np.add.at(S, e[:, 1], B[e[:, 0]])
        B += f * (S / deg - B)
    np.put_along_axis(B, np.argsort(-B, axis=1, kind="stable")[:, keep:], 0.0, axis=1)
    B /= B.sum(1, keepdims=True)
    for j, name in enumerate(bones):
        vg = obj.vertex_groups[name]
        vg.remove(list(range(len(V))))
        for i in np.flatnonzero(B[:, j]):
            vg.add([int(i)], float(B[i, j]), "REPLACE")


def r4(v):
    return [round(float(c), 4) for c in v]


def span(a):
    return [round(float(a.min()), 4), round(float(a.max()), 4)]


def hull_girth(p):
    """Tape-measure girth: perimeter of the 2D convex hull."""
    h = p[geometry.convex_hull_2d([tuple(q) for q in p])]
    return round(float(np.linalg.norm(h - np.roll(h, -1, axis=0), axis=1).sum()), 4)


def crossings(a, b, da, db, s):
    """Points where the edges a-b cross the level s of a per-vertex scalar (da, db at the ends)."""
    m = (np.minimum(da, db) < s) & (np.maximum(da, db) >= s)
    t = (s - da[m]) / (db[m] - da[m])
    return a[m] + (b[m] - a[m]) * t[:, None]


def measure(human, rig, parts, step=0.02):
    """Landmarks of the basis (variant A) in the T-pose rest, plus the variant displacement stats."""
    V = co(human.data.vertices)
    x, y, z = V.T
    W, gidx = group_weights(human)
    names = [b.name for b in rig.data.bones if b.name in gidx]
    dom = np.array(names)[W[:, [gidx[n] for n in names]].argmax(1)]
    head, mid = dom == "head", np.abs(x) < 1e-4
    arm = np.array([n.split("_")[0] in ARM for n in dom])
    group = {n: W[:, gidx[n]] > 0.5 for n in ("ears", "lips", "nippleTip")}
    side = {"L": x > 0, "R": x < 0}
    joint = {b.name: np.array(b.head_local) for b in rig.data.bones}

    def pick(mask, score):
        i = np.flatnonzero(mask)
        assert len(i), "empty landmark search"
        return V[i[np.argmax(score[i])]]

    pts = {"crown": V[np.argmax(z)], "nose_tip": pick(head & mid, -y)}
    pts["chin"] = pick(head & mid & (z < z[group["lips"]].min()), -y - z)  # most forward-and-down chin point
    eyes = co(parts["eyes"].data.vertices)
    for s, b in (("L", "l"), ("R", "r")):
        e = eyes[eyes[:, 0] > 0] if s == "L" else eyes[eyes[:, 0] < 0]
        c = (e.min(0) + e.max(0)) / 2
        r = np.hypot(e[:, 0] - c[0], e[:, 2] - c[2])
        # The eye mesh is a cap that ends a few mm behind the eyeball's centre: the centre is at its widest ring
        pts[f"eye_{s}"] = np.array([c[0], e[r > r.max() - 0.0003, 1].mean(), c[2]])
        pts[f"ear_{s}"] = V[group["ears"] & side[s]].mean(0)
        sh = joint[f"upperarm_{b}"]
        pts[f"shoulder_{s}"] = pick((np.abs(x - sh[0]) < 0.015) & (np.abs(y - sh[1]) < 0.03), z)
        pts[f"nipple_{s}"] = V[group["nippleTip"] & side[s]].mean(0)
        pts[f"knee_{s}"] = pick(side[s] & (np.abs(z - joint[f"calf_{b}"][2]) < 0.02), -y)
        pts[f"ankle_{s}"] = joint[f"foot_{b}"]
        foot = side[s] & np.isin(dom, (f"foot_{b}", f"ball_{b}"))
        pts[f"heel_{s}"], pts[f"toe_{s}"] = pick(foot, y), pick(foot, -y)
    neck = joint["neck_01"]
    near_neck = -np.abs(z - neck[2])
    pts["neck_front"], pts["neck_back"] = pick(mid & (y < neck[1]), near_neck), pick(mid & (y > neck[1]), near_neck)
    leg = np.array([n.split("_")[0] in ("thigh", "calf", "foot", "ball") for n in dom])
    pts["crotch"] = pick(mid & ~leg, -z)  # leg vertices only reach the midline where the thighs overlap
    # The hm08 navel is a dimple shallower than the groove between the abdominal muscles, so take it by index:
    # vertex 4121 is the centre of the navel's inner ring (hm08 body indices are the same for every MPFB human).
    pts["navel"] = V[NAVEL]

    edges = edge_array(human.data)
    keep = edges[~(arm[edges[:, 0]] & arm[edges[:, 1]])]
    a, b = V[keep[:, 0]], V[keep[:, 1]]
    crotch_z, rows = pts["crotch"][2], []
    for k in range(int(z.max() / step + 1e-9) + 1):
        level = max(k * step, 0.001)  # the soles lie on z = 0
        p = crossings(a, b, a[:, 2], b[:, 2], level)
        loops = [("C", p)] if level >= crotch_z else [("L", p[p[:, 0] > 0]), ("R", p[p[:, 0] < 0])]
        rows.append({"z": round(k * step, 3), "x": span(p[:, 0]), "y": span(p[:, 1]),
                     "loops": [{"side": s, "x": span(q[:, 0]), "y": span(q[:, 1]), "girth": hull_girth(q[:, :2])}
                               for s, q in loops if len(q) >= 3]})

    def cut(level, s=0):
        p = crossings(a, b, a[:, 2], b[:, 2], level)
        return p[p[:, 0] * s > 0] if s else p

    def extreme(f, lo, hi, s=0):
        """[girth, z] of the smallest (f=min) or largest (f=max) cut every 5 mm from lo to hi (s: leg side)."""
        return list(f((hull_girth(cut(lv, s)[:, :2]), round(float(lv), 3)) for lv in np.arange(lo, hi, 0.005)))

    nip_z = (pts["nipple_L"][2] + pts["nipple_R"][2]) / 2
    prop = {"crotch_height": round(float(crotch_z), 4), "crotch_pct_of_height": round(100 * crotch_z / HEIGHT, 1),
            "waist": extreme(min, crotch_z + 0.10, nip_z - 0.05), "navel_girth": hull_girth(cut(z[NAVEL])[:, :2]),
            "chest_at_nipples": hull_girth(cut(nip_z)[:, :2]), "hips": extreme(max, crotch_z, crotch_z + 0.15),
            "thigh": extreme(max, crotch_z - 0.08, crotch_z - 0.02, 1), "calf": extreme(max, 0.20, 0.45, 1),
            "neck_width": {f"chin{dz:+.2f}": round(float(np.ptp(cut(pts["chin"][2] + dz)[:, 0])), 4)
                           for dz in (0.02, -0.02, -0.04)},
            "neck_width_z1.50": round(float(np.ptp(cut(1.50)[:, 0])), 4),
            "arm_span": round(float(np.ptp(x)), 4), "heads_tall": round(float(HEIGHT / (z.max() - pts["chin"][2])), 2),
            "inner_thigh_gap": round(float(2 * x[dom == "thigh_l"].min()), 4)}
    # Hurtbox check (GUARDIAN_MODEL_SPEC: 0.32 m): the left arm turned rigidly down about the shoulder joint
    sh, fore = joint["upperarm_l"], side["L"] & arm & ~np.char.startswith(dom.astype(str), "upperarm")
    prop["fingertip_x_arms_down"] = {deg: round(float(sh[0] + ((V[fore] - sh) @ [math.cos(math.radians(deg)), 0,
                                                                                  math.sin(math.radians(deg))]).max()), 4)
                                     for deg in (75, 80, 85)}
    arm_edges = edges[arm[edges[:, 0]] & arm[edges[:, 1]]]
    a, b = V[arm_edges[:, 0]], V[arm_edges[:, 1]]
    arms = {}
    for s, n in (("L", "l"), ("R", "r")):
        sh, wr = joint[f"upperarm_{n}"], joint[f"hand_{n}"]
        d = (wr - sh) / np.linalg.norm(wr - sh)
        da, db, secs = (a - sh) @ d, (b - sh) @ d, []
        for k in range(int(np.linalg.norm(wr - sh) / step) + 1):
            p = crossings(a, b, da, db, k * step)
            secs.append({"s": round(k * step, 3), "centre": r4((p.min(0) + p.max(0)) / 2),
                         "half_y": round(float(np.ptp(p[:, 1]) / 2), 4), "half_z": round(float(np.ptp(p[:, 2]) / 2), 4)})
        arms[s] = {"shoulder": r4(sh), "wrist": r4(wr), "sections": secs}

    keys = human.data.shape_keys.key_blocks
    brow_top = co(parts["eyebrows"].data.vertices)[:, 2].max()
    ears = group["ears"]
    skull = head & ~ears & ((z >= brow_top + 0.005) | ((y >= y[ears].max()) & (z >= z[ears].min())))
    below = ~np.isin(dom, ("head", "neck_01"))
    polys = [tuple(p.vertices) for p in human.data.polygons]
    ez, ear_y = pts["eye_L"][2], y[ears].mean()
    disp, heads, gaps, signed, faces = {}, [], {}, {}, {}
    for v in ("A", "B", "C"):
        K = V if v == "A" else co(keys[f"variant_{v}"].data)
        kx, ky, kz = K.T
        heads.append(K[head])
        tree, gaps[v], signed[v] = BVHTree.FromPolygons([tuple(c) for c in K], polys), {}, {}
        for kind in ("eyebrows", "eyelashes"):  # the cards must sit on each face, not float off it or sink in
            me = parts[kind].data
            P = co(me.vertices) if v == "A" else co(me.shape_keys.key_blocks[f"variant_{v}"].data)
            sd = 1000 * np.array([(Vector(p) - loc).dot(n) for p in P for loc, n, _, _ in [tree.find_nearest(Vector(p))]])
            gaps[v][kind], signed[v][kind] = round(float(np.abs(sd).max()), 2), [round(float(sd.min()), 2),
                                                                                  round(float(sd.max()), 2)]
        # Head length glabella to back of the skull on the midline, breadth above the ears (ears left out)
        length = ky[mid & (kz > ez - 0.087)].max() - ky[mid & (np.abs(kz - ez - 0.018) < 0.01)].min()
        breadth = 2 * np.abs(kx[head & ~ears & (kz > ez - 0.037) & (kz < ez + 0.103)]).max()
        front = head & ~ears & (ky < ear_y)
        faces[v] = {"head_length_mm": round(1000 * float(length), 1), "head_breadth_mm": round(1000 * float(breadth), 1),
                    "cephalic_index": round(100 * float(breadth / length), 1),
                    **{f"face_width_{k}_mm": round(2000 * float(np.abs(kx[front & (np.abs(kz - h) < 0.004)]).max()), 1)
                       for k, h in (("cheekbones", ez - 0.02), ("mouth", kz[group["lips"]].mean()))}}
        if v == "A":
            continue
        d = np.linalg.norm(K - V, axis=1) * 1000
        disp[v] = {"below_neck_mm": round(float(d[below].max()), 3), "skull_mm": round(float(d[skull].max()), 3),
                   "skull_max_at": r4(V[skull][np.argmax(d[skull])]),
                   "neck_mm": round(float(d[dom == "neck_01"].max()), 3),
                   "face_mm": round(float(d[head & ~skull].max()), 3), "verts_moved": int((d > 0.1).sum())}
    allheads = np.concatenate(heads)
    noears = np.concatenate([h[~ears[head]] for h in heads])
    bw = W[:, [gidx[n] for n in names if rig.data.bones[n].use_deform]]
    return {
        "units": "m",
        "axes": {"up": "+Z", "forward": "-Y (he faces -Y; +Z in Godot)", "his_left": "+X"},
        "height": round(float(z.max() - z.min()), 4),
        "rest_pose": "T-pose matched to the UAL1 clip skeleton: arms level along +-X, palms down, legs straight, "
                     "feet flat, fingers straight; spine, neck and head as MPFB fitted them",
        "shape": "basis (variant A); variant_B and variant_C are shape keys",
        "bones": {bn.name: {"parent": bn.parent.name if bn.parent else None, "head": r4(bn.head_local),
                            "tail": r4(bn.tail_local)} for bn in rig.data.bones},
        "points": {k: r4(v) for k, v in pts.items()},
        "points_doc": "surface vertices, except eye_* (eyeball centres: x and z from the eye's bounding box, y from "
                      "the depth of its widest ring), ear_* (centroid of the ear), nipple_* "
                      "(centroid of the nipple tip), ankle_* (ankle joint = foot bone head); navel is hm08 vertex "
                      "4121 (centre of the navel); crotch is the lowest midline vertex; neck_front/back are "
                      "the front and back midline vertices nearest the neck_01 joint height; shoulder_* is the top "
                      "of the shoulder above the shoulder joint; chin is the most forward-and-down chin point; "
                      "knee_* is the front of the knee; heel_* / toe_* are the back / front of the foot",
        "torso_leg_sections": rows,
        "torso_leg_sections_doc": "horizontal cuts every 0.02 m (z = 0 is cut at 1 mm), arms left out (edges "
                                  "between two arm-weighted vertices); x, y = extents of the whole cut; loops = "
                                  "torso (C) above the crotch, each leg (L, R) below it; girth = tape measure "
                                  "(convex hull perimeter)",
        "arm_sections": arms,
        "arm_sections_doc": "cuts square to the shoulder-joint-to-wrist line every 0.02 m (s = distance from the "
                            "shoulder joint) through the arm-weighted surface; centre = middle of the cut's "
                            "bounding box; half_y, half_z = half its extent along Y and Z",
        "proportions": prop,
        "proportions_doc": "basis in the T-pose rest; girths are tape measures (convex hull of a horizontal cut, "
                           "arms left out) given as [girth, z] for the natural waist (smallest cut from crotch + "
                           "0.10 m to nipples - 0.05 m), hips (largest from the crotch to + 0.15 m), thigh (largest "
                           "of the left leg 0.02-0.08 m below the crotch) and calf (largest of the left leg at z "
                           "0.20-0.45 m); neck_width = x extent of the cut at the chin height +/- dz; heads_tall = "
                           "height / (crown - chin); neck_width_z1.50 = x extent of the cut at z 1.50 m; "
                           "fingertip_x_arms_down = farthest x of the left forearm and hand with the arm turned "
                           "rigidly down 75/80/85 degrees about the shoulder joint (the 0.32 m hurtbox check)",
        "head_bbox": {"min": r4(V[head].min(0)), "max": r4(V[head].max(0))},
        "head_bbox_all_variants": {"min": r4(allheads.min(0)), "max": r4(allheads.max(0))},
        "head_bbox_no_ears": {"min": r4(noears.min(0)), "max": r4(noears.max(0))},
        "head_doc": "vertices weighted most to the head bone; head_bbox_no_ears covers all three faces with the "
                    "'ears' vertex group left out (size the helmet bowl from it and give the ears their own "
                    "clearance)",
        "skull_and_face": faces,
        "skull_and_face_doc": "per face: head length (glabella, the most forward midline point 8-28 mm above the "
                              "eye centres, to the back of the skull on the midline) and breadth (widest point above "
                              "the ears, ears left out), cephalic index = 100 breadth / length; face widths at the "
                              "cheekbones (20 mm below the eye centres) and at the mouth (mean height of the lips), "
                              "in front of the ears",
        "weights": {"influences_per_vertex": np.bincount((bw > 0).sum(1)).tolist(),
                    "sum_range": [round(float(bw.sum(1).min()), 5), round(float(bw.sum(1).max()), 5)]},
        "weights_doc": "body bone weights: number of vertices with 0, 1, 2, ... bone influences, and the range of "
                       "the per-vertex sums; the eyes, brows, lashes and teeth are 100 % head",
        "variant_displacement": disp,
        "variant_displacement_doc": "largest vertex move of each key from the basis: below the neck = vertices "
                                    "weighted most to neither head nor neck_01; skull = head vertices above the "
                                    "brows (eyebrow top + 5 mm) or behind and above the ears, ears excluded",
        "part_gap_mm": gaps,
        "part_gap_doc": "largest distance from an eyebrow or eyelash vertex to the skin, per face",
        "part_signed_gap_mm": signed,
        "part_signed_gap_doc": "[min, max] signed distance from an eyebrow or eyelash vertex to the skin along the "
                               "skin normal, per face (negative = under the skin; lash roots sit at the lid margin)",
    }


t0 = time.time()
geo.reset_scene()
bpy.context.preferences.filepaths.save_version = 0  # no body.blend1 next to the output
U = ual_rest()

# 1. Body, face targets and the exact height (bisection on the height macro, measured on the body vertices)
macros = T.get_default_macro_info_dict()
macros.update(MACROS, race=dict(RACE))
human = HS.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True,
                        feet_on_ground=True, scale=0.1, macro_detail_dict=macros)  # scale 0.1 = metres
human.name = "guardian"  # MPFB names parts "<basemesh name up to the first dot>.<asset>"
targets = sorted({n for face in (SHARED, *FACE.values()) for n in face})
assert not any(SHARED.keys() & face.keys() for face in FACE.values()), "a face overrides a shared target"
T.bulk_load_targets(human, [{"target": n, "value": 0.0} for n in targets])
missing = [n for n in targets if n not in human.data.shape_keys.key_blocks]
assert not missing, f"targets that did not load: {missing}"
set_face(human, {**SHARED, **FACE["A"]})
macros["height"], mpfb_height = solve_height(human, HEIGHT)
human.data.transform(Matrix.Translation((0, 0, -O.get_lowest_point(human))), shape_keys=True)

# 2. Rig and parts (the rig first so the parts get weights), all fitted to face A
rig = HS.add_builtin_rig(human, "game_engine", import_weights=True)
parts = {}
for kind, fragment in PARTS.items():
    path = A.find_asset_absolute_path(fragment, kind)
    assert path, f"pack asset not found: {fragment}"
    parts[kind] = HS.add_mhclo_asset(path, human, asset_type=kind, subdiv_levels=0, material_type="GAMEENGINE",
                                     alternative_materials=EYE_COLOUR)
meshes = [human, *parts.values()]

# 3. The three faces as coordinate sets, every part refitted to each (ending on A), then bake and drop the helpers
shapes = {obj: {} for obj in meshes}
for v in ("B", "C", "A"):
    set_face(human, {**SHARED, **FACE[v]})
    shapes[human][v] = mix(human)[:BODY]
    for part in parts.values():
        CS.fit_clothes_to_human(part, human, set_parent=False)
        shapes[part][v] = co(part.data.vertices)
T.bake_targets(human)
assert np.abs(co(human.data.vertices)[:BODY] - shapes[human]["A"]).max() < 1e-6
bm = bmesh.new()
bm.from_mesh(human.data)
bmesh.ops.delete(bm, geom=[vert for vert in bm.verts if vert.index >= BODY], context="VERTS")
bm.to_mesh(human.data)
bm.free()
for g in [g for g in human.vertex_groups
          if g.name.startswith(("helper-", "joint-")) or g.name in ("HelperGeometry", "JointCubes")]:
    human.vertex_groups.remove(g)
for m in [m for m in human.modifiers if m.type == "MASK"]:
    human.modifiers.remove(m)
assert len(human.data.vertices) == BODY
# Parts per face: the lower lashes go and the upper ones shorten, every brow vertex settles 0.6-1.4 mm off that
# face's skin, the teeth drop to 1,000 triangles. Body weights: smoothed around the shoulders, 4 per vertex, before
# the T-pose deforms the mesh with them.
polys = [tuple(p.vertices) for p in human.data.polygons]
skin = {v: BVHTree.FromPolygons([tuple(c) for c in shapes[human][v]], polys) for v in ("A", "B", "C")}
lashes, brows, teeth = parts["eyelashes"], parts["eyebrows"], parts["teeth"]
shapes[lashes] = trim_lashes(lashes, shapes[lashes], skin["A"], LASH_KEEP)
shapes[brows] = {v: settle(P, skin[v], BROW_GAP) for v, P in shapes[brows].items()}
shapes[teeth] = decimate(teeth, shapes[teeth], TEETH_TRIS)
tidy_weights(human, rig, [rig.data.bones[f"upperarm_{s}"].head_local for s in "lr"], radius=0.18)
for obj in meshes:
    write_shapes(obj, shapes[obj])

# 4. T-pose rest: pose to UAL's rest, read every face through the deformation, make the pose the rest, write back
U_pelvis, U_thighs = U["pelvis"], (U["thigh_l"] + U["thigh_r"]) / 2
pose_report = rest_match(rig, U)
for side in pose_report.values():
    assert abs(side["upperarm_deg"]) < 0.5 and abs(side["lowerarm_deg"]) < 0.5 and abs(side["palm_roll_deg"]) < 1.0
posed_shapes = {obj: {} for obj in meshes}
for v in ("B", "C", "A"):
    set_variant(meshes, v)
    for obj in meshes:
        posed_shapes[obj][v] = posed(obj)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="POSE")
bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode="OBJECT")
for obj in meshes:
    write_shapes(obj, posed_shapes[obj])
    assert np.abs(posed(obj) - posed_shapes[obj]["A"]).max() < 1e-5, f"{obj.name} moves at rest"

# 5. Hips pivot as UAL's (same offset from the hip joints, scaled by hip height; the mesh doesn't move), then
#    ground the soles, scale to the exact height and put Root at the origin
bpy.ops.object.mode_set(mode="EDIT")
eb = rig.data.edit_bones
hips = (eb["thigh_l"].head + eb["thigh_r"].head) / 2
eb["pelvis"].head.y = hips.y + (U_pelvis.y - U_thighs.y) * eb["pelvis"].head.z / U_pelvis.z
bpy.ops.object.mode_set(mode="OBJECT")
z = co(human.data.vertices)[:, 2]
tpose_height = float(z.max() - z.min())
M = Matrix.Scale(HEIGHT / tpose_height, 4) @ Matrix.Translation((0, 0, -z.min()))
for obj in meshes:
    obj.data.transform(M, shape_keys=True)
rig.data.transform(M)
bpy.ops.object.mode_set(mode="EDIT")
root = rig.data.edit_bones["Root"]
length = root.length
root.head, root.tail, root.use_deform = (0, 0, 0), (0, length, 0), False
bpy.ops.object.mode_set(mode="OBJECT")

# 6. Names, material, checks
rig.name = rig.data.name = "guardian_rig"
human.name = human.data.name = "guardian_body"
for kind, part in parts.items():
    part.name = part.data.name = f"guardian_{kind}"
human.data.materials.clear()
human.data.materials.append(geo.material("skin"))
bones = rig.data.bones
assert len(bones) == 53 and [b.name for b in bones if b.parent is None] == ["Root"]
assert bones["pelvis"].parent.name == "Root" and Vector(bones["Root"].head_local).length < 1e-6
for obj in [rig, *meshes]:
    assert obj.matrix_world == Matrix.Identity(4), f"{obj.name} has an unapplied transform"
for obj in meshes:
    assert obj.parent == rig and [m.type for m in obj.modifiers] == ["ARMATURE"], (obj.name, obj.modifiers[:])
data = measure(human, rig, parts)
bm = bmesh.new()
bm.from_mesh(human.data)
mass = bm.calc_volume() * 1010  # the body is closed (sockets and mouth are pockets); density ~1010 kg/m3
bm.free()
data["build"] = {"macros": macros, "shared_targets": SHARED, "faces": FACE, "parts": PARTS,
                 "mpfb_height_before_tpose": round(mpfb_height, 5),
                 "tpose_height_before_scale": round(tpose_height, 5), "scale": round(HEIGHT / tpose_height, 5),
                 "mass_kg_estimate": round(mass, 1), "bmi_estimate": round(mass / HEIGHT ** 2, 1)}
assert abs(data["height"] - HEIGHT) < 0.0005, data["height"]
assert data["proportions"]["inner_thigh_gap"] > 0, "the inner thighs overlap in the T-pose"
for v, d in data["variant_displacement"].items():
    assert d["below_neck_mm"] < 1.0 and d["skull_mm"] <= 3.0, (v, d)
for v, g in data["part_signed_gap_mm"].items():
    assert 0.5 <= g["eyebrows"][0] and g["eyebrows"][1] <= 1.5, (v, g)
w = data["weights"]
assert len(w["influences_per_vertex"]) <= 5 and w["influences_per_vertex"][0] == 0, w
assert abs(w["sum_range"][0] - 1) < 1e-4 and abs(w["sum_range"][1] - 1) < 1e-4, w

os.makedirs(PREVIEWS, exist_ok=True)
with open(LANDMARKS, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=1)
for obj in meshes:
    obj.data.shape_keys.key_blocks[0].value = 0.0
set_variant(meshes, "A")
bpy.ops.wm.save_as_mainfile(filepath=BLEND, check_existing=False)

# 7. Previews (after the save, so no camera or line ends up in body.blend). Grey clay can't show the alpha of the
#    brow and lash cards (they render as solid strips), so they are left out; part_gap_mm checks their fit instead.
human.color = (0.62, 0.62, 0.62, 1)
parts["eyes"].color = (0.30, 0.30, 0.30, 1)
for kind in ("eyebrows", "eyelashes", "teeth"):
    parts[kind].hide_render = True
for view, yaw in (("front", 0), ("three_quarter", 45), ("side", 90), ("back", 180)):
    preview.turnaround(os.path.join(PREVIEWS, f"body_{view}.png"), yaw)
box = data["head_bbox"]
face_centre = Vector((0, (box["min"][1] + box["max"][1]) / 2, (data["points"]["crown"][2] + data["points"]["chin"][2]) / 2))
for v in ("A", "B", "C"):
    set_variant(meshes, v)
    preview.closeup(os.path.join(PREVIEWS, f"face_{v}.png"), face_centre, (0, 35), lens=110.0)
if "--lookdev" in ARGS:
    for kind in ("eyebrows", "eyelashes", "teeth"):
        parts[kind].hide_render = False
    for v in ("A", "B", "C"):
        set_variant(meshes, v)
        preview.closeup(os.path.join(PREVIEWS, f"face_{v}_cycles.png"), face_centre, (0, 35, 90), lens=85.0,
                        size=800, cycles=True)
    set_variant(meshes, "A")
    for view, yaw in (("front", 0), ("side", 90)):
        preview.turnaround(os.path.join(PREVIEWS, f"body_{view}_cycles.png"), yaw, cycles=True)

tris = {kind: sum(len(p.vertices) - 2 for p in obj.data.polygons) for kind, obj in [("body", human), *parts.items()]}
print("BODY tris", tris, "total", sum(tris.values()))
print("BODY height", data["height"], "m; MPFB rest", round(mpfb_height, 5), "-> T-pose", round(tpose_height, 5),
      "-> scaled by", round(HEIGHT / tpose_height, 5), "; height macro", round(macros["height"], 6),
      "; mass ~", data["build"]["mass_kg_estimate"], "kg, BMI ~", data["build"]["bmi_estimate"])
print("BODY proportions", data["proportions"])
print("BODY skull and faces", data["skull_and_face"])
print("BODY head bbox no ears", data["head_bbox_no_ears"], "all variants", data["head_bbox_all_variants"])
print("BODY eyes", data["points"]["eye_L"], data["points"]["eye_R"])
print("BODY weights", data["weights"])
print("BODY card gaps mm, signed [min, max]", data["part_signed_gap_mm"])
print("BODY part gaps mm", data["part_gap_mm"])
print("BODY bones", len(bones), [b.name for b in bones])
print("BODY pose", {s: {k: round(v, 3) for k, v in d.items()} for s, d in pose_report.items()})
print("BODY variants", data["variant_displacement"])
print("BODY points", data["points"])
print("BODY outputs", BLEND, LANDMARKS, PREVIEWS)
print("BODY done in", round(time.time() - t0, 1), "s")
