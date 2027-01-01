"""Falling apart: the half-fallen house (its collision is in ../house_fallen.tscn) and four marks of decay for sound houses.
See dress_kit.py for the axes of the dress_ pieces.
    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/damage.py [piece ...] [out=<folder>]"""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dress_kit import *  # noqa: E402,F403

MOSSTRAW = (.52, .45, .33)
OLDSTRAW = ((.56, .49, .36), (.47, .41, .30), (.64, .56, .42))


def G(v):
    return Vector((v.x, v.z, -v.y))


def along(rows, t):
    """The point at t on a bent line of (t, x, y, z) in Godot axes."""
    for a, b in zip(rows, rows[1:]):
        if t <= b[0] or b is rows[-1]:
            k = (t - a[0]) / (b[0] - a[0])
            return at(*(p + (q - p) * k for p, q in zip(a[1:], b[1:])))


class Fallen:
    """A roof slope that has come down: its eave and its torn upper edge are bent lines. s = metres up from the eave, t = 0..1 along it, o = out."""
    def __init__(self, eave, top, bulge=.12):
        self.eave, self.top, self.bulge = eave, top, bulge
        mid = (along(top, .5) - along(eave, .5))
        self.s1 = mid.length
        self.long = (along(eave, 1) - along(eave, 0)).length

    def flat(self, s, t):
        k = s / self.s1
        return along(self.eave, t).lerp(along(self.top, t), k) + at(0, self.bulge * math.sin(math.pi * min(1, max(0, k))), 0)

    def normal(self, s, t):
        n = (self.flat(s + .1, t) - self.flat(s - .1, t)).cross(self.flat(s, min(1, t + .03)) - self.flat(s, max(0, t - .03))).normalized()
        return n if n.z > 0 else -n

    def __call__(self, s, t, o=0.0):
        return self.flat(s, t) + self.normal(s, t) * o


def thatch_slab(roof, t0, t1, n, thick=lambda t: .32, tear=(.16, .16), rough=.05):
    """The house's thatch on a Fallen slope from t0 to t1: lapped courses, ragged noses, torn ends."""
    count = max(1, round(roof.s1 / .82))
    step = roof.s1 / count
    sec = [(0, -.9, "eave", 0), (-.02, -.45, "eave", 0), (-.02, .01, "eave", 0), (.05, .05, "lip", 0)]
    for c in range(1, count):
        sec += [(c * step - .07, -.07, "trough", c), (c * step - .04, .015, "nose", c), (c * step + .05, .06, "lip", c)]
    sec += [(roof.s1, .02, "end", count), (roof.s1 - .02, -1, "under", 0), (roof.s1 * .5, -1, "under", 0)]
    ts = [t0 + (t1 - t0) * k / (n - 1) for k in range(n)]
    out = [[jit(tear[e]) for _ in range(count + 1)] for e in (0, 1)]
    hang = [[(rng.uniform(-1.6, .8) * rough, jit(.014)) for _ in range(count + 1)] for _ in range(n)]
    rings = []
    for k, t in enumerate(ts):
        ring = []
        for s, o, kind, c in sec:
            ds, do = hang[k][c] if kind in ("lip", "nose", "eave", "end") else (0, 0)
            if kind == "end":
                ds *= 2.5
            shift_ = sum(out[e][c] * max(0, 1 - abs(k - (0, n - 1)[e]) / 1.5) for e in (0, 1)) / roof.long
            ring.append(roof(s + ds, t + shift_, o * thick(t) if o < -.1 else o + do))
        rings.append(ring)
    u0 = [rng.uniform(0, 4) for _ in range(count + 2)]

    def uv(k, i, j):
        y, up = ts[k] * roof.long, j > i
        _s, _o, kind, c = sec[i]
        field = "field_a" if c % 2 == 0 else "field_b"
        if kind == "lip":
            return u0[c] + y, band_v(field, .0 if up else .80)
        if kind == "nose" or i == 2:
            return u0[c] + y, band_v(field, .80 if up else .885)
        if kind in ("eave", "end", "trough"):
            return u0[-1] + y, band_v("cut", {"trough": (.10, .18)}.get(kind, (.02, .30))[up])
        return u0[-1] + y, band_v("field_a", .1 if up else .7)
    Part("thatch", TH).loft(rings, uv, lambda _e, i, _co: (sec[i][0], band_v("cut", .32 + .30 * max(-1, sec[i][1]))))


