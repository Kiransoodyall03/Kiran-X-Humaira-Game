"""Three small fisher houses, 4 x 4 m, standing half over the river: tidy boards, a great net, patched reed.

    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/river_homes.py [piece ...]

Origin at street level; the river bed is at y -2.7. Both faces are written as a front (+z); the river's is then turned to the back,
so its x runs to the viewer's right.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: E402,F403

SLIME, WET, TAR, WORN = (.14, .18, .085), (.21, .26, .11), (.150, .122, .105), (.27, .24, .21)
GLOW = (.62, .23, .05)
NET, NEWREED = (.31, .21, .125), (.64, .54, .34)
SILVER, PALEWOOD = (.60, .61, .58), (.60, .49, .33)
STRAW = ((.50, .43, .30), (.40, .34, .24), (.60, .50, .30))
REEDS = ((.40, .45, .17), (.31, .39, .15), (.52, .50, .22))


def bar(a, b, r=.032, n=2, w=.015, sides=4):
    """A thin crooked stick; kit.rail with fewer triangles."""
    rail(a, b, r, n, w, sides)


def upright(x, z, r, y0, y1, n=1, sides=5):
    pole("post", wobble(at(x, y0, z), at(x, y1, z), n, .02), r, sides, .1)


def pot(base, w, h, col=None):
    """kit.jar with fewer triangles."""
    c, r = tint(col or rng.choice((CLAY, DARKCLAY, PALECLAY)), .1), w / 2
    lathe("jar", base, [(r * .5, 0, None), (r, h * .5, None), (r * .52, h * .86, tuple(q * .6 for q in c)), (r * .74, h, None), (r * .4, h * .9, SOOT)], c, 7)


def under(x):
    """Height of the thatch's underside at x."""
    return 4.1 - .694 * abs(x) - .365


# --- under the floor

def hull(half=1.82):
    """Tarred boards from the river bed to the floor: one closed shell, each board set back a little differently."""
    p = Part("hull", GOODS)
    p.col = []
    outline = []
    corners = [(half, -half), (half, half), (-half, half), (-half, -half)]
    for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
        a, b = Vector((ax, ay, 0)), Vector((bx, by, 0))
        d = (b - a).normalized()
        out = Vector((d.y, -d.x, 0))
        n = 9 if ay > 0 and by > 0 else 1 if ay < 0 and by < 0 else 4
        for k in range(n):
            back, col, line_, green = out * (rng.uniform(-.08, 0) if 0 < k < n - 1 else 0), tint(mix(TAR, WORN, .75), .40), rng.uniform(-.16, .16), rng.random() < .3
            for e in (.0, .95):
                outline.append((a.lerp(b, (k + e) / n) + back, col, line_, green))
            if k < n - 1:  # a dark joint
                outline.append((a.lerp(b, (k + .975) / n) - out * .13, SOOT, 0, False))
    rings = []
    for y in (-2.75, -2.15, -1.7, .06):
        ring = []
        for q, col, line_, green in outline:
            ring.append(p.v(q.x, q.y, y + (line_ if y == -2.15 else 0)))
            c = {-2.75: SLIME, -2.15: mix(WET, col, .4), -1.7: mix(col, SLIME, .3) if green else col, .06: mix(col, WORN, .5)}[y]
            p.col.append((*c, 0.0))
        rings.append(ring)
    m = len(outline)
    for a, b in zip(rings, rings[1:]):
        for k in range(m):
            j = (k + 1) % m
            p.faces.append(((a[k], a[j], b[j], b[k]), ((0, 0),) * 4))
    p.faces += [(tuple(reversed(rings[0])), ((0, 0),) * m), (tuple(rings[-1]), ((0, 0),) * m)]


def pile(x, z, r=.12, top=-.01):
    """A crooked post in the water, green to the waterline."""
    p = Part("pile", GOODS)
    p.col, rings = [], []
    lx, lz = jit(.05), jit(.05)
    for y, wide, c in ((-2.78, 1.12, SLIME), (-1.92, 1.05, WET), (-1.62, 1.0, WORN), (top, .9, (.47, .44, .39))):
        bend = math.sin(math.pi * (y + 2.78) / (top + 2.78))
        turn, ring = .4, []
        for k in range(6):
            ring.append(p.v(*(at(x + lx * bend, y, z + lz * bend) + Vector((math.cos(TAU * k / 6 + turn), math.sin(TAU * k / 6 + turn), 0)) * r * wide)))
            p.col.append((*tint(c, .10), 0.0))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(6):
            j = (k + 1) % 6
            p.faces.append(((a[k], a[j], b[j], b[k]), ((0, 0),) * 4))
    p.faces += [(tuple(reversed(rings[0])), ((0, 0),) * 6), (tuple(rings[-1]), ((0, 0),) * 6)]


