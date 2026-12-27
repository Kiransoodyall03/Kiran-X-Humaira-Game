"""The drying-deck workshop, its four trades and the potter's firing mound (COMMON_BUILDINGS_PARTS.md, COMMON_RING_DRESSING.md).

    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/yard_workshops.py [piece ...]

6 x 2.2 x 6, door on +x. She runs on the deck: its top is flush at y 2.20 and goods stand only in the two back patches
(x -2.9 to -1.4, |z| 1.15 to 2.85); between them is her way down. Every wall is written as a front (+z) and then turned.
Whatever must still be seen from far roofs uses the cloth slot: the goods slot is not drawn beyond 40 m.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: E402,F403
from river_homes import bar, blades  # noqa: E402
from river_roofway import bush, skin, spray, stem, trail  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

PALE = small.DOOR_BAND
FACE = 2.80  # the walls' outer face; the posts stand proud of it
CANE, CEDAR, RUST, OCHRE, PLAIN, REDS = (.60, .52, .30), (.58, .45, .33), (.50, .32, .17), (.55, .41, .19), (.55, .48, .37), ((.62, .10, .07), (.50, .075, .06), (.68, .15, .09))
GRASS = ((.36, .37, .19), (.29, .32, .16), (.50, .44, .25))
CHAR, ASH, EARTH = (.085, .070, .060), (.33, .275, .22), (.27, .20, .14)
RAW = ((.55, .45, .36), (.60, .50, .40), (.50, .41, .33))  # clay not fired yet
FIRED = ((.50, .315, .21), (.41, .285, .205), (.55, .40, .285))


def far(build, *a, **k):
    """Builds wares in the cloth slot, so they are drawn at any distance."""
    n = len(parts)
    build(*a, **k)
    for p in parts[n:]:
        if p.mat == GOODS:
            p.mat = CLOTH


def plank(a, b, w, t=.035, col=None, across=(0, 1, 0), end=None):
    """A split board from a to b (Godot points). `across` = its width's direction in Blender axes; col = plain colour, not timber."""
    a, b = at(*a), at(*b)
    d = (b - a).normalized()
    s = (Vector(across) - d * d.dot(Vector(across))).normalized()
    n = d.cross(s) * t / 2
    s = s * w / 2
    e = s * (end if end is not None else rng.uniform(.75, 1))
    rings = [[a - s - n, a + s - n, a + s + n, a - s + n], [b - e - n, b + e - n, b + e + n, b - e + n]]
    if col:
        p = Part("slab", CLOTH)
        ids = [[p.v(*q) for q in r] for r in rings]
        p.col = [(*tint(col, .13), 0.0) for _ in range(8)]
        p.faces = [((ids[0][i], ids[0][(i + 1) % 4], ids[1][(i + 1) % 4], ids[1][i]), ((0, 0),) * 4) for i in range(4)]
        p.faces += [(tuple(ids[0]), ((0, 0),) * 4), (tuple(ids[1]), ((0, 0),) * 4)]
        return
    band, u0, long = "board%d" % (PALE if rng.random() < .4 else rng.randrange(6)), rng.uniform(0, 3), (b - a).length
    Part("plank", TI).loft(rings, lambda k, i, j: (u0 + long * k, band_v(band, (0, min(w, .25), 0, min(w, .25), 0)[j] if i % 2 == 0 else .02 * (j - i))),
                           lambda _e, i, _co: (u0 + .02 * i, band_v(band, .05 * i)))


def mat(path, wide, across, thick=.03):
    """A woven reed mat bent along `path` (Godot points, its middle line), `across` = its width's direction in Blender axes."""
    pts, s = [at(*q) for q in path], Vector(across).normalized() * wide / 2
    rings, lens = [], [0.0]
    for k, q in enumerate(pts):
        d = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        n = d.cross(s).normalized() * thick / 2
        e = s * (1 + jit(.04))
        rings.append([q - e - n, q + e - n, q + e + n, q - e + n])
        if k:
            lens.append(lens[-1] + (q - pts[k - 1]).length)
    Part("mat", TH).loft(rings, lambda k, _i, j: ((0, wide, wide + .03, 2 * wide, 2 * wide + .03)[j], band_v("gable", lens[k] % 1.36)), lambda _e, _i, co: (co.x + co.y, band_v("gable", .4)))


def basket_(base, w, h, col=None, upside=False, fill=None):
    """A big basket with darker bands; upside down it shows its foot."""
    c, r = tint(col or rng.choice((WEAVE, CANE, (.46, .34, .19))), .1), w / 2
    band = tuple(q * .62 for q in c)
    rows = [(r * .74, 0, band), (r * .90, h * .33, c), (r * .95, h * .36, band), (r, h * .92, c), (r * 1.05, h, band)]
    if upside:
        rows = [(q, h - y, k) for q, y, k in reversed(rows)]
    else:
        rows += [(r * .86, h * .9, fill or SOOT)]
    lathe("basket", base, rows, c, 8)


# --- the building

def walls(kinds, ropes):
    """One side: three bays between the posts, left to right."""
    for (a, b), kind in zip(((-2.86, -1.0), (-1.0, 1.0), (1.0, 2.86)), kinds):
        if kind:
            kind(a, b)
    x0, x1 = -3.0, 3.0
    for y in (.56, 1.32):
        for a, b, near in ((x0, -.98, kinds[0]), (-1.0, 1.0, kinds[1]), (.98, x1, kinds[2])):
            if near in RAILED:
                bar((a, y + jit(.02), 2.985), (b, y + jit(.04), 2.985), .032, 2, .012, 5)
    for x, near in ((-2.9, kinds[:1]), (-1.0, kinds[:2]), (2.9, kinds[2:])):
        if any(k in RAILED for k in near):
            lash_at(ropes, x, 1.32, 2.99, "x")


def boards(a, b, y0=-.1, y1=1.64):
    split_wall((a, -FACE), (b, -FACE), y0, y1, rough=.07, lean=.012, wide=.235, out=.03)


def gappy(a, b):
    """Boards gone, one hung back crooked across the hole."""
    split_wall((a, -FACE), (b, -FACE), -.1, 1.64, rough=.10, lean=.02, wide=.235, out=.03, skip=.3)
    plank((a + .15, .80, FACE + .04), (b - .2, 1.10, FACE + .04), .21, .035, None, (0, 0, 1))


def reed(a, b):
    """Reed mats lapped over one another, a dark mend on them."""
    grass_panel(a, b, -FACE, -FACE + .08, -.06, .98, "x")
    grass_panel(a + .02, b - .02, -FACE - .03, -FACE + .05, .90, 1.68, "x")


