"""On the thatch and along the ridge. See dress_kit.py for the axes.
    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/dress_roofs.py [piece ...] [out=<folder>]"""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dress_kit import *  # noqa: E402,F403


def fall(x):
    return -FALL * abs(x)


def roof_poles():
    """Thatch held down: two long poles across the slope, three up it, a stone hung at each crossing."""
    for z, w in ((-.62, 1.45), (.55, 1.62)):
        bar((-w, LIFT + .065, z), (w, LIFT + .07, z + jit(.12)), .055, 3, .03, 5)
    for x in (-1.05, .08, 1.0):
        bar((x + jit(.08), LIFT + .02, -.95), (x + jit(.08), LIFT + .03, 1.05), .05, 2, .02, 5)
    for x, z, r in ((-1.0, .72, .18), (.10, .74, .15), (1.02, .70, .19), (-.45, -.44, .15), (.62, -.44, .14)):
        stone(x, LIFT + .11, z, r)


def roof_mat():
    """A leak covered with what there was: two sheets of dark bark, a reed mat askew on them, sticks and stones."""
    for x0, x1, z0, z1, y in ((-.95, .10, -.55, .75, .09), (-.05, .92, -.70, .60, .12)):
        p = Part("bark", TI)
        q = [[(x0 + jit(.05), z), (x1 + jit(.05), z)] for z in (z0, (z0 + z1) / 2, z1)]
        rings = [[tuple(at(a[0], LIFT + y + jit(.01), a[1])), tuple(at(b[0], LIFT + y + jit(.01), b[1])), tuple(at(b[0], LIFT - .09, b[1])), tuple(at(a[0], LIFT - .09, a[1]))] for a, b in q]
        p.loft(rings, lambda k, _i, j: (.3 * j, band_v("bark", .05 + .2 * k)), lambda _e, _i, co: (co.x, band_v("bark", .1)))
    c, s = math.cos(.16), math.sin(.16)
    q = quilt("mat", -.62, .55, -.42, .46, .155, .13, (.50, .44, .31), 6, 3, edge=.03)
    for v in q.verts:
        v.x, v.y = v.x * c - v.y * s, v.x * s + v.y * c
    for z in (-.36, .40):
        bar((-1.12, LIFT + .17, z), (1.12, LIFT + .17, z + .08), .05, 2, .02, 4)
    for x, z in ((-.80, .50), (.05, .56), (.84, .52)):
        stone(x, LIFT + .20, z, .13)


def roof_straw():
    """A fresh repair: three lapped courses of pale new straw, brushed out at the foot, under one pole."""
    for k in range(3):
        z0, p, n = -.78 + .46 * k, Part("new_straw", CLOTH), 12
        p.col, rings = [], [[], [], [], []]
        for i in range(n + 1):
            x, r = -.86 + 1.72 * i / n + jit(.02), .025 if i % 2 else -.012
            for ring, (z, y, sh) in zip(rings, ((z0, .05, .75), (z0 + .58 + jit(.06), .115 + r, 1.0), (z0 + .58 + jit(.06), .02, .55), (z0, -.09, .5))):
                ring.append(p.v(*at(x, LIFT + y, z)))
                p.col.append((*tint(tuple(q * sh for q in NEWSTRAW), .10), 0.0))
        for a, b in zip(rings, rings[1:] + rings[:1]):
            for i in range(n):
                p.faces.append(((a[i], b[i], b[i + 1], a[i + 1]), ((0, 0),) * 4))
        for e in (0, n):
            p.faces.append((tuple(r[e] for r in rings), ((0, 0),) * 4))
    bar((-1.02, LIFT + .15, -.30), (1.0, LIFT + .15, -.22), .04, 2, .02, 5)
    bar((-.98, LIFT + .16, .26), (1.05, LIFT + .16, .20), .04, 2, .02, 5)


