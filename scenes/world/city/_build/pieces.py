"""Models for the city's own buildings and street things (docs/design/city/COMMON_RING_DRESSING.md; the sizes of storehouse, long
house, stall, workshop, tower, fence and gate come from docs/design/city/COMMON_BUILDINGS_PARTS.md). Collision stays in the scenes.

    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/pieces.py [piece ...]

No name = all of them. Writes scenes/world/city/models/SM_<piece>.glb; import.sh and scenes.gd put them to use.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: E402,F403

OUT = os.path.join(CITY, "models")
WANTED = [a for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) if a != "lean"]


def post(x, z, r, y0, y1, taper=.12, crook=.02):
    """An upright pole at Godot x, z."""
    pole("post", [at(x, y0, z), at(x + jit(crook), (y0 + y1) / 2, z + jit(crook)), at(x, y1, z)], r, 8, taper)


def rail(a, b, r=.03, n=4, w=.012, sides=5):
    pole("batten", wobble(at(*a), at(*b), n, w), r, sides)


def lash_at(ropes, x, y, z, side):
    """A rope cross; side = "x" on a wall facing the front or back, "z" on one facing left or right."""
    lash(ropes, x if side == "x" else -z, y, "x" if side == "x" else "y", -z if side == "x" else x)


# --- market

def storehouse():
    """Planks on posts, a hatch in the gable (front +z). Ridge along z."""
    S = gable_thatch(3.2, 3.6, 6.2, 2.50, 2.90, .40, 5, 24, 2.4, 3.74)
    bark_ridge(S, 2.92)
    for z in (-1.72, 1.72):
        for x in (-2.2, -.75, .75, 2.2):
            post(x, z, .15, -.1, .92, .2, .015)
            slab_board(x, z, .60, .52, .92)
    for x in (-2.2, 2.2):
        post(x, 0, .15, -.1, .92, .2, .015)
        slab_board(x, 0, .60, .52, .92)
    for z in (-1.72, 0, 1.72):
        pole("beam", wobble(at(-2.55, 1.08, z), at(2.55, 1.08, z), 4, .01), .10, 8)
    board("floor", -2.46, 2.46, -1.96, 1.96, 1.16, 1.21, "x")
    for k in range(11):
        y0, y1, odd = 1.20 + k * .2345, 1.20 + (k + 1) * .2345 - .006, k % 2
        out = rng.uniform(0, .015)
        hx, hz = (2.55 + jit(.03), 1.84) if odd else (2.34, 2.05 + jit(.03))
        hatch = 1 <= k <= 6
        for sz in (1, -1):
            f0, f1 = sorted((-sz * (1.90 - out), -sz * (1.84 - out)))
            for a, b in (((-hx, -.48), (.48, hx)) if hatch and sz > 0 else ((-hx, hx),)):
                board("plank", a, b, f0, f1, y0, y1, "x")
        for sx in (1, -1):
            shift(lambda: board("plank", -hz, hz, -.03, .03, y0, y1, "x"), sx * (2.37 - out), 0, 0, 1)
    for sx in (1, -1):
        pole("stave", wobble(at(sx * 2.44, 1.16, 0), at(sx * 2.44, 3.70, 0), 3, .01), .05, 6)
        pole("stave", wobble(at(sx * .75, 1.16, -1.94), at(sx * .75, 3.70, -1.94), 3, .01), .05, 6)
        board("jamb", sx * .48 - .06, sx * .48 + .06, -1.94, -1.82, 1.21, 3.08)
    dark(-.44, .44, 1.40, 2.86, 1.80, 1.86)
    for k in range(4):
        board("door_board", -.41 + k * .205 + .004, -.41 + (k + 1) * .205 - .004, -1.92, -1.88, 1.44, 2.83 - rng.uniform(0, .02), band=small.DOOR_BAND)
    rail((-.62, 2.15, 1.97), (.62, 2.15, 1.97), .03, 2, .005, 6)
    for k in range(5):
        x, n = -.30 + k * .15, rng.uniform(.18, .42)
        rope("cord", [at(x, 2.15, 2.0), at(x + jit(.01), 2.15 - n / 2, 2.005), at(x + jit(.01), 2.15 - n, 2.0)], [(0, -1, 0)] * 3, .03, .014)
    pole("ladder", wobble(at(-.95, .62, 1.93), at(.95, .62, 1.93), 3, .01), .09, 7)
    for z in (1.63, -1.63):
        grass_panel(-2.05, 2.05, -z - .025, -z + .025, 0, .55, "x")
    for x in (2.08, -2.08):
        grass_panel(x - .025, x + .025, -1.6, 1.6, 0, .55, "y")
    for sz in (1, -1):  # gable boards up into the thatch
        n = 16
        for k in range(n):
            x0, x1 = -2.36 + 4.72 * k / n, -2.36 + 4.72 * (k + 1) / n
            top = 5.66 - (max(abs(x0), abs(x1))) * .8125
            if top > 3.75:
                f0, f1 = sorted((-sz * (1.88 - rng.uniform(0, .012)), -sz * 1.80))
                board("gable_board", x0 + .004, x1 - .004, f0, f1, 3.70, top)
        pole("tie_pole", wobble(at(-2.30, 3.78, sz * 1.94), at(2.30, 3.78, sz * 1.94), 4, .01), .055, 7)
        pole("gable_batten", wobble(at(-1.05, 4.75, sz * 1.93), at(1.05, 4.75, sz * 1.93), 3, .01), .028, 5)
        for x, y, r, z in ((0, 5.59, .06, 2.70), (1.5, 4.36, .055, 2.6), (-1.5, 4.36, .055, 2.6), (2.36, 3.66, .06, 2.3), (-2.36, 3.66, .06, 2.3)):
            pole("timber_end", [at(x, y, sz * 1.7), at(x, y, sz * (z + jit(.02)))], r, 8)
        for sx in (1, -1):
            pole("verge", wobble(at(sx * 2.90, 3.28, sz * 2.40), at(sx * .04, 5.60, sz * 2.76), 4, .01), .045, 6)
    pad(2.5, 2.0)
    tuft_row([((s * 3.2, rng.uniform(-2.4, 2.4), 3.58), (s, 0)) for s in (1, -1) for _ in range(10)])


def slab_board(x, z, wx, wz, y):
    board("guard", x - wx / 2, x + wx / 2, -z - wz / 2, -z + wz / 2, y, y + .06, "x")


def house_long():
    """10 m of grass wall over a plank skirt. Both long sides alike, doors at z -0.5. Ridge along z."""
    S = gable_thatch(3.0, 2.6, 4.8, 5.32, 5.46, .30, 4, 50, 2.45, 2.57)
    bark_ridge(S, 5.46)
    gable_end(S, 4.97, 2.45, .30, ((2.57, 3.42, 0, 0), (3.35, 4.42, .02, .03)), ((0, 4.34, .06, 5.30), (1.35, 3.35, .055, 5.28), (-1.35, 3.35, .055, 5.28), (2.45, 2.54, .06, 5.2), (-2.45, 2.54, .06, 5.2)), 3.78, (5.24, 5.36))
    rafters(S, .30, 11, 4.8, 2.5)
    ropes = Part("lashings", TI)
    for sx in (1, -1):
        for sz in (1, -1):
            post(sx * 2.45, sz * 4.95, .08, -.1, 2.6)
        for z, r in ((-4.02, .065), (-2.38, .065), (1.66, .065), (3.30, .065), (-1.02, .075), (.02, .075)):
            post(sx * 2.46, z, r, -.1, 2.6)
            for y in (.86, 1.73):
                lash_at(ropes, sx * 2.53, y, z, "z")
        for a, b in ((-5.05, -1.02), (.02, 5.05)):
            for y in (.86, 1.73):
                rail((sx * 2.53, y, a), (sx * 2.53, y + jit(.02), b), .03, 5, .015)
        rail((sx * 2.53, 2.25, -5.05), (sx * 2.53, 2.25, 5.05), .03, 8, .015)
        for k in range(4):  # plank skirt
            for a, b in ((-4.98, -2.38), (-2.38, -1.0), (0, 1.66), (1.66, 4.98)):
                off = rng.uniform(0, .012)
                shift(lambda: board("skirt", -b, -a, -.02, .02, -.1 + k * .235, -.1 + (k + 1) * .235 - .006, "x"), sx * (2.47 - off), 0, 0, 1)
        for a, b in ((-4.98, -.98), (-.02, 4.98)):  # grass, two tiers
            x0, x1 = sorted((sx * 2.32, sx * 2.47))
            grass_panel(x0, x1, -b, -a, .78, 1.76, "y")
            x0, x1 = sorted((sx * 2.34, sx * 2.49))
            grass_panel(x0, x1, -b, -a, 1.70, 2.60, "y")
        shift(door, 0, .5, 0, 1 if sx > 0 else 3)
        x0, x1 = sorted((sx * 2.45, sx * 2.505))  # work window
        dark(x0, x1, 1.22, 1.70, -3.88, -2.52)
        for y in (1.22, 1.70):
            rail((sx * 2.52, y, -3.95), (sx * 2.52, y, -2.45), .025, 2, .005, 6)
        for k in range(9):
            z = -3.82 + 1.24 * k / 8 + jit(.02)
            pole("window_stick", [at(sx * 2.515, 1.22, z), at(sx * 2.515, 1.70, z + jit(.02))], .018, 5)
        dark(x0, x1, 1.26, 1.66, 2.23, 2.73)
        for y in (1.26, 1.66):
            rail((sx * 2.52, y, 2.17), (sx * 2.52, y, 2.79), .025, 2, .004, 6)
        shift(lambda: board("shutter", -2.98, -2.44, -.015, .015, 1.23, 1.69), sx * 2.575, 0, 0, 1)
        for z in (2.55, 2.88):
            rope("mat_cord", [at(sx * 2.60, 1.60, z), at(sx * 2.60, 1.72, z), at(sx * 2.56, 1.80, z)], [(sx, 0, 0)] * 3, .03, .012)
        for z, kind in ((-4.6, 0), (1.1, 1), (4.3, 0), (3.0, 2)):  # what hangs to dry under the eave
            hung(sx * 2.66, z, kind)
    for sz in (1, -1):
        post(0, sz * 4.95, .065, -.1, 2.6)
        y0, y1 = sorted((-sz * 4.99, -sz * 4.95))
        for k in range(4):
            for a, b in ((-2.45, 0), (0, 2.45)):
                board("skirt", a, b, y0, y1, -.1 + k * .235, -.1 + (k + 1) * .235 - .006, "x")
        y0, y1 = sorted((-sz * 4.97, -sz * 4.82))
        grass_panel(-2.45, 2.45, y0, y1, .78, 1.76, "x")
        y0, y1 = sorted((-sz * 4.99, -sz * 4.84))
        grass_panel(-2.45, 2.45, y0, y1, 1.70, 2.60, "x")
        for y in (.86, 1.73):
            rail((-2.5, y, sz * 5.03), (2.5, y, sz * 5.03), .03, 4, .015)
            for x in (-2.4, 0, 2.4):
                lash_at(ropes, x, y, sz * 5.03, "x")
    pad(2.5, 5.0)
    tuft_row([((s * 3.0, rng.uniform(-5.2, 5.2), 2.58), (s, 0)) for s in (1, -1) for _ in range(20)])


def hung(x, z, kind):
    """Under an eave, above her head: tied bundles, gourds or a cloth strip."""
    if kind == 0:
        for k in range(3):
            q = at(x, 2.30, z + k * .17)
            straw_roll("mat_roll", [q, q - Vector((0, 0, .2)), q - Vector((0, 0, .42))], .055, 6)
    elif kind == 1:
        for k in range(2):
            lathe("gourd", at(x, 2.0 + .06 * k, z + k * .2), [(.02, 0, None), (.085, .05, None), (.09, .12, None), (.045, .19, None), (.05, .24, None), (.012, .30, None), (.01, .36, None)], (.68, .60, .36), 8)
    else:
        a = at(x, 2.34, z)
        sheet([a + Vector((0, k * .1 - .15, 0)) for k in range(4)], (0, 0, -.45), [tint(PLAIN)], .4, 4)


def market_tower():
    """The measuring booth below, the drum above. Front +z, ridge along x."""
    for x in (-1.38, 1.38):
        for z in (-1.38, 1.38):
            pole("post", wobble(at(x, -.1, z), at(x, 6.0, z), 4, .02), .12, 8, .2)
        post(x * 1.02, 0, .085, -.1, 3.8)
    split_wall((-1.4, -1.4), (-.8, -1.4), -.1, 2.12)
    split_wall((.8, -1.4), (1.4, -1.4), -.1, 2.12)
    split_wall((-.8, -1.4), (.8, -1.4), -.1, .80)
    split_wall((1.4, -1.4), (1.4, 1.4), -.1, 2.12)
    split_wall((1.4, 1.4), (-1.4, 1.4), -.1, 2.12)
    split_wall((-1.4, 1.4), (-1.4, -1.4), -.1, 2.12)
    dark(-.78, .78, .78, 2.1, .84, .90)
    for x in (-.8, .8):
        post(x, 1.41, .075, -.1, 2.12)
    board("bench", -.73, .73, -1.48, -.90, .74, .80, "x", band=small.DOOR_BAND)
    ropes = Part("lashings", TI)
    for y in (.55, 1.30, 2.09):
        for sx in (1, -1):
            rail((sx * 1.47, y, -1.5), (sx * 1.47, y, 1.5), .03, 3)
            for z in (-1.38, 1.38):
                lash_at(ropes, sx * 1.49, y, z, "z")
        rail((-1.5, y, -1.47), (1.5, y, -1.47), .03, 3)
        if y > 2:
            rail((-1.5, y, 1.50), (1.5, y, 1.50), .03, 3)
        else:
            for sx in (1, -1):
                rail((sx * 1.5, y, 1.47), (sx * .8, y, 1.47), .03, 2)
    # the measures
    pole("beam", [at(-.60, 1.90, 1.2), at(0, 1.90, 1.2)], .02, 6)
    for x in (-.56, -.04):
        dish(at(x, 1.46, 1.2), .18, .05)
        pole("hair", [at(x, 1.5, 1.2), at(x, 1.9, 1.2)], .006, 4)
    tub(at(.14, .80, 1.15), .34, .28, GRAIN, .06)
    tub(at(.52, .80, 1.15), .34, .28, GRAIN, .02)
    for k in range(5):
        lathe("stone", at(-.62 + .09 * k, .80, 1.35), [(.028, 0, None), (.028, .04 + .012 * k, None)], (.42, .42, .40), 8)
    shift(door, 0, -1.08, 0, 2)
    # gallery
    for x in (-1.25, 0, 1.25):
        pole("beam", wobble(at(x, 3.74, -1.95), at(x, 3.74, 1.95), 3, .01), .08, 8)
    for k in range(13):
        z = -1.90 + 3.8 * k / 13
        board("deck", -1.80 + jit(.03), 1.80 + jit(.03), -z - .28, -z, 3.82, 3.88 + jit(.005), "x", band=small.DOOR_BAND if k % 3 else None)
    for x in (-1.72, 0, 1.72):
        for z in (-1.82, 1.82):
            post(x, z, .035, 3.8, 4.72)
    for x in (-1.72, 1.72):
        post(x, 0, .035, 3.8, 4.72)
        for y in (4.25, 4.68):
            rail((x, y, -1.9), (x, y, 1.9), .03, 3)
        grass_panel(x - .02, x + .02, -1.2, 1.2, 3.92, 4.62, "y")
    for y in (4.25, 4.68):
        for z in (-1.82, 1.82):
            rail((-1.8, y, z), (1.8, y, z), .03, 3)
    grass_panel(-1.2, 1.2, -1.86, -1.82, 3.92, 4.62, "x")
    lathe_x((0, 5.15, .40), [(.14, -.30), (.19, -.2), (.21, 0), (.19, .2), (.14, .30)], (.40, .24, .14), PLAIN)
    for x in (-.2, .2):
        pole("hair", [at(x, 5.3, .4), at(x, 5.95, .4)], .012, 4)
    for z in (-1.38, 1.38):
        pole("beam", wobble(at(-2.05, 6.06, z), at(2.05, 6.06, z), 3, .01), .075, 8)
    for x in (-1.38, 1.38):
        pole("beam", wobble(at(x, 5.95, -1.65), at(x, 5.95, 1.65), 3, .01), .06, 8)
        for z in (1, -1):  # crossed braces
            pole("brace", wobble(at(x * 1.02, 2.15, -1.3 * z), at(x * 1.02, 3.65, 1.3 * z), 3, .01), .04, 6)
    for z in (-1.42, 1.42):
        for s in (1, -1):
            pole("brace", wobble(at(-1.3 * s, 2.15, z), at(1.3 * s, 3.65, z), 3, .01), .04, 6)

    def roof():
        S = gable_thatch(2.10, 5.90, 7.80, 2.15, 2.55, .30, 4, 22, 1.2, 6.2)
        bark_ridge(S, 2.54)
        for sy in (1, -1):
            out = [(-1.3, 6.12), (1.3, 6.12), (0, 7.36)]
            u0 = rng.uniform(0, 4)
            Part("gable_grass", TH).loft([[(x, sy * y, z) for x, z in out] for y in (1.30, 1.42)], lambda k, i, j: (u0 + out[j % 3][0], band_v("gable", .6 + .17 * k)),
                                         lambda _e, _i, co: (u0 + co.x, band_v("gable", 7.5 - co.z)))
            pole("tie_pole", [(-1.4, sy * 1.46, 6.14), (1.4, sy * 1.46, 6.14)], .045, 6)
            turn = [(0, sy * (2.30 + .25 + .25 * math.cos(t) * (1 - t / 16)), 8.24 + .25 * math.sin(t) * (1 - t / 16)) for t in [-2.2 + k * .55 for k in range(14)]]
            pole("curl", turn, .045, 6)
    shift(roof, turn=1)
    a = at(1.0, 4.62, 1.88)
    sheet([a + Vector((k * .1, 0, 0)) for k in range(4)], (0, 0, -2.3), [PLAIN], .7, 9)
    pad(1.5, 1.5)


def lathe_x(c, rows, col, ends):
    """A barrel lying along x, its skins in another colour."""
    first = len(parts)
    lathe("drum", (0, 0, 0), [(rows[0][0], rows[0][1], ends)] + [(r, h, None) for r, h in rows] + [(rows[-1][0], rows[-1][1] + .001, ends)], col, 12)
    for p in parts[first:]:
        p.verts = [at(c[0] + v.z, c[1] + v.y, c[2] + v.x) for v in p.verts]


def stall(left, right, cloth=False):
    """A plank bed under a reed awning; front +x, 3 m along z. `left`, `right` = goods at z -0.72 and +0.72."""
    ropes = Part("lashings", TI)
    for x in (-.9, .9):
        for z in (-1.4, 1.4):
            post(x, z, .055, -.1, 2.36, .18, .025)
            for y in (.42, 2.38):
                lash_at(ropes, x + math.copysign(.05, x), y, z, "z")
        rail((x, 2.40, -1.58 + jit(.05)), (x, 2.40, 1.58 + jit(.05)), .04, 3, .012, 6)
    for z in (-1.35, -.45, .45, 1.35):
        rail((-.95, 2.47, z), (1.07, 2.45, z), .03, 3, .01, 6)
    # awning: a woven mat with a ragged lip
    rows, n = [], 12
    for x, y in ((-.52, 2.56), (0, 2.545), (.55, 2.53), (1.06, 2.50), (1.10, 2.36)):
        rows.append([(x + jit(.015), -(-1.54 + 3.08 * k / n), y - (.05 * abs(math.sin(3.4 * k / n * math.pi)) if x < 1 else 0) + (jit(.03) if x > 1.07 else 0)) for k in range(n + 1)])
    ring = [r + [(x, y, z - .03) for x, y, z in reversed(r)] for r in rows]
    us = [0, .52, 1.07, 1.3, 1.36]
    Part("awning", TH).loft(ring, lambda k, _i, j: (.24 * (j if j <= n else 2 * n + 1 - j), band_v("gable", us[k])), lambda _e, _i, co: (co.y, band_v("cut", .1)))
    tuft_row([((1.10, -1.5 + 3 * k / 11, 2.36), (1, 0)) for k in range(12)])
    for k in range(5):
        x0 = -.90 + .372 * k
        shift(lambda: board("bed", -1.5 + jit(.04), 1.5 + jit(.04), -.18, .18, .45, .50 - rng.uniform(0, .008), "x", band=small.DOOR_BAND if k in (1, 3) else None), x0 + .186, 0, 0, 1)
    for z in (-1.34, 0, 1.34):
        pole("beam", [at(-.95, .40, z), at(.95, .40, z)], .05, 7)
    for x in (-.85, .85):
        pole("post", [at(x, -.05, 0), at(x, .35, 0)], .07, 7)
    grass_panel(.96, .98, -.35, 1.40, .04, .47, "y")
    slab("mat", -.85, 0, .50, .53, -1.3, 1.3, (.60, .50, .30))
    rail((.80, 2.16, -1.45), (.80, 2.16, 1.45), .03, 3, .008, 6)
    tub(at(.75, .5, 0), .34, .28, GRAIN, .03)
    left(-.72)
    right(.72)
    if cloth:  # the tower's measure: one stick is one cloth-width
        board("measure", .93, .96, -1.42, -1.39, 1.10, 1.40)
    for x in (-.9, .9):
        for z in (-1.4, 1.4):
            lathe("collar", at(x, -.03, z), [(.14, 0, None), (.10, .05, None), (.06, .07, None)], (.25, .19, .13), 8)


def g_jars(c):
    for k in range(3):
        ring_of_rope(at(.45 + .1 * (k % 2), .53, c - .46 + .46 * k), .13, .03)
        jar(at(.45 + .1 * (k % 2), .53, c - .46 + .46 * k), .42, rng.uniform(.46, .52))
    for k in range(3):
        jar(at(.80, .50, c - .5 + .4 * k + jit(.04)), .18, .20)


def g_bowls(c):
    for z in (-.4, -.15):
        for k in range(5):
            bowl(at(.55, .50 + .06 * k, c + z), .19, .09)
    for k in range(4):
        dish(at(.78, .50, c - .5 + .28 * k), .18, .14)
    for k in range(2):
        jar(at(.35, .5, c + .2 + .22 * k), .20, .24)


def g_rolls(c):
    n = 0
    for row in range(4):
        for k in range(4 - row):
            z = c - .42 + .28 * k + .14 * row
            q0, q1 = at(.28, .57 + .125 * row, z), at(.86, .57 + .125 * row, z)
            col = tint((RED, PLAIN, PLAIN, RED, PLAIN, RED, PLAIN, PLAIN, RED, PLAIN)[n % 10])
            n += 1
            p = Part("roll", GOODS)
            p.col = []
            rings = []
            for q in (q0, q1):
                rings.append([p.v(*(q + Vector((0, math.cos(TAU * i / 10), math.sin(TAU * i / 10))) * .068)) for i in range(10)])
                p.col += [(*col, 0)] * 10
            for i in range(10):
                p.faces.append(((rings[0][i], rings[0][(i + 1) % 10], rings[1][(i + 1) % 10], rings[1][i]), ((0, 0),) * 4))
            p.faces += [(tuple(reversed(rings[0])), ((0, 0),) * 10), (tuple(rings[1]), ((0, 0),) * 10)]


def g_strips(c):
    strips(at(.80, 2.13, c - .62), at(.80, 2.13, c + .62), 5, .22, .98, (RED, PLAIN, RED, PLAIN, RED), .5)


def g_grain(c):
    for k, f in enumerate((GRAIN, (.55, .32, .18), GRAIN)):
        tub(at(.42 + .16 * (k % 2), .50, c - .45 + .45 * k), .42, .30, f, .12)


def g_fish(c):
    for k in range(8):
        q = at(.80, 2.02, c - .55 + .155 * k)
        lump("fish", q + Vector((0, 0, -.05)), (.016, .035, .12), FISH)
        pole("hair", [q + Vector((0, 0, .02)), q + Vector((0, 0, .14))], .005, 4)
    tub(at(.55, .50, c), .60, .14)
    for k in range(9):
        lump("root", at(.55 + jit(.18), .62, c + jit(.2)), (.03, .03, .09), (.80, .74, .62) if k % 2 else GREENS)


def g_meat(c):
    for k in range(3):
        q = at(.80, 1.82, c - .42 + .42 * k)
        lump("meat", q, (.075, .14, .24), MEAT)
        lump("fat", q + Vector((.03, 0, .13)), (.055, .10, .07), (.74, .62, .50))
        pole("hook", [q + Vector((0, 0, .2)), q + Vector((0, 0, .36))], .012, 5)


def g_block(c):
    pole("block", [at(.5, .5, c), at(.5, .86, c)], .21, 12)
    lump("meat", at(.52, .92, c + .03), (.12, .15, .06), MEAT)
    board("blade", .36, .60, -c + .05, -c + .055, .88, .95, "x")
    tub(at(.75, .5, c + .45), .34, .22)


def g_salt(c):
    slab("tray", .30, .90, .50, .56, c - .55, c - .02, (.5, .38, .24))
    for a in range(3):
        for b in range(4):
            bowl(at(.39 + .18 * a, .55, c - .49 + .13 * b), .09, .10, (.80, .74, .64))
    lathe("salt", at(.55, .50, c + .34), [(.28, 0, None), (.20, .09, None), (.10, .19, None), (.02, .25, None)], SALT, 12)


def g_trays(c):
    for k in range(3):
        q = at(.86, 1.78, c - .44 + .44 * k)
        first = len(parts)
        tub((0, 0, 0), .40, .08, None)
        for p in parts[first:]:
            p.verts = [q + Vector((v.z, v.x, v.y)) for v in p.verts]
    for k in range(4):
        tub(at(.5, .50 + .10 * k, c - .2), .40 - .02 * k, .24, None)
    tub(at(.6, .5, c + .38), .30, .34, None)


def g_mats(c):
    for k in range(4):
        q = at(.35 + .14 * (k % 2), .5, c - .4 + .26 * k)
        straw_roll("mat_roll", [q, q + Vector((.02, 0, .45)), q + Vector((.03, 0, .9 + jit(.06)))], .08, 8)
    for k in range(3):
        ring_of_rope(at(.72, .53 + .045 * k, c + .38), .13, .028)


def g_tools(c):
    for k in range(6):
        z = c - .5 + .2 * k
        n = rng.uniform(1.4, 1.52)
        pole("handle", wobble(at(.45, .5, z), at(.78, .5 + n, z + jit(.04)), 2, .01), .018, 6)
        q = at(.45, .52, z)
        slab("spade", .41, .47, .5, .74, z - .055, z + .055, (.44, .30, .18))
        slab("edge", .40, .48, .5, .54, z - .06, z + .06, IRON)


def g_mend(c):
    for k in range(3):
        jar(at(.5, .5, c - .4 + .34 * k), .28, .32)
        ring_of_rope(at(.5, .66, c - .4 + .34 * k), .138, .012)
    slab("trough", .72, .90, .5, .58, c - .1, c + .35, (.36, .25, .16))


def vine_wrapped_pole(a, b, r, taper=.3, n=6, w=.05):
    pole("sweep", wobble(at(*a), at(*b), n, w), r, 9, taper)


def well_market():
    """The nodding pole: a long pole on a forked post, a boulder on its low end, its tip above the well at the middle."""
    kerb(.62, .72)
    # fork post beside the well, away from the street
    pole("post", wobble(at(2.6, -.2, -.6), at(2.6, 3.7, -.6), 4, .03), .15, 9, .15)
    pole("post", [at(2.6, 3.5, -.6), at(2.58, 3.9, -.42), at(2.58, 4.35, -.32)], .08, 7, .2)
    pole("post", [at(2.6, 3.5, -.6), at(2.62, 3.9, -.78), at(2.62, 4.4, -.88)], .08, 7, .2)
    pole("axle", [at(2.6, 4.05, -.98), at(2.6, 4.05, -.22)], .045, 7)
    # the well's mark: 8.4 m high at its tip
    vine_wrapped_pole((4.5, 1.05, -.6), (.15, 8.45, -.15), .15, .62, 8, .04)
    lump("boulder", at(4.45, 1.05, -.6), (.36, .36, .30), (.40, .40, .37))
    for d in (-.12, .12):
        ring_of_rope(at(4.45 + d, 1.05, -.6), .33, .03, "x")
    pts = line(at(.15, 8.4, -.15), at(.05, 1.15, 0), 0, .018, .25, 14)
    del pts
    tub(at(.05, .80, 0), .30, .30, WATER, 0, (.40, .28, .17))
    a = at(.55, 7.9, -.18)
    sheet([a + Vector((k * .12, 0, .1 * -k)) for k in range(4)], (0, 0, -1.5), [RED], 1.6, 8)
    a = at(1.2, 6.95, -.24)
    sheet([a + Vector((k * .12, 0, .1 * -k)) for k in range(4)], (0, 0, -1.1), [tint(RED)], 1.3, 7)
    # ten jars queue
    for k in range(10):
        f = 2.2 + .22 * k
        w = rng.uniform(.24, .40)
        jar(at(math.cos(f) * (1.45 + .05 * k), 0, math.sin(f) * (1.45 + .05 * k)), w, w * 1.25)


def kerb(half, top):
    """A square well rim of split boards with corner posts, dark water inside."""
    for sx, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        post(sx * half, sz * half, .075, -.1, top + .18, .1, .01)
    for k in range(3):
        y0, y1 = -.1 + k * (top + .1) / 3, -.1 + (k + 1) * (top + .1) / 3 - .01
        band = small.DOOR_BAND if k == 2 else None
        for s in (1, -1):
            f0, f1 = sorted((s * (half + .02), s * (half - .03)))
            board("kerb", -half - .12, half + .12, f0, f1, y0, y1, "x", band=band if s < 0 else None)
            shift(lambda: board("kerb", -half - .12, half + .12, -.025, .025, y0 + .02, y1 + .01, "x"), s * half, 0, 0, 1)
    slab("water", -half + .04, half - .04, .30, .34, -half + .04, half - .04, WATER)
    p = Part("earth", TI)
    n = 14
    inner = [p.v(math.cos(TAU * k / n) * half * 1.35, math.sin(TAU * k / n) * half * 1.35, .06) for k in range(n)]
    outer = [p.v(math.cos(TAU * k / n) * (half + 1.0 + jit(.12)), math.sin(TAU * k / n) * (half + 1.0 + jit(.12)), -.03) for k in range(n)]
    low = [p.v(p.verts[i].x, p.verts[i].y, -.12) for i in outer]
    low2 = [p.v(p.verts[i].x, p.verts[i].y, -.12) for i in inner]
    for k in range(n):
        j = (k + 1) % n
        for a, b, v in ((inner, outer, (0, .33)), (outer, low, (.33, .3)), (low, low2, (.3, 0)), (low2, inner, (0, .05))):
            p.faces.append(((a[k], a[j], b[j], b[k]), ((k * .5, band_v("earth", v[0])), (k * .5 + .5, band_v("earth", v[0])), (k * .5 + .5, band_v("earth", v[1])), (k * .5, band_v("earth", v[1])))))


def lean_to(w, d, back, front, kind):
    """A patched-together shed: door and high side to the front (+z), its roof the solid slope of the scene. `kind` = the roof:
    "boards" held down by stones, "straw", or "bark"."""
    hx, hz = w / 2, d / 2

    def top(z):
        return back + (front - back) * (z + hz) / d

    low = .13 if kind == "straw" else .09
    split_wall((-hx, -hz), (-.95, -hz), -.1, top(hz) - low, rough=.03, lean=.012)
    split_wall((-.05, -hz), (hx, -hz), -.1, top(hz) - low, rough=.03, lean=.012)
    split_wall((-.95, -hz), (-.05, -hz), 1.52, top(hz) - low, rough=.02)
    split_wall((hx, hz), (-hx, hz), -.1, top(-hz) - low, rough=.06, lean=.012)
    n = round(d / .4)
    for k in range(n):  # sides follow the slope, a few boards at a time
        a, b = -hz + d * k / n, -hz + d * (k + 1) / n
        split_wall((hx, -b), (hx, -a), -.1, top(a) - low, rough=.03, lean=.01)
        split_wall((-hx, -a), (-hx, -b), -.1, top(a) - low, rough=.03, lean=.01)
    dark(-.93, -.07, 0, 1.5, hz - .10, hz - .06)
    for k in range(4):  # the door, a little open at the foot
        x = -.92 + .21 * k
        board("door_board", x, x + .2, -hz - .015, -hz + .03, .06 + rng.uniform(0, .05), 1.47 - rng.uniform(0, .04), band=small.DOOR_BAND if k != 2 else None)
    for y in (.35, 1.18):
        board("door_batten", -.92, -.08, -hz - .045, -hz - .012, y - .035, y + .035, "x")
    pole("lintel", wobble(at(-1.1, 1.54, hz + .03), at(.1, 1.54, hz + .03), 2, .01), .05, 7)
    ropes = Part("lashings", TI)
    for x in (-hx, hx):
        post(x, hz, .065, -.1, top(hz) - .05, .1, .015)
        post(x, -hz, .06, -.1, top(-hz) - .05, .1, .015)
        lash_at(ropes, x, top(hz) - .22, hz + .06, "x")
    rail((.05, .95, hz + .03), (hx + .06, .92, hz + .03), .028, 3)
    for s in (1, -1):
        rail((s * (hx + .03), .88, -hz), (s * (hx + .03), .98, hz), .028, 3)
    m = 4 if w > 3.5 else 3  # rafters show under the eave
    for k in range(m + 1):
        x = -hx + .12 + (w - .24) * k / m
        pole("rafter", wobble(at(x, top(-hz - .2) - .10, -hz - .2), at(x, top(hz + .24) - .10, hz + .24), 3, .01), .04, 6)
    over = .16

    def skin(x0, x1, z0, z1, up, thick, slot, band, name="roof_board", steps=1, sagged=0.0):
        p, u0, v0 = Part(name, slot), rng.uniform(0, 4), rng.uniform(0, .1)
        rings = []
        for k in range(steps + 1):
            z = z0 + (z1 - z0) * k / steps
            y = top(z) + up - sagged * math.sin(math.pi * k / steps)
            rings.append([tuple(at(x0, y, z)), tuple(at(x1, y, z)), tuple(at(x1, y - thick, z)), tuple(at(x0, y - thick, z))])
        long = (z1 - z0) / steps
        across = [0, x1 - x0, x1 - x0 + thick, 2 * (x1 - x0) + thick, 2 * (x1 - x0) + 2 * thick]
        if slot == TH:
            p.loft(rings, lambda k, _i, j: (u0 + across[j], band_v(band, long * (steps - k))), lambda _e, _i, co: (co.x, band_v("cut", .05)))
        else:
            p.loft(rings, lambda k, _i, j: (u0 + long * k, band_v(band, v0 + min(across[j], .2))), lambda _e, _i, co: (co.x, band_v(band, v0)))

    if kind == "straw":
        rows = 4
        for r in range(rows):  # courses from the low back to the high front, each lying on the one below it
            a, b = -hz - .28 + (d + .56) * r / rows, -hz - .28 + (d + .56) * (r + 1) / rows + .10
            n = 5
            for k in range(n):
                x0 = -hx - over + (w + 2 * over) * k / n
                skin(x0 - .01, x0 + (w + 2 * over) / n + .01, a + jit(.03), min(b, hz + .30), .05 + jit(.012), .14, TH, "field_a" if (r + k) % 3 else "field_b", "roof_straw", 2)
        for z in (-hz + .3, 0, hz - .3):
            rail((-hx - .2, top(z) + .09, z), (hx + .2, top(z) + .09, z), .035, 5, .015)
    else:
        bark = kind == "bark"
        n = round(w / (.44 if bark else .24))
        for k in range(n):
            x0 = -hx - over + (w + 2 * over) * k / n
            x1 = x0 + (w + 2 * over) / n
            up = .02 + (.028 if k % 2 else 0) + jit(.006)
            split = jit(.4)
            band = "bark" if bark else "board%d" % rng.randrange(small.WALL_BANDS)
            skin(x0 - .03, x1 + .03, -hz - .22 + jit(.07), split + .1, up, .03, TI, band)
            skin(x0 - .03, x1 + .03, split, hz + .26 + jit(.07), up + .025, .03, TI, band)
        for z in (-hz + .35, hz - .35):
            rail((-hx - .25, top(z) + .11, z), (hx + .25, top(z) + .11, z), .04, 5, .02)
        for k in range(5 if w > 3.5 else 3):
            x, z = -hx + w * (k + .5 + jit(.25)) / (5 if w > 3.5 else 3), (-hz + .5) if k % 2 else (hz - .5)
            lump("stone", at(x, top(z) + .14, z), (.15 + jit(.03), .12, .09), (.40, .40, .37))
        if not bark:  # a straw mat over the leak
            skin(.2, 1.2, -hz + .55, hz - .75, .085, .03, TH, "gable", "patch", 3)


# --- fence, corner, lamp, firewood, crate

def palisade_run_4m():
    for k in range(16):
        x0 = -2.02 + 4.04 * k / 16
        w = 4.04 / 16
        z = -.03 * (x0 + w / 2) + jit(.012)
        top = rng.uniform(2.94, 3.08)
        p = Part("fence_board", TI)
        band, u0 = "board%d" % rng.randrange(small.WALL_BANDS), rng.uniform(0, 4)
        tip = w * rng.uniform(.35, .65)
        outline = [(x0 + .003, -.1), (x0 + w - .003, -.1), (x0 + w - .003, top - rng.uniform(.14, .2)), (x0 + tip, top), (x0 + .003, top - rng.uniform(.14, .2))]
        p.loft([[(x, -z + d, y) for x, y in outline] for d in (-.035, .035)], lambda i, _e, j, o=outline, u0=u0, band=band: (u0 + o[j % 5][1], band_v(band, .02 + .05 * i)),
               lambda _e, _i, co, x0=x0, u0=u0, band=band: (u0 + co.z, band_v(band, co.x - x0)))
    ropes = Part("lashings", TI)
    for x, top in ((-1.33, 3.20), (0, 3.32), (1.33, 3.24)):
        post(x, -.03 * x, .085, -.1, top)
        for s in (1, -1):
            for y in (.80, 2.62):
                lash_at(ropes, x, y, -.03 * x + s * .13, "x")
    for s in (1, -1):
        rail((-1.98, 2.58, .06 + s * .09), (1.98, 2.66, -.06 + s * .09), .055, 4, .015, 7)
        rail((-1.98, .76, .06 + s * .095), (1.98, .84, -.06 + s * .095), .035, 4, .015, 6)


def palisade_corner():
    pole("trunk", [at(0, -.15, 0), at(.02, 1.6, .01), at(0, 3.42, 0)], .30, 12, .13)
    pole("trunk", [at(0, 3.40, 0), at(0, 3.54, 0)], .21, 12)
    pole("trunk", [at(0, 3.52, 0), at(0, 3.80, 0)], .27, 12, .05)
    for y in (.8, 2.62, 3.46):
        ring_of_rope(at(0, y, 0), .285 if y < 3 else .22, .025)


def lantern_post():
    """An iron cage of embers under a small bark roof; the light itself is the scene's."""
    post(0, 0, .085, -.1, 2.75, .15, .03)
    pole("arm", wobble(at(0, 2.35, 0), at(0, 2.80, .10), 2, .01), .035, 6)
    lathe("lamp", at(0, 2.52, 0), [(.07, 0, None), (.16, .04, None), (.17, .10, None), (.15, .11, None)], IRON, 10)
    for k in range(6):
        f = TAU * k / 6
        pole("cage", [at(.15 * math.cos(f), 2.60, .15 * math.sin(f)), at(.17 * math.cos(f), 2.90, .17 * math.sin(f))], .012, 4)
    for s in (1, -1):
        p = Part("bark", TI)
        q = [at(0, 3.12, -.32), at(0, 3.12, .32), at(s * .34, 2.92, .34), at(s * .34, 2.92, -.34)]
        p.loft([[tuple(v) for v in q], [tuple(v - Vector((0, 0, .03))) for v in q]], lambda i, _e, j: (.3 * j, band_v("bark", .1 + .1 * i)), lambda _e, i, _co: (.3 * i, band_v("bark", .1 * i)))
    ring_of_rope(at(0, 2.42, 0), .09, .02)
    for k in range(7):
        lump("ember", at(jit(.08), 2.60 + jit(.02), jit(.08)), (.05, .05, .04), (1.0, .36, .08))
        parts[-1].col = [(*c[:3], 1.0) for c in parts[-1].col]