def stilts(ropes):
    for x in (-1.93, -.62, .68, 1.93):
        pile(x, -1.95, .13 if abs(x) > 1 else .105)
    for s in (1, -1):
        pile(s * 1.95, -.45, .115)
        bar((s * 1.97, -.08, -2.30), (s * 1.97, -.08, 1.95), .08, 2, .02, 5)
        lash_at(ropes, s * 1.97, .02, -2.06, "x")
        bar((s * 2.05, -1.60, -1.9), (s * 2.05, -.16, -.5), .045)
        bar((s * 2.05, -.16, -1.9), (s * 2.05, -1.45, -.5), .045)
    bar((-2.28, .02, -1.97), (2.28, .04, -1.97), .085, 4, .02, 6)  # floor beams, their ends proud of the corners
    bar((-1.95, -1.55, -2.05), (-.62, -.14, -2.05), .048)
    bar((.62, -.14, -2.05), (1.95, -1.62, -2.05), .048)


# --- the house

def wall(x0, x1, y0, y1, reed):
    """A stretch of the front's wall."""
    if reed:
        grass_panel(x0, x1, -1.97, -1.86, y0, y1, "x")
    else:
        split_wall((x0, -1.95), (x1, -1.95), y0, y1, rough=.03, lean=.008, wide=.27)


def face(door, window, reed):
    """A gable face with a doorway (x0, x1) and maybe a window (x0, x1, y0, y1)."""
    x, top, ropes = -1.95, 2.36, Part("lashings", TI)
    holes = sorted([(*door, .10, 1.78)] + ([window] if window else []))
    for x0, x1, y0, y1 in holes:
        wall(x, x0, .04, top, reed)
        for a, b in ((.04, y0), (y1, top)):
            if b - a < .2:
                continue
            if reed:  # reaches behind its neighbours: the walls lean apart later
                grass_panel(x0 - .1, x1 + .1, -1.94, -1.85, a, b, "x")
            else:
                wall(x0, x1, a, b, reed)
        x = x1
        for e in (x0, x1):
            upright(e, 1.98, .05, y0 - .1, y1 + .08, 1, 5)
        bar((x0 - .16, y1 + .02, 2.0), (x1 + .16, y1 + .02 + jit(.02), 2.0), .055, 1, 0, 6)
    wall(x, 1.95, .04, top, reed)
    m = 9
    for k in range(m):  # gable boards up into the thatch
        a, b = -2.0 + 4.0 * k / m, -2.0 + 4.0 * (k + 1) / m
        h = under(max(abs(a), abs(b))) + .06
        if h > 2.42:
            f = -1.93 + rng.uniform(0, .015)
            if reed:
                continue
            board("gable_board", a + .004, b - .004, f, f + .07, 2.33, h)
    if reed:
        out = [(-1.95, 2.3), (1.95, 2.3), (1.95, 2.42), (0, 3.76), (-1.95, 2.42)]
        Part("gable_grass", TH).loft([[(q, y, z) for q, z in out] for y in (-1.94, -1.82)], lambda k, i, j: (out[j % 5][0] + 2, band_v("gable", 1.18 + .1 * k)), lambda _e, _i, co: (co.x + 2, band_v("gable", 3.75 - co.z)))
    bar((-2.0, -.03, 1.95), (2.0, -.03, 1.95), .085, 1, 0)  # sill
    bar((-2.22, 2.36, 2.02), (2.22, 2.36, 2.02), .06, 3, .015, 6)
    tri = [(-.24, 3.02), (.24, 3.02), (0, 3.36)]  # smoke hole
    Part("smoke_dark", TI).loft([[(q, y, z) for q, z in tri] for y in (-1.99, -1.9)], lambda k, _i, j: (j * .1, band_v("soot", .1)), lambda _e, _i, co: (co.x, band_v("soot", .1)))
    for (xa, za), (xb, zb) in zip(tri, tri[1:] + tri[:1]):
        pole("smoke_frame", [at(xa * 1.2, za, 2.01), at(xb * 1.2, zb, 2.01)], .028, 4)
    for s in (1, -1):
        bar((s * 2.36, 2.13, 2.30), (s * .03, 3.72, 2.32), .05, 2, .012, 5)
        upright(s * 1.95, 1.96, .09, -.02, 2.36, 2, 6)
    lash_at(ropes, 0, 2.36, 2.08, "x")
    pole("timber_end", [at(0, 3.62, 1.8), at(0, 3.62, 2.45)], .065, 6)


