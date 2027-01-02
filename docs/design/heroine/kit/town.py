# People and animals of the Common ring, rough blockouts. Design: docs/design/city/TOWNSPEOPLE_ROUND1.md, GANG.md.
# Faces -Y, right = -X. Carried things are named ld_*: they are left out of the body-width check.
import colorsys, math
import bpy
from mathutils import Vector
import body, kit
import costume as C
from kit import box, ellipsoid, lathe, limb, strip, torus


def rgb(h):  # "#RRGGBB" -> linear, which is what object colours want
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v)


BAST, HEMP, TAN, DARK, WALNUT, MUD = "#8C7753", "#A08A63", "#9A7448", "#4E3D30", "#6B4C34", "#5F5A48"
STRAW, GARDENIA, LEAF, DUSK, ASH, PALE = "#BFA04A", "#D09A35", "#76804A", "#6A4B5E", "#B9B0A0", "#D9D5C8"
# Every tag the kit can use is listed, because the kit's own defaults are the heroine's red.
BASE = dict(skin="#C79A77", hair="#231E1C", cloth=HEMP, cloth2=WALNUT, cloth3=WALNUT, accent=DARK, accent2=ASH, leather="#3B2A1E",
            wrap=BAST, bone="#D8CDB0", pelt="#5A4530", metal="#4A4A4C", mud=MUD, band=DARK, patch=WALNUT, patch2=MUD, belt="#3B2A1E",
            wood="#8A6A48", wood2="#6A5038", wood3="#A98A60", reed="#B59A62", reed2="#94794A", rope="#A08C60", grass="#8F8650",
            clay="#A3704A", clay2="#7C5A40", leaf="#64703F", stock=GARDENIA, pale=PALE, ash=ASH, dye="#C9A23C", dye2="#2E2822",
            bird="#1D1F1E", beak="#B59A50", grey="#8E8880", ground="#C6B893", horse="#9A7A50", horse2="#4A382A", ox="#2C2522", ox2="#55443A",
            horn="#CFC3A2", pig="#3E332C", dog="#8C6B45", baby="#D0BF9C", ochre="#8A6234", stone="#7D7A72", bark="#4A3626")


# ---------- poses ----------
def _arm(elbow, wrist, hand):  # given for the right side (x < 0)
    return dict(elbow=elbow, wrist=wrist, hand=hand)


DOWN = {}
FRONT = _arm((-0.235, -0.06, 1.11), (-0.15, -0.27, 1.07), (-0.13, -0.33, 1.08))
HUG = _arm((-0.24, -0.12, 1.16), (-0.13, -0.36, 1.20), (-0.06, -0.42, 1.21))
HIP = _arm((-0.30, 0.02, 1.13), (-0.21, -0.11, 0.99), (-0.17, -0.13, 0.96))
SHOULDER = _arm((-0.26, -0.10, 1.16), (-0.21, -0.20, 1.36), (-0.19, -0.20, 1.43))
UP = _arm((-0.33, -0.05, 1.50), (-0.25, -0.05, 1.73), (-0.23, -0.04, 1.80))
POLE = _arm((-0.25, -0.08, 1.13), (-0.28, -0.26, 1.22), (-0.29, -0.31, 1.26))
OUT = _arm((-0.38, 0.0, 1.22), (-0.46, -0.10, 1.00), (-0.47, -0.13, 0.93))
YOKE = _arm((-0.40, 0.02, 1.36), (-0.52, -0.02, 1.52), (-0.55, -0.02, 1.56))
WIDE = dict(hip=(-0.10, 0.0, 0.88), knee=(-0.19, -0.03, 0.48), ankle=(-0.25, 0.02, 0.08), foot_yaw=-12)


def pose(r=DOWN, l=DOWN, legs=None, l_legs=None):
    R = dict(body.STAND["R"], **r, **(legs or {}))
    L = dict(body.STAND["R"], **l, **(l_legs if l_legs is not None else legs or {}))
    return dict(R=R, L=body._mirror(L))


def stand(r=DOWN, l=DOWN, legs=None, l_legs=None):
    p = pose(r, l, legs, l_legs)
    C.POSE = p
    body.mannequin(p, bust=False)
    return p


def _mine(prefix=""):
    return [o for o in kit.ROOT.children if o.name.startswith(prefix)]


def warp(fn, objs=None):  # bend or scale the whole figure, which is how the fixed mannequin gets other ages and builds
    for o in objs or _mine():
        for v in o.data.vertices:
            v.co = fn(v.co.copy())


def build(sx=1.0, sz=1.0, sy=None, bend=0.0):
    def f(c):
        if bend and c.z > 0.9:
            c.y -= bend * (c.z - 0.9)
            c.z -= bend * bend * 0.35 * (c.z - 0.9)
        if bend:
            c.y += bend * 0.22 * min(1.0, c.z / 0.9)  # hips back, so the weight stays over the feet
        return Vector((c.x * sx, c.y * (sy or sx), c.z * sz))
    warp(f)


def drop(dz):
    warp(lambda c: Vector((c.x, c.y, c.z - dz)))


def sit(seat, r=DOWN, l=DOWN, knees_up=False, spread=0.12, one_leg=False):
    """Seated on something `seat` high. Draws the body at standing height; call drop(the returned dz) last."""
    dz = 0.84 - seat
    if knees_up:
        leg = dict(hip=(-0.09, 0.0, 0.90), knee=(-spread, -0.34, 1.16 if seat < 0.3 else 1.10), ankle=(-spread, -0.40, dz + 0.06 if seat < 0.3 else 0.72), foot_yaw=0)
    else:
        leg = dict(hip=(-0.09, 0.0, 0.90), knee=(-spread, -0.40, 0.90), ankle=(-spread - 0.02, -0.42, max(dz + 0.08, 0.48)), foot_yaw=0)
    p = stand(r, l, leg)
    for o in _mine("foot"):
        bpy.data.objects.remove(o, do_unlink=True)
    if one_leg:  # his right leg ends below the knee
        for o in [o for o in _mine("calf") if o.data.vertices[0].co.x < 0]:
            bpy.data.objects.remove(o, do_unlink=True)
        limb("stump", p["R"]["knee"], (p["R"]["knee"][0], -0.43, 0.80), 0.055, 0.052, "cloth")
    for s in (("L",) if one_leg else ("R", "L")):
        a = p[s]["ankle"]
        ellipsoid("foot", (a[0], a[1] - 0.065, a[2] - 0.035), (0.046, 0.128, 0.042), "skin")
    return dz


