# Costume pieces + variants for the three directions. Faces -Y; back is +Y; her right is -X.
import math
from kit import ellipsoid, lathe, limb, torus, strip, box, blade
from body import STAND

POSE = STAND  # set by build before calling a variant
DRAWN = False  # sword in hand: the scabbard on her back is empty


# ---------- clothing ----------
def tunic(hem=0.80, flare=0.20, tag="cloth", belt_tag="leather", waist=1.08):
    prof = [(1.43, 0.10), (1.40, 0.175), (1.30, 0.158), (1.18, 0.135), (waist, 0.118), (waist - 0.08, 0.165), (hem, flare)]
    lo, hi = hem, 1.43
    pr = [((z - lo) / (hi - lo), r) for z, r in prof][::-1]
    lathe("tunic", (0, 0.005, lo), (0, 0.005, hi), pr, tag, sx=1.0, sy=0.8, segs=28)
    torus("belt", (0, 0.004, waist), 0.12, 0.022, belt_tag, sy=0.8)
    ellipsoid("chest", (0, -0.025, 1.265), (0.135, 0.098, 0.1), tag)


def robe(hem=0.06, tag="cloth", waist=1.08, belt_tag="cloth2"):
    prof = [(1.43, 0.10), (1.40, 0.175), (1.30, 0.158), (1.18, 0.14), (waist, 0.13), (0.85, 0.185), (0.45, 0.20), (hem, 0.22)]
    pr = [((z - hem) / (1.43 - hem), r) for z, r in prof][::-1]
    lathe("robe", (0, 0.005, hem), (0, 0.005, 1.43), pr, tag, sx=1.0, sy=0.78, segs=28)
    torus("obi", (0, 0.004, waist), 0.13, 0.035, belt_tag, sy=0.8)
    ellipsoid("chest", (0, -0.025, 1.265), (0.135, 0.098, 0.1), tag)


def torn_hem(z=0.08, tag="cloth", n=7):
    for i in range(n):
        a = math.pi * (0.15 + 0.7 * i / (n - 1))
        x, y = -math.cos(a) * 0.2, math.sin(a) * 0.14
        strip("tear", [(x, y, z + 0.02), (x * 1.05, y * 1.05, z - 0.05 - 0.03 * (i % 3))], [0.07, 0.03], tag, normal=(x, y, 0))


def _lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def sleeves(to="wrist", r=0.05, tag="cloth"):
    for side in ("R", "L"):
        jn = POSE[side]
        sh, el = jn["shoulder"], jn["elbow"]
        wr = _lerp(el, jn["wrist"], 0.85)
        ellipsoid("sl_sh", sh, (0.06, 0.06, 0.058), tag)
        limb("sl_u", sh, el, r, r * 0.92, tag)
        if to == "wrist":
            limb("sl_f", el, wr, r * 0.92, r * 0.85, tag, joint=False)


def tied_trousers(tie=0.10, puff=0.098, tag="cloth2", tie_tag="accent", wraps="wrap"):
    """tie = fraction down the shin where the knee tie sits."""
    for side in ("R", "L"):
        jn = POSE[side]
        top = (jn["hip"][0] * 1.05, jn["hip"][1], jn["hip"][2] + 0.09)
        t = _lerp(jn["knee"], jn["ankle"], tie)
        lathe("hakama", top, t, [(0, 0.10), (0.25, 0.097), (0.6, puff), (0.88, puff * 0.85), (1.0, 0.055)], tag, segs=18)
        ax = tuple(b - a for a, b in zip(jn["knee"], jn["ankle"]))
        import math as _m
        ang = _m.degrees(_m.atan2(ax[1], -ax[2]))
        torus("ashiyui", t, 0.058, 0.014, tie_tag, rot=(ang, 0, 0))
        limb("legwrap", t, _lerp(jn["knee"], jn["ankle"], 0.95), 0.057, 0.04, wraps, joint=False, mid=0.062)
    ellipsoid("seat", (0, 0.0, 0.92), (0.15, 0.115, 0.10), tag)


def boots(tag="leather"):
    for side in ("R", "L"):
        jn = POSE[side]
        an = jn["ankle"]
        ellipsoid("boot", (an[0], an[1] - 0.065, 0.05), (0.052, 0.135, 0.05), tag, rot=(0, 0, jn["foot_yaw"]))


# ---------- hair ----------
def hair_cap(tag="hair", back=0.0):
    ellipsoid("hair_cap", (0, 0.022, 1.618), (0.079, 0.097, 0.1), tag)
    ellipsoid("hair_back", (0, 0.055 + back, 1.565), (0.074, 0.062, 0.08), tag)


