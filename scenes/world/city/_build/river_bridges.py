"""The Common ring's two river bridges (docs/design/city/COMMON_RING_DRESSING.md, study 3): the fallen willow and the turf bridge.

    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/river_bridges.py [piece ...]

Both span x -3..3, walking top y 0, water at y -2.5. The origin is the deck's middle; collision is in the scenes.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: E402,F403

UP = Vector((0, 0, 1))
MOSS, MOSS_LIT, FERN = (0.23, 0.31, 0.09), (0.37, 0.44, 0.13), (0.22, 0.34, 0.12)
BARK, FURROW, SPLIT = (0.42, 0.35, 0.26), (0.20, 0.155, 0.115), (0.74, 0.58, 0.36)
GREY, GREYDARK = (0.50, 0.46, 0.40), (0.34, 0.305, 0.26)
EARTH, PATH, PATH_LIT = (0.23, 0.165, 0.105), (0.40, 0.29, 0.18), (0.50, 0.38, 0.24)
WILLOW = [(0.26, 0.33, 0.15), (0.32, 0.38, 0.18), (0.40, 0.44, 0.23), (0.21, 0.28, 0.14)]


def tube(name, pts, radii, sides, colour, slot=GOODS, rough=0.0, swing=None):
    """A closed limb. colour(k, i, up) -> rgb, where up is how far that side faces the sky; swing(k) -> how far it moves."""
    pts = [Vector(q) for q in pts]
    p = Part(name, slot)
    p.col, rings = [], []
    a = small.frame(pts[1] - pts[0])[0]
    for k, q in enumerate(pts):
        d = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        a = (a - d * a.dot(d)).normalized()
        b, ring = a.cross(d), []
        for i in range(sides):
            out = a * math.cos(TAU * i / sides) + b * math.sin(TAU * i / sides)
            ring.append(p.v(*(q + out * radii[k] * (1 + jit(rough)))))
            p.col.append((*colour(k, i, out.z), swing(k) if swing else 0.0))
        rings.append(ring)
    for u, v in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            p.faces.append(((u[i], u[j], v[j], v[i]), ((0, 0),) * 4))
    p.faces += [(tuple(reversed(rings[0])), ((0, 0),) * sides), (tuple(rings[-1]), ((0, 0),) * sides)]
    return p


def mossy(wood, dark_wood, amount):
    """Colour for tube(): streaked wood with moss where it faces the sky."""
    def f(_k, i, up):
        c = mix(dark_wood, wood, (.25 if i % 2 else .8) + jit(.2))
        return mix(c, mix(MOSS, MOSS_LIT, rng.random()), (up - 1 + amount + jit(.25)) * 2.5)
    return f


def greens(swinging=True):
    """An open part to collect leaves in."""
    p = Part("leaves", CLOTH if swinging else GOODS)
    p.col, p.open = [], True
    return p


def leaf(p, base, along, wide, col, a0=0.0, a1=0.0, belly=.42):
    """One pointed leaf: `along` = base to tip, `wide` = half its width as a vector."""
    base, along, wide = Vector(base), Vector(along), Vector(wide)
    ids = [p.v(*q) for q in (base, base + along * belly + wide, base + along, base + along * belly - wide)]
    pale = mix(col, (1, 1, .6), .10)
    for c, a in ((mix(col, SOOT, .25), a0), (col, (a0 + a1) / 2), (pale, a1), (col, (a0 + a1) / 2)):
        p.col.append((*c, a))
    p.faces.append((tuple(ids), ((0, 0),) * 4))


def stem(p, pts, w, col, alphas):
    """A flat stem through pts, in the same part as its leaves."""
    ids = []
    for k, q in enumerate(pts):
        d = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        s = d.cross(Vector((.5, .8, .2))).normalized() * w * (1 - .6 * k / len(pts))
        ids.append((p.v(*(q - s)), p.v(*(q + s))))
        p.col += [(*col, alphas[k])] * 2
    for a, b in zip(ids, ids[1:]):
        p.faces.append(((a[0], a[1], b[1], b[0]), ((0, 0),) * 4))


def flat(angle):
    return Vector((math.cos(angle), math.sin(angle), 0))


def tuft(p, base, n, h, col, spread=.6, wide=.040):
    for k in range(n):
        out = flat(TAU * (k + rng.random()) / n)
        tall = h * rng.uniform(.6, 1.1)
        leaf(p, base + out * .02, UP * tall + out * tall * rng.uniform(.1, spread), out.cross(UP) * wide, tint(col, .18), 0, .25, .3)


def fern(p, base, n, size):
    """Arching fronds: a stem and three pairs of leaflets each."""
    for k in range(n):
        out = flat(TAU * (k + jit(.3)) / n)
        side, c = out.cross(UP), tint(FERN, .2)
        path = [base + out * size * t + UP * size * (1.7 * t - 1.15 * t * t) for t in (0, .35, .7, 1)]
        stem(p, path, .02, c, [0, .05, .1, .15])
        for i in range(3):
            for s in (1, -1):
                leaf(p, path[i].lerp(path[i + 1], .6), (side * s * .42 + out * .22) * size * (1 - .24 * i), out * size * .11, c, .05 * i, .05 * i + .05)


def cap(p, q, size, col=MOSS_LIT, lit=(.44, .50, .16)):
    """A cushion of moss or a shelf of fungus: a low dome, open below."""
    top = p.v(q.x, q.y, q.z + size[2])
    c = tint(col, .12)
    p.col.append((*mix(c, lit, .6), 0.0))
    rows = []
    for r, h, k in ((.62, .75, .25), (1.0, 0, 0)):
        ring = []
        for i in range(7):
            out = flat(TAU * (i + r) / 7) * r * rng.uniform(.8, 1.15)
            ring.append(p.v(q.x + out.x * size[0], q.y + out.y * size[1], q.z + h * size[2]))
            p.col.append((*mix(c, lit, k), 0.0))
        rows.append(ring)
    for i in range(7):
        j = (i + 1) % 7
        p.faces.append(((top, rows[0][i], rows[0][j]), ((0, 0),) * 3))
        p.faces.append(((rows[0][i], rows[1][i], rows[1][j], rows[0][j]), ((0, 0),) * 4))


def tied(q, r, cols, drop):
    """A cloth strip knotted round a shoot at q: a wrap, and on the deck's side a knot and two tails."""
    c = tint(cols, .08)
    lathe("wrap", q - UP * .06, [(r * 1.4, 0, None), (r * 1.75, .06, None), (r * 1.4, .12, None)], c, 4)
    out = Vector((0, 1, 0)) * r * 1.5
    lathe("knot", q + out - UP * .06, [(.03, 0, None), (.065, .055, None), (.03, .11, None)], c, 4)
    for s, n in ((-1, 1.0), (1, .72)):
        a = q + out + Vector((s * .05, 0, 0))
        sheet([a + Vector((-.055, 0, 0)), a + Vector((.055, 0, 0))], (s * .09, 0, -drop * n), [c], .55, 4)


