"""Builds the shield-bearer's cuirass (tanko) and his two shoulder guards (kata-yoroi) in Blender 5.2, each as a high
object (bevels, rivets, raised triangle plates, U-rims, rope twist, lacing, hammer dents: the bake source and the
clay-review render) and a low object (the game mesh, counted against the budget), fitted to the body's T-pose skin and
saved with geo.save_piece("cuirass") to _cache/work/pieces/cuirass.blend.

    python -I source_art/characters/guardian/scripts/blender_run.py source_art/characters/guardian/scripts/build_cuirass.py [-- --cycles]

Targets: docs/design/guardians/SHIELDBEARER_KIT.md ("Cuirass: tanko", "Shoulder guards: kata-yoroi"), the budgets and
bones in docs/GUARDIAN_MODEL_SPEC.md and the kit's clearance contract (distances from the skin of faces A, B and C):
- cuirass inner face 25-35 mm off the skin, its bottom rim at z 1.03 flaring to 35-45 mm; armholes leave the shoulder
  joint free; neck rim below the garment collar; straps and back plate below the neck base; the bell skirt's top
  (outer face <= 22 mm off the skin at z 1.06) tucks inside with 6 mm to spare;
- shoulder guards >= 21 mm off the arm skin (sleeve <= 15 mm + 6 mm), 20 mm clear of the cuirass, rigid on upperarm_l/r;
  in the carry pose (review round 2) each lame's arc stops where it would come within G_CARRY_SKIN of the posed torso
  skin or G_CARRY_CUI of the cuirass (checked: >= 14 mm off the torso skin, so >= 6 mm off the kinu, and >= 6 mm off
  the cuirass). The kit contract's "top edge 20 mm below the armhole rim at rest" cannot hold in the T-pose for a guard
  that covers the top of the arm (the arm's top is at z 1.44, the armhole rim's top at 1.40): the guards stay over the
  shoulder cap, top edge about z 1.47; reported for Kiran, not silently changed;
- everything but the arms within 0.32 m of the vertical axis.
The body is read from a copy appended out of _cache/work/body.blend (never written) and removed before saving.
Review round 2: the low's top edge (armholes, back neck) is sampled by GRID_COLS columns, weighted toward the
armholes, over GRID_ROWS rows (was 13 rows x 56 columns: the armhole curves showed straight segments at 1.5 m).
Review round 1: the shell is convex in plan (each row's convex hull, then smoothed along z without dipping under it),
so it no longer follows the pectorals, the sternum and the spine groove like a muscle cuirass; over those hollows the
inner face stands up to about 45 mm off the skin (reported, a contract exception the design asks for). The armholes
are also carved for the carry pose (CARRY, the same values as assemble.py): the rig is appended with a second body
copy, posed, and every side column's top edge drops to 4 mm under the lowest point where the outer face comes within
ARM_CLEAR of the posed upper arm's skin.

Objects (identity transforms, world-space vertices, geo.finish metadata, one material slot per tag, main tag first):
- cuirass_shell_<high|low>: shell, bands, plates, rims, hinge, straps, tie knots, mirror cord loop; bone spine_03.
  The low also carries "mirror_point" / "mirror_normal": where the back of the chest mirror's knob sits (props.blend).
- cuirass_tie<1-3>_<high|low>: the hanging ends of the three tie cords at the opening; the lows carry
  "chain" (world points knot -> tip, 3 segments) and "chain_parent" (spine_03); bone cord_cuirass_<k>.
- cuirass_shoulder_<l|r>_<high|low>: 5 laced lames; bone upperarm_l / upperarm_r.
Budgets (low): cuirass + ties 4000 tris, both shoulder guards 2000, pooled to 6000 for the three (review round 2). No
UVs yet.
Writes previews/cuirass_*.png (Workbench; --cycles adds the Cycles clay close-ups at 1.5 m and 4 m). Self-checks print
CUIRASS check lines; a failure still saves and renders, then exits 1. Blender units are metres, Z up, he faces -Y.
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gkit import geo, preview  # noqa: E402
from gkit.preview import close_tiles, sheet, turn_tiles  # noqa: E402
from gkit.shapes import (TAU, Checker, bevel, catmull, circle, dome, fillet, finish, join, lathe, merge, outward,  # noqa: E402
                         part, place, rope_loop, rope_profile, stats, sweep)

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
check = Checker("cuirass")
preview.COLOR_TYPE = "MATERIAL"  # several tags per object: colour Workbench by material
LM = geo.landmarks()
BODY_BLEND = os.path.join(geo.WORK, "body.blend")
PROPS_BLEND = os.path.join(geo.PIECES, "props.blend")
VARIANTS = ("Basis", "variant_B", "variant_C")
ARM_BONES = ("upperarm", "lowerarm", "hand", "index", "middle", "ring", "pinky", "thumb")
# Carry pose, degrees in rest armature space: upper arm drop (down about Y), forward swing (about X), twist about the
# arm; elbow bend. Must match assemble.CARRY.
CARRY = {"l": (62.0, 30.0, 40.0, 90.0), "r": (64.0, 10.0, 90.0, 0.0)}
ARM_CLEAR, CARVE_FLOOR = 0.040, 1.18  # outer face to the posed upper arm's skin (sleeve and a gap); lowest armhole

# Contract (metres off the skin unless noted).
SHELL_MIN, SHELL_MAX, RIM_MIN, RIM_MAX = 0.025, 0.035, 0.035, 0.045
SKIRT_TOP, SKIRT_OUT, ARMOUR_GAP = 1.06, 0.022, 0.006
GUARD_MIN, GUARD_CUIRASS, HURTBOX = 0.021, 0.020, 0.32
NECK_BASE = LM["points"]["neck_front"][2]
SHOULDER_JOINT = Vector(LM["bones"]["upperarm_l"]["head"])

# Shell chart: the inner face as a radius r(theta, z) round a vertical axis at y = CY; theta 0 is his front (-Y),
# +90 deg his left (+X). Fitted to the skin by nearest distance: 30 mm, flaring to 40 mm at the bottom rim.
CY = -0.025
TH_N, Z0, ZD, Z_N = 180, 1.00, 0.005, 101
TH_D = TAU / TH_N
THS = np.arange(TH_N) * TH_D
ZS = Z0 + ZD * np.arange(Z_N)
FIT, FIT_RIM, Z_BOT, Z_FLARE = 0.030, 0.040, 1.03, 1.12
# Plate stack (offsets along the chart normal from the inner face): shell 0-3 mm, raised plates 2.8-4.3, bands
# 2.8-5.5, U-rim lips 1 mm on either face, rivet heads on the bands; the low's outer face sits at 4.5 mm.
T_SHELL, A_RAISED, A_BAND, A_LOW = 0.003, 0.0043, 0.0055, 0.0045
RIM_T, RIM_W, RIM_CLEAR = 0.001, 0.005, 0.006
OPEN_TH, OPEN_GAP = math.radians(-30.0), 0.006  # opening on his right front, 6 mm between the plate edges
HINGE_TH, HINGE_GAP = math.radians(92.0), 0.0012
BANDS = ((1.030, 1.060), (1.125, 1.155), (1.220, 1.250), (1.315, 1.345))
TOOTH = 0.060  # target base of a triangle plate; rivets sit every half tooth along the band edges (about 30 mm)
UNDER = 0.008  # plates run this far under the bands
TIES = (1.100, 1.190, 1.283)
TIE_D, TAIL_LEN, TAIL_A = 0.004, 0.070, 0.0085
STRAP_X, STRAP_W, STRAP_T, STRAP_OFF = 0.145, 0.040, 0.0035, 0.027
STRAP_END_Z = (1.352, 1.360)  # front / back end of each strap on the plates
MIRROR_Z, MIRROR_CLEAR = 1.29, 0.058
RIVET_A, RIVET_H = 0.0025, 0.0012

# Shoulder guards: 5 lames 37 mm tall overlapping 10 mm, from just below the shoulder point toward mid upper arm,
# arcs of +-112 deg over the top (outside in the arms-down pose), open underneath.
G_N, G_H, G_OV, G_PHI_DEG = 5, 0.037, 0.010, 112
G_PHI = math.radians(G_PHI_DEG)
G_X0 = LM["points"]["shoulder_L"][0] + 0.021
G_FIT, G_T, G_FLARE, G_RC = 0.026, 0.003, 0.004, 0.007
G_CARRY_SKIN, G_CARRY_CUI = 0.018, 0.010  # carry pose: trim the lames' arcs short of the torso skin / the cuirass
GRID_ROWS, GRID_COLS, Z_WEIGHT, BACK_W = 9, 86, 2.9, 2.7  # low shell: rows, inner columns (at most), armhole
# weighting of z, back-neck weighting of the plan length (between the back straps)
LACE_W, LACE_T = 0.004, 0.0013

t0 = time.time()


def log(*a):
    print("CUIRASS", *a, f"({time.time() - t0:.0f} s)")


# ---------------------------------------------------------------- body
def load_body():
    """Appends the body, eyes, brows, lashes and teeth (never the rig) from body.blend, unparented, armature off."""
    with bpy.data.libraries.load(BODY_BLEND, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith("guardian_") and n != "guardian_rig"]
    out = {}
    for o in dst.objects:
        bpy.context.scene.collection.objects.link(o)
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
        for m in [m for m in o.modifiers if m.type == "ARMATURE"]:
            o.modifiers.remove(m)
        out[o.name] = o
    return out


def posed_upper_arms():
    """Skin points (Basis) of both upper arms (dominant bone upperarm_l/r) with the rig in the carry pose: a second
    copy of the body and the rig are appended, posed and evaluated, then removed. Also sets CARRY_TORSO (a BVH of the
    posed skin whose faces ride on no arm bone) and CARRY_M (side -> 4x4 carrying a point rigid on upperarm_<side>
    from rest to the carry pose)."""
    global CARRY_TORSO, CARRY_BODY, CARRY_M
    with bpy.data.libraries.load(BODY_BLEND, link=False) as (src, dst):
        dst.objects = ["guardian_rig", "guardian_body"]
    rig, body = dst.objects
    for o in (rig, body):
        bpy.context.scene.collection.objects.link(o)
    body.parent = None
    body.matrix_world = Matrix()
    for m in list(body.modifiers):
        body.modifiers.remove(m)
    body.modifiers.new("arm", "ARMATURE").object = rig
    rig.animation_data_clear()
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix()

    def rot(bone, R, p):
        b = rig.data.bones[bone]
        M = Matrix.Translation(p) @ R.to_4x4() @ Matrix.Translation(-p)
        rig.pose.bones[bone].matrix_basis = b.matrix_local.inverted() @ M @ b.matrix_local

    for side, sg in (("l", 1), ("r", -1)):
        drop, fwd, bend, twist = CARRY[side]
        rot("upperarm_" + side, Matrix.Rotation(math.radians(-fwd), 3, "X") @
            Matrix.Rotation(math.radians(sg * drop), 3, "Y") @ Matrix.Rotation(math.radians(twist), 3, "X"),
            rig.data.bones["upperarm_" + side].head_local)
        rot("lowerarm_" + side, Matrix.Rotation(math.radians(-sg * bend), 3, "Z"),
            rig.data.bones["lowerarm_" + side].head_local)
    bpy.context.view_layer.update()
    names = [g.name for g in body.vertex_groups]
    bones = set(names[names.index("pelvis"):])
    up = np.zeros(len(body.data.vertices), bool)
    for v in body.data.vertices:
        gs = [g for g in v.groups if names[g.group] in bones]
        if gs:
            up[v.index] = names[max(gs, key=lambda g: g.weight).group].startswith("upperarm")
    for kb in (body.data.shape_keys.key_blocks[1:] if body.data.shape_keys else []):
        kb.value = 0.0
    eo = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = eo.to_mesh()
    P = np.array([tuple(v.co) for v in me.vertices])[up]
    arm = np.zeros(len(body.data.vertices), bool)
    for v in body.data.vertices:
        gs = [g for g in v.groups if names[g.group] in bones]
        if gs:
            arm[v.index] = names[max(gs, key=lambda g: g.weight).group].startswith(ARM_BONES)
    CARRY_BODY = BVHTree.FromPolygons([tuple(v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    CARRY_TORSO = BVHTree.FromPolygons([tuple(v.co) for v in me.vertices],
                                       [tuple(p.vertices) for p in me.polygons if not arm[list(p.vertices)].any()])
    CARRY_M = {sd: rig.matrix_world @ rig.pose.bones["upperarm_" + sd].matrix @
               rig.data.bones["upperarm_" + sd].matrix_local.inverted() @ rig.matrix_world.inverted() for sd in "lr"}
    eo.to_mesh_clear()
    assert len(P) > 100 and P[:, 2].min() < 1.2, ("posed upper arms", len(P))  # the pose took
    for o in (body, rig):
        bpy.data.objects.remove(o, do_unlink=True)
    return P


def convex_chart():
    """Review round 1: no muscle cuirass. Each row of the inner face becomes its convex hull in plan, then the rows
    are smoothed along z, never dipping under the hull (a few passes: small dips under the chest fill, the waist of the
    hourglass stays)."""
    global R
    c = np.array([0.0, CY])
    dirs = np.stack([np.sin(THS), -np.cos(THS)], -1)
    for j in range(Z_N):
        P = c + dirs * R[:, j, None]
        H = hull2d(P)
        A, B = H, np.roll(H, -1, 0)
        E = B - A
        # ray c + t d meets edge A + u E: solve [d, -E] [t, u] = A - c
        den = dirs[:, None, 0] * -E[None, :, 1] + E[None, :, 0] * dirs[:, None, 1]
        rel = A - c
        t = (rel[None, :, 0] * -E[None, :, 1] + E[None, :, 0] * rel[None, :, 1]) / np.where(np.abs(den) < 1e-12, 1e-12, den)
        u = (dirs[:, None, 0] * rel[None, :, 1] - dirs[:, None, 1] * rel[None, :, 0]) / np.where(np.abs(den) < 1e-12, 1e-12, den)
        t = np.where((u >= -1e-9) & (u <= 1 + 1e-9) & (t > 0), t, np.inf)
        R[:, j] = np.minimum(np.maximum(R[:, j], t.min(1)), R_CAP)
    base = R.copy()
    for _ in range(12):
        Rz = R.copy()
        Rz[:, 1:-1] = (R[:, :-2] + 2 * R[:, 1:-1] + R[:, 2:]) / 4
        R = np.maximum(base, Rz)
    # The flare and the bottom rim keep their 45 mm ceiling: there the hull may not bridge the spine groove fully.
    dirs3 = np.stack([np.sin(THS), -np.cos(THS), np.zeros(TH_N)], -1)[:, None, :]
    fl = ZS <= Z_FLARE + 0.01
    for _ in range(6):
        d, _, u = nearest(SKIN_FIT, _pt(THS[:, None], ZS[None, fl], R[:, fl]))
        cos = np.clip((u * dirs3).sum(-1), 0.35, 1.0)
        R[:, fl] -= np.clip(d - (RIM_MAX - 0.0015), 0, None) / cos


def hull2d(P):
    """Convex hull (counter-clockwise) of 2D points: monotone chain."""
    pts = sorted(map(tuple, P))

    def half(seq):
        h = []
        for q in seq:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(q)
        return h

    lo, hi = half(pts), half(pts[::-1])
    return np.array(lo[:-1] + hi[:-1])


def body_data(body):
    """Per face variant a BVH of the whole skin, plus a torso BVH (arms left out) and an arm BVH for fitting."""
    me = body.data
    mw = np.array(body.matrix_world)
    polys = [list(p.vertices) for p in me.polygons]
    names = [g.name for g in body.vertex_groups]
    bones = set(names[names.index("pelvis"):])
    arm = np.zeros(len(me.vertices), bool)
    for v in me.vertices:
        gs = [g for g in v.groups if names[g.group] in bones]
        if gs:
            arm[v.index] = names[max(gs, key=lambda g: g.weight).group].startswith(ARM_BONES)
    variants = {}
    for key in VARIANTS:
        co = np.empty(len(me.vertices) * 3)
        me.shape_keys.key_blocks[key].data.foreach_get("co", co)
        co = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
        variants[key] = (co, BVHTree.FromPolygons(co.tolist(), polys))
    co = variants["Basis"][0]
    torso = BVHTree.FromPolygons(co.tolist(), [p for p in polys if not arm[p].any()])
    arms = BVHTree.FromPolygons(co.tolist(), [p for p in polys if arm[p].all()])
    return variants, torso, arms


def nearest(bvh, pts):
    """Signed distance (negative inside) from each point to the surface, the point's (x, y, z) nearest spot and the
    unit vector from that spot to the point."""
    flat = np.asarray(pts, float).reshape(-1, 3)
    d, loc, u = np.empty(len(flat)), np.empty_like(flat), np.empty_like(flat)
    for i, p in enumerate(flat):
        p = Vector(p)
        q, n, _, dist = bvh.find_nearest(p)
        v = p - q
        s = 1.0 if v.dot(n) >= 0 else -1.0
        d[i], loc[i] = s * dist, q
        u[i] = v * (s / dist) if dist > 1e-9 else n
    shape = np.asarray(pts).shape[:-1]
    return d.reshape(shape), loc.reshape(shape + (3,)), u.reshape(shape + (3,))


def skin_dist(variants, pts):
    """Smallest signed distance to the skin over the three face variants, and the variant and spot where it occurs."""
    best, where, which = None, None, None
    for key, (_, bvh) in variants.items():
        d, loc, _ = nearest(bvh, pts)
        if best is None:
            best, where, which = d, loc, np.full(d.shape, key, object)
        else:
            m = d < best
            best, where[m], which[m] = np.where(m, d, best), loc[m], key
    return best, where, which


def skin_dist_max(variants, pts):
    return np.max([nearest(bvh, pts)[0] for _, bvh in variants.values()], axis=0)


# ---------------------------------------------------------------- shell chart
R = None  # (TH_N, Z_N) inner-face radius, set by fit_chart
LEN = None  # (Z_N,) arc length of each row of the shell's outer face between the opening's edges
LREF = None  # LEN at Z_REF
FTAB = None  # (F_N,) theta at each arc fraction f of the row at Z_REF; f = 0 at the opening's centre-side edge
F_N, Z_REF, R_CAP = 1441, 1.19, 0.27  # one reference row keeps the columns vertical; R_CAP: where the arms are left out


def fit_target(z):
    s = np.clip((Z_FLARE - z) / (Z_FLARE - Z_BOT), 0, 1)
    return FIT + (FIT_RIM - FIT) * s * s * (3 - 2 * s)


def _radius(th, z):
    ti = np.mod(th, TAU) / TH_D
    i0 = np.floor(ti).astype(int) % TH_N
    ft = ti - np.floor(ti)
    zi = np.clip((z - Z0) / ZD, 0, Z_N - 1.000001)
    j0 = np.floor(zi).astype(int)
    fz = zi - j0
    i1 = (i0 + 1) % TH_N
    return ((1 - ft) * (1 - fz) * R[i0, j0] + ft * (1 - fz) * R[i1, j0] + (1 - ft) * fz * R[i0, j0 + 1] +
            ft * fz * R[i1, j0 + 1])


def _pt(th, z, r):
    th, z, r = np.broadcast_arrays(th, z, r)
    return np.stack([r * np.sin(th), CY - r * np.cos(th), z], -1)


def surf(th, z, a=0.0):
    """Points a metres out along the chart normal from the inner face at (theta, z), and the normals."""
    th, z, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(z, float), np.asarray(a, float))
    e, h = TH_D / 2, ZD / 2
    pt = _pt(th + e, z, _radius(th + e, z)) - _pt(th - e, z, _radius(th - e, z))
    pz = _pt(th, z + h, _radius(th, z + h)) - _pt(th, z - h, _radius(th, z - h))
    n = np.cross(pt, pz)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return _pt(th, z, _radius(th, z)) + a[..., None] * n, n


def smooth2(r, w=0.5):
    rt = (np.roll(r, 1, 0) + np.roll(r, -1, 0)) / 2
    rz = r.copy()
    rz[:, 1:-1] = (r[:, :-2] + r[:, 2:]) / 2
    return w * r + (1 - w) * (rt + rz) / 2


def fit_chart(skin):
    """Fits the inner face: first straight to the target distance, then alternating heavy smoothing of r with a
    projection back into the window (target -3/+4 mm). The result is the smoothest surface in the window: it touches
    the low side on the peaks (chest, shoulder blades) and bridges the hollows, a smooth barrel and not a muscle
    cuirass. Above the armpits at his sides (theta 65-125 deg, z > 1.29) the rays run into the arm: there r only
    follows the smoothing, and the armholes are carved out of it later (make_top)."""
    global R
    R = np.full((TH_N, Z_N), 0.24)
    side = np.abs(np.abs((np.degrees(THS) + 180) % 360 - 180) - 95)[:, None] <= 30
    free = side & (ZS[None, :] > 1.29)
    tgt = fit_target(ZS)[None, :]
    lo, hi = tgt - 0.003, tgt + 0.004
    dirs = np.stack([np.sin(THS), -np.cos(THS), np.zeros(TH_N)], -1)[:, None, :]
    for it in range(34):
        d, _, u = nearest(skin, _pt(THS[:, None], ZS[None, :], R))
        cos = np.clip((u * dirs).sum(-1), 0.35, 1.0)
        push = tgt - d if it < 8 else np.where(d < lo, lo - d, np.where(d > hi, hi - d, 0.0))
        push[free] = 0.0 if it >= 8 else push[free]
        R = np.minimum(R + 0.9 * push / cos, R_CAP)
        if 8 <= it < 33:
            for _ in range(4):
                R = smooth2(R)
    return d


def build_ftable():
    """Arc-length table of the outer face's row at Z_REF, starting at the opening and running round through his front,
    left side, back and right side; and the length of every row between the opening's edges."""
    global LEN, LREF, FTAB
    ths = OPEN_TH + np.radians(np.linspace(0, 360, 2881))
    p, _ = surf(ths, Z_REF, T_SHELL)
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    LREF = cum[-1] - OPEN_GAP
    FTAB = np.interp(OPEN_GAP / 2 + np.linspace(0, 1, F_N) * LREF, cum, ths)
    ths = np.linspace(FTAB[0], FTAB[-1], 2881)
    LEN = np.array([np.linalg.norm(np.diff(surf(ths, z, T_SHELL)[0], axis=0), axis=1).sum() for z in ZS])


