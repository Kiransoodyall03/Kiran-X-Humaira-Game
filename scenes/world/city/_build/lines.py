"""Seven ropes from roof to roof with what each part of the Common ring hangs up (COMMON_RING_DRESSING.md, Study 1 A3 and Study 4 D).
Looks only. Godot axes; the origin is the middle of the rope at the height of its ends, which lie at x = -4 and 4 (line_street: -6 and 6).
All CLOTH, so nothing goes at 40 m; how far a point swings follows from how far it hangs below the rope, so things stay joined.
    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/lines.py [piece ...] [out=<folder>]"""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: E402,F403
from river_wells import blade, leaves  # noqa: E402

HALF, SAG, LOW, CLEAR = 4.0, .35, -.95, 2.8  # CLEAR: beyond it lies thatch
UNDYED, OAT, GREYBROWN, UMBER = (.66, .60, .47), (.58, .48, .30), (.40, .34, .27), (.27, .21, .16)
WOOD, HEMP, REED, STRAW = (.50, .38, .23), (.66, .57, .37), (.62, .56, .36), (.60, .52, .32)
FRUIT, MILLET, GOURD = (.60, .40, .15), (.64, .50, .22), (.60, .58, .30)
OCHRE, WALNUT, DULLGREEN = (.66, .53, .27), (.33, .25, .17), (.37, .39, .25)
LEAF = ((.27, .33, .13), (.36, .39, .16), (.45, .42, .19))


def rope_y(x):
    return -SAG * (1 - (x / HALF) ** 2)


def skin(rows, cols):
    """An open cloth through rows of Godot points; cols = the same table of colours."""
    p = Part("cloth", CLOTH)
    p.open, p.col, n = True, [], len(rows[0])
    for r, cs in zip(rows, cols):
        for q, c in zip(r, cs):
            p.v(*at(*q))
            p.col.append((*c, 0.0))
    p.faces = [((a * n + i, a * n + i + 1, (a + 1) * n + i + 1, (a + 1) * n + i), ((0, 0),) * 4) for a in range(len(rows) - 1) for i in range(n - 1)]


def body(pts, radii, cols, sides=5, flat=1.0, turn=0.0, name="tube", streak=.12, rough=.06):
    """A closed body through Godot points, a radius and colour a ring; `turn` = how far each ring is twisted on from the last."""
    pts = [at(*q) for q in pts]
    p, rings = Part(name, CLOTH), []
    p.col = []
    a, b = small.frame(pts[-1] - pts[0])
    for i, (q, r) in enumerate(zip(pts, radii)):
        ring, c = [], cols[min(i, len(cols) - 1)]
        for k in range(sides):
            f, w = TAU * k / sides, r * (1 + jit(rough))
            u, v = math.cos(f) * w, math.sin(f) * w * flat
            f = turn * i
            ring.append(p.v(*(q + a * (u * math.cos(f) - v * math.sin(f)) + b * (u * math.sin(f) + v * math.cos(f)))))
            p.col.append((*tint(tuple(x * (1 + streak * (-1) ** k) for x in c), .06), 0.0))
        rings.append(ring)
    for u, v in zip(rings, rings[1:]):
        for k in range(sides):
            p.faces.append(((u[k], u[(k + 1) % sides], v[(k + 1) % sides], v[k]), ((0, 0),) * 4))
    p.faces += [(tuple(reversed(rings[0])), ((0, 0),) * sides), (tuple(rings[-1]), ((0, 0),) * sides)]


def rope(r=.024, col=ROPE):
    n = 12
    xs = [-HALF + 2 * HALF * k / n for k in range(n + 1)]
    body([(x, rope_y(x), 0) for x in xs], [r] * (n + 1), [tint(col, .12) for _ in xs], 3, name="line")


def fold(n, deep):
    """Pleats: every other column forward, unevenly."""
    s = rng.choice((-1, 1))
    return [s * (-1) ** i * deep * rng.uniform(.5, 1.3) for i in range(n + 1)]


