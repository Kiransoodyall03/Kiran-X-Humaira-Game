"""Builds the shield-bearer's bell skirt (kusazuri) in Blender 5.2: six rigid iron plates and the waist cord they are
laced onto, each as a high object (bevels, rivets, lame overlaps, lacing, hammer dents, U-section bronze hem: the bake
source and the clay-review render) and a low object (the game mesh), saved with geo.save_piece("skirt") to
_cache/work/pieces/skirt.blend.

    python -I source_art/characters/guardian/scripts/blender_run.py source_art/characters/guardian/scripts/build_skirt.py [cycles-clay] [profile]

("cycles-clay" or "cycles" without dashes: Blender's Cycles add-on parses the arguments after "--" too and stops on
"--cycles" as an ambiguous abbreviation of its own --cycles-device. "profile" prints the per-angle profile and stops.)

Targets: docs/design/guardians/SHIELDBEARER_KIT.md ("Bell skirt: kusazuri", "Rules for every piece"), the budgets in
docs/GUARDIAN_MODEL_SPEC.md (low 3k triangles for the six plates and the cord) and the kit clearance contract:
- top edge at z 1.06, tucked inside the cuirass's flared bottom rim (3 cm overlap: everything at z >= 1.03 stays
  14-22 mm off the skin; the waist cord and the lacing sit in that band too);
- at hip level (z 0.80-0.95) the inside 50 mm or more off the skin and 40 mm off the trousers (Kiran 2026-12-12;
  NOT met at the back and sides, see Profile); hem just above the knee, about 0.27 m in x and 0.23 m in y (the front
  can't come in past about 0.26 m: see the hem check); clear of the new trouser billow (skin + 70 mm in z 0.45-0.56)
  by 6 mm; nothing beyond 0.32 m of the vertical axis.
Distances are measured against the skin of faces A, B and C (guardian_body's basis and shape keys) in the T-pose rest.
The body is appended from body.blend for the build, checks and previews and removed before saving (body.blend is
only read).

Objects: skirt_plate_<F|FL|FR|L|R|B>_<high|low> (tag iron, slots iron/bronze[/leather], bone skirt_plate_<X>,
obj["pivot"] = the top-edge centre where the plate bone's head sits) and skirt_cord_<high|low> (tag leather, bone
pelvis). Geometry is in place (identity transforms). Plate layout (angles from the front toward his left, +X): F 0,
FL/FR +-42, L/R +-98, B 180 (wide, across the back); F, L, R lie inside, FL, FR, B outside, overlapping their
neighbours 20 mm from z 0.99 down and butting (1.5 mm gap) above z 1.015; the outer plates step out by a lame lap
(9.4 mm) between z 1.024 and 1.009, so the band inside the cuirass rim stays one iron thick. Each plate is four
clinker-lapped iron lames (each lame's bottom 10 mm laps outside the next lame's top), riveted along the laps just above
each lower edge, with a bronze U-strip on the hem and leather lacing over the waist cord at the top edge.
Profile (Kiran 2026-12-12; round 2's softplus 58 deg shoulder over near-vertical lower lames read as a drum or
beehive): a haniwa trumpet. Under the waist band the bell rounds out of vertical (CONE_FILLET), runs out at the turn-out
slope s0 (35 deg at the front easing to 45 deg from the sides back), bends softly (a smoothstep blend of the slope)
into its cone between depths BEND_A and BEND_B, so the bend ends exactly at z 1.00, then runs as a straight cone of
flare s1 to the hem: r = w0 + s0 u + (s1 - s0) I(u), I the integral of the smoothstep. s1 is a cosine ring: per angle
as much hip clearance as 8-15 deg (12 or less but at the back) and the kit hem ellipse (+6 mm) allow, never under the floors (51 mm off the skin
in z 0.58-0.78, the billow by the hem). The hip rule can't be met with this shape: the buttocks and the trochanters
stand 25-35 mm out of the waist within 10-15 cm under it, so with no convex shoulder below z 1.00 a cone reaching
50 mm there would need 20-35 deg of flare and a hem past 0.32 m. The stride test is the working check. The top lame
follows the curve; each lower lame is its chord (a straight cone, clinker-lapped under the lame above).
Walking-stride proof: the rig's
thighs posed +-30 deg; each plate's low is swung about its pivot until no thigh passes through it (<= 15 deg).
Writes previews/skirt_*.png (Workbench; skirt_4m is the whole figure at 4 m, side, front and 3/4 back, with the
round-2 garments, cuirass and helmet read from assembly.blend; cycles-clay adds skirt_4m_cycles and the Cycles clay
close-ups at 1.5 m and 4 m). Also checks the hips against the round-2 trousers and the plates against the round-2
cuirass shell from assembly.blend (only read). Self-checks print
SKIRT check lines; a failure still saves and renders, then exits 1. No UVs yet. Blender metres, Z up, faces -Y.
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gkit import geo, preview  # noqa: E402
from gkit.preview import close_tiles, sheet, turn_tiles  # noqa: E402
from gkit.shapes import (Checker, bevel, circle, dome, extent, finish, join, merge, outward, part,  # noqa: E402
                         place, rope_loop, stats, sweep, fillet)

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
check = Checker("skirt")
preview.COLOR_TYPE = "MATERIAL"  # plates carry iron, bronze and leather slots
BODY_BLEND = os.path.join(geo.WORK, "body.blend")
ASSEMBLY = os.path.join(geo.WORK, "assembly.blend")
BODY_OBJS = ("guardian_body", "guardian_eyes", "guardian_eyebrows", "guardian_eyelashes", "guardian_teeth",
             "guardian_rig")

# Bell: heights of the top edge, the cuirass rim, the end of the waist hug and the lame-3 bottom edge.
Z_TOP, Z_TUCK, Z_HUG, Z_HEM = 1.06, 1.03, 1.035, 0.535
CONE_START, CONE_FILLET = 1.033, 0.004  # the bell leaves the waist band here, rounding in from vertical (concave)
# Profile (Kiran 2026-12-12): a trumpet. Turn-out at slope S0 under the cuirass rim, then a soft bend (smoothstep slope
# blend over depths BEND_A..BEND_B, both under CONE_START, rounded) that ends exactly at z 1.00, then a straight cone
# of flare s1 per angle down to the hem: no convex shoulder below z 1.00.
# Turn-out slope of the shared base surface per angle (degrees from the front, degrees of slope; smoothstep between
# the knots). The kit's 35-45 deg is measured on the built outer faces, which turn out about 2.5 deg more than the base
# (the lames' clinker lean, the offset to the outer face) and, on FL/FR, by their lap step too: 35 on F (the belly
# already stands out; keeps the front hem near the kit's 0.23 m), 33.5 under FL/FR, 41 from the sides back.
S0_KNOTS = ((0.0, 35.0), (18.0, 35.0), (32.0, 33.5), (66.0, 33.5), (95.0, 41.0), (180.0, 41.0))
Z_STRAIGHT = 1.00  # at the front the bend ends here; below it the profile is a straight cone
# Fix round 2 (hip rule): per angle the bend may end lower, down to Z_BEND_LOW (ring "bb", the bend-end depth under
# CONE_START), so the turn-out runs longer at the sides and back, where the buttocks and trochanters stand out. The bend
# starts at BEND_FRAC of that depth.
Z_BEND_LOW, BEND_FRAC = 0.95, 0.5
BB_MIN, BB_MAX = CONE_START - Z_STRAIGHT - CONE_FILLET / 2, CONE_START - Z_BEND_LOW - CONE_FILLET / 2
FLARE_MIN, FLARE_MAX = math.tan(math.radians(8.0)), math.tan(math.radians(15.0))  # cone flare (kit: >= 7, aim 8-12)
# Fix round 1: the cap is 15, not 12. It binds only from about 120 deg back, where the kit hem ellipse itself needs 12-13
# deg (+ HEM_TOL): at 12 the back hem stopped 10 mm short of the kit's 0.23 m, and the B plate needed a 17 deg swing to
# clear the rear thigh's trouser billow in the assembler's +-30 deg stride (limit 15). With HEM_TOL_BACK the B plate's
# lower lames stand about 10 mm farther out (the review's option: back hem about 0.24 m in y).
HEM_PAD = 0.0085  # inner face to the outermost high point at the hem (lean, iron, bronze strip)
HEM_TOL = 0.006  # the cone may pass the kit hem ellipse by this much to win hip clearance
HEM_TOL_BACK = 0.014  # fix round 1: from 100 deg to 130 deg from the front it eases to this (the B plate's stride)
HIP_OFF = 0.050  # hip level z 0.80-0.95 off the skin (Kiran 2026-12-12: 40 off the trousers, about 50-55 off the skin)
HAK_OFF = 0.0425  # fix round 2: the hip rings also keep 40 mm (+2.5 for the low's chords) off the trousers themselves
HAKAMA = ("cloth_hakama_low", "cloth_hakama_high")  # read from assembly.blend
# Floors the cone must keep (3D off the skin, all faces): under the skirt 51 mm (trousers <= 45 there + 6), by the hem
# 76 mm (the new billow modelled as skin + 70 in z 0.45-0.56, + 6).
REQ = [(z, 0.051) for z in np.linspace(0.58, 0.78, 5)] + [(z, 0.076) for z in (0.535, 0.55, 0.56)]
Z_BAND = (Z_HUG, 1.047, Z_TOP, 1.068)  # waist band knots: the plates' top, and the cord and lacing above it
OFF_TOP = 0.0160  # inner face off the skin at the waist (contract 14-22 incl. cord/lacing)
OFF_BAND = (0.0150, 0.0155, OFF_TOP, OFF_TOP)  # their offsets: the plate alone lower down, plate + lacing at the top
HEM_X, HEM_Y = 0.27, 0.23  # kit hem flare from the axis: per angle the cone aims for this ellipse
NHARM = 12  # cosine harmonics of the rings (mirror-symmetric)
NHARM_BAND = (32, 40, 48, 48)  # waist band rings: the edge and the cord follow the abdomen; the shoulder starts smooth
T, G = 0.003, 0.0012  # iron thickness, gap at every lap
LAYER = 2 * (T + G) + 0.001  # outer plates stand off the inner ones by a lame lap (two irons, their gaps, low chords)
# Outer plates step out by LAYER between z0 and z1, and their side laps grow from a butt joint between zl0 (once they
# stand off by T + G) and zl1. Fix round 2: was 1.024-1.009 for all three, a 9.4 mm step over 15 mm that added about
# 18 deg to the outer plates' turn-out (B measured 63-65 deg). FL/FR now step over their turn and bend (adds at most
# 0.24 to a 35 deg base slope); B steps below its 44 deg turn, in its bend, where the base slope has dropped. Both are
# fully out above lame 1's top (0.931), where the clinker laps start.
LAY = {"FL": (1.03, 0.955, 0.993, 0.955), "FR": (1.03, 0.955, 0.993, 0.955), "B": (0.975, 0.932, 0.953, 0.932)}
LOW_EXTRA = 0.0015  # the lows' outer plates stand this much farther out below the lame-0 lap (their chords sag)
OVERLAP, BUTT = 0.020, 0.0015
LAP, N_LAME, LEAN = 0.010, 4, 0.004  # lame overlap; lames per plate; each lame's outward lean, top to lower edge
LAME_H = (Z_TOP - Z_HEM + (N_LAME - 1) * LAP) / N_LAME
LAMES = [(Z_TOP - k * (LAME_H - LAP), Z_TOP - k * (LAME_H - LAP) - LAME_H) for k in range(N_LAME)]  # (top, bottom)
# Plate: (edge angle lo, edge angle hi) in degrees from the front toward +X, layer (0 inside, 1 outside).
# Fix round 2: B widened from 130-230 to 110-250, so its lap step (it stands 9.4 mm out) covers the back of the hips,
# where the hip rule binds; L and R centre on +-88 (kit: about +-95).
PLATES = {"F": (-18, 18, 0), "FL": (18, 66, 1), "L": (66, 110, 0), "B": (110, 250, 1), "R": (-110, -66, 0),
          "FR": (-66, -18, 1)}
TRIM_W, TRIM_T = 0.005, 0.0012  # bronze U-strip: 5 mm lips of 1.2 mm sheet
RIVET_D, RIVET_H, RIVET_STEP, RIVET_INSET = 0.005, 0.0014, 0.030, 0.014
CORD_D = 0.004  # waist cord (twisted leather thong), sitting on the plates' top edge
LACE_W, LACE_T, LACE_STEP, LACE_DROP, LACE_INSET = 0.005, 0.0008, 0.040, 0.010, 0.012
DENT = 0.00035  # hammer dents on the high
LOW_STEP = math.radians(12.0)  # low: 30 segments round the bell
LOW_STEP_B = math.radians(14.7)  # fix round 2: the wider B plate keeps 10 segments (budget)
LOW_ROWS = [np.array([LAMES[0][0], Z_HUG, Z_TUCK, 1.015, 0.995, 0.975, 0.955, 0.937, LAMES[0][1]])] + \
           [np.array([LAMES[k][0], LAMES[k][1]]) for k in range(1, N_LAME - 1)] + \
           [np.array([LAMES[-1][0], Z_HEM + TRIM_W, Z_HEM + TRIM_W - 0.0004, Z_HEM])]  # hem band: 0.4 mm step
BUDGET = 3000
SWING_MAX, STRIDE = 15.0, 30.0


# ---------------------------------------------------------------- body
def load_body():
    with bpy.data.libraries.load(BODY_BLEND, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in BODY_OBJS]
    for o in dst.objects:
        bpy.context.scene.collection.objects.link(o)
    return {o.name: o for o in dst.objects}


def drop_body(objs):
    for o in objs.values():
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)


def skin(body, variant=None):
    """World vertices and polygons of the evaluated body (shape key `variant` at 1, others 0; current pose)."""
    for k in body.data.shape_keys.key_blocks[1:]:
        k.value = 1.0 if k.name == variant else 0.0
    bpy.context.view_layer.update()
    ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    mw = np.array(body.matrix_world)
    V = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
    polys = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    return V, polys


def tree(V, polys):
    return BVHTree.FromPolygons([tuple(v) for v in V], polys)


# ---------------------------------------------------------------- the bell surface
def ss(u):
    """Smoothstep of u clipped to 0..1 and its derivative."""
    u = np.clip(u, 0.0, 1.0)
    return u * u * (3 - 2 * u), 6 * u * (1 - u)


def cos_fit(vals, th, n=NHARM, upper=False):
    """Least-squares cosine series; upper=True reweights toward an upper envelope (fit >= vals within ~0.2 mm)."""
    A = np.cos(np.outer(th, np.arange(n + 1)))
    w = np.ones(len(vals))
    for _ in range(25 if upper else 1):
        c = np.linalg.lstsq(A * w[:, None], vals * w, rcond=None)[0]
        w = np.where(A @ c < vals, w * 1.6, w)
    return c


def cos_eval(c, th):
    a = th[..., None] * np.arange(len(c))
    return np.cos(a) @ c, -(np.sin(a) * np.arange(len(c))) @ c


def offset_ring(bvh, z, d, th):
    """Per angle, the outermost point of the horizontal ray from the axis at height z that is d off the skin (3D)."""
    out = np.empty(len(th))
    for i, a in enumerate(th):
        c, u = Vector((0, 0, z)), Vector((math.sin(a), -math.cos(a), 0))
        ok = lambda t: bvh.find_nearest(c + u * t)[3] >= d  # noqa: E731
        hi, lo = 0.45, 0.446
        while ok(lo) and lo > 0:  # rays below the crotch can miss the body
            hi, lo = lo, lo - 0.004
        for _ in range(14):
            mid = (lo + hi) / 2
            hi, lo = (mid, lo) if ok(mid) else (hi, mid)
        out[i] = hi
    return out


RINGS = {}  # name -> cosine coefficients: w0..w3 (waist band rings at Z_BAND), hem (ellipse), s (lower bell slope)


def make_rings(bvh, hak_bvhs):
    th = np.radians(np.arange(360.0))
    mirror = (360 - np.arange(360)) % 360
    sym = lambda r: np.maximum(r, r[mirror])  # noqa: E731
    raw = {f"w{k}": sym(offset_ring(bvh, z, d, th)) for k, (z, d) in enumerate(zip(Z_BAND, OFF_BAND))}
    for k in raw:
        RINGS[k] = cos_fit(raw[k], th, NHARM_BAND[int(k[1])], True)
    w0 = cos_eval(RINGS["w0"], th)[0]
    req = [(z, sym(offset_ring(bvh, z, d, th))) for z, d in REQ]
    # Hip rings: 50 mm off the skin and (fix round 2) 40 mm + chord margin off the trousers, low and high.
    hip = [(z, sym(np.max([offset_ring(bvh, z, HIP_OFF, th)] + [offset_ring(h, z, HAK_OFF, th) for h in hak_bvhs],
                          axis=0))) for z in np.linspace(0.80, 0.95, 7)]
    # Where only the B plate covers (past the L/R plates' lapped edges) its inner face stands out by its layer step.
    b_only = np.abs(np.degrees(np.arctan2(np.sin(th), np.cos(th)))) >= PLATES["L"][1] + 4
    hip = [(z, r - np.where(b_only, layer_off("B", z), 0.0)) for z, r in hip]
    x_hem = bell_u(np.array([Z_HEM]))[0][0]
    s0 = s0_ring(th)
    ell = 1 / np.sqrt((np.sin(th) / HEM_X) ** 2 + (np.cos(th) / HEM_Y) ** 2) - HEM_PAD
    back = np.clip((np.degrees(np.minimum(th, 2 * np.pi - th)) - 100.0) / 30.0, 0.0, 1.0)

    def need(rr, bb):  # per angle the least cone flare with the bell at least at every ring of rr (bisection)
        lo, hi = np.zeros(len(th)), np.full(len(th), 2.0)
        for _ in range(30):
            mid = (lo + hi) / 2
            good = np.all([bell_r(np.full(th.shape, z), w0, s0, mid, bb)[0] >= r for z, r in rr], axis=0)
            lo, hi = np.where(good, lo, mid), np.where(good, mid, hi)
        return hi

    def caps(bb):  # per angle the flare that puts the hem on the kit ellipse, and the cap (+ HEM_TOL(_BACK), 8-15 deg)
        I_hem = bend_i(np.full(th.shape, x_hem), bb)[0]
        s_hem = (ell - w0 - s0 * x_hem + s0 * I_hem) / I_hem
        return s_hem, np.clip(s_hem + (HEM_TOL + (HEM_TOL_BACK - HEM_TOL) * back) / I_hem, FLARE_MIN, FLARE_MAX)
    # Fix round 2: per angle the shallowest bend end (z 1.00 down to Z_BEND_LOW) whose cone meets the hip rings within the
    # flare cap; where none does, the deepest.
    bb = np.full(len(th), BB_MAX)
    for cand in np.linspace(BB_MAX, BB_MIN, 26):
        cb = np.full(len(th), cand)
        bb = np.where(need(hip, cb) <= caps(cb)[1] + 1e-6, cand, bb)
    raw["bb"] = np.max([np.roll(bb, k) for k in np.arange(-6, 7)], axis=0) + 0.001
    RINGS["bb"] = cos_fit(raw["bb"], th, 8, upper=True)
    bbf = bb_ring(th)
    s_hem, s_cap = caps(bbf)
    s_hip, s_req = need(hip, bbf), need(req, bbf)
    # Per angle: the hip rule first (fix round 2: it was capped by the kit hem and failed), never under the floors
    # (billow, trousers) or FLARE_MIN; the bend depth above keeps the hem near the kit where it can.
    s1 = np.maximum(np.maximum(s_hip, FLARE_MIN), s_req)
    win = np.arange(-4, 5)  # a running max first, so the cosine ring stays smooth and above s1
    raw["s1"] = np.max([np.roll(s1, k) for k in win], axis=0) + 0.002
    RINGS["s1"] = cos_fit(raw["s1"], th, 8, upper=True)
    deg = lambda v: round(math.degrees(math.atan(v)), 1)  # noqa: E731
    print("SKIRT per angle (deg from front): w0 mm, bend end z, r(0.95) mm, flare deg for hem / hips / floors -> used, "
          "hem r vs kit")
    s1f = cos_eval(RINGS["s1"], th)[0]
    for ang in range(0, 181, 15):
        a = slice(ang, ang + 1)
        r95 = bell_r(np.array([0.95]), w0[a], s0[a], s1f[a], bbf[a])[0][0]
        rh = bell_r(np.array([Z_HEM]), w0[a], s0[a], s1f[a], bbf[a])[0][0]
        print("SKIRT   %3d: w0 %3.0f bend end %.3f r95 %3.0f | %5.1f %5.1f %5.1f -> %5.1f | hem %3.0f kit %3.0f" % (
            ang, w0[ang] * 1000, CONE_START - bbf[ang] - CONE_FILLET / 2, r95 * 1000, deg(s_hem[ang]),
            deg(s_hip[ang]), deg(s_req[ang]), deg(s1f[ang]), (rh + HEM_PAD) * 1000, (ell[ang] + HEM_PAD) * 1000))
    fit_err = {k: (float(np.min(cos_eval(RINGS[k], th)[0] - raw[k])), float(np.max(cos_eval(RINGS[k], th)[0] - raw[k])))
               for k in raw}
    return dict(fit_err=fit_err)


def bell_u(z):
    """Depth under CONE_START, rounded in from vertical over CONE_FILLET, and its d/dz."""
    u = np.clip(CONE_START - np.asarray(z, float), 0, None)
    in_f = u <= CONE_FILLET
    return np.where(in_f, u * u / (2 * CONE_FILLET), u - CONE_FILLET / 2), -np.where(in_f, u / CONE_FILLET, 1.0)


def s0_ring(th):
    """Turn-out slope per angle (S0_KNOTS, smoothstep between the knots, symmetric)."""
    a = np.degrees(np.arccos(np.clip(np.cos(th), -1, 1)))
    out = np.full(np.shape(a), math.tan(math.radians(S0_KNOTS[0][1])))
    for (a0, d0), (a1, d1) in zip(S0_KNOTS, S0_KNOTS[1:]):
        out = out + (math.tan(math.radians(d1)) - math.tan(math.radians(d0))) * ss((a - a0) / (a1 - a0))[0]
    return out


def bend_i(x, bb):
    """I(x) = integral from 0 to x of the smoothstep from 0 at depth BEND_FRAC * bb to 1 at depth bb, and its d/dx."""
    x = np.asarray(x, float)
    a = BEND_FRAC * bb
    w = bb - a
    t = np.clip((x - a) / w, 0.0, 1.0)
    return w * (t ** 3 - t ** 4 / 2) + np.clip(x - bb, 0, None), t * t * (3 - 2 * t)


def bb_ring(th):
    """Bend-end depth per angle (fitted ring, kept within BB_MIN..BB_MAX)."""
    return np.clip(cos_eval(RINGS["bb"], th)[0], BB_MIN, BB_MAX)


def bell_r(z, w0, s0, s1, bb):
    """Bell radius below Z_HUG and its d/dz: r = w0 + s0 u + (s1 - s0) I(u): the turn-out at slope s0 bends between
    depths BEND_FRAC bb and bb (ending at z 1.00 at the front, lower at the sides and back) into the straight cone of
    slope s1."""
    ue, ue_z = bell_u(z)
    g, gx = bend_i(ue, bb)
    return w0 + s0 * ue + (s1 - s0) * g, (s0 + (s1 - s0) * gx) * ue_z


def bell_at(th, z):
    """The bell below Z_HUG from the fitted rings: (r, d/dtheta by central difference, d/dz)."""
    def at(t):
        return bell_r(z, cos_eval(RINGS["w0"], t)[0], s0_ring(t), cos_eval(RINGS["s1"], t)[0], bb_ring(t))
    r, rz = at(th)
    h = 1e-5
    return r, (at(th + h)[0] - at(th - h)[0]) / (2 * h), rz


def hermite(u, h):
    """Cubic Hermite basis (p0, h*m0, p1, h*m1 weights) at u and its d/dz (segment length h)."""
    b = (2 * u ** 3 - 3 * u ** 2 + 1, (u ** 3 - 2 * u ** 2 + u) * h, -2 * u ** 3 + 3 * u ** 2, (u ** 3 - u ** 2) * h)
    d = ((6 * u ** 2 - 6 * u) / h, 3 * u ** 2 - 4 * u + 1, (-6 * u ** 2 + 6 * u) / h, 3 * u ** 2 - 2 * u)
    return b, d


ZB = np.array(Z_BAND)
TANGENT = np.zeros((4, 4))  # band slopes d rho/dz at the knots as combinations of the knot rings (Catmull-Rom)
for _k, (_i, _j) in enumerate(((0, 1), (0, 2), (1, 3), (2, 3))[1:], 1):  # flat at Z_HUG, where the shoulder starts
    TANGENT[_k, _i], TANGENT[_k, _j] = -1 / (ZB[_j] - ZB[_i]), 1 / (ZB[_j] - ZB[_i])


def rho(th, z, lame=None):
    """Bell radius about the vertical axis and its derivatives d/dtheta, d/dz: follows the waist band rings (3D offset
    of the skin) from z 1.068 down to Z_HUG, then the smooth bell (bell_at). lame = k >= 1: that lame's own straight
    cone, the chord of the bell from its top (tucked under lame k - 1) to its lower edge."""
    if lame == 0:  # the top lame's last LAP turns down onto lame 1's line, so lame 1 (of any plate) tucks under it
        th, z = np.broadcast_arrays(np.asarray(th, float), np.asarray(z, float))
        lip = z < LAMES[1][0]
        return tuple(np.where(lip, b, a) for a, b in zip(rho(th, z), rho(th, z, 1)))
    if lame:
        zt, zb = LAMES[lame]
        th, z = np.broadcast_arrays(np.asarray(th, float), np.asarray(z, float))
        (a, a_t, _), (b, b_t, _) = rho(th, np.full(z.shape, zt)), rho(th, np.full(z.shape, zb))
        f = (zt - z) / (zt - zb)
        return a + (b - a) * f, a_t + (b_t - a_t) * f, -(b - a) / (zt - zb)
    th, z = np.broadcast_arrays(np.asarray(th, float), np.asarray(z, float))
    W = [cos_eval(RINGS[f"w{k}"], th) for k in range(4)]
    M = [tuple(sum(TANGENT[k, j] * W[j][q] for j in range(4)) for q in (0, 1)) for k in range(4)]
    seg = np.clip(np.searchsorted(ZB, z, side="right") - 1, 0, 2)
    band = [np.zeros(z.shape) for _ in range(3)]
    for k in range(3):
        h = ZB[k + 1] - ZB[k]
        (b0, b1, b2, b3), (d0, d1, d2, d3) = hermite((z - ZB[k]) / h, h)
        val = [b0 * W[k][q] + b1 * M[k][q] + b2 * W[k + 1][q] + b3 * M[k + 1][q] for q in (0, 1)]
        dz = d0 * W[k][0] + d1 * M[k][0] + d2 * W[k + 1][0] + d3 * M[k + 1][0]
        for q, x in enumerate((val[0], val[1], dz)):
            band[q] = np.where(seg == k, x, band[q])
    lower = bell_at(th, z)
    return tuple(np.where(z >= Z_HUG, a, b) for a, b in zip(band, lower))


def surf(th, z, lame=None):
    """Points, outward unit normals and unit 'up the surface' tangents of the bell (the inner layer's inner face);
    lame k >= 1: of that lame's own cone."""
    th, z = np.broadcast_arrays(np.asarray(th, float), np.asarray(z, float))
    r, rt, rz = rho(th, z, lame)
    sn, cs = np.sin(th), np.cos(th)
    P = np.stack([r * sn, -r * cs, z], -1)
    St = np.stack([rt * sn + r * cs, -rt * cs + r * sn, np.zeros_like(r)], -1)
    Sz = np.stack([rz * sn, -rz * cs, np.ones_like(r)], -1)
    N = np.cross(St, Sz)
    N /= np.linalg.norm(N, axis=-1)[..., None]
    U = Sz - (Sz * N).sum(-1)[..., None] * N
    return P, N, U / np.linalg.norm(U, axis=-1)[..., None]


def layer_off(plate, z):
    if plate not in LAY:
        return np.zeros(np.shape(z))
    z0, z1 = LAY[plate][:2]
    return LAYER * ss((z0 - np.asarray(z, float)) / (z0 - z1))[0]


def clink(j, z):
    """Lame j leans out by LEAN from its top to its bottom, so its bottom laps outside the next lame's top."""
    zt, zb = LAMES[j]
    return LEAN * (zt - np.asarray(z, float)) / (zt - zb)


def plate_range(plate, z):
    """The plate's angular range (radians) at height z: its edges pushed out by half the side lap."""
    e0, e1, _ = PLATES[plate]
    z = np.asarray(z, float)
    ext = []
    for e in (e0, e1):
        zl0, zl1 = LAY["B" if abs(e) in (PLATES["B"][0], PLATES["B"][1]) else "FL"][2:]  # its outer plate sets the lap
        ov = -BUTT + (OVERLAP + BUTT) * ss((zl0 - z) / (zl0 - zl1))[0]
        r, rt, _ = rho(np.full(z.shape, math.radians(e)), z)
        ext.append(0.5 * ov / np.hypot(r, rt))
    return math.radians(e0) - ext[0], math.radians(e1) + ext[1]


def dent(P):
    """Slight hammer dents (same on both faces, so the iron keeps its thickness); none under the cuirass rim."""
    fade = ss((Z_TUCK - P[..., 2]) / 0.03)[0]
    d = np.array([noise.noise(Vector(p) * 28.0) + 0.4 * noise.noise(Vector(p) * 75.0 + Vector((5, 1, 3)))
                  for p in P.reshape(-1, 3)]).reshape(P.shape[:-1])
    return DENT * d * fade


# ---------------------------------------------------------------- plates
def slab(inner, outer, tags):
    """Closed shell between two (rows, cols, 3) grids (rows top to bottom, cols toward +theta); one tag per row step."""
    ni, nj = inner.shape[:2]
    n = ni * nj
    v = [Vector(p) for p in outer.reshape(-1, 3)] + [Vector(p) for p in inner.reshape(-1, 3)]
    o = lambda i, j: i * nj + j  # noqa: E731
    f, t = [], []
    for i in range(ni - 1):
        for j in range(nj - 1):
            f += [[o(i, j), o(i + 1, j), o(i + 1, j + 1), o(i, j + 1)],
                  [n + o(i, j), n + o(i, j + 1), n + o(i + 1, j + 1), n + o(i + 1, j)]]
            t += [tags[i]] * 2
        f += [[o(i + 1, 0), o(i, 0), n + o(i, 0), n + o(i + 1, 0)],
              [o(i, nj - 1), o(i + 1, nj - 1), n + o(i + 1, nj - 1), n + o(i, nj - 1)]]
        t += [tags[i]] * 2
    for j in range(nj - 1):
        f += [[o(0, j), o(0, j + 1), n + o(0, j + 1), n + o(0, j)],
              [o(ni - 1, j + 1), o(ni - 1, j), n + o(ni - 1, j), n + o(ni - 1, j + 1)]]
        t += [tags[0], tags[-1]]
    return outward(v, f, t)


def lame(plate, j, rows, ncol, high, thick=None):
    """One lame of a plate as a closed slab; thick (per row) thickens both faces (the low's bronze hem band)."""
    lo, hi = plate_range(plate, rows)
    TH = lo[:, None] + (hi - lo)[:, None] * np.linspace(0, 1, ncol)[None, :]
    Z = np.repeat(rows[:, None], ncol, 1)
    P, N, _ = surf(TH, Z, j)
    off = clink(j, Z) + layer_off(plate, Z) + (dent(P) if high else 0.0)
    if not high and plate in LAY:
        off = off + LOW_EXTRA * ss((0.93 - Z) / 0.04)[0]
    e = np.zeros_like(off) if thick is None else np.repeat(np.asarray(thick)[:, None], ncol, 1)
    tags = ["iron"] * (len(rows) - 1) if thick is None else ["iron"] + ["bronze"] * (len(rows) - 2)
    return slab(P + N * (off - e)[..., None], P + N * (off + T + e)[..., None], tags)


def arc_thetas(plate, z, step, inset):
    """Angles of evenly spaced points along the plate's width at height z, about step apart, inset from its edges."""
    lo, hi = plate_range(plate, np.array([z]))
    th = np.linspace(lo[0], hi[0], 600)
    P = surf(th, np.full(th.shape, z))[0]
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(1, int(round((cum[-1] - 2 * inset) / step)))
    return np.interp(np.linspace(inset, cum[-1] - inset, n + 1), cum, th), (cum[-1] - 2 * inset) / n


def basis(p, n, t):
    """4x4 matrix at p with Z along n and X along t (made square to n)."""
    z = Vector(n).normalized()
    x = (Vector(t) - Vector(t).dot(z) * z).normalized()
    m = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    m.translation = Vector(p)
    return m


def rivets(plate):
    """Rivet heads along the two lame laps, on the upper lame's outer face, about RIVET_STEP apart."""
    out, steps = [], []
    for j in range(N_LAME - 1):
        z = LAMES[j][1] + LAP / 2
        inset = RIVET_INSET if PLATES[plate][2] else OVERLAP + 0.006  # inner plates: no heads under a side lap
        th, step = arc_thetas(plate, z, RIVET_STEP, inset)
        steps.append(step)
        P, N, U = surf(th, np.full(th.shape, z), j)
        off = clink(j, z) + layer_off(plate, z) + dent(P) + T
        for p, nn, uu, o in zip(P, N, U, off):
            out.append(place(dome(RIVET_D / 2, RIVET_H, 12, "iron"), basis(p + nn * o, nn, np.cross(uu, nn))))
    return merge(*out), steps


def trim(plate):
    """The bronze U-strip over the hem: 5 mm lips on both faces, wrapped round the bottom edge of lame 3."""
    lo, hi = plate_range(plate, np.array([Z_HEM]))
    th = np.linspace(lo[0], hi[0], max(8, int((hi[0] - lo[0]) * 0.27 / 0.004)))
    P, N, U = surf(th, np.full(th.shape, Z_HEM), N_LAME - 1)
    base = P + N * (clink(N_LAME - 1, Z_HEM) + layer_off(plate, Z_HEM))[..., None]
    a, w, tt = T, TRIM_W, TRIM_T
    prof = fillet([(a + tt, w, 0.0004), (a + tt, -tt, 0.0012), (-tt, -tt, 0.0012), (-tt, w, 0.0004), (0, w, 0.0002),
                   (0, 0, 0), (a, 0, 0), (a, w, 0.0002)], segs=3, closed=True)
    return sweep([Vector(p) for p in base], prof, "bronze",
                 frame=lambda i: (Vector(N[i]), Vector(U[i])))


def lace_loops(plate):
    """Leather loops at the top edge: out of a hole 10 mm down, up the outer face, over the waist cord, down the inner
    face and back through the hole. Local coordinates (a along the surface normal, z)."""
    th, _ = arc_thetas(plate, Z_TOP, LACE_STEP, LACE_INSET)
    zh, zc, ac = Z_TOP - LACE_DROP, Z_TOP + 0.0003 + LACE_T + CORD_D / 2, T / 2
    face, R = LACE_T / 2 + 0.0003, CORD_D / 2 + LACE_T / 2 + 0.0003  # no dents up here
    loc = fillet([(T + face + clink(0, zh), zh, 0.0008), (T + face, Z_TOP - 0.003, 0.001)] +
                 [(ac + R * math.cos(p), zc + R * math.sin(p), 0) for p in np.radians(np.linspace(-20, 200, 23))] +
                 [(-face, Z_TOP - 0.003, 0.001), (-face, zh, 0.0008)], segs=3, closed=True)
    prof = [(h * LACE_T / 2, k * LACE_W / 2) for h, k in ((1, -.85), (1, .85), (.6, 1), (-.6, 1), (-1, .85),
                                                          (-1, -.85), (-.6, -1), (.6, -1))]
    out = []
    for a0 in th:
        P0, N0, U0 = (x[0] for x in surf(np.array([a0]), np.array([Z_TOP])))
        tan = Vector(np.cross(U0, N0)).normalized()

        def world(a, z):
            P, N, _ = (x[0] for x in surf(np.array([a0]), np.array([z])))
            return Vector(P + N * a)

        path = [world(a, z) for a, z in loc]
        n = len(path)
        frames = []
        for i in range(n):
            tg = (path[(i + 1) % n] - path[i - 1]).normalized()
            frames.append(((tan.cross(tg)).normalized(), tan))
        out.append(sweep(path, prof, "leather", closed=True, frame=lambda i, fr=frames: fr[i]))
    return merge(*out), len(th)


def cord_ctrl(step_deg):
    th = np.radians(np.arange(0.0, 360.0, step_deg))
    P, N, _ = surf(th, np.full(th.shape, Z_TOP + 0.0003 + LACE_T + CORD_D / 2))
    return [Vector(p + n * T / 2) for p, n in zip(P, N)]


def build_plate(plate, high):
    level = "high" if high else "low"
    if high:
        parts = []
        for j in range(N_LAME):
            zt, zb = LAMES[j]
            rows = np.linspace(zt, zb, int((zt - zb) / (0.005 if j == 0 else 0.008)) + 1)
            lo, hi = plate_range(plate, np.array([zb]))
            ncol = int((hi[0] - lo[0]) * 0.27 / 0.006) + 2
            parts.append(part(f"lame{j}", lame(plate, j, rows, ncol, True), mods=[bevel(0.001, 2)]))
        riv, steps = rivets(plate)
        laces, nl = lace_loops(plate)
        parts += [part("rivets", riv), part("trim", trim(plate)), part("laces", laces, sharp=None)]
        info = dict(rivet_step=steps, laces=nl)
    else:
        lo, hi = plate_range(plate, np.array([Z_HEM]))
        ncol = max(4, math.ceil((hi[0] - lo[0]) / (LOW_STEP_B if plate == "B" else LOW_STEP))) + 1
        thick = [0, 0, TRIM_T, TRIM_T]
        parts = [part(f"lame{j}", lame(plate, j, LOW_ROWS[j], ncol, False, thick if j == N_LAME - 1 else None))
                 for j in range(N_LAME)]
        info = dict(cols=ncol)
    obj = finish(join(f"skirt_plate_{plate}_{level}", parts), "iron", "skirt", f"skirt_plate_{plate}", level)
    e0, e1, _ = PLATES[plate]
    tc = math.radians((e0 + e1) / 2)
    P, N, U = (x[0] for x in surf(np.array([tc]), np.array([Z_TOP])))
    pivot = P + N * T / 2
    obj["pivot"] = [round(float(c), 5) for c in pivot]
    info.update(theta=tc, pivot=Vector(pivot), axis=Vector(np.cross(U, N)).normalized())
    return obj, info


def build_cord(high):
    level = "high" if high else "low"
    if high:
        mesh = rope_loop(cord_ctrl(1.0), CORD_D, n=10)
        mesh = (mesh[0], mesh[1], ["leather"] * len(mesh[1]))
    else:
        mesh = sweep(cord_ctrl(12.0), circle(CORD_D / 2, 5), "leather", closed=True)  # hidden under the cuirass
    obj = finish(join(f"skirt_cord_{level}", [part(f"cord_{level}", mesh, sharp=None)]), "leather", "skirt", "pelvis",
                 level)
    return obj


# ---------------------------------------------------------------- measuring
def world_verts(obj):
    co = np.empty(len(obj.data.vertices) * 3)
    obj.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3) @ np.array(obj.matrix_world)[:3, :3].T + np.array(obj.matrix_world)[:3, 3]


