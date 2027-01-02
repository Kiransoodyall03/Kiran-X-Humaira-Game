"""What pieces.py and the river_*.py scripts build with: the houses' own parts (poles, boards, rope, thatch) and small wares with plain colours.
Blender metres, Z up, front = -Y = Godot +Z, origin at the bottom centre. at(x, y, z) takes Godot axes (y up, z to the front)."""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CITY = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
sys.path.insert(0, os.path.join(REPO, "source_art/env/city_house_mid/scripts"))
sys.argv.append("lean")  # build_house_mid.py stops without a house's name; it builds nothing on import
import build_house_mid  # noqa: E402,F401  (it also makes the small house's kit importable)
import build_house as small  # noqa: E402
from build_house_mid import *  # noqa: E402,F403  (rng and parts are shared)
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

GOODS, CLOTH, SMOKE, RUIN = 2, 3, 4, 5
SLOTS = ["town_thatch", "town_timber", "town_goods", "town_cloth", "town_smoke", "town_ruin"]
TAU = math.tau

# sRGB; the picture keeps red for cloth
RED, PLAIN, YELLOW = (0.62, 0.10, 0.07), (0.72, 0.65, 0.50), (0.74, 0.53, 0.14)
CLAY, DARKCLAY, PALECLAY = (0.52, 0.33, 0.21), (0.27, 0.20, 0.16), (0.70, 0.58, 0.44)
WEAVE, GRAIN, GREENS, FISH = (0.55, 0.43, 0.24), (0.78, 0.62, 0.32), (0.30, 0.38, 0.16), (0.52, 0.47, 0.42)
MEAT, IRON, SALT, WATER = (0.42, 0.14, 0.11), (0.17, 0.16, 0.16), (0.86, 0.84, 0.80), (0.035, 0.05, 0.055)
SOOT, ROPE = (0.05, 0.045, 0.04), (0.45, 0.36, 0.22)


def at(x, y, z):
    return Vector((x, -z, y))


def tint(c, by=0.08):
    k = 1 + rng.uniform(-by, by)
    return tuple(min(1.0, q * k) for q in c)


def mix(a, b, t):
    t = min(1.0, max(0.0, t))
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def lathe(name, base, rows, col, sides=12, lean=0.0):
    """Turned clay, baskets, heaps: rows of (radius, height, colour or None), closed at both ends."""
    p = Part(name, GOODS)
    p.col = []
    turn = rng.uniform(0, 1)
    rings = []
    for r, h, c in rows:
        rings.append([p.v(*(Vector(base) + Vector((r * math.cos(TAU * (k + turn) / sides) + lean * h, r * math.sin(TAU * (k + turn) / sides), h)))) for k in range(sides)])
        p.col += [(*(c or col), 0.0)] * sides
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            p.faces.append(((a[k], a[j], b[j], b[k]), ((0, 0),) * 4))
    p.faces.append((tuple(reversed(rings[0])), ((0, 0),) * sides))
    p.faces.append((tuple(rings[-1]), ((0, 0),) * sides))
    return p


def jar(base, w, h, col=None):
    c, r = tint(col or rng.choice((CLAY, CLAY, DARKCLAY, PALECLAY)), 0.12), w / 2
    dark = tuple(q * 0.62 for q in c)
    lathe("jar", base, [(r * .45, 0, None), (r * .8, h * .18, None), (r, h * .48, None), (r * .95, h * .66, None), (r * .6, h * .84, None), (r * .52, h * .90, dark), (r * .72, h, None),
                        (r * .58, h, None), (r * .45, h * .86, SOOT)], c)


def bowl(base, w, h, col=None):
    c, r = tint(col or CLAY), w / 2
    lathe("bowl", base, [(r * .4, 0, None), (r * .8, h * .5, None), (r, h, None), (r * .88, h, None), (r * .5, h * .55, tuple(q * .6 for q in c))], c, 10)


def dish(base, w, h):
    lathe("dish", base, [(w * .32, 0, None), (w * .1, h * .25, None), (w * .1, h * .6, None), (w * .5, h * .9, None), (w * .5, h, None), (w * .35, h * .92, None)], tint(CLAY), 10)


def tub(base, w, h, fill=None, heap=0.0, col=WEAVE):
    """An open basket; `fill` = the colour of what it holds, `heap` = how far that stands above the rim."""
    c, r = tint(col, 0.12), w / 2
    band = tuple(q * .72 for q in c)
    rows = [(r * .78, 0, None), (r * .9, h * .3, band), (r * .95, h * .34, None), (r, h * .7, band), (r, h * .74, None), (r * 1.03, h * .95, band), (r * 1.0, h, band), (r * .9, h, None)]
    if fill:
        rows += [(r * .88, h * .93, tint(fill)), (r * .55, h * .93 + heap * .7, tint(fill)), (r * .1, h * .93 + heap, tint(fill))]
    else:
        rows += [(r * .8, h * .3, SOOT)]
    lathe("tub", base, rows, c, 12)


