"""Assembles the shield-bearer in Blender 5.2: the body (a copy, from body.blend) and every kit piece (helmet, cuirass
with shoulder guards, bell skirt, garments, props) in one scene, fit-checked in the T-pose and a carry pose, with the
body faces hidden under the costume deleted, saved to _cache/work/assembly.blend, and clay-review renders.

    python -I source_art/characters/guardian/scripts/blender_run.py source_art/characters/guardian/scripts/assemble.py [norender]
    python -I source_art/characters/guardian/scripts/blender_run.py source_art/characters/guardian/scripts/assemble.py cycles

Words, not "--" flags: Blender's Cycles add-on parses the arguments after "--" too and stops on "--cycles".
- (none): build, fit check, cull, budget, hurtbox, save, Workbench clay renders (turnarounds, culling check,
  silhouette, 155 px and 44 px fog next to round 1). About 10 minutes.
- norender: the same without the renders.
- cycles: opens the saved assembly.blend (never writes it) and renders the Cycles clay close-ups (1.5 m, faces A/B/C)
  and the 4 m A/B/C lineup, and the sheets next to Kiran's Demon's Souls reference shots (docs/design/guardians/refs,
  local only). About 10 minutes.

Targets: docs/design/guardians/SHIELDBEARER_KIT.md (kit table budgets, rules), docs/GUARDIAN_MODEL_SPEC.md (25-40k
triangles body + costume, 0.32 m hurtbox, bones, sockets), the brief's clay review (turnaround on a 1.70 m grid line,
Cycles clay at 1.5 m and 4 m next to the references, silhouette / 155 px / 30 m fog re-tests with the round-1 render
functions of docs/design/heroine/kit/build.py) and the kit stage's clearance contract.

Poses. T-pose = the rig's rest. Carry pose (review round 1; the old 80 deg straight-arm drop pushed the arms into the
cuirass): CARRY gives per arm, in rest armature space, the upper arm's drop (about Y), forward swing (about X) and
twist, and the elbow bend; the fingers curl CURL deg round a grip and the thumb closes over them; the right wrist turns
so the fist's knuckle line is vertical (the staff runs straight through it). Left: the arm hangs forward and out, the
forearm turned palm-in, the shield's grip bar in the fist (grip point: GRIP_OFF from the middle finger's root in the
hand's frame), upright, turned about Z to the knuckle line. Right: forearm forward, fist at chest height, the staff
upright through the fist with its foot on the ground (the hand holds it about 0.42 m above its rope grip). The chest
mirror sits at the cuirass's mirror_point facing mirror_normal. scripts/actors/guardian_showcase.gd still has the old
80 deg drop: it needs the same values (reported, not changed here: outside this stage). In assembly.blend the rig carries two
actions, guardian_t_pose and guardian_carry_pose (one slot each, frame 1): assign one to guardian_rig's animation data
to switch poses (rig["poses"] says the same). The file is saved in the T-pose with guardian_t_pose assigned.

Scene. Collections: "low" (game meshes), "high" (bake source / clay), "body" (guardian_body_culled, eyes, brows,
lashes, teeth, guardian_rig) and "body_full" (the uncut guardian_body, hidden). Garments (bone "skin") deform through
an Armature modifier on guardian_rig; their highs get the lows' weights (Data Transfer, nearest face interpolated, 4
influences, normalised). Rigid pieces are bone-parented: obj["bone"] when the rig has it, else chain_parent, else
skirt plates / skirt cord -> pelvis, neck guard and chin cord ends -> head, shield_L -> hand_l, weapon_R -> hand_r,
mirror_chest -> spine_03 (the chain and plate bones come at the rig step; obj["pivot"] / obj["chain"] are kept).

Fit check (faces A, B, C; both poses; lows, and highs subsampled): the clearance contract pairs as nearest-surface
distances, plus penetration counts (intersecting triangle pairs, BVHTree.overlap) between every pair of pieces.
Contract numbers are T-pose rest numbers and are checks; the carry-pose numbers are reported (the costume is rigid or
skinned, and the arm skin itself folds into the torso there). Culling: a body face is deleted when no ray from it
(its corners and centre, 1.5 mm off the skin, 200 directions between 60 deg below and 60 deg above the horizon,
grazing rays under 3 deg left out) escapes past the body and the costume lows (props left out) in either pose and any
face, after keeping everything within 40 mm of a visible spot (the collar, cuffs, ankles, helmet rim and face
openings). Rebuild 2026-12-13 (Kiran's 2026-12-12 contract): the skirt's inside >= 40 mm off the hakama at z 0.80-0.95
(skin > skirt there reported, kit about 50-55 mm); the skirt >= 6 mm off the hakama billow (z 0.42-0.62) in both poses;
the shoulder guards >= 6 mm off the sleeve and the cuirass in both poses (the old 20 mm armhole-rim rule is gone);
hem reveal (hem_reveal): from the side at 4 m >= 60 mm of hakama below the hem, its widest point >= 25 mm outside the
knee tie (clay_hem_reveal_4m.png); stride (stride): thighs +-30 deg, every skirt plate swung <= 15 deg about its
pivot clears the posed hakama by >= 6 mm. Self-checks print "ASSEMBLE check" lines; a failure still saves and renders, then exits 1.
body.blend and the piece files are only read. Blender metres, Z up, faces -Y.
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gkit import geo, preview  # noqa: E402
from gkit.preview import close_tiles, png, save_png, show  # noqa: E402
from gkit.shapes import Checker  # noqa: E402

import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
check = Checker("assemble")
preview.COLOR_TYPE = "MATERIAL"
T0 = time.time()

BODY_BLEND = os.path.join(geo.WORK, "body.blend")
ASSEMBLY = os.path.join(geo.WORK, "assembly.blend")
PIECE_FILES = ("helmet", "cuirass", "skirt", "cloth", "props")
EXTRAS = ("guardian_eyes", "guardian_eyebrows", "guardian_eyelashes", "guardian_teeth")
DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(geo.GUARDIAN))), "docs")
GDOCS = os.path.join(DOCS, "design", "guardians")
REFS = os.path.join(GDOCS, "refs")
VARIANTS = {"A": None, "B": "variant_B", "C": "variant_C"}
POSES = ("rest", "carry")

# Carry pose (degrees, rest armature space): upper arm drop, forward swing, twist about the arm; elbow bend.
# build_cuirass.CARRY carves the armholes for the same values.
CARRY = {"l": (62.0, 30.0, 90.0, 40.0), "r": (64.0, 10.0, 0.0, 90.0)}
CURL, THUMB = 75.0, (15.0, 35.0, 35.0)  # finger curl per joint (x1, x1.1, x0.8); thumb joints about X
GRIP_OFF = (0.010, 0.0, -0.024)  # grip point from middle_01's head in the hand's rest frame (x mirrored on the right)
STAFF_GRIP_Z = 0.80  # the staff's origin (its rope grip) height: its foot (0.80 below) stands on the ground
# Pieces for the penetration table: group -> object name prefixes (lows; highs swap the suffix).
GROUPS = {"body": ("guardian_body",), "helmet": ("helmet_",), "cuirass": ("cuirass_shell",),
          "ties": ("cuirass_tie",), "guard_l": ("cuirass_shoulder_l",), "guard_r": ("cuirass_shoulder_r",),
          "skirt": ("skirt_",), "kinu": ("cloth_kinu",), "hakama": ("cloth_hakama",), "wraps": ("cloth_legwraps",),
          "shoes": ("cloth_shoes",), "kneeties": ("cloth_kneeties", "cloth_tieend"), "mirror": ("props_mirror",),
          "shield": ("props_shield",), "staff": ("props_staff",)}
PROPS = ("mirror", "shield", "staff")
GARMENTS = ("kinu", "hakama", "wraps", "shoes", "kneeties")
# Contacts the design makes on purpose: a tie binds the trousers; the mirror's loop runs through the band's holes.
DESIGNED = {("hakama", "kneeties"), ("wraps", "kneeties"), ("cuirass", "mirror"), ("cuirass", "ties")}
# (the ties' and the mirror's cords pass through holes in the cuirass; the knee ties bind the trousers and the wraps)
# Kit table: piece -> (groups, low budget).
# Fix round 2 (numbers the kit allows a script to move, stated here for Kiran): the cuirass + ties and the shoulder
# guards share one 6000 pool (build_cuirass.py: the guards need the carry arcs), the garments 8800 (build_cloth.py:
# the kinu band reaches under the armholes), paid for by the body cut below (teeth, eyes, ears, neck), checked <= 13000.
KIT = (("body (culled) + eyes, brows, lashes, teeth", ("body", "extras"), 13000),
       ("helmet", ("helmet",), 4500), ("cuirass + ties + shoulder guards x2", ("cuirass", "ties", "guard_l", "guard_r"), 6000),
       ("bell skirt", ("skirt",), 3000), ("garments", GARMENTS, 8800))
PROP_BUDGET = {"shield": 3000, "staff": 1000, "mirror": 1500}
SK_MIN, SK_MAX, HURTBOX = 25000, 40000, 0.32

# Culling.
N_DIRS, ELEV, GRAZE, LIFT, MARGIN = 200, 60.0, 0.05, 0.0015, 0.020
ANKLE_MARGIN = 0.022  # review rb-1: the margin below z 0.11 (the ankle ring inside the shoe collar)
K_MAX = 12  # directions counted per sample (for the report)
K_SEEN = 3  # directions that must see a sample: 1-2 are views down slots between layers, a few pixels wide
HIGH_SAMPLE = 20000  # highs: at most this many vertices per object in the distance checks
CAP = 0.20  # nearest-surface search radius (m); farther counts as CAP


def log(*a):
    print("ASSEMBLE", f"[{time.time() - T0:6.1f}s]", *a, flush=True)


def mm(x):
    return f"{x * 1000:.1f}"


def at(p):
    return "(" + ", ".join(f"{c:+.3f}" for c in p) + ")"


# ---------------------------------------------------------------- loading
def append(path, names=None):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if names is None or n in names]
    return [o for o in dst.objects if o is not None]


def link(obj, coll):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    geo.collection(coll).objects.link(obj)


def dedupe_materials():
    """Pieces append their own clay_<tag> copies: point every user at one material per name."""
    for m in list(bpy.data.materials):
        base = m.name.rsplit(".", 1)[0]
        if base != m.name and base in bpy.data.materials:
            m.user_remap(bpy.data.materials[base])
            bpy.data.materials.remove(m)


def load_all():
    geo.reset_scene()
    for coll in list(bpy.data.collections):
        bpy.data.collections.remove(coll)
    body_objs = append(BODY_BLEND)
    for o in body_objs:
        link(o, "body")
    objs = {o.name: o for o in body_objs}
    for piece in PIECE_FILES:
        for o in append(os.path.join(geo.PIECES, piece + ".blend")):
            link(o, o["level"])
            objs[o.name] = o
    dedupe_materials()
    return objs


# ---------------------------------------------------------------- poses
def turn(rig, name, R):
    """Rotation R (3x3, rest armature space) of bone name about its head; children follow."""
    b = rig.data.bones[name]
    M = Matrix.Translation(b.head_local) @ R.to_4x4() @ Matrix.Translation(-b.head_local)
    rig.pose.bones[name].matrix_basis = b.matrix_local.inverted() @ M @ b.matrix_local


def knuckles(rig, side):
    """Unit knuckle line of a hand (index root to pinky root), armature space."""
    return (rig.pose.bones["pinky_01_" + side].head - rig.pose.bones["index_01_" + side].head).normalized()


def set_pose(rig, pose):
    """rest: every bone at rest. carry: CARRY on both arms, the fingers curled, the right fist's knuckle line turned
    vertical at the wrist."""
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix()
    if pose == "carry":
        for side, sg in (("l", 1), ("r", -1)):
            drop, fwd, twist, bend = CARRY[side]
            turn(rig, "upperarm_" + side, Matrix.Rotation(math.radians(-fwd), 3, "X") @
                 Matrix.Rotation(math.radians(sg * drop), 3, "Y") @ Matrix.Rotation(math.radians(twist), 3, "X"))
            turn(rig, "lowerarm_" + side, Matrix.Rotation(math.radians(-sg * bend), 3, "Z"))
            for f in ("index", "middle", "ring", "pinky"):
                for k, c in ((1, CURL), (2, CURL * 1.1), (3, CURL * 0.8)):
                    turn(rig, f"{f}_0{k}_{side}", Matrix.Rotation(math.radians(sg * c), 3, "Y"))
            for k, c in enumerate(THUMB, 1):
                turn(rig, f"thumb_0{k}_{side}", Matrix.Rotation(math.radians(c), 3, "X"))
        bpy.context.view_layer.update()
        k = knuckles(rig, "r")
        k = k if k.z < 0 else -k
        pb = rig.pose.bones["hand_r"]
        h = pb.head.copy()
        W = k.rotation_difference(Vector((0, 0, -1))).to_matrix().to_4x4()
        pb.matrix = Matrix.Translation(h) @ W @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()


def set_variant(objs, key):
    for name in ("guardian_body", "guardian_body_culled") + EXTRAS:
        o = objs.get(name)
        if o is not None and o.data.shape_keys:
            for kb in o.data.shape_keys.key_blocks[1:]:
                kb.value = 1.0 if kb.name == VARIANTS[key] else 0.0
    bpy.context.view_layer.update()


def grip(rig, side):
    """The centre of the closed fist: GRIP_OFF from middle_01's root, carried by the hand bone."""
    b, pb = rig.data.bones["hand_" + side], rig.pose.bones["hand_" + side]
    off = Vector(GRIP_OFF)
    off.x *= 1 if side == "l" else -1
    return rig.matrix_world @ pb.matrix @ b.matrix_local.inverted() @ (rig.data.bones["middle_01_" + side].head_local + off)


