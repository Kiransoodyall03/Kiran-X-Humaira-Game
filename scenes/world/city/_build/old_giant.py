"""The shrine square's well: a dug-out camphor trunk, split and bound with rope, brim-full, a wooden face under its water; and the
carved water bird that turns on its pole (COMMON_RING_DRESSING.md, Study 3 A.2). The bird is a model of its own, so the scene can turn it.

    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/old_giant.py [well_giant|weather_bird]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: E402,F403
from mathutils import geometry  # noqa: E402

SLOTS.append("well_water")  # MAT_well_water.tres: the river's shader, still and green
STILL = len(SLOTS) - 1
MOSS, FERN, SEDGE = (0.165, 0.22, 0.085), (0.14, 0.235, 0.09), (0.28, 0.35, 0.15)
LEAF = (0.27, 0.36, 0.13)
PEBBLE, SLATE, PALEWOOD, SILT = (0.78, 0.77, 0.71), (0.36, 0.35, 0.30), (0.86, 0.74, 0.55), (0.07, 0.085, 0.05)
ROUND.update(("trunk", "bird"))

LEVEL = .65  # the water
WORN = -.09  # the painted ground round the well lies this low (-0.04 to -0.12)
NOTCH, SPLIT, MARK = math.radians(24), math.radians(-42), math.radians(152)  # round the trunk from the front (+z), + = towards +x
SNAG = math.radians(-168)  # where a shard of the old trunk still stands
SPLINTERS = [(-.80, 0), (-.60, .22), (-.52, .14), (-.42, .66), (-.35, .54), (-.25, 1.20), (-.18, 1.0), (-.09, 1.36), (.01, .84), (.10, .98), (.17, .50), (.30, .56), (.40, .20), (.56, .24), (.76, 0)]  # its broken edge
MARK_R, MARK_TOP = 1.33, 7.75


def ring_at(f, r, y):
    return at(r * math.sin(f), y, r * math.cos(f))


def near(f, g, wide):
    """1 at angle g, falling to 0 `wide` away."""
    d = abs((f - g + math.pi) % TAU - math.pi) / wide
    return 0 if d >= 1 else (1 + math.cos(math.pi * d)) / 2


def outside(f, y):
    foot = max(0, (.62 - y) / .80) ** 1.3
    flutes = .035 * math.cos(13 * f) * min(1, max(0, 1.6 - y))  # an old tree's furrows, running down into its roots
    return 1.11 + .05 * math.sin(3 * f + 1) + .03 * math.cos(7 * f + .4) + flutes + foot * (.17 + .27 * math.cos(5 * f + .8))


def rim(f):
    lip = .83 + .06 * math.sin(2 * f + 2.2) + .04 * math.sin(5 * f)
    d = (f - SNAG + math.pi) % TAU - math.pi
    for (a, up), (b, to) in zip(SPLINTERS, SPLINTERS[1:]):
        if a <= d < b:
            lip += up + (to - up) * (d - a) / (b - a)
    return lip + (.60 - lip) * min(1, 1.5 * near(f, NOTCH, .42)) - .12 * near(f, SPLIT, .16)


def trunk():
    fixed = [SPLIT - .10, SPLIT, SPLIT + .10] + [(SNAG + d + math.pi) % TAU - math.pi for d, _up in SPLINTERS]
    turns = sorted([q for q in (TAU * k / 32 - math.pi for k in range(32)) if min(abs((q - g + math.pi) % TAU - math.pi) for g in fixed) > .10] + fixed)
    p = Part("trunk", TI)
    p.col = None
    rows = []
    for f in turns:
        top, crack = rim(f), .15 if f == SPLIT else 0
        pts = [(outside(f, -.35), -.35), (outside(f, .08), .08), (outside(f, .32) - crack * .6, .32), (outside(f, .60) - crack, min(.60, top - .07)),
               (outside(f, .8) - .02 - crack, top - .03), (1.02 - crack * .4, top), (.90, top - .045), (.87, .62), (.87, -.35)]
        rows.append([p.v(*ring_at(f, r, y)) for r, y in pts])
    across = lambda i: abs((i * .13) % .8 - .4)  # noqa: E731  there and back in the band
    along = (0, .45, .70, 1.0, 1.0, 1.08, 1.16, 1.0, 2.0)
    n, m = len(turns), len(along)
    for a in range(n):
        for k in range(m):
            b, j = (a + 1) % n, (k + 1) % m
            band = "round" if k < 4 or k > 5 else "board6"
            up = [0 if q < 4 or q > 6 else rim(turns[(a + e) % n]) - .83 for e, q in ((0, k), (1, k), (1, j), (0, j))]  # the grain runs on up the shard
            uv = [(along[q] if q or k < m - 1 else 2.9, band_v(band, across(a + e) * (.5 if band == "board6" else 1))) for e, q in ((0, k), (1, k), (1, j), (0, j))]
            p.faces.append(((rows[a][k], rows[b][k], rows[b][j], rows[a][j]), tuple((u + h, v) for (u, v), h in zip(uv, up))))
    # the split itself: a black wedge in the groove
    q = Part("dark", GOODS)
    q.col = [(*SOOT, 0.0)] * 6
    ids = [q.v(*ring_at(SPLIT + s * .055, outside(SPLIT, y) - d, y)) for y, s, d in
           ((.80, -1, .055), (.80, 1, .055), (.80, 0, .2), (.12, -.2, .02), (.12, .2, .02), (.12, 0, .12))]
    for t in ((0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)):
        q.faces.append((tuple(ids[i] for i in t), ((0, 0),) * len(t)))


def pebble(c, size, col=PEBBLE, turn=None, by=.08):
    """A river stone in twenty triangles; c = its middle, size = half its length, width and height."""
    p, t = Part("pebble", GOODS), rng.uniform(0, TAU) if turn is None else turn
    ids = []
    for h, k in ((-.4, 1), (1, .55)):
        for i in range(6):
            f = TAU * (i + .5) / 6
            x, y = size[0] * k * math.cos(f) * rng.uniform(.88, 1.1), size[1] * k * math.sin(f)
            ids.append(p.v(c[0] + x * math.cos(t) - y * math.sin(t), c[1] + x * math.sin(t) + y * math.cos(t), c[2] + size[2] * h))
    c = tint(col, by)
    p.col = [(*(q * (.72 if i < 6 else 1) for q in c), 0.0) for i in range(12)]
    for i in range(6):
        j = (i + 1) % 6
        p.faces.append(((ids[i], ids[j], ids[6 + j], ids[6 + i]), ((0, 0),) * 4))
    p.faces += [(tuple(reversed(ids[:6])), ((0, 0),) * 6), (tuple(ids[6:]), ((0, 0),) * 6)]


def moss(f0, f1, down, n=7):
    """A thin blanket of moss over the rim: its lower edge hangs in uneven tongues, its upper one is tucked in at the water."""
    p = Part("moss", GOODS)
    p.col = []
    rings = []
    for k in range(n + 1):
        f, t = f0 + (f1 - f0) * k / n, math.sin(math.pi * k / n) ** .5
        top, fall = rim(f), max(.04, down * t * (rng.uniform(.85, 1.2) if k % 2 else rng.uniform(.35, .6)))
        puff, low = .008 + .018 * t, top - fall
        pts = [(outside(f, low) - .03, low), (outside(f, low + fall * .45) + puff, low + fall * .45), (outside(f, top) + puff, top - .03), (1.02, top + puff),
               (.89 - puff * .5, top - .03), (.93, top - .10)]
        rings.append([p.v(*ring_at(f, r, y)) for r, y in pts])
        c = tint(MOSS, .25)
        p.col += [(*(q * g for q in c), 0.0) for g in (.45, .8, 1.15, 1.3, .8, .5)]
    m = len(pts)
    for a, b in zip(rings, rings[1:]):
        for i in range(m):
            j = (i + 1) % m
            p.faces.append(((b[i], b[j], a[j], a[i]), ((0, 0),) * 4))
    p.faces += [(tuple(rings[0]), ((0, 0),) * m), (tuple(reversed(rings[-1])), ((0, 0),) * m)]
    p.open = True  # it is closed, but so thin that Blender's own guess turns it inside out


def hoop(y, wide=.12):
    """A rope pulled tight round the trunk and the pole that stands against it: their convex outline."""
    foot = mark_at(y)
    pts = [Vector((outside(f, y) * math.sin(f), outside(f, y) * math.cos(f))) for f in (TAU * k / 20 for k in range(20))]
    pts += [Vector((foot.x + .115 * math.cos(f), -foot.y + .115 * math.sin(f))) for f in (TAU * k / 8 for k in range(8))]
    hull = [pts[i] for i in geometry.convex_hull_2d(pts)]
    start = min(range(len(hull)), key=lambda i: (hull[i] - Vector((-.2, -1.1))).length)  # its ends meet at the back
    hull = hull[start:] + hull[:start + 1]
    keep = [hull[0]]
    for q in hull[1:-1]:
        if (q - keep[-1]).length > .26:
            keep.append(q)
    keep.append(hull[-1])
    rope("lashings", [at(q.x, y + .012 * math.sin(i * 1.7), q.y) for i, q in enumerate(keep)], [at(q.x, 0, q.y) for q in keep], wide, .055)


def mark_at(y):
    """The pole's middle at height y."""
    foot, top = ring_at(MARK, MARK_R, 0), ring_at(MARK, MARK_R + .10, 0)
    v = foot.lerp(top, max(0, y) / MARK_TOP) + Vector((.05 * math.sin(max(0, y) * 1.1), 0, 0)) * (1 - max(0, y) / MARK_TOP)
    v.z = y
    return v


