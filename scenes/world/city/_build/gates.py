"""The barred gate, the one-way gate (leaf and frame) and the save shrine (gate and base).

    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/gates.py [gate_closed|shortcut_panel|shortcut_frame|shrine_gate|shrine_base]

Godot axes, origin on the ground. gate_closed is barred on -z; the one-way gate opens from +z. shrine_base is all GOODS on purpose:
a model with one material keeps its shadow and is still drawn past 40 m (scenery_import.gd).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: E402,F403

NONE4 = ((0, 0),) * 4
OFFICIAL, BARK = (.39, .40, .41), (.90, .88, .80)
STRAW, MOSS, STONE, GRASS = (.66, .55, .33), (.22, .27, .10), (.40, .40, .37), ((.34, .39, .16), (.42, .42, .19), (.50, .43, .24))
EVERGREEN = ((.13, .22, .09), (.17, .27, .11), (.22, .31, .13))


# --- shared

def hewn(x, z, wx, wz, y0, y1, slant=.1, neck=None, cut=.10, band=None):
    """A squared post with its corners taken off. `neck` = (height, scale) above which it is thinner; its top is cut at a slant."""
    band, u0 = "board%d" % (rng.randrange(small.WALL_BANDS) if band is None else band), rng.uniform(0, 4)
    a, b = wx / 2, wz / 2
    shape = [(-a + cut, -b), (a - cut, -b), (a, -b + cut), (a, b - cut), (a - cut, b), (-a + cut, b), (-a, b - cut), (-a, -b + cut)]
    levels = [(y0, 1), (y1, 1)] if neck is None else [(y0, 1), (neck[0], 1), (neck[0] + .06, neck[1]), (y1, neck[1])]
    rings = [[tuple(at(x + p * s, y + (slant * p / a if y == y1 else 0), z + q * s)) for p, q in shape] for y, s in levels]
    wide = [math.dist(shape[i], shape[(i + 1) % 8]) for i in range(8)]
    Part("hewn", TI).loft(rings, lambda k, i, j: (u0 + levels[k][0], band_v(band, wide[i] if j > i else 0)),
                          lambda _e, i, _c: (.125 + .1 * shape[i][0] / a, 3.35 + .1 * shape[i][1] / b))


def picket(x0, x1, y0, top, z, thick=.07, drop=.17, band=None):
    """An upright split board with an axe-cut point."""
    band, u0, tip = "board%d" % (rng.randrange(small.WALL_BANDS) if band is None else band), rng.uniform(0, 4), x0 + (x1 - x0) * rng.uniform(.3, .7)
    o = [(x0, y0 + jit(.02)), (x1, y0 + jit(.02)), (x1, top - drop * rng.uniform(.8, 1.2)), (tip, top), (x0, top - drop * rng.uniform(.8, 1.2))]
    Part("fence_board", TI).loft([[tuple(at(x, y, z + d)) for x, y in o] for d in (-thick / 2, thick / 2)], lambda i, _e, j: (u0 + o[j % 5][1], band_v(band, .02 + .05 * i)),
                                 lambda _e, _i, co: (u0 + co.z, band_v(band, co.x - x0)))


def plank(x0, x1, y0, y1, z0, z1, grain="z", band=None):
    board("plank", x0, x1, -z1, -z0, y0, y1, grain, 0.0, band)


def tilted(x0, x1, y, tall, z0, z1, tilt, band=None):
    """A board across the others, `tilt` = how much higher its right end is."""
    band, u0 = "board%d" % (rng.randrange(small.WALL_BANDS) if band is None else band), rng.uniform(0, 4)
    rings = [[tuple(at(x + c, h, z)) for h, z, c in ((e - tall / 2, z1, 0), (e + tall / 2, z1, s), (e + tall / 2, z0, s), (e - tall / 2, z0, 0))] for x, e, s in ((x0, y - tilt, jit(.06)), (x1, y + tilt, jit(.06)))]
    Part("plank", TI).loft(rings, lambda k, i, j: (u0 + (x0, x1)[k], band_v(band, (tall, z1 - z0, tall, z1 - z0)[i] if j > i else 0)), lambda _e, i, _c: (u0 + .02 * i, band_v(band, .05 * i)))


def coil(x, z, hx, hz, y, turns=3, r=.035, corner=.09):
    """Rope wound round a post: one skin with a bulge for each turn."""
    shape = [(-hx + corner, -hz), (hx - corner, -hz), (hx, -hz + corner), (hx, hz - corner), (hx - corner, hz), (-hx + corner, hz), (-hx, hz - corner), (-hx, -hz + corner)]
    rows = [(0, -.01)] + [q for k in range(turns) for q in ((r * (2 * k + .55), r), (r * (2 * k + 1.45), r), (r * (2 * k + 2), r * .25))]
    rings = [[tuple(at(x + p * (1 + o / hx), y + h + .02 * p / hx, z + q * (1 + o / hz))) for p, q in shape] for h, o in rows]
    u0 = rng.uniform(0, 4)
    Part("coil", TI).loft(rings, lambda k, _i, j: (u0 + j * .16, band_v("rope", .016 + .045 * (k % 3))), lambda _e, i, _c: (u0 + .01 * (i % 2), band_v("rope", .01 * i)))


def cord(pts, r=.045):
    """A round rope through `pts`."""
    pts = [at(*q) for q in pts]
    s, t = small.frame(pts[-1] - pts[0])
    u = [0.0]
    for a, b in zip(pts, pts[1:]):
        u.append(u[-1] + (b - a).length)
    Part("coil", TI).loft([[tuple(q + (s * math.cos(TAU * i / 6) + t * math.sin(TAU * i / 6)) * r) for i in range(6)] for q in pts],
                          lambda k, _i, j: (u[k], band_v("rope", .016 + .045 * (j % 3))), lambda _e, i, _c: (.01 * (i % 2), band_v("rope", .01 * i)))


def beam(a, b, r, w=.02, n=3, sides=8, taper=.08):
    pole("beam", wobble(at(*a), at(*b), n, w), r, sides, taper)


def skin(slot=CLOTH):
    p = Part("leaves", slot)
    p.col, p.open = [], True
    return p


def blade(p, root, tip, wide, col, swing=.3, droop=.12):
    """A pointed leaf: a quad and a point. On GOODS, which is drawn from one side only, it gets a back."""
    a, b = Vector(root), Vector(tip)
    s = (b - a).cross(Vector((jit(1), jit(1), .2))).normalized() * wide / 2
    m, c = a.lerp(b, .55) + Vector((0, 0, droop * (b - a).length)), tint(col, .16)
    for back in (0, 1) if p.mat == GOODS else (0,):
        i = [p.v(*q) for q in (a - s * .5, a + s * .5, m + s, m - s, b)]
        p.col += [(*(q * k for q in c), swing * t if p.mat == CLOTH else 0) for k, t in ((.6, 0), (.6, 0), (1, .4), (1, .4), (1.15, 1))]
        for f in ((i[0], i[1], i[2], i[3]), (i[3], i[2], i[4])):
            p.faces.append((tuple(reversed(f)) if back else f, ((0, 0),) * len(f)))


def tuft(p, x, y, z, n, h, wide=.06, cols=GRASS):
    for _ in range(n):
        f, r, k = rng.uniform(0, TAU), rng.uniform(.15, .6), h * rng.uniform(.6, 1.1)
        blade(p, at(x + .07 * math.cos(f), y - .03, z + .07 * math.sin(f)), at(x + r * k * math.cos(f), y + k * (1.1 - r * .6), z + r * k * math.sin(f)), wide, rng.choice(cols))


def mound(x, z, r, h, flat=1.0):
    """Trodden earth heaped at a post's foot."""
    u0 = rng.uniform(0, 4)
    rings = [[tuple(at(x + r * s * math.cos(TAU * k / 9) * (1 + jit(.08)), y, z + r * s * flat * math.sin(TAU * k / 9) * (1 + jit(.08)))) for k in range(9)] for s, y in ((1, -.06), (.8, h * .6), (.35, h))]
    Part("mound", TI).loft(rings, lambda k, _i, j: (u0 + j * .25, band_v("earth", .12 * k)), lambda _e, i, _c: (u0 + .1 * (i % 3), band_v("earth", .1)))


