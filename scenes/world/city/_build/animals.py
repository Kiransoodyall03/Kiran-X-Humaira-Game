"""The yard animals: hen, rooster and two sleeping dogs (COMMON_RING_DRESSING.md, Study 4 D). shaders/town_hen.gdshader moves them.
Godot axes, facing +z, origin on the ground. UV.x = the part, UV.y = how much it follows that part's joint:
    birds: 0 body, 1 neck and head, 2 left leg, 3 right leg, 4 tail; + 8 for the rooster, which is built at the hen's size and grown.
    dogs: 0 ribs (1 = rises fully), 1 the ear that twitches (1 = its tip).
The birds' joints (HIP, NECK, HEAD, ROOSTER) stand in the shader too: change both.
    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/animals.py [piece ...] [out=<folder>]"""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: E402,F403

SLOTS += ["town_hen", "town_dog"]  # MAT_town_hen.tres, MAT_town_dog.tres
BIRD, DOG = len(SLOTS) - 2, len(SLOTS) - 1
HIP, ROOSTER = .16, 1.36

RUSSET, UMBER, BUFFY, BLACK = (.38, .24, .14), (.23, .155, .10), (.62, .46, .28), (.08, .08, .08)
GOLD, COMB, SHANK, HORN = (.68, .47, .20), (.40, .20, .15), (.50, .41, .29), (.36, .29, .19)
SAND, SADDLE, CREAM, NOSE = (.60, .455, .29), (.44, .315, .195), (.80, .72, .57), (.07, .06, .055)
STRAW, OLDSTRAW = (.64, .52, .36), (.45, .35, .23)


def skin(name, rows, colour, slot, rig=(0, 0), sides=8, side=None, up=(0, 1, 0), rough=.05, fine=1):
    """A closed body along rows of (x, y, z, half width, half height); a row of three is a point. `side` or `up` steadies its rings.
    colour and rig may be functions of (row, angle 0..tau from the side, 90 degrees = its back). `fine` = 2 rounds it with a ring between each two."""
    p, rings, uv = Part(name, slot), [], []
    p.col = []

    def value(what, i, f):
        if not callable(what):
            return what
        a, b = what(int(i), f), what(min(int(i) + 1, len(rows) - 1), f)
        return mix(a, b, i % 1) if i % 1 else a
    steps = [i / fine for i in range((len(rows) - 1) * fine + 1)]
    full = [tuple(r) + (0, 0) * (len(r) == 3) for r in rows]

    def between(i):
        if not i % 1:
            return rows[int(i)]
        a, b, c, d = (full[min(max(int(i) + k, 0), len(rows) - 1)] for k in (-1, 0, 1, 2))
        return tuple(max(.004, q) if k > 2 else q for k, q in enumerate((9 * (y + z) - x - w) / 16 for x, y, z, w in zip(a, b, c, d)))
    fine_rows = [between(i) for i in steps]
    pts = [Vector(r[:3]) for r in fine_rows]
    for i, r in enumerate(fine_rows):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if side:
            u = Vector(side)
            u = (u - t * u.dot(t)).normalized()
            v = t.cross(u)
        else:
            v = Vector(up)
            v = (v - t * v.dot(t)).normalized()
            u = v.cross(t)
        ring = []
        for k in range(sides if len(r) > 3 else 1):
            f = TAU * k / sides
            q = pts[i] + (u * math.cos(f) * r[3] + v * math.sin(f) * r[4] if len(r) > 3 else Vector())
            ring.append(p.v(*at(*q)))
            p.col.append((*tint(value(colour, steps[i], f), rough), 1.0))
            uv.append(value(rig, steps[i], f))
        rings.append(ring)

    def face(*ids):  # the exporter turns V over
        p.faces.append((ids, tuple((uv[i][0] * small.SHEET, (1 - uv[i][1]) * small.SHEET) for i in ids)))
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            if len(a) == 1:
                face(a[0], b[j], b[k])
            elif len(b) == 1:
                face(a[k], a[j], b[0])
            else:
                face(a[k], a[j], b[j], b[k])
    for ring in (rings[0], rings[-1]):
        if len(ring) > 1:
            face(*ring)
    return p


