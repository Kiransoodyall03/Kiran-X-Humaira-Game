"""Builds the city's small common house (docs/design/city/HOUSE_SMALL_SPEC.md) in Blender 5.2.

    python -I source_art/characters/guardian/scripts/blender_run.py source_art/env/city_house_small/scripts/build_house.py [grass|side|old] [preview]

With no house word it builds the base house; the others are its variations (HOUSE_SMALL_VARIANTS_PLAN.md).
Writes assets/env/city_house_small/SM_city_house_small[_word].glb (one mesh, surfaces city_thatch and city_timber, UVs into the
band sheets build_textures.py makes) and _cache/house[_word].blend. "preview" also renders clay views to _cache/previews.
Exits 1 if a check in the spec's section 10 fails (the glb is then not written).

Blender metres, Z up, front (door) = -Y = Godot +Z, origin at the bottom centre. Every part is a closed mesh built by
this file with its UVs in metres / 4; the bands below are the contract with build_textures.py.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CACHE = os.path.join(ROOT, "_cache")
REPO = os.path.dirname(os.path.dirname(os.path.dirname(ROOT)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SEEDS = {"": 1215, "grass": 1216, "side": 1217, "old": 1218}
KIND = next((a for a in ARGS if a in SEEDS), "")
SUFFIX = "_" + KIND if KIND else ""
OUT = os.path.join(REPO, "assets", "env", "city_house_small", "SM_city_house_small%s.glb" % SUFFIX)
SIDE_DOOR = 0.85  # the side-door house: the door's centre along the +X wall

TH, TI = 0, 1  # material slots: city_thatch, city_timber
SHEET = 4.0  # metres per sheet, both ways
MARGIN = 0.016  # 8 px inside each band edge
TH_BANDS = {"field_a": (0.00, 0.92), "field_b": (0.92, 1.84), "gable": (1.84, 3.24), "cut": (3.24, 3.60),
            "side": (3.60, 4.00)}  # V range in metres
TI_BANDS = {**{"board%d" % i: (i * 0.28, (i + 1) * 0.28) for i in range(7)}, "round": (1.96, 2.46), "bark": (2.46, 3.02),
            "rope": (3.02, 3.22), "end": (3.22, 3.48), "earth": (3.48, 3.84), "soot": (3.84, 4.00)}
BANDS = {**TH_BANDS, **TI_BANDS}
WALL_BANDS = 6  # board0-5: city_surface.gdshader swaps these per house (board_bands), so they must stay first
DOOR_BAND = 6  # paler, the same on every house
ROUND = {"post", "batten", "lintel", "pivot", "ridge_pole", "tie_pole", "gable_batten", "window_frame", "window_stick",
         "smoke_frame", "smoke_stick", "timber_end", "verge", "rafter",
         "straw_roll", "brace", "patch_pole"}  # sticks: shaded round
rng = random.Random(SEEDS[KIND])
parts = []


def jit(a):
    return rng.uniform(-a, a)


def band_v(band, t):
    """Metres `t` into a band, kept inside its margins."""
    lo, hi = BANDS[band]
    return lo + MARGIN + min(max(t, 0.0), hi - lo - 2 * MARGIN)


class Part:
    """A closed mesh. Faces are (vertex indices, uv metres per corner)."""

    def __init__(self, name, mat):
        self.name, self.mat, self.verts, self.faces = name, mat, [], []
        parts.append(self)

    def v(self, *p):
        self.verts.append(Vector(p))
        return len(self.verts) - 1

    def loft(self, rings, uv, cap):
        """Closed loops of equal length, joined in order. uv(ring, edge, corner) -> (u, v) in metres, where corner is
        edge or edge + 1; cap(end, point, co) -> (u, v)."""
        n = len(rings[0])
        ids = [[self.v(*p) for p in r] for r in rings]
        for a in range(len(rings) - 1):
            for i in range(n):
                j = (i + 1) % n
                self.faces.append(((ids[a][i], ids[a][j], ids[a + 1][j], ids[a + 1][i]),
                                   (uv(a, i, i), uv(a, i, i + 1), uv(a + 1, i, i + 1), uv(a + 1, i, i))))
        for end, ring in ((0, ids[0]), (1, ids[-1])):
            cos = [self.verts[k] for k in ring]
            for t in tessellate_polygon([cos]):
                self.faces.append((tuple(ring[k] for k in t), tuple(cap(end, k, cos[k]) for k in t)))


def frame(d):
    d = d.normalized()
    up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((0, 1, 0))
    a = d.cross(up).normalized()
    return a, a.cross(d).normalized()


def pole(name, pts, r, sides, taper=0.0):
    """A round stick through `pts`. U runs along it, V around it; its ends show end-grain discs."""
    pts = [Vector(p) for p in pts]
    lens = [0.0]
    for a, b in zip(pts, pts[1:]):
        lens.append(lens[-1] + (b - a).length)
    u0, disc = rng.uniform(0, 4), rng.randrange(16)
    lo, hi = BANDS["round"]
    girth = min(2 * math.pi * r, hi - lo - 2 * MARGIN)
    v0 = rng.uniform(0, hi - lo - 2 * MARGIN - girth)
    a0, b0 = frame(pts[-1] - pts[0])
    angles = [2 * math.pi * (i + 0.5) / sides for i in range(sides)]
    rings = [[q + (a0 * math.cos(t) + b0 * math.sin(t)) * r * (1 - taper * k / (len(pts) - 1)) for t in angles]
             for k, q in enumerate(pts)]
    Part(name, TI).loft(
        rings, lambda k, _i, j: (u0 + lens[k], band_v("round", v0 + girth * j / sides)),
        lambda _e, i, _co: (0.125 + 0.25 * disc + 0.105 * math.cos(angles[i]), 3.35 + 0.105 * math.sin(angles[i])))


def wobble(a, b, n, w):
    """Points from a to b with a little crookedness; the ends stay put."""
    a, b = Vector(a), Vector(b)
    s, t = frame(b - a)
    return [a.lerp(b, k / n) + ((s * jit(w) + t * jit(w)) if 0 < k < n else Vector()) for k in range(n + 1)]


def board(name, x0, x1, y0, y1, z0, z1, grain="z", bow=0.0, band=None):
    """A squared board; grain runs along `grain` (x or z). `bow` drops the middle of its top."""
    band, u0 = "board%d" % (rng.randrange(WALL_BANDS) if band is None else band), rng.uniform(0, 4)
    if grain == "z":
        us, w = (z0, z1), x1 - x0
        rings = [[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in us]
    else:
        us, w = ((x0, (x0 + x1) / 2, x1) if bow else (x0, x1)), z1 - z0
        tops = [z1 - (bow if 0 < i < len(us) - 1 else 0) for i in range(len(us))]
        rings = [[(x, y0, z0), (x, y0, t), (x, y1, t), (x, y1, z0)] for x, t in zip(us, tops)]
    d = y1 - y0
    sides = (w, d, w, d)  # every face starts again at the band's edge, so none runs over it
    Part(name, TI).loft(rings, lambda k, i, j: (u0 + us[k], band_v(band, sides[i] if j > i else 0.0)),
                        lambda _e, _i, co: (u0 + co.x, band_v(band, (co.y - y0) if grain == "z" else (co.z - z0))))


def rope(name, pts, out, w, t, part=None):
    """A flat rope band through `pts`; `out` gives the outward direction at each point."""
    p = part or Part(name, TI)
    pts = [Vector(q) for q in pts]
    rings, lens = [], [0.0]
    for k, q in enumerate(pts):
        d = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        o = Vector(out[k]).normalized()
        s = d.cross(o).normalized()
        if t < 0.018:
            rings.append([q - s * w / 2, q + o * t, q + s * w / 2])
        else:
            rings.append([q - s * w / 2, q - s * w * 0.3 + o * t, q + s * w * 0.3 + o * t, q + s * w / 2])
        if k:
            lens.append(lens[-1] + (q - pts[k - 1]).length)
    n, u0, v0 = len(rings[0]), rng.uniform(0, 4), rng.randrange(6) * 0.0168
    p.loft(rings, lambda k, _i, j: (u0 + lens[k], band_v("rope", v0 + w * 1.2 * j / n)),
           lambda _e, i, _co: (u0 + 0.01 * (i % 2), band_v("rope", v0 + 0.01 * i)))


# --- the roof: s runs up the slope from the eave, o out from the collision plane (spec section 3)
SL = 4.134


def slope(s, o, side=1):
    return side * (3.5 - 0.847 * s + 0.532 * o), 2.6 + 0.532 * s + 0.847 * o


def half_len(s):
    return 2.80 + 0.35 * s / SL


def thatch():
    p = Part("thatch", TH)
    course, stations = SL / 5, 32
    ts = [-1 + 2 * k / (stations - 1) for k in range(stations)]
    # section of one slope: (s, o, kind, course), from the eave's lowest corner to the last lip
    sec = [(0, -0.30, "eave", 0), (-0.01, -0.14, "eave", 0), (-0.02, 0.01, "eave", 0), (0.05, 0.04, "lip", 0)]
    for c in range(1, 5):
        sec += [(c * course - 0.06, -0.06, "trough", c), (c * course - 0.03, 0.01, "nose", c), (c * course + 0.05, 0.04, "lip", c)]
    n = len(sec)
    ragged = {}  # one random edge per course and side, held over clumps of 1-2 stations
    for side in (1, -1):
        for c in range(5):
            row, hold, val = [], 0, (0.0, 0.0)
            for _k in range(stations):
                if hold == 0:
                    hold, val = rng.choice((1, 1, 2)), (jit((0.06 if KIND == "old" else 0.04) if c == 0 else 0.028), jit(0.012))
                hold -= 1
                row.append(val)
            ragged[side, c] = row

    def point(k, q, side):
        s, o, kind, c = q
        ds, do = ragged[side, c][k]
        if kind == "trough":
            ds, do = ds * 0.5, 0.0
        s += ds
        x, z = slope(s, o + do, side)
        f = min(max(s, 0) / SL, 1)
        y = ts[k] * half_len(s) + (jit(0.03) if k in (0, stations - 1) else 0)
        return x, y, z + f * sag[k]
    sag = [0.05 * t * t - 0.03 if KIND == "old" else 0.04 * t * t - 0.02 for t in ts]  # up 2 cm at the ridge ends, down 2 cm in the middle
    rings = []
    for k in range(stations):
        ring = [point(k, q, 1) for q in sec]
        ring.append((0, ts[k] * half_len(SL), slope(SL, 0)[1] - 0.06 + sag[k]))
        ring += [point(k, q, -1) for q in reversed(sec)]
        ring += [(x, ts[k] * half_len(s), z) for x, z, s in ((-3.0, 2.56, 0.45), (0, 4.45, 4.0), (3.0, 2.56, 0.45))]
        rings.append(ring)
    u0 = [rng.uniform(0, 4) for _ in range(7)]

    def uv(k, i, j):
        y = rings[k][j % len(rings[k])][1]
        if i > 2 * n - 1:  # underside: straw out to the wall line, hidden above it
            if i in (2 * n, 2 * n + 3):
                at_eave = (j == i) == (i == 2 * n)
                return u0[6] + y, band_v("field_a", 0.78 if at_eave else 0.36)
            return u0[6] + y, band_v("field_a", 0.02 if j == i else 0.10)
        left = i >= n  # the -X slope is walked downwards
        low, top = (2 * n - i, j == i) if left else (i, j > i)
        q = sec[low - 1 if left else low]
        c = q[3]
        if q[2] == "lip":  # the course's own face: V runs down it, from the end hidden by the next course
            return u0[c] + y, band_v("field_a" if c % 2 == 0 else "field_b", 0.0 if top else 0.80)
        at = low - 1 if left else low
        if q[2] == "nose" or at == 2:  # still the course's upper side: the same stalks run on to the nose
            return u0[c] + y, band_v("field_a" if c % 2 == 0 else "field_b", 0.80 if top else 0.885)
        a, b = ((0.0, 0.16), (0.16, 0.30))[at] if q[2] == "eave" else (0.10, 0.18)
        return u0[5] + y + 0.7 * c, band_v("cut", b if top else a)

    def cap(_e, _i, co):
        dx, dz = 3.5 - abs(co.x), co.z - 2.6
        return dx * 0.847 + dz * 0.532 + (2 if co.x < 0 else 0), band_v("cut", 0.30 - dx * 0.532 + dz * 0.847)
    p.loft(rings, uv, cap)


def ridge():
    rings = [[(0.10 * math.cos(2 * math.pi * i / 10), y, 4.70 + 0.10 * math.sin(2 * math.pi * i / 10)) for i in range(10)]
             for y in (-3.12, 0.0, 3.12)]
    Part("ridge_roll", TH).loft(rings, lambda k, _i, j: (rings[k][0][1] + 8, band_v("field_a", 0.2 + 0.0628 * j)),
                                lambda _e, _i, co: (co.x + 1, band_v("cut", 0.16 + co.z - 4.70)))
    y0 = -3.16
    for m in range(5):  # bark sheets, each lapped over the last
        ragged = [[jit(0.03) for _ in range(5)] for _ in range(2)]
        rings, ys, u0 = [], [], rng.uniform(0, 4)
        for k in range(5):
            lift = 0.004 + 0.022 * (1 - k / 4)
            ys.append(y0 + 1.36 * k / 4)
            right = [slope(3.674 + ragged[0][k], 0.045 + lift), slope(4.0, 0.065 + lift), (0.055, 4.838 + lift)]
            left = [slope(3.674 + ragged[1][k], 0.045 + lift, -1), slope(4.0, 0.065 + lift, -1), (-0.055, 4.838 + lift)]
            top = right + left[::-1]
            under = [(x * 0.985, z - 0.045) for x, z in reversed(top)]
            rings.append([(x, ys[k], z) for x, z in top + under])
        down = [0.50, 0.14, 0.02, 0.02, 0.14, 0.50]
        down += down  # the underside mirrors the top

        def uv(k, i, j, ys=ys, u0=u0):
            if i in (5, 11):  # the sheet's thickness at its lower edges
                return u0 + ys[k], band_v("bark", 0.46 if j == i else 0.50)
            return u0 + ys[k], band_v("bark", down[j])
        Part("bark", TI).loft(rings, uv, lambda _e, i, co, u0=u0: (u0 + co.x, band_v("bark", 0.1 + 0.04 * (i > 5))))
        y0 += 1.36 - 0.12
    for side in (1, -1):
        for d in (0.18, 0.38):
            x, z = slope(SL - d, 0.098, side)
            pole("ridge_pole", wobble((x, -3.15 + jit(0.05), z), (x, 3.15 + jit(0.05), z), 5, 0.012), 0.03, 5)
    for y in (-2.4, -1.25, 0.05, 1.2, 2.45):
        prof = [(3.60, 0.03), (3.73, 0.145), (3.97, 0.15)]
        pts = [slope(s, o) for s, o in prof] + [(0, 4.895)] + [slope(s, o, -1) for s, o in reversed(prof)]
        lean = jit(0.05)
        rope("ridge_tie", [(x, y + lean * x, z) for x, z in pts],
             [(0.532 if x > 0.01 else -0.532 if x < -0.01 else 0, 0, 0.847) for x, _z in pts], 0.055, 0.022)


def straw_roll(name, pts, r, sides):
    """A bundle of straw with its stalks along it."""
    pts, u0 = [Vector(q) for q in pts], rng.uniform(0, 4)
    a, b = frame(pts[-1] - pts[0])
    lens = [(q - pts[0]).length for q in pts]
    angles = [2 * math.pi * i / sides for i in range(sides)]
    rings = [[q + (a * math.cos(t) + b * math.sin(t)) * r * rng.uniform(0.94, 1.06) for t in angles] for q in pts]
    girth = 2 * math.pi * r  # V runs half way round and back, so the stalks keep their width
    Part(name, TH).loft(rings, lambda k, _i, j: (u0 + lens[k], band_v("side", girth * min(j, sides - j) / sides)),
                        lambda _e, i, _co: (u0 + r * math.cos(angles[i]), band_v("cut", 0.16 + r * math.sin(angles[i]))))


def straw_ridge():
    """The old house's ridge: straw bundles tied down with rope, no bark. It sags in the middle."""
    def sag(y):
        return 0.05 * (y / 3.1) ** 2 - 0.03
    ys = [-3.12 + 6.24 * k / 6 for k in range(7)]
    for side in (1, -1):
        x, z = slope(3.82, 0.03, side)
        straw_roll("straw_roll", [(x + jit(0.012), y, z + sag(y)) for y in ys], 0.10, 8)
    straw_roll("straw_roll", [(jit(0.015), y + jit(0.02), 4.76 + sag(y)) for y in ys], 0.12, 8)
    for k in range(8):
        y, lean = -2.8 + 5.6 * k / 7 + jit(0.05), jit(0.06)
        prof = [(3.58, 0.02), (3.70, 0.12), (3.86, 0.15)]
        pts = [slope(s, o) for s, o in prof] + [(0.07, 4.885), (-0.07, 4.885)] + [slope(s, o, -1) for s, o in reversed(prof)]
        rope("ridge_tie", [(x, y + lean * x, z + sag(y)) for x, z in pts],
             [(0.532 if x > 0.1 else -0.532 if x < -0.1 else 0, 0, 0.847) for x, _z in pts], 0.05, 0.02)