def ragged(x, y, z, wide, drop, col, swing=.7):
    """A long narrow cloth, torn at its foot."""
    sheet([at(x + wide * k, y + jit(.01), z) for k in (-.5, -.17, .17, .5)], (0, 0, -drop), [tint(col, .05)], swing, 5, 0, .16)


# --- the barred gate

def gate_closed():
    for s, top, slant in ((-1, 5.05, .09), (1, 5.30, -.11)):
        hewn(s * 2.25, 0, .50, .46, -.2, top, slant, (3.0, .86))
        coil(s * 2.25, 0, .225, .21, 4.03, 4, .042)
        coil(s * 2.25, 0, .25, .23, 1.0, 2, .045)
        mound(s * 2.25, 0, .42, .13)
    for s in (1, -1):
        beam((-2.62, 4.17, s * .27), (2.62, 4.24, s * .27), .13, .03)
    n = 14
    for k in range(n):
        x0 = -1.98 + 3.96 * k / n
        picket(x0 - .005, x0 + 3.96 / n + .005, 3.74, 4.36 if k == 9 else 4.62 + .42 * math.sin(math.pi * (k + .5) / n) + jit(.13), .10 + .02 * (k % 2), .06, .04 if k == 9 else .2)
    for s in (-1, 1):  # the leaves: every other board stands proud, so the door has deep upright shadows
        for k in range(8):
            x0, proud, back = s * 1.0 - .985 + .24625 * k, .035 * (k % 2), -.035 + .01 * (k % 2)  # they overlap: open cracks glitter in the filter
            if s < 0 and k in (4, 5):  # the watch slot is sawn out of two boards
                plank(x0 - .004, x0 + .250, .1, 1.26, back, .035 + proud)
                plank(x0 - .004, x0 + .250, 1.54, 3.87, back, .035 + proud)
                continue
            plank(x0 - .004, x0 + .250, .07 + rng.uniform(0, .03), 3.88 - rng.uniform(0, .05), back, .035 + proud)
        for y in (.55, 2.05, 3.45):
            plank(s * 1.0 - .95, s * 1.0 + .95, y - .1, y + .1, -.125, -.035, "x")
        beam((s * 1.92, -.02, 0), (s * 1.92, 4.05, 0), .06, 0, 1, 6, 0)
        plank(s * 2.045 - .08, s * 2.045 + .08, .02, 4.45, -.02, .02)  # the jamb: no sky between leaf and post
        plank(s * 1.86 - .14, s * 1.86 + .14, -.05, .12, -.16, .16, "x")
    # the watch slot: dark behind, a heavy frame, two sticks
    plank(-1.02, -.50, 1.24, 1.56, -.06, -.036, "x", 0)
    dark(-1.01, -.51, 1.25, 1.55, -.034, -.02)
    for y in (1.14, 1.54):
        plank(-1.06, -.44, y, y + .12, .03, .13, "x")
    for x in (-.86, -.66):
        beam((x, 1.24, .03), (x, 1.56, .03), .022, 0, 1, 5, 0)
    # the street face: a heavy strip over the joint, three clamps, and one corner mended with whatever was there
    plank(-.10, .10, .06, 3.80, .03, .17, "z", 0)
    for s in (-1, 1):
        for y in (.62, 1.96, 3.08):
            plank(s * 1.03 - .92, s * 1.03 + .92, y - .14, y + .14, .06, .16, "x")
            for x in (-.62, .62) if y != 1.96 else (.62 * -s,):  # rope through the boards
                q = s * 1.03 + x
                rope("lashings", [at(q - .03, y - .20, .05), at(q - .01, y - .13, .17), at(q + .01, y + .13, .17), at(q + .03, y + .20, .05)], [(0, -1, 0)] * 4, .13, .035)
    for y, x0, x1, tilt in ((.98, .55, 1.96, .05), (1.27, .72, 1.98, -.07), (1.56, .48, 1.90, .03)):
        tilted(x0, x1, y, .25, .07, .125, tilt)
    beam((-2.0, -.01, 0), (2.0, -.01, 0), .12, .01)
    # -z: the bar, its hooks, the handles
    plank(-1.72, 1.66, 1.12, 1.38, -.30, -.14, "x", 1)
    for x in (-1.35, -.55, .55, 1.35):
        plank(x - .07, x + .07, .98, 1.12, -.36, -.035)
        plank(x - .07, x + .07, 1.10, 1.46, -.36, -.295)
    for s in (-1, 1):
        plank(s * .22 - .04, s * .22 + .04, 1.5, 2.0, -.20, -.13)
        for y in (1.55, 1.95):
            plank(s * .22 - .035, s * .22 + .035, y - .04, y + .04, -.14, -.03)
    # the officials' cloth, both faces; it has hung there for years
    for s in (1, -1):
        ragged(-1.55, 4.24, s * .415, .46, 1.75, OFFICIAL)
        ragged(1.55, 4.29, s * .415, .46, 1.35, OFFICIAL)
    p = skin()
    for x, y, z, n_, h in ((-2.05, .08, .33, 9, .55), (2.5, .08, .30, 6, .7), (-2.4, .08, -.34, 5, .6), (-2.25, 5.03, 0, 7, .42), (.55, 4.30, .27, 4, .35)):
        tuft(p, x, y, z, n_, h)


