"""Generic mesh helpers for the guardian kit build scripts (moved out of build_props.py; run inside Blender).

Meshes are built as plain (verts, faces, per-face tags) tuples, then turned into Blender objects with part(). Tags are
palette tags from geo.PALETTE. Blender metres, Z up, the man faces -Y.

    from gkit import shapes
    from gkit.shapes import lathe, sweep, part, ...

Constants
    TAU                      2 pi.
    Z2Y, Z2X, Z2NY           4x4 rotations taking a lathe's +Z axis onto +Y / +X / -Y.
Mesh tuples
    outward(v, f, t)         Flips a closed shell's faces so its signed volume is positive (normals out).
    merge(*meshes)           Concatenates mesh tuples into one.
    place(mesh, m)           Transforms a mesh tuple's verts by the 4x4 matrix m.
    lathe(profile, segs, tags)   Closed surface of revolution of [(r, h), ...] round +Z; r == 0 points are poles.
    prism(outline, y0, y1, tag)  Polygon [(x, z), ...] extruded along Y into a closed solid.
    frustum(tri, y0, y1, k, tag) Triangle extruded along Y with its far face scaled by k (cast relief tooth).
    dome(a, h, segs, tag)    Rivet head: spherical cap of base radius a, height h on +Z.
    rrect(x0, x1, z0, z1, r, corners, segs)  Rounded-rectangle outline in XZ (seen from -Y) plus outward 2D normals.
    box(x0, x1, z0, z1, y0, y1, tag)  Axis-aligned box.
    fillet(points, segs, closed)  [(x, y, radius), ...] polyline with each corner of radius > 0 rounded by an arc.
    catmull(pts, step, closed)   Centripetal Catmull-Rom spline through pts, sampled about every step metres.
    sweep(path, profile, tag, closed, frame, up)  Tube of a 2D profile (or profile(i, s)) along a path, capped unless
                             closed; parallel-transported frames unless frame(i) -> (N, B) is given.
    circle(r, n)             n points on a circle of radius r (a 2D profile).
    rope_profile(r, n, phase)    Three-strand rope cross-section turned by phase.
    rope_loop(ctrl, d, n)    Closed twisted rope of diameter d through control points.
    rope_wrap(h0, h1, core, d, to_world, n)  Rope wound round a cylinder core along +Z, coils touching, ends tucked.
Blender objects
    part(name, mesh, sharp, mods)  Object from a mesh tuple, one clay_<tag> slot per tag, modifiers applied, smooth
                             shaded, sharp above sharp degrees (None: smooth everywhere, for ropes).
    bevel(width, segs)       A ("BEVEL", props) modifier spec for part(mods=...): angle-limited at 40 degrees.
    remove(obj)              Deletes an object and its mesh.
    join(name, objs)         Joins objects into the first and names it (object and mesh).
    finish(obj, main, piece, bone, level, export)  geo.finish keeping every tag the faces use as its own slot (main
                             first), then applies weighted normals; sets obj["export"] if export is given.
    extent(obj)              (min, max) numpy corners of the mesh's local vertex coordinates.
Checks
    stats(obj)               tris, loose, nonmanifold, islands and inward (non-positive volume) island counts.
    near(a, b, tol)          abs(a - b) <= tol (default 1 cm).
    Checker(piece)           check = Checker("props"); check(name, ok, detail) prints "PROPS check ok  |FAIL ..." and
                             collects failed names in check.fails.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from . import geo

TAU = 2 * math.pi
Z2Y, Z2X = Matrix.Rotation(-math.pi / 2, 4, "X"), Matrix.Rotation(math.pi / 2, 4, "Y")  # lathe axis +Z onto +Y / +X
Z2NY = Matrix.Rotation(math.pi / 2, 4, "X")  # +Z onto -Y


# ---------------------------------------------------------------- mesh helpers: (verts, faces, per-face tags) tuples
def outward(v, f, t):
    """Turns a closed shell's faces outward (positive signed volume)."""
    V = np.array([tuple(p) for p in v], float)
    tri = np.array([(fc[0], fc[i], fc[i + 1]) for fc in f for i in range(1, len(fc) - 1)])
    vol = np.einsum("ij,ij->", V[tri[:, 0]], np.cross(V[tri[:, 1]], V[tri[:, 2]]))
    return (v, [fc[::-1] for fc in f], t) if vol < 0 else (v, f, t)


def merge(*meshes):
    """Concatenates mesh tuples into one."""
    V, F, T = [], [], []
    for v, f, t in meshes:
        o = len(V)
        V += list(v)
        F += [[i + o for i in fc] for fc in f]
        T += list(t)
    return V, F, T


def place(mesh, m):
    """The mesh tuple with its verts transformed by the 4x4 matrix m."""
    v, f, t = mesh
    return [m @ Vector(p) for p in v], f, t