def repairs():
    """The old house's mends: a straw patch held down by poles, spare boards tied on, a wall brace and straw mats."""
    n, u0 = 9, rng.uniform(0, 4)
    rings = []
    for k in range(n):
        y = 0.15 + 1.7 * k / (n - 1)
        s0, s1 = 0.98 + jit(0.05), 2.36 + jit(0.04)
        rings.append([(x, y, z) for x, z in (slope(s0, -0.05), slope(s0 - 0.02, 0.055), slope(s0 + 0.08, 0.085),
                                             slope(s1 - 0.06, 0.075), slope(s1, -0.05))])
    vs = [(1.3, 1.2), (1.2, 1.1), (1.1, 0.0), (0.1, 0.0), (0.2, 1.3)]
    Part("patch", TH).loft(rings, lambda k, i, j: (u0 + rings[k][0][1], band_v("gable", vs[i][0 if j == i else 1])),
                           lambda _e, i, co: (co.x, band_v("cut", (0.05, 0.14, 0.16, 0.16, 0.05)[i])))
    for s in (1.22, 2.08):
        x, z = slope(s, 0.098)
        pole("patch_pole", wobble((x, -0.05, z), (x + jit(0.03), 2.05, z), 4, 0.012), 0.025, 5)
        for y in (0.35, 1.0, 1.65):
            pts = [slope(s - 0.09, 0.06), slope(s - 0.03, 0.125), slope(s + 0.03, 0.125), slope(s + 0.09, 0.05)]
            rope("patch_tie", [(a, y, b) for a, b in pts], [(0.532, 0, 0.847)] * 4, 0.035, 0.014)
    ropes = Part("lashings", TI)
    for x0, x1, z, face in ((0.95, 1.72, 0.86, -2.5), (-2.05, -1.15, 1.58, 2.5)):
        y0, y1 = sorted((face * 0.996, face * 1.011))
        board("spare_board", x0, x1, y0, y1, z - 0.09, z + 0.09, "x", band=DOOR_BAND)
        for x in (x0 + 0.1, x1 - 0.1):
            lash(ropes, x, z, "x", face)
    pole("brace", wobble((-2.3, 2.545, 0.02), (-0.35, 2.545, 2.45), 4, 0.008), 0.045, 7)
    straw_roll("mat_roll", [(x, -2.56 + jit(0.01), 2.26 + jit(0.01)) for x in (-0.6, -0.2, 0.2, 0.6)], 0.065, 8)
    for x in (-0.4, 0.38):
        turn = [2 * math.pi * k / 8 for k in range(9)]
        rope("mat_tie", [(x, -2.56 + 0.067 * math.cos(a), 2.26 + 0.067 * math.sin(a)) for a in turn],
             [(0, math.cos(a), math.sin(a)) for a in turn], 0.03, 0.012)
    # the mat over half the window, hung from its top pole
    rings = [[(x, y, z) for x, y in ((3.045 + b, -1.97), (3.045 + b, -1.62), (3.065 + b, -1.62), (3.065 + b, -1.97))]
             for z, b in ((1.27 + jit(0.01), 0.018), (1.5, 0.012), (1.80, 0.0))]
    Part("mat", TH).loft(rings, lambda k, i, j: ((0, 0.35, 0.37, 0.72, 0.74)[j], band_v("gable", (0.53, 0.3, 0.0)[k])),
                         lambda _e, _i, co: (co.y, band_v("gable", 0.5 + co.x - 3.0)))


