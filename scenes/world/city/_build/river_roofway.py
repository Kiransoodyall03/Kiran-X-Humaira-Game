"""The river and the way over the roofs: vine bridge, roof planks, ramps, water gate, river fence, landing.

    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/river_roofway.py [piece ...]

Sizes: docs/design/city/COMMON_RING_DRESSING.md (Study 3) and COMMON_BUILDINGS_PARTS.md. Collision stays in the scenes.
Living things use the cloth slot: its alpha is how far they swing, and it is not darkened near the model's y 0 as timber is.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: E402,F403

NEW, GREY = (0.62, 0.53, 0.35), (0.43, 0.39, 0.33)
LEAF = [(0.37, 0.43, 0.19), (0.29, 0.36, 0.16), (0.25, 0.33, 0.14), (0.18, 0.26, 0.11)]
AUTUMN = (0.66, 0.49, 0.17)
MOSS, SLIME = (0.30, 0.35, 0.13), (0.16, 0.24, 0.09)


def stem(pts, r, col, swing=lambda t: 0.0, sides=5, taper=0.0):
    """A living vine or shoot through `pts`; swing(t) for t 0..1 along it."""
    pts = [Vector(q) for q in pts]
    p, rings, n = Part("vine", CLOTH), [], len(pts) - 1
    p.col = []
    for k, q in enumerate(pts):
        s, t = small.frame(pts[min(k + 1, n)] - pts[max(k - 1, 0)])
        rr = r * (1 - taper * k / n)
        rings.append([p.v(*(q + (s * math.cos(TAU * i / sides) + t * math.sin(TAU * i / sides)) * rr)) for i in range(sides)])
        p.col += [(*tint(col, .10), swing(k / n))] * sides
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            p.faces.append(((a[i], a[j], b[j], b[i]), ((0, 0),) * 4))
    p.faces.append((tuple(reversed(rings[0])), ((0, 0),) * sides))
    p.faces.append((tuple(rings[-1]), ((0, 0),) * sides))


def skin(name="leaves"):
    p = Part(name, CLOTH)
    p.col, p.open = [], True
    return p


def leaf(p, root, d, size, col=None, swing=.15, wide=.27):
    """One pointed leaf, folded along its rib: 2 triangles."""
    root, d = Vector(root), Vector(d).normalized()
    s, up = small.frame(d)
    turn = jit(.9)
    s = s * math.cos(turn) + up * math.sin(turn)
    fold = d.cross(s) * size * .10
    c = tint(col or (AUTUMN if rng.random() < .09 else rng.choice(LEAF)), .14)
    a, b = p.v(*root), p.v(*(root + d * size))
    l, r = (p.v(*(root + d * size * .42 + s * size * wide * k + fold)) for k in (-1, 1))
    p.col += [(*(q * .72 for q in c), swing * .8), (*(min(1, q * 1.12) for q in c), swing), (*c, swing), (*c, swing)]
    p.faces += [((a, l, b), ((0, 0),) * 3), ((a, b, r), ((0, 0),) * 3)]


def spray(p, c, count, spread, size, down=.6, swing=.15, col=None):
    """Leaves round a point, most of them drooping."""
    for _ in range(count):
        o = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
        leaf(p, Vector(c) + Vector((o.x * spread, o.y * spread, o.z * spread * .6)), o + Vector((0, 0, -down)), size * rng.uniform(.75, 1.25), col, swing)


def trail(p, top, fall, size=.15, swing=.6, col=None, gap=.085):
    """A loose hanging shoot, leafy down both sides."""
    top = Vector(top)
    pts = [top + Vector((jit(.05) * k, jit(.03) * k, -fall * k / 3)) for k in range(4)]
    ids = []
    for k, q in enumerate(pts):
        ids.append([p.v(q.x + e, q.y + e * .6, q.z) for e in (-.017, .017)])
        p.col += [(*(col or (.25, .28, .12)), swing * k / 3)] * 2
    for a, b in zip(ids, ids[1:]):
        p.faces.append(((a[0], a[1], b[1], b[0]), ((0, 0),) * 4))
    n = max(2, round(fall / gap))
    for k in range(1, n + 1):
        t = k / n * .88
        i = min(2, int(t * 3))
        a = k * 2.4
        leaf(p, pts[i].lerp(pts[i + 1], t * 3 - i), (math.cos(a), math.sin(a), -.9), min(size * rng.uniform(.8, 1.2), fall * (1 - t) + .04), None, swing * t)


def moss_board(p, x0, x1, s0, s1, col):
    """Moss over a board from x0 (its end) in to x1, ragged there (Blender axes, top at z 0)."""
    n, rows = 3, []
    for k in range(n + 1):
        q, t = s0 + (s1 - s0) * k / n, x1 + (x0 - x1) * rng.uniform(-.15, .45)
        rows.append([p.v(x0, q, .003), p.v((x0 + t) / 2, q, .012), p.v(t, q, .002)])
        p.col += [(*tint(c, .12), 0) for c in (col, tuple(min(1, v * 1.2) for v in col), tuple(v * .7 for v in col))]
    for a, b in zip(rows, rows[1:]):
        for i in range(2):
            p.faces.append(((a[i], a[i + 1], b[i + 1], b[i]), ((0, 0),) * 4))


def fern(p, c, n=6, size=.5):
    """Fronds arching up and away from the way it grows beside (x 0)."""
    for k in range(n):
        f = (0 if c.x > 0 else math.pi) + math.radians(210) * ((k + .5) / n - .5) + jit(.15)
        out, side = Vector((math.cos(f), math.sin(f), 0)), Vector((-math.sin(f), math.cos(f), 0))
        long, col = size * rng.uniform(.8, 1.15), tint(rng.choice(LEAF[:3]), .1)
        pt = lambda t: Vector(c) + out * long * t + Vector((0, 0, long * (1.6 * t - 1.2 * t * t)))
        for j in range(5):
            t0, t1 = .08 + j * .17, .08 + (j + 1) * .17
            w = long * .24 * math.sin(math.pi * (.22 + .13 * j)) * (1 - .13 * j)
            for sg in (1, -1):
                ids = [p.v(*pt(t0)), p.v(*pt(t1 + .02)), p.v(*(pt((t0 + t1) / 2 + .07) + side * sg * w + Vector((0, 0, -.02))))]
                p.col += [(*(q * .75 for q in col), .05 * t0), (*col, .08 * t1), (*(min(1, q * 1.15) for q in col), .08 * t1)]
                p.faces.append((tuple(ids), ((0, 0),) * 3))


def cross_board(x, w, z0, z1, top, thick, band=None):
    """A flat board across the walking way, centre Godot x."""
    shift(lambda: board("deck", -z1, -z0, -w / 2, w / 2, top - thick, top, "x", band=band), x, 0, 0, 1)


def stake(x, z, r, y0, y1, tip=.28, sides=6, lean=0.0):
    """An upright pole with an axe-cut point."""
    pts = [at(x, y0, z), at(x + lean * .9, y1 - tip, z + jit(.01)), at(x + lean, y1, z)]
    pole("post", pts, r, sides)
    p = parts[-1]
    for v in p.verts[2 * sides:]:
        v.x, v.y = pts[2].x + (v.x - pts[2].x) * .15, pts[2].y + (v.y - pts[2].y) * .15


# --- bridge

def hand(x):
    """Height and distance out of the hand vine."""
    if x >= -2.6:
        q = ((x + 2.6) / 9.3 * 2 - 1) ** 2
        return .97 + 1.50 * q, 1.09 + .24 * q
    t = (x + 6.9) / 4.3
    return .82 + 1.65 * t ** 2.2, 1.09 + .24 * t ** 2


def bush(p, c, r, count, size, swing=.10, tall=.7):
    """A mound of leaves lapped like roof straw, over a few dark ones that close the gaps."""
    c = Vector(c)
    for k in range(count):
        t = (k + .5) / count  # 0 = top
        f, h = k * 2.4 + jit(.3), 1 - 1.5 * t
        w = math.sqrt(max(.05, 1 - h * h))
        out = Vector((math.cos(f), math.sin(f), 0))
        q = c + out * r * w * rng.uniform(.65, 1.05) + Vector((0, 0, r * tall * h))
        leaf(p, q - out * size * .3, out * (.35 + .6 * w) + Vector((0, 0, .25 - 1.1 * t)), size * rng.uniform(.8, 1.25), None, swing, .31)
    for k in range(max(2, count // 6)):
        f = k * 2.1
        leaf(p, c - Vector((math.cos(f), math.sin(f), -.2)) * r * .6, (math.cos(f), math.sin(f), jit(.3)), r * 1.4, (.13, .20, .07), swing, .5)


def moss_edge(p, x0, x1, side, deep=.26):
    """Moss creeping in from the deck's edge, ragged on the inside."""
    n = max(2, round((x1 - x0) / .23))
    rows = []
    for k in range(n + 1):
        x, w = x0 + (x1 - x0) * k / n, deep * math.sin(math.pi * (k + .15) / (n + .3)) ** .6 * rng.uniform(.35, 1.2)
        rows.append([p.v(*at(x, y, side * z)) for y, z in ((-.05, 1.035), (.012, .99), (.016, .99 - w * .55), (.004, .99 - w))])
        p.col += [(*tint(q, .12), 0) for q in ((.17, .22, .08), MOSS, (.36, .42, .16), (.20, .25, .09))]
    for a, b in zip(rows, rows[1:]):
        for i in range(3):
            p.faces.append(((a[i], b[i], b[i + 1], a[i + 1]), ((0, 0),) * 4))