# ---------- clothes ----------
def poncho(hem=0.50, flare=0.20, tag="cloth", belt="belt", caps=True):
    C.tunic(hem=hem, flare=flare, tag=tag, belt_tag=belt)
    if caps:  # the wide cloth hangs over the upper arm
        for s in ("R", "L"):
            j = C.POSE[s]
            limb("cap", j["shoulder"], C._lerp(j["shoulder"], j["elbow"], 0.55), 0.064, 0.07, tag, joint=False)


def hem_band(hem, depth=0.16, flare=0.205, tag="band"):
    lathe("hem_band", (0, 0.005, hem - 0.004), (0, 0.005, hem + depth), [(0, flare), (1, flare * 0.965)], tag, sy=0.8, segs=28)


def over(hem=0.74, tag="cloth2", flare=0.205):  # short second layer, step 4
    lathe("over", (0, 0.005, hem), (0, 0.005, 1.43), [(0, flare), (0.45, 0.15), (0.75, 0.175), (0.95, 0.185), (1, 0.11)], tag, sy=0.83, segs=28)
    torus("belt", (0, 0.004, 1.08), 0.15, 0.022, "belt", sy=0.83)


def wrap_one(hem=0.55, tag="cloth"):  # one bare shoulder
    lathe("wrap", (0, 0.005, hem), (0, 0.005, 1.28), [(0, 0.20), (0.55, 0.165), (0.72, 0.125), (1, 0.15)], tag, sy=0.8, segs=28)
    torus("belt", (0, 0.004, 1.08), 0.125, 0.022, "belt", sy=0.8)
    strip("wrap_strap", [(0.05, -0.115, 1.22), (0.13, -0.09, 1.40), (0.14, 0.02, 1.46), (0.10, 0.10, 1.34), (0.03, 0.11, 1.2)], [0.16, 0.13, 0.12, 0.13, 0.16], tag, normal=(0, 1, 0), thick=0.012)


def loose_trousers(tag="cloth2"):
    for s in ("R", "L"):
        j = C.POSE[s]
        lathe("trousers", (j["hip"][0], 0, 0.97), (j["ankle"][0], 0.01, 0.13), [(0, 0.10), (0.5, 0.098), (1, 0.085)], tag, segs=18)


def long_skirt(hem=0.15, tag="cloth2"):
    C._arc_skirt("mo", 1.07, hem, 0.135, 0.235, tag, gaps=(), pleats=18)


def apron(tag="band", hem=0.55):
    strip("apron", [(0, -0.115, 1.10), (0, -0.165, 0.95), (0, -0.175, hem)], [0.24, 0.30, 0.32], tag, normal=(0, 1, 0), thick=0.008)


def patch(x, z, w=0.10, h=0.12, tag="patch", y=-0.155):
    ellipsoid("patch", (x, y, z), (w / 2, 0.02, h / 2), tag)


def lap(tag="cloth", one_leg=False):  # cloth over a seated person's thighs
    for s in ("R", "L"):
        j = C.POSE[s]
        limb("lap", (j["hip"][0], 0, 0.90), j["knee"], 0.115, 0.085, tag)
    ellipsoid("seat", (0, 0.0, 0.90), (0.19, 0.14, 0.09), tag)


def straw_cape(hem=0.55, r=0.30, tag="grass", top=1.46, fringe=True):
    lathe("cape", (0, 0.02, hem), (0, 0.02, top), [(0, r), (0.5, r * 0.78), (0.85, r * 0.6), (1, 0.10)], tag, sy=0.82, segs=28)
    for i in range(18 if fringe else 0):
        a = math.tau * i / 18
        x, y = math.cos(a) * r * 0.99, math.sin(a) * r * 0.81
        strip("cape_straw", [(x * 0.9, 0.02 + y * 0.9, hem + 0.22), (x * 1.01, 0.02 + y * 1.01, hem - 0.03 - 0.03 * (i % 3))], [0.06, 0.02], "reed2", normal=(x, y, 0))


# ---------- heads ----------
def hair(kind="back", tag="hair"):
    C.hair_cap(tag)
    if kind == "back":  # bent back and tied
        ellipsoid("bun", (0, 0.135, 1.60), (0.055, 0.05, 0.05), tag)
    elif kind == "knot":  # man's small knot, never the heroine's long flat one
        ellipsoid("knot", (0, 0.07, 1.735), (0.03, 0.03, 0.035), tag)
    elif kind == "loose":
        lathe("loose", (0, 0.07, 1.62), (0, 0.10, 1.24), [(0, 0.08), (0.4, 0.10), (1, 0.06)], tag, sx=1.1, sy=0.5)
    elif kind == "loops":  # small loops at the ear, worn by working men
        for s in (-1, 1):
            ellipsoid("loop", (s * 0.088, 0.02, 1.55), (0.022, 0.028, 0.045), tag)


def beard(tag="hair", long=0.04):
    ellipsoid("beard", (0, -0.055, 1.485 - long / 2), (0.05, 0.045, 0.035 + long), tag)


def headcloth(tag="wrap"):
    torus("headcloth", (0, 0.01, 1.64), 0.085, 0.02, tag, sy=1.15, rot=(-8, 0, 0))
    strip("headcloth_end", [(0.02, 0.11, 1.64), (0.04, 0.15, 1.52)], [0.05, 0.03], tag)


def cone_hat(tag="reed", r=0.25):
    lathe("cone", (0, 0.01, 1.63), (0, 0.01, 1.80), [(0, r), (0.06, r * 0.98), (1, 0.012)], tag, segs=28)


# ---------- loads ----------
def rod(name, a, b, r=0.018, tag="wood", r2=None, segs=8):
    return lathe("ld_" + name, a, b, [(0, r), (1, r2 or r)], tag, segs=segs)


def jar(c, h=0.42, r=0.17, tag="clay", lid=None):
    x, y, z = c
    lathe("ld_jar", (x, y, z), (x, y, z + h), [(0, r * 0.35), (0.2, r * 0.8), (0.55, r), (0.8, r * 0.72), (0.88, r * 0.5), (1, r * 0.66)], tag, segs=20)
    if lid:
        ellipsoid("ld_lid", (x, y, z + h), (r * 0.75, r * 0.75, 0.03), lid)


def basket(c, h=0.25, r=0.17, tag="reed", fill=None, r0=0.75):
    x, y, z = c
    lathe("ld_basket", (x, y, z), (x, y, z + h), [(0, r * r0), (0.9, r), (1, r * 1.03)], tag, segs=20)
    torus("ld_basket_rim", (x, y, z + h), r, 0.014, "reed2")
    if fill:
        ellipsoid("ld_fill", (x, y, z + h), (r * 0.88, r * 0.88, 0.06), fill)