def firewood(steps):
    """Stacked split logs; `steps` = (z0, z1, height)."""
    for z0, z1, h in steps:
        rows = max(1, round(h / .125))
        for r in range(rows):
            n = max(1, round((z1 - z0) / .135))
            for k in range(n):
                z = z0 + (z1 - z0) * (k + .5) / n + (.03 if r % 2 else -.03) * (0 < k < n - 1)
                y = h * (r + .5) / rows
                a = .45 + jit(.03)
                pole("log", [at(-a, y, z), at(a, y, z)], rng.uniform(.060, .070), 6)
    for z0, z1, h in steps:
        for z in (z0 + .03, z1 - .03):
            post(0, z, .03, -.05, h, .1, .01)


def crate_1m():
    """A tied load: a wicker chest on its carrying poles."""
    for s in (1, -1):
        f0, f1 = sorted((s * .47, s * .42))
        for k in range(4):
            board("crate", -.48, .48, f0, f1, .04 + .235 * k, .04 + .235 * (k + 1) - .012, "x")
            shift(lambda: board("crate", -.44, .44, -.02, .02, .04 + .235 * k, .04 + .235 * (k + 1) - .012, "x"), s * .455, 0, 0, 1)
        for t in (1, -1):
            board("crate_post", s * .46 - .035, s * .46 + .035, t * .46 - .035, t * .46 + .035, 0, 1.0, band=small.DOOR_BAND)
    for k in range(4):
        board("lid", -.48, .48, -.48 + .24 * k, -.48 + .24 * (k + 1) - .008, .95, .995, "x")
    for z in (-.22, .22):
        p = [at(-.505, .02, z), at(-.505, 1.0, z), at(.505, 1.0, z), at(.505, .02, z)]
        rope("tie", [p[0], p[0].lerp(p[1], .5), p[1]], [(-1, 0, 0)] * 3, .04, .018)
        rope("tie", [p[1], p[1].lerp(p[2], .5), p[2]], [(0, 0, 1)] * 3, .04, .018)
        rope("tie", [p[2], p[2].lerp(p[3], .5), p[3]], [(1, 0, 0)] * 3, .04, .018)