# --- the one-way gate

def shortcut_panel():
    """Lifted straight up between the frame's two beams: nothing may pass z -.22 or +.19."""
    n = 20
    for k in range(n):
        x0 = -2.97 + 5.94 * k / n
        plank(x0 - (.004 if k else 0), x0 + 5.94 / n + (.004 if k < n - 1 else 0), .01 + rng.uniform(0, .04), 2.98 - rng.uniform(0, .05), -.075 - .035 * (k % 2), -.01 * (k % 2))
    # +z, the side it opens from: cross boards, a bar in hooks, two ropes, a pale worn handle
    for y in (.45, 2.55):
        plank(-2.95, 2.95, y - .12, y + .12, 0, .08, "x")
    plank(-2.80, 2.80, 1.27, 1.51, .075, .17, "x", small.DOOR_BAND)
    for x in (-2.3, -.85, .85, 2.3):
        plank(x - .08, x + .08, 1.12, 1.27, -.01, .19)
        plank(x - .08, x + .08, 1.27, 1.34, .17, .19)
        plank(x - .08, x + .08, 1.51, 1.66, -.01, .09)
    for x in (-1.45, 1.45):
        cord([(x, .42, .10), (x, 1.40, .15), (x, 3.06, .15)], .042)
        lump_rope(x, .47, .11)
        lump_rope(x, 2.55, .12)
    # -z, no way in: boarded over with anything, two sharpened poles crossed on top, thorn canes stuffed in below
    for y, x0, x1, tilt, band in ((2.42, -2.7, 1.1, .10, 4), (2.12, -.9, 2.9, -.13, 1), (1.62, -2.9, .6, -.09, 5), (1.30, -.5, 2.8, .12, 2), (.92, -2.75, 1.9, .07, 0)):
        tilted(x0, x1, y, .25, -.165, -.10, tilt, band)
    ropes = Part("lashings", TI)
    for a, b in ((-2.6, 2.3), (2.75, -2.2)):
        pole("spike", [at(a, .12, -.17), at((a + b) / 2, 1.5, -.165 + jit(.004)), at(b, 2.70, -.17)], .055, 6)
    for x, y in ((.02, 1.5), (-1.95, .5), (2.08, .52)):
        lash_at(ropes, x, y, -.225, "x")
    for x0, x1, h in ((-2.75, -1.5, 1.15), (-2.5, -2.85, 1.75), (-2.6, -.7, .70), (-2.2, -2.7, .55), (-1.9, -1.1, .42), (.3, 1.2, .38), (2.7, 1.6, .95), (2.55, 2.85, 1.3), (2.6, .9, .50)):
        bramble(x0, x1, h)