def drape(x, w, front, back, nx, ny, col, deep=.03, gap=.035, ragged=.03, flare=.06, slant=0.0, splay=0.0):
    """Cloth laid over the rope: `front` and `back` long. col(i, s) with s from -back to front. `splay` parts the two
    tails like a V upside down. Returns its rows, for patches."""
    pl, end = fold(nx, deep), [jit(ragged) for _ in range(nx + 1)]
    m = max(1, round(ny * back / (front + back)))
    ss = [-back * (1 - k / m) for k in range(m)] + [0] + [front * k / (ny - m) for k in range(1, ny - m + 1)]
    rows = []
    for j, s in enumerate(ss):
        t, row = abs(s) / max(front, back), []
        for i in range(nx + 1):
            e = i / nx - .5
            q = x + e * w * (1 + flare * t) + splay * s
            hem = (end[i] + slant * e) * (j in (0, len(ss) - 1))
            row.append((q, rope_y(q) + .034 - abs(s) - hem, (gap * (1 + t) if s > 0 else -gap * (1 + t) if s < 0 else 0) + pl[i] * t ** .6 + .05 * t * t))
        rows.append(row)
    # the bottom of a pleat lies in shade
    skin(rows, [[tuple(c * (1 + 1.1 * pl[i] * (1 if s >= 0 else -1)) for c in col(i, s)) for i in range(nx + 1)] for s in ss])
    return rows


def patch(rows, j0, j1, i0, i1, col):
    for off in (.012, -.012):  # both faces show
        skin([[(x, y, z + off) for x, y, z in r[i0:i1 + 1]] for r in rows[j0:j1 + 1]], [[tint(col, .05)] * (i1 - i0 + 1)] * (j1 - j0 + 1))


def peg(x, y=0.0):
    y += rope_y(x)
    body([(x + jit(.012), y + .075, .005), (x, y - .07, .02)], (.026, .020), (WOOD,), 3)


# --- the pieces

def tunic(x, k, wide, long, col, trim, back=True):
    """Pegged by both sleeves, the cuffs flopping over: arms up, like someone small and pleased. k = size."""
    b, dip = wide / 2, .05 * k
    nx, vs = 6, (0, .16, .42, .70, .90, 1)
    pl, sway = fold(nx, .032 * k), jit(.05)
    line_y = lambda q: rope_y(x) + (rope_y(q) - rope_y(x))  # noqa: E731

    def panel(z0, short, c, neck):
        rows, cols = [], []
        for v in vs:
            row, cs = [], []
            for i in range(nx + 1):
                e = i / nx * 2 - 1
                q = x + e * b * (1 + .24 * v * v) + sway * v
                top = -dip * (1.1 - .3 * e * e) - (neck * k * max(0, 1 - 1.5 * abs(e)))
                y = line_y(q) + top + (-long * short + (0 if v < 1 else jit(.012)) - top) * v
                row.append((q, y, z0 * (1 - .7 * e * e) * (.6 + .4 * v) + pl[i] * v ** .7 + .06 * v * v))
                edge = v == 1 or (v == 0 and abs(e) < .7)
                cs.append(tuple(t * (1 + 3 * pl[i] / k * v) * (.8 if i == 4 and v > 0 else 1) for t in (trim if edge else c)))
            rows.append(row)
            cols.append(cs)
        skin(rows, cols)
        return rows
    front = panel(.055 * k, 1, col, .15)
    if back:
        panel(-.05 * k, .95, tuple(q * .88 for q in col), .0)
    for s in (-1, 1):
        tops = [(b - .03 * k, -dip * .8), (b + .20 * k, .015), (b + .33 * k, -.05 * k), (b + .39 * k, -.24 * k), (b + .40 * k, -.32 * k)]
        lows = [(b - .02 * k, -.29 * k), (b + .14 * k, -.25 * k), (b + .18 * k, -.28 * k), (b + .19 * k, -.35 * k), (b + .19 * k, -.42 * k)]
        rows = []
        for t in (0, .5, 1):
            row = []
            for i, (p, q) in enumerate(zip(tops, lows)):
                g = x + s * (p[0] + (q[0] - p[0]) * t)
                row.append((g, line_y(g) + p[1] + (q[1] - p[1]) * t, (.05 if t == .5 else 0) * k + .03 * k * (-1) ** i * (t > 0)))
            rows.append(row)
        skin(rows, [[trim if i == 4 else tuple(q * (1, 1.04, .8)[j] for q in col) for i in range(5)] for j in range(3)])
        peg(x + s * (b + .20 * k))
    # two bows close it down the side, as on the clay figures
    for j in (1, 2):
        q = Vector(front[j][4]) + Vector((0, 0, .02))
        skin([[q + Vector((dx * k, dy * k, dz)) for dy in (.012 + h, -.012 - h - low)] for dx, h, low, dz in ((-.065, .012, .035, .01), (0, 0, 0, .015), (.055, .008, .065, .01))], [[trim] * 2] * 3)


