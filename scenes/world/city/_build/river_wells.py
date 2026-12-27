"""The two wells by the river: the broken boat on River Row and the dyers' roof on the west bank (COMMON_RING_DRESSING.md, Study 3).

    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/river_wells.py [well_boat|well_dyers]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: E402,F403

MOSS, SEDGE, BROWN = (0.21, 0.24, 0.10), (0.34, 0.39, 0.16), (0.25, 0.175, 0.10)
NET, FRESH = (0.33, 0.28, 0.20), (0.47, 0.37, 0.26)


# --- shared

def leaves():
    p = Part("leaves", CLOTH)
    p.col, p.open = [], True
    return p


def blade(p, root, tip, wide, col, swing=.3, droop=.12):
    """A pointed leaf from root to tip: a quad and a point."""
    a, b = Vector(root), Vector(tip)
    s = (b - a).cross(Vector((jit(1), jit(1), .2))).normalized() * wide / 2
    m = a.lerp(b, .55) + Vector((0, 0, droop * (b - a).length))
    ids = [p.v(*q) for q in (a - s * .5, a + s * .5, m + s, m - s, b)]
    c = tint(col, .2)
    p.col += [(*(q * k for q in c), swing * t) for k, t in ((.65, 0), (.65, 0), (1, .4), (1, .4), (1.15, 1))]
    p.faces += [((ids[0], ids[1], ids[2], ids[3]), ((0, 0),) * 4), ((ids[3], ids[2], ids[4]), ((0, 0),) * 3)]


def sedge(p, x, y, z, n, h, col=SEDGE, wide=.05):
    for _ in range(n):
        f, r = rng.uniform(0, TAU), rng.uniform(.25, .7)
        k = h * rng.uniform(.6, 1.1)
        blade(p, at(x + .06 * math.cos(f), y, z + .06 * math.sin(f)), at(x + r * k * math.cos(f), y + k * (1.1 - r * .7), z + r * k * math.sin(f)), wide, col)


def leaned(build, foot, top):
    """Builds upright at the origin, then stands it on `foot` leaning towards `top` (Godot positions)."""
    n = len(parts)
    build()
    a = at(*foot)
    turn = Vector((0, 0, 1)).rotation_difference(at(*top) - a)
    for p in parts[n:]:
        p.verts = [a + turn @ v for v in p.verts]


def streamer(top, wide, drop, col, swing, out=(1, 0)):
    a = Vector(top)
    sheet([a + Vector((out[0] * wide * k / 3, out[1] * wide * k / 3, -.05 * k)) for k in range(4)], (0, 0, -drop), [tint(col)], swing, 9, 0, .08)


# --- the broken boat

LEAN = math.tan(math.radians(8))
FRONT = -.24  # Godot x of the bow's edges at the ground


def bow_size(y):
    """Half width, depth and how far the inside is dug, at height y."""
    t = min(1, y / 5.2)
    half = .45 - .325 * max(0, (t - .30) / .70) ** 2.1
    return half, .40 - .16 * t ** 2, max(.012, (.33 - .15 * t ** 2) * min(1, max(0, (4.80 - y) / .5)))


def bow_at(y, across, out):
    """A point of the bow: `out` = metres in front of its edges (towards +x). The tip curls forward."""
    return at(FRONT - y * LEAN + out + .34 * (max(0, y - 3.0) / 2.2) ** 2, y, across)


def bow():
    ys = [-.12, .3, .75, 1.2, 1.7, 2.2, 2.7, 3.2, 3.7, 4.15, 4.5, 4.8, 5.05, 5.2]
    m = 9
    angles = [math.pi * i / (m - 1) for i in range(m)]
    outer, inner = [], []
    for y in ys:
        half, deep, dug = bow_size(y)
        wall = .07 if y < 4.7 else .05
        back = [bow_at(y, -half * math.copysign(abs(math.cos(f)) ** .8, math.cos(f)), -deep * math.sin(f)) for f in angles]
        dig = [bow_at(y, (half - wall) * math.cos(f), -dug * math.sin(f) ** .8 if math.sin(f) > .01 else 0) for f in angles]
        outer.append(back + dig)
        inner.append([bow_at(y, -(half - wall) * math.cos(f), -max(0, dug * max(0, math.sin(f)) ** .8 - .004)) for f in angles])
    across = lambda i: abs((i * .115) % .8 - .4)  # noqa: E731  there and back in the "round" band
    Part("hull", TI).loft(outer, lambda k, _i, j: (ys[k] * .9 + .3, band_v("round", across(j))), lambda _e, i, co: (co.x, band_v("round", across(i))))
    # adze marks: rows of overlapping chips, each row's lower edge standing proud of the row below
    p = Part("adze", GOODS)
    p.col = []
    y, rows, q3 = .35, [], ((0, 0),) * 3
    while y < 4.6:
        rows.append((y, min(4.66, y + rng.uniform(.27, .40))))
        y = rows[-1][1]
    for low, top in rows:
        cut = []
        for i in range(7):
            f = math.pi * (.05 + .90 * i / 6)
            wave = jit(.045) if 0 < i < 6 else 0
            for h, out in ((low - .03 + wave, .045), (top + .06, .006), (low - .03 + wave, -.02)):
                half, _d, dug = bow_size(h)
                cut.append(p.v(*bow_at(h, -(half - .065) * math.cos(f), -dug * math.sin(f) ** .8 + out)))
                wet = min(1, max(0, (h - .5) / 1.3))
                k = (1.2, 1.05, .88, .78, .88, 1.05, 1.2)[i] * (1.2 if out > .04 else .85)  # darker down the middle, so it looks deep
                p.col.append((*tint([(u * (1 - wet) + v * wet) * k for u, v in zip((.17, .15, .08), FRESH)], .10), 0.0))
        for i in range(6):
            for a, b in ((0, 1), (1, 2), (2, 0)):
                p.faces.append(((cut[i * 3 + a], cut[i * 3 + b], cut[i * 3 + 3 + b], cut[i * 3 + 3 + a]), ((0, 0),) * 4))
        p.faces += [(tuple(cut[:3]), q3), (tuple(cut[-3:]), q3)]
    for y in (1.35, 3.55):  # ribs left standing in the dug-out
        half, _d, dug = bow_size(y)
        pts = [bow_at(y, -(half - .05) * math.cos(f), -dug * math.sin(f) ** .8 + .03) for f in [math.pi * k / 6 for k in range(7)]]
        pole("rib", pts, .05, 6)
    half = bow_size(2.45)[0]  # the seat
    pole("seat", [bow_at(2.45, -half - .06, -.05), bow_at(2.47, half + .06, -.05)], .06, 7)


def stern():
    """The other half: a broad horseshoe that closes the well's mouth, its edges against the bow."""
    m = 15
    rings = []
    for y in (-.45, .3, .74):
        out, inn = [], []
        for i in range(m):
            f = math.pi * i / (m - 1)
            c, s = math.copysign(abs(math.cos(f)) ** .62, math.cos(f)), max(0, math.sin(f)) ** .62
            top = y + (.10 * s ** 3 + jit(.012) if y > .7 else 0)
            out.append(at(FRONT + .02 + (.80 + .02 * y) * s, top, -.80 * c))
            inn.append(at(FRONT + .02 + .70 * s, top, -.70 * c))
        rings.append(out + inn[::-1])
    across = lambda i: abs((i * .17) % .8 - .4)  # noqa: E731
    Part("hull", TI).loft(rings, lambda k, _i, j: (.6 * k, band_v("round", across(j))), lambda _e, i, co: (co.y, band_v("board6", .03 + .1 * (i >= m))))
    for s in (1, -1):
        for k in range(2):
            z = s * (.50 + .15 * k)
            board("patch_board", FRONT - .05, FRONT + .01, -z - .078, -z + .078, -.45, .80 - .10 * k + jit(.03), band=small.DOOR_BAND if s > 0 and k else None)


