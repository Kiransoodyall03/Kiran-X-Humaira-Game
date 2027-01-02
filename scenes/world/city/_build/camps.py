"""The Outer ring's camps, ruins and defences (docs/design/city/OUTER_RING_CAMPS.md). Godot axes, real heights, front = +z.
Big shapes go in timber, thatch or cloth: small wares (GOODS) are not drawn beyond 40 m. Collision: camp_scenes.py.
    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/camps.py [piece ...] [out=<folder>]"""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from squeeze import *  # noqa: E402,F403

HIDE, SMOKED, HEMP, ASHEN, MATS = (.43, .33, .22), (.27, .21, .155), (.61, .55, .43), (.38, .35, .30), (.47, .42, .31)
CHAR, EMBER, MUD, EARTH = (.055, .048, .042), (.95, .40, .10), (.27, .22, .17), (.33, .27, .20)
RAGS = (HIDE, SMOKED, HEMP, ASHEN, MATS)


def skin(a, b, c, d, cols=RAGS, sag=.10, swing=.10, nx=8, ny=6, ragged=.05, patch=3):
    """Hide or cloth between four corners: a-b the top edge, d-c the bottom. Sewn from patches; the low edge is torn."""
    p = Part("cloth", CLOTH)
    p.col, p.open = [], True
    a, b, c, d = (at(*q) for q in (a, b, c, d))
    nx, ny = max(nx, patch), max(ny, patch)
    main = rng.choice(cols)  # mostly one hide, mended with others
    sewn = [[tint(main if rng.random() < .62 else tuple((x + y) / 2 for x, y in zip(main, rng.choice(cols))), .07) for _ in range(patch)] for _ in range(patch)]
    shift_ = [[rng.uniform(-.25, .25) * (0 < k < patch) for k in range(patch + 1)] for _ in range(patch)]
    grid = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            v = j / ny
            row = min(int(v * patch), patch - 1)
            edges = [k + o for k, o in zip(range(patch + 1), shift_[row])]
            w = i / nx * patch
            k = min(int(w), patch - 1)
            u = (edges[k] + (edges[k + 1] - edges[k]) * (w - k)) / patch  # seams wander from row to row
            q = a.lerp(b, u).lerp(d.lerp(c, u), v)
            q.z -= sag * math.sin(math.pi * v) * (.5 + .5 * math.sin(math.pi * u)) + (rng.uniform(0, ragged) if j == ny else 0)
            q += Vector((jit(.018), jit(.018), jit(.018)))
            q.z = max(q.z, .01)
            grid.append((q, swing * math.sin(math.pi * v) * .6))
    for j in range(ny):  # every patch has its own corners, or the colours would run into each other
        for i in range(nx):
            pu, pv = i * patch // nx, j * patch // ny
            col = tint(sewn[pv][pu], .05)
            ids = []
            for x, y in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)):
                seam = patch > 1 and (x * patch % nx == 0 and 0 < x < nx or y * patch % ny == 0 and 0 < y < ny)
                q, w = grid[y * (nx + 1) + x]
                ids.append(p.v(*q))
                p.col.append((*(k * (.82 if seam else .9 if y == ny else 1) for k in col), w))
            p.faces.append((tuple(ids), ((0, 0),) * 4))
    return p


def stick(a, b, r=.035, w=.03, n=4):
    pole("batten", wobble(at(*a), at(*b), n, w), r, 6, .25)


def burnt(a, b, r=.08, sides=6):
    """A charred beam: cloth slot, so its colour is its own and it stays in sight far off."""
    pts = wobble(at(*a), at(*b), 4, .03)
    return tube([(q.x, q.z, -q.y) for q in pts], [r * k for k in (1, .94, .85, .7, .42)][:len(pts)] if len(pts) == 5 else [r] * len(pts), (CHAR, (.10, .085, .07), CHAR), sides, CLOTH, .10)


def tube(pts, radii, cols, sides=6, slot=CLOTH, rough=.06):
    p = Part("tube", slot)
    p.col = []
    q = [at(*v) for v in pts]
    rings = []
    for k, c in enumerate(q):
        s, t = small.frame(q[min(k + 1, len(q) - 1)] - q[max(k - 1, 0)])
        ring = []
        for i in range(sides):
            f = TAU * i / sides
            ring.append(p.v(*(c + (s * math.cos(f) + t * math.sin(f)) * radii[k] * (1 + jit(rough)))))
            p.col.append((*tint(cols[k % len(cols)], .10), 0.0))
        rings.append(ring)
    for u, v in zip(rings, rings[1:]):
        for i in range(sides):
            p.faces.append(((u[i], u[(i + 1) % sides], v[(i + 1) % sides], v[i]), ((0, 0),) * 4))
    p.faces += [(tuple(reversed(rings[0])), ((0, 0),) * sides), (tuple(rings[-1]), ((0, 0),) * sides)]
    return p