def sides(reed, ropes):
    for s in (1, -1):
        if reed:
            a, b = sorted((s * 1.86, s * 1.97))
            grass_panel(a, b, -1.95, 1.95, .04, 1.32, "y")
            a, b = sorted((s * 1.88, s * 2.0))
            grass_panel(a, b, -1.95, 1.95, 1.22, 2.42, "y")
        else:
            split_wall((s * 1.95, -s * 1.95), (s * 1.95, s * 1.95), .04, 2.40, rough=.03, lean=.008, wide=.27)
        upright(s * 1.97, 0, .065, -.05, 2.38, 2 if reed else 1)
        for y in (.72, 1.62):
            bar((s * 2.04, y, -2.0), (s * 2.04, y + jit(.05), 2.0), .032)
            if y < 1:
                lash_at(ropes, s * 2.06, y, 0, "z")
        for k in range(4):
            z = -2.12 + 4.24 * k / 3 + jit(.05)
            pole("rafter", [at(s * 1.86, under(1.86) - .03, z), at(s * (2.36 + jit(.03)), under(2.36) - .03, z)], .04, 4)


def roof():
    S = gable_thatch(2.45, 2.4, 4.1, 2.40, 2.40, .30, 4, 7, 1.95, 2.36)
    first = len(parts)
    bark_ridge(S, 2.40)
    spare = [p for name in ("ridge_pole", "ridge_tie") for p in [q for q in parts[first:] if q.name == name][1::2]]
    for p in [q for q in parts[first:] if q.name == "bark"]:  # its two ends are enough
        p.faces = [((a[0], a[1], b[2], b[3]), (s[0], s[1], t[2], t[3])) for (a, s), (b, t) in zip(p.faces[:12], p.faces[36:48])] + p.faces[48:]
    parts[:] = [p for p in parts if p not in spare]  # one pole a side and two ties do from here
    for p in parts[first:]:  # pressed down: she runs along the ridge
        for v in p.verts:
            v.z -= .035
    tuft_row([((s * 2.45, rng.uniform(-2.2, 2.2), 2.36), (s, 0)) for s in (1, -1) for _ in range(2)])
    return S


def glow(x0, x1, y0, y1, z):
    """Firelight from a hearth on the floor: bright at the sill, dying upwards."""
    slab("glow", x0, x1, y0, y1, z - .04, z, GLOW).col = [(*(q * k for q in GLOW), k) for _x in (0, 1) for k in (1.0, .35) for _z in (0, 1)]


# --- what a fisher family hangs up

def porch(x0, x1, gap=None):
    """A shelf on struts over the water with a crooked rail; `gap` = the ladder's place in the rail."""
    for x in (x0 + .12, (x0 + x1) / 2, x1 - .12):
        pole("beam", [at(x, -.03, 1.85), at(x, -.03, 2.44)], .05, 6)
        bar((x, -.95, 1.97), (x, -.07, 2.36), .042, 1, 0)
    for k in range(3):
        z = 2.0 + .15 * k
        board("deck", x0 + jit(.05), x1 + jit(.05), -z - .142, -z, .03, .085 + jit(.006), "x", band=small.DOOR_BAND if k == 1 else None)
    stops = [x0 + .05, *(gap or ((x0 + x1) / 2,)), x1 - .05]
    for x in stops:
        upright(x, 2.38, .04, -.04, 1.02 + jit(.05), 2, 5)
    for a, b in ((stops[0], stops[1]), (stops[-2], stops[-1])) if gap else ((stops[0], stops[-1]),):
        for y in (.52, .92):
            bar((a - .07, y + jit(.02), 2.37), (b + .07, y + jit(.02), 2.37), .036)
    ropes = Part("lashings", TI)
    lash_at(ropes, stops[-1], .92, 2.42, "x")


def ladder(x, y0, y1):
    for s in (-.19, .19):
        bar((x + s, y0 + jit(.05), 2.42), (x + s * .85, y1, 2.36), .038)
    n = round((y1 - y0) / .32)
    for k in range(n):
        y = y0 + .16 + (y1 - y0 - .2) * k / max(1, n - 1)
        bar((x - .25, y, 2.41), (x + .25, y + jit(.02), 2.41), .03, 1, 0, 4)