def vine_bridge():
    x, deck = -7.0, []
    while x < 6.99:
        w = min(rng.uniform(.27, .35), 7.0 - x)
        if 7.0 - x - w < .16:
            w = 7.0 - x
        gap = rng.choice((.008, .02, .04)) if x + w < 6.99 else 0
        deck.append(x + w / 2)
        cross_board(x + w / 2 - gap / 2, w - gap, -1.0 - rng.uniform(-.04, .07), 1.0 + rng.uniform(-.04, .07), -rng.uniform(0, .009), .055, small.DOOR_BAND if rng.random() < .4 else None)
        x += w
    for z in (-.78, .78):  # what the boards lie on
        for a, b, o in ((-7.0, -1.9, 0), (-2.9, 3.2, .13), (2.2, 7.0, 0)):
            pole("beam", wobble(at(a, -.13, z - o * (1 if z > 0 else -1)), at(b, -.13, z - o * (1 if z > 0 else -1)), 2, .008), .07, 6)
    lv = skin()
    for sz in (1, -1):
        for a, b in ((-6.6, -5.2), (-4.6, -1.3), (-.6, .7), (1.5, 2.3), (4.2, 5.4)):
            moss_edge(lv, a + jit(.3), b + jit(.3), sz, rng.uniform(.15, .28))
    ropes = Part("lashings", TI)
    for x, r in ((-2.6, .15), (6.7, .14)):
        inner = x + (.21 if x < 0 else -.21)
        pole("beam", wobble(at(inner, -.28, -1.72), at(inner, -.28, 1.72), 2, .015), .08, 7)
        for sz in (1, -1):
            if x < 0:  # a living tree, rooted in the bank
                pole("post", [at(x - .06, -2.35, sz * 1.24), at(x + .06, -1.2, sz * 1.26), at(x - .04, .1, sz * 1.31), at(x + .05, 1.4, sz * 1.37), at(x, 2.6, sz * 1.52)], r * 1.1, 8, .25)
                for k in range(4):
                    f = TAU * k / 4 + .5 + jit(.3)
                    pole("post", [at(x, -1.70, sz * 1.24), at(x + .22 * math.cos(f), -2.05, sz * 1.24 + .22 * math.sin(f)), at(x + .55 * math.cos(f), -2.32, sz * 1.24 + .55 * math.sin(f))], .10, 5, .5)
                for dx, dy, dz, big in ((-1.0, .45, .40, .50), (.95, .55, .42, .48), (-.10, .70, .90, .52), (.05, 1.10, .15, .50)):
                    tip, fork = at(x + dx, 2.5 + dy, sz * (1.5 + dz)), at(x, 2.40, sz * 1.5)
                    pole("post", [fork, fork.lerp(tip, .5) + Vector((0, 0, .10)), tip], .07, 5, .5)
                    bush(lv, tip, big, 36, .30)
                    for _k in range((3 if dx else 2) if dy < 1 else 0):
                        trail(lv, tip + Vector((jit(.4), -sz * rng.uniform(0, .4), -.12)), rng.uniform(.7, 1.6), .26, .6, gap=.21)
                turns = [at(x + .20 * math.cos(k * 1.2), -2.2 + 4.5 * k / 13, sz * (1.24 + .22 * max(0, k / 13 - .2)) + .20 * math.sin(k * 1.2)) for k in range(14)]
                stem(turns, .045, GREY, sides=3, taper=.4)
                for k in (2, 5, 8, 11):
                    spray(lv, turns[k], 4, .08, .22, .7, .08)
            else:
                pole("post", [at(x, -2.35, sz * 1.25), at(x + .02, .1, sz * 1.31), at(x, 2.62, sz * 1.46)], r, 8, .12)
                bush(lv, at(x + .02, 2.55, sz * 1.58), .30, 16, .27)
                for k in range(2):
                    trail(lv, at(x - .1 + .25 * k, 2.45, sz * 1.70), 1.3 - .5 * k, .2, .5, gap=.15)
            z = sz * (1.5 if x < 0 else 1.44)
            for k in range(2):  # the hand vine's turns round the post
                stem([at(x + .175 * math.cos(TAU * i / 6), 2.37 + .085 * k + .03 * math.sin(TAU * i / 6), z + .175 * math.sin(TAU * i / 6)) for i in range(7)], .042, GREY if k else NEW, sides=3)
            lash_at(ropes, x, -.28, sz * 1.18, "z")
    for sz in (1, -1):
        def on(x, twist=0.0, off=0.0):
            y, z = hand(x)
            return at(x, y + off * math.sin(twist), sz * (z + off * math.cos(twist)))
        xs = [-6.9 + 4.3 * k / 5 for k in range(5)] + [-2.6 + 9.3 * k / 12 for k in range(13)]
        stem([at(-6.95, -.10, sz * 1.04)] + [on(x) for x in xs], .050, GREY, sides=4)
        stem([on(x, 1.9 * k * sz, .062) for k, x in enumerate(xs)], .036, NEW, sides=3)
        foot, tops = [], []
        for k in range(27):  # uprights, tied under the deck's edge
            x = -6.5 + .5 * k
            f, top = at(x + jit(.09), -.08, sz * 1.045), on(x + jit(.09))
            foot.append(f)
            tops.append(top)
            if min(abs(x + 2.6), abs(x - 6.7)) > .2:
                stem([f] + ([f.lerp(top, .5) + Vector((jit(.09), jit(.02), 0))] if k % 3 == 0 else []) + [top + Vector((0, 0, .03))], rng.uniform(.021, .031), NEW if rng.random() < .5 else GREY, sides=3)
        for k in (1, 3, 6, 9, 12, 14, 17, 18, 21, 23):
            a, b = (k, k + 2) if k % 2 else (k + 2, k)
            stem([foot[a], foot[a].lerp(tops[b], .5) + Vector((jit(.06), -sz * .03, 0)), tops[b]], .024, NEW if k % 3 == 1 else GREY, sides=3)
        stem([at(-6.8 + 13.4 * k / 12, .02 + .05 * math.sin(k * 2.1), sz * 1.10) for k in range(13)], .036, GREY, sides=3)
        x = -6.6  # a garland lies over the hand vine, thick by the trees, broken and thin at the far end
        while x < 6.5:
            thick = max(0, 1 - abs(x + 2.6) / 4.2) + max(0, .55 - abs(x - 6.7) / 2.5)
            full = thick + .55 * math.sin(x * 2.3 + sz) + .1
            for _k in range(3 if full > .75 else 2 if full > .3 else 1 if full > -.05 else 0):
                o = rng.choice((1, 1, -1))
                leaf(lv, on(x + jit(.06)) + Vector((0, -sz * o * .03, rng.uniform(-.02, .07))), (jit(.8), -sz * o * .7, rng.uniform(-1.0, -.1)), rng.uniform(.21, .31), None, .06, .32)
            if full > .3 and rng.random() < .13:
                trail(lv, on(x) + Vector((0, -sz * .07, 0)), rng.uniform(.4, .8), .22, .35, gap=.17)
            x += .135
        for k in range(8):  # over the water only
            trail(lv, at(-1.92 + 3.35 * k / 7 + jit(.04), -.03, sz * (1.09 + rng.uniform(0, .06))), rng.uniform(.40, .56), .21, .7, gap=.12)
    for _ in range(12):  # fallen leaves
        leaf_flat(lv, at(rng.uniform(-5.5, 5), .013, rng.choice((1, -1)) * rng.uniform(.3, .8)), rng.uniform(0, TAU), rng.uniform(.13, .20), rng.choice((AUTUMN, AUTUMN, LEAF[0])))
    low = {}  # headroom over the river's ramp and bed
    for v in (v for p in parts for v in p.verts):
        for a, b, y in ((2, 4, -.25), (-2, 1.5, -.65)):
            if a <= v.x <= b and v.z < y:
                low[(a, y)] = min(v.z, low.get((a, y), 0))
    assert not low, low