def lathe(profile, segs, tags):
    """Closed surface of revolution of profile [(r, h), ...] around +Z; r == 0 points are poles. tags: one tag, or one
    per profile segment."""
    v, f, t, rings = [], [], [], []
    for r, h in profile:
        if r < 1e-9:
            rings.append([len(v)])
            v.append(Vector((0, 0, h)))
        else:
            rings.append(list(range(len(v), len(v) + segs)))
            v += [Vector((r * math.cos(TAU * j / segs), r * math.sin(TAU * j / segs), h)) for j in range(segs)]
    for i, (A, B) in enumerate(zip(rings, rings[1:])):
        for j in range(segs):
            k = (j + 1) % segs
            if len(A) == 1:
                f.append([A[0], B[k], B[j]])
            elif len(B) == 1:
                f.append([A[j], A[k], B[0]])
            else:
                f.append([A[j], A[k], B[k], B[j]])
            t.append(tags if isinstance(tags, str) else tags[i])
    return outward(v, f, t)


def prism(outline, y0, y1, tag):
    """Closed solid of a polygon [(x, z), ...] extruded along Y from y0 to y1."""
    n = len(outline)
    v = [Vector((x, y0, z)) for x, z in outline] + [Vector((x, y1, z)) for x, z in outline]
    f = [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)]
    return outward(v, f, [tag] * len(f))


def frustum(tri, y0, y1, k, tag):
    """A triangle [(x, z)] x 3 extruded along Y, its far face scaled by k about the centroid (cast relief)."""
    c = sum((Vector(p) for p in tri), Vector((0, 0))) / 3
    top = [c + (Vector(p) - c) * k for p in tri]
    v = [Vector((p[0], y0, p[1])) for p in tri] + [Vector((p.x, y1, p.y)) for p in top]
    f = [[0, 1, 2], [5, 4, 3], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]]
    return outward(v, f, [tag] * 5)


def dome(a, h, segs, tag):
    """Rivet head: a spherical cap of base radius a and height h on +Z, its flat base 0.3 mm below z = 0."""
    rs = (a * a + h * h) / (2 * h)
    phi0 = math.asin(a / rs)
    cap = [(rs * math.sin(p), h - rs + rs * math.cos(p)) for p in np.linspace(phi0, 0, 4)]
    return lathe([(0, -0.0003), (a, -0.0003)] + cap, segs, tag)


def rrect(x0, x1, z0, z1, r, corners="bl br tr tl", segs=8):
    """Counter-clockwise outline in XZ (seen from -Y) with the named corners rounded; returns points and outward
    normals (2D vectors)."""
    pts, nrm = [], []
    for name, cx, cz, a0, sx, sz in (("bl", x0, z0, 180, 1, 1), ("br", x1, z0, 270, -1, 1),
                                     ("tr", x1, z1, 0, -1, -1), ("tl", x0, z1, 90, 1, -1)):
        if r > 0 and name in corners.split():
            c = Vector((cx + sx * r, cz + sz * r))
            for k in range(segs + 1):
                d = Vector((math.cos(math.radians(a0 + 90 * k / segs)), math.sin(math.radians(a0 + 90 * k / segs))))
                pts.append(c + d * r)
                nrm.append(d)
        else:
            pts.append(Vector((cx, cz)))
            nrm.append(Vector((-sx, -sz)).normalized())
    return pts, nrm


def box(x0, x1, z0, z1, y0, y1, tag):
    """Axis-aligned box from x0..x1, y0..y1, z0..z1."""
    return prism(rrect(x0, x1, z0, z1, 0)[0], y0, y1, tag)


def fillet(points, segs=4, closed=False):
    """[(x, y, radius), ...] -> polyline [(x, y)] with each corner of radius > 0 rounded by an arc."""
    out, n = [], len(points)
    for i, (x, y, r) in enumerate(points):
        if r <= 0 or (not closed and i in (0, n - 1)):
            out.append((x, y))
            continue
        P, A, C = Vector((x, y)), Vector(points[i - 1][:2]), Vector(points[(i + 1) % n][:2])
        d1, d2 = (A - P).normalized(), (C - P).normalized()
        ang = d1.angle(d2)
        if ang < 1e-3 or ang > math.pi - 1e-3:
            out.append((x, y))
            continue
        t = min(r / math.tan(ang / 2), 0.45 * (A - P).length, 0.45 * (C - P).length)
        rr = t * math.tan(ang / 2)
        ctr = P + (d1 + d2).normalized() * (rr / math.sin(ang / 2))
        a1 = math.atan2((P + d1 * t - ctr).y, (P + d1 * t - ctr).x)
        a2 = math.atan2((P + d2 * t - ctr).y, (P + d2 * t - ctr).x)
        da = (a2 - a1 + math.pi) % TAU - math.pi
        out += [tuple(ctr + rr * Vector((math.cos(a1 + da * k / segs), math.sin(a1 + da * k / segs))))
                for k in range(segs + 1)]
    return out