def heap(x, z, rx, rz, h, col, rings_=5, sides=12, rough=.10, slot=CLOTH):
    """A low mound of earth, ash or rubble."""
    p = Part("mound", slot)
    p.col = []
    rows = []
    for a in range(rings_):
        t = a / (rings_ - 1)
        r = 1 - t * .92
        rows.append([p.v(*at(x + rx * r * math.cos(TAU * k / sides) * (1 + jit(rough)), -.06 + h * math.sin(t * math.pi / 2) * (1 + jit(rough)) if a else -.08, z + rz * r * math.sin(TAU * k / sides) * (1 + jit(rough)))) for k in range(sides)])
        p.col += [(*tint(col, .16), 0.0) for _ in range(sides)]
    for a, b in zip(rows, rows[1:]):
        for k in range(sides):
            p.faces.append(((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]), ((0, 0),) * 4))
    p.faces += [(tuple(reversed(rows[0])), ((0, 0),) * sides), (tuple(rows[-1]), ((0, 0),) * sides)]


def rubble(n, x0, x1, z0, z1, size=(.10, .26), cols=(STONE, (.42, .39, .34), (.36, .33, .28))):
    for _ in range(n):
        r = rng.uniform(*size)
        lump("stone", at(rng.uniform(x0, x1), r * .35, rng.uniform(z0, z1)), (r, r * .8, r * .62), rng.choice(cols))


def bed(x, z, turn=0.0):
    """A sleeping place: straw, a mat, a rolled cover."""
    heap(x, z, .48, .95, .10, (.47, .40, .24), 3, 9)
    tube([(x - .36, .17, z - .72), (x + .36, .17, z - .70)], (.12, .12), (rng.choice(RAGS),), 7)


# ---------- tents
def tent_ridge():
    """Two forked poles, a ridge, hides sewn from whatever there was. Open to the front."""
    top, half, L = 1.95, 1.55, 1.75
    for z in (-L, L):
        for s in (1, -1):
            stick((s * 1.05, -.05, z), (-s * .16, top + .30, z * .98), .045)
    stick((.02, top, -L - .30), (-.03, top + .03, L + .35), .05, .05, 6)
    for s in (1, -1):
        skin((0, top + .07, s * -L), (0, top + .07, s * L), (s * half, .03, s * (L + .05)), (s * half, .03, s * -(L + .05)), nx=9)
        for z in (-1.4, .1, 1.5):  # pegs and ropes
            stick((s * (half + .32), .22, z), (s * (half + .24), -.05, z), .025, 0, 1)
            line(at(s * .95, .78, z), at(s * (half + .32), .18, z), .02, .012, .1, 3)
    skin((-.05, top, -L + .05), (.05, top, -L + .05), (half - .1, .03, -L + .1), (-half + .1, .03, -L + .1), sag=0, ragged=0)
    skin((.04, top - .05, L), (.28, top - .32, L), (half, .04, L + .1), (.62, .03, L + .25), (SMOKED, HIDE), .0, .3, 4, 6)  # the flap
    for z in (-.9, .5):
        strip((-.55, top - .66, z), (.02, top + .11, z), (0, 0, .55), .03, .03, TI, "bark", 2)
    bed(-.72, -.35)
    jar(at(.95, 0, .9), .30, .38)


def tent_lean():
    """A rush mat on a slant; the back is somebody's old door."""
    for x, h in ((-1.45, 1.85), (.05, 1.95), (1.42, 1.78)):
        stick((x, -.05, .95), (x + jit(.05), h, .88), .045)
    stick((-1.75, 1.84, .90), (1.75, 1.78, .88), .045, .05, 6)
    skin((1.65, 1.84, 1.05), (-1.65, 1.90, 1.05), (-1.62, .25, -1.25), (1.62, .25, -1.25), (MATS, MATS, HEMP, HIDE), .14, .08, 9, 6, 0)
    for k in range(3):
        t = -1.1 + 1.0 * k
        strip((t, .62, -.72), (t + .05, 1.42, .38), (.72, 0, 0), .06, .07, TH, "field_b", 2)
    for k in range(6):
        plank((-1.55 + .30 * k, -.05, -1.28), (-1.53 + .30 * k, .66 + rng.uniform(0, .30), -1.22), (.28, 0, 0), .04)
    skin((1.55, 1.70, .9), (1.58, .55, -1.1), (1.62, .04, -1.15), (1.60, .05, .75), (SMOKED, ASHEN), 0, .2, 5, 4)
    bed(-.75, .0)
    tub(at(1.15, 0, .55), .42, .34, GRAIN, .02)