def leaf_flat(p, c, a, size, col):
    d, s = Vector((math.cos(a), math.sin(a), 0)) * size, Vector((-math.sin(a), math.cos(a), 0)) * size * .3
    ids = [p.v(*(Vector(c) + q)) for q in (d * -.5, s, d * .5, -s)]
    p.col += [(*tint(col, .1), 0)] * 4
    p.faces += [((ids[0], ids[1], ids[2]), ((0, 0),) * 3), ((ids[0], ids[2], ids[3]), ((0, 0),) * 3)]


# --- roof planks

def carriers():
    ropes = Part("lashings", TI)
    for z in (-.7, .7):
        pole("beam", wobble(at(-1.25, -.125, z), at(1.25, -.125, z), 3, .008), .065, 8)
    return ropes


def plank_pale():
    carriers()
    for k in range(8):
        x0, x1 = -1 + k * .25, -1 + (k + 1) * .25
        gap = .02 if k in (2, 5) else .006
        cross_board((x0 + x1 - gap) / 2, x1 - x0 - gap, -rng.uniform(.95, 1.02), rng.uniform(.95, 1.02), -rng.uniform(0, .008), .055, 1 if k == 5 else small.DOOR_BAND)
    for x in (-.9, .9):
        for z in (-.7, .7):
            turn = [TAU * k / 8 for k in range(9)]
            rope("tie", [at(x, -.125 + .069 * math.sin(a), z + .069 * math.cos(a)) for a in turn], [at(0, math.sin(a), math.cos(a)) for a in turn], .05, .014)