def fish(x, y, z, long, col=SILVER):
    """Split and flat, hung by its forked tail."""
    p = Part("fish", GOODS)
    p.col, rings, back = [], [], rng.choice((1, -1))
    for t, wide, fork in ((0, .19, .15), (.20, .03, 0), (.38, .095, 0), (.60, .125, 0), (.83, .09, 0), (1.0, .015, 0)):
        rings.append([p.v(*at(x + u * wide * long, y - (t + (fork if v else 0)) * long, z + v * max(.008, wide * .28 * long))) for u, v in ((-1, 0), (0, 1), (1, 0), (0, -1))])
        head = .62 if t == .83 else 1
        p.col += [(*(min(1, q * c * head) for q in col), 0.0) for c in (.55 if back > 0 else 1.25, 1, .55 if back < 0 else 1.25, 1)]
    for a, b in zip(rings, rings[1:]):
        for k in range(4):
            j = (k + 1) % 4
            p.faces.append(((a[k], a[j], b[j], b[k]), ((0, 0),) * 4))
    p.faces += [(tuple(rings[0]), ((0, 0),) * 4), (tuple(reversed(rings[-1])), ((0, 0),) * 4)]


def fish_pole(x0, x1, y, count):
    bar((x0, y, 2.34), (x1, y + .03, 2.34))
    for x in (x0 + .08, x1 - .08):
        pole("peg", [at(x, y + .02, 1.95), at(x, y + .05, 2.40)], .03, 4)
    for k in range(count):
        x = x0 + .2 + (x1 - x0 - .4) * k / (count - 1)
        fish(x, y + .02, 2.36, rng.uniform(.54, .74), mix(SILVER, (.62, .47, .32), rng.choice((0, .3, .8))))


def paddle(a, b, col=PALEWOOD):
    """From the grip a to the blade's tip b (front coordinates), flat to the wall."""
    a, b = at(*a), at(*b)
    d = (b - a).normalized()
    s = Vector((-d.z, 0, d.x))
    p = Part("paddle", GOODS)
    p.col, rings = [], []
    for t, w, th in ((0, .07, .025), (.05, .07, .025), (.06, .026, .024), (.60, .028, .024), (.70, .10, .018), (.90, .115, .014), (1, .05, .01)):
        q = a.lerp(b, t)
        rings.append([p.v(*(q + s * w * i + Vector((0, th * j, 0)))) for i, j in ((-1, 0), (0, -1), (1, 0), (0, 1))])
        p.col += [(*tint(mix(col, TAR, .5 if t > .85 else 0), .06), 0.0)] * 4
    for r, q in zip(rings, rings[1:]):
        for k in range(4):
            j = (k + 1) % 4
            p.faces.append(((r[k], r[j], q[j], q[k]), ((0, 0),) * 4))
    p.faces += [(tuple(rings[0]), ((0, 0),) * 4), (tuple(reversed(rings[-1])), ((0, 0),) * 4)]


def hung_pot(x, y0, y, z, w, col=None):
    """A pot on a string from y0 down to its rim at y."""
    pot(at(x, y - w * 1.15, z), w, w * 1.15, col or rng.choice((CLAY, PALECLAY)))
    pole("string", [at(x, y - .05, z), at(x + .01, y0, z)], .012, 4)


def shutter(x0, x1, y1, z=2.02):
    """A board flap propped open above a window."""
    n = 3
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n + .004, x0 + (x1 - x0) * (k + 1) / n - .004
        u0 = rng.uniform(0, 4)
        rings = [[at(a, y1 + o, z), at(b, y1 + o, z), at(b, y1 - .20 + o, z + .36), at(a, y1 - .20 + o, z + .36)] for o in (0, .035)]
        Part("shutter", TI).loft([[tuple(v) for v in r] for r in rings], lambda k_, i, j, u0=u0: (u0 + (0, 0, .4, .4, 0)[j], band_v("board6", (0, .2, .2, 0, 0)[j])), lambda _e, i, _co, u0=u0: (u0 + (0, 0, .4, .4)[i], band_v("board6", (0, .22, .22, 0)[i])))
    for x in (x1 - .06,):
        pole("prop", [at(x, y1 - .42, z - .02), at(x, y1 - .20, z + .33)], .018, 5)


def window(x0, x1, y0, y1):
    glow(x0, x1, y0, y1, 1.90)
    for k in range(4):
        x = x0 + (x1 - x0) * (k + .5) / 4
        pole("window_stick", [at(x, y0 - .02, 1.97), at(x + jit(.01), y1 + .02, 1.97)], .022, 4)
    bar((x0 - .12, y0 - .02, 2.01), (x1 + .12, y0 - .02, 2.01), .045, 1, 0)