def walls():
    """One extrusion of the plan outline: split boards of uneven depth. Only a few joints are real gaps:
    thinner than a pixel from 10 m, they shimmer. The rest get the dark edge painted on each board band."""
    runs = [((3.0, -2.5), (3.0, 2.5), (1, 0)), ((3.0, 2.5), (-3.0, 2.5), (0, 1)), ((-3.0, 2.5), (-3.0, -2.5), (-1, 0)),
            ((-3.0, -2.5), (-0.5, -2.5), (0, -1)), ((0.5, -2.5), (3.0, -2.5), (0, -1))]
    recess = {3: [(-0.5, -2.40), (0.5, -2.40)]}  # the doorway, after that run
    if KIND == "side":
        a, b = SIDE_DOOR - 0.5, SIDE_DOOR + 0.5
        runs[0:1] = [((3.0, -2.5), (3.0, a), (1, 0)), ((3.0, b), (3.0, 2.5), (1, 0))]
        runs[4:] = [((-3.0, -2.5), (3.0, -2.5), (0, -1))]
        recess = {0: [(2.90, a), (2.90, b)]}
    loop, edge = [], []  # edge[i] = (band, v start, v end) of the outline edge leaving point i
    last = 0.0
    for r, (a, b, nrm) in enumerate(runs):
        a, b, nrm = Vector(a), Vector(b), Vector(nrm)
        length, d = (b - a).length, (b - a).normalized()
        count = round(length / 0.205)
        ws = [rng.uniform(0.8, 1.2) for _ in range(count)]
        ws = [w * length / sum(ws) for w in ws]
        t, gap = 0.0, 0.0
        for i, w in enumerate(ws):
            first, end = i == 0, i == count - 1
            before, gap = gap, 0.006 if not end and rng.random() < 0.12 else 0.0
            back = 0.0 if first or end else rng.choice([q / 1000 for q in range(0, 23, 2) if abs(q / 1000 - last) >= 0.008])
            last = back
            lo, hi = t + before, t + w - gap
            loop += [a + d * lo - nrm * back, a + d * hi - nrm * back]
            band = "board%d" % rng.randrange(WALL_BANDS)
            if KIND == "old" and 0 < i < count - 1 and rng.random() < 0.08:
                band = "board%d" % DOOR_BAND  # replaced: new, paler wood
            edge += [(band, 0.0, hi - lo), ("soot", 0.0, 0.03) if gap else (band, 0.0, 0.02)]
            if gap:
                loop.append(a + d * (t + w) - nrm * 0.05)
                edge.append(("soot", 0.03, 0.06))
            t += w
        for q in recess.get(r, ()):
            loop.append(Vector(q)), edge.append(("soot", 0.0, 0.05))
    keep = [i for i, q in enumerate(loop) if (q - loop[(i + 1) % len(loop)]).length > 1e-6]  # corners come up twice
    loop, edge = [loop[i] for i in keep], [edge[i] for i in keep]
    us = [rng.uniform(0, 4) for _ in loop]
    rings = [[(q.x, q.y, z) for q in loop] for z in (-0.10, 2.60)]
    Part("boards", TI).loft(rings, lambda k, i, j: (us[i] + rings[k][0][2], band_v(edge[i][0], edge[i][1 if j == i else 2])),
                            lambda _e, _i, co: (co.x, band_v("soot", 0.05)))


