"""The Outer ring's older buildings and trade pieces, made to the collision their scenes already have, and litter for its ground
(docs/design/city/OUTER_RING_CAMPS.md). Then model_scenes.py puts them into their scenes. Godot axes, front = +z.
    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/trades.py [piece ...] [out=<folder>]"""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from camps import *  # noqa: E402,F403

MEAT, FAT, BONE, PIG = (.36, .15, .12), (.62, .50, .38), (.66, .61, .50), (.33, .23, .17)


def walls(w, d, h, lean=.06, door=None, gaps=.0, lo=.0):
    """Upright boards round a box w x d, none quite straight or the same height; `door` = (x, width) left open in front."""
    for s in (1, -1):
        n = round(w / .30)
        for k in range(n):
            x = -w / 2 + w * (k + .5) / n
            if s == 1 and door and abs(x - door[0]) < door[1] / 2 or rng.random() < gaps:
                continue
            plank((x, -.08, s * d / 2), (x + jit(lean), h - rng.uniform(0, lo), s * d / 2 + jit(.03)), (w / n * .96, 0, 0), .045, "board6" if rng.random() < .15 else None)
        n = round(d / .30)
        for k in range(n):
            z = -d / 2 + d * (k + .5) / n
            if rng.random() < gaps:
                continue
            plank((s * w / 2, -.08, z), (s * w / 2 + jit(.03), h - rng.uniform(0, lo), z + jit(lean)), (0, 0, d / n * .96), .045, "board6" if rng.random() < .15 else None)


def dark(x0, x1, y1, z):
    """What you see through a doorway or a crack."""
    slab("dark", x0, x1, -.05, y1, z - .03, z, (.03, .026, .022), CLOTH)


def shack_lean():
    walls(3.0, 2.4, 1.55, .05, (-.5, .8), .04, .12)
    dark(-1.4, 1.4, 1.45, .9)
    for x in (-1.55, 0, 1.55):
        stick((x, -.05, 1.32), (x + jit(.05), 2.15, 1.30), .05)
        stick((x, -.05, -1.25), (x + jit(.05), 1.62, -1.28), .05)
    for z, y in ((1.32, 2.12), (-1.3, 1.62)):
        rail((-1.72, y, z), (1.72, y + .03, z), .045)
    skin((1.75, 2.22, 1.5), (-1.75, 2.18, 1.5), (-1.72, 1.62, -1.5), (1.72, 1.66, -1.5), (MATS, HIDE, SMOKED, MATS), .07, .06, 8, 6)
    for k in range(4):
        strip((-1.5 + .78 * k, 1.68, -1.5), (-1.45 + .78 * k, 2.16, .6 + jit(.4)), (.72, 0, 0), .05, .06, *((TH, "field_b") if k % 2 else (TI, "bark")), 2)
    skin((.0, 1.52, 1.34), (-.92, 1.55, 1.34), (-.95, .05, 1.42), (-.25, .06, 1.46), (HEMP, HIDE), 0, .4, 4, 5)
    for x, z in ((-1.1, .3), (.4, -.5), (1.2, .7)):
        lump("stone", at(x, 1.99 + .2 * z, z), (.17, .14, .10), STONE)


def shack_boards():
    walls(3.6, 2.8, 2.0, .09, (.6, .78), .05, .3)
    dark(-1.7, 1.7, 1.75, 1.0)
    plank((.22, .02, 1.56), (.10, 1.50, 1.62), (.74, .06, .12), .05, "board6")  # the door, off one hinge
    for s in (1, -1):
        for z in (1.5, -1.5):
            stick((s * 1.8, -.05, z), (s * 1.78, 2.15, z), .06)
    for k in range(9):
        x = -1.86 + .465 * k
        plank((x, 2.03 + jit(.03), -1.72), (x + jit(.08), 2.24 + jit(.03), 1.70 + jit(.12)), (.45, 0, 0), .05, "board6" if k == 4 else None)
    for z in (-.9, .8):
        rail((-2.0, 2.24 + z * .06, z), (2.0, 2.26 + z * .06, z), .035)
    for x, z in ((-1.2, .6), (-.1, -.2), (1.0, .6), (1.5, -.9)):
        lump("stone", at(x, 2.29 + .06 * z, z), (.20, .16, .11), STONE)
    skin((-.5, 2.1, 1.56), (-1.7, 2.05, 1.56), (-1.75, .7, 1.60), (-.55, .85, 1.62), (HIDE, SMOKED), 0, .25, 4, 4)