def bundle(c, size, tag="reed", tie="rope", axis=(1, 0, 0)):  # tied sheaf or firewood
    a = Vector(axis) * size[0] / 2
    lathe("ld_bundle", Vector(c) - a, Vector(c) + a, [(0, size[1] * 1.1), (0.3, size[1] * 0.9), (0.5, size[1] * 0.85), (0.7, size[1] * 0.9), (1, size[1] * 1.1)], tag, segs=14)
    for t in (-0.45, 0.45):
        p = Vector(c) + a * t
        o = torus("ld_tie", (0, 0, 0), size[1] * 0.95, 0.014, tie)
        q = Vector((0, 0, 1)).rotation_difference(Vector(axis))
        for v in o.data.vertices:
            v.co = q @ v.co + p


def back_frame(top=2.2, y=0.24):
    for s in (-1, 1):
        rod("frame", (s * 0.15, y - 0.03, 0.80), (s * 0.19, y + 0.02, top), 0.02)
    for z in (0.95, 1.3, 1.7):
        rod("frame_rung", (-0.19, y, z), (0.19, y, z), 0.014)
    for s in (-1, 1):
        strip("ld_strap", [(s * 0.15, y - 0.06, 1.42), (s * 0.13, -0.07, 1.42), (s * 0.15, -0.10, 1.25), (s * 0.17, y - 0.08, 1.05)], [0.045] * 4, "wrap", normal=(0, 1, 0), thick=0.01)


def forehead_strap():
    torus("ld_strap", (0, 0.03, 1.625), 0.092, 0.014, "wrap", sy=1.2, rot=(12, 0, 0))


def hip_cord():  # the gang's: thin, dark, loose at one hip
    strip("hip_cord", [(0.13, -0.09, 1.07), (0.175, -0.11, 0.92), (0.17, -0.12, 0.72), (0.20, -0.11, 0.60)], [0.035, 0.03, 0.03, 0.05], "bark", normal=(0, 1, 0), thick=0.012)


def door_bar(c, length=1.3, rot=(0, 0, 0), mark="ash"):
    o = box("ld_bar", (0, 0, 0), (length, 0.07, 0.11), "wood2")
    m = box("ld_bar_mark", (length * 0.36, -0.037, 0), (0.09, 0.012, 0.06), mark)
    from mathutils import Euler
    e = Euler([math.radians(a) for a in rot]).to_matrix()
    for ob in (o, m):
        for v in ob.data.vertices:
            v.co = e @ v.co + Vector(c)


def cormorant(c, span=0.74, tag="bird"):
    x, y, z = c
    ellipsoid("ld_bird", (x, y, z + 0.16), (0.075, 0.085, 0.16), tag)
    limb("ld_bird_neck", (x, y - 0.02, z + 0.27), (x + 0.03, y - 0.06, z + 0.43), 0.032, 0.024, tag)
    ellipsoid("ld_bird_head", (x + 0.05, y - 0.08, z + 0.455), (0.045, 0.035, 0.03), tag)
    rod("bird_beak", (x + 0.08, y - 0.09, z + 0.46), (x + 0.17, y - 0.10, z + 0.45), 0.012, "beak", 0.006)
    for s in (-1, 1):
        for k, (o, d) in enumerate(((0.34, 0.24), (0.68, 0.28), (1.0, 0.20))):  # three hanging panels per open wing
            x0, x1 = x + s * span * (o - 0.34) * 0.5, x + s * span * o * 0.5
            top = z + 0.30 + 0.05 * math.sin(o * 3)
            strip("ld_wing", [((x0 + x1) / 2, y, top), ((x0 + x1) / 2 + s * 0.02, y, top - d)], [abs(x1 - x0) * 1.12, abs(x1 - x0) * 0.8], tag, normal=(0, 1, 0), thick=0.01)


def baby_back(tag="baby"):
    ellipsoid("ld_baby", (0, 0.20, 1.24), (0.14, 0.12, 0.19), tag)
    ellipsoid("ld_baby_head", (0.01, 0.21, 1.48), (0.085, 0.09, 0.09), "skin")
    ellipsoid("ld_baby_hair", (0.01, 0.23, 1.51), (0.08, 0.08, 0.075), "hair")
    for s in (-1, 1):
        strip("sling", [(s * 0.14, 0.14, 1.36), (s * 0.14, -0.06, 1.41), (s * 0.05, -0.125, 1.24), (-s * 0.13, -0.05, 1.10), (-s * 0.12, 0.12, 1.08)], [0.07] * 5, tag, normal=(0, 1, 0), thick=0.01)


# ---------- the fifteen ----------
def tamoto():
    stand(FRONT, FRONT)
    poncho(hem=0.42, flare=0.21)
    hair("back")
    torus("ld_roll", (0, 0.015, 1.475), 0.165, 0.085, "stock", sy=0.95)
    strip("ld_roll_end", [(0.15, -0.12, 1.44), (0.19, -0.16, 1.26), (0.20, -0.17, 1.0)], [0.10, 0.10, 0.10], "stock", normal=(0, 1, 0), thick=0.02)
    box("ld_folded", (0, -0.36, 1.13), (0.34, 0.22, 0.07), "stock")
    build(1.16, 0.91)


def nawate():
    stand(SHOULDER, DOWN)
    C.tunic(hem=0.76, flare=0.20); C.sleeves(r=0.055); loose_trousers()
    torus("sash", (0, 0.004, 1.06), 0.135, 0.042, "pale", sy=0.82)
    hair("loops"); hair("knot"); beard(long=0.05)
    rod("pole", (-0.80, 0.0, 1.50), (0.80, 0.0, 1.50), 0.02)
    for s in (-1, 1):
        for i in range(8):
            x, n = s * (0.42 + 0.052 * i), 0.55 + 0.13 * ((i * 5) % 4)
            strip("ld_cord", [(x, -0.01, 1.50), (x + 0.01, -0.02, 1.50 - n * 0.5), (x, -0.01, 1.50 - n)], [0.03, 0.028, 0.034], ("rope", "reed2", "bark")[i % 3], normal=(0, 1, 0), thick=0.01)
            for k in range(1, 4):
                ellipsoid("ld_knot", (x, -0.015, 1.50 - n * k / 4), (0.026, 0.02, 0.022), "rope")
    build(0.95, 1.05)


def masame():
    stand(SHOULDER, DOWN)
    poncho(hem=0.40, flare=0.20); over(0.76)
    hair("knot"); beard(long=0.02)
    box("ld_board", (-0.16, -0.12, 1.55), (0.06, 2.1, 0.10), "wood3")
    for i in range(3):  # three hoe blades still joined
        box("ld_hoes", (-0.16, -0.88 + 0.54 * i, 1.55), (0.07, 0.40, 0.30), "wood3")
    build(1.10, 0.98)