def hair_topknot_bar(tag="hair", tie="accent"):  # haniwa-woman flat bun on top
    hair_cap(tag)
    ellipsoid("knot_bun", (0, 0.04, 1.712), (0.04, 0.085, 0.032), tag, rot=(12, 0, 0))
    torus("knot_tie", (0, 0.035, 1.705), 0.028, 0.009, tie, rot=(90, 0, 90))


def hair_bob(tag="hair"):
    hair_cap(tag)
    lathe("bob", (0, 0.04, 1.49), (0, 0.025, 1.67), [(0, 0.07), (0.25, 0.088), (0.7, 0.09), (1, 0.05)], tag, sx=0.98, sy=0.95)


def hair_long_tail(tag="hair", tie="accent", length=0.55):
    hair_cap(tag)
    top = 1.56
    pts = [(0, 0.11, top), (0, 0.13, top - 0.12), (0.01, 0.14, top - length * 0.6), (0.02, 0.135, top - length)]
    lathe("tail", pts[0], pts[-1], [(0, 0.035), (0.3, 0.045), (0.8, 0.032), (1, 0.01)], tag, sx=1.2, sy=0.9,
          offsets=[(0, 0), (0, 0.02), (0, 0.03), (0, 0.0)][:4] if False else None)
    for z in (top - 0.02, top - length * 0.45):
        torus("tail_tie", (0.005, 0.125, z), 0.04, 0.01, tie)


def hair_long_loose(tag="hair"):
    hair_cap(tag, back=0.01)
    lathe("loose", (0, 0.06, 1.66), (0, 0.075, 1.05), [(0, 0.03), (0.1, 0.085), (0.35, 0.11), (1, 0.09)], tag, sx=1.25, sy=0.55)


def hood(up=True, tag="pelt"):
    if up:
        ellipsoid("hood", (0, 0.045, 1.615), (0.105, 0.12, 0.125), tag)
        ellipsoid("hood_ears", (0, 0.07, 1.70), (0.05, 0.05, 0.04), tag)
    else:
        torus("hood_down", (0, 0.07, 1.43), 0.14, 0.05, tag, sy=0.8, rot=(-25, 0, 0))


# ---------- accessories ----------
def magatama(tag="accent", bead="bone"):
    torus("cord", (0, -0.03, 1.36), 0.11, 0.006, tag, sy=0.95, rot=(-55, 0, 0))
    for i, x in enumerate((-0.04, 0.0, 0.04)):
        ellipsoid("bead", (x, -0.115, 1.30 - (0.015 if i == 1 else 0)), (0.016, 0.012, 0.022), bead, rot=(0, 25, 0))


def trophy_ribbon(tag="accent2", side=1):  # stolen guardian ribbon on her left hip
    x = side * 0.13
    strip("ribbon_a", [(x, -0.06, 1.08), (x + side * 0.03, -0.07, 0.85), (x + side * 0.05, -0.06, 0.62)], [0.10, 0.09, 0.07], tag, normal=(1, 0, 0))
    strip("ribbon_b", [(x + side * 0.01, -0.03, 1.08), (x + side * 0.06, -0.02, 0.88), (x + side * 0.10, 0.0, 0.72)], [0.08, 0.07, 0.05], tag, normal=(1, 0, 0))


def tasuki(tag="accent"):  # red cords crossing in an X over the back
    for s in (-1, 1):
        strip("tasuki", [(s * 0.15, -0.02, 1.43), (s * 0.03, 0.115, 1.27), (-s * 0.10, 0.10, 1.10), (-s * 0.14, 0.0, 1.06)],
              [0.025] * 4, tag, normal=(0, 1, 0))


def bone_pauldron(tag="bone", side=1):  # left shoulder: the cat's perch
    ellipsoid("pauldron", (side * 0.18, 0.0, 1.43), (0.085, 0.09, 0.045), tag, rot=(0, side * -20, 0))
    for i in range(3):
        ellipsoid("claw", (side * (0.15 + 0.035 * i), -0.07, 1.40 - 0.01 * i), (0.012, 0.012, 0.04), tag, rot=(20, side * 30, 0))


def trophies(tag="bone"):
    for i, x in enumerate((-0.14, -0.10)):
        ellipsoid("horn", (x, -0.07, 1.00 - 0.03 * i), (0.016, 0.016, 0.07), tag, rot=(0, -15, 0))