def thatch_cone(R, H, n=14):
    """Overlapping bundles from the ground to the smoke hole, in two courses."""
    for c, (r0, y0, r1, y1, lift) in enumerate(((R, .0, R * .46, H * .60, 0), (R * .60, H * .44, .20, H * .97, .07))):
        m = n if c == 0 else 10
        for k in range(m):
            f = TAU * (k + .5 * c) / m
            if c == 0 and abs(f - TAU / 4) < .32:
                continue  # the porch comes out here
            dx, dz = math.cos(f), math.sin(f)
            w = TAU * r0 / m * 1.16
            a = ((r0 + lift) * dx, y0 + jit(.06), (r0 + lift) * dz)
            b = ((r1 + lift) * dx, y1 + jit(.06), (r1 + lift) * dz)
            strip(a, b, (-dz * w, 0, dx * w), .10, .16, TH, "field_b", 3, .03)
    for k in range(4):
        f = TAU * k / 4 + .4
        stick((.5 * math.cos(f), H - .55, .5 * math.sin(f)), (-.32 * math.cos(f), H + .35, -.32 * math.sin(f)), .035)
    tube([(-.45, H, 0), (.0, H + .10, 0), (.45, H, 0)], (.10, .15, .09), ((.33, .28, .19),), 7)


def porch(z):
    for s in (1, -1):
        stick((s * .72, -.05, z + .55), (s * .55, 1.45, z + .5), .055)
        strip((s * .98, .02, z), (0, 1.62, z), (0, 0, 1.45), .06, .12, TH, "field_b", 3, .03)
    rail((-.62, 1.32, z + .5), (.62, 1.34, z + .5), .05)
    dark(-.62, .62, 1.22, z + .1)
    skin((.55, 1.30, z + .46), (-.1, 1.32, z + .46), (-.16, .05, z + .56), (.5, .04, z + .6), (HIDE, HEMP), 0, .35, 3, 5)


def pit_house():
    heap(0, 0, 3.15, 3.15, .18, EARTH, 3, 16)
    thatch_cone(2.95, 3.0)
    porch(2.5)


def pit_house_patched():
    heap(0, 0, 2.85, 2.85, .18, EARTH, 3, 16)
    thatch_cone(2.65, 2.72, 13)
    porch(2.2)
    skin((1.15, 1.95, -.7), (1.15, 1.95, .8), (2.25, .55, .95), (2.25, .55, -.8), (HIDE, SMOKED, HEMP), -.05, .08, 5, 4)
    for k in range(3):
        plank((-2.35, .55, -.45 + .36 * k), (-1.25, 1.95, -.40 + .36 * k), (.02, 0, .34), .05, "board6" if k == 1 else None)
    stick((0, -.05, -2.75), (.05, 2.25, -1.15), .07)
    jar(at(1.35, 0, 2.65), .36, .42)


def windbreak():
    for x in (-1.9, -.65, .6, 1.9):
        stick((x, -.05, -.14), (x + jit(.08), 1.75 + rng.uniform(0, .3), -.12), .045)
    for y in (.5, 1.35):
        rail((-2.0, y, -.09), (2.0, y + jit(.08), -.09), .03)
    for k in range(4):
        x = -1.98 + .99 * k
        if k % 2:
            skin((x + 1.03, 1.58 + jit(.1), -.02), (x, 1.62 + jit(.1), -.02), (x, .04, .06), (x + 1.0, .05, .06), (MATS, HEMP, HIDE), .0, .22, 4, 5)
        else:
            strip((x + .5, .02, .03), (x + .5, 1.58 + jit(.12), -.02), (1.0, 0, 0), .05, .07, TH, "field_b", 3)
    lump("stone", at(-1.3, .1, .25), (.2, .17, .13), STONE)