def shield_yaw(rig):
    """Yaw (deg) that lines the shield's grip bar (its local X) up with the left fist's knuckle line."""
    k = knuckles(rig, "l")
    k = k if k.x >= 0 else -k
    return math.degrees(math.atan2(k.y, k.x))


def bone_for(obj, objs, rig):
    """The rig bone a rigid object rides on for now (see the module docstring), or None for skinned garments."""
    low = objs.get(obj.name.replace("_high", "_low"), obj)
    b = low.get("bone", obj.get("bone"))
    if b == "skin":
        return None
    if b in rig.data.bones:
        return b
    if low.get("chain_parent"):
        return low["chain_parent"]
    if b.startswith("skirt_plate") or obj.name.startswith("skirt_"):
        return "pelvis"
    if b.startswith(("neck_guard", "cord_chin")):
        return "head"
    return {"shield_L": "hand_l", "weapon_R": "hand_r", "mirror_chest": "spine_03"}[b]


def parent_to_bone(obj, rig, bone):
    """Bone-parents obj keeping its current world matrix (the rig must be evaluated in the matching pose)."""
    mw = obj.matrix_world.copy()
    obj.parent, obj.parent_type, obj.parent_bone = rig, "BONE", bone
    obj.matrix_world = mw


def apply_mod(obj, mod):
    with bpy.context.temp_override(object=obj, active_object=obj, selected_objects=[obj]):
        bpy.ops.object.modifier_apply(modifier=mod.name)


def weights_from(high, low):
    """The low garment's vertex groups onto its high: nearest face, interpolated; 4 influences, normalised."""
    for g in low.vertex_groups:
        high.vertex_groups.new(name=g.name)
    mod = high.modifiers.new("weights", "DATA_TRANSFER")
    mod.object, mod.use_vert_data, mod.data_types_verts = low, True, {"VGROUP_WEIGHTS"}
    mod.vert_mapping, mod.layers_vgroup_select_src, mod.layers_vgroup_select_dst = "POLYINTERP_NEAREST", "ALL", "NAME"
    apply_mod(high, mod)
    with bpy.context.temp_override(object=high, active_object=high, selected_objects=[high]):
        bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
        bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)


def rig_up(objs):
    """Armature modifiers on the garments, bone parents on the rigid pieces, props placed in the carry pose."""
    rig = objs["guardian_rig"]
    set_pose(rig, "rest")
    for name, o in objs.items():
        if o.type != "MESH" or "level" not in o:
            continue
        if bone_for(o, objs, rig) is None:  # skinned garment
            if o["level"] == "high":
                weights_from(o, objs[name.replace("_high", "_low")])
            mod = o.modifiers.new("rig", "ARMATURE")
            mod.object = rig
            o.parent = rig
        elif o["piece"] != "props":
            parent_to_bone(o, rig, bone_for(o, objs, rig))
    shell = objs["cuirass_shell_low"]
    mp, mn = Vector(shell["mirror_point"]), Vector(shell["mirror_normal"]).normalized()
    set_pose(rig, "carry")
    gl, gr = grip(rig, "l"), grip(rig, "r")
    k = knuckles(rig, "l")
    yaw = shield_yaw(rig)
    log(f"carry: left grip {at(gl)}, knuckle line {math.degrees(math.asin(min(1.0, abs(k.z)))):.1f} deg off level, "
        f"shield yaw {yaw:.1f}; right grip {at(gr)}, knuckle line "
        f"{math.degrees(math.acos(min(1.0, abs(knuckles(rig, 'r').z)))):.1f} deg off vertical")
    rig["carry_grips"] = {"left": tuple(gl), "right": tuple(gr), "shield_yaw": yaw}
    place = {"shield": Matrix.Translation(gl) @ Matrix.Rotation(math.radians(yaw), 4, "Z"),
             "staff": Matrix.Translation((gr.x, gr.y, STAFF_GRIP_Z)),
             "mirror": Matrix.Translation(mp) @ (-mn).to_track_quat("Y", "Z").to_matrix().to_4x4()}
    for name, o in objs.items():
        if o.type == "MESH" and o.get("piece") == "props":
            o.matrix_world = place[name.split("_")[1]]
            bpy.context.view_layer.update()
            parent_to_bone(o, rig, bone_for(o, objs, rig))
    set_pose(rig, "rest")
    return rig


def make_actions(rig):
    """guardian_t_pose and guardian_carry_pose: rotation keys on every bone at frame 1."""
    rig.animation_data_create()
    made = {}
    for pb in rig.pose.bones:  # before posing: changing the mode later does not convert the rotation
        pb.rotation_mode = "QUATERNION"
    for pose in POSES:
        rig.animation_data.action = None  # first: an assigned action would overwrite the pose on update
        set_pose(rig, pose)
        for pb in rig.pose.bones:
            pb.keyframe_insert("rotation_quaternion", frame=1)
        act = rig.animation_data.action
        act.name, act.use_fake_user = f"guardian_{'t_pose' if pose == 'rest' else 'carry_pose'}", True
        made[pose] = act
    rig.animation_data.action = made["rest"]
    rig["poses"] = ("assign the action guardian_t_pose or guardian_carry_pose to guardian_rig (frame 1); carry = "
                    "assemble.CARRY (drop, forward swing, twist, elbow bend per arm), fingers curled round the grips; "
                    "export_wip.py exports both, and scripts/actors/guardian_showcase.gd plays the carry pose")
    return made