def roof_grass():
    """Turf that took root in old thatch: a mossy pad sunk into the slope, grass standing straight up out of it."""
    quilt("turf", -1.10, 1.10, -.75, .80, .09, .0, (.40, .37, .22), 7, 5, CLOTH, .15, None, THATCHY)  # flush and straw-coloured: a dark pad looks like a board in the air
    spots = []
    for k in range(25):  # densest low on the slope, where it stays wet
        a, r = 2.4 * k, .92 * math.sqrt((k + .5) / 25)
        z = .06 + .62 * r * math.sin(a)
        spots.append((1.0 * r * math.cos(a), LIFT + .04, z, .27 + .16 * z + rng.uniform(-.05, .12), 8 + round(3 * z)))
    tufts(spots, PITCH)


def ridge_turf():
    """Earth laid along the ridge to hold it, gone to grass and flowers; tied through with stakes."""
    quilt("turf", -1.35, 1.35, -.52, .52, .16, .05, MOSS, 9, 6, CLOTH, .09, fall, THATCHY)
    tufts([(-1.17 + .195 * k + jit(.08), LIFT + .08 + fall(z), z, rng.uniform(.26, .50), 9) for k, z in enumerate((.10, -.12, .02, .16, -.06, .12, -.16, .04, -.02, .13, -.10, .05, -.14))], 0)
    plants([(rng.uniform(-1.2, 1.2), LIFT + .06 + fall(z), z) for z in [rng.choice((-1, 1)) * rng.uniform(.25, .42) for _ in range(26)]], .28, LEAF, 0, .8, .08)
    spots = []
    for cx in (-.75, .55):
        spots += [(cx + jit(.28), LIFT + .30 + jit(.10), jit(.16)) for _ in range(11)]
    flowers(spots, VIOLET, .06)
    for x in (-.95, .05, 1.0):
        bar((x, LIFT + .10 + fall(.40), -.40), (x + jit(.05), LIFT + .10 + fall(.40), .40), .03, 1, 0, 4)


def ridge_vent():
    """A smoke vent: a little straw cap on four sticks over a sooty slot, one side slipped."""
    slab("slot", -.42, .42, LIFT - .12, LIFT + .16, -.20, .20, SOOT)
    for x in (-.46, .46):
        for z in (-.24, .24):
            bar((x, LIFT - .15, z), (x * 1.04, LIFT + .27 + (.06 if x > 0 else 0), z), .04, 1, 0, 4)
    for s in (1, -1):
        p = Part("cap", TH)
        rings = []
        for z, y in ((0, .54), (.30, .37), (.58 + (.06 if s > 0 else 0), .17)):
            rings.append([tuple(at(x + jit(.03), LIFT + y + .05 * x + (jit(.02)), s * z)) for x in (-.66, 0, .66)] + [tuple(at(x, LIFT + y - .10 + .05 * x, s * z)) for x in (.66, 0, -.66)])
        p.loft(rings, lambda k, _i, j: ((0, .66, 1.32, 1.4, 2.06, 2.7, 2.8)[j], band_v("field_a", .16 + .3 * k)), lambda _e, _i, co: (co.x, band_v("cut", .1)))
    q = [at(x, LIFT + .57 + .05 * x, 0) for x in (-.72, 0, .72)]
    straw_roll("ridge_roll", q, .085, 6)
    for x in (-.4, .4):
        bar((x, LIFT + .46 + .05 * x, -.30), (x, LIFT + .62 + .05 * x, 0), .026, 1, 0, 4)
        bar((x, LIFT + .62 + .05 * x, 0), (x, LIFT + .46 + .05 * x, .30), .026, 1, 0, 4)


PIECES = {"dress_roof_poles": roof_poles, "dress_roof_mat": roof_mat, "dress_roof_straw": roof_straw, "dress_roof_grass": roof_grass, "dress_ridge_turf": ridge_turf, "dress_ridge_vent": ridge_vent}
run(PIECES, 4100)
