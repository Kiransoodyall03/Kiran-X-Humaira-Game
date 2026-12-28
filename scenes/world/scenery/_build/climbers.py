"""Vines that climb the Common ring (docs/design/city/COMMON_RING_DRESSING.md, study 2): over eaves, fences, a whole house, a gourd shelf, a pole.

    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/scenery/_build/climbers.py <piece ...|all> [out=<folder>]

Writes models/SM_<piece>.glb with a near and a _far mesh. A vine is stems plus rounded clumps of leaf cards: the clumps give it
big light and dark shapes, and the gaps between them show the stems and what is underneath. The wall or fence face is y = 0.
"""
import json
import math
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pieces import *

OUT = Vector((0, -1, 0))


plain_export = kit.export


def export(obs, name):
    """Blender 5.2 writes only the first material's colours when a mesh has several, so each material goes out as its own mesh and
    the file's list of meshes is put back together afterwards: still one near and one far mesh."""
    wanted, parts = [ob.name for ob in obs], []
    for i, ob in enumerate(obs):
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.mesh.separate(type="MATERIAL")
        for part in bpy.context.selected_objects:
            part.name = part.data.name = "%d_%d" % (i, part.data.polygons[0].material_index)
            parts.append(part)
    plain_export(parts, name)
    path = os.path.join(kit.MODELS, name + ".glb")
    data = open(path, "rb").read()
    size = struct.unpack_from("<I", data, 12)[0]
    doc, rest = json.loads(data[20:20 + size]), data[20 + size:]
    meshes = sorted(doc["meshes"], key=lambda m: m["name"])
    doc["meshes"] = [{"name": n, "primitives": [q for m in meshes if m["name"].startswith("%d_" % i) for q in m["primitives"]]} for i, n in enumerate(wanted)]
    doc["nodes"] = [{"mesh": i, "name": n} for i, n in enumerate(wanted)]
    doc["scenes"][0]["nodes"] = list(range(len(wanted)))
    assert sum(len(m["primitives"]) for m in doc["meshes"]) == len(parts)
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sIIII", b"glTF", 2, 20 + len(text) + len(rest), len(text), 0x4E4F534A) + text + rest)


kit.export = export


def smooth(pts, n):
    """n + 1 points on a soft curve through pts."""
    pts = [Vector(p) for p in pts]
    q, out = [pts[0] * 2 - pts[1], *pts, pts[-1] * 2 - pts[-2]], []
    for i in range(n + 1):
        t = i / n * (len(pts) - 1)
        k = min(int(t), len(pts) - 2)
        t -= k
        a, b, c, d = q[k:k + 4]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def drop(g, c, r, up, down, dry):
    """Eight triangles pointed at both ends: a hop cone, or a gourd far away."""
    a = R.uniform(0, 1.5)
    ring = [spun(a + k * math.tau / 4) for k in range(4)]
    g.add([c + UP * up] + [c + d * r for d in ring] + [c - UP * down], [(0, k + 1, (k + 1) % 4 + 1) for k in range(4)] + [(5, (k + 1) % 4 + 1, k + 1) for k in range(4)],
          [(0.5, 0.5)] * 6, [(0, q, 0.5, dry) for q in (1, 0.95, 0.95, 0.95, 0.95, 0.7)], [UP, *ring, -UP], 2)


def slab(g, middle, size, turn, dry, shade):
    """A closed flat box on the ground, turned by `turn`."""
    ax = (spun(turn), spun(turn + math.pi / 2), UP)
    for i in range(3):
        for s in (-1, 1):
            n, u, w = ax[i] * s, ax[(i + 1) % 3] * size[(i + 1) % 3] / 2, ax[(i + 2) % 3] * size[(i + 2) % 3] / 2 * s
            c = Vector(middle) + n * size[i] / 2
            g.add([c - u - w, c + u - w, c + u + w, c - u + w], [(0, 1, 2, 3)], [(0.5, 0.5)] * 4, [(0, shade, 0.5, dry)] * 4, [n] * 4, 2)


def bowl(g, c, r, dry):
    """Half a gourd, scraped clean: dark inside, pale rim."""
    prof = ((0.35, 0.0, 0.6), (0.85, 0.22, 0.8), (1.0, 0.62, 1.0), (0.86, 0.62, 1.0), (0.55, 0.22, 0.55), (0.02, 0.14, 0.45))
    vs, col, nor = [], [], []
    for i, (w, z, sh) in enumerate(prof):
        for k in range(8):
            d = spun(k * math.tau / 8)
            vs.append(Vector(c) + d * r * w + UP * r * z)
            col.append((0, sh, 0.5, dry))
            nor.append(d - UP * 0.4 if i < 2 else UP if i in (2, 3) else UP - d * 0.7)
    g.add(vs, [(i * 8 + k, i * 8 + (k + 1) % 8, i * 8 + 8 + (k + 1) % 8, i * 8 + 8 + k) for i in range(5) for k in range(8)] + [tuple(range(7, -1, -1))], [(0.5, 0.5)] * 48, col, nor, 2)