# ---------------------------------------------------------------- geometry
def evaluated(obj):
    """World vertex coordinates, vertex normals and triangles of obj as evaluated (shape keys, armature, parent)."""
    eo = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = eo.to_mesh()
    n = len(me.vertices)
    co, nv = np.empty(n * 3), np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    me.vertices.foreach_get("normal", nv)
    tri = np.empty(len(me.loop_triangles) * 3, np.int64)
    me.loop_triangles.foreach_get("vertices", tri)
    M = np.array(eo.matrix_world)
    eo.to_mesh_clear()
    co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    nv = nv.reshape(-1, 3) @ M[:3, :3].T
    nv /= np.maximum(np.linalg.norm(nv, axis=1), 1e-12)[:, None]
    return co, nv, tri.reshape(-1, 3)


class Geo:
    """The evaluated meshes of a set of objects in one pose and face: per group, points, triangles and a BVH."""

    def __init__(self, objs, level, sample=False):
        self.P, self.T, self.N, self.bvh, self.names = {}, {}, {}, {}, {}
        for g, prefixes in GROUPS.items():
            members = [o for n, o in objs.items() if o.type == "MESH" and n.startswith(prefixes) and
                       (n == "guardian_body" or n.endswith("_" + level))]
            if not members:
                continue
            Ps, Ts, Ns, off = [], [], [], 0
            for o in members:
                co, nv, tri = evaluated(o)
                Ps.append(co)
                Ns.append(nv)
                Ts.append(tri + off)
                off += len(co)
            self.P[g], self.N[g], self.T[g] = np.concatenate(Ps), np.concatenate(Ns), np.concatenate(Ts)
            self.bvh[g] = BVHTree.FromPolygons(self.P[g].tolist(), self.T[g].tolist())
            self.names[g] = [o.name for o in members]
        self.sample = sample

    def pts(self, g, mask=None):
        P = self.P[g] if mask is None else self.P[g][mask]
        if self.sample and len(P) > HIGH_SAMPLE:
            P = P[np.linspace(0, len(P) - 1, HIGH_SAMPLE).astype(int)]
        return P


def dist(bvh, P, signed=False):
    """Nearest-surface distance of each point (CAP if farther), signed by the face normal when signed=True."""
    d = np.full(len(P), CAP)
    for i, p in enumerate(P):
        loc, n, _, dd = bvh.find_nearest(Vector(p), CAP)
        if loc is not None:
            d[i] = dd if not signed or (Vector(p) - loc).dot(n) >= 0 else -dd
    return d


def gap(G, a, b, mask_a=None, mask_b=None):
    """Smallest distance between groups a and b: a's points to b's surface and b's points to a's surface. Returns
    (distance, the point where it occurs)."""
    best = (CAP, None)
    for x, y, m in ((a, b, mask_a), (b, a, mask_b)):
        P = G.pts(x, m)
        if len(P):
            d = dist(G.bvh[y], P)
            i = int(np.argmin(d))
            if d[i] < best[0]:
                best = (float(d[i]), P[i])
    return best


# ---------------------------------------------------------------- fit check
def bowl_gaps(G, ears_body):
    """Rays out of the head through the skin and on to the bowl's inner face: the gap per head_bbox_no_ears side
    (left, right, back, top, forehead) and over a fan above the bowl's edge."""
    lm = geo.landmarks()["head_bbox_no_ears"]
    yc = (lm["min"][1] + lm["max"][1]) / 2
    bowl = G.bvh_bowl
    out = {}

    def shoot(o, d):
        o, d = Vector(o), Vector(d).normalized()
        hs = G.bvh["body"].ray_cast(o, d, 0.3)
        if hs[0] is None or hs[2] in ears_body:
            return None
        hb = bowl.ray_cast(hs[0] + d * 1e-4, d, 0.1)
        return None if hb[0] is None else (hb[0] - hs[0]).length

    for side, o, d in (("left", (0, yc, 1.68), (1, 0, 0)), ("right", (0, yc, 1.68), (-1, 0, 0)),
                       ("back", (0, yc, 1.68), (0, 1, 0)), ("top", (0, yc, 1.60), (0, 0, 1)),
                       ("forehead", (0, yc, 1.685), (0, -1, 0))):
        out[side] = shoot(o, d)
    fan = [shoot((0, yc, 1.62), (math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)))
           for a in np.radians(np.arange(0, 360, 10)) for e in np.radians(np.arange(5, 90, 10))]
    fan = [f for f in fan if f is not None]
    out["fan"] = (min(fan), float(np.median(fan)), max(fan), len(fan)) if fan else None
    return out


def measure(G, ears_v, ears_f, head_only=False):
    """The clearance numbers of one pose and face (head_only: only those the faces change). Returns
    name -> (value in m, where)."""
    R = {}
    skin = G.bvh["body"]
    for g in (("kinu",) if head_only else GARMENTS):
        P = G.pts(g)
        d = dist(skin, P, signed=True)
        i = int(np.argmin(d))
        R[f"skin > {g} (min, >= 3 mm)"] = (float(d[i]), P[i])
        R[f"skin > {g}: points under 3 mm"] = (int((d < 0.003).sum()), None)
    R["kinu > helmet (>= 6 mm)"] = gap(G, "helmet", "kinu")
    measure_head(G, R, ears_v, ears_f)
    if head_only:
        return R
    for arm, cl in (("cuirass", "kinu"), ("cuirass", "hakama"), ("skirt", "hakama"), ("skirt", "kinu"),
                    ("ties", "kinu")):
        R[f"{cl} > {arm} (>= 6 mm)"] = gap(G, arm, cl)
    for g in ("guard_l", "guard_r"):  # contract: rigid on the upper arm, >= 6 mm off the sleeve and the cuirass, both poses
        R[f"kinu > {g}, rest and carry (>= 6 mm)"] = gap(G, g, "kinu")
        R[f"{g} > cuirass, rest and carry (>= 6 mm)"] = gap(G, g, "cuirass")
    hip = (G.P["skirt"][:, 2] > 0.80) & (G.P["skirt"][:, 2] < 0.95)
    d = dist(G.bvh["hakama"], G.pts("skirt", hip))
    R["hakama > skirt at hip z 0.80-0.95 (>= 40 mm)"] = (float(d.min()), G.pts("skirt", hip)[int(np.argmin(d))])
    sk = G.P["body"][(G.P["body"][:, 2] > 0.80) & (G.P["body"][:, 2] < 0.95)]  # Kiran 2026-12-12: about 50-55 mm
    d = dist(G.bvh["skirt"], sk)
    R["skin > skirt at hip z 0.80-0.95 (info, kit about 50-55)"] = (float(d.min()), sk[int(np.argmin(d))])
    # Kiran 2026-12-12: the hakama billows 60-70 mm off the skin at z 0.45-0.56; the skirt hem must clear it
    R["hakama billow z 0.42-0.62 > skirt, rest and carry (>= 6 mm)"] = gap(
        G, "skirt", "hakama", G.P["skirt"][:, 2] < 0.65, (G.P["hakama"][:, 2] > 0.42) & (G.P["hakama"][:, 2] < 0.62))
    for arm, lim in (("cuirass", 25), ("skirt", 14), ("guard_l", 21), ("guard_r", 21)):
        d = dist(skin, G.pts(arm), signed=True)
        R[f"skin > {arm} (>= {lim} mm)"] = (float(d.min()), G.pts(arm)[int(np.argmin(d))])
    R["skirt > cuirass (>= 6 mm)"] = gap(G, "skirt", "cuirass")
    for g in ("guard_l", "guard_r"):
        R[f"helmet > {g}"] = gap(G, "helmet", g)
    return R


def measure_head(G, R, ears_v, ears_f):
    """The helmet rows: neck guard, ears, bowl."""
    skin = G.bvh["body"]
    ng = np.array([n.startswith("helmet_neck_guard") for n in G.vnames["helmet"]])
    ngb = BVHTree.FromPolygons(G.P["helmet"].tolist(), [t for t in G.T["helmet"].tolist() if ng[t[0]]])
    nk = G.P["body"][(G.P["body"][:, 2] < 1.56) & ~ears_v]  # neck, trapezius, shoulders (the ears have their own rule)
    d = dist(ngb, nk)
    R["neck and shoulder skin > neck guard (>= 10 mm)"] = (float(d.min()), nk[int(np.argmin(d))])
    d = dist(G.bvh["cuirass"], G.P["helmet"][ng])
    R["cuirass > neck guard (>= 10 mm)"] = (float(d.min()), G.P["helmet"][ng][int(np.argmin(d))])
    R["neck guard lowest z above the shoulder line 1.440"] = (float(G.P["helmet"][ng][:, 2].min()) - 1.440, None)
    d = dist(G.bvh["helmet"], G.P["body"][ears_v])
    R["ears > helmet (>= 6 mm)"] = (float(d.min()), G.P["body"][ears_v][int(np.argmin(d))])
    bowl = np.array([n.startswith("helmet_bowl") for n in G.vnames["helmet"]])
    d = dist(skin, G.P["helmet"][bowl], signed=True)
    R["skin > bowl, nearest (>= 12 mm)"] = (float(d.min()), G.P["helmet"][bowl][int(np.argmin(d))])
    G.bvh_bowl = BVHTree.FromPolygons(G.P["helmet"].tolist(), [t for t in G.T["helmet"].tolist() if bowl[t[0]]])
    cr = G.P["body"][(G.P["body"][:, 2] > 1.60) & ~ears_v]  # cranium skin to the bowl's faces (review round 1)
    d = dist(G.bvh_bowl, cr)
    R["cranium skin > bowl faces, nearest (>= 11 mm)"] = (float(d.min()), cr[int(np.argmin(d))])
    bg = bowl_gaps(G, ears_f)
    for side in ("left", "right", "back", "top"):
        R[f"bowl gap {side} (12-15 mm)"] = (bg[side] if bg[side] is not None else float("nan"), None)
    R["bowl gap forehead: inside the beak (info)"] = (bg["forehead"] if bg["forehead"] is not None else float("nan"),
                                                       None)
    if bg["fan"]:
        R["bowl gap fan above the edge, min"] = (bg["fan"][0], None)
        R["bowl gap fan above the edge, median"] = (bg["fan"][1], None)
        R["bowl gap fan above the edge, max"] = (bg["fan"][2], None)