# --- birds: everything at the hen's size

def bird(cock):
    kind = 8 if cock else 0
    X = (1, 0, 0)

    def part(name, rows, colour, rig=(0, 0), sides=8, **kw):
        put = (lambda i, f: (kind + rig(i, f)[0], rig(i, f)[1])) if callable(rig) else (kind + rig[0], rig[1])
        return skin(name, rows, colour, BIRD, put, sides, **kw)

    body = [(0, .285, -.160), (0, .272, -.132, .030, .034), (0, .230, -.088, .064, .072), (0, .194, -.030, .083, .092), (0, .190, .030, .083, .095),
            (0, .218, .074, .062, .074), (0, .262, .098, .043, .048), (0, .305, .110, .031, .034), (0, .338, .124, .027, .029), (0, .349, .147, .021, .023),
            (0, .343, .164, .009, .011), (0, .334, .188)]
    if cock:  # upright, deep chest, a cape of neck feathers
        body[5], body[6], body[7] = (0, .226, .076, .066, .078), (0, .272, .096, .053, .058), (0, .314, .108, .036, .040)
    follow = (0, 0, 0, 0, 0, 0, .30, .68, 1, 1, 1, 1)

    def plumage(i, f):
        high = math.sin(f)
        if i >= 10:
            return HORN
        if cock:
            if i >= 8:
                return mix(COMB, GOLD, .25) if i == 9 else GOLD
            if i in (6, 7):
                return mix(GOLD, RUSSET, .35 if round(f * 5 / math.pi) % 2 else 0)
            return BLACK if high < -.2 or i == 5 and high < .4 else (mix(RUSSET, GOLD, .45) if i < 3 else RUSSET)
        if i in (6, 7, 8, 9):
            return mix(BUFFY, UMBER, .45 if round(f * 5 / math.pi) % 2 and i < 8 else .05)
        return mix(BUFFY, RUSSET, .35) if high < -.2 or i == 5 and high < .4 else mix(RUSSET, UMBER, .55 if round(f * 5 / math.pi) % 2 else .15)
    part("fowl", body, plumage, lambda i, f: (1, follow[i]) if follow[i] else (0, 0), 10, side=X)

    for s in (1, -1):
        part("wing", [(s * .064, .222, .064), (s * .073, .206, .026, .020, .048), (s * .066, .208, -.055, .020, .046), (s * .030, .236, -.148)],
             (lambda i, f: (BLACK, RUSSET, UMBER, BLACK)[i]) if cock else lambda i, f: (RUSSET, mix(RUSSET, BUFFY, .25), UMBER, BLACK)[i], sides=6, side=X)
        leg, x = (2 if s > 0 else 3), s * .040
        down = lambda y: min(1.0, max(0.0, (HIP - y) / (HIP - .035)))  # noqa: E731
        hips = [(x, .165, -.004, .038, .046), (x, .092, -.012, .019, .021), (x, .030, 0, .0105, .0105), (x, .010, .002, .012, .012)]
        part("leg", hips, lambda i, f: ((BLACK if cock else RUSSET), (UMBER if cock else BUFFY), SHANK, SHANK)[i], lambda i, f, hips=hips: (leg, down(hips[i][1])), 5, side=X)
        for turn, long in ((-32, .052), (0, .062), (32, .052), (180, .034)):
            f = math.radians(turn)
            dx, dz = math.sin(f), math.cos(f)
            part("toe", [(x - dx * .004, .010, -dz * .004, .013, .010), (x + dx * long, .004, dz * long)], SHANK, (leg, 1), 3)
        r = Vector((s * .0245, .347, .140))
        part("eye", [(r.x - s * .006, r.y, r.z, .0075, .0075), (r.x + s * .003, r.y, r.z)], SOOT, (1, 1), 4)
        if cock:
            part("wattle", [(s * .010, .336, .153, .005, .012), (s * .013, .298, .150)], COMB, (1, 1), 3, side=X)
    if cock:  # the comb: a saw of three teeth
        for z, y, tip in ((.112, .358, .386), (.134, .366, .404), (.155, .362, .392)):
            part("comb", [(0, y - .012, z, .007, .015), (0, tip, z - .008)], COMB, (1, 1), 4, side=X, rough=.02)
        green = (.075, .125, .10)
        part("tail", [(0, .245, -.100, .026, .040), (0, .305, -.165, .024, .055), (0, .350, -.210, .016, .045), (0, .372, -.246)], lambda i, f: BLACK, lambda i, f: (4, (0, .4, .7, .8)[i]), 6, side=X)
        for x, top, back, end, wide in ((.014, .405, -.215, .255, .033), (-.016, .375, -.262, .175, .032), (.004, .392, -.170, .300, .032)):
            part("sickle", [(x * .4, .262, -.115, .014, .026), (x, (.27 + top) / 2 + .02, -.150 - .1 * (.4 - top), .015, wide), (x * 1.5, top, (back - .15) / 2, .015, wide * 1.1),
                            (x * 2, top - .035, back, .013, wide), (x * 2.6, end, back - .040)],
                 lambda i, f: (BLACK, green, green, BLACK, BLACK)[i], lambda i, f: (4, (0, .35, .7, .9, 1)[i]), 4, side=X, fine=2)
    else:
        part("comb", [(0, .356, .150, .006, .016), (0, .383, .136)], COMB, (1, 1), 4, side=X)
        part("tail", [(0, .245, -.100, .026, .040), (0, .305, -.175, .021, .052), (0, .352, -.222, .010, .036), (0, .372, -.246)],
             lambda i, f: (UMBER, UMBER, BLACK, BLACK)[i], lambda i, f: (4, (0, .5, 1, 1)[i]), 6, side=X)
    if cock:
        for p in parts:
            p.verts = [v * ROOSTER for v in p.verts]