def bramble(x0, x1, h):
    """A cane grown up the shut leaf from its foot and fallen over: nobody has opened it from here for years. Flat, as it lifts too."""
    p, n = skin(), 7
    pts = [(x0 + (x1 - x0) * (k / n) ** 1.3 + jit(.03), .05 + h * math.sin(math.pi * .80 * (k / n) ** .8) + jit(.03)) for k in range(n + 1)]
    for k, (x, y) in enumerate(pts):
        r = .030 * (1 - .6 * k / n)
        p.col += [(*tint((.24, .16, .11), .15), 0)] * 3
        for f in (0, TAU / 3, 2 * TAU / 3):
            p.v(*at(x + r * math.sin(f), y + r * math.sin(f), -.18 + r * math.cos(f)))
    for k in range(n):
        for i in range(3):
            p.faces.append(((3 * k + i, 3 * k + (i + 1) % 3, 3 * k + 3 + (i + 1) % 3, 3 * k + 3 + i), NONE4))
    for a, b in zip(pts, pts[1:]):
        for t in (.05, .3, .55, .8):
            q = rng.uniform(.11, .25)
            x, y, f = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, rng.uniform(0, TAU)
            blade(p, at(x, y, -.19), at(x + q * math.cos(f), max(.06, y + q * math.sin(f)), -.215), q * .7, rng.choice(EVERGREEN + GRASS[:1] + ((.42, .20, .11),)), 0, 0)