def ribbon(pts, w, t, band):
    """A split rod: flat, `w` wide along Blender y, bent through `pts`."""
    u0 = rng.uniform(0, 4)
    rings = [[(q.x, q.y - w / 2, q.z - t / 2), (q.x, q.y - w * .3, q.z + t / 2), (q.x, q.y + w * .3, q.z + t / 2), (q.x, q.y + w / 2, q.z - t / 2)] for q in pts]
    band, v = "board%d" % band, (0, w * .25, w * .75, w, w * 2)
    Part("rod", TI).loft(rings, lambda k, i, j: (u0 + rings[k][0][0], band_v(band, v[j])), lambda _e, _i, co: (u0 + co.x, band_v(band, co.z + .1)))


def plank_hurdle():
    carriers()
    stakes = [-.9 + .3 * k for k in range(7)]
    for x in stakes:
        pole("batten", wobble(at(x, -.040, -1.02 - jit(.03)), at(x, -.040, 1.02 + jit(.03)), 2, .004), .022, 6)
    n = 19
    for k in range(n):
        z = -.93 + 1.86 * k / (n - 1)
        side = 1 if k % 2 else -1
        pts = [at(-1.0 - rng.uniform(-.02, .05), -.040, z)] + [at(x, -.040 + side * (-1) ** i * .030, z + jit(.004)) for i, x in enumerate(stakes)] + [at(1.0 + rng.uniform(-.02, .05), -.040, z)]
        ribbon(pts, .115, .020, small.DOOR_BAND if rng.random() < .6 else rng.randrange(6))