def machi():
    stand(HUG, HUG)
    C.tunic(hem=0.80, flare=0.20); C.sleeves(r=0.055); long_skirt(0.17); hem_band(0.165, 0.13, 0.24)
    hair("back", "grey")
    lathe("ld_mat", (0.07, -0.30, 0.16), (0.27, -0.22, 2.08), [(0, 0.125), (1, 0.125)], "reed", segs=20)
    for z in (0.5, 1.72):
        torus("ld_mat_tie", (0.07 + 0.104 * (z - 0.16), -0.30 + 0.04 * (z - 0.16), z), 0.13, 0.014, "rope")
    ellipsoid("ld_mat_end", (0.27, -0.22, 2.08), (0.09, 0.09, 0.02), "reed2")
    build(0.95, 0.90)


def wakachi():
    stand(UP, FRONT)
    poncho(hem=0.40, flare=0.215); apron()
    hair("knot"); beard(long=0.01)
    lathe("ld_tray", (0, 0, 1.755), (0, 0, 1.80), [(0, 0.46), (1, 0.50)], "wood3", segs=32)
    torus("ld_ring", (0, 0.01, 1.735), 0.08, 0.025, "wrap")
    for i in range(12):
        a = math.tau * i / 12
        x, y = math.cos(a) * 0.45, math.sin(a) * 0.45
        rod("string", (x, y, 1.76), (x, y, 1.60), 0.006, "rope")
        ellipsoid("ld_parcel", (x, y, 1.53), (0.06, 0.06, 0.085 + 0.02 * (i % 3)), "leaf")
    box("ld_parcel_hand", (0.09, -0.36, 1.13), (0.15, 0.13, 0.09), "leaf")
    build(1.14, 1.0)


def ninai():
    stand(SHOULDER, SHOULDER)
    poncho(hem=0.56, flare=0.205)
    patch(-0.07, 0.78, 0.13, 0.15); patch(0.09, 0.66, 0.12, 0.13, "patch2"); patch(0.04, 1.22, 0.11, 0.10, y=-0.115)
    hair("back"); forehead_strap(); back_frame(2.30)
    for s in (-1, 1):
        jar((s * 0.16, 0.32, 0.98), 0.44, 0.17); jar((s * 0.15, 0.32, 1.45), 0.42, 0.16, "clay2")
    bundle((0, 0.32, 2.02), (0.72, 0.14), "reed")
    build(1.14, 1.04, bend=0.20)


def komori():
    stand()
    poncho(hem=0.62, flare=0.17, tag="cloth")
    hair("none")
    build(0.80, 0.66)
    lathe("ld_hide", (0, 0, 0.34), (0, 0, 1.24), [(0, 0.36), (0.06, 0.37), (0.75, 0.33), (1, 0.27)], "reed", segs=24)
    for z, r in ((0.36, 0.368), (0.62, 0.362), (0.88, 0.348), (1.10, 0.31)):
        torus("ld_hide_band", (0, 0, z), r, 0.016, "reed2")
    for x in (-0.075, 0.075):  # two peep holes
        ellipsoid("ld_hole", (x, -0.335, 0.98), (0.04, 0.02, 0.028), "hair")


def komori_out():  # the same child with the basket pushed up, so its owner can be seen
    stand(UP, UP)
    poncho(hem=0.58, flare=0.18)
    patch(0.05, 0.80, 0.14, 0.14)
    C.hair_cap()
    warp(lambda c: Vector((c.x * 0.84, c.y * 0.84, c.z * 0.70)))
    lathe("ld_hide", (0, 0.12, 1.16), (0, 0.24, 1.72), [(0, 0.36), (0.06, 0.37), (0.75, 0.33), (1, 0.27)], "reed", segs=24)
    torus("ld_hide_band", (0, 0.12, 1.18), 0.368, 0.02, "reed2", rot=(-12, 0, 0))


def mukashi():
    dz = sit(0.34, FRONT, FRONT, spread=0.20)
    C.tunic(hem=0.84, flare=0.19); lap()
    hair("knot", "grey"); beard("grey", 0.09)
    for s in (-1, 1):
        ellipsoid("ear", (s * 0.082, 0.0, 1.575), (0.018, 0.032, 0.05), "skin")
        for k in range(3):  # our own tattoo: short arcs, brow to cheek
            strip("tattoo", [(s * (0.030 + 0.014 * k), -0.092 + 0.006 * k, 1.625), (s * (0.046 + 0.012 * k), -0.086 + 0.010 * k, 1.55)], [0.006, 0.006], "stone", normal=(0, 1, 0), thick=0.003)
    box("ld_zither", (0, -0.27, 1.035), (1.15, 0.20, 0.05), "wood3")
    for i in range(5):
        box("ld_string", (0, -0.33 + 0.03 * i, 1.066), (1.05, 0.006, 0.006), "pale")
    box("ld_seat", (0, 0.04, dz + 0.16), (0.62, 0.50, 0.32), "wood2")
    drop(dz)
    build(0.96, 0.97)


def nagori():
    stand(UP, DOWN)
    poncho(hem=0.50, flare=0.19); hem_band(0.50, 0.30, 0.198, "mud")
    patch(0.06, 1.18, 0.12, 0.10, "patch2", -0.115)
    C.hair_cap(); beard(long=0.08)
    lathe("ld_mane", (0, 0.14, 1.12), (0, 0.12, 1.97), [(0, 0.30), (0.12, 0.36), (0.45, 0.33), (0.8, 0.17), (1, 0.04)], "hair", sy=0.55, segs=18)
    for i in range(12):
        a = math.pi * i / 11
        x = -math.cos(a) * 0.34
        strip("ld_mat_lock", [(x * 0.9, 0.14 + 0.1 * math.sin(a), 1.30), (x * 1.08, 0.15 + 0.12 * math.sin(a), 1.06 - 0.05 * (i % 3))], [0.07, 0.025], "hair", normal=(0, 1, 0), thick=0.02)
    lathe("ld_circle", (0, 0, 0.0), (0, 0, 0.012), [(0, 0.60), (1, 0.60)], "ground", segs=40)
    build(0.94, 1.0)


def okibi():
    stand(POLE, FRONT)
    poncho(hem=0.50, flare=0.20)
    hair("back", "grey")
    straw_cape(hem=0.56, r=0.315)
    build(1.0, 0.90, bend=0.34)
    rod("ladle", (-0.52, -0.46, 0.62), (0.46, 0.06, 1.72), 0.018)
    ellipsoid("ld_ladle_cup", (0.50, 0.08, 1.77), (0.12, 0.10, 0.085), "clay2")