# --- dogs

def dogs(name, rows, colour, rig=(0, 0), sides=8, **kw):
    p = skin(name, rows, colour, DOG, rig, sides, **kw)
    for v in p.verts:
        v.z = max(v.z, GROUND)  # soft things lie flat
    return p


GROUND = 0.0


def coat(i, f, low=-.35, high=.75):
    """Dark along the back, sand on the flanks, cream below."""
    s = math.sin(f)
    return SADDLE if s > high else CREAM if s < low else SAND


def face(rows, up, eyes, nose, ears):
    dogs("head", rows, lambda i, f: mix(SAND, CREAM, min(1, .25 * i)) if math.sin(f) < (.35 if i >= 4 else -.55) else mix(SAND, SADDLE, .5) if i < 2 and math.sin(f) > .8 else SAND, sides=10, up=up, fine=2)
    a, d = nose
    dogs("nose", [(*a, .017, .015), tuple(Vector(a) + Vector(d) * .016)], NOSE, sides=6, up=up)
    for a, b in eyes:  # shut: a dark slanting line
        a, b = Vector(a), Vector(b)
        dogs("eye", [tuple(a), (*a.lerp(b, .5), .009, .008), tuple(b)], NOSE, sides=4, up=up)
    for k, (root, tip, wide, out) in enumerate(ears):
        root, tip = Vector(root), Vector(tip)
        dogs("ear", [(*root, wide, .015), (*root.lerp(tip, .5), wide * .66, .012), tuple(tip)], lambda i, f, out=out: mix(SAND, UMBER, .75) if math.sin(f) * out > .3 and i < 2 else SADDLE,
             (lambda i, f: (1, (0, .4, 1)[i])) if k == 0 else (0, 0), 6, up=(0, 0, 1))