def penetrations(G, only=None):
    """Intersecting triangle pairs between every pair of groups (only pairs involving `only` when given), as
    (count, lowest z, highest z) of the crossings."""
    out = {}
    keys = list(G.bvh)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            if only and only not in (a, b):
                continue
            pairs = G.bvh[a].overlap(G.bvh[b])
            z = [G.P[a][G.T[a][x], 2].mean() for x, _ in pairs]
            out[(a, b)] = (len(pairs), min(z, default=0.0), max(z, default=0.0))
    return out


def vnames(objs, level):
    """Per group, the object name of every vertex (in Geo's concatenation order)."""
    out = {}
    for g, prefixes in GROUPS.items():
        members = [o for n, o in objs.items() if o.type == "MESH" and n.startswith(prefixes) and
                   (n == "guardian_body" or n.endswith("_" + level))]
        out[g] = [o.name for o in members for _ in range(len(o.data.vertices))]
    return out


# ---------------------------------------------------------------- culling
def directions():
    """About N_DIRS Fibonacci-sphere directions with elevation within +-ELEV degrees, evenly spread."""
    n = round(N_DIRS / math.sin(math.radians(ELEV)))
    out = []
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - z * z)
        a = i * math.pi * (3 - math.sqrt(5))
        if abs(z) <= math.sin(math.radians(ELEV)):
            out.append(Vector((r * math.cos(a), r * math.sin(a), z)))
    return out


def regions(body):
    """Per body face, a region name from its vertices' strongest bone."""
    names = [g.name for g in body.vertex_groups]
    part = {"head": "head and neck", "neck_01": "head and neck", "hand": "hands", "index": "hands", "middle": "hands",
            "ring": "hands", "pinky": "hands", "thumb": "hands", "lowerarm": "arms", "upperarm": "arms",
            "clavicle": "torso", "spine": "torso", "pelvis": "torso", "thigh": "legs", "calf": "legs", "foot": "feet",
            "ball": "feet"}
    vr = []
    for v in body.data.vertices:  # bone groups only (the body also has Left/Right/Mid/ears helper groups)
        gs = [g for g in v.groups if names[g.group] in part or names[g.group].split("_")[0] in part]
        nm = names[max(gs, key=lambda g: g.weight).group] if gs else ""
        vr.append(part.get(nm, part.get(nm.split("_")[0], "other")))
    return [vr[p.vertices[0]] for p in body.data.polygons]


def kinu_bvh(objs):
    """The kinu lows in the current pose: one BVH, and a KD tree of their open edges' vertices (cuffs, collar, hem)."""
    P, T, off = [], [], 0
    for n, o in objs.items():
        if o.type == "MESH" and n.startswith("cloth_kinu") and n.endswith("_low"):
            c, _, t = evaluated(o)
            P.append(c)
            T.append(t + off)
            off += len(c)
    P, T = np.concatenate(P), np.concatenate(T)
    e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1)
    u, cnt = np.unique(e, axis=0, return_counts=True)
    rim = np.unique(u[cnt == 1])
    kd = KDTree(max(len(rim), 1))
    for j, i in enumerate(rim):
        kd.insert(Vector(P[i]), j)
    kd.balance()
    return BVHTree.FromPolygons(P.tolist(), T.tolist()), kd


def under_kinu(kb, P, reach=0.030, rim=0.030, through=0.012):
    """Per point: -1 under the nearest kinu face (within reach), +1 just through it (at most `through` outside), 0
    otherwise: no kinu face near, farther out (a forearm out of the cuff), or within rim of an open edge (cuffs,
    collar, hem: openings, not poke-throughs)."""
    bvh, kd = kb
    out = np.zeros(len(P), int)
    for i, p in enumerate(P):
        loc, n, _, d = bvh.find_nearest(Vector(p), reach)
        if loc is not None and kd.find(Vector(p))[2] > rim:
            out[i] = -1 if (Vector(p) - loc).dot(n) < 0 else (1 if d <= through else 0)
    return out


TEETH_SEEN = set()  # fix round 2: teeth vertices seen in any pose/face case (the rest are cut for the budget)


def cull(objs, rig):
    """How many directions see each body sample (corners and face centres; at most K_SEEN counted), over both poses
    and all faces; a sample is visible when K_SEEN directions see it. Returns the faces to keep."""
    body = objs["guardian_body"]
    me = body.data
    polys = [list(p.vertices) for p in me.polygons]
    nv, nf = len(me.vertices), len(polys)
    hp = {pose: np.zeros(nv + nf, int) for pose in POSES}
    under = {}  # pose -> samples under the kinu (face A)
    dirs = directions()
    teeth_seen = [0]
    log(f"cull: {len(dirs)} directions within +-{ELEV:.0f} deg; a sample counts as seen from {K_SEEN} of them")
    for pose in POSES:
        set_pose(rig, pose)
        hits = hp[pose]
        for key in VARIANTS:
            set_variant(objs, key)
            co, vn, tri = evaluated(body)
            if key == "A":
                fc0 = np.array([co[p].mean(0) for p in polys])
                under[pose] = under_kinu(kinu_bvh(objs), np.concatenate([co, fc0]))
            g = 3.0  # the ground, 5 mm under the soles: nothing sees the body from below the floor
            occ_P = [co, np.array([(-g, -g, -0.005), (g, -g, -0.005), (g, g, -0.005), (-g, g, -0.005)])]
            occ_T, off = [tri, np.array([[len(co), len(co) + 1, len(co) + 2], [len(co), len(co) + 2, len(co) + 3]])], len(co) + 4
            for n, o in objs.items():
                if o.type == "MESH" and n.endswith("_low") and not n.startswith("props_"):
                    c, _, t = evaluated(o)
                    occ_P.append(c)
                    occ_T.append(t + off)
                    off += len(c)
            bvh = BVHTree.FromPolygons(np.concatenate(occ_P).tolist(), np.concatenate(occ_T).tolist())
            fc = np.array([co[p].mean(0) for p in polys])
            fn = np.array([vn[p].sum(0) for p in polys])
            fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]
            S, SN = np.concatenate([co, fc]), np.concatenate([vn, fn])
            todo = np.where(hits < K_MAX)[0]
            if key != "A":  # the faces differ only above the neck
                todo = todo[S[todo, 2] > 1.40]
            for i in todo:
                o, n = Vector(S[i]), Vector(SN[i])
                start, k = o + n * LIFT, 0
                for d in dirs:
                    if d.dot(n) > GRAZE and bvh.ray_cast(start, d)[0] is None:
                        k += 1
                        if k >= K_MAX:
                            break
                hits[i] = max(hits[i], k)
            tc, tn, _ = evaluated(objs["guardian_teeth"])  # are the teeth ever seen (closed lips)?
            for vi, (p, n) in enumerate(zip(tc, tn)):
                o = Vector(p) + Vector(n) * LIFT
                hit = any(d.dot(Vector(n)) > GRAZE and bvh.ray_cast(o, d)[0] is None for d in dirs)
                teeth_seen[0] += hit
                if hit:
                    TEETH_SEEN.add(vi)
            log(f"cull {pose} {key}: {int((hits >= K_SEEN).sum())} of {nv + nf} samples seen")
    log(f"CULL guardian_teeth: {teeth_seen[0]} vertex views escape past the lips over the 6 pose/face cases "
        f"({len(objs['guardian_teeth'].data.vertices)} vertices, {geo.triangles(objs['guardian_teeth'])} triangles)")
    # Review rb-1 (cloth major): in carry the skin behind the shield arm's armpit came out through the kinu and was
    # kept as "seen". Skin under the kinu at rest that is outside it in carry is a poke-through, not a view: dropped.
    poke = (under["rest"] < 0) & (under["carry"] > 0)
    S0 = np.concatenate([co0 := np.array([v.co for v in me.vertices]), np.array([co0[p].mean(0) for p in polys])])
    hits = np.maximum(hp["rest"], np.where(poke, 0, hp["carry"]))
    for r in sorted(set(regions(body))):
        pr = poke & np.concatenate([np.zeros(nv, bool), np.array(regions(body)) == r])
        if pr.any():
            log(f"cull: kinu poke-through faces in {r}: {int(pr.sum())}, rest bbox {np.round(S0[pr].min(0), 3).tolist()} - "
                f"{np.round(S0[pr].max(0), 3).tolist()}")
    log(f"cull: {int(poke.sum())} samples under the kinu at rest poke out of it in carry "
        f"({int((poke & (hp['carry'] >= K_SEEN)).sum())} of them seen there): not counted as seen, their faces removed")
    set_pose(rig, "rest")
    set_variant(objs, "A")
    rest = np.empty(nv * 3)
    me.vertices.foreach_get("co", rest)
    rest = rest.reshape(-1, 3)
    S = np.concatenate([rest, np.array([rest[p].mean(0) for p in polys])])
    reg = regions(body)
    tri_n = np.array([len(p) - 2 for p in polys])

    def keep_for(seen, margin=MARGIN, ankle=ANKLE_MARGIN):
        kd = KDTree(max(int(seen.sum()), 1))
        for j, i in enumerate(np.where(seen)[0]):
            kd.insert(Vector(S[i]), j)
        kd.balance()
        keep = np.array([seen[nv + f] or seen[p].any() for f, p in enumerate(polys)])
        for f in np.where(~keep)[0]:
            # review rb-1 (body minor): the ankle ring inside the shoe collar showed a hole from 2.1 m up (above the
            # +-60 deg directions); below z 0.11 the margin is ANKLE_MARGIN
            m = max(ankle, margin) if S[nv + f, 2] < 0.11 else margin
            keep[f] = any(kd.find(Vector(S[i]))[2] <= m for i in polys[f] + [nv + f])
        # poke-throughs go (the kinu covers the hole in carry), unless the face is seen at rest
        keep &= ~np.array([(poke[nv + f] or poke[p].any()) and hp["rest"][nv + f] < K_SEEN
                           for f, p in enumerate(polys)])
        return keep

    for k in sorted({1, 3, 6, 10, K_SEEN}):  # how much the slot-thin views (1-2 directions) would cost
        keep = keep_for(hits >= k)
        by = {r: int(tri_n[keep & (np.array(reg) == r)].sum()) for r in sorted(set(reg))}
        log(f"CULL seen from >= {k} directions: keep {int(tri_n[keep].sum())} triangles; by region {by}")
    for m in (0.0, 0.020, 0.030):
        log(f"CULL margin {m * 1000:.0f} mm (seen from >= {K_SEEN}): keep {int(tri_n[keep_for(hits >= K_SEEN, m)].sum())} triangles")
    seen = hits >= K_SEEN
    keep = keep_for(seen)
    ank = S[nv:, 2] < 0.11
    log(f"CULL ankle ring (z < 0.11, margin {ANKLE_MARGIN * 1000:.0f} mm): "
        f"{int(tri_n[keep & ank].sum()) - int(tri_n[keep_for(seen, MARGIN, 0.0) & ank].sum())} more triangles kept")
    pokef = np.array([(poke[nv + f] or poke[p].any()) and hp["rest"][nv + f] < K_SEEN for f, p in enumerate(polys)])
    return keep, seen[:nv], seen[nv:], pokef


