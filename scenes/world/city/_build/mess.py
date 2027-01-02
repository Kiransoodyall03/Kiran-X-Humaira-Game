"""Ten groups of clutter that gather against walls, each with one cause (COMMON_RING_DRESSING.md, Study 2 D). Looks only, no collision.
Axes as in pieces.py's mess(): Godot, the wall at z = 0, growing to +z, x along the wall. The big thing of each group is TI or CLOTH,
because GOODS are not drawn past 40 m.
    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/mess.py [piece ...] [out=<folder>]"""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dress_kit import *  # noqa: E402,F403
from river_wells import blade, leaves  # noqa: E402

OLDWOOD, FRESHWOOD, CHAR = (.36, .30, .22), (.66, .50, .31), (.075, .065, .06)
ASH, BONE, REED = (.55, .505, .44), (.80, .76, .65), (.58, .50, .33)
HEMP, OCHRE, UNDYED, PLUM = (.60, .53, .38), (.40, .32, .18), (.62, .56, .44), (.29, .23, .22)
BUFF, GREYCLAY = (.62, .45, .30), (.45, .41, .36)


# --- helpers

def lump(name, c, size, col):
    """kit.lump with half the triangles."""
    p, rings = Part(name, GOODS), []
    p.col = []
    for a, (up, wide) in enumerate(((-.75, .62), (.05, 1.0), (.80, .52))):
        ring = []
        for k in range(6):
            f, q = TAU * (k + a * .5) / 6, wide * rng.uniform(.86, 1.14)
            ring.append(p.v(c[0] + size[0] * q * math.cos(f), c[1] + size[1] * q * math.sin(f), c[2] + size[2] * up))
            p.col.append((*tint(col, .15), 0.0))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(6):
            p.faces.append(((a[k], a[(k + 1) % 6], b[(k + 1) % 6], b[k]), ((0, 0),) * 4))
    p.faces += [(tuple(reversed(rings[0])), ((0, 0),) * 6), (tuple(rings[-1]), ((0, 0),) * 6)]


def stone(x, y, z, r=.15):
    lump("stone", at(x, y, z), (r, r * .85, r * .6), STONE)


def tube(pts, radii, cols, sides=6, slot=GOODS, rough=.08, flat=1.0, fray=0.0, name="tube", streak=0.0):
    """A closed body through Godot points, one radius and colour a ring. `flat` squashes it, `fray` makes its last ring ragged,
    `streak` runs light and dark stalks along it."""
    pts = [at(*q) for q in pts]
    p, rings = Part(name, slot), []
    p.col = []
    a, b = small.frame(pts[-1] - pts[0])
    end = (pts[-1] - pts[0]).normalized()
    for i, (q, r) in enumerate(zip(pts, radii)):
        c, ring = cols[min(i, len(cols) - 1)], []
        for k in range(sides):
            f, w = TAU * (k + .5) / sides, r * (1 + jit(rough))
            v = q + a * math.cos(f) * w + b * math.sin(f) * w * flat
            ring.append(p.v(*(v + end * (fray * (-1) ** k * rng.uniform(.4, 1) if i == len(pts) - 1 else 0))))
            p.col.append((*tint(tuple(q * (1 + streak * (-1) ** k) for q in c), .13), 0.0))
        rings.append(ring)
    for u, v in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            p.faces.append(((u[k], u[j], v[j], v[k]), ((0, 0),) * 4))
    p.faces += [(tuple(reversed(rings[0])), ((0, 0),) * sides), (tuple(rings[-1]), ((0, 0),) * sides)]
    return p


def sheaf(a, b, r, col, tie=.35, head=None, slot=CLOTH, sides=7, loose=5):
    """Stalks tied once: from the cut end a to the loose end b."""
    a, b = Vector(a), Vector(b)
    at_ = [a.lerp(b, t) for t in (0, tie, tie + .07, .8, 1)]
    dull = tuple(q * .55 for q in col)
    tube(at_, (r, r * .72, r * .72, r * .92, r * 1.02), (dull, dull, col, col, head or col), sides, slot, .12, 1, r * .9, "sheaf", .24)
    spikes([(b.lerp(a, .12) + Vector((jit(r), jit(r), jit(r) * .5)), (b - a).normalized() * rng.uniform(.14, .26) + Vector((jit(.09), jit(.09), jit(.05)))) for _ in range(loose)], .045, (head or col, col))


def handle(a, b, r=.026):
    """A tool's shaft, pale from use: wood of the wall's own colour is lost against it."""
    tube([a, b], (r, r * .9), ((.52, .42, .28),), 4)


def spikes(ends, wide, cols, droop=0.0):
    """Stiff pointed stalks or leaves, each (root, direction), Godot axes."""
    p = leaves()
    for a, d in ends:
        blade(p, at(*a), at(*(Vector(a) + Vector(d))), wide, rng.choice(cols), .05, droop)


def greens(x, y, z, r, count, long=.24):
    """A bunch of leaves bursting from one point."""
    spikes([((x + jit(r), y, max(.04, z + jit(r))), (long * math.cos(f) * rng.uniform(.4, 1), long * rng.uniform(.3, .9), long * math.sin(f) * rng.uniform(.4, 1))) for f in [TAU * k / count + jit(.3) for k in range(count)]], .095, LEAF, .18)