def leaves():
    p = Part("leaves", CLOTH)
    p.col, p.open = [], True
    return p


def frond(p, root, f, length, rise, col=FERN):
    """One fern leaf: an arching spine with leaflets that shorten towards the tip."""
    root, n, c = Vector(root), 7, tint(col, .22)
    out, side = Vector((math.sin(f), -math.cos(f), 0)), Vector((math.cos(f), math.sin(f), 0))
    spine = [root + out * length * (t * .95) + Vector((0, 0, rise * (2.3 * t - 1.75 * t * t))) for t in (k / n for k in range(n + 1))]
    for k in range(n):
        a, b, wide = spine[k], spine[k + 1], length * .25 * math.sin(math.pi * (.22 + .70 * k / n))
        for s in (1, -1):
            tip = a.lerp(b, 1.15 if k < n - 1 else .8) + side * s * wide + Vector((0, 0, -.15 * wide))
            ids = [p.v(*q) for q in (a, b, tip)]
            p.col += [(*(q * (.6 + .12 * k) for q in c), .25 * k / n), (*(q * (.7 + .12 * k) for q in c), .25 * k / n), (*(q * 1.2 for q in c), .3 * k / n)]
            p.faces.append((tuple(ids), ((0, 0),) * 3))


def fern(p, x, y, z, n, length, spread=(0, TAU), col=FERN):
    for k in range(n):
        f = spread[0] + (spread[1] - spread[0]) * (k + rng.uniform(.2, .8)) / n
        frond(p, at(x, y, z), f, length * rng.uniform(.75, 1.1), length * rng.uniform(.6, 1.0), col)


