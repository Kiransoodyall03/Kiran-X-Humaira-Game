"""What people built on where there was no room: a roof thrown across a gap, lofts on the neighbour's thatch, a patched porch, a shed in a
crack. Godot axes, x along the wall it leans on, z towards the street, real heights. Their collision is in ../<piece>.tscn; what hangs
over a street stays above 3.3 m.
    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/squeeze.py [piece ...] [out=<folder>]"""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dress_kit import *  # noqa: E402,F403


def strip(p0, p1, side, up, thick, slot, band, steps=2, sag=0.0, name=None):
    """A slab of thatch, bark or board from p0 to p1 (Godot points, its upper face), `side` = its width as a vector."""
    a, b, w = at(*p0), at(*p1), at(*side)
    n = (b - a).cross(w).normalized()
    n = n if n.z > 0 else -n
    long, wide, u0, v0 = (b - a).length, w.length, rng.uniform(0, 4), rng.uniform(0, .06)
    rings = []
    for k in range(steps + 1):
        q = a.lerp(b, k / steps) + n * up - Vector((0, 0, sag * math.sin(math.pi * k / steps)))
        rings.append([q, q + w, q + w - n * thick, q - n * thick])
    across = [0, wide, wide + thick, 2 * wide + thick, 2 * (wide + thick)]
    if slot == TH:
        uv = lambda k, _i, j: (u0 + across[j], band_v(band, min(.88, long * (1 - k / steps))))  # noqa: E731
        cap = lambda _e, i, _co: (u0 + .1 * i, band_v("cut", .05 + .2 * (i > 1)))  # noqa: E731
    else:
        across = [0, wide, wide + thick, thick, 0]  # back again on the other face, or its grain smears
        uv = lambda k, _i, j: (u0 + long * k / steps, band_v(band, v0 + min(across[j], .2)))  # noqa: E731
        cap = lambda _e, i, _co: (u0 + .1 * i, band_v(band, v0))  # noqa: E731
    Part(name or ("roof_straw" if slot == TH else "roof_board"), slot).loft(rings, uv, cap)


def any_board():
    return "board%d" % rng.randrange(small.WALL_BANDS)


def plank(a, b, side, thick=.045, band=None):
    strip(a, b, side, 0, thick, TI, band or any_board(), 1, name="wall_board")


def fringe(a, b, drop, n, floor=0.0):
    """Loose straw hanging from an edge, none of it below `floor`."""
    p = Part("strands", CLOTH)
    p.col, p.open = [], True
    a, b = at(*a), at(*b)
    d = (b - a).normalized()
    for k in range(n):
        q = a.lerp(b, (k + rng.random()) / n)
        w, fall = d * rng.uniform(.03, .07), min(rng.uniform(.4, 1.0) * drop, q.z - floor)
        c = tint(rng.choice(((.42, .37, .27), (.34, .30, .22), (.50, .44, .31))), .12)
        ids = [p.v(*v) for v in (q - w, q + w, q + d * jit(.08) - Vector((0, 0, fall)))]
        p.col += [(*c, 0.0)] * 2 + [(*c, .12)]
        p.faces.append((tuple(ids), ((0, 0),) * 3))