def trousers(x, col, cord):
    """Two wide legs, each still bound under the knee with its cord."""
    w = .20
    cloth = [col, tuple(q * .85 for q in col)] * 3
    for z in (.075, -.055):  # the waist
        skin([[(x + e * .058, rope_y(x + e * .058) + y, z * (.3 + .8 * v) + .012 * (-1) ** e) for e in range(-3, 4)] for v, y in ((0, .02), (.4, -.05), (1, -.25))], [[cord] * 7, cloth + [col], cloth + [col]])
    for s in (-1, 1):
        c, r0 = x + s * w * .52, rng.uniform(0, 1)
        ys, rs = (-.06, -.17, -.32, -.37, -.43, -.58), (.095, .125, .130, .075, .12, .15)
        rows, cols = [], []
        for j, (y, r) in enumerate(zip(ys, rs)):
            q = c + s * .07 * j / 5
            rows.append([(q + math.cos(TAU * k / 6 + r0) * r * (1 + .12 * (-1) ** k), rope_y(x) + y * (1 + .05 * s) + (rope_y(q) - rope_y(x)) * (j == 0), math.sin(TAU * k / 6 + r0) * r * (.5 if j == 0 else .62) + .02 + .05 * (j / 5) ** 2) for k in list(range(6)) + [0]])
            cols.append([cord if j == 3 else tuple(q2 * (1 + .13 * (-1) ** k) for q2 in col) for k in list(range(6)) + [0]])
        skin(rows, cols)
        p, q = leaves(), at(c + s * .10, rope_y(x) - .40, .07)
        for d in (-.05, .05):
            blade(p, q, q + at(d, -.19, .03), .04, cord, 0, 0)
        peg(x + s * .155)


def line_wash():
    rope()
    tunic(-2.08, 1.0, .56, .66, UNDYED, GREYBROWN)
    tunic(-.93, .60, .38, .40, OAT, UMBER, False)
    cols = [tint(GREYBROWN, .1) for _ in range(9)]
    r = drape(.18, .86, .56, .40, 6, 7, lambda i, s: OAT if abs(s) > .39 or -.1 < s < .05 else cols[i], .034)
    patch(r, 4, 5, 1, 3, UNDYED)
    patch(r, 5, 6, 4, 5, UMBER)
    patch(r, 0, 1, 2, 4, OAT)
    trousers(1.04, (.50, .44, .34), UMBER)
    tunic(2.10, .94, .54, .62, (.56, .47, .33), UNDYED)


def dye(a, b, length):
    """Dyed by dipping: the strip's end took the most."""
    return lambda i, s: mix(a, b, (abs(s) / length) ** 1.5)


