"""Hung on walls and under eaves. See dress_kit.py for the axes.
    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/dress_eaves.py [piece ...] [out=<folder>]"""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dress_kit import *  # noqa: E402,F403


def awning():
    """Three bark-dark boards on two crooked braces, hung out of level over a window or a work place."""
    lean = .08
    for k in range(4):
        x0 = -.92 + .46 * k
        y0, y1 = 2.31 - lean * (k + .5) / 4, 2.17 - lean * (k + .5) / 4 + jit(.02)
        up, out, p = .028 * (k % 2), .53 + jit(.03), Part("roof_board", TI)
        rings = [[tuple(at(x, y + up + h, z)) for x, h in ((x0 - .03, 0), (x0 + .49, 0), (x0 + .49, -.035), (x0 - .03, -.035))] for y, z in ((y0, .02), (y1, out))]
        p.loft(rings, lambda i, _e, j: (.55 * i, band_v("bark", .02 + (0, .5, .52, .02, .02)[j] * .9)), lambda _e, _i, co: (co.x, band_v("bark", .1)))
    bar((-1.02, 2.125, .40), (1.0, 2.055, .40), .04, 2, .015, 5)
    for x, y in ((-.78, 2.10), (.76, 2.04)):
        bar((x, y - .52, .06), (x + jit(.05), y, .40), .036, 1, 0, 5)
    stone(-.35, 2.27, .24, .10)
    stone(.55, 2.22, .28, .09)


def shelf():
    """A plank on two pegs with a household's pots; one more row hangs below it by the neck."""
    board("shelf", -.72, .72, -.40, -.08, 1.12, 1.17, "x", band=small.DOOR_BAND)
    for x in (-.55, .55):
        bar((x, .84, .07), (x, 1.10, .36), .032, 1, 0, 4)
    for x, w, h, c in ((-.54, .28, .36, CLAY), (-.20, .22, .26, PALECLAY), (.10, .26, .32, DARKCLAY), (.54, .25, .20, CLAY)):
        rh.pot(at(x, 1.17, .24), w, h, c)
    rh.pot(at(.36, 1.17, .28), .15, .17, PALECLAY)
    for x, y, w in ((-.30, .70, .20), (.06, .62, .23), (.36, .74, .18)):
        rh.hung_pot(x, 1.12, y, .22, w)


def eave_gourds():
    """A gourd vine led along under the eave from one corner; pale gourds of all sizes, a few white flowers."""
    pts = line(at(-1.12, 2.20, .20), at(1.10, 2.23, .22), .10, .02, .05, 6)
    stem = [at(-1.18, -.02, .16), at(-1.05, .8, .12), at(-1.20, 1.5, .16), at(-1.12, 2.20, .20)]
    pole("vine", stem, .022, 4)
    leafy(pts, 104, .135)
    leafy(stem[1:], 36, .13)
    for x, d, k in ((-.80, .30, 1.25), (-.48, .17, .85), (-.12, .36, 1.45), (.22, .20, 1.0), (.52, .33, 1.2), (.88, .19, .8)):
        lathe("gourd", at(x, 2.13 - d - .30 * k, .22), [(.02 * k, 0, None), (.088 * k, .06 * k, None), (.085 * k, .14 * k, None), (.045 * k, .21 * k, None), (.012, .32 * k, None)], tint(GOURD, .1), 7)
        bar((x, 2.11 - d, .22), (x, 2.17, .21), .012, 1, 0, 3)
    flowers([(rng.uniform(-1, 1), 2.10 + jit(.06), .29) for _ in range(6)], WHITE, .05, True)


