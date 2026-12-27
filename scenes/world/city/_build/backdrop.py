"""The rest of the city seen from the two built rings: the stronghold, the officials' halls, the crowded houses, the sunken homes of
the Outer ring, palisades and terraces. Looks only, no collision. Writes the parts and where each copy stands (places.json);
build_backdrop.gd makes city_silhouette.tscn and city_silhouette_outer.tscn of them.

    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/backdrop.py out=<folder>
    godot --headless --path . --script res://scenes/world/city/_build/build_backdrop.gd -- in=<folder>

Everything below is in Godot axes: y up, z to the front, the city's middle at 0, 0; bearings from +z towards +x."""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: E402,F403
import kit  # noqa: E402

T = math.tan(math.radians(15))  # half a wedge's width at 1 m from the middle
STRAW, STRAWDARK, WORN = (0.66, 0.53, 0.31), (0.36, 0.27, 0.17), (0.50, 0.42, 0.29)
WOOD, WOODDARK, WOODPALE = (0.30, 0.19, 0.12), (0.13, 0.085, 0.06), (0.47, 0.32, 0.20)
EARTH, GRASS, DRY, STONE = (0.42, 0.34, 0.25), (0.33, 0.36, 0.17), (0.50, 0.44, 0.24), (0.58, 0.55, 0.50)
UNDYED, BLUEGREY = (0.74, 0.67, 0.53), (0.36, 0.42, 0.47)