def pelt(tag="pelt", side=1, cape=0.0):
    ellipsoid("pelt_sh", (side * 0.12, 0.01, 1.425), (0.13, 0.11, 0.05), tag, rot=(0, side * -18, 0))
    ellipsoid("pelt_blade", (side * 0.08, 0.10, 1.31), (0.12, 0.035, 0.12 + cape * 0.25), tag, rot=(0, side * 10, 0))
    strip("pelt_tail", [(side * 0.17, 0.08, 1.40), (side * 0.19, 0.11, 1.20), (side * 0.18, 0.12, 0.98 - cape * 0.2)], [0.07, 0.06, 0.03], tag, normal=(0, 1, 0), thick=0.02)
    ellipsoid("pelt_paw", (side * 0.06, -0.10, 1.32), (0.028, 0.02, 0.08), tag)
    if cape:
        lathe("pelt_cape", (0, 0.10, 1.40), (0, 0.13, 1.40 - cape), [(0, 0.15), (1, 0.19)], tag, sx=1.0, sy=0.25)


def veil(tag="cloth"):
    ellipsoid("veil_top", (0, 0.035, 1.615), (0.092, 0.11, 0.098), tag)
    lathe("veil_fall", (0, 0.05, 1.60), (0, 0.07, 1.30), [(0, 0.09), (0.5, 0.13), (1, 0.15)], tag, sx=1.1, sy=0.6)


def sealed_sword(scab="metal", hilt="leather", ring="metal", wrapped=False):
    """Sealed form across the back: ring pommel over the right shoulder, ~1.0 m total."""
    mouth, tip, pommel = (-0.12, 0.135, 1.45), (0.22, 0.14, 0.66), (-0.20, 0.13, 1.64)
    lathe("scabbard", mouth, tip, [(0, 0.028), (0.9, 0.024), (1, 0.012)], "cloth" if wrapped else scab, sx=1.5, sy=0.8, side=(0, 1, 0), segs=12)
    if DRAWN:
        return
    lathe("grip", pommel, mouth, [(0, 0.016), (1, 0.017)], hilt, segs=10)
    torus("ring_pommel", pommel, 0.035, 0.008, ring, rot=(90, 0, -25))
    box("guard_plate", mouth, (0.05, 0.05, 0.012), ring, rot=(0, -20, 0))


def drawn_sword(form="greatsword", grip=None, d=None, metal="metal", hilt="leather", flat=None):
    """Sword in hand. Greatsword ~1.84 m (blade 1.50), katana ~1.05 m (blade 0.80). Ring pommel on both."""
    from mathutils import Vector
    g = Vector(grip or POSE["grip"])
    d = Vector(d or POSE["blade_dir"]).normalized()
    wv = Vector(flat).normalized() if flat else d.cross(Vector((1, 0, 0))).normalized()  # width axis
    if form == "greatsword":
        guard, pommel = g + d * 0.13, g - d * 0.21
        blade("gs_blade", guard, d, 1.50, 0.13, 0.105, 0.022, metal, flat=wv, tip=0.09)
        box("gs_guard", guard, (0.06, 0.05, 0.05), metal)
        rr = 0.052
    else:
        guard, pommel = g + d * 0.09, g - d * 0.15
        blade("kt_blade", guard, d, 0.80, 0.034, 0.028, 0.008, metal, flat=wv, curve=-0.035, tip=0.08)
        box("kt_guard", guard, (0.05, 0.05, 0.012), metal)
        rr = 0.036
    lathe("grip", pommel, guard, [(0, 0.019), (1, 0.021)], hilt, segs=10)
    c = pommel - d * rr
    import math as _m
    from kit import torus as _t
    ring = _t("ring_pommel", (0, 0, 0), rr, rr * 0.22, metal)
    ring.rotation_mode = "QUATERNION"
    ring.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(wv.cross(d))
    ring.location = c


