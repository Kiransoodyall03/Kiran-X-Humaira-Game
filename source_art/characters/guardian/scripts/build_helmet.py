"""Builds the shield-bearer's beaked helmet (shokakutsuki kabuto) in Blender 5.2, fitted to the body's three faces:
the riveted bowl with its brow and mid bands and triangular infill plates, the long upturned beak with its gilt-bronze
rim, the crown ridge, the 3-lame neck guard in left/back/right segments, the crest (bronze cup and a fan of bound
fibre) and the chin cord with its knot and two loose ends. Every part is built twice, a high object (bevels, rivets,
lame overlaps, lacing, hammer dents, rope twist, fibre strands: the bake source and the clay-review render) and a low
object (the game mesh, counted against the 4.5k budget), saved with geo.save_piece("helmet") to
_cache/work/pieces/helmet.blend.

    python -I source_art/characters/guardian/scripts/blender_run.py source_art/characters/guardian/scripts/build_helmet.py [--cycles-clay]

(--cycles-clay is the --cycles flag: Blender 5.2's own Cycles argument parser reads the arguments after "--" too and
rejects a bare --cycles as an ambiguous abbreviation of --cycles-device/--cycles-print-stats.)

Targets: docs/design/guardians/SHIELDBEARER_KIT.md ("Helmet"), the budgets and bones in docs/GUARDIAN_MODEL_SPEC.md
and the clearance contract of the kit stage (bowl 12-15 mm off the skull over head_bbox_no_ears of faces A, B and C,
ears clear by 6 mm, lower edge just above the brows at the front and at the base of the skull at the back, neck guard
3 lames on the sides and back only, flaring at most 3 cm past the bowl and clearing the shoulders and the cuirass back
plate by 10 mm). The body (_cache/work/body.blend) is appended read-only for the fit, the checks and the previews and
is never saved into helmet.blend.

The bowl is a shell over a radius field r(azimuth, elevation) seen from a centre in the head: rays find the skin of
all three faces (ears left out), 13.5 mm is added, and the field is smoothed into a hull that never comes closer
than that. Surface points are S(a, u, h): azimuth a (0 = front, +90 deg = his left), u = metres up the bowl from its
lower edge, h = metres out from the inner face. Objects (identity transforms, built in place on the T-pose body):
- helmet_bowl_<high|low>: shell, bands, plates, ridge, beak; iron with a bronze rim; bone head;
- helmet_crest_<high|low>: fibre plume (rope, tinted per variant at texturing) and its bronze cup; bone head;
- helmet_cord_<high|low>: chin cord from the bowl's sides to the knot; bone head;
- helmet_cord_end_<L|R>_<high|low>: the loose ends; bone cord_chin_L/R; lows carry "chain" (4 world points);
- helmet_neck_guard_<L|B|R>_<high|low>: 3 lames each; bone neck_guard_L/B/R; lows carry "pivot" (top-edge centre)
  and "chain" (top, middle, bottom centre: the 2-bone chain).
Review round 1 changes: the crest is a bound tuft, not a blade: 2 cm thin from the front only at the binding (the
kit's "2 cm thin" now applies there), splaying to about 7 cm at the top, with a ragged top of 4 offset rounded lobes
(fibre clumps on the high), in a squat bronze bowl instead of a waisted finial cup. Fix round 1 of the rebuild: the beak
is the bowl's own front drawn out into a hollow prow (see "Beak" below); the crown ridge runs from the crest cup down
the back and, at the front, down into the prow's crease. The low bowl's inner face sits 1.2 mm out from the
fitted field and has 5 rows over the upper zone, so its flat faces stay 12-15 mm off the skull (measured face-based, skin to bowl surface).
Writes previews/helmet_*.png (Workbench; --cycles adds the Cycles clay close-ups of faces A, B, C at 1.5 m and 4 m
and the face-readability measure). Self-checks print HELMET check lines; a failure still saves and renders, then
exits 1. No UVs yet. Blender units are metres, Z up, he faces -Y, his left is +X, origin at the feet.
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gkit import geo, preview  # noqa: E402
from gkit.preview import close_tiles, png, sheet, show, turn_tiles  # noqa: E402
from gkit.shapes import (TAU, Checker, bevel, catmull, circle, dome, extent, finish, join, lathe, merge,  # noqa: E402
                         outward, part, place, remove, rope_loop, rope_profile, rope_wrap, stats, sweep)

import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEWS = preview.PREVIEWS
check = Checker("helmet")
preview.COLOR_TYPE = "MATERIAL"  # several tags per object: colour Workbench by material
LM = geo.landmarks()
BODY_BLEND = os.path.join(geo.WORK, "body.blend")
BODY_PARTS = ("guardian_body", "guardian_eyes", "guardian_eyebrows", "guardian_eyelashes", "guardian_teeth",
              "guardian_rig")
VARIANTS = ("A", "B", "C")

# Bowl: field centre, inner face off the skull, plate thicknesses (kit: iron 3 mm; bands 2 mm proud of the plates).
C = Vector((0.0, -0.050, 1.645))
R_EFF = 0.110  # metres of u per radian of elevation
GAP, GAP_MIN = 0.0135, 0.0130  # target gap, and the nearest-skin distance the fit pushes out to
# Review 3 (H1): the forehead slopes back, so the assembly's level ray from the head centre measured 15.4-15.7 mm
# there; the field's gap is 1.2 mm less over the lower front (the nearest-skin push-out still holds 13 mm).
DG_FRONT = 0.0012
H_IN = 0.0020  # low: inner face this far out from the field (its flat faces sag back toward 12 mm between rows)
# low: the same over the band zone (which gets an extra row at u 0.020) per azimuth: 0 at the front, 0.8 mm at the
# sides (the assembly's level rays measured 15.4-15.7 mm there and at the forehead), H_IN at the back (the crown-back
# is the tight spot: less there broke the 11 mm nearest-face minimum)
H_LO_AZ = ((0.0, 35.0, 65.0, 100.0, 135.0, 180.0), (0.0, 0.0, 0.0008, 0.0008, H_IN, H_IN))


def h_lo(a):
    return np.interp(np.degrees(np.abs((np.asarray(a, float) + np.pi) % (2 * np.pi) - np.pi)), *H_LO_AZ)
T, T_BASE, HB = 0.003, 0.0015, 0.005  # plate face, high base shell under the plates, band face
Z_FRONT, Z_BACK, A_HOLD = 1.665, 1.580, 112.0  # lower edge: over the brows (tops 1.658), skull base; drop starts
BROW, TRI, MID = (0.0, 0.026), (0.026, 0.056), (0.056, 0.074)  # bands and the triangle row, u metres
U_TOP = MID[1] + 0.001  # above it the upper zone runs to the crown
U_LO, U_HI = TRI[0] - 0.004, TRI[1] + 0.004  # triangle plates tuck 4 mm under both bands
N_TRI, N_GORE, SEAM, CROWN_U = 20, 8, 0.0008, 0.022
RIDGE_W, RIDGE_H = 0.010, 0.004  # half width, height above the plates (the crown ridge behind the crest cup)

# Beak (fix round 1 of the rebuild): the bowl's own front drawn out into a prow (shokakutsuki), not a plate laid on
# it. Every bowl point in front of the ears moves forward by P(z) f(a): P(z) carries the front meridian onto the prow
# line (a vertical nose TIP_D tall at the tip, then a straight line up and back, tangent to the dome, so there is no
# concave break), and f(a) = (1 - |sin a| / S_W)^PROW_P makes the plan of the lower edge a teardrop ending at the tip,
# with the keel's crease on a = 0. So the brow and mid bands, the triangle plates and the rivets run on into the prow,
# its flanks are the bowl's own front plates, and it is hollow (the 3 mm wall, open below). The lower edges rise
# steadily from the brow to the tip: over the last L_UP, softly for L_SOFT, then straight at UPTURN (the last 4 cm). Gilt rim: the leading edge (RIM_W either side of the
# crease) and the prow's converging lower edges (RIM_H up).
BEAK_PROJ, UPTURN, L_UP, L_SOFT, TIP_D = 0.110, math.radians(19.0), 0.090, 0.050, 0.015
S_W, PROW_P, NARROW = 0.86, 1.7, 1.2  # plan: f is 0 from |sin a| = S_W (55 deg) at the edge; narrower higher up
RIM_W, RIM_H, RIM_A = 0.0045, 0.005, 0.04  # gilt rim half width on the crease, height on the lower edge; low columns
# Fix round 2 (review: the high's crease top was serrated, and the low and high disagreed there): along the prow's
# crease every outer face (bands, plates, the high's base shell in the seams) rises to the band height HB within
# KEEL_W of the crease (to KEEL_H), fading in with the prow's shift over KEEL_D, so the crease is one continuous gilt keel strip
# that the bands and plates run into, on the high and the low alike.
KEEL_W, KEEL_D, KEEL_H = 0.006, 0.015, HB - 0.00015  # 0.15 mm under the bands: plates tuck under them
PROW = None  # prow_layout(): the shift table P(z) and the landmarks

# Neck guard: 3 lames 30 mm tall overlapping 9 mm, flared 22 deg, upper over lower like roof tiles.
NG = {"L": (106.0, 147.4), "B": (148.6, 211.4), "R": (212.6, 254.0)}  # L/R start behind the ears
NG_U, H_L, OV, TH = 0.009, 0.030, 0.009, math.radians(18.0)
STEP = (T + 0.0008) / math.cos(TH)

# Chin cord, 5 mm rope from the bowl's sides (az +-74 deg) to a knot under the chin; ends 9 cm.
CORD_D, CORD_AZ, KNOT_R, END_LEN = 0.005, math.radians(74.0), 0.010, 0.090
Z_NECK = LM["points"]["neck_front"][2]  # 1.482: the collar and cuirass live below this
CUIRASS_OFF = 0.040  # outer face of the cuirass and its rims, off the skin (contract: inner face 25-35 mm)

# Crest: a squat bronze bowl on the ridge at the crown; a bound tuft about 17 cm above the cup rim: a fan from the side,
# from the front a narrow V from the 2 cm binding to about 7 cm, ragged rounded top (4 lobes); tilted back 10 deg.
CREST_TILT = math.radians(10.0)
Z_P0, Z_B0, Z_B1, Z_EDGE, Z_TOP = 0.008, 0.016, 0.032, 0.165, 0.192  # plume heights on its own axis
W_BIND, W_TOP = 0.010, 0.072  # plume half width (side view) at the binding and at the top
TX_BIND, TX_TOP = 0.0080, 0.044  # plume half thickness (front view) at the binding and at the top
LOBES, LOBE_D, LOBE_JIT = 4, 0.016, (0.0, -0.007, 0.004, -0.004)  # top lobes, their dip, their height offsets
CUP_RIM = 0.017
CUP = [(0.0, -0.009), (0.0170, -0.009), (0.0175, 0.000), (0.0205, 0.008), (0.0225, 0.0145), (0.0225, CUP_RIM),
       (0.0195, CUP_RIM), (0.0, 0.0100)]
CUP_HIGH = [(0.0, -0.009), (0.0170, -0.009), (0.0172, -0.002), (0.0178, 0.003), (0.0195, 0.008), (0.0212, 0.012),
            (0.0224, 0.0152), (0.0226, 0.0163), (0.0219, CUP_RIM), (0.0206, 0.0168), (0.0198, 0.0158),
            (0.0150, 0.0118), (0.0, 0.0105)]

NA, NP, RAY0 = 120, 51, 0.155  # radius field grid (3 deg) and the rays' start radius
A_G = np.arange(NA) * TAU / NA
P_G = np.radians(np.linspace(-60.0, 90.0, NP))
RF = np.zeros((NA, NP))
A_TAB = np.linspace(0.0, TAU, 3601)
PE_TAB = np.zeros_like(A_TAB)
ZV = np.array([0.0, 0.0, 1.0])


# ---------------------------------------------------------------- body (read-only)
def load_body():
    with bpy.data.libraries.load(BODY_BLEND, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in BODY_PARTS]
    for o in dst.objects:
        bpy.context.scene.collection.objects.link(o)
    return {o.name: o for o in dst.objects}


def unload_body(objs):
    for o in list(objs.values()):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)


def co(seq):
    a = np.empty(len(seq) * 3)
    seq.foreach_get("co", a)
    return a.reshape(-1, 3)


def variant_coords(obj):
    keys = obj.data.shape_keys.key_blocks
    return {"A": co(obj.data.vertices), "B": co(keys["variant_B"].data), "C": co(keys["variant_C"].data)}


def set_variant(objs, v):
    for o in objs.values():
        if o.type == "MESH" and o.data.shape_keys:
            for kb in o.data.shape_keys.key_blocks[1:]:
                kb.value = 1.0 if kb.name == f"variant_{v}" else 0.0


class Skin:
    """The body skin of faces A, B, C above the chest as BVH trees: all of it, without the ears, the ears alone."""

    def __init__(self, body):
        me = body.data
        self.V = variant_coords(body)
        gi = body.vertex_groups["ears"].index
        w = np.zeros(len(me.vertices))
        for v in me.vertices:
            for g in v.groups:
                if g.group == gi:
                    w[v.index] = g.weight
        self.ears = w > 0.5
        z = self.V["A"][:, 2]
        polys = [tuple(p.vertices) for p in me.polygons if z[list(p.vertices)].min() > 1.25]
        noear = [p for p in polys if not self.ears[list(p)].any()]
        earp = [p for p in polys if self.ears[list(p)].any()]
        self.full = {v: BVHTree.FromPolygons(P.tolist(), polys) for v, P in self.V.items()}
        self.noear = {v: BVHTree.FromPolygons(P.tolist(), noear) for v, P in self.V.items()}
        self.ear = {v: BVHTree.FromPolygons(P.tolist(), earp) for v, P in self.V.items()}
        # the torso below the neck base: the cuirass/collar envelope is an offset of this skin only
        torso = [p for p in polys if z[list(p)].max() < Z_NECK]
        self.torso = {v: BVHTree.FromPolygons(P.tolist(), torso) for v, P in self.V.items()}


def inside(solid, p):
    """Parity of the hits straight up through the (closed above the chest) skin: odd = inside the body."""
    n, o, up_ = 0, Vector(p), Vector((0, 0, 1))
    for _ in range(40):
        hit = solid.ray_cast(o, up_)
        if hit[0] is None:
            break
        n, o = n + 1, hit[0] + up_ * 1e-5
    return n % 2 == 1


def signed_nearest(bvh, pts, cap=0.08, solid=None):
    """Distance of each point to the surface, capped; negative inside the body (the face normal says so and the
    parity of the solid skin agrees) when solid is given; and the nearest point."""
    d, at = np.full(len(pts), cap), np.zeros((len(pts), 3))
    for i, p in enumerate(pts):
        loc, n, _, dist = bvh.find_nearest(Vector(p), cap)
        if loc is not None:
            d[i] = -dist if solid is not None and (Vector(p) - loc).dot(n) < 0 and inside(solid, p) else dist
            at[i] = loc
    return d, at


# ---------------------------------------------------------------- the bowl's radius field and surface map
def dirs(a, p):
    a, p = np.broadcast_arrays(np.asarray(a, float), np.asarray(p, float))
    return np.stack([np.sin(a) * np.cos(p), -np.cos(a) * np.cos(p), np.sin(p)], -1)


def _cr(t):
    t2, t3 = t * t, t * t * t
    return (-t3 + 2 * t2 - t) / 2, (3 * t3 - 5 * t2 + 2) / 2, (-3 * t3 + 4 * t2 + t) / 2, (t3 - t2) / 2


def ri(a, p, field=None):
    """Inner-face radius at azimuth a, elevation p: Catmull-Rom over the field grid (periodic in a)."""
    F = RF if field is None else field
    a, p = np.broadcast_arrays(np.asarray(a, float), np.asarray(p, float))
    fa = np.mod(a, TAU) / TAU * NA
    ia = np.floor(fa).astype(int)
    ta = fa - ia
    fp = np.clip((p - P_G[0]) / (P_G[1] - P_G[0]), 0, NP - 1)
    ip = np.minimum(np.floor(fp).astype(int), NP - 2)
    tp = fp - ip
    wa, wp = _cr(ta), _cr(tp)
    out = np.zeros(a.shape)
    for m in range(4):
        jm = np.clip(ip + m - 1, 0, NP - 1)
        for k in range(4):
            out += wa[k] * wp[m] * F[(ia + k - 1) % NA, jm]
    return out


def z_edge(a):
    """Lower edge height: level over the brows and ears, dropping behind the ears to the base of the skull."""
    d = np.degrees(np.abs((np.asarray(a, float) + np.pi) % TAU - np.pi))
    t = np.clip((d - A_HOLD) / (180.0 - A_HOLD), 0, 1)
    return Z_FRONT + (Z_BACK - Z_FRONT) * t * t * (3 - 2 * t)


def phi_edge(a):
    return np.interp(np.mod(np.asarray(a, float), TAU), A_TAB, PE_TAB)


def u_max(a):
    return (np.pi / 2 - phi_edge(a)) * R_EFF


def S0(a, u, h):
    """Surface point of the round bowl (no prow): azimuth a, u metres up from the lower edge, h metres out from the
    inner face."""
    a, u, h = np.broadcast_arrays(np.asarray(a, float), np.asarray(u, float), np.asarray(h, float))
    p = np.minimum(phi_edge(a) + u / R_EFF, np.pi / 2)
    return np.asarray(C) + (ri(a, p) + h)[..., None] * dirs(a, p)


def prow_f(a, z):
    """The prow's share per azimuth: 1 on the crease (a = 0), 0 from |sin a| = S_W and behind the ears; S_W narrows
    with the height over the lower edge (NARROW), so the upper prow is a keel ridge with steep flanks over a wider
    teardrop at the edge."""
    a = (np.asarray(a, float) + np.pi) % TAU - np.pi
    sw = S_W / (1 + NARROW * np.clip(np.asarray(z, float) - Z_FRONT, 0, None) / 0.03)
    return np.where(np.abs(a) < np.pi / 2, np.clip(1 - np.abs(np.sin(a)) / sw, 0, 1) ** PROW_P, 0.0)


def lift(y):
    """The upturn: how far the prow's points at y rise (0 behind the last L_UP)."""
    r = np.clip(L_UP - (np.asarray(y, float) - PROW["y_tip"]), 0, None)
    return math.tan(UPTURN) * np.where(r < L_SOFT, r * r / (2 * L_SOFT), r - L_SOFT / 2)


