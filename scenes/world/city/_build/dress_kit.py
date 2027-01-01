"""What the three dress_*.py scripts share: household dressings, looks only (no collision).
Wall pieces: Godot axes, origin on the ground at the wall's face, y = real height, z = out from the wall, x = along it.
Roof pieces: flat; y = 1 is the thatch, z runs DOWN the slope, x along the ridge. Ridge pieces: y = 1 is the ridge line, the sides fall
.675 a metre. The 1 m lift keeps them out of the shaders' dark damp foot; placement takes it off again.
Whatever must not vanish at 40 m goes in TI, TH or CLOTH: the importer stops drawing GOODS there."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: E402,F403
import kit  # noqa: E402
import river_homes as rh  # noqa: E402

LIFT, PITCH, FALL = 1.0, math.radians(34), .675
TURF, MOSS, NEWREED = (.24, .19, .12), (.36, .38, .19), rh.NEWREED
THATCHY = (.45, .38, .24)
GRASS = ((.36, .39, .17), (.47, .44, .21), (.56, .48, .27))
LEAF = ((.29, .36, .14), (.38, .41, .17), (.58, .50, .18))
GOURD, STONE, DEAD = (.62, .60, .34), (.47, .40, .31), (.40, .33, .22)
NEWSTRAW = (.52, .45, .31)  # duller than it should look: cloth lets the sun through
VIOLET, WHITE = (.45, .33, .50), (.80, .77, .66)
bar = rh.bar


def stone(x, y, z, r=.15):
    lump("stone", at(x, y, z), (r, r * .85, r * .6), STONE)


def soot(x0, x1, y0, y1, z0, z1):
    """What lies behind an opening; in timber, so it stays at 40 m."""
    rings = [[at(x0, y0, z), at(x1, y0, z), at(x1, y1, z), at(x0, y1, z)] for z in (z0, z1)]
    Part("soot", TI).loft(rings, lambda _k, _i, j: (.1 * j, band_v("soot", .10)), lambda _e, _i, co: (co.x, band_v("soot", .10)))


def plants(roots, tall, cols, tilt=PITCH, spread=.45, wide=.05, swing=.35):
    """river_homes.blades, standing upright in the world once the slope is tilted."""
    first = len(parts)
    rh.blades([at(*q) for q in roots], tall, cols, spread, wide, swing)
    if tilt:
        c, s = math.cos(tilt), math.sin(tilt)
        for p in parts[first:]:
            for k, v in enumerate(p.verts):
                r = at(*roots[k // 5])
                d = v - r
                p.verts[k] = r + Vector((d.x, d.y * c + d.z * s, d.z * c - d.y * s))


def flowers(spots, col, r=.045, front=False):  # front: open towards the lane, not the sky
    p = Part("flowers", CLOTH)
    p.col, p.open = [], True
    for x, y, z in spots:
        ids = [p.v(*at(x + a * r, y + (c if front else b) * r, z + (b if front else c) * r)) for a, b, c in ((-1, 0, 0), (0, .4, 1), (1, 0, 0), (0, .4, -1))]
        p.col += [(*tint(col, .1), .3)] * 4
        p.faces.append((tuple(ids), ((0, 0),) * 4))


def quilt(name, x0, x1, z0, z1, top, low, col, nx=6, nz=4, slot=GOODS, edge=.09, prof=None, edge_col=None):
    """A closed, uneven pad on the slope: ragged outline, domed top, its rim sunk to `low` under the thatch's plane."""
    p = Part(name, slot)
    p.col = []
    rows = []
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1):
            rim = i in (0, nx) or j in (0, nz)
            x, z = x0 + (x1 - x0) * i / nx + jit(edge if rim else .03), z0 + (z1 - z0) * j / nz + jit(edge if rim else .03)
            if edge_col:  # corners pulled in: a patch, not a rug
                a, b = 2 * i / nx - 1, 2 * j / nz - 1
                mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
                x, z = mx + (x - mx) * math.sqrt(1 - .42 * b * b), mz + (z - mz) * math.sqrt(1 - .42 * a * a)
            y = (low if rim else top + jit(.02)) + (prof(z) if prof else 0)
            row.append(p.v(*at(x, LIFT + y, z)))
            p.col.append((*tint(edge_col if rim and edge_col else tuple(q * (.7 if rim else 1) for q in col), .14), 0.0))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(nx):
            p.faces.append(((a[i], b[i], b[i + 1], a[i + 1]), ((0, 0),) * 4))
    ring = rows[0] + [r[-1] for r in rows[1:]] + rows[-1][-2::-1] + [r[0] for r in rows[-2:0:-1]]
    under = []
    for i in ring:
        v = p.verts[i]
        under.append(p.v(v.x, v.y, v.z - .16))
        p.col.append((*(q * .5 for q in col), 0.0))
    m = len(ring)
    for k in range(m):
        p.faces.append(((ring[k], ring[(k + 1) % m], under[(k + 1) % m], under[k]), ((0, 0),) * 4))
    p.faces.append((tuple(reversed(under)), ((0, 0),) * m))
    return p


def leafy(pts, n, size=.13):
    """Broad leaves in a loose row along points; two triangles each."""
    p = Part("leaves", CLOTH)
    p.col, p.open = [], True
    for _ in range(n):
        k = rng.uniform(0, len(pts) - 1.001)
        q = pts[int(k)].lerp(pts[int(k) + 1], k % 1) + at(jit(.07), rng.uniform(-.16, .05), rng.uniform(-.04, .07))
        f, s = rng.uniform(-.6, .6), size * rng.uniform(.7, 1.3)
        a, b = Vector((math.cos(f), -.45, math.sin(f))) * s * .5, Vector((-math.sin(f) * .7, -.35, -math.cos(f))) * s
        c = tint(rng.choice(LEAF), .15)
        ids = [p.v(*v) for v in (q - a * .2, q + a + b * .45, q + b, q - a + b * .45)]
        p.col += [(*(x * .7 for x in c), .05)] + [(*c, .25)] * 3
        p.faces.append((tuple(ids), ((0, 0),) * 4))


def tufts(spots, tilt):
    """Tight tufts, each (x, y, z, height, blades): a tuft reads through the paint filter where a single blade doesn't."""
    for x, y, z, h, n in spots:
        first = [(x + jit(.07), y, z + jit(.07)) for _ in range(n)]
        plants(first, h, GRASS, tilt, .65, .055, .3)


def checked(name, build):
    """A wall piece stands out at most .45 m below 2 m and .60 above."""
    def go():
        build()
        for p in parts:
            for v in p.verts:
                if -v.y > (.45 if v.z < 2 else .60):
                    sys.exit("%s: %s stands %.2f out at height %.2f" % (name, p.name, -v.y, v.z))
    return go