def tent_round():
    """Poles tied at the top, hides over them, smoke-black at the crown."""
    R, H, n = 1.75, 2.55, 9
    for k in range(n):
        f = TAU * (k + .5) / n
        stick((R * math.sin(f), -.05, R * math.cos(f)), (-.20 * math.sin(f), H + .42 + jit(.12), -.20 * math.cos(f)), .040, .03)
    for k in range(n):
        f0, f1 = TAU * k / n - TAU / n / 2 + TAU * .5 / n, TAU * (k + 1) / n - TAU / n / 2 + TAU * .5 / n
        if k == 0:  # the doorway, its flap tied back
            skin((.30, 1.75, .62), (.55, 1.55, .80), (1.15, .04, 1.55), (.70, .04, 1.72), (HIDE, SMOKED), 0, .3, 3, 5)
            continue
        up = [(.14 * math.sin(f), H, .14 * math.cos(f)) for f in (f1, f0)]
        low = [((R + .06) * math.sin(f), .03, (R + .06) * math.cos(f)) for f in (f0, f1)]
        mid = [tuple(a + (b - a) * .30 for a, b in zip(up[i], low[1 - i])) for i in (0, 1)]
        skin(up[1], up[0], mid[0], mid[1], (SMOKED, CHAR), 0, .03, 3, 2, 0, 1)
        skin(mid[1], mid[0], low[1], low[0], RAGS, .05, .06, 4, 5, .03, 2)
    for y, r in ((1.0, 1.15), (1.72, .68)):
        pts = [at(r * math.sin(TAU * k / 14), y, r * math.cos(TAU * k / 14)) for k in range(1, 14)]
        rope("mat_cord", pts, [(math.sin(TAU * k / 14), -math.cos(TAU * k / 14), 0) for k in range(1, 14)], .05, .02)
    bed(-.6, -.3)


def tent_torn():
    """Flattened from above, then burnt at one end. Three long cuts."""
    stick((-1.3, -.05, -1.2), (.5, 1.15, -.9), .05)
    stick((.9, -.03, .9), (-.7, .42, 1.3), .05)
    burnt((1.5, .02, -1.3), (.2, 1.0, -.7), .05)
    for k in range(4):  # cut in ribbons: gaps between
        x0, x1 = -1.5 + .78 * k, -1.5 + .78 * k + .64
        skin((x0, .95 - .18 * k, -.95), (x1, .85 - .18 * k, -.95), (x1 + .25, .03, 1.5), (x0 + .2, .03, 1.45), (HIDE, SMOKED, CHAR) if k > 1 else (HIDE, SMOKED, ASHEN), .30, .25, 4, 7, .02, 2)
    heap(1.15, -.9, .75, .6, .07, CHAR, 3, 10)
    burnt((-1.7, .07, .2), (-.5, .10, 1.9), .04)
    for x in (-.35, .05, .45):  # the cuts run on through the mud
        tube([(x, .0, 1.5), (x + .12, .025, 2.1), (x + .3, .0, 2.7)], (.03, .085, .02), (CHAR, MUD), 4)
    jar(at(-1.35, 0, .9), .30, .34, CLAY)
    chips_(9, -1.6, 1.5, 1.2, 2.2)


def chips_(n, x0, x1, z0, z1, cols=(CLAY, DARKCLAY, CHAR)):
    for _ in range(n):
        r = rng.uniform(.04, .09)
        lump("sherd", at(rng.uniform(x0, x1), .02, rng.uniform(z0, z1)), (r, r * .7, r * .3), rng.choice(cols))


