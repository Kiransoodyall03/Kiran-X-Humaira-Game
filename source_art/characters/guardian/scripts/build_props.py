"""Builds the shield-bearer's three props in Blender 5.2: the shield, the staff and the chest mirror, each as a high
object (bevels, rope twist, carving, rivets: the bake source and the clay-review render) and a low object (the game
mesh, counted against the budget), saved with geo.save_piece("props") to _cache/work/pieces/props.blend.

    python -I source_art/characters/guardian/scripts/blender_run.py source_art/characters/guardian/scripts/build_props.py [--cycles]

Targets: docs/design/guardians/SHIELDBEARER_KIT.md ("Props") and the budgets in docs/GUARDIAN_MODEL_SPEC.md. The props
don't depend on the body, so they are built standalone. Objects are props_<shield|staff|mirror>_<high|low>, one per
prop and level, with geo.finish metadata (tag = main palette tag, piece "props", bone shield_L / weapon_R /
mirror_chest, level) plus "export" (the SM_guardian_* file it becomes). Each has one material slot per palette tag it
uses (clay_<tag>, main tag first); the shield's carved faces are "soot". Geometry is built in place (identity
transforms):
- shield: origin at the centre of the handle grip, upright, face toward -Y;
- staff: origin at the centre of the rope grip, vertical (foot at -0.80 m: the grip sits where his hanging hand is);
- mirror: origin at the back of the knob, polished face toward -Y.
Writes previews/props_*.png (Workbench; --cycles adds the Cycles close-ups, a few minutes, not byte-stable on the GPU).
Self-checks (dimensions, budgets, manifold lows, outward normals, high/low silhouette) print PROPS check lines; a
failure still saves and renders, then exits 1. No UVs yet: the lows get unwrapped at texturing. Blender units are
metres, Z up.
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gkit import geo, preview  # noqa: E402
from gkit.preview import close_tiles, fog_read, png, sheet, show, turn_tiles  # noqa: E402
from gkit.shapes import (TAU, Z2NY, Z2X, Z2Y, Checker, bevel, box, catmull, circle, dome, extent, fillet,  # noqa: E402
                         finish, frustum, join, lathe, merge, near, part, place, prism, remove, rope_loop, rope_wrap,
                         rrect, stats, sweep)

import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEWS = preview.PREVIEWS
check = Checker("props")
preview.COLOR_TYPE = "MATERIAL"  # props are one object with several tags: colour Workbench by material

# Shield: 1.30 x 0.52 m, 3.5 cm cedar planks, bronze U-rim with 1.5 cm showing (kit "Props").
SH_H, SH_W, SH_T = 1.30, 0.52, 0.035
RIM_T, RIM_LIP, RIM_R = 0.0018, 0.015, 0.025  # rim sheet thickness, lip width, outline corner radius (> lip)
YB = -0.048  # planks' back face: the grip axis (origin) sits 48 mm behind it, room for the fingers
YF = YB - SH_T  # planks' front face
GAP = 0.0015  # between planks
PLANK_W = (SH_W - 2 * RIM_T - 3 * GAP) / 4
PLANKS = [(-SH_W / 2 + RIM_T + i * (PLANK_W + GAP), -SH_W / 2 + RIM_T + i * (PLANK_W + GAP) + PLANK_W) for i in range(4)]
JOINS = [(a[1] + b[0]) / 2 for a, b in zip(PLANKS, PLANKS[1:])]
FRONT_VAR = (0.0004, -0.0003, 0.0003, -0.0004)  # hand-dressed planks: fronts not quite flush
# Three carved bands (z0, z1, triangles point up 1 / down -1), 12 cm tall, evenly spaced; 5 mm border grooves.
BANDS = ((-0.4075, -0.2875, 1), (-0.06, 0.06, 1), (0.2875, 0.4075, -1))
CUT = 0.0045  # carving depth
LASH_Z = (-0.52125, -0.17375, 0.17375, 0.52125)  # crossed lashings: the middle of each plain field
LASH_DX, LASH_DZ, ROPE_D = 0.032, 0.028, 0.008  # holes either side of the join; lashing rope
BATTEN_Z = (-0.35, 0.35)
GRIP_R, WRAP_D, GRIP_X = 0.0125, 0.005, 0.0575  # handle bar, its rope wrap, half the grip length

# Staff: 1.50 m, 32 mm tapering to 28 mm, iron ferrule, bronze cap, rope grip 22 cm long.
FOOT, TOP, STAFF_GRIP = -0.80, 0.70, 0.11

# Mirror: 11 cm bronze disc, 5 mm rim, convex face; the knob's back is the origin, the back field 10 mm in front of it.
MIR_R, FIELD_Y, CORD_Y, CORD_D = 0.055, -0.0100, -0.0045, 0.0035


# ---------------------------------------------------------------- shield
def plank_outline(i, x0, x1):
    corners = {0: "bl tl", 3: "br tr"}.get(i, "")
    return rrect(x0, x1, -SH_H / 2 + RIM_T, SH_H / 2 - RIM_T, RIM_R - RIM_T, corners, segs=10)[0]


def lash_holes(jx, zl):
    """UL, UR, LL, LR hole centres (x, z) of the lashing at join jx, height zl."""
    return [(jx + sx * LASH_DX, zl + sz * LASH_DZ) for sz in (1, -1) for sx in (-1, 1)]


def lash_ctrl(jx, zl, high):
    """One continuous lashing: front diagonal UL-LR, through LR, back strand LR-LL, through LL, front diagonal LL-UR
    (under the first at the crossing), through UR, back strand UR-UL, through UL. The rope lies on the faces."""
    UL, UR, LL, LR = lash_holes(jx, zl)
    r = ROPE_D / 2
    yf, yb = YF - 0.9 * r, YB + 0.9 * r

    def at(p, y):
        return Vector((p[0], y, p[1]))

    def by(p, q, k):
        return p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k

    over, under = at((jx, zl), yf - 1.6 * r), at((jx, zl), yf + 0.1 * r)
    if not high:  # one point per hole, at mid-thickness: the rope dives straight in
        hole = lambda p: at(p, (YF + YB) / 2)  # noqa: E731
        return [hole(UL), at(by(UL, LR, .18), yf), over, at(by(LR, UL, .18), yf), hole(LR),
                at(by(LR, LL, .18), yb), at(by(LL, LR, .18), yb), hole(LL),
                at(by(LL, UR, .18), yf), under, at(by(UR, LL, .18), yf), hole(UR),
                at(by(UR, UL, .18), yb), at(by(UL, UR, .18), yb)]
    fi, bi = (lambda p: at(p, YF + 0.004)), (lambda p: at(p, YB - 0.004))
    return [fi(UL), at(by(UL, LR, .15), yf), over, at(by(LR, UL, .15), yf), fi(LR), bi(LR),
            at(by(LR, LL, .15), yb), at(by(LR, LL, .5), yb), at(by(LL, LR, .15), yb), bi(LL), fi(LL),
            at(by(LL, UR, .15), yf), under, at(by(UR, LL, .15), yf), fi(UR), bi(UR),
            at(by(UR, UL, .15), yb), at(by(UR, UL, .5), yb), at(by(UL, UR, .15), yb), bi(UL)]


def band_cutters():
    """Carving: per band a 5 mm groove top and bottom and 7 triangles, slightly wider than their pitch so the raised
    wood triangles end in points above the bottom groove and the cut ones run into the top groove."""
    y0, y1 = YF - 0.01, YF + CUT
    xs = SH_W / 2 - RIM_LIP  # the face between the rim lips
    xg = xs + 0.003  # grooves run on under the lips
    p = 2 * xs / 7
    b = p + 0.004
    out = []
    for z0, z1, d in BANDS:
        out += [box(-xg, xg, z0, z0 + 0.005, y0, y1, "soot"), box(-xg, xg, z1 - 0.005, z1, y0, y1, "soot")]
        zb, za = (z0 + 0.003, z1 - 0.002) if d > 0 else (z1 - 0.003, z0 + 0.002)
        out += [prism([(c - b / 2, zb), (c + b / 2, zb), (c, za)], y0, y1, "soot")
                for c in (-xs + p / 2 + k * p for k in range(7))]
    return out


def rim_profile(high):
    """The U-section bronze rim (u = outward from the shield's edge, v = y)."""
    a, b, t, lip = YF - RIM_T, YB + RIM_T, RIM_T, RIM_LIP
    if not high:
        return [(-lip, a), (-0.002, a), (0, a + 0.002), (0, b - 0.002), (-0.002, b), (-lip, b), (-lip, YB), (-t, YB),
                (-t, YF), (-lip, YF)]
    poly = [(-lip, a, t * 0.45), (0, a, 0.0025), (0, b, 0.0025), (-lip, b, t * 0.45), (-lip, YB, t * 0.45),
            (-t, YB, 0.0008), (-t, YF, 0.0008), (-lip, YF, t * 0.45)]
    return fillet(poly, segs=4, closed=True)


def rim(high):
    pts, nrm = rrect(-SH_W / 2, SH_W / 2, -SH_H / 2, SH_H / 2, RIM_R, segs=10 if high else 4)
    path = [Vector((p.x, 0, p.y)) for p in pts]
    return sweep(path, rim_profile(high), "bronze", closed=True,
                 frame=lambda i: (Vector((nrm[i].x, 0, nrm[i].y)), Vector((0, 1, 0))))


def rivet_spots(n=56):
    """n points evenly along the middle of the rim lip, starting at the top centre (symmetric left/right)."""
    d, segs = RIM_LIP / 2, 24
    pts, _ = rrect(-SH_W / 2 + d, SH_W / 2 - d, -SH_H / 2 + d, SH_H / 2 - d, RIM_R - d, segs=segs)
    k = 3 * (segs + 1)  # first point of the top-left corner; the top side ends there
    start = (pts[k - 1] + pts[k]) / 2
    loop = [start] + pts[k:] + pts[:k] + [start]
    cum = np.cumsum([0.0] + [(loop[i + 1] - loop[i]).length for i in range(len(loop) - 1)])
    out = []
    for s in np.linspace(0, cum[-1], n, endpoint=False):
        i = min(int(np.searchsorted(cum, s, side="right")) - 1, len(loop) - 2)
        out.append(loop[i].lerp(loop[i + 1], (s - cum[i]) / (cum[i + 1] - cum[i])))
    return out


def shield(high):
    level = "high" if high else "low"
    parts = []
    if high:
        planks = merge(*[prism(plank_outline(i, x0, x1), YF + FRONT_VAR[i], YB, "wood")
                         for i, (x0, x1) in enumerate(PLANKS)])
        holes = [place(lathe([(0, YF - 0.01), (ROPE_D / 2 + 0.0012, YF - 0.01), (ROPE_D / 2 + 0.0012, YB + 0.01),
                              (0, YB + 0.01)], 16, "wood"), Matrix.Translation((x, 0, z)) @ Z2Y)
                 for jx in JOINS for zl in LASH_Z for x, z in lash_holes(jx, zl)]
        cutter = part("cutter", merge(*band_cutters(), *holes))
        parts.append(part(f"planks_{level}", planks, mods=[
            ("BOOLEAN", dict(operation="DIFFERENCE", operand_type="OBJECT", object=cutter, solver="EXACT",
                             use_self=True, material_mode="TRANSFER")), bevel(0.0012, 2)]))
        remove(cutter)
        # A spline in each joint, below the carving's floor: the joint reads as a dark slot but isn't see-through.
        splines = merge(*[box(jx - GAP / 2 - 0.0005, jx + GAP / 2 + 0.0005, -SH_H / 2 + RIM_T, SH_H / 2 - RIM_T,
                              YF + CUT + 0.0005, YB - 0.002, "wood") for jx in JOINS])
        parts.append(part("splines", splines))
    else:  # one slab: its edges are all under the rim, and the plank joints come from the bake
        slab = rrect(-SH_W / 2 + RIM_T, SH_W / 2 - RIM_T, -SH_H / 2 + RIM_T, SH_H / 2 - RIM_T, RIM_R - RIM_T, segs=3)
        parts.append(part(f"planks_{level}", prism(slab[0], YF, YB, "wood")))
    plank_y = extent(parts[0])
    parts.append(part(f"rim_{level}", rim(high)))
    if high:
        rivets = [place(dome(0.0032, 0.0016, 12, "bronze"), Matrix.Translation((p.x, y, p.y)) @ m)
                  for y, m in ((YF - RIM_T, Z2NY), (YB + RIM_T, Z2Y)) for p in rivet_spots()]
        parts.append(part("rivets", merge(*rivets)))
    # Back: two battens pegged to every plank, and the handle on two blocks at the centre of mass.
    battens = merge(*[box(-0.238, 0.238, z - 0.03, z + 0.03, YB - 0.0005, YB + 0.022, "wood") for z in BATTEN_Z])
    parts.append(part(f"battens_{level}", battens, mods=[bevel(0.0025, 3) if high else bevel(0.002, 1)]))
    blocks = merge(*[box(x0, x1, -0.0275, 0.0275, YB - 0.0005, 0.0175, "wood")
                     for x0, x1 in ((-GRIP_X - 0.03, -GRIP_X), (GRIP_X, GRIP_X + 0.03))])
    parts.append(part(f"blocks_{level}", blocks, mods=[bevel(0.003, 3) if high else bevel(0.002, 1)]))
    if high:
        peg = fillet([(0, -0.003, 0), (0.0055, -0.003, 0), (0.0055, 0.0008, 0.0006), (0.0042, 0.0016, 0.001),
                      (0, 0.0018, 0)])
        pegs = [place(lathe(peg, 16, "wood"), Matrix.Translation(((x0 + x1) / 2, YB + 0.022, z)) @ Z2Y)
                for x0, x1 in PLANKS for z in BATTEN_Z]
        bar = place(lathe([(0, -0.08), (GRIP_R, -0.08), (GRIP_R, 0.08), (0, 0.08)], 32, "wood"), Z2X)
        parts.append(part("pegs_bar", merge(*pegs, bar)))
        wrap = part("wrap", rope_wrap(-GRIP_X + WRAP_D / 2, GRIP_X - WRAP_D / 2, GRIP_R, WRAP_D, Z2X), sharp=None)
        lashings = merge(*[rope_loop(lash_ctrl(jx, zl, True), ROPE_D) for jx in JOINS for zl in LASH_Z])
    else:
        rw = GRIP_R + 0.9 * WRAP_D
        grip = lathe([(0, -0.075), (GRIP_R, -0.075), (GRIP_R, -GRIP_X), (rw, -GRIP_X + 0.002), (rw, GRIP_X - 0.002),
                      (GRIP_R, GRIP_X), (GRIP_R, 0.075), (0, 0.075)], 10,
                     ["wood", "wood", "rope", "rope", "rope", "wood", "wood"])
        wrap = part("grip", place(grip, Z2X))
        lashings = merge(*[sweep(lash_ctrl(jx, zl, False), circle(0.0036, 5), "rope", closed=True)
                           for jx in JOINS for zl in LASH_Z])
    grip_box = extent(wrap)
    parts += [wrap, part(f"lashings_{level}", lashings, sharp=None)]
    obj = finish(join(f"props_shield_{level}", parts), "wood", "props", "shield_L", level, "SM_guardian_shield")
    return obj, dict(plank_thickness=float(plank_y[1][1] - plank_y[0][1]), grip_centre=Vector((grip_box[0] + grip_box[1]) / 2))


# ---------------------------------------------------------------- staff
def shaft_r(z):
    """32 mm at the foot tapering to 28 mm at the top."""
    return 0.016 - 0.002 * (z - FOOT) / (TOP - FOOT)


CAP = [(0, 0.6545, 0), (0.0135, 0.6545, 0), (0.0170, 0.6545, 0.0005), (0.0178, 0.6578, 0.0008),
       (0.0170, 0.6612, 0.0005), (0.0160, 0.6625, 0.0004), (0.0160, 0.6830, 0.0004), (0.0172, 0.6852, 0.0005),
       (0.0172, 0.6878, 0.0005), (0.0158, 0.6900, 0.0006)] + \
      [(0.0158 * math.cos(t), 0.690 + 0.010 * math.sin(t), 0) for t in np.linspace(0, math.pi / 2, 10)[1:]]
FERRULE = [(0, FOOT, 0), (0.0125, FOOT, 0.004), (0.0178, FOOT + 0.008, 0.003), (0.0178, -0.7265, 0.0006),
           (0.0190, -0.7250, 0.0006), (0.0190, -0.7135, 0.0006), (0.0168, -0.7105, 0.0004), (0.0150, -0.7105, 0),
           (0, -0.7105, 0)]


def staff(high):
    level = "high" if high else "low"
    if high:
        shaft = lathe([(0, -0.79)] + [(shaft_r(z), z) for z in np.linspace(-0.79, 0.66, 30)] + [(0, 0.66)], 48, "wood")
        shaft_obj = part("shaft", shaft)
        ferrule = lathe(fillet(FERRULE), 48, "iron")
        pins = [place(dome(0.0022, 0.0011, 12, "iron"), Matrix.Translation((s * 0.0176, 0, -0.755)) @
                      Matrix.Rotation(s * math.pi / 2, 4, "Y")) for s in (-1, 1)]
        cap = lathe(fillet(CAP), 48, "bronze")
        core = shaft_r(0.0)
        wrap = part("wrap", rope_wrap(-STAFF_GRIP + WRAP_D / 2, STAFF_GRIP - WRAP_D / 2, core, WRAP_D, Matrix()),
                    sharp=None)
        parts = [shaft_obj, part("fittings", merge(ferrule, cap, *pins)), wrap]
        shaft_d = 2 * shaft_r(-0.79)
    else:
        rg = shaft_r(0.0) + 0.9 * WRAP_D
        prof = [(p[0], p[1]) for p in FERRULE[:7]] + [(shaft_r(-STAFF_GRIP), -STAFF_GRIP), (rg, -STAFF_GRIP + 0.0015),
                                                       (rg, STAFF_GRIP - 0.0015), (shaft_r(STAFF_GRIP), STAFF_GRIP),
                                                       (shaft_r(0.6545), 0.6545)]
        cap = [(0.0172, 0.6560), (0.0178, 0.6578), (0.0170, 0.6612), (0.0160, 0.6625), (0.0160, 0.6830),
               (0.0172, 0.6852), (0.0172, 0.6878), (0.0158, 0.6900)] + \
              [(0.0158 * math.cos(t), 0.690 + 0.010 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 5)[1:]]
        prof += cap
        tags = ["iron"] * 6 + ["wood", "rope", "rope", "rope", "wood"] + ["bronze"] * (len(cap))
        wrap = part("staff_low", lathe(prof, 16, tags))
        parts, shaft_d = [wrap], 2 * shaft_r(FOOT)
    grip_box = extent(wrap)
    obj = finish(join(f"props_staff_{level}", parts), "wood", "props", "weapon_R", level, "SM_guardian_staff")
    if not high:  # the low's rope band is the grip: its centre is the rope faces' centre
        me = obj.data
        rope = [p for p in me.polygons if me.materials[p.material_index].name == "clay_rope"]
        zs = [me.vertices[i].co.z for p in rope for i in p.vertices]
        grip_box = (Vector((0, 0, min(zs))), Vector((0, 0, max(zs))))
    return obj, dict(shaft_diameter=shaft_d, grip_centre=(Vector(grip_box[0]) + Vector(grip_box[1])) / 2)


# ---------------------------------------------------------------- chest mirror
def front_y(r):
    """The convex polished face: 1.5 mm of sag from the centre to the edge."""
    return FIELD_Y - 0.004 + 0.0015 * (r / MIR_R) ** 2


def ridge(r, w=0.0016, h=0.0007):
    """A rounded relief ring on the back field, centred on radius r (outer to inner)."""
    return [(r + w * 0.6, FIELD_Y, 0.0003), (r + w * 0.3, FIELD_Y + h, 0.0003), (r - w * 0.3, FIELD_Y + h, 0.0003),
            (r - w * 0.6, FIELD_Y, 0.0003)]


def knob(n):
    return [(0.0118 * math.cos(t), -0.0088 + 0.0088 * math.sin(t)) for t in np.linspace(0, math.pi / 2, n)]


CORD = [(0, 0), (0.008, 0), (0.014, 0.0012), (0.019, 0.006), (0.0215, 0.02), (0.0205, 0.038), (0.0145, 0.06),
        (0.006, 0.0735), (0, 0.076)]
CORD_LOOP = [Vector((x, CORD_Y, z)) for x, z in CORD + [(-x, z) for x, z in reversed(CORD[1:-1])]]


def mirror(high):
    level = "high" if high else "low"
    if high:
        prof = [(0, front_y(0), 0)] + [(r, front_y(r), 0) for r in np.linspace(0.004, 0.0535, 15)] + \
               [(0.0552, front_y(0.0552), 0.001), (0.0552, -0.0068, 0.0008), (0.0505, -0.0068, 0.0008),
                (0.0495, FIELD_Y, 0.0005), (0.0485, FIELD_Y, 0)] + ridge(0.0405) + ridge(0.0289) + ridge(0.0215) + \
               [(0.0165, FIELD_Y, 0.0003), (0.0160, -0.0088, 0.0003)] + [(r, y, 0) for r, y in knob(10)]
        hole = place(lathe([(0, -0.016), (0.0021, -0.016), (0.0021, 0.016), (0, 0.016)], 16, "bronze"),
                     Matrix.Translation((0, CORD_Y, 0)) @ Z2X)
        cutter = part("cutter", hole)
        body = part("disc", place(lathe(fillet(prof, segs=3), 96, "bronze"), Z2Y), mods=[
            ("BOOLEAN", dict(operation="DIFFERENCE", operand_type="OBJECT", object=cutter, solver="EXACT",
                             material_mode="TRANSFER"))])
        remove(cutter)
        dt = TAU / 48  # sawtooth band inside the rim, as on Kofun mirror backs, and eight small bosses
        teeth = [frustum([(0.0478 * math.cos(a - dt / 2), 0.0478 * math.sin(a - dt / 2)),
                          (0.0478 * math.cos(a + dt / 2), 0.0478 * math.sin(a + dt / 2)),
                          (0.0422 * math.cos(a), 0.0422 * math.sin(a))], FIELD_Y - 0.0003, FIELD_Y + 0.0006, 0.7,
                         "bronze") for a in (k * dt for k in range(48))]
        bosses = [place(dome(0.0024, 0.0013, 12, "bronze"),
                        Matrix.Translation((0.0345 * math.cos(a), FIELD_Y, 0.0345 * math.sin(a))) @ Z2Y)
                  for a in (math.radians(22.5 + 45 * k) for k in range(8))]
        parts = [body, part("relief", merge(*teeth, *bosses)), part("cord", rope_loop(CORD_LOOP, CORD_D, 12),
                                                                    sharp=None)]
    else:
        prof = [(0, front_y(0)), (0.025, front_y(0.025)), (0.045, front_y(0.045)), (0.0552, front_y(0.0552)),
                (0.0552, -0.0068), (0.0505, -0.0068), (0.0490, FIELD_Y), (0.0165, FIELD_Y), (0.0160, -0.0088)] + knob(4)
        parts = [part("disc", place(lathe(prof, 40, "bronze"), Z2Y)),
                 part("cord", sweep(catmull(CORD_LOOP, 0.008, closed=True), circle(CORD_D * 0.45, 6), "rope",
                                    closed=True), sharp=None)]
    obj = finish(join(f"props_mirror_{level}", parts), "bronze", "props", "mirror_chest", level, "SM_guardian_mirror")
    return obj, {}


# ---------------------------------------------------------------- build
t0 = time.time()
geo.reset_scene()
built = {}
for prop, fn in (("shield", shield), ("staff", staff), ("mirror", mirror)):
    for high in (True, False):
        obj, info = fn(high)
        built[obj.name] = (obj, info)
        print("PROPS built", obj.name, "in", round(time.time() - t0, 1), "s")

S = {name: stats(obj) for name, (obj, _) in built.items()}
E = {name: extent(obj) for name, (obj, _) in built.items()}
BUDGET = {"shield": 3000, "staff": 1000, "mirror": 1500}
for name, (obj, info) in built.items():
    prop, level = name.split("_")[1:]
    lo, hi = E[name]
    size = hi - lo
    s = S[name]
    print("PROPS", name, "tris", s["tris"], "size", tuple(round(float(x), 4) for x in size), "islands", s["islands"],
          "loose", s["loose"], "nonmanifold", s["nonmanifold"], "inward", s["inward"])
    check(f"{name} normals outward", s["inward"] == 0, f"{s['inward']} of {s['islands']} islands inward")
    if level == "low":
        check(f"{name} budget", s["tris"] <= BUDGET[prop], f"{s['tris']} <= {BUDGET[prop]}")
        check(f"{name} no loose or non-manifold geometry", s["loose"] == 0 and s["nonmanifold"] == 0,
              f"loose {s['loose']}, non-manifold {s['nonmanifold']}")
        hl, hh = E[f"props_{prop}_high"]
        dev = float(max(np.abs(hl - lo).max(), np.abs(hh - hi).max()))
        check(f"{name} silhouette matches high", dev <= 0.005, f"bounds differ by {dev * 1000:.1f} mm")
    if prop == "shield":
        check(f"{name} 1.30 m tall", near(size[2], SH_H), f"{size[2]:.4f}")
        check(f"{name} 0.52 m wide", near(size[0], SH_W), f"{size[0]:.4f}")
        check(f"{name} planks 3.5 cm thick", near(info["plank_thickness"], SH_T), f"{info['plank_thickness']:.4f}")
        check(f"{name} origin at the grip centre", info["grip_centre"].length < 0.002, f"{tuple(info['grip_centre'])}")
        check(f"{name} face toward -Y, handle behind", lo[1] < -0.08 and hi[1] < 0.03, f"y {lo[1]:.4f}..{hi[1]:.4f}")
    elif prop == "staff":
        check(f"{name} 1.50 m long", near(size[2], TOP - FOOT), f"{size[2]:.4f}")
        check(f"{name} 32 mm across", near(info["shaft_diameter"], 0.032) and max(size[0], size[1]) < 0.042,
              f"shaft {info['shaft_diameter']:.4f}, widest {max(size[0], size[1]):.4f}")
        check(f"{name} origin at the grip centre", abs(info["grip_centre"].z) < 0.003, f"z {info['grip_centre'].z:.4f}")
    else:
        check(f"{name} 11 cm across", near(size[0], 2 * MIR_R), f"{size[0]:.4f}")
        check(f"{name} origin at the back of the knob, face toward -Y", abs(hi[1]) < 0.0005 and lo[1] < -0.013,
              f"y {lo[1]:.4f}..{hi[1]:.4f}")

high = built["props_shield_high"][0]
soot = [p for p in high.data.polygons if high.data.materials[p.material_index].name == "clay_soot"]
area = sum(p.area for p in soot)
ny = sum(p.normal.y * p.area for p in soot) / max(area, 1e-9)
check("props_shield_high carving cut into the -Y face", area > 0 and min(p.center.y for p in soot) > YF - 0.001,
      f"{len(soot)} soot faces, {area * 1e4:.0f} cm2, depth {max(p.center.y for p in soot) - YF:.4f}, mean normal y {ny:.2f}")

path = geo.save_piece("props")
print("PROPS saved", path)

# ---------------------------------------------------------------- previews
os.makedirs(PREVIEWS, exist_ok=True)
O = {name: obj for name, (obj, _) in built.items()}
yaws = (0, 35, 180)
written = [
    sheet("props_shield", [turn_tiles([O["props_shield_high"]], SH_H / 2, yaws, 1.5, 0.72, 1.0),
                     turn_tiles([O["props_shield_low"]], SH_H / 2, yaws, 1.5, 0.72, 1.0)]),
    sheet("props_staff", [turn_tiles([O["props_staff_high"]], -FOOT, yaws, 1.65, 0.78, 1.0),
                    turn_tiles([O["props_staff_low"]], -FOOT, yaws, 1.65, 0.78, 1.0)]),
    sheet("props_mirror", [turn_tiles([O["props_mirror_high"]], MIR_R, yaws, 0.28, 0.08, 0.10),
                     turn_tiles([O["props_mirror_low"]], MIR_R, yaws, 0.28, 0.08, 0.10)]),
]
lineup = [O["props_shield_high"], O["props_staff_high"], O["props_mirror_high"]]
show(lineup)
for o, x, lift in zip(lineup, (-0.35, 0.15, 0.40), (SH_H / 2, -FOOT, MIR_R)):
    o.location.x, o.location.z = x, lift
tmp = os.path.join(PREVIEWS, "_props_tile.png")
written.append(sheet("props_lineup", [[png(preview.turnaround(tmp, 0, line_z=1.0, size=900, span=1.7, centre_z=0.8))]]))
for o in lineup:
    o.location.x = o.location.z = 0.0
written.append(sheet("props_staff_detail", [
    close_tiles([O["props_staff_high"]], (0, 0, 0.66), (0, 35), lens=180) +
    close_tiles([O["props_staff_high"]], (0, 0, 0.0), (0,), lens=120) +
    close_tiles([O["props_staff_high"]], (0, 0, -0.75), (0,), lens=180),
    close_tiles([O["props_staff_low"]], (0, 0, 0.66), (0, 35), lens=180) +
    close_tiles([O["props_staff_low"]], (0, 0, 0.0), (0,), lens=120) +
    close_tiles([O["props_staff_low"]], (0, 0, -0.75), (0,), lens=180)]))
written.append(sheet("props_shield_detail", [close_tiles([O["props_shield_high"]], (0, YF, 0.12), (0, 35, 155)),
                                       close_tiles([O["props_shield_low"]], (0, YF, 0.12), (0, 35, 155))]))
written.append(fog_read(O["props_shield_high"], SH_H, "props_fog_shield_44"))
if "--cycles" in ARGS:
    mt = (0, -0.007, 0.01)
    written.append(sheet("props_shield_cycles", [
        close_tiles([O["props_shield_high"]], (0, YF, 0), (0, 35), lens=24, size=800, cycles=True),
        close_tiles([O["props_shield_high"]], (0, YF, 0.12), (0, 35), lens=90, size=800, cycles=True),
        close_tiles([O["props_shield_low"]], (0, YF, 0.12), (0, 35), lens=90, size=800, cycles=True)]))
    written.append(sheet("props_mirror_cycles", [
        close_tiles([O["props_mirror_high"]], mt, (0, 35, 180, 145), lens=220, size=600, cycles=True),
        close_tiles([O["props_mirror_low"]], mt, (0, 35, 180, 145), lens=220, size=600, cycles=True)]))
print("PROPS previews", written)
print("PROPS done in", round(time.time() - t0, 1), "s;", "all checks passed" if not check.fails else f"FAILED: {check.fails}")
if check.fails:
    sys.exit(1)