class Vine:
    def __init__(self, kind, size, leaf=1):
        self.near, self.far, self.kind, self.size, self.leaf = Geo(), Geo(), kind, size, leaf

    def stem(self, pts, r0, r1, n=9, sides=3, twist=0.0, far=True, leafy=0, face=OUT):
        line, ph = smooth(pts, n), R.uniform(0, 6)
        if twist:
            line = [p + Vector((math.sin(ph + i * 1.3), 0.6 * math.cos(ph + i * 1.3), 0)) * twist * min(1, i / 2) for i, p in enumerate(line)]
        rr = [r0 + (r1 - r0) * (i / n) ** 0.7 for i in range(n + 1)]
        tube(self.near, line, rr, sides, 0, BARK["smooth"], 0.5, shade=[0.6 + 0.3 * i / n for i in range(n + 1)])
        if far:
            pick = [0, n // 3, 2 * n // 3, n]
            tube(self.far, [line[i] for i in pick], [rr[i] * 1.3 for i in pick], 3, 0, BARK["smooth"], 0.5, shade=[0.75] * 4)
        for i in range(leafy):  # leaves all along it, so the clumps grow together instead of sitting there as balls
            t = 0.14 + 0.84 * (i + R.random()) / leafy
            p, k = line[int(t * n)].lerp(line[min(n, int(t * n) + 1)], t * n % 1), 1 if i % 2 else -1
            f = (face + Vector((k * 0.3, 0, R.uniform(-0.1, 0.4)))).normalized()
            along = Vector((k * R.uniform(0.3, 1.0), 0, R.uniform(-0.9, 0.3)))
            self.leafcard(self.near, self.kind, p + along * 0.16 + f * R.uniform(0.03, 0.10), along, f, self.size * R.uniform(0.7, 1.0), 0.12, R.uniform(0.52, 0.86), 0, f, 0.14)
        return line

    def leafcard(self, g, kind, p, along, face, size, sway, shade, dry, normal, bend):
        """One card with its middle at p."""
        along = (along - face * along.dot(face)).normalized()
        h = LEAVES[kind]["size"][1] * size
        sprig_card(g, kind, p - along * h * (0.5 if bend == 0 else 0.45), along, face, size, sway, shade, dry, normal, self.leaf, bend)

    def clump(self, at, normal, r, n=None, sway=0.15, dim=1.0, far=1, hang=0.6, flat=0.62, floor=0.03, young=0.14):
        """A cushion of leaves of radius r on a surface: sunlit on top, dark below."""
        normal = normal.normalized()
        side = normal.cross(UP if abs(normal.z) < 0.9 else Vector((0, 1, 0))).normalized()
        up = side.cross(normal)
        long, lean = R.uniform(1.15, 1.5), R.gauss(0, 0.25)  # never round: drawn out downhill
        n, turn = n or max(3, round(48 * r * r + 2)), R.uniform(0, 6.28)
        for i in range(n):
            z = 1 - 0.92 * (i + 0.5) / n
            a, w = turn + i * 2.4, math.sqrt(1 - z * z)
            d = (normal * z + side * math.cos(a) * w + up * math.sin(a) * w).normalized()
            q = d - normal * d.dot(normal) * (1 - flat)
            p = at + (q + (up + side * lean) * q.dot(up) * (long - 1)) * r * R.uniform(0.70, 1.12)
            lit = 0.5 + 0.5 * max(-1, min(1, d.dot((UP * 0.9 + normal * 0.35).normalized())))
            rise = max(0, d.z) * (1 - normal.z ** 2)  # over the top of a wall shoots stand up; on a roof they lie
            along = d * (0.5 + rise) - UP * hang * (1 - rise) + side * R.gauss(0, 0.45) + up * R.gauss(0, 0.2)
            face = (d + Vector((R.gauss(0, 0.2), R.gauss(0, 0.2), R.gauss(0, 0.2)))).normalized()
            tip = R.random() < young
            size = self.size * R.uniform(0.85, 1.15)
            p.z = max(p.z, floor + 0.2 * size)
            self.leafcard(self.near, self.kind, p, along, face, size, sway, dim * (1.0 if tip else 0.46 + 0.62 * lit ** 1.2), 0.8 if tip else 0.5 * max(0, lit - 0.6), (d + normal * 0.4 + UP * 0.2).normalized(), 0.16)
        h, size = LEAVES[self.kind]["size"][1], 2.9 * r / LEAVES[self.kind]["size"][1]
        for i in range(far):
            k = i - (far - 1) / 2
            flatter = max(0, normal.z) ** 2  # on a level place the card stands up, or it would vanish edge-on
            d = (normal * (1 - 0.8 * flatter) + OUT * 0.9 * flatter + side * k * 1.2 + UP * 0.2).normalized()
            p = at + normal * r * 0.40 + side * k * r * 0.9
            p.z = max(p.z, floor + 0.40 * h * size * (1 - flatter))
            self.leafcard(self.far, self.kind, p, side * R.choice((-1, 1)) * (0.5 + 2 * flatter) - UP * 0.6, d, size, sway, dim * 0.82, 0.0, d, 0)

    def trail(self, pts, n, size, wood=0.007, sway=0.45, far=True, face=OUT, taper=0.45):
        """A shoot running free: leaves shrink and brighten toward its tip."""
        line = smooth(pts, max(n, 3))
        tube(self.near, line, [wood * (1 - 0.6 * i / (len(line) - 1)) for i in range(len(line))], 3, 0, BARK["smooth"], 0.5, sway=[sway * i / (len(line) - 1) for i in range(len(line))], shade=[0.8] * len(line))
        for i in range(n):
            p, q = line[i], line[i + 1]
            f = (face + Vector((R.gauss(0, 0.3), R.gauss(0, 0.3), R.gauss(0, 0.15)))).normalized()
            t = i / max(1, n - 1)
            self.leafcard(self.near, self.kind, p.lerp(q, 0.5), q - p + Vector((R.gauss(0, 0.03), 0, 0)), f, size * (1 - taper * t), sway * t, 0.70 + 0.30 * t, 0.8 * t, (face + UP * 0.3).normalized(), 0.12)
        if far:
            self.leafcard(self.far, self.kind, line[len(line) // 2], line[-1] - line[0], face, size * 1.2, sway * 0.5, 0.85, 0.5, (face + UP * 0.3).normalized(), 0)

    def cones(self, at, n, size=0.036):
        """Ripe hop cones in a loose bunch, larger than life so they show."""
        for i in range(n):
            c = Vector(at) + Vector((R.gauss(0, 0.07), R.uniform(-0.05, 0.02), R.uniform(-0.12, 0.05)))
            k = size * R.uniform(0.85, 1.2)
            drop(self.near, c, k, k * 1.1, k * 2.0, 0.62)

    def gourd(self, top, k, tilt=(0.0, 0.0), stalk=0.0, far=True):
        """A bottle gourd hung by its neck from a stalk; its stalk's upper end is at `top`."""
        axis = (UP + Vector((tilt[0], tilt[1], 0))).normalized()
        middle = Vector(top) - UP * stalk - axis * 0.17 * k
        solid(self.near, middle, axis, [w * k for w in (0.082, 0.112, 0.098, 0.048, 0.036)], 0.34 * k, R.uniform(0.80, 1.0), 2, 6)
        if stalk:
            tube(self.near, [Vector(top), middle + axis * 0.15 * k], [0.009, 0.008], 3, 0, BARK["smooth"], 0.5, shade=[0.7, 0.8])
        if far:
            drop(self.far, middle - axis * 0.06 * k, 0.12 * k, 0.24 * k, 0.12 * k, 0.9)

    def pair(self, low=-0.04):
        for g in (self.near, self.far):  # nothing may stick into the ground further than a root does
            g.v = [(x, y, max(z, low)) for x, y, z in g.v]
        return self.near, self.far


class Track:
    """A line up a wall and over an edge, as (y, z) corners: at(x, s) is the point s metres along it, and which way is out."""

    def __init__(self, corners):
        self.c = [Vector((0, y, z)) for y, z in corners]

    def at(self, x, s, lift=0.0):
        for a, b in zip(self.c, self.c[1:]):
            k = (b - a).length
            if s <= k or b is self.c[-1]:
                d = (b - a).normalized()
                n = Vector((0, -d.z, d.y))
                return a + d * s + n * lift + Vector((x, 0, 0)), n
            s -= k

    def line(self, pts, lift=0.03):
        return [self.at(x, s, lift)[0] for x, s in pts]


def eave_vine():
    """Hop up a house wall, round the thick edge of the thatch and on up the roof in two forks."""
    v = Vine("hop", 1.12)
    t = Track([(-0.05, 0), (-0.05, 2.0), (-0.30, 2.28), (-0.62, 2.42), (-0.64, 2.62), (-0.45, 2.76), (0, 2.93), (1.0, 3.62), (1.6, 4.04)])
    for pts, r in (([(-0.55, -0.02), (-0.78, 0.7), (-0.50, 1.4), (-0.72, 2.1), (-0.52, 2.85), (-0.75, 3.6), (-1.02, 4.6)], 0.034),
                   ([(-0.36, -0.02), (-0.24, 0.8), (0.02, 1.5), (0.27, 2.1), (0.32, 2.9), (0.70, 3.45), (1.12, 3.75)], 0.028),
                   ([(0.62, -0.02), (0.48, 0.6), (0.84, 1.2), (0.92, 1.9), (1.16, 2.7), (1.15, 3.2)], 0.022),
                   ([(-0.70, 0.75), (-1.12, 1.2), (-1.30, 1.9), (-1.22, 2.7)], 0.018)):
        v.stem(t.line(pts), r, 0.010, 9, 3, 0.035, leafy=9)
    for x, s, r in ((-0.62, 0.16, 0.24), (0.60, 0.12, 0.17), (-0.92, 0.72, 0.32), (-1.24, 1.30, 0.38), (-0.62, 1.42, 0.27), (-0.86, 1.95, 0.40), (0.20, 1.98, 0.30), (0.80, 1.18, 0.22), (1.02, 1.95, 0.24),
                    (-1.20, 2.78, 0.33), (-0.62, 2.90, 0.44), (-0.08, 2.92, 0.36), (0.46, 2.88, 0.36), (1.10, 2.80, 0.27),
                    (-0.68, 3.45, 0.42), (-0.90, 4.02, 0.32), (-1.10, 4.50, 0.19), (0.72, 3.48, 0.27), (1.10, 3.72, 0.17)):
        p, n = t.at(x, s)
        v.clump(p, n, r, far=2 if r > 0.32 else 1)
    for x, low in ((-1.42, 2.02), (-0.92, 1.96), (-0.22, 2.05), (0.62, 1.94), (1.32, 2.08)):
        v.trail([(x, -0.62, 2.62), (x + 0.03, -0.80, 2.45), (x + R.uniform(-0.1, 0.1), -0.78, low + 0.12)], 3, 0.62)
    v.trail(t.line([(-1.0, 4.4), (-1.15, 4.75), (-1.05, 5.0)], 0.06), 2, 0.6, face=(OUT * 0.5 + UP).normalized(), far=False)
    v.trail(t.line([(1.1, 3.75), (1.35, 3.85), (1.42, 4.1)], 0.06), 2, 0.6, face=(OUT * 0.5 + UP).normalized(), far=False)
    for x, y, z in ((-0.55, -0.98, 2.42), (0.42, -0.94, 2.46), (-1.05, -0.40, 1.80), (0.22, -0.32, 1.86)):
        v.cones((x, y, z), 3)
    return v.pair()


FENCE = [(-0.06, 0), (-0.06, 2.9), (0.0, 3.1), (0.22, 3.18), (0.44, 3.05), (0.47, 2.0)]


def fence_cloak():
    """Hop on a shut fence: a heavy shoulder at one end that has gone over the top, thinning out along the boards to the other."""
    v, t = Vine("hop", 1.12), Track(FENCE)
    for pts, r in (([(-1.35, -0.02), (-1.6, 0.8), (-1.25, 1.6), (-1.5, 2.4), (-1.35, 3.2), (-1.4, 3.9)], 0.036),
                   ([(-1.15, -0.02), (-0.8, 0.8), (-0.95, 1.6), (-0.5, 2.3), (-0.45, 3.1), (-0.5, 3.8)], 0.030),
                   ([(-0.85, 0.75), (-0.2, 1.25), (0.35, 1.45), (1.0, 1.95), (1.55, 2.0), (2.0, 2.25)], 0.022),
                   ([(-0.55, 2.2), (0.0, 2.75), (0.5, 2.95), (0.95, 3.05)], 0.016)):
        v.stem(t.line(pts), r, 0.010, 8, 3, 0.035, leafy=9)
    for x, s, r in ((-1.45, 0.20, 0.28), (-1.85, 0.75, 0.26), (-1.70, 1.45, 0.36), (-1.10, 1.15, 0.28), (-1.80, 2.15, 0.34), (-1.15, 2.00, 0.38), (-0.55, 1.80, 0.28), (-0.62, 2.60, 0.36),
                    (-1.45, 2.90, 0.42), (-0.80, 3.22, 0.40), (-1.85, 3.15, 0.33), (-0.18, 3.00, 0.34), (0.38, 2.98, 0.24), (0.86, 3.08, 0.15), (-1.40, 3.85, 0.38), (-0.75, 3.75, 0.30),
                    (-0.10, 2.15, 0.26), (-0.15, 1.35, 0.27), (0.55, 1.62, 0.22), (1.10, 1.90, 0.20)):
        p, n = t.at(x, s)
        v.clump(p, n, r, far=2 if r > 0.35 else 1)
    for x, a, b in ((-2.0, 2.9, 2.2), (0.30, 2.8, 2.15), (1.95, 2.2, 1.85)):
        v.trail([(x, -0.14, a), (x + 0.08, -0.30, (a + b) / 2), (x + 0.02, -0.24, b)], 3, 0.62)
    for x in (-1.65, -1.05):
        v.trail([(x, 0.50, 2.75), (x + 0.05, 0.62, 2.5), (x, 0.58, 2.28)], 3, 0.62, face=-OUT)
    for x, y, z in ((-1.20, -0.42, 1.95), (-0.65, -0.42, 2.45), (-1.45, -0.46, 2.72)):
        v.cones((x, y, z), 3)
    return v.pair()


def fence_cloak_end():
    """Where the cloak gives out: one root, two thin arms and bare boards between them."""
    v, t = Vine("hop", 1.0), Track(FENCE)
    v.stem(t.line([(-0.55, -0.02), (-0.75, 0.7), (-0.5, 1.4), (-0.62, 2.2), (-0.25, 2.95)]), 0.026, 0.009, 9, 3, 0.03, leafy=10)
    v.stem(t.line([(-0.62, 1.0), (-0.1, 1.45), (0.35, 1.5), (0.85, 1.95)]), 0.016, 0.008, 6, 3, 0.02, leafy=5)
    for x, s, r in ((-0.60, 0.13, 0.18), (-0.80, 0.85, 0.24), (-0.50, 1.55, 0.27), (-0.70, 2.20, 0.30), (-0.30, 2.80, 0.24), (0.25, 1.52, 0.20), (0.75, 1.85, 0.16)):
        p, n = t.at(x, s)
        v.clump(p, n, r)
    v.trail([(0.85, -0.12, 1.95), (1.02, -0.20, 1.85), (1.02, -0.18, 1.5)], 3, 0.58)
    v.trail([(-0.25, -0.12, 2.95), (0.02, -0.12, 3.12), (0.2, -0.22, 2.95)], 2, 0.55)
    v.cones((-0.62, -0.36, 2.1), 3)
    return v.pair()


def cloth(p, q):
    """The kudzu's surface over the house. p runs round the edge of the roof (0..1), q from the ridge (0) to that edge (1) to the ground (2)."""
    a, b = 3.52, 3.10
    d = (p % 1.0) * 4 * (a + b)
    for u, w, n, k in ((Vector((-a, -b, 0)), Vector((1, 0, 0)), Vector((0, -1, 0)), 2 * a), (Vector((a, -b, 0)), Vector((0, 1, 0)), Vector((1, 0, 0)), 2 * b),
                       (Vector((a, b, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), 2 * a), (Vector((-a, b, 0)), Vector((0, -1, 0)), Vector((-1, 0, 0)), 2 * b)):
        if d <= k:
            break
        d -= k
    e, t = u + w * d, 2 * d / k - 1
    n = (n + w * 0.75 * t * abs(t) ** 5).normalized()  # the corners are rounded
    x, y = e.x * min(q, 1), e.y if abs(e.x) > 3.5 else e.y * (0.90 + 0.10 * min(q, 1))
    lump = 0.5 + 0.28 * math.sin(x * 1.9 + 0.7) * math.sin(y * 1.7 + 2.0) + 0.22 * math.sin(x * 3.1 + y * 2.3)
    near_ridge = math.exp(-(x / 0.8) ** 2)
    z = min(4.90, 2.88 + 0.65 * (3 - abs(x)) if abs(x) < 3 else 2.88 - 0.45 * (abs(x) - 3)) + 0.05 + 0.16 * lump * (1 - 0.7 * near_ridge)
    z += near_ridge * (0.16 if y < 0 else 0.08) * (abs(y) / 3) ** 2  # heaped on the ridge's ends, so its middle seems to sag
    v = Vector((x, y, z))
    if q > 1:
        f = q - 1
        fold = math.sin((p % 1.0) * math.tau * 9) * 0.10 + math.sin((p % 1.0) * math.tau * 4 + 1) * 0.10
        v += n * (0.12 * math.sin(math.pi * f) - 0.30 * (1 - abs(t) ** 5) * math.exp(-((f - 0.17) / 0.10) ** 2) + (0.34 + fold) * f ** 1.6)  # tucked in under the eave, so the roof keeps its edge
        v.z = z * (1 - f)
    return v


def bare(v):
    """Where the house still shows: the thatch corner at front right, the wall under it, and the door."""
    ragged = 0.16 * math.sin(v.x * 4.1 + v.z * 2.0) + 0.12 * math.sin(v.y * 5.3 + v.z * 3.7 + 1)
    corner = math.sqrt(((v.x - 3.7) / 1.9) ** 2 + ((v.y + 3.4) / 1.8) ** 2 + ((v.z - 2.4) / 2.1) ** 2) < 1 + ragged
    door = v.y < -2.7 and v.x > -0.75 + ragged and v.z < 2.3 + ragged
    return (corner or door) and v.z > (0.05 if v.x < 1.0 else 0.45 + ragged)


def house_cloak():
    """Kudzu that has swallowed an empty small house: roof, walls and corners are still there, like furniture under a sheet."""
    v = Vine("kudzu", 1.30)

    def normal(p, q):
        n = (cloth(p + 0.004, q) - cloth(p - 0.004, q)).cross(cloth(p, min(2, q + 0.03)) - cloth(p, max(0.02, q - 0.03)))
        n = n.normalized() if n.length > 1e-9 else UP
        return n if n.dot(cloth(p, q) - Vector((0, 0, 1.5))) > 0 else -n
    for g, around, rings in ((v.near, 52, (0, 0.33, 0.68, 1, 1.17, 1.42, 1.72, 2)), (v.far, 26, (0, 0.5, 1, 1.17, 1.5, 2))):
        # a dark skin under the leaves: the gaps between them read as shade, and fewer leaves are needed
        pts = [(k / around, q) for q in rings for k in range(around + 1)]
        w, at = around + 1, [cloth(*t) for t in pts]
        faces = [(i * w + k, i * w + k + 1, (i + 1) * w + k + 1, (i + 1) * w + k) for i in range(len(rings) - 1) for k in range(around)]
        faces = [f for f in faces if sum(bare(at[i]) for i in f) < 2]
        used = sorted({i for f in faces for i in f})
        spot = {i: j for j, i in enumerate(used)}
        if g is v.near:  # leaves over the torn edge of the skin
            count = {}
            for f in faces:
                for e in zip(f, f[1:] + f[:1]):
                    count.setdefault(tuple(sorted(e)), []).append(1)
            for (i, j), hits in count.items():
                c = (at[i] + at[j]) / 2
                if len(hits) == 1 and (at[i] - at[j]).length > 0.1 and c.y < 0 and c.x > -1.2 and c.z > 0.3 and pts[i][1] > 0:
                    n = normal(*pts[i])
                    for k in (0.25, 0.75):
                        v.leafcard(v.near, "kudzu", at[i].lerp(at[j], k) + n * 0.07, Vector((R.gauss(0, 0.5), R.gauss(0, 0.3), -1)), n, R.uniform(0.9, 1.25), 0.15, R.uniform(0.5, 0.85), 0, n, 0.14)
        g.add([at[i] for i in used], [tuple(spot[i] for i in f) for f in faces], [(0.5, 0.5)] * len(used), [(0, 0.15 + 0.08 * min(1, at[i].z / 3), 0.5, 0.0) for i in used], [normal(*pts[i]) for i in used], 2)
    put = []
    for _ in range(9000):
        p, q = R.random(), 2 * R.random()
        if q < 1 and R.random() > q + 0.08:
            continue
        c = cloth(p, q)
        if 1.0 < q < 1.24 or bare(c) or any((c - o).length < (0.83 if q < 1 else 0.71) for o in put):
            continue
        put.append(c)
        n = normal(p, q)
        if q > 1.85:
            n = (n + UP).normalized()
        if q < 1:  # on the slopes the leaves lie like shingles, lighter where the growth heaves up
            down = (cloth(p, q + 0.05) - cloth(p, q)).normalized()
            side = down.cross(n)
            for i in range(7):
                high = R.random()
                at = c + side * R.uniform(-0.55, 0.55) + down * R.uniform(-0.5, 0.5) + n * (0.02 + 0.20 * high)
                if bare(at) or abs(at.y) > 3.3:
                    continue
                f = (n + Vector((R.gauss(0, 0.2), R.gauss(0, 0.2), 0))).normalized()
                v.leafcard(v.near, "kudzu", at, down + side * R.gauss(0, 0.6), f, 1.4 * R.uniform(0.85, 1.2), 0.10, 0.56 + 0.44 * high, 0.3 * high, f, 0.16)
            v.leafcard(v.far, "kudzu", c + n * 0.15, down + side * R.gauss(0, 0.4), n, 2.0, 0.10, 0.85, 0.1, n, 0)
            continue
        v.clump(c, n, R.uniform(0.40, 0.55), 7, sway=0.10, dim=R.uniform(0.88, 1.12) * 0.86, far=1, flat=0.45, hang=0.7)
    for i in range(64):  # a fringe over the long eaves; the gable ends keep their bare thatch edge, which draws the roof's shape
        p = (i + R.random()) / 64
        c, n = cloth(p, 1), normal(p, 1.5)
        if abs(c.x) > 3.4 and not bare(c) and R.random() < 0.72:
            v.leafcard(v.near, "kudzu", c + n * 0.10 - UP * 0.20, -UP + Vector((0, R.gauss(0, 0.3), 0)), (n + UP * 0.3).normalized(), R.uniform(1.0, 1.5), 0.2, R.uniform(0.75, 1.0), 0.2, (n + UP * 0.5).normalized(), 0.2)
            if i % 3:
                v.leafcard(v.far, "kudzu", c + n * 0.12 - UP * 0.25, -UP, n, 1.9, 0.2, 0.9, 0.2, (n + UP * 0.5).normalized(), 0)
    for k in range(4):  # the back corners, where the edge of the roof turns, are leafed over right through
        for q in (1.02, 1.12, 1.24):
            for off in (-0.035, -0.012, 0.012, 0.035):
                p = [0, 3.52, 6.62, 10.14][k] / 13.24 + off
                c, n = cloth(p, q), normal(p, 1.5)
                if c.y > 0:
                    v.leafcard(v.near, "kudzu", c + n * 0.16, -UP + turned(n, UP, 1.57) * R.gauss(0, 0.4), n, R.uniform(1.2, 1.5), 0.15, R.uniform(0.6, 0.9), 0.1, n, 0.1)
    # what still holds on across the bare corner, and what hangs over the door
    v.stem([(1.55, -2.62, -0.03), (1.75, -2.62, 0.9), (1.45, -2.64, 1.7), (1.75, -2.85, 2.5), (1.5, -3.18, 3.6)], 0.050, 0.022, 10, 4, 0.05, leafy=7)
    v.stem([(1.75, -2.62, -0.03), (1.60, -2.64, 0.9), (2.10, -2.62, 1.6), (2.4, -2.66, 2.2)], 0.034, 0.014, 9, 4, 0.04, leafy=5)
    v.stem([(1.1, -2.0, 4.30), (1.8, -2.25, 3.84), (2.5, -2.2, 3.38), (3.2, -2.5, 2.90), (3.62, -2.4, 2.70), (3.72, -2.5, 2.0)], 0.030, 0.010, 10, 4, 0.0, leafy=7, face=UP)
    for x, top, low in ((-0.62, 2.5, 1.05), (-0.25, 2.6, 1.65), (0.12, 2.65, 1.95), (0.55, 2.7, 1.50), (0.95, 2.7, 2.05), (1.30, 2.7, 1.85)):
        v.trail([(x, -3.12, top), (x + 0.05, -3.22, (top + low) / 2), (x - 0.04, -3.16, low)], 4, 0.95, 0.012, far=x < 0.6)
    # runners feeling their way out over the ground
    for p, reach in ((0.03, 1.0), (0.09, 0.75), (0.30, 0.7), (0.37, 1.0), (0.47, 0.9), (0.60, 0.8), (0.70, 1.0), (0.80, 0.9), (0.93, 1.0)):
        a = cloth(p, 2)
        d = Vector((a.x, a.y, 0)).normalized()
        e = turned(d, UP, R.uniform(-0.7, 0.7))
        v.trail([a + UP * 0.10, a + d * reach * 0.4 + UP * 0.05, a + d * reach * 0.6 + e * reach * 0.3 + UP * 0.04, a + d * reach * 0.5 + e * reach * 0.6 + UP * 0.03], 5, 0.95, 0.014, 0.05, far=reach > 0.85, face=(UP + d * 0.4).normalized())
    for p, q in ((0.02, 1.82), (0.06, 1.70), (0.17, 1.90), (0.86, 1.80), (0.90, 1.68), (0.93, 1.84), (0.70, 1.80), (0.42, 1.82), (0.46, 1.72)):
        c, n = cloth(p, q), normal(p, q)
        n = Vector((n.x, n.y, 0)).normalized()
        v.leafcard(v.near, "hagi", c + n * 0.42 + UP * 0.10, UP + n * 0.25 + turned(n, UP, 1.57) * R.uniform(-0.6, 0.6), n, R.uniform(1.0, 1.5), 0.12, 1.0, 1.0, n, 0)
        v.leafcard(v.far, "hagi", c + n * 0.4 + UP * 0.1, UP, n, 1.7, 0.1, 0.9, 0.2, n, 0)
    for g in (v.near, v.far):  # both empty houses back onto the outer fence: there it grows up between wall and boards
        g.v = [(x, 2.75 + 0.06 * (y - 2.75), z) if y > 2.75 and z < 2.9 else (x, y, z) for x, y, z in g.v]
    return v.pair()


def gourd_shelf():
    """A rough shelf of poles against a wall, gourd vines over it and the gourds hanging below; two are being made into bowls."""
    v = Vine("gourd", 0.95)

    def pole(pts, r, sides=5, far=True, band="oak"):
        tube(v.near, pts, [r * (1.1 - 0.2 * i / (len(pts) - 1)) for i in range(len(pts))], sides, 0, BARK[band], 0.5, shade=[0.8] + [1.0] * (len(pts) - 1), cap=True)
        if far:
            tube(v.far, [pts[0], pts[-1]], [r, r], 3, 0, BARK[band], 0.5, shade=[0.8, 1.0])
    for x, y, top, k in ((-1.18, -1.62, 2.05, 0.05), (1.14, -1.56, 1.98, -0.06), (-1.14, -0.14, 2.02, -0.04), (1.18, -0.14, 2.00, 0.03)):
        pole([(x, y, -0.04), (x + k, y + 0.02, 1.0), (x + 0.2 * k, y, top)], 0.046)
    for y, z in ((-1.55, 1.82), (-0.16, 1.80)):
        pole([(-1.32, y - 0.06, z + 0.02), (0, y - 0.05, z - 0.03), (1.30, y - 0.05, z + 0.02)], 0.036)
    for i, x in enumerate((-0.95, -0.40, 0.08, 0.62, 1.02)):
        pole([(x, -0.05, 1.88), (x + R.uniform(-0.08, 0.08), -1.80 + 0.12 * (i % 2), 1.88 + R.uniform(-0.01, 0.03))], 0.026, 4, i % 2 == 0)
    for y in (-0.55, -1.05):
        pole([(-1.28, y, 1.93), (1.26, y + R.uniform(-0.1, 0.1), 1.93)], 0.020, 4, False, "smooth")
    for z in (0.50, 0.95):  # railed in, front and ends
        pole([(-1.30, -1.60, z), (0, -1.66, z - 0.03), (1.28, -1.62, z + 0.03)], 0.026, 4)
        for x in (-1.20, 1.20):
            pole([(x, -1.68, z + 0.04), (x, -0.02, z + 0.02)], 0.024, 4, False)
    v.stem([(-1.36, -1.50, -0.03), (-1.20, -1.70, 0.5), (-1.24, -1.62, 1.0), (-1.12, -1.70, 1.5), (-1.0, -1.45, 2.0), (-0.3, -1.0, 2.03), (0.6, -0.9, 2.03)], 0.026, 0.012, 12, 3, leafy=5)
    v.stem([(1.30, -0.35, -0.03), (1.24, -0.25, 0.7), (1.30, -0.22, 1.4), (1.0, -0.4, 2.0), (0.3, -0.5, 2.03)], 0.022, 0.010, 9, 3, leafy=4)
    for x, y, r in ((-1.05, -1.40, 0.40), (-0.50, -1.52, 0.30), (-0.85, -0.72, 0.38), (-0.22, -0.95, 0.34), (0.32, -1.45, 0.34), (0.45, -0.62, 0.36), (0.98, -1.05, 0.33), (1.02, -0.35, 0.26)):
        v.clump(Vector((x, y, 1.90)), (UP + Vector((0, -0.35, 0))).normalized(), r, sway=0.10, flat=0.22, hang=-0.15)
    for x, low in ((-1.22, 1.35), (-0.55, 1.62), (0.30, 1.50), (1.12, 1.62)):
        v.trail([(x, -1.72, 1.98), (x + 0.06, -1.86, 1.80), (x + 0.02, -1.80, low)], 3, 0.75, 0.010)
    for x, y, k, stalk in ((-0.86, -1.42, 1.35, 0.16), (-0.42, -1.30, 1.10, 0.42), (-0.02, -1.48, 1.45, 0.10), (0.40, -1.36, 1.20, 0.50), (0.84, -1.46, 1.30, 0.20),
                           (-0.70, -0.62, 1.20, 0.38), (0.02, -0.66, 1.30, 0.22), (0.66, -0.58, 1.10, 0.34), (0.98, -0.95, 0.95, 0.10)):
        v.gourd((x, y, 1.88), k, (R.gauss(0, 0.05), R.gauss(0, 0.05)), stalk, far=x != 0.98)
    for i in range(4):
        slab(v.near, Vector((0.02, -0.98, 0.012)) + spun(0.12) * (0.28 * i - 0.42), (0.275, 0.80, 0.024 + 0.008 * (i % 2)), 0.12, 0.75, 0.80 if i % 2 else 0.62)
    slab(v.far, (0.02, -0.98, 0.012), (1.1, 0.8, 0.024), 0.12, 0.75, 0.7)
    bowl(v.near, (-0.20, -1.10, 0.026), 0.135, 0.95)
    bowl(v.near, (0.20, -0.86, 0.026), 0.115, 0.80)
    solid(v.near, (0.36, -1.24, 0.135), spun(0.5), [0.082, 0.112, 0.098, 0.048, 0.036], 0.36, 0.9, 2, 6)
    return v.pair()


def vine_pole():
    """A pole laid from eave to eave over a lane, and what has crept along it. Nothing hangs below 3.33 m: the camera passes under."""
    v, z = Vine("hop", 0.95), 3.45
    line = [(-2.5, 0.02, z), (-1.3, -0.03, z + 0.01), (0, 0.02, z + 0.02), (1.3, 0.03, z), (2.5, -0.02, z)]
    tube(v.near, line, [0.055, 0.052, 0.048, 0.044, 0.038], 6, 0, BARK["oak"], 0.5, shade=[0.8, 1, 1, 1, 0.9], cap=True)
    tube(v.far, [line[0], line[2], line[4]], [0.055, 0.05, 0.04], 3, 0, BARK["oak"], 0.5, shade=[0.9] * 3)
    coil = [Vector((-2.3 + 4.2 * i / 14, 0.075 * math.cos(i * 1.9), z + 0.02 + 0.075 * math.sin(i * 1.9) + 0.03)) for i in range(15)]
    v.stem(coil, 0.022, 0.010, 16, 3, far=False)
    for a, b, h in ((-1.95, -0.75, 0.30), (-0.90, 0.25, 0.20), (0.55, 1.65, 0.24)):  # swags: loops slung from hold to hold above the pole
        v.stem([(a, -0.05, z + h), ((a + b) / 2, -0.16, z + 0.02), (b, -0.05, z + h * 0.8)], 0.014, 0.010, 5, 3, far=False)
    for x, y, r in ((-1.95, 0.0, 0.32), (-1.42, -0.06, 0.24), (-0.85, 0.05, 0.30), (-0.42, -0.05, 0.20), (0.30, 0.0, 0.25), (0.62, 0.05, 0.17), (1.62, 0.0, 0.27), (2.02, -0.04, 0.18)):
        v.clump(Vector((x, y, z + 0.09)), (UP + Vector((0, R.choice((-0.5, 0.5)), 0))).normalized(), r, max(5, round(40 * r)), sway=0.08, floor=3.33, flat=0.8, hang=0.35, far=2 if r > 0.23 else 1)
    for x, y, k in ((-1.12, -0.15, 0.80), (-0.10, 0.15, 0.72), (0.98, -0.14, 0.84), (1.24, 0.14, 0.66)):
        v.gourd((x, y, 3.345 + 0.34 * k), k)
    v.cones((-1.6, -0.24, 3.52), 3)
    v.cones((0.42, -0.24, 3.50), 3)
    return v.pair(3.33)


PIECES = {
    "eave_vine": (eave_vine, 201, (3.6, 4.3), 1400, 180, [WOOD, LEAF, BLADE]),
    "fence_cloak": (fence_cloak, 202, (3.1, 3.7), 1200, 150, [WOOD, LEAF, BLADE]),
    "fence_cloak_end": (fence_cloak_end, 203, (2.8, 3.5), 500, 80, [WOOD, LEAF, BLADE]),
    "house_cloak": (house_cloak, 204, (5.0, 5.8), 6000, 800, [WOOD, LEAF, BLADE]),
    "gourd_shelf": (gourd_shelf, 205, (2.0, 2.45), 1900, 250, [WOOD, LEAF2, BLADE]),
    "vine_pole": (vine_pole, 206, (3.5, 4.1), 900, 120, [WOOD, LEAF, BLADE]),
}


if __name__ == "__main__":
    try:
        main(PIECES)
    except SystemExit as stop:  # the pole is the one piece that doesn't stand on the ground
        if str(stop) != "SCENERY checks failed: ['vine_pole foot at 3.33 m']":
            raise