def culled_copy(objs, keep):
    body = objs["guardian_body"]
    cut = body.copy()
    cut.data = body.data.copy()
    cut.name = cut.data.name = "guardian_body_culled"
    geo.collection("body").objects.link(cut)
    bm = bmesh.new()
    bm.from_mesh(cut.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.where(~keep)[0]], context="FACES")
    # Budget (review round 1): the hands at half density. Keeps the shape keys and deform weights.
    names = [g.name for g in cut.vertex_groups]
    bones = set(names[names.index("pelvis"):])
    dl = bm.verts.layers.deform.active
    def dominant(v):
        gw = [(g, w) for g, w in v[dl].items() if names[g] in bones]
        return names[max(gw, key=lambda x: x[1])[0]] if gw else ""

    hand = [v for v in bm.verts if dominant(v).startswith(("hand", "index", "middle", "ring", "pinky", "thumb"))]
    n0 = len(bm.faces)
    bmesh.ops.unsubdivide(bm, verts=hand, iterations=1)
    log(f"hands unsubdivided: {len(hand)} vertices, faces {n0} -> {len(bm.faces)}")
    # fix round 2: the ears and the neck (under the collar and the helmet's neck guard) at half density as well
    ears = names.index("ears") if "ears" in names else -1
    en = [v for v in bm.verts if v[dl].get(ears, 0.0) > 0.5 or dominant(v).startswith("neck")]
    n0 = len(bm.faces)
    bmesh.ops.unsubdivide(bm, verts=en, iterations=1)
    log(f"ears and neck unsubdivided: {len(en)} vertices, faces {n0} -> {len(bm.faces)}")
    bm.to_mesh(cut.data)
    bm.free()
    eyes = objs.get("guardian_eyes")
    if eyes is not None:  # the back halves sit inside the head (the assembly's copy only; body.blend is untouched)
        bm = bmesh.new()
        bm.from_mesh(eyes.data)
        M = eyes.matrix_world
        ys = [(M @ v.co).y for v in bm.verts]
        ymid = (min(ys) + max(ys)) / 2
        back = [f for f in bm.faces if all((M @ v.co).y > ymid + 0.001 for v in f.verts)]
        bmesh.ops.delete(bm, geom=back, context="FACES")
        bm.to_mesh(eyes.data)
        bm.free()
        eyes["culled"] = "back halves (inside the head) deleted, then unsubdivided once for the budget (assemble.py)"
    teeth = objs.get("guardian_teeth")
    if teeth is not None:  # fix round 2: only the teeth seen past the lips (every face with a seen vertex) are kept
        t0 = geo.triangles(teeth)
        bm = bmesh.new()
        bm.from_mesh(teeth.data)
        bm.verts.ensure_lookup_table()
        near = set(TEETH_SEEN)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not any(v.index in near for v in f.verts)], context="FACES")
        bm.to_mesh(teeth.data)
        bm.free()
        teeth["culled"] = "faces with no vertex seen past the lips deleted for the budget (assemble.py)"
        log(f"guardian_teeth: {len(TEETH_SEEN)} vertices seen; triangles {t0} -> {geo.triangles(teeth)}")
    if eyes is not None:  # fix round 2: the eyes' front halves at half density (keeps the shape keys)
        t0 = geo.triangles(eyes)
        bm = bmesh.new()
        bm.from_mesh(eyes.data)
        bmesh.ops.unsubdivide(bm, verts=list(bm.verts), iterations=1)
        bm.to_mesh(eyes.data)
        bm.free()
        log(f"guardian_eyes unsubdivided: triangles {t0} -> {geo.triangles(eyes)}")
    cut["culled"] = (f"faces hidden under the costume lows in the T-pose and the carry pose, faces A/B/C, deleted; "
                     f"{MARGIN * 1000:.0f} mm kept around every visible spot (assemble.py)")
    objs[cut.name] = cut
    return cut


# ---------------------------------------------------------------- renders
def read_png(path):
    """An image file as an (h, w, 4) float array, bottom row first (the file is kept)."""
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(h, w, 4)


def scaled(path, height):
    """An image file scaled (Blender's filter) to the given height."""
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    img.scale(max(1, round(w * height / h)), height)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(h, w, 4)


def hstack(tiles, gap_px=8, bg=1.0):
    h = max(t.shape[0] for t in tiles)
    out = []
    for i, t in enumerate(tiles):
        if t.shape[0] < h:  # pad on top (rows run bottom-up)
            t = np.concatenate([t, np.full((h - t.shape[0], t.shape[1], 4), bg, np.float32)], 0)
        out.append(t)
        if i < len(tiles) - 1:
            out.append(np.full((h, gap_px, 4), bg, np.float32))
    return np.concatenate(out, 1)


def vstack(rows, gap_px=8, bg=1.0):
    w = max(r.shape[1] for r in rows)
    out = []
    for i, r in enumerate(rows[::-1]):  # top row first in, bottom-up in the array
        if r.shape[1] < w:
            r = np.concatenate([r, np.full((r.shape[0], w - r.shape[1], 4), bg, np.float32)], 1)
        out.append(r)
        if i < len(rows) - 1:
            out.append(np.full((gap_px, w, 4), bg, np.float32))
    return np.concatenate(out, 0)


def write(name, px):
    path = os.path.join(preview.PREVIEWS, name + ".png")
    save_png(path, px)
    return path


def turn_row(objs, yaws, span, centre_z, size=700):
    show(objs)
    tmp = os.path.join(preview.PREVIEWS, f"_asm_{os.getpid()}.png")
    return [png(preview.turnaround(tmp, y, line_z=1.70, size=size, span=span, centre_z=centre_z)) for y in yaws]


def round1_render(path, view="front", mode="color", res=(474, 237), scale=5.2, bg=(1, 1, 1), fog=None, cx=0.0):
    """docs/design/heroine/kit/build.py render(), ported: ortho lineup camera, 5.2 m across, so 1.70 m is 155 px at
    474 px wide and 44 px at 134 px wide. mode: color (palette via materials) | silhouette."""
    sc = bpy.context.scene
    cam = bpy.data.objects.get("StudyCam") or bpy.data.objects.new("StudyCam", bpy.data.cameras.new("StudyCam"))
    if cam.name not in sc.objects:
        sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = "ORTHO"
    r = math.radians(dict(front=0, back=180, side=90, q_front=35, q_back=145)[view])
    cam.location = (cx - math.sin(r) * 10, -math.cos(r) * 10, 0.9)
    cam.rotation_euler = (math.radians(90), 0, -r)
    cam.data.ortho_scale = scale
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sc.render.film_transparent = False
    sc.world = sc.world or bpy.data.worlds.new("StudyWorld")
    sc.world.color = bg
    if mode == "silhouette":
        sh.light, sh.color_type = "FLAT", "SINGLE"
        sh.single_color = (0.0, 0.0, 0.0) if fog is None else fog
        sh.show_cavity = sh.show_shadows = False
    else:
        sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = "STUDIO", "MATERIAL", True, "WORLD"
        sh.show_shadows = False
    sh.show_object_outline = False
    sc.view_settings.view_transform = "Standard"
    sc.render.filepath = path
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    return path


CULL_VIEWS = (((0.8, -1.6, 0.25), (0, 0, 0.85)), ((1.7, 0.4, 0.35), (0, 0, 0.9)), ((-0.6, -1.3, 2.25), (0, -0.05, 1.4)),
              ((0.5, 1.2, 2.3), (0, 0, 1.45)))