def loft(slot, rings, cols=None, bands=None, name="slab", spin=None, caps=True):
    """A closed solid through `rings` of (x, y, z). cols = a colour for each ring (plain-coloured parts). bands = the texture band of
    each step (thatch, walls); a beam leaves it out. spin = (x, z, degrees) turns it all.
    caps = False leaves out both end faces, for ends nobody sees (in the ground, under a roof)."""
    p, n = Part(name, slot), len(rings[0])
    if slot >= GOODS:
        p.col = []
    ids = []
    for k, ring in enumerate(rings):
        row = []
        for q in ring:
            row.append(p.v(*turned(at(*q), spin)))
            if slot >= GOODS:
                c = cols[k] if cols else WOOD
                p.col.append((*tint(c, .06), 0.0))
        ids.append(row)
    u0 = rng.uniform(0, 4)
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            a, b, c, d = (Vector(q) for q in (rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
            if slot == TH:
                along = (b - a) if (b - a).length > (c - d).length else (c - d)
                along = along.normalized() if along.length > 1e-6 else Vector((1, 0, 0))
                band = bands[k][i % len(bands[k])] if isinstance(bands[k], tuple) else bands[k]
                lo, hi = small.BANDS[band]
                uv = [(u0 + q.dot(along), band_v(band, h * (hi - lo))) for q, h in ((a, .87), (b, .87), (c, 0), (d, 0))]
            elif slot == TI:
                band = "board%d" % rng.randrange(small.WALL_BANDS) if bands else "round"
                up = 0 if bands is None else 1
                uv = [(u0 + (q.y if up else h * (d - a).length), band_v(band, w)) for q, h, w in ((a, 0, 0), (b, 0, .3), (c, 1, .3), (d, 1, 0))]
            else:
                uv = ((0, 0),) * 4
            p.faces.append(((ids[k][i], ids[k][j], ids[k + 1][j], ids[k + 1][i]), uv))
    if not caps:
        p.open = True  # finish() turns only closed parts right side out
        mid_ = sum((Vector(p.verts[i]) for row in ids for i in row), Vector()) / (n * len(rings))
        out_ = 0.0
        for f, _uv in p.faces:
            a, b, c, d = (Vector(p.verts[i]) for i in f)
            out_ += (c - a).cross(d - b).dot((a + b + c + d) / 4 - mid_)
        if out_ < 0:
            p.faces = [(f[::-1], uv[::-1]) for f, uv in p.faces]
        return p
    for ring, row in ((rings[0], ids[0]), (rings[-1], ids[-1])):
        side = (lambda q: (q[0], band_v("field_a", .5))) if slot == TH else (lambda q: (q[0] * .3, band_v("board1", q[2] * .03 + .1)))
        p.faces.append((tuple(row), tuple(side(q) for q in ring)))
    return p


def turned(v, spin):
    if not spin:
        return v
    x, z, deg = spin
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    gx, gz = v.x, -v.y
    return at(x + gx * c + gz * s, v.z, z - gx * s + gz * c)


def oblong(hx, hz, y, mids=1, x=0.0, z=0.0, dip=0.0):
    """A ring round an oblong, with `mids` extra points on its front and back; dip lowers them."""
    n = mids + 1
    front = [(-hx + 2 * hx * k / n, y - (dip if 0 < k < n else 0), hz) for k in range(n + 1)]
    back = [(-q[0], q[1], -hz) for q in front]
    return [(x + a, b, z + c) for a, b, c in front + back]


def box(slot, x, z, hx, hz, y0, y1, c0=None, c1=None, taper=1.0, spin=None, mids=0, bands=None, caps=True):
    loft(slot, [oblong(hx, hz, y0, mids, x, z), oblong(hx * taper, hz * taper, y1, mids, x, z)], [c0 or WOOD, c1 or c0 or WOOD], bands, spin=spin, caps=caps)


def beam(slot, a, b, w, col=WOOD, spin=None, thin=1.0):
    a, b = Vector(a), Vector(b)
    s, t = small.frame(b - a)
    loft(slot, [[tuple(q + (s * i + t * j) * w / 2 * k) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, k in ((a, 1), (b, thin))], [col, col], spin=spin)


def hip(slot, x, z, ex, ez, y0, y1, rx, rz=.18, T_=.35, dip=0.0, steps=0, spin=None, ragged=0.0, thin=False, shades=(STRAWDARK, WORN, STRAW, STRAW), bow=0.0):
    """A thatched roof from its eaves (half ex by ez) to a ridge (half rx by rz): hipped when rx < ex, plain gables when not.
    `steps` = courses that show; bow swells the slope outwards; thin = no separate underside."""
    levels, end = [oblong(ex - T_ * .8, ez - T_ * .8, y0 - T_ * .3, 1, x, z), oblong(ex, ez, y0, 1, x, z)], "field_b" if rx < ex - .4 else "gable"
    cols, bands = [WOODDARK, shades[0]], ["cut"]
    for k in range(steps + 1):
        t0, t1 = k / (steps + 1), (k + 1) / (steps + 1)

        def ring(t, back):
            out = bow * math.sin(math.pi * t) - back
            r = oblong(ex + (rx - ex) * t + (out if end != "gable" else 0), max(rz, ez + (rz - ez) * t + out), y0 + T_ * .8 + (y1 - y0 - T_ * .8) * t, 1, x, z, dip * t)
            return [(a + jit(ragged), b + jit(ragged * .6), c + jit(ragged)) for a, b, c in r]
        levels += [ring(t0, .22 if k else 0), ring(t1, 0)]
        cols += [shades[1] if k == 0 else shades[0], shades[2] if k < steps else shades[3]]
        bands += ["cut", ("field_a" if k % 2 else "field_b", "field_a", end, "field_b", "field_a", end)]
    if thin:
        levels, cols, bands = levels[1:], cols[1:], bands[1:]
    loft(slot, levels, cols, bands, spin=spin)


def saddle(slot, x, z, rx, hz, y0, y1, T_=.6, flare=0.0, lift=0.0, spin=None, shades=(STRAWDARK, STRAW, STRAWDARK), wall=WOOD):
    """An open gabled roof whose ridge runs out past its eaves and lifts at the ends, as on the clay house models; boarded gables."""
    rings = []
    for s in (-1, -.55, 0, .55, 1):
        up = lift * abs(s) ** 2.2
        out = flare * abs(s)
        lo, hi = s * rx, s * (rx + out)
        rings.append([(x + a, b, z + c) for a, b, c in ((lo, y0, hz), (lo, y0 + T_ * .7, hz + T_ * .3), (hi, y1 + up, .25), (hi, y1 + up, -.25), (lo, y0 + T_ * .7, -hz - T_ * .3),
                                                        (lo, y0, -hz), (hi, y1 + up - T_ * 1.3, 0))])
    p = loft(slot, rings, [WORN] * 5, [("cut", "field_a", "field_b", "field_a", "cut", "field_b", "field_b")] * 4, spin=spin)
    if slot >= GOODS:
        for k in range(len(p.col)):
            p.col[k] = (*tint((shades[0], shades[1], shades[2], shades[2], shades[1], shades[0], WOODDARK)[k % 7], .05), 0.0)
    inner = rx - .9
    w = GOODS if slot >= GOODS else TI
    loft(w, [[(x + s * inner, y0 + .1, z + hz * .82), (x + s * inner, y1 - T_ * 1.4, z), (x + s * inner, y0 + .1, z - hz * .82)] for s in (-1, 1)], [wall, wall], spin=spin)


def horns(slot, x, z, end, y, size, spin=None, w=.5, col=WOODDARK):
    """Crossed gable boards standing up past both ridge ends."""
    for s in (-1, 1):
        for q in (-1, 1):
            beam(slot, (x + s * end, y - size * .9, z - q * size * .62), (x + s * (end + .35), y + size, z + q * size * .62), w, col, spin)


# --- the crowded houses: a lot of three with a shed, 27 m wide ----------------------------------------------------
HOMES = [  # x, z, turn, half width, half depth, wall height, ridge height, ridge half (>= width = gables), dip, seat of the smoke hood
    (-9.0, .4, 6, 3.3, 2.5, 2.3, 5.1, 3.9, .28, 1.0),
    (.2, -.9, 97, 3.6, 2.8, 2.7, 6.3, 1.9, .12, 0),
    (8.9, .7, -8, 3.0, 2.4, 2.0, 4.3, 3.5, .42, -.8),
]


def lot():
    for x, z, turn, wx, wz, wall, top, ridge, dip, hood in HOMES:
        spin = (x, z, turn)
        if ridge > wx:  # reed walls, drawn with the roofs; the hipped one is boarded
            box(TH, 0, 0, wx, wz, -.1, wall + .3, spin=spin, bands=["field_a"], caps=False)
        else:
            box(TI, 0, 0, wx, wz, -.1, wall + .3, mids=3, spin=spin, bands=1, caps=False)
            box(TI, .6, wz, .55, .12, 0, 1.8, spin=spin)
        hip(TH, 0, 0, wx + .65, wz + .75, wall, top, ridge + (.25 if ridge > wx else 0), dip=dip, spin=spin, ragged=.10, thin=True)
        r = min(ridge, wx + .5)
        loft(TI, [[(s * r * k, top - dip * q - .25, .5), (s * r * k, top - dip * q + .25, 0), (s * r * k, top - dip * q - .25, -.5)]
                  for s, k, q in ((-1, 1, 0), (1, .05, 1), (1, 1, 0))], spin=spin)
        if hood:
            loft(TH, [[(hood + s, top - .15, .8), (hood + s * 1.25, top + .55, 0), (hood + s, top - .15, -.8)] for s in (-.8, .8)], bands=["field_a"], spin=spin)
    loft(TH, [[(4.4 + s, 1.55, 3.6), (4.4 + s, 1.85, 3.6), (4.4 + s, 2.6, .9), (4.4 + s, 2.3, .9)] for s in (-1.8, 1.8)], bands=["field_b"])  # a shed between two of them
    box(TI, 4.4, 2.2, 1.4, 1.0, -.1, 1.9, bands=1, caps=False)


# --- an official's plot: a long hall on posts and its storehouse, 18 m wide --------------------------------------
def hall():
    for x in (-5, 5):
        for z in (-3.1, 3.1):
            box(TI, x, z, .3, .3, -.1, 1.5, caps=False)
    box(TI, 0, 0, 4.6, 2.7, 0, 1.3, bands=1, caps=False)
    box(TI, 0, 0, 6.0, 4.0, 1.25, 1.55)
    box(TI, 0, 0, 5.0, 3.1, 1.5, 4.2, mids=3, bands=1, caps=False)
    hip(TH, 0, 0, 6.6, 4.8, 3.7, 5.9, 4.9, 2.1, T_=.45, ragged=.05)
    saddle(TH, 0, 0, 5.0, 2.3, 5.75, 7.4, .4, 1.0, .25)
    box(TI, 0, 0, 5.4, .38, 7.2, 7.62)
    horns(TI, 0, 0, 5.5, 7.35, .55, w=.26)
    # the storehouse behind it, turned: tall legs, log walls
    spin = (10.6, -4.6, 84)
    box(TI, 0, 0, 1.9, 1.3, -.1, 1.9, spin=spin, bands=1, caps=False)
    box(TI, 0, 0, 2.5, 2.0, 1.8, 2.05, spin=spin)
    box(TI, 0, 0, 2.2, 1.7, 2.0, 4.2, mids=1, spin=spin, bands=1, caps=False)
    saddle(TH, 0, 0, 3.0, 2.6, 3.9, 6.3, .4, .5, .15, spin=spin)


# --- the Outer ring's sunken homes ------------------------------------------------------------------------------
def pit():
    def ring(hx, hz, y, wide=.72):
        return [(hx * a, y, hz * b) for a, b in ((-wide, 1), (wide, 1), (1, wide * .7), (1, -wide * .7), (wide, -1), (-wide, -1), (-1, -wide * .7), (-1, wide * .7))]
    loft(TH, [ring(3.2, 2.9, -.3), ring(2.9, 2.6, .35), ring(1.35, .32, 2.75)], None, ["cut", "field_a"])
    loft(TH, [[(s, 2.45, .7), (s * 1.2, 3.35, 0), (s, 2.45, -.7)] for s in (-1.6, 1.6)], bands=["field_b"])


# --- ten metres of palisade, three high -------------------------------------------------------------------------
def fence():
    n, d = 7, .16
    p = Part("wall_board", TI)
    low, tops, wide = [], [], 10 / n
    for k in range(n + 1):
        x, y = -5 + wide * k, 2.62 + (rng.uniform(-.12, .12) if 0 < k < n else 0)
        low.append([p.v(*at(x, -.4, s * d)) for s in (1, -1)])
        tops.append([p.v(*at(x, y, s * d)) for s in (1, -1)])
    for k in range(n):
        tip = 3.0 + rng.uniform(0, .75) * (1 if k % 3 else .5)
        mid_ = [p.v(*at(-5 + wide * (k + rng.uniform(.38, .62)), tip, s * d * .5)) for s in (1, -1)]
        band, u = "board%d" % rng.randrange(small.WALL_BANDS), rng.uniform(0, 4)
        a, b = band_v(band, 0), band_v(band, .28)
        for s in (0, 1):
            p.faces.append(((low[k][s], low[k + 1][s], tops[k + 1][s], mid_[s], tops[k][s]), ((u, a), (u, b), (u + 3, b), (u + 3.5, (a + b) / 2), (u + 3, a))))
        for e, f in ((tops[k], mid_), (mid_, tops[k + 1])):
            p.faces.append(((e[0], f[0], f[1], e[1]), ((u, a), (u, b), (u + .3, b), (u + .3, a))))
        p.faces.append(((low[k][0], low[k][1], low[k + 1][1], low[k + 1][0]), ((u, a), (u + .3, a), (u + .3, b), (u, b))))
    for k in (0, n):
        p.faces.append(((low[k][0], low[k][1], tops[k][1], tops[k][0]), ((0, a), (0, b), (3, b), (3, a))))
    box(TI, 0, 0, 5, .34, 1.85, 2.1)  # one rail that shows on both sides


# --- the ground -------------------------------------------------------------------------------------------------
def bank(radius, y0, y1, steps, top, mix_):
    """A twelve-sided terrace whose foot stays on the old straight line and whose banks slump inwards. steps = (inset, height 0-1, unevenness)."""
    n = 96
    p = Part("slab", GOODS)
    p.col, rows = [], []
    wander = [sum(math.sin(TAU * k / n * f + rng.uniform(0, 6)) / f for f in (5, 11, 17)) for k in range(n)]

    def outline(k):
        a = TAU * k / n
        near = (math.degrees(a) % 30) - 15
        return a, radius / math.cos(math.radians(near))
    for inset, h, rough in ((0, 0, 0), *steps):
        row = []
        for k in range(n):
            a, r = outline(k)
            r -= max(0, inset + rough * (wander[k] + rng.uniform(-.35, .35)))
            row.append(p.v(*at(r * math.sin(a), y0 + (y1 - y0) * h + (rng.uniform(-.06, .06) if 0 < h < 1 else 0), r * math.cos(a))))
            p.col.append((*tint(mix_(h, wander[k]), .12), 0.0))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for k in range(n):
            j = (k + 1) % n
            p.faces.append(((a[k], a[j], b[j], b[k]), ((0, 0),) * 4))
    for scale in (.62, .25):
        row = []
        for k in range(n // 4):
            a, r = outline(k * 4)
            row.append(p.v(*at(r * scale * math.sin(a), y1, r * scale * math.cos(a))))
            p.col.append((*tint(top, .10), 0.0))
        if scale > .5:
            for k in range(n // 4):
                j = (k + 1) % (n // 4)
                p.faces.append((tuple(rows[-1][(k * 4 + q) % n] for q in range(5)) + (row[j], row[k]), ((0, 0),) * 7))
        else:
            for k in range(n // 4):
                j = (k + 1) % (n // 4)
                p.faces.append(((last[k], last[j], row[j], row[k]), ((0, 0),) * 4))
            p.faces.append((tuple(row), ((0, 0),) * len(row)))
        last = row
    p.faces.append((tuple(reversed(rows[0])), ((0, 0),) * n))


def officials_terrace():
    bank(89.4, 0, 3, ((.5, .42, .35), (1.5, .96, .7), (2.9, 1, .5)), EARTH, lambda h, w: mix(mix(EARTH, GRASS, .45 + w * .5), DRY, h * .5))


def ring_ground(inner, outer, y0, y1, wedges, col, other, fine=False):
    """The same slabs as before, mottled; fine = smaller patches beside the part she walks in."""
    for i in wedges:
        p = Part("slab", GOODS)
        p.col = []
        turn = math.radians(15 + 30 * i)
        nu, nr = (10, 9) if fine and i in (1, 10) else (4, 2)
        grid = []
        for y in (y0, y1):
            rows = []
            for a in range(nr + 1):
                r = inner + (outer - inner) * a / nr
                row = []
                for b in range(nu + 1):
                    u = T * r * (2 * b / nu - 1)
                    row.append(p.v(*at(u * math.cos(turn) + r * math.sin(turn), y, r * math.cos(turn) - u * math.sin(turn))))
                    p.col.append((*tint(mix(col, rng.choice((other, GRASS, DRY)) if fine else other, rng.random() * .7), .08), 0.0))
                rows.append(row)
            grid.append(rows)
        for rows in grid:
            for a in range(nr):
                for b in range(nu):
                    p.faces.append(((rows[a][b], rows[a][b + 1], rows[a + 1][b + 1], rows[a + 1][b]), ((0, 0),) * 4))
        rim = [(0, b) for b in range(nu)] + [(a, nu) for a in range(nr)] + [(nr, b) for b in range(nu, 0, -1)] + [(a, 0) for a in range(nr, 0, -1)]
        for (a, b), (c, d) in zip(rim, rim[1:] + rim[:1]):
            p.faces.append(((grid[0][a][b], grid[0][c][d], grid[1][c][d], grid[1][a][b]), ((0, 0),) * 4))


FIELD, MOAT = (0.40, 0.43, 0.30), (0.20, 0.27, 0.27)


def common_ground():
    ring_ground(90, 160, -3, 0, range(1, 11), (0.30, 0.225, 0.155), (0.26, 0.265, 0.14), True)
    yards()


def stick(a, b, w, col, spin=None):
    """A three-sided pole."""
    a, b = Vector(a), Vector(b)
    s, t = small.frame(b - a)
    loft(GOODS, [[tuple(q + (s * math.cos(TAU * k / 3) + t * math.sin(TAU * k / 3)) * w / 2) for k in range(3)] for q in (a, b)], [col, col], spin=spin)


def clump(x, z, rows, col, top, n, rough):
    """A bush or a tuft: uneven rings of (radius, height), each corner its own shade. The last ring is the crown."""
    p, rings = Part("clump", GOODS), []
    p.col = []
    turn = rng.uniform(0, TAU)
    for k, (r, y) in enumerate(rows):
        ring = []
        for i in range(n):
            a, q = turn + TAU * (i + rng.uniform(-.2, .2)) / n, r * rng.uniform(1 - rough, 1 + rough)
            ring.append(p.v(*at(x + q * math.sin(a), y + (jit(rough * .5) if k else 0), z + q * math.cos(a))))
            p.col.append((*tint(mix(col, top, k / (len(rows) - 1)), .2), 0.0))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            p.faces.append(((a[i], a[j], b[j], b[i]), ((0, 0),) * 4))
    for ring in (rings[0], rings[-1]):
        p.faces.append((tuple(ring), ((0, 0),) * n))


def yards():
    """What she sees over the side fences from a roof 10 m off: poles, doors and posts on the first houses, wattle fences, beds, weeds."""
    lots, taken = both["common"]["lot"], []
    for x, _y, z, turn, _sx, tall, _sz in lots:
        off = abs(math.degrees(math.atan2(x, z))) - 30
        if off > 34:
            continue
        for hx, hz, deg, wx, wz, wall, top, ridge, dip, _hood in HOMES:
            v = turned(at(hx, 0, hz), (x, z, math.degrees(turn)))
            taken.append((v.x, -v.y, math.radians(deg) + turn, wx + .9, wz + 1.0))
            if off > 12:
                continue
            spin, ez = (v.x, -v.y, deg + math.degrees(turn)), wz + .75
            for sx in (-1, 1):
                for sz in (-1, 1):
                    stick((sx * wx, -.1, sz * wz), (sx * wx, (wall + .2) * tall, sz * wz), .3, WOODDARK, spin)
            for s in (-1, 1):
                box(GOODS, s * wx * .3, s * (wz + .02), .55, .1, 0, 1.75 * tall, (.05, .04, .035), (.08, .06, .05), 1, spin)
                stick((s * wx * .3 - .9, 1.85 * tall, s * (wz + .1)), (s * wx * .3 + .9, 1.85 * tall, s * (wz + .1)), .24, WOODPALE, spin)
                reach_ = min(ridge, wx) * .8
                for q in (-1, 0, 1):  # poles tied over the ridge
                    a, b = q * reach_ + jit(.2), q * reach_ + jit(.2)
                    stick((a, (wall + .3) * tall, s * (ez + .1)), (b, (top - dip * (1 - abs(q) * .8) + .2) * tall, s * .1), .2, WOODDARK, spin)

            if ridge > wx:  # its two gables: a tie and a smoke hole
                for s in (-1, 1):
                    gable = lambda f: s * (wx + .65 + (ridge - wx - .4) * f)
                    rise = lambda f: (wall + .28 + (top - wall - .28) * f) * tall
                    stick((gable(.42) + s * .12, rise(.42), -ez * .6), (gable(.42) + s * .12, rise(.42), ez * .6), .26, WOODDARK, spin)
                    loft(GOODS, [[(gable(f) + s * d, rise(f), q) for f, q in ((.52, -.55), (.52, .55), (.8, 0))] for d in (-.1, .2)], [(.05, .04, .035)] * 2, spin=spin)

    def free(x, z, room):
        if any(math.hypot(x - a, z - b) < room + .8 for a, b in TREES):
            return False
        for a, b, turn, hx, hz in taken:
            dx, dz = x - a, z - b
            if abs(dx * math.cos(turn) - dz * math.sin(turn)) < hx + room and abs(dx * math.sin(turn) + dz * math.cos(turn)) < hz + room:
                return False
        return True

    def spot(room):
        """Beside the edge of the free part, never within 2 m of it."""
        for _try in range(400):
            side, r, gap = rng.choice((-1, 1)), rng.uniform(95, 155), 2 + room + 24 * rng.random() ** 1.5
            a = math.radians(30) + math.asin(gap / r)
            x, z = side * r * math.sin(a), r * math.cos(a)
            if free(x, z, room):
                return x, z, math.degrees(a) * side
        sys.exit("BACKDROP: no room left in the yards")
    for _k in range(26):  # rough grass
        x, z, _a = spot(.6)
        for _q in range(4):
            a, q, h = rng.uniform(0, TAU), 1.9 * math.sqrt(rng.random()), rng.uniform(.4, .8)
            gx, gz = x + q * math.sin(a), z + q * math.cos(a)
            if free(gx, gz, .4):
                dye = tint(rng.choice((GRASS, DRY, (.42, .34, .15))), .15)
                clump(gx, gz, ((h * .9, -.05), (h * 1.05, h * .3), (h * .12, h * 1.1)), tuple(q2 * .65 for q2 in dye), dye, 5, .35)
    for _k in range(26):  # bushes
        x, z, _a = spot(.9)
        green, w, h = rng.choice(((.22, .27, .12), (.30, .33, .14), (.40, .36, .16))), rng.uniform(.6, 1.1), rng.uniform(.8, 1.7)
        clump(x, z, ((w * .7, -.05), (w * 1.1, h * .35), (w * .85, h * .75), (w * .3, h)), tuple(q * .55 for q in green), green, 7, .28)
    for _k in range(10):  # beds
        x, z, a = spot(2.0)
        spin = (x, z, a + jit(8))
        for q in (-1.5, -.5, .5, 1.5):
            w = [rng.uniform(.2, .42) for _s in range(5)]
            loft(GOODS, [[(-2.2 + 1.1 * k, -.05, q - w[k]), (-2.2 + 1.1 * k + jit(.2), w[k], q + jit(.1)), (-2.2 + 1.1 * k, -.05, q + w[k])] for k in range(5)],
                 [tint((.27, .31, .13), .35) for _s in range(5)], spin=spin)
    for _k in range(14):  # wattle fences
        x, z, a = spot(1.6)
        spin = (x, z, a + rng.choice((0, 90)) + jit(8))
        pts = [(-1.6 + .8 * k, 1.15 + jit(.22)) for k in range(5)]
        loft(GOODS, [[(u, -.1, .06), (u, h, .06), (u, h, -.06), (u, -.1, -.06)] for u, h in pts], [rng.choice((WEAVE, (.37, .29, .19), ROPE))] * 5, spin=spin)
        for u, h in pts[::2]:
            stick((u, -.2, 0), (u + jit(.08), h + .35, 0), .16, WOODDARK, spin)


def common_ground_all():
    ring_ground(90, 160, -3, 0, range(12), (0.30, 0.225, 0.155), (0.26, 0.265, 0.14))


def outer_ground_all():
    ring_ground(160, 240, -5, -2, range(12), FIELD, DRY)


def outer_ground():
    ring_ground(160, 240, -5, -2, range(2, 10), FIELD, DRY)
    ring_ground(240.6, 247, -6, -3.4, range(12), MOAT, MOAT)


# --- the stronghold, with its own terrace ------------------------------------------------------------------------
def tower(x, z, top, half=2.6, turn=0, booth=True):
    """A lookout on four leaning legs: boarded foot, braces, a railed floor, a steep roof."""
    spin, g = (x, z, turn), 8.0
    floor = top - 7.2
    for sx in (-1, 1):
        for sz in (-1, 1):
            beam(GOODS, (sx * half * 1.25, g - .2, sz * half * 1.25), (sx * half * .86, top - 3.2, sz * half * .86), .85, WOOD, spin, .8)
    tall = (floor - g) / 2
    for k in range(2):
        a, b = g + .4 + tall * k, g + tall * (k + 1)
        for s in (-1, 1):
            e = half * (1.22 - .17 * k)
            beam(GOODS, (-e * (1 if k else -1), a, s * e), (e * (1 if k else -1), b, s * e), .5, WOODDARK, spin)
            beam(GOODS, (s * e, a, -e * (1 if k else -1)), (s * e, b, e * (1 if k else -1)), .5, WOODDARK, spin)
    if booth:
        box(GOODS, 0, 0, half * 1.02, half * 1.02, g - .1, g + tall * .95, WOODDARK, WOOD, .93, spin)
    box(GOODS, 0, 0, half + 1.0, half + 1.0, floor, floor + .45, WOODDARK, WOODDARK, 1, spin)
    box(GOODS, 0, 0, half + .85, half + .85, floor + .4, floor + 1.7, WOODPALE, WOODPALE, 1.04, spin)
    box(GOODS, 0, 0, half * .8, half * .8, floor + 1.6, top - 3.0, (.05, .04, .035), WOODDARK, 1, spin)
    hip(GOODS, 0, 0, half + 1.7, half + 1.5, top - 3.9, top, 1.9, .2, T_=.6, steps=1, spin=spin, bow=.18)
    beam(GOODS, (-2.5, top + .1, 0), (2.5, top + .1, 0), .7, WOODDARK, spin)


def raised(x, z, turn, hx, hz, lift, wall, top, horned=True):
    """A lesser hall or storehouse on posts."""
    spin, g = (x, z, turn), 8.0
    for k in range(4):
        for s in (-1, 1):
            box(GOODS, -hx * .92 + hx * 1.84 * k / 3, s * hz * .9, .38, .38, g - .1, g + lift, WOOD, WOODDARK, 1, spin)
    box(GOODS, 0, 0, hx * .8, hz * .7, g, g + lift, (.05, .04, .035), WOODDARK, 1, spin)
    box(GOODS, 0, 0, hx + .9, hz + .9, g + lift, g + lift + .4, WOODPALE, WOODPALE, 1, spin)
    box(GOODS, 0, 0, hx, hz, g + lift + .3, g + wall + .4, WOOD, WOODDARK, 1, spin, 3)
    for k in range(5):
        for s in (-1, 1):
            box(GOODS, -hx + hx * 2 * k / 4, s * hz, .28, .22, g + lift + .3, g + wall + .4, WOODPALE, WOOD, 1, spin)
    saddle(GOODS, 0, 0, hx + 1.0, hz + 1.5, g + wall, g + top, .7, 1.2, .6, spin)
    beam(GOODS, (-hx - 1.4, g + top + .15, 0), (hx + 1.4, g + top + .15, 0), .6, WOODDARK, spin)
    if horned:
        horns(GOODS, 0, 0, hx + 1.7, g + top + .6, 1.0, spin, .36)


def great_hall():
    g, z = 8.0, -2.0
    box(GOODS, 0, z, 19.5, 14.5, g - .1, g + 1.6, STONE, DRY, .95)
    y = g + 1.5
    for k in range(8):
        for s in (-1, 1):
            box(GOODS, -13.3 + 26.6 * k / 7, z + s * 8.8, .62, .62, y, y + 3.4, WOODPALE, WOODDARK)
    box(GOODS, 0, z, 12, 7.2, y, y + 3.2, (.04, .03, .03), (.04, .03, .03))
    box(GOODS, 0, z, 15.6, 10.8, y + 3.2, y + 3.9, WOODPALE, WOODPALE)
    for s in (-1, 1):  # the rail of the gallery
        beam(GOODS, (-15.4, y + 5.0, z + s * 10.6), (15.4, y + 5.0, z + s * 10.6), .32, WOODPALE)
        beam(GOODS, (s * 15.4, y + 5.0, z - 10.6), (s * 15.4, y + 5.0, z + 10.6), .32, WOODPALE)
        for k in range(7):
            box(GOODS, -15.4 + 30.8 * k / 6, z + s * 10.6, .2, .2, y + 3.8, y + 5.2, WOODPALE)
    box(GOODS, 0, z, 12.6, 7.8, y + 3.8, y + 9.2, WOOD, WOODDARK, 1, None, 5)
    for k in range(8):
        for s in (-1, 1):
            box(GOODS, -12.6 + 25.2 * k / 7, z + s * 7.9, .42, .3, y + 3.8, y + 9, WOODPALE, WOOD)
    box(GOODS, 0, z + 8.0, 1.7, .25, y + 3.9, y + 7.6, (.04, .03, .03), (.04, .03, .03))
    # steps up the front
    loft(GOODS, [[(sx * 2.4, q, w) for sx, q, w in ((-1, a, b), (1, a, b), (1, c, d), (-1, c, d))] for a, b, c, d in ((g + .4, z + 19, g - .2, z + 18.4), (y + 3.9, z + 10.6, y + 3.0, z + 10.4))], [WOODPALE, WOODPALE])
    hip(GOODS, 0, z, 17.6, 12.6, y + 7.7, y + 13.4, 12.6, 6.3, T_=1.2, steps=2, bow=.3)
    saddle(GOODS, 0, z, 13.0, 6.9, y + 12.9, y + 20.8, 1.2, 2.8, .6, wall=WOODPALE)
    for f in (.3, .62):  # poles laid along the thatch
        for s in (-1, 1):
            line_ = [(q * (13.0 + 2.8 * abs(q) * f), y + 13.74 + (7.06 + .6 * abs(q) ** 2.2) * f + .15, z + s * (7.08 - 6.83 * f)) for q in (-1, -.55, 0, .55, 1)]
            loft(GOODS, [[(a, b - .3, c - s * .1), (a, b + .12, c + s * .25), (a, b + .22, c - s * .1)] for a, b, c in line_], [WOOD] * 5)
    top = y + 20.9
    loft(GOODS, [[(x, top + h - .5, z + .85), (x, top + h + .45, z + .4), (x, top + h + .45, z - .4), (x, top + h - .5, z - .85)] for x, h in ((-15.9, .7), (-9, .2), (0, 0), (9, .2), (15.9, .7))], [WOODDARK] * 5)
    for k in range(-3, 4):  # billets across the ridge
        beam(GOODS, (k * 3.4, top + .7 + .02 * k * k, z - 1.7), (k * 3.4, top + .7 + .02 * k * k, z + 1.7), .85, WOODPALE)
    horns(GOODS, 0, z, 15.5, top + .8, 2.0, None, .75)


def gatehouse():
    z = 37.6
    for x in (-3.4, 3.4):
        for dz in (-1.8, 1.8):
            box(GOODS, x, z + dz, .65, .65, 7.8, 13.5, WOOD, WOODDARK)
    for x in (-4.6, 4.6):
        box(GOODS, x, z, 1.5, 1.6, 7.8, 13.0, WOODDARK, WOOD)
    box(GOODS, 0, z - 1.0, 2.9, .3, 7.8, 12.6, (.07, .05, .04), WOODDARK)  # the shut leaves
    box(GOODS, 0, z, 6.6, 2.9, 12.6, 13.1, WOODPALE)
    box(GOODS, 0, z, 5.6, 2.1, 13.0, 15.4, WOOD, WOODDARK, 1, None, 3)
    hip(GOODS, 0, z, 7.4, 3.9, 14.9, 18.2, 5.6, .25, T_=.6, steps=1)
    beam(GOODS, (-6, 18.3, z), (6, 18.3, z), .6, WOODDARK)


def cedar(x, z, tall, wide):
    """A dark old tree behind the roofs. Alpha 1 = leaves in the far land's shader: red is their shade."""
    lean = (jit(.5), jit(.5))
    n, y = 7, 8.0 + tall * .16
    p = Part("slab", GOODS)
    p.col, rows = [], []
    for t, r, shade in ((0, .3, .4), (.05, .95, .6), (.27, .72, .85), (.31, 1.0, .6), (.52, .55, .9), (.57, .78, .65), (.78, .38, .95), (.82, .52, .75), (.95, .3, 1.0), (1, .08, 1.1)):
        row = []
        for k in range(n):
            a, q = TAU * (k + t * 3) / n, wide * r * rng.uniform(.68, 1.22)
            row.append(p.v(*at(x + lean[0] * t + q * math.sin(a), y + tall * .84 * t + jit(.55), z + lean[1] * t + q * math.cos(a))))
            p.col.append((shade, shade, shade, 1.0))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for k in range(n):
            j = (k + 1) % n
            u, h = k * 1.3, rows.index(a) * 1.1
            p.faces.append(((a[k], a[j], b[j], b[k]), ((u, h), (u + 1.3, h), (u + 1.3, h + 1.4), (u, h + 1.4))))
    p.faces += [(tuple(rows[0]), ((0, 0),) * n), (tuple(rows[-1]), ((0, 0),) * n)]
    beam(GOODS, (x, 7.8, z), (x, y + .6, z), wide * .28, WOODDARK)


def stronghold():
    bank(40, 3, 8, ((.7, .34, .15), (1.5, .37, .2), (2.2, .93, .25), (3.0, 1, .2)), EARTH,
         lambda h, w: mix(STONE, EARTH, .15 + w * .15) if h < .36 else mix(GRASS, DRY, .5 + w * .5))  # river stones on the lower step
    great_hall()
    gatehouse()
    tower(-24, 24, 28.5, 2.7, 8)
    tower(24, 24, 24.5, 2.4, -14)
    tower(-24, -24, 23.0, 2.4, 40, False)
    tower(24, -24, 26.0, 2.5, 31, False)
    raised(23.5, 5, 82, 6.4, 3.6, 1.7, 5.0, 10.2)
    raised(-25, 5.5, 97, 4.4, 3.0, 2.6, 5.6, 9.8)
    raised(-13, 22, 3, 5.2, 3.0, 1.6, 4.4, 8.4, False)
    raised(12.5, 24, -5, 3.6, 2.6, 2.4, 5.0, 8.6)
    raised(-9, -27, 4, 7.5, 3.6, 1.6, 5.0, 10.5)
    for x, z, tall, wide in ((-22, -12, 24, 4.4), (-17, -20, 19, 3.8), (-27, -4, 16, 3.4), (20, -12, 20, 4.0), (14, -21, 25, 4.6), (28, -7, 15, 3.2), (4, -24, 21, 4.0)):
        cedar(x, z, tall, wide)
    for k in range(-7, 8):  # undyed cloth along the front palisade
        if abs(k) > 1:
            a, r = math.radians(k * 11 + jit(2)), 36.0
            x, z, top, wide = r * math.sin(a), r * math.cos(a), 19.0 + jit(1.3), rng.uniform(1.35, 1.75)
            beam(GOODS, (x, 7.8, z), (x, top + .9, z), .36, WOODDARK, None, .6)
            c, s = math.cos(a), -math.sin(a)
            beam(GOODS, (x - .3 * c, top, z - .3 * s), (x + (wide + .4) * c, top + .15, z + (wide + .4) * s), .24, WOODDARK)
            fall, m = rng.uniform(5.2, 7.6), .25 + wide * rng.choice((.36, .64))
            for q0, q1, dye, short in ((.25, m, UNDYED, 1), (m, .25 + wide, BLUEGREY if k % 3 else UNDYED, rng.uniform(.72, .9))):  # two widths, the outer one shorter
                sheet([at(x + q * c, top + .05, z + q * s) for q in (q0, q1)], (0, 0, -fall * short), [tint(dye, .06)], .8, 4, ragged=.06)


PIECES = {"backdrop_lot": lot, "backdrop_hall": hall, "backdrop_pit": pit, "backdrop_fence": fence, "backdrop_stronghold": stronghold, "backdrop_officials": officials_terrace,
          "backdrop_common_part": common_ground, "backdrop_common_all": common_ground_all, "backdrop_outer_all": outer_ground_all, "backdrop_outer_part": outer_ground}


# --- where the copies stand ---------------------------------------------------------------------------------------
# x, z of the trees place_common.gd plants just outside the free wedges ("Outside" in CityCommon_Scenery.tscn): lots step round them
TREES = [(83.8, 123.5), (67.6, 97.8), (-86.2, 132.2), (-88.7, 124.3), (-61.9, 88.0), (67.4, 104.6), (84.7, 134.7), (75.2, 114.4), (-71.6, 100.9)]
PLOTS = [(-9, .4, 4.4, 3.6), (.2, -.9, 3.8, 4.5), (8.9, .7, 4.1, 3.5), (4.4, 2.2, 2.0, 1.7)]  # middle and half size of each roof in a lot


def clear_of_trees(x, z, turn):
    for tx, tz in TREES:
        dx, dz = tx - x, tz - z
        a, b = dx * math.cos(turn) - dz * math.sin(turn), dx * math.sin(turn) + dz * math.cos(turn)
        if any(abs(a - px) < hx + .3 and abs(b - pz) < hz + .3 for px, pz, hx, hz in PLOTS):
            return False
    return True


def places(outer):
    """x, y, z, turn (radians), scale x, y, z of every copy. outer = as seen from the Outer ring, where only its own four wedges
    (bearings -60 to 60) are left free; from the Common ring the free part is its two wedges, bearings -30 to 30."""
    r_ = random.Random(77 + outer)
    put = {k: [] for k in ("lot", "hall", "pit", "fence", "smoke")}
    free = 0 if outer else 30

    def far(deg):
        return abs((deg + 180) % 360 - 180) > 115
    for row, r in enumerate((98.0, 110.0, 130.0, 142.0, 153.0)):
        # its corners stay 1.5 m outside the free wedges: 14.6 m to the side, 5 m deep
        edge = free + (math.degrees(math.atan2(14.8, r - 5)) + 1.0 if free else 0)
        n = int((360 - 2 * edge) / math.degrees(28.6 / r)) + (1 if free else 0)
        for k in range(n):
            deg = edge + (360 - 2 * edge) * k / (n - 1 if free else n) + (0 if free else row * 5.0)
            if far(deg) and row in (1, 3) or not outer and row == 3 and abs((deg + 180) % 360 - 180) > 90 or outer and (row == 1 or row == 3 and abs((deg + 180) % 360 - 180) > 75 or row == 2 and far(deg)):
                continue  # shortcut: thinner where the terrace or the front rows hide it; fill in if anybody ever stands there
            swing = 0 if free and k in (0, n - 1) else math.radians(r_.choice((-1, 1)) * r_.uniform(1, 4))
            a = math.radians(deg)
            rr = r + (r_.uniform(-.8, .8) if 0 < row < 4 else 0)
            half = math.pi if r_.random() < .5 else 0
            for step in range(24):  # turned round, then further along, until no tree stands in a house
                away = math.radians(step // 2 * .35) * (0 if outer else 1 if deg < 180 else -1)
                x, z, turn = rr * math.sin(a + away), rr * math.cos(a + away), a + away + swing + half + math.pi * (step % 2)
                if outer or clear_of_trees(x, z, turn):
                    break
            else:
                sys.exit("BACKDROP: a tree stands in the lot at bearing %.0f" % deg)
            put["lot"].append([x, 0, z, turn, 1, r_.uniform(.88, 1.18), 1])
    for i in range(12):
        for u in (-9.0, 9.0):
            a = math.radians(15 + 30 * i)
            uu, r = u + r_.uniform(-.8, .8), 64.5 + r_.uniform(-3, 1)
            put["hall"].append([uu * math.cos(a) + r * math.sin(a), 3, r * math.cos(a) - uu * math.sin(a), a + math.radians(r_.uniform(-7, 7)), 1, r_.uniform(.88, 1.0), 1])
        if not (outer and i in (0, 1, 10, 11)):
            for r in (176.0, 194.0, 214.0, 232.0)[:4 if outer else 3]:
                for u in (-27.0, 9.0) if far(15 + 30 * i) or not outer and r > 190 else (-36.0, -18.0, 0.0, 18.0, 36.0):
                    a, uu, rr = math.radians(15 + 30 * i), u + math.fmod(r, 7) + r_.uniform(-3, 3), r + r_.uniform(-3, 3)
                    s = r_.uniform(.85, 1.2)
                    put["pit"].append([uu * math.cos(a) + rr * math.sin(a), -2, rr * math.cos(a) - uu * math.sin(a), r_.uniform(0, TAU), s, s * r_.uniform(.85, 1.15), s])
    rings = [(38.0, 8.0, range(12), 2, 1.45), (160.0, 0.0, range(2, 10) if outer else range(1, 11), 8, 1.0)] + ([(240.0, -2.0, range(2, 10), 9, 1.0)] if outer else [])
    for r, y, wedges, n, tall in rings:
        for i in wedges:
            a, m = math.radians(15 + 30 * i), n if r < 50 or outer and not far(15 + 30 * i) else n * 3 // 4 if not far(15 + 30 * i) else n // 2
            for k in range(m):
                u = T * r * (2 * (k + .5) / m - 1)
                put["fence"].append([u * math.cos(a) + r * math.sin(a), y, r * math.cos(a) - u * math.sin(a), a, 2 * T * r / m / 10, tall * r_.uniform(.95, 1.06), 1])
    put["smoke"] = [[2, 29, -2, 0, .55, .62, .55], [-26, 17, 4, 0, .35, .45, .35], [22, 17, 7, 0, .3, .5, .3], [-52, 9, 36, 0, .3, .4, .3], [58, 9, 30, 0, .3, .36, .3]]
    return put


def check(put, outer):
    """Nothing stands in the part of the city she walks in, nor nearer to it than the plain boxes did (0.5 m)."""
    limit = math.radians(60 if outer else 30)
    for x, _y, z, turn, _sx, _sy, _sz in put["lot"] + put["pit"]:
        lot_ = math.hypot(x, z) < 160
        if lot_ and outer:
            continue
        hx, hz = (13.6, 4.6) if lot_ else (3.9, 3.9)
        for cx, cz in ((-hx, -hz), (hx, -hz), (hx, hz), (-hx, hz)):
            px, pz = x + cx * math.cos(turn) + cz * math.sin(turn), z - cx * math.sin(turn) + cz * math.cos(turn)
            gap = math.hypot(px, pz) * math.sin(min(math.pi / 2, abs(math.atan2(px, pz)) - limit))
            if (lot_ or outer) and gap < .5:
                sys.exit("BACKDROP: a copy at %.1f, %.1f comes within %.2f m of the playable part" % (x, z, gap))


out = next((a[4:] for a in sys.argv if a.startswith("out=")), None) or sys.exit("say where to: out=<folder>")
both = {"common": places(0), "outer": places(1)}
for which, put in both.items():
    check(put, which == "outer")
kit.run(PIECES, 500)
with open(os.path.join(out, "places.json"), "w") as f:
    json.dump(both, f)