def sedge(p, x, y, z, n, h, col=SEDGE, wide=.055):
    for _ in range(n):
        f, r, k = rng.uniform(0, TAU), rng.uniform(.25, .7), h * rng.uniform(.6, 1.1)
        a, b = at(x + .07 * math.cos(f), y, z + .07 * math.sin(f)), at(x + r * k * math.cos(f), y + k * (1.1 - r * .7), z + r * k * math.sin(f))
        s, m = Vector((-math.sin(f), -math.cos(f), 0)) * wide / 2, a.lerp(b, .55) + Vector((0, 0, .1 * k))
        ids = [p.v(*q) for q in (a - s * .6, a + s * .6, m + s, m - s, b)]
        c = tint(col, .2)
        p.col += [(*(q * g for q in c), w) for g, w in ((.6, 0), (.6, 0), (1, .12), (1, .12), (1.2, .3))]
        p.faces += [((ids[0], ids[1], ids[2], ids[3]), ((0, 0),) * 4), ((ids[3], ids[2], ids[4]), ((0, 0),) * 3)]


def shoot(p, f, r, y, height, out, n):
    """A young branch of the old tree: a thin stem and pairs of broad camphor leaves."""
    foot, tip = ring_at(f, r, y), ring_at(f, r + out, y + height)
    way = [foot.lerp(tip, t) + Vector((0, 0, .18 * height * math.sin(math.pi * t))) for t in (0, .35, .7, 1)]
    pole("wedge", way, .02, 4, .5)
    for k in range(n):
        t, g = .30 + .70 * (k + .5) / n, 2.4 * k + f
        i = min(2, int(t * 3))
        a = way[i].lerp(way[i + 1], t * 3 - i)
        d = Vector((math.cos(g), math.sin(g), rng.uniform(.0, .5))).normalized() * rng.uniform(.17, .25)
        s = d.cross(Vector((0, 0, 1))).normalized() * d.length * .27
        ids = [p.v(*q) for q in (a, a + d * .5 + s, a + d, a + d * .5 - s)]
        c = tint(LEAF, .2)
        p.col += [(*(q * u for q in c), w) for u, w in ((.7, .1), (.95, .2), (1.2, .3), (.95, .2))]
        p.faces.append((tuple(ids), ((0, 0),) * 4))