# --- ramps: built flat (x, s up the slope, o above it), then tilted onto the walking line

def ramp(length, rise, run_, legs, pale):
    c, s = run_ / length, rise / length
    first = len(parts)
    n = round(length / .25)
    for k in range(n):
        s0, s1 = length * k / n, length * (k + 1) / n
        board("tread", -1 + jit(.05), 1 + jit(.05), s0 + .004, s1 - .004, -.06, -rng.uniform(0, .009), "x", band=small.DOOR_BAND if k in pale else rng.randrange(6))
        if k % 2 == 0:
            pole("stick", wobble((-.94, (s0 + s1) / 2, .006), (.94, (s0 + s1) / 2, .006), 2, .008), .025, 5)
    ropes = Part("lashings", TI)
    for x in (-.8, .8):
        pole("beam", wobble((x, .02, -.125), (x, length - .02, -.125), 4, .008), .065, 7)
        for q in legs:
            y = s * q / c - .125 * c
            post(x, -q, .06, -.1, y, .1, .01)
            lash(ropes, q, y - .05, "y", x + (.065 if x > 0 else -.065))
    for q in legs:
        rail((-.95, s * q / c * .5, -q + .07), (.95, s * q / c * .5 + jit(.05), -q + .07), .035, 2)

    def tilt():
        for p in parts[first:]:
            if p.name in ("tread", "stick", "beam", "leaves"):
                p.verts = [Vector((v.x, c * v.y - s * v.z, s * v.y + c * v.z)) for v in p.verts]
    return tilt, (lambda x, q, o=0.0: Vector((x, c * q - s * o, s * q + c * o)))