def daub(a, b):
    """Clay smeared over sticks: bulging, cracked away at one corner, where the sticks show."""
    n, ys = 4, (-.1, .24, .58, .92, 1.26, 1.62)
    gone = rng.choice((0, n))
    rings = []
    for k in range(n + 1):
        x = a + (b - a) * k / n
        top = 1.05 if k == gone else 1.40 if abs(k - gone) == 1 else 1.62
        rings.append([at(x, min(y, top) + (jit(.03) if 0 < i < 5 else 0), FACE - .02 + (jit(.03) if 0 < i < 5 else 0)) for i, y in enumerate(ys)] + [at(x, top, FACE - .10), at(x, -.1, FACE - .10)])
    Part("daub", TI).loft(rings, lambda k, i, j: (rings[k][0].x + 3, band_v("earth", (0, .32, 0, .32, 0, .32, .25, 0, .0)[j])), lambda _e, _i, co: (co.y, band_v("earth", .1)))
    for k in range(4):
        x = (a if gone == 0 else b - .75) + .05 + .13 * k
        pole("stick", [at(x, .9, FACE - .06), at(x + jit(.03), 1.70, FACE - .05)], .017, 4)


def hurdle(a, b):
    """Split rods woven round stakes."""
    xs = [a + (b - a) * k / 4 for k in range(5)]
    for x in xs[1:-1]:
        pole("stick", [at(x, -.1, FACE - .03), at(x, 1.76 + jit(.06), FACE - .03)], .034, 5)
    y, k = -.04, 0
    while y < 1.55:
        h, side, band, u0 = rng.uniform(.18, .25), 1 if k % 2 else -1, "board%d" % (PALE if rng.random() < .25 else rng.randrange(6)), rng.uniform(0, 3)
        rings = []
        for i, x in enumerate(xs):
            z = FACE - .03 + side * (-1) ** i * .046
            rings.append([at(x, y + .006, z + .012), at(x, y + h, z + .012), at(x, y + h * .5, z - .025)])
        Part("rod", TI).loft(rings, lambda q, i, j, u0=u0, band=band, h=h: (u0 + .46 * q, band_v(band, (0, h, .1, 0)[j])), lambda _e, _i, co, band=band: (co.x, band_v(band, .05)))
        y, k = y + h, k + 1


def half(a, b):
    """A work opening: boards to the knee, a worn sill, the dark room behind."""
    boards(a, b, -.1, .70)
    board("sill", a - .02, b + .02, -FACE - .10, -FACE + .16, .69, .75, "x", band=PALE)


def door(a, b):
    """Half shut: two boards stand in the opening, a mat is rolled up under the beam."""
    board("threshold", a + .08, b - .08, -FACE - .04, -FACE + .12, -.1, .09, "x")
    for k in range(3):
        board("door_board", b - .10 - .25 * (k + 1) + .004, b - .10 - .25 * k - .004, -FACE + .02, -FACE + .06, .06, 1.74 - rng.uniform(0, .05), band=PALE if k != 1 else None)
    bar((b - .84, .50, FACE), (b - .08, .52, FACE), .028, 1, 0)
    bar((b - .84, 1.35, FACE), (b - .08, 1.33, FACE), .028, 1, 0)
    mat_roll(a + .10, b - .10, -2.93, 1.74)


def logs(a, b):
    """Firewood and offcuts stacked to the beam, cut ends out."""
    dark(a, b, -.1, 1.5, FACE - .32, FACE - .28)
    y, row = .09, 0
    while y < 1.5:
        x = a + .13 + .13 * (row % 2)
        while x < b - .1:
            r = rng.uniform(.108, .142)
            z = FACE + .10 + jit(.07)
            pole("log", [at(x, y + jit(.012), FACE - .30), at(x + jit(.01), y + jit(.012), z)], r, 6)
            x += .268
        y, row = y + .228, row + 1


RAILED = (boards, reed, gappy, daub)


def deck():
    for x in (-2.9, -1.0, 1.0, 2.9):
        for z in (-2.9, -1.0, 1.0, 2.9):
            if max(abs(x), abs(z)) > 2:
                pole("post", [at(x + jit(.03), -.12, z + jit(.03)), at(x + jit(.05), .95, z + jit(.05)), at(x, 1.88, z)], rng.uniform(.085, .11), 7, .15)
    for z in (-2.9, 2.9):
        pole("beam", wobble(at(-3.10, 1.905, z), at(3.09, 1.905, z), 4, .012), .078, 7)
    for z in (-1.0, 1.0):
        for s in (1, -1):
            pole("beam", [at(s * 2.55, 1.905, z), at(s * (3.06 + jit(.03)), 1.905, z)], .078, 7)
    for k in range(11):
        x = -2.85 + .57 * k
        for a, b in ((-3.07, 3.07),) if k in (0, 10) else ((-3.05, -2.6), (2.6, 3.05)):
            pole("joist", [at(x, 2.02 + jit(.012), a + jit(.03)), at(x + jit(.02), 2.02, b + jit(.03))], .055, 5)
    for turn in range(4):  # the bark that keeps the room below dry hangs out past the planks
        def rim():
            n = 9
            rings = []
            for k in range(n + 1):
                x, out, low = -3.02 + 6.04 * k / n, 3.02 + rng.uniform(.0, .07), rng.uniform(.01, .09)
                rings.append([at(x, 2.118, 2.7), at(x, 2.118, out), at(x, 2.075 - low, out + .02), at(x, 2.075, 2.7)])
            Part("bark", TI).loft(rings, lambda k, i, j: (6.04 * k / n + turn, band_v("bark", (0, .33, .42, .08, .0)[j])), lambda _e, _i, co: (co.x, band_v("bark", .1)))
        shift(rim, turn=turn)
    for k in range(22):
        z0, z1 = -3 + 6 * k / 22, -3 + 6 * (k + 1) / 22
        cut, landing = rng.choice((-1.5, -.6, .4, 1.3)) + jit(.2), abs(z0 + z1) < 2.1
        ends = [s * (3.0 + (0 if landing else rng.uniform(-.05, .05))) for s in (-1, 1)]
        for a, b in ((ends[0], cut - .006), (cut + .006, ends[1])):
            board("deck", a, b, -z1 + .005, -z0 - .005, 2.12, 2.20 - rng.uniform(0, .01), "x", band=PALE if rng.random() < .55 else None)
    for turn in range(4):
        def ties():
            r = Part("lashings", TI)
            for x in (-2.9, 2.9):
                lash_at(r, x, 1.88, 2.985, "x")
        shift(ties, turn=turn)