def catmull(pts, step, closed=False):
    """Centripetal Catmull-Rom through pts, each span cut into pieces of about step metres."""
    P = [Vector(p) for p in pts]
    ext = [P[-1]] + P + [P[0], P[1]] if closed else [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1:i + 3]
        t0, t1 = 0.0, (p1 - p0).length ** 0.5 + 1e-9
        t2 = t1 + (p2 - p1).length ** 0.5 + 1e-9
        t3 = t2 + (p3 - p2).length ** 0.5 + 1e-9
        n = max(1, math.ceil((p2 - p1).length / step))
        for k in range(n):
            t = t1 + (t2 - t1) * k / n
            a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
            a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
            a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
            b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
            b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
            out.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
    return out if closed else out + [P[-1]]


def sweep(path, profile, tag, closed=False, frame=None, up=(0, 0, 1)):
    """Tube of profile [(u, v), ...] (or profile(i, s) -> list, s = arc length) along path, capped unless closed.
    Frames are parallel-transported (closed paths spread the leftover twist evenly) unless frame(i) -> (N, B)."""
    P = [Vector(p) for p in path]
    n = len(P)
    if frame is None:
        T = [((P[(i + 1) % n] if closed or i < n - 1 else P[i]) - (P[i - 1] if closed or i > 0 else P[i])).normalized()
             for i in range(n)]
        nv = Vector(up) - Vector(up).dot(T[0]) * T[0]
        N = [(nv if nv.length > 1e-6 else T[0].orthogonal()).normalized()]
        for i in range(1, n):
            nv = T[i - 1].rotation_difference(T[i]) @ N[-1]
            N.append((nv - nv.dot(T[i]) * T[i]).normalized())
        if closed:
            end = T[-1].rotation_difference(T[0]) @ N[-1]
            ang = math.atan2(T[0].dot(end.cross(N[0])), end.dot(N[0]))
            N = [Matrix.Rotation(ang * i / n, 3, T[i]) @ N[i] for i in range(n)]
        B = [T[i].cross(N[i]) for i in range(n)]
    else:
        N, B = zip(*(frame(i) for i in range(n)))
    s, v, f, rings = 0.0, [], [], []
    for i in range(n):
        s += (P[i] - P[i - 1]).length if i else 0.0
        prof = profile(i, s) if callable(profile) else profile
        rings.append(list(range(len(v), len(v) + len(prof))))
        v += [P[i] + a * N[i] + b * B[i] for a, b in prof]
    m = len(rings[0])
    for i in range(n if closed else n - 1):
        A, C = rings[i], rings[(i + 1) % n]
        f += [[A[j], A[(j + 1) % m], C[(j + 1) % m], C[j]] for j in range(m)]
    if not closed:
        f += [rings[0][::-1], rings[-1]]
    return outward(v, f, [tag] * len(f))


def circle(r, n):
    """n points on a circle of radius r, counter-clockwise from +u: a 2D sweep profile."""
    return [(r * math.cos(TAU * k / n), r * math.sin(TAU * k / n)) for k in range(n)]


def rope_profile(r, n, phase):
    """Three-strand rope section: three rounded lobes with sharp grooves, turned by phase."""
    return [(rho * math.cos(a), rho * math.sin(a)) for a in (TAU * k / n for k in range(n))
            for rho in [r * (0.78 + 0.22 * abs(math.cos(1.5 * (a - phase))) ** 0.6)]]


def rope_loop(ctrl, d, n=18):
    """Closed twisted rope through the control points; the lay is rounded so the strands meet at the seam."""
    path = catmull(ctrl, step=3.2 * d / 12, closed=True)
    length = sum((path[i] - path[i - 1]).length for i in range(len(path)))
    lay = 3 * length / max(1, round(3 * length / (3.2 * d)))
    return sweep(path, lambda i, s: rope_profile(d / 2, n, TAU * s / lay), "rope", closed=True)


def rope_wrap(h0, h1, core, d, to_world, n=12):
    """Twisted rope wound round a core of radius core along +Z from h0 to h1, coils touching; over the last 0.6 turn at
    each end the rope thins and sinks into the core (tucked ends)."""
    turns = (h1 - h0) / (d * 1.02)
    count = max(8, int(turns * TAU * (core + d / 2) / (3.2 * d / 8)))
    pts, sig = [], []
    for i in range(count + 1):
        t = i / count
        e = min(1.0, min(t, 1 - t) * turns / 0.6)
        s = 0.3 + 0.7 * e * e * (3 - 2 * e)
        rc, a = core + 0.45 * d * (2 * s - 1), TAU * turns * t
        pts.append(to_world @ Vector((rc * math.cos(a), rc * math.sin(a), h0 + (h1 - h0) * t)))
        sig.append(s)
    lay = 3.2 * d
    return sweep(pts, lambda i, s: rope_profile(d / 2 * sig[i], n, TAU * s / lay), "rope")