def plank(a, b, side, thick=.045, skew=0.0, band=None, name="loose_board"):
    """A split board between two Godot points, `side` = its width as a vector; `skew` = how far its end is snapped aslant."""
    a, b, w = at(*a), at(*b), at(*side)
    d = (b - a).normalized()
    n = d.cross(w).normalized() * thick
    long, wide = (b - a).length, w.length
    band, u0 = "board%d" % (rng.randrange(small.WALL_BANDS) if band is None else band), rng.uniform(0, 4)
    ends = [[a, a + w, a + w + n, a + n], [b, b + w + d * skew, b + w + n + d * skew, b + n]]
    Part(name, TI).loft(ends, lambda k, i, j: (u0 + long * k, band_v(band, (wide, thick, wide, thick)[i] if j > i else 0.0)), lambda _e, i, _co: (u0 + .05 * (i // 2), band_v(band, wide * (i in (1, 2)))))


def snapped(a, b, r, name="post", sides=7, n=2):
    """A pole that broke at b: a slanting splinter stands past the break."""
    a, b = at(*a), at(*b)
    d = (b - a).normalized()
    pole(name, wobble(a, b, n, .02), r, sides, .08)
    s, _t = small.frame(d)
    s = s * rng.choice((1, -1))
    pole("wedge", [b - d * .12 + s * r * .35, b + d * r * 1.6 + s * r * .55, b + d * r * rng.uniform(2.2, 3.4) + s * r * .7], r * .55, 4, .85)


def show_to(p, n):
    """Turns a one-sided skin so that it faces n: the cloth shader lights the other side as if from behind."""
    a, b, c = (p.verts[i] for i in p.faces[len(p.faces) // 2][0][:3])
    if (b - a).cross(c - a).dot(n) < 0:
        p.faces = [(tuple(reversed(ids)), uv) for ids, uv in p.faces]


def moss_on(roof, s0, s1, t0, t1, col=MOSS, nx=6, ny=4):
    """A cushion of moss that follows a Fallen slope, its rim sunk in the straw."""
    p = Part("moss", CLOTH)
    p.col, p.open = [], True
    for j in range(ny + 1):
        for i in range(nx + 1):
            a, b = 2 * i / nx - 1, 2 * j / ny - 1
            rim = abs(a) == 1 or abs(b) == 1
            k = rng.uniform(.65, 1.25) if rim else 1
            s = (s0 + s1) / 2 + (s1 - s0) / 2 * a * k * math.sqrt(1 - .6 * b * b)
            t = (t0 + t1) / 2 + (t1 - t0) / 2 * b * k * math.sqrt(1 - .6 * a * a)
            p.v(*roof(s, t, -.03 if rim else .10 + jit(.025)))
            p.col.append((*tint(mix(col, MOSSTRAW, 1 if rim else rng.uniform(0, .7)), .10), 0.0))
    m = nx + 1
    for j in range(ny):
        for i in range(nx):
            q = j * m + i
            p.faces.append(((q, q + 1, q + m + 1, q + m), ((0, 0),) * 4))
    show_to(p, roof.normal((s0 + s1) / 2, (t0 + t1) / 2))


def grass_on(roof, spots, tall, blades=7, cols=GRASS):
    for s, t in spots:
        q = G(roof(s, t, .02))
        plants([(q.x + jit(.09), q.y - .03, q.z + jit(.09)) for _ in range(blades)], tall * rng.uniform(.75, 1.25), cols, 0, .6, .07, .3)


def strands(roots, way, cols=OLDSTRAW, wide=.05, swing=.12):
    """Loose straw: narrow leaves from each root along `way` (Godot), hanging at the tip."""
    p = Part("strands", CLOTH)
    p.col, p.open = [], True
    for r in roots:
        d = at(*way(r)) * rng.uniform(.6, 1.2)
        side = Vector((d.y, -d.x, 0))
        side = (side.normalized() if side.length > .02 else Vector((1, 0, 0))) * wide * rng.uniform(.7, 1.2)
        a, c = at(*r), tint(rng.choice(cols), .15)
        ids = [p.v(*q) for q in (a - side / 2, a + side / 2, a + d * .6 + side / 2, a + d * .6 - side / 2, a + d - Vector((0, 0, d.length * .3)))]
        p.col += [(*(q * k for q in c), w) for k, w in ((.7, 0), (.7, 0), (1, swing * .4), (1, swing * .4), (1.1, swing))]
        p.faces += [((ids[0], ids[1], ids[2], ids[3]), ((0, 0),) * 4), ((ids[3], ids[2], ids[4]), ((0, 0),) * 3)]


# --- the half-fallen house. The gable stands at the back (z = GZ); house_fallen.tscn's convex shapes follow LEFT, RIGHT and STUMP
GZ = -2.6
LEFT = Fallen([(0, -3.55, 2.45, -2.95), (.48, -3.62, 1.50, -.35), (1, -3.72, .44, 2.40)], [(0, .25, 3.85, -2.95), (.48, .22, 2.20, -.35), (1, .50, .80, 2.55)], .16)
RIGHT = Fallen([(0, 3.72, .36, -1.75), (.5, 3.90, .32, .10), (1, 3.66, .34, 1.95)], [(0, 1.75, 1.55, -1.95), (.5, 1.95, 1.30, .05), (1, 1.50, 1.08, 1.80)], .16)
STUMP = Fallen([(0, 3.50, 2.60, -3.10), (1, 3.50, 2.55, -1.55)], [(0, 1.38, 3.93, -3.10), (1, 1.38, 3.88, -1.55)], .03)
HEAP = Fallen([(0, 2.90, .62, -2.45), (.5, 2.90, .60, -.2), (1, 2.70, .62, 1.85)], [(0, .10, 1.00, -2.45), (.5, .05, .92, -.2), (1, .30, .80, 1.80)], .06)


def gable_top(x):
    under_roof = 2.45 + (x + 3.55) * 1.4 / 3.8 - .40 if x < .4 else 2.60 + .628 * (3.5 - x) - .40
    return min(3.62, under_roof)


def gable():
    x = -3.0
    while x < 2.95:
        w = min(3.0 - x, rng.uniform(.19, .27))
        top = gable_top(x + w / 2) - rng.uniform(0, .06)
        if .15 < x + w / 2 < 1.35:
            top -= rng.uniform(0, .75)
        if not -1.75 < x + w / 2 < -1.52:  # one is gone: a slot of sky
            plank((x + .004, -.08, GZ + rng.uniform(0, .02)), (x + .004 + jit(.012), top, GZ), (w - .008, 0, 0), .05, jit(.12), name="wall_board")
        x += w
    for x, h in ((-2.95, 2.25), (-1.0, 3.0), (1.0, 3.35), (2.95, 2.55)):
        pole("post", [at(x, -.1, GZ + .12), at(x + jit(.02), h / 2, GZ + .12), at(x, h, GZ + .12)], .08, 8, .1)
    pole("post", [at(.12, -.1, GZ + .12), at(.10, 2, GZ + .12), at(.14, 3.80, GZ + .12)], .09, 8, .1)
    for y in (.56, 1.26, 1.96):
        bar((-3.1, y, GZ - .08), (3.1, y + jit(.05), GZ - .08), .04, 3, .015, 4)
    for z in (GZ - .09, GZ + .21):
        bar((-2.95, 2.36, z), (3.15, 2.50, z), .06, 4, .02, 6)
    ropes = Part("lashings", TI)
    for x in (-1.0, .12, 1.0):
        lash_at(ropes, x, 2.42, GZ + .27, "x")
        lash_at(ropes, x, 1.26, GZ - .10, "x")
    snapped((.14, 3.72, -3.15), (.20, 3.50, -1.45), .085, "ridge_pole")


def side_walls():
    for z0, z1, x, top, sx in ((GZ, .55, -3.0, None, 1), (GZ, -1.45, 3.0, (2.42, 1.95), -1)):
        z = z0
        while z < z1 - .1:
            w = rng.uniform(.20, .27)
            t = (z + 2.95) / 5.4
            h = G(LEFT(.62, t)).y - .42 if top is None else top[0] + (top[1] - top[0]) * (z - z0) / (z1 - z0)
            h -= rng.choice((0, .05, .1, .5)) * (z > GZ + .4)
            plank((x + rng.uniform(0, .02), -.08, z), (x + jit(.04), max(.5, h), z + jit(.02)), (0, 0, w - .008), .05 * sx, jit(.14), name="wall_board")
            z += w
    for z, h in ((-.95, 1.55), (.65, .95)):
        snapped((-2.92, -.1, z), (-2.95, h, z), .07)
    snapped((2.92, -.1, -1.35), (2.96, 2.0, -1.38), .07)
    for x, y, a, b in ((-3.08, .5, -2.65, .9), (-3.08, 1.2, -2.65, .35), (3.08, .5, -2.65, -1.1), (3.08, 1.2, -2.65, -1.2), (3.08, 1.9, -2.65, -1.3)):
        bar((x, y, a), (x, y + jit(.06), b), .038, 2, .015, 5)


def ribs():
    """Rafters under the slopes stand out past the torn upper edge, purlins run bare across the break."""
    for t, s0, s1, r in ((.09, 2.6, .55, .05), (.21, 2.4, .85, .055), (.33, 2.6, .60, .05), (.44, .4, .35, .055), (.60, 2.6, .75, .05), (.72, 2.4, .42, .055), (.84, 2.7, .66, .05)):
        a, b = G(LEFT(s0, t, -.24)), G(LEFT(LEFT.s1 + s1, t + jit(.02), -.20 + jit(.08)))
        snapped(a, b, r, "rafter", 5, 2)
    for s, t0, t1 in ((.55, .30, .66), (1.75, .28, .53), (2.75, .32, .68), (3.7, .28, .56)):
        snapped(G(LEFT(s, t0, -.22)), G(LEFT(s + jit(.1), t1, -.18 + (.12 if t1 < .6 else 0))), .055, "rafter", 5, 2)
    for t, s in ((.10, .55), (.32, .8), (.55, .45), (.78, .7)):
        snapped(G(RIGHT(1.2, t, -.22)), G(RIGHT(RIGHT.s1 + s, t + jit(.03), -.14)), .05, "rafter", 5, 2)
    for y, x in ((3.42, 1.75), (2.86, 2.65)):  # purlins of the stump, snapped off
        snapped((x, y, -2.95), (x + jit(.1), y - .12, -.95 + jit(.25)), .055, "rafter", 5, 2)
    for x in (1.9, 2.75):
        a = STUMP(0, .9)
        snapped((x + .55, G(STUMP(.2, .9)).y - .28, -1.75), (x - .55, G(STUMP(1.5, .9)).y - .15, -1.68), .045, "rafter", 5, 1)
    snapped((.95, .45, 1.35), (1.62, 3.20, -1.75), .085, "ridge_pole", 8, 4)  # the ridge's other half, fallen back against the stump


def wreck():
    """What fills the house: old thatch to the height of the collision box, wall boards and poles thrown over it."""
    thatch_slab(HEAP, 0, 1, 7, lambda t: .95, (.05, .14), .09)
    for a, b, w in (((.45, .62, 2.05), (1.35, 1.12, .15), (.21, .03, .08)), ((2.05, .45, 2.12), (1.05, 1.06, .55), (.18, .02, .12)), ((.55, .95, -1.1), (1.9, 1.10, -.35), (-.08, .02, .2)),
                    ((1.55, .92, -2.2), (.75, 1.05, -.6), (.2, .03, .06)), ((1.65, .30, 2.25), (2.35, 1.0, 1.2), (.2, -.05, .1))):
        plank(a, b, w, .05, jit(.15))
    for a, b in (((.35, .80, 1.2), (1.7, 1.12, -1.2)), ((2.2, .55, 1.95), (.6, .98, 1.0))):
        bar(a, b, .05, 2, .03, 5)
    for x0, x1, y, z in ((-3.45, -1.9, .10, 2.28), (-2.1, -.5, .13, 2.34), (-1.2, .45, .17, 2.2), (-.9, .5, .38, 2.12), (.35, 1.55, .32, 1.92), (1.35, 2.5, .22, 2.0), (.6, 1.9, .60, 1.84)):
        straw_roll("straw_roll", [at(x0, y, z + jit(.05)), at((x0 + x1) / 2, y + .05, z), at(x1, y - .05, z + jit(.08))], .17, 7)


def front():
    """The front has gone: its posts broke at different heights. Behind the sill lies the floor somebody swept."""
    for x, h, lean in ((-2.0, .55, -.05), (-.62, 1.30, -.10), (.60, 2.15, .12), (1.80, .72, .03), (2.95, 1.62, .16)):
        snapped((x, -.1, 2.85), (x + lean, h, 2.85 + abs(lean) * .6), .08)
    board("threshold", -.56, .56, -2.98, -2.78, -.10, .13, "x", bow=.03)
    for x, h in ((2.05, .72), (2.28, .40), (2.52, .90), (2.74, .55)):
        plank((x, -.08, 2.87), (x + jit(.03), h, 2.88), (.215, 0, 0), .05, jit(.22), name="wall_board")
    bar((1.74, .42, 2.93), (3.08, .50, 2.93), .036, 2, .01, 5)
    plank((-1.75, .03, 3.0), (-.45, .06, 3.08), (.02, .0, -.2), .05, .12)  # a door board, face up
    Part("floor", TI).loft([[at(x, y, z) for x, z in ((.0, 1.7), (2.95, 1.7), (3.0, 2.80), (1.4, 2.86), (-.1, 2.82))] for y in (-.08, .035)], lambda k, i, j: (j * 1.2, band_v("earth", .1 + .1 * k)),
                           lambda _e, _i, co: (co.x, band_v("earth", .05 + .1 * abs(co.y))))
    for k in range(7):
        f = TAU * k / 7
        stone(1.20 + .27 * math.cos(f), .07, 2.45 + .22 * math.sin(f), .11)
    lathe("ash", at(1.20, .02, 2.45), [(.22, 0, None), (.16, .05, None), (.03, .07, SOOT)], (.40, .38, .35), 8)
    jar(at(2.35, .02, 2.42), .40, .52, CLAY)
    bowl(at(.42, .035, 2.60), .20, .10, PALECLAY)


def weeds():
    for roof, s, t, w in ((LEFT, .55, .68, .75), (LEFT, 1.35, .86, .5), (LEFT, .35, .90, .45), (LEFT, 2.3, .12, .6), (LEFT, 3.3, .24, .7), (LEFT, 3.1, .78, .55),
                          (RIGHT, .6, .24, .7), (RIGHT, 1.5, .45, .55), (STUMP, .9, .35, .5), (STUMP, 1.6, .6, .4)):  # small cushions, grass along their rims
        moss_on(roof, s - w / 2, s + w / 2, t - w * .13, t + w * .13, (.31, .35, .17), 5, 3)
        grass_on(roof, [(s - w * .45, t), (s + w * .42, t + w * .08)], .26, 3)
    grass_on(LEFT, [(.5, .66), (1.0, .74), (.8, .86), (1.5, .80), (2.9, .80), (3.2, .86), (2.6, .15), (3.1, .24), (3.8, .12), (4.0, .30), (3.9, .62), (.2, .20), (.15, .36)], .42)
    grass_on(RIGHT, [(.5, .22), (1.0, .35), (1.3, .20), (.9, .75), (1.9, .60), (2.2, .30)], .40)
    grass_on(STUMP, [(.8, .3), (1.3, .5), (2.4, .4), (2.45, .75)], .36)
    grass_on(HEAP, [(1.2, .85), (2.0, .65), (1.6, .35), (2.4, .90)], .50)
    ground_ = [(-3.5, -1.7), (-3.4, -.6), (-3.5, .5), (-3.6, 1.5), (-2.9, 2.8), (-1.3, 2.8), (3.5, 2.3), (3.5, -2.4), (2.4, -2.85), (-.4, -2.85), (-2.2, -2.85), (2.8, 2.55), (.75, 2.75), (3.1, 2.75)]
    for x, z in ground_:
        plants([(x + jit(.14), -.04, z + jit(.12)) for _ in range(7)], rng.uniform(.45, .85), GRASS if rng.random() < .6 else LEAF, 0, .5, .075, .4)


def house_fallen():
    thick = lambda t: .34 + .14 * t * t  # noqa: E731
    thatch_slab(LEFT, 0, .43, 11, thick, (.06, .30))
    thatch_slab(LEFT, .53, 1, 13, thick, (.30, .14))
    thatch_slab(RIGHT, 0, 1, 14, lambda t: .38, (.22, .20))
    thatch_slab(STUMP, 0, 1, 7, lambda t: .34, (.05, .32), .07)
    rings = [[LEFT(s, t, o) for s, o in ((.2, -.40), (4.0, -.40), (4.0, -.62), (.2, -.62))] for t in (.34, .48, .62)]  # the dark under the break
    Part("soot", TI).loft(rings, lambda _k, _i, j: (.1 * j, band_v("soot", .1)), lambda _e, _i, co: (co.x, band_v("soot", .1)))
    gable()
    side_walls()
    ribs()
    wreck()
    front()
    weeds()
    roots = [tuple(G(LEFT(s, t, -.02))) for t in (.425, .535) for s in [.3 + 3.7 * k / 9 for k in range(10)]]
    strands(roots, lambda r: (jit(.15), -.18, .32 if r[2] < -.35 else -.25))
    strands([tuple(G(STUMP(s, .97, -.05))) for s in (.3, .6, .9, 1.2, 1.5, 1.8, 2.1)], lambda r: (jit(.15), -.35, .22))
    strands([tuple(G(LEFT(LEFT.s1 - .05, t, -.05))) for t in [.04 + .92 * k / 11 for k in range(12)]], lambda r: (.32, -.28, jit(.15)), wide=.09)


# --- marks on sound houses
def ridge_worn():
    """The ridge seems to sag: old bundles pad both ends, between them the straw is gone down to the poles."""
    for s in (-1, 1):
        rings, xs = [], (.70, 1.05, 1.70)
        for x, h in zip(xs, (.04, .10, .06)):
            half = .60 + jit(.06)
            top = [(-half, LIFT - FALL * half + .05), (-.12, LIFT + h), (.12, LIFT + h), (half, LIFT - FALL * half + .05)]
            rings.append([at(s * (x + jit(.08)), y, z) for z, y in top + [(half * .9, LIFT - FALL * half - .10), (0, LIFT - .15), (-half * .9, LIFT - FALL * half - .10)]])
        vs = (.85, .05, .0, .85, .9, .5, .85)
        Part("thatch", TH).loft(rings, lambda k, i, j, s=s: (s * xs[k] + 4, band_v("field_a", vs[j % 7])), lambda _e, _i, co: (co.y + 1, band_v("cut", .05 + .25 * abs(co.y))))
        for z, y, r, x0 in ((-.27, -.045, .125, .74), (.27, -.045, .125, .66), (0, .13, .135, .60)):  # their inner ends sag into the gap
            straw_roll("straw_roll", [at(s * (x0 + jit(.05)), LIFT + y - .07, z * 1.1), at(s * 1.25, LIFT + y + .02, z), at(s * (1.74 + jit(.04)), LIFT + y - .06, z)], r, 5)
        for x in (.98, 1.45):
            q = [(z, y) for z, y in ((-.60, -.33), (-.40, -.09), (-.14, .25), (.14, .25), (.40, -.09), (.60, -.33))]
            rope("ridge_tie", [at(s * x, LIFT + y, z) for z, y in q], [at(0, 1, z * 1.2) for z, _y in q], .08, .035)
    rings = [[at(x, y, z) for z, y in ((-.46, LIFT - .25), (0, LIFT + .06), (.46, LIFT - .25), (0, LIFT - .2))] for x in (-.85, .85)]
    Part("soot", TI).loft(rings, lambda _k, _i, j: (.1 * j, band_v("soot", .1)), lambda _e, _i, co: (co.y, band_v("soot", .1)))
    for z, y in ((0, .10), (-.25, -.07), (.26, -.08)):
        pole("ridge_pole", [at(-1.0, LIFT + y + .03, z), at(jit(.2), LIFT + y, z + jit(.03)), at(1.0, LIFT + y + .03, z)], .05, 4)
    for x in (-.36, .30):
        bar((x, LIFT + .10, 0), (x + jit(.08), LIFT - .27, .54), .035, 1, 0, 4)
        bar((x + .1, LIFT + .10, 0), (x + .1 + jit(.08), LIFT - .27, -.54), .035, 1, 0, 4)
    for s in (-1, 1):
        strands([(s * (.72 + jit(.06)), LIFT + .14 - FALL * abs(z), z) for z in (-.40, -.14, .14, .40)], lambda r, s=s: (-s * .34, .0, r[2] * .5), wide=.10)
        strands([(x + jit(.06), LIFT - .20, s * .40) for x in (-.62, -.43, -.24, -.05, .14, .33, .52)], lambda r, s=s: (jit(.16), -.30, s * .42), wide=.12)


def roof_hole():
    """The thatch has rotted through: a dark dish inside a drooping rim, three broken rafters, grass at the lower lip."""
    n = 16
    turn = [rng.uniform(.80, 1.10) * (1.12 if k % 4 == 2 else 1) for k in range(n)]  # torn along the straw: nearer a box than an eye
    dish_, rings = Part("dish", CLOTH), []
    dish_.col, dish_.open = [], True

    def pt(k, r, y):
        f = TAU * (k % n) / n
        return at(.70 * r * turn[k % n] * math.cos(f), LIFT + y, .55 * r * turn[k % n] * math.sin(f))
    for r, y, c in ((1.04, .062, .30), (.80, .062, .12), (.45, .064, .02)):
        rings.append([dish_.v(*pt(k, r, y)) for k in range(n)])
        # light falls through the straw on the hole's upper inside; the lower lip hides its own
        dish_.col += [(*(q * c * max(.15, .55 - .75 * math.sin(TAU * k / n)) for q in (1, .82, .58)), 0.0) for k in range(n)]
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            dish_.faces.append(((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]), ((0, 0),) * 4))
    dish_.faces.append((tuple(rings[-1]), ((0, 0),) * n))
    rim, ids = Part("rim", TH), []
    for k in range(n):
        d, up = rng.uniform(-.10, .25), .095 + jit(.025)
        ids.append([rim.v(*pt(k, r, y)) for r, y in ((1.50 + d, -.02), (1.12 + d * .5, up), (1.0 + jit(.10), up - .01), (1.03, -.06))])
    for k in range(n):
        for i in range(4):
            j, m = (i + 1) % 4, (k + 1) % n
            v = [band_v("field_a", (.45, .70, .88, .9)[q]) if i < 2 else band_v("cut", (0, 0, .02, .3)[q]) for q in (i, i, j, j)]
            rim.faces.append(((ids[k][i], ids[m][i], ids[m][j], ids[k][j]), tuple(((k + e) * .22, w) for e, w in zip((0, 1, 1, 0), v))))
    for x, z0, z1 in ((-.36, -.60, .08), (.04, -.60, .60), (.37, .56, -.06)):
        snapped((x, LIFT + .080, z0), (x + jit(.09), LIFT + .085, z1), .042, "rafter", 5, 1)
    fringe = Part("fringe", CLOTH)  # torn straw hangs in from the edge, longest from above, dark where it dips into the hole
    fringe.col, fringe.open = [], True
    for k in range(n):
        for a, b in ((-.1, .55), (.45, 1.1)):
            p, q = (pt(k, 1.12, .085).lerp(pt(k + 1, 1.12, .085), t) for t in (a, b))
            m, c = G((p + q) / 2), tint(rng.choice(OLDSTRAW), .12)
            long = rng.uniform(.18, .50) if m.z < .1 else rng.uniform(.08, .16)
            tip = at(m.x * (1 - long * .7) + jit(.04), LIFT + .072, m.z + (long if m.z < .1 else -long))
            ids = [fringe.v(*v) for v in (p, q, tip)]
            fringe.col += [(*c, 0.0)] * 2 + [(*(x * .45 for x in c), .03)]
            fringe.faces.append((tuple(ids), ((0, 0),) * 3))
    tufts([(-.24, LIFT + .05, .54, .40, 8), (.10, LIFT + .05, .60, .52, 9), (.34, LIFT + .05, .54, .34, 6)], PITCH)


def woven(p):
    """Rush bands across a sheet(), so it reads as a mat and not as cloth."""
    wide = next(k for k, v in enumerate(p.verts) if k and v.z < p.verts[0].z - .06)
    p.col = [(*(q * (.66 if k // wide % 2 else 1) for q in c[:3]), c[3]) for k, c in enumerate(p.col)]
    show_to(p, at(0, 0, 1))


def gap_board(a, b, w, thick=.035, band=None):
    plank(a, b, w, thick, jit(.08), band)


def wall_gap():
    """Two boards are gone: the dark behind, a mat hung inside, one board leaning, one swinging from its peg."""
    soot(-.225, .225, .30, 1.80, .0, .088)
    for x in (-.30, .235):  # the boards either side, their edges frayed
        gap_board((x, .22, .065), (x + jit(.01), 1.90, .065), (.075, 0, 0), .05)
    sheet([at(x, 1.70 + .06 * x, .105) for x in (-.21, -.07, .07, .21)], at(.02, -.72, .0), [(.52, .46, .36)], .12, 6, 0, .16)
    woven(parts[-1])
    bar((-.34, 1.72, .12), (.34, 1.75, .12), .032, 1, 0, 5)
    gap_board((.03, 1.50, .15), (.33, .38, .19), (.17, .045, 0), .04, 2)  # hanging by one peg
    bar((.10, 1.46, .08), (.10, 1.46, .24), .028, 1, 0, 5)
    gap_board((-.64, -.04, .34), (-.44, 1.52, .10), (.24, -.03, 0), .045, 4)
    plank((.40, .02, .20), (1.05, .02, .26), (.02, .0, .16), .04, .1, 1)


def wall_patch():
    """A house mends itself with what the river and the empty house next door gave: a door on its side, driftwood, a mat, rope over all."""
    c, s = math.cos(.07), math.sin(.07)

    def door_pt(u, v, z):  # u along the door's length, lying on its side
        return (-.78 + u * c - v * s, .30 + u * s + v * c, z)
    for k in range(4):
        a, b = door_pt(0, .225 * k, .115), door_pt(1.52 + jit(.02), .225 * k, .115)
        plank(a, b, (-s * .215, c * .215, 0), -.05, jit(.03), small.DOOR_BAND)
    for u in (.24, 1.26):
        plank(door_pt(u, -.01, .155), door_pt(u, .90, .155), (.10 * c, .10 * s, 0), -.045, 0, 3)
    q = [at(*door_pt(.74 + .07 * math.sin(f), .45 + .09 * math.cos(f), .125 + .02 * (1 - math.cos(f)))) for f in (TAU * k / 6 for k in range(7))]
    rope("pull", q, [at(0, 0, 1)] * 7, .035, .02)
    for y0, y1, z in ((1.30, 1.42, .085), (1.46, 1.55, .08)):  # driftwood, silver and bent
        pole("post", [at(-.84, y0, z), at(-.3, (y0 + y1) / 2 + .07, z + .02), at(.25, (y0 + y1) / 2 - .03, z), at(.80, y1, z)], .066, 4, .4)
    sheet([at(x, 1.99 + .05 * x, .16) for x in (-.40, -.12, .16, .44, .72)], at(-.06, -.86, .05), [(.52, .46, .36), (.42, .37, .29), (.52, .46, .36), (.46, .41, .32), (.52, .46, .36)], 0, 6, 0, .10)
    woven(parts[-1])
    bar((-.80, 1.92, .15), (.82, 1.99, .15), .035, 2, .015, 5)
    for x0, x1 in ((-.46, -.30), (.44, .30)):
        pts = [(x0, 2.02, .07), (x0, 1.95, .19), (x0 + (x1 - x0) * .4, 1.42, .245), (x0 + (x1 - x0) * .6, 1.10, .225), (x1, .30, .175), (x1, .20, .06)]
        rope("tie", [at(*p) for p in pts], [at(0, .5, .8)] + [at(0, 0, 1)] * 4 + [at(0, -.5, .8)], .075, .035)


def roof_slump():
    """The straw has gone soft and slid: a dark hollow under a torn lip, two rafter ends, a pole and stones to hold what is left."""
    nx, nz = 9, 7
    p = Part("rim", TH)
    ids = []
    for j in range(nz + 1):
        for i in range(nx + 1):
            a, b = 2 * i / nx - 1, 2 * j / nz - 1
            edge = max(abs(a), abs(b)) == 1
            hollow = math.exp(-((a / .55) ** 2 + ((b + .15) / .5) ** 2))
            y = -.05 if edge else .10 - .13 * hollow + .16 * max(0, 1 - abs(b - .55) / .35) * (1 - a * a) + jit(.02)
            k = math.sqrt(1 - .35 * (b * b if abs(a) == 1 else a * a if abs(b) == 1 else 0))
            ids.append(p.v(*at(a * k + jit(.03), LIFT + y, .75 * b * k + jit(.03))))
    m = nx + 1
    under = p.v(*at(0, LIFT - .10, 0))
    for j in range(nz):
        for i in range(nx):
            q = j * m + i
            dark_ = math.exp(-(((2 * i + 1) / nx - 1) / .5) ** 2 - (((2 * j + 1) / nz - .85) / .4) ** 2) > .45
            uv = tuple((.21 * u, band_v("cut", .30) if dark_ else band_v("field_b", .12 + .10 * (nz - w))) for u, w in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)))
            p.faces.append(((q, q + m, q + m + 1, q + 1), uv))
    ring = [i for i in range(m)] + [j * m + nx for j in range(1, nz + 1)] + [nz * m + i for i in range(nx - 1, -1, -1)] + [j * m for j in range(nz - 1, 0, -1)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        p.faces.append(((ids[a], ids[b], under), ((0, band_v("cut", .2)),) * 3))
    for x, z0, z1 in ((-.30, -.62, .02), (.22, -.64, .16)):
        snapped((x, LIFT + .05, z0), (x + jit(.08), LIFT + .13, z1), .045, "rafter", 5, 1)
    bar((-.95, LIFT + .24, .30), (.92, LIFT + .27, .22), .042, 4, .025, 6)
    for x in (-.70, .62):
        stone(x, LIFT + .33, .25, .13)
    strands([(-.8 + .16 * k + jit(.05), LIFT + .10, .62) for k in range(11)], lambda r: (jit(.12), -.02, .20), wide=.08)
    tufts([(-.55, LIFT + .10, .50, .36, 7), (.10, LIFT + .12, .58, .44, 8), (.62, LIFT + .08, .42, .30, 6)], PITCH)


PIECES = {"house_fallen": house_fallen, "dress_ridge_worn": ridge_worn, "dress_roof_hole": roof_hole, "dress_wall_gap": checked("wall_gap", wall_gap), "dress_wall_patch": checked("wall_patch", wall_patch),
          "dress_roof_slump": roof_slump}
run(PIECES, 4700)