def foot_log():
    pole("post", wobble(at(-1.05, -.06, .05), at(1.05, -.06, .05), 3, .01), .08, 8)


def roof_ramp():
    tilt, on = ramp(5.4626, 2.2, 5.0, (1.6, 3.4), [k for k in range(22) if k % 3])
    tilt()
    foot_log()
    x = 1.10
    low, high = on(x, .55), on(x, 4.75)
    for q in (low, high):
        pole("post", [q - Vector((0, 0, .32)), q + Vector((jit(.02), 0, .4)), q + Vector((.03, 0, .98))], .062, 7, .12)
    pole("beam", [on(.7, 4.75, -.235), on(1.27, 4.75, -.235)], .045, 7)  # carries the upper post
    lash(Part("lashings", TI), high.y + .045, high.z - .22, "y", x + .055)
    a, b = low + Vector((.02, 0, .86)), high + Vector((.02, 0, .86))
    pts = [a.lerp(b, k / 8) - Vector((0, 0, .30 * 4 * (k / 8) * (1 - k / 8))) for k in range(9)]
    stem(pts, .042, NEW)
    stem([q + Vector((0, .05 * math.cos(k * 1.9), .05 * math.sin(k * 1.9))) for k, q in enumerate(pts)], .026, GREY, sides=4)
    for q in (a, b):
        stem([q + Vector((.085 * math.cos(TAU * i / 7), .085 * math.sin(TAU * i / 7), .02 * math.sin(TAU * i / 7))) for i in range(8)], .036, GREY, sides=4)
    lv = skin()
    trail(lv, b + Vector((.08, 0, 0)), .6, .2, .5, gap=.12)
    for k in range(11):
        leaf(lv, pts[8].lerp(pts[5], k / 10) + Vector((0, 0, .03)), (jit(.9), jit(.6), rng.uniform(-1, .1)), rng.uniform(.17, .25), None, .08, .32)
    knot = low + Vector((.03, -.075, .70))
    stem([low + Vector((.02 + .085 * math.cos(TAU * i / 7), .085 * math.sin(TAU * i / 7), .70)) for i in range(8)], .035, RED, sides=4)
    for dx, long in ((-.05, .62), (.07, .46)):
        sheet([knot + Vector((dx + .11 * t, -.02 * abs(t), 0)) for t in (-.5, 0, .5)], (dx * .8, -.05, -long), [tint(RED)], .8, 5)


def river_ramp():
    tilt, on = ramp(6.5795, 2.7, 6.0, (1.9, 3.9), (17,))
    lv = skin()
    for k in range(11):  # the lower third: wet right across at the bottom, then only where nobody treads
        a, b = k * .253 + .012, (k + 1) * .253 - .012
        col = SLIME if k < 2 else rng.choice((MOSS, MOSS, (.36, .42, .16), (.24, .31, .11)))
        for side in (1, -1):
            deep = rng.uniform(.6, .95) if k < 2 else rng.uniform(.25, .75) * (1 - k / 14)
            if k < 8 or rng.random() < .6:
                moss_board(lv, side * 1.0, side * (1.0 - deep), a, b, col)
    tilt()
    foot_log()
    fr = skin("ferns")
    for x, s, size in ((-1.07, 1.5, .5), (-1.08, 2.45, .62), (1.08, 1.9, .58), (1.06, 3.0, .45), (-1.05, 3.6, .38)):
        fern(fr, on(x, s, -.10), 6, size)