def grass_walls():
    """Two tiers of upright grass, the upper lapped over the lower. The wall poles and their ties hold them."""
    plan = [(0.5, -2.5), (3.0, -2.5), (3.0, 2.5), (-3.0, 2.5), (-3.0, -2.5), (-0.5, -2.5)]
    for z0, z1, inset, rough in ((-0.06, 1.30, 0.035, 0.0), (1.17, 2.60, 0.0, 0.035)):
        loop, us, u = [], [], rng.uniform(0, 4)
        for i, (a, b) in enumerate(zip(plan, plan[1:])):
            a, b = Vector(a), Vector(b)
            d, length = (b - a).normalized(), (b - a).length
            nrm, n = Vector((d.y, -d.x)), round(length / 0.19)
            for k in range(n + (i == len(plan) - 2)):
                q = a + d * length * k / n
                # corners stay put, so the outline never folds
                loop.append(q - nrm * (inset + rng.uniform(0, 0.03)) if k % n else Vector((q.x, q.y)))
                us.append(u + length * k / n)
            u += length
        loop += [Vector((-0.5, -2.40)), Vector((0.5, -2.40))]
        us += [u + 0.1, u + 1.1]
        low = [z0 + jit(rough) for _ in loop]
        rings = [[(q.x, q.y, low[i]) for i, q in enumerate(loop)], [(q.x, q.y, z1) for q in loop]]
        us.append(us[-1] + 0.1)
        Part("grass_wall", TH).loft(rings, lambda k, _i, j, us=us: (us[j], band_v("gable", 0.0 if k else 1.36)),
                                    lambda _e, _i, co: (co.x, band_v("gable", 0.6 + 0.1 * co.y)))