def mat_on(a, b, down, dark_=1.0):
    """A rush mat hung from a to b."""
    a, b = at(*a), at(*b)
    sheet([a.lerp(b, k / 5) for k in range(6)], at(*down), [tuple(q * k * dark_ for q in (.46, .41, .32)) for k in (1, .86, 1, .9, 1, .82)], .05, 6, 0, .10)
    p = parts[-1]
    p.col = [(*(q * (.68 if k // 6 % 2 else 1) for q in c[:3]), c[3]) for k, c in enumerate(p.col)]
    i, j, k = (p.verts[q] for q in p.faces[0][0][:3])
    if (j - i).cross(k - i).dot(at(0, 0, 1)) < 0:  # the cloth shader lights the other side as if from behind
        p.faces = [(tuple(reversed(ids)), uv) for ids, uv in p.faces]


def roof_gap():
    """Ridge along z between two gables. Whoever built it had five beams, no two alike."""
    def on(s, z, sx):  # s = 0 at the eave .. 1 at the ridge, which sags
        sag = .16 * math.cos(z / 2.45 * math.pi / 2)
        return (sx * 2.2 * (1 - s), 3.42 + (1.50 - sag) * s, z)
    for z, r in zip((-2.2, -1.15, .05, 1.05, 2.2), (.075, .06, .085, .055, .075)):
        pole("tie_pole", wobble(at(-2.15 - rng.uniform(0, .25), 3.42 + r * .3, z), at(2.15 + rng.uniform(0, .25), 3.43 + r * .3, z + jit(.12)), 4, .012), r, 7, .15)
        pole("post", [at(jit(.05), 3.42, z), at(jit(.05), 4.72 - .14 * math.cos(z / 2.45 * math.pi / 2), z)], .05, 6)
    pole("ridge_pole", [at(0, on(1, z, 1)[1] - .16, z) for z in (-2.45, -1.2, 0, 1.2, 2.45)], .075, 7)
    for k in range(6):
        z = -2.3 + .92 * k + jit(.08)
        for sx in (1, -1):
            a, b = on(-.04, z, sx), on(.99, z + jit(.10), sx)
            pole("rafter", [at(a[0], a[1] - .05, a[2]), at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - .13, z), at(b[0], b[1] - .12, b[2])], .04, 5)
    n = 7
    for sx in (1, -1):
        for c in range(3):
            for k in range(n):
                z0 = -2.45 + 4.9 * k / n
                if sx == 1 and (c, k) in ((1, 4), (1, 5)):  # the hole
                    continue
                if sx == -1 and c < 2 and 1 <= k <= 2:  # bark patch below
                    continue
                s0, s1 = c / 3 - (.03 + rng.uniform(0, .05)) * (c > 0), min(1.0, (c + 1) / 3 + .06)
                strip(on(s0, z0 - .02, sx), on(s1, z0 - .02, sx), (0, jit(.02), 4.9 / n + .05), .05 + jit(.02) - .012 * c, .13 + rng.uniform(0, .03), TH, "field_a" if (c + k) % 3 else "field_b")
    for k in range(4):
        z0 = -1.78 + .38 * k
        strip(on(-.02 + jit(.02), z0, -1), on(.68 + jit(.03), z0, -1), (0, 0, .42), .05 + .03 * (k % 2), .03, TI, "bark", 2)
    for s in (.14, .52):
        a, b = on(s, -1.95, -1), on(s, -.12, -1)
        rail((a[0], a[1] + .13, a[2]), (b[0], b[1] + .13, b[2]), .035, 4, .02)
    for z in (-1.9, -.55, .75, 1.95):  # old bundles along the ridge
        y = on(1, z, 1)[1]
        straw_roll("straw_roll", [at(jit(.05), y + .03, z - .72), at(jit(.05), y + .08, z), at(jit(.05), y + .03, z + .72)], .14 + jit(.02), 7)
    for sx in (1, -1):
        fringe(on(0, -2.4, sx), on(0, 2.4, sx), .10, 46, 3.33)
        spots = [on(rng.uniform(.1, .8), rng.uniform(-2.2, 2.2), sx) for _ in range(5)]
        tufts([(x, y + .06, z, rng.uniform(.22, .42), 6) for x, y, z in spots if not (sx == 1 and .2 < z < 1.7)], 0)
    for x, y, z in (on(.33, .95, 1), on(.36, 1.3, 1)):
        straw_roll("straw_roll", [at(x, y - .02, z - .3), at(x - .1, y - .06, z), at(x, y - .02, z + .25)], .05, 5)


def loft(shut):
    """A box of boards on somebody's thatch, its floor beams run far back into the straw."""
    F, W, D = 3.35, 1.1, 1.3

    def top(z):
        return 4.60 - .15 * z / D
    for x, r in zip((-.98, -.36, .33, .95), (.075, .065, .08, .07)):
        pole("tie_pole", wobble(at(x, F + .09, -D - .15), at(x + jit(.06), F + .085, D + rng.uniform(.0, .14)), 3, .008), r, 7, .1)
    for k in range(9):
        z = -D + .29 * k
        strip((-W - rng.uniform(0, .09), F + .21 + jit(.01), z), (W + rng.uniform(0, .09), F + .21 + jit(.01), z), (0, 0, .27), 0, .04, TI, any_board(), 1, name="wall_board")
    f = F + .20
    for sx in (1, -1):
        for z in (-D + .06, D - .06):
            pole("post", [at(sx * (W - .06), f, z), at(sx * (W - .05) + jit(.04), top(z) - .04, z)], .05, 6)
    for z in (-D, D):
        pole("lintel", wobble(at(-W - .15, top(z) - .06, z * .96), at(W + .15, top(z) - .05, z * .96), 3, .012), .045, 6)

    def wall(z_or_x, front, gaps=()):
        k, n = 0, 9 if front else 11
        for k in range(n):
            if k in gaps:
                continue
            t = -1 + 2 * k / n
            wide = 2 * (W if front else D) / n
            if front:
                plank((t * W, f - rng.uniform(.05, .28), z_or_x), (t * W + jit(.03), top(D) - .03 - rng.uniform(0, .05), z_or_x + jit(.012)), (wide - .008, 0, 0))
            else:
                z = t * D
                plank((z_or_x, f - rng.uniform(0, .10), z), (z_or_x + jit(.012), top(z) - .05, z + jit(.02)), (0, 0, wide - .008))
    if shut:
        slab("dark", -W + .07, W - .07, f, top(D) - .1, -D + .1, D - .09, SOOT, CLOTH)
        wall(D, True, (5, 6))
        wall(W, False, (8,))
        wall(-W, False, (3,))
        mat_on((.05, top(D) - .08, D + .07), (.72, top(D) - .05, D + .07), (.02, -.62, .03))
        rail((-W - .05, f + .42, D + .07), (W + .05, f + .48, D + .07), .03, 4)
        n = 6
        for k in range(n):
            x0 = -W - .16 + (2 * W + .32) * k / n
            strip((x0, top(-D) + .02, -D - .12), (x0, top(D) - .02 + jit(.03), D + .20 + jit(.07)), ((2 * W + .32) / n + .05, 0, 0), .035 + .03 * (k % 2), .03, TI, "bark", 2, .02)
        for z in (-.75, .72):
            rail((-W - .22, top(z) + .10, z), (W + .22, top(z) + .11, z), .035, 4, .02)
        for x, z in ((-.7, -.35), (.2, .30), (.75, -.5), (-.35, 1.0)):
            stone(x, top(z) + .12, z, .13 + jit(.03))
    else:
        slab("dark", -W + .1, W - .1, f, top(-D) - .12, -D + .08, -D + .16, SOOT, CLOTH)
        for k in range(8):  # hurdle, half high
            x = -W + .06 + .30 * k
            pole("batten", [at(x, f - .06, D), at(x + jit(.05), f + .50 + jit(.07), D)], .022, 5)
        for y in (.08, .17, .26, .35, .44):
            pts = [at(-W + .06 + .30 * k, f + y + jit(.015), D + (.03 if (k + int(y * 11)) % 2 else -.03)) for k in range(8)]
            pole("batten", pts, .020, 4)
        for sx in (1, -1):
            for k in range(4):
                z = -D + .1 + .33 * k
                plank((sx * W, f - .05, z), (sx * W, f + .45 + jit(.12), z + jit(.03)), (0, 0, .30))
        for x, z, h in ((-.72, .75, .55), (-.42, .82, .48), (-.62, .42, .60), (.80, .1, .5)):
            straw_roll("straw_roll", [at(x, f, z), at(x + jit(.05), f + h / 2, z), at(x + jit(.1), min(f + h + .15, top(D) - .12), z)], .15, 7)
        tub(at(.30, f, .80), .46, .30)
        tub(at(.72, f, .85), .38, .34, GREENS, .05)
        lump("net", at(-.1, f + .16, .85), (.24, .20, .16), (.30, .27, .21))
        n = 5
        for k in range(n):
            x0 = -W - .15 + (2 * W + .30) * k / n
            for a, b, up in ((-D - .10, .15, .07), (-.05, D + .22 + jit(.05), .035)):
                strip((x0, top(a), a), (x0, top(b), b), ((2 * W + .30) / n + .03, 0, 0), up + .02 + jit(.012), .11, TH, "field_a" if k % 3 else "field_b")
        for z in (-.8, .1, .95):
            rail((-W - .2, top(z) + .11, z), (W + .2, top(z) + .11, z), .03, 4, .02)
        fringe((-W - .1, top(D) - .06, D + .2), (W + .1, top(D) - .06, D + .2), .22, 26)
    fringe((-W, f - .10, D + .02), (W, f - .10, D + .02), .20, 14, 3.32)
    ropes = Part("lashings", TI)
    for x, r in ((-.93, .06), (.05, .05), (.88, .065)):  # struts from the eave carry it: over the thatch's edge, so nobody walks under them
        pole("brace", wobble(at(x + jit(.04), 2.72, -.12), at(x + jit(.06), F + .06, 1.12), 3, .02), r, 6, .1)
        lash_at(ropes, x, F + .05, 1.12, "x")
    pole("post", [at(-W - .05, 2.95, -.62), at(-W - .02, 3.6, -.58)], .06, 6)
    pole("post", [at(W + .05, 2.95, -.62), at(W + .02, 3.6, -.58)], .06, 6)
    side = 1 if shut else -1  # a vine has found it: up one corner, along the eave, down again
    vine = [at(side * (W + .06), y, z) for y, z in ((2.95, -.3), (3.4, .2), (3.9, .7), (4.35, 1.1))] + [at(side * x, top(D) + .06, D + .18) for x in (.9, .5, .1, -.2)]
    leafy(vine, 85, .17)
    for x, drop in ((.95, .75), (.62, .45), (.30, .6)):
        leafy([at(side * x, top(D) - .02 - drop * k / 3, D + .20) for k in range(4)], 14, .14)


def pane(x0, x1, y0, y1, z):
    """A lit window: the soot band's own place on the sheet is what city_timber.gdshader and city_windows.gd look for."""
    soot(x0, x1, y0, y1, z - .04, z)
    for x in (x0 - .03, x1 + .03):
        pole("window_frame", [at(x, y0 - .06, z + .02), at(x, y1 + .06, z + .02)], .032, 5)
    for y in (y0 - .02, y1 + .02):
        pole("window_frame", [at(x0 - .08, y, z + .03), at(x1 + .08, y, z + .03)], .03, 5)
    for k in range(1, 5):
        x = x0 + (x1 - x0) * k / 5
        pole("window_stick", [at(x + jit(.008), y0, z + .03), at(x + jit(.008), y1, z + .03)], .014, 4)


def porch_patched():
    """A deck where the street was, a roof of whatever came down the river, a screen with a light behind it."""
    def top(z):
        return 2.56 - .07 * z

    for k in range(7):
        z0 = -1.0 + 2.0 * k / 7
        if k == 4:  # one plank is missing over half its length
            strip((-2.1, .29, z0), (-.55, .30, z0), (0, 0, .27), 0, .05, TI, any_board(), 1, name="wall_board")
            continue
        strip((-2.1 - rng.uniform(0, .10), .30 + jit(.012), z0), (2.1 + rng.uniform(0, .10), .30 + jit(.012), z0 + jit(.015)), (0, 0, .275), 0, .05, TI, any_board(), 2, .015, "wall_board")
    slab("dark", -2.0, 2.0, -.30, .16, -.95, .60, SOOT, CLOTH)
    x0 = -2.08
    while x0 < 2.0:  # what is left of the boards that closed it below
        w = rng.uniform(.16, .30)
        if rng.random() < .72:
            low = rng.choice((-.35, -.35, -.35, .10))
            plank((x0, low, .80 + jit(.03)), (x0 + jit(.05), .24 + jit(.02), .82), (w - .01, 0, 0), .035)
        x0 += w
    for sx in (1, -1):
        for k in range(8):
            z = -.98 + .22 * k
            if k != 5:
                plank((sx * 2.04, rng.choice((-.35, -.35, .02)), z), (sx * 2.04 + jit(.02), .24 + jit(.02), z + jit(.03)), (0, 0, .20), .035)
    for x in (-1.9, -.7, .6, 1.9):
        pole("post", [at(x, -.35, .90), at(x + jit(.03), .26, .90)], .075, 7)
    pole("batten", wobble(at(-2.15, .19, .93), at(2.15, .20, .93), 5, .015), .055, 7)
    heads = {}
    for x, lean, r in ((-1.98, .07, .065), (-.55, -.05, .055), (1.98, -.08, .07)):
        heads[x] = x + lean
        pole("post", [at(x, .24, .93), at(x + lean * .4 + jit(.02), 1.3, .92), at(x + lean, top(.92) - .17, .90)], r, 7, .1)
    pole("post", [at(1.15, .26, .93), at(1.02, 1.3, 1.0), at(.72, top(.95) - .17, .92)], .045, 6)  # the prop
    pole("lintel", wobble(at(-2.2, top(.9) - .14, .90), at(2.2, top(.9) - .10, .90), 5, .02), .06, 7)
    pole("lintel", wobble(at(-2.2, top(-.95) - .14, -.95), at(2.2, top(-.95) - .12, -.95), 5, .015), .055, 7)
    ropes = Part("lashings", TI)
    for x in heads.values():
        lash_at(ropes, x, top(.9) - .14, .97, "x")
    for k in range(6):
        x = -2.0 + .8 * k + jit(.05)
        pole("rafter", [at(x, top(-1.05) - .06, -1.05), at(x + jit(.05), top(1.05) - .06, 1.05)], .035, 5)
    x0 = -2.2
    while x0 < 2.15:  # bark at one end, old straw at the other, boards where both gave out
        w = min(rng.uniform(.36, .52), 2.22 - x0)
        kind = "bark" if x0 < -.7 else ("straw" if x0 > .1 else "board")
        end = 1.05 + jit(.09)
        if kind == "straw":
            strip((x0, top(-1.05), -1.05), (x0, top(.15), .15), (w + .03, 0, 0), .10, .10, TH, "field_a")
            strip((x0, top(-.02), -.02), (x0, top(end), end), (w + .03, jit(.03), 0), .06, .10, TH, "field_b")
        else:
            strip((x0, top(-1.05), -1.05), (x0, top(end), end), (w + .03, jit(.02), 0), .04 + rng.uniform(0, .03), .03, TI, "bark" if kind == "bark" else any_board(), 2, .02)
        x0 += w
    for z in (-.6, .55):
        rail((-2.28, top(z) + .15, z), (2.28, top(z) + .13, z), .035, 6, .02)
    for x, z in ((-1.7, .1), (-.9, -.3), (-.2, .25)):
        stone(x, top(z) + .14, z, .13)
    fringe((.1, top(1.0) - .02, 1.06), (2.2, top(1.0) - .02, 1.06), .22, 24)
    # the screen on the right half: mats on a frame, and a window
    for x0, x1, y0, y1 in ((.30, .56, .30, 2.0), (1.24, 1.80, .30, 2.05), (.56, 1.24, .30, .94), (.56, 1.24, 1.46, 2.0)):
        n = max(1, round((x1 - x0) / .2))
        for k in range(n):
            plank((x0 + (x1 - x0) * k / n, y0, .58), (x0 + (x1 - x0) * k / n + jit(.01), y1 + jit(.02), .58), ((x1 - x0) / n - .006, 0, 0), .035)
    pane(.60, 1.20, .98, 1.42, .65)
    mat_on((1.27, 1.92, .67), (1.86, 1.95, .67), (.03, -1.05, .02))
    rail((.2, 1.72, .64), (1.95, 1.76, .64), .03, 4)
    mat_on((-1.92, top(.9) - .22, .99), (-.75, top(.9) - .20, .99), (.05, -.62, .02), .85)  # half a mat still hangs
    for x, d, c in ((-.42, .55, PLAIN), (-.20, .38, DEAD), (.02, .62, (.30, .33, .36))):  # rags
        sheet([at(x + .08 * k, top(.9) - .20, .98) for k in range(3)], at(jit(.05), -d, .02), [tuple(q * .7 for q in c)], .5, 5, 0, .25)
    leafy([at(x, top(1.0) + .10 + jit(.04), 1.0 - .04 * k) for k, x in enumerate((2.2, 1.9, 1.6, 1.2, .9))], 40, .15)
    leafy([at(2.08, y, 1.0) for y in (2.2, 1.7, 1.2, .7, .1)], 45, .14)
    # what stands about
    jar(at(-1.62, .30, .42), .56, .72, DARKCLAY)
    jar(at(-1.05, .30, .30), .48, .60, CLAY)
    bowl(at(-1.18, .30, .74), .22, .10)
    lump("sack", at(-.35, .47, -.30), (.28, .22, .20), (.44, .38, .28))
    lump("sack", at(.02, .43, -.42), (.24, .22, .17), (.38, .33, .24))
    for k in range(9):
        r = k // 5
        pole("log", [at(-2.0 + .13 * (k % 5) + .06 * r, .37 + .12 * r, -.85), at(-2.0 + .13 * (k % 5) + .06 * r, .37 + .12 * r, -.30)], .058, 6)
    plants([(x + jit(.05), -.05, 1.02) for x in (-2.1, -2.0, -1.95, -1.7, -1.2, -1.15, -.8, -.2, -.15, .3, .7, .75, 1.1, 1.6, 1.66, 1.7, 2.0)], .55, GRASS, 0, .5, .05, .3)


def crack_shed():
    """Somebody closed the crack between two houses and moved in."""
    w = 1.7 / 9
    for k in range(9):
        x = -.85 + w * k
        low = 1.72 if 2 <= k <= 5 else -.10
        plank((x, low, .47), (x + jit(.015), 2.62 + rng.uniform(-.12, .10), .47 + jit(.02)), (w - .006, 0, 0), .05)
    slab("dark", -.46, .28, 0, 1.70, .33, .40, SOOT, CLOTH)
    for k in range(3):  # a door that was made for another house: it hangs crooked and is too short
        x = -.44 + .235 * k
        plank((x, .10 + .03 * k, .52), (x - .03, 1.60 + .03 * k, .50), (.225, .02, 0), .04, "board%d" % small.DOOR_BAND)
    for y in (.42, 1.30):
        plank((-.45, y, .56), (.25, y + .05, .55), (0, .09, 0), .035)
    for x in (-.80, .80):
        pole("post", [at(x, -.2, .50), at(x + jit(.04), 1.4, .52), at(x + jit(.05), 2.72, .48)], .06, 7)
    pole("lintel", wobble(at(-.85, 1.76, .54), at(.85, 1.70, .54), 3, .015), .05, 6)
    mat_on((.34, 1.62, .55), (.80, 1.60, .55), (.0, -1.05, .02))
    for sx in (1, -1):
        for z in (-.48, -.14, .20):
            plank((sx * .82, -.1, z), (sx * .82, 2.72 - .3 * z, z), (0, 0, .32), .045)
    for k in range(5):
        x = -.98 + .39 * k
        strip((x, 3.04 + jit(.03), -.55), (x, 2.68 + jit(.03), .72 + jit(.06)), (.42, jit(.02), 0), .03 * (k % 2), .03, TI, "bark", 2, .015)
    for y, z in ((2.98, -.2), (2.80, .45)):
        rail((-1.02, y, z), (1.02, y + jit(.04), z), .035, 4, .015)
    for x, y, z in ((-.5, 2.96, .1), (.45, 2.98, .05)):
        stone(x, y, z, .13)
    tufts([(-.6, 3.0, -.25, .35, 6), (.15, 2.92, .2, .28, 5)], 0)


def stack(W, D, other=False):
    """One more room, on stilts through the roof of a shed: for shed_low_3x2 and the lean-tos, at the shed's own spot."""
    F = 2.52

    def top(z):
        return 4.42 - .20 * z / D
    for sx in (1, -1):
        for z in (-D + .05, D - .05):
            lean = jit(.05)
            pole("post", [at(sx * (W - .05), 1.45, z), at(sx * (W - .04), F, z), at(sx * (W - .05) + lean, top(z) - .04, z)], .06, 7, .06)
        pole("brace", wobble(at(sx * (W + .02), 1.75, D - .10), at(sx * (W + .02), F + .02, -D * .2), 3, .01), .035, 5)
    for z in (-D, 0, D):
        pole("tie_pole", wobble(at(-W - .16, F - .03, z * .97), at(W + .16 + jit(.06), F - .02, z * .97), 3, .01), .06, 6)
    slab("dark", -W + .06, W - .06, F, top(D) - .10, -D + .06, D - .07, SOOT, CLOTH)
    n = round(W * 7)
    hole = (1, 2) if other else (n // 2, n // 2 + 1)
    vs = -1 if other else 1  # the vine's side
    for side in (1, -1):  # front and back
        for k in range(n):
            wide = 2 * W / n
            low = F + 1.12 if side > 0 and k in hole else F - rng.uniform(.03, .22)
            plank((-W + wide * k, low, side * D), (-W + wide * k + jit(.04), top(side * D) - .04, side * D + jit(.02)), (wide - .006, 0, 0))
        m = round(D * 7)
        for k in range(m):
            z = -D + 2 * D * k / m
            plank((side * W, F - rng.uniform(.02, .18), z), (side * W + jit(.02), top(z) - .05, z + jit(.02)), (0, 0, 2 * D / m - .006))
    x0, x1 = -W + 2 * W * hole[0] / n + .02, -W + 2 * W * (hole[1] + 1) / n - .02
    plank((x0 - .1, F - .10, D + .012), (x0 - .06, F + .52, D + .012), (x1 - x0 + .2, 0, 0))
    pane(x0, x1, F + .55, F + 1.08, D + .03)
    if other:  # washing and gourds instead of the mat
        for x, d, c in ((.25, .55, PLAIN), (.52, .40, DEAD), (.80, .62, (.30, .33, .36))):
            sheet([at(x + .08 * i, top(D) - .12, D + .10) for i in range(3)], at(jit(.05), -d, .02), [tuple(q * .7 for q in c)], .5, 5, 0, .25)
    else:
        mat_on((-W + .06, top(D) - .10, D + .06), (x0 - .14, top(D) - .07, D + .06), (.03, -rng.uniform(.8, 1.1), .03))
    for y in (.62, 1.38):  # patches nobody measured
        plank((x1 + .05, F + y, D + .045), (W + .03, F + y + jit(.10), D + .045), (0, .16, 0), .03)
    k = round((2 * W + .5) / .42)
    for i in range(k):
        x = -W - .25 + (2 * W + .5) * i / k
        strip((x, top(-D) + .03, -D - .24), (x, top(D) - .02 + jit(.04), D + .34 + jit(.10)), ((2 * W + .5) / k + .05, 0, 0), .035 + .03 * (i % 2), .09 if other else .03, TH if other else TI, "field_a" if other else "bark", 2, .03)
    for z in (-D * .6, D * .65):
        rail((-W - .3, top(z) + .11, z), (W + .3, top(z) + .10 + jit(.04), z), .035, 5, .02)
    for i in range(5):
        x, z = rng.uniform(-W, W), rng.uniform(-D, D) * .8
        stone(x, top(z) + .12, z, .13 + jit(.03))
    tufts([(-W * .6, top(-D) + .06, -D * .5, .38, 7), (W * .5, top(0) + .06, 0, .30, 6)], 0)
    fringe((-W - .1, F - .05, D + .05), (W + .1, F - .05, D + .05), .26, 20, 2.1)
    vine = [at(vs * (W + .07), y, z) for y, z in ((2.2, -.4 * D), (2.9, 0), (3.6, .5 * D), (4.15, .9 * D))] + [at(vs * x, top(D) + .05, D + .30) for x in (W * .8, W * .4, 0)]
    leafy(vine, 80, .17)
    leafy([at(vs * W * .75, top(D) - .02 - .25 * i, D + .30) for i in range(4)], 16, .14)


def eave_rags():
    """Torn mats, rags and straw under an eave: a wall piece, see dress_kit.py."""
    rail((-1.35, 2.42, .34), (1.35, 2.38, .34), .03, 5, .015)
    for x0, x1, d, k in ((-1.28, -.62, 1.25, .9), (-.55, -.12, .70, .75), (.42, 1.22, .95, .82)):
        mat_on((x0, 2.40, .37), (x1, 2.39, .37), (jit(.05), -d, -.06), k)
    for x, d, c in ((-.06, .85, PLAIN), (.14, .55, (.30, .33, .36)), (1.24, .7, DEAD)):
        sheet([at(x + .075 * k, 2.38, .37) for k in range(3)], at(jit(.06), -d, -.03), [tuple(q * .7 for q in c)], .5, 5, 0, .25)
    fringe((-1.35, 2.45, .42), (1.35, 2.42, .42), .42, 34)
    for x, lean in ((-.95, .10), (.62, -.14), (.80, -.06)):  # boards nobody nailed back
        plank((x, -.05, .30), (x + lean, rng.uniform(1.0, 1.7), .10), (.20, .02, 0), .04)
    plants([(-1.3 + .11 * k + jit(.05), -.04, .13 + jit(.07)) for k in range(24)], .62, GRASS, 0, .25, .06, .4)


def roof_rack():
    """Two rails on short legs: reeds and poles kept off the wet."""
    for x in (-1.0, 1.0):
        for z in (-.28, .28):
            pole("post", [at(x, -.35, z), at(x + jit(.04), .22, z)], .04, 6)
    for z in (-.28, .28):
        pole("batten", wobble(at(-1.28, .20, z), at(1.28, .22, z), 4, .015), .04, 6)
    for z, y, r in ((-.24, .34, .13), (.02, .35, .14), (.27, .34, .12), (-.10, .56, .13), (.15, .57, .12)):
        d = jit(.12)
        straw_roll("straw_roll", [at(-1.1 + d, y, z), at(d, y - .03, z + jit(.03)), at(1.05 + d, y + .01, z)], r, 7)
    for z in (-.02, .10):
        pole("log", wobble(at(-1.28, .74, z), at(1.25, .72, z + jit(.1)), 3, .02), .035, 6)
    lathe("tub", at(.72, .66, -.18), [(.14, 0, None), (.17, .1, None), (.16, .13, None), (.02, .13, SOOT)], WEAVE, 9)
    fringe((-1.1, .30, .40), (1.1, .30, .40), .22, 16, .05)


# New pieces go last: the seed of each follows from its place.
PIECES = {"roof_gap": roof_gap, "loft_shut": lambda: loft(True), "loft_open": lambda: loft(False), "porch_patched": porch_patched,
          "crack_shed": crack_shed, "roof_rack": roof_rack, "dress_eave_rags": checked("eave_rags", eave_rags),
          "stack_small": lambda: stack(1.3, .85), "stack_big": lambda: stack(1.75, 1.3), "stack_small_b": lambda: stack(1.3, .85, True)}
if __name__ == "__main__":
    run(PIECES, 6100)