# ---------- the camp
def camp_fire():
    for k in range(9):
        f = TAU * k / 9
        lump("stone", at(.52 * math.cos(f), .07, .52 * math.sin(f)), (.17, .15, .12), rng.choice((STONE, (.30, .27, .24), CHAR)))
    heap(0, 0, .44, .44, .10, (.30, .29, .28), 3, 10)
    for k in range(5):
        f = TAU * k / 5 + .3
        burnt((.42 * math.cos(f), .05, .42 * math.sin(f)), (-.05 * math.cos(f), .30, -.05 * math.sin(f)), .045, 5)
    for k in range(4):
        f = TAU * k / 4 + .9
        tube([(.16 * math.cos(f), .08, .16 * math.sin(f)), (.07 * math.cos(f), .24, .07 * math.sin(f)), (.02, .46 + jit(.06), 0)], (.09, .07, .01), (EMBER, (1.0, .62, .18)), 5)
    for k in range(3):
        f = TAU * k / 3 + .5
        stick((.62 * math.cos(f), -.02, .62 * math.sin(f)), (-.05 * math.cos(f), 1.42, -.05 * math.sin(f)), .03)
    line(at(0, 1.33, 0), at(0, .82, 0), 0, .012, 0, 2)
    lathe("pot", at(0, .50, 0), [(.06, 0, CHAR), (.18, .10, CHAR), (.20, .20, None), (.15, .30, None), (.18, .34, None), (.12, .31, SOOT)], DARKCLAY)


def camp_sledge():
    """A forked trunk dragged by rope, with a whole household tied on."""
    for s in (1, -1):
        pole("tie_pole", [at(s * .62, .10, -1.5), at(s * .50, .09, 0), at(s * .16, .12, 1.25), at(0, .34, 1.75)], .085, 7, .2)
    for z in (-1.3, -.7, -.1, .5):
        rail((-.72, .22, z), (.72, .22, z), .04)
    for x, z, h, c in ((-.3, -1.0, .55, HIDE), (.32, -.9, .68, HEMP), (-.1, -.3, .62, SMOKED), (.3, .2, .40, MATS)):
        tube([(x - .30, .42, z), (x, .25 + h * .55, z + .04), (x + .32, .42, z)], (.20, .30, .18), (c, tuple(q * .8 for q in c)), 8)
    jar(at(-.38, .25, .35), .36, .44)
    for z in (-1.0, -.2):
        line(at(-.66, .26, z), at(0, .98, z), -.05, .016, 0, 4)
        line(at(0, .98, z), at(.66, .26, z), -.05, .016, 0, 4)
    line(at(0, .34, 1.75), at(.5, .03, 2.9), .06, .02, 0, 5)


def cattle_hold():
    """A pen nobody planned: doors, a sledge on its side, thorn brush, rope. 6 x 5 m, gate in front."""
    X, Z = 3.0, 2.5
    for x, z in ((-X, -Z), (0, -Z), (X, -Z), (X, 0), (X, Z), (-X, Z), (-X, 0), (-1.0, Z), (1.1, Z)):
        post(x, z, .075, -.15, 1.62 + rng.uniform(0, .35), .2, .05)
    for a, b in (((-X, -Z), (0, -Z)), ((0, -Z), (X, -Z)), ((X, -Z), (X, 0)), ((X, 0), (X, Z)), ((-X, Z), (-X, 0)), ((-X, Z), (-1.0, Z)), ((1.1, Z), (X, Z))):
        for y in (.45, .92, 1.38):
            rail((a[0], y + jit(.06), a[1]), (b[0], y + jit(.06), b[1]), .038, 5, .03)
    for k in range(7):  # two doors and some floor boards as walls
        plank((-2.85 + .29 * k, .02, -Z + .06), (-2.85 + .29 * k, 1.45 + rng.uniform(0, .25), -Z + .03), (.28, 0, 0), .05, "board6" if k < 4 else None)
    for k in range(6):
        plank((X - .07, .04, .25 + .33 * k), (X - .04, 1.15 + rng.uniform(0, .4), .25 + .33 * k), (0, 0, .30), .04)
    p = []
    for k in range(70):  # thorn brush pushed into the back-left corner and side
        x, z = -X + jit(.22), rng.uniform(-Z, Z)
        p.append((x, rng.uniform(.2, 1.1), z))
    for x, y, z in p:
        f = rng.uniform(0, TAU)
        tube([(x, y, z), (x + .30 * math.cos(f), y + rng.uniform(.0, .35), z + .5 * math.sin(f))], (.014, .004), ((.30, .24, .18),), 3)
    for y in (.5, 1.0):  # the gate: two bars
        rail((-1.15, y, Z + .07), (1.25, y + .05, Z + .08), .045, 4, .02)
    strip((-2.9, 1.55, -2.3), (-.3, 1.62, -2.25), (0, .25, 1.7), .05, .10, TH, "field_b", 3)  # a corner of roof
    for x, z in ((-2.8, -.65), (-.4, -.65)):
        post(x, z, .05, -.1, 1.80, .1, .03)
    heap(1.6, -1.5, .9, .6, .42, (.50, .43, .24), 5, 11)  # hay
    lathe("trough", at(1.2, 0, 1.4), [(.34, 0, None), (.44, .30, None), (.38, .30, None), (.30, .16, WATER)], (.34, .27, .20), 10)
    heap(-1.2, .8, 1.1, .9, .05, (.22, .17, .11), 3, 10)