def water():
    """The still sheet, out to the wood and over the notch's lip."""
    p = Part("water", STILL)
    p.open = True
    ring = [p.v(*ring_at(TAU * k / 28, 1.10 if near(TAU * k / 28, NOTCH, .24) > 0 else .89, LEVEL)) for k in range(28)]
    mid = p.v(*at(0, LEVEL, 0))
    p.faces = [((ring[k], ring[(k + 1) % 28], mid), ((0, 0),) * 3) for k in range(28)]


def spill():
    """The overflow: one film over the lip that parts into three uneven threads, white where they run thick."""
    p = leaves()
    path = [(.95, LEVEL + .006), (1.10, LEVEL + .004), (1.22, .57), (1.30, .38), (1.335, .15), (1.35, WORN - .05)]  # it falls clear of the ropes
    for mid, k0, wide in ((-.105, 1, (.062, .062, .050, .030, .022, .040)), (.012, 0, (.062, .062, .056, .040, .036, .062)), (.118, 2, (.052, .052, .034, .016, .013, .024))):
        for k, (r, y) in enumerate(path):
            for s, w in ((-1, .15), (0, 1), (1, .15)):
                f = NOTCH + mid * (1, 1, .95, .85, .8, .85)[k] + s * wide[k] + .010 * math.sin(k * 2.1 + k0)
                p.v(*ring_at(f, r + (.022 * s * s - .022) * -(k > 1), y))
                p.col.append((*mix((.20, .27, .16), (.80, .82, .74), w * (.2, .45, .8, .9, .95, 1)[k]), 0.0))
        n = len(p.verts) - 18
        for k in range(5):
            for i in (0, 1):
                q = n + 3 * k + i
                p.faces.append(((q, q + 1, q + 4, q + 3), ((0, 0),) * 4))


def face(c, tip, turn):
    """The mask, cut from a broad hoe: the haft's hole is its mouth. Lies on its back, chin to the front."""
    first = len(parts)
    p = Part("mask", GOODS)
    p.col = []
    outline = [(0, -.38), (.075, -.355), (.145, -.25), (.19, -.08), (.215, .10), (.215, .29), (.13, .33), (0, .335)]
    outline += [(-x, y) for x, y in outline[-2:0:-1]]
    rings = []
    for k, z, shade in ((.97, -.05, .5), (1, -.012, .85), (.80, .018, 1.0), (.40, .034, 1.06)):
        rings.append([p.v(x * k, y * k, z) for x, y in outline])
        p.col += [(*(q * shade for q in PALEWOOD), 0.0)] * len(outline)
    n = len(outline)
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            p.faces.append(((a[i], a[j], b[j], b[i]), ((0, 0),) * 4))
    p.faces += [(tuple(rings[0]), ((0, 0),) * n), (tuple(rings[-1]), ((0, 0),) * n)]

    def flat(pts, z, h, col, name="slab"):
        q = Part(name, GOODS)
        k = len(pts)
        a, b = [q.v(x, y, z) for x, y in pts], [q.v(x, y, z + h) for x, y in pts]
        q.col = [(*col, 0.0)] * (2 * k)
        q.faces = [((a[i], a[(i + 1) % k], b[(i + 1) % k], b[i]), ((0, 0),) * 4) for i in range(k)] + [(tuple(a), ((0, 0),) * k), (tuple(b), ((0, 0),) * k)]
    for s in (1, -1):
        flat([(s * x, y) for x, y in ((.036, .035), (.085, .082), (.140, .088), (.180, .070), (.130, .040), (.080, .024))], .0, .036, SOOT)  # eyes
        flat([(s * x, y) for x, y in ((.018, .105), (.085, .172), (.155, .170), (.195, .125), (.145, .132), (.085, .126))], .0, .055, tuple(q * 1.08 for q in PALEWOOD))  # brows
    flat([(.058 * math.cos(TAU * i / 8), -.235 + .036 * math.sin(TAU * i / 8)) for i in range(8)], .0, .036, SOOT)
    q = Part("nose", GOODS)
    ids = [q.v(*v) for v in ((-.022, .13, .02), (.022, .13, .02), (.052, -.12, .02), (-.052, -.12, .02), (0, .12, .058), (0, -.105, .092))]
    q.col = [(*(k * u for k in PALEWOOD), 0.0) for u in (.75, .75, .7, .7, 1.12, 1.18)]
    q.faces = [(t, ((0, 0),) * len(t)) for t in ((0, 1, 2, 3), (0, 4, 1), (1, 4, 5, 2), (2, 5, 3), (3, 5, 4, 0))]
    m = Vector(c)
    for part in parts[first:]:
        for i, v in enumerate(part.verts):
            v = Vector((v.x, v.y * math.cos(tip) - v.z * math.sin(tip), v.y * math.sin(tip) + v.z * math.cos(tip)))
            part.verts[i] = m + Vector((v.x * math.cos(turn) - v.y * math.sin(turn), v.x * math.sin(turn) + v.y * math.cos(turn), v.z))


