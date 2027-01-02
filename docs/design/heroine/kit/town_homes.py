# The sixteen special homes, rough blockouts in metres. Design: docs/design/city/SPECIAL_HOMES.md.
# The street is at -Y. Sizes are today's plots; heights are close to today's houses.
import math
import bpy, bmesh
from mathutils import Vector
import kit, town
from kit import _obj, box, ellipsoid, strip, torus
from town import rod, jar, basket, bundle, rgb

COLOURS = dict(town.BASE, wall="#8F7B5C", wall2="#75644B", grasswall="#8E8554", thatch="#8D7C4C", thatch2="#6E6640", fresh="#BDA45A",
               pale_thatch="#B9AC86", soot="#37302A", roofbark="#54443A", door="#5A4632", dark="#201B18", meat="#9A7468", hide="#B08F68",
               water="#3E5150", net="#8A8468", ember="#D98A3A", sand="#C9BC98", fire="#E0A050", man="#6F6A64", green="#76804A", mossy="#6F7550")


def poly(name, pts, x0, x1, tag):  # outline in (y, z), pulled along x
    bm = bmesh.new()
    a, b = [[bm.verts.new((x, y, z)) for y, z in pts] for x in (x0, x1)]
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm, tag, smooth=False)


def shift(objs, dx, dy=0.0, dz=0.0, turn=0):
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    for o in objs:
        for v in o.data.vertices:
            x, y, z = v.co
            v.co = (c * x - s * y + dx, s * x + c * y + dy, z + dz)


def made():
    return {o.name for o in kit.ROOT.children}


def since(before):  # Blender doesn't list children in the order they were made
    return [o for o in kit.ROOT.children if o.name not in before]


def part(fn, dx, dy=0.0, dz=0.0, turn=0, **kw):  # build a piece at the origin, then move it
    n = made()
    fn(**kw)
    shift(since(n), dx, dy, dz, turn)


def roof(w, d, eave, ridge, tag="thatch", over=0.65, thick=0.30, sag=0.0, x=0.0, y=0.0):
    e = d / 2 + over
    k = (ridge - eave) / (d / 2)
    lo = eave - over * k
    o = poly("roof", [(y - e, lo), (y, ridge + thick), (y + e, lo), (y + e, lo - thick * 0.7), (y, ridge - thick * 0.6), (y - e, lo - thick * 0.7)], x - w / 2 - over, x + w / 2 + over, tag)
    for i in range(8):
        a, b = [(w / 2 + over) * (k / 4 - 1) for k in (i, i + 1)]
        za, zb = [ridge + thick - sag * (1 - (t / (w / 2 + over)) ** 2) for t in (a, b)]
        rod("ridge", (x + a, y, za), (x + b, y, zb), 0.14, "thatch2" if tag != "thatch2" else "thatch")
    if sag:  # cut the long faces first, so they can bend
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.subdivide_edges(bm, edges=[q for q in bm.edges if abs(q.verts[0].co.x - q.verts[1].co.x) > 1], cuts=6)
        for v in bm.verts:
            v.co.z -= sag * (1 - ((v.co.x - x) / (w / 2 + over)) ** 2)
        bm.to_mesh(o.data); bm.free()


def walls(w, d, h, tag="wall", ridge=None, x=0.0, y=0.0, planks=True):
    box("wall", (x, y, h / 2), (w, d, h), tag)
    if ridge:
        for s in (-1, 1):  # end walls only, so a sagging roof has nothing to sink into
            poly("gable", [(y - d / 2, h), (y, ridge), (y + d / 2, h)], x + s * (w / 2 - 0.05) - 0.05, x + s * (w / 2 - 0.05) + 0.05, tag)
    for i in range(int(w / 0.55) if planks else 0):
        box("board", (x - w / 2 + 0.3 + 0.55 * i, y - d / 2 - 0.012, h / 2), (0.035, 0.03, h), "wall2")


def door(x, y, w=0.95, h=1.75, tag="door", frame="wood2"):
    box("door", (x, y, h / 2), (w, 0.08, h), tag)
    for s in (-1, 1):
        box("frame", (x + s * (w / 2 + 0.05), y - 0.03, h / 2), (0.10, 0.12, h + 0.1), frame)
    box("lintel", (x, y - 0.03, h + 0.07), (w + 0.35, 0.13, 0.12), frame)


def bar_sign(x, y, kind, z=1.0):  # paid, dropped, refuses
    for s in (-1, 1):
        box("bracket", (x + s * 0.5, y - 0.10, z), (0.08, 0.14, 0.20), "soot")
    if kind != "dropped":
        t = 0.09 if kind == "paid" else 0.19
        box("bar", (x, y - 0.13, z), (1.35, 0.08, t), "wood3" if kind == "paid" else "wood2")
    if kind == "paid":
        torus("loop", (x + 0.28, y - 0.19, z - 0.07), 0.10, 0.022, "dark", rot=(90, 0, 0))


def man(x, y):
    from kit import limb
    for s in (-1, 1):
        limb("man", (x + s * 0.09, y, 0.9), (x + s * 0.11, y, 0.05), 0.08, 0.05, "man"); limb("man", (x + s * 0.19, y, 1.38), (x + s * 0.27, y, 0.8), 0.05, 0.035, "man")
    ellipsoid("man", (x, y, 1.15), (0.17, 0.11, 0.32), "man"); ellipsoid("man", (x, y, 1.58), (0.085, 0.10, 0.12), "man")