def view_tile(objs, cam_at, target, lens=35.0, size=560):
    """One Workbench perspective render of objs from cam_at looking at target."""
    show(objs)
    sc, cam = preview._setup()
    cam.data.type, cam.data.lens, cam.data.sensor_fit, cam.data.sensor_height = "PERSP", lens, "VERTICAL", 24.0
    cam.location = Vector(cam_at)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.filepath = os.path.join(preview.PREVIEWS, f"_asm_v_{os.getpid()}.png")
    bpy.ops.render.render(write_still=True)
    return png(sc.render.filepath)


def workbench_renders(objs, rig):
    os.makedirs(preview.PREVIEWS, exist_ok=True)
    body_full = [objs["guardian_body"]] + [objs[n] for n in EXTRAS]
    highs = [o for n, o in objs.items() if n.endswith("_high")]
    lows = [o for n, o in objs.items() if n.endswith("_low")]
    no_props = [o for o in highs if not o.name.startswith(("props_shield", "props_staff"))]
    yaws = (0, 35, 90, 180)
    written = []
    objs["guardian_body"].hide_render = False
    set_variant(objs, "A")
    for pose, name in (("rest", "clay_turnaround_tpose"), ("carry", "clay_turnaround_carry")):
        set_pose(rig, pose)
        kit = highs if pose == "carry" else no_props
        written.append(write(name, vstack([hstack(turn_row(body_full + kit, yaws, 2.0, 0.95)),
                                           hstack(turn_row(body_full + kit, yaws, 0.9, 1.38))])))
    culled = [objs["guardian_body_culled"]] + [objs[n] for n in EXTRAS]
    rows = []
    for pose in POSES:
        set_pose(rig, pose)
        rows.append(hstack(turn_row(culled + lows, yaws, 2.0, 0.95, size=600)))
    rows.append(hstack(turn_row(culled, yaws, 2.0, 0.95, size=600)))
    written.append(write("clay_culled_check", vstack(rows)))
    rows = []  # low cameras up under the skirt and cuirass, high ones down into the collar, armholes and helmet
    for pose in POSES:
        set_pose(rig, pose)
        rows.append(hstack([view_tile(culled + lows, cam, tgt) for cam, tgt in CULL_VIEWS]))
    written.append(write("clay_culled_angles", vstack(rows)))
    rows = []  # hem reveal: the 4 m side cameras of hem_reveal (lens 70 crops to the legs), highs
    for pose in POSES:
        set_pose(rig, pose)
        kit = highs if pose == "carry" else no_props
        rows.append(hstack([view_tile(body_full + kit, cam, (0, 0, 0.75), lens=70.0)
                            for cam, _ in REVEAL_CAMS.values()]))
    written.append(write("clay_hem_reveal_4m", vstack(rows)))
    # Round-1 readability tests, carry pose with shield and staff, next to round 1's images.
    show(body_full + highs)
    tmp = os.path.join(preview.PREVIEWS, f"_asm_r1_{os.getpid()}.png")
    for name, kw in (("sil_front_155", dict(view="front", mode="silhouette", res=(474, 237))),
                     ("color_qback_155", dict(view="q_back", res=(474, 237))),
                     ("fog_front_44", dict(view="front", mode="silhouette", res=(134, 67), bg=(0.66, 0.69, 0.72),
                                           fog=(0.40, 0.42, 0.45)))):
        mine = png(round1_render(tmp, **kw))
        r1 = read_png(os.path.join(GDOCS, "g_" + name.replace("color_qback", "color_qback") + ".png"))
        px = hstack([r1, mine], gap_px=4, bg=0.5)
        written.append(write("clay_" + name, px))
        if "44" in name:
            written.append(write("clay_" + name + "_x4", np.repeat(np.repeat(px, 4, 0), 4, 1)))
    set_pose(rig, "rest")
    log("workbench previews", written)
    return written


def cycles_renders():
    bpy.ops.wm.open_mainfile(filepath=ASSEMBLY)
    objs = {o.name: o for o in bpy.data.objects}
    rig = objs["guardian_rig"]
    rig.animation_data.action = bpy.data.actions["guardian_carry_pose"]
    if hasattr(rig.animation_data, "action_slot") and rig.animation_data.action_slot is None:
        rig.animation_data.action_slot = rig.animation_data.action.slots[0]
    bpy.context.scene.frame_set(1)
    hand = (rig.matrix_world @ rig.pose.bones["hand_l"].head).z
    check("carry action lowers the arms", hand < 1.0, f"hand_l head z {hand:.3f}")
    # review rb-1 (cloth major): the game's culled body, not the full one, so the clay shows what ships (the full
    # body's skin behind the shield arm's armpit came out through the kinu in carry)
    body = [objs["guardian_body_culled"]] + [objs[n] for n in EXTRAS]
    objs["guardian_body"].hide_render, objs["guardian_body_culled"].hide_render = True, False
    highs = [o for n, o in objs.items() if n.endswith("_high")]
    scene = body + highs
    rows, lineup, fronts, sides = [], [], [], []
    for key in VARIANTS:
        set_variant(objs, key)
        rows.append(hstack(close_tiles(scene, (0, -0.02, 1.47), (0, 35, 90), dist=1.5, lens=45, size=640,
                                       cycles=True)))
        lineup += close_tiles(scene, (0, 0, 1.0), (25,), dist=4.0, lens=35, size=640, cycles=True)
        fronts += close_tiles(scene, (0, 0, 1.0), (0,), dist=4.0, lens=35, size=640, cycles=True)
        sides += close_tiles(scene, (0, 0, 1.0), (90,), dist=4.0, lens=35, size=640, cycles=True)  # rb-1: 4 m side
        log("cycles", key, "done")
    written = [write("clay_cycles_1p5m", vstack(rows)), write("clay_cycles_4m", vstack([hstack(fronts), hstack(lineup),
                                                                                        hstack(sides)]))]
    set_variant(objs, "A")
    close = close_tiles(scene, (0, -0.02, 1.47), (0, 35), dist=1.5, lens=45, size=702, cycles=True)[0]
    written.append(write("clay_vs_refs_1p5m", hstack([scaled(os.path.join(REFS, "ds_close_maiden.png"), 702), close],
                                                      gap_px=12)))
    tiles = [scaled(os.path.join(REFS, "ds_full_knights.png"), 640), scaled(os.path.join(REFS, "ds_full_maiden.png"),
                                                                            640)]
    written.append(write("clay_vs_refs_4m", vstack([hstack(tiles, gap_px=12), hstack(fronts, gap_px=12)])))
    log("cycles previews", written)


# ---------------------------------------------------------------- main
def main():
    if "cycles" in ARGS:
        cycles_renders()
        return
    objs = load_all()
    rig = rig_up(objs)
    log("loaded", len(objs), "objects")
    me = objs["guardian_body"].data
    gi = objs["guardian_body"].vertex_groups["ears"].index
    ears_v = np.array([any(g.group == gi and g.weight > 0.5 for g in v.groups) for v in me.vertices])
    tri = np.empty(len(me.loop_triangles) * 3, np.int64)
    me.loop_triangles.foreach_get("vertices", tri)
    ears_f = set(np.where(ears_v[tri.reshape(-1, 3)].any(1))[0].tolist())

    # ---- fit check
    fit, pen = {}, {}
    for level in ("low", "high"):
        names = vnames(objs, level)
        for pose in POSES:
            for key in VARIANTS:
                set_pose(rig, pose)
                set_variant(objs, key)
                G = Geo(objs, level, sample=level == "high")
                G.vnames = names
                fit[(level, pose, key)] = measure(G, ears_v, ears_f, head_only=key != "A")
                pen[(level, pose, key)] = penetrations(G, only=None if key == "A" else "body")
                log("fit", level, pose, key)
    set_pose(rig, "rest")
    set_variant(objs, "A")
    print_fit(fit, pen)

    # ---- culling
    keep, seen_v, seen_f, pokef = cull(objs, rig)
    cut = culled_copy(objs, keep)
    removed = len(keep) - int(keep.sum())
    tri_full, tri_cut = geo.triangles(objs["guardian_body"]), geo.triangles(cut)
    log(f"CULL body faces {len(keep)}: kept {int(keep.sum())} (seen {int(seen_f.sum())} + margin), removed {removed}; "
        f"triangles {tri_full} -> {tri_cut} (removed {tri_full - tri_cut})")
    check("culled body keeps every visible face (but the kinu poke-throughs, which the kinu covers in carry)",
          bool(keep[seen_f & ~pokef].all()), f"{int((seen_f & pokef).sum())} poke-through faces seen in carry removed")
    pen_cut = {}
    for level in ("low", "high"):
        names = vnames(objs, level)
        for pose in POSES:
            for key in VARIANTS:
                set_pose(rig, pose)
                set_variant(objs, key)
                G = Geo(dict(objs, guardian_body=cut), level)
                if key == "A":
                    pen_cut[(level, pose, key)] = penetrations(G)
                else:
                    pen_cut[(level, pose, key)] = penetrations(G, only="body")
    set_pose(rig, "rest")
    set_variant(objs, "A")
    print("ASSEMBLE penetration table, game meshes: body = guardian_body_culled")
    print_pen(pen_cut, "culled")
    check_pen(pen_cut)
    check_carry(pen_cut)
    kinu_pokes_seen(objs, rig, cut)

    # ---- hem reveal (rest: checks; carry: info)
    for pose in POSES:
        hem_reveal(objs, rig, cut, pose)

    stride(objs, rig)

    # ---- budget
    budget(objs)

    # ---- hurtbox (rest pose, arms excluded; carry reach reported)
    hurtbox(objs, rig)

    # ---- save
    objs["guardian_body"].hide_render = True
    link(objs["guardian_body"], "body_full")
    make_actions(rig)
    set_pose(rig, "rest")
    for o in list(bpy.data.objects):
        if o.name.startswith(("preview_", "StudyCam")):
            bpy.data.objects.remove(o)
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=ASSEMBLY, check_existing=False)
    log("saved", ASSEMBLY)
    if "norender" not in ARGS:
        rig.animation_data.action = None
        workbench_renders(objs, rig)