def bandage_line():
    for x in (-1.5, 1.5):
        stick((x, -.05, 0), (x + jit(.1), 1.85, jit(.1)), .04)
    pts = line(at(-1.5, 1.78, 0), at(1.5, 1.74, 0), .10)
    for k in range(13):
        q = pts[1 + k % 7] + Vector((jit(.16), 0, 0))
        w, fall = rng.uniform(.04, .07), rng.uniform(.45, 1.15)
        sheet([(q.x - w, q.y, q.z), (q.x + w, q.y, q.z)], (jit(.05), 0, -fall), [tint(rng.choice(((.72, .68, .58), (.64, .58, .47), (.55, .44, .33))), .06)], 1.0, 5)
    tub(at(-.5, 0, .55), .50, .34, WATER)
    lathe("pot", at(.55, 0, .5), [(.10, 0, None), (.20, .12, None), (.20, .26, None), (.16, .30, None), (.12, .22, (.60, .56, .48))], DARKCLAY)


def grave_mounds():
    """Three, the third short. A stone, a cup, a stick with a strip of cloth."""
    for x, z, l in ((-1.25, 0, 1.0), (0, .1, .95), (1.1, .35, .55)):
        heap(x, z, .42, l, .30, EARTH, 5, 12)
        lump("stone", at(x + jit(.05), .22, z - l + .10), (.17, .10, .24), STONE)
        bowl(at(x + .18, .12, z + l * .72), .14, .07)
        rubble(6, x - .5, x + .5, z - l, z + l, (.05, .10))
    stick((-1.5, 0, -1.0), (-1.45, 1.15, -1.05), .02)
    strips(at(-1.45, 1.12, -1.05), at(-1.33, 1.10, -1.05), 2, .05, .55, [(.66, .61, .50)])


def claw_scar():
    """Three cuts in the ground, earth thrown up beside them, one burnt post."""
    for k, x in enumerate((-.75, 0, .75)):
        for s in (1, -1):
            tube([(x - .5 + s * .17, -.02, -2.6), (x + s * .24, .09, -.9), (x + .2 + s * .24, .09, .8), (x + .55 + s * .10, -.02, 2.6)], (.03, .13, .13, .03), (MUD, EARTH), 5)
        tube([(x - .5, -.05, -2.5), (x, -.02, -.9), (x + .2, -.02, .8), (x + .5, -.05, 2.5)], (.05, .17, .17, .05), ((.10, .085, .07),), 6)
    rubble(14, -1.6, 1.7, -2.4, 2.4, (.05, .14), (MUD, EARTH, STONE))


# ---------- mini stalls
def stall(goods):
    def go():
        x0, x1 = -1.15, 1.15
        for x, z, h in ((x0, -.75, 1.95), (x1, -.75, 2.05), (x0 + .05, .75, 1.55), (x1 - .05, .75, 1.60)):
            stick((x, -.05, z), (x + jit(.07), h, z + jit(.07)), .032)
        skin((x1 + .15, 2.0, -.85), (x0 - .15, 1.92, -.85), (x0 - .2, 1.48, 1.0), (x1 + .2, 1.55, 1.0), (HEMP, ASHEN, HIDE) if goods != "cloth" else (HEMP, (.52, .42, .26), (.56, .50, .36)), .16, .5, 7, 5, .10)
        quilt("mat", x0, x1, -.55, .75, -.94, -1.0, (.50, .43, .28), 6, 4, CLOTH, .05)
        GOODS_OF[goods]()
        tube([(-.75, .17, -.95), (-.30, .17, -.95)], (.17, .17), (SMOKED,), 7)  # the trader's seat
    return go


def _pots():
    for k in range(7):
        w = rng.uniform(.20, .36)
        jar(at(-.9 + .30 * k, .06, -.25 + .3 * (k % 2)), w, w * 1.2)
    for k in range(5):
        bowl(at(-.8 + .38 * k, .06, .55), .20, .09)