def somegi():
    p = stand(POLE, DOWN)
    poncho(hem=0.52, flare=0.20); hem_band(0.52, 0.14)
    hair("back")
    for s, t in (("R", "dye"), ("L", "dye2")):  # one arm yellow, one near black
        limb("dyed", p[s]["elbow"], p[s]["wrist"], 0.045, 0.034, t); ellipsoid("dyed_hand", p[s]["hand"], (0.037, 0.053, 0.078), t)
    build(0.94, 1.02)
    rod("drying", (-0.29, -0.33, 0.03), (-0.29, -0.33, 3.05), 0.022)
    pts = [(-0.27 + 0.19 * i, -0.33, 2.94 - 0.045 * i + 0.09 * math.sin(i * 0.95)) for i in range(11)]
    strip("ld_banner", pts, [0.30, 0.30, 0.31, 0.30, 0.31, 0.30, 0.30, 0.31, 0.30, 0.29, 0.26], "dye", normal=(0, 1, 0), thick=0.01)


def migiwa():
    stand(SHOULDER, DOWN)
    wrap_one(0.56); hem_band(0.56, 0.16, 0.203, "mud")
    hair("loose")
    rod("perch", (-0.20, -0.20, 0.95), (-0.20, 0.06, 1.98), 0.02)
    rod("perch_bar", (-0.82, 0.06, 1.98), (0.42, 0.06, 1.98), 0.022)
    cormorant((-0.56, 0.06, 1.98)); cormorant((0.16, 0.06, 1.98))
    build(0.92, 0.97)


def kamebe():
    stand(POLE, HIP)
    poncho(hem=0.44, flare=0.205); apron()
    hair("loops")
    jar((0.40, -0.03, 0.88), 0.50, 0.23, "clay", "leaf")
    rod("paddle", (-0.30, -0.33, 0.04), (-0.30, -0.33, 1.72), 0.02)
    box("ld_paddle_blade", (-0.30, -0.33, 1.92), (0.16, 0.03, 0.46), "wood")
    build(1.10, 0.99)


def hazuna():
    stand(UP, UP)
    poncho(hem=0.58, flare=0.195)
    hair("loose")
    bundle((0, 0.0, 1.95), (1.15, 0.20), "grass")
    for i in range(14):  # loose ends, so it reads as fodder and not as a log
        x = -0.55 + 1.1 * i / 13
        strip("ld_wisp", [(x, -0.14, 1.86), (x * 1.06, -0.2, 1.72 - 0.05 * (i % 3))], [0.05, 0.015], "grass", normal=(0, 1, 0))
    for r in (0.085, 0.065):
        torus("ld_halter", (0.19, -0.02, 0.97), r, 0.016, "rope", rot=(0, 90, 0))
    build(0.95, 1.03)


def hanagi():
    stand(FRONT, DOWN)
    poncho(hem=0.52, flare=0.205); patch(-0.06, 0.74, 0.14, 0.15, "patch2"); patch(0.07, 1.2, 0.11, 0.1, "patch2", -0.115)
    hair("knot"); beard(long=0.05); headcloth()
    rod("goad", (-0.13, 1.0, 1.02), (-0.13, -1.55, 1.18), 0.018)
    build(1.05, 0.97, bend=0.14)


# ---------- the Eaves ----------
def tanomi():
    stand(YOKE, YOKE)
    poncho(hem=0.44, flare=0.20); hip_cord()
    hair("back", "grey")
    build(0.92, 0.91)
    for i, z in enumerate((1.33, 1.45, 1.57)):
        door_bar((0.04 * (i - 1), 0.11, z), 1.72 - 0.10 * i, mark=("ash", "ochre", "pale")[i])


def _bale(r=0.29):
    lathe("bale", (0, 0.0, 0.66), (0, 0.0, 1.42), [(0, r * 0.72), (0.1, r * 0.95), (0.5, r), (0.9, r * 0.92), (1, r * 0.55)], "reed", sy=0.92, segs=24)
    for z in (0.80, 1.04, 1.28):
        torus("bale_rope", (0, 0, z), r * 0.985, 0.018, "rope", sy=0.92)


def omoshi():
    stand(OUT, OUT, WIDE)
    _bale(0.30); hip_cord()
    hair("knot"); beard(long=0.03); headcloth()
    build(1.16, 1.07)


def masukaki():
    stand(FRONT, FRONT)
    poncho(hem=0.50, flare=0.19); hip_cord()
    hair("knot")
    basket((0, -0.42, 1.05), 0.26, 0.23, "reed", "pale", r0=0.92)
    rod("leveller", (-0.42, -0.42, 1.345), (0.42, -0.42, 1.345), 0.022, "wood2")
    build(0.92, 1.02)


def tsubute():
    dz = sit(1.10, FRONT, DOWN, knees_up=True, spread=0.10)
    wrap_one(0.84); lap()
    hair("none"); hip_cord()
    rod("sling", (-0.13, -0.36, 1.06), (-0.17, -0.44, 0.30), 0.009, "bark"); ellipsoid("ld_pebble", (-0.17, -0.44, 0.27), (0.045, 0.03, 0.05), "stone")
    box("ld_loft", (0, 0.13, dz + 1.05), (1.1, 1.1, 0.09), "wood2")
    for s in (-1, 1):
        rod("loft_post", (s * 0.45, -0.3, dz), (s * 0.45, -0.3, dz + 1.02), 0.05, "wood2")
    ellipsoid("ld_pouch", (0.22, -0.02, 0.93), (0.07, 0.06, 0.08), "leather")
    drop(dz)
    warp(lambda c: Vector((c.x * 0.92, c.y * 0.92, c.z)))


def bar():
    stand(_arm((-0.30, -0.02, 1.14), (-0.30, -0.22, 0.99), (-0.30, -0.28, 0.96)), _arm((-0.30, -0.02, 1.14), (-0.30, -0.22, 0.99), (-0.30, -0.28, 0.96)), WIDE)
    poncho(hem=0.56, flare=0.215); hip_cord(); patch(0.07, 0.72, 0.14, 0.14)
    hair("knot"); beard(long=0.02)
    door_bar((0, -0.30, 0.96), 1.38)
    build(1.06, 1.02)


def leaner():
    crossed = dict(hip=(0.02, 0.0, 0.88), knee=(-0.03, -0.14, 0.50), ankle=(0.13, -0.16, 0.10), foot_yaw=10)
    stand(POLE, HIP, None, crossed)
    wrap_one(0.58); hip_cord()
    hair("none"); headcloth()
    warp(lambda c: Vector((c.x - 0.17 * (c.z - 0.85), c.y, c.z)))
    rod("handle", (0.42, -0.40, 0.02), (-0.58, -0.24, 2.05), 0.02)
    box("ld_socket", (-0.595, -0.238, 2.10), (0.09, 0.06, 0.15), "wood2", rot=(0, -26, 0))
    build(0.95, 1.0)