LIMITS = {"(>= 3 mm)": (0.003, None), "(>= 6 mm)": (0.006, None), "(>= 40 mm)": (0.040, None),
          "(>= 25 mm)": (0.025, None), "(>= 14 mm)": (0.014, None), "(>= 21 mm)": (0.021, None),
          "(>= 20 mm)": (0.020, None), "(>= 10 mm)": (0.010, None), "(>= 12 mm)": (0.012, None),
          "(12-15 mm)": (0.012, 0.015), "(>= 11 mm)": (0.011, None)}


def print_fit(fit, pen):
    """One line per measure: worst over faces A/B/C, per level and pose; contract measures at rest are checks."""
    print("ASSEMBLE fit table: worst over faces A, B, C (mm; counts as numbers); rest = T-pose, carry = assemble.CARRY")
    print(f"ASSEMBLE fit {'measure':<52} {'low rest':>9} {'low carry':>9} {'high rest':>9} {'high carry':>10}  where (low rest)")
    for name in fit[("low", "rest", "A")]:
        lim = next((v for k, v in LIMITS.items() if name.endswith(k)), None)
        cells, worst_at = [], None
        for level in ("low", "high"):
            for pose in POSES:
                vals = [fit[(level, pose, k)].get(name) for k in VARIANTS]
                vals = [v for v in vals if v is not None and not (isinstance(v[0], float) and math.isnan(v[0]))]
                if not vals:
                    cells.append("-")
                    continue
                if "points under" in name:
                    v = max(vals, key=lambda x: x[0])
                    cells.append(str(v[0]))
                    continue
                v = min(vals, key=lambda x: x[0])
                if lim and lim[1] is not None:
                    lo, hi = min(x[0] for x in vals), max(x[0] for x in vals)
                    cells.append(f"{mm(lo)}-{mm(hi)}")
                    ok = lim is None or (lo >= lim[0] - 1e-4 and hi <= lim[1] + 1e-4)
                else:
                    cells.append(mm(v[0]))
                    ok = lim is None or v[0] >= lim[0] - 1e-4
                if level == "low" and pose == "rest":
                    worst_at = v[1]
                if lim and (pose == "rest" or "rest and carry" in name):
                    check(f"{level} {pose} {name}", ok, cells[-1])
        print(f"ASSEMBLE fit {name:<52} {cells[0]:>9} {cells[1]:>9} {cells[2]:>9} {cells[3]:>10}  "
              f"{at(worst_at) if worst_at is not None else ''}")
    print("ASSEMBLE penetration table: intersecting triangle pairs (B and C add only the pairs with the body)")
    print_pen(pen, "full body")


def print_pen(pen, label):
    pairs = sorted({p for v in pen.values() for p in v})
    for p in pairs:
        cells = []
        for level in ("low", "high"):
            for pose in POSES:
                got = [pen[(level, pose, k)][p] for k in VARIANTS if p in pen[(level, pose, k)]]
                cells.append(max(got, default=(0, 0.0, 0.0), key=lambda c: c[0]))
        if any(c[0] for c in cells):
            print(f"ASSEMBLE pen ({label}) {p[0] + ' x ' + p[1]:<20}" + "".join(
                f"  {lv} {ps} {c[0]:>5}" + (f" z {c[1]:.2f}-{c[2]:.2f}" if c[0] else " " * 14)
                for (lv, ps), c in zip([(lv, ps) for lv in ("low", "high") for ps in POSES], cells)) +
                  ("  (designed contact)" if p in DESIGNED else ""))
    print(f"ASSEMBLE pen ({label}) pairs checked: {len(pairs)}; pairs not listed have 0 everywhere")


def check_pen(pen):
    """The T-pose game meshes (culled body): no penetration between pieces, props and designed contacts aside."""
    for level in ("low", "high"):
        bad = {}
        for k in VARIANTS:
            for p, c in pen[(level, "rest", k)].items():
                if c[0] and p not in DESIGNED and not set(p) & set(PROPS):
                    bad[p] = max(bad.get(p, 0), c[0])
        check(f"{level} T-pose: no penetration between pieces (culled body; props and designed contacts aside)",
              not bad, ", ".join(f"{a} x {b} {n}" for (a, b), n in bad.items()))


def check_carry(pen):
    """Carry pose (review round 1): the shield clears the skirt; the arms (skin, sleeves, guards) stay out of the
    cuirass; the rest is reported."""
    for level in ("low", "high"):
        c = {p: max(pen[(level, "carry", k)].get(p, (0, 0, 0))[0] for k in VARIANTS) for p in pen[(level, "carry", "A")]}
        get = lambda a, b: c.get((a, b), c.get((b, a), 0))  # noqa: E731
        check(f"{level} carry: shield x skirt = 0", get("shield", "skirt") == 0, str(get("shield", "skirt")))
        arms = {f"{a} x cuirass": get(a, "cuirass") for a in ("body", "kinu", "guard_l", "guard_r")}
        check(f"{level} carry: arms (skin, sleeves, guards) out of the cuirass", not any(arms.values()),
              ", ".join(f"{k} {v}" for k, v in arms.items()))
        gd = {f"{g} x {b}": get(g, b) for g in ("guard_l", "guard_r") for b in ("body", "kinu")}
        check(f"{level} carry: shoulder guards clear the skin and the sleeves", not any(gd.values()),
              ", ".join(f"{k} {v}" for k, v in gd.items()))
        other = {p: n for p, n in c.items() if n and p not in DESIGNED}
        print(f"ASSEMBLE carry crossings ({level}):", ", ".join(f"{a} x {b} {n}" for (a, b), n in other.items()) or "none")


# The review cameras (clay_cycles_1p5m, clay_cycles_4m and the reviewers' extra yaws): target, distance, yaws.
REVIEW_CAMS = (((0.0, -0.02, 1.47), 1.5, (0, 35, 90, 145, 180, 215, 270, 325)),
               ((0.0, 0.0, 1.0), 4.0, (0, 25, 90, 180, 270, 335)))


def kinu_pokes_seen(objs, rig, cut):
    """Carry pose, face A: vertices of the culled body that are under the kinu at rest and outside it in carry, and
    which of them a review camera sees (costume and prop lows and the culled body occlude)."""
    set_variant(objs, "A")
    set_pose(rig, "rest")
    rest_in = under_kinu(kinu_bvh(objs), evaluated(cut)[0]) < 0
    set_pose(rig, "carry")
    co, vn, tri = evaluated(cut)
    bvh_k = kinu_bvh(objs)
    poke = rest_in & (under_kinu(bvh_k, co) > 0)
    occ_P, occ_T, off = [co], [tri], len(co)
    for n, o in objs.items():
        if o.type == "MESH" and n.endswith("_low"):
            c, _, t = evaluated(o)
            occ_P.append(c)
            occ_T.append(t + off)
            off += len(c)
    bvh = BVHTree.FromPolygons(np.concatenate(occ_P).tolist(), np.concatenate(occ_T).tolist())
    cams = [Vector(t) + Vector((math.sin(math.radians(y)), -math.cos(math.radians(y)), 0)) * d
            for t, d, ys in REVIEW_CAMS for y in ys]
    seen = []
    for i in np.where(poke)[0]:
        o = Vector(co[i]) + Vector(vn[i]) * LIFT
        for cam in cams:
            dv = cam - o
            if dv.dot(Vector(vn[i])) > 0 and bvh.ray_cast(o, dv.normalized(), dv.length)[0] is None:
                seen.append(i)
                break
    set_pose(rig, "rest")
    log(f"carry: {int(poke.sum())} culled-body vertices poke out of the kinu, {len(seen)} seen by a review camera"
        + (": " + ", ".join(f"{at(co[i])} {mm(bvh_k[0].find_nearest(Vector(co[i]))[3])} mm out" for i in seen[:8])
           if seen else ""))
    check("carry: no skin poking out of the kinu seen from the 1.5 m and 4 m review cameras (culled body, face A)",
          not seen, f"{len(seen)} of {int(poke.sum())} poking vertices seen")
    return len(seen)


def budget(objs):
    tri = {}
    for g, prefixes in GROUPS.items():
        tri[g] = sum(geo.triangles(o) for n, o in objs.items() if o.type == "MESH" and n.startswith(prefixes) and
                     n.endswith("_low"))
    tri["body"] = geo.triangles(objs["guardian_body_culled"])
    tri["extras"] = sum(geo.triangles(objs[n]) for n in EXTRAS)
    total = 0
    print("ASSEMBLE budget: piece, low triangles, kit budget")
    for label, groups, cap in KIT:
        n = sum(tri[g] for g in groups)
        total += n
        print(f"ASSEMBLE budget {label:<44} {n:>6} / {cap}" + ("" if n <= cap else "  (over)"))
        check(f"budget {label}", n <= cap, f"{n} <= {cap}")
    print(f"ASSEMBLE budget {'SK total (body + costume)':<44} {total:>6}  (spec 25000-40000)")
    check("budget SK total 25-40k", SK_MIN <= total <= SK_MAX, str(total))
    for p, cap in PROP_BUDGET.items():
        print(f"ASSEMBLE budget {'prop ' + p:<44} {tri[p]:>6} / {cap}")
        check(f"budget prop {p}", tri[p] <= cap, f"{tri[p]} <= {cap}")
    return total