def line_yellow():
    rope()
    ochre, deep, gold, pale = (.62, .49, .20), (.56, .43, .17), (.72, .59, .22), (.78, .70, .40)
    for x, w, f, b, c0, c1, v in ((-2.28, .33, .66, .46, gold, ochre, .30), (-1.48, .27, .50, .60, pale, gold, -.28), (.90, .34, .56, .34, ochre, deep, -.24), (2.20, .31, .70, .56, pale, gold, .34)):
        drape(x, w, f, b, 4, 8, dye(c0, c1, max(f, b)), .022, .04, .02, .12, .10, v)
    # the fifth: wound once round the rope, both ends turning as they fall
    x, w, rows, cols, n = -.62, .28, [], [], 18
    for k in range(n + 1):
        t = k / n
        if t < .4:
            y, z, turn = -.55 * (1 - t / .4), .055, 2.5 * (1 - t / .4)
        elif t > .7:
            y, z, turn = -.40 * (t - .7) / .3, -.055, 2.2 * (t - .7) / .3
        else:
            g = TAU * 1.5 * (t - .4) / .3
            y, z, turn = .055 * math.sin(g), .055 * math.cos(g), 0
        cx = x + .55 * min(1, max(0, (t - .36) / .38))
        row = []
        for e in (-.5, 0, .5):
            q = cx + e * w * math.cos(turn) - .06 * (e == 0) * math.sin(turn)
            row.append((q, rope_y(cx) + y + (rope_y(q) - rope_y(cx)) * (.4 <= t <= .7) + .03 * e * (k in (0, n)), z + e * w * math.sin(turn) + .06 * (e == 0) * math.cos(turn)))
        rows.append(row)
        cols.append([tuple(q * (.86 if e == 1 else 1) for q in mix(gold, ochre, abs(y) / .55)) for e in range(3)])
    skin(rows, cols)


def spindle(top, low, r, col, sides=3):
    """An ear of millet, a net's weight: a point, a belly, a point."""
    a, b = at(*top), at(*low)
    p = Part("ear", CLOTH)
    s, t = small.frame(b - a)
    m, g = a.lerp(b, .55), rng.uniform(0, 1)
    ids = [p.v(*a)] + [p.v(*(m + (s * math.cos(TAU * k / sides + g) + t * math.sin(TAU * k / sides + g)) * r)) for k in range(sides)] + [p.v(*b)]
    p.col = [(*(q * f for q in tint(col, .1)), 0.0) for f in [.6] + [1.0] * sides + [1.1]]
    for k in range(sides):
        i, j = 1 + k, 1 + (k + 1) % sides
        p.faces += [((ids[0], i, j), ((0, 0),) * 3), ((ids[-1], j, i), ((0, 0),) * 3)]


def millet(x, drop, r=.085, ears=9):
    y, lean = rope_y(x), jit(.05)
    dull = tuple(q * .72 for q in STRAW)
    body([(x - lean, y + .11, .02), (x, y - .03, .03), (x + lean, y - drop * .62, .03)], (r * .8, r * .55, r * 1.05), (dull, UMBER, STRAW), 5, streak=.2)
    for k in range(ears):
        f = TAU * k * .382 + jit(.3)
        c, s, d, w = math.cos(f), math.sin(f), drop * (.68 + .32 * k / (ears - 1)), 1.75 - .9 * k / (ears - 1)
        spindle((x + lean + c * r * .5, y - d + drop * .40, .03 + s * r * .5), (x + lean + c * r * w, y - d, .03 + s * r * w), .040, tint(MILLET, .16))


def herbs(x, drop, n, cols, wide=.10, root=None):
    y = rope_y(x)
    body([(x, y + .08, .01), (x, y - .10, .02)], (.045, .035), (root or (.42, .38, .20), UMBER), 4)
    p = leaves()
    for k in range(n):
        f, d = TAU * k / n + jit(.3), drop * rng.uniform(.7, 1)
        r = drop * rng.uniform(.18, .38)
        blade(p, at(x, y - .06, .02), at(x + r * math.cos(f), y - d, .02 + r * math.sin(f)), wide, rng.choice(cols), 0, .05)


def gourd(x, drop, k=1.0):
    y = rope_y(x) - drop
    c, z = tint(GOURD, .14), .02
    body([(x, y + drop + .02, z), (x, y + .27 * k, z)], (.012, .014), (ROPE,), 3)
    body([(x + dx * k, y + h * k, z) for dx, h in ((0, .29), (.01, .225), (0, .16), (.005, .08), (0, 0))], [r * k for r in (.018, .058, .040, .098, .045)], (UMBER, c, c, c, tuple(q * .8 for q in c)), 6, streak=0)