def lump_rope(x, y, z):
    for m in (1, -1):
        rope("lashings", [at(x - .12, y - .13 * m, z - .06), at(x - .03, y - .03 * m, z + .055), at(x + .03, y + .03 * m, z + .055), at(x + .12, y + .13 * m, z - .06)], [(0, -1, 0)] * 4, .07, .02)


def shortcut_frame():
    for s, top in ((-1, 3.82), (1, 3.62)):
        hewn(s * 3.25, 0, .50, .80, -.2, top, s * .07, None, .11)
        coil(s * 3.25, 0, .25, .40, 3.0, 5, .038, .11)
        mound(s * 3.25, 0, .46, .12, 1.2)
    beam((-3.5, 3.18, .30), (3.5, 3.22, .30), .10, .015, 4)
    beam((-3.5, 3.2, -.30), (3.5, 3.17, -.30), .07, .012, 4, 7)
    n = 20
    for k in range(n):  # a toothed screen on the shut side: the leaf rises behind it
        x0 = -2.99 + 5.98 * k / n
        picket(x0 - .005, x0 + 5.98 / n + .005, 2.74 - rng.uniform(0, .10), 3.42 if k == 6 else rng.uniform(3.62, 3.95), -.39 - .015 * (k % 2), .05, .2)
    for s in (-1, 1):  # the lifting ropes go over the beam, along it, and down to a stone
        x = s * 1.45
        coil(x, .30, .10, .11, 3.10, 3, .03, .045)
        cord([(x, 3.33, .28), (s * 2.3, 3.335, .31), (s * 3.2, 3.33, .34), (s * 3.25, 3.24, .46)], .04)
        cord([(s * 3.25, 3.28, .46), (s * 3.25, 1.28, .53)], .04)
        for z in (-.275, .235):  # the slot the leaf runs in; it also shuts the crack beside the post
            plank(s * 2.96 - .07, s * 2.96 + .07, -.05, 3.05, z - .03, z + .03)
        boulder((s * 3.25, 1.05, .60), (.20, .24, .19), (.36, .33, .28), CLOTH)
        for f in (0, 1):
            pts = [(math.cos(TAU * k / 8) * .212, math.sin(TAU * k / 8) * .255) for k in range(9)]
            rope("lashings", [at(s * 3.25 + (a if f else 0), 1.05 + b, .60 + (0 if f else a * .95)) for a, b in pts], [(a, 0, b) if f else (0, -a, b) for a, b in pts], .06, .03)
    p = skin()
    for x, y, z, n_, h in ((-3.05, .08, .45, 8, .5), (3.4, .08, -.5, 9, .6), (-3.35, .08, -.5, 8, .55), (-3.25, 3.8, 0, 8, .4)):
        tuft(p, x, y, z, n_, h)


# --- the shrine

def boulder(c, half, col, slot=GOODS, top=None, foot=None, sides=8):
    """An uneven rock with flat facets (named "slab" so its edges stay sharp). `top` cuts it off level; `foot` = colour at the ground."""
    p = Part("slab", slot)
    p.col, rings = [], []
    rows = ((-1, .85), (-.6, 1.06), (.1, 1.0), (.7, .93), (.92, .78))
    wide = [1 + jit(.15) for _ in range(sides)]
    for h, r in rows:
        ring = []
        for k in range(sides):
            f = TAU * (k + .5) / sides
            y = c[1] + half[1] * h + (jit(half[1] * .20) if -1 < h < .92 else 0)
            y = min(y, top) if top is not None else y
            q = r * wide[k] * (1 + jit(.07))
            ring.append(p.v(*at(c[0] + half[0] * q * math.copysign(abs(math.cos(f)) ** .75, math.cos(f)), y, c[2] + half[2] * q * math.copysign(abs(math.sin(f)) ** .75, math.sin(f)))))
            g = tint(col, .12)
            p.col.append((*(mix(foot, g, (h + 1) * 1.6 + jit(.25)) if foot else g), 0.0))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            p.faces.append(((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]), NONE4))
    p.faces += [(tuple(reversed(rings[0])), ((0, 0),) * sides), (tuple(rings[-1]), ((0, 0),) * sides)]