def dog_curled():
    global GROUND
    GROUND = 0.0
    n = 18
    reach = [1 + .035 * (-1) ** k + jit(.04) for k in range(n)]  # the mat it was given: worn round, its edge fraying
    p = Part("mat", DOG)
    p.col, rings = [], []
    for r, y, c in ((.42, -.02, OLDSTRAW), (.43, .018, OLDSTRAW), (.35, .034, STRAW), (.18, .026, OLDSTRAW)):
        rings.append([p.v(*at(math.cos(TAU * k / n) * r * reach[k], y, .03 + math.sin(TAU * k / n) * r * .88 * reach[k])) for k in range(n)])
        p.col += [(*tint(tuple(q * (1.12 if k % 2 else .86) for q in c), .08), 1.0) for k in range(n)]
    flat = ((0, small.SHEET),) * 4
    for a, b in zip(rings, rings[1:]):
        p.faces += [((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]), flat) for k in range(n)]
    p.faces += [(tuple(reversed(rings[0])), flat[:1] * n), (tuple(rings[-1]), flat[:1] * n)]
    GROUND = .026

    def ring(a, r, y, *size):
        a = math.radians(a)
        return (r * math.cos(a), y, r * math.sin(a), *size)
    ribs = (0, 0, .15, .5, 1, .8, .3, 0, 0)
    # From the rump at the right front, round the back, to the neck at the left front.
    dogs("trunk", [ring(66, .165, .10), ring(50, .165, .115, .070, .075), ring(10, .165, .135, .112, .115), ring(-40, .160, .140, .112, .115), ring(-90, .160, .150, .125, .130),
                   ring(-138, .165, .155, .128, .134), ring(-175, .170, .160, .100, .108), ring(-205, .165, .165, .074, .078), ring(-222, .15, .165)],
         lambda i, f: SADDLE if math.sin(f) > .7 else SAND if math.sin(f) > -.5 else CREAM, lambda i, f: (0, ribs[i] * max(0, .35 + .65 * math.sin(f))), 12, fine=2)
    dogs("belly", [(-.175, .09, .10), (-.12, .085, .10, .085, .062), (.03, .085, .08, .10, .065), (.12, .09, .05)], mix(SAND, CREAM, .5), sides=8)
    dogs("haunch", [(.225, .10, -.03), (.215, .125, .02, .060, .075), (.180, .115, .10, .070, .082), (.120, .085, .165, .050, .055), (.07, .06, .19)], lambda i, f: SAND if i < 3 else mix(SAND, CREAM, .6), sides=8, fine=2)
    dogs("hind_paw", [(.13, .055, .15, .035, .03), (.03, .050, .185, .028, .026), (-.045, .050, .20, .030, .026), (-.075, .045, .205)], CREAM, sides=6)
    dogs("fore_paw", [(-.235, .13, .03), (-.232, .105, .085, .052, .062), (-.195, .066, .185, .036, .034), (-.120, .055, .248, .030, .028), (-.075, .052, .268, .034, .028), (-.045, .048, .275)], lambda i, f: SAND if i < 3 else CREAM, sides=7, fine=2)
    dogs("tail", [(.200, .13, .060, .030, .032), (.232, .105, .130, .042, .045), (.195, .080, .215, .048, .048), (.105, .070, .270, .046, .044), (.020, .062, .292, .034, .034), (-.045, .055, .285)],
         lambda i, f: CREAM if i >= 4 or math.sin(f) < 0 else SAND if i < 3 else mix(SAND, CREAM, .5), sides=8, fine=2)
    face([(-.185, .185, .100, .056, .058), (-.125, .200, .134, .080, .075), (-.066, .190, .162, .078, .070), (-.020, .163, .180, .054, .051), (.024, .143, .194, .041, .039), (.058, .135, .204, .033, .031), (.072, .133, .208)],
         (0, 1, 0), [((-.078, .206, .238), (-.024, .172, .234))], ((.062, .146, .206), (.95, .1, .3)),
         [((-.125, .245, .184), (-.140, .345, .206), .043, 1), ((-.125, .245, .086), (-.146, .340, .066), .043, -1)])


