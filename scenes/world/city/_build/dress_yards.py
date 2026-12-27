"""Standing at the foot of walls. See dress_kit.py for the axes.
    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/city/_build/dress_yards.py [piece ...] [out=<folder>]"""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dress_kit import *  # noqa: E402,F403


def props():
    """The wall leans, so three poles hold it: wedge stones at their feet, a cross pole tied high."""
    for x, y, r, d in ((-.62, 2.22, .065, .10), (.05, 2.28, .075, -.06), (.70, 2.12, .06, .14)):
        pole("prop", wobble(at(x + d, -.08, .36 - r * .3), at(x, y, .10), 3, .02), r, 6, .15)
        stone(x + d, .05, .34, .10)
    bar((-.95, 1.86, .19), (.98, 1.93, .19), .045, 2, .02, 5)


def shutter():
    """A hatch: dark hole, mismatched boards over half of it, its flap propped open on a stick."""
    dark(-.44, .44, 1.08, 1.66, .02, .085)
    for y in (1.05, 1.69):
        bar((-.56, y, .10), (.56, y + jit(.03), .10), .036, 1, 0, 5)
    for x in (-.47, .47):
        bar((x, 1.0, .095), (x, 1.74, .095), .034, 1, 0, 5)
    for k in range(4):  # flap, hinged at the top
        x0, p, band = -.46 + .232 * k, Part("flap", TI), "board%d" % (small.DOOR_BAND if k != 2 else 1)
        rings = [[tuple(at(x, y, z + d)) for x, d in ((x0, 0), (x0 + .224, 0), (x0 + .224, -.03), (x0, -.03))] for y, z in ((1.72, .14), (1.34 + jit(.02), .43))]
        p.loft(rings, lambda i, _e, j, b=band: (.6 * i, band_v(b, (0, .22, .24, .02, 0)[j])), lambda _e, _i, co, b=band: (co.x, band_v(b, .1)))
    bar((-.40, 1.60, .27), (.42, 1.60, .27), .025, 1, 0, 4)
    bar((.30, 1.08, .09), (.34, 1.36, .40), .026, 1, 0, 4)
    for x0, x1, y0, y1, t in ((-.75, -.18, .34, .52, .05), (-.62, .66, .58, .78, -.06), (.05, .78, .20, .37, .03)):  # patches nailed below with pegs
        p = Part("patch", TI)
        b = "board%d" % rng.choice((0, 3, 5, small.DOOR_BAND))
        p.loft([[tuple(at(x, y + t * x, z)) for y, z in ((y0, .06), (y1, .06), (y1, .105), (y0, .105))] for x in (x0, x1)], lambda i, _e, j, b=b, w=x1 - x0: (w * i, band_v(b, (0, .18, .22, .04, 0)[j])),
               lambda _e, _i, co, b=b: (co.x, band_v(b, .05)))


def tools():
    """The carver's rack: adzes and a mallet on pegs, two carved boards, a water bird half cut on its block."""
    for y in (1.02, 1.74):
        bar((-.86, y, .10), (.86, y + jit(.03), .10), .034, 1, 0, 5)
    for x, long in ((-.66, .78), (-.36, .66)):
        bar((x, 1.78, .16), (x + jit(.05), 1.78 - long, .17), .024, 2, .012, 5)
        slab("adze", x - .05, x + .05, 1.70, 1.79, .13, .36, (.40, .28, .17))
        slab("iron", x - .055, x + .055, 1.52, 1.72, .32, .365, IRON)
    for x, h, w in ((.06, 1.42, .24), (.40, 1.62, .20)):  # new boards, pink cedar, notched
        board("new_board", x, x + w, -.16, -.12, .12, h, band=small.DOOR_BAND)
        for k in range(3):
            slab("notch", x + (.0 if k % 2 else .11), x + (.10 if k % 2 else w), h - .22 - .24 * k, h - .12 - .24 * k, .155, .172, (.30, .17, .10))
    pole("block", [at(.72, -.05, .27), at(.72, .46, .27)], .17, 8)
    c = (.62, .47, .32)
    lump("bird", at(.70, .58, .27), (.24, .10, .10), c)
    bar((.50, .60, .27), (.34, .70, .27), .045, 1, 0, 4)  # tail
    bar((.86, .62, .27), (.95, .84, .27), .045, 1, 0, 5)
    lump("head", at(.96, .87, .27), (.085, .055, .055), c)
    bar((1.02, .87, .27), (1.10, .85, .27), .022, 1, 0, 4)  # bill
    for k in range(3):
        rh.pot(at(-.62 + .26 * k, .0, .26 + jit(.03)), .22, .13, c)
    slab("shavings", .30, 1.05, 0, .025, .10, .44, c)