def cloth(x0, x1, y, z, drop, cols=(YELLOW,), swing=.8, n=6, sag=0.0):
    m = max(3, round((x1 - x0) / .11))
    sheet([at(x0 + (x1 - x0) * k / m, y, z + (.012 if z > 2.4 else .035) * (-1) ** k) for k in range(m + 1)], (0, 0, -drop), list(cols), swing, n, sag, .09)
    p, mid_ = parts[-1], (x0 + x1) / 2
    for k, v in enumerate(p.verts):  # gathered below its line, flaring and dirty at the hem
        t = k // (m + 1) / n
        v.x = mid_ + (v.x - mid_) * (1 - .22 * math.sin(math.pi * min(1, t * 1.15)))
        p.col[k] = (*mix(p.col[k][:3], WORN, .45 * t ** 3), p.col[k][3])


def blades(roots, tall, col, spread=.35, wide=.045, swing=.5):
    """Reed or grass leaves, each three triangles, bending over at the tip. roots = Blender points."""
    p = Part("blades", CLOTH)
    p.col, p.open = [], True
    for root in roots:
        f, h = rng.uniform(0, TAU), tall * rng.uniform(.6, 1.15)
        out = Vector((math.cos(f), math.sin(f), 0)) * h * spread * rng.uniform(.3, 1)
        s = Vector((math.cos(f + 1.2), math.sin(f + 1.2), 0)) * wide * rng.uniform(.7, 1.2)
        c = tint(rng.choice(col), .15)
        r = Vector(root)
        mid_ = r + out * .35 + Vector((0, 0, h * .62))
        ids = [p.v(*q) for q in (r - s * .5, r + s * .5, mid_ + s * .6, mid_ - s * .6, r + out + Vector((0, 0, h * .92)))]
        p.col += [(*(q * .55 for q in c), 0.0)] * 2 + [(*c, swing * .4)] * 2 + [(*(min(1, q * 1.2) for q in c), swing)]
        p.faces += [((ids[0], ids[1], ids[2], ids[3]), ((0, 0),) * 4), ((ids[3], ids[2], ids[4]), ((0, 0),) * 3)]


def trap(x, y, z, long=.80, w=.34):
    """A bottle-shaped fish trap of split canes, hung by its neck."""
    shape = ((0, .5), (.38, .46), (1, .10))  # up from the mouth: share of `long`, radius as a share of w
    lathe("trap", at(x, y - long, z), [(w * r * .72, long * t, None) for t, r in shape[::2]], SOOT, 5)
    p = Part("canes", GOODS)
    p.col = []
    for k in range(7):
        f, c, rings = TAU * k / 7, tint(WEAVE, .2), []
        out, s = Vector((math.cos(f), math.sin(f), 0)), Vector((-math.sin(f), math.cos(f), 0))
        for t, r in shape:
            q = at(x, y - long * (1 - t), z) + out * w * r
            rings.append([p.v(*(q + e)) for e in (s * .026, out * .02, s * -.026)])
            p.col += [(*c, 0.0)] * 3
        p.faces += [((a[i], a[(i + 1) % 3], b[(i + 1) % 3], b[i]), ((0, 0),) * 4) for a, b in zip(rings, rings[1:]) for i in range(3)]
        p.faces += [(tuple(rings[0]), ((0, 0),) * 3), (tuple(reversed(rings[-1])), ((0, 0),) * 3)]


def base(kind, street, river):
    reed = kind == "reed"
    ropes = Part("lashings", TI)
    hull()
    stilts(ropes)
    S = roof()
    sides(reed, ropes)
    slab("inside", -1.65, 1.65, .06, 2.3, -1.80, 1.80, SOOT)
    street()
    shift(river, turn=2)
    return S


def street_door(reed=False):
    face((-.47, .47), None, reed)
    board("threshold", -.56, .56, -2.10, -1.90, -.10, .14, "x")
    board("step", -.50, .55, -2.46, -2.14, -.10, .07, "x", band=small.DOOR_BAND)


def coil(x, y, z, r):
    """Rope hung on a side wall."""
    p = Part("coil", GOODS)
    p.col = []
    ids = []
    for k in range(9):
        f, col = TAU * k / 9, tint(ROPE, .15)
        for d, o in ((-.05, 0), (0, .05), (.05, 0), (0, -.05)):
            ids.append(p.v(*at(x + o, y + (r + d) * math.cos(f) * 1.25, z + (r + d) * math.sin(f))))
            p.col.append((*col, 0.0))
    for k in range(9):
        for i in range(4):
            j, m = (i + 1) % 4, (k + 1) % 9
            p.faces.append(((ids[k * 4 + i], ids[m * 4 + i], ids[m * 4 + j], ids[k * 4 + j]), ((0, 0),) * 4))