def dog_side():
    global GROUND
    GROUND = 0.0
    ribs = (0, 0, .1, .4, 1, .8, .2, 0, 0)
    dogs("trunk", [(-.285, .085, -.035), (-.255, .088, -.035, .066, .070), (-.180, .098, -.025, .098, .098), (-.070, .096, -.030, .084, .092), (.040, .108, -.002, .122, .112), (.140, .106, .000, .120, .108),
                   (.220, .096, -.022, .086, .090), (.280, .084, -.035, .062, .072), (.32, .08, -.04)],
         lambda i, f: SADDLE if math.cos(f) > .6 else mix(SAND, CREAM, .5) if math.cos(f) < -.8 else SAND, lambda i, f: (0, ribs[i] * max(0, math.sin(f))), 12, fine=2)
    for high, slip in ((0, .045), (1, 0)):  # the legs below, the legs on top
        y, c = .034 + .062 * high, SAND if high else mix(SAND, SADDLE, .5)
        dogs("thigh", [(-.225 + slip, y + .02, -.06), (-.200 + slip, y + .035, -.02, .066, .050), (-.150 + slip, y + .025, .060, .062, .044), (-.115 + slip, y + .010, .125, .040, .032), (-.165 + slip, y - .012, .205, .024, .022),
                       (-.185 + slip, y - .03, .245, .023, .021), (-.150 + slip, y - .045, .320, .024, .021), (-.130 + slip, y - .05, .355, .030, .023), (-.120 + slip, y - .055, .385)],
             lambda i, f, c=c: CREAM if i >= 5 else c, sides=7, fine=1 + high)
        if high:  # the upper foreleg folded, its paw hanging
            leg = [(.160, .150, .000), (.155, .150, .040, .062, .046), (.110, .130, .125, .042, .036), (.165, .105, .195, .029, .027), (.215, .080, .215, .025, .023), (.248, .055, .200, .031, .025), (.262, .040, .185)]
        else:
            leg = [(.195, .075, .030), (.195, .065, .060, .056, .044), (.170, .046, .140, .036, .032), (.215, .032, .230, .026, .024), (.255, .025, .310, .024, .022), (.275, .025, .345, .031, .024), (.286, .02, .375)]
        dogs("foreleg", leg, lambda i, f, c=c: CREAM if i >= 4 else c, sides=7, fine=1 + high)
    dogs("tail", [(-.255, .10, -.060, .030, .032), (-.325, .085, -.105, .042, .042), (-.390, .070, -.108, .047, .046), (-.434, .060, -.055, .046, .043), (-.428, .052, .012, .040, .038), (-.385, .044, .056, .027, .027), (-.335, .038, .070)],
         lambda i, f: CREAM if i >= 4 else SAND if i < 3 else mix(SAND, CREAM, .5), sides=8)
    face([(.255, .080, -.050, .056, .060), (.318, .084, -.054, .076, .073), (.378, .080, -.042, .073, .067), (.424, .068, -.020, .050, .049), (.466, .058, .000, .038, .038), (.498, .053, .014, .031, .030), (.511, .052, .019)],
         (0, 0, -1), [((.360, .160, -.072), (.420, .131, -.044))], ((.504, .055, .006), (.9, 0, .35)),
         [((.312, .125, -.100), (.268, .198, -.176), .043, 1), ((.316, .046, -.112), (.274, .036, -.205), .041, 1)])

PIECES = {"hen": lambda: bird(False), "rooster": lambda: bird(True), "dog_curled": dog_curled, "dog_side": dog_side}
LIMIT = {"hen": 500, "rooster": 650, "dog_curled": 1400, "dog_side": 1400}


def checked(name, build):
    def go():
        build()
        count = sum(len(f[0]) - 2 for p in parts for f in p.faces)
        assert count <= LIMIT[name], "%s has %d triangles" % (name, count)
    return go


if __name__ == "__main__":
    run({k: checked(k, f) for k, f in PIECES.items()}, 7100)