# --- the fallen willow

def trunk_at(x):
    """Middle (Blender) and radius of the trunk at x."""
    t = (x + 5.8) / 11
    return at(x, .16 + .06 * t + .035 * math.sin(x * 1.1), 2.65 + .05 * math.sin(x * .8 + 1)), .40 + .15 * t


def willow_trunk():
    n, sides = 13, 16
    xs = [-5.55 + (4.9 + 5.55) * k / n for k in range(n + 1)]
    mids = [trunk_at(x) for x in xs]
    skin = mossy((.52, .43, .31), FURROW, .72)
    p = tube("trunk", [q for q, _r in mids], [r for _q, r in mids], sides, skin)
    for k in range(n + 1):  # deep winding furrows
        q, r = mids[k]
        for i in range(sides):
            v = p.verts[k * sides + i]
            deep = (i + (k // 4)) % 2
            v += (v - q) * ((-.13 if deep else .05) + jit(.03))
            if deep and p.col[k * sides + i][1] < .25:
                p.col[k * sides + i] = (*tint(FURROW, .15), 0.0)
    # where the crown snapped off
    q, r = trunk_at(-5.6)
    snapped = tube("snapped", [q + Vector((.12, 0, 0)), q + Vector((-.08, 0, 0)), q + Vector((-.2, 0, 0))], [r * .76, r * .84, r * .55], 9,
                      lambda k, i, _up: mix(SPLIT, FURROW, .15 + .5 * (i % 2) * (k < 2) + (.35 if k == 0 else 0)), rough=.1)
    for i in range(18, 27):
        snapped.verts[i].x += -.16 if i % 2 else .10
    for x, out, n in ((-4.3, (.25, -.75, .5), .42), (.45, (-.3, -.85, .25), .34), (3.2, (.3, -.8, .55), .40)):  # lopped boughs
        q, r = trunk_at(x)
        d = Vector(out).normalized()
        tube("stub", [q + d * r * .6, q + d * (r + n * .5), q + d * (r + n)], [.17, .13, .115], 7, lambda k, i, up: SPLIT if k == 2 and i % 2 else mix(BARK, MOSS, up * .7), rough=.08)


def willow_roots():
    c = trunk_at(5.2)[0]
    # earth still held between the roots, washed out in gullies
    tube("root_plate", [c + Vector((x, 0, 0)) for x in (-.62, -.24, .02, .22, .30)], [.54, .86, 1.10, .78, .28], 14,
         lambda k, i, up: mix(mix(PATH, EARTH, rng.random()), mix(MOSS, MOSS_LIT, rng.random()), (up - .45) * 1.8 if k < 3 else 0), rough=.17)
    skin = mossy((.62, .46, .28), (.36, .26, .17), .30)
    for k in range(11):  # they fan out over the torn face and past its rim
        f = math.radians(-22 + 224 * k / 10 + jit(9))
        out = Vector((0, math.cos(f), math.sin(f)))
        side = Vector((0, -math.sin(f), math.cos(f))) * rng.choice((-1, 1))
        far = rng.uniform(1.18, 1.36) if k % 3 else rng.uniform(1.42, 1.58)
        bend, fat, start = rng.uniform(.10, .30), rng.uniform(.075, .17), rng.uniform(.05, .40)
        pts = [c + Vector((.22, 0, 0)) + out * start, c + Vector((.27 + jit(.06), 0, 0)) + out * (start + .36) + side * bend * .5, c + Vector((.17, 0, 0)) + out * 1.0 + side * bend * .3,
               c + Vector((.10 + jit(.10), 0, 0)) + out * far * .9 - side * bend * .5, c + Vector((.06 + jit(.16), 0, 0)) + out * far - side * bend * 1.5]
        tube("root", pts, [fat, fat, fat * .8, fat * .45, fat * .14], 4, skin)
    for k in range(3):  # some reach out over the bank
        f = math.radians(35 + 55 * k)
        q = c + Vector((.24, math.cos(f) * .6, math.sin(f) * .42))
        to = math.cos(f)
        tube("root", [q, q + Vector((.32, to * .12, .02)), q + Vector((.58, to * .34, -.16)), q + Vector((.80, to * .40, -.46))], [.085, .065, .045, .014], 4, skin)


def streamer(p, a, out, reach, fall, limit, base_swing, n=5):
    """A trailing twig with its leaves. limit(q) moves a point out of the places that must stay clear."""
    pts, alphas = [], []
    for k in range(n + 1):
        t = (k / n) ** 1.25
        q = a + out * reach * (1 - (1 - t) ** 2.4) + UP * (2.1 * t * (1 - t) ** 2 - fall * t ** 1.8)
        pts.append(limit(q))
        alphas.append(base_swing + .85 * t ** 1.3)
    c = rng.choice(WILLOW)
    stem(p, pts, .020, mix(c, BARK, .45), alphas)
    lens = [0.0]
    for u, v in zip(pts, pts[1:]):
        lens.append(lens[-1] + (v - u).length)
    count = max(5, round(lens[-1] / .218))
    for i in range(count):
        s = lens[-1] * (i + .7) / count
        k = max(j for j in range(n) if lens[j] <= s)
        f = (s - lens[k]) / max(1e-6, lens[k + 1] - lens[k])
        q, d = pts[k].lerp(pts[k + 1], f), (pts[k + 1] - pts[k]).normalized()
        w = flat(rng.uniform(0, TAU))
        long = rng.uniform(.36, .48) * (1 - .3 * i / count)
        go = (d * .9 + w * .45 * (1 if i % 2 else -1) - UP * .35).normalized() * long
        face = go.cross(flat(rng.uniform(0, TAU))).normalized() * .060
        a0 = alphas[k] + (alphas[k + 1] - alphas[k]) * f
        leaf(p, q, go, face, tint(mix(c, WILLOW[2], .5 * i / count), .12), a0, a0 + .08)


def shoot(x, h, lean, twigs, to_water):
    """A young stem standing up from the trunk, trailing on both sides. Below 3.3 m its leaves stay south of the deck's edge."""
    q, r = trunk_at(x)
    foot = q + UP * r * .8
    pts = [foot + Vector((lean * t ** 1.5 + (jit(.05) if 0 < t < 1 else 0), -.30 * t ** 2 + (jit(.05) if 0 < t < 1 else 0), h * t)) for t in (0, .14, .34, .56, .78, .97)]
    pts[5] += Vector((math.copysign(.16, x), -.10, 0))  # the tip bows over
    fat = .040 + .013 * h

    def moves(k):
        return .30 * (k / 5) ** 2
    tube("shoot", pts, [fat * 1.5, fat, fat * .85, fat * .68, fat * .42, fat * .12], 5, lambda k, i, _up: mix(mix(FURROW, BARK, .3 + .6 * (i % 2)), (.42, .42, .17), k / 6), CLOTH, 0, moves)
    p = greens()
    edge = 2.30 + rng.uniform(0, .06)

    def limit(v):
        v = v.copy()
        v.y = min(v.y, -edge + max(0.0, v.z - 3.75) * 1.2)
        if v.z < 3.6:
            if abs(v.x) < 1.54 and abs(x) < 2.4:
                v.x = math.copysign(1.54, x)
        return v
    for k in range(twigs):
        t = .45 + .55 * math.sqrt((k + .5) / twigs)
        i = min(4, int(t * 5))
        a = pts[i].lerp(pts[i + 1], t * 5 - i)
        f = TAU * (k * .382 + rng.uniform(-.06, .06))
        out = Vector((math.cos(f), math.sin(f) * .8 - .42, 0))
        reach = rng.uniform(.45, 1.1)
        south = a.y + out.y * reach < -3.12
        low = -2.35 if south and to_water else (.15 if south else .95)
        fall = max(.6, min((a.z - low) * rng.uniform(.80, 1.0), 6.0))
        streamer(p, a, out, reach, fall, limit, moves(t * 5), 6 if fall > 3 else 5)
    return pts


def plank(x0, x1, new):
    """A split board across the deck: grey and dished with moss at its ends, or fresh."""
    p = Part("slab", GOODS)  # this name keeps its edges sharp
    p.col = []
    ends = [-2.0 - rng.uniform(-.04, .06), rng.uniform(2.10, 2.20)]  # the south ends lie against the trunk
    zs = [ends[0], -1.45 + jit(.25), 1.45 + jit(.25), ends[1]]
    base = tint(SPLIT, .06) if new else tint(mix(GREY, GREYDARK, rng.random() * .75), .08)
    top = -rng.uniform(0, .012)
    wet = [rng.uniform(.35, 1.0), rng.uniform(.35, 1.0)]
    rings = []
    for k, z in enumerate(zs):
        ring = []
        for x, y, shade in ((x0, -.07, .5), (x0, top - .026, .62), (x0 + .018, top, 1.06), (x1 - .018, top, .92), (x1, top - .026, .62), (x1, -.07, .5)):
            ring.append(p.v(*at(x + jit(.004), y, z)))
            c = tint(tuple(min(1, q * shade) for q in base), .05)
            green = (wet[k > 1] * (1.0 if k in (0, 3) else .22)) * (.12 if new else 1)
            p.col.append((*mix(c, mix(MOSS, MOSS_LIT, rng.random()), green), 0.0))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(6):
            j = (i + 1) % 6
            p.faces.append(((a[i], a[j], b[j], b[i]), ((0, 0),) * 4))
    p.faces += [(tuple(reversed(rings[0])), ((0, 0),) * 6), (tuple(rings[-1]), ((0, 0),) * 6)]


def bridge_willow():
    cuts = [-3.0]
    for _ in range(24):
        cuts.append(cuts[-1] + rng.uniform(.22, .28))
    k = 6 / (cuts[-1] + 3)
    cuts = [-3 + (c + 3) * k for c in cuts]
    for i in range(24):
        plank(cuts[i] + .005, cuts[i + 1] - .005, i in (8, 17))
    for z in (-1.55, -.52, .52, 1.55):
        pole("carrier", wobble(at(-3.05, -.18, z), at(3.05, -.18, z), 2, .01), .11, 8)
    for s in (1, -1):
        for z in (1.35, -1.35):
            pole("post", [at(s * 3.02, -2.80, z), at(s * 3.02, -.45, z)], .15, 8, .08)
        pole("beam", [at(s * 2.96, -.39, -1.9), at(s * 2.96, -.39, 1.9)], .10, 8)
    # north rail, its middle gone
    wood = mossy(GREY, GREYDARK, .5)
    for x, y in ((-2.80, 1.06), (-1.78, 1.0), (-.78, 1.10), (.92, 1.02), (2.80, 1.08)):
        a, b = jit(.06), jit(.05)
        tube("rail_post", [at(x, -.36, -1.95), at(x + a, .35, -1.95 + b), at(x - a * .6, .72, -1.95 - b), at(x + a * .4, y, -1.95)], [.072, .066, .056, .05], 6, wood, rough=.06)
    green = mossy(GREY, GREYDARK, 1.05)
    tube("rail_pole", [at(-2.98, .91, -1.94), at(-2.2, .87, -1.99), at(-1.3, .90, -1.93), at(-.74, .88, -1.96), at(-.55, .86, -1.95)], [.058, .062, .057, .05, .02], 7, green, rough=.08)
    tube("rail_pole", [at(.80, .86, -1.95), at(1.0, .88, -1.96), at(1.9, .86, -1.92), at(2.98, .91, -1.95)], [.02, .05, .058, .052], 7, green, rough=.08)
    # the broken length hangs from its tie outside the deck
    tube("rail_pole", [at(-.72, .80, -2.09), at(-.45, .20, -2.13), at(-.20, -.42, -2.12), at(-.10, -.66, -2.11)], [.03, .05, .052, .02], 6, green, rough=.08)
    for x in (-2.80, -1.78, -.78, .92, 2.80):
        lathe("tie", at(x, .80, -1.95), [(.082, 0, None), (.072, .17, None)], tint(ROPE), 6)
    willow_trunk()
    willow_roots()
    cloths = [RED, PLAIN, RED, PLAIN, PLAIN, RED, PLAIN, RED]
    for i, (x, h, lean, twigs, wet) in enumerate(((-4.75, 2.7, -.35, 8, False), (-3.75, 3.3, -.15, 10, True), (-2.65, 3.6, .10, 11, True), (-1.62, 2.9, -.05, 9, False),
                                                  (1.62, 3.1, .05, 9, False), (2.60, 3.55, -.10, 10, True), (3.55, 3.2, .20, 10, True), (4.35, 2.5, .30, 7, False))):
        pts = shoot(x, h, lean, twigs, wet)
        t = rng.uniform(.1, .7)
        tied(pts[2].lerp(pts[3], t), .062, cloths[i], rng.uniform(.42, .62))
    p = greens()
    for x, off, size in ((-5.2, .2, .46), (-3.2, .10, .42), (-.85, 0, .46), (3.1, .10, .44)):  # off = toward the deck
        q, r = trunk_at(x)
        fern(p, q + Vector((0, off, math.sqrt(r * r - off * off) - .02)), 3, size)
    p = greens(False)
    for x, z, w in ((-4.2, 2.7, .30), (-2.2, 2.6, .34), (-.2, 2.7, .38), (1.0, 2.62, .26), (2.1, 2.7, .32), (3.95, 2.6, .30)):
        q, r = trunk_at(x)
        cap(p, at(x, q.z + r * .90, z), (w, .22, .13))
    for x, y in ((-2.05, .30), (-1.80, .40), (-1.93, .20), (.62, .36), (.85, .27), (2.42, .24), (2.62, .35)):  # shelf fungus over the deck
        q, r = trunk_at(x)
        w = rng.uniform(.10, .15)
        cap(p, at(x, y, -q.y - math.sqrt(r * r - (y - q.z) ** 2) + .02), (w, w * .8, .05), (.66, .47, .27), (.86, .74, .52))
    low = [v for p in parts if p.mat == CLOTH for v in p.verts if abs(v.x) < 3 and abs(v.y) < 2.03 and v.z < 3.3]
    assert not low, "%d points hang over the deck, e.g. %s" % (len(low), low[0])


# --- the turf bridge

def turf(x, z):
    """Height and colour of the earth at (x, z)."""
    a = abs(z)
    end = max(0.0, (abs(x) - 2.6) / .5)
    lumps = .026 * math.sin(x * 2.3 + z * 1.7) + .022 * math.sin(x * 5.1 - z * 3.3 + 1)
    edge = .80 + .10 * math.sin(x * 1.9 + (2 if z > 0 else 0)) + .05 * math.sin(x * 4.7)
    grass = min(1.0, max(0.0, (a - edge + .12) / .34))
    y = -.012 + lumps * .25 + grass * (.085 + lumps)
    y = min(y, .12)
    if a > 1.6:
        y -= .30 * ((a - 1.6) / .55) ** 2.2
    return y * (1 - end) - .045 * end, grass


def bridge_turf():
    for z in (-1.6, -.8, 0, .8, 1.6):
        pole("carrier", wobble(at(-3.05, -.39, z), at(3.05, -.39, z), 3, .01), .11, 8)
    for k in range(30):
        x, r = -2.92 + 5.84 * k / 29 + jit(.03), rng.uniform(.035, .055)
        pole("cross_pole", wobble(at(x, -.245, -2.12 + jit(.13)), at(x + jit(.05), -.245, 2.12 + jit(.13)), 1, 0), r, 5)
    # earth
    nx, zs = 21, [-1, -.93, -.80, -.62, -.47, -.36, -.18, .05, .22, .36, .47, .62, .80, .93, 1]
    p = Part("turf", GOODS)
    p.col, rings = [], []
    for k in range(nx + 1):
        x = -3.10 + 6.20 * k / nx
        reach = [2.06 + .09 * math.sin(x * 2.7 + s) + jit(.05) for s in (0, 2.4)]
        ring = []
        for f in zs:
            z = f * reach[f > 0]
            y, grass = turf(x, z)
            y += jit(.010)
            ring.append(p.v(*at(x + (jit(.04) if 0 < k < nx else 0), min(y, .12), z)))
            brown = mix(PATH, PATH_LIT, .5 + .5 * math.sin(x * 3 + z * 5) + jit(.3))
            c = mix(brown, mix(MOSS, MOSS_LIT, .45 + jit(.45)), grass + jit(.08))
            p.col.append((*(mix(c, EARTH, .75) if abs(f) == 1 else c), 0.0))
        for f in (.985, .3, -.3, -.985):
            ring.append(p.v(*at(x, -.235, f * reach[f > 0] * .97)))
            p.col.append((*tint(EARTH, .2), 0.0))
        rings.append(ring)
    m = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(m):
            j = (i + 1) % m
            p.faces.append(((a[i], a[j], b[j], b[i]), ((0, 0),) * 4))
    p.faces += [(tuple(reversed(rings[0])), ((0, 0),) * m), (tuple(rings[-1]), ((0, 0),) * m)]
    # brushwood under the earth, its tips sticking out
    p = greens(False)
    for s in (1, -1):
        for k in range(42):
            x = -2.95 + 5.9 * k / 41 + jit(.05)
            out = Vector((jit(.5), -s, -rng.uniform(.10, .55))).normalized() * rng.uniform(.30, .52)
            leaf(p, at(x, -.19 + jit(.03), s * 1.86), out, Vector((.028, 0, .012)), tint(rng.choice(((.36, .26, .16), (.25, .18, .12), (.44, .35, .20))), .1), 0, 0, .3)
    door_patch()
    # south kerb, half buried
    tube("kerb_log", [at(x, .05 + jit(.03), 1.72 + .10 * math.sin(x * 1.7)) for x in (-2.55, -1.6, -.6, .5, 1.5, 2.45)], [.085, .135, .11, .13, .105, .075], 8, mossy(GREY, GREYDARK, .35), rough=.06)
    # grass and flowers
    p = greens()
    for k in range(84):
        s = -1 if k % 2 else 1
        x, a = rng.uniform(-2.95, 2.95), rng.uniform(1.0, 2.0)
        if k % 3 == 0:
            a = rng.uniform(1.85, 2.08)  # over the edge
        y, _g = turf(x, s * a)
        tuft(p, at(x, y - .02, s * a), 5, rng.uniform(.16, .34), rng.choice((MOSS_LIT, (.42, .47, .16), (.30, .40, .13), (.46, .48, .20))))
    for k in range(9):  # flowers in drifts
        s = -1 if k % 2 else 1
        x0, a0, c = -2.5 + 5.0 * (k + .5) / 9 + jit(.2), rng.uniform(1.15, 1.75), ((.88, .84, .72), (.86, .68, .18), (.60, .48, .72))[k % 3]
        for _ in range(6):
            x, a = x0 + jit(.26), s * (a0 + jit(.2))
            q = at(x, turf(x, a)[0] + rng.uniform(.09, .20), a)
            stem(p, [q - UP * .2, q], .008, FERN, [0, .15])
            f = rng.uniform(0, TAU)
            for g in (0, TAU / 4):
                leaf(p, q - flat(f + g) * .06 + UP * jit(.01), flat(f + g) * .12, flat(f + g + TAU / 4) * .03, tint(c, .06), .15, .15, .5)
    hop_edges()
    north_branch()


def door_patch():
    """A house door laid over a hole in the path, one dark corner of the hole still showing."""
    first = len(parts)
    slab("dark", -.86, .80, -.06, -.004, -.50, .47, (.07, .055, .04))
    for k in range(4):
        w = .86 / 4
        board("door_board", -.76 + jit(.02), .76 + jit(.02), -.43 + w * k + .004, -.43 + w * (k + 1) - .004, -.03, .016 - rng.uniform(0, .006), "x", band=small.DOOR_BAND)
    for x in (-.52, .50):
        shift(lambda: board("door_batten", -.41, .41, -.045, .045, .010, .040, "x"), x, 0, 0, 1)
    for x in (-.84, .84):  # the pivots it once swung on
        pole("pivot", [(x * .88, -.36, -.004), (x * 1.09, -.36, -.004)], .03, 6)
    board("bolt", .10, .48, .12, .20, .012, .050, "x")
    turn = math.radians(7)
    for p in parts[first:]:
        p.verts = [Vector((v.x * math.cos(turn) - v.y * math.sin(turn) + .75, v.x * math.sin(turn) + v.y * math.cos(turn) - .06, v.z)) for v in p.verts]


HOP = [(.24, .32, .13), (.30, .37, .15), (.20, .28, .12)]


def hop_leaf(p, q, down, size, a0):
    """Three pointed lobes, hung from q."""
    side = down.cross(UP if abs(down.z) < .9 else Vector((1, 0, 0))).normalized()
    side = (side + Vector((jit(.5), jit(.5), jit(.2)))).normalized()
    c = tint(rng.choice(HOP), .12)
    leaf(p, q, down * size, side * size * .24, c, a0, a0 + .1, .45)
    for s in (1, -1):
        leaf(p, q, (down * .55 + side * s * .62) * size, (down * .6 - side * s * .5) * size * .20, c, a0, a0 + .08, .5)


def vine(p, pts, every, size, a0, a1, cones=0.0):
    n = len(pts) - 1
    al = [a0 + (a1 - a0) * (k / n) ** 1.3 for k in range(n + 1)]
    stem(p, pts, .014, (.30, .30, .13), al)
    for k in range(n):
        d = pts[k + 1] - pts[k]
        for i in range(max(1, round(d.length / every))):
            t = (i + rng.random()) / max(1, round(d.length / every))
            q = pts[k] + d * t
            down = (flat(rng.uniform(0, TAU)) * .7 - UP * .7).normalized()
            hop_leaf(p, q, down, size * rng.uniform(.75, 1.2), al[k])
            if rng.random() < cones:
                leaf(p, q, -UP * .11, flat(rng.uniform(0, TAU)) * .035, (.62, .66, .34), al[k], al[k], .4)


def hop_edges():
    p = greens()
    for s in (1, -1):
        for k in range(15):
            x = -2.9 + 5.8 * k / 14 + jit(.12)
            long = rng.uniform(1.2, 2.15) if abs(x) > 2.25 else rng.uniform(.22, .55)
            q = at(x, -.02, s * 1.98)
            out = Vector((jit(.1), -s * .20, 0))
            pts = [q, q + out - UP * .16] + [q + out * 1.15 + Vector((jit(.06), jit(.04), -.16 - long * t)) for t in ((.33, .66, 1) if long > 1 else (1,))]
            if k % 3 == 1 and long < 1:  # bare roots between the leaves
                for _ in range(3):
                    leaf(p, q + Vector((jit(.12), 0, -.12)), out + Vector((jit(.12), 0, -long)), Vector((.022, 0, 0)), tint((.34, .24, .15), .15), 0, .2, .3)
            else:
                vine(p, pts, .18, .23, 0, .5 if long > 1 else .2)


def north_branch():
    wood = mossy(BARK, FURROW, .55)
    for x, y in ((-2.72, .84), (-.98, .80), (.86, .86), (2.70, .82)):
        a = jit(.05)
        tube("fork_post", [at(x, -.42, -1.97), at(x + a, .30, -1.99), at(x, y - .06, -1.97)], [.085, .07, .062], 7, wood, rough=.06)
        for s in (1, -1):  # the fork is across the rail, so it lies in it
            tube("fork", [at(x, y - .12, -1.97), at(x + jit(.02), y + .06, -1.97 + s * .085), at(x + jit(.03), y + .22, -1.97 + s * .12)], [.05, .04, .022], 4, wood, rough=.06)
    ys = [(-3.02, .86), (-2.72, .89), (-2.0, .98), (-1.4, .86), (-.98, .86), (-.2, .78), (.4, .90), (.86, .92), (1.6, 1.0), (2.2, .86), (2.70, .88), (3.0, .95)]
    pts = [at(x, y, -1.97 + .045 * math.sin(x * 2.1)) for x, y in ys]
    tube("branch", pts, [.072 - .0035 * k + (.012 if k in (2, 8) else 0) for k in range(12)], 7, wood, rough=.08)
    for x, y, dx, dy in ((-1.9, .98, .22, .22), (.45, .90, -.2, .18), (1.65, 1.0, .28, .2)):
        tube("twig", [at(x, y, -1.97), at(x + dx * .6, y + dy * .5, -2.02), at(x + dx, y + dy, -2.10)], [.036, .026, .010], 5, wood)
    p = greens()
    for a, b in ((-3.0, -.55), (.55, 3.0)):  # hop wound along it
        n = 9
        path = [at(a + (b - a) * k / n, .92 + .06 * math.sin(k * 2.2), -1.97 + .08 * math.cos(k * 2.2)) for k in range(n + 1)]
        vine(p, path, .13, .21, .02, .06, .35)
    for x, long in ((-2.6, .75), (-2.05, .5), (-1.2, .62), (1.0, .55), (1.75, .7), (2.35, .5), (2.85, .8)):
        q = at(x, .90, -2.06)
        vine(p, [q, q + Vector((jit(.05), .05, -long * .5)), q + Vector((jit(.08), .06, -long))], .13, .16, .05, .35, .4)
    for x in (-2.72, .86):  # and climbing two of the posts
        vine(p, [at(x + .09 * math.cos(k * 1.7), .02 + .17 * k, -1.98 + .09 * math.sin(k * 1.7)) for k in range(6)], .13, .15, 0, .05)


PIECES = {"bridge_willow": bridge_willow, "bridge_turf": bridge_turf}

if __name__ == "__main__":
    run(PIECES, 3100)