def _food():
    for x, c, h in ((-.75, GRAIN, .06), (-.2, GREENS, .10), (.35, (.46, .33, .20), .08), (.85, (.40, .30, .22), .04)):
        tub(at(x, .06, .15), .44, .26, c, h)
    for k in range(6):
        lump("root", at(-.8 + .28 * k, .10, .55), (.10, .05, .05), (.62, .53, .38))
    rail((-1.0, 1.35, .62), (1.0, 1.38, .62), .02)
    for k in range(6):
        lump("fish", at(-.7 + .27 * k, 1.17, .62), (.045, .02, .15), FISH)


def _salt():
    for x, h in ((-.7, .13), (0, .17), (.65, .09)):  # coarse heaps slumped in flat pans, never higher than wide
        lathe("pan", at(x, .06, .15), [(.24, 0, None), (.32, .09, None), (.295, .09, None), (.27, .07, SALT), (.17, .07 + h * .62, SALT), (.07, .07 + h * .95, SALT), (.01, .07 + h, SALT)], DARKCLAY, 12)
    for k in range(5):  # the small pots it is measured out in
        lathe("cup", at(-.8 + .40 * k, .06, .58), [(.05, 0, None), (.085, .09, None), (.07, .09, None), (.03, .10, SALT)], tint(DARKCLAY, .05), 8)


def _scrap():
    for k in range(9):
        f = rng.uniform(-.5, .5)
        x = -.9 + .22 * k
        slab("iron", x, x + .05 + .09 * (k % 3), .07, .10, -.1 + f * .3, .35 + f * .3, IRON, CLOTH)
    for k in range(5):
        jar(at(-.8 + .4 * k, .06, -.35), .22, .20)
    chips_(10, -1.0, 1.0, .35, .7, (CLAY, IRON, (.55, .50, .40)))
    for x in (-.5, .45):
        ring_of_rope(at(x, .12, .55), .14, .025)


def _cloth():
    for k in range(6):
        c = rng.choice((HEMP, ASHEN, (.50, .40, .22), (.44, .46, .30), HIDE))
        quilt("fold", -1.0 + .34 * k, -.72 + .34 * k, -.3, .45, -.82 - .04 * (k % 2), -.95, c, 3, 3, CLOTH, .01)
    strips(at(-1.0, 1.5, .78), at(1.0, 1.55, .78), 5, .16, .62, [HEMP, (.50, .40, .22), ASHEN])


GOODS_OF = {"pots": _pots, "food": _food, "salt": _salt, "scrap": _scrap, "cloth": _cloth}


# ---------- the lost street
def stump(a, b, top, thick=.34):
    """A wall broken off: blocks about half a metre wide whose tops follow `top(t)`, 0-1 along it. Its look (stone, clay) comes from MATS."""
    (ax, az), (bx, bz) = a, b
    L = math.hypot(bx - ax, bz - az)
    dx, dz = (bx - ax) / L, (bz - az) / L
    n = max(2, round(L / .36))
    steps = [top(k / n) for k in range(n + 1)]
    for k in range(n):
        drop = jit(.10)
        q = [(ax + dx * L * (k + e) / n + dz * s * thick / 2, az + dz * L * (k + e) / n - dx * s * thick / 2, e) for e, s in ((0, -1), (1, -1), (1, 1), (0, 1))]
        rings = [[at(x, -.15, z) for x, z, _ in q], [at(x, max(.25, steps[k + e] + drop + jit(.07)), z) for x, z, e in q]]
        band, u0 = any_board(), rng.uniform(0, 4)
        Part("wall_board", RUIN).loft(rings, lambda i, e, j, u0=u0, band=band: (u0 + i, band_v(band, .25 * (j % 2))), lambda _e, _i, co: (co.x, band_v(band, .1)))
        if rng.random() < .35:  # a loose stone left on the break
            x, z = ax + dx * L * (k + .5) / n, az + dz * L * (k + .5) / n
            lump("stone", at(x, (steps[k] + steps[k + 1]) / 2 + drop + .03, z), (.15, .13, .08), rng.choice((STONE, (.42, .36, .27))))


def ruin_corner():
    """Back and left wall of a 6 x 5 m house, high at the corner; the beam still burns in people's memory."""
    stump((-3, -2.5), (3, -2.5), lambda t: 2.45 - 1.0 * t + .35 * math.sin(t * 9))
    stump((-3, 2.5), (-3, -2.5), lambda t: 1.75 + .75 * t + .2 * math.sin(t * 8))
    post(-2.8, -2.3, .11, -.1, 3.3, .1, .05)
    burnt((-2.8, 3.2, -2.3), (2.2, 1.75, -2.2), .11, 7)
    burnt((-2.9, 2.35, 2.2), (-2.8, 3.1, -2.1), .09, 7)
    for z in (-1.4, -.4, .7):
        burnt((-2.9, 2.6, z), (-1.1 + jit(.4), 1.95 + jit(.2), z + jit(.3)), .05)
    skin((-2.7, 2.55, -2.25), (-.5, 2.35, -2.25), (-.4, 1.55, .3), (-2.75, 1.85, .2), sag=.25, swing=.35)  # a tent thrown over the corner
    stick((-.42, -.05, .32), (-.42, 1.62, .30), .045)
    bed(-1.9, -1.2)
    heap(2.3, -1.9, 1.0, .6, .45, (.34, .30, .25), 5, 11)
    rubble(26, -2.6, 3.0, -2.2, 2.6)
    camp_bits(-.9, -1.9)