# --- over the street

def cloth_line(span, cols, wide, drop, sag, t0=.1, t1=.9):
    """Cloth on a slack rope between two ridges: along x, its ends at the origin's height; the cloth hangs from t0 to t1 of it."""
    pts = line((-span / 2, 0, 0), (span / 2, 0, 0), sag, .016, .3, 12)
    n = len(cols)
    for i, c in enumerate(cols):
        t = t0 + (t1 - t0) * (i + .5) / n
        k = t * 12
        a = pts[int(k)].lerp(pts[min(12, int(k) + 1)], k - int(k))
        sheet([a + Vector((wide * q, 0, 0)) for q in (-.5, -.25, 0, .25, .5)], (0, 0, -drop * rng.uniform(.8, 1.15)), [tint(c)], 1.0, 8)


def awning_cloth():
    """A great cloth slung across the market on four poles that stand in the eaves: 8.5 m wide, 3.4 m along the street. The origin is
    4.7 m above the ground; the cloth sags to 3.9."""
    a, b = (-4.0, 0, 0), (4.0, 0, .25)
    cols = [(.47, .10, .075), (.50, .11, .08), (.60, .24, .16), (.46, .10, .075)]  # sun-bleached, one strip newer
    n = 9
    sheet([Vector((a[0], -1.7 + 3.4 * k / n, 0)) for k in range(n + 1)], (b[0] - a[0], 0, b[2]), cols, .55, 12, .55, .02, 1)
    for y in (-1.7, 1.7):
        for s, z in ((-1, 0), (1, .25)):
            line((s * 4.25, y * 1.03, z + .05), (s * 4.0, y, z), .01, .012, 0)
            pole("post", wobble((s * 4.25, y * 1.03, -2.4), (s * 4.25, y * 1.03, z + .25), 3, .03), .05, 7, .2)