def mound(x0, x1, deep, height, col, slot=CLOTH, nx=9, nz=4, rough=.05, name="mound"):
    """A heap thrown against the wall: height(u, v) with u along it and v from the wall out; its foot is rounded and sunk."""
    p = Part(name, slot)
    p.col, rows = [], []
    for j in range(nz + 1):
        v, row = j / nz, []
        for i in range(nx + 1):
            u = i / nx
            rim = i in (0, nx) or j == nz
            pinch = math.sqrt(max(0, 1 - .75 * (2 * u - 1) ** 2)) + (jit(.06) if j else 0)
            y = -.03 if rim else max(.02, height(u, v) + jit(rough))
            row.append(p.v(*at(x0 + (x1 - x0) * u + jit(.04), y, .02 + deep * v * pinch)))
            c = col(u, v) if callable(col) else col
            p.col.append((*tint(tuple(q * (.7 if rim else 1) for q in c), .16), 0.0))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(nx):
            p.faces.append(((a[i], b[i], b[i + 1], a[i + 1]), ((0, 0),) * 4))
    ring = rows[0] + [r[-1] for r in rows[1:]] + rows[-1][-2::-1] + [r[0] for r in rows[-2:0:-1]]
    under = [p.v(p.verts[i].x, p.verts[i].y, -.10) for i in ring]
    p.col += [(*(q * .5 for q in (col(.5, .9) if callable(col) else col)), 0.0)] * len(ring)
    m = len(ring)
    for k in range(m):
        p.faces.append(((ring[k], ring[(k + 1) % m], under[(k + 1) % m], under[k]), ((0, 0),) * 4))
    p.faces.append((tuple(reversed(under)), ((0, 0),) * m))
    return p


def ware(x, y, z, w, h, col, broken=0, sides=7, slot=GOODS):
    """A pot. broken = 1: a bite out of its rim, 2: its upper half gone."""
    c, r = tint(col, .1), w / 2
    low = tuple(q * .62 for q in c)
    if broken == 2:
        rows = [(r * .5, 0, None), (r * .95, h * .3, None), (r, h * .55, None), (r * .86, h * .55, low), (r * .5, h * .12, SOOT)]
    else:
        rows = [(r * .5, 0, None), (r * .92, h * .28, None), (r, h * .52, None), (r * .58, h * .84, low), (r * .76, h, None), (r * .60, h * .98, None), (r * .45, h * .8, SOOT)]
    p = lathe("jar", at(x, y, z), rows, c, sides)
    p.mat = slot
    bite = rng.randrange(sides)
    for k in range(sides):
        if broken == 2:
            d = h * rng.uniform(-.22, .30)
            for row in (2, 3):
                p.verts[row * sides + k].z += d
        elif broken and (k - bite) % sides < 3:
            for row in (4, 5):
                p.verts[row * sides + k].z -= h * (.14 if (k - bite) % sides == 1 else .08)
    return p


def basket(x, y, z, w, h, col=WEAVE, fill=None, heap=.05, sides=8, slot=GOODS):
    c, r = tint(col, .12), w / 2
    band = tuple(q * .66 for q in c)
    lathe("tub", at(x, y, z), [(r * .76, 0, None), (r * .95, h * .45, band), (r, h, None), (r * .86, h, band), (r * (.5 if fill else .7), h * .9 + heap if fill else h * .25, fill or SOOT)], c, sides).mat = slot


def tilted(build, x, y, z, lean, way=0.0):
    """Builds upright at the origin, leans it `lean` radians towards `way` (0 = +x, a quarter turn = +z) and seats its lowest point at y."""
    n = len(parts)
    build()
    turn = Vector((0, 0, 1)).rotation_difference(at(math.sin(lean) * math.cos(way), math.cos(lean), math.sin(lean) * math.sin(way)))
    for p in parts[n:]:
        p.verts = [turn @ v for v in p.verts]
    low = min(v.z for p in parts[n:] for v in p.verts)
    for p in parts[n:]:
        p.verts = [v + at(x, y - low - .015, z) for v in p.verts]