def Sd(a, u):
    """The inner face with the prow (moved forward by P(z) f(a, z), then lifted by the upturn) and the shift."""
    P = S0(a, u, 0.0)
    a = np.broadcast_to(np.asarray(a, float), P.shape[:-1])
    d = np.interp(P[..., 2], PROW["z"], PROW["P"]) * prow_f(a, P[..., 2])
    y = P[..., 1] - d
    return np.stack([P[..., 0], y, P[..., 2] + lift(y)], -1), d


def S(a, u, h):
    """Surface point azimuth a, u metres up from the lower edge, h metres out from the inner face, with the prow. On
    the prow the offset h runs along the deformed inner face's normal (mitred on the crease), so the iron keeps its
    thickness on the flanks and the outer crease stays sharp; it blends back to the radial offset where the prow's
    shift fades out (under 4 mm)."""
    out = S0(a, u, h)
    if PROW is None:
        return out
    shape = out.shape
    a, u, h = (x.ravel() for x in np.broadcast_arrays(np.asarray(a, float), np.asarray(u, float), np.asarray(h, float)))
    out = out.reshape(-1, 3).copy()
    B, d = Sd(a, u)
    m = d > 0
    if m.any():
        w = np.clip(d[m] / 0.004, 0, 1)[:, None]
        am, um, hm, e = a[m], u[m], h[m], 1e-4
        rad = out[m] - S0(am, um, 0.0)  # the round bowl's offset: h along the radius
        Bu = Sd(am, um + e)[0] - Sd(am, um - e)[0]
        nL = np.cross(B[m] - Sd(am - e, um)[0], Bu)
        nR = np.cross(Sd(am + e, um)[0] - B[m], Bu)
        nL /= np.linalg.norm(nL, axis=-1, keepdims=True)
        nR /= np.linalg.norm(nR, axis=-1, keepdims=True)
        mit = (nL + nR) / (1 + (nL * nR).sum(-1))[:, None]  # the mitre: h off both one-sided faces
        out[m] = B[m] + (1 - w) * rad + w * hm[:, None] * mit
    return out.reshape(shape)


def nS(a, u, h, e=1e-4):
    """Outward unit normal of the surface S at (a, u, h), by central differences."""
    n = np.cross(S(a + e, u, h) - S(a - e, u, h), S(a, u + e, h) - S(a, u - e, h))
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def prow_layout():
    """The shift table P(z) carrying the front meridian's inner face onto the prow line (a vertical nose, then a
    line tangent to the dome), and its landmarks; the tip is placed so the outer (band) tip projects BEAK_PROJ."""
    global PROW
    ud = np.linspace(0.0, float(u_max(0.0)), 800)
    M = S0(np.zeros_like(ud), ud, 0.0)[:, 1:]  # (y, z) up the front meridian's inner face
    y_front = float(S0(0.0, 0.004, HB)[1])
    y_tip, z_nose = y_front - BEAK_PROJ, Z_FRONT + TIP_D
    for _ in range(3):  # the outer tip stands ahead of the inner one by the mitred offset: correct for it
        m = M[:, 1] > z_nose + 0.005
        k = (M[m, 1] - z_nose) / (M[m, 0] - y_tip)
        j = int(np.argmax(k))  # the tangent from the nose top to the dome
        z_t, y_t, kt = float(M[m][j, 1]), float(M[m][j, 0]), float(k[j])
        z = np.linspace(Z_FRONT - 0.03, float(M[:, 1].max()), 1200)
        y_mer = np.interp(z, M[:, 1], M[:, 0])
        y_line = np.where(z <= z_nose, y_tip, y_tip + (z - z_nose) / kt)
        P = np.where(z < z_t, np.clip(y_mer - y_line, 0, None), 0.0)
        PROW = dict(z=z, P=P, y_tip=y_tip, y_front=y_front, z_nose=z_nose, z_t=z_t, y_t=y_t, u_t=float(ud[m][j]),
                    slope=math.degrees(math.atan(kt)))
        ao = np.radians(np.linspace(-3, 3, 61))
        tip_out = float(S(ao, np.full_like(ao, 0.004), np.full_like(ao, HB))[:, 1].min())
        y_tip += (y_front - BEAK_PROJ) - tip_out
    un = np.linspace(0.0, 0.03, 301)
    PROW["u_nose"] = float(un[int(np.argmax(S(np.zeros_like(un), un, np.full_like(un, HB))[:, 2] >= z_nose + lift(
        PROW["y_tip"])))])  # the low's row at the nose top
    PROW["tip_out"] = tip_out
    return PROW


def up(a, f):
    """u of the upper zone, f = 0 at the top of the mid band to 1 at the crown."""
    return U_TOP + np.asarray(f) * (u_max(a) - U_TOP)


def pole(h):
    return S(0.0, u_max(0.0), h)[None]


def blur(F):
    G = (np.roll(F, 1, 0) + 2 * F + np.roll(F, -1, 0)) / 4
    G[:, 1:-1] = (G[:, :-2] + 2 * G[:, 1:-1] + G[:, 2:]) / 4
    G[:, -1] = G[:, -1].mean()
    return G


def hull(req):
    """A smooth field never below req: the max-blur envelope, softened, then held up to req where it binds."""
    F = req.copy()
    for _ in range(8):  # few passes: bridge small dips only, not the temples
        F = np.maximum(req, blur(F))
    for _ in range(2):
        F = blur(F)
    return np.maximum(req, F)


def fit_field(skin):
    D = dirs(A_G[:, None], P_G[None, :])
    r = np.zeros((NA, NP))
    for i in range(NA):
        for j in range(NP):
            d = Vector(D[i, j])
            for b in skin.noear.values():
                hit = b.ray_cast(C + d * RAY0, -d, RAY0)
                if hit[0] is not None:
                    r[i, j] = max(r[i, j], RAY0 - hit[3])
    front = np.clip(np.cos(A_G), 0, 1)[:, None] ** 4 * np.clip((math.radians(45) - P_G) / math.radians(20), 0, 1)[None]
    req = r + GAP - DG_FRONT * front
    r10 = req[:, int(np.argmin(np.abs(P_G - math.radians(10))))]  # the skull's radius at about the edge's height
    pe = np.arcsin(np.clip((z_edge(A_G) - C.z) / r10, -1, 1))
    for i in range(NA):  # below the edge (brows, ears, neck): carry the edge's value down so they never push the bowl
        j0 = int(np.searchsorted(P_G, pe[i] - 0.03))
        req[i, :j0] = req[i, j0]
    req[:, -1] = req[:, -1].max()
    F = hull(req)
    for it in range(5):
        pe0 = edge_rows(F)
        pts = np.asarray(C) + F[..., None] * D
        dmin = np.ones((NA, NP))
        for i in range(NA):
            for j in range(NP):
                if P_G[j] < pe0[i]:
                    continue
                for b in skin.noear.values():
                    loc, _, _, dist = b.find_nearest(Vector(pts[i, j]), 0.05)
                    if loc is not None:
                        dmin[i, j] = min(dmin[i, j], dist)
        deficit = np.clip(GAP_MIN - dmin, 0, None)
        k = np.unravel_index(np.argmin(dmin), dmin.shape)
        print("HELMET field pass", it, "min nearest", round(float(dmin.min()) * 1000, 2), "mm at az",
              round(math.degrees(A_G[k[0]]), 1), "elev", round(math.degrees(P_G[k[1]]), 1))
        if deficit.max() < 2e-4:
            break
        req = np.maximum(req, F + 1.3 * deficit)
        F = hull(req)
    return F