# --- the net

def net(spot, hem, wide, cell=.20, thread=.046, swing=.3):
    """An open mesh of flat cords. spot(u, d) = its point (front coordinates) at u 0..1 across and d metres along; hem(u) = its length."""
    p = Part("net", CLOTH)
    p.col, p.open = [], True
    n = round(wide / cell)

    def cord(a, b, c, half, s0, s1):
        across = (b - a).cross(Vector((.3, -1, .2))).normalized() * half
        ids = [p.v(*q) for q in (a - across, a + across, b + across, b - across)]
        p.col.extend([(*c, swing * s0)] * 2 + [(*c, swing * s1)] * 2)
        p.faces.append((tuple(ids), ((0, 0),) * 4))

    for i in range(n):
        m = round(hem((i + .5) / n) / cell)
        for j in range(m):
            u0, u1 = (i / n, (i + 1) / n) if (i + j) % 2 else ((i + 1) / n, i / n)
            cord(at(*spot(u0, j * cell)), at(*spot(u1, (j + 1) * cell)), tint(NET, .15), thread / 2, (j / m) ** 1.5, ((j + 1) / m) ** 1.5)
        cord(at(*spot(i / n, hem(i / n))), at(*spot((i + 1) / n, hem((i + 1) / n))), tint(NET, .1), .055, 1, 1)


def fold(spot, u, wide, d0, d1, full, n=6, swing=.3):
    """Where the net lies gathered on itself it is one solid strip."""
    p = Part("net", CLOTH)
    p.col, p.open = [], True
    ids = []
    for k in range(n + 1):
        d = d0 + (d1 - d0) * k / n
        w = wide * (1 - .75 * (k / n) ** 2) * rng.uniform(.7, 1.3)
        for e, shade, out in ((-.5, .55, 0), (.1, 1.0, .03), (.5, .7, 0)):
            x, y, z = spot(u, d)
            ids.append(p.v(*at(x + e * w, y + (.02 if d < .6 else 0), min(z + out, 2.46))))
            p.col.append((*(q * shade for q in NET), swing * (d / full) ** 1.5))
    for k in range(n):
        for i in (0, 1):
            f = (k * 3 + i, k * 3 + i + 1, k * 3 + i + 4, k * 3 + i + 3)
            p.faces.append((tuple(ids[q] for q in f), ((0, 0),) * 4))


# --- the three

def river_house():
    def street():
        street_door()
        bar((-.60, 1.80, 2.08), (.60, 1.80, 2.08), .03, 1, 0)
        for a, b in ((-.46, -.14), (-.13, .17), (.18, .47)):
            cloth(a, b, 1.80, 2.10, 1.25 + jit(.05), (tint(YELLOW, .1),), .5, 4)
        pot(at(-.95, 0, 2.24), .42, .54, CLAY)
        pot(at(-1.38, 0, 2.22), .32, .38, PALECLAY)
        slab("mat", .72, 1.75, 0, .035, 2.04, 2.46, WEAVE)
        paddle((1.62, .06, 2.12), (1.30, 1.72, 2.05))

    def river():
        face((.45, 1.25), (-1.45, -.70, 1.05, 1.55), False)
        window(-1.45, -.70, 1.05, 1.55)
        shutter(-1.52, -.63, 1.66)
        porch(-.15, 1.92, (1.02, 1.55))
        ladder(1.285, -1.50, 1.0)
        cloth(.47, .83, 1.76, 2.06, 1.5, (YELLOW,), .4, 4)
        cloth(.85, 1.02, 1.76, 2.06, 1.42, (tint(YELLOW),), .4, 4)
        fish_pole(-.55, 1.75, 2.18, 5)
        cloth(-1.93, -1.63, 2.30, 2.12, 2.0, (YELLOW,), .7)
        paddle((-1.85, .22, 2.09), (-.35, .72, 2.09))
        cloth(.0, .46, .98, 2.45, 1.0, (YELLOW, mix(YELLOW, PLAIN, .5)), .8, 4)
        for x, y, w in ((-1.15, -.42, .28), (-.88, -.66, .22)):
            hung_pot(x, .0, y, 2.18, w)
        bar((-1.7, .02, 2.18), (-.6, .02, 2.18), .035)

    base("boards", street, river)
    trap(2.2, 1.55, -1.25)
    coil(-2.13, 1.35, -1.2, .20)