def plank(a, b, wide, thick=.045, across=(1, 0, 0), band=None):
    """A split board from a to b, any way up; `across` = the direction of its width."""
    a, b, s = at(*a), at(*b), at(*across)
    d = b - a
    n = d.cross(s).normalized()
    s = n.cross(d).normalized()
    band, u0 = "board%d" % (rng.randrange(small.WALL_BANDS) if band is None else band), rng.uniform(0, 4)
    skew = jit(.05)
    rings = [[tuple(q + s * (e * wide / 2) + n * (f * thick / 2) + d.normalized() * (e * skew * (1 if q is b else 0))) for e, f in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for q in (a, b)]
    Part("plank", TI).loft(rings, lambda k, i, j: (u0 + d.length * k, band_v(band, (wide, thick)[i % 2] if j > i else 0)), lambda _e, i, _c: (u0 + (i % 3) * .02, band_v(band, .02 + .03 * (i // 2))))


def chips(count, x0, x1, z0, z1, size, cols, y=0.0, top=None):
    """Sherds, shavings, shells: bent flakes lying about. top(x, z) = the ground they lie on."""
    p = Part("chips", GOODS)
    p.col = []
    for _ in range(count):
        x, z, f, s = rng.uniform(x0, x1), rng.uniform(z0, z1), rng.uniform(0, TAU), size * rng.uniform(.6, 1.3)
        h, c, ids = (top(x, z) if top else y), tint(rng.choice(cols), .15), []
        for k, r in enumerate((1, .7, 1.1, .6)):
            ids.append(p.v(*at(x + s * r * math.cos(f + k * TAU / 4), h + s * (.05 + (.3 if k == 0 else 0)), z + s * r * math.sin(f + k * TAU / 4))))
        ids += [p.v(*at(x, h + s * .5, z)), p.v(*at(x, h - .02, z))]
        p.col += [(*c, 0.0)] * 5 + [(*(q * .5 for q in c), 0.0)]
        for k in range(4):
            a, b = ids[k], ids[(k + 1) % 4]
            p.faces += [((a, b, ids[4]), ((0, 0),) * 3), ((b, a, ids[5]), ((0, 0),) * 3)]


def lids(x, y, z, r, col=OLDWOOD):
    lathe("lid", at(x, y, z), [(r, 0, None), (r * .98, .045, None), (.05, .06, tuple(q * .8 for q in col))], col, 9).mat = CLOTH


def weeds(*spots):
    """Grass that came up through it: (x, z, height, blades)."""
    tufts([(x, -.02, z, h, n) for x, z, h, n in spots], 0)


def kept(build):
    """Nothing reaches through the wall: it may be a thin fence."""
    def go():
        build()
        for p in parts:
            for v in p.verts:
                v.y = min(v.y, -.012)
    return go


def rag(pts, r, col, slot=CLOTH):
    """A twist of cloth, thrown down."""
    n = len(pts)
    dark_ = tuple(q * .6 for q in col)
    tube(pts, [r * (.55 if k in (0, n - 1) else rng.uniform(.8, 1.2)) for k in range(n)], [dark_ if k % 2 else col for k in range(n)], 7, slot, .25, .7, r * .4, "rag", .16)


# --- the ten

def thatch():
    """Off the mended roof: the rotten straw where it fell, the new reed beside it."""
    BLACK, BROWN = (.115, .095, .075), (.21, .165, .11)
    hill = lambda u, v: .92 * math.exp(-((u - .42) / .30) ** 2) * (1 - v) ** .75  # noqa: E731
    mound(-1.50, .62, .92, hill, lambda u, v: BLACK if rng.random() < .6 else BROWN, nx=9, nz=4, rough=.06)
    for x, y, z, f, up, long, c in ((-.78, .78, .22, 2.7, -.55, .56, BLACK), (-.44, .80, .24, .4, -.60, .58, BROWN), (-.62, .84, .24, 1.5, -.35, .40, BROWN), (-.95, .52, .45, 2.3, -.30, .60, BROWN), (-.30, .56, .46, 1.0, -.42, .62, BLACK),
                                    (-.70, .60, .50, 1.6, -.55, .60, BLACK), (.10, .30, .40, .4, -.22, .55, BROWN), (-.42, .16, .82, 1.3, -.08, .42, BROWN), (-.95, .14, .74, 1.9, -.06, .42, BLACK)):
        a = (x - .3 * long * math.cos(f), y - up * .3 * long, max(.10, z - .3 * long * math.sin(f)))
        b = (x + .7 * long * math.cos(f), max(.05, y + up * .7 * long), max(.08, z + .7 * long * math.sin(f)))
        q = [Vector(a).lerp(Vector(b), t) for t in (0, .5, 1)]
        tube(q, (.08, .13, .12), (tuple(k * .7 for k in c), c, tuple(k * 1.5 for k in c)), 6, CLOTH, .2, .55, .13, "wad", .35)
    ends = []
    for _ in range(30):  # stalks sticking out every way
        u, v, f = rng.uniform(.10, .85), rng.uniform(.0, .8), rng.uniform(0, math.pi)
        ends.append(((-1.50 + 2.12 * u, hill(u, v), .06 + .84 * v), (.24 * math.cos(f) + .3 * (u - .42), rng.uniform(-.08, .22), .22 * math.sin(f) * (1 - v))))
    spikes(ends, .05, (BLACK, BROWN, (.33, .26, .16)), -.1)
    for a, b, r in (((.62, .09, .22), (1.44, .13, .28), .10), ((.58, .09, .44), (1.46, .10, .50), .105), ((.60, .26, .32), (1.40, .32, .38), .10), ((.66, .09, .68), (1.36, .09, .82), .09)):
        sheaf(a, b, r, REED, .3)
    sheaf((1.24, .0, .24), (1.10, 1.36, .14), .10, REED, .45, loose=8)
    handle((.44, .0, .52), (.30, 1.86, .07))  # the rake, head up
    handle((.02, 1.80, .10), (.60, 1.86, .10), .036)
    for k in range(5):
        handle((.06 + .12 * k, 1.82 + .01 * k, .10), (.055 + .12 * k, 1.67 + .01 * k, .17), .019)
    for x, z, f in ((.42, .80, .3), (-.05, .92, 2.0)):  # broken ties
        q = [(x + .16 * k * math.cos(f) + .07 * (-1) ** k * math.sin(f), .025, min(.98, z + .05 * (-1) ** k)) for k in range(4)]
        tube(q, (.022,) * 4, (HEMP,), 4)
    weeds((-1.38, .42, .42, 8), (.56, .30, .46, 8), (1.42, .70, .30, 7))


def firewood():
    """Somebody stacked in a hurry: tight at the stake, run away at the other end."""
    r = .092
    heights = (6, 6, 5, 5, 4, 3, 1, 1)
    for i, h in enumerate(heights):
        for k in range(h):
            x, y = -1.12 + .182 * i + (.09 if k % 2 else 0) + jit(.015), r * .9 + .158 * k
            slide = .10 * max(0, i - 3) / 3
            a, b = at(x + jit(.02), y, .05 + jit(.03)), at(x + slide + jit(.03), y - .05 * slide, .60 + jit(.07))
            pole("log", [a, b], r * rng.uniform(.88, 1.06), rng.choice((4, 5, 5)), jit(.1))
    for x, z, f, y in ((.36, .62, .4, .08), (.52, .34, 1.1, .08), (.30, .80, 2.75, .08), (.40, .50, .75, .23)):  # rolled off
        d = Vector((math.cos(f) * .29, 0, math.sin(f) * .24))
        pole("log", [at(x - d.x, y, z - d.z), at(x + d.x, y + jit(.02), z + d.z)], r, 5)
    bar((-1.27, -.1, .16), (-1.30, 1.18, .10), .045, 1, 0, 6)
    bar((-1.27, -.1, .52), (-1.34, 1.10, .56), .042, 1, 0, 6)
    bar((.25, -.1, .22), (.62, .80, .20), .042, 1, 0, 6)  # the stake that gave way
    tube([(.98, -.02, .60), (.98, .20, .60), (.99, .40, .60)], (.24, .215, .22), ((.24, .20, .15), (.27, .23, .17), (.52, .42, .29)), 9, CLOTH, .05, 1, .012)
    handle((1.02, .40, .60), (.80, .84, .66), .024)  # the axe, left in the block
    tube([(.80, .80, .66), (1.0, .74, .62)], (.03, .03), (IRON,), 4)
    tilted(lambda: tube([(0, 0, 0), (0, .34, 0), (0, .52, 0)], (.15, .15, .035), (OLDWOOD, OLDWOOD, FRESHWOOD), 7, GOODS, .06), 1.10, .0, .28, 1.45, .25)  # an axe-cut end
    for s in (0, 1):  # carrying frame
        handle((1.10 + .34 * s, .0, .42), (1.17 + .22 * s, 1.42, .07), .032)
    for t in (.22, .52, .84):
        handle((1.05 + .06 * t, 1.42 * t, .44 - .35 * t), (1.49 - .10 * t, 1.42 * t + .02, .44 - .35 * t), .026)
    for s in (0, 1):
        handle((1.13 + .30 * s, .32, .33), (1.13 + .30 * s, .44, .66), .024)
    chips(11, .45, 1.35, .56, .95, .055, (FRESHWOOD, (.72, .58, .38)))
    weeds((-1.42, .30, .50, 8), (.70, .16, .55, 9), (-.62, .74, .24, 6))


def ash():
    """Where the hearth is emptied."""
    hill = lambda u, v: .50 * math.exp(-((u - .56) / .27) ** 2) * (1 - v ** 1.3) + .10 * (1 - v)  # noqa: E731
    mound(-1.20, .95, .92, hill, lambda u, v: mix(CHAR, ASH, rng.choice((.35, .7, .9, 1, 1.0, 1))), nx=9, nz=5, rough=.03)
    ware(-.78, 0, .32, .54, .62, (.36, .24, .17), 0, 9, CLOTH)  # a long cooking jar with the steamer still on it
    lathe("jar", at(-.77, .60, .32), [(.13, 0, None), (.21, .16, None), (.25, .40, None), (.215, .40, None), (.13, .10, SOOT)], (.55, .37, .24), 9).mat = CLOTH
    for v in parts[-1].verts[18:21] + parts[-1].verts[27:30]:
        v.z -= .11
    for s in (-1, 1):  # its two horns
        tube([(-.77 + s * .19, .80, .34), (-.77 + s * .33, .86, .36)], (.045, .03), ((.50, .33, .21),), 5, CLOTH)
    tilted(lambda: ware(0, 0, 0, .42, .46, (.30, .20, .15), 1), .02, .40, .30, .95, 1.1)
    tilted(lambda: ware(0, 0, 0, .40, .42, CLAY, 2), .62, .10, .52, .5, .8)
    tilted(lambda: ware(0, 0, 0, .32, .34, DARKCLAY, 2), -.38, .0, .74, 1.0, 2.2)
    for x, y, z, f, up, long in ((.18, .52, .30, .3, .35, .42), (.36, .40, .44, 1.2, -.3, .40), (-.12, .28, .62, 2.6, -.05, .44), (.72, .12, .76, .2, -.05, .46), (.90, .10, .34, 2.4, .3, .36), (-1.12, .07, .70, .5, 0, .40)):
        d = Vector((math.cos(f) * long / 2, up * long / 2, math.sin(f) * long / 2))
        q = Vector((x, y, z))
        tube([q - d, q + d * .3, q + d], (.045, .05, .028), (OLDWOOD, CHAR, (.20, .19, .18)), 5)
    for x, z, f, long, y in ((.18, .84, .25, .46, .07), (-.80, .84, 2.8, .36, .03)):  # fish, eaten
        p, c, s = Part("bones", CLOTH), math.cos(f), math.sin(f)
        p.col, p.open = [], True
        put = lambda u, w: p.v(*at(x + (c * u - s * w) * long, y + .02 - .06 * abs(w), z + (s * u + c * w) * long))  # noqa: E731,B023
        quads = [((-.5, -.03), (.36, -.03), (.36, .03), (-.5, .03)), ((.30, 0), (.40, -.11), (.60, 0), (.40, .11)), ((-.44, 0), (-.62, -.14), (-.54, 0), (-.62, .14))]
        quads += [((u, -w), (u + .07, -w), (u + .09, w), (u + .02, w)) for u, w in ((-.28, .10), (-.12, .15), (.04, .18), (.19, .16))]
        for q in quads:
            p.faces.append((tuple(put(*k) for k in q), ((0, 0),) * 4))
            p.col += [(*BONE, 0.0)] * 4
    chips(12, -.55, 1.05, .74, .98, .05, (BONE, (.62, .58, .54), CLAY))
    weeds((-1.18, .26, .52, 9), (1.08, .22, .44, 8), (1.02, .62, .26, 6))


def kitchen():
    """The cook's corner, in use today."""
    ware(-.62, -.05, .40, .72, .98, (.50, .34, .23), 0, 9, CLOTH)
    lids(-.62, .93, .40, .31)
    tilted(lambda: lathe("bowl", (0, 0, 0), [(.05, 0, None), (.10, .07, None), (.08, .07, None), (.04, .03, SOOT)], GOURD, 7), -.70, .985, .44, .15)
    handle((-.64, 1.05, .46), (-.24, 1.13, .58), .02)
    for x in (.02, .78):
        stone(x, .10, .62, .16)
    plank((-.18, .235, .60), (1.02, .225, .64), .36, .05, (0, 0, 1), small.DOOR_BAND)
    for x, z, w, y in ((.0, .58, .25, .255), (.55, .58, .26, .255), (.04, .60, .21, .345), (.84, .64, .24, .25)):  # washed, upside down
        lathe("bowl", at(x, y, z), [(w * .5, 0, None), (w * .43, .06, None), (w * .25, .12, None), (w * .24, .14, None)], tint(rng.choice((CLAY, BUFF)), .1), 7)
    basket(-1.22, 0, .40, .56, .34, WEAVE, (.22, .27, .11), .02, 9)
    greens(-1.22, .34, .40, .17, 15, .36)
    bar((.42, .0, .40), (1.32, 2.12, .06), .036, 2, .02, 6)  # radishes tied along a leaning pole
    for t, n in ((.50, 3), (.68, 3), (.86, 2)):
        x, y, z = .42 + .90 * t, 2.12 * t, .40 - .34 * t + .05
        for k in range(n):
            u, long = x + (k - (n - 1) / 2) * .115, rng.uniform(.30, .40)
            tube([(u * .3 + x * .7, y - .02, z + .02), (u, y - .15, z + .05), (u + jit(.02), y - .15 - long * .6, z + .05), (u + jit(.02), y - .15 - long, z + .04)], (.02, .052, .045, .008),
                 ((.40, .43, .20), (.70, .68, .48), (.80, .75, .60), (.68, .62, .46)), 4)
        greens(x, y - .02, z + .02, .05, 8, .22)
    lump("stone", at(1.22, .09, .62), (.27, .17, .10), (.34, .33, .31))  # quern and its rubber
    lump("stone", at(1.20, .205, .62), (.07, .16, .045), (.42, .40, .36))
    weeds((-1.02, .10, .42, 7), (.34, .20, .40, 8), (1.42, .30, .34, 7))


def loom():
    """A weaver's leavings: the loom that broke and all that was meant to be mended."""
    for a, b, r in (((-.98, -.03, .66), (-.62, 1.96, .08), .05), ((.02, -.03, .70), (.20, 1.16, .32), .05), ((.23, 1.10, .26), (.52, 1.50, .06), .045)):
        bar(a, b, r, 1, 0, 6)
    for a, b in (((-1.10, .42, .58), (.20, .52, .60)), ((-.94, 1.12, .38), (.34, 1.02, .40)), ((-.80, 1.74, .17), (.26, 1.46, .17))):
        bar(a, b, .038, 1, 0, 5)
    for x0, x1, y0, z, fall, c in ((-.80, -.40, 1.12, .42, .74, UNDYED), (-.24, .12, 1.07, .43, .42, HEMP)):  # the cloth that was on it
        sheet([at(x0 + (x1 - x0) * k / 4, y0 - .06 * (x0 + (x1 - x0) * k / 4 + .8) * .8, z + .03 * (-1) ** k) for k in range(5)], (0, 0, -fall), [c, tuple(q * .9 for q in c)], .35, 4, 0, .22)
    for x in (-.50, -.22, .02):  # hanks over the top bar
        y = 1.74 - .28 * (x + .80) / 1.06
        tube([(x, y - .55, .23), (x + .01, y - .25, .245), (x, y + .035, .19), (x - .01, y - .20, .11)], (.085, .06, .045, .05), (HEMP, HEMP, tuple(q * .75 for q in HEMP)), 5, GOODS, .1, .6)
    basket(-1.22, 0, .40, .54, .42, WEAVE, (.38, .25, .15), .06)
    for k in range(5):  # bark fibre curling out of it
        f = 1.25 * k + .4
        q = [(-1.22 + d * math.cos(f), y, .40 + d * math.sin(f)) for d, y in ((.05, .44), (.20, .56), (.31, .40))]
        tube(q, (.05, .045, .02), ((.44, .29, .17), (.56, .38, .22)), 4, GOODS, .1, .5)
    dyes = [UNDYED, UNDYED, PLUM, OCHRE, OCHRE, UNDYED, (.38, .38, .25), (.38, .38, .25), PLUM, UNDYED]
    mound(.28, 1.46, .74, lambda u, v: .50 * math.sin(math.pi * u) ** .7 * (1 - v ** 1.5) + (.05 if int(9 * u) % 2 else 0), lambda u, v: dyes[(int(9 * u + .5) + int(4 * v) // 2 * 3) % 10], nx=9, nz=4, rough=.05)
    for pts, r, c in (([(.42, .28, .22), (.74, .56, .24), (1.10, .48, .32), (1.34, .16, .44)], .11, UNDYED), ([(.62, .56, .16), (.82, .46, .46), (.74, .10, .78)], .10, OCHRE), ([(1.02, .52, .20), (1.16, .32, .52), (1.34, .06, .70)], .10, PLUM),
                      ([(.18, .05, .84), (.42, .07, .88), (.62, .04, .82)], .07, UNDYED)):
        rag(pts, r, c)
    lathe("tub", at(-.42, 0, .62), [(.25, 0, None), (.29, .16, tuple(q * .6 for q in OLDWOOD)), (.30, .30, None), (.255, .30, None), (.24, .22, (.44, .33, .10))], OLDWOOD, 9)
    weeds((-1.48, .24, .46, 8), (1.42, .44, .42, 8), (-.02, .84, .24, 6))


def fish():
    """The net man's wall."""
    hill = lambda u, v: .60 * math.exp(-((u - .45) / .33) ** 2) * (1 - v ** 1.6) + .05  # noqa: E731
    NETS = (.30, .235, .16)
    h = mound(-1.42, .30, .88, hill, lambda u, v: mix(SOOT, NETS, rng.uniform(.55, 1)), nx=8, nz=4, rough=.05)
    p, n = Part("mesh", CLOTH), 9  # the mesh, lying on the heap
    p.col, p.open = [], True
    for j in range(4):
        for i in range(8):
            a, b = (j * n + i, (j + 1) * n + i + 1) if (i + j) % 2 else (j * n + i + 1, (j + 1) * n + i)
            a, b = h.verts[a], h.verts[b]
            s = Vector((.021, .010, 0)) if (i + j) % 2 else Vector((.021, -.010, 0))
            lift = Vector((0, -.02, .035))
            p.faces.append((tuple(p.v(*q) for q in (a + lift - s, a + lift + s, b + lift + s, b + lift - s)), ((0, 0),) * 4))
            p.col += [(*tint((.58, .47, .30), .12), 0.0)] * 4
    q = [(-1.30, .30, .52), (-1.00, .43, .60), (-.66, .50, .58), (-.34, .34, .68), (.0, .16, .72), (.22, .07, .84)]
    tube(q, (.026,) * 6, (ROPE,), 4)
    for (x, y, z), w in zip(q, (.10, .115, .09, .11, .10, .085)):  # floats of pale wood
        tube([(x - .07, y + .03, z + .02), (x, y + .04, z + .02), (x + .07, y + .02, z + .02)], (w * .5, w * .85, w * .5), ((.70, .58, .40),), 5)
    for x, y0 in ((.38, 1.66), (.90, 2.02), (1.40, 1.44)):  # rack: uneven poles sloping from the lane up to the wall
        bar((x, -.05, .92), (x + .05, y0, .92 - .435 * (y0 + .05)), .040, 1, 0, 5)
    for t, x0 in ((.80, .26), (.50, .30)):
        z, y = .92 - .87 * t, 1.75 * t
        bar((x0, y + .13, z - .01), (1.54, y - .09, z + .07), .034, 1, 0, 5)
        for k in range(3):
            c = mix(rh.SILVER, (.62, .47, .32), rng.choice((.2, .4, .7)))
            if k == 2 and t < .7:
                continue
            u = .30 + .34 * k + (.05 if t > .7 else -.10)
            rh.fish(x0 + u, y + .13 - .18 * u, z + .07, rng.uniform(.52, .62), c)
    c = (.52, .40, .23)
    tilted(lambda: tube([(0, y, 0) for y in (.05, 0, .16, .32, .48, .64, .80)], (.17, .24, .225, .20, .16, .09, .10), (SOOT, tuple(q * .6 for q in c), c, tuple(q * .6 for q in c), c, tuple(q * .6 for q in c), c), 8, GOODS, .03, 1, 0, "tube", .2),
           1.16, .0, .42, 1.40, 2.75)  # fish trap on its side, its dark mouth to the lane
    rh.paddle((-1.02, 1.98, .08), (-1.20, .02, .42))
    rh.paddle((-.52, 1.86, .07), (-.86, .30, .30), (.46, .38, .27))
    for x, z in ((1.10, .84), (1.27, .88), (1.19, .72)):
        stone(x, .035, z, .08)
    weeds((-1.40, .20, .50, 8), (.32, .14, .52, 8), (1.46, .56, .30, 7))


def boards():
    """Saved from the house that came down: too good to burn."""
    for x, top, w, t in ((-.30, 1.92, .24, .10), (-.04, 1.62, .26, -.05), (.24, 2.05, .22, .06), (.62, 1.40, .25, .16)):
        plank((x, -.04, .38), (x + t, top, .06), w)
    for k in range(3):  # the door, bolt hole and battens
        x = -1.22 + .27 * k
        plank((x, .0, .56), (x + .10, 1.62 - .05 * k, .13), .262, .05, band=small.DOOR_BAND)
    for t in (.22, .78):
        plank((-1.36 + .10 * t, 1.58 * t, .605 - .43 * t), (-.54 + .10 * t, 1.56 * t, .605 - .43 * t), .13, .05, (0, 1, -.2))
    slab("hole", -.72, -.63, .84, .94, .345, .385, SOOT)
    w, out, steps, high = .24, [], 6, 1.72  # a log ladder: steps cut in one plank, its foot rotted off
    for k in range(steps):
        out += [(high * k / steps, .15), (high * (k + .78) / steps, .055)]
    out += [(high, .10), (high + .10, .02), (high, -.03), (0, -.03)]
    lean = Vector((.10, high, -.62)).normalized()
    front = Vector((0, .62, high)).normalized()
    rings = [[tuple(at(*(Vector((.92 + s, .0, .72)) + lean * a + front * b))) for a, b in out] for s in (-w / 2, w / 2)]
    Part("notched", TI).loft(rings, lambda k, i, j: (out[j % len(out)][0], band_v("board2", w * k)), lambda _e, i, _c: (out[i][0], band_v("board2", .06 + out[i][1])))
    for k, (x0, x1, z) in enumerate(((-.52, .70, .62), (-.62, .58, .80), (-.42, .80, .68), (-.58, .46, .74))):
        plank((x0, .04 + .062 * k, z), (x1, .045 + .062 * k + jit(.01), z + jit(.07)), .23, .055, (0, 0, 1))
    for x, z, r in ((-.34, .74, .15), (.22, .70, .17), (.02, .76, .11)):
        stone(x, .27 + r * .5, z, r)
    m = lathe("mortar", at(1.34, -.02, .42), [(.21, 0, None), (.20, .12, None), (.13, .30, None), (.23, .48, None), (.25, .70, None), (.19, .70, FRESHWOOD), (.08, .46, SOOT)], (.27, .235, .18), 9)
    m.mat = CLOTH
    for k, d in ((0, .10), (1, .30), (2, .08)):  # the split side
        for row in (4, 5):
            m.verts[row * 9 + k].z -= d
    tube([(1.12, .03, .86), (1.30, .035, .82), (1.52, .035, .84)], (.055, .032, .055), (OLDWOOD,), 6)  # its pestle
    rh.coil(0, 0, 0, .15)
    for v in parts[-1].verts:  # a coil of old rope on the stack
        v.x, v.y, v.z = v.y + .50, -.72 - v.z, .30 + v.x
    for x, z, f, long in ((-1.00, .84, .3, .34), (-.70, .92, 2.5, .24), (.98, .92, 2.9, .30)):  # offcuts
        plank((x, .025, z), (x + long * math.cos(f), .035, z - abs(long * math.sin(f))), .09, .05, (0, 0, 1))
    chips(9, -1.2, 1.1, .78, .97, .05, (OLDWOOD, FRESHWOOD))
    weeds((-1.42, .32, .50, 8), (.76, .24, .50, 8), (1.10, .64, .28, 6))


def garden():
    """Harvest dumped at the back door, tools and scarecrow with it."""
    MILLET = (.50, .42, .25)
    for x, h, z, r, t in ((-1.22, 1.04, .24, .14, -.10), (-.94, 1.20, .22, .16, .03), (-.66, 1.02, .28, .14, .14)):
        sheaf((x, -.02, z + .10), (x + t, h * .86, z - .04), r, MILLET, .5, sides=8, loose=0)
        ends = []
        for k in range(12):  # heavy heads nodding over
            f, q = TAU * k / 12, rng.uniform(.3, 1)
            a = (x + t + .10 * q * math.cos(f), h * .84 + .05 * (1 - q), max(.06, z - .02 + .08 * q * math.sin(f)))
            ends.append((a, (.27 * q * math.cos(f), h * (.24 - .30 * q), max(.04 - a[2], .20 * q * math.sin(f)))))
        spikes(ends, .085, ((.52, .37, .18), (.60, .45, .22), (.42, .29, .14)), .55)
    for x, y, z, s, f in ((-.20, 0, .30, 1.1, .4), (.16, 0, .26, 1.25, 1.9), (.0, 0, .64, 1.15, 2.7), (.42, 0, .54, 1.0, .9), (.02, .235, .42, 1.05, 3.6)):  # pale gourds
        c = tint(rng.choice((GOURD, (.70, .66, .44), (.52, .54, .30))), .1)
        tilted(lambda s=s, c=c: tube([(0, q * s, 0) for q in (0, .05, .15, .25, .31, .35)], [q * s for q in (.05, .125, .155, .105, .035, .022)], (c, c, c, c, c, (.35, .29, .16)), 6, CLOTH, .04), x, y, z, rng.uniform(1.0, 1.4), f)
    for x, z, w, fill in ((.74, .70, .34, (.62, .50, .26)), (.98, .40, .40, (.30, .21, .13))):  # seed baskets
        basket(x, 0, z, w, w * .55, WEAVE, fill, .04, 7)
    for x, z in ((-.70, .80),):  # a gourd cut for ladles
        lathe("bowl", at(x, 0, z), [(.04, 0, None), (.11, .06, None), (.12, .11, None), (.10, .11, None), (.04, .04, (.66, .58, .40))], GOURD, 8)
    for x, top, t in ((.52, 1.62, .12), (.66, 1.42, .16)):  # digging sticks
        handle((x, -.03, .34), (x + t, top, .07))
    handle((.44, .0, .22), (.32, 1.78, .07), .028)  # hoe
    slab("iron", .24, .37, 1.68, 1.73, .07, .34, (.25, .21, .17))
    # the scarecrow, stood in the corner till spring
    bar((1.24, -.03, .42), (1.34, 1.86, .08), .036, 1, 0, 5)
    bar((.90, 1.32, .20), (1.66, 1.22, .20), .028, 1, 0, 5)
    tube([(1.27, .50, .38), (1.29, .86, .32), (1.31, 1.18, .25), (1.32, 1.42, .20)], (.23, .17, .15, .06), ((.50, .42, .25), (.56, .47, .28), (.44, .37, .23)), 8, CLOTH, .14, .75, 0, "straw", .2)
    spikes([((1.27 + .19 * math.cos(f), .54, .37 + .12 * math.sin(f)), (.05 * math.cos(f), -.26, .06 * math.sin(f))) for f in [TAU * k / 9 for k in range(9)]], .08, ((.44, .37, .23), (.52, .44, .27)))
    for s in (-1, 1):
        tube([(1.30 + s * .08, 1.29, .21), (1.28 + s * .37, 1.27 - s * .05, .21)], (.085, .065), ((.40, .35, .24), (.56, .47, .28)), 5, CLOTH, .1, 1, .06)
    tube([(1.33, 1.46, .19), (1.335, 1.56, .19), (1.34, 1.70, .18), (1.35, 1.78, .17)], (.06, .125, .12, .04), ((.64, .57, .39),), 7, CLOTH, .03)
    eyes = Part("eyes", CLOTH)
    eyes.col, eyes.open = [(*SOOT, 0.0)] * 8, True
    for x in (1.29, 1.375):
        eyes.faces.append((tuple(eyes.v(*at(x + a, 1.60 + b, .325)) for a, b in ((-.022, 0), (0, -.03), (.022, 0), (0, .03))), ((0, 0),) * 4))
    tube([(1.33, 1.70, .19), (1.36, 1.86, .16)], (.19, .02), ((.46, .37, .20), (.58, .47, .26)), 7, CLOTH, .08)  # straw hat
    weeds((-1.44, .42, .40, 8), (.62, .22, .44, 8), (1.44, .66, .34, 7))


def clay():
    """What the kiln spoiled."""
    big = ware(-.52, -.04, .42, .80, 1.06, BUFF, 1, 11, CLOTH)
    for v in big.verts:  # it sagged on one side in the fire
        v.x += .10 * max(0, v.z - .3) ** 1.5
    crack = Part("crack", CLOTH)
    crack.col, crack.open = [], True
    pts = [(-.40, .96), (-.47, .80), (-.36, .62), (-.45, .44), (-.38, .26)]
    for i, (x, y) in enumerate(pts):
        depth = {.96: .30, .80: .335, .62: .425, .44: .425, .26: .385}[y]
        for s in (-1, 1):
            crack.v(*at(x + s * (.028 if 0 < i < 4 else .006), y, .42 + depth))
            crack.col.append((*SOOT, 0.0))
    crack.faces += [((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2), ((0, 0),) * 4) for i in range(4)]
    for x, y, z, w, h, c, b, lean, way in ((.20, 0, .30, .50, .58, GREYCLAY, 0, .25, .3), (.62, 0, .34, .44, .46, BUFF, 2, .55, .5), (.10, .0, .70, .38, .44, (.66, .40, .24), 1, 1.35, 1.2), (.36, .42, .32, .38, .42, (.58, .36, .22), 1, 1.2, .7),
                                           (.56, 0, .74, .32, .34, GREYCLAY, 2, .9, 2.0), (-1.02, 0, .30, .40, .46, (.50, .40, .30), 0, -.2, 0)):
        n = len(parts)
        tilted(lambda w=w, h=h, c=c, b=b: ware(0, 0, 0, w, h, c, b), x, y, z, lean, way)
        for p in parts[n:]:  # slumped: each one squashed its own way
            k, m = rng.uniform(.80, 1.0), at(x, 0, z)
            p.verts = [Vector((m.x + (v.x - m.x) * (2 - k), m.y + (v.y - m.y) * k, v.z)) for v in p.verts]
    mound(.84, 1.62, .72, lambda u, v: .40 * math.sin(math.pi * min(1, u + .08)) ** .6 * (1 - v ** 2), (.40, .35, .29), GOODS, 5, 3, .03)  # raw clay
    p = Part("mat", CLOTH)
    p.col, p.open = [], True
    for i in range(6):
        for j in range(5):
            u, v = i / 5, j / 4
            y = .44 * math.sin(math.pi * (.12 + .74 * u)) ** .6 * (1 - .92 * v ** 2.2) + .035
            p.v(*at(.86 + .66 * u + .05 * v, y + jit(.012), .03 + .66 * v + .05 * u))
            p.col.append((*tint((.54, .46, .27) if i % 2 else (.40, .34, .21), .08), 0.0))
    p.faces += [((i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5), ((0, 0),) * 4) for i in range(5) for j in range(4)]
    for x, z, r in ((1.02, .82, .10), (1.26, .84, .085), (-.12, .82, .07)):
        lump("clay", at(x, r * .45, z), (r, r * .9, r * .65), (.42, .37, .31))
    stone(1.20, .44, .24, .11)
    chips(12, -1.15, .95, .72, .96, .075, (BUFF, (.66, .40, .24), GREYCLAY))
    weeds((-1.30, .26, .50, 8), (.84, .14, .50, 8), (-.86, .72, .28, 6))


def swept():
    """The opposite: a household that still sweeps."""
    plank((-.72, .085, .30), (.62, .085, .30), .42, .055, (0, 0, 1), small.DOOR_BAND)
    for x in (-.55, .45):
        slab("foot", x - .06, x + .06, -.03, .06, .14, .46, (.42, .30, .19))
    ware(-.36, .11, .29, .46, .60, (.56, .40, .28), 0, 8, CLOTH)
    lids(-.36, .705, .29, .19, (.56, .45, .29))
    lathe("dish", at(.10, .11, .38), [(.06, 0, None), (.035, .05, None), (.12, .10, None), (.10, .10, None), (.03, .085, WHITE)], BUFF, 8)
    q = [(.47, .11, .22), (.47, .60, .16), (.47, 1.10, .10)]
    tube(q[::2], (.10, .10), (REED,), 8, CLOTH, .02, 1, 0, "roll", .10)
    for y, z in ((.38, .19), (.86, .13)):
        tube([(.47, y, z), (.47, y + .05, z - .006)], (.115, .115), ((.36, .28, .17),), 6, CLOTH, .02)
    handle((.86, .34, .27), (.80, 1.72, .07), .028)
    tube([(.875, .0, .32), (.87, .20, .295), (.86, .40, .26)], (.15, .095, .035), ((.60, .48, .26), (.50, .39, .21), (.36, .28, .17)), 8, CLOTH, .08, .55, 0, "broom", .16)


def forge():
    """The smith's fire: a clay bowl on stones with a skin bellows, a stone to beat on, and three people's worth of old iron."""
    for k in range(9):
        f = TAU * k / 9
        stone(-.45 + .44 * math.cos(f), .13, .62 + .40 * math.sin(f), .17)
    lathe("hearth", at(-.45, .16, .62), [(.44, 0, None), (.47, .16, None), (.43, .30, None), (.31, .30, None), (.24, .18, SOOT), (.10, .16, (.95, .42, .12))], (.40, .29, .21), 11).mat = CLOTH
    tube([(-.02, .36, .62), (.34, .30, .60)], (.07, .05), ((.36, .26, .19),), 7, CLOTH, .03)
    tube([(.30, .30, .60), (.52, .32, .58), (.80, .34, .56), (.98, .32, .55)], (.05, .20, .19, .05), ((.38, .27, .17), (.30, .21, .13)), 9, CLOTH, .06, .6)
    lump("anvil", at(.52, .22, 1.28), (.26, .20, .24), (.36, .35, .34))
    slab("iron", .36, .72, .44, .49, 1.22, 1.33, IRON, CLOTH)
    handle((.62, .52, 1.30), (1.02, .60, 1.42), .020)
    slab("head", .55, .68, .50, .59, 1.24, 1.36, IRON, CLOTH)
    tub(at(1.30, 0, .42), .44, .42, WATER)
    for x, lean in ((-1.10, .10), (-1.24, .02), (-1.36, -.06)):  # blades waiting for handles
        slab("blade", x - .05, x + .05, .02, .62, .12 + abs(lean), .15 + abs(lean), IRON, CLOTH)
    jar(at(-1.28, 0, .66), .34, .40, DARKCLAY)
    chips(14, -.95, .9, .95, 1.5, .06, (SOOT, IRON, (.30, .22, .18)))


PIECES = {"mess_" + f.__name__: kept(f) for f in (thatch, firewood, ash, kitchen, loom, fish, boards, garden, clay, swept, forge)}


if __name__ == "__main__":
    run(PIECES, 4600)