# ---------- round 2 (Kofun only) ----------
def _arc_skirt(name, z0, z1, r0, r1, tag, gaps=((-90, 26), (90, 26)), pleats=14, sy=0.8, segs=64):
    """Skirt from z0 (waist) down to z1, radius r0->r1, open at `gaps` [(centre_deg, width_deg)] (0 deg = front)."""
    import bmesh, math
    from kit import _obj
    bm = bmesh.new()
    def open_at(a):
        for c, w in gaps:
            d = (a - c + 180) % 360 - 180
            if abs(d) < w / 2:
                return True
        return False
    angs = [360 * i / segs for i in range(segs)]
    rows = []
    for t in (0, 0.35, 1):
        z = z0 + (z1 - z0) * t
        r = r0 + (r1 - r0) * (t ** 0.8)
        row = []
        for a in angs:
            rr = r * (1 + 0.05 * t * math.cos(math.radians(a) * pleats))
            ra = math.radians(a)
            row.append(bm.verts.new((math.sin(ra) * rr, -math.cos(ra) * rr * sy, z)))
        rows.append(row)
    for ra, rb in zip(rows, rows[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            if open_at(angs[i]) or open_at(angs[j]):
                continue
            bm.faces.new((ra[i], ra[j], rb[j], rb[i]))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.008)
    return _obj(name, bm, tag)


def mo_skirt(hem=0.52, tag="cloth3"):  # short pleated Kofun women's skirt, split at the sides
    _arc_skirt("mo", 1.07, hem, 0.135, 0.215, tag)


def comb(tag="bone"):
    box("comb", (0, -0.035, 1.705), (0.11, 0.012, 0.03), tag, rot=(-10, 0, 0))


def bracers(tag="leather", trim="accent"):
    for side in ("R", "L"):
        jn = POSE[side]
        a, b = _lerp(jn["elbow"], jn["wrist"], 0.35), _lerp(jn["elbow"], jn["wrist"], 1.0)
        limb("bracer", a, b, 0.05, 0.042, tag, joint=False)


def ward_paint(tag="accent"):  # red ward marks: under the eyes and down the sword (right) forearm
    for s in (-1, 1):
        ellipsoid("ward_eye", (s * 0.035, -0.083, 1.575), (0.022, 0.006, 0.006), tag)
    jn = POSE["R"]
    for t in (0.2, 0.45, 0.7):
        p = _lerp(jn["elbow"], jn["wrist"], t)
        ellipsoid("ward_arm", (p[0] - 0.004, p[1] - 0.035, p[2]), (0.02, 0.006, 0.007), tag)


def deer_bones(tag="bone", side=-1):  # scorched deer shoulder blades for divination, right hip
    for i in range(3):
        ellipsoid("deer_bone", (side * (0.15 + 0.02 * i), -0.02 - 0.03 * i, 0.98 - 0.04 * i), (0.012, 0.04, 0.07), tag, rot=(10, 0, side * 15))


def hair_mizura(tag="hair", tie="accent"):  # twin side loops
    hair_cap(tag)
    for s in (-1, 1):
        torus("mizura", (s * 0.10, 0.02, 1.53), 0.05, 0.022, tag, rot=(0, 90, 0), sy=1.6)
        torus("mizura_tie", (s * 0.10, 0.02, 1.585), 0.026, 0.008, tie, rot=(0, 0, 0))


def tanko(tag="iron"):  # riveted iron cuirass, clamshell, to the hips
    lathe("tanko", (0, 0.005, 0.90), (0, 0.005, 1.42), [(0, 0.20), (0.35, 0.15), (0.6, 0.155), (0.85, 0.17), (1, 0.13)], tag, sx=1.0, sy=0.78, segs=24)
    for z in (1.0, 1.15, 1.30):
        torus("tanko_band", (0, 0.005, z), 0.155 if z > 1.1 else 0.17, 0.01, tag, sy=0.8)


def beaked_helmet(tag="iron", crest="accent2"):
    ellipsoid("helm", (0, 0.01, 1.63), (0.10, 0.115, 0.10), tag)
    box("helm_beak", (0, -0.11, 1.645), (0.15, 0.10, 0.025), tag, rot=(-12, 0, 0))
    lathe("helm_neck", (0, 0.02, 1.48), (0, 0.02, 1.60), [(0, 0.14), (1, 0.105)], tag, sx=1.0, sy=0.95)
    box("helm_crest", (0, 0.02, 1.76), (0.02, 0.14, 0.05), crest)


def tall_shield(tag="wood", side=1):
    box("shield", (side * 0.30, -0.18, 0.80), (0.05, 0.50, 1.25), tag, rot=(0, 0, side * -20))


def spear(tag="wood", head="iron", side=-1):
    lathe("spear_shaft", (side * 0.28, -0.06, 0.02), (side * 0.30, -0.06, 2.30), [(0, 0.015), (1, 0.013)], tag, segs=8)
    blade("spear_head", (side * 0.30, -0.06, 2.30), (0, 0, 1), 0.28, 0.06, 0.04, 0.012, head, tip=0.4)


# ---------- variants ----------
def A1():  # Haniwa outlaw: flat top-knot, magatama, red cords, stolen ribbon
    tunic(); sleeves(); tied_trousers(); boots(); hair_topknot_bar(); magatama(); trophy_ribbon(); sealed_sword()


def A2():  # short bob + red X cords on the back (back identity)
    tunic(hem=0.84); sleeves(to="elbow", r=0.06); tied_trousers(); boots(); hair_bob(); tasuki(); magatama(); sealed_sword()


def A3():  # long tail bound in red, the most readable back
    tunic(); sleeves(); tied_trousers(); boots(); hair_long_tail(); magatama(); trophy_ribbon(); sealed_sword()


def A4():  # A + B's monster trophies: bone pauldron on the left = cat perch
    tunic(hem=0.82); sleeves(); tied_trousers(); boots(); hair_topknot_bar(); magatama(); bone_pauldron(); trophies(); trophy_ribbon(); sealed_sword()


def B1():  # mountain hunter, hood down, pelt over the left shoulder
    tunic(hem=0.86, flare=0.17); sleeves(); tied_trousers(tie=0.18, puff=0.092); boots(); hair_bob(); hood(up=False); pelt(); trophies(); sealed_sword()


def B2():  # hunter, hood up, pelt cape
    tunic(hem=0.86, flare=0.17); sleeves(); tied_trousers(tie=0.18, puff=0.092); boots(); hood(up=True); pelt(cape=0.6); trophies(); sealed_sword()


def C1():  # mourner: long narrow undyed robe, loose hair, torn hem
    robe(); sleeves(r=0.06); boots(); hair_long_loose(); torn_hem(); sealed_sword()


def C2():  # mourner with a headcloth, sword wrapped in cloth
    robe(); sleeves(r=0.06); boots(); hair_cap(); veil(); torn_hem(); sealed_sword(wrapped=True)


def A5():  # A4 refined from Kofun research: short split mo, comb, bracers, ward paint, deer bones
    tunic(hem=0.92); sleeves(); tied_trousers(); boots(); mo_skirt(); hair_topknot_bar(); comb(); magatama(); bone_pauldron()
    bracers(); ward_paint(); deer_bones(); trophy_ribbon(); sealed_sword()


def A6():  # A5 with twin side loops (mizura) instead of the top-knot
    tunic(hem=0.92); sleeves(); tied_trousers(); boots(); mo_skirt(); hair_mizura(); magatama(); bone_pauldron()
    bracers(); ward_paint(); deer_bones(); trophy_ribbon(); sealed_sword()


def G1():  # guardian: long robe, riveted iron cuirass, beaked helmet, tall shield, spear
    robe(tag="cloth"); sleeves(r=0.055); boots(); tanko(); beaked_helmet(); tall_shield(); spear()


VARIANTS = [("A1", A1), ("A2", A2), ("A3", A3), ("A4", A4), ("B1", B1), ("B2", B2), ("C1", C1), ("C2", C2), ("A5", A5), ("A6", A6)]

PAL_A = dict(skin=(0.80, 0.62, 0.50), cloth=(0.74, 0.68, 0.56), cloth2=(0.46, 0.40, 0.33), accent=(0.62, 0.11, 0.07),
             accent2=(0.90, 0.88, 0.82), hair=(0.05, 0.045, 0.045), leather=(0.22, 0.15, 0.10), metal=(0.13, 0.13, 0.15),
             wrap=(0.40, 0.36, 0.30), bone=(0.86, 0.82, 0.70), pelt=(0.35, 0.25, 0.16))
PAL_B = dict(PAL_A, cloth=(0.16, 0.20, 0.33), cloth2=(0.30, 0.26, 0.22), wrap=(0.42, 0.38, 0.32), pelt=(0.38, 0.27, 0.17))
PAL_C = dict(PAL_A, cloth=(0.86, 0.84, 0.79), cloth2=(0.30, 0.28, 0.27), accent=(0.40, 0.16, 0.45), wrap=(0.5, 0.48, 0.45))
PAL_A = dict(PAL_A, cloth3=(0.52, 0.12, 0.08))
PAL_G = dict(PAL_A, cloth=(0.20, 0.24, 0.30), cloth2=(0.25, 0.27, 0.30), iron=(0.28, 0.28, 0.30), accent2=(0.85, 0.85, 0.82), wood=(0.42, 0.32, 0.22))
PALETTES = dict(A=PAL_A, B=PAL_B, C=PAL_C, G=PAL_G)