def eave_fish():
    """The fisher's: split fish on a pole, a gathered net and its floats, a paddle against the wall."""
    bar((-1.05, 2.10, .24), (1.02, 2.06, .24), .035, 2, .02, 5)
    for x in (-.86, .84):
        bar((x, 2.09, .24), (x, 2.28, .06), .022, 1, 0, 4)
    for k in range(6):
        rh.fish(-.82 + .17 * k, 2.03, .24, .40 + jit(.05))
    p = Part("net", CLOTH)  # hung in one thick fold
    p.col, p.open = [], True
    n, m = 7, 6
    for a in range(n + 1):
        t = a / n
        half = .34 * (1 - .55 * math.sin(math.pi * min(1, t * 1.1))) + .05 * t
        for i in range(m + 1):
            x = .56 + half * (2 * i / m - 1)
            p.v(*at(x, 2.08 - 1.25 * t + jit(.02), .24 + (.09 if i % 2 else -.05) * (.4 + .6 * t)))
            p.col.append((*(q * (1.15 if i % 2 else .6) for q in rh.NET), .35 * t))
    for a in range(n):
        for i in range(m):
            f = a * (m + 1) + i
            p.faces.append(((f, f + 1, f + m + 2, f + m + 1), ((0, 0),) * 4))
    for k in range(4):
        x = .30 + .17 * k
        slab("float", x - .06, x + .06, .74 + .05 * (k % 2), .84 + .05 * (k % 2), .28, .34, rh.PALEWOOD)
    rh.paddle((-1.0, .06, .36), (-.70, 1.80, .10))
    rh.trap(-.25, 1.12, .24, .62, .30)


def sheaf(x, y, z, long, c, millet):
    """Stalks tied at the neck and hung head down: they fan out below the knot, millet with a fat head on each."""
    p = Part("sheaf", CLOTH)
    p.col, p.open = [], True
    for k in range(13):
        f = TAU * k / 13 + jit(.2)
        out, l = rng.uniform(.03, .13), long * rng.uniform(.78, 1.05)
        ox, oz = math.cos(f) * out, math.sin(f) * out * .8
        wide, belly = (.034, .74) if millet else (.045, .50)
        a, tip = at(x, y, z), at(x + ox, y - l, z + oz)
        mid = [at(x + ox * belly + s * wide * math.sin(f + .8), y - l * belly, z + oz * belly + s * wide * math.cos(f + .8)) for s in (1, -1)]
        col = tint(c, .22)
        ids = [p.v(*q) for q in (a, mid[0], tip, mid[1])]
        p.col += [(*(q * .55 for q in col), 0.0), (*col, .06), (*(min(1, q * 1.1) for q in col), .12), (*col, .06)]
        p.faces.append((tuple(ids), ((0, 0),) * 4))
    lathe("knot", at(x, y - .13, z), [(.036, 0, None), (.042, .05, None), (.03, .13, None)], tuple(q * .6 for q in c), 5)


def eave_bundles():
    """The field hand's: millet heads and radish leaves tied upside down along a pole, a rolled mat above the damp."""
    bar((-1.02, 2.14, .22), (1.05, 2.10, .22), .035, 2, .02, 5)
    for x in (-.84, .86):
        bar((x, 2.12, .22), (x, 2.30, .06), .022, 1, 0, 4)
    for k in range(8):
        x, long = -.84 + .235 * k, rng.uniform(.42, .62)
        c = ((.62, .47, .20), (.30, .31, .17), (.70, .56, .28), (.42, .30, .18))[k % 4]
        sheaf(x, 2.12, .22, long, c, k % 2 == 0)
    q = [at(x, 1.30, .20) for x in (-.62, .08, .78)]
    straw_roll("mat_roll", q, .10, 7)
    for x in (-.40, .55):
        bar((x, 1.17, .22), (x, 1.17, .06), .03, 1, 0, 4)


PIECES = {"dress_awning": checked("awning", awning), "dress_shelf": checked("shelf", shelf), "dress_eave_gourds": checked("eave_gourds", eave_gourds), "dress_eave_fish": checked("eave_fish", eave_fish), "dress_eave_bundles": checked("eave_bundles", eave_bundles)}
run(PIECES, 4200)