def straw_rope(pts, radii, slot=CLOTH, lobes=2, sides=12, twist=3.4):
    """A thick twisted rope: a clover-shaped section that turns as it goes."""
    pts = [Vector(q) for q in pts]
    s, t = small.frame(pts[-1] - pts[0])
    along, rings = 0, []
    u = [0.0]
    for k, (q, r) in enumerate(zip(pts, radii)):
        if k:
            along += (q - pts[k - 1]).length
            u.append(along)
        rings.append([q + (s * math.cos(f) + t * math.sin(f)) * r * (.70 + .42 * abs(math.cos(lobes * (f - twist * along) / 2))) for f in (TAU * i / sides for i in range(sides))])
    p = Part("straw_roll", slot)
    p.loft([[tuple(v) for v in g] for g in rings], lambda k, i, j: (u[k] + .12 * j, band_v("side", .06 * min(j, sides - j))), lambda _e, i, _c: (u[0] + .02 * i, band_v("cut", .1 + .02 * (i % 3))))
    p.col = [(*tint(tuple(q * (.38 + .68 * abs(math.cos(lobes * (TAU * i / sides - twist * u[k]) / 2))) for q in STRAW), .17), 0.0) for k in range(len(rings)) for i in range(sides)]


def tassel(x, y, z, long, r):
    """A bundle of straw tied at its neck, its ends loose."""
    straw_rope([at(x, y - long * q, z) for q in (0, .17, .22, .45, .72)], [r * .8, r * .9, r * .62, r * 1.05, r * 1.1], CLOTH, 7, 7, 0)
    p = skin()
    for k in range(9):
        f = TAU * k / 9
        blade(p, at(x + r * .7 * math.cos(f), y - long * .62, z + r * .7 * math.sin(f)), at(x + r * 1.5 * math.cos(f), y - long * rng.uniform(.88, 1.08), z + r * 1.5 * math.sin(f)), r * .75, STRAW, .15, 0)


def zigzag(x, y, z, wide, step, folds, swing=.5, face=1, slot=CLOTH):
    """White bark folded like a stair, hung by its top. On GOODS only its front is drawn."""
    p = skin(slot)
    side, x0, y0 = rng.choice((-1, 1)), x, y
    for k in range(folds):
        c, a = tuple(q * (1 - .10 * (k % 2)) for q in tint(BARK, .03)), swing * k / folds
        q = [(x0 - wide / 2, y0), (x0 + wide / 2, y0), (x0 + wide / 2 + side * .09, y0 - step), (x0 - wide / 2 + side * .09, y0 - step)]
        ids = [p.v(*at(px, py, z + face * .025 * (k % 2) + jit(.006))) for px, py in q]
        p.col += [(*c, a)] * 2 + [(*c, swing * (k + 1) / folds)] * 2
        p.faces.append((tuple(reversed(ids)) if slot == GOODS else tuple(ids), NONE4))
        x0, y0 = x0 + side * wide * .42, y0 - step * .86
        side = -side


