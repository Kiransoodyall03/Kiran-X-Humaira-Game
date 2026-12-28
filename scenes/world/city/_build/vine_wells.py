"""Two wells under growing and hanging things (COMMON_RING_DRESSING.md, Study 3 A.3 and A.6): the Rows' gourd tent, three crossed poles
smothered in gourd and hop vines over a leaning log ring; and the yard's cracked clay rings with the dead pot tree beside them.

    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/vine_wells.py [well_gourd|well_pots|pot_tree]
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: E402,F403
from mathutils import Quaternion  # noqa: E402

SLOTS.append("well_water")  # MAT_well_water.tres, as in old_giant.py
STILL = len(SLOTS) - 1
OLIVE, DEEP, LIGHT = (.30, .36, .14), (.15, .19, .075), (.45, .48, .19)
STRAW, RUST, STEM = (.55, .48, .26), (.42, .27, .13), (.33, .23, .14)
GOURD = (.86, .80, .56)
MUD, SEDGE = (.20, .145, .09), (.36, .39, .16)
SILVER, FURROW, CUT = (.46, .445, .415), (.17, .155, .14), (.66, .58, .44)
BUFF, GREYCLAY, RAW = (.55, .44, .33), (.40, .37, .34), (.62, .54, .44)
CLAY, PALECLAY = (.46, .32, .23), (.66, .57, .45)  # the kit's, less orange: this material lets the low sun through


# --- shared

def skin(name="leaves"):
    p = Part(name, CLOTH)
    p.col, p.open = [], True
    return p


def far(p, swing=0.0):
    """Small wares moved to the cloth's material: they are still drawn past 40 m."""
    p.mat = CLOTH
    p.col = [(*c[:3], swing) for c in p.col]
    return p


def blade(p, root, tip, wide, col, swing=.3, droop=.12):
    a, b = Vector(root), Vector(tip)
    s = (b - a).cross(Vector((jit(1), jit(1), .2))).normalized() * wide / 2
    m = a.lerp(b, .55) + Vector((0, 0, droop * (b - a).length))
    ids = [p.v(*q) for q in (a - s * .5, a + s * .5, m + s, m - s, b)]
    c = tint(col, .2)
    p.col += [(*(q * k for q in c), swing * t) for k, t in ((.65, 0), (.65, 0), (1, .4), (1, .4), (1.15, 1))]
    p.faces += [((ids[0], ids[1], ids[2], ids[3]), ((0, 0),) * 4), ((ids[3], ids[2], ids[4]), ((0, 0),) * 3)]


def sedge(p, x, y, z, n, h, col=SEDGE, wide=.06, swing=.3):
    for _ in range(n):
        f, r, k = rng.uniform(0, TAU), rng.uniform(.25, .7), h * rng.uniform(.6, 1.1)
        blade(p, at(x + .05 * math.cos(f), y, z + .05 * math.sin(f)), at(x + r * k * math.cos(f), y + k * (1.1 - r * .7), z + r * k * math.sin(f)), wide, col, swing)


def leaf(p, root, down, out, size, col, swing=.12, small_=False):
    """A broad gourd leaf (four triangles, folded along its rib) or a small hop leaf (two)."""
    root, d = Vector(root), Vector(down).normalized()
    s = d.cross(Vector(out)).normalized()
    n = s.cross(d) if s.cross(d).dot(Vector(out)) > 0 else d.cross(s)
    c, w = tint(col, .14), size * (.62 if small_ else .52)
    if small_:
        q = [(0, 0, 0), (w, .45, .10), (0, 1, 0), (-w, .45, .10)]
        shade = (.6, 1.0, 1.2, .9)
    else:
        q = [(0, .10, 0), (w * .80, -.07, .05), (w, .38, .14), (0, 1.06, -.10), (-w, .38, .14), (-w * .80, -.07, .05)]
        shade = (.5, .8, 1.08, 1.25, .95, .7)
    ids = [p.v(*(root + s * x + d * y * size + n * z * size)) for x, y, z in q]
    p.col += [(*(min(1, u * k) for u in c), swing) for k in shade]
    for t in ((0, 1, 2), (0, 2, 3)) if small_ else ((0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)):
        p.faces.append((tuple(ids[i] for i in t), ((0, 0),) * 3))


def stick(name, pts, radii, sides, col, swing=0.0, furrow=0.0, end=None, slot=CLOTH):
    """A round limb with a radius for every point, in vertex colours; `furrow` = how deep its dry cracks are; `end` = the colour of its cut."""
    pts = [Vector(q) for q in pts]
    p = Part(name, slot)
    p.col, rings = [], []
    a, b = small.frame(pts[-1] - pts[0])
    for k, q in enumerate(pts):
        ring, t = [], k / (len(pts) - 1)
        for i in range(sides):
            f = TAU * i / sides + t * furrow * 1.5  # the grain winds up the wood
            low = furrow * (i % 2)
            ring.append(p.v(*(q + (a * math.cos(f) + b * math.sin(f)) * radii[k] * (1 - low + jit(.05) * (furrow > 0)))))
            p.col.append((*tint(mix(col, FURROW, .9 if low else 0), .08), swing * t))
        rings.append(ring)
    for u, v in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            p.faces.append(((u[i], u[j], v[j], v[i]), ((0, 0),) * 4))
    p.faces.append((tuple(reversed(rings[0])), ((0, 0),) * sides))
    if end:  # a cut end: its own points, so the pale face doesn't bleed down the bark
        ids = [p.v(*(pts[-1] + (p.verts[i] - pts[-1]) * .86 + (pts[-1] - pts[-2]).normalized() * .02)) for i in rings[-1]]
        p.col += [(*tint(end, .06), swing)] * sides
        for i in range(sides):
            p.faces.append(((rings[-1][i], rings[-1][(i + 1) % sides], ids[(i + 1) % sides], ids[i]), ((0, 0),) * 4))
        p.faces.append((tuple(ids), ((0, 0),) * sides))
    else:
        p.faces.append((tuple(rings[-1]), ((0, 0),) * sides))
    return p