def river_house_net():
    def drape(u, d):  # 0.6 m on the thatch, then over its edge
        x = -.20 + 2.6 * u
        top = 4.17 - .694 * abs(x)
        if d < .6:
            return x, top, 1.87 + d
        pull = min(1, (d - .6) / 1.5)
        return x - .05 * math.sin(u * 25) * pull - .42 * u * u * pull, top + .6 - d, 2.43 - .06 * pull * (1 + math.sin(u * 25))

    def hem(u):
        foot = .95 - 2.0 * u ** .8 - .28 * math.sin(math.pi * 2 * u)
        return .6 + 4.17 - .694 * abs(-.20 + 2.6 * u) - foot

    def street():
        street_door()
        for k in range(4):
            board("door_board", -.46 + k * .23 + .004, -.46 + (k + 1) * .23 - .004, -2.02, -1.98, .15, 1.76 - rng.uniform(0, .02), band=small.DOOR_BAND)
        for y in (.45, 1.45):
            board("door_batten", -.45, .45, -2.05, -2.015, y - .04, y + .04, "x")
        cloth(.62, .88, 1.95, 2.10, 1.15, (YELLOW,), .7, 4)
        pot(at(-1.0, 0, 2.24), .40, .50, DARKCLAY)
        slab("mat", .95, 1.8, 0, .035, 2.04, 2.46, WEAVE)

    def river():
        face((-1.30, -.55), (.55, 1.30, 1.05, 1.55), False)
        window(.55, 1.30, 1.05, 1.55)
        porch(-1.92, -.25, (-1.55, -1.02))
        ladder(-1.285, -1.50, 1.0)
        cloth(-1.28, -.84, 1.76, 2.06, 1.5, (YELLOW, tint(YELLOW)), .4, 4)
        net(drape, hem, 2.6)
        for u, w, part in ((.03, .22, .85), (.22, .15, .55), (.40, .20, .7), (.76, .22, .85), (.95, .18, .97)):
            fold(drape, u, w, .15, hem(u) * part, hem(u))
        for k in range(6):  # floats along its foot
            u = .06 + .88 * k / 5
            x, y, z = drape(u, hem(u))
            slab("float", x - .085, x + .085, y - .09, y + .02, z - .02, z + .035, PALEWOOD)
        fish_pole(-1.85, -.35, 2.18, 3)

    base("net", street, river)
    trap(-2.2, 1.55, -1.2)