def shed(w, d, front, back, tag="roofbark", posts=3, x=0.0, y=0.0, post="wood2", thick=0.14):  # open-sided, one slope
    for i in range(posts):
        px = x - w / 2 + 0.1 + (w - 0.2) * i / (posts - 1)
        rod("post", (px, y - d / 2 + 0.1, 0), (px, y - d / 2 + 0.1, front), 0.075, post); rod("post", (px, y + d / 2 - 0.1, 0), (px, y + d / 2 - 0.1, back), 0.075, post)
    poly("shed_roof", [(y - d / 2 - 0.4, front + 0.06), (y + d / 2 + 0.3, back - 0.02), (y + d / 2 + 0.3, back + thick), (y - d / 2 - 0.4, front + 0.06 + thick)], x - w / 2 - 0.3, x + w / 2 + 0.3, tag)


def cloth(x, y, z0, z1, w, tag):
    strip("cloth", [(x, y, z0), (x + 0.03, y - 0.03, (z0 + z1) / 2), (x, y, z1)], [w, w * 0.97, w * 0.9], tag, normal=(0, 1, 0), thick=0.012)


def baskets(n, x0, y, step=0.45, r=0.2, h=0.3, z=0.0):
    for i in range(n):
        basket((x0 + step * i, y, z), h * (1 + 0.25 * (i % 2)), r, ("reed", "wood3", "reed2")[i % 3])


def side(x, y, z, big=True):  # a split side of boar, or a haunch
    rod("toggle", (x - 0.13, y, z), (x + 0.13, y, z), 0.022, "wood3"); rod("hang", (x, y, z), (x, y, z - 0.18), 0.012, "rope")
    ellipsoid("side", (x, y, z - (0.68 if big else 0.45)), (0.17 if big else 0.13, 0.09, 0.50 if big else 0.28), "meat"); ellipsoid("rind", (x, y + 0.05, z - (0.68 if big else 0.45)), (0.18 if big else 0.14, 0.07, 0.51 if big else 0.29), "hide")