def moss_row(p, x0, x1, turn, deep=.2):
    """Moss creeping in over the deck's edge; lies flat on the planks."""
    n = max(2, round((x1 - x0) / .16))
    rows, q = [], at(0, 0, 0)
    c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[turn]
    for k in range(n + 1):
        x, w = x0 + (x1 - x0) * k / n, deep * math.sin(math.pi * (k + .15) / (n + .3)) ** .6 * rng.choice((.25, .6, 1.0, 1.5)) * rng.uniform(.8, 1.2)
        row = []
        for y, z in ((2.19 - w * rng.uniform(.1, .7), 3.08), (2.212, 3.03), (2.216, 3.03 - w * .55), (2.203, 3.0 - w)):
            q = at(x, y, z)
            row.append(p.v(c * q.x - s * q.y, s * q.x + c * q.y, q.z))
        rows.append(row)
        p.col += [(*tint(q, .12), 0) for q in ((.17, .16, .09), (.23, .23, .12), (.29, .28, .15), (.25, .20, .13))]
    for a, b in zip(rows, rows[1:]):
        for i in range(3):
            p.faces.append(((a[i], b[i], b[i + 1], a[i + 1]), ((0, 0),) * 4))


def creeper(x, z, run_, low=0.0):
    """A hop vine: up a corner post, then along the deck's edge from there (run_ = metres along x), hanging down in tails.
    low = how far under the deck's edge it stays: beside the running path nothing may stand above the planks."""
    sx, sz = math.copysign(1, run_), math.copysign(1, z)
    foot = [at(x + .15 * math.cos(k * 1.5), -.1 + (2.25 - low) * k / 7, z + sz * .10 + .10 * math.sin(k * 1.5)) for k in range(8)]
    edge = [at(x + run_ * k / 5, 2.20 - low + jit(.03), sz * (3.05 + jit(.03))) for k in range(6)]
    stem(foot + edge, .038, (.30, .24, .15), sides=4, taper=.6)
    lv = skin()
    for k in (2, 3, 4, 5, 6):
        spray(lv, foot[k], 6, .15, .23, .7, .06)
    bush(lv, at(x + sx * .05, 2.16 - low, z + sz * .10), .34, 24, .25)
    for k, big in ((1, .27), (2, .21), (3, .25), (4, .16)):
        bush(lv, edge[k] + Vector((0, 0, -.02)), big, 14, .21)
    for k in range(6):
        trail(lv, edge[0].lerp(edge[5], (k + .4) / 5.5) + Vector((0, -sz * .04, -.03)), rng.uniform(.5, 1.25), .20, .5, gap=.13)


def base(sides):
    """The bare building. sides = bay kinds for +z, +x, -z, -x."""
    dark(-2.12, 2.12, -.1, 2.10, -2.12, 2.12)
    for sx in (1, -1):  # no daylight through the corners
        for sz in (1, -1):
            dark(*sorted((sx * 2.05, sx * 2.62)), 1.2, 2.09, *sorted((sz * 2.05, sz * 2.62)))
    deck()
    for turn, kinds in enumerate(sides):
        def side(kinds=kinds):
            walls(kinds, Part("lashings", TI))
        shift(side, turn=turn)
    pad(2.78, 2.78)
    lv = skin("moss")
    for turn, x0, x1 in ((2, -2.8, -2.0), (2, 1.6, 2.7), (0, -2.8, -1.9), (3, 1.4, 2.7), (3, -2.6, -1.6)):
        moss_row(lv, x0 + jit(.1), x1 + jit(.1), turn, rng.uniform(.16, .26))
    # weeds nobody pulls: big tufts at the corners and along the walls, small ones in the deck's back edge
    for x, z, n, h in ((3.0, 2.5, 7, .7), (2.6, 3.02, 6, .5), (3.02, -2.75, 7, .62), (2.0, -3.02, 5, .45), (.4, -3.0, 6, .55), (-1.6, -3.04, 8, .8), (-1.7, 3.02, 7, .72), (-3.02, 1.9, 8, .8), (-3.02, .2, 5, .4),
                       (-3.02, -1.4, 7, .65), (-3.0, -3.0, 7, .7)):
        blades([at(x + jit(.12), -.04, z + jit(.12)) for _ in range(n)], h, GRASS, .5, .055, .4)
    leaves = skin()  # docks and creepers nobody cuts back, never on the door's side
    for x, z, big, n in ((-3.05, 2.45, .42, 15), (-3.05, -1.75, .34, 11), (-2.35, -3.05, .36, 12), (2.75, 3.05, .30, 9)):
        bush(leaves, at(x, .12, z), big, n, .30)
    for z in (-2.5, -1.7, 1.6, 2.4):
        blades([at(-2.99 + jit(.03), 2.17, z + jit(.12)) for _ in range(5)], .32, GRASS, .6, .045, .4)


def awning(a, b, lift=0.0):
    """Old straw laid on sticks over a work opening: two courses, their lips ragged, propped from the sill."""
    for (y0, z0, y1, z1), band in (((1.80, 3.16, 1.60, 3.46), "field_a"), ((2.02, 2.94, 1.76, 3.28), "field_b")):
        n, rings = 7, []
        for k in range(n + 1):
            x, sag = a + (b - a) * k / n, .05 * math.sin(math.pi * k / n) - lift
            tip = jit(.035)
            rings.append([at(x, y0 - sag, z0), at(x, y1 - sag + tip, z1 + tip), at(x, y1 - .10 - sag + tip, z1 - .02 + tip), at(x, y0 - .10 - sag, z0 - .02)])

        def uv(k, i, j, n=n, band=band):
            return (b - a) * k / n, band_v(band, .35 if j == 0 else .80) if i == 0 else band_v("cut", (0, .02, .14, .02, .14)[j])
        Part("awning", TH).loft(rings, uv, lambda _e, _i, co: (co.y, band_v("cut", .1)))
    for x in (a + .12, b - .15):
        bar((x, .76, 2.93), (x + jit(.05), 1.62 + lift, 3.36), .03, 1, 0, 5)


def hung_mat(x, y, wide, drop, z=3.0):
    """A mat thrown over a wall rail."""
    mat([(x, y - drop * .4, z - .035), (x, y + .035, z), (x, y - drop * .5, z + .05), (x + jit(.03), y - drop, z + .06)], wide, (1, 0, 0), .028)


def prop(x, z, sx, sz):
    """A pole that holds up a tired corner."""
    bar((x + sx * .30, -.08, z + sz * .30), (x, 1.92, z), .06, 2, .02, 6)


def workshop_flat_roof():
    base(((boards, reed, boards), (half, door, boards), (gappy, boards, reed), (boards, boards, gappy)))
    creeper(-2.95, -2.95, 1.7)

    def front():
        awning(-2.95, -1.05)
        far(jar_, at(1.45, -.02, 3.05), .44, .56, FIRED[1])
        basket_(at(1.95, 0, 3.05), .46, .36)
        far(jar_, at(-2.2, .75, FACE - .1), .34, .42, FIRED[0])
        far(jar_, at(-1.7, .75, FACE - .14), .28, .32, FIRED[2])
    shift(front, turn=1)

    def lane():  # what leans in the lane: a spare board, poles, a mat on the rail
        plank((1.5, -.03, 3.22), (1.72, 1.78, 3.02), .24, .04, None, (1, 0, 0), 1)
        plank((1.80, -.03, 3.18), (1.92, 1.45, 3.02), .20, .04, None, (1, 0, 0), 1)
        hung_mat(-2.45, 1.36, .75, .80)
    shift(lane, turn=2)
    prop(2.92, -2.95, .4, .2)