def shrine_gate():
    for s in (-1, 1):  # whole trunks, thick at the foot
        pole("post", [at(s * 1.53, -.2, 0), at(s * 1.51, .5, .01), at(s * 1.49, 1.6, -.02), at(s * 1.5, 2.86, 0)], .195, 10, .22)
    pole("beam", [at(-2.06, 2.96, .01), at(-1.2, 2.91, 0), at(0, 2.88, .02), at(1.1, 2.90, 0), at(2.0, 2.99, 0)], .165, 10, .14)
    pole("beam", [at(-1.72, 2.36, 0), at(0, 2.33, .01), at(1.72, 2.37, 0)], .085, 8, .06)
    for s in (-1, 1):
        coil(s * 1.5, 0, .165, .165, 2.62, 4, .034, .07)
    n, pts, radii = 22, [], []
    for k in range(n + 1):  # the great straw rope sags across the front
        q = 2 * k / n - 1
        pts.append(at(1.74 * q, 2.38 + .34 * q * q, .27 - .04 * q * q))
        radii.append(.075 + .125 * (1 - abs(q) ** 2.2))
    straw_rope(pts, radii)
    for s in (-1, 1):
        tassel(s * 1.73, 2.74, .26, .72, .10)
    for x in (-.98, -.42, .42, .98):  # straw tassels; the middle stays open, so the ember shows
        y = 2.24 + .34 * (x / 1.74) ** 2
        tassel(x, y, .30, .46, .062)
    for x in (-1.24, -.70, .70, 1.24):
        zigzag(x, 2.30 + .34 * (x / 1.74) ** 2, .40, .24, .25, 4 if abs(x) > 1 else 3)
    p = skin()
    for s in (-1, 1):  # an evergreen branch tied to each post, with long white streamers
        x = s * 1.72
        beam((x, 1.35, .10), (x + s * .12, 3.75, .04), .03, .03, 3, 5, .5)
        coil(s * 1.55, .03, .20, .18, 1.75, 3, .028, .07)
        for k in range(64):
            h = rng.random() ** .8
            y, f = 2.05 + 1.75 * h, rng.uniform(0, TAU)
            r = .08 + .27 * (1 - h) ** .6
            c = Vector((x + s * .11 * h + r * math.cos(f) * .9, y, .06 + r * math.sin(f)))
            blade(p, at(*c), at(c.x + .22 * math.cos(f), c.y + rng.uniform(-.02, .2), c.z + .22 * math.sin(f)), .13, rng.choice(EVERGREEN), .2)
        for dx, dz, drop in ((.12, .22, 1.85), (-.12, .25, 1.45), (.30, .02, 1.6)):
            sheet([at(x + s * dx + e, 3.12, .08 + dz) for e in (-.08, .08)], (0, 0, -drop), [BARK], .8, 6, 0, .1)


def flat_stones():
    """The platform: 3.4 x 2.6, its top level at y .3; every row has its own joints and the rim stones reach into the ground."""
    slab("earth", -1.60, 1.60, -.1, .278, -2.20, .20, MOSS)
    line_ = [[z + (jit(.07) if 0 < j < 4 else 0) for _ in range(3)] for j, z in enumerate((-2.3, -1.72, -1.02, -.42, .3))]
    edge = lambda j, x: line_[j][0] + (line_[j][1] - line_[j][0]) * (x + 1.7) / 1.7 if x < 0 else line_[j][1] + (line_[j][2] - line_[j][1]) * x / 1.7  # noqa: E731
    for j, n in enumerate((4, 3, 5, 4)):
        cuts = [-1.7] + [-1.7 + 3.4 * (i + jit(.24)) / n for i in range(1, n)] + [1.7]
        for i in range(n):
            a, b, rim = cuts[i], cuts[i + 1], i in (0, n - 1) or j in (0, 3)
            t0, t1 = (0 if i == 0 else jit(.06)), (0 if i == n - 1 else jit(.06))
            q = [(a + t0, edge(j, a)), (b + t1, edge(j, b)), (b - t1, edge(j + 1, b)), (a - t0, edge(j + 1, a))]
            q = [v for (px, pz), (nx, nz) in zip(q, q[1:] + q[:1]) for v in ((px + (nx - px) * .10, pz + (nz - pz) * .10), (px + (nx - px) * .90, pz + (nz - pz) * .90))]  # corners off
            mx, mz = (a + b) / 2, (edge(j, a) + edge(j + 1, b)) / 2
            c = tint(mix(STONE, (.47, .42, .33), rng.random()), .22)
            p = Part("slab", GOODS)
            p.col, rings = [], []
            for y, g, k in ((-.15 if rim else .2, .02, None), (.10 if rim else .24, 0, .75), (.255, .02, 1), (.30, .075, 1.15)):
                ring = []
                for px, pz in q:
                    d = math.hypot(px - mx, pz - mz)
                    s = 1 - (g + (.03 if y > 0 else 0) + (jit(.02) if y == .10 else 0)) / d
                    ring.append(p.v(*at(mx + (px - mx) * s, y, mz + (pz - mz) * s)))
                    p.col.append((*(MOSS if k is None else mix(tuple(v * k for v in c), MOSS, .55 if rng.random() < .22 else 0)), 0.0))
                rings.append(ring)
            m = len(q)
            for u, w in zip(rings, rings[1:]):
                for k in range(m):
                    p.faces.append(((u[k], u[(k + 1) % m], w[(k + 1) % m], w[k]), NONE4))
            p.faces += [(tuple(reversed(rings[0])), ((0, 0),) * m), (tuple(rings[-1]), ((0, 0),) * m)]


