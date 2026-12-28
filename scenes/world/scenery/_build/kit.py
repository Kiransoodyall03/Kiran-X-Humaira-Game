"""Shapes shared by every plant and rock (docs/design/scenery/SCENERY_PLAN.md). Blender axes: Z up, metres.

Vertex colour is read by shaders/foliage.gdshader: r sway, g shade, b random, a dryness.
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
CACHE = os.path.join(HERE, "_cache")
MODELS = os.path.join(OUT, "models")
R = random.Random(0)
UP = Vector((0, 0, 1))


class Geo:
    """Vertices with one UV, colour and normal each; seams simply repeat the vertex."""

    def __init__(self):
        self.v, self.f, self.uv, self.c, self.n, self.m = [], [], [], [], [], []

    def add(self, verts, faces, uvs, cols, normals, mat):
        k = len(self.v)
        self.v += [tuple(q) for q in verts]
        self.uv += uvs
        self.c += [tuple(min(1.0, max(0.0, x)) for x in q) for q in cols]
        self.n += [tuple(q) for q in normals]
        self.f += [tuple(i + k for i in f) for f in faces]
        self.m += [mat] * len(faces)

    def tris(self):
        return sum(len(f) - 2 for f in self.f)

    def top(self):
        return max(q[2] for q in self.v)

    def build(self, name, mats):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        for m in mats:
            me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        me.polygons.foreach_set("material_index", self.m)
        me.polygons.foreach_set("use_smooth", [True] * len(self.f))
        uv = me.uv_layers.new(name="UVMap")
        col = me.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
        col.data.foreach_set("color", np.asarray(self.c, np.float32).ravel())
        idx = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", idx)
        uv.data.foreach_set("uv", np.asarray(self.uv, np.float32)[idx].ravel())
        me.normals_split_custom_set_from_vertices([Vector(q).normalized() for q in self.n])
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def turned(v, axis, a):
    return Matrix.Rotation(a, 3, axis) @ v


def spun(a, tilt=0.0):
    """Unit vector pointing `a` around, raised by `tilt` radians."""
    return Vector((math.cos(a) * math.cos(tilt), math.sin(a) * math.cos(tilt), math.sin(tilt)))


def blade(g, base, a, length, width, lean, droop, segs=4, dry=0.0, mat=0, shade=(0.45, 1.0), sway=1.0, fold=0.0, tip_dry=0.25):
    """A grass blade: starts `lean` radians off vertical toward `a`, and bends over by `droop` more on the way up."""
    side, out, rnd, p = spun(a + math.pi / 2), spun(a), R.random(), Vector(base)
    vs, uv, col, nor = [], [], [], []
    for i in range(segs + 1):
        t = i / segs
        ang = lean + droop * t * t
        d = out * math.sin(ang) + UP * math.cos(ang)
        if i:
            p = p + d * (length / segs)
        w = width * 0.5 * (0.55 + 1.1 * t if t < 0.4 else 1.0 - ((t - 0.4) / 0.6) ** 1.6)
        face = side.cross(d).normalized()
        n = (face * 0.55 + UP * 0.8).normalized()
        c = (sway * t ** 1.5, shade[0] + (shade[1] - shade[0]) * min(1, t * 1.6), rnd, dry + tip_dry * t * t)
        rows = [p] if i == segs else [p - side * w, p + side * w] if not fold else [p - side * w, p - face * w * fold, p + side * w]
        vs += rows
        uv += [(0.5, t)] * len(rows)
        col += [c] * len(rows)
        nor += [n] * len(rows)
    k = 3 if fold else 2
    faces = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(segs - 1) for j in range(k - 1)]
    b = (segs - 1) * k
    faces += [(b + j, b + j + 1, b + k) for j in range(k - 1)]
    g.add(vs, faces, uv, col, nor, mat)
    return p


def tube(g, pts, radii, sides, mat, band=(0.0, 1.0), px_v=1.0, sway=None, shade=None, dry=0.0, u_turns=1.0, cap=False):
    """A tapering limb. UV: U round the limb inside `band`, V along it in metres * px_v."""
    pts, rnd = [Vector(p) for p in pts], R.random()
    n, frame = len(pts), None
    vs, uv, col, nor, run = [], [], [], [], 0.0
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        if frame is None:
            frame = d.orthogonal().normalized()
        frame = (frame - d * frame.dot(d)).normalized()
        other = d.cross(frame)
        if i:
            run += (p - pts[i - 1]).length
        for s in range(sides + 1):
            q = s / sides
            o = frame * math.cos(q * math.tau) + other * math.sin(q * math.tau)
            vs.append(p + o * radii[i])
            nor.append(o)
            uv.append((band[0] + (band[1] - band[0]) * ((q * u_turns) % 1.0 if q < 1 or u_turns != 1 else 1.0), run * px_v))
            col.append((sway[i] if sway else 0.0, shade[i] if shade else 1.0, rnd, dry))
    k = sides + 1
    faces = [(i * k + s, i * k + s + 1, (i + 1) * k + s + 1, (i + 1) * k + s) for i in range(n - 1) for s in range(sides)]
    if cap:
        faces.append(tuple((n - 1) * k + s for s in range(sides)))
    g.add(vs, faces, uv, col, nor, mat)


def card(g, base, along, face, w, h, cell, mat, sway, shade, dry, normal, bend=0.0, normal_mix=0.75):
    """A leaf card: its stem end at `base`, growing `along`, turned to `face`. `cell` = (u0, v0, u1, v1), stem at v0."""
    along = along.normalized()
    side = along.cross(face).normalized()
    face = side.cross(along).normalized()
    rnd = R.random()
    if R.random() < 0.5:
        cell = (cell[2], cell[1], cell[0], cell[3])
    rows = ((0.0, 0.0), (0.5, 0.0), (1.0, 1.0)) if bend else ((0.0, 0.0), (1.0, 0.0))
    vs, uv, col, nor = [], [], [], []
    for t, b in rows:
        p = Vector(base) + along * h * t - face * bend * h * b
        for s in (-1, 1):
            vs.append(p + side * s * w / 2)
            uv.append((cell[0] if s < 0 else cell[2], cell[1] + (cell[3] - cell[1]) * t))
            col.append((sway * (0.7 + 0.3 * t), shade * (0.8 + 0.2 * t), rnd, dry))
            nor.append((normal * normal_mix + face * (1 - normal_mix) * (1 if face.dot(normal) >= 0 else -1)).normalized())
    g.add(vs, [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(len(rows) - 1)], uv, col, nor, mat)


class Skeleton:
    """Branches grown toward points scattered in the crown (space colonisation), so limbs fork and reach like real ones."""

    def __init__(self, trunks, points, step, reach, kill, seed, pull=0.0, rounds=200, wander=0.08):
        """trunks: one or more runs of points, all from the same root (the first point of the first)."""
        rng = np.random.default_rng(seed)
        self.pos, self.par = [np.array(trunks[0][0], float)], [-1]
        for trunk in trunks:
            for k, p in enumerate(trunk[1:]):
                self.par.append(len(self.pos) - 1 if k else 0)
                self.pos.append(np.array(p, float))
        pts = np.asarray(points, float)
        for _ in range(rounds):
            if not len(pts):
                break
            P = np.asarray(self.pos)
            d = np.linalg.norm(pts[:, None] - P[None], axis=2)
            near, dist = d.argmin(1), d.min(1)
            grow = {}
            for i in np.where(dist < reach)[0]:
                v = pts[i] - P[near[i]]
                grow.setdefault(near[i], []).append(v / (np.linalg.norm(v) + 1e-9))
            if not grow:
                break
            for k, vs in grow.items():
                v = np.mean(vs, 0) + rng.normal(0, wander, 3) + np.array([0, 0, pull])
                v /= np.linalg.norm(v) + 1e-9
                self.pos.append(P[k] + v * step)
                self.par.append(int(k))
            P = np.asarray(self.pos)
            d = np.linalg.norm(pts[:, None] - P[None], axis=2).min(1)
            pts = pts[d > kill]
        n = len(self.pos)
        self.kids = [[] for _ in range(n)]
        for i, p in enumerate(self.par):
            if p >= 0:
                self.kids[p].append(i)

    def radii(self, tip, power=2.3, trunk=None):
        """Each limb is as thick as everything it carries (da Vinci's rule), scaled so the foot is `trunk` thick."""
        r = np.zeros(len(self.pos))
        for i in reversed(range(len(self.pos))):
            r[i] = tip if not self.kids[i] else sum(r[k] ** power for k in self.kids[i]) ** (1 / power)
        if trunk:
            f = np.clip((r - tip) / (r[0] - tip + 1e-9), 0, 1)
            r = tip + f * (trunk - tip)
        return r

    def chains(self):
        """Runs of nodes: each limb follows its thickest child, so forks stay joined to the parent."""
        size = np.ones(len(self.pos))
        for i in reversed(range(len(self.pos))):
            if self.par[i] >= 0:
                size[self.par[i]] += size[i]
        out, todo = [], [(0, [])]
        while todo:
            i, run = todo.pop()
            while True:
                run.append(i)
                ks = sorted(self.kids[i], key=lambda k: -size[k])
                todo += [(k, [i]) for k in ks[1:]]
                if not ks:
                    break
                i = ks[0]
            if len(run) > 1:
                out.append(run)
        return out


def limbs(g, sk, radii, mat, band, px_v, min_r, height, sides=(10, 4), flare=0.0):
    """Draws the skeleton's limbs that are thicker than min_r."""
    big = radii[0]
    for run in sk.chains():
        run = [i for k, i in enumerate(run) if k == 0 or radii[i] >= min_r]
        if len(run) < 2:
            continue
        pts, rr = [sk.pos[i] for i in run], [radii[i] for i in run]
        if len(run) > 1 and run[0] != 0:
            rr[0] = min(rr[0], rr[1] * 1.15)  # a side limb starts at its own thickness, inside the parent
        else:
            rr = [r * (1 + flare * max(0, 1 - p[2] / 0.6) ** 2) for r, p in zip(rr, pts)]
        s = max(sides[1], round(sides[0] * (max(rr) / big) ** 0.5))
        sway = [min(1, (p[2] / height)) ** 2 * (0.25 + 0.75 * (1 - r / big)) for p, r in zip(pts, rr)]
        turns = max(1, round(max(rr) * math.tau * 1.0))
        tube(g, pts, rr, s, mat, band, px_v, sway, [0.55 + 0.45 * min(1, r / big * 3) for r in rr], u_turns=1)


def reset(seed):
    global R
    bpy.ops.wm.read_factory_settings(use_empty=True)
    R.seed(seed)


def export(obs, name, tangents=True):
    os.makedirs(MODELS, exist_ok=True)
    path = os.path.join(MODELS, name + ".glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_animations=False,
                              export_yup=True, export_tangents=tangents, export_vertex_color="ACTIVE", export_all_vertex_colors=False)
    print("SCENERY wrote", path)