# --- weaver: a red sail of drying cloth

def fall(x0, x1, y, z, drop, col, swing=.6, across_z=False, n=5):
    """A length of heavy cloth, gathered a little, its hem dirty. Front coordinates, or along z when across_z."""
    m = 4
    pts = [(x0 + (x1 - x0) * k / m, .05 * (-1) ** k) for k in range(m + 1)]
    sheet([at(z + o, y, q) if across_z else at(q, y, z + o) for q, o in pts], (0, 0, -drop), [tint(col, .06)], swing, n, 0, .05)
    p = parts[-1]
    for k in range(len(p.verts)):
        t = k // (m + 1) / n
        p.col[k] = (*mix(p.col[k][:3], (.20, .12, .09), .35 * t ** 3), p.col[k][3])


def roll(a, b, r, col):
    """A bolt of folded cloth: flat, soft, its ends in shade."""
    a, b = at(*a), at(*b)
    k = rng.uniform(.86, 1)
    a, b = a.lerp(b, 1 - k), b.lerp(a, 1 - k)
    s, t = small.frame(b - a)
    p = Part("roll", GOODS)
    p.col, rings = [], []
    for t_, dark_ in ((0, .70), (.04, 1), (.5, .92), (.96, 1), (1, .70)):
        q = a.lerp(b, t_)
        ring = []
        for i in range(8):
            f = TAU * (i + .5) / 8
            o = (s * math.cos(f) + t * math.sin(f)) * r
            ring.append(p.v(q.x + o.x * 1.7, q.y + o.y * 1.7, q.z + o.z * .72 + (jit(.012) if o.z > 0 else 0)))
            p.col.append((*(c * dark_ * (.86 if i % 2 else 1) for c in col), 0))
        rings.append(ring)
    p.faces = [((u[i], u[(i + 1) % 8], v[(i + 1) % 8], v[i]), ((0, 0),) * 4) for u, v in zip(rings, rings[1:]) for i in range(8)]
    p.faces += [(tuple(reversed(rings[0])), ((0, 0),) * 8), (tuple(rings[-1]), ((0, 0),) * 8)]


def skein(top, long, col):
    """Yarn over a stick: narrow at the top, a fat loop below, light and dark strands."""
    p, rings = Part("skein", CLOTH), []
    p.col = []
    for t, r in ((-.03, .030), (.12, .055), (.40, .085), (.82, .115), (.96, .085), (1, .03)):
        turn = t * 1.3
        rings.append([p.v(top.x + r * math.cos(TAU * i / 6 + turn), top.y + r * math.sin(TAU * i / 6 + turn), top.z - t * long) for i in range(6)])
        p.col += [(*(q * (.62 if i % 2 else 1.05) for q in col), .25 * max(t, 0)) for i in range(6)]
    p.faces = [((u[i], u[(i + 1) % 6], v[(i + 1) % 6], v[i]), ((0, 0),) * 4) for u, v in zip(rings, rings[1:]) for i in range(6)]
    p.faces += [(tuple(rings[0]), ((0, 0),) * 6), (tuple(reversed(rings[-1])), ((0, 0),) * 6)]


def loom_bay(a, b):
    """The opening beside the door: an upright loom, its red cloth half done."""
    half(a, b)
    z = FACE - .22
    for x in (a + .20, b - .20):
        bar((x, .1, z), (x + jit(.03), 1.80, z - .05), .042, 1, 0, 6)
    bar((a + .06, 1.66, z + .03), (b - .06, 1.68, z + .03), .05, 1, 0, 6)
    mid_ = (a + b) / 2
    sheet([at(mid_ - .60 + 1.2 * k / 6, 1.24 + .04 * (k % 3), z + .05) for k in range(7)], (0, 0, -.62), [REDS[0], REDS[0], REDS[1]], .05, 3)
    p = skin("warp")
    for k in range(15):
        x = mid_ - .58 + 1.16 * k / 14
        ids = [p.v(*at(x + e, y, z + .055)) for y in (1.16, 1.66) for e in (-.022, .022)]
        p.col += [(*tint((.44, .19, .11), .2), 0.0)] * 4
        p.faces.append(((ids[0], ids[1], ids[3], ids[2]), ((0, 0),) * 4))
    bar((a + .10, 1.30, z + .11), (b - .10, 1.27, z + .11), .03, 1, 0, 5)