def mesh_tree(obj, m=None):
    V = world_verts(obj)
    if m is not None:
        V = V @ np.array(m)[:3, :3].T + np.array(m)[:3, 3]
    return tree(V, [tuple(p.vertices) for p in obj.data.polygons])


def skin_dist(objs, trees):
    """Per object: (verts, per-variant distance arrays) from every vertex to each variant's skin."""
    out = {}
    for o in objs:
        V = world_verts(o)
        out[o.name] = (V, {k: np.array([t.find_nearest(Vector(v))[3] for v in V]) for k, t in trees.items()})
    return out


def hip_sectors(D, zlo, zhi):
    """Worst distance (all faces) per 30 deg sector of theta, for vertices with zlo <= z <= zhi."""
    out = []
    for a in range(-180, 180, 30):
        best = 9.0
        for V, Dk in D.values():
            th = np.degrees(np.arctan2(V[:, 0], -V[:, 1]))
            m = (V[:, 2] >= zlo) & (V[:, 2] <= zhi) & (th >= a) & (th < a + 30)
            if m.any():
                best = min(best, min(float(Dk[k][m].min()) for k in ("A", "B", "C")))
        out.append(f"{a}..{a + 30} {best * 1000:.0f}")
    return ", ".join(out)


def load_assembly(names):
    """Round-2 pieces from assembly.blend (only read), unparented in their rest-pose world placement."""
    with bpy.data.libraries.load(ASSEMBLY, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in names]
    for o in dst.objects:
        bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in dst.objects:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
        for m in list(o.modifiers):
            if m.type == "ARMATURE":
                o.modifiers.remove(m)
    bpy.context.view_layer.update()
    return {o.name: o for o in dst.objects}