def length(z):
    return np.interp(z, ZS, LEN)


def theta(f, z=None):
    """Theta of arc fraction f (the same on every row: the columns are vertical)."""
    return np.interp(np.asarray(f, float), np.linspace(0, 1, F_N), FTAB)


def X(f, z, a=0.0):
    """Shell point and normal at arc fraction f, height z, a metres off the inner face."""
    f, z = np.broadcast_arrays(np.asarray(f, float), np.asarray(z, float))
    return surf(theta(f, z), z, a)


def f_of_theta(th, z=None):
    """Arc fraction of theta (outside the shell: the nearer edge)."""
    return float(np.interp(np.mod(th - OPEN_TH, TAU), FTAB - OPEN_TH, np.linspace(0, 1, F_N)))


# ---------------------------------------------------------------- top edge (neck rim, armholes, back plate)
TOP_CURVE = None


def make_top(th_front, th_back, full, arm_pts=None):
    """Top edge height against |theta| (deg): a low neck rim at the front, plateaus under the straps and the back
    plate rising toward the nape; the armholes are carved wherever the inner face would come closer than 28 mm to the
    skin (arms included) or farther than the window, less 8 mm, then smoothed without rising."""
    global TOP_CURVE
    f, b = math.degrees(th_front), math.degrees(th_back)
    ctrl = [(0, 1.374), (f * 0.55, 1.388), (f - 7, 1.402), (f + 6, 1.402), (90, 1.402), (b - 7, 1.428), (b + 7, 1.432),
            (180, 1.428)]
    pts = [(-x, z) for x, z in reversed(ctrl[1:])] + ctrl + [(360 - x, z) for x, z in reversed(ctrl[:-1])]
    curve = catmull([Vector((x, z, 0)) for x, z in pts], 0.5)
    design = np.interp(np.degrees(THS), [p.x for p in curve], [p.y for p in curve])
    d = nearest(full, _pt(THS[:, None], ZS[None, :], R))[0]
    ok = ((d >= 0.0255) & (d <= 0.040)) | (ZS[None, :] < 1.20)  # far side: the capped chart where the arms are left out
    zb = int(round((Z_BOT - Z0) / ZD))
    valid = np.array([Z0 + ZD * (zb + np.argmin(np.append(ok[i, zb:], False)) - 1) for i in range(TH_N)])
    side = np.abs(np.abs((np.degrees(THS) + 180) % 360 - 180) - 90) <= 50  # armholes: theta 40-140 deg
    top = np.where(side, np.minimum(design, valid - 0.008), design)
    if arm_pts is not None:  # carry pose: lowest point of each side column where the outer face meets the posed arm
        from mathutils.kdtree import KDTree
        kd = KDTree(len(arm_pts))
        for i, q in enumerate(arm_pts):
            kd.insert(q, i)
        kd.balance()
        zs = ZS[ZS >= 1.15]
        carve = np.full(TH_N, 9.0)
        for i in np.flatnonzero(side):
            P = surf(np.full(zs.shape, THS[i]), zs, A_LOW)[0]
            near = np.array([kd.find(Vector(q))[2] for q in P])
            hit = np.flatnonzero(near < ARM_CLEAR)
            if len(hit):
                carve[i] = max(CARVE_FLOOR, zs[hit[0]] - 0.004)
        top = np.minimum(top, carve)
        log("carry carve: lowest", f"{carve.min():.3f}", "at", f"{np.degrees(THS[int(np.argmin(carve))]):.0f}", "deg")
    top = np.minimum(top, np.roll(top[::-1], 1))  # symmetric: |theta|
    k = 4  # +-8 deg: erode, then average (never rises)
    ero = np.min([np.roll(top, j) for j in range(-k, k + 1)], axis=0)
    top = np.mean([np.roll(ero, j) for j in range(-k, k + 1)], axis=0)
    deg = np.degrees(THS)
    TOP_CURVE = (np.append(deg[:TH_N // 2 + 1], 180.0), np.append(top[:TH_N // 2 + 1], top[TH_N // 2]))
    log("top edge every 10 deg:", " ".join(f"{z:.3f}" for z in top[:TH_N // 2 + 1:5]))


def top_of_theta(th):
    deg = np.abs((np.degrees(th) + 180) % 360 - 180)
    return np.interp(deg, *TOP_CURVE)


def ztop(f):
    f = np.asarray(f, float)
    z = np.full(f.shape, 1.30)
    for _ in range(5):
        z = top_of_theta(theta(f, z))
    return z


# ---------------------------------------------------------------- mesh builders
def grid_solid(pout, pin, tag):
    """Closed solid between two (rows, cols, 3) grids of matching points: outer face, inner face and the four walls."""
    rows, cols = pout.shape[:2]
    v = np.concatenate([pout.reshape(-1, 3), pin.reshape(-1, 3)])
    idx = np.arange(rows * cols).reshape(rows, cols)
    off = rows * cols
    a, b, c, d = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()
    loop = np.concatenate([idx[0, :], idx[1:, -1], idx[-1, -2::-1], idx[-2:0:-1, 0]])
    l2 = np.roll(loop, -1)
    faces = np.concatenate([np.stack([a, b, c, d], 1), np.stack([d, c, b, a], 1) + off,
                            np.stack([loop, loop + off, l2 + off, l2], 1)]).tolist()
    return outward([tuple(p) for p in v], faces, [tag] * len(faces))


RNG = np.random.default_rng(11)
DENTS = np.stack([RNG.uniform(0, 1, 900), RNG.uniform(1.02, 1.45, 900), RNG.uniform(0.00012, 0.00032, 900),
                  RNG.uniform(0.005, 0.012, 900)], 1)


def dent(F, Z):
    """Slight hammer dents: depth (metres, >= 0) at shell coordinates (f, z)."""
    ds_scale = length(Z)
    out = np.zeros(F.shape)
    for c in range(0, len(DENTS), 150):
        fc, zc, dep, rad = (DENTS[c:c + 150, k] for k in range(4))
        ds = (F[..., None] - fc) * ds_scale[..., None]
        out += (dep * np.exp(-((ds ** 2 + (Z[..., None] - zc) ** 2) / rad ** 2))).sum(-1)
    return np.minimum(out, 0.0005)


def slab(F, Z, a_in, a_out, tag, dents=False):
    """A plate on the shell over the (rows, cols) grid of (f, z) coordinates, from a_in to a_out off the inner face."""
    a_out = a_out - (dent(F, Z) if dents else 0.0)
    return grid_solid(X(F, Z, a_out)[0], X(F, Z, a_in)[0], tag)


def col_grid(f0, f1, zlo, zhi, step):
    """(f, z) grids of columns f0..f1 about step metres apart, each from zlo(f) to zhi(f); columns where the range is
    under 3 mm are dropped and the rest split into runs."""
    nc = max(2, int(math.ceil((f1 - f0) * LREF / step)) + 1)
    fs = np.linspace(f0, f1, nc)
    lo, hi = zlo(fs), zhi(fs)
    ok = hi - lo >= 0.003
    out, i = [], 0
    while i < nc:
        if not ok[i]:
            i += 1
            continue
        j = i
        while j < nc and ok[j]:
            j += 1
        if j - i >= 2:
            nr = max(2, int(math.ceil((hi[i:j] - lo[i:j]).max() / step)) + 1)
            t = np.linspace(0, 1, nr)[:, None]
            out.append((np.broadcast_to(fs[i:j], (nr, j - i)).copy(), lo[i:j] + t * (hi[i:j] - lo[i:j])))
        i = j
    return out


def frame_basis(p, n, t):
    """4x4 matrix at p with +Z along n and +X along t (made square to n)."""
    n = Vector(n).normalized()
    t = (Vector(t) - Vector(t).dot(n) * n).normalized()
    m = Matrix((t, n.cross(t), n)).transposed().to_4x4()
    m.translation = Vector(p)
    return m


def tangent_f(f, z):
    return X(f + 1e-4, z)[0] - X(f - 1e-4, z)[0]


# ---------------------------------------------------------------- cuirass layout
def layout():
    """Panels, hinge and triangle layout: the same tooth count on every row, a tooth corner on the hinge seam and an
    up-tooth centred on his front centre line (under the chest mirror)."""
    lmid = float(length(np.array(1.19)))
    n = int(round(lmid / TOOTH))
    f0 = f_of_theta(0.0, 1.283)
    phase = (f0 * n - 0.5) % 1.0
    fh = f_of_theta(HINGE_TH, 1.15)
    k = round(fh * n - phase)
    fh = (k + phase) / n
    hg = HINGE_GAP / 2 / LREF
    return dict(n=n, phase=phase, fh=fh, panels=((0.0, fh - hg), (fh + hg, 1.0)))


def rim_paths(L):
    """Rim centre-line paths per panel in (f, z): from the hinge seam along the bottom edge, up the opening edge and
    back along the top edge to the seam, corners rounded 8 mm, sampled about every 3 mm."""
    out = []
    for lo, hi in L["panels"]:
        edge, seam = (lo, hi) if lo == 0.0 else (hi, lo)
        fs = np.linspace(seam, edge, 400)
        zt = float(ztop(np.array(edge)))
        fz = [(f, Z_BOT) for f in fs] + [(edge, z) for z in np.linspace(Z_BOT, zt, 60)[1:-1]] +              [(f, float(ztop(np.array(f)))) for f in fs[::-1]]
        pts = [(f * float(length(np.array(z))), z) for f, z in fz]  # metric (s, z): the fillet radius is in metres
        corners = (pts[399], pts[399 + 59])
        pl = [(x, z, 0.008 if (x, z) in corners else 0.0) for x, z in pts
              if (x, z) in corners or min(math.dist((x, z), c) for c in corners) > 0.022]
        P = np.array(fillet(pl, segs=8))
        cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        ss = np.linspace(0, cum[-1], max(10, int(cum[-1] / 0.003)))
        sx, sz = np.interp(ss, cum, P[:, 0]), np.interp(ss, cum, P[:, 1])
        out.append((sx / length(sz), sz))
    return out


def rim_sweep(fz, outward_sign, profile, tag="bronze"):
    """Sweeps a rim profile (a off the inner face, b past the plate edge) along an edge path given in (f, z). The path
    runs seam -> bottom -> opening edge -> top -> seam, so the panel lies on one fixed side of it: outward_sign picks
    the other side (-1 for the panel whose opening edge is f = 0, +1 for the other)."""
    f, z = fz
    P, N = X(f, z)
    T = np.gradient(P, axis=0)
    frames = []
    for i in range(len(f)):
        n = Vector(N[i])
        t = Vector(T[i]).normalized()
        frames.append((n, t.cross(n).normalized() * outward_sign))
    return sweep([Vector(p) for p in P], profile, tag, frame=lambda i: frames[i])


def rim_profile(high):
    t, w, rt = T_SHELL, RIM_W, RIM_T
    if not high:
        return [(-rt, -w), (-rt, rt), (t + rt, rt), (t + rt, -w), (t + 0.0001, -w), (t + 0.0001, 0.0001),
                (-0.0001, 0.0001), (-0.0001, -w)]
    pts = [(-rt, -w, 0.0004), (-rt, rt, 0.0016), (t + rt, rt, 0.0016), (t + rt, -w, 0.0004), (t + 0.0001, -w, 0.0002),
           (t + 0.0001, 0.0001, 0), (-0.0001, 0.0001, 0), (-0.0001, -w, 0.0002)]
    return fillet(pts, segs=3, closed=True)


def rivet_spots(L):
    """Rivets along the band edges every half tooth, 7.5 mm in from each edge (one row on the bottom band), kept off
    the rims, the hinge seam, the armholes and the chest mirror's disc."""
    out = []
    n, ph = L["n"], L["phase"]
    rows = [(BANDS[0][0] + RIM_W + (BANDS[0][1] - BANDS[0][0] - RIM_W) / 2)] + \
           [z for z0, z1 in BANDS[1:] for z in (z0 + 0.0075, z1 - 0.0075)]
    mf = f_of_theta(0.0, MIRROR_Z)
    for z in rows:
        for k in range(-1, 2 * n + 2):
            f = (k / 2 + ph) / n
            lz = float(length(np.array(z)))
            if not (0 < f < 1):
                continue
            if min(f, 1 - f) * lz < RIM_W + 0.008 or abs(f - L["fh"]) * lz < 0.008:
                continue
            if z > float(ztop(np.array(f))) - RIM_W - 0.009:
                continue
            if math.hypot((f - mf) * lz, z - MIRROR_Z) < MIRROR_CLEAR:
                continue
            out.append((f, z))
    return out


def raised_plates(L):
    """Up-pointing triangle plates in the three rows between the bands, plus the front top plate and the back plate
    (oshitsuke-ita) above the chest band: (rows, cols) (f, z) grids."""
    n, ph = L["n"], L["phase"]
    grids = []
    for (_, zb), (za, _) in zip(BANDS[:-1], BANDS[1:]):
        for k in range(-1, n + 1):
            fm = (k + 0.5 + ph) / n
            zs = np.linspace(zb - UNDER, za + UNDER, 16)
            lz = length(zs)
            half = np.maximum((0.5 / n - 0.0008 / lz) * (za - zs) / (za - zb), 0.001 / lz)
            rows_f = []
            for z, h, l in zip(zs, half, lz):
                lo, hi = fm - h, fm + h
                for p0, p1 in L["panels"]:
                    if lo < p1 and hi > p0:  # clip to the panel it overlaps most, off the rims and the seam
                        m0 = p0 + (RIM_CLEAR / l if p0 == 0.0 else 0.0008 / l)
                        m1 = p1 - (RIM_CLEAR / l if p1 == 1.0 else 0.0008 / l)
                        if min(hi, p1) - max(lo, p0) > 0.25 * (hi - lo):
                            lo, hi = max(lo, m0), min(hi, m1)
                            break
                else:
                    lo = hi
                rows_f.append((lo, hi, z))
            rows_f = [r for r in rows_f if (r[1] - r[0]) * length(np.array(r[2])) > 0.0012]
            if len(rows_f) < 4:
                continue
            cap = min(float(ztop(np.array(f))) for f in np.linspace(rows_f[0][0], rows_f[0][1], 9)) - RIM_CLEAR
            rows_f = [r for r in rows_f if r[2] <= cap]
            if len(rows_f) < 4 or rows_f[-1][2] < zb + 0.012:
                continue
            F = np.array([np.linspace(lo, hi, 14) for lo, hi, _ in rows_f])
            Z = np.array([[z] * 14 for _, _, z in rows_f])
            grids.append((F, Z))
    # top plates: wherever 12 mm or more of shell shows above the chest band
    zlo = BANDS[-1][1] - UNDER
    for p0, p1 in L["panels"]:
        def zhi(fs):
            return ztop(fs) - RIM_CLEAR
        for F, Z in col_grid(p0 + RIM_CLEAR / LREF if p0 == 0 else p0 + 0.0008 / LREF,
                             p1 - RIM_CLEAR / LREF if p1 == 1 else p1 - 0.0008 / LREF,
                             lambda fs: np.full(fs.shape, zlo), lambda fs: np.where(zhi(fs) > zlo + UNDER + 0.012, zhi(fs), zlo),
                             0.004):
            grids.append((F, Z))
    return grids


def band_grids(L, step):
    out = []
    for z0, z1 in BANDS:
        for p0, p1 in L["panels"]:
            m0 = p0 + (RIM_CLEAR if p0 == 0 else 0.0006) / LREF
            m1 = p1 - (RIM_CLEAR if p1 == 1 else 0.0006) / LREF
            out += col_grid(m0, m1, lambda fs, z0=z0: np.full(fs.shape, max(z0, Z_BOT + RIM_CLEAR)),
                            lambda fs, z1=z1: np.minimum(z1, ztop(fs) - RIM_CLEAR), step)
    return out


# ---------------------------------------------------------------- straps, ties, mirror loop
def strap_path(variants, side):
    """Inner centre line of one shoulder strap in the plane x = side * STRAP_X, from the front plate over the shoulder
    to the back plate, STRAP_OFF off the skin and lifted over the plates, with its outward normals."""
    bvh = variants["Basis"][1]
    c = Vector((side * STRAP_X, -0.005, 1.34))
    pts, nrm = [], []
    for psi in np.radians(np.arange(-30, 211, 2.0)):
        d = Vector((0, -math.cos(psi), math.sin(psi)))
        hit, n, _, _ = bvh.ray_cast(c + d * 0.45, -d, 0.6)
        if hit is None:
            continue
        n = n if n.dot(d) > 0 else -n
        pts.append(np.array(hit + n * STRAP_OFF))
        nrm.append(np.array(n))
    P, Nn = np.array(pts), np.array(nrm)

    def lift(P, Nn):
        for i, p in enumerate(P):
            th = math.atan2(p[0], -(p[1] - CY))
            z = p[2]
            if z <= float(top_of_theta(th)) + 0.006:
                q, n = surf(th, z, 0.0)
                a = float(np.dot(p - q, n))
                need = A_RAISED + 0.0004
                if a < need:
                    P[i] = p + (need - a) * n
                Nn[i] = n
        return P, Nn

    P, Nn = lift(P, Nn)
    for _ in range(4):
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        Nn[1:-1] = (Nn[:-2] + 2 * Nn[1:-1] + Nn[2:]) / 4
        P, Nn = lift(P, Nn)
    # cut at the end heights on the plates
    top_i = int(np.argmax(P[:, 2]))
    front = [i for i in range(top_i) if P[i, 2] < STRAP_END_Z[0]]
    back = [i for i in range(top_i, len(P)) if P[i, 2] < STRAP_END_Z[1]]
    i0, i1 = (front[-1] if front else 0), (back[0] if back else len(P) - 1)
    P, Nn = P[i0:i1 + 1], Nn[i0:i1 + 1]
    for _ in range(4):
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        n = Nn - (Nn * T).sum(1, keepdims=True) * T
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        b = np.cross(T, n)
        dmin = np.minimum(nearest(bvh, P + b * STRAP_W / 2)[0], nearest(bvh, P - b * STRAP_W / 2)[0])
        need = np.maximum(STRAP_OFF - 0.001 - dmin, 0)
        for _ in range(6):  # spread the push (max, then average) so the strap edges stay smooth, not crumpled
            s = np.concatenate([[need[0]], need, [need[-1]]])
            need = (np.maximum(np.maximum(s[:-2], s[2:]), s[1:-1]) + s[1:-1]) / 2
        P = P + need[:, None] * n
        for _ in range(3):
            P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        P, Nn = lift(P, Nn)
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    return P, Nn / np.linalg.norm(Nn, axis=1, keepdims=True), cum


def resample(P, Nn, cum, count):
    s = np.linspace(cum[0], cum[-1], count)
    Pr = np.stack([np.interp(s, cum, P[:, k]) for k in range(3)], 1)
    Nr = np.stack([np.interp(s, cum, Nn[:, k]) for k in range(3)], 1)
    return Pr, Nr / np.linalg.norm(Nr, axis=1, keepdims=True)


def strap(P, Nn, high):
    T = np.gradient(P, axis=0)
    frames = []
    for i in range(len(P)):
        t = Vector(T[i]).normalized()
        n = Vector(Nn[i])
        n = (n - n.dot(t) * t).normalized()
        frames.append((n, t.cross(n).normalized()))
    w, th = STRAP_W / 2, STRAP_T
    prof = fillet([(0, -w, 0.001), (th, -w, 0.0012), (th, w, 0.0012), (0, w, 0.001)], segs=3, closed=True) if high \
        else [(0, -w), (th, -w), (th, w), (0, w)]
    mesh = sweep([Vector(p) for p in P], prof, "leather", frame=lambda i: frames[i])
    rivets = []
    if high:
        for i in (2, len(P) - 3):
            n, b = frames[i]
            for sb in (-0.011, 0.011):
                p = Vector(P[i]) + n * th + b * sb
                rivets.append(place(dome(RIVET_A, RIVET_H, 12, "iron"), frame_basis(p, n, b)))
    return mesh, rivets


def tie_frame(z):
    """At the opening (theta OPEN_TH, height z): point on the inner face, normal, tangent (toward f = 0) and up."""
    p, n = surf(OPEN_TH, z, 0.0)
    p2, _ = surf(OPEN_TH + 0.01, z, 0.0)
    t = Vector(p2 - p).normalized()
    n = Vector(n)
    up = n.cross(t).normalized()
    if up.z < 0:
        up = -up
    return Vector(p), n, t, up


def ties(high, L):
    """Per tie: (rigid mesh tuples: the cords from the holes to the knot and the knot; tail mesh tuple; chain)."""
    out = []
    for k, z in enumerate(TIES):
        p, n, t, up = tie_frame(z)
        knot = p + n * TAIL_A
        lz = float(length(np.array(z)))
        cords = []
        for f in (0.011 / lz, 1 - 0.011 / lz):
            hole, hn = X(f, z, 0.0015)
            hole, hn = Vector(hole), Vector(hn)
            out_pt = hole + hn * 0.0045
            mid = (out_pt + knot) / 2 + n * 0.001
            ctrl = [hole, out_pt, mid, knot]
            path = catmull(ctrl, 0.0012 if high else 0.006)
            prof = (lambda i, s: rope_profile(TIE_D / 2, 12, TAU * s / (3.2 * TIE_D))) if high else circle(TIE_D * 0.45, 5)
            cords.append(sweep(path, prof, "rope"))
        if high:
            ring = [knot + t * 0.006 * math.cos(a) + up * 0.0045 * math.sin(a) for a in np.linspace(0, TAU, 8, endpoint=False)]
            ring2 = [knot + up * 0.004 * math.cos(a) + n * 0.003 * math.sin(a) + t * 0.0005 for a in
                     np.linspace(0, TAU, 8, endpoint=False)]
            cords += [rope_loop(ring, TIE_D * 0.9, 12), rope_loop(ring2, TIE_D * 0.9, 12)]
        else:
            knot_m = lathe([(0, -0.0055), (0.004, -0.0035), (0.005, 0), (0.004, 0.0035), (0, 0.0055)], 6, "rope")
            cords.append(place(knot_m, frame_basis(knot, t, up)))
        # tails: two strands side by side hanging from the knot, kept TAIL_A off the shell, then straight down
        zs = np.linspace(z - 0.004, z - TAIL_LEN, 14 if high else 5)
        centre = []
        for zz in zs:
            q, qn = surf(OPEN_TH, max(zz, Z_BOT), 0.0)
            pz = Vector(q) + Vector(qn) * TAIL_A
            if zz < Z_BOT:
                pz.z = zz
            centre.append(pz)
        centre = [knot] + centre
        strands = []
        for sgn in (-1, 1):
            path = [c + t * (sgn * 0.0024) for c in centre]
            path = catmull(path, 0.002) if high else path
            if high:
                prof = lambda i, s, sgn=sgn: rope_profile(TIE_D / 2 * 0.9, 12, TAU * s / (3.2 * TIE_D) + sgn)  # noqa: E731
            else:
                prof = circle(TIE_D * 0.42, 5)
            strands.append(sweep(path, prof, "rope"))
        cum = np.concatenate([[0], np.cumsum([(centre[i + 1] - centre[i]).length for i in range(len(centre) - 1)])])
        chain = []
        for s in np.linspace(0, cum[-1], 4):
            i = min(int(np.searchsorted(cum, s, side="right")) - 1, len(centre) - 2)
            u = (s - cum[i]) / max(cum[i + 1] - cum[i], 1e-9)
            chain.append(list(centre[i].lerp(centre[i + 1], u)))
        out.append((cords, merge(*strands), chain))
    return out


def mirror_loop(high):
    """A small rope loop through two holes in the chest band, on his centre line, for the chest mirror's cord."""
    z = 1.330
    f = f_of_theta(0.0, z)
    p, n = X(f, z, 0.0)
    t = Vector(tangent_f(f, z)).normalized()
    p, n = Vector(p), Vector(n)
    up = n.cross(t).normalized()
    up = up if up.z > 0 else -up
    mm = 0.001
    ctrl = [(-11, 0, 2.0), (-11, 0, 6.0), (-6, -5, 7.0), (0, -7.5, 7.3), (6, -5, 7.0), (11, 0, 6.0), (11, 0, 2.0),
            (0, 1, 1.2)]
    pts = [p + t * (x * mm) + up * (y * mm) + n * (a * mm) for x, y, a in ctrl]
    if high:
        return rope_loop(pts, 0.0035, 12)
    return sweep(catmull(pts, 0.006, closed=True), circle(0.0016, 5), "rope", closed=True)


def hinge_parts(L):
    """Two iron hinge leaves across the left-side seam with a knuckle and four rivets each (high only)."""
    out = []
    fh = L["fh"]
    for zc in (1.092, min(1.188, float(ztop(np.array(fh))) - 0.022)):  # the upper one stays under the carry armhole
        lz = float(length(np.array(zc)))
        F, Z = np.meshgrid(np.linspace(fh - 0.016 / lz, fh + 0.016 / lz, 12), np.linspace(zc - 0.017, zc + 0.017, 10))
        out.append(slab(F, Z, 0.0028, 0.0049, "iron"))
        p, n = X(fh, zc, 0.0062)
        up = Vector((0, 0, 1))
        knuckle = lathe([(0, -0.014), (0.0024, -0.014), (0.0028, -0.0125), (0.0028, 0.0125), (0.0024, 0.014),
                         (0, 0.014)], 16, "iron")
        out.append(place(knuckle, frame_basis(p, up, Vector(n).cross(up))))
        for df in (-0.011, 0.011):
            for dz in (-0.009, 0.009):
                q, qn = X(fh + df / lz, zc + dz, 0.0049)
                out.append(place(dome(RIVET_A * 0.9, RIVET_H, 10, "iron"), frame_basis(q, qn, tangent_f(fh, zc))))
    return out


# ---------------------------------------------------------------- cuirass build
def cuirass_high(L, variants):
    parts = []
    for p0, p1 in L["panels"]:
        for F, Z in col_grid(p0, p1, lambda fs: np.full(fs.shape, Z_BOT), ztop, 0.004):
            parts.append(part("shell", slab(F, Z, 0.0, T_SHELL, "iron", dents=True), mods=[bevel(0.001, 2)]))
    plates = [slab(F, Z, 0.0028, A_RAISED, "iron", dents=True) for F, Z in raised_plates(L)]
    parts.append(part("plates", merge(*plates), mods=[bevel(0.0006, 2)]))
    bands = [slab(F, Z, 0.0028, A_BAND, "iron", dents=True) for F, Z in band_grids(L, 0.004)]
    parts.append(part("bands", merge(*bands), mods=[bevel(0.001, 2)]))
    rims = [rim_sweep(path, sgn, rim_profile(True)) for path, sgn in zip(rim_paths(L), (-1, 1))]
    parts.append(part("rims", merge(*rims), sharp=80))
    rivets = []
    for f, z in rivet_spots(L):
        p, n = X(f, z, A_BAND)
        rivets.append(place(dome(RIVET_A, RIVET_H, 12, "iron"), frame_basis(p, n, tangent_f(f, z))))
    parts.append(part("rivets", merge(*rivets)))
    parts.append(part("hinge", merge(*hinge_parts(L)), mods=[bevel(0.0005, 2)]))
    leather, extra = [], []
    for side in (1, -1):
        P, Nn, cum = strap_path(variants, side)
        Pr, Nr = resample(P, Nn, cum, max(12, int(cum[-1] / 0.005)))
        mesh, rv = strap(Pr, Nr, True)
        leather.append(mesh)
        extra += rv
    parts.append(part("straps", merge(*leather)))
    parts.append(part("strap_rivets", merge(*extra)))
    tie_data = ties(True, L)
    parts.append(part("knots", merge(*[m for cords, _, _ in tie_data for m in cords], mirror_loop(True)), sharp=None))
    obj = finish(join("cuirass_shell_high", parts), "iron", "cuirass", "spine_03", "high")
    tails = []
    for k, (_, tail, _) in enumerate(tie_data, 1):
        o = finish(part(f"cuirass_tie{k}_high", tail, sharp=None), "rope", "cuirass", f"cord_cuirass_{k}", "high")
        tails.append(o)
    return obj, tails


LOW_TOP = {}


def cuirass_low(L, variants):
    """One closed slab over a grid of 46 x 12 quads (rim rows and columns 5 mm in from every edge, tagged bronze), the
    straps, the knots and cords, and the mirror loop. The bands, plates, rivets and hinge come from the bake."""
    lm = LREF
    # columns evenly spaced along the top edge's own length (z change weighted x2.2: the carry armholes are deep), so the armhole curves get more
    fine = np.linspace(RIM_W / lm, 1 - RIM_W / lm, 2001)
    zt = ztop(fine)
    bw = np.where(np.abs((np.degrees(theta(fine[:-1])) + 180) % 360 - 180) >= BACK_NECK, BACK_W, 1.0)
    cum = np.concatenate([[0], np.cumsum(np.hypot(np.diff(fine) * lm * bw, Z_WEIGHT * np.diff(zt)))])
    # plus a column on every peak and dip of the top edge (the strap plateaus) and one down the hinge knuckles, unless
    # one is already within 6 mm; GRID_COLS inner columns in all (the budget)
    peaks = [fine[i] for i in range(1, len(fine) - 1) if (zt[i] - zt[i - 1]) * (zt[i + 1] - zt[i]) < 0] + [L["fh"]]
    for n in range(GRID_COLS, 30, -1):
        mid = np.interp(np.linspace(0, cum[-1], n), cum, fine)
        ext = [e for e in peaks if np.abs(mid - e).min() * lm > 0.006]
        if n + len(ext) <= GRID_COLS:
            break
    cols = np.concatenate([[0.0], np.sort(np.concatenate([mid, ext])), [1.0]])
    ztc = ztop(cols)
    th_c = np.abs((np.degrees(theta(cols)) + 180) % 360 - 180)
    LOW_TOP.update(armhole=int(((ztc < 1.36) & (th_c > 30) & (th_c < 150)).sum() // 2),
                   back_neck=int((th_c >= BACK_NECK).sum()))
    log("low columns", len(cols), "extra on the top edge's peaks/dips", len(ext), "; per armhole", LOW_TOP["armhole"],
        f"; back neck (between the back straps, |theta| >= {BACK_NECK:.0f} deg)", LOW_TOP["back_neck"])
    # rows: bottom edge, bottom rim line, GRID_ROWS - 4 rows between, top rim line, top edge
    Z = np.array([np.concatenate([[Z_BOT], np.linspace(Z_BOT + RIM_W, z1 - RIM_W, GRID_ROWS - 2), [z1]])
                  for z1 in ztop(cols)]).T
    F = np.broadcast_to(cols, Z.shape).copy()
    v, f, _ = grid_solid(X(F, Z, A_LOW)[0], X(F, Z, 0.0)[0], "iron")
    rows, ncol = Z.shape
    tags = []
    nq = (rows - 1) * (ncol - 1)
    for side in range(2):
        for i in range(rows - 1):
            for j in range(ncol - 1):
                tags.append("bronze" if i in (0, rows - 2) or j in (0, ncol - 2) else "iron")
    tags += ["bronze"] * (len(f) - 2 * nq)
    shell = (v, f, tags)
    inner_idx = np.arange(rows * ncol) + rows * ncol
    parts = [part("shell_low", shell, sharp=50)]
    for side in (1, -1):
        P, Nn, cum = strap_path(variants, side)
        Pr, Nr = resample(P, Nn, cum, 24)
        parts.append(part("strap_low", strap(Pr, Nr, False)[0], sharp=50))
    tie_data = ties(False, L)
    parts.append(part("knots_low", merge(*[m for cords, _, _ in tie_data for m in cords], mirror_loop(False)), sharp=None))
    obj = finish(join("cuirass_shell_low", parts), "iron", "cuirass", "spine_03", "low")
    mf = f_of_theta(0.0, MIRROR_Z)
    mp, mn = X(mf, MIRROR_Z, A_RAISED)
    obj["mirror_point"], obj["mirror_normal"] = [float(x) for x in mp], [float(x) for x in mn]
    tails = []
    for k, (_, tail, chain) in enumerate(tie_data, 1):
        o = finish(part(f"cuirass_tie{k}_low", tail, sharp=None), "rope", "cuirass", f"cord_cuirass_{k}", "low")
        o["chain"] = [[float(c) for c in p] for p in chain]
        o["chain_parent"] = "spine_03"
        tails.append(o)
    return obj, tails, (F, Z, inner_idx)


# ---------------------------------------------------------------- shoulder guards
def arm_axis(x):
    """Upper-arm bone line (left arm) at x: (y, z)."""
    h, t = LM["bones"]["upperarm_l"]["head"], LM["bones"]["upperarm_l"]["tail"]
    u = (x - h[0]) / (t[0] - h[0])
    return h[1] + u * (t[1] - h[1]), h[2] + u * (t[2] - h[2])


def gdir(phi):
    """Direction round the left upper arm: phi 0 straight up (his outside in the arms-down pose), + toward the front."""
    return np.stack([np.zeros_like(phi), -np.sin(phi), np.cos(phi)], -1)


PHI = np.radians(np.arange(-130, 131, 2.0))


def guard_profiles(arms_bvh, variants):
    """Inner radius at each lame's top edge per phi: arm skin + G_FIT over the lame's span (allowing for its flare),
    smoothed from above, and stepped so each lame's lower edge clears the next lame (roof tiles)."""
    bvh = arms_bvh
    lames = []
    for k in range(G_N):
        x0 = G_X0 + k * (G_H - G_OV)
        req = np.zeros(len(PHI))
        for x in np.arange(x0 - 0.003, x0 + G_H + 0.0031, 0.003):
            ay, az = arm_axis(x)
            o = Vector((x, ay, az))
            for i, d in enumerate(gdir(PHI)):
                hit = bvh.ray_cast(o, Vector(d), 0.3)[0]
                r = (hit - o).length if hit is not None else 0.05
                req[i] = max(req[i], r + G_FIT - G_FLARE * np.clip((x - x0) / G_H, 0, 1))
        a = req.copy()
        for _ in range(10):
            s = np.concatenate([[a[0]], a, [a[-1]]])
            a = np.maximum(req, (s[:-2] + 2 * s[1:-1] + s[2:]) / 4)
        lames.append([x0, a])
    step = G_T + 0.0005 - 0.5 * G_FLARE
    for k in range(G_N - 2, -1, -1):
        lames[k][1] = np.maximum(lames[k][1], lames[k + 1][1] + step)
    return lames


def lame_points(x0, prof, xs, phis, a):
    """(rows, cols, 3) points of a lame at heights xs (rows) and angles phis[row] (cols), a off its inner face."""
    out = []
    for x, ph in zip(xs, phis):
        ay, az = arm_axis(x)
        r = np.interp(ph, PHI, prof) + G_FLARE * (x - x0) / G_H + a
        out.append(np.array([x, ay, az]) + r[:, None] * gdir(ph))
    return np.array(out)


def torso_signed(q):
    """Carry pose: distance from q to the torso skin, negative when q is inside the (whole, closed) posed body."""
    q = Vector(q)
    loc, n, _, d = CARRY_BODY.find_nearest(q, 0.3)
    if loc is not None and (q - loc).dot(n) < 0:
        return -d
    loc, _, _, d = CARRY_TORSO.find_nearest(q, 0.3)
    return 9.0 if loc is None else d


def carry_limits(lames, side, cui_bvh):
    """Per lame, the arc (phi_lo, phi_hi) that stays G_CARRY_SKIN off the posed torso skin (signed: inside counts
    negative) and G_CARRY_CUI off the cuirass in the carry pose, around phi 0. side +1 left, -1 right (built in left
    space and mirrored, so the right arm's pose is tested on the mirrored points)."""
    M = np.array(CARRY_M["l" if side > 0 else "r"])
    out = []
    ph = np.radians(np.arange(-G_PHI_DEG, G_PHI_DEG + 0.01, 1.0))
    for x0, prof in lames:
        xs = np.linspace(x0, x0 + G_H, 6)
        P = np.concatenate([lame_points(x0, prof, xs, [ph] * len(xs), a) for a in (0.0, G_T)], 0)  # (rows, phi, 3)
        P = P.copy()
        P[..., 0] *= side
        Q = P.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        ok = np.ones(len(Q), bool)
        for i, q in enumerate(Q):
            if torso_signed(q) < G_CARRY_SKIN:
                ok[i] = False
            loc, _, _, d = cui_bvh.find_nearest(Vector(q), 0.05)
            if loc is not None and d < G_CARRY_CUI:
                ok[i] = False
        ok = ok.reshape(P.shape[:2]).all(0)
        runs, start = [], None  # the longest allowed run of phi
        for i, v in enumerate(np.append(ok, False)):
            if v and start is None:
                start = i
            elif not v and start is not None:
                runs.append((i - start, start, i - 1))
                start = None
        print("CUIRASS carry arc", "l" if side > 0 else "r", f"x0 {x0:.3f}", "allowed phi runs (deg)",
              [(int(np.degrees(ph[a])), int(np.degrees(ph[b]))) for _, a, b in runs])
        _, a, b = max(runs) if runs else (0, len(ph) // 2, len(ph) // 2)
        out.append((float(ph[a]), float(ph[b])))
    return out


def guard(lames, high, side, limits):
    parts = []
    for k, (x0, prof) in enumerate(lames):
        p_lo, p_hi = limits[k]
        x1 = x0 + G_H
        rmean = float(prof.mean())
        if high:
            u = 0.5 - 0.5 * np.cos(np.linspace(0, math.pi, 15))
            xs = x0 + u * G_H
            dx = np.minimum(xs - x0, x1 - xs)
            cut = np.where(dx < G_RC, (G_RC - np.sqrt(np.maximum(G_RC ** 2 - (G_RC - dx) ** 2, 0))) / rmean, 0)
            phis = [np.linspace(p_lo + c, p_hi - c, 97) for c in cut]
            pin = lame_points(x0, prof, xs, phis, 0.0)
            pout = lame_points(x0, prof, xs, phis, G_T)
            # hammer dents on the outer face
            dd = np.zeros(pout.shape[:2])
            rng = np.random.default_rng(100 + k)
            for _ in range(10):
                cx, cp, dep, rad = rng.uniform(x0, x1), rng.uniform(p_lo, p_hi), rng.uniform(1.2e-4, 3e-4), rng.uniform(0.005, 0.01)
                dd += dep * np.exp(-(((xs[:, None] - cx) ** 2 + ((np.array(phis) - cp) * rmean) ** 2) / rad ** 2))
            pout = pout - dd[..., None] * (pout - pin) / G_T
        else:
            xs = np.array([x0, x1])
            c = 0.4 * G_RC / rmean
            phis = [np.linspace(p_lo + c, p_hi - c, max(9, int(round((p_hi - p_lo) / (2 * G_PHI) * 16)) + 1))] * 2
            pin = lame_points(x0, prof, xs, phis, 0.0)
            pout = lame_points(x0, prof, xs, phis, G_T)
        mesh = grid_solid(pout, pin, "iron")
        parts.append(part("lame", mesh, mods=[bevel(0.001, 2)] if high else (), sharp=50))
    # leather lacing front and back: on each lame from the hole above to the hole in its overlap with the next one
    laces = []
    for sgn in (-1, 1):
        ph = (max(l[0] for l in limits) + 0.16) if sgn < 0 else (min(l[1] for l in limits) - 0.16)

        def at(k, x, lift):
            x0, prof = lames[k]
            ay, az = arm_axis(x)
            r = float(np.interp(ph, PHI, prof)) + G_FLARE * (x - x0) / G_H + G_T + lift
            return Vector((x, ay, az)) + Vector(gdir(np.array(ph)).tolist()) * r

        cs = [lames[k][0] + G_H - G_OV / 2 for k in range(G_N - 1)]
        if high:
            segs = []
            for k in range(G_N):
                xa = lames[0][0] + 0.006 if k == 0 else cs[k - 1] + 0.0025
                xb = cs[k] - 0.0025 if k < G_N - 1 else lames[k][0] + G_H - 0.006
                pts = []
                if k > 0:  # emerges on the lame above, steps over its edge
                    xe = lames[k - 1][0] + G_H
                    pts += [at(k - 1, xa, -0.0008), at(k - 1, xa + 0.0015, LACE_T / 2), at(k - 1, xe - 0.0006, LACE_T / 2),
                            at(k, xe + 0.0025, LACE_T / 2)]
                else:
                    pts += [at(k, xa, -0.0008), at(k, xa + 0.0015, LACE_T / 2)]
                pts += [at(k, xb - 0.0015, LACE_T / 2), at(k, xb, -0.0008)]
                segs.append(catmull(pts, 0.001))
            paths = segs
        else:
            pts = [at(0, lames[0][0] + 0.006, LACE_T / 2)]
            for k in range(1, G_N):
                xe = lames[k - 1][0] + G_H
                pts += [at(k - 1, xe - 0.0008, LACE_T / 2), at(k, xe + 0.002, LACE_T / 2)]
            pts.append(at(G_N - 1, lames[-1][0] + G_H - 0.006, LACE_T / 2))
            paths = [pts]
        for path in paths:
            P = [Vector(p) for p in path]
            frames = []
            for i in range(len(P)):
                t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
                ay, az = arm_axis(P[i].x)
                n = Vector((0, P[i].y - ay, P[i].z - az)).normalized()
                n = (n - n.dot(t) * t).normalized()
                frames.append((n, t.cross(n).normalized()))
            w, th = LACE_W / 2, LACE_T / 2
            prof = fillet([(-th, -w, 0.0005), (th, -w, 0.0005), (th, w, 0.0005), (-th, w, 0.0005)], segs=2, closed=True) \
                if high else [(-th, -w), (th, -w), (th, w), (-th, w)]
            laces.append(sweep(P, prof, "leather", frame=lambda i, fr=frames: fr[i]))
    parts.append(part("laces", merge(*laces), sharp=50))
    name = f"cuirass_shoulder_{'l' if side > 0 else 'r'}_{'high' if high else 'low'}"
    obj = join(name, parts)
    if side < 0:  # mirror the left guard onto the right arm
        me = obj.data
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        co[:, 0] *= -1
        me.vertices.foreach_set("co", co.ravel())
        me.flip_normals()
        me.update()
    return finish(obj, "iron", "cuirass", "upperarm_l" if side > 0 else "upperarm_r", "high" if high else "low")


# ---------------------------------------------------------------- checks
def verts(obj):
    co = np.empty(len(obj.data.vertices) * 3)
    obj.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3) @ np.array(obj.matrix_world)[:3, :3].T + np.array(obj.matrix_world)[:3, 3]


def mesh_bvh(objs):
    vs, fs, o = [], [], 0
    for ob in objs:
        v = verts(ob)
        vs += v.tolist()
        fs += [[i + o for i in p.vertices] for p in ob.data.polygons]
        o += len(v)
    return BVHTree.FromPolygons(vs, fs)


def where(p):
    th = math.degrees(math.atan2(p[0], -(p[1] - CY)))
    return f"at ({p[0]:+.3f}, {p[1]:+.3f}, {p[2]:.3f}) theta {th:+.0f} deg"


def deviation(a_objs, b_objs):
    """Largest and 99th-percentile distance from the vertices of a_objs to the surface of b_objs."""
    bvh = mesh_bvh(b_objs)
    P = np.concatenate([verts(ob) for ob in a_objs])
    d = np.array([bvh.find_nearest(Vector(p))[3] for p in P])
    print("CUIRASS deviation", a_objs[0].name, "->", b_objs[0].name, f"{d.max() * 1000:.1f} mm", where(P[int(np.argmax(d))]))
    return float(d.max()), float(np.percentile(d, 99))


# ---------------------------------------------------------------- build
geo.reset_scene()
body_objs = load_body()
variants, torso_bvh, arms_bvh = body_data(body_objs["guardian_body"])
log("body loaded", len(body_objs), "objects")
fit_d = fit_chart(variants["Basis"][1])
SKIN_FIT = variants["Basis"][1]
convex_chart()
build_ftable()
th_s = np.radians(np.arange(0, 181, 0.5))
xs_front = surf(th_s, 1.40, 0.0)[0][:, 0]
th_front = float(np.interp(STRAP_X, xs_front[th_s <= math.radians(90)], th_s[th_s <= math.radians(90)]))
back = th_s >= math.radians(90)
th_back = float(np.interp(-STRAP_X, -xs_front[back], th_s[back]))
BACK_NECK = math.degrees(th_back)  # the back neck curve runs between the back straps
ARM_CARRY = posed_upper_arms()
make_top(th_front, th_back, variants["Basis"][1], ARM_CARRY)
L = layout()
log("chart fitted; teeth", L["n"], "hinge f", round(L["fh"], 4), "strap theta", round(math.degrees(th_front), 1),
    round(math.degrees(th_back), 1))

high, tails_high = cuirass_high(L, variants)
log("cuirass high built")
low, tails_low, low_grid = cuirass_low(L, variants)
log("cuirass low built")
lames = guard_profiles(arms_bvh, variants)
CUI_BVH = mesh_bvh([high, low] + tails_high + tails_low)
LIMITS = {s: carry_limits(lames, s, CUI_BVH) for s in (1, -1)}
log("shoulder guard arcs in the carry pose (deg, per lame):",
    {("l" if s > 0 else "r"): [(round(math.degrees(a)), round(math.degrees(b))) for a, b in v] for s, v in LIMITS.items()})
guards = {(s, h): guard(lames, h, s, LIMITS[s]) for s in (1, -1) for h in (True, False)}
log("shoulder guards built")

# ---------------------------------------------------------------- self-checks
CUI_HIGH, CUI_LOW = [high] + tails_high, [low] + tails_low
G_HIGH, G_LOW = [guards[(1, True)], guards[(-1, True)]], [guards[(1, False)], guards[(-1, False)]]
for o in CUI_HIGH + CUI_LOW + G_HIGH + G_LOW:
    s = stats(o)
    print("CUIRASS", o.name, "tris", s["tris"], "islands", s["islands"], "loose", s["loose"], "nonmanifold",
          s["nonmanifold"], "inward", s["inward"])
    check(f"{o.name} normals outward", s["inward"] == 0, f"{s['inward']} of {s['islands']} islands inward")
    if o["level"] == "low":
        check(f"{o.name} closed (no loose or non-manifold geometry)", s["loose"] == 0 and s["nonmanifold"] == 0,
              f"loose {s['loose']}, non-manifold {s['nonmanifold']}")

tri_c = sum(geo.triangles(o) for o in CUI_LOW)
tri_g = sum(geo.triangles(o) for o in G_LOW)
# Review round 2: the kit's 4k (cuirass + ties) and 2k (guards) are pooled, 6k for the three; the trimmed guards leave
# room for the denser armhole and back-neck sampling of the low shell.
check("cuirass + ties + shoulder guards low budget (kit 4k + 2k, pooled)", tri_c + tri_g <= 6000,
      f"cuirass + ties {tri_c} + guards {tri_g} = {tri_c + tri_g} <= 6000")
print("CUIRASS high tris: cuirass", sum(geo.triangles(o) for o in CUI_HIGH), "guards", sum(geo.triangles(o) for o in G_HIGH))

# Shell inner face: the high's inner-face grid (4 mm) and the low's inner-face vertices, against faces A, B, C.
fz = [g for p0, p1 in L["panels"] for g in col_grid(p0, p1, lambda fs: np.full(fs.shape, Z_BOT), ztop, 0.004)]
P_in = np.concatenate([X(F, Z, 0.0)[0].reshape(-1, 3) for F, Z in fz])
Zin = P_in[:, 2]
Fl, Zl, inner_idx = low_grid
P_low = verts(low)[:len(inner_idx) * 2][len(inner_idx):]
for label, P in (("high inner face", P_in), ("low inner face", P_low)):
    dmin, at_, var = skin_dist(variants, P)
    dmax = skin_dist_max(variants, P)
    z = P[:, 2]
    body_zone = z >= Z_FLARE
    i = int(np.argmin(dmin))
    check(f"cuirass {label} >= 25 mm off the skin", dmin.min() >= SHELL_MIN,
          f"min {dmin.min() * 1000:.1f} mm {where(P[i])} (face {var[i]})")
    j = int(np.argmax(np.where(body_zone, dmax, -1)))
    p90 = float(np.percentile(dmax[body_zone], 90))
    check(f"cuirass {label} <= 35 mm off the skin above the flare (z >= {Z_FLARE}) except over the hollows the convex "
          f"shell bridges (90% <= 35 mm, max <= 50 mm)", p90 <= SHELL_MAX and dmax[body_zone].max() <= 0.050,
          f"90% {p90 * 1000:.1f} mm, max {dmax[body_zone].max() * 1000:.1f} mm {where(P[j])}; mean "
          f"{dmax[body_zone].mean() * 1000:.1f} mm; {(dmax[body_zone] > SHELL_MAX).mean() * 100:.0f}% over 35 mm")
    flare = ~body_zone
    check(f"cuirass {label} flare zone (z {Z_BOT}-{Z_FLARE}) <= 45 mm", dmax[flare].max() <= RIM_MAX,
          f"{dmin[flare].min() * 1000:.1f}-{dmax[flare].max() * 1000:.1f} mm")
    rim = z <= Z_BOT + 0.0005
    check(f"cuirass {label} bottom rim (z {Z_BOT}) 35-45 mm off the skin", dmin[rim].min() >= RIM_MIN and dmax[rim].max() <= RIM_MAX,
          f"{dmin[rim].min() * 1000:.1f}-{dmax[rim].max() * 1000:.1f} mm over {rim.sum()} points")
    sk = z <= SKIRT_TOP
    check(f"cuirass {label} clears the skirt top by 6 mm (z {Z_BOT}-{SKIRT_TOP}: >= {(SKIRT_OUT + ARMOUR_GAP) * 1000:.0f} mm)",
          dmin[sk].min() >= SKIRT_OUT + ARMOUR_GAP, f"min {dmin[sk].min() * 1000:.1f} mm")

for label, objs in (("high", CUI_HIGH), ("low", CUI_LOW)):
    P = np.concatenate([verts(o) for o in objs])
    d, _, var = skin_dist(variants, P)
    i = int(np.argmin(d))
    check(f"cuirass {label}: every vertex (rims, straps, cords) >= 25 mm off the skin", d.min() >= SHELL_MIN,
          f"min {d.min() * 1000:.1f} mm {where(P[i])} (face {var[i]})")
    rad = np.hypot(P[:, 0], P[:, 1])
    check(f"cuirass {label} within {HURTBOX} m of the vertical axis", rad.max() <= HURTBOX, f"max {rad.max():.4f} m {where(P[int(np.argmax(rad))])}")
    check(f"cuirass {label} straps and back plate below the neck base (z {NECK_BASE:.3f})", P[:, 2].max() < NECK_BASE,
          f"top z {P[:, 2].max():.4f} {where(P[int(np.argmax(P[:, 2]))])}")
    dj = np.linalg.norm(np.concatenate([verts(o) for o in objs]) - np.array(SHOULDER_JOINT), axis=1)
    check(f"cuirass {label} armholes leave the shoulder joint free (>= 70 mm from the joint)", dj.min() >= 0.07,
          f"nearest {dj.min() * 1000:.0f} mm")

for label, objs in (("high", CUI_HIGH), ("low", CUI_LOW)):
    cb = mesh_bvh(objs)
    hits = [cb.find_nearest(Vector(q)) for q in ARM_CARRY]
    da = np.array([h[3] for h in hits])
    for k in np.argsort(da)[:5]:
        print("CUIRASS carry nearest", f"{da[k] * 1000:.1f} mm arm", where(ARM_CARRY[k]), "cuirass", where(hits[k][0]))
    low_arm = ARM_CARRY[:, 2] < 1.36  # the arm proper; above it the deltoid's skinned top runs up under the straps
    check(f"carry pose: upper-arm skin >= 25 mm from the cuirass {label} below z 1.36 (sleeve and a gap), >= 12 mm "
          f"from the straps over the shoulder (the kinu's shoulder between)",
          da[low_arm].min() >= 0.025 and da.min() >= 0.012,
          f"below 1.36: min {da[low_arm].min() * 1000:.1f} mm at {where(ARM_CARRY[low_arm][int(np.argmin(da[low_arm]))])};"
          f" over the shoulder: min {da.min() * 1000:.1f} mm at {where(ARM_CARRY[int(np.argmin(da))])}")

check("cuirass low top edge: >= 24 columns per armhole and >= 20 across the back neck",
      LOW_TOP["armhole"] >= 24 and LOW_TOP["back_neck"] >= 20,
      f"per armhole {LOW_TOP['armhole']}, back neck (|theta| >= {BACK_NECK:.0f} deg) {LOW_TOP['back_neck']}")

# carry pose: the guards (rigid on the upper arms) against the posed torso skin and the cuirass
for label, objs in (("high", G_HIGH), ("low", G_LOW)):
    worst_s, worst_c = (9.0, None), (9.0, None)
    for o in objs:
        M = np.array(CARRY_M["l" if o.name.startswith("cuirass_shoulder_l") else "r"])
        Q = verts(o) @ M[:3, :3].T + M[:3, 3]
        for q in Q:
            worst_s = min(worst_s, (torso_signed(q), q), key=lambda t: t[0])
            loc, _, _, d = CUI_BVH.find_nearest(Vector(q), 0.2)
            if loc is not None:
                worst_c = min(worst_c, (d, q), key=lambda t: t[0])
    check(f"carry pose: shoulder guards {label} >= 14 mm off the torso skin (kinu <= 8 mm + 6)", worst_s[0] >= 0.014,
          f"min {worst_s[0] * 1000:.1f} mm" + (f" {where(worst_s[1])}" if worst_s[1] is not None else ""))
    check(f"carry pose: shoulder guards {label} >= 6 mm off the cuirass", worst_c[0] >= 0.006,
          f"min {worst_c[0] * 1000:.1f} mm" + (f" {where(worst_c[1])}" if worst_c[1] is not None else ""))
gtop = max(verts(o)[:, 2].max() for o in G_LOW)
print(f"CUIRASS report: shoulder guard top z {gtop:.4f} at rest (over the shoulder cap; the contract's 20 mm under the "
      f"armhole rim is not met, see the docstring); armhole rim top z "
      f"{TOP_CURVE[1][(TOP_CURVE[0] >= 40) & (TOP_CURVE[0] <= 140)].max():.3f}")

hv = verts(high)
zb = hv[:, 2].min()
check("cuirass bottom rim at z 1.03", Z_BOT - 0.0025 <= zb <= Z_BOT - RIM_T,
      f"lowest z {zb:.4f} {where(hv[int(np.argmin(hv[:, 2]))])} (the U-rim wraps {RIM_T * 1000:.0f} mm past the edge; the flare tilts it)")
front_top = float(ztop(np.array(f_of_theta(0.0, 1.37))))
check("neck rim below the garment collar (front centre z <= 1.385)", front_top <= 1.385,
      f"front centre {front_top:.3f}; back centre {float(top_of_theta(math.pi)):.3f}; armhole low {TOP_CURVE[1].min():.3f} at {TOP_CURVE[0][np.argmin(TOP_CURVE[1])]:.0f} deg; under the straps "
      f"{float(top_of_theta(th_front - 0.13)):.3f}-{float(top_of_theta(th_front + 0.13)):.3f} front, "
      f"{float(top_of_theta(th_back - 0.13)):.3f}-{float(top_of_theta(th_back + 0.13)):.3f} back")
check("vertical opening on his right front (-X)", math.sin(OPEN_TH) < 0 and abs(math.degrees(OPEN_TH)) < 60,
      f"theta {math.degrees(OPEN_TH):.0f} deg, {OPEN_GAP * 1000:.0f} mm gap, {len(TIES)} ties at z {TIES}")
check("hinge line on his left side", 70 < math.degrees(float(theta(L["fh"], 1.15))) < 110,
      f"theta {math.degrees(float(theta(L['fh'], 1.15))):.0f} deg")
lt = [float(length(np.array(z))) / L["n"] for z in (1.09, 1.19, 1.28)]
check("rivets about 30 mm apart along the bands", all(0.024 <= t / 2 <= 0.036 for t in lt),
      f"{L['n']} teeth per row: {', '.join(f'{t / 2 * 1000:.0f}' for t in lt)} mm at z 1.09 / 1.19 / 1.28")

# chest mirror spot: no rivet in the disc, nothing in front of the knob's back plane under the disc
mp, mn = Vector(low["mirror_point"]), Vector(low["mirror_normal"])
rel = hv - np.array(mp)
lat = np.linalg.norm(rel - np.outer(rel @ np.array((0, -1, 0)), (0, -1, 0)), axis=1)
ahead = rel @ np.array((0, -1, 0))
under = lat < 0.056
iu = np.flatnonzero(under)[int(np.argmax(ahead[under]))]
check("chest mirror spot clear (disc back sits 6.8 mm in front of the knob)", ahead[under].max() < 0.0068,
      f"highest point under the disc {ahead[under].max() * 1000:.1f} mm in front of the knob back {where(hv[iu])}; "
      f"mirror point {tuple(round(x, 4) for x in mp)}")

# rigging data
check("cuirass low on spine_03", low["bone"] == "spine_03")
for o in tails_low:
    ch = o.get("chain")
    ok = ch is not None and len(ch) == 4 and ch[0][2] - ch[-1][2] > 0.05
    check(f"{o.name} chain (knot -> tip, 3 segments)", ok,
          f"{len(ch) if ch else 0} points, drop {(ch[0][2] - ch[-1][2]) * 1000:.0f} mm" if ch else "missing")
for (s, h), o in guards.items():
    want = "upperarm_l" if s > 0 else "upperarm_r"
    if not h:
        check(f"{o.name} rigid on {want}", o["bone"] == want)

# shoulder guards
for label, objs in (("high", G_HIGH), ("low", G_LOW)):
    P = np.concatenate([verts(o) for o in objs])
    d, _, var = skin_dist(variants, P)
    i = int(np.argmin(d))
    check(f"shoulder guards {label} >= {GUARD_MIN * 1000:.0f} mm off the skin (sleeve 15 + 6)", d.min() >= GUARD_MIN,
          f"min {d.min() * 1000:.1f} mm at ({P[i][0]:+.3f}, {P[i][1]:+.3f}, {P[i][2]:.3f}) (face {var[i]})")
    cb = mesh_bvh(CUI_HIGH + CUI_LOW)
    near_c = [cb.find_nearest(Vector(p)) for p in P]
    dc = np.array([n[3] for n in near_c])
    ic = int(np.argmin(dc))
    check(f"shoulder guards {label} >= {GUARD_CUIRASS * 1000:.0f} mm from the cuirass (armhole rim, straps)",
          dc.min() >= GUARD_CUIRASS, f"min {dc.min() * 1000:.1f} mm between guard ({P[ic][0]:+.3f}, {P[ic][1]:+.3f}, "
          f"{P[ic][2]:.3f}) and cuirass {where(near_c[ic][0])}")
    x = np.abs(P[:, 0])
    check(f"shoulder guards {label} from below the shoulder point to about mid upper arm",
          x.min() >= LM["points"]["shoulder_L"][0] and x.max() <= 0.37,
          f"|x| {x.min():.3f}-{x.max():.3f} (shoulder point {LM['points']['shoulder_L'][0]:.3f}, elbow 0.444)")
    ang = np.degrees(np.arctan2(-(P[:, 1] - arm_axis(0.25)[0]), P[:, 2] - arm_axis(0.25)[1]))
    check(f"shoulder guards {label} cover the top, open underneath", np.abs(ang).max() < 130,
          f"angle round the arm {ang.min():.0f}..{ang.max():.0f} deg (0 = top)")
check("shoulder guards 5 lames 35-40 mm tall overlapping 8-12 mm", G_N == 5 and 0.035 <= G_H <= 0.040 and 0.008 <= G_OV <= 0.012,
      f"{G_N} x {G_H * 1000:.0f} mm, overlap {G_OV * 1000:.0f} mm; inner radii at the top edges "
      f"{', '.join(f'{lm[1].max() * 1000:.0f}' for lm in lames)} mm")

# high vs low silhouette
for label, hi, lo in (("cuirass", [high], [low]), ("ties", tails_high, tails_low), ("left guard", [G_HIGH[0]], [G_LOW[0]]),
                      ("right guard", [G_HIGH[1]], [G_LOW[1]])):
    a, ap = deviation(hi, lo)
    b, bp = deviation(lo, hi)
    check(f"{label} high vs low silhouette (<= 8 mm, 99% <= 4 mm)", max(a, b) <= 0.008 and max(ap, bp) <= 0.004,
          f"high->low max {a * 1000:.1f} / 99% {ap * 1000:.1f} mm, low->high max {b * 1000:.1f} / 99% {bp * 1000:.1f} mm")

# ---------------------------------------------------------------- save (without the body)
for o in body_objs.values():
    bpy.data.objects.remove(o, do_unlink=True)
bpy.data.orphans_purge(do_recursive=True)
path = geo.save_piece("cuirass")
log("saved", path)

# ---------------------------------------------------------------- previews
os.makedirs(preview.PREVIEWS, exist_ok=True)
body_objs = load_body()
with bpy.data.libraries.load(PROPS_BLEND, link=False) as (src, dst):
    dst.objects = ["props_mirror_high"]
mirror = dst.objects[0]
bpy.context.scene.collection.objects.link(mirror)
mirror.data = mirror.data.copy()
mirror.data.transform(Matrix.Translation(mp))
BODY = list(body_objs.values())
KIT_HIGH = CUI_HIGH + G_HIGH
KIT_LOW = CUI_LOW + G_LOW
yaws = (0, 35, 90, 180)
written = [sheet("cuirass_turnaround", [
    turn_tiles(BODY + KIT_HIGH + [mirror], 0.0, yaws, 2.0, 0.92, 1.70),
    turn_tiles(BODY + KIT_HIGH + [mirror], 0.0, yaws, 0.85, 1.22, 1.44),
    turn_tiles(BODY + KIT_LOW + [mirror], 0.0, yaws, 0.85, 1.22, 1.44)])]
chest = (0, -0.02, 1.22)
written.append(sheet("cuirass_close_high", [close_tiles(BODY + KIT_HIGH, chest, (0, 35, 90), lens=50),
                                            close_tiles(BODY + KIT_HIGH, chest, (145, 180, 270), lens=50)]))
written.append(sheet("cuirass_close_low", [close_tiles(BODY + KIT_LOW, chest, (0, 35, 90), lens=50),
                                           close_tiles(BODY + KIT_LOW, chest, (145, 180, 270), lens=50)]))
op, _ = surf(OPEN_TH, 1.19, 0.0)
gp = (0.29, -0.01, 1.41)
sp = (STRAP_X, 0.0, 1.43)
written.append(sheet("cuirass_detail", [
    close_tiles(BODY + KIT_HIGH, op, (-30,), lens=130) + close_tiles(BODY + KIT_HIGH, X(L["fh"], 1.14)[0], (95,), lens=130) +
    close_tiles(BODY + KIT_HIGH, gp, (20,), lens=110) + close_tiles(BODY + KIT_HIGH, sp, (60,), lens=110),
    close_tiles(BODY + KIT_LOW, op, (-30,), lens=130) + close_tiles(BODY + KIT_LOW, X(L["fh"], 1.14)[0], (95,), lens=130) +
    close_tiles(BODY + KIT_LOW, gp, (20,), lens=110) + close_tiles(BODY + KIT_LOW, sp, (60,), lens=110)]))
if "--cycles" in ARGS:
    written.append(sheet("cuirass_cycles", [
        close_tiles(BODY + KIT_HIGH + [mirror], chest, (0, 35), dist=1.5, lens=50, size=800, cycles=True),
        close_tiles(BODY + KIT_HIGH + [mirror], (0, 0, 1.0), (0, 35), dist=4.0, lens=50, size=800, cycles=True),
        close_tiles(BODY + KIT_LOW + [mirror], chest, (0, 35), dist=1.5, lens=50, size=800, cycles=True)]))
log("previews", written)
log("done;", "all checks passed" if not check.fails else f"FAILED: {check.fails}")
if check.fails:
    sys.exit(1)