def sunk_jar(c, w, f, tip, col):
    """A plain jar under the water, its mouth towards angle f, `tip` = how far it points up."""
    r, dark = w / 2, tuple(q * .6 for q in col)
    p = lathe("jar", (0, 0, 0), [(r * .4, 0, dark), (r, w * .5, None), (r * .85, w * .8, None), (r * .55, w * .95, dark), (r * .75, w * 1.12, None), (r * .5, w * 1.10, SOOT)], tint(col), 8)
    turn = Vector((0, 0, 1)).rotation_difference(Vector((math.sin(f), -math.cos(f), tip)))
    p.verts = [Vector(c) + turn @ (v - Vector((0, 0, w * .55))) for v in p.verts]


def well_giant():
    trunk()
    water()
    lathe("bed", (0, 0, .10), [(.93, 0, None), (.93, .28, None), (.60, .38, tuple(q * 1.5 for q in SILT)), (.30, .43, tuple(q * 1.8 for q in SILT))], SILT, 10)
    face(at(.03, .575, .02), math.radians(3), math.radians(-7))
    sunk_jar(at(-.54, .50, -.16), .31, math.radians(-30), .2, CLAY)
    sunk_jar(at(.55, .50, -.22), .27, math.radians(60), .2, PALECLAY)
    sunk_jar(at(-.10, .56, -.62), .33, math.radians(-30), 2.5, DARKCLAY)  # its mouth stands out of the water
    for x, z, size in ((-.27, .22, .08), (-.33, .08, .06), (-.22, .38, .07), (.33, .28, .09), (.40, .14, .06), (.27, .43, .06), (.05, .52, .075), (.30, -.34, .08), (-.31, -.30, .07)):
        pebble(at(x, .54 + jit(.02), z), (size, size * .75, .035))  # white pebbles bed the mask
    for k in range(6):  # peach stones
        pebble(at(-.56 + .05 * k + jit(.03), .585 + jit(.01), .16 + .07 * k + jit(.05)), (.05, .035, .03), (.45, .25, .13))
    spill()

    pole("mark", [mark_at(y) for y in (-.35, .8, 2.3, 4.2, 6.2, MARK_TOP)], .10, 9, .50)
    for y in (.27, .50):
        hoop(y)
    for f in (-1.25, 1.35):  # wedges driven under the rope to tighten it
        a = ring_at(f, outside(f, .5) + .005, .39)
        pole("wedge", [a, ring_at(f + .02, outside(f, .5) + .055, .76)], .035, 5)
    for f0, f1, down, n in ((-132, -50, .50, 9), (31, 82, .44, 6), (-22, 15, .42, 5), (112, 146, .34, 4)):
        moss(math.radians(f0), math.radians(f1), down, n)

    g = leaves()
    for f, r, n, size in ((-75, 1.40, 5, .82), (-112, 1.42, 4, .62), (68, 1.42, 5, .78), (104, 1.42, 3, .52)):
        f = math.radians(f)
        fern(g, r * math.sin(f), WORN - .03, r * math.cos(f), n, size, (f - 1.7, f + 1.7))
    for f, n, size in ((-96, 4, .46), (128, 4, .44)):  # and rooted in the moss on the rim
        f = math.radians(f)
        fern(g, 1.0 * math.sin(f), rim(f), 1.0 * math.cos(f), n, size, (f - 1.0, f + 1.0), (.17, .28, .10))
    for f, r, n, h in ((-4, 1.46, 11, .80), (50, 1.50, 12, .92), (3, 2.0, 7, .55), (44, 2.05, 7, .50)):
        f = math.radians(f)
        sedge(g, r * math.sin(f), WORN - .05, r * math.cos(f), n, h, wide=.065)
    for f, high, out, n in ((-141, 1.25, .30, 10), (-133, .85, .42, 7), (158, .80, .25, 7)):  # the giant is still alive
        shoot(g, math.radians(f), 1.0, rim(math.radians(f)) - .06, high, out, n)
    for k in range(20):  # the overflow's bed: white river pebbles, packed at the lip, scattering outwards
        t = (k / 19) ** 1.35
        f = NOTCH + (.17 + .05 * t) * (-1, .1, 1)[k % 3] + jit(.06)
        size = (.15, .10, .12, .08, .13)[k % 5] * rng.uniform(.9, 1.1) * (1.05 - .3 * t)
        pebble(ring_at(f, 1.36 + .92 * t + jit(.04), WORN - .01 - .015 * t + size * .21), (size, size * .75, size * .42))
    for k, f in enumerate((86, 97, 107, 119)):  # one white pebble on the rim for every wish
        f = math.radians(f)
        pebble(ring_at(f, 1.03, rim(f) + .025), (.065 - .006 * k, .05, .035))
    for f, r, size in ((141, 1.56, .16), (165, 1.58, .14), (-20, 1.62, .24)):  # stones at the pole's foot, one to kneel on
        f = math.radians(f)
        pebble(ring_at(f, r, WORN), (size, size * .8, size * .42), SLATE)