def fruits(x, count, step=.135, r=.060):
    y = rope_y(x)
    body([(x, y + .02, .02), (x, y - .06 - step * count, .02)], (.010, .010), (ROPE,), 3)
    for k in range(count):
        c, q = mix(FRUIT, (.46, .29, .11), rng.random()), x + .020 * (-1) ** k
        t = y - .05 - step * k
        g = r * rng.uniform(.9, 1.12)
        body([(q, t, .02), (q, t - step * .48, .02), (q, t - step * .96, .02)], (.030, g, .026), (UMBER, c, c), 4, streak=0)


def line_harvest():
    rope()
    millet(-2.42, .62)
    millet(-2.08, .50, .075, 8)
    gourd(-1.62, .52, 1.1)
    gourd(-1.38, .38, .85)
    herbs(-.86, .50, 9, LEAF)
    for x, n in ((-.36, 3), (-.16, 4), (.05, 3)):
        fruits(x, n)
    herbs(.78, .56, 7, LEAF[:2], .13, (.74, .70, .58))  # radish tops
    herbs(1.02, .46, 6, LEAF[1:], .12, (.74, .70, .58))
    gourd(1.56, .60, 1.2)
    millet(2.06, .58, .09)
    for x, n in ((2.46, 4), (2.64, 2)):
        fruits(x, n)


def hank(x, drop, r=.075, col=HEMP):
    """Combed hemp doubled over the rope, tied once below it, its end loose."""
    y, g = rope_y(x), jit(.03)
    dull = tuple(q * .7 for q in col)
    body([(x, y + .045, 0), (x, y - .10, .01), (x, y - .15, .01), (x + g, y - drop * .7, .02), (x + 2 * g, y - drop, .03)], (r * .75, r * .75, r * .5, r * 1.15, r * .7), (col, col, UMBER, col, dull), 5, .7, .25, streak=.2)


def net(x0, x1, deep, n=10):
    """Slung in two loops with clay weights along its foot. The cords are as thick as a finger, or the paint filter eats them."""
    p = Part("net", CLOTH)
    p.open, p.col = True, []
    rows = 5

    def spot(i, j):
        t, v = i / n, j / rows
        x = x0 + (x1 - x0) * (t + .04 * math.sin(TAU * t) * v)
        loop = abs(math.sin(TAU * t)) ** .7 * (1 if t < .5 else .72)
        return Vector((x, rope_y(x) - .10 * loop * (1 - v) - v * (.16 + (deep - .16) * loop), .05 * math.sin(4 * TAU * t) * v + .03))
    for i in range(n + 1):
        for j in range(rows):
            for d in (-1, 1):
                if (i + j) % 2 == 0 and 0 <= i + d <= n:
                    a, b = spot(i, j), spot(i + d, j + 1)
                    e = b - a
                    s = Vector((-e.y, e.x, 0)).normalized() * .013
                    ids = [p.v(*at(*q)) for q in (a - s, a + s, b + s, b - s)]
                    p.col += [(*tint((.36, .29, .19), .12), 0.0)] * 4
                    p.faces.append((tuple(ids), ((0, 0),) * 4))
    for i in range(n + 1):
        if (i + rows) % 2 == 0:
            q = spot(i, rows)
            spindle(q + Vector((0, .02, 0)), q - Vector((0, .075, 0)), .034, (.40, .35, .28), 4)


def mat(x, w, front, back, col, slant=0.0):
    band = tuple(q * .62 for q in col)
    drape(x, w, front, back, 6, 9, lambda i, s: GREYBROWN if i in (0, 6) else band if round(abs(s) / .13) % 2 else col, .012, .045, .035, .0, slant)