def where(v):
    th = math.degrees(math.atan2(v[0], -v[1]))
    return f"theta {th:+.0f} deg, z {v[2]:.3f}"


def band_stat(dist, zlo, zhi, fn):
    """fn (min or max) over every vertex with zlo <= z <= zhi: per variant value, and the worst vertex."""
    res = {}
    for k in ("A", "B", "C"):
        best = None
        for name, (V, D) in dist.items():
            m = (V[:, 2] >= zlo) & (V[:, 2] <= zhi)
            if not m.any():
                continue
            i = (np.argmin if fn is min else np.argmax)(np.where(m, D[k], np.inf if fn is min else -np.inf))
            cand = (float(D[k][i]), name, V[i])
            best = cand if best is None or fn(best[0], cand[0]) == cand[0] else best
        res[k] = best
    return res


def fmt(res):
    return "; ".join(f"{k} {v[0] * 1000:.1f} mm" for k, v in res.items()) + \
        f" (worst at {list(res.values())[0][1]}, {where(list(res.values())[0][2])})"


def pose_stride(rig, left_fwd):
    """Thighs swung +-STRIDE degrees about X (forward is -Y), knees straight."""
    for name, sign in (("thigh_l", -1 if left_fwd else 1), ("thigh_r", 1 if left_fwd else -1)):
        bone, pb = rig.data.bones[name], rig.pose.bones[name]
        hd = bone.head_local
        pb.matrix = Matrix.Translation(hd) @ Matrix.Rotation(math.radians(sign * STRIDE), 4, "X") @ \
            Matrix.Translation(-hd) @ bone.matrix_local
    bpy.context.view_layer.update()