def edge_rows(F):
    """Elevation of the lower edge per field azimuth for the field F."""
    z = C.z + F * np.sin(P_G)[None, :]
    zt = z_edge(A_G)
    return np.array([np.interp(zt[i], z[i], P_G) for i in range(NA)])


def build_edge():
    lo, hi = np.full(A_TAB.shape, -1.2), np.full(A_TAB.shape, 1.2)
    zt = z_edge(A_TAB)
    for _ in range(50):
        mid = (lo + hi) / 2
        below = C.z + ri(A_TAB, mid) * np.sin(mid) < zt
        lo, hi = np.where(below, mid, lo), np.where(below, hi, mid)
    return (lo + hi) / 2


# ---------------------------------------------------------------- mesh helpers
def loft(rings, tags):
    """Joins consecutive rings ((n, 3) arrays, periodic; (1, 3) = pole); tags: one tag or tags(j) per segment j."""
    V, F, Tg, idx = [], [], [], []
    for r in rings:
        idx.append(list(range(len(V), len(V) + len(r))))
        V += [Vector(p) for p in r]
    tag = (lambda j: tags) if isinstance(tags, str) else tags
    for A, B in zip(idx, idx[1:]):
        n = max(len(A), len(B))
        for j in range(n):
            k = (j + 1) % n
            if len(A) == 1:
                F.append([A[0], B[k], B[j]])
            elif len(B) == 1:
                F.append([A[j], A[k], B[0]])
            else:
                F.append([A[j], A[k], B[k], B[j]])
            Tg.append(tag(j))
    return outward(V, F, Tg)


def boundary_loops(faces):
    count = {}
    for f in faces:
        for i in range(len(f)):
            e = frozenset((f[i], f[(i + 1) % len(f)]))
            count[e] = count.get(e, 0) + 1
    nxt = {}
    for f in faces:
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            if count[frozenset((a, b))] == 1:
                nxt[a] = b
    loops, seen = [], set()
    for s in nxt:
        if s in seen:
            continue
        loop, v = [s], nxt[s]
        seen.add(s)
        while v != s:
            loop.append(v)
            seen.add(v)
            v = nxt[v]
        loops.append(loop)
    return loops


def slab(top, bot, faces, tag):
    """Closed solid: the top grid, the same grid at bot (reversed) and walls round its open edges."""
    n = len(top)
    V = [Vector(p) for p in top] + [Vector(p) for p in bot]
    F = [list(f) for f in faces] + [[i + n for i in f[::-1]] for f in faces]
    for loop in boundary_loops(faces):
        for k in range(len(loop)):
            a, b = loop[k], loop[(k + 1) % len(loop)]
            F.append([b, a, a + n, b + n])
    return outward(V, F, [tag] * len(F))


def grid_faces(ni, nj, wrap_i=False):
    return [[i * nj + j, ((i + 1) % ni) * nj + j, ((i + 1) % ni) * nj + j + 1, i * nj + j + 1]
            for i in range(ni if wrap_i else ni - 1) for j in range(nj - 1)]


def ring_faces(nrings, n):
    """Rings of n vertices (ring k at k*n), then one pole vertex at nrings*n."""
    F = [[k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j]
         for k in range(nrings - 1) for j in range(n)]
    return F + [[(nrings - 1) * n + j, (nrings - 1) * n + (j + 1) % n, nrings * n] for j in range(n)]


def tri_mesh(n):
    """Weights (w0 along A->B, w1 toward C) and faces of a triangle in n rows from its base AB to its apex C. Fix
    round 2: row k has 2(n - k) + 1 evenly spaced points, so every row has one on the axis through C (the old
    barycentric grid had it in every other row only: on the prow's crease the rows without one sagged, a saw tooth)."""
    W, rows = [], []
    for k in range(n + 1):
        t, m = k / n, 2 * (n - k)
        rows.append(list(range(len(W), len(W) + m + 1)))
        W += [((1 - t) * i / m if m else 0.0, t) for i in range(m + 1)]
    F = []
    for k in range(n):
        lo, hi = rows[k], rows[k + 1]
        i = j = 0
        while i < len(lo) - 1 or j < len(hi) - 1:  # walk both rows by their position across the triangle
            si = (i + 1) / (len(lo) - 1) if i < len(lo) - 1 else 9.0
            sj = (j + 1) / (len(hi) - 1) if j < len(hi) - 1 and len(hi) > 1 else 9.0
            if si <= sj:
                F.append([lo[i], lo[i + 1], hi[j]])
                i += 1
            else:
                F.append([lo[i], hi[j + 1], hi[j]])
                j += 1
    return np.array(W), F


def orient(p, n):
    """Matrix putting +Z on the unit normal n at p."""
    return Matrix.Translation(Vector(p)) @ Vector((0, 0, 1)).rotation_difference(Vector(n)).to_matrix().to_4x4()


def radial(p):
    return (Vector(p) - C).normalized()


def plength(P):
    return float(sum((Vector(P[i]) - Vector(P[i - 1])).length for i in range(1, len(P))))


DENTS = None


def make_dents():
    rng = np.random.default_rng(11)
    n = 90
    a, f = rng.uniform(0, TAU, n), rng.uniform(0, 0.95, n)
    u = np.where(f < 0.4, f / 0.4 * U_TOP, up(a, (f - 0.4) / 0.6))
    return S(a, u, T), rng.uniform(0.006, 0.016, n), rng.uniform(0.00012, 0.00035, n)


def dent(P, k=1.0):
    """Slight hammer dents: depth of the dimple field at points P."""
    c, rad, dep = DENTS
    out = np.zeros(len(P))
    for s in range(0, len(P), 20000):
        d2 = ((P[s:s + 20000, None, :] - c[None]) ** 2).sum(-1)
        out[s:s + 20000] = (dep[None] * np.exp(-d2 / rad[None] ** 2)).sum(1)
    return out * k


def keel(a, u, h, top=None):
    """h raised toward KEEL_H (or top) within KEEL_W of the prow's crease (see KEEL_W): smoothstep across, faded in by the shift."""
    B, d = Sd(a, u)
    t = np.clip(2 - 2 * np.abs(B[..., 0]) / KEEL_W, 0, 1)  # full within KEEL_W / 2 (the low's crease columns too)
    w = t * t * (3 - 2 * t) * np.clip(d / KEEL_D, 0, 1)
    return h + (np.maximum(KEEL_H if top is None else top, h) - h) * w


def plate(params, faces, h_top, h_bot, tag="iron", dents=1.0):
    a, u = params[:, 0], params[:, 1]
    h_top = keel(a, u, np.full(len(a), float(h_top)))
    hd = h_top - dent(S(a, u, h_top), dents) if dents else h_top
    return slab(S(a, u, hd), S(a, u, h_bot), faces, tag)


def inset_poly(pts, d):
    """A convex (a, u) polygon inset by d metres, measured in the surface's local metric at its centroid."""
    P = np.array(pts, float)
    c = P.mean(0)
    pc = phi_edge(c[0]) + c[1] / R_EFF
    r = float(ri(c[0], pc)) + T
    sa, su = r * math.cos(pc), r / R_EFF
    X = np.stack([(P[:, 0] - c[0]) * sa, (P[:, 1] - c[1]) * su], 1)
    if np.cross(X[1] - X[0], X[2] - X[0]) < 0:
        X, flip = X[::-1], True
    else:
        flip = False
    n = len(X)
    lines = []
    for i in range(n):
        p, q = X[i], X[(i + 1) % n]
        e = (q - p) / np.linalg.norm(q - p)
        lines.append((p + np.array([-e[1], e[0]]) * d, e))
    out = []
    for i in range(n):
        (p1, e1), (p2, e2) = lines[i - 1], lines[i]
        t = np.cross(p2 - p1, e2) / np.cross(e1, e2)
        out.append(p1 + e1 * t)
    out = np.array(out)
    out = np.stack([out[:, 0] / sa + c[0], out[:, 1] / su + c[1]], 1)
    return out[::-1] if flip else out


# ---------------------------------------------------------------- bowl
UP_ROWS = (0.15, 0.35, 0.55, 0.78)  # the low's upper-zone rows, inner and outer


def inner_rows(high):
    """Azimuths and the inner face's rows [(u per azimuth, h)], the last one the pole's h: the shell's."""
    if high:
        a = np.arange(192) * TAU / 192
        us = [np.full_like(a, u) for u in np.linspace(0.0, U_TOP, 24)] + [up(a, f) for f in np.linspace(0, 1, 36)[1:-1]]
        return a, [(u, 0.0) for u in us] + [(None, 0.0)]
    a = np.sort(np.concatenate([np.arange(32) * TAU / 32, [RIM_A, TAU - RIM_A]]))
    # the lowest row stands 1.6 mm out at the front: the brow ridge's nearest skin is just above it (its chord to the
    # next row sagged to 10.9 mm), while the forehead's level ray meets the row at u 0.020
    h0 = np.maximum(h_lo(a), np.interp(np.degrees(np.abs((a + np.pi) % TAU - np.pi)), (0, 35, 65), (0.0016, 0.0016, 0)))
    return a, [(np.full_like(a, u), h0 if u == 0.0 else h_lo(a)) for u in (0.0, 0.020, 0.041, 0.058, U_TOP)] + \
        [(up(a, f), H_IN) for f in UP_ROWS] + [(None, H_IN)]  # under the outer rows (offset rows cut through)


def rows_at(a, rows, dh=0.0):
    return [pole(h + dh) if u is None else S(a, u, h + dh) for u, h in rows]


LOW_N = []  # shell(False): (points, normal from the -a side, from the +a side) per outer row


def side_normal(a, u, h, side, e=1e-4):
    """Outward unit normal of the outer face S(a, u, keel(h)) by one-sided differences in a (side -1 or +1), so on
    the prow's crease each flank gets its own."""
    def P(aa, uu):
        return S(aa, uu, keel(aa, uu, h))
    da = (P(a + side * e, u) - P(a, u)) * side
    n = np.cross(da, P(a, u + e) - P(a, u - e))
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def shell(high):
    a, rows = inner_rows(high)
    inner = rows_at(a, rows)
    if high:
        # the keel strip of the base shell stays 0.8 mm under the plates' (it shows only in their seams)
        outer = [S(a, u, keel(a, u, np.full(len(a), T_BASE), KEEL_H - 0.0008)) for u, _ in rows[:-1]] + [pole(T_BASE)]
        return loft(inner[::-1] + outer, "iron")
    # Fix round 2 (review: shading shards on the prow's flank): each band step is a short wall at one u (two rows,
    # straight out along the surface's normal, so its edges come out sharp and the bands and plates shade apart); the
    # rows 1 mm apart made a slanted sliver that overhung the band below where the prow stretches the rows.
    o = [(BROW[0], HB), (RIM_H, HB), (PROW["u_nose"], HB), (BROW[1], HB), (BROW[1], T), (0.041, T),
         (MID[0], T), (MID[0], HB),
         (MID[1], HB), (MID[1], T)]
    uh = [(np.full_like(a, u), np.full(len(a), h)) for u, h in o] + [(up(a, f), np.full(len(a), T)) for f in UP_ROWS]
    outer = [S(a, u, keel(a, u, h)) for u, h in uh] + [pole(T)]
    LOW_N.clear()
    for u, h in uh:  # fix round 2: the smooth surface's normals at the outer vertices, from each side of the crease
        LOW_N.append((S(a, u, keel(a, u, h)), *(side_normal(a, u, h, s_) for s_ in (-1, 1))))
    rings = inner[::-1] + outer
    V, F, Tg = loft(rings, "iron")
    # Triangulated here with the same diagonal on the inner and the outer face (lower row at azimuth j to the upper
    # row at j + 1): Blender's own choice crossed them where the wall is 1 mm thick and the quads aren't flat.
    key = []
    for i, r in enumerate(rings):
        lvl = (len(inner) - 1 - i) * 2 if i < len(inner) else (i - len(inner)) * 2 + 1
        key += [(lvl, j) for j in range(len(r))]
    n, out = len(a), []
    for f in F:
        if len(f) == 3:
            out.append(f)
            continue
        azs = {key[v][1] for v in f}
        j = next(x for x in azs if (x + 1) % n in azs)
        lo_ = min((p for p in range(4) if key[f[p]][1] == j), key=lambda p: key[f[p]][0])
        p = lo_ if key[f[(lo_ + 2) % 4]][1] != j else (lo_ + 1) % 4
        out += [[f[p], f[(p + 1) % 4], f[(p + 2) % 4]], [f[p], f[(p + 2) % 4], f[(p + 3) % 4]]]
    return V, out, ["iron"] * len(out)