# ---------------------------------------------------------------- Blender objects
def part(name, mesh, sharp=60.0, mods=()):
    """A temporary object from a mesh tuple, with its modifiers applied, shaded smooth and sharp above sharp degrees
    (None: smooth everywhere, for ropes)."""
    v, f, t = mesh
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in v], [], f)
    order = sorted(set(t))
    for tag in order:
        me.materials.append(geo.material(tag))
    me.polygons.foreach_set("material_index", [order.index(tag) for tag in t])
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    for kind, props in mods:
        mod = obj.modifiers.new(kind.lower(), kind)
        for key, val in props.items():
            setattr(mod, key, val)
        with bpy.context.temp_override(object=obj, active_object=obj):
            bpy.ops.object.modifier_apply(modifier=mod.name)
    obj.data.shade_smooth()
    if sharp:
        obj.data.set_sharp_from_angle(angle=math.radians(sharp))
    return obj


def bevel(width, segs):
    """A bevel modifier spec for part(mods=[...]): width, segments, angle limit 40 degrees, clamped."""
    return ("BEVEL", dict(width=width, segments=segs, limit_method="ANGLE", angle_limit=math.radians(40),
                          use_clamp_overlap=True))


def remove(obj):
    """Deletes an object and its mesh."""
    me = obj.data
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.meshes.remove(me)


def join(name, objs):
    """Joins objs into the first one and names it (object and mesh) name."""
    if len(objs) > 1:
        with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs):
            bpy.ops.object.join()
    obj = objs[0]
    obj.name = obj.data.name = name
    return obj


def finish(obj, main, piece, bone, level, export=None):
    """geo.finish with every palette tag the faces use kept as its own slot (main tag first), then weighted normals;
    obj["export"] = export (the SM_guardian_* file it becomes) when given."""
    me = obj.data
    tags = [m.name[len("clay_"):] for m in me.materials]
    idx = np.zeros(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", idx)
    order = [main] + sorted({tags[i] for i in np.unique(idx)} - {main})
    remap = np.array([order.index(x) if x in order else 0 for x in tags], np.int32)
    geo.finish(obj, main, piece, bone, level)
    for tag in order[1:]:
        me.materials.append(geo.material(tag))
    me.polygons.foreach_set("material_index", remap[idx])
    mod = obj.modifiers.new("weighted", "WEIGHTED_NORMAL")
    mod.mode, mod.weight, mod.keep_sharp = "FACE_AREA", 50, True
    with bpy.context.temp_override(object=obj, active_object=obj):
        bpy.ops.object.modifier_apply(modifier=mod.name)
    if export is not None:
        obj["export"] = export
    return obj


def extent(obj):
    """(min, max) corners of the mesh's local vertex coordinates, as numpy arrays."""
    co = np.empty(len(obj.data.vertices) * 3)
    obj.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    return co.min(0), co.max(0)


# ---------------------------------------------------------------- checks
def stats(obj):
    """Loose and non-manifold element counts, islands, and islands whose signed volume isn't positive (inward)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    loose = sum(1 for v in bm.verts if not v.link_faces) + sum(1 for e in bm.edges if not e.link_faces)
    nonmanifold = sum(1 for e in bm.edges if not e.is_manifold) + sum(1 for v in bm.verts if not v.is_manifold)
    parent = list(range(len(bm.verts)))

    def root(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for e in bm.edges:
        a, b = root(e.verts[0].index), root(e.verts[1].index)
        if a != b:
            parent[a] = b
    vol = {}
    for fc in bm.faces:
        c = [v.co for v in fc.verts]
        k = root(fc.verts[0].index)
        vol[k] = vol.get(k, 0.0) + sum(c[0].dot(c[i].cross(c[i + 1])) for i in range(1, len(c) - 1)) / 6
    bm.free()
    return dict(tris=geo.triangles(obj), loose=loose, nonmanifold=nonmanifold, islands=len(vol),
                inward=sum(1 for x in vol.values() if x <= 0))


def near(a, b, tol=0.01):
    return abs(a - b) <= tol


class Checker:
    """check = Checker("props"); check(name, ok, detail) prints a "PROPS check ok  |FAIL name detail" line and keeps
    the failed names in check.fails (a build exits 1 at the end if it isn't empty)."""

    def __init__(self, piece):
        self.label = f"{piece.upper()} check"
        self.fails = []

    def __call__(self, name, ok, detail=""):
        print(self.label, "ok  " if ok else "FAIL", name, detail)
        if not ok:
            self.fails.append(name)