def lash(part, t, z, axis, face):
    """An X of rope over a post / batten crossing, its ends sunk into the boards. `t` along the wall, `face` = the
    batten's signed distance out."""
    sg = 1 if face > 0 else -1
    for m in (1, -1):
        prof = [(-0.095, -0.06, -0.085), (-0.032, -0.028, 0.028), (0.032, 0.028, 0.028), (0.095, 0.06, -0.085)]
        pts = [(t + a, face + sg * o, z + m * b) for a, b, o in prof]
        outs = [(-0.5, sg * 0.8, 0), (0, sg, 0), (0, sg, 0), (0.5, sg * 0.8, 0)]
        if axis == "y":
            pts, outs = [(b, a, c) for a, b, c in pts], [(b, a, c) for a, b, c in outs]
        rope("lashings", pts, outs, 0.04, 0.014, part)


def moved(build, turn):
    """Runs `build`, then turns its parts: lets the door and window stand on another wall."""
    first = len(parts)
    build()
    for p in parts[first:]:
        p.verts = [Vector((*turn(v.x, v.y), v.z)) for v in p.verts]


def frame_timbers():
    side = KIND == "side"
    def post(x, y, r):
        pole("post", [(x, y, -0.10), (x + jit(0.012), y + jit(0.012), 1.2), (x, y, 2.60)], r, 8, taper=0.10)
    for sx in (1, -1):
        for sy in (1, -1):
            post(sx * 2.95, sy * 2.45, 0.075)
        for y in (0.85, -0.85) if KIND != "grass" else ():
            if not (side and (sx, y) == (1, 0.85)):
                post(sx * 2.95, y, 0.065)
    for x in (1.80, -1.80) if KIND != "grass" else ():  # grass covers all but the corner and door posts
        post(x, -2.45, 0.065)
    for x in (0.57, -0.57):  # the door posts stand proud, so the door reads as framed
        if side:
            post(2.965, SIDE_DOOR + x, 0.075)
            post(x, -2.45, 0.065)
        else:
            post(x, -2.465, 0.075)
    for x in (1.0, -1.0) if KIND != "grass" else ():
        post(x, 2.45, 0.065)
    ropes = Part("lashings", TI)
    for sx in (1, -1):
        for z in (0.50, 1.20, 1.90):
            dz = jit(0.03)
            if side and sx > 0:  # the lower two stop at the door posts, the top one clears the lintel
                z, ends = (2.00, ((-2.55, 2.55),)) if z > 1.8 else (z, ((-2.55, SIDE_DOOR - 0.52), (SIDE_DOOR + 0.52, 2.55)))
                for a, b in ends:
                    pole("batten", wobble((3.03, a, z), (3.03, b, z), 3, 0.010), 0.03, 5)
                for y in (-2.45, -0.85, SIDE_DOOR - 0.57, SIDE_DOOR + 0.57, 2.45):
                    lash(ropes, y, z, "y", 3.03)
                continue
            pole("batten", wobble((sx * 3.03, -2.55 + jit(0.03), z), (sx * 3.03, 2.55 + jit(0.03), z + dz), 4, 0.010), 0.03, 5)
            for y in (-2.45, -0.85, 0.85, 2.45):
                lash(ropes, y, z + dz * (y + 2.5) / 5, "y", sx * 3.03)
    for z in (0.56, 1.26, 1.96):
        pole("batten", wobble((-3.06, 2.53, z), (3.06, 2.53, z), 5, 0.010), 0.03, 5)
        for x in (-1.0, 1.0):
            lash(ropes, x, z, "x", 2.53)
        if z < 1.9 and not side:
            for sx in (1, -1):
                pole("batten", wobble((sx * 3.06, -2.53, z), (sx * 0.52, -2.53, z), 3, 0.010), 0.03, 5)
        else:
            pole("batten", wobble((-3.06, -2.53, z), (3.06, -2.53, z), 5, 0.008), 0.03, 5)
        for x in (-1.8, -0.57, 0.57, 1.8):
            lash(ropes, x, z, "x", -2.53)