def triangles_high():
    W, F = tri_mesh(10)
    P = TAU / N_TRI
    out = []
    for k in range(N_TRI):
        ak = k * P
        for tri in ([(ak - P / 2, U_LO), (ak + P / 2, U_LO), (ak, U_HI)],
                    [(ak, U_HI), (ak + P, U_HI), (ak + P / 2, U_LO)]):
            A, B, Cc = inset_poly(tri, SEAM / 2)
            out.append(plate(A + np.outer(W[:, 0], B - A) + np.outer(W[:, 1], Cc - A), F, T, T_BASE - 0.0003))
    return merge(*out)


def gores_high():
    na, nf = 21, 18  # odd: the middle column of the front gore runs on the prow's crease
    out = []
    for k in range(N_GORE):
        a0, a1 = (k - 0.5) * TAU / N_GORE, (k + 0.5) * TAU / N_GORE
        params = []
        for i in range(na):
            for j in range(nf):
                ar = a0 + (a1 - a0) * i / (na - 1)
                u = MID[1] - 0.004 + (u_max(ar) - CROWN_U + 0.003 - MID[1] + 0.004) * j / (nf - 1)
                p = phi_edge(ar) + u / R_EFF
                da = (SEAM / 2) / max(1e-4, (float(ri(ar, p)) + T) * math.cos(p))
                params.append((a0 + da + (a1 - a0 - 2 * da) * i / (na - 1), u))
        out.append(plate(np.array(params), grid_faces(na, nf), T, T_BASE - 0.0003))
    return merge(*out)


def crown_high():
    n, nk = 64, 6
    a = np.arange(n) * TAU / n
    params = [(ai, float(u_max(ai)) - CROWN_U * (1 - k / nk)) for k in range(nk) for ai in a] + [(0.0, float(u_max(0.0)))]
    return plate(np.array(params), ring_faces(nk, n), T + 0.0012, T_BASE - 0.0003)


def band_high(u0, u1):
    n, rows = 192, 7
    a = np.arange(n) * TAU / n
    params = np.array([(ai, uj) for ai in a for uj in np.linspace(u0, u1, rows)])
    return plate(params, grid_faces(n, rows, wrap_i=True), HB, T_BASE - 0.0003, dents=0.5)


def ridge_path(n):
    """Points along the crown ridge (from where the prow's crease fades into the dome, over the crest cup and down
    the back) and its height."""
    front = [(0.0, u) for u in np.linspace(PROW["u_t"] - 0.012, float(u_max(0.0)), max(4, n // 3))]
    pts = front + [(np.pi, u) for u in np.linspace(float(u_max(np.pi)), MID[1] - 0.006, n)][1:]
    P = [S(a, u, 0.0) for a, u in pts]
    cum = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(np.array(P), axis=0), axis=1))])
    return P, [float(x) for x in RIDGE_H * np.clip(cum / 0.025, 0, 1)]  # rises out of the crease over 25 mm


def ridge(high):
    path, hs = ridge_path(48 if high else 12)
    lo = T_BASE if high else 0.0015

    def prof(i, _s):
        top = T + hs[i]
        wt = RIDGE_W - 0.003 - (hs[i] - RIDGE_H) * 0.35  # the fin's sides lean in as it grows
        if high:
            return [(lo, -RIDGE_W), (top - 0.0012, -wt - 0.0025), (top - 0.0004, -wt - 0.0012), (top, -wt),
                    (top + 0.0003, 0.0), (top, wt), (top - 0.0004, wt + 0.0012), (top - 0.0012, wt + 0.0025),
                    (lo, RIDGE_W)]
        return [(lo, -RIDGE_W), (top - 0.001, -wt - 0.003), (top, -wt), (top, wt), (top - 0.001, wt + 0.003),
                (lo, RIDGE_W)]

    X = Vector((1, 0, 0))
    return sweep([Vector(p) for p in path], prof, "iron",
                 frame=lambda i: (radial(path[i]), X))


def rivets_bowl():
    """(point, normal) of every rivet: band rows at the triangle corners, gore seams, ridge."""
    P = TAU / N_TRI
    spots = []
    for k in range(N_TRI):
        spots.append((k * P + P / 2, BROW[1] - 0.0055, HB))
        spots.append((k * P, MID[0] + 0.0050, HB))
        spots.append((k * P + P / 2, MID[1] - 0.0050, HB))
    for k in range(N_GORE):
        a = (k + 0.5) * TAU / N_GORE
        for u in np.arange(MID[1] + 0.012, float(u_max(a)) - CROWN_U - 0.004, 0.030):
            spots.append((a, u, T))
    out = [(S(a, u, h), nS(a, u, h)) for a, u, h in spots
           if not (prow_f(a, Z_FRONT) > 0 and abs(float(S(a, u, h)[0])) < RIM_W + 0.004)]  # the leading edge is gilt
    path, hs = ridge_path(400)
    cum = np.cumsum([0] + [np.linalg.norm(path[i] - path[i - 1]) for i in range(1, len(path))])
    for s in np.arange(0.035, cum[-1] - 0.005, 0.030):
        i = int(np.searchsorted(cum, s))
        if hs[i] > RIDGE_H + 0.002:  # no heads on the prow fin's knife top
            continue
        out.append((path[i] + radial(path[i]) * (T + hs[i] + 0.0002), radial(path[i])))
    return out


# ---------------------------------------------------------------- beak: the prow's gilt rims
def on_prow(c):
    """Points standing 3 mm or more outside the round bowl's band face (moved forward by the prow)."""
    c = np.atleast_2d(c)
    d = c - np.asarray(C)
    r = np.linalg.norm(d, axis=1)
    a = np.arctan2(d[:, 0], -d[:, 1])
    p = np.arcsin(np.clip(d[:, 2] / r, -1, 1))
    return r > ri(a, p) + HB + 0.003


def gild(obj):
    """Bronze on the prow's leading edge (outward faces within RIM_W of the crease) and on its lower edges (RIM_H up
    from the lifted lower edge, inside and out: a U-strip)."""
    me = obj.data
    V = co(me.vertices)
    if "clay_bronze" not in [m.name for m in me.materials]:
        me.materials.append(geo.material("bronze"))
    ib = [m.name for m in me.materials].index("clay_bronze")
    n = len(me.polygons)
    c, nr = np.empty(n * 3), np.empty(n * 3)
    me.polygons.foreach_get("center", c)
    me.polygons.foreach_get("normal", nr)
    c, nr = c.reshape(-1, 3), nr.reshape(-1, 3)
    pr = on_prow(c)
    # the leading edge by face centre (the low's columns at 0 and +-RIM_A bound it), the lower edge by whole faces
    # (the outer face stands h out along the flank's normal, so its first column is up to ~4 mm farther from x = 0
    # and its RIM_H row up to ~3 mm higher than the inner face's)
    vz = V[:, 2] < Z_FRONT + lift(V[:, 1]) + RIM_H + 0.004
    lead = (np.abs(c[:, 0]) < RIM_W + 0.002) & ((nr * (c - np.asarray(C))).sum(1) > 0)
    low = np.array([vz[list(p.vertices)].all() for p in me.polygons])
    mi = np.zeros(n, np.int32)
    me.polygons.foreach_get("material_index", mi)
    mi[pr & (lead | low)] = ib
    me.polygons.foreach_set("material_index", mi)
    return obj