def slab(name, x0, x1, y0, y1, z0, z1, col, slot=GOODS):
    """A plain box in Godot axes."""
    p = Part(name, slot)
    p.col = [(*tint(col, 0.05), 0.0)] * 8
    ids = [p.v(*at(x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        p.faces.append((tuple(ids[i] for i in f), ((0, 0),) * 4))
    return p


def lump(name, c, size, col, seed=0):
    """A squashed uneven ball: a cut of meat, a fish, a root, a stone."""
    p, q = Part(name, GOODS), []
    p.col = []
    rows = 5
    for a in range(rows):
        t = math.pi * (a + 0.5) / rows
        ring = []
        for k in range(7):
            f = TAU * (k + a * .5) / 7
            r = 1 + rng.uniform(-.14, .14)
            ring.append(p.v(c[0] + size[0] * math.sin(t) * math.cos(f) * r, c[1] + size[1] * math.sin(t) * math.sin(f) * r, c[2] + size[2] * math.cos(t)))
            p.col.append((*tint(col, .15), 0.0))
        q.append(ring)
    for a, b in zip(q, q[1:]):
        for k in range(7):
            p.faces.append(((a[k], b[k], b[(k + 1) % 7], a[(k + 1) % 7]), ((0, 0),) * 4))
    p.faces.append((tuple(q[0]), ((0, 0),) * 7))
    p.faces.append((tuple(reversed(q[-1])), ((0, 0),) * 7))


def sheet(top, down, cols, swing=1.0, n=6, sag=0.0, ragged=0.03, hold=0):
    """Hanging cloth or mat: `top` = points along its upper edge, `down` = its fall as a vector. cols = colour per strip along the
    top. `hold` = 1 when the far edge is tied too (an awning): it then only swells in the middle. Two-sided, so it is one skin."""
    top = [Vector(q) for q in top]
    m = len(top)
    p = Part("cloth", CLOTH)
    p.col, p.open = [], True
    ids = []
    ends = [rng.uniform(-ragged, ragged) for _ in top]
    for a in range(n + 1):
        t = a / n
        for i, q in enumerate(top):
            v = q + Vector(down) * (t * (1 + (ends[i] if a == n else 0)))
            v.z -= sag * math.sin(math.pi * t) * (0.6 + 0.4 * math.sin(math.pi * i / max(1, m - 1)))
            ids.append(p.v(*v))
            c = cols[min(len(cols) - 1, int(i * len(cols) / m))]
            shade = 1 - .10 * (i % 2)
            p.col.append((*(q2 * shade for q2 in c), swing * (math.sin(math.pi * t) * .5 if hold else t ** 1.4)))
    for a in range(n):
        for i in range(m - 1):
            f = (a * m + i, a * m + i + 1, (a + 1) * m + i + 1, (a + 1) * m + i)
            p.faces.append((tuple(ids[k] for k in f), ((0, 0),) * 4))


def strips(a, b, count, wide, drop, cols, swing=1.0, uneven=.12):
    """Separate strips of cloth over a line from a to b."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    for i in range(count):
        mid_ = a.lerp(b, (i + .5) / count) + Vector((0, 0, rng.uniform(-.01, .01)))
        fall = drop * (1 + rng.uniform(-uneven, uneven))
        sheet([mid_ + d * wide * k for k in (-.5, -.17, .17, .5)], (0, 0, -fall), [tint(cols[i % len(cols)])], swing, 5)


def line(a, b, sag=0.25, r=0.014, swing=0.35, n=8):
    """A slack rope; it swings with what hangs from it. Returns its points."""
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, k / n) - Vector((0, 0, sag * 4 * (k / n) * (1 - k / n))) for k in range(n + 1)]
    p = Part("line", CLOTH)
    p.col = []
    s, t = small.frame(b - a)
    rings = []
    for k, q in enumerate(pts):
        rings.append([p.v(*(q + (s * math.cos(TAU * i / 4) + t * math.sin(TAU * i / 4)) * r)) for i in range(4)])
        p.col += [(*ROPE, swing * math.sin(math.pi * k / n))] * 4
    for u, v in zip(rings, rings[1:]):
        for i in range(4):
            p.faces.append(((u[i], u[(i + 1) % 4], v[(i + 1) % 4], v[i]), ((0, 0),) * 4))
    p.faces.append((tuple(reversed(rings[0])), ((0, 0),) * 4))
    p.faces.append((tuple(rings[-1]), ((0, 0),) * 4))
    return pts


def ring_of_rope(c, r, tube=0.02, axis="z"):
    """Coiled rope, a jar's straw ring."""
    p = Part("coil", GOODS)
    p.col = []
    ids = []
    for k in range(12):
        f = TAU * k / 12
        out = Vector((math.cos(f), math.sin(f), 0))
        for i in range(5):
            g = TAU * i / 5
            q = out * (r + tube * math.cos(g)) + Vector((0, 0, tube * math.sin(g)))
            ids.append(p.v(*(Vector(c) + (q if axis == "z" else Vector((q.z, q.x, q.y))))))
            p.col.append((*tint(ROPE, .1), 0.0))
    for k in range(12):
        for i in range(5):
            f = (k * 5 + i, ((k + 1) % 12) * 5 + i, ((k + 1) % 12) * 5 + (i + 1) % 5, k * 5 + (i + 1) % 5)
            p.faces.append((tuple(ids[q] for q in f), ((0, 0),) * 4))


def split_wall(a, b, z0, z1, thick=.05, rough=.05, wide=.21, out=.015, skip=0.0, lean=0.0):
    """Upright split boards from a to b (x, y), outer face on the line, normal to the right of a->b."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    d = (b - a).normalized()
    nrm = Vector((d.y, -d.x, 0))
    n = max(1, round((b - a).length / wide))
    for k in range(n):
        if skip and 0 < k < n - 1 and rng.random() < skip:
            continue
        t0, t1 = (b - a).length * k / n + .003, (b - a).length * (k + 1) / n - .003
        back, top = rng.uniform(0, out), z1 - rng.uniform(0, rough)
        turned = Part("wall_board", TI)
        q = [a + d * t0 - nrm * back, a + d * t1 - nrm * back, a + d * t1 - nrm * (back + thick), a + d * t0 - nrm * (back + thick)]
        band, u0, tilt = "board%d" % rng.randrange(small.WALL_BANDS), rng.uniform(0, 4), d * rng.uniform(-lean, lean)
        turned.loft([[tuple(v + Vector((0, 0, z)) + tilt * (z - z0)) for v in q] for z in (z0, top)],
                    lambda i, e, j, u0=u0, band=band: (u0 + (z0, top)[i], band_v(band, (0, t1 - t0, 0, .05, 0)[j] if j > e else (0, 0, 0, 0)[e])), lambda _e, _i, co, band=band: (co.x, band_v(band, .05 + .02 * co.y % .1)))


def dark(x0, x1, y0, y1, z0, z1):
    """A near-black panel in Godot axes: what lies behind an opening."""
    slab("dark", x0, x1, y0, y1, z0, z1, SOOT)


def pots(count, around, r, size=(.22, .40)):
    for k in range(count):
        f = TAU * k / count + rng.uniform(-.3, .3)
        w = rng.uniform(*size)
        jar((around[0] + math.cos(f) * r, around[1] + math.sin(f) * r, around[2]), w, w * rng.uniform(1.0, 1.35))


def coloured(name):
    """A material that uses the vertex colours: the exporter leaves them out otherwise."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    c = tree.nodes.new("ShaderNodeVertexColor")
    c.layer_name = "Color"
    shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    tree.links.new(c.outputs[0], shader.inputs["Base Color"])
    tree.links.new(c.outputs[1], shader.inputs["Alpha"])
    return m


def finish(name, out):
    """Joins the parts into one mesh with up to four surfaces and writes models/SM_<name>.glb. Returns (triangles, problems)."""
    bad, groups = [], {}
    bm = bmesh.new()
    uv, col = bm.loops.layers.uv.new("UVMap"), bm.loops.layers.float_color.new("Color")
    round_faces = []
    for p in parts:
        if not p.faces:
            continue
        if p.name in small.ROUND:
            round_faces.append(p.name)
        one = bmesh.new()
        l1, l2 = one.loops.layers.uv.new("UVMap"), one.loops.layers.float_color.new("Color")
        vs = [one.verts.new(v) for v in p.verts]
        cols = getattr(p, "col", None)
        for ids, q in p.faces:
            if len(set(ids)) < 3:
                continue
            f = one.faces.new([vs[i] for i in ids])
            f.material_index = p.mat
            f.smooth = True
            for lp, i, t in zip(f.loops, ids, q):
                lp[l1].uv = (t[0] / small.SHEET, t[1] / small.SHEET)
                c = cols[i] if cols else (1, 1, 1, 0)
                lp[l2] = tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c[:3]) + (c[3],)
        if not getattr(p, "open", False):
            bmesh.ops.recalc_face_normals(one, faces=one.faces)
            if any(len(e.link_faces) != 2 for e in one.edges):
                bad.append(p.name + " is open")
        bmesh.ops.triangulate(one, faces=one.faces)
        limit = math.radians(80 if p.name in small.ROUND or p.mat in (GOODS, CLOTH, SMOKE) and p.name != "slab" else 40)
        for e in one.edges:
            e.smooth = getattr(p, "open", False) or (e.is_manifold and e.calc_face_angle(0) < limit)
        me = bpy.data.meshes.new("part")
        one.to_mesh(me)
        one.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    whole = bpy.data.meshes.new("whole")
    bm.to_mesh(whole)
    used = sorted({f.material_index for f in whole.polygons})
    bpy.ops.object.select_all(action="DESELECT")
    for i in used:  # one mesh for each material: with several in one, Blender 5.2 exports only the first one's colours
        one = bm.copy()
        bmesh.ops.delete(one, geom=[f for f in one.faces if f.material_index != i], context="FACES")
        for f in one.faces:
            f.material_index = 0
        label = "SM_" + name + ("_" + SLOTS[i][5:] if len(used) > 1 else "")
        me = bpy.data.meshes.new(label)
        one.to_mesh(me)
        one.free()
        me.materials.append(bpy.data.materials.get(SLOTS[i]) or coloured(SLOTS[i]))
        me.color_attributes.active_color = me.color_attributes["Color"]
        me.color_attributes.render_color_index = me.color_attributes.active_color_index
        ob = bpy.data.objects.new(label, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
    bm.free()
    me = whole
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, "SM_%s.glb" % name), export_format="GLB", use_selection=True, export_animations=False, export_yup=True,
                              export_tangents=False, export_vertex_color="MATERIAL")
    tris = len(me.polygons)
    lo = [min(v.co[i] for v in me.vertices) for i in range(3)]
    hi = [max(v.co[i] for v in me.vertices) for i in range(3)]
    print("PIECE %-26s %6d triangles  x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f  %s" % (name, tris, lo[0], hi[0], lo[2], hi[2], -hi[1], -lo[1], bad[:3] or ""))
    parts.clear()
    return tris, bad


def post(x, z, r, y0, y1, taper=.12, crook=.02):
    """An upright pole at Godot x, z."""
    pole("post", [at(x, y0, z), at(x + jit(crook), (y0 + y1) / 2, z + jit(crook)), at(x, y1, z)], r, 8, taper)


def rail(a, b, r=.03, n=4, w=.012, sides=5):
    pole("batten", wobble(at(*a), at(*b), n, w), r, sides)


def lash_at(ropes, x, y, z, side):
    """A rope cross; side = "x" on a wall facing the front or back, "z" on one facing left or right."""
    lash(ropes, x if side == "x" else -z, y, "x" if side == "x" else "y", -z if side == "x" else x)


def slab_board(x, z, wx, wz, y):
    board("guard", x - wx / 2, x + wx / 2, -z - wz / 2, -z + wz / 2, y, y + .06, "x")


def vine_wrapped_pole(a, b, r, taper=.3, n=6, w=.05):
    pole("sweep", wobble(at(*a), at(*b), n, w), r, 9, taper)


def kerb(half, top):
    """A square well rim of split boards with corner posts, dark water inside."""
    for sx, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        post(sx * half, sz * half, .075, -.45, top + .18, .1, .01)
    for k in range(3):
        y0, y1 = -.1 + k * (top + .1) / 3, -.1 + (k + 1) * (top + .1) / 3 - .01
        band = small.DOOR_BAND if k == 2 else None
        y0 -= .35 if k == 0 else 0  # the ground is worn down round a well
        for s in (1, -1):
            f0, f1 = sorted((s * (half + .02), s * (half - .03)))
            board("kerb", -half - .12, half + .12, f0, f1, y0, y1, "x", band=band if s < 0 else None)
            shift(lambda: board("kerb", -half - .12, half + .12, -.025, .025, y0 + .02, y1 + .01, "x"), s * half, 0, 0, 1)
    slab("water", -half + .04, half - .04, .30, .34, -half + .04, half - .04, WATER)


def run(pieces, seed):
    """Builds the pieces named on the command line, or all of `pieces`, into models/ (or the folder after "out=")."""
    args = [a for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) if a != "lean"]
    out = next((a[4:] for a in args if a.startswith("out=")), os.path.join(CITY, "models"))
    wanted = [a for a in args if "=" not in a]
    unknown = [w for w in wanted if w not in pieces]
    if unknown:
        sys.exit("no such piece: %s (have %s)" % (unknown, sorted(pieces)))
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    broken = []
    for i, name in enumerate(pieces):
        if wanted and name not in wanted:
            continue
        parts.clear()
        rng.seed(seed + i)
        pieces[name]()
        if finish(name, out)[1]:
            broken.append(name)
    if broken:
        sys.exit("PIECES with open parts: %s" % broken)