def river_house_reed():
    def patch(x0, x1, y0, y1, col=NEWREED, tilt=.04):
        """Fresh reed tied over a hole: ridged, a little askew."""
        p, n = Part("patch", GOODS), max(4, round((x1 - x0) / .13))
        p.col, low, high = [], [], []
        for k in range(2 * n + 1):
            x, out, c = x0 + (x1 - x0) * k / (2 * n) + (jit(.025) if 0 < k < 2 * n else 0), 2.05 if k % 2 else 1.99, tint(col if k % 2 else tuple(q * .62 for q in col), .12)
            low.append(p.v(*at(x, y0 + rng.uniform(-.11, .05) + tilt * k / n, out)))
            high.append(p.v(*at(x, y1 + rng.uniform(-.03, .07) + tilt * k / n, out)))
            p.col += [(*(q * .75 for q in c), 0.0), (*c, 0.0)]
        for e in (1, 0):
            low.append(p.v(*at(x1 if e else x0, y0, 1.94)))
            high.append(p.v(*at(x1 if e else x0, y1, 1.94)))
            p.col += [(*col, 0.0)] * 2
        m = len(low)
        for k in range(m):
            j = (k + 1) % m
            p.faces.append(((low[k], low[j], high[j], high[k]), ((0, 0),) * 4))
        p.faces += [(tuple(reversed(low)), ((0, 0),) * m), (tuple(high), ((0, 0),) * m)]
        for y in (y0 + .14, y1 - .10):
            bar((x0 - .08, y, 2.07), (x1 + .08, y + 2 * tilt, 2.07), .028, 1, 0)

    def street():
        street_door(True)
        grass_panel(-.46, .44, -2.09, -2.05, .62, 1.80, "x")  # a mat for a door
        bar((-.62, 1.80, 2.09), (.60, 1.84, 2.09), .035, 1, 0)
        cloth(.12, .40, 1.78, 2.13, 1.0, (YELLOW,), .5, 4)
        patch(.80, 1.55, .35, 1.25)
        pot(at(-.92, 0, 2.24), .40, .50, CLAY)
        pot(at(-1.32, 0, 2.20), .28, .34, DARKCLAY)
        blades([at(rng.choice((-1, 1)) * rng.uniform(1.4, 1.95), -.05, 2.08 + jit(.06)) for _ in range(14)], .55, REEDS)

    def river():
        face((.35, 1.10), (-1.35, -.65, 1.0, 1.48), True)
        window(-1.35, -.65, 1.0, 1.48)
        porch(-.25, 1.75)
        patch(-1.80, -.78, .20, .84)
        patch(-1.2, -.5, 2.42, 2.86, NEWREED, .03)
        blades([at(rng.uniform(-1.9, 1.9), .06, 2.09) for _ in range(38)], -.62, STRAW, .15, .13, .25)
        bar((-1.9, 1.90, 2.06), (1.95, 1.84, 2.06), .035)
        grass_panel(.36, 1.08, -2.08, -2.04, .85, 1.78, "x")
        cloth(-.55, -.17, 2.26, 2.12, 1.95, (YELLOW, mix(YELLOW, PLAIN, .35)), .7)
        for k in range(3):  # cut reed drying on the porch
            x = 1.12 + .25 * k
            blades([at(x + jit(.09), .08, 2.16 + jit(.06)) for _ in range(9)], 1.5, STRAW, .10, .10, .08)
            lathe("tie", at(x, .62, 2.17), [(.10, 0, None), (.095, .07, None)], ROPE, 6)
        for x, y, w in ((-1.45, -.45, .28), (-1.05, -.70, .22)):
            hung_pot(x, .0, y, 2.18, w)
        bar((-1.7, .02, 2.18), (-.6, .02, 2.18), .035)
        blades([at(rng.uniform(-1.9, 1.9), -2.75, 1.98 + rng.uniform(0, .16)) for _ in range(42)], 1.35, REEDS, .16, .075)
        blades([at(rng.choice((rng.uniform(-1.95, -.4), rng.uniform(1.3, 1.95))), .06, 2.04) for _ in range(16)], .42, REEDS, .4)

    S = base("reed", street, river)
    for p in parts:  # tired walls: they belly out and their rails sag, the roof stays where she runs
        if p.name not in ("thatch", "bark", "ridge_roll", "ridge_pole", "ridge_tie", "tufts"):
            for v in p.verts:
                if .1 < v.z < 2.6:
                    k = math.sin(math.pi * (v.z - .1) / 2.5)
                    v.x += .09 * k * math.sin(v.y * 1.3 + 1)
                    v.z -= .08 * k * math.cos(v.x * math.pi / 4.2 + .5)

    def on_roof(z, s_, side):
        x, y = S(s_, .03, side)
        return Vector((x, z, y))

    blades([on_roof(rng.uniform(-2.3, 2.3), S.L - rng.uniform(.05, .5), rng.choice((1, -1))) for _ in range(30)], .36, REEDS, .5, .05)
    blades([on_roof(rng.choice((-1.6, .3, 1.7)) + jit(.35), .35 + rng.uniform(-.2, .3), rng.choice((1, -1))) for _ in range(18)], .28, REEDS, .5, .05)
    for side, z0, z1, s0, s1 in ((1, -1.7, -.6, .5, 1.5), (-1, .2, 1.5, .9, 1.9), (-1, -2.2, -1.5, .3, 1.1)):  # new straw over the leaks
        rings = []
        for q, o in ((s0, .07), (s1, .06)):
            rings.append([(S(q + jit(.05), h, side)[0], z, S(q, h, side)[1]) for z, h in ((z0, o), ((z0 + z1) / 2, o + .015), (z1, o), (z1, -.02), (z0, -.02))])
        Part("roof_patch", TH).loft(rings, lambda k, _i, j, w=z1 - z0: ((0, w / 2, w, w + .1, 2 * w)[j % 5], band_v("field_b", .05 + .7 * k)), lambda _e, _i, co: (co.y, band_v("cut", .1)))
        for q in (s0 + .15, s1 - .15):
            xa, ya = S(q, .10, side)
            pole("patch_pole", [(xa, z0 - .08, ya), (xa, z1 + .08, ya)], .028, 4)
    trap(2.2, 1.55, -1.25)


PIECES = {"river_house": river_house, "river_house_net": river_house_net, "river_house_reed": river_house_reed}

if __name__ == "__main__":
    run(PIECES, 3300)