def side_of(x, y, z, l=.8, w=.16):
    """A hanging side of pork or venison: dark meat, a seam of fat. No blood."""
    tube([(x, y, z), (x + .01, y - l * .3, z), (x - .01, y - l * .7, z), (x, y - l, z)], (w * .35, w, w * .9, w * .3), (MEAT, MEAT, FAT, MEAT), 7)
    line(at(x, y + .22, z), at(x, y - .02, z), 0, .012, 0, 2)


def butcher_shed():
    """What used to be a shed: a broken clay wall at the back, a roof of hides and boards on poles, the counter a door on stones."""
    stump((3.0, -2.0), (-3.0, -2.0), lambda t: 2.45 + .2 * math.sin(t * 7), .3)
    for s in (1, -1):
        stump((s * 3.0, .6 * (s == -1) - 2.0 * (s == 1)), (s * 3.0, -2.0 * (s == -1) + .6 * (s == 1)), lambda t, s=s: 1.9 + .6 * (t if s == -1 else 1 - t), .3)
    dark(-2.8, 2.8, 2.2, .35)
    for x in (-3.1, -1.0, 1.1, 3.1):
        stick((x, -.05, 2.4), (x + jit(.06), 2.38, 2.4), .065)
    for x in (-3.0, 0, 3.0):
        stick((x, -.05, -.7), (x, 3.95, -.7), .08)
    pole("ridge", wobble(at(-3.4, 3.95, -.7), at(3.4, 3.92, -.7), 4, .03), .09, 8)
    rail((-3.35, 2.36, 2.42), (3.35, 2.38, 2.42), .055)
    rail((-3.3, 1.98, .92), (3.3, 2.0, .92), .05)
    for k in range(7):  # the back slope: boards and old thatch
        x = -2.95 + .98 * k
        strip((x, 2.5, -2.35), (x + jit(.05), 3.98, -.72), (1.0, 0, 0), .07, .08, *((TH, "field_b") if k % 3 else (TI, "bark")), 3)
    for k in range(3):  # the front slope: hides over poles, down to the counter
        x = -3.35 + 2.25 * k
        skin((x + 2.3, 3.98, -.66), (x, 4.0, -.66), (x, 2.42, 2.6), (x + 2.28, 2.44 + jit(.05), 2.62), ((HIDE, SMOKED), (SMOKED, ASHEN), (HIDE, MATS))[k], .16, .10, 5, 6)
    for k in range(3):
        plank((-2.5 + 1.68 * k, .84, 1.9), (-.85 + 1.68 * k, .85, 1.9), (0, 0, .66), .07, "board6" if k == 1 else None)
    for x in (-2.3, -.8, .9, 2.3):
        lump("stone", at(x, .38, 1.9), (.30, .26, .46), STONE)
    for k in range(6):
        side_of(-2.5 + 1.0 * k, 1.78, .92, .72 + jit(.1))
    for x in (-1.9, .2, 1.5):
        lump("cut", at(x, .94, 1.9), (.20, .13, .08), MEAT)
    lathe("salt", at(2.1, .88, 1.9), [(.12, 0, None), (.17, .12, None), (.15, .12, None), (.03, .20, SALT)], DARKCLAY)
    jar(at(-2.75, 0, 2.05), .42, .55)


