# Primitive kit for heroine silhouette studies. Blender units = metres, Z up, character faces -Y.
import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler

ROOT = None  # current parent empty


def clear_scene(name="HeroineStudy"):
    if bpy.context.window:  # live Blender: own scene, leave the user's alone
        sc = bpy.data.scenes.get(name) or bpy.data.scenes.new(name)
        bpy.context.window.scene = sc
    else:  # command-line Blender (-b): the factory scene is ours
        sc = bpy.context.scene
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        if m.users == 0:
            bpy.data.meshes.remove(m)
    return sc


def new_group(name, x):
    global ROOT
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = (x, 0, 0)
    ROOT = e
    return e


def _obj(name, bm, tag, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o["tag"] = tag
    if ROOT:
        o.parent = ROOT
    return o


def ellipsoid(name, c, r, tag, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1.0)
    m = Matrix.Translation(Vector(c)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((r[0], r[1], r[2], 1))
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    return _obj(name, bm, tag)


def _frame(axis, side=None):
    axis = axis.normalized()
    ref = Vector(side) if side else Vector((1, 0, 0))
    if abs(axis.dot(ref)) > 0.95:
        ref = Vector((0, 1, 0)) if abs(axis.y) < 0.9 else Vector((0, 0, 1))
    u = (ref - axis * ref.dot(axis)).normalized()
    v = axis.cross(u).normalized()
    return u, v


def lathe(name, p1, p2, profile, tag, sx=1.0, sy=1.0, segs=20, side=None, offsets=None):
    """Tube from p1 to p2. profile = [(t, r)], cross-section an ellipse r*sx along u (toward `side`), r*sy along v.
    offsets = [(t, (du, dv))] optional per-ring centre shift in u/v units (metres)."""
    p1, p2 = Vector(p1), Vector(p2)
    axis = p2 - p1
    u, v = _frame(axis, side)
    bm = bmesh.new()
    rings = []
    for i, (t, r) in enumerate(profile):
        c = p1 + axis * t
        if offsets:
            du, dv = offsets[i]
            c = c + u * du + v * dv
        ring = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            ring.append(bm.verts.new(c + u * (math.cos(a) * r * sx) + v * (math.sin(a) * r * sy)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm, tag)


def limb(name, a, b, ra, rb, tag, joint=True, sx=1.0, sy=1.0, mid=None):
    prof = [(0, ra), (1, rb)] if mid is None else [(0, ra), (0.3, mid), (1, rb)]
    o = lathe(name, a, b, prof, tag, sx=sx, sy=sy, segs=16)
    if joint:
        ellipsoid(name + "_j", b, (rb, rb, rb), tag)
    return o


def box(name, c, size, tag, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    m = Matrix.Translation(Vector(c)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((size[0], size[1], size[2], 1))
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    return _obj(name, bm, tag, smooth=False)


def blade(name, base, direction, length, w0, w1, thick, tag, flat=(1, 0, 0), curve=0.0, tip=0.12, steps=12):
    """Flat blade from base along direction. Width w0->w1, `flat` = width axis hint, curve = sagitta (m) toward -width... edge side."""
    base, d = Vector(base), Vector(direction).normalized()
    wv = Vector(flat)
    wv = (wv - d * wv.dot(d)).normalized()
    tv = d.cross(wv).normalized()
    bm = bmesh.new()
    rings = []
    for i in range(steps + 1):
        t = i / steps
        w = w0 + (w1 - w0) * t
        if t > 1 - tip:  # point
            w *= max(0.02, (1 - t) / tip)
        c = base + d * (length * t) + wv * (curve * 4 * t * (1 - t) if curve else 0) * 0 + wv * (curve * t * t)
        th = thick * (1 - 0.6 * t)
        ring = [bm.verts.new(c + wv * (w / 2)), bm.verts.new(c + tv * (th / 2)), bm.verts.new(c - wv * (w / 2)), bm.verts.new(c - tv * (th / 2))]
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm, tag, smooth=False)


def torus(name, c, R, r, tag, rot=(0, 0, 0), sx=1.0, sy=1.0, segs=24):
    bm = bmesh.new()
    rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        cc = Vector((math.cos(a) * R * sx, math.sin(a) * R * sy, 0))
        n = Vector((math.cos(a), math.sin(a), 0))
        ring = [bm.verts.new(cc + n * (math.cos(b) * r) + Vector((0, 0, math.sin(b) * r))) for b in [2 * math.pi * k / 8 for k in range(8)]]
        rings.append(ring)
    for i in range(segs):
        a, b = rings[i], rings[(i + 1) % segs]
        for k in range(8):
            bm.faces.new((a[k], b[k], b[(k + 1) % 8], a[(k + 1) % 8]))
    m = Matrix.Translation(Vector(c)) @ Euler([math.radians(x) for x in rot]).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm, tag)


def strip(name, pts, widths, tag, normal=(0, 1, 0), thick=0.006):
    """Ribbon/cloth strip through points, width per point, lying across `normal` x direction."""
    bm = bmesh.new()
    n = Vector(normal)
    rows = []
    for i, p in enumerate(pts):
        p = Vector(p)
        d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        s = d.cross(n).normalized()
        w = widths[i] / 2
        rows.append([bm.verts.new(p + s * w + n * thick), bm.verts.new(p - s * w + n * thick), bm.verts.new(p - s * w - n * thick), bm.verts.new(p + s * w - n * thick)])
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm, tag, smooth=False)