def wrap(y):
    """Rope through a hole in the bow's side, round its edge and the mast beside it."""
    half = bow_size(y)[0]
    for k in range(2):
        pts, outs = [], []
        for q in range(8):
            f = TAU * q / 7
            pts.append(bow_at(y + .11 * k + .03 * math.cos(f), half + .05 + .16 * math.cos(f), -.10 + .15 * math.sin(f)))
            outs.append((math.sin(f), -math.cos(f), 0))
        rope("mooring", pts, outs, .10, .03)


def net(top, bottom, n, m):
    """Diamond mesh between two edges (functions of 0..1), in strips broad enough to be seen."""
    p = leaves()
    node = {}
    for a in range(m + 1):
        for i in range(n + 1):
            t = a / m
            q = Vector(top(i / n)).lerp(Vector(bottom(i / n)), t)
            q += Vector((.16 * math.sin(i * 2.1) * t, jit(.03) * t, 0))
            node[a, i] = q, t
    def strand(one, two, wide):
        (q, t), (r, u) = node[one], node[two]
        s = Vector((1, .3, 0)).cross(r - q).normalized() * wide / 2
        ids = [p.v(*k) for k in (q - s, q + s, r + s, r - s)]
        p.col += [(*NET, 1.2 * t)] * 2 + [(*NET, 1.2 * u)] * 2
        p.faces.append((tuple(ids), ((0, 0),) * 4))
    for a in range(m):
        for i in range(n + 1):
            for j in (i - 1, i + 1):
                if (a + i) % 2 == 0 and 0 <= j <= n:
                    strand((a, i), (a + 1, j), .042)
        strand((a, 0), (a + 1, 0), .06)
        strand((a, n), (a + 1, n), .06)
    for i in range(n):
        strand((m, i), (m, i + 1), .06)
    for i in range(0, n + 1, 2):  # sinkers on the foot rope
        q = node[m, i][0]
        blade(p, q, q - Vector((0, 0, .24)), .15, (.33, .31, .28), 0, 0)
        p.col[-5:] = [(*c[:3], 1.2) for c in p.col[-5:]]