def swept():
    """The proud one's: three washed jars by size on a plank, a broom, a mat rolled tight and square."""
    board("stand", -.72, .55, -.42, -.12, .10, .15, "x", band=small.DOOR_BAND)
    for x in (-.55, .40):
        slab("foot", x - .06, x + .06, 0, .10, .14, .40, (.42, .30, .19))
    for x, w in ((-.50, .36), (-.10, .30), (.24, .24)):
        rh.pot(at(x, .15, .27), w, w * 1.25, (.60, .36, .22))
        lathe("lid", at(x, .15 + w * 1.25, .27), [(w * .40, 0, None), (w * .36, .035, None), (.03, .06, None)], (.50, .40, .24), 7)
    bar((.81, .36, .27), (.70, 1.78, .08), .03, 2, .01, 5)
    lathe("broom", at(.82, .0, .28), [(.115, 0, None), (.10, .16, None), (.055, .34, None), (.03, .42, None)], (.46, .36, .21), 7, -.03)
    bar((-.70, 1.52, .11), (.50, 1.52, .11), .034, 1, 0, 5)
    q = [at(x, 1.64, .19) for x in (-.55, -.1, .35)]
    straw_roll("mat_roll", q, .09, 7)


def hoard():
    """Nothing is thrown away: stacked baskets, cracked jars, a wheel of rope, broken boards and poles jammed on end."""
    for x, y, w, h, f in ((-.78, 0, .42, .34, None), (-.76, .26, .40, .32, None), (-.80, .50, .36, .30, None), (-.34, 0, .40, .36, (.36, .30, .20))):
        c, r = tint(WEAVE, .2), w / 2
        lathe("tub", at(x, y, .23), [(r * .78, 0, None), (r, h * .55, tuple(q * .7 for q in c)), (r * 1.02, h, None), (r * .86, h * (1.2 if f else .92), f or SOOT)], c, 8, .04)
    for x, y, z, w, h, c in ((.10, 0, .24, .38, .48, DARKCLAY), (.48, 0, .22, .32, .30, CLAY), (-.33, .42, .24, .28, .30, PALECLAY), (.46, .29, .22, .24, .28, CLAY)):
        rh.pot(at(x, y, z), w, h, c)
    for k, (x, long, r) in enumerate(((.74, 1.9, .05), (.86, 1.55, .06), (.98, 2.1, .045), (.62, 1.4, .04))):
        bar((x, -.04, .36 - .03 * k), (x - .28 + .1 * k, long, .09), r, 2, .02, 5)
    for x, h, t in ((-1.02, 1.35, .10), (-.62, 1.62, -.07), (.20, 1.28, .05)):  # boards on end behind it all
        p, b = Part("loose_board", TI), "board%d" % rng.randrange(small.WALL_BANDS)
        p.loft([[tuple(at(a + t * y, y, z)) for a, z in ((x, .10), (x + .20, .10), (x + .20, .065), (x, .065))] for y in (-.05, h)], lambda i, _e, j, b=b, h=h: (h * i, band_v(b, (0, .2, .23, .03, 0)[j])),
               lambda _e, _i, co, b=b: (co.x, band_v(b, .05)))
    rh.coil(0, 0, 0, .17)
    for v in parts[-1].verts:  # coil() hangs on a side wall: turn it to the front
        v.x, v.y, v.z = v.y + .02, -.16 - v.x, v.z + 1.36
    tub_top = at(-.80, .80, .22)
    lump("rags", tub_top, (.19, .15, .12), (.38, .29, .20))


PIECES = {"dress_props": checked("props", props), "dress_shutter": checked("shutter", shutter), "dress_tools": checked("tools", tools), "dress_swept": checked("swept", swept), "dress_hoard": checked("hoard", hoard)}
run(PIECES, 4300)