def workshop_weaver():
    """Red hangs over her head only; at her own height just the cloth on the loom is red."""
    def curtain(a, b):
        board("threshold", a + .08, b - .08, -FACE - .04, -FACE + .12, -.1, .09, "x")
        for x0, x1, drop, c in ((a + .52, a + .98, 1.55, OCHRE), (a + 1.0, a + 1.42, 1.45, PLAIN), (a + 1.44, b - .10, 1.58, RUST)):
            fall(x0, x1, 1.78, FACE + .06, drop, c, .35)
        bar((a, 1.78, FACE + .05), (b, 1.78, FACE + .05), .03, 1, 0)

    base(((boards, reed, boards), (loom_bay, curtain, boards), (reed, boards, gappy), (boards, reed, boards)))
    creeper(-2.95, -2.95, 1.75)
    creeper(2.95, -2.95, -1.5, .30)

    def front():  # the wall right of the door
        for k, (c, y) in enumerate(((OCHRE, 1.33), (RUST, 1.36), (PLAIN, 1.32))):
            sheet([at(1.28 + .48 * k + .36 * q / 3, y, 3.03 + .02 * (q % 2)) for q in range(4)], (0, 0, -.62 - .1 * (k % 2)), [tint(c)], .25, 3)
        awning(-2.95, -1.05, .04)
        basket_(at(1.45, 0, 3.02), .50, .42, None, False, OCHRE)
        basket_(at(2.02, 0, 3.0), .40, .32, None, False, (.70, .52, .22))
    shift(front, turn=1)

    def ramp_side():  # seen as she comes to the ramp
        for x0, x1, drop, c in ((-2.62, -2.05, 1.02, RUST), (-2.0, -1.45, .86, PLAIN)):
            fall(x0, x1, 1.36, 3.04, drop, c, .3, n=3)
        for x in (1.62, 2.20):
            bar((x, .03, 2.85), (x, .03, 3.30), .045, 1, 0, 5)
        for k, (y, z) in enumerate(((.14, 3.07), (.265, 3.05), (.39, 3.07))):
            far(roll, (1.45 + jit(.05), y, z), (2.35 + jit(.05), y, z), .095, (RUST, PLAIN, OCHRE)[k])
    shift(ramp_side, turn=0)

    # the sail: one mast on the corner post, a slanting yard, cloth nearly to the deck
    pole("mast", [at(-2.78, 1.2, 2.74), at(-2.74, 3.2, 2.70), at(-2.80, 5.75, 2.62)], .085, 8, .35)
    a, b = Vector((-2.68, 4.02, 1.10)), Vector((-2.70, 5.28, 3.12))
    pole("yard", wobble(at(*a), at(*b), 3, .02), .048, 6)
    ropes = Part("lashings", TI)
    lash_at(ropes, -2.68, 5.08, 2.70, "z")
    line(at(-2.79, 5.66, 2.62), at(*a.lerp(b, .06)), .05, .018, 0, 4)
    line(at(-2.79, 5.60, 2.62), at(-1.55, 2.2, 2.86), .04, .018, 0, 4)
    lump("stone", at(-1.55, 2.24, 2.86), (.14, .12, .09), (.40, .38, .34))
    for k, c in enumerate((REDS[0], REDS[1], RUST, REDS[0], REDS[2])):
        q = a.lerp(b, .05 + .185 * k)
        r = a.lerp(b, .05 + .185 * k + .165)
        m = 3
        drop = (q.y + r.y) / 2 - rng.uniform(2.42, 2.95)
        sheet([at(-2.63 + .07 * (-1) ** i, q.y + (r.y - q.y) * i / m, q.z + (r.z - q.z) * i / m) for i in range(m + 1)], (0, 0, -drop), [tint(c, .06)], .9, 7, 0, .06)

    def patch():  # yarn dyed and hung on three crossed poles, the dye tub, cloth stacked
        c = (-2.16, -2.02)
        tops = []
        for k in range(3):
            f = TAU * k / 3 + .5
            foot, top = at(c[0] + .70 * math.cos(f), 2.18, c[1] + .70 * math.sin(f)), at(c[0] - .20 * math.cos(f), 4.65 + jit(.15), c[1] - .20 * math.sin(f))
            pole("post", [foot, top], .050, 6, .2)
            tops.append((foot, top))
        for k in range(3):  # sticks tied low across the legs; skeins hang from them
            p, q = tops[k][0].lerp(tops[k][1], .62), tops[(k + 1) % 3][0].lerp(tops[(k + 1) % 3][1], .62)
            d = (q - p).normalized()
            p, q = p - d * .12, q + d * .12
            pole("batten", [p, q], .026, 5)
            for i in range(3):
                s = p.lerp(q, .24 + .26 * i)
                col = ((.62, .10, .07), (.72, .48, .15), (.50, .075, .06), RUST)[(k + i) % 4]
                long = rng.uniform(.75, 1.05)
                skein(s, long, col)
        rope("lashings", [at(c[0] + .10 * math.cos(g), 4.14, c[1] + .10 * math.sin(g)) for g in [TAU * i / 7 for i in range(8)]], [(math.cos(TAU * i / 7), -math.sin(TAU * i / 7), 0) for i in range(8)], .10, .02)
        for k in range(4):
            z = -1.42 + jit(.03)
            far(roll, (-2.76 + jit(.04), 2.265 + .125 * k, z), (-2.06, 2.265 + .125 * k, z + jit(.04)), .095, (RUST, REDS[1], (.62, .43, .16), REDS[0])[k])
        basket_(at(-2.60, 2.2, -2.62), .52, .40, (.36, .24, .15), False, REDS[1])
    patch()


# --- basket and mat maker: a fountain of canes

def workshop_basket():
    def stall(a, b):
        half(a, b)
        for k in range(3):
            x = a + .36 + .57 * k
            basket_(at(x, .75, FACE - .10), rng.uniform(.42, .52), rng.uniform(.34, .46))
        for k in range(3):
            x = a + .35 + .55 * k
            y = 1.33 + jit(.05)
            basket_(at(x, y, FACE - .04), .36, .30, None, True)
            pole("string", [at(x, y + .28, FACE - .04), at(x, 1.90, FACE + .05)], .014, 4)

    base(((hurdle, boards, hurdle), (stall, door, hurdle), (boards, reed, boards), (hurdle, boards, reed)))
    creeper(-2.95, 2.95, 1.55)

    def front():
        for x, r, h in ((1.30, .13, 1.62), (1.60, .15, 1.45), (1.93, .12, 1.72)):  # rolled mats on end
            straw_roll("mat_roll", [at(x, -.03, 3.12), at(x + jit(.02), h / 2, 3.07), at(x + jit(.05), h, 3.02)], r, 7)
        awning(-2.95, -1.05, .06)
        tray(at(2.42, .33, 3.16), .62, (0, -1, .28))
        basket_(at(-.62, 0, 2.98), .46, .34, CANE)  # half made, its ribs still standing
        for k in range(10):
            f = TAU * k / 10
            q = at(-.62, .30, 2.98)
            o = Vector((math.cos(f), math.sin(f), 0))
            stem([q + o * .22, q + o * .27 + Vector((0, 0, .28)), q + o * .20 + Vector((0, 0, .58))], .014, CANE, sides=3)
    shift(front, turn=1)

    def lane():
        for k, (x, y, w) in enumerate(((-2.35, 1.12, .70), (-1.62, .92, .56), (1.75, 1.02, .78))):
            far(tray, at(x, y, 3.05), w, (0, -1, .06))
    shift(lane, turn=0)

    # cut canes stood up to dry in stooks: feet apart, tied at the neck, tops fanning out
    for x, z, tall, wide, n in ((-2.28, 2.22, 2.75, .95, 24), (-2.52, 1.46, 1.75, .62, 13)):
        q = at(x, 2.19, z)
        neck = q + Vector((jit(.05), jit(.05), tall * .47))
        for k in range(n):
            f = k * 2.4 + jit(.2)
            o, t = Vector((math.cos(f), math.sin(f), 0)), ((k + .5) / n) ** .5
            tip = q + o * t * wide * .62 + Vector((0, 0, tall * rng.uniform(.80, 1.08) * (1 - .14 * t)))
            tip.x, tip.y = max(-3.12, min(-1.40, tip.x)), max(-3.12, min(-1.12, tip.y))
            stem([q + o * wide * .36 * t, neck + o * .13 * t, tip], .034, rng.choice((CANE, (.48, .45, .26), (.64, .54, .34), (.40, .40, .22))), lambda t: .25 * t * t, 3, .45)
        turn = [TAU * i / 7 for i in range(8)]
        rope("tie", [neck + Vector((.16 * math.cos(g), .16 * math.sin(g), 0)) for g in turn], [(math.cos(g), math.sin(g), 0) for g in turn], .12, .03)
    far(tray, at(-1.72, 2.225, 1.62), .62, (.05, 0, 1))

    # the other patch: a crooked post hung with winnowing trays, mats rolled up at its foot, a leaning tower of baskets
    path = [(-2.44, 1.2, -2.42), (-2.36, 3.0, -2.36), (-2.48, 4.75, -2.46)]
    pole("post", [at(*q) for q in path], .085, 7, .3)
    for y, w, (nx, ny, nz) in ((4.18, 1.02, (1, -.12, .30)), (3.45, .84, (.35, -.15, -1)), (3.28, .78, (.55, .10, 1)), (3.90, .66, (-1, -.1, .5))):
        i = 0 if y < 3 else 1
        c = Vector(path[i]).lerp(Vector(path[i + 1]), (y - path[i][1]) / (path[i + 1][1] - path[i][1]))
        long = math.hypot(nx, nz)
        far(tray, at(c.x + nx / long * .115, y, c.z + nz / long * .115), w, (nx, -nz, ny))
    for x, z, h in ((-2.12, -2.62, 1.30), (-1.94, -2.36, 1.08)):
        straw_roll("mat_roll", [at(x, 2.19, z), at((x - 2.38) / 2 - .02, 2.19 + h / 2, (z - 2.38) / 2), at(-2.25, 2.19 + h, -2.38 + (z + 2.38) * .5)], .13, 7)
    tower = at(-2.58, 2.2, -1.48)
    y = 0
    for k, w in enumerate((.68, .62, .58, .50, .42)):
        h = w * .62
        far(basket_, tower + Vector((.035 * k * k * .4 + jit(.02), jit(.03), y)), w, h, None, True)
        y += h * .86