def fish_trap():
    rows, c = [], (.42, .33, .20)
    for k in range(8):
        r = .24 - .021 * k
        rows += [(r, .13 * k, tuple(q * (.62 if k % 2 else 1.1) for q in c)), (r + .012, .13 * k + .02, None)]
    lathe("trap", (0, 0, 0), [(.13, .09, SOOT), (.20, .0, None)] + rows + [(.045, 1.02, SOOT), (.10, 1.14, None)], c, 10)
    ring_of_rope((0, 0, .02), .25, .03)


def paddle():
    pole("shaft", wobble((0, 0, .5), (0, 0, 2.05), 3, .012), .03, 6)
    outline = [(-.03, .62), (-.11, .48), (-.13, .22), (-.07, .02), (0, -.04), (.07, .02), (.13, .22), (.11, .48), (.03, .62)]
    Part("paddle", TI).loft([[(y, x, z) for x, z in outline] for y in (-.018, .018)], lambda i, _e, j: (outline[j % 9][1], band_v("board6", .13 + outline[j % 9][0])),
                            lambda _e, _i, co: (co.z, band_v("board6", .13 + co.y)))


def well_boat():
    bow()
    stern()
    w = lathe("water", (0, 0, .30), [(1, 0, None), (1, .04, None)], BROWN, 14)
    w.verts = [Vector((.08 + v.x * .50, v.y * .64, v.z)) for v in w.verts]
    mast = [at(-.34, -.1, .56), at(-.62, 1.9, .55), at(-.86, 3.8, .47), at(-1.08, 5.4, .32), at(-1.30, 7.0, .24), at(-1.34, 8.55, .22)]
    pole("mast", mast, .075, 8, .5)
    for y in (1.15, 2.85, 4.2):
        wrap(y)
    foot, end = Vector(at(-1.08, 5.35, .32)), Vector(at(-.70, 7.35, 2.05))
    pole("gaff", wobble(foot - (end - foot) * .10, end, 4, .02), .05, 7, .4)
    line(at(-1.34, 8.3, .22), end - (end - foot) * .08, .05, .02, .1, 5)
    low, far = at(-.80, 3.0, .75), at(-.45, 4.3, 2.0)
    net(lambda t: foot.lerp(end, .06 + .90 * t), lambda t: low.lerp(far, t), 6, 8)
    streamer(at(-1.33, 8.45, .22), .42, 2.9, YELLOW, 1.7, (.6, .8))
    streamer(at(-1.30, 7.5, .24), .32, 1.7, (.80, .62, .24), 1.7, (.8, -.6))
    for z, y, x in ((-.30, 2.9, -1.75), (.36, 2.3, -1.6)):  # props behind
        pole("prop", wobble(at(x, -.15, z * 1.6), bow_at(y, z, -.28), 4, .02), .06, 7, .15)
    leaned(paddle, (-.30, .03, -1.02), (-.60, 1.95, -.47))
    leaned(paddle, (-.62, .02, -1.12), (-.82, 1.90, -.39))
    leaned(fish_trap, (.30, .24, 1.06), (.71, .13, 1.97))
    g = leaves()
    for x, z, n, h in ((-.66, -.62, 13, .85), (-.85, -.15, 9, .6), (-.72, .78, 12, .75), (.15, -1.02, 9, .5), (.86, .45, 8, .45), (-.35, 1.0, 8, .5)):
        sedge(g, x, -.02, z, n, h, SEDGE, .06)
    for f in (.35, .62, .95, 2.05, 2.4):  # moss in cushions sunk into the rim
        c = at(FRONT + .02 + .75 * math.sin(f) ** .62, .735 + .10 * math.sin(f) ** 1.9, -.75 * math.copysign(abs(math.cos(f)) ** .62, math.cos(f)))
        lump("moss", c, [rng.uniform(.075, .11), rng.uniform(.075, .11), .06], tint(MOSS, .25))
    lump("moss", bow_at(5.17, 0, -.10), (.13, .13, .07), MOSS)
    for x, z, size in ((-.82, -.40, .17), (-.80, .36, .20), (.62, .30, .15), (.50, -.66, .13)):  # and round its foot
        lump("moss", at(x, .04, z), (size, size * .8, size * .5), tint(MOSS, .25))