def line_mats():
    rope()
    mat(-2.12, 1.05, .62, .45, REED, .05)
    hank(-1.34, .50)
    hank(-1.14, .56, .08, (.70, .62, .43))
    net(-.72, .82, .50)
    hank(1.24, .60, .085)
    mat(1.86, .62, .50, .58, (.58, .46, .27), -.08)
    hank(2.42, .62, .08, (.70, .62, .43))
    hank(2.63, .46, .07)


def tassel(x, drop, r=.085, n=4):
    y = rope_y(x) - .04
    p = leaves()
    body([(x, y, 0), (x, y - .11, 0), (x, y - drop * .74, .01)], (r * .75, r * .55, r * 1.1), (STRAW, UMBER, STRAW), 5, streak=.2)
    for k in range(n):
        f = TAU * k / n + jit(.3)
        blade(p, at(x + r * .7 * math.cos(f), y - drop * .55, r * .7 * math.sin(f)), at(x + r * 1.6 * math.cos(f), y - drop * rng.uniform(.9, 1.05), r * 1.6 * math.sin(f)), .12 * (r / .085), STRAW, 0, 0)


def straw_rope(n, thin, belly):
    """Twisted straw, thickest in the middle."""
    dark = tuple(q * .5 for q in STRAW)
    xs = [-HALF + 2 * HALF * k / n for k in range(n + 1)]
    fat = [thin + belly * (1 - (x / HALF) ** 2) for x in xs]
    body([(x, rope_y(x), 0) for x in xs], [r * (1.12, .74)[k % 2] for k, r in enumerate(fat)], [STRAW, dark] * n, 4, name="line", streak=0, rough=.05)
    for k, v in enumerate(parts[-1].verts):  # leaning rings: light lays and dark grooves cross it aslant, as in twisted straw
        v.x += 1.5 * (v.z - rope_y(xs[k // 4])) * (0 < k // 4 < n)


def pennant_straw():
    straw_rope(30, .030, .052)
    for x, d in ((-2.42, .60), (-1.30, .50), (-.10, .46), (1.15, .52), (2.46, .62)):
        tassel(x, d)
    for x, f, b in ((-1.88, .58, .30), (-.72, .36, .50), (.52, .50, .26), (1.84, .42, .58)):
        drape(x, .22, f, b, 2, 4, lambda i, s: mix((.70, .65, .52), GREYBROWN, abs(s) * .5), .03, .09, .02, .2, .08, .15 * rng.choice((-1, 1)))


def robe(x, col, trim):
    """Dried on a pole through its sleeves: a wide T, square sleeves hanging like bags. The pole is slung from the rope by two cords."""
    y0, b, reach = rope_y(x) - .08, .27, .74
    tilt = (rope_y(x + .5) - rope_y(x - .5)) * .8  # nearly along the rope
    ly = lambda q: y0 + tilt * (q - x)  # noqa: E731
    ends = [(x + e, ly(x + e), 0) for e in (-reach - .10, 0, reach + .10)]
    body(ends, (.026, .030, .022), (WOOD,), 4, name="pole")
    for s in (-1, 1):
        q = x + s * (reach + .03)
        body([(q - s * .05, rope_y(q) + .03, 0), (q, ly(q) - .035, 0)], (.018, .020), (ROPE,), 3)
        rows, cols = [], []
        for y, z in ((-.40, -.02), (-.20, -.085), (.035, 0), (-.20, .095), (-.42, .02)):
            row, cs = [], []
            for i, e in enumerate((b - .03, .43, .59, reach)):
                g = x + s * e
                row.append((g, ly(g) + y * (1 + .10 * (i - 1.5) * (y < 0)) + .03 * (i == 1) * (y < -.3), z * (1 + .15 * i) + .02 * (-1) ** i * (y < 0)))
                cs.append(trim if i == 3 else tuple(q2 * (.80 if i == 0 else 1.06 if i == 2 else .94) for q2 in col))
            rows.append(row)
            cols.append(cs)
        skin(rows, cols)
    pl, sway = fold(6, .030), .03
    rows, cols = [], []
    for y in (-.54, -.46, -.25, .037, -.25, -.48, -.57):
        front, t = len(rows) > 3, abs(y) / .6
        row, cs = [], []
        for i in range(7):
            e = i / 3 - 1
            g = x + e * b * (1 + .20 * t) + sway * t
            row.append((g, ly(g) + y + jit(.012) * (t > .9), ((1 if front else -1) * (.045 + .07 * t) if y < 0 else 0) + pl[i] * t))
            cs.append(trim if len(rows) in (0, 6) else tuple(q * (1 + (4 if front else -4) * pl[i]) * (1 if front else .8) for q in col))
        rows.append(row)
        cols.append(cs)
    skin(rows, cols)
    # the collar: one side laid over the other, down to the hip
    for pts in (((.13, .045, .05), (.075, -.08, .085), (.03, -.17, .115)), ((-.13, .045, .05), (.02, -.19, .13), (.17, -.45, .165))):
        skin([[(x + dx + d, ly(x + dx) + dy, z + .015) for d in (-.05, .05)] for dx, dy, z in pts], [[trim] * 2] * 3)


def little(x, w, drop, col, turn=0.0):
    """A child's cloth held at its two corners, sagging between them; the pegs are shared, so they are set apart."""
    k = fold(4, .022)
    rows = [[(x + (i / 4 - .5) * w * (1 - .12 * v) + turn * v, rope_y(x + (i / 4 - .5) * w) - .015 - .055 * (1 - (i / 2 - 1) ** 2) * (1 - .5 * v) - drop * v + jit(.012) * v, .02 + .05 * v * v + k[i] * (.3 + v)) for i in range(5)] for v in (0, .45, 1)]
    skin(rows, [[tuple(q * (1 + 5 * k[i]) for q in col) for i in range(5)]] * 3)


def skirt(x, col, hem, tie):
    """A wrapped skirt opened out: narrow band, wide foot, its hem dipped in another dye, the ties hanging."""
    n, pl = 8, fold(8, .036)
    rows, cols = [], []
    for v, c in ((0, tie), (.10, tie), (.12, col), (.45, col), (.74, col), (.76, hem), (1, hem)):
        rows.append([(x + (i / n - .5) * (.56 + .28 * v) + .03 * v, rope_y(x + (i / n - .5) * .56) + .01 - .025 * (1 - (i / 4 - 1) ** 2) * (1 - v) - .625 * v + jit(.014) * (v == 1), .02 + pl[i] * (.25 + v) + .06 * v * v) for i in range(n + 1)])
        cols.append([tuple(q * (1 + 3.5 * pl[i]) for q in c) for i in range(n + 1)])
    skin(rows, cols)
    for s in (-1, 1):
        q = x + s * .27
        skin([[(q + s * dx + d, rope_y(q) + y, .055) for d in (-.022, .022)] for dx, y in ((0, -.02), (.05, -.17), (.03, -.37 - .05 * s))], [[tie] * 2] * 3)
        peg(q)


def sack(x, col):
    """Hung by the corners of its foot, the open mouth down: two ears, a belly, its draw cord dangling."""
    n, rows, cols = 8, [], []
    for y, w, z in ((0, .19, .012), (-.15, .165, .07), (-.36, .20, .115), (-.47, .135, .075), (-.56, .185, .11)):
        row = []
        for k in range(n + 1):
            f = TAU * (k % n) / n
            g = x + w * math.cos(f) + .02 * y
            row.append((g, rope_y(g) + y - (.075 * (1 - math.cos(f) ** 2) if y == 0 else 0) + .02 * math.sin(2 * f) * (y < -.5), .02 + z * math.sin(f)))
        rows.append(row)
        cols.append([UMBER if y == -.47 else tuple(q * (1 + .10 * (-1) ** k) for q in col) for k in range(n + 1)])
    skin(rows, cols)
    for s in (-1, 1):
        peg(x + s * .17)
    q = (x + .06, rope_y(x) - .45, .11)
    body([q, (q[0] + .03, q[1] - .13, .13)], (.014, .024), (ROPE,), 3)


def line_wash_b():
    rope()
    robe(-1.86, DULLGREEN, UNDYED)
    drape(-.70, .25, .57, .36, 3, 7, lambda i, s: mix(UNDYED, OAT, .25 * i), .03, .04, .02, .1, .05, .20)
    sack(.86, tuple(q * .84 for q in HEMP))
    skirt(1.47, WALNUT, OCHRE, OAT)
    for k, (d, c) in enumerate(((.27, UNDYED), (.33, OCHRE), (.25, OAT), (.31, UNDYED))):
        little(2.00 + .215 * k, .205, d, tint(c, .05), jit(.02))
    for k in range(5):
        peg(1.893 + .215 * k)


def streamers(x, falls, wide=.22, step=.25):
    """Long cloths tied through the straw rope side by side, each of its own length and colour."""
    for k, (d, c) in enumerate(falls):
        lean = jit(.05)
        drape(x + step * k, wide * rng.uniform(.9, 1.1), d, .20, 2, 5, lambda i, s, c=c, d=d: tuple(q * (1 if s > 0 else .8) for q in mix(c, tuple(q * .82 for q in c), abs(s) / d)), .035, .085, .015, .15, .10 * rng.choice((-1, 1)), lean)


def parcel(x, drop, k):
    """Something wrapped in a leaf and tied at the neck."""
    y = rope_y(x)
    body([(x, y - .02, .02), (x, y - drop + .25 * k, .02)], (.014, .014), (ROPE,), 3)
    body([(x, y - drop + d * k, .02) for d in (.28, .21, .11, 0)], [q * k for q in (.065, .030, .095, .055)], (REED, UMBER, LEAF[2], LEAF[1]), 5)


def line_street():
    straw_rope(38, .045, .055)
    u, o, d = UNDYED, OCHRE, (.50, .41, .19)
    streamers(-4.40, ((.60, o), (.76, u), (.66, o), (.44, d), (.65, u), (.52, o)))
    tassel(-2.55, .54, .15, 7)
    streamers(-1.80, ((.36, u), (.49, o), (.40, d), (.47, u)))
    gourd(-.55, .46, 1.35)
    gourd(-.26, .36, 1.0)
    tassel(.72, .43, .13, 7)
    parcel(1.22, .48, 1.4)
    parcel(1.47, .36, 1.2)
    streamers(2.30, ((.42, o), (.54, u), (.49, d), (.38, o), (.60, o), (.65, u)))
    tassel(4.20, .71, .17, 7)


def checked(name, build, most, loose, frame=(HALF, SAG, LOW, CLEAR)):
    """Sets the swing (`loose` = less for stiff goods, which would bend like cloth), and stops when something hangs into the street's free height, over the thatch or above its count."""
    def go():
        global HALF, SAG, LOW, CLEAR
        HALF, SAG, LOW, CLEAR = frame
        build()
        bad = set()
        for p in parts:
            hangs = p.name != "line"
            for k, v in enumerate(p.verts):
                if v.z < LOW or hangs and abs(v.x) > CLEAR:
                    bad.add("%s at x %.2f, y %.2f" % (p.name, v.x, v.z))
                p.col[k] = (*p.col[k][:3], min(1.0, max(0.0, rope_y(v.x) - v.z - .02) / .62) ** 1.2 * loose if hangs else 0.0)
        tris = sum(len(ids) - 2 for p in parts for ids, _ in p.faces)
        if tris > most:
            bad.add("%d triangles, %d allowed" % (tris, most))
        if bad:
            sys.exit("%s: %s" % (name, sorted(bad)))
    return go


PIECES = {f.__name__: checked(f.__name__, f, *rest) for f, *rest in (
    (line_wash, 900, 1), (line_yellow, 500, 1), (line_harvest, 1000, .5), (line_mats, 700, .7), (pennant_straw, 500, .75),
    (line_wash_b, 900, 1), (line_street, 1300, .85, (6.0, .60, -1.1, 4.6)))}


if __name__ == "__main__":
    run(PIECES, 5100)