def bale():
    stand(OUT, OUT, WIDE)
    _bale(0.27); hip_cord()
    hair("loops")
    build(1.0, 0.92)


# ---------- three without a door ----------
def yukue():
    dz = sit(0.10, DOWN, DOWN, knees_up=True, spread=0.14)
    straw_cape(hem=dz + 0.02, r=0.44, top=1.47, tag="cloth")
    warp(lambda c: Vector((c.x, c.y - (0.20 * min(1.0, max(0.0, (1.25 - c.z) / 0.2)) if c.y < 0 else 0), c.z)), _mine("cape"))
    hair("knot"); beard(long=0.05)
    torus("band_mark", (0, 0.003, 1.635), 0.082, 0.007, "ash", sy=1.18)
    for r in (0.12, 0.095, 0.07):
        torus("ld_coil", (-0.52, -0.22, dz + 0.03), r, 0.018, "bark")
    drop(dz)
    build(1.03, 1.05)


def yomogi():
    dz = sit(0.50, _arm((-0.28, -0.06, 1.12), (-0.33, -0.22, 1.20), (-0.35, -0.27, 1.24)), FRONT, spread=0.15, one_leg=True)
    poncho(hem=0.84, flare=0.20); lap()
    hair("loops"); beard(long=0.02)
    basket((0.10, -0.38, 1.02), 0.10, 0.13, "wood3", "pale")
    box("ld_crate", (0, 0.05, dz + 0.235), (0.62, 0.52, 0.47), "wood2")
    a, f = (-0.36, -0.30, dz + 0.02), Vector((-0.37, -0.28, dz + 1.28))
    rod("crutch", a, f, 0.024)
    for s in (-1, 1):
        rod("fork", f, f + Vector((s * 0.15, 0, 0.27)), 0.021)
    ellipsoid("ld_sprig", f + Vector((0.02, -0.03, 0.10)), (0.06, 0.05, 0.10), "leaf")
    for i in range(7):  # the score
        ellipsoid("ld_score", (0.42 + 0.07 * (i % 4), -0.45 - 0.10 * (i // 4), dz + 0.015), (0.022, 0.022, 0.015), "stone")
    drop(dz)
    build(1.06, 1.0)


def hineri():
    p = stand(FRONT, FRONT)
    poncho(hem=0.50, flare=0.195, caps=False)
    for s in ("R", "L"):
        limb("clay_arm", p[s]["elbow"], p[s]["wrist"], 0.044, 0.033, "clay")
    hair("back"); baby_back()
    box("ld_board", (0, -0.42, 1.06), (0.66, 0.30, 0.03), "wood3")
    for i in range(8):
        jar((-0.24 + 0.16 * (i % 4), -0.49 + 0.15 * (i // 4), 1.075), 0.10 + 0.02 * (i % 3), 0.055, ("clay", "clay2")[i % 2])
    build(0.94, 0.92)


# ---------- ten types ----------
def t_porter():
    stand(SHOULDER, FRONT); poncho(hem=0.60, flare=0.20); patch(0.07, 0.78, 0.13, 0.15)
    hair("loops"); forehead_strap(); back_frame(1.85)
    for i in range(3):
        bundle((0, 0.36, 1.05 + 0.27 * i), (0.90 - 0.1 * i, 0.14), "wood2")
    build(1.0, 0.98, bend=0.42)


def t_water():
    stand(UP, DOWN); poncho(hem=0.48, flare=0.19); hair("back")
    torus("ld_ring", (0, 0.01, 1.735), 0.08, 0.025, "wrap"); jar((0, 0.01, 1.74), 0.46, 0.21)
    build(0.94, 1.0)


def t_shopper():
    stand(DOWN, HIP); poncho(hem=0.44, flare=0.21); hair("loose")
    basket((0.36, -0.02, 0.92), 0.24, 0.20, "reed", "leaf")
    build(1.02, 0.95)


def t_seller():
    dz = sit(0.55, _arm((-0.26, -0.06, 1.14), (-0.28, -0.28, 1.14), (-0.28, -0.34, 1.16)), FRONT, spread=0.24)
    poncho(hem=0.84, flare=0.20); lap(); hair("back"); headcloth()
    box("ld_bed", (0, -0.05, dz + 0.26), (1.35, 0.50, 0.52), "wood2")
    jar((0.42, -0.25, dz + 0.52), 0.36, 0.17, "clay2"); basket((-0.48, -0.28, dz + 0.52), 0.16, 0.16, "reed", "pale")
    rod("spoon", (-0.28, -0.36, 1.12), (-0.28, -0.42, 1.48), 0.012, "wood3"); ellipsoid("ld_cup", (-0.28, -0.43, 1.52), (0.05, 0.03, 0.05), "wood3")
    drop(dz)


def t_field():
    stand(SHOULDER, DOWN); poncho(hem=0.62, flare=0.20); hem_band(0.62, 0.2, 0.203, "mud"); hair("loops"); cone_hat()
    rod("hoe", (-0.16, -0.40, 1.28), (-0.34, 0.55, 1.78), 0.018); box("ld_hoe_blade", (-0.35, 0.57, 1.66), (0.17, 0.05, 0.30), "wood2", rot=(25, 0, 0))
    build(1.0, 0.97)


def t_maker():
    stand(FRONT, HIP); poncho(hem=0.40, flare=0.20); over(0.78); hair("back")
    lathe("ld_reeds", (0.30, 0.15, 0.50), (0.42, 0.22, 2.05), [(0, 0.10), (0.3, 0.075), (0.7, 0.085), (1, 0.15)], "grass", segs=14)
    basket((-0.12, -0.40, 1.02), 0.14, 0.14, "reed")
    build(0.98, 0.99)


def t_carer():
    stand(HIP, DOWN); poncho(hem=0.50, flare=0.20); hair("back"); baby_back("cloth2")
    for z in (0.60, 0.42):
        ellipsoid("ld_gourd", (0.30, -0.02, z), (0.10, 0.10, 0.11), "clay2")
    rod("gourd_cord", (0.285, -0.01, 0.80), (0.30, -0.02, 0.5), 0.008, "rope")
    build(0.92, 0.92)


def t_elder():
    stand(_arm((-0.24, -0.12, 1.16), (-0.24, -0.34, 1.10), (-0.24, -0.40, 1.10)), DOWN); poncho(hem=0.44, flare=0.20); hair("knot", "grey"); beard("grey", 0.08)
    build(0.94, 0.94, bend=0.50)
    rod("stick", (-0.24, -0.62, 0.02), (-0.23, -0.55, 1.14), 0.018)


def t_fallen():
    stand(HUG, DOWN); poncho(hem=0.66, flare=0.18); hair("loose")
    lathe("mat_shawl", (0, 0.03, 0.78), (0, 0.02, 1.50), [(0, 0.27), (0.6, 0.235), (0.9, 0.20), (1, 0.12)], "reed2", sy=0.78, segs=12)
    bundle((0, 0.20, 1.62), (0.80, 0.11), "reed"); jar((0.30, -0.05, 0.42), 0.24, 0.12, "clay2"); rod("jar_cord", (0.28, -0.02, 0.80), (0.30, -0.05, 0.64), 0.008, "rope")
    build(0.88, 0.95, bend=0.16)


def t_official():
    stand(FRONT, FRONT); C.robe(hem=0.30, tag="cloth", belt_tag="rope"); C.sleeves(r=0.065); hair("knot")
    lathe("cap", (0, 0.02, 1.66), (0, 0.02, 1.76), [(0, 0.088), (1, 0.07)], "cloth", sy=1.1)
    box("ld_measure", (0, -0.40, 1.12), (0.24, 0.24, 0.18), "wood3"); box("ld_measure_in", (0, -0.40, 1.213), (0.19, 0.19, 0.01), "wood2")
    build(0.98, 1.02)


# ---------- animals: along X, facing -X ----------
def beast(L, H, girth, coat, neck=0.5, neck_up=0.5, head=0.5, leg=0.06, tail=0.5, tail_tag=None, x=0.0, y=0.0):
    """L body length, H shoulder height, girth = body half-height. Returns the head's position."""
    bz = H - girth
    ellipsoid("ld_body", (x, y, bz), (L * 0.52, girth * 0.72, girth), coat)
    ellipsoid("ld_chest", (x - L * 0.30, y, bz + girth * 0.05), (L * 0.24, girth * 0.74, girth * 1.0), coat)
    ellipsoid("ld_rump", (x + L * 0.30, y, bz + girth * 0.06), (L * 0.23, girth * 0.74, girth * 0.95), coat)
    for sx in (-0.33, 0.35):
        for s in (-1, 1):
            k = (x + sx * L + (0.03 if sx > 0 else 0), y + s * girth * 0.42, bz * 0.50)
            limb("ld_leg", (x + sx * L, y + s * girth * 0.38, bz), k, leg * 1.7, leg, coat)
            limb("ld_leg", k, (x + sx * L - 0.02, k[1], 0.05), leg * 0.85, leg * 0.75, coat)
            ellipsoid("ld_hoof", (x + sx * L - 0.03, k[1], 0.04), (leg * 1.25, leg, 0.045), "hair")
    a, b = Vector((x - L * 0.42, y, bz + girth * 0.35)), Vector((x - L * 0.42 - neck * 0.75, y, H + neck_up * neck))
    limb("ld_neck", a, b, girth * 0.62, head * 0.30, coat, sy=0.7)
    c = b + Vector((-head * 0.42, 0, -head * 0.22))
    lathe("ld_head", b + Vector((0.05, 0, 0.02)), b + Vector((-head * 0.85, 0, -head * 0.52)), [(0, head * 0.22), (0.3, head * 0.27), (0.75, head * 0.17), (1, head * 0.14)], coat, sy=1.0, sx=0.8)
    t = Vector((x + L * 0.50, y, bz + girth * 0.55))
    limb("ld_tail", t, t + Vector((0.10, 0, -tail)), 0.035, 0.05, tail_tag or coat)
    return b, c


def horse(x=0.0, y=0.0, coat="horse", load=True):
    b, _ = beast(1.15, 1.27, 0.31, coat, neck=0.52, neck_up=0.45, head=0.62, leg=0.05, tail=0.72, tail_tag="horse2", x=x, y=y)
    for i in range(6):  # upright mane
        t = i / 5
        p = Vector((x - 0.40, y, 1.28)).lerp(b + Vector((0.03, 0, 0.14)), t)
        ellipsoid("ld_mane", p + Vector((0.05, 0, 0.06)), (0.07, 0.025, 0.085), "horse2")
    for s in (-1, 1):
        ellipsoid("ld_ear", b + Vector((0.0, s * 0.06, 0.17)), (0.022, 0.018, 0.06), coat)
    torus("ld_halter", b + Vector((-0.34, 0, -0.20)), 0.115, 0.014, "rope", rot=(0, 58, 0), sy=0.85)
    rod("lead", b + Vector((-0.36, 0, -0.30)), (x - 0.95, y - 0.05, 0.55), 0.010, "rope")
    if load:
        box("ld_pad", (x, y, 1.28), (0.50, 0.44, 0.06), "reed")
        for dx in (-0.16, 0.16):
            for s in (-1, 1):
                rod("pack", (x + dx, y + s * 0.26, 1.18), (x + dx, y - s * 0.06, 1.60), 0.02)
        for s in (-1, 1):
            bundle((x, y + s * 0.36, 1.20), (0.62, 0.16), "reed")


def ox(x=0.0, y=0.0, pack=True):
    b, _ = beast(1.35, 1.20, 0.33, "ox", neck=0.34, neck_up=0.02, head=0.52, leg=0.06, tail=0.62, x=x, y=y)
    ellipsoid("ld_hump", (x - 0.36, y, 1.17), (0.20, 0.10, 0.08), "ox")
    for s in (-1, 1):
        p = b + Vector((-0.02, s * 0.09, 0.10))
        q = p + Vector((-0.06, s * 0.17, 0.10))
        rod("horn", p, q, 0.030, "horn", 0.022); rod("horn", q, q + Vector((-0.07, s * 0.02, 0.17)), 0.022, "horn", 0.006)
        ellipsoid("ld_ear", b + Vector((0.03, s * 0.16, 0.03)), (0.03, 0.07, 0.03), "ox2")
    torus("ld_nose_rope", b + Vector((-0.44, 0, -0.27)), 0.055, 0.012, "rope", rot=(0, 70, 0))
    if pack:
        box("ld_pad", (x + 0.02, y, 1.21), (0.52, 0.48, 0.07), "reed")
        rod("saddle", (x - 0.16, y, 1.30), (x + 0.22, y, 1.30), 0.045, "wood")


def pig(x=0.0, y=0.0):
    b, _ = beast(0.78, 0.60, 0.20, "pig", neck=0.16, neck_up=-0.35, head=0.40, leg=0.032, tail=0.12, x=x, y=y)
    for i in range(7):
        ellipsoid("ld_bristle", (x - 0.28 + 0.08 * i, y, 0.62), (0.05, 0.014, 0.045), "pig")
    for s in (-1, 1):
        ellipsoid("ld_ear", b + Vector((-0.02, s * 0.06, 0.09)), (0.02, 0.03, 0.05), "pig")


def dog(x=0.0, y=0.0):
    b, _ = beast(0.52, 0.48, 0.125, "dog", neck=0.17, neck_up=0.55, head=0.19, leg=0.024, tail=0.02, x=x, y=y)
    torus("ld_curl", (x + 0.29, y, 0.50), 0.055, 0.025, "dog", rot=(90, 0, 0))
    for s in (-1, 1):
        ellipsoid("ld_ear", b + Vector((0.0, s * 0.035, 0.08)), (0.014, 0.02, 0.035), "dog")


def caged_bird():
    lathe("ld_cage_base", (0, 0, 0.62), (0, 0, 0.66), [(0, 0.16), (1, 0.16)], "wood2")
    for i in range(12):
        a = math.tau * i / 12
        x, y = math.cos(a) * 0.15, math.sin(a) * 0.15
        rod("cage", (x, y, 0.65), (x * 0.9, y * 0.9, 0.95), 0.006, "reed"); rod("cage", (x * 0.9, y * 0.9, 0.95), (0, 0, 1.06), 0.006, "reed")
    ellipsoid("ld_bird", (0, 0, 0.75), (0.035, 0.05, 0.045), "pelt")
    rod("cage_post", (0, 0, 0.0), (0, 0, 0.62), 0.03, "wood2")


def perch_birds():
    for x in (-0.5, 0.5):
        rod("post", (x, 0, 0), (x, 0, 0.75), 0.03)
    rod("rail", (-0.75, 0, 0.75), (0.75, 0, 0.75), 0.03); cormorant((-0.40, 0, 0.76)); cormorant((0.40, 0, 0.76))


def man():
    stand(); poncho(hem=0.50); hair("knot")


# name: (builder, colours that differ from BASE, width on the sheet, turn on the sheet)
FIGURES = dict(
    Tamoto=(tamoto, dict(cloth=DARK), 1.0, 0),
    Nawate=(nawate, dict(cloth=WALNUT, cloth2=DARK), 1.85, 0),
    Masame=(masame, dict(cloth=TAN, cloth2=DARK), 1.9, -62),
    Machi=(machi, dict(cloth=LEAF, cloth2=LEAF, band=DUSK), 0.95, 0),
    Wakachi=(wakachi, dict(cloth=TAN), 1.35, 0),
    Ninai=(ninai, dict(cloth=TAN), 1.25, 28),
    Komori=(komori, dict(), 1.0, 0),
    Mukashi=(mukashi, dict(cloth=BAST), 1.35, 0),
    Nagori=(nagori, dict(cloth=STRAW), 1.35, 0),
    Okibi=(okibi, dict(cloth=HEMP), 1.3, 0),
    Somegi=(somegi, dict(cloth=STRAW, band=WALNUT), 1.3, 0),
    Migiwa=(migiwa, dict(cloth=BAST, skin="#B38360"), 1.75, 0),
    Kamebe=(kamebe, dict(cloth=HEMP), 1.3, 0),
    Hazuna=(hazuna, dict(cloth="#7F7F55"), 1.4, 0),
    Hanagi=(hanagi, dict(cloth=DARK, patch2=WALNUT), 2.2, 65),
    Tanomi=(tanomi, dict(cloth=WALNUT), 1.95, 0),
    Omoshi=(omoshi, dict(cloth=BAST), 1.35, 0),
    Masukaki=(masukaki, dict(cloth=HEMP), 1.1, 0),
    Tsubute=(tsubute, dict(cloth=BAST), 1.4, 0),
    Bar=(bar, dict(cloth=MUD), 1.7, 0),
    Leaner=(leaner, dict(cloth=TAN), 1.5, 0),
    Bale=(bale, dict(), 1.3, 0),
    Yukue=(yukue, dict(cloth="#6F7040", reed2="#5C5E38"), 1.5, 0),
    Yomogi=(yomogi, dict(cloth="#A08A66"), 1.5, 0),
    Hineri=(hineri, dict(cloth="#7A6248"), 1.2, 42),
    Porter=(t_porter, dict(cloth=TAN), 1.4, 55),
    Water=(t_water, dict(cloth=HEMP), 1.0, 0),
    Shopper=(t_shopper, dict(cloth=WALNUT), 1.1, 0),
    Seller=(t_seller, dict(cloth=LEAF), 1.6, 0),
    Field=(t_field, dict(cloth=BAST), 1.2, 35),
    Maker=(t_maker, dict(cloth=STRAW, cloth2=WALNUT), 1.1, 0),
    Carer=(t_carer, dict(cloth=TAN, cloth2=BAST), 1.0, 50),
    Elder=(t_elder, dict(cloth=MUD), 1.3, 55),
    Fallen=(t_fallen, dict(cloth=MUD), 1.1, 0),
    Official=(t_official, dict(cloth=PALE), 1.0, 0),
    KomoriOut=(komori_out, dict(), 1.0, 0),
    Horse=(horse, dict(), 2.5, 0), Ox=(ox, dict(), 2.5, 0), Pig=(pig, dict(), 1.4, 0), Dog=(dog, dict(), 1.1, 0),
    Birds=(perch_birds, dict(), 1.9, 0), Cage=(caged_bird, dict(), 0.8, 0), Man=(man, dict(), 1.0, 0),
)
SEATED = {"Mukashi", "Tsubute", "Yukue", "Yomogi", "Seller"}
CLOTHES = ("tunic", "hem_band", "over", "wrap", "trousers", "mo", "cap", "robe", "apron", "mat_shawl", "bale")


def add(name, x):
    """Build one figure at x. Fails on a colour that is missing, or on red cloth."""
    fn, colours, _, yaw = FIGURES[name]
    pal = {k: rgb(v) for k, v in dict(BASE, **colours).items()}
    g = kit.new_group(name, x)
    try:
        fn()
        for o in g.children:
            col = pal[o["tag"]]
            h, s, _ = colorsys.rgb_to_hsv(*col)
            assert not ((h < 14 / 360 or h > 345 / 360) and s > 0.45), f"{name}: {o['tag']} is red"
            o.color = (*col, 1)
            if name not in SEATED and o.name.startswith(CLOTHES):
                assert min(v.co.z for v in o.data.vertices) > 0.12, f"{name}: {o.name} touches the ground"
    finally:
        C.POSE, kit.ROOT = body.STAND, None
    g.rotation_euler[2] = math.radians(yaw)
    return g