# --- the dyers' roof

def warp(v):
    """The roof's crookedness, for everything above the posts: the front right corner sinks, the ridge sags and slides sideways."""
    s, f, up = v.x / 1.6, -v.y / 1.4, max(0, v.z - 2.4) / 2.1
    return Vector((v.x - .20 * up, v.y + .06 * up * s, v.z - .09 * s - .05 * f - .09 * s * f - .17 * up * (1 - s * s)))


def well_dyers():
    kerb(.62, .72)
    board("door", -.60, .60, -.735, -.675, .03, .76, "x", band=small.DOOR_BAND)  # a house door on its side: planks lie, battens stand
    for x in (-.40, .40):
        board("door_batten", x - .055, x + .055, -.775, -.73, .05, .74)
    dark(.10, .24, .34, .44, .73, .745)
    pole("bolt", [at(-.06, .39, .79), at(.10, .39, .79)], .03, 6)
    tops = {}
    for sx in (1, -1):
        for sz in (1, -1):
            top = warp(at(sx * 1.22, 2.62, sz * .95))
            tops[sx, sz] = top
            pole("post", [at(sx * 1.25, -.12, sz), at(sx * 1.25 + jit(.07), .9, sz + jit(.06)), at(sx * 1.24 + jit(.07), 1.75, sz * .98 + jit(.06)), top], .085, 8, .2)
    first = len(parts)
    for z in (.95, -.95):
        pole("beam", wobble(at(-1.62, 2.62, z), at(1.62, 2.62, z), 4, .02), .07, 7)
    for x in (-1.22, 1.22):
        pole("beam", wobble(at(x, 2.70, -1.2), at(x, 2.70, 1.2), 3, .02), .055, 7)
        pole("king", [at(x, 2.7, 0), at(x, 4.15, 0)], .05, 6)

    def roof():
        gable_thatch(1.40, 2.77, 4.42, 1.52, 1.66, .34, 4, 18, .95, 2.72)
    shift(roof, turn=1)
    p = Part("turf", GOODS)  # earth and grass along the ridge
    p.col = []
    rings, n = [], 14
    for i in range(n):
        x, r = -1.60 + 3.20 * i / (n - 1), rng.uniform(.15, .22) * (.45 if i in (0, n - 1) else 1)
        ring = []
        for k in range(8):
            f, q = TAU * k / 8, r * rng.uniform(.8, 1.2)
            ring.append(p.v(*at(x + jit(.04), 4.40 + q * .8 * math.sin(f), q * 1.55 * math.cos(f))))
            p.col.append((*tint(MOSS if math.sin(f) > .1 else (.17, .13, .08), .3), 0.0))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(8):
            j = (k + 1) % 8
            p.faces.append(((a[k], a[j], b[j], b[k]), ((0, 0),) * 4))
    p.faces += [(tuple(rings[0]), ((0, 0),) * 8), (tuple(rings[-1]), ((0, 0),) * 8)]
    for x in (-1.25, -.2, .95):
        rope("ridge_tie", [at(x, 3.92, .47), at(x, 4.44, .33), at(x, 4.64, 0), at(x, 4.44, -.33), at(x, 3.92, -.47)], [(0, -1, .5), (0, -1, 1), (0, 0, 1), (0, 1, 1), (0, 1, .5)], .07, .025)
    g = leaves()
    for k in range(15):
        sedge(g, -1.5 + 3.0 * k / 14 + jit(.08), 4.48, jit(.10), 6, rng.uniform(.35, .75), SEDGE if k % 3 else (.52, .47, .20), .06)
    for k in range(60):  # long grass falling over both sides
        x, s = rng.uniform(-1.58, 1.58), 1 if k % 2 else -1
        root = at(x, 4.46, s * .14)
        blade(g, root, root + at(jit(.12), -rng.uniform(.12, .36), s * rng.uniform(.26, .42)), .075, SEDGE if k % 4 else (.50, .45, .19), .15, .35)
    for q in parts[first:]:
        q.verts = [warp(v) for v in q.verts]
    corner = warp(at(1.40, 2.68, 1.13))
    pole("prop", wobble(at(1.72, -.15, 1.46), corner, 4, .03), .06, 7, .1)
    a, b = at(-1.30, 2.40, 1.12), at(1.25, 2.27, 1.12)
    pole("drying_pole", wobble(a, b, 4, .015), .04, 7)
    for k in range(5):
        q = a.lerp(b, (k + .75 + jit(.12)) / 5.5)
        sheet([q + Vector((.30 * (i / 3 - .5), -.045, .03)) for i in range(4)], (0, 0, -rng.uniform(.85, 1.15)), [tint(RED, .15)], .8, 6)
    tub(at(-1.72, 0, 1.05), .62, .46, (.48, .06, .05), -.02, (.36, .26, .16))
    tub(at(-1.95, 0, .28), .54, .42, YELLOW, -.02, (.36, .26, .16))
    pole("stirrer", [at(-1.62, .25, 1.0), at(-1.35, 1.25, .80)], .025, 6)
    board("bench", -2.10, -1.55, .30, 1.10, .34, .40, "x")
    for z in (-.42, -.98):
        lump("stone", at(-1.82, .15, z), (.20, .12, .19), (.38, .37, .34))
    for k in range(4):
        folded(-1.82 + jit(.03), .395 + .095 * k, -.72 + jit(.03), .40, .46 - .02 * k, .10, PLAIN if k != 2 else (.82, .77, .64))
    pole("mark", [at(2.05, -.2, -.55), at(2.12, 2.6, -.52), at(2.02, 5.6, -.60), at(2.12, 8.55, -.55)], .085, 8, .55)
    pole("arm", [at(2.02, 7.75, -.57), at(2.80, 8.45, -.50)], .035, 6)
    streamer(at(2.12, 7.92, -.56), .34, 3.4, RED, 1.8, (.75, -.66))
    streamer(at(2.55, 8.24, -.52), .28, 2.7, (.70, .15, .09), 1.8, (.70, .71))
    for f in (.3, 1.2, 2.4):
        lump("stone", at(2.05 + .2 * math.cos(f * 2), .03, -.55 + .2 * math.sin(f * 2)), (.14, .13, .10), (.38, .37, .34))


def folded(x, y, z, wide, deep, h, col):
    """A folded length of cloth: soft folds to the front (+z) and back, its layers showing at the sides."""
    p = Part("folded", GOODS)
    p.col, rings, n = [], [], 10
    for side in (-1, -.92, .92, 1):
        k = .82 if abs(side) == 1 else 1
        ring = []
        for i in range(n):
            f = TAU * (i + .5) / n
            c, s = math.copysign(abs(math.cos(f)) ** .35, math.cos(f)), math.copysign(abs(math.sin(f)) ** .7, math.sin(f))
            ring.append(p.v(*at(x + side * wide / 2, y + h / 2 + h / 2 * k * s + jit(.004), z + deep / 2 * (.96 if k < 1 else 1) * c)))
            p.col.append((*tint([q * (.66 if k < 1 else 1) for q in col], .06), 0.0))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            p.faces.append(((a[i], a[j], b[j], b[i]), ((0, 0),) * 4))
    p.faces += [(tuple(rings[0]), ((0, 0),) * n), (tuple(rings[-1]), ((0, 0),) * n)]


PIECES = {"well_boat": well_boat, "well_dyers": well_dyers}

if __name__ == "__main__":
    run(PIECES, 3400)