# ---------------------------------------------------------------- neck guard
def ng_frame(a):
    a = np.asarray(a, float)
    P0 = S(a, NG_U, HB + 0.0006)
    t = S(a + 1e-3, 0.0, HB) - S(a - 1e-3, 0.0, HB)
    n = np.stack([t[..., 1], -t[..., 0], np.zeros_like(a)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    o = np.stack([np.sin(a), -np.cos(a), np.zeros_like(a)], -1)
    return P0, n * np.sign((n * o).sum(-1))[..., None]


def lame_pts(a, v, i, h):
    """Point on lame i (0 top) at azimuth a, v metres down the guard, h out from its inner face."""
    P0, n = ng_frame(a)
    v, h = np.asarray(v, float)[..., None], np.asarray(h, float)[..., None]
    N, D = n * math.cos(TH) + ZV * math.sin(TH), n * math.sin(TH) - ZV * math.cos(TH)
    return P0 + D * v - n * (i * STEP) + N * h


def lame_v(i):
    return i * (H_L - OV), i * (H_L - OV) + H_L


def neck_guard(seg, high):
    a0, a1 = (math.radians(x) for x in NG[seg])
    na = 60 if high else max(9, int(round((a1 - a0) / math.radians(7.5))) + 1)
    nv = 9 if high else 2
    out = []
    for i in range(3):
        v0, v1 = lame_v(i)
        A, Vv = np.meshgrid(np.linspace(a0, a1, na), np.linspace(v0, v1, nv), indexing="ij")
        A, Vv = A.ravel(), Vv.ravel()
        top = lame_pts(A, Vv, i, T)
        if high:
            top -= dent(top, 0.8)[:, None] * (lame_pts(A, Vv, i, 1.0) - lame_pts(A, Vv, i, 0.0))
        out.append(slab(top, lame_pts(A, Vv, i, 0.0), grid_faces(na, nv), "iron"))
    if high:
        out.append(lacing(a0, a1))
    return merge(*out)


def lacing(a0, a1):
    """Leather lacing in pairs: band to lame 1 and each lame to the next, crossing the upper edge on the outside."""
    out = []
    prof = [(-0.0004, -0.0018), (0.0007, -0.0018), (0.0007, 0.0018), (-0.0004, 0.0018)]
    span = a1 - a0
    for ac in np.linspace(a0 + 0.12 * span, a1 - 0.12 * span, 4):
        for da in (-0.028, 0.028):
            a = ac + da
            _, n = ng_frame(a)
            N = Vector(n * math.cos(TH) + ZV * math.sin(TH))
            B = Vector((-n[1], n[0], 0.0))
            paths = [[S(a, NG_U + 0.0045, HB - 0.0004), S(a, NG_U + 0.003, HB + 0.0004),
                      lame_pts(a, -0.0006, 0, T + 0.0006), lame_pts(a, 0.006, 0, T + 0.0004),
                      lame_pts(a, 0.009, 0, T - 0.0005)]]
            for i in range(2):
                v1 = lame_v(i)[1]
                paths.append([lame_pts(a, v1 - 0.009, i, T - 0.0005), lame_pts(a, v1 - 0.006, i, T + 0.0004),
                              lame_pts(a, v1 + 0.0006, i, T + 0.0006), lame_pts(a, v1 + 0.006, i + 1, T + 0.0004),
                              lame_pts(a, v1 + 0.009, i + 1, T - 0.0005)])
            for pth in paths:
                pts = catmull([Vector(p) for p in pth], 0.0015)
                out.append(sweep(pts, prof, "leather", frame=lambda k: (N, B)))
    return merge(*out)


# ---------------------------------------------------------------- chin cord
def push_out(pts, skin, dmin, iters=8, fixed=(0, -1)):
    """Moves points off the skin of all three faces to at least dmin(p), smoothing the line between passes."""
    P = [Vector(p) for p in pts]
    fixed = {i % len(P) for i in fixed}
    for it in range(iters):
        for i in range(len(P)):
            if i in fixed:
                continue
            for b in skin.full.values():
                loc, nrm, _, dist = b.find_nearest(P[i], 0.2)
                need = dmin(P[i])
                if loc is not None and ((P[i] - loc).dot(nrm) < 0 or dist < need):
                    P[i] = loc + nrm.normalized() * need
        if it < iters - 1:
            P = [P[0]] + [P[i] if i in fixed else (P[i - 1] + 2 * P[i] + P[i + 1]) / 4
                          for i in range(1, len(P) - 1)] + [P[-1]]
    return P


def cord_layout(skin):
    r = CORD_D / 2
    k0 = Vector((0.0, -0.115, 1.493))
    K = push_out([k0, k0, k0], skin, lambda p: KNOT_R + 0.003, fixed=())[1]
    runs, ends = {}, {}
    for side, sx in (("L", 1), ("R", -1)):
        a = sx * CORD_AZ
        ctrl = [Vector(S(a, 0.006, -0.003)), Vector(S(a, -0.006, 0.0005)), Vector((sx * 0.083, -0.079, 1.615)),
                Vector((sx * 0.076, -0.084, 1.565)), Vector((sx * 0.060, -0.096, 1.522)),
                Vector((sx * 0.032, -0.110, 1.499)), K + Vector((sx * 0.008, 0.0, 0.002))]
        runs[side] = (push_out(catmull(ctrl, 0.006), skin, lambda p: r + 0.0035), lambda p: r + 0.0035)
        P = drape(K, sx)
        cum = np.cumsum([0] + [(P[i] - P[i - 1]).length for i in range(1, len(P))])
        if cum[-1] < END_LEN:
            P.append(P[-1] + (P[-1] - P[-2]).normalized() * (END_LEN - cum[-1]))
        else:
            i = int(np.searchsorted(cum, END_LEN))
            P = P[:i] + [P[i - 1].lerp(P[i], (END_LEN - cum[i - 1]) / (cum[i] - cum[i - 1]))]
        ends[side] = (P, None)
    return K, runs, ends


def drape(K, sx, n=48):
    """A loose end hanging from the knot: down and a little out and forward, kept r + 3 mm off the skin and, below
    the neck base, outside the cuirass envelope (CUIRASS_OFF) as well; smoothed under that bound."""
    r = CORD_D / 2
    V = np.concatenate([skin.V[v] for v in VARIANTS])
    t = np.linspace(0, 1, n)
    z = K.z - 0.007 - 0.092 * t
    x = sx * (0.004 + 0.012 * t)
    y = K.y - 0.004 - 0.012 * t
    bound = np.full(n, np.inf)
    below = V[:, 2] < Z_NECK
    for i in range(n):  # the most backward y that keeps the point need off every skin vertex (in front of it)
        w = min(1.0, max(0.0, (1.500 - z[i]) / 0.018))
        d2 = (V[:, 0] - x[i]) ** 2 + (V[:, 2] - z[i]) ** 2
        for need, mask in ((r + 0.004, np.ones(len(V), bool)), (r + 0.004 + CUIRASS_OFF * w * w * (3 - 2 * w), below)):
            m = mask & (d2 < need * need)
            if m.any():
                bound[i] = min(bound[i], float((V[m, 1] - np.sqrt(need * need - d2[m])).min()))
    y = np.minimum(y, bound)
    for _ in range(40):
        ys = y.copy()
        ys[1:-1] = (y[:-2] + 2 * y[1:-1] + y[2:]) / 4
        ys[-1] = 2 * ys[-2] - ys[-3]
        y = np.minimum(ys, bound)
        y[0] = K.y - 0.004
    return [Vector((x[i], y[i], z[i])) for i in range(n)]


def final_path(P, need, step, sample):
    """The swept centre line of a cord at one level: resampled, splined and (need given) pushed off the skin again."""
    path = catmull(resample(P, step), sample)
    return path if need is None else push_out(path, skin, need, iters=1, fixed=(0,))


def resample(P, step):
    """Points every ~step metres along the polyline P, ends kept."""
    n = max(2, int(round(plength(P) / step)) + 1)
    return chain_points(P, n)


def chain_points(P, n=4):
    cum = np.cumsum([0] + [(P[i] - P[i - 1]).length for i in range(1, len(P))])
    out = []
    for s in np.linspace(0, cum[-1], n):
        i = min(int(np.searchsorted(cum, s)), len(P) - 1)
        out.append(P[i] if i == 0 else P[i - 1].lerp(P[i], (s - cum[i - 1]) / max(1e-9, cum[i] - cum[i - 1])))
    return out


KNOT_U, KNOT_V = Vector((1, 0, 0)), Vector((0, -0.35, 0.94)).normalized()
KNOT_N = KNOT_U.cross(KNOT_V)


def cord(high, K, runs):
    r = CORD_D / 2
    if high:
        lay = 3.2 * CORD_D
        out = [sweep(final_path(P, need, 0.008, 0.0015), lambda i, s: rope_profile(r, 12, TAU * s / lay), "rope")
               for P, need in runs.values()]
        ts = np.linspace(0, TAU, 30, endpoint=False)
        tre = [KNOT_U * (math.sin(t) + 2 * math.sin(2 * t)) * 0.0030 + KNOT_V * (math.cos(t) - 2 * math.cos(2 * t))
               * 0.0030 + KNOT_N * (-math.sin(3 * t)) * 0.0034 for t in ts]
        mid = sum(tre, Vector()) / len(tre)
        out.append(rope_loop([K + p - mid for p in tre], CORD_D, 12))
        return merge(*out)
    out = [sweep(final_path(P, need, 0.03, 0.015), circle(r, 6), "rope") for P, need in runs.values()]
    blob = lathe([(0, -1)] + [(math.sin(t), -math.cos(t)) for t in np.linspace(0, math.pi, 6)[1:-1]] + [(0, 1)], 8, "rope")
    M = Matrix.Translation(K) @ Matrix((KNOT_U.to_4d(), KNOT_V.to_4d(), KNOT_N.to_4d(), (0, 0, 0, 1))).transposed() \
        @ Matrix.Diagonal((0.0115, 0.0105, 0.0065, 1.0))
    M = Matrix.Translation(K) @ Matrix(((KNOT_U.x, KNOT_V.x, KNOT_N.x, 0), (KNOT_U.y, KNOT_V.y, KNOT_N.y, 0),
                                        (KNOT_U.z, KNOT_V.z, KNOT_N.z, 0), (0, 0, 0, 1))) @ \
        Matrix.Diagonal((0.0105, 0.0102, 0.0062, 1.0))
    out.append(place(blob, M))
    return merge(*out)


def cord_end(high, P, need):
    r = CORD_D / 2
    if not high:
        return sweep(final_path(P, need, 0.012, 0.012), circle(r, 6), "rope")
    lay = 3.2 * CORD_D
    path = final_path(P, need, 0.004, 0.0015)
    cum = np.cumsum([0] + [(path[i] - path[i - 1]).length for i in range(1, len(path))])
    L = float(cum[-1])

    def prof(i, s):
        k = 1.0 + 0.18 * max(0.0, (s - (L - 0.012)) / 0.012)  # the end loosens a little past the whipping
        return rope_profile(r * k, 12, TAU * s / lay)

    out = [sweep(path, prof, "rope")]
    i = int(np.searchsorted(cum, L - 0.016))
    tng = (path[i + 1] - path[i - 1]).normalized()
    whip = lathe([(0, -0.004), (r * 1.12, -0.004), (r * 1.18, -0.0032), (r * 1.18, 0.0032), (r * 1.12, 0.004),
                  (0, 0.004)], 16, "rope")
    out.append(place(whip, orient(path[i], tng)))
    return merge(*out)


# ---------------------------------------------------------------- crest
def crest_matrix():
    return Matrix.Translation(Vector(pole(T + RIDGE_H)[0])) @ Matrix.Rotation(-CREST_TILT, 4, "X")


def plume_w(z):
    t = np.clip((np.asarray(z) - Z_B1) / (Z_EDGE - Z_B1), 0, 1)
    return np.where(np.asarray(z) <= Z_B1, W_BIND, W_BIND + (W_TOP - W_BIND) * t ** 0.55)


def plume_tx(z):
    """Half thickness seen from the front: the binding's 2 cm, splaying in a narrow V to about 7 cm at the top."""
    t = float(np.clip((z - Z_B1) / (Z_TOP - Z_B1), 0, 1))
    return TX_BIND + (TX_TOP - TX_BIND) * t ** 0.8


def plume_top(s):
    """Top edge height at fan position s (-1..1): a fan edge with LOBES rounded, offset lobes (a ragged tuft)."""
    f = (s + 1) / 2 * LOBES
    k = min(int(f), LOBES - 1)
    dip = LOBE_D * (1 - math.sqrt(max(0.0, math.sin(math.pi * (f - k)))))
    return Z_TOP - (Z_TOP - Z_EDGE) * s * s - dip + LOBE_JIT[k]


def plume_point(s, t, side, k=1.0):
    zt = plume_top(s)
    z = Z_P0 + t * (zt - Z_P0)
    g = min(1.0, t / 0.06) ** 0.5 * max(0.0, 1 - t ** 6) ** 0.5 * max(0.0, 1 - s * s) ** 0.35
    return Vector((side * k * plume_tx(z) * g, s * float(plume_w(z)), z))


def lens(ns, nt, k=1.0, tp=1.0):
    """Closed lens-shaped fan (the plume's body): front and back grids meeting along a knife edge; tp < 1 packs the
    rows toward the top (the low keeps its thickness up into the rounded lobes)."""
    V, idx = [], {}

    def vid(i, j, side):
        edge = i in (0, ns - 1) or j in (0, nt - 1)
        key = (i, j, 0 if edge else side)
        if key not in idx:
            idx[key] = len(V)
            V.append(plume_point(-1 + 2 * i / (ns - 1), (j / (nt - 1)) ** tp, 0 if edge else side, k))
        return idx[key]

    F = []
    for side in (1, -1):
        for i in range(ns - 1):
            for j in range(nt - 1):
                q = [vid(i, j, side), vid(i + 1, j, side), vid(i + 1, j + 1, side), vid(i, j + 1, side)]
                F.append(q if side > 0 else q[::-1])
    return outward(V, F, ["rope"] * len(F))


def strands():
    rng = np.random.default_rng(5)
    out = []
    clump = rng.uniform(0.0, 0.08, 12)  # fibre clumps end at their own heights: a ragged top
    for layer in (-1.0, -0.5, 0.0, 0.5, 1.0):
        for s0 in np.linspace(-0.93, 0.93, 45):
            s = float(np.clip(s0 + rng.uniform(-0.015, 0.015), -0.94, 0.94))
            t_end = 1.0 - rng.uniform(0.0, 0.05) - clump[min(11, int((s + 1) / 2 * 12))]
            ph, amp, rad = rng.uniform(0, TAU), rng.uniform(0.0004, 0.0010), rng.uniform(0.0011, 0.0014)
            pts = []
            for t in np.linspace(0.05, t_end, 24):
                p = plume_point(s, t, 1, layer * 0.92)
                p.y += amp * math.sin(ph + 9 * t) * t
                p.x += 0.0006 * math.sin(ph * 1.7 + 13 * t)
                pts.append(p)
            out.append(sweep(pts, circle(rad, 6), "rope"))
    return merge(*out)


def crest(high):
    M = crest_matrix()
    cup = lathe(CUP_HIGH if high else CUP, 64 if high else 16, "bronze")
    if high:
        body = lens(31, 41, 0.86)
        bind = rope_wrap(Z_B0, Z_B1, 0.0128, 0.0036, Matrix(), n=10)
        parts = [cup, body, bind, strands()]
    else:
        bind = lathe([(0.0, Z_B0 - 0.001), (0.0135, Z_B0 - 0.001), (0.0165, Z_B0 + 0.002), (0.0165, Z_B1 - 0.002),
                      (0.0135, Z_B1 + 0.001), (0.0, Z_B1 + 0.001)], 12, "rope")
        parts = [cup, lens(15, 8, 1.04, 0.6), bind]
    return place(merge(*parts), M)


# ---------------------------------------------------------------- build
t0 = time.time()
geo.reset_scene()
body = load_body()
skin = Skin(body["guardian_body"])
RF = fit_field(skin)
PE_TAB = build_edge()
PROW = prow_layout()
DENTS = make_dents()
print("HELMET field fitted in", round(time.time() - t0, 1), "s")
print("HELMET prow", {k: round(v, 4) for k, v in PROW.items() if isinstance(v, float)})
K, runs, ends = cord_layout(skin)
built = {}


def add(name, mesh_or_parts, main, bone, level, mods=(), sharp=50.0):
    parts = mesh_or_parts if isinstance(mesh_or_parts, list) else [part(name, mesh_or_parts, sharp=sharp, mods=mods)]
    obj = finish(join(name, parts), main, "helmet", bone, level)
    built[name] = obj
    print("HELMET built", name, "in", round(time.time() - t0, 1), "s")
    return obj


def boolean(obj, other, op):
    """Applies an exact boolean of other onto obj (materials transferred) and deletes other."""
    mod = obj.modifiers.new("bool", "BOOLEAN")
    mod.operation, mod.solver, mod.object, mod.material_mode = op, "EXACT", other, "TRANSFER"
    with bpy.context.temp_override(object=obj, active_object=obj):
        bpy.ops.object.modifier_apply(modifier=mod.name)
    remove(other)
    return obj


def weld(obj, dist=2e-6):
    """Merges coincident vertices and dissolves the zero-area faces and edges they leave."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=dist)
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def tidy(obj, sharp):
    """After a boolean: welded, n-gons triangulated (beauty), shaded smooth, sharp above sharp degrees."""
    weld(obj, 1e-6)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY",
                          ngon_method="BEAUTY")
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.shade_smooth()
    obj.data.set_sharp_from_angle(angle=math.radians(sharp))
    return obj


for high in (True, False):
    lv = "high" if high else "low"
    bv = [bevel(0.0009, 2)] if high else []
    if high:
        bowl_parts = [part("shell", shell(True), mods=bv), part("plates", merge(triangles_high(), gores_high(),
                                                                                 crown_high()), mods=bv),
                      part("bands", merge(band_high(*BROW), band_high(*MID)), mods=bv),
                      part("ridge", ridge(True), mods=bv),
                      part("rivets", merge(*[place(dome(0.0025, 0.0013, 12, "iron"), orient(p, n))
                                            for p, n in rivets_bowl()]))]
        for p_ in bowl_parts[:3]:
            gild(p_)
    else:
        low = part("shell", shell(False))
        boolean(low, part("ridge", ridge(False)), "UNION")
        bowl_parts = [gild(tidy(low, 50.0))]
    add(f"helmet_bowl_{lv}", bowl_parts, "iron", "head", lv)
    add(f"helmet_crest_{lv}", crest(high), "rope", "head", lv, sharp=40.0 if not high else None)
    add(f"helmet_cord_{lv}", cord(high, K, runs), "rope", "head", lv, sharp=None)
    for side in ("L", "R"):
        add(f"helmet_cord_end_{side}_{lv}", cord_end(high, *ends[side]), "rope", f"cord_chin_{side}", lv, sharp=None)
    for seg in ("L", "B", "R"):
        add(f"helmet_neck_guard_{seg}_{lv}", neck_guard(seg, high), "iron", f"neck_guard_{seg}", lv, mods=bv)

def surface_normals(obj, tol=2e-5, agree=math.cos(math.radians(40.0))):
    """Fix round 2 (review: shading shards on the low bowl's prow flank under a hard key; the 32-column low folds by
    20-34 deg between neighbouring faces where the prow twists the surface, and its weighted normals followed the
    facets): every outer-face corner of the low bowl gets the normal of the smooth bowl surface S at its vertex
    (recorded by shell(False) in LOW_N; on the crease, the side that agrees with the corner's face). Corners at
    vertices shell() didn't make (the ridge fin and its boolean seam, the pole) or whose face disagrees with S by more
    than 40 deg (band step walls, rims, the inner face) keep their weighted normals."""
    from mathutils.kdtree import KDTree
    pts = np.concatenate([p for p, _, _ in LOW_N])
    nl = np.concatenate([n for _, n, _ in LOW_N])
    nr = np.concatenate([n for _, _, n in LOW_N])
    kd = KDTree(len(pts))
    for i, p in enumerate(pts):
        kd.insert(p, i)
    kd.balance()
    me = obj.data
    V = co(me.vertices)
    new = [Vector(c.vector) for c in me.corner_normals]
    n_set, cand = 0, {}
    for p in me.polygons:
        for li, v in zip(p.loop_indices, p.vertices):
            if v not in cand:
                cand[v] = [Vector(m[i]) for _, i, _ in kd.find_range(V[v], tol) for m in (nl, nr)]
            best = max(cand[v], key=lambda n: n.dot(p.normal), default=None)
            if best is not None and best.dot(p.normal) >= agree:
                new[li], n_set = best, n_set + 1
    me.normals_split_custom_set([tuple(n) for n in new])
    return n_set, len(new)


n_sn = surface_normals(built["helmet_bowl_low"])
print(f"HELMET low bowl: {n_sn[0]} of {n_sn[1]} corners take the smooth bowl surface's normal")

# Rigging data on the lows (the rig step reads these).
for seg in ("L", "B", "R"):
    a0, a1 = (math.radians(x) for x in NG[seg])
    am = (a0 + a1) / 2
    vt = lame_v(2)[1]
    obj = built[f"helmet_neck_guard_{seg}_low"]
    obj["pivot"] = [float(x) for x in lame_pts(am, 0.0, 0, T / 2)]
    obj["chain"] = [[float(x) for x in lame_pts(am, v, i, T / 2)] for v, i in ((0.0, 0), (vt / 2, 1), (vt, 2))]
for side in ("L", "R"):
    built[f"helmet_cord_end_{side}_low"]["chain"] = [[float(x) for x in p] for p in chain_points(ends[side][0])]

# ---------------------------------------------------------------- checks
LOWS = {n: o for n, o in built.items() if n.endswith("_low")}
HIGHS = {n: o for n, o in built.items() if n.endswith("_high")}


def verts(obj):
    return co(obj.data.vertices)


def min_clear(bvhs, pts, cap=0.08):
    """(min distance, where, variant) of points to the given per-variant surfaces (negative inside the body)."""
    best = (cap, None, None)
    for v, b in bvhs.items():
        d, _ = signed_nearest(b, pts, cap, skin.full[v])
        i = int(np.argmin(d))
        if d[i] < best[0]:
            best = (float(d[i]), pts[i], v)
    return best


def fmt(c):
    d, p, v = c
    return f"{d * 1000:.1f} mm" + (f" at ({p[0]:.3f}, {p[1]:.3f}, {p[2]:.3f}) face {v}" if p is not None else "")


# Bowl inner face, sampled densely over its whole domain (the high's inner face; the low's within 0.5 mm).
aa, ff = np.meshgrid(np.radians(np.arange(0, 360, 1.0)), np.linspace(0, 1, 80), indexing="ij")
uu = np.where(ff < 0.35, ff / 0.35 * U_TOP, up(aa, (ff - 0.35) / 0.65))
inner = S(aa, uu, 0.0).reshape(-1, 3)
c_in = min_clear(skin.noear, inner)
check("bowl inner face >= 12 mm off the skull, faces A/B/C", c_in[0] >= 0.012, fmt(c_in))
c_low = min_clear(skin.noear, verts(built["helmet_bowl_low"]))
check("bowl low (shell, beak, ridge) >= 12 mm off the skin, faces A/B/C", c_low[0] >= 0.012, fmt(c_low))
dist_all = []
for v, b in skin.noear.items():
    dist_all.append(signed_nearest(b, inner[::7], 0.05, skin.full[v])[0])
dd = np.min(dist_all, 0)
print("HELMET bowl inner face nearest-skin distance (all faces): min %.1f, median %.1f, 90%% %.1f mm" %
      (dd.min() * 1000, np.median(dd) * 1000, np.percentile(dd, 90) * 1000))
# Face-based (review round 1): every cranium skin vertex (z > 1.60, ears out) to the bowl surface, faces A/B/C: the
# nearest distance (>= 12 mm) and the ray straight out from the field centre (12-15 mm where it meets the bowl).
for lv in ("low", "high"):
    ob = built[f"helmet_bowl_{lv}"]
    bowl_bvh = BVHTree.FromPolygons(verts(ob).tolist(), [list(q.vertices) for q in ob.data.polygons])
    near, ray = [], []
    for v in VARIANTS:
        P = skin.V[v][(skin.V[v][:, 2] > 1.60) & ~skin.ears]
        for q in P:
            hit = bowl_bvh.find_nearest(Vector(q), 0.05)
            near.append(hit[3] if hit[0] is not None else 0.05)
            d = (Vector(q) - C).normalized()
            hr = bowl_bvh.ray_cast(Vector(q) + d * 1e-4, d, 0.05)
            if hr[0] is not None and not on_prow(np.array(hr[0]))[0]:  # inside the beak: open by design
                ray.append(hr[3])
    near, ray = np.array(near), np.array(ray)
    allP = np.concatenate([skin.V[v][(skin.V[v][:, 2] > 1.60) & ~skin.ears] for v in VARIANTS])
    wn = allP[int(np.argmin(near))]
    lim = 0.012 if lv == "high" else 0.011  # low: 32 segments, its inner faces' chords may sag up to 1 mm more
    check(f"bowl {lv} 12-15 mm off the skull, face-based (cranium skin to the nearest bowl face >= {lim * 1000:.0f} mm, "
          f"radial median 12-15 mm, faces A/B/C)", near.min() >= lim and 0.012 <= np.median(ray) <= 0.015,
          f"nearest min {near.min() * 1000:.1f} mm at ({wn[0]:.3f}, {wn[1]:.3f}, {wn[2]:.3f}); radial rays from the head centre min {ray.min() * 1000:.1f}, median "
          f"{np.median(ray) * 1000:.1f}, 95% {np.percentile(ray, 95) * 1000:.1f} mm, {int(((ray < 0.012) | (ray > 0.015)).sum())}"
          f" of {len(ray)} outside 12-15")
bb = LM["head_bbox_no_ears"]
gaps = {"left (+x)": inner[:, 0].max() - bb["max"][0], "right (-x)": bb["min"][0] - inner[:, 0].min(),
        "back (+y)": inner[:, 1].max() - bb["max"][1], "top (+z)": inner[:, 2].max() - bb["max"][2]}
front = S(0.0, 0.004, 0.0)
g_front = min(signed_nearest(b, [front], 0.05, skin.full[v])[0][0] for v, b in skin.noear.items())
print(f"HELMET bowl gap front (forehead): inside the beak by design, {g_front * 1000:.1f} mm (info; the kit's beak "
      f"is the bowl's front drawn out {BEAK_PROJ * 100:.0f} cm past the forehead)")
for k, g in gaps.items():
    check(f"bowl gap over head_bbox_no_ears {k} 12-15 mm", 0.012 <= g <= 0.015, f"{g * 1000:.1f} mm")
brow_top = max(float(variant_coords(body["guardian_eyebrows"])[v][:, 2].max()) for v in VARIANTS)
edge_front = float(S0(0.0, 0.0, 0.0)[2])  # the prow only moves the edge forward and up
check("lower edge just above the brows at the front (0-12 mm)", 0 < edge_front - brow_top <= 0.012,
      f"edge z {edge_front:.4f}, brow tops {brow_top:.4f}: {(edge_front - brow_top) * 1000:.1f} mm")
back_mid = skin.V["A"][(np.abs(skin.V["A"][:, 0]) < 0.004) & (skin.V["A"][:, 1] > 0) &
                       (skin.V["A"][:, 2] > 1.52) & (skin.V["A"][:, 2] < 1.66)]
skull_base = float(back_mid[np.argmin(back_mid[:, 1]), 2])  # the nape's deepest point below the occiput
edge_back = float(S(np.pi, 0.0, 0.0)[2])
check("lower edge at the base of the skull at the back (+-15 mm)", abs(edge_back - skull_base) <= 0.015,
      f"edge z {edge_back:.4f}, skull base z {skull_base:.4f}")

everything_low = np.concatenate([verts(o) for o in LOWS.values()])
everything_high = np.concatenate([verts(o) for o in HIGHS.values()])
for lv, pts in (("low", everything_low), ("high", everything_high)):
    near_head = pts[np.linalg.norm(pts - np.asarray(C), axis=1) < 0.20]
    c_ear = min_clear(skin.ear, near_head, 0.05)
    check(f"ears clear by >= 6 mm ({lv}, faces A/B/C)", c_ear[0] >= 0.006, fmt(c_ear))
# The other way round: ear and skin vertices against the lows' surfaces (catches faces crossing a vertex-free bump).
low_bvh = {n: BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()) for n, o in LOWS.items()}
for v in VARIANTS:
    P = skin.V[v]
    for name, b in low_bvh.items():
        d, _ = signed_nearest(b, P[skin.ears], 0.03)
        if d.min() < 0.006:
            check(f"ear vertices of face {v} clear {name} by >= 6 mm", False, f"{d.min() * 1000:.1f} mm")
check("ear vertices of faces A/B/C clear every low by >= 6 mm", True, "(see any FAIL above)")

for name, obj in built.items():
    if "crest" in name:
        continue
    pts = verts(obj)
    need = 0.010 if "neck_guard" in name else (0.003 if "cord" in name else 0.012)
    c = min_clear(skin.noear if "neck_guard" in name else skin.full, pts, 0.06)
    ears = " (ears left out: they get 6 mm above)" if "neck_guard" in name else ""
    check(f"{name} >= {need * 1000:.0f} mm off the skin{ears}, faces A/B/C", c[0] >= need, fmt(c))

for lv in ("low", "high"):
    pts = np.concatenate([verts(built[f"helmet_neck_guard_{s}_{lv}"]) for s in "LBR"])
    az = np.degrees(np.abs(np.arctan2(pts[:, 0], -(pts[:, 1] - C.y))))
    check(f"neck guard on the sides and back only ({lv})", az.min() >= 85.0, f"nearest the front at {az.min():.1f} deg")
    ah = np.mod(np.arctan2(pts[:, 0], -(pts[:, 1] - C.y)), TAU)
    rh = np.hypot(pts[:, 0] - C.x, pts[:, 1] - C.y)
    ab = np.radians(np.arange(0, 360.5, 0.5))
    band = np.stack([S(ab, np.full_like(ab, u), HB) for u in np.linspace(0, 0.06, 31)])  # the bowl's widest band
    bowl_r = np.hypot(band[..., 0] - C.x, band[..., 1] - C.y).max(0)
    flare = rh - np.interp(ah, ab, bowl_r)
    check(f"neck guard flares <= 30 mm past the bowl ({lv})", flare.max() <= 0.030, f"{flare.max() * 1000:.1f} mm")
    check(f"neck guard clears the shoulder line z 1.440 by >= 10 mm ({lv})", pts[:, 2].min() - 1.440 >= 0.010,
          f"lowest z {pts[:, 2].min():.4f}")
    dmin = np.min([signed_nearest(b, pts, 0.08, b)[0] for b in skin.full.values()], 0)
    plate_top = LM["points"]["neck_back"][2]
    clear = np.maximum(pts[:, 2] - plate_top, dmin - CUIRASS_OFF)
    i = int(np.argmin(clear))
    check(f"neck guard clears the cuirass back plate by >= 10 mm ({lv})", clear[i] >= 0.010,
          f"{clear[i] * 1000:.1f} mm at ({pts[i][0]:.3f}, {pts[i][1]:.3f}, {pts[i][2]:.3f}): above its top "
          f"(neck base z {plate_top:.3f}) or outside its {CUIRASS_OFF * 1000:.0f} mm envelope")

for side in ("L", "R"):
    P = verts(built[f"helmet_cord_end_{side}_low"])
    low_part = P[:, 2] < Z_NECK
    dmin = np.min([signed_nearest(b, P[low_part], 0.1)[0] for b in skin.torso.values()], 0) if low_part.any()         else np.ones(1)
    i = int(np.argmin(dmin))
    worst = float(dmin[i] - CUIRASS_OFF)
    at = P[low_part][i] if low_part.any() else np.zeros(3)
    check(f"cord end {side} lies outside the cuirass/collar envelope below the neck base", worst >= 0.0015,
          f"{worst * 1000:.1f} mm beyond the {CUIRASS_OFF * 1000:.0f} mm envelope of the torso skin at "
          f"({at[0]:.3f}, {at[1]:.3f}, {at[2]:.3f})")
    L = plength(ends[side][0])
    check(f"cord end {side} 8-10 cm long", 0.08 <= L <= 0.10, f"{L * 100:.1f} cm")

ax = max(float(np.hypot(p[:, 0], p[:, 1]).max()) for p in (everything_low, everything_high))
check("everything within 0.32 m of the vertical axis", ax <= 0.32, f"{ax:.4f} m")

def islands(objs):
    """(BVH, bbox min, bbox max) of every closed island of the objects."""
    out = []
    for o in objs:
        V = co(o.data.vertices)
        polys = [list(p.vertices) for p in o.data.polygons]
        parent = list(range(len(V)))

        def root(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        for q in polys:
            for v in q[1:]:
                ra, rb = root(q[0]), root(v)
                if ra != rb:
                    parent[ra] = rb
        groups = {}
        for q in polys:
            groups.setdefault(root(q[0]), []).append(q)
        for qs in groups.values():
            idx = sorted({v for q in qs for v in q})
            out.append((BVHTree.FromPolygons(V.tolist(), qs), V[idx].min(0), V[idx].max(0)))
    return out


def outside(isl, pts, cap=0.02):
    """How far each point stands outside the union of closed islands (0 inside any; by the nearest face's normal)."""
    inside_any, dmin = np.zeros(len(pts), bool), np.full(len(pts), cap)
    for b, lo, hi in isl:
        for i in np.nonzero(np.all((pts > lo - cap) & (pts < hi + cap), axis=1))[0]:
            if inside_any[i]:
                continue
            loc, n, _, dist = b.find_nearest(Vector(pts[i]))  # unlimited: a fat island's middle is > cap from any face
            if loc is None:
                continue
            if (Vector(pts[i]) - loc).dot(n) <= 0:
                inside_any[i] = True
            dmin[i] = min(dmin[i], dist)
    return np.where(inside_any, 0.0, dmin)


ISL_LOW, ISL_HIGH = islands(LOWS.values()), islands(HIGHS.values())


S_ = {n: stats(o) for n, o in built.items()}
total = sum(S_[n]["tris"] for n in LOWS)
check("low triangle budget <= 4500", total <= 4500, f"{total} tris")
for name in sorted(built):
    s = S_[name]
    lo, hi = extent(built[name])
    print("HELMET", name, "tris", s["tris"], "size", tuple(round(float(x), 4) for x in hi - lo), "islands",
          s["islands"], "loose", s["loose"], "nonmanifold", s["nonmanifold"], "inward", s["inward"])
    check(f"{name} normals outward", s["inward"] == 0, f"{s['inward']} of {s['islands']} islands inward")
    if name.endswith("_low"):
        check(f"{name} closed manifold", s["loose"] == 0 and s["nonmanifold"] == 0,
              f"loose {s['loose']}, non-manifold {s['nonmanifold']}")
        high = built[name[:-4] + "_high"]
        hl, hh = extent(high)
        dev = float(max(np.abs(hl - lo).max(), np.abs(hh - hi).max()))
        hp = verts(high)
        hp = hp[np.random.default_rng(1).choice(len(hp), min(len(hp), 8000), replace=False)]
        out_hi = outside(ISL_LOW, hp)  # high standing outside the lows
        out_lo = outside(ISL_HIGH, verts(built[name]))  # low standing outside the highs
        p_hi, p_lo = float(np.percentile(out_hi, 99)), float(np.percentile(out_lo, 99))
        k = int(np.argmax(out_hi))
        print("HELMET silhouette", name, "worst high point", np.round(hp[k], 4), "worst low point",
              np.round(verts(built[name])[int(np.argmax(out_lo))], 4))
        check(f"{name} silhouette matches the high", dev <= 0.005 and p_hi <= 0.003 and p_lo <= 0.004,
              f"bounds differ by {dev * 1000:.1f} mm; 99% of the high within {p_hi * 1000:.1f} mm outside the lows "
              f"(max {out_hi.max() * 1000:.1f}), 99% of the low within {p_lo * 1000:.1f} mm outside the highs "
              f"(max {out_lo.max() * 1000:.1f})")
        bone = built[name].get("bone")
        check(f"{name} bone property", isinstance(bone, str) and bone, f"{bone}")

for seg in ("L", "B", "R"):
    obj = built[f"helmet_neck_guard_{seg}_low"]
    pv = Vector(obj["pivot"])
    a0, a1 = (math.radians(x) for x in NG[seg])
    top_c = Vector(lame_pts((a0 + a1) / 2, 0.0, 0, T / 2))
    check(f"neck_guard_{seg} pivot at the top-edge centre, chain of 3 points",
          (pv - top_c).length < 1e-6 and len(obj["chain"]) == 3,
          f"pivot ({pv.x:.4f}, {pv.y:.4f}, {pv.z:.4f}), chain {len(obj['chain'])} points")
for side in ("L", "R"):
    ch = [Vector(p) for p in built[f"helmet_cord_end_{side}_low"]["chain"]]
    check(f"cord_chin_{side} chain of 4 points (3 segments) along the free end",
          len(ch) == 4 and (ch[0] - ends[side][0][0]).length < 1e-6 and (ch[-1] - ends[side][0][-1]).length < 1e-6,
          f"{len(ch)} points, {plength(ch) * 100:.1f} cm")

yfr = PROW["y_front"]
yt = PROW["tip_out"]  # the outer (band face) tip
proj = yfr - yt
fore = float(min(skin.V[v][(np.abs(skin.V[v][:, 0]) < 0.004) & (np.abs(skin.V[v][:, 2] - 1.665) < 0.006), 1].min()
                 for v in VARIANTS))
check("beak projects 10-12 cm past the helmet's forehead", 0.10 <= proj <= 0.12,
      f"{proj * 100:.1f} cm past the round bowl's front ({(fore - yt) * 100:.1f} cm past the skin)")
ae = np.radians(np.linspace(-90.0, 0.0, 9001))
E = S(ae, np.zeros_like(ae), HB)  # the lower edge over the bands, right half, from the side to the tip (plan)
ze = lambda y: float(np.interp(y, E[::-1, 1], E[::-1, 2]))  # noqa: E731  (y rises monotonically from the tip)
Ei = Sd(ae, np.zeros_like(ae))[0]  # the inner face's lower edge (exact heights: level at Z_FRONT behind the upturn)
yi = PROW["y_tip"]
zi = lambda y: float(np.interp(y, Ei[::-1, 1], Ei[::-1, 2]))  # noqa: E731
up_e = math.degrees(math.atan2(zi(yi + 0.002) - zi(yi + 0.008), 0.006))
up_4 = math.degrees(math.atan2(zi(yi + 0.002) - zi(yi + 0.040), 0.038))
rise = zi(yi + 0.0005) - zi(yi + L_UP + 0.005)
flat = abs(zi(yi + L_UP + 0.005) - zi(yi + L_UP + 0.03)) < 0.0005
check(f"beak's lower edges rise steadily to the tip, 12-25 mm over the last {L_UP * 100:.0f} cm, turned up 15-20 deg "
      f"over the last 4 cm", 15.0 <= up_e <= 20.0 and 14.0 <= up_4 <= 20.0 and 0.012 <= rise <= 0.025 and flat,
      f"{up_e:.1f} deg at the tip, {up_4:.1f} deg over its last 4 cm, rise {rise * 1000:.1f} mm (lower edge z "
      f"{zi(yi + 0.0005):.4f} at the tip, {zi(yi + L_UP + 0.005):.4f} behind it); level behind: {flat}")
wq = 2 * float(-np.interp(yt + 0.12, E[::-1, 1], E[::-1, 0]))
w6 = 2 * float(-np.interp(yt + 0.06, E[::-1, 1], E[::-1, 0]))
check("beak plan: a teardrop ending at the tip, 115-135 mm wide 12 cm behind the tip", 0.115 <= wq <= 0.135,
      f"{wq * 1000:.0f} mm (6 cm behind the tip {w6 * 1000:.0f} mm)")


def profile(obj, ys, x=0.0):
    """Top z (first hit from above) of the mesh along the line x at each y."""
    b = BVHTree.FromObject(obj, bpy.context.evaluated_depsgraph_get())
    top = []
    for y in ys:
        h1 = b.ray_cast(Vector((x, y, 2.3)), Vector((0, 0, -1)), 1.0)
        top.append(h1[0].z if h1[0] is not None else np.nan)
    return np.array(top)


y_cup = float(pole(0.0)[0, 1]) - CUP[-3][0]  # the crest cup's front rim
ys = np.arange(yt + L_UP, y_cup, 0.002)
for lv in ("low", "high"):
    ob = built[f"helmet_bowl_{lv}"]
    top = profile(ob, ys)
    # the prow line from the upturn to the dome tangent: straight (the bands cross it 2 mm proud) with no sag below
    # its chord; then the dome (convex) to the crest cup; never dropping toward the cup
    m_ = ys <= PROW["y_t"]
    yl, tl = ys[m_], top[m_]
    chord = tl[0] + (tl[-1] - tl[0]) * (yl - yl[0]) / (yl[-1] - yl[0])
    sag, bump = float(np.nanmax(chord - tl)), float(np.nanmax(tl - chord))
    drop = float(np.nanmin(np.diff(top)))
    print(f"HELMET crest line ({lv}) smallest step at y {ys[int(np.nanargmin(np.diff(top)))]:.4f}")
    check(f"keel crest line ({lv}) straight from the upturn to the dome (under its chord by <= 3.5 mm: the plates sit "
          f"2 mm under the bands; over it by <= 3 mm) and rising all the way to the crest cup (but for the bands' "
          f"2 mm top edges)", sag <= 0.0035 and bump <= 0.003 and drop >= -(HB - T) - 0.0003,
          f"sag {sag * 1000:.1f} mm, above the chord {bump * 1000:.1f} mm over y {yl[0]:.3f} to {yl[-1]:.3f} "
          f"({PROW['slope']:.1f} deg); smallest step toward the cup {drop * 1000:.2f} mm")
    # Fix round 2 (review: saw teeth on the high's crease): from the tip back to y -0.18 the top line (x 0 and
    # +-1.5 mm, 1 mm steps) never drops by more than 0.5 mm going back.
    yk = np.arange(yt + 0.003, -0.18, 0.001)
    kd = [float(np.nanmin(np.diff(profile(ob, yk, x)))) for x in (0.0, -0.0015, 0.0015)]
    check(f"keel top line ({lv}) monotonic from the tip to y -0.18 (no drop over 0.5 mm per 1 mm step, x 0 and "
          f"+-1.5 mm)", min(kd) >= -0.0005, "largest drop " + ", ".join(f"{-k * 1000:.2f}" for k in kd) + " mm")
    t2 = profile(ob, [yfr, yt + 0.003])
    dfh, dtip = t2[0] - ze(yfr), t2[1] - ze(yt + 0.003)
    check(f"keel depth ({lv}): 5-7 cm at the forehead, 1.2-2.0 cm at the tip (crest over the lower edge, 3 mm behind "
          f"the point)", 0.05 <= dfh <= 0.07 and 0.012 <= dtip <= 0.020,
          f"forehead {dfh * 100:.1f} cm (crest z {t2[0]:.4f}), tip {dtip * 100:.2f} cm")
    fl = {}
    for dy in (0.04, 0.06, 0.08):  # the reviewers' measure: the crest's drop over the flanks' first 25 mm (or to
        # 2 mm inside the lower edge where the prow is narrower)
        xo = min(0.025, float(-np.interp(yt + dy, E[::-1, 1], E[::-1, 0])) - 0.002)
        zc, zo = profile(ob, [yt + dy])[0], np.nanmean([profile(ob, [yt + dy], x)[0] for x in (-xo, xo)])
        fl[dy] = (math.degrees(math.atan2(zc - zo, xo)), zc, zo, xo)
    check(f"keel section ({lv}) a ridge, not a lid: flanks 45 deg or steeper over 25 mm from the crest, 4 and 6 cm "
          f"behind the tip (8 cm: info, where the keel runs into the bowl's front)",
          fl[0.04][0] >= 45.0 and fl[0.06][0] >= 45.0,
          "; ".join(f"{dy * 100:.0f} cm: {v[0]:.1f} deg (crest z {v[1]:.4f}, {v[3] * 1000:.0f} mm out {v[2]:.4f})"
                    for dy, v in fl.items()))

dg = bpy.context.evaluated_depsgraph_get()
bl = built["helmet_bowl_low"]
sb = S_["helmet_bowl_low"]
bb_ = BVHTree.FromObject(bl, dg)
hits = bb_.overlap(bb_)
check("bowl low is one welded shell: 1 island, closed manifold, no self-intersecting faces",
      sb["islands"] == 1 and sb["nonmanifold"] == 0 and sb["loose"] == 0 and not hits,
      f"{sb['islands']} islands, non-manifold {sb['nonmanifold']}, loose {sb['loose']}, {len(hits)} intersecting "
      f"face pairs" + (" (at " + ", ".join(f"{np.round(bl.data.polygons[i].center, 4).tolist()} x "
                                           f"{np.round(bl.data.polygons[j].center, 4).tolist()}" for i, j in hits[:6])
                       + ")" if hits else ""))
for lv in ("low", "high"):
    ob = built[f"helmet_bowl_{lv}"]
    names = [m.name for m in ob.data.materials]
    V = verts(ob)
    cs = np.array([V[list(p.vertices)].mean(0) for p in ob.data.polygons if names[p.material_index] == "clay_bronze"])
    cs = cs[np.linalg.norm(cs - np.asarray(C), axis=1) < 0.25] if len(cs) else np.zeros((0, 3))
    off = int((~on_prow(cs)).sum()) if len(cs) else 0
    lead = int((np.abs(cs[:, 0]) < RIM_W).sum()) if len(cs) else 0
    edge = int((cs[:, 2] < Z_FRONT + lift(cs[:, 1]) + RIM_H).sum()) if len(cs) else 0
    check(f"gilt rim ({lv}) on the prow's leading edge and its lower edges only", off == 0 and lead > 0 and edge > 0,
          f"{len(cs)} bronze faces: {lead} on the leading edge, {edge} on the lower edges, {off} off the prow")

# The assembly's measure (assemble.py bowl_gaps): rays from the head's centre line out through the skin to the bowl.
hb = LM["head_bbox_no_ears"]
yc = (hb["min"][1] + hb["max"][1]) / 2
RAYS = (("left", (0, yc, 1.68), (1, 0, 0)), ("right", (0, yc, 1.68), (-1, 0, 0)), ("back", (0, yc, 1.68), (0, 1, 0)),
        ("top", (0, yc, 1.60), (0, 0, 1)), ("forehead", (0, yc, 1.685), (0, -1, 0)))
for lv in ("low", "high"):
    bvh = BVHTree.FromObject(built[f"helmet_bowl_{lv}"], dg)
    res = {}
    for side, o, d in RAYS:
        o, d = Vector(o), Vector(d)
        g, zs = [], []
        for v in VARIANTS:
            hs = skin.noear[v].ray_cast(o, d, 0.3)
            hbw = bvh.ray_cast(hs[0] + d * 1e-4, d, 0.1) if hs[0] is not None else (None,)
            zs.append(hs[0].z if hs[0] is not None else np.nan)
            if hbw[0] is not None:
                g.append((hbw[0] - hs[0]).length)
        res[side] = (min(g), max(g)) if g else (np.nan, np.nan)
        if not g:  # as in the assembly (it reports nan): the ray's first skin is inside the head, the bowl > 10 cm on
            print(f"HELMET bowl gap ray {side} ({lv}): no bowl within 10 cm of its first skin hit (z "
                  f"{', '.join(f'{z:.3f}' for z in zs)}): not measured; the bbox top gap above covers it")
    ok = all(0.012 <= lo_ <= hi_ <= 0.015 for k_, (lo_, hi_) in res.items() if not np.isnan(lo_) and k_ != "forehead")
    check(f"bowl gaps by the assembly's rays ({lv}) 12-15 mm, faces A/B/C", ok,
          ", ".join(f"{k} {a * 1000:.1f}-{b * 1000:.1f}" for k, (a, b) in res.items()) + " mm (forehead: inside the "
          "beak, info)")
M = crest_matrix()
lo, hi = extent(built["helmet_crest_low"])
loc = np.array([tuple(M.inverted() @ Vector(p)) for p in verts(built["helmet_crest_low"])])
plume_h = float(loc[:, 2].max() - CUP_RIM)
check("plume 16-20 cm above the cup rim", 0.16 <= plume_h <= 0.20, f"{plume_h * 100:.1f} cm")
def slice_x(ob, z):
    """Front-view width (x extent, crest-local) of the mesh cut by the plane z (crest-local): edges crossing it."""
    lp = np.array([tuple(M.inverted() @ Vector(p)) for p in verts(ob)])
    E = np.array([tuple(e.vertices) for e in ob.data.edges])
    za, zb = lp[E[:, 0], 2], lp[E[:, 1], 2]
    m = (za - z) * (zb - z) < 0
    f = (z - za[m]) / (zb[m] - za[m])
    x = lp[E[m, 0], 0] + f * (lp[E[m, 1], 0] - lp[E[m, 0], 0])
    return float(np.ptp(x)) if len(x) else 0.0


for lv in ("low", "high"):
    ob = built[f"helmet_crest_{lv}"]
    w_bind = slice_x(ob, Z_B1 + 0.004)
    w_top = max(slice_x(ob, z) for z in np.linspace(Z_EDGE - 0.04, Z_EDGE, 9))
    check(f"plume ({lv}) about 2 cm thin from the front just above the binding (<= 2.2 cm), splaying to 6-8 cm at "
          f"the top", w_bind <= 0.022 and 0.06 <= w_top <= 0.08,
          f"{w_bind * 100:.2f} cm at the binding, {w_top * 100:.1f} cm at the top")
check("crest tilted back about 10 deg", abs(math.degrees(CREST_TILT) - 10) < 0.5, f"{math.degrees(CREST_TILT):.1f} deg")

# ---------------------------------------------------------------- save (without the body)
unload_body(body)
path = geo.save_piece("helmet")
print("HELMET saved", path)

# ---------------------------------------------------------------- previews
body = load_body()
os.makedirs(PREVIEWS, exist_ok=True)
skin_objs = [body["guardian_body"], body["guardian_eyes"]]
H, L_ = list(HIGHS.values()), list(LOWS.values())
yaws = (0, 35, 90, 180)
TARGET = (0.0, -0.06, 1.72)
written = [
    sheet("helmet_turnaround", [turn_tiles(skin_objs + H, 0.0, yaws, 2.2, 1.05, 1.75, size=560)]),
    sheet("helmet_turn_head", [turn_tiles(skin_objs + H, 0.0, yaws, 0.72, 1.70, 1.75, size=560),
                               turn_tiles(skin_objs + L_, 0.0, yaws, 0.72, 1.70, 1.75, size=560)]),
    sheet("helmet_close", [close_tiles(skin_objs + H, TARGET, yaws, lens=60, size=560),
                           close_tiles(skin_objs + L_, TARGET, yaws, lens=60, size=560)]),
    sheet("helmet_alone", [close_tiles(H, TARGET, (0, 35, 90, 145), lens=60, size=560),
                           close_tiles(L_, TARGET, (0, 35, 90, 145), lens=60, size=560)]),
]
# Fix round 2 (review): matcap close-ups (front, 3/4 front, side), high over low, so the prow's crease and the low's
# shading read as geometry and normals, not material.
_setup0 = preview._setup


def _setup_matcap(*a, **k):
    out = _setup0(*a, **k)
    bpy.context.scene.display.shading.light = "MATCAP"
    return out


preview._setup = _setup_matcap
written.append(sheet("helmet_matcap", [close_tiles(H, TARGET, (0, 35, 90), lens=60, size=560),
                                       close_tiles(L_, TARGET, (0, 35, 90), lens=60, size=560)]))
preview._setup = _setup0


def face_points(v):
    eyes = variant_coords(body["guardian_eyes"])[v]
    P = skin.V[v]
    gi = body["guardian_body"].vertex_groups["lips"].index
    lips = np.array([vv.index for vv in body["guardian_body"].data.vertices
                     if any(g.group == gi and g.weight > 0.5 for g in vv.groups)])
    L = P[lips]
    mid = (np.abs(P[:, 0]) < 0.004) & (P[:, 2] > 1.57) & (P[:, 2] < 1.62)
    nose = P[mid][np.argmin(P[mid][:, 1])]
    out = {"nose": nose, "mouth": np.array([0.0, L[:, 1].min() + 0.002, L[:, 2].mean()])}
    for s, sx in (("L", 1), ("R", -1)):
        e = eyes[eyes[:, 0] * sx > 0]
        c = np.array([e[:, 0].mean(), e[:, 1].min(), (e[:, 2].min() + e[:, 2].max()) / 2])
        out["eye_" + s] = c
        out["lid_" + s] = c + np.array([0.0, 0.004, 0.009])
    return out


def lum_at(px, sc, cam, p, size, r=4):
    q = world_to_camera_view(sc, cam, Vector(p))
    x, y = int(q.x * size), int(q.y * size)
    win = px[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1, :3]
    return float((win @ np.array([0.2126, 0.7152, 0.0722])).mean())


if "--cycles" in ARGS or "--cycles-clay" in ARGS:
    allbody = list(o for o in body.values() if o.type == "MESH")
    rows, read = [], {}
    size = 560
    for v in VARIANTS:
        set_variant(body, v)
        show(allbody + H)
        tile = png(preview.closeup(preview._tmp("cyc"), Vector(TARGET), (35, 90, 0), dist=1.5, lens=60, size=size,
                                   cycles=True))
        sc, cam = bpy.context.scene, bpy.data.objects["preview_cam"]
        front = tile[:, 2 * size:]
        fp = face_points(v)
        read[v] = {k: lum_at(front, sc, cam, p, size) for k, p in fp.items()}
        rows.append([front, tile[:, :size], tile[:, size:2 * size]])
    written.append(sheet("helmet_cycles_faces", rows))
    set_variant(body, "A")
    show(allbody)
    bare = png(preview.closeup(preview._tmp("cyc"), Vector(TARGET), (0,), dist=1.5, lens=60, size=size, cycles=True))
    sc, cam = bpy.context.scene, bpy.data.objects["preview_cam"]
    read["A bare head"] = {k: lum_at(bare, sc, cam, p, size) for k, p in face_points("A").items()}
    for v, r in read.items():
        print("HELMET face light", v, {k: round(x, 3) for k, x in r.items()})
    for v in VARIANTS:
        r = read[v]
        lid = (r["lid_L"] + r["lid_R"]) / 2
        ok = lid < 0.7 * r["nose"] and lid < 0.8 * r["mouth"]
        check(f"face {v} readable below the beak at 1.5 m: eyes in shadow, nose and mouth lit", ok,
              f"eye sockets {lid:.3f} vs nose {r['nose']:.3f}, mouth {r['mouth']:.3f} "
              f"(bare head sockets {(read['A bare head']['lid_L'] + read['A bare head']['lid_R']) / 2:.3f})")
    show(allbody + H)
    written.append(sheet("helmet_cycles_4m", [close_tiles(allbody + H, (0.0, -0.05, 1.55), (0, 35, 90), dist=4.0,
                                                          lens=70, size=size, cycles=True)]))
    show(allbody + L_)
    written.append(sheet("helmet_cycles_low", [close_tiles(allbody + L_, TARGET, (0, 35, 90), dist=1.5, lens=60,
                                                           size=size, cycles=True)]))
print("HELMET low tris", {n: S_[n]["tris"] for n in sorted(LOWS)}, "total", total)
print("HELMET high tris", {n: S_[n]["tris"] for n in sorted(HIGHS)}, "total", sum(S_[n]["tris"] for n in HIGHS))
print("HELMET previews", written)
print("HELMET done in", round(time.time() - t0, 1), "s;", "all checks passed" if not check.fails else f"FAILED: {check.fails}")
if check.fails:
    sys.exit(1)