def door():
    xs = [-0.49, -0.245 + jit(0.008), jit(0.008), 0.245 + jit(0.008), 0.49]
    for a, b in zip(xs, xs[1:]):
        board("door_board", a + 0.003, b - 0.003, -2.43 - rng.uniform(0, 0.006), -2.375, 0.16, 1.82 - rng.uniform(0, 0.02),
              band=DOOR_BAND)
    for z in (0.35, 1.60):  # off the wall battens' heights, or they read as one rail
        board("door_batten", -0.48, 0.48, -2.46, -2.42, z - 0.04, z + 0.04, "x", band=DOOR_BAND)
    board("threshold", -0.56, 0.56, -2.56, -2.36, -0.10, 0.16, "x", bow=0.03)
    pole("lintel", wobble((-0.75, -2.51, 1.86), (0.75, -2.51, 1.86), 2, 0.008), 0.07, 8)
    for z0, z1 in ((0.13, 0.19), (1.78, 1.86)):
        pole("pivot", [(-0.46, -2.41, z0), (-0.46, -2.41, z1)], 0.025, 6)
    turn = [2 * math.pi * k / 9 for k in range(10)]
    rope("pull", [(0.36 + 0.045 * math.sin(a), -2.43 - 0.012 * (1 - math.cos(a)), 0.95 + 0.05 * math.cos(a)) for a in turn],
         [(0, -1, 0)] * 10, 0.022, 0.014)
    if KIND == "grass":
        x, y0, y1, z = 0.515, -2.49, -2.38, 1.87
        Part("over_door", TH).loft([[(-x, y0, q), (x, y0, q), (x, y1, q), (-x, y1, q)] for q in (z, 2.60)],
                                   lambda k, i, j: ((0, 1.03, 1.14, 2.17, 2.28)[j], band_v("gable", 0.1 if k else 0.83)),
                                   lambda _e, _i, co: (co.x, band_v("gable", 0.6 + 0.1 * co.y)))
        return
    xs = [-0.50, -0.26, 0.01, 0.24, 0.50]
    for a, b in zip(xs, xs[1:]):
        board("over_door", a + 0.004, b - 0.004, -2.49 + rng.uniform(0, 0.015), -2.38, 1.88, 2.60)


def window():
    y, z, w, h = -1.65, 1.55, 0.25, 0.20
    rings = [[(x, y - w, z - h), (x, y + w, z - h), (x, y + w, z + h), (x, y - w, z + h)] for x in (2.95, 3.012)]
    Part("window_dark", TI).loft(rings, lambda k, _i, j: (j * 0.1, band_v("soot", 0.10)),
                                 lambda _e, _i, co: (co.y, band_v("soot", 0.10)))
    for dz in (h, -h):
        pole("window_frame", [(3.03, y - w - 0.06, z + dz), (3.03, y + w + 0.06, z + dz)], 0.025, 6)
    for dy in (w, -w):
        pole("window_frame", [(3.035, y + dy, z - h - 0.05), (3.035, y + dy, z + h + 0.05)], 0.025, 6)
    for k in range(5):
        a, b = y - w + 2 * w * (k + 1) / 6 + jit(0.008), jit(0.01)
        pole("window_stick", [(3.025, a, z - h), (3.025, a + b, z + h)], 0.015, 5)