def camp_bits(x, z):
    jar(at(x, 0, z), .34, .42)
    tub(at(x + .5, 0, z + .1), .40, .30)


def ruin_front():
    """A street front: two lengths of wall, and a doorway with a lintel and nothing behind it."""
    stump((-3, 0), (-.75, 0), lambda t: 1.7 + .8 * t)
    stump((.75, 0), (3, 0), lambda t: 2.5 - .85 * t + .25 * math.sin(t * 10))
    for s in (1, -1):
        post(s * .68, 0, .10, -.1, 2.35, .05, .02)
    pole("lintel", wobble(at(-1.05, 2.38, 0), at(1.05, 2.33, 0), 3, .02), .10, 8)
    burnt((.9, 2.45, -.1), (2.6, .1, -2.4), .10, 7)
    burnt((-.9, 2.4, -.1), (-2.3, .25, -1.9), .08, 7)
    for s in (1, -1):  # the brackets for a door bar: what the lost house is remembered by
        slab("bracket", s * .66 - .07, s * .66 + .07, .95, 1.10, .08, .26, CHAR, CLOTH)
    rubble(24, -2.9, 2.9, -2.2, 1.0)
    heap(-2.0, -1.0, .9, .6, .35, (.34, .30, .25), 5, 11)


def ruin_gable():
    """One gable end still up, roof ribs leaning on it, thatch burnt to a fringe."""
    stump((-2.5, -2.0), (2.5, -2.0), lambda t: 2.3 + 1.7 * (1 - abs(2 * t - 1)))
    stump((2.5, -2.0), (2.5, 1.4), lambda t: 2.3 - 1.0 * t)
    stump((-2.5, .2), (-2.5, -2.0), lambda t: 1.7 + .7 * t)
    burnt((0, 4.05, -1.9), (.3, 2.5, 2.4), .12, 7)
    for s in (1, -1):
        for z in (-1.6, -.5, .7):
            if s == 1 or z < 0:
                burnt((s * 2.45, 2.0, z), (jit(.1), 3.9 - (z + 1.9) * .36, z + .1), .06)
    for z in (-1.75, -1.25):
        strip((2.5, 2.05, z), (.25, 3.75, z), (0, 0, .5), .10, .16, TH, "field_b", 3, .05)
    skin((2.3, 2.0, -.6), (-.05, 2.6, -.9), (-.1, 1.5, 1.6), (2.35, 1.35, 1.7), sag=.25, swing=.35)
    stick((-.12, -.05, 1.62), (-.10, 1.58, 1.60), .045)
    bed(1.5, -.9)
    rubble(26, -2.4, 2.4, -1.6, 2.6)
    camp_bits(.3, -1.5)


# ---------- defences
def stake_row():
    """4 m of points leaning towards the gap (+z). One is missing."""
    rail((-2.05, .62, .10), (2.05, .66, .12), .06, 6, .03)
    for k in range(11):
        x = -1.9 + .38 * k + jit(.06)
        if k == 7:
            continue
        pts = [at(x, -.1, -.55), at(x + jit(.05), .62, .12), at(x + jit(.08), 1.55 + rng.uniform(-.15, .35), .95)]
        pole("post", pts, .062, 6, .15)
        t = pts[2]
        tube([(t.x, t.z - .02, -t.y - .02), (t.x + .01, t.z + .32, -t.y + .30)], (.058, .006), (CHAR, (.16, .13, .10)), 6)
    for x in (-1.5, .3, 1.7):
        stick((x, -.05, .75), (x + .1, .66, .05), .05)
    heap(0, -.6, 2.1, .38, .20, EARTH, 4, 16)