def rope_dried():
    """Drying radish leaves, fish and gourds on a rope between two roofs, 6 m."""
    pts = line((-3, 0, 0), (3, 0, 0), .4, .014, .25, 12)
    for k in range(1, 12):
        q = pts[k]
        if k % 3 == 0:
            lathe("gourd", q - Vector((0, 0, .36)), [(.02, 0, None), (.09, .05, None), (.095, .12, None), (.045, .19, None), (.05, .24, None), (.012, .30, None), (.01, .36, None)], (.70, .62, .38), 8)
        else:
            straw_roll("mat_roll", [q, q - Vector((0, 0, .22)), q - Vector((0, 0, rng.uniform(.4, .55)))], .05, 6)


def hearth_smoke():
    """One strip that land_smoke.gdshader turns to the camera; the copy's scale is its size (0.1 = 9 m high)."""
    p = Part("smoke", SMOKE)
    p.open = True
    ids = [[p.v(-.5 + x, 0, k / 12) for x in (0, 1)] for k in range(13)]
    for k in range(12):
        p.faces.append(((ids[k][0], ids[k][1], ids[k + 1][1], ids[k + 1][0]), tuple((x * small.SHEET, (1 - y) * small.SHEET) for x, y in ((0, k / 12), (1, k / 12), (1, (k + 1) / 12), (0, (k + 1) / 12)))))