def tray(c, w, normal):
    """A round flat winnowing tray standing on its edge: pale, with darker rings."""
    p = Part("tray", GOODS)
    n = Vector(normal).normalized()
    s = n.cross(Vector((0, 0, 1))).normalized()
    t = s.cross(n)
    p.col, rings = [], []
    base_ = tint((.52, .435, .285), .08)
    for r, o, k in ((.36, -.03, .75), (.5, .02, .62), (.44, .022, 1.15), (.24, .012, .92), (.05, .012, 1.15)):
        rings.append([p.v(*(Vector(c) + (s * math.cos(TAU * i / 10) + t * math.sin(TAU * i / 10)) * r * w + n * o)) for i in range(10)])
        p.col += [(*(q * k * (.72 if i % 2 and r < .4 else 1) for q in base_), 0) for i in range(10)]  # the split canes cross in a star
    for a, b in zip(rings, rings[1:]):
        p.faces += [((a[i], a[(i + 1) % 10], b[(i + 1) % 10], b[i]), ((0, 0),) * 4) for i in range(10)]
    p.faces += [(tuple(reversed(rings[0])), ((0, 0),) * 10), (tuple(rings[-1]), ((0, 0),) * 10)]


# --- woodworker: boards on end, mortars, a trough half dug out

def mortar(base_, w, h, col):
    dark_ = tuple(q * .6 for q in col)
    lathe("mortar", base_, [(w * .46, 0, dark_), (w * .44, h * .18, col), (w * .24, h * .42, dark_), (w * .27, h * .54, col), (w * .50, h * .80, col), (w * .52, h, tuple(min(1, q * 1.2) for q in col)), (w * .40, h, col), (w * .22, h * .72, dark_)], col, 10)


def workshop_wood():
    def bench(a, b):
        for x in (a + .35, b - .75):
            pole("stump", [at(x, -.1, FACE - .02), at(x, .42, FACE - .02)], .12, 8)
        pole("bench", [at(a + .12, .50, FACE - .02), at(b - .5, .50, FACE - .02)], .12, 8)
        for k in range(4):  # half-shaped spades leaning inside
            x = a + .30 + .33 * k
            plank((x, .62, FACE + .02), (x + .06, 1.28, FACE - .13), .055, .045, CEDAR, (1, 0, 0), 1)
            plank((x + .055, 1.22, FACE - .12), (x + .09, 1.76, FACE - .22), .20, .035, CEDAR, (1, 0, 0), .8)

    base(((boards, logs, boards), (logs, bench, half), (boards, boards, gappy), (gappy, boards, boards)))
    creeper(-2.95, 2.95, 1.6)

    def front():
        x = 1.95
        awning(1.05, 2.95, .02)
        far(mortar, at(1.42, .75, FACE), .36, .46, CEDAR)
        far(mortar, at(1.90, .75, FACE), .34, .40, (.58, .40, .27))
        far(mortar, at(2.38, .75, FACE - .02), .38, .48, CEDAR)
        pole("block", [at(x, -.1, 3.06), at(x, .42, 3.06)], .23, 9)
        pole("handle", [at(x + .05, .47, 3.08), at(x + .42, .95, 3.05)], .024, 5)
        far(slab, "slab", x - .07, x + .16, .41, .50, 3.04, 3.12, IRON)
        p = Part("shavings", CLOTH)  # curls of fresh wood trodden into the ground
        p.col, p.open = [], True
        for _ in range(26):
            c, f, s = at(rng.uniform(1.15, 2.85), .035, rng.uniform(2.92, 3.32)), rng.uniform(0, TAU), rng.uniform(.06, .13)
            d, e = Vector((math.cos(f), math.sin(f), 0)) * s, Vector((-math.sin(f), math.cos(f), 0)) * s * .45
            ids = [p.v(*q) for q in (c - d, c + e, c + d + Vector((0, 0, s * .8)), c - e)]
            p.col += [(*tint(CEDAR, .15), 0)] * 4
            p.faces.append((tuple(ids), ((0, 0),) * 4))
    shift(front, turn=1)

    def lane():
        for k in range(4):
            x = 1.25 + .36 * k
            plank((x, -.04, 3.26 + jit(.04)), (x + jit(.12), rng.uniform(1.45, 1.80), 3.03), rng.uniform(.20, .28), .04, (CEDAR, None)[k % 2], (1, 0, 0), 1)
    shift(lane, turn=0)

    # boards drying on end round a living-crooked mast
    pole("mast", [at(-2.78, 1.2, 2.76), at(-2.55, 3.2, 2.45), at(-2.42, 4.95, 2.05)], .085, 7, .3)
    c = at(-2.44, 4.1, 2.12)
    for k in range(9):
        f = TAU * (k + .5) / 9 + jit(.1)
        o = Vector((math.cos(f), math.sin(f), 0))
        foot = Vector((c.x, c.y, 2.19)) + o * Vector((.52, .72, 0)).length * .72
        top = Vector((c.x, c.y, 0)) - o * .02 + Vector((0, 0, rng.uniform(4.0, 4.75)))
        top += o * .17
        plank((foot.x, foot.z, -foot.y), (top.x, top.z, -top.y), rng.uniform(.20, .29), .035, (CEDAR, None, (.62, .42, .29))[k % 3], (-o.y, o.x, 0))
    turn = [TAU * i / 8 for i in range(9)]
    for y in (3.86, 3.95):
        rope("tie", [at(c.x + .27 * math.cos(g), y, -c.y + .27 * math.sin(g)) for g in turn], [(math.cos(g), -math.sin(g), 0) for g in turn], .07, .022)

    # a trough half dug out of one log, on crossed legs, the adze still in it
    y, x = 2.94, -2.36
    for z in (-2.62, -1.48):
        for s in (1, -1):
            bar((x + s * .36, 2.18, z), (x - s * .24, 3.10, z + .04 * s), .048, 1, 0, 6)
    trough(x, y, -2.98, -1.18, .30)
    pole("handle", [at(x + .02, y + .12, -1.75), at(x + .34, y + .66, -1.62)], .024, 5)
    far(slab, "slab", x - .10, x + .05, y + .06, y + .15, -1.80, -1.70, IRON)
    for k in range(4):  # the next logs wait below
        pole("log", [at(-2.78 + .24 * k, 2.29, -2.75 + jit(.1)), at(-2.78 + .24 * k, 2.29, -1.35 + jit(.1))], .10, 7)