def gables():
    def edge_x(z):  # where the grass meets the inside of the thatch (o = -0.25)
        return max(3.367 - 0.847 * (z - 2.388) / 0.532, 0.0)
    for sy in (-1, 1):
        for z0, z1, face, rough in ((2.57, 3.50, 2.47, 0.0), (3.44, 4.46, 2.50, 0.03)):
            xb, xt, m = min(edge_x(z0), 3.0), edge_x(z1), 14
            out = [(-xb + 2 * xb * k / m, z0 + (jit(rough) if 0 < k < m else 0)) for k in range(m + 1)]
            out += [(xt, z1), (-xt, z1)] if xt > 0.02 else [(0, z1)]
            rings, u0 = [[(x, sy * y, z) for x, z in out] for y in (2.30, face)], rng.uniform(0, 4)
            Part("gable_grass", TH).loft(
                rings, lambda k, i, j, o=out, u0=u0: (u0 + o[j % len(o)][0], band_v("gable", 1.18 + 0.17 * k)),
                lambda _e, _i, co, z1=z1, u0=u0: (u0 + co.x, band_v("gable", z1 - co.z + 0.1)))
        pole("tie_pole", wobble((-2.85, sy * 2.53, 2.58), (2.85, sy * 2.53, 2.58), 4, 0.010), 0.055, 7)
        pole("gable_batten", wobble((-1.5, sy * 2.53, 3.42), (1.5, sy * 2.53, 3.42), 3, 0.010), 0.028, 5)
        tri = [(-0.25, 3.95), (0.25, 3.95), (0.0, 4.25)]
        Part("smoke_dark", TI).loft([[(x, sy * y, z) for x, z in tri] for y in (2.45, 2.512)],
                                    lambda k, _i, j: (j * 0.1, band_v("soot", 0.10)), lambda _e, _i, co: (co.x, band_v("soot", 0.10)))
        for (xa, za), (xb, zb) in zip(tri, tri[1:] + tri[:1]):
            pole("smoke_frame", [(xa * 1.15, sy * 2.525, za), (xb * 1.15, sy * 2.525, zb)], 0.02, 5)
        for x in (-0.07, 0.08):
            pole("smoke_stick", [(x, sy * 2.52, 3.95), (x * 0.8 + jit(0.01), sy * 2.52, 4.16)], 0.015, 5)
        for x, z, r, y in ((0, 4.36, 0.06, 2.95), (1.60, 3.37, 0.055, 2.85), (-1.60, 3.37, 0.055, 2.85),
                           (2.95, 2.52, 0.06, 2.72), (-2.95, 2.52, 0.06, 2.72)):
            pole("timber_end", [(x, sy * 2.40, z), (x, sy * (y + jit(0.02)), z)], r, 8)
        for sx in (1, -1):
            pole("verge", wobble((sx * 3.24, sy * 2.68, 2.36), (sx * 0.04, sy * 3.00, 4.39), 4, 0.010), 0.045, 6)
    for sx in (1, -1):
        for k in range(6):
            y = -2.35 + 4.7 * k / 5 + jit(0.06)
            (x0, z0), (x1, z1) = slope(0.503, -0.325, sx), slope(0.126 + jit(0.02), -0.325, sx)
            pole("rafter", [(x0, y, z0), (x1, y, z1)], 0.035, 6)


def ground():
    p = Part("earth", TI)
    corners, ids = [(1, -1), (1, 1), (-1, 1), (-1, -1)], []
    for a, b in zip(corners, corners[1:] + corners[:1]):
        for k in range(4):
            cx, cy = a[0] + (b[0] - a[0]) * k / 4, a[1] + (b[1] - a[1]) * k / 4
            j = jit(0.04) if k else 0.0
            x, y = cx * (3.30 + (j if abs(cx) == 1 else 0)), cy * (2.80 + (j if abs(cy) == 1 else 0))
            ids.append([p.v(cx * 2.95, cy * 2.45, 0.05), p.v(x, y, -0.02), p.v(x, y, -0.11), p.v(cx * 2.95, cy * 2.45, -0.11)])
    vs, n = (0.0, 0.328), len(ids)
    for k in range(n):
        for i in range(4):
            a, b = ids[k], ids[(k + 1) % n]
            p.faces.append(((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]),
                            tuple(((k + q) * 1.4, band_v("earth", vs[w])) for q, w in ((0, 0), (0, 1), (1, 1), (1, 0)))))


def tufts():
    p = Part("tufts", TH)
    for _ in range(30):
        side, y = rng.choice((1, -1)), rng.uniform(-2.7, 2.7)
        for _k in range(3):
            x, z = slope(-0.005, -0.02 + jit(0.03), side)
            root = Vector((x, y + jit(0.04), z))
            d = Vector((side * 0.85, jit(0.35), -0.53)).normalized() * rng.uniform(0.04, 0.07)
            a, b = frame(d)
            ids = [p.v(*(root - d * 0.5 + (a * math.cos(t) + b * math.sin(t)) * 0.011)) for t in (0, 2.1, 4.2)] + [p.v(*(root + d))]
            u0 = rng.uniform(0, 4)
            for f in ((0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)):
                p.faces.append((tuple(ids[i] for i in f),
                                tuple((u0 + 0.011 * q, band_v("field_a", 0.7 if c < 3 else 0.6)) for q, c in enumerate(f))))