# --- the river's fences and landing

def slime(rows, col=SLIME):
    """A green skin over posts under water: rows of points from its ragged top down."""
    p = skin("slime")
    ids = []
    for row in rows:
        ids.append([p.v(*q) for q in row])
        p.col += [(*tint(rng.choice((MOSS, col)), .15), 0)] + [(*tint(col, .15), 0)] + [(*(q * .55 for q in col), 0)] * (len(row) - 2)
    for a, b in zip(ids, ids[1:]):
        for i in range(len(a) - 1):
            p.faces.append(((a[i], a[i + 1], b[i + 1], b[i]), ((0, 0),) * 4))


def slimy_post(x, z, r, y0, top):
    slime([[at(x + math.cos(f) * (r + .012), y, z + math.sin(f) * (r + .012)) for y in (top + jit(.16), top - .35, y0)] for f in [TAU * k / 7 for k in range(7)] + [0]])


def water_gate():
    n, logs = 13, []
    for k in range(n):  # eight-sided, flats to the neighbours: 0.924 = cos(22.5)
        x, r = -3 + 6 * (k + .5) / n, (3 / n - rng.uniform(.004, .012)) / .924
        z, top = jit(.015), 3.2 - rng.uniform(0, .38)
        logs.append((x, z, r))
        stake(x, z, r, -2.75, top, rng.uniform(.14, .24), 8)
    board("backing", -2.95, 2.95, -.02, .02, -2.7, 2.7, "x")  # no sky between the logs
    for s in (1, -1):  # the slime, one skin over all the logs of a side
        rows = []
        for x, z, r in logs:
            level = -1.9 + jit(.17)
            for f in (-1.25, -.45, .45, 1.25):
                top = level + jit(.07) - .06 * abs(f)
                rows.append([at(x + math.sin(f) * (r + .012), y, z + s * math.cos(f) * (r + .012)) for y in (top, top - .3, -2.72)])
        slime(rows)
    ropes = Part("lashings", TI)
    for y in (1.75, -.75):
        for s in (1, -1):
            pole("beam", wobble(at(-3.02, y + jit(.04), s * .30), at(3.02, y + jit(.04), s * .30), 2, .015), .14, 8, .1)
        for x in (-2.31, -.46, 1.85):  # in the joints between logs
            lash_at(ropes, x, y, .43, "x")
    for x, z, y, dx, dy, r in ((-2.7, .36, -2.50, 2.9, .22, .15), (-.4, .40, -2.36, 3.0, -.22, .12), (-1.6, .46, -2.62, 1.3, 1.35, .075), (1.6, .46, -2.62, -1.0, .95, .06), (-2.0, -.38, -2.5, 2.8, .15, .12)):
        pole("drift", wobble(at(x, y, z), at(x + dx, y + dy, z + jit(.03)), 3, .06), r, 6, .45)
    lv = skin()
    for x, y, z in ((-1.5, -2.36, .52), (1.4, -2.40, .52), (.1, -2.28, .56)):  # reeds caught across the logs
        for _ in range(12):
            d = Vector((rng.choice((1, -1)), jit(.25), rng.uniform(-.12, .30)))
            leaf(lv, at(x + jit(.3), y + jit(.08), z + jit(.10)) - d * .4, d, rng.uniform(.8, 1.2), rng.choice(((.48, .40, .23), (.40, .33, .19), (.30, .28, .13))), 0, .055)
    for x, y in ((-1.35, -2.30), (1.5, -2.32), (.45, -2.28)):
        spray(lv, at(x, y, .48), 8, .24, .24, .3, 0, rng.choice(((.42, .30, .14), SLIME, (.55, .40, .16))))