# Hem reveal (Kiran, 2026-12-12): from the side at 4 m at least 6 cm of hakama shows below the skirt hem, and its
# widest point sits at least 25 mm outside the knee tie. Projection: rays from a camera 4 m off at z 1.0 (the clay
# 4 m views) through a 2 mm grid on the body's mid-plane; each ray's first hit among the game meshes (culled body,
# costume lows; props only in carry) labels the pixel.
REVEAL_CAMS = {"right side": ((-4.0, 0.0, 1.0), 1), "left side": ((4.0, 0.0, 1.0), 1), "front": ((0.0, -4.0, 1.0), 0),
               # review rb-1 (minor): info from the gameplay camera, 4 m off, 2.2 m up, 25 deg yaw (front grid)
               "gameplay": ((4.0 * math.sin(math.radians(25)), -4.0 * math.cos(math.radians(25)), 2.2), 0)}
REVEAL_H, REVEAL_OUT, REVEAL_STEP = 0.060, 0.025, 0.002


def hem_reveal(objs, rig, cut, pose):
    set_pose(rig, pose)
    G = Geo(dict(objs, guardian_body=cut), "low")
    groups = [g for g in G.bvh if pose == "carry" or g not in PROPS]
    tie = evaluated(objs["cloth_kneeties_low"])[0]
    out = {}
    for view, (cam, ax) in REVEAL_CAMS.items():
        cam = Vector(cam)
        rows, hak, hem = set(), [], 1.0
        for z in np.arange(0.30, 0.75, REVEAL_STEP):
            for h in np.arange(-0.40, 0.40, REVEAL_STEP):
                t = Vector((0.0, h, z)) if ax else Vector((h, 0.0, z))
                d = (t - cam).normalized()
                best = (9.0, None, None)
                for g in groups:
                    loc, _, _, dd = G.bvh[g].ray_cast(cam, d, 8.0)
                    if loc is not None and dd < best[0]:
                        best = (dd, g, loc)
                if best[1] == "hakama":
                    rows.add(round(z / REVEAL_STEP))
                    hak.append(tuple(best[2]))
                elif best[1] == "skirt":
                    hem = min(hem, best[2].z)
        hak = np.array(hak).reshape(-1, 3)
        if ax:  # side: the front and back edges of the trousers against the tie's
            m = (tie[:, 0] > 0) == (view == "left side")
            marg = {"front": float(tie[m, 1].min() - hak[:, 1].min()) if len(hak) else 0.0,
                    "back": float(hak[:, 1].max() - tie[m, 1].max()) if len(hak) else 0.0}
        else:  # front: each leg's outer edge against its tie's
            marg = {"left outer": float(hak[:, 0].max() - tie[:, 0].max()) if len(hak) else 0.0,
                    "right outer": float(tie[:, 0].min() - hak[:, 0].min()) if len(hak) else 0.0}
        hz = (min(rows) * REVEAL_STEP, max(rows) * REVEAL_STEP) if rows else (0.0, 0.0)
        out[view] = (len(rows) * REVEAL_STEP, hz, hem, marg)
        print(f"ASSEMBLE hem reveal {pose} {view:<10}: hakama shows {mm(len(rows) * REVEAL_STEP)} mm of height "
              f"(rows z {hz[0]:.3f}-{hz[1]:.3f}); skirt's lowest hit z {hem:.3f}; widest point outside the tie: "
              + ", ".join(f"{k} {mm(v)} mm" for k, v in marg.items()))
        if pose == "rest" and ax:
            check(f"hem reveal {view} at 4 m: >= 60 mm of hakama below the hem", len(rows) * REVEAL_STEP >= REVEAL_H - 1e-6,
                  f"{mm(len(rows) * REVEAL_STEP)} mm")
            check(f"hem reveal {view} at 4 m: widest point >= 25 mm outside the knee tie (front and back)",
                  min(marg.values()) >= REVEAL_OUT, ", ".join(f"{k} {mm(v)}" for k, v in marg.items()))
    set_pose(rig, "rest")
    return out


# Stride (Kiran, 2026-12-12): thighs +-30 deg about X, knees straight; each skirt plate (low) swung out about its
# pivot's top-edge tangent in 0.5 deg steps until it is >= 6 mm off the posed hakama and the body; <= 15 deg passes
# (searched on to SWING_SEARCH so a miss reports what the plate would need).
STRIDE, SWING_MAX, SWING_SEARCH, STRIDE_GAP = 30.0, 15.0, 30.0, 0.006
PLATES = ("F", "FL", "FR", "L", "R", "B")


def stride(objs, rig):
    worst = 0.0
    for case, left_fwd in (("left leg forward", True), ("right leg forward", False)):
        set_pose(rig, "rest")
        for name, sign in (("thigh_l", -1 if left_fwd else 1), ("thigh_r", 1 if left_fwd else -1)):
            turn(rig, name, Matrix.Rotation(math.radians(sign * STRIDE), 3, "X"))
        bpy.context.view_layer.update()
        hp, _, ht = evaluated(objs["cloth_hakama_low"])
        bp, _, bt = evaluated(objs["guardian_body"])
        hb, bb = BVHTree.FromPolygons(hp.tolist(), ht.tolist()), BVHTree.FromPolygons(bp.tolist(), bt.tolist())
        hn = hp[hp[:, 2] < 0.75]
        need = {}
        for p in PLATES:
            o = objs[f"skirt_plate_{p}_low"]
            V, _, T = evaluated(o)
            pv = Vector(o["pivot"])
            ax = Vector((-pv.y, pv.x, 0.0)).normalized()  # horizontal tangent at the pivot
            hem = V[V[:, 2] < V[:, 2].min() + 0.02].mean(0)
            need[p] = None
            for deg in np.arange(0.0, SWING_SEARCH + 0.01, 0.5):
                for sg in (1, -1):
                    M = Matrix.Translation(pv) @ Matrix.Rotation(math.radians(sg * deg), 4, ax) @ Matrix.Translation(-pv)
                    if np.hypot(*(M @ Vector(hem)).xy) >= np.hypot(*hem[:2]) - 1e-9:
                        break
                Mn = np.array(M)
                W = V @ Mn[:3, :3].T + Mn[:3, 3]
                pb = BVHTree.FromPolygons(W.tolist(), T.tolist())
                if pb.overlap(hb) or pb.overlap(bb):
                    continue
                d = min(dist(hb, W).min(), dist(pb, hn).min())
                if d >= STRIDE_GAP:
                    need[p] = (float(deg), float(d))
                    break
        worst = max([worst] + [v[0] if v else 99.0 for v in need.values()])
        print(f"ASSEMBLE stride {case}: swing needed (deg, clearance mm) " +
              ", ".join(f"{k} {v[0]:.1f}/{mm(v[1])}" if v else f"{k} >{SWING_SEARCH:.0f}" for k, v in need.items()))
        check(f"stride ({case}, thighs +-30 deg): every skirt plate >= 6 mm off the hakama with <= 15 deg swing",
              all(v and v[0] <= SWING_MAX for v in need.values()),
              ", ".join(f"{k} {v[0] if v else '>30'}" for k, v in need.items()))
    set_pose(rig, "rest")
    return worst


ARM_PREFIXES = ("upperarm", "lowerarm", "hand", "index", "middle", "ring", "pinky", "thumb")


def arm_mask(o):
    """Vertices of o that ride on the arms: dominant bone group an arm bone; the shoulder guards whole."""
    n = len(o.data.vertices)
    if o.name.startswith("cuirass_shoulder"):
        return np.ones(n, bool)
    names = [g.name for g in o.vertex_groups]
    if not names:
        return np.zeros(n, bool)
    bones = {b.name for a in bpy.data.objects if a.type == "ARMATURE" for b in a.data.bones}
    arm = np.array([nm.startswith(ARM_PREFIXES) for nm in names])
    isbone = np.array([nm in bones for nm in names])
    out = np.zeros(n, bool)
    for v in o.data.vertices:  # fix round 2: the strongest bone group (the helper groups Left/Right/Mid/ears won)
        gs = [g for g in v.groups if isbone[g.group]]
        if gs:
            out[v.index] = arm[max(gs, key=lambda g: g.weight).group]
    return out


def hurtbox(objs, rig):
    """The kit's contract: within 0.32 m of the vertical axis in the rest pose, arms excluded (check); the carry pose's
    reach is reported (arms and props included as the pose holds them)."""
    for pose in ("carry", "rest"):
        set_pose(rig, pose)
        best = []
        for n, o in objs.items():
            if o.type != "MESH" or n.startswith(("props_", "guardian_body_culled")) or not (
                    n.endswith(("_low", "_high")) or n == "guardian_body" or n in EXTRAS):
                continue
            keep = ~arm_mask(o) if pose == "rest" else np.ones(len(o.data.vertices), bool)
            if not keep.any():
                continue
            for key in (("A", "B", "C") if n.startswith("guardian_") else ("A",)):
                set_variant(objs, key)
                co = evaluated(o)[0][keep]
                r = np.hypot(co[:, 0], co[:, 1])
                i = int(np.argmax(r))
                best.append((float(r[i]), n, key, co[i]))
        set_variant(objs, "A")
        best.sort(key=lambda b: -b[0])
        seen = set()
        for r, n, key, p in best:
            if n not in seen and len(seen) < 6:
                seen.add(n)
                print(f"ASSEMBLE hurtbox {pose} {'(arms excluded)' if pose == 'rest' else '(info)':<16} {n:<28} "
                      f"{r:.4f} m at {at(p)}")
    set_pose(rig, "rest")
    check("hurtbox: body + costume within 0.32 m of the vertical axis, rest pose, arms excluded (kit contract)",
          best[0][0] <= HURTBOX, f"{best[0][0]:.4f} m, {best[0][1]}")
    return best[0]


main()
log("done;", "all checks passed" if not check.fails else f"FAILED: {check.fails}")
if check.fails:
    sys.exit(1)