def trough(x, y, z0, z1, r):
    p = Part("trough", CLOTH)
    p.col, rings = [], []
    for k, t in enumerate((0, .10, .22, .60, .72, 1)):
        dug = 1 if k in (2, 3) else 0
        ring = []
        for i in range(8):  # round below, flat on top
            f = math.pi + math.pi * i / 7
            ring.append(p.v(*at(x + r * math.cos(f), y + .06 + r * math.sin(f), z0 + (z1 - z0) * t)))
            p.col.append((*tint((.29, .215, .16) if 0 < i < 7 else (.42, .32, .23), .12), 0))
        for i in range(4):
            u = .78 - .52 * i
            ring.append(p.v(*at(x + r * u, y + .06 - (.21 if dug and i in (1, 2) else .0), z0 + (z1 - z0) * t)))
            p.col.append((*tint((.47, .33, .22) if dug and i in (1, 2) else (.66, .50, .35), .08), 0))
        rings.append(ring)
    m = 12
    for a, b in zip(rings, rings[1:]):
        p.faces += [((a[i], a[(i + 1) % m], b[(i + 1) % m], b[i]), ((0, 0),) * 4) for i in range(m)]
    p.faces += [(tuple(rings[0]), ((0, 0),) * m), (tuple(reversed(rings[-1])), ((0, 0),) * m)]


# --- potter: jars on poles, a stair of pots

def jar_(base_, w, h, col, upside=False, sides=8):
    c, r = tint(col, .08), w / 2
    d = tuple(q * .6 for q in c)
    rows = [(r * .42, 0, d), (r * .88, h * .27, c), (r, h * .50, c), (r * .84, h * .72, c), (r * .50, h * .87, d), (r * .72, h, c)]
    if sides < 8:
        del rows[3]
    if not upside:
        rows.append((r * .42, h * .95, SOOT))
    else:
        rows = [(q, h - y, k) for q, y, k in reversed(rows)]
    lathe("jar", base_, rows, c, sides)


def workshop_potter():
    def shelves(a, b):
        half(a, b)
        z = FACE - .16
        for x in (a + .06, b - .06):
            bar((x, .70, z), (x, 1.84, z), .04, 1, 0, 5)
        board("shelf", a + .02, b - .02, -z - .14, -z + .12, 1.27, 1.31, "x", band=PALE)
        for y, n, w in ((.75, 4, .36), (1.31, 3, .29)):
            for k in range(n):
                jar_(at(a + .22 + (b - a - .44) * k / (n - 1), y, z + .04 + jit(.03)), w * rng.uniform(.9, 1.1), w * rng.uniform(1.1, 1.35), rng.choice(FIRED), k % 3 == 1 and y > 1, 6)

    base(((daub, boards, daub), (shelves, door, daub), (daub, daub, boards), (daub, None, daub)))
    shift(lambda: daub(-1.0, 1.0), turn=3)
    creeper(-2.95, -2.95, 1.5)

    def front():
        awning(-2.95, -1.05, .05)
        heap = [(.52, -.05, None), (.46, .10, None), (.34, .27, None), (.17, .40, None), (.05, .43, None)]
        far(lathe, "heap", at(2.15, 0, 3.02), [(q, y, tint((.42, .36, .30), .12)) for q, y, _c in heap], (.42, .36, .30), 9)
        plank((1.62, .0, 3.12), (1.50, 1.15, 3.03), .15, .035, CEDAR, (1, 0, 0), .4)
        far(jar_, at(1.30, -.02, 3.08), .42, .52, FIRED[0])
        far(bowl, at(2.80, -.01, 3.08), .34, .17, FIRED[1])
    shift(front, turn=1)

    def lane():  # pots by the neck from the wall rail
        for k, x in enumerate((-2.55, -2.15, -1.72, -1.36)):
            w = (.34, .28, .36, .26)[k]
            y = 1.05 - .16 * (k % 2)
            far(jar_, at(x, y - w * 1.15, 3.13), w, w * 1.15, FIRED[k % 3], False, 7)
            pole("string", [at(x, y - .04, 3.13), at(x, 1.36, 3.0)], .018, 4)
        hung_mat(1.9, 1.36, .85, .95)
    shift(lane, turn=0)

    # washed clay jars drying mouth down on poles of all heights
    for k, (x, z, top, w) in enumerate(((-2.72, 2.68, 4.45, .56), (-2.30, 2.30, 3.85, .52), (-2.76, 1.98, 4.02, .46), (-2.35, 2.78, 3.30, .50), (-2.02, 1.86, 3.15, .44), (-2.62, 1.42, 3.45, .50))):
        pole("post", [at(x, 2.12, z), at(x + jit(.04), (2.2 + top) / 2, z + jit(.04)), at(x, top - .03, z)], .042, 6, .15)
        far(jar_, at(x, top - w * 1.22, z), w * .92, w * 1.28, (RAW + FIRED)[(k * 2 + 3) % 6], True, 10 if k < 3 else 9)
    for a, b, y in (((-2.72, 2.68), (-2.30, 2.30), 2.62), ((-2.76, 1.98), (-2.62, 1.42), 2.75), ((-2.35, 2.78), (-2.02, 1.86), 2.52)):  # low ties keep them from falling
        bar((a[0], y, a[1]), (b[0], y + .05, b[1]), .024, 1, 0, 4)

    # a stair of three boards with the last firing on it, a mat thrown over one end
    for z in (-1.32, -2.70):  # two sloping bearers, each on a back leg
        bar((-1.50, 2.19, z), (-2.86, 3.52, z), .045, 1, 0, 5)
        bar((-2.74, 2.19, z), (-2.62, 3.30, z), .045, 1, 0, 5)
    bar((-2.80, 2.19, -1.95), (-2.62, 3.24, -1.95), .04, 1, 0, 5)
    for k in range(3):
        x, y = -1.78 - .40 * k, 2.44 + .42 * k
        shift(lambda: board("shelf", 1.14, 2.90, -.17, .17, y - .045, y, "x", band=PALE if k != 1 else None), x, 0, 0, 1)
        n = (4, 4, 3)[k]
        for i in range(n):
            w = (.32, .37, .50)[k] * rng.uniform(.9, 1.08)
            if (k, i) == (0, 3):
                continue
            far(jar_, at(x + jit(.02), y, -1.34 - 1.36 * i / (n - 1)), w, w * rng.uniform(1.05, 1.3), rng.choice(RAW if k == 0 else FIRED), False, 8 if k == 2 else 6)