def river_fence():
    pole("beam", wobble(at(-3.05, -.05, 0), at(3.05, -.05, 0), 5, .004), .096, 8)
    n = 25
    for k in range(n):
        x = -2.87 + 5.74 * k / (n - 1)
        stake(x + jit(.02), .115 * (1 if k % 2 else -1), rng.uniform(.078, .098), -.15, 3 - rng.uniform(0, .45), rng.uniform(.18, .30), 6, jit(.05))
    ropes = Part("lashings", TI)
    for y in (1.05, 2.15):
        rail((-3.02, y, 0), (3.02, y + jit(.05), 0), .055, 4, .015, 6)
        for x in (-2.153, -.718, 1.196, 2.631):  # on stakes of the front row
            lash_at(ropes, x, y, .21, "x")
    lv = skin()  # a vine has found the bank end
    grow = [at(-2.9, .28, .22), at(-2.55, .7, .25), at(-2.62, 1.25, .24), at(-2.2, 1.55, .25), at(-1.75, 1.95, .24), at(-1.2, 2.25, .25), at(-.7, 2.15, .24), at(-.1, 2.30, .25)]
    stem(grow, .034, GREY, sides=4, taper=.5)
    for a, b in zip(grow, grow[1:]):
        for k in range(8):
            leaf(lv, a.lerp(b, k / 8) + Vector((jit(.10), 0, jit(.10))), (jit(.8), -.45, rng.uniform(-1, .1)), rng.uniform(.19, .29), None, .06, .32)
    for q in grow[3:]:
        trail(lv, q + Vector((0, -.06, 0)), rng.uniform(.5, .8), .2, .4, gap=.14)


def river_landing():
    for k in range(6):
        x0 = -1 + k / 3
        cross_board(x0 + 1 / 6, 1 / 3 - rng.uniform(.008, .025), -.75 - rng.uniform(-.02, .05), .75 + rng.uniform(-.02, .05), .1 - rng.uniform(0, .008), .07, small.DOOR_BAND if k == 4 else None)
    ropes = Part("lashings", TI)
    for z in (-.55, .55):
        pole("beam", wobble(at(-1.12, -.035, z), at(1.12, -.035, z), 2, .008), .065, 7)
        for x in (-.86, .86):
            post(x, z + (.12 if z > 0 else -.12), .085, -2.6, .02)
            slimy_post(x, z + (.12 if z > 0 else -.12), .085, -2.6, -1.8)
            lash_at(ropes, x, -.05, z + (.20 if z > 0 else -.20), "x")
    rail((-.86, -2.1, .72), (.86, -.45, .76), .045, 3, .015, 6)
    rail((.86, -2.1, -.72), (-.86, -.45, -.76), .045, 3, .015, 6)
    x, z = 1.13, .87  # the mooring post
    pole("post", [at(x, -2.6, z), at(x - .02, -.5, z), at(x + .03, .88, z + .02)], .10, 8, .1)
    slimy_post(x, z, .10, -2.6, -1.75)
    for k in range(3):
        stem([at(x + .02 + .125 * math.cos(TAU * i / 8), .50 + .06 * k + .015 * math.sin(TAU * i / 8), z + .01 + .125 * math.sin(TAU * i / 8)) for i in range(9)], .034, (.36, .30, .20), sides=4)
    stem([at(x + .12, .52, z + .06), at(x + .17, .1, z + .10), at(x + .13, -.6, z + .12), at(x + .2, -1.3, z + .1)], .03, (.36, .30, .20), lambda t: .35 * t, 4)
    lv = skin()
    for a, b, s in ((-1, .1, 1), (.45, 1, 1), (-.9, .9, -1)):
        moss_landing(lv, a, b, s)
    fern(lv, at(-1.08, .0, -.5), 7, .42)
    for k in range(5):
        trail(lv, at(-.95 + .33 * k, .06, .79), rng.uniform(.3, .65), .17, .4, gap=.12)


def moss_landing(p, x0, x1, side):
    first = len(p.verts)
    moss_edge(p, x0, x1, side, .30)
    for v in p.verts[first:]:
        v.y += side * .26  # moss_edge lies on a way 2 wide with its top at 0: this one is 1.5 wide, top at 0.1
        v.z += .1


PIECES = {"vine_bridge": vine_bridge, "plank_pale": plank_pale, "plank_hurdle": plank_hurdle, "roof_ramp": roof_ramp, "river_ramp": river_ramp,
          "water_gate": water_gate, "river_fence": river_fence, "river_landing": river_landing}

if __name__ == "__main__":
    run(PIECES, 3200)