def smokehouse():
    """Daub up to the eaves, half the thatch gone, hides over the hole, smoke through the rest (the smoke is in the level's scenery)."""
    for a, b in (((2, -2), (-2, -2)), ((-2, -2), (-2, 2)), ((2, 2), (2, -2)), ((-2, 2), (-.62, 2)), ((.62, 2), (2, 2))):
        stump(a, b, lambda t: 2.95, .28)
    for s in (1, -1):
        post(s * .60, 2.02, .08, -.1, 2.3, .05, .02)
    rail((-.75, 2.25, 2.02), (.75, 2.27, 2.02), .07)
    dark(-.6, .6, 2.2, 1.75)
    plank((-.25, .02, 2.12), (-.28, 1.9, 2.10), (.62, 0, .05), .05, "board6")
    pole("ridge", wobble(at(0, 5.05, -2.5), at(0, 5.1, 2.5), 3, .03), .09, 8)
    for s in (1, -1):
        for k in range(6):
            z = -2.15 + .86 * k
            if s == 1 and k in (3, 4):
                for q in (-.25, .2):
                    burnt((s * 2.5, 2.98, z + q), (0, 5.05, z + q), .05)
                continue
            strip((s * 2.55, 2.95 + jit(.04), z), (s * .02, 5.10, z), (0, 0, .90), .14, .16, TH, "field_b", 3, .03)
    skin((.1, 5.16, .2), (.1, 5.16, 1.3), (1.75, 3.75, 1.4), (1.75, 3.75, .1), (HIDE, SMOKED), .1, .15, 4, 4)
    for z in (2.0, -2.0):  # gables, soot above the door
        for k in range(8):
            x = -1.75 + .5 * k
            plank((x, 2.85, z), (x, 2.95 + 2.1 * (1 - abs(x) / 2.2), z), (.48, 0, 0), .05)
    for k in range(3):
        side_of(-1.5 + .32 * k, 2.35, 2.35, .55, .10)
    rail((-1.8, 2.42, 2.35), (-.6, 2.44, 2.35), .025)
    for k in range(7):
        rail((1.1 + jit(.1), .12 + .11 * (k // 3), 2.45 + .16 * (k % 3)), (2.0 + jit(.1), .12 + .11 * (k // 3), 2.45 + .16 * (k % 3)), .06, 2)


def pig(x, z, turn, size=1.0):
    c, s = math.cos(turn), math.sin(turn)

    def q(u, y, v):
        return (x + (u * c + v * s) * size, y * size, z + (-u * s + v * c) * size)
    tube([q(0, .42, -.55), q(0, .47, -.40), q(0, .50, 0), q(0, .48, .32), q(0, .44, .52), q(0, .36, .72), q(0, .33, .80)], [k * size for k in (.08, .22, .27, .24, .19, .10, .07)], (PIG, tuple(k * .7 for k in PIG), PIG), 9)
    for u in (-.14, .14):
        for v in (-.34, .28):
            tube([q(u, .35, v), q(u, .0, v + .03)], [.07 * size, .04 * size], ((.18, .13, .10),), 5)
        tube([q(u * .9, .58, .44), q(u * 1.3, .66, .50)], [.06 * size, .015 * size], (PIG,), 4)


def pig_pen():
    """8 x 6 m of rails, doors and thorn round a wallow."""
    for a, b in (((-4, -3), (4, -3)), ((4, -3), (4, 3)), ((4, 3), (-4, 3)), ((-4, 3), (-4, -3))):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = 4 if L > 7 else 3
        P = [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]
        for p in P[:-1]:
            post(*p, .08, -.15, 1.55 + rng.uniform(0, .3), .2, .05)
        for p, q in zip(P, P[1:]):
            for y in (.32, .72, 1.12, 1.46):
                if rng.random() < .9:
                    rail((p[0], y + jit(.07), p[1]), (q[0], y + jit(.07), q[1]), .042, 4, .03)
    for k in range(6):
        plank((-3.6 + .31 * k, .0, 3.06), (-3.6 + .31 * k, 1.35 + rng.uniform(0, .3), 3.08), (.30, 0, 0), .05, "board6" if k < 3 else None)
    for k in range(5):
        plank((4.06, .0, -2.5 + .31 * k), (4.08, 1.2 + rng.uniform(0, .4), -2.5 + .31 * k), (0, 0, .30), .05)
    strip((-3.9, 1.50, -2.95), (-1.5, 1.66, -2.9), (0, .30, 1.9), .06, .12, TH, "field_b", 3)
    for x in (-3.7, -1.6):
        post(x, -1.05, .055, -.1, 1.85, .1, .03)
    heap(.3, .2, 3.3, 2.2, .07, (.19, .145, .10), 3, 18)
    for x, z, t, k in ((-2.2, -1.9, 1.0, 1.0), (.4, 1.2, .1, 1.05), (2.3, -.6, 2.1, .95), (-.8, -.4, 2.4, .9), (1.0, .5, .5, .55), (1.5, 1.3, 1.1, .5)):
        pig(x, z, t, k)
    rail((.6, .22, 2.55), (2.6, .20, 2.5), .19, 2, .01, 8)
    for _ in range(18):  # thorn on the top rail
        x = rng.uniform(-3.8, 3.8)
        tube([(x, 1.5, -3.0), (x + jit(.5), 1.75 + jit(.2), -3.0 + jit(.2))], (.012, .004), ((.30, .24, .18),), 3)


def hide_frame():
    for x in (-1.2, 1.2):
        stick((x, -.05, 0), (x + jit(.05), 2.22, jit(.04)), .055)
    for y in (.28, 2.05):
        rail((-1.32, y, 0), (1.32, y + jit(.04), 0), .045)
    p = Part("hide", CLOTH)  # a deer hide: neck up, legs out
    p.col, p.open = [], True
    outline = [(0, 1.0), (.16, .90), (.30, .78), (.92, .86), (.96, .66), (.66, .50), (.62, .10), (.68, -.30), (1.0, -.52), (.90, -.74), (.45, -.62), (.14, -.72), (.05, -.98)]
    ring = outline + [(-x, y) for x, y in reversed(outline[1:])]
    base = tint(rng.choice(((.52, .38, .24), (.58, .46, .32), (.40, .28, .18))), .08)
    mid = [p.v(*at(0, 1.17 + .25, .05)), p.v(*at(0, 1.17 - .25, .06))]
    p.col += [(*(k * 1.12 for k in base), .0)] * 2
    ids = []
    for x, y in ring:
        ids.append(p.v(*at(x * .98, 1.17 + y * .76, .02 + jit(.01))))
        p.col.append((*(k * .72 for k in base), .0))
    n = len(ids)
    for k in range(n):
        j = (k + 1) % n
        top = [1.0 if ring[i][1] > -.1 else 0 for i in (k, j)]
        if top[0] == top[1]:
            p.faces.append(((mid[0 if top[0] else 1], ids[j], ids[k]), ((0, 0),) * 3))
        else:
            p.faces.append(((mid[1], ids[j], ids[k], mid[0]) if top[0] else (mid[0], ids[j], ids[k], mid[1]), ((0, 0),) * 4))
    for x, y in ring[::2]:
        X, Y = x * .98, 1.17 + y * .76
        end = (X * 1.0, 2.05) if y > .7 else (X, .30) if y < -.6 else (math.copysign(1.2, X or 1), Y)
        line(at(X, Y, .02), at(end[0], end[1], 0), 0, .009, 0, 2)


def hook_post():
    post(0, 0, .11, -.2, 2.5, .15, .03)
    rail((-.92, 2.34, 0), (.92, 2.36, 0), .055)
    for s in (1, -1):
        stick((0, 1.85, 0), (s * .6, 2.32, 0), .03)
    side_of(-.65, 2.12, 0, .85, .17)
    side_of(.60, 2.12, 0, .75, .15)
    lathe("block", at(.1, 0, .75), [(.33, 0, None), (.30, .25, None), (.31, .48, None), (.30, .50, (.50, .40, .28)), (.05, .50, (.46, .30, .22))], (.34, .27, .20), 10)
    lump("cut", at(.12, .55, .72), (.14, .10, .06), MEAT)


def guard_post_ruined():
    """The order's guard post at the gap. Nobody was sent to mend it; somebody left a child's mat there."""
    for s in (1, -1):
        stump((-1.5, s * 1.45), (1.5, s * 1.45), lambda t: 1.12, .22)
        stump((s * 1.45, -1.3), (s * 1.45, 1.3), lambda t: 1.12, .22)
    for k in range(10):
        if k not in (7,):
            plank((-1.36 + .30 * k, 1.17, -1.5), (-1.36 + .30 * k, 1.17, 1.5 + jit(.1)), (.29, 0, 0), .05)
    for x, z, h in ((-1.4, -1.4, 3.4), (1.4, -1.4, 3.4), (-1.4, 1.4, 2.0), (1.4, 1.4, 1.55)):
        burnt((x, 1.0, z), (x + jit(.1), h, z + jit(.1)), .11, 7)
    burnt((-1.7, 3.35, -1.4), (1.7, 3.38, -1.4), .09, 7)
    for k in range(5):
        burnt((-1.5 + .75 * k, 3.45, -1.75), (-1.5 + .75 * k + jit(.2), 2.55 - .3 * (k % 2), .15), .05)
    for k in range(3):
        strip((-1.45 + .62 * k, 3.45, -1.7), (-1.45 + .62 * k, 3.05, -.5), (.6, 0, 0), .08, .14, TH, "field_b", 2, .05)
    for k in range(4):  # the front half of the roof lies at the foot of it
        strip((-.95 + .75 * k, .98, 1.75), (-.9 + .75 * k, .08, 3.1 + jit(.2)), (.72, 0, 0), .05, .12, *((TH, "field_b") if k % 2 else (TI, "bark")), 2, .05)
    quilt("mat", -1.0, -.4, -.05, 1.05, -1.20, -1.23, (.60, .52, .34), 3, 5, CLOTH, .03)
    lump("doll", at(-.55, 1.28, -.15), (.05, .05, .13), HEMP)
    rubble(14, -2.0, 2.2, 1.6, 2.9, (.08, .2))


def rubbish(bones=False):
    heap(0, 0, 1.55, 1.5, .78, (.25, .21, .165) if not bones else (.34, .30, .24), 6, 14, .16)
    for k in range(26 if bones else 9):
        f, r = rng.uniform(0, TAU), rng.uniform(.15, 1.35)
        y = .80 * math.sin((1 - r / 1.55) * math.pi / 2) + .06
        x, z, t = r * math.cos(f), r * math.sin(f), rng.uniform(0, TAU)
        l = rng.uniform(.12, .30) if bones else rng.uniform(.35, .75)
        a, b = (x - l * math.cos(t), y + jit(.08), z - l * math.sin(t)), (x + l * math.cos(t), y + jit(.12), z + l * math.sin(t))
        if bones:
            m = tuple((p + q) / 2 for p, q in zip(a, b))
            tube([a, m, b], (.045, .024, .042), (BONE,), 5)
        elif k % 3 == 0:
            burnt(a, b, .05)
        else:
            plank(a, b, (-math.sin(t) * .2, 0, math.cos(t) * .2), .04)
    if bones:
        for x, z in ((-.3, .5), (.5, .1), (.0, -.6)):  # a boar's skull is the only thing that looks back
            tube([(x, .72, z), (x + .02, .74, z + .18), (x + .03, .66, z + .42)], (.10, .12, .045), (BONE,), 7)
    else:
        for k in range(4):
            f = TAU * k / 4 + .6
            jar(at(1.05 * math.cos(f), .28, 1.05 * math.sin(f)), rng.uniform(.22, .34), .28)
        skin((.5, .80, -.2), (-.2, .86, -.3), (-.5, .28, .95), (.35, .24, 1.05), sag=-.1, swing=.05)
        ring_of_rope(at(-.7, .55, .4), .2, .03)
    chips_(10, -1.5, 1.5, -1.4, 1.5)


def rope_tree():
    """The shrine tree, burnt on the gap's side and tied round with rope: every strip is somebody who didn't come back."""
    bark, scorched = (.27, .22, .17), (.10, .085, .07)
    tube([(0, -.2, 0), (.05, 1.0, .03), (-.05, 2.6, .0), (.08, 4.2, -.1), (.25, 5.8, -.1)], (.66, .52, .46, .40, .28), (bark, scorched, bark), 10)
    for k in range(6):  # roots
        f = TAU * k / 6 + .3
        tube([(.3 * math.cos(f), .35, .3 * math.sin(f)), (.85 * math.cos(f), .06, .85 * math.sin(f)), (1.25 * math.cos(f), -.1, 1.25 * math.sin(f))], (.22, .13, .05), (bark,), 6)
    tips = []
    for k in range(7):
        f, y = TAU * k / 7, 3.4 + .38 * k
        r = 2.5 - .18 * k
        p0, p1, p2 = (.05, y, 0), (r * .5 * math.cos(f), y + .9, r * .5 * math.sin(f)), (r * math.cos(f), y + 1.5 + jit(.4), r * math.sin(f))
        tube([p0, p1, p2], (.20, .11, .035), (bark if k % 3 else scorched,), 6)
        tips.append((p1, p2))
        for s in (.6, -.7):
            e = (p1[0] + .9 * math.cos(f + s), p1[1] + .8, p1[2] + .9 * math.sin(f + s))
            tube([p1, e], (.06, .015), (bark,), 5)
            tips.append((p1, e))
            if k % 3:
                for _ in range(3):  # what is still green
                    lump("leaf", at(e[0] + jit(.35), e[1] + jit(.25), e[2] + jit(.35)), (.42, .38, .26), (.25, .29, .13))
    for y, r, w in ((1.62, .57, .075), (1.78, .56, .065), (2.9, .50, .04)):
        pts = [at(r * math.cos(TAU * k / 16), y + .04 * math.sin(TAU * k / 16), r * math.sin(TAU * k / 16)) for k in range(17)]
        rope("mat_cord", pts, [(math.cos(TAU * k / 16), -math.sin(TAU * k / 16), 0) for k in range(17)], w * 2, w)
    for k in range(18):
        f = TAU * k / 18
        q = at(.64 * math.cos(f), 1.55, .64 * math.sin(f))
        t = Vector((-math.sin(f), -math.cos(f), 0)) * .045
        sheet([q - t, q + t], (0, 0, -rng.uniform(.3, .8)), [tint(rng.choice(((.68, .63, .52), (.58, .52, .40), (.50, .46, .38))), .08)], 1.0, 3)
    for a, b in tips[::2]:
        q = at(*(u * .4 + v * .6 for u, v in zip(a, b)))
        sheet([q - Vector((.05, 0, 0)), q + Vector((.05, 0, 0))], (0, 0, -rng.uniform(.5, 1.1)), [tint((.64, .59, .49), .08)], 1.0, 4)
    bowl(at(0, .02, 1.1), .30, .12)
    for x in (-.35, .4):
        lump("stone", at(x, .08, 1.15), (.15, .12, .10), STONE)


def bank_ramp():
    """Trodden earth up to a gate, 8 m wide, 2 m up in 7: logs hold it, stakes and wattle hold its sides. Its foot is at z = 0."""
    p = Part("earth", CLOTH)
    p.col = []
    nx, nz = 16, 14
    for j in range(nz + 1):
        for i in range(nx + 1):
            x, t = -4 + 8 * i / nx, j / nz
            inside = 0 < i < nx and 0 < j < nz
            p.v(*at(x, 2 * t + (jit(.025) if inside else 0), -7 * t))
            worn = math.exp(-(x / 1.7) ** 2)
            p.col.append((*tint(mix(EARTH, (.42, .35, .26), worn), .07), 0.0))
    top = (nx + 1) * (nz + 1)
    for j in range(nz + 1):  # the same again below, so that it is closed
        for i in range(nx + 1):
            p.v(*at(-4 + 8 * i / nx, -.25, -7 * j / nz))
            p.col.append((*MUD, 0.0))
    w = nx + 1
    f = lambda *ids: p.faces.append((ids, ((0, 0),) * 4))  # noqa: E731
    for j in range(nz):
        for i in range(nx):
            a = j * w + i
            f(a, a + 1, a + w + 1, a + w)
            f(top + a, top + a + w, top + a + w + 1, top + a + 1)
    for i in range(nx):
        f(i, top + i, top + i + 1, i + 1)
        a = nz * w + i
        f(a, a + 1, top + a + 1, top + a)
    for j in range(nz):
        for a, turn in ((j * w, 0), (j * w + nx, 1)):
            q = (a, a + w, top + a + w, top + a)
            f(*(reversed(q) if turn else q))
    for k in range(9):
        t = (k + .6) / 9.2
        rail((-3.9 + jit(.1), 2 * t - .035, -7 * t), (3.9 + jit(.1), 2 * t - .03, -7 * t), .075, 5, .015, 7)
    for s_ in (1, -1):
        for k in range(8):
            t = (k + .5) / 8
            stick((s_ * 4.05, -.1, -7 * t), (s_ * 4.05 + jit(.03), 2 * t + .22 + jit(.08), -7 * t), .05)
            for y in range(int(2 * t / .22)):
                rail((s_ * 4.08, .12 + .22 * y, -7 * t + .5), (s_ * 4.08, .14 + .22 * y, max(-7.0, -7 * t - .5)), .03, 2, .02)
    for k in range(10):
        lump("stone", at(rng.choice((1, -1)) * rng.uniform(3.2, 4.3), .05, rng.uniform(.0, .5)), (.20, .17, .13), STONE)


def bridge_6m():
    """Patched boards on two beams, 6 m along x and 4 m wide; the deck's top is y = 0, as its collision is. The rail on one side is half gone."""
    for z in (-1.45, 1.45):
        rail((-3.05, -.20, z), (3.05, -.20, z), .12, 6, .015)
    n = 19
    for k in range(n):
        x = -3 + 6 * (k + .5) / n
        plank((x + jit(.02), 0, -2 - rng.uniform(0, .14)), (x + jit(.02), 0, 2 + rng.uniform(0, .14)), (6 / n * .95, 0, 0), .06, "board6" if rng.random() < .2 else None)
    for x0, z0 in ((-1.5, .7), (1.3, -.9)):  # boards laid over the holes
        plank((x0 - .5, .03, z0), (x0 + .5, .03, z0 + .1), (0, 0, .28), .02, "board6")
    for z, spans in ((-1.92, ((-2.9, 0), (0, 2.9))), (1.92, ((-2.9, -.6),))):
        for x in (-2.9, 0, 2.9):
            stick((x, -.35, z), (x + jit(.05), .98, z + jit(.04)), .055)
        for a, b in spans:
            rail((a - .1, .88 + jit(.04), z), (b + .1, .88 + jit(.04), z), .04)
    rail((.9, .07, 1.80), (2.8, .06, 1.62), .04)  # where the other half fell


def roof_plank_2m():
    for k in range(6):
        x = -1 + 2 * (k + .5) / 6
        plank((x, 0, -1 - rng.uniform(0, .10)), (x + jit(.02), 0, 1 + rng.uniform(0, .10)), (.32, 0, 0), .06, "board6" if k == 2 else None)
    for z in (-.7, .7):
        rail((-1.02, -.11, z), (1.02, -.11, z), .05)


# ---------- what lies about: looks only, hung by place_outer.gd
def litter_ash():
    heap(0, 0, 1.15, .95, .035, (.11, .10, .095), 3, 13, .2)
    for _ in range(7):
        f, r = rng.uniform(0, TAU), rng.uniform(.1, .9)
        t = rng.uniform(0, TAU)
        burnt((r * math.cos(f), .05, r * math.sin(f)), (r * math.cos(f) + .4 * math.cos(t), .06, r * math.sin(f) + .4 * math.sin(t)), .035, 4)


def litter_beams():
    burnt((-1.3, .09, -.3), (1.2, .12, .25), .10, 6)
    burnt((-.9, .07, -.75), (.75, .10, -.55), .07, 5)
    plank((-.9, .05, .5), (.2, .06, .9), (.1, 0, -.24), .04)
    rubble(6, -1.1, 1.1, -.8, .9, (.06, .14))


def litter_rubble():
    heap(0, 0, .85, .6, .20, (.33, .29, .24), 4, 10, .2)
    rubble(13, -1.1, 1.1, -.8, .8, (.08, .20))


def litter_rags():
    skin((.45, .05, -.35), (-.35, .07, -.3), (-.45, .02, .5), (.4, .02, .45), sag=-.05, swing=0, nx=4, ny=4)
    chips_(8, -.8, .8, -.6, .8)
    lathe("pot", at(.55, 0, .2), [(.10, 0, None), (.17, .12, None), (.12, .17, None)], CLAY, 8)


PIECES = {f.__name__: f for f in (shack_lean, shack_boards, pit_house, pit_house_patched, windbreak, butcher_shed, smokehouse, pig_pen, hide_frame, hook_post, guard_post_ruined, rope_tree, bank_ramp, bridge_6m, roof_plank_2m, litter_ash, litter_beams, litter_rubble, litter_rags)}
PIECES.update({"scrap_heap": rubbish, "bone_heap": lambda: rubbish(True), "fire_pit": camp_fire})

if __name__ == "__main__":
    run(PIECES, 9500)