# --- the potter's firing mound

def firing_mound():
    n, rows = 16, []
    p = Part("mound", CLOTH)
    p.col = []
    for r, y, c in ((1.04, -.10, CHAR), (.90, .10, (.20, .14, .10)), (.76, .30, (.31, .225, .16)), (.52, .46, (.35, .26, .185)), (.24, .55, (.28, .20, .15)), (.05, .53, CHAR)):
        ring = []
        for k in range(n):
            f = TAU * k / n
            q = r * (1 + (.07 * math.sin(3 * f + 1) + jit(.05) if r > .1 else 0))
            ring.append(p.v(*at(q * math.cos(f), y + (jit(.035) if y > 0 else 0), q * math.sin(f))))
            p.col.append((*tint(mix(c, CHAR, .75 if (k * 7) % 5 == 0 else 0), .14), 0))
        rows.append(ring)
    for a, b in zip(rows, rows[1:]):
        p.faces += [((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]), ((0, 0),) * 4) for k in range(n)]
    p.faces += [(tuple(reversed(rows[0])), ((0, 0),) * n), (tuple(rows[-1]), ((0, 0),) * n)]
    shell = BVHTree.FromPolygons([tuple(v) for v in p.verts], [f for f, _ in p.faces])

    def on(f, q, out=.0):
        """A point on the heap at angle f, q metres from its middle, and the way the surface faces there."""
        hit = None
        while hit is None:  # the heap's edge is uneven: step in until there is heap below
            hit, n_, _i, _d = shell.ray_cast(at(q * math.cos(f), 2, q * math.sin(f)), (0, 0, -1))
            q -= .03
        n_ = n_ if n_.z > 0 else -n_
        return hit + n_ * out, n_

    # no scorched disc: it looks like a slab. Raked-out ash lies in low drifts instead, their rims under the ground
    s = skin("ash")
    for f, q, wide, c in ((.2, 1.08, .44, ASH), (1.25, .98, .36, CHAR), (2.3, 1.10, .50, ASH), (3.3, 1.00, .36, CHAR), (4.5, 1.06, .46, ASH), (5.6, 1.00, .36, CHAR)):
        mid_ = s.v(*at(q * math.cos(f), .07, q * math.sin(f)))
        s.col.append((*tint(c, .1), 0))
        rim = []
        for k in range(8):
            g, w = TAU * k / 8, wide * rng.uniform(.75, 1.25)
            rim.append(s.v(*at(q * math.cos(f) + w * math.cos(g), -.03, q * math.sin(f) + w * math.sin(g))))
            s.col.append((*mix(c, EARTH, .85), 0))
        s.faces += [((mid_, rim[(k + 1) % 8], rim[k]), ((0, 0),) * 3) for k in range(8)]
    # the straw it was heaped with, laid like a roof, burnt towards the top; the clay smeared over it has fallen off in places
    straw = skin("straw")
    for q, count, long in ((.78, 46, .30), (.56, 40, .32), (.34, 26, .32)):
        for k in range(count):
            f = TAU * (k + rng.uniform(-.4, .4)) / count
            if math.sin(3 * f + q * 9) > .72:
                continue
            c = tint(mix((.66, .45, .25), CHAR, rng.choice((0, .1, .3, .75)) + (.3 if q < .4 else 0)), .14)
            w = rng.uniform(.035, .06)
            ids = [straw.v(*on(f + e / q, q - .10, .02)[0]) for e in (-w, w)]
            ids.append(straw.v(*on(f + jit(.16), min(.98, q - .10 + long * rng.uniform(.7, 1.15)), .05)[0]))
            straw.col += [(*(v * .6 for v in c), 0)] * 2 + [(*c, 0)]
            straw.faces.append((tuple(ids), ((0, 0),) * 3))
    # pots: three still stand in the heap to the shoulder, one has slid out, one lies cooling beside it
    for f, r, y, w, tip in ((.5, .20, .28, .50, .22), (2.6, .36, .22, .42, .40), (4.6, .40, .20, .38, .45), (3.6, .80, 0, .42, 1.5), (1.05, 1.02, 0, .38, 2.6)):
        k = len(parts)
        jar_((0, 0, 0), w, w * 1.08, rng.choice(FIRED), False, 7)
        turn = Vector((0, 0, 1)).rotation_difference(Vector((math.cos(f) * tip, -math.sin(f) * tip, 1)))
        for q in parts[k:]:
            low = 0 if y else -.03 - min((turn @ v).z for v in q.verts)  # those outside lie on the ground
            q.mat, q.verts = CLOTH, [turn @ v + at(r * math.cos(f), y + low, r * math.sin(f)) for v in q.verts]
            q.col = [(*mix(c[:3], CHAR, .55 if (i * 5) % 7 < 2 else 0), 0) for i, c in enumerate(q.col)]
    for f, q, big in ((.0, .84, .17), (1.9, .82, .14), (5.2, .83, .16)):  # where the crust has cracked the fire still shows
        e = Part("ember", GOODS)
        e.open = True
        c, n_ = on(f, q, .055)
        a, b = small.frame(n_)
        e.v(*c)
        e.col = [(.80, .30, .05, .75)]
        for ring, col in ((.5, (.52, .13, .03, .35)), (1.0, (.05, .035, .03, 0))):
            for k in range(7):
                g, w = TAU * k / 7, big * ring * rng.uniform(.7, 1.3)
                v = c + (a * math.cos(g) * 1.3 + b * math.sin(g) * .8) * w
                e.v(*v)
                e.col.append(col)
        e.faces = [((0, 1 + k, 1 + (k + 1) % 7), ((0, 0),) * 3) for k in range(7)] + [((1 + k, 8 + k, 8 + (k + 1) % 7, 1 + (k + 1) % 7), ((0, 0),) * 4) for k in range(7)]
    for f, d in ((2.2, .5), (5.0, -.4), (5.9, .9)):  # half-burnt sticks raked out of it
        a, b = at(.9 * math.cos(f), .09, .9 * math.sin(f)), at(1.35 * math.cos(f + d * .5), .035, 1.35 * math.sin(f + d * .5))
        stem([a, b], .028, CHAR, sides=4, taper=.3)


PIECES = {"workshop_flat_roof": workshop_flat_roof, "workshop_weaver": workshop_weaver, "workshop_basket": workshop_basket, "workshop_wood": workshop_wood,
          "workshop_potter": workshop_potter, "firing_mound": firing_mound}

if __name__ == "__main__":
    run(PIECES, 5100)