def weather_bird():
    """A wild goose with outstretched neck, hewn from one log, plank wings through its back. It stands at its height over the pole's
    foot, so the timber's shader takes it for high wood; its axis is x = z = 0 and it flies towards +x."""
    def body(name, rows, sides=8):
        rings = [[at(x, y + h * math.sin(TAU * (k + .5) / sides), w * math.cos(TAU * (k + .5) / sides)) for k in range(sides)] for x, y, w, h in rows]
        Part(name, TI).loft(rings, lambda k, _i, j: (rows[k][0] + 2, band_v("round", .06 * j)), lambda _e, _i, co: (co.x, band_v("round", .1 + co.y)))
    y = MARK_TOP + .24
    body("bird", [(-.86, y + .07, .16, .018), (-.60, y + .05, .10, .035), (-.40, y, .13, .10), (-.05, y - .02, .17, .15), (.25, y + .01, .12, .12), (.45, y + .10, .075, .085),
                  (.72, y + .20, .06, .065), (.88, y + .25, .08, .085), (.98, y + .24, .05, .05), (1.20, y + .19, .015, .012)])
    for s in (1, -1):  # wings: two planks, swept back, their tips cut in three
        outline = [(.20, .0), (.24, .30), (.10, .72), (-.10, 1.02), (-.20, .86), (-.30, .90), (-.32, .70), (-.42, .70), (-.36, .36), (-.26, .0)]
        rings = [[at(x, y + .09 + .30 * z ** 1.2 + d, s * z) for x, z in outline] for d in (0, .035)]
        Part("wing", TI).loft(rings, lambda i, _e, j: (outline[j % 10][0], band_v("board6", .02 * i)), lambda _e, _i, co: (co.x * .8 + abs(co.y), band_v("board6", .13 + co.x * .2)))
    for p in parts:  # larger than life: it has to steer her from forty metres off
        p.verts = [Vector((v.x * 1.3, v.y * 1.3, y + (v.z - y) * 1.3)) for v in p.verts]
    pole("pin", [at(0, MARK_TOP - .12, 0), at(0, y, 0)], .04, 6)


PIECES = {"well_giant": well_giant, "weather_bird": weather_bird}

if __name__ == "__main__":
    run(PIECES, 3600)