# ---------- the sixteen ----------
def butcher():
    # long house along the street on the right, butchery across a 2 m passage on the left; the rack stands over the back slope
    walls(10, 5, 2.6, ridge=4.9, x=3.6); roof(10, 5, 2.6, 4.9, x=3.6)
    door(2.2, -2.52); bar_sign(2.2, -2.56, "paid")
    for i in range(6):
        rod("string", (3.2 + 0.28 * i, -3.0, 2.25), (3.2 + 0.28 * i, -3.0, 1.95), 0.01, "rope"); ellipsoid("parcel", (3.2 + 0.28 * i, -3.0, 1.85 - 0.018 * i), (0.06 + 0.014 * i, 0.06, 0.09 + 0.02 * i), "leaf")
    shed(3.0, 1.4, 2.3, 2.5, "reed2", x=5.9, y=-3.5); box("bench", (5.9, -3.5, 0.75), (2.8, 1.1, 0.12), "wood3")
    for i in range(5):
        ellipsoid("joint", (4.9 + 0.5 * i, -3.6, 0.88), (0.17, 0.13, 0.08), "meat")
    for i in range(5):  # skyline: forked poles and the crossbar
        x = 1.0 + 1.3 * i
        rod("rack", (x, 1.7, 2.5), (x, 1.9, 6.5), 0.07); rod("rack", (x, 1.9, 6.4), (x - 0.25, 1.9, 6.95), 0.05); rod("rack", (x, 1.9, 6.4), (x + 0.25, 1.9, 6.95), 0.05)
    rod("rack_bar", (0.5, 1.9, 6.5), (6.7, 1.9, 6.5), 0.06)
    for i, x in enumerate((1.5, 2.1, 3.0, 4.1, 4.7, 5.6)):
        side(x, 1.9, 6.5) if i % 3 else cloth(x, 1.9, 6.5, 5.1, 0.55, "hide")
    X = -5.4  # the butchery
    for px in (-1.9, 0, 1.9):
        for py in (-2.5, 2.5):
            rod("post", (X + px, py, 0), (X + px, py, 2.3 if px > 0 else 2.0), 0.10, "bark")
    for s, z in ((1, 2.35), (-1, 2.0)):
        box("bark_roof", (X + s * 1.15, 0, z + 0.22), (2.5, 6.1, 0.13), "roofbark", rot=(0, s * 9, 0))
    box("flap", (X, 0, 2.95), (1.2, 1.5, 0.10), "roofbark", rot=(0, -18, 0))
    box("back_wall", (X - 2.0, 0, 1.0), (0.08, 5.2, 2.0), "wall2"); box("soot", (X - 1.95, 0, 1.65), (0.08, 5.2, 0.7), "soot"); box("north_wall", (X, 2.6, 1.0), (4, 0.08, 2.0), "wall2")
    kit.lathe("block", (X + 0.1, -0.6, 0), (X + 0.1, -0.6, 0.78), [(0, 0.48), (0.9, 0.45), (1, 0.43)], "wood3"); ellipsoid("saddle", (X + 0.1, -0.6, 0.77), (0.33, 0.33, 0.04), "meat")
    rod("beam", (X + 1.1, -2.4, 2.0), (X + 1.1, 2.4, 2.0), 0.06)
    for y, b in ((-1.6, True), (-0.9, True), (-0.3, False)):
        side(X + 1.1, y, 2.0, b)
    for i in range(3):
        jar((X - 1.45, 1.9 - 0.65 * i, 0), 0.85, 0.28, "clay", "leaf")
    for i in range(4):
        rod("dry_post", (X - 1.5 + 0.9 * (i % 2), -2.3 + 0.8 * (i // 2), 0), (X - 1.5 + 0.9 * (i % 2), -2.3 + 0.8 * (i // 2), 1.3), 0.04)
    torus("pit", (X - 1.05, -1.9, 0.06), 0.38, 0.09, "clay2"); ellipsoid("ember", (X - 1.05, -1.9, 0.08), (0.28, 0.28, 0.07), "ember")
    for i in range(6):
        cloth(X - 1.5 + 0.18 * i, -2.3, 1.3, 0.85, 0.11, "meat")
    for s in (-1, 1):
        rod("hide_frame", (X + 0.3 + s * 0.75, 2.2, 0), (X + 0.3 + s * 0.75, 2.45, 1.8), 0.04)
    for z in (0.2, 1.75):
        rod("hide_frame", (X - 0.5, 2.25 + z * 0.1, z), (X + 1.1, 2.25 + z * 0.1, z), 0.04)
    ellipsoid("deer_hide", (X + 0.3, 2.3, 1.0), (0.58, 0.04, 0.62), "hide")
    for i in range(8):  # hurdle pen with the pig
        rod("hurdle", (X - 1.6 + 0.32 * i, -4.1, 0), (X - 1.6 + 0.32 * i, -4.1, 0.75), 0.03)
    for z in (0.25, 0.6):
        rod("hurdle", (X - 1.7, -4.1, z), (X + 0.8, -4.1, z), 0.028)
    part(town.pig, X - 0.5, -3.4)


def stable():
    walls(6, 5, 2.5, "wall2", 4.5, x=-6.2); roof(6, 5, 2.5, 4.5, "thatch2", sag=0.35, x=-6.2); door(-5.2, -2.52); bar_sign(-5.2, -2.56, "refuses")
    for x, z in ((-7.3, 3.3), (-5.0, 3.1)):
        box("mend", (x, -2.0, z), (1.1, 0.9, 0.12), "reed", rot=(37, 0, 4))
    for i in range(3):
        torus("old_halter", (-7.3 + 0.35 * i, -2.62, 1.55), 0.13, 0.025, "rope", rot=(90, 0, 0))
    W, X = 9.0, 2.6
    for i in range(4):
        for y in (-2.1, 2.1):
            rod("post", (X - W / 2 + 0.15 + 2.9 * i, y, 0), (X - W / 2 + 0.15 + 2.9 * i, y, 2.95), 0.11, "wood3")
    roof(W, 4.4, 2.95, 4.5, "fresh", over=0.8, thick=0.45, x=X)
    box("back_boards", (X, 2.15, 0.7), (W, 0.07, 1.4), "wood")
    for i in range(3):
        cx = X - 2.9 + 2.9 * i
        part(town.horse, cx, 0.45, turn=90, coat=("horse", "horse2", "horse")[i], load=False)
        ellipsoid("straw", (cx, 0.6, 0.05), (1.2, 1.4, 0.10), "fresh")
        box("trough", (cx - 0.35, -2.25, 0.62), (1.1, 0.42, 0.26), "wood2"); kit.lathe("salt_dish", (cx + 0.75, -2.3, 0.62), (cx + 0.75, -2.3, 0.74), [(0, 0.12), (1, 0.2)], "clay"); ellipsoid("salt", (cx + 0.75, -2.3, 0.74), (0.16, 0.16, 0.05), "pale")
    for z in (0.95, 1.3):
        rod("rail", (X - W / 2, -2.1, z), (X + W / 2, -2.1, z), 0.055, "wood3")
    kit.lathe("rick", (-1.9, 1.2, 0), (-1.9, 1.2, 5.6), [(0, 0.85), (0.35, 1.05), (0.62, 0.95), (0.85, 0.45), (1, 0.06)], "fresh"); rod("rick_pole", (-1.9, 1.2, 5.3), (-1.9, 1.2, 6.2), 0.05)
    box("bite", (-2.1, 0.25, 1.5), (0.75, 0.35, 0.6), "thatch2")
    for s in (-1, 1):
        rod("load", (X + s * 1.1 + 3.6, -3.9, 0), (X + s * 1.1 + 3.6, -3.9, 2.1), 0.08)
    rod("load", (X + 2.3, -3.9, 2.1), (X + 4.9, -3.9, 2.1), 0.07)


def cattle():
    walls(2.9, 5, 3.0, "grasswall", x=-1.55); door(-1.9, -2.52, 0.9); box("window", (-0.6, -2.53, 1.45), (0.55, 0.06, 0.5), "dark")
    poly("gable", [(-2.5, 3.0), (0, 5.2), (2.5, 3.0)], -3.0, -0.1, "grasswall")
    roof(2.9, 5, 3.0, 5.2, "thatch", x=-1.55)
    for x in (0.2, 2.9):
        for y in (-2.2, 2.2):
            rod("post", (x, y, 0), (x, y, 2.3), 0.10, "wood2")
    roof(3.2, 5, 2.3, 3.5, "thatch2", over=0.5, x=1.9)
    part(town.ox, 1.5, -1.2, turn=68, pack=False); part(town.ox, 2.6, 0.9, turn=25, pack=False)
    for z in (0.7, 1.05):
        rod("rail", (0.2, -2.3, z), (3.0, -2.3, z), 0.05)
    for i in range(10):
        ellipsoid("dung", (-2.75 + 0.27 * (i % 5), -2.56, 1.9 + 0.28 * (i // 5)), (0.11, 0.05, 0.11), "pelt")
    kit.lathe("scratch_post", (4.2, -2.4, 0), (4.2, -2.4, 1.6), [(0, 0.16), (0.5, 0.09), (1, 0.15)], "wood3")
    for i in range(5):
        rod("sled", (4.2, -0.9 + 0.35 * i, 0.16), (5.8, -0.9 + 0.35 * i, 0.16), 0.05)
    bar_sign(-1.9, -2.56, "dropped")


def tamoto_house():
    walls(10, 5, 2.6, ridge=4.9); roof(10, 5, 2.6, 4.9, sag=0.25); door(-2.8, -2.52); bar_sign(-2.8, -2.56, "paid")
    for i, (x, t) in enumerate(((-3.6, 7.6), (-0.3, 6.7), (2.9, 8.0))):  # bare poles leaning out over the street
        rod("cloth_pole", (x, -1.0, 3.0), (x + 0.3, -4.2, t), 0.06, "wood3"); rod("cloth_arm", (x - 0.7, -4.1, t - 0.15), (x + 1.3, -4.1, t - 0.15), 0.04, "wood3")
    for x in (-4.6, 0.6, 4.7):
        rod("prop", (x, -3.9, 0), (x, -2.5, 2.2), 0.09)
    for x, w in ((-4.0, 1.1), (4.0, 1.4)):
        box("rag_mat", (x, -2.58, 1.4), (w, 0.05, 1.9), "reed2", rot=(0, 5, 0))
    box("slats_dark", (-0.6, -2.54, 1.45), (1.9, 0.05, 1.1), "dark"); box("loom_cloth", (-0.6, -2.57, 1.2), (0.7, 0.03, 0.6), "stock")
    for i in range(7):
        box("slat", (-1.45 + 0.285 * i, -2.6, 1.45), (0.07, 0.05, 1.15), "wood2")
    shed(3.2, 1.5, 2.2, 2.5, "reed", x=2.6, y=-3.6); box("bed", (2.6, -3.6, 0.55), (3.0, 1.2, 0.14), "wood3"); box("chest", (1.5, -3.5, 0.85), (0.8, 0.5, 0.45), "wood2")
    for i, t in enumerate(("stock", "green", "wood3", "pelt")):
        box("folded", (2.4 + 0.48 * i, -3.6, 0.72 + 0.03 * (i % 2)), (0.42, 0.6, 0.2 + 0.06 * (i % 2)), t)


def nawate_house():
    walls(7, 5.5, 2.7, planks=False)
    kit.lathe("pyramid", (0, 0, 2.35), (0, 0, 5.2), [(0, 5.9), (0.35, 4.4), (1, 1.35)], "thatch", sx=0.92, sy=0.76, segs=4, side=(1, 1, 0)); box("cap", (0, 0, 5.3), (2.1, 1.6, 0.25), "thatch2")
    door(1.3, -2.77, 1.1, 1.85)
    for i in range(12):
        n = 0.45 + 0.16 * ((i * 7) % 5) + (0.45 if i in (4, 9) else 0)
        strip("tally", [(-2.9 + 0.24 * i, -2.83, 2.1), (-2.9 + 0.24 * i, -2.84, 2.1 - n)], [0.05, 0.05], ("rope", "reed2")[i % 2], normal=(0, 1, 0), thick=0.02)
    rod("count_pole", (5.9, -3.2, 0), (5.9, -3.2, 7.2), 0.07, "wood3"); rod("count_arm", (5.9, -3.2, 7.0), (5.1, -3.2, 7.0), 0.05, "wood3"); rod("count_cord", (5.15, -3.2, 7.0), (5.15, -3.2, 6.4), 0.02, "rope"); basket((5.15, -3.2, 5.75), 0.65, 0.48, "reed")
    shed(3, 2, 2.4, 2.1, "thatch", x=5.9, y=-1.9, posts=2)
    kit.lathe("plinth", (5.3, -2.2, 0), (5.3, -2.2, 0.35), [(0, 0.55), (1, 0.5)], "stone"); basket((5.3, -2.2, 0.35), 0.52, 0.42, "wood3", "pale"); rod("leveller", (4.8, -2.25, 0.92), (5.8, -2.15, 0.92), 0.03, "wood2"); basket((6.35, -2.5, 0), 0.42, 0.34, "reed", "pale")
    for i in range(3):
        ellipsoid("sack", (6.9 - 0.55 * i, -1.3 - 0.1 * i, 0.3), (0.28, 0.26, 0.33), "reed2")


def masame_house():
    walls(6, 5, 2.7, ridge=5.0, x=-1.5); roof(6, 5, 2.7, 5.0, x=-1.5); door(-2.2, -2.52); bar_sign(-2.2, -2.56, "refuses")
    shed(3.4, 5, 2.5, 3.0, "thatch2", x=3.4)
    for i in range(7):  # birds on the beam
        x = 1.9 + 0.5 * i
        ellipsoid("carved", (x, -2.75, 2.95), (0.19, 0.09, 0.09), "wood3"); ellipsoid("carved", (x + 0.17, -2.75, 3.10), (0.07, 0.05, 0.06), "wood3")
    for i in range(7):
        rod("hoe", (2.2 + 0.36 * i, 2.2, 0.3), (2.2 + 0.36 * i, 2.35, 1.9), 0.03, "wood3"); box("hoe_blade", (2.2 + 0.36 * i, 2.2, 0.4), (0.2, 0.05, 0.4), "wood3")
    kit.lathe("trunk", (2.0, -1.9, 0.35), (4.8, -1.7, 0.35), [(0, 0.34), (1, 0.30)], "wood"); box("wedge", (3.2, -1.8, 0.75), (0.1, 0.2, 0.3), "wood3"); box("wedge", (3.8, -1.78, 0.73), (0.1, 0.2, 0.3), "wood3")
    box("store", (-8.0, 0, 1.3), (4.6, 3.6, 2.6), "wall2"); roof(4.6, 3.6, 2.6, 3.9, "thatch2", over=0.4, x=-8.0)
    for i in range(26):  # timber ends like bristles
        r = (i * 37 % 11) / 11
        x, z = -10.0 + 0.62 * (i % 7) + 0.1 * r, 0.5 + 0.55 * (i // 7)
        rod("timber", (x, 0, z), (x - 0.1 + 0.2 * r, -2.7 - 0.9 * r, z + 0.05), 0.09 + 0.05 * r, ("wood", "wood3", "wood2")[i % 3])
    for i in range(9):
        rod("timber_up", (-9.9 + 0.5 * i, 1.2, 1.0), (-10.1 + 0.55 * i, 1.4, 4.9 + 0.7 * ((i * 5) % 4) / 2), 0.07, ("wood", "wood3")[i % 2])


def machi_house():
    walls(7, 6, 2.7, ridge=5.2); roof(7, 6, 2.7, 5.2)
    poly("hood", [(-5.3, 2.35), (-2.9, 3.35), (-2.9, 3.6), (-5.4, 2.6)], -1.9, 1.9, "thatch2")
    for s in (-1, 1):
        rod("hood_post", (s * 1.7, -5.0, 0), (s * 1.7, -5.0, 2.5), 0.10)
    door(0, -3.02, 1.1); bar_sign(0, -3.06, "refuses"); basket((1.1, -3.6, 0), 0.5, 0.33, "reed")
    for i in range(3):
        box("step", (0, -4.0 - 0.45 * i, 0.16 - 0.05 * i), (1.6, 0.42, 0.10), "sand" if i != 1 else "mud")
    shed(3.4, 2.2, 2.1, 1.8, "reed2", x=6.2, y=-2.6, posts=2)
    rod("mat_frame", (5.0, -3.0, 0.75), (7.4, -3.0, 0.75), 0.05); box("half_mat", (6.1, -2.95, 0.5), (1.6, 0.04, 0.5), "green")
    for i in range(9):
        ellipsoid("weight", (5.3 + 0.2 * i, -3.05, 0.25 + 0.04 * (i % 2)), (0.05, 0.05, 0.07), "stone")
    for i in range(7):  # finished mats on end, above the hood line
        x, h = -3.0 + 0.62 * i + (0.25 if i > 3 else 0), 2.0 + 0.16 * ((i * 3) % 4)
        kit.lathe("standing_mat", (x, -0.3, 5.0), (x + 0.03, -0.3, 5.0 + h), [(0, 0.20), (1, 0.20)], ("reed", "green", "reed2")[i % 3])
    rod("mat_rail", (-3.4, -0.55, 5.9), (1.6, -0.55, 5.9), 0.05)


def _door_leaf(x, y, z, w, h, tag, i, turn=0):
    n = made()
    box("leaf", (0, 0, h / 2), (w, 0.07, h), tag); box("leaf_bar", (0, -0.05, h * 0.3), (w, 0.04, 0.09), "wood2"); box("leaf_bar", (0, -0.05, h * 0.75), (w, 0.04, 0.09), "wood2")
    ellipsoid("charm", (0, -0.09, h * 0.62), (0.05, 0.03, 0.08), ("bone", "reed", "clay")[i % 3])
    shift(since(n), x, y, z, turn)


def ninai_house():
    walls(6, 5, 2.6, "wall2", 4.7, planks=False); roof(6, 5, 2.6, 4.7, sag=0.15)
    tags = ("wood", "wood3", "pelt", "green", "wood2", "reed2", "wood3", "wood", "clay2")
    for i in range(6):
        _door_leaf(-2.5 + 1.0 * i, -2.58 - 0.03 * (i % 2), 0.02, 0.92, 1.75 + 0.13 * ((i * 5) % 4), tags[i], i)
    for i in range(3):
        _door_leaf(3.06, -1.6 + 1.3 * i, 0.02, 0.95, 1.8 + 0.1 * (i % 2), tags[6 + i], i, turn=90)
    _door_leaf(-3.2, -3.0, 0.0, 0.92, 1.9, "wood3", 1, turn=70)
    for k, x in enumerate((-6.0, -4.5)):  # two loaded frames, like people standing
        for s in (-1, 1):
            rod("frame", (x + s * 0.28, -1.2, 0.9), (x + s * 0.34, -1.1, 5.1 - 0.4 * k), 0.05)
        for j in range(3):
            jar((x + 0.0, -1.3, 1.2 + 0.85 * j), 0.85, 0.42, ("clay", "clay2")[(j + k) % 2])
        bundle((x, -1.2, 4.1 - 0.15 * k), (1.35, 0.30), "reed"); ellipsoid("top_load", (x, -1.2, 4.75 - 0.2 * k), (0.34, 0.3, 0.36), "reed2")
    for x in (-6.9, -5.2, -3.7):
        rod("rack_post", (x, -1.0, 0), (x, -1.0, 2.0), 0.09)
    rod("rack_shelf", (-7.0, -1.1, 0.95), (-3.6, -1.1, 0.95), 0.09); bar_sign(0.5, -2.68, "dropped", 1.05)
    for i in range(4):
        torus("coil", (3.9, -2.5, 0.07 + 0.11 * i), 0.38 - 0.06 * i, 0.06, "rope")


def komori_den():
    box("lean_wall", (0, 0.5, 1.0), (3, 1.2, 2.0), "wall2"); box("upper", (0.1, 0.6, 2.9), (2.2, 1.6, 1.5), "wall"); box("upper_window", (0.5, -0.22, 3.0), (0.5, 0.05, 0.5), "dark")
    roof(2.2, 1.6, 3.6, 4.3, "thatch2", over=0.35, x=0.1, y=0.6)
    k = 0
    for row, (n, z) in enumerate(((7, 0.0), (6, 0.62), (5, 1.22), (3, 1.78))):
        for i in range(n):
            r = 0.30 + 0.07 * ((i * 3 + row) % 3)
            n0 = made()
            basket((0, 0, 0), 0.62, r, ("reed", "reed2", "wood3", "grass")[k % 4]); k += 1
            shift(since(n0), -1.75 + 0.55 * i + 0.27 * row + 0.05 * (k % 3), -0.55 + 0.22 * row - 0.3 * ((i + row) % 2) * (row == 0), z)
    rod("sherd_thread", (0.5, -0.3, 2.9), (0.5, -0.3, 2.45), 0.008, "rope"); box("sherd", (0.5, -0.3, 2.38), (0.13, 0.02, 0.15), "clay")
    part(town.komori, 1.95, -1.35)


def mukashi_house():
    for x in (-2.6, 2.6):
        rod("post", (x, 1.5, 0), (x, 1.5, 1.9), 0.10)
    for x in (-2.5, 2.5):
        rod("prop", (x, -2.6, 0), (x, -1.9, 3.3), 0.09, "wood3")
    poly("lid", [(-2.9, 3.55), (1.9, 2.0), (1.9, 2.35), (-2.9, 3.95)], -3.5, 3.5, "thatch"); poly("lid_lip", [(-3.0, 3.4), (-2.6, 3.4), (-2.6, 4.0), (-3.0, 4.0)], -3.6, 3.6, "thatch2")
    box("back", (0, 1.6, 1.0), (5.6, 0.1, 2.0), "soot")
    for i in range(24):
        if i != 14:
            ellipsoid("story", (-2.3 + 0.4 * (i % 12), 1.5, 1.05 + 0.55 * (i // 12)), (0.10 + 0.03 * (i % 3), 0.06, 0.12 + 0.03 * ((i * 5) % 3)), ("bone", "clay", "reed", "wood3", "leaf")[i % 5])
    for i in range(11):
        x, n = -3.1 + 0.62 * i, 0.25 + 0.14 * ((i * 4) % 3)
        rod("lip_cord", (x, -3.0, 3.4), (x, -3.0, 3.4 - n), 0.012, "rope"); ellipsoid("lip_toy", (x, -3.0, 3.3 - n), (0.10, 0.07, 0.15), ("clay2", "reed", "wood3")[i % 3])
    part(town.mukashi, 0, 0.1, 0.25); box("dais", (0, 0.2, 0.125), (2.2, 1.6, 0.25), "wood3")
    for y, w in ((-2.0, 3.6), (-3.1, 4.4), (-4.2, 5.0)):
        kit.lathe("bench", (-w / 2, y, 0.28), (w / 2, y, 0.28), [(0, 0.20), (1, 0.20)], "wood")


def nagori_house():
    walls(6, 5, 2.2, "wall2", 3.9); roof(6, 5, 2.2, 3.9, "mossy", over=0.9, thick=0.5, sag=0.75); door(1.8, -2.52, 0.9, 1.6)
    for i in range(34):  # thatch grown wild
        x = -3.6 + 7.2 * ((i * 17) % 34) / 33
        y = -3.1 + 2.9 * ((i * 11) % 7) / 6
        z = 2.0 + (y + 3.1) * 0.62
        strip("wild", [(x, y, z), (x + 0.15 * ((i % 3) - 1), y - 0.15, z + 0.5 + 0.25 * (i % 3))], [0.20, 0.03], ("grass", "mossy", "thatch2")[i % 3], normal=(0, 1, 0), thick=0.02)
    rod("knot_pole", (3.9, -2.2, 0), (4.2, -2.3, 7.4), 0.05, "wood3")
    pts = [(4.2 - 0.62 * i, -2.3, 7.35 - 3.0 * math.sin(math.pi * i / 13) * 0.8 - 0.24 * i) for i in range(12)]
    for a, b in zip(pts, pts[1:]):
        rod("count_cord", a, b, 0.03, "rope"); ellipsoid("day", b, (0.085, 0.07, 0.085), "rope")
    kit.lathe("ring", (0.6, -5.0, 0), (0.6, -5.0, 0.03), [(0, 1.9), (1, 1.9)], "sand", segs=40)
    for r in (0.7, 1.1, 1.5):
        torus("rake", (0.6, -5.0, 0.03), r, 0.02, "ground", segs=40)
    for i in range(5):
        a = math.radians(200 + 32 * i)
        basket((0.6 + 1.95 * math.cos(a), -5.0 + 1.95 * math.sin(a), 0), 0.13, 0.16, "wood3", "leaf")
    part(town.caged_bird, -2.1, -3.3); part(town.nagori, 0.6, -4.7)


def okibi_house():
    walls(6, 5, 2.4, "grasswall", planks=False); poly("soot_gable", [(-2.5, 2.4), (0, 4.7), (2.5, 2.4)], -3.0, 3.0, "soot"); roof(6, 5, 2.4, 4.7, "soot", over=0.7); door(-1.2, -2.52); bar_sign(-1.2, -2.56, "paid")
    for i in range(30):  # the curtain
        x, n = -3.5 + 0.24 * i, 0.10 + 0.13 * ((i * 7) % 4)
        rod("bone_cord", (x, -3.2, 1.85), (x, -3.2, 1.75 - n), 0.008, "rope"); ellipsoid("blade_bone", (x, -3.2, 1.55 - n), (0.10, 0.02, 0.20), "bone", rot=(0, 10 * ((i % 3) - 1), 0))
    for i in range(14):
        ellipsoid("ridge_bone", (-3.2 + 0.49 * i, -0.05, 5.15 + 0.08 * (i % 2)), (0.13, 0.03, 0.24), "bone")
    torus("fire_ring", (1.5, -4.0, 0.08), 0.42, 0.09, "stone"); ellipsoid("fire", (1.5, -4.0, 0.2), (0.24, 0.24, 0.24), "ember")
    jar((2.6, -3.9, 0), 0.6, 0.26, "soot", "wood2"); jar((3.3, -3.6, 0), 0.6, 0.26, "pale", "wood2"); shed(3, 2, 1.9, 1.7, "soot", x=5.4, y=-0.8, posts=2)
    for i in range(4):
        jar((4.4 + 0.62 * i, -1.2, 0), 0.7, 0.26, "clay2", "leaf")


def somegi_house():
    walls(6, 5, 3.1, ridge=5.4); roof(6, 5, 3.1, 5.4); door(2.1, -2.52); bar_sign(2.1, -2.56, "paid")
    dyes = ("#C9A23C", "#B59048", "#9C8A3E", "#8B6B3C", "#A57A4A", "#6C5636", "#7C7A42", "#54463A", None, "#C2AE62", "#8A7B52")
    for i, c in enumerate(dyes):
        if c:
            COLOURS["dye%d" % (i + 10)] = c
            cloth(-2.75 + 0.37 * i, -2.60, 2.75, 1.1 + 0.18 * ((i * 5) % 3), 0.30, "dye%d" % (i + 10))
    for s, (x, t) in enumerate(((-1.9, 9.0), (1.6, 8.3))):
        rod("flag_pole", (x, 0, 5.0), (x, 0, t), 0.07, "wood3")
        for k in range(2):
            pts = [(x + 0.42 * i, 0, t - 0.25 - 0.75 * k - 0.16 * i + 0.18 * math.sin(i * 1.1 + k + s)) for i in range(8)]
            strip("flag", pts, [0.5] * 7 + [0.35], ("dye", "fresh")[k], normal=(0, 1, 0), thick=0.02)
    shed(4, 3, 2.3, 2.0, "roofbark", x=-5.8, y=-1.2)
    for x, t in ((-7.0, "dye"), (-5.8, "pelt"), (-4.6, "dark")):
        kit.lathe("vat", (x, -1.6, 0), (x, -1.6, 0.8), [(0, 0.38), (0.6, 0.52), (1, 0.48)], "clay2"); ellipsoid("vat_dye", (x, -1.6, 0.8), (0.43, 0.43, 0.04), t)
    rod("stir", (-5.8, -1.6, 0.6), (-5.2, -2.0, 2.0), 0.035, "wood3"); kit.lathe("wring", (-3.5, -3.4, 0), (-3.5, -3.4, 1.5), [(0, 0.14), (0.55, 0.08), (1, 0.13)], "wood3")


def migiwa_house():
    box("water", (0, -4.4, -0.55), (13, 6.6, 0.1), "water"); box("bank", (0, 2.2, -0.35), (13, 6.6, 0.7), "sand")
    for x in (-1.8, 0, 1.8):
        for y in (-1.8, 1.6):
            rod("pile", (x, y, -0.7), (x, y, 1.0), 0.11, "wood2")
    box("deck", (0, -0.6, 1.0), (5.4, 5.2, 0.16), "wood"); n = made()
    walls(4, 3.4, 2.3, ridge=4.0); roof(4, 3.4, 2.3, 4.0, over=0.5); door(-0.9, -1.72, 0.85, 1.65); bar_sign(-0.9, -1.76, "refuses"); shift(since(n), 0, 0.3, 1.08)
    for x in (-2.6, 0, 2.6):
        rod("rail_post", (x, -3.0, 1.0), (x, -3.0, 2.25), 0.05)
    rod("hand_rope", (-2.7, -3.05, 2.2), (2.7, -3.05, 2.2), 0.045, "rope")
    for x in (-4.6, -4.6 + 2.6):
        rod("perch_post", (x, -2.4, -0.6), (x, -2.4, 4.6), 0.07)
    rod("perch", (-5.6, -2.4, 4.6), (-1.0, -2.4, 4.6), 0.07)
    for x in (-4.7, -2.9):
        n = made(); town.cormorant((0, 0, 0), 1.05)
        for o in since(n):
            for v in o.data.vertices:
                v.co = Vector((v.co.x * 1.7 + x, v.co.y - 2.4, v.co.z * 1.7 + 4.6))
    pts = [(2.6, -0.5, 1.0), (3.6, -1.6, 4.2), (4.9, -3.0, 6.3), (6.4, -4.4, 6.9)]
    for a, b in zip(pts, pts[1:]):
        rod("net_pole", a, b, 0.07)
    rod("net_line", (6.4, -4.4, 6.9), (6.4, -4.4, 4.6), 0.02, "rope"); torus("net_hoop", (6.4, -4.4, 4.5), 1.0, 0.045, "wood3"); kit.lathe("net", (6.4, -4.4, 2.9), (6.4, -4.4, 4.5), [(0, 0.1), (0.4, 0.6), (1, 0.98)], "net")
    for i in range(7):
        ellipsoid("fish", (0.6 + 0.3 * i, -2.0, 2.9), (0.055, 0.02, 0.19), "grey")
    rod("fish_rod", (0.4, -2.0, 3.12), (2.6, -2.0, 3.12), 0.03)


def kamebe_house():
    walls(6, 5, 2.5, ridge=4.6); roof(6, 5, 2.5, 4.6, "pale_thatch", sag=0.2); door(1.2, -2.52); bar_sign(1.2, -2.56, "paid")
    for i in range(6):
        jar((-2.8 + 0.62 * i, -3.1, -0.45), 0.85, 0.34, "clay", "leaf")
    k = 0
    for row, n in enumerate((5, 4, 3, 2, 1)):  # the leaning stack, mouths down
        for i in range(n):
            x, z = -6.7 + 0.62 * i + 0.40 * row, 0.62 * row + 0.05
            kit.lathe("stacked", (x, -1.2, z), (x, -1.2, z + 0.72), [(0, 0.22), (0.15, 0.18), (0.5, 0.33), (0.85, 0.24), (1, 0.10)], ("clay", "clay2")[k % 2]); k += 1
    for i in range(3):
        a = math.radians(210 + 60 * i)
        kit.lathe("seat", (3.6 + 1.0 * math.cos(a), -4.2 + 1.0 * math.sin(a), 0), (3.6 + 1.0 * math.cos(a), -4.2 + 1.0 * math.sin(a), 0.4), [(0, 0.24), (1, 0.23)], "wood3")
    jar((3.6, -4.2, 0), 0.75, 0.34, "clay2"); rod("paddle", (3.6, -4.2, 0.6), (4.1, -4.0, 1.9), 0.035, "wood3")


def gang_house():
    walls(6, 5, 2.6, ridge=4.6); roof(6, 5, 2.6, 4.6, "thatch2"); shed(3.4, 2.0, 2.3, 2.5, "thatch2", x=-0.4, y=-3.6, posts=2)
    box("front_dark", (-0.4, -2.54, 1.0), (2.6, 0.06, 1.9), "dark"); ellipsoid("warm", (-0.4, -2.7, 0.25), (0.35, 0.2, 0.25), "fire"); box("bench", (0.7, -3.3, 0.42), (1.1, 0.35, 0.08), "wood3")
    basket((-1.6, -4.3, 0), 0.40, 0.36, "wood3", "pale"); basket((-2.5, -4.3, 0), 0.52, 0.38, "reed", "pale")
    for i in range(30):  # door bars on end like a fence, each from another house
        x = -5.6 + 0.24 * i if i < 12 else 1.75 + 0.24 * (i - 12)
        h = 2.5 + 0.28 * ((i * 7) % 5)
        box("stolen_bar", (x, -2.95 - 0.05 * (i % 3), h / 2), (0.15, 0.11, h), ("wood2", "wood3", "wood", "pelt")[i % 4], rot=(3, 2 * ((i % 3) - 1), 0)); box("house_mark", (x, -3.06 - 0.05 * (i % 3), h * 0.62), (0.10, 0.04, 0.14), ("ash", "ochre", "dark")[i % 3])
    for s in (-1, 1):
        rod("loft_post", (-4.6 + s * 0.9, -0.6, 0), (-4.6 + s * 0.9, -0.6, 3.5), 0.09)
    box("loft", (-4.6, 0, 3.5), (2.6, 2.4, 0.12), "wood2"); box("loft_back", (-4.6, 0.9, 4.2), (2.4, 0.08, 1.3), "wall2"); poly("loft_roof", [(-1.5, 5.3), (1.3, 4.7), (1.3, 4.9), (-1.5, 5.5)], -6.0, -3.2, "reed2")
    for i in range(9):
        ellipsoid("pebble", (-5.3 + 0.12 * i, -1.0, 3.62), (0.05, 0.05, 0.04), "stone")
    shed(2.8, 1.8, 2.0, 1.8, "roofbark", x=5.0, y=0.9, posts=2); box("store_wall", (5.0, 0.2, 0.9), (2.8, 0.06, 1.7), "wall2")
    rod("bird_rail", (6.9, -2.2, 0), (6.9, -2.2, 1.3), 0.05); rod("bird_rail", (6.5, -2.2, 1.3), (7.3, -2.2, 1.3), 0.04); ellipsoid("sad_bird", (6.9, -2.2, 1.6), (0.13, 0.15, 0.28), "bird"); ellipsoid("sad_head", (6.9, -2.32, 1.88), (0.06, 0.09, 0.05), "bird")


# file name: (builder, width on the sheet, where the scale figure stands)
HOMES = dict(
    butcher=(butcher, 19, (-2.4, -3.6)), stable=(stable, 19, (-3.6, -3.4)), cattle=(cattle, 11, (-3.6, -3.4)), cloth=(tamoto_house, 13, (-1.4, -4.2)),
    dues=(nawate_house, 14, (3.4, -3.6)), wood=(masame_house, 18, (0.3, -3.4)), mother=(machi_house, 14, (3.0, -4.0)), porter=(ninai_house, 13, (2.0, -3.8)),
    den=(komori_den, 6, (-2.6, -1.6)), story=(mukashi_house, 9, (3.9, -2.4)), abstain=(nagori_house, 11, (4.3, -4.0)), bones=(okibi_house, 13, (0.2, -4.4)),
    dyer=(somegi_house, 15, (0.9, -3.8)), fisher=(migiwa_house, 14, (-5.0, 0.6)), brewer=(kamebe_house, 13, (2.2, -4.9)), gang=(gang_house, 14, (1.8, -4.8)),
)


def place(name, x, z=0.0, scale_man=True):
    fn, _, m = HOMES[name]
    g = kit.new_group(name, x)
    g.location[2] = z
    fn()
    if scale_man:
        man(*m)
    for o in g.children:
        o.color = (*rgb(COLOURS[o["tag"]]), 1)
    kit.ROOT = None
    return g


def render(shot, fog):
    names = list(HOMES)
    for name in names:
        kit.clear_scene("homes")
        place(name, 0.0)
        bpy.context.view_layer.update()
        xs, zs = [], []
        for o in bpy.context.scene.objects:
            if o.type == "MESH":
                xs += [v.co.x for v in o.data.vertices]; zs += [v.co.z for v in o.data.vertices]
        w, h = max(xs) - min(xs), max(zs) - min(zs)
        c, size = ((max(xs) + min(xs)) / 2, -1.0, (max(zs) + min(zs)) / 2), (w * 0.92 + 3.2, h + 3.6)
        shot("home_" + name, c, *size, 1100 / size[0], yaw=-28, pitch=7 if name == "stable" else 14)
        if name in ("butcher", "stable"):
            shot("home_" + name + "_back", c, *size, 1100 / size[0], yaw=-150, pitch=14)
    # one grey row, in two lines: butcher to porter above, den to gang below
    for mode in ("grey", "black", "fog"):
        kit.clear_scene("row")
        W = 0
        for line, part_names in enumerate((names[:8], names[8:])):
            x = 0.0
            for n in part_names:
                w = HOMES[n][1]
                g = place(n, x + w / 2, -11.5 * line)
                x += w
                for o in g.children:
                    o.color = (0.35, 0.35, 0.35, 1) if o["tag"] != "man" else (0.05, 0.05, 0.05, 1)
            W = max(W, x)
        bpy.context.view_layer.update()
        c, size = (W / 2, 0, -2.0), (W + 1, 22.0)
        if mode == "grey":
            shot("homes_row", c, *size, 2400 / size[0])
        elif mode == "black":
            shot("homes_sil", c, *size, 2400 / size[0], mode="silhouette")
        else:
            shot("homes_fog_20m", c, *size, 1 / 0.026, **fog)