def flame():
    """Coals in the bowl and three leaning tongues of fire; the colours' alpha glows (town_goods.gdshader)."""
    lathe("coals", at(0, 1.25, -1.6), [(.21, 0, None), (.17, .06, None), (.06, .09, None)], (.07, .05, .045), 9)
    for x, z, high, fat, lean in ((.0, .0, .46, .115, .05), (-.085, .035, .29, .075, -.06), (.08, .045, .33, .08, .09)):
        p, rings, sides = Part("flame", GOODS), [], 7
        p.col = []
        for r, h, c in ((.55, 0, (.95, .50, .10, .32)), (1, .18, (1, .52, .09, .34)), (.80, .42, (1, .36, .05, .28)), (.38, .72, (.95, .20, .03, .22)), (.04, 1, (.75, .10, .02, .14))):
            rings.append([p.v(*at(x + lean * h * h + fat * r * math.cos(TAU * k / sides + 2 * h), 1.28 + high * h, z - 1.6 + fat * r * math.sin(TAU * k / sides + 2 * h))) for k in range(sides)])
            p.col += [c] * sides
        for a, b in zip(rings, rings[1:]):
            p.faces += [((a[k], b[k], b[(k + 1) % sides], a[(k + 1) % sides]), ((0, 0),) * 4) for k in range(sides)]
        p.faces.append((tuple(rings[-1]), ((0, 0),) * sides))


def shrine_base():
    flat_stones()
    boulder((0, .72, -1.6), (.50, .52, .39), (.44, .42, .37), GOODS, 1.19, MOSS, 7)
    ring = [at(.56 * math.cos(TAU * k / 14), .80 + .09 * math.cos(TAU * k / 14), -1.6 + .46 * math.sin(TAU * k / 14)) for k in range(15)]
    straw_rope_ring(ring, .05)
    for x in (-.24, .20):
        zigzag(x, .72, -1.10, .17, .13, 3, 0, 1, GOODS)
    # the fire bowl under the ember, black inside
    lathe("dish", at(0, 1.18, -1.6), [(.13, 0, None), (.25, .07, None), (.29, .13, None), (.26, .13, None), (.20, .07, SOOT)], (.30, .20, .15), 12)
    # small offerings
    dish(at(-.62, .29, -1.12), .30, .15)
    lathe("heap", at(-.62, .42, -1.12), [(.11, 0, None), (.08, .05, None), (.02, .09, None)], SALT, 8)
    dish(at(.60, .29, -1.05), .28, .17)
    for x, z in ((.56, -1.02), (.65, -1.05), (.60, -1.10)):
        lump("fruit", at(x, .48, z), (.045, .045, .04), (.72, .42, .20))
    jar(at(.78, .29, -1.52), .28, .40, DARKCLAY)
    jar(at(-.80, .29, -1.60), .24, .32)
    bowl(at(-.93, .29, -1.18), .18, .09)
    p = skin(GOODS)
    for x, z, n, h in ((-1.72, .30, 9, .42), (1.70, .05, 8, .36), (-1.74, -1.1, 8, .40), (1.74, -1.7, 9, .45), (-.55, -2.33, 8, .4), (.9, -2.34, 8, .45), (.45, -1.95, 7, .34), (.62, .32, 5, .22)):
        tuft(p, x, .02 if z != -1.95 else .30, z, n, h, .055)
    flame()


def straw_rope_ring(pts, r):
    p = Part("coil", GOODS)
    p.col, rings = [], []
    m = len(pts) - 1
    for k, q in enumerate(pts[:-1]):
        out = (q - at(0, q.z, -1.6)).normalized()
        rings.append([p.v(*(q + out * r * math.cos(TAU * i / 6) + Vector((0, 0, r * math.sin(TAU * i / 6))))) for i in range(6)])
        p.col += [(*(v * (.8 + .35 * ((i + k) % 3 == 0)) for v in (.60, .48, .28)), 0.0) for i in range(6)]
    for k in range(m):
        a, b = rings[k], rings[(k + 1) % m]
        for i in range(6):
            p.faces.append(((a[i], a[(i + 1) % 6], b[(i + 1) % 6], b[i]), NONE4))


if __name__ == "__main__":
    run({"gate_closed": gate_closed, "shortcut_panel": shortcut_panel, "shortcut_frame": shortcut_frame, "shrine_gate": shrine_gate, "shrine_base": shrine_base}, 1227)