def tipped(parts_, about, axis, angle):
    """Turns finished parts round a point."""
    about, axis = Vector(about), Vector(axis).normalized()
    q = Quaternion(axis, angle)
    for p in parts_:
        p.verts = [about + q @ (v - about) for v in p.verts]


def dipper(top, turn, size=1.0, split=0):
    """Half a bottle gourd, its neck the handle, hung mouth outwards from its neck's end; split = -1 or 1 gives one half of a cracked one."""
    rows = [(-.44, .015), (-.40, .078), (-.30, .100), (-.19, .034), (0, .024)]
    p = Part("dipper", CLOTH)
    p.col, rings = [], []
    c = tint((.62, .53, .36), .10)
    side, out = Vector((math.cos(turn), math.sin(turn), 0)), Vector((math.sin(turn), -math.cos(turn), 0))
    top = Vector(top)
    for z, r in rows:
        ring = []
        for x, y, k in ((-1, 0, 1), (-.6, -.85, .85), (.6, -.85, .85), (1, 0, 1), (.55, -.40, .30), (-.55, -.40, .30)):
            if split:
                x = x if x * split > 0 else .12 * split * math.cos(z * 40)
            ring.append(p.v(*(top + (side * x * r + out * y * r + Vector((0, 0, z))) * size)))
            p.col.append((*(q * (k if z < -.2 or k > .5 else .8) for q in c), .04))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(6):
            j = (i + 1) % 6
            p.faces.append(((a[i], a[j], b[j], b[i]), ((0, 0),) * 4))
    p.faces += [(tuple(reversed(rings[0])), ((0, 0),) * 6), (tuple(rings[-1]), ((0, 0),) * 6)]
    return p