# --- mesh, checks, export
def to_mesh():
    """Joins the parts, each turned outward and checked to be closed."""
    bad, verts, faces, uvs, mats, names = [], [], [], [], [], []
    for p in parts:
        bm = bmesh.new()
        lay = bm.loops.layers.uv.new("UVMap")
        vs = [bm.verts.new(v) for v in p.verts]
        for ids, uv in p.faces:
            f = bm.faces.new([vs[i] for i in ids])
            for lp, q in zip(f.loops, uv):
                lp[lay].uv = (q[0] / SHEET, q[1] / SHEET)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        opened = sum(1 for e in bm.edges if len(e.link_faces) != 2)
        if opened or bm.calc_volume(signed=True) <= 0:
            bad.append("%s: %d open edges, volume %.5f" % (p.name, opened, bm.calc_volume(signed=True)))
        base = len(verts)
        bm.verts.index_update()
        verts += [v.co.copy() for v in bm.verts]
        for f in bm.faces:
            faces.append([base + lp.vert.index for lp in f.loops])
            uvs += [lp[lay].uv.copy() for lp in f.loops]
            mats.append(p.mat)
            names.append(p.name)
        bm.free()
    me = bpy.data.meshes.new("SM_city_house_small")
    me.from_pydata(verts, [], faces)
    lay = me.uv_layers.new(name="UVMap")
    for i, q in enumerate(uvs):
        lay.data[i].uv = q
    for name, col in (("city_thatch", (0.42, 0.31, 0.15)), ("city_timber", (0.13, 0.08, 0.045))):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        m.use_backface_culling = True
        b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = 0.9
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mats)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.index_update()
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        limit = 80 if names[e.link_faces[0].index] in ROUND else 40
        e.smooth = e.is_manifold and e.calc_face_angle(0) < math.radians(limit)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("SM_city_house_small", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    return ob, names, bad


def check(ob, names, bad):
    fails = []

    def ok(name, cond, detail=""):
        print("HOUSE check %s %s %s" % ("ok  " if cond else "FAIL", name, detail))
        if not cond:
            fails.append(name)
    me = ob.data
    count = {}
    for n in names:
        count[n] = count.get(n, 0) + 1
    print("HOUSE tris", dict(sorted(count.items(), key=lambda q: -q[1])))
    ok("triangles", len(me.polygons) <= 10000, len(me.polygons))
    ok("parts closed and outward", not bad, bad[:6])
    co = [v.co for v in me.vertices]
    lo, hi = [min(c[i] for c in co) for i in range(3)], [max(c[i] for c in co) for i in range(3)]
    ok("bounds", max(-lo[0], hi[0]) <= 3.60 and max(-lo[1], hi[1]) <= 3.22 and lo[2] >= -0.12 and hi[2] <= 5.0,
       [round(q, 2) for q in lo + hi])
    out = max(max(abs(c.x) - 3.0, abs(c.y) - 2.5) for c in co if 0.05 < c.z < 2.15)
    ok("walls keep to the collision box", out <= 0.10, "%.3f" % out)
    shell = [me.vertices[i].co for f, n in zip(me.polygons, names) if n == "thatch" for i in f.vertices]
    ok("eave height", min(c.z for c in shell) >= 2.28, "%.3f" % min(c.z for c in shell))
    top, eave = max(c.y for c in shell if c.z > 4.5), max(c.y for c in shell if c.z < 2.5)
    ok("ridge longer than eaves", 2 * (top - eave) >= 0.60, "%.2f" % (2 * (top - eave)))
    tree = BVHTree.FromPolygons(co, [tuple(f.vertices) for f in me.polygons])
    gaps = []
    for ix in range(-13, 14):
        for iy in range(-11, 12):
            x, y = ix * 0.25, iy * 0.25
            hit, _n, idx, _d = tree.ray_cast(Vector((x, y, 8)), Vector((0, 0, -1)))
            if hit is not None and names[idx] == "thatch":
                gaps.append(abs(hit.z - (2.6 + (3.5 - abs(x)) * 2.2 / 3.5)))
    near = sum(g <= 0.07 for g in gaps) / len(gaps)
    ok("roof follows the collision", near >= 0.90 and max(gaps) <= 0.12, "%.1f%% within 7 cm, worst %.3f" % (100 * near, max(gaps)))
    uv, over, dens = me.uv_layers[0].data, {}, {}
    for f, n in zip(me.polygons, names):
        q = [uv[i].uv * SHEET for i in f.loop_indices]
        use = (TH_BANDS if f.material_index == TH else TI_BANDS).values()
        if not any(all(a + 0.01 <= c.y <= b - 0.01 for c in q) for a, b in use):
            over[n] = over.get(n, 0) + 1
        if f.area > 1e-3:
            dens.setdefault(n, []).append((f.area, math.sqrt(abs((q[1] - q[0]).cross(q[2] - q[0])) / 2 / f.area)))
    ok("UVs stay in their bands", not over, over)
    for n, d in dens.items():
        area = sum(a for a, _ in d)
        print("HOUSE density %-13s %5.1f m2, %3.0f%% of it within 15%% of 512 px/m" % (
            n, area, 100 * sum(a for a, k in d if 0.85 <= k <= 1.15) / area))
    return fails


def view(name, eye, target, lens=35, size=(1280, 800)):
    sc = bpy.context.scene
    sc.camera.location = eye
    sc.camera.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    sc.camera.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.filepath = os.path.join(CACHE, "previews", name + ".png")
    bpy.ops.render.render(write_still=True)


def previews():
    """Clay views from the player's distances, beside a 1.70 m figure."""
    sc = bpy.context.scene
    sc.camera = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(sc.camera)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.rotation_euler = 4, (math.radians(50), 0, math.radians(35))
    sc.collection.objects.link(sun)
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.45, 0.55, 0.7, 1)
    bpy.ops.mesh.primitive_plane_add(size=200)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=1.7, location=(1.3, -3.6, 0.85))
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 48
    sc.cycles.use_denoising = False
    view("a_front34", (5.5, -8.5, 2.2), (0, 0, 2.1))
    view("b_lane2m", (2.2, -5.0, 1.7), (0.4, -2.5, 1.5), 28)
    view("c_eave_up", (4.6, -1.6, 1.5), (3.0, 0.2, 2.5), 28)
    view("d_roof", (7.5, -3.5, 3.9), (0, 0, 3.4))
    view("e_30m", (14, -26, 1.8), (0, 0, 2.2))
    view("f_back34", (-6, 8, 2.4), (0, 0, 2.1))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(os.path.join(CACHE, "previews"), exist_ok=True)
    builds = [thatch, ridge, walls, frame_timbers, door, window, gables, ground, tufts]
    if KIND == "grass":
        builds[2:6] = [grass_walls, frame_timbers, door]
    if KIND == "side":  # a quarter turn each way: the door to +X, the window to the front
        builds[4:6] = [lambda: moved(door, lambda x, y: (0.5 - y, x + SIDE_DOOR)),
                       lambda: moved(window, lambda x, y: (y + 0.25, 0.5 - x))]
    if KIND == "old":
        builds[1] = straw_ridge
        builds.append(repairs)
    for build in builds:
        build()
    ob, names, bad = to_mesh()
    fails = check(ob, names, bad)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(CACHE, "house%s.blend" % SUFFIX))
    if "preview" in ARGS:
        previews()
    if fails:
        sys.exit("HOUSE checks failed: %s" % fails)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_apply=True,
                              export_animations=False, export_yup=True, export_tangents=True)
    print("HOUSE wrote", OUT)


if __name__ == "__main__":
    main()