def mess(kind):
    """What gathers against a wall (at the back, z = 0), under 0.9 m high except what leans."""
    if kind == "jars":
        for x, z, w in ((-.55, .28, .46), (-.05, .25, .36), (-.28, .62, .28), (.36, .30, .42)):
            jar(at(x, 0, z), w, w * 1.25)
        q = at(.62, .16, .72)  # one lies on its side, broken
        first = len(parts)
        jar((0, 0, 0), .32, .40)
        for p in parts[first:]:
            p.verts = [q + Vector((v.z - .2, v.x * .9, v.y)) for v in p.verts]
        bowl(at(.05, 0, .86), .20, .09)
    elif kind == "baskets":
        for x, z, w, h, f in ((-.5, .3, .5, .34, None), (.05, .28, .44, .30, GREENS), (.5, .34, .38, .40, None), (.12, .75, .36, .2, GRAIN)):
            tub(at(x, 0, z), w, h, f, .06 if f else 0)
        tub(at(-.5, .30, .3), .44, .26)
        for k in range(2):
            q = at(.82 + .16 * k, 0, .30)
            straw_roll("mat_roll", [q, q + Vector((0, .08, .5)), q + Vector((.02, .16, 1.0 + jit(.1)))], .07, 8)
    else:
        for k in range(6):
            x = -.6 + .2 * k + jit(.05)
            pole("handle", wobble(at(x, 0, .5 + jit(.1)), at(x + jit(.25), 1.9 + jit(.25), .06), 3, .015), .025, 6)
        for k in range(9):
            pole("log", [at(-.7 + jit(.1), .07 + .12 * (k // 4), .60 + .13 * (k % 4) + .06 * (k // 4)), at(.5 + jit(.1), .07 + .12 * (k // 4), .60 + .13 * (k % 4) + .06 * (k // 4))], .055, 6)
        tub(at(.85, 0, .35), .42, .28)


PIECES = {
    "mess_jars": lambda: mess("jars"), "mess_baskets": lambda: mess("baskets"), "mess_poles": lambda: mess("poles"),
    "lean_to_4x3": lambda: lean_to(4, 3, 1.6137, 2.3063, "boards"), "lean_to_3x4": lambda: lean_to(3, 4, 1.5483, 2.4717, "straw"),
    "shed_low_3x2": lambda: lean_to(3, 2, 1.5791, 2.0409, "bark"),
    "hearth_smoke": hearth_smoke,
    "storehouse": storehouse, "house_long": house_long, "market_tower": market_tower, "well_market": well_market,
    "palisade_run_4m": palisade_run_4m, "palisade_corner": palisade_corner, "lantern_post": lantern_post, "crate_1m": crate_1m,
    "firewood_steps": lambda: firewood([(0, .9, .8), (-.9, 0, 1.6)]),
    "stall_pots": lambda: stall(g_jars, g_bowls), "stall_cloth": lambda: stall(g_rolls, g_strips, True), "stall_food": lambda: stall(g_grain, g_fish),
    "stall_meat": lambda: stall(g_meat, g_block), "stall_salt": lambda: stall(g_salt, g_grain), "stall_baskets": lambda: stall(g_trays, g_mats),
    "stall_tools": lambda: stall(g_tools, g_mend),
    "cloth_line_red": lambda: cloth_line(13.2, [RED, RED, PLAIN, RED, RED], .80, .95, .55, .47, .82),
    "cloth_line_plain": lambda: cloth_line(6.0, [PLAIN, YELLOW, PLAIN, PLAIN], .55, .95, .35), "rope_dried": rope_dried, "awning_cloth": awning_cloth,
}


def main():
    os.makedirs(OUT, exist_ok=True)
    unknown = [w for w in WANTED if w not in PIECES]
    if unknown:
        sys.exit("no such piece: %s (have %s)" % (unknown, sorted(PIECES)))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    broken = []
    for i, name in enumerate(PIECES):
        if WANTED and name not in WANTED:
            continue
        parts.clear()
        rng.seed(2700 + i)
        PIECES[name]()
        if finish(name, OUT)[1]:
            broken.append(name)
    if broken:
        sys.exit("PIECES with open parts: %s" % broken)


main()