def fire_trench():
    """4 m, dug, filled with brush that is burnt at one end and waiting at the other."""
    for s in (1, -1):
        tube([(-2.1, -.02, s * .72), (-.8, .16, s * .66), (.7, .18, s * .68), (2.1, -.02, s * .74)], (.12, .26, .24, .10), (EARTH, MUD), 7)
    heap(0, 0, 2.0, .50, .09, CHAR, 3, 16)
    for k in range(26):
        x = rng.uniform(-1.7, 1.8)
        q = [(x - .35, .10 + rng.uniform(0, .12), jit(.35)), (x + .35, .14 + rng.uniform(0, .15), jit(.35))]
        tube(q, (.025, .018), ((CHAR if x < 0 else (.34, .27, .19)),), 4)
    for k in range(4):
        lump("ember", at(-1.5 + .35 * k, .10, jit(.2)), (.07, .06, .04), EMBER)


def alarm_rope():
    """6 m: three posts, a rope, boards that clatter."""
    for x in (-3, 0, 3):
        stick((x, -.05, 0), (x + jit(.12), 1.55 + jit(.1), jit(.1)), .05)
    for a, b in ((-3, 0), (0, 3)):
        pts = line(at(a, 1.42, 0), at(b, 1.42, 0), .12, .018, .5, 8)
        for k in (1, 2, 4, 5, 7):
            q = pts[k]
            w, h = rng.uniform(.07, .11), rng.uniform(.26, .42)
            sheet([(q.x - w, q.y - .01, q.z - .05), (q.x + w, q.y + .01, q.z - .05)], (0, 0, -h), [tint(rng.choice(((.42, .34, .24), (.52, .45, .33), (.30, .24, .18))), .1)], .8, 2, 0, 0)


def hiding_pit():
    """A hole with a lid of boards and mud, pulled half aside."""
    heap(0, 0, 1.25, 1.05, .16, EARTH, 4, 14)
    quilt("hole", -.62, .62, -.5, .5, -.80, -.84, (.030, .026, .022), 5, 4, CLOTH, .04)
    for k in range(5):
        plank((.05 + .24 * k, .24 + .02 * k, -.62), (.10 + .24 * k, .27 + .02 * k, .66), (.23, .02, 0), .05)
    rail((.0, .32, -.35), (1.3, .38, -.30), .03)
    heap(1.35, .1, .4, .5, .30, MUD, 4, 9)
    stick((-.35, -.1, .25), (-.50, .75, -.15), .035)  # top of the ladder
    stick((-.05, -.1, .32), (-.20, .78, -.08), .035)
    rail((-.50, .52, -.05), (-.14, .52, .02), .022)


def lookout():
    """Four burnt house posts, a floor of doors at 3.4 m, a rag against the wind."""
    for x in (-1, 1):
        for z in (-1, 1):
            stick((x * 1.15, -.1, z * 1.15), (x * .95, 3.45 + .9 * (z < 0), z * .95), .095, .03)
    for s in (1, -1):
        burnt((s * 1.12, .3, -1.1), (s * .98, 3.1, .95), .05)
        rail((-1.1, 3.38, s * .95), (1.1, 3.38, s * .95), .06)
    for k in range(8):
        plank((-1.05 + .265 * k, 3.50, -1.15), (-1.05 + .265 * k, 3.50, 1.15 + jit(.12)), (.255, 0, 0), .05, "board6" if k < 4 else None)
    skin((1.0, 4.3, -1.0), (-1.0, 4.35, -1.0), (-1.05, 3.5, -.95), (1.05, 3.5, -.95), sag=0, swing=.5)
    rail((-1.0, 4.0, .95), (1.0, 4.02, .95), .03)
    for k in range(9):
        rail((.28, .25 + .38 * k, 1.28 - .03 * k), (.82, .25 + .38 * k, 1.28 - .03 * k), .025, 2)
    for x in (.28, .82):
        stick((x, -.05, 1.32), (x, 3.75, 1.0), .035)
    for x, n in ((-.9, 3), (-.55, 2)):
        for k in range(n):
            sheet([at(x - .09, 3.3 - .42 * k, 1.15), at(x + .09, 3.3 - .42 * k, 1.15)], (0, 0, -.34), [tint((.46, .38, .27), .1)], .6, 2, 0, 0)


PIECES = {f.__name__: f for f in (tent_ridge, tent_lean, tent_round, tent_torn, camp_fire, camp_sledge, cattle_hold, bandage_line, grave_mounds, claw_scar, ruin_corner, ruin_front, ruin_gable, stake_row, fire_trench, alarm_rope, hiding_pit, lookout)}
PIECES.update({"camp_stall_" + k: stall(k) for k in GOODS_OF})

if __name__ == "__main__":
    run(PIECES, 9100)