def unpose(rig):
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix()
    bpy.context.view_layer.update()


def swing_matrix(info, deg):
    """Rotation about the plate's top-edge tangent through its pivot, positive = hem outward."""
    p, ax = info["pivot"], info["axis"]
    m = Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, ax) @ Matrix.Translation(-p)
    hem = Vector(surf(np.array([info["theta"]]), np.array([Z_HEM]))[0][0])
    if (m @ hem).xy.length < hem.xy.length:
        m = Matrix.Translation(p) @ Matrix.Rotation(math.radians(-deg), 4, ax) @ Matrix.Translation(-p)
    return m


# ---------------------------------------------------------------- build
t0 = time.time()
geo.reset_scene()
B = load_body()
body = B["guardian_body"]
skins = {k: skin(body, v) for k, v in (("A", None), ("B", "variant_B"), ("C", "variant_C"))}
TREES = {k: tree(*s) for k, s in skins.items()}
off = 0
allV, allP = [], []
for V, polys in skins.values():
    allV.append(V)
    allP += [tuple(i + off for i in p) for p in polys]
    off += len(V)
_hk = load_assembly(HAKAMA)
ring_info = make_rings(tree(np.concatenate(allV), allP), [mesh_tree(o) for o in _hk.values()])
for _o in list(_hk.values()):
    bpy.data.objects.remove(_o, do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
if "profile" in ARGS:  # quick look at the cone flares only
    sys.exit(0)
print("SKIRT rings fitted in", round(time.time() - t0, 1), "s; fit error mm",
      {k: (round(a * 1000, 2), round(b * 1000, 2)) for k, (a, b) in ring_info["fit_err"].items()})

built, INFO = {}, {}
for plate in PLATES:
    for high in (True, False):
        obj, info = build_plate(plate, high)
        built[obj.name], INFO[obj.name] = obj, info
        print("SKIRT built", obj.name, "in", round(time.time() - t0, 1), "s")
for high in (True, False):
    obj = build_cord(high)
    built[obj.name] = obj

highs = [o for n, o in built.items() if n.endswith("_high")]
lows = [o for n, o in built.items() if n.endswith("_low")]
plate_lows = [built[f"skirt_plate_{p}_low"] for p in PLATES]
plate_highs = [built[f"skirt_plate_{p}_high"] for p in PLATES]

# ---------------------------------------------------------------- checks
S = {n: stats(o) for n, o in built.items()}
for n, o in built.items():
    s = S[n]
    lo, hi = extent(o)
    print("SKIRT", n, "tris", s["tris"], "size", tuple(round(float(x), 4) for x in hi - lo), "islands", s["islands"],
          "loose", s["loose"], "nonmanifold", s["nonmanifold"], "inward", s["inward"])
    check(f"{n} normals outward", s["inward"] == 0, f"{s['inward']} of {s['islands']} islands inward")
    check(f"{n} closed shells (no loose or non-manifold geometry)", s["loose"] == 0 and s["nonmanifold"] == 0,
          f"loose {s['loose']}, non-manifold {s['nonmanifold']}, islands {s['islands']}")
low_tris = sum(S[o.name]["tris"] for o in lows)
high_tris = sum(S[o.name]["tris"] for o in highs)
check("low budget (six plates + cord)", low_tris <= BUDGET,
      f"{low_tris} <= {BUDGET} (" + ", ".join(f"{o.name} {S[o.name]['tris']}" for o in lows) + f"); high {high_tris}")

D_low, D_high = skin_dist(lows, TREES), skin_dist(highs, TREES)
for lvl, D in (("low", D_low), ("high", D_high)):
    r = band_stat(D, -1, 9, min)
    check(f"{lvl}: inner face >= 14 mm off the skin everywhere (A, B, C)", all(v[0] >= 0.014 for v in r.values()), fmt(r))
    r = band_stat(D, Z_TUCK, 9, max)
    check(f"{lvl}: z >= 1.03 (inside the cuirass rim) <= 22 mm off the skin, cord and lacing included",
          all(v[0] <= 0.022 for v in r.values()), fmt(r))
    r = band_stat(D, 0.80, 0.95, min)
    check(f"{lvl}: hip level z 0.80-0.95 inner face >= 50 mm off the skin (Kiran 2026-12-12: about 50-55)",
          all(v[0] >= HIP_OFF for v in r.values()), fmt(r) + "; worst per 30 deg sector (theta from the front): " +
          hip_sectors(D, 0.80, 0.95))
    r = band_stat(D, 0.565, 0.80, min)
    check(f"{lvl}: z 0.565-0.80 >= 51 mm off the skin (trousers there <= 45 mm + 6)",
          all(v[0] >= 0.051 for v in r.values()), fmt(r))
    r = band_stat(D, 0.0, 0.565, min)
    check(f"{lvl}: by the hem (z <= 0.565) >= 76 mm off the skin (new billow modelled as skin + 70, + 6)",
          all(v[0] >= 0.076 for v in r.values()), fmt(r))

PV = np.concatenate([world_verts(o) for o in plate_lows])
check("plates' top edge at z 1.06", abs(PV[:, 2].max() - Z_TOP) < 0.002, f"top {PV[:, 2].max():.4f}")
allhv = np.concatenate([world_verts(o) for o in highs])
check("cord and lacing stay within the cuirass overlap band (z <= 1.075)", allhv[:, 2].max() <= 1.075,
      f"highest {allhv[:, 2].max():.4f}")
hem_z = min(world_verts(o)[:, 2].min() for o in plate_highs)
check("hem just above the knee (z 0.50-0.55)", 0.50 <= hem_z <= 0.55, f"hem {hem_z:.4f} (knee front z 0.472)")
ax, ay = np.abs(allhv[:, 0]).max(), np.abs(allhv[:, 1]).max()
# Fix round 2: the hip rule (40 mm off the trousers) puts the side hem near 0.30 (the trochanters; the review's
# estimate was 0.29-0.30). Disclosed for Kiran: the kit says about 0.27.
check("hem extent x about 0.27 m (kit) or at most 0.305 where the hip rule needs it", 0.255 <= ax <= 0.305,
      f"x {ax:.4f} (kit about {HEM_X}; fix round 1: 0.282)")
# The front can't reach the kit's 0.23: belly (z 1.03) 0.146 + 16 mm + a 35 deg turn-out + an 8 deg cone + the FL/FR lap = 0.26.
check("hem extent y about 0.23 m (kit) or the least the front allows (0.26), within 0.262",
      HEM_Y - 0.015 <= ay <= 0.262, f"y {ay:.4f} (round 2: 0.250)")
# Profile of the inner face over every degree, 1 mm steps from Z_HUG to the hem.
_th = np.radians(np.arange(360.0))
_z = np.arange(Z_HUG, Z_HEM - 1e-9, -0.001)
_TH, _Z = np.meshgrid(_th, _z, indexing="ij")
_sl = -rho(_TH, _Z)[2]  # dr/d(depth): the flare slope, per angle down the profile
_ang = np.degrees(np.arctan(_sl))
check("profile: radius never turns in (slope >= 0 from the waist band to the hem)", _sl.min() >= -1e-9,
      f"least slope {_ang.min():.2f} deg")
_zbend = CONE_START - bb_ring(_th) - CONE_FILLET / 2  # per angle the end of the bend
check("profile: the bend into the cone ends at z 1.00 at the front and no lower than z 0.95 (fix round 2)",
      _zbend.min() >= Z_BEND_LOW - 1e-6 and _zbend[0] >= Z_STRAIGHT - 0.002,
      f"bend end z {_zbend.min():.3f}-{_zbend.max():.3f} (front {_zbend[0]:.3f}, side {_zbend[90]:.3f}, back "
      f"{_zbend[180]:.3f}, theta 135 {_zbend[135]:.3f})")
_low = _Z < _zbend[:, None] - 1e-9
_dsl = np.diff(_sl, axis=1)  # going down: a drop in slope is a convex (domed) turn
_cvx = float(-np.where(_low[:, :-1], _dsl, 0).min())  # both samples below the bend end
check("profile: no convex shoulder below the bend end (slope never drops going down)", _cvx <= 1e-6,
      f"largest slope drop below the bend end {math.degrees(math.atan(_cvx)) if _cvx > 0 else 0:.4f} deg")
_to = _ang[:, (_Z[0] <= Z_TUCK) & (_Z[0] >= Z_BEND_LOW)].max(axis=1)
check("profile (design curve of the shared inner surface, 33.5 under FL/FR, which add their lap step): turn-out "
      "33.5-45 deg (the contract's 35-45 is the measured check on the built outer faces below)",
      33.4 <= _to.min() and _to.max() <= 45.0,
      f"steepest turn-out per angle {_to.min():.1f}-{_to.max():.1f} deg (front {_to[0]:.1f}, side {_to[90]:.1f}, "
      f"back {_to[180]:.1f})")
_fl = _ang[:, _Z[0] < 0.85]
check("profile: flare below z 0.85 at least 7 deg (aim 8-12)", _fl.min() >= 7.0,
      f"{_fl.min():.1f}-{_fl.max():.1f} deg (front {_fl[0].min():.1f}, side {_fl[90].min():.1f}, back "
      f"{_fl[180].min():.1f}; round 2 at the hem: 2.1-5.3)")


def measured_turnout(objs):
    """Fix round 2 (the design-curve check above missed the outer plates' lap step): per 15 deg of theta, horizontal rays
    from outside onto the built plates at 2 mm z steps from just under the cuirass rim (1.028) to 0.94; the steepest
    2 mm slope of the outer face, in degrees. Angles within 4 deg of a plate edge are skipped (a ray there runs along
    the edge of the plate whose side lap grows over its neighbour)."""
    Vs, Ps, off = [], [], 0
    for o in objs:
        Vs.append(world_verts(o))
        Ps += [tuple(i + off for i in f.vertices) for f in o.data.polygons]
        off += len(Vs[-1])
    t = tree(np.concatenate(Vs), Ps)
    edges = [e % 360 for e0, e1, _ in PLATES.values() for e in (e0, e1)]
    zs = np.arange(1.028, 0.94 - 1e-9, -0.002)
    out = {}
    for a in range(0, 360, 15):
        if min(abs((a - e + 180) % 360 - 180) for e in edges) < 4:
            continue
        u = Vector((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
        r = np.array([0.6 - t.ray_cast(Vector((0, 0, z)) + u * 0.6, -u, 0.6)[3] for z in zs])
        ang = np.degrees(np.arctan(np.diff(r) / 0.002))
        i = int(np.argmax(ang))
        out[a] = (float(ang[i]), float(zs[i]))
    return out


for lvl, objs in (("low", plate_lows), ("high", plate_highs)):
    to = measured_turnout(objs)
    lo_ = min(v[0] for v in to.values())
    hi_ = max(v[0] for v in to.values())
    check(f"{lvl}: measured turn-out of the built outer faces 35-45 deg (rays, 2 mm steps, every 15 deg)",
          34.95 <= lo_ and hi_ <= 45.0, f"{lo_:.1f}-{hi_:.1f} deg; " +
          ", ".join(f"{a}: {v[0]:.1f}@{v[1]:.3f}" for a, v in to.items()))
rad = float(np.hypot(allhv[:, 0], allhv[:, 1]).max())
bodyV = skins["A"][0]
body_rad = float(np.hypot(bodyV[bodyV[:, 2] < 1.30, 0], bodyV[bodyV[:, 2] < 1.30, 1]).max())
check("within 0.32 m of the vertical axis", rad <= 0.32, f"skirt {rad:.4f} m; body below the arms {body_rad:.4f} m")

zs = np.array([0.70])
for a, b in (("F", "FL"), ("FL", "L"), ("L", "B"), ("B", "R"), ("R", "FR"), ("FR", "F")):
    ra, rb = plate_range(a, zs), plate_range(b, zs)
    if b == "F":  # FR -> F wraps through 0
        lap_th = ra[1][0] - rb[0][0]
    elif a == "B":
        lap_th = ra[1][0] - (rb[0][0] + 2 * math.pi)
    else:
        lap_th = ra[1][0] - rb[0][0]
    e = math.radians(PLATES[a][1])
    r_, rt_, _ = rho(np.array([e]), zs)
    lap = lap_th * float(np.hypot(r_, rt_)[0])
    check(f"{a}|{b} side lap about 20 mm", 0.015 <= lap <= 0.025, f"{lap * 1000:.1f} mm at z 0.70")
check("3-4 lames per plate lapping 8-12 mm", len(LAMES) in (3, 4) and 0.008 <= LAP <= 0.012,
      f"lames {[(round(a, 4), round(b, 4)) for a, b in LAMES]}, lap {LAP * 1000:.0f} mm")
rs = [s for p in PLATES for s in INFO[f"skirt_plate_{p}_high"]["rivet_step"]]
check("rivet heads 5 mm at 25-35 mm spacing", 0.025 <= min(rs) and max(rs) <= 0.035,
      f"spacing {min(rs) * 1000:.1f}-{max(rs) * 1000:.1f} mm, {RIVET_D * 1000:.0f} mm heads")

# Plates and cord must not touch each other (lows, then highs).
for lvl, objs in (("low", plate_lows + [built["skirt_cord_low"]]), ("high", plate_highs + [built["skirt_cord_high"]])):
    trees = {o.name: mesh_tree(o) for o in objs}
    hits = []
    for i, a in enumerate(objs):
        for b in objs[i + 1:]:
            pairs = trees[a.name].overlap(trees[b.name])
            if pairs:
                zz = [a.data.polygons[k].center.z for k, _ in pairs]
                th_ = [math.degrees(math.atan2(a.data.polygons[k].center.x, -a.data.polygons[k].center.y))
                       for k, _ in pairs]
                hits.append(f"{a.name}/{b.name} {len(pairs)} at z {min(zz):.3f}-{max(zz):.3f}, "
                            f"theta {min(th_):.0f}..{max(th_):.0f}")
    check(f"{lvl}: plates and cord don't intersect each other", not hits, "; ".join(hits) if hits else "none")

# Against the round-2 trousers and cuirass in assembly.blend (rest pose; the garments builder is changing the billow
# now, so the assembler re-measures the real one).
_asm = load_assembly(("cloth_hakama_low", "cuirass_shell_low"))
_ht = mesh_tree(_asm["cloth_hakama_low"])
_ct = mesh_tree(_asm["cuirass_shell_low"])
for lvl, objs in (("low", plate_lows), ("high", plate_highs)):
    Dh = {}
    for o in objs:
        V = world_verts(o)
        d = np.array([_ht.find_nearest(Vector(v))[3] for v in V])
        Dh[o.name] = (V, {"A": d, "B": d, "C": d})
    r = band_stat(Dh, 0.80, 0.95, min)
    check(f"{lvl}: hip level z 0.80-0.95 inner face >= 40 mm off the round-2 trousers (Kiran 2026-12-12)",
          r["A"][0] >= 0.040, f"{r['A'][0] * 1000:.1f} mm at {where(r['A'][2])} (round 2: 72.4); per sector: " +
          hip_sectors(Dh, 0.80, 0.95))
    cmin = min(min(_ct.find_nearest(Vector(v))[3] for v in world_verts(o)) for o in objs)
    hits = [o.name for o in objs if mesh_tree(o).overlap(_ct)]
    check(f"{lvl}: clear of the round-2 cuirass shell (>= 3 mm, no crossing)", cmin >= 0.003 and not hits,
          f"{cmin * 1000:.1f} mm, crossing {hits or 'none'} (round 2 assembler: 6.3-7.1)")
for o in list(_asm.values()):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

# Properties for the rig step.
for p in PLATES:
    for lvl in ("high", "low"):
        o = built[f"skirt_plate_{p}_{lvl}"]
        pv = Vector(o["pivot"]) if "pivot" in o else None
        gap = mesh_tree(o).find_nearest(pv)[3] if pv is not None else 9.0
        ok = o.get("bone") == f"skirt_plate_{p}" and pv is not None and abs(pv.z - Z_TOP) < 0.001 and gap < 0.002
        check(f"{o.name} bone and pivot at the top-edge centre", ok, f"bone {o.get('bone')}, pivot "
              f"{tuple(o.get('pivot', ()))}, {gap * 1000:.1f} mm from the plate's surface")
for lvl in ("high", "low"):
    o = built[f"skirt_cord_{lvl}"]
    check(f"{o.name} rigid on pelvis, no chain (closed ring, no free ends)", o.get("bone") == "pelvis" and
          "chain" not in o, f"bone {o.get('bone')}")

# High vs low: bounds and two-way surface distance.
for p in list(PLATES) + ["cord"]:
    nm = f"skirt_plate_{p}" if p != "cord" else "skirt_cord"
    h, lw = built[f"{nm}_high"], built[f"{nm}_low"]
    hv = world_verts(h)
    leather = np.zeros(len(hv), bool)  # the lacing rides on the cord, which the plate's low leaves to the cord's low
    if p != "cord":
        for f in h.data.polygons:
            if h.data.materials[f.material_index].name == "clay_leather":
                leather[list(f.vertices)] = True
    hb = hv[~leather]
    dev = float(max(np.abs(hb.min(0) - extent(lw)[0]).max(), np.abs(hb.max(0) - extent(lw)[1]).max()))
    th, tl, tc = mesh_tree(h), mesh_tree(lw), mesh_tree(built["skirt_cord_low"])
    l2h = max(th.find_nearest(Vector(v))[3] for v in world_verts(lw))
    h2l = max(min(tl.find_nearest(Vector(v))[3], tc.find_nearest(Vector(v))[3]) for v in hv)
    check(f"{nm} low silhouette matches the high", dev <= 0.005 and l2h <= 0.004 and h2l <= 0.006,
          f"bounds differ {dev * 1000:.1f} mm, low->high {l2h * 1000:.1f} mm, high->low {h2l * 1000:.1f} mm")

# Walking stride: thighs +-30 deg, each plate swung about its pivot until no thigh passes through it.
rig = B["guardian_rig"]
SWING = {}
for case, left_fwd in (("left leg forward", True), ("right leg forward", False)):
    pose_stride(rig, left_fwd)
    knee = rig.pose.bones["thigh_l"].tail
    Vp, Pp = skin(body)
    bt = tree(Vp, Pp)
    need = {}
    for p in PLATES:
        o, info = built[f"skirt_plate_{p}_low"], INFO[f"skirt_plate_{p}_low"]
        polys = [tuple(f.vertices) for f in o.data.polygons]
        V0 = world_verts(o)
        need[p] = None
        for deg in np.arange(0.0, SWING_MAX + 0.01, 0.5):
            m = np.array(swing_matrix(info, deg))
            if not tree(V0 @ m[:3, :3].T + m[:3, 3], polys).overlap(bt):
                need[p] = float(deg)
                break
    SWING[case] = need
    print("SKIRT stride", case, "left knee at", tuple(round(c, 3) for c in knee), "swing needed", need)
    check(f"stride ({case}, thighs +-30 deg): every plate clears with <= 15 deg swing",
          all(v is not None for v in need.values()),
          ", ".join(f"{k} {v if v is not None else '>15'} deg" for k, v in need.items()))
unpose(rig)
skin(body)  # back to the rest basis

drop_body(B)
path = geo.save_piece("skirt")
print("SKIRT saved", path)

# ---------------------------------------------------------------- previews
PREVIEWS = preview.PREVIEWS
os.makedirs(PREVIEWS, exist_ok=True)
B = load_body()
body_meshes = [o for o in B.values() if o.type == "MESH"]
yaws = (0, 45, 90, 180)
written = [sheet("skirt_turn", [turn_tiles(body_meshes + highs, 0.0, yaws, 2.0, 0.92, 1.70),
                                turn_tiles(body_meshes + lows, 0.0, yaws, 2.0, 0.92, 1.70)])]
written.append(sheet("skirt_close", [close_tiles(body_meshes + highs, (0, 0, 0.80), yaws, dist=1.5, lens=50),
                                     close_tiles(body_meshes + lows, (0, 0, 0.80), yaws, dist=1.5, lens=50)]))
written.append(sheet("skirt_detail", [close_tiles(body_meshes + highs, (0.10, -0.17, 0.98), (20, 60), lens=135) +
                                      close_tiles(body_meshes + highs, (0.0, 0.0, 0.55), (150,), lens=90),
                                      close_tiles(body_meshes + lows, (0.10, -0.17, 0.98), (20, 60), lens=135) +
                                      close_tiles(body_meshes + lows, (0.0, 0.0, 0.55), (150,), lens=90)]))
rig = B["guardian_rig"]
rows = []
for case, left_fwd in (("left leg forward", True), ("right leg forward", False)):
    pose_stride(rig, left_fwd)
    for p in PLATES:
        need = SWING[case][p]
        m = swing_matrix(INFO[f"skirt_plate_{p}_low"], SWING_MAX if need is None else need)
        built[f"skirt_plate_{p}_high"].matrix_world = m
    rows.append(turn_tiles(body_meshes + highs, 0.0, (90, 270, 0), 1.3, 0.75, 1.06))
    for p in PLATES:
        built[f"skirt_plate_{p}_high"].matrix_world = Matrix()
unpose(rig)
written.append(sheet("skirt_stride", rows))
# Whole figure at 4 m with the round-2 garments, cuirass and helmet for context: side, front, 3/4 back.
CTX = ("cloth_hakama_high", "cloth_kinu_high", "cloth_kneeties_high", "cloth_legwraps_high", "cloth_shoes_high",
       "cuirass_shell_high", "cuirass_shoulder_l_high", "cuirass_shoulder_r_high", "helmet_bowl_high",
       "helmet_crest_high", "helmet_neck_guard_B_high", "helmet_neck_guard_L_high", "helmet_neck_guard_R_high")
full = body_meshes + list(load_assembly(CTX).values()) + highs
written.append(sheet("skirt_4m", [close_tiles(full, (0, 0, 0.92), (90, 0, 135), dist=4.0, lens=50, size=700)]))
CYCLES = bool({"--cycles", "cycles", "cycles-clay", "--cycles-clay"} & set(ARGS))
if CYCLES:
    written.append(sheet("skirt_4m_cycles", [close_tiles(full, (0, 0, 0.92), (90, 0, 135), dist=4.0, lens=50,
                                                         size=700, cycles=True)]))
if CYCLES:
    written.append(sheet("skirt_cycles", [
        close_tiles(body_meshes + highs, (0, 0, 0.80), (0, 40), dist=1.5, lens=50, size=700, cycles=True),
        close_tiles(body_meshes + highs, (0, 0, 0.90), (0, 40), dist=4.0, lens=50, size=700, cycles=True),
        close_tiles(body_meshes + lows, (0, 0, 0.80), (0, 40), dist=1.5, lens=50, size=700, cycles=True)]))
print("SKIRT previews", written)
print("SKIRT done in", round(time.time() - t0, 1), "s;", "all checks passed" if not check.fails else f"FAILED: {check.fails}")
if check.fails:
    sys.exit(1)