def cord(a, b, r=.012, col=ROPE, swing=(0, .04)):
    """A straight three-sided string."""
    p = stick("cord", [a, b], [r, r], 3, col)
    p.col = [(*c[:3], swing[i // 3]) for i, c in enumerate(p.col)]
    return p


def pool(r, y, slot, col=None, n=14):
    p = Part("water", slot)
    p.open = True
    ids = [p.v(*at(r * math.cos(TAU * k / n), y, r * math.sin(TAU * k / n))) for k in range(n)]
    p.faces = [(tuple(reversed(ids)), ((0, 0),) * n)]
    if col:
        p.col = [(*tint(col, .05), 0.0) for _ in ids]


# --- the gourd tent

CROSS, SPREAD, MARK_TOP = 4.4, 1.4, 8.5
FEET = [0, TAU / 3, -TAU / 3]  # round the tent from +x towards +z: open to the front and the back
WATER_Y = .60


def leg(k, y):
    """A pole's middle at height y (Godot x, z). They pass each other at the crossing instead of meeting in one point."""
    f, r = FEET[k], SPREAD * (1 - y / CROSS)
    miss = .075
    if k == 0 and y > CROSS:
        r *= .80  # the long one straightens up
    return r * math.cos(f) - miss * math.sin(f), r * math.sin(f) + miss * math.cos(f)


def leg_at(k, y):
    x, z = leg(k, y)
    return at(x, y, z)


def lobes(f, y):
    """-1..1: where the green swells and where it falls back into shade."""
    return .6 * math.sin(3 * f + 1.9 * y + .6) + .4 * math.sin(5 * f - 2.7 * y + 2)


def crown(f, y):
    """The green's radius round the tent's axis."""
    t = min(1, max(0, (y - 1.9) / 3.0))
    return (.14 + 1.24 * (1 - t) ** .85) * (1 + .19 * lobes(f, y))


def hem(f):
    """Its lower edge: an arch over each open side."""
    open_ = max(0, abs(math.sin(f)) - .55) / .45
    return 2.24 + .42 * open_ ** .7 + .10 * math.sin(7 * f + 1)


def green(f, y, depth):
    """A leaf's colour: dark in the folds, light on the swells, one patch in four going over."""
    c = mix(DEEP, OLIVE, depth * 1.4)
    c = mix(c, LIGHT, max(0, depth - .45) * 1.5)
    if math.sin(2 * f + 1.3 * y + 4.0) > .62 or rng.random() < .10:
        c = mix(c, STRAW if rng.random() < .75 else RUST, .30 + .5 * depth)
    return c


def bottle(x, y, z, w, swing=.10, back=(0, 0)):
    """A pale bottle gourd on a stalk; `back` = the way (Godot x, z) its stalk goes to the vine it hangs from."""
    h = w * 1.62
    r = w / 2
    c = tint(GOURD, .07)
    low = tuple(q * u for q, u in zip(c, (.86, .90, .72)))
    p = far(lathe("gourd", at(x, y - h - .10, z), [(r * .35, 0, low), (r * .96, h * .18, low), (r * .95, h * .38, None), (r * .40, h * .66, None), (r * .46, h * .82, None), (r * .12, h * 1.0, (.42, .40, .20))], c, 7), swing)
    cord(at(x + back[0], y + .10, z + back[1]), at(x, y - .11, z), .014, STEM, (swing * .5, swing))
    return p


def log_ring():
    """A dug-out log split down one side, four rough boards laid over its rim."""
    first = len(parts)
    section = [(.50, -.40), (.53, .35), (.51, .76), (.43, .79), (.41, -.40)]
    m, rings = 15, []
    for k in range(m + 1):
        f = .9 + (TAU - .10) * k / m
        w = 1 + .035 * math.sin(3 * f) + .02 * math.sin(5 * f)
        rings.append([at(r * w * math.cos(f), y + (.03 * math.sin(4 * f) if y > .5 else 0), r * w * math.sin(f)) for r, y in section])
    run_ = (0, .75, 1.16, 1.24, 2.4, 3.2)
    Part("kerb_log", TI).loft(rings, lambda k, _i, j: (run_[j], band_v("round", abs((k * .2) % .8 - .4))), lambda _e, _i, co: (co.z, band_v("round", .2)))
    for a, b, wide, y in (((-.61, -.42), (.60, -.47), .19, .80), ((-.60, .47), (.62, .43), .21, .80), ((-.47, -.60), (-.43, .61), .20, .855), ((.44, -.62), (.48, .57), .18, .855)):
        n = len(parts)
        long = math.dist(a, b)
        board("rim_board", -long / 2, long / 2, -wide / 2, wide / 2, 0, .055, "x")
        turn = math.atan2(-(b[1] - a[1]), b[0] - a[0])
        mid_ = at((a[0] + b[0]) / 2, y, (a[1] + b[1]) / 2)
        for p in parts[n:]:
            p.verts = [mid_ + Vector((v.x * math.cos(turn) - v.y * math.sin(turn), v.x * math.sin(turn) + v.y * math.cos(turn), v.z + .012 * math.sin(v.x * 9))) for v in p.verts]
    tipped(parts[first:], at(0, 0, 0), (.45, 1, 0), math.radians(4.5))


def tent_poles():
    for k in range(3):
        ys = (-.25, 1.1, 2.5, 3.6, 4.4, 5.5, 7.0, MARK_TOP) if k == 0 else (-.25, 1.1, 2.5, 3.7, 4.4, 5.05 + .2 * k)
        pts = [leg_at(k, y) + (at(jit(.03), 0, jit(.03)) if 0 < y < 4 or 5 < y < 8 else Vector()) for y in ys]
        pole("post", pts, .085 if k == 0 else .075, 7, .38 if k == 0 else .25)
    c = at(0, CROSS, 0)
    for j in range(2):  # the lashing where they cross
        pts = [c + Vector((.17 * math.cos(TAU * i / 8), .17 * math.sin(TAU * i / 8), -.10 + .10 * j + .05 * math.sin(TAU * i / 8 + j * 2))) for i in range(9)]
        rope("lashings", pts, [(q.x, q.y, 0) for q in pts], .10, .04)


def vines():
    inner = skin("vine_shade")  # the dark inside, so the sky never shows through the leaves
    m, rows = 18, 6
    for a in range(rows + 1):
        for i in range(m):
            f = TAU * i / m
            low = hem(f) + .10 + .08 * (i % 2)
            y = low + (4.72 - low) * a / rows
            r = crown(f, y) * .84
            inner.v(*at(r * math.cos(f), y, r * math.sin(f)))
            inner.col.append((*tint(DEEP, .2), .03))
    for a in range(rows):
        for i in range(m):
            j = (i + 1) % m
            inner.faces.append(((a * m + i, a * m + j, a * m + m + j, a * m + m + i), ((0, 0),) * 4))

    g = skin("vine")
    n = 450
    for k in range(n):  # the crown, leaves laid like shingles from the top down
        t = ((k + .5) / n) ** .62
        f = k * 2.39996
        low = hem(f)
        y = 4.75 - (4.75 - low) * t + jit(.05)
        lay = rng.random()
        r = crown(f, y) * (.88 + .17 * lay)
        depth = .25 + .45 * lay + .30 * lobes(f, y)
        out = at(math.cos(f), .45, math.sin(f)).normalized()
        g_ = f + jit(.75)
        down = at(.42 * math.cos(g_), -1, .42 * math.sin(g_)) + out * rng.uniform(-.05, .30)
        tiny = k % 5 < 2
        size = rng.uniform(.17, .25) if tiny else rng.uniform(.27, .44)
        leaf(g, at(r * math.cos(f), y + size * .4, r * math.sin(f)), down, out, size, green(f, y, depth + (.18 if tiny else 0)), .08 + .06 * lay, tiny)
    for leg_, count in ((0, 96), (1, 78), (2, 78)):  # down the poles to the ground
        for k in range(count):
            y = 2.35 * (1 - ((k + .5) / count) ** 1.15)
            x, z = leg(leg_, y)
            away = FEET[leg_] + jit(1.9)
            wide = .11 + .26 * min(1, y / 2.0) + .10 * math.sin(y * 4 + leg_) ** 2
            r = wide * rng.uniform(.65, 1.1)
            out = at(math.cos(away), .3, math.sin(away))
            tiny = k % 3 == 0
            size = rng.uniform(.15, .21) if tiny else rng.uniform(.22, .33)
            down = at(.3 * math.cos(away), -1, .3 * math.sin(away))
            leaf(g, at(x + r * math.cos(away), max(size * .8, y + size * .4), z + r * math.sin(away)), down, out, size, green(away, y, .2 + .6 * r / .47 + jit(.15)), .05, tiny)
    for f, drop in ((.72, .75), (2.55, .62), (-.70, .85), (-2.45, .70), (3.14, .5)):  # tongues of hop hanging beside the openings
        r = crown(f, 2.2) * .98
        for k in range(12):
            t = (k + .5) / 12
            q = at(r * math.cos(f) + jit(.09), 2.75 - drop * .55 * t, r * math.sin(f) + jit(.09))
            leaf(g, q, at(jit(.5), -1, jit(.5)), at(math.cos(f), .2, math.sin(f)), rng.uniform(.16, .24), mix(LIGHT, STRAW, .25 + .5 * rng.random()), .08 + .25 * t, True)
    for k in range(50):  # the long pole, wound round
        y = 4.5 + 2.5 * (k / 49) ** 1.15
        x, z = leg(0, y)
        f, r = k * 1.9, .20 - .10 * k / 49
        size = rng.uniform(.18, .30) * (1.1 - .4 * k / 49)
        leaf(g, at(x + r * math.cos(f), y + size * .5, z + r * math.sin(f)), at(.5 * math.cos(f), -1, .5 * math.sin(f)), at(math.cos(f), .3, math.sin(f)), size, green(f, y, .45 + jit(.3)), .10, k % 3 == 0)
    for k in range(3):  # bare stems, thick as a thumb, climbing each pole
        pts = []
        for i in range(6):
            y = -.02 + 2.5 * i / 5
            x, z = leg(k, max(0, y))
            pts.append(at(x + .13 * math.cos(i * 1.7 + k), y, z + .13 * math.sin(i * 1.7 + k)))
        stick("vine_stem", pts, [.035, .032, .030, .026, .022, .018], 4, STEM)


def well_gourd():
    log_ring()
    tent_poles()
    vines()
    pool(.47, WATER_Y, STILL)
    g = skin("floating")
    for k in range(9):
        f, r = k * 2.4, .09 + .032 * k
        leaf(g, at(r * math.cos(f), WATER_Y + .012, r * math.sin(f)), at(math.cos(f * 3), 0, math.sin(f * 3)), (0, 0, 1), rng.uniform(.10, .16), (STRAW, LIGHT, RUST)[k % 3], 0, True)
    # the harvest: (angle, stalk's height, width). Over the two open sides they hang clear of her head
    for f, y, w in ((1.57, 2.80, .31), (1.12, 2.66, .27), (2.02, 2.72, .29), (1.36, 3.45, .27), (1.95, 3.62, .25), (.62, 2.95, .30),
                    (-1.50, 2.76, .32), (-1.05, 2.70, .27), (-1.98, 2.68, .28), (-1.75, 3.50, .27), (-1.18, 3.60, .25), (-.55, 3.0, .30),
                    (.05, 2.62, .33), (2.62, 2.85, .29), (3.14, 3.05, .32), (-2.62, 2.80, .30)):
        r = crown(f, y - .3) * 1.07 + w * .30
        bottle(r * math.cos(f), y, r * math.sin(f), w, back=(-.24 * math.cos(f), -.24 * math.sin(f)))
    # ten dippers in a row between the two western poles, one for each family; the sixth string is cut
    a, b = leg_at(1, 1.95), leg_at(2, 1.95)
    pts = line(a, b, .05, .018, 0, 6)
    for k in range(10):
        t = (k + .8) / 10.6
        q = a.lerp(b, t) - Vector((0, 0, .05 * 4 * t * (1 - t)))
        low = q - Vector((0, 0, (.10, .30, .17)[k % 3] + jit(.02)))
        if k == 5:
            cord(q, q - Vector((0, 0, .20)), .014, (.60, .52, .36))
            continue
        cord(q, low + Vector((0, 0, -.02)), .012, (.60, .52, .36))
        dipper(low, math.pi / 2 + jit(.5), rng.uniform(.88, 1.02))
    for s in (1, -1):  # its dipper, in two pieces in the mud
        n = len(parts)
        dipper((0, 0, 0), 0, 1.45, s)
        tipped(parts[n:], (0, 0, 0), (1, 0, 0), math.radians(-88))
        c, turn = at(.42 + .13 * s, .13, .98 - .05 * s), 1.1 + .35 * s
        for p in parts[n:]:
            low = min(v.z for v in p.verts) + c.z
            p.verts = [c - Vector((0, 0, low)) + Vector((v.x * math.cos(turn) - v.y * math.sin(turn), v.x * math.sin(turn) + v.y * math.cos(turn), v.z)) for v in p.verts]
            p.col = [(*q[:3], 0.0) for q in p.col]
    for x, z, s in ((.66, .52, .12), (-.10, .70, .10), (.70, -.45, .13), (.12, -.74, .11), (-.72, .05, .12)):
        lump("clod", at(x, .01, z), (s, s * .8, s * .5), MUD)
    g = skin("sedge")
    for x, z, n, h in ((-.72, -.42, 8, .55), (-.75, .38, 7, .48), (.78, .10, 6, .42)):
        sedge(g, x, -.03, z, n, h, SEDGE, .065, .2)
    # the steering mark's tip: a bound tuft of straw, three gourds and a length of undyed cloth
    x, z = leg(0, 8.15)
    g = skin("tuft")
    for k in range(18):
        f = k * 2.4
        blade(g, at(x + .04 * math.cos(f), 8.02, z + .04 * math.sin(f)), at(x + .34 * math.cos(f), 8.02 + rng.uniform(.10, .48), z + .34 * math.sin(f)), .10, STRAW, .25, .2)
    for f, y, w in ((.5, 7.95, .25), (2.6, 7.72, .28), (4.6, 7.86, .24)):
        bottle(x + .22 * math.cos(f), y, z + .22 * math.sin(f), w, .15, (-.20 * math.cos(f), -.20 * math.sin(f)))
    pole("arm", [at(x + .16, 8.0, z + .08), at(x - .66, 7.90, z + .17)], .035, 5)
    sheet([at(x - .05 - .16 * k, 7.98 - .02 * k, z + .10 + .018 * k) for k in range(4)], (0, 0, -2.5), [tint(PLAIN)], 1.5, 9, 0, .08)
    for p in parts:  # she must be able to step up to the water, front and back
        if p.name in ("vine", "vine_shade", "gourd"):
            for v in p.verts:
                near = min(math.dist((v.x, -v.y), leg(k, max(0, v.z))) for k in range(3))
                if v.z < 1.9 and near > .6:
                    sys.exit("well_gourd: %s hangs at %.2f, %.2f from a pole (x %.2f z %.2f)" % (p.name, v.z, near, v.x, -v.y))


# --- the pot tree and its well

def clay_ring(y0, h, r, col, chip):
    """One fired ring of the lining; `chip` = (angle, half width, depth) of a piece broken out of its rim."""
    n = 15
    p = far(lathe("ring", at(0, y0, 0), [(r * .96, 0, None), (r, h * .10, None), (r * .97, h * .22, None), (r * .97, h * .80, None), (r * 1.03, h * .90, tuple(q * 1.1 for q in col)), (r * 1.0, h, tuple(q * 1.12 for q in col)),
                                         (r * .86, h * .98, None), (r * .85, 0, tuple(q * .45 for q in col))], tint(col, .05), n))
    for i, v in enumerate(p.verts):
        d = abs((math.atan2(-v.y, v.x) - chip[0] + math.pi) % TAU - math.pi)
        if d < chip[1] and v.z > y0 + h * .7:
            v.z -= chip[2] * (1 - d / chip[1]) * (1.2 if i % 2 else .8)
        shade = 1 - .28 * max(0, math.sin(5 * math.atan2(v.y, v.x) + y0 * 9)) * (v.z < y0 + h * .8)
        p.col[i] = (*(q * shade for q in p.col[i][:3]), 0.0)
    return p


def crack(f, r, y0, y1, wide=.030):
    """A black zigzag down a ring's face."""
    p = Part("crack", GOODS)
    p.col, n, rings = [], 5, []
    for k in range(n + 1):
        t = (0, .13, .38, .50, .82, 1)[k]
        g, w = f + (.02, .09, -.03, .05, -.06, .0)[k] + .16 * t, wide * (1.25 - .9 * t)
        rings.append([p.v(*at(q * math.cos(g + s * w), y1 + (y0 - y1) * t, q * math.sin(g + s * w))) for q, s in ((r - .03, -1), (r + .012, -1), (r + .012, 1), (r - .03, 1))])
        p.col += [(*SOOT, 0.0)] * 4
    for a, b in zip(rings, rings[1:]):
        for i in range(4):
            j = (i + 1) % 4
            p.faces.append(((a[i], a[j], b[j], b[i]), ((0, 0),) * 4))
    p.faces += [(tuple(rings[0]), ((0, 0),) * 4), (tuple(rings[-1]), ((0, 0),) * 4)]


def sherd(x, z, size, col, y=.03):
    """A curved piece of a broken pot."""
    p = Part("sherd", GOODS)
    f, lean, c = rng.uniform(0, TAU), rng.uniform(.1, .7), tint(col, .12)
    p.col = []
    for h in (0, .035):
        for a, b in ((-.5, -.3), (.1, -.5), (.55, -.1), (.25, .5), (-.4, .35)):
            a, b = a * size, b * size
            p.v(*(at(x, y + h + lean * (b + .3 * size) + size * .35 * (1 - (a / size) ** 2 * 4) * .3, z) + Vector((a * math.cos(f) - b * math.sin(f), a * math.sin(f) + b * math.cos(f), 0))))
            p.col.append((*(q * (1 if h else .7) for q in c), 0.0))
    p.faces = [((0, 1, 2, 3, 4), ((0, 0),) * 5), ((9, 8, 7, 6, 5), ((0, 0),) * 5)] + [((i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i), ((0, 0),) * 4) for i in range(5)]


def hoop(y, r, wide=.07, thick=.03, tilt=.02):
    pts = [at(r * math.cos(TAU * i / 11), y + tilt * math.sin(TAU * i / 11), r * math.sin(TAU * i / 11)) for i in range(12)]
    rope("lashings", pts, [(q.x, q.y, 0) for q in pts], wide, thick)


def well_pots():
    clay_ring(-.20, .62, .535, BUFF, (0, .01, 0))
    n = len(parts)
    clay_ring(.40, .42, .515, mix(BUFF, GREYCLAY, .45), (.78, .50, .24))
    crack(2.4, .512, .40, .84)
    tipped(parts[n:], at(0, .40, 0), (1, .6, 0), math.radians(2.5))
    crack(1.45, .53, -.02, .42, .036)
    crack(-1.2, .53, .0, .42)
    hoop(.18, .545)
    hoop(.57, .53, tilt=-.02)
    hoop(.65, .53, tilt=.015)
    pole("wedge", [at(.36, .40, .43), at(.40, .80, .47)], .032, 5)
    pool(.45, .46, CLOTH, (.84, .81, .70))
    # raw clay, dug and heaped, a paddle left standing in it
    for x, y, z, sx, sy, sz, c in ((-.35, .10, -1.18, .52, .28, .40, RAW), (.12, .06, -1.30, .36, .20, .30, tuple(q * .9 for q in RAW)), (-.52, .34, -1.10, .26, .18, .22, tuple(q * 1.06 for q in RAW))):
        far(lump_far(at(x, y, z), (sx, sz, sy), c))
    pole("paddle", [at(-.18, .15, -1.15), at(-.02, 1.15, -1.28)], .032, 6)
    slab("paddle_blade", -.27, -.11, .20, .50, -1.16, -1.12, (.42, .33, .22))
    # the officials' share: two perfect jars on clean undyed cord, on their own board, apart from the mess
    board("jar_board", -1.62, -.88, -.98, -.58, .0, .06, "x", band=small.DOOR_BAND)
    for x, w in ((-1.42, .32), (-1.07, .32)):
        h, r = .44, w / 2
        far(lathe("jar", at(x, .06, .78), [(r * .5, 0, None), (r, h * .42, None), (r * .92, h * .62, None), (r * .50, h * .82, None), (r * .50, h * .90, None), (r * .74, h, None), (r * .5, h * .97, SOOT)], (.68, .55, .41), 10))
        q = [at(x + r * .60 * math.cos(TAU * i / 9), .42, .78 + r * .60 * math.sin(TAU * i / 9)) for i in range(9)]
        stick("cord", q + [q[0] + Vector((0, 0, .02))], [.019] * 10, 3, (.86, .81, .68))
        for s in (1, -1):
            cord(at(x + s * r * .62, .42, .78), at(x, .68, .78), .016, (.86, .81, .68), (0, 0))
    n = len(parts)
    dipper((0, 0, 0), 0, .95)
    tipped(parts[n:], (0, 0, 0), (0, 1, 0), math.radians(80))
    for p in parts[n:]:
        p.verts = [v + at(-.13, .86, .47) for v in p.verts]
        p.col = [(*q[:3], 0.0) for q in p.col]
    for x, z, s, c in ((.62, .62, .26, BUFF), (.80, .30, .18, DARKCLAY), (.35, .85, .20, CLAY), (.10, .72, .14, GREYCLAY), (.92, .72, .15, CLAY), (-.70, -.45, .20, DARKCLAY), (.70, -.62, .22, BUFF),
                       (.55, 1.05, .13, PALECLAY), (-.72, .10, .15, CLAY))[:7]:
        sherd(x, z, s, c)
    n = len(parts)  # half a jar, on its side
    jar((0, 0, 0), .34, .42, DARKCLAY)
    tipped(parts[n:], (0, 0, 0), (1, .3, 0), math.radians(97))
    for p in parts[n:]:
        p.verts = [v + at(.62, .15, -.95) for v in p.verts]


def lump_far(c, size, col):
    n = len(parts)
    lump("clay", c, size, col)
    return parts[n]


# where each limb leaves the trunk and how it goes (Godot x, y, z); its radius at both ends
LIMBS = {
    "left": ([(-.10, 3.05, .02), (-.75, 3.55, .10), (-1.35, 3.50, .22), (-1.95, 4.05, .15), (-2.45, 4.00, .28)], .190, .100),
    "right": ([(.10, 3.45, 0), (.70, 4.05, -.10), (1.30, 4.00, -.05), (1.75, 4.55, -.22), (2.25, 4.60, -.12)], .185, .095),
    "front": ([(.02, 3.75, .08), (.22, 4.15, .72), (-.05, 4.25, 1.30), (.18, 4.75, 1.80)], .160, .085),
    "back": ([(-.02, 3.30, -.08), (-.30, 3.80, -.75), (.02, 3.85, -1.35), (-.25, 4.35, -1.85)], .165, .085),
    "low": ([(.12, 2.55, .05), (.62, 2.95, .45), (1.10, 2.92, .72), (1.50, 3.30, 1.00)], .140, .080),
    "leader": ([(-.02, 4.30, 0), (-.32, 5.20, .05), (-.12, 6.10, .10), (-.42, 7.10, .02), (-.22, 7.90, .05), (-.36, 8.50, .02)], .210, .100),
    "high_right": ([(-.18, 5.85, .08), (.45, 6.25, .05), (.80, 6.20, .02), (1.20, 6.75, -.05)], .120, .070),
    "high_left": ([(-.38, 6.90, .03), (-.90, 7.25, -.05), (-1.25, 7.20, -.02)], .105, .065),
}
# limb, how far along it, rope, width, height, clay, extra
POTS = [
    ("left", .28, .50, .44, .50, CLAY, ""), ("left", .52, .75, .34, .42, PALECLAY, ""), ("left", .76, .55, .56, .58, DARKCLAY, "grass"), ("left", .97, 1.05, .36, .46, BUFF, ""),
    ("right", .30, .85, .50, .54, PALECLAY, "grass"), ("right", .53, .30, .36, .40, DARKCLAY, ""), ("right", .78, .70, .36, .40, CLAY, "broken"), ("right", .97, .50, .40, .38, GREYCLAY, ""),
    ("front", .38, .60, .38, .46, GREYCLAY, ""), ("front", .70, 1.00, .48, .52, BUFF, ""), ("front", .96, .55, .34, .36, CLAY, "grass"),
    ("back", .40, .50, .46, .48, DARKCLAY, ""), ("back", .72, .85, .38, .50, PALECLAY, ""), ("back", .97, .55, .44, .42, CLAY, "grass"),
    ("low", .62, .45, .40, .44, PALECLAY, ""),
    ("high_right", .92, .50, .42, .46, CLAY, ""), ("high_left", .94, .45, .36, .42, DARKCLAY, ""),
]


def along(pts, t):
    pts = [Vector(at(*q)) for q in pts]
    lens = [(b - a).length for a, b in zip(pts, pts[1:])]
    d = t * sum(lens)
    for a, b, one in zip(pts, pts[1:], lens):
        if d <= one:
            return a.lerp(b, d / one)
        d -= one
    return pts[-1]


def hung_pot(point, thick, drop, w, h, col, extra):
    """A pot on a rope round its neck. Returns its (middle, half size) for the crowding check."""
    r, sw = w / 2, .05
    mouth = Vector(point) - Vector((0, 0, drop))
    c = tint(col, .10)
    dark_, sides = tuple(q * .55 for q in c), 9 if extra == "broken" else 8
    base = mouth - Vector((0, 0, h))
    rows = [(r * .42, 0, None), (r * .88, h * .22, None), (r, h * .50, None), (r * .50, h * .84, dark_), (r * .78, h, None), (r * .48, h * .92, SOOT)]
    if extra == "broken":  # its neck still hangs in the rope, one side and the bottom are gone
        rows = [(r * .97, h * .42, None), (r, h * .50, None), (r * .88, h * .66, None), (r * .50, h * .82, dark_), (r * .52, h * .90, None), (r * .76, h, None), (r * .50, h * .93, SOOT), (r * .80, h * .66, SOOT), (r * .88, h * .48, SOOT)]
    first = len(parts)
    p = far(lathe("jar", base, rows, c, sides), sw)
    if extra == "broken":
        for i, v in enumerate(p.verts):
            if i // sides in (0, 1, 8):
                v.z += h * (.12, -.16, .02, .22, .20, -.05, -.22, .05, .10)[i % sides]
    ring = far(ring_low(base + Vector((0, 0, h * .85)), r * .54, .022), sw)
    if extra == "grass":
        g = skin("grass")
        for _ in range(9):
            f, k = rng.uniform(0, TAU), rng.uniform(.6, 1.1)
            a = mouth + Vector((math.cos(f) * r * .3, math.sin(f) * r * .3, -.05))
            blade(g, a, a + Vector((math.cos(f) * .30 * k, math.sin(f) * .30 * k, .34 * k * (1 if rng.random() < .7 else -.3))), .07, SEDGE if rng.random() < .6 else STRAW, .08, .3)
        g.col = [(*q[:3], max(sw, q[3])) for q in g.col]
    tipped(parts[first:], mouth, (jit(1), jit(1), 0), math.radians(rng.uniform(2, 9)))
    knot_ = Vector(point) - Vector((0, 0, min(drop * .55, drop - .16)))
    for s in (1, -1):
        cord(knot_, ring.verts[0 if s > 0 else 7], .016, ROPE, (sw * .5, sw))
    cord(point, knot_, .020, ROPE, (0, sw * .5))
    ringed = far(ring_low(point, thick + .012, .022, "x"))
    return mouth - Vector((0, 0, h / 2)), max(r, h / 2), ringed


def ring_low(c, r, tube, axis="z"):
    """kit.ring_of_rope with a third of the triangles."""
    p = Part("coil", GOODS)
    p.col = []
    for k in range(5):
        f = TAU * k / 5
        for j in range(3):
            g = TAU * j / 3
            q = Vector((math.cos(f) * (r + tube * math.cos(g)), math.sin(f) * (r + tube * math.cos(g)), tube * math.sin(g)))
            p.v(*(Vector(c) + (q if axis == "z" else Vector((q.z, q.x, q.y)))))
            p.col.append((*tint(ROPE, .1), 0.0))
    for k in range(5):
        for j in range(3):
            p.faces.append(((k * 3 + j, (k * 3 + 3) % 15 + j, (k * 3 + 3) % 15 + (j + 1) % 3, k * 3 + (j + 1) % 3), ((0, 0),) * 4))
    return p


def pot_tree():
    # the trunk: roots gripping the ground, dry cracks winding up it, its top lopped at five metres
    p = Part("trunk", CLOTH)
    p.col, sides, rings = [], 18, []
    way = [(-.25, .50, 0, 0), (.05, .43, 0, 0), (.45, .37, .02, 0), (1.1, .32, .10, .04), (1.8, .325, .08, .08), (2.6, .34, -.07, .05), (3.4, .36, -.10, .0), (4.1, .30, .04, -.03), (4.98, .22, .16, -.05)]
    for y, r, x, z in way:
        ring = []
        for i in range(sides):
            f = TAU * i / sides + .16 * y
            foot = max(0, .7 - y) / .7
            deep = (0, .10, .03)[i % 3]
            q = r * (1 - deep + jit(.02) + .16 * foot * math.cos(5 * (f - .16 * y) + .5))
            ring.append(p.v(*at(x + q * math.cos(f), y + (jit(.05) if y > 4.9 else 0), z + q * math.sin(f))))
            p.col.append((*tint(mix(mix(SILVER, FURROW, (0, .85, .25)[i % 3]), (.27, .27, .16), .5 * foot), .07), 0.0))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            p.faces.append(((a[i], a[j], b[j], b[i]), ((0, 0),) * 4))
    ids = [p.v(*(at(.16, 4.99, -.05) + (p.verts[i] - at(.16, 4.98, -.05)) * .88 + Vector((0, 0, .02)))) for i in rings[-1]]
    p.col += [(*tint(CUT, .05), 0.0)] * sides
    p.faces += [((rings[-1][i], rings[-1][(i + 1) % sides], ids[(i + 1) % sides], ids[i]), ((0, 0),) * 4) for i in range(sides)]
    p.faces += [(tuple(reversed(rings[0])), ((0, 0),) * sides), (tuple(ids), ((0, 0),) * sides)]
    for name, (pts, r0, r1) in LIMBS.items():
        n = len(pts)
        stick("limb", [at(*q) for q in pts], [r0 + (r1 - r0) * k / (n - 1) for k in range(n)], 7, SILVER, 0, .16, CUT)
        for k in range(1, n - 1):  # at every elbow the stump of the branch that was cut there
            a, b = at(*pts[k]), at(*pts[k + 1])
            d = (at(*pts[k]) - at(*pts[k - 1])).normalized()
            r = (r0 + (r1 - r0) * k / (n - 1)) * .78
            stick("stump", [a - d * .05, a + d * (.20 + .10 * (k % 2)) + Vector((0, 0, .03))], [r, r * .85], 5, SILVER, 0, .12, CUT)
    stick("stump", [at(-.15, 1.55, .10), at(-.42, 1.78, .30)], [.10, .085], 7, SILVER, 0, .12, CUT)
    spots = []
    for limb, t, drop, w, h, col, extra in POTS:
        w, h = w * 1.15, h * 1.12
        pts, r0, r1 = LIMBS[limb]
        c, half, _r = hung_pot(along(pts, t), r0 + (r1 - r0) * t, drop, w, h, col, extra)
        if c.z - h / 2 < 1.9:
            sys.exit("pot_tree: a pot on %s hangs down to %.2f" % (limb, c.z - h / 2))
        for q, k, other in spots:
            if (q - c).length < k + half:
                print("check: pots on %s %.2f and %s stand %.2f apart, need %.2f" % (limb, t, other, (q - c).length, k + half))
        for other, (line_, a, b) in LIMBS.items():
            for k in range(33):
                d = along(line_, k / 32) - c
                if math.hypot(d.x, d.y) < w / 2 + b and abs(d.z) < h / 2 + .06:
                    print("check: the pot on %s %.2f touches %s" % (limb, t, other))
                    break
        spots.append((c, half, "%s %.2f" % (limb, t)))
    # a vine has found it
    way = [at((.40 - .035 * y) * math.cos(.9 + 1.25 * y), y, (.40 - .035 * y) * math.sin(.9 + 1.25 * y)) for y in (-.05, .35, .8, 1.25, 1.7, 2.15, 2.6, 2.95)]
    stick("vine_stem", way, [.040, .036, .032, .028, .025, .022, .018, .012], 4, STEM)
    g = skin("vine")
    for k in range(52):
        t = (k + .5) / 52 * 6.99
        q, f = way[int(t)].lerp(way[int(t) + 1], t % 1), 0
        out = Vector((q.x, q.y, 0)).normalized()
        size = rng.uniform(.17, .30) * (1.15 - .06 * t)
        root = q + out * .06 + Vector((jit(.13), jit(.13), 0))
        root.z = max(root.z, size * .9)
        leaf(g, root, Vector((jit(.5), jit(.5), -1)) + out * .35, out, size, mix(OLIVE, (LIGHT, STRAW, RUST)[k % 3], rng.random() * .8), .04, k % 3 == 0)
    g = skin("sedge")
    for x, z, n, h in ((.42, -.30, 8, .55), (-.30, .46, 7, .50), (.45, .28, 6, .42)):
        sedge(g, x, -.03, z, n, h, SEDGE, .065, .2)


PIECES = {"well_gourd": well_gourd, "well_pots": well_pots, "pot_tree": pot_tree}

if __name__ == "__main__":
    run(PIECES, 3700)
