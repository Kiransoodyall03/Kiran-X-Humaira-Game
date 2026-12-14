"""Builds the shield-bearer's garments in Blender 5.2 on the body from build_body.py: the upper garment (kinu: crossed
collar, a yoke and band under the cuirass, narrow tube sleeves), the trousers (hakama, billowing over rope ties just
below the knee), the knee ties (ashi-yui) with their hanging ends, the leg wraps and the leather shoes (kutsu). Each is
a high object (cloth-sim folds, seams, rolled hems, rope twist: the bake source and the clay-review render) and a low
object (the game mesh: clean quads on the draped silhouette, counted against the budget), saved with
geo.save_piece("cloth") to _cache/work/pieces/cloth.blend.

    python -I source_art/characters/guardian/scripts/blender_run.py source_art/characters/guardian/scripts/build_cloth.py [--render-cycles]

Targets: docs/design/guardians/SHIELDBEARER_KIT.md ("Garments"), the budgets in docs/GUARDIAN_MODEL_SPEC.md (8.5k
triangles for every garment low together) and the kit's clearance contract (distances from the skin of faces A, B and C
in the T-pose rest). body.blend is only read: the body is appended into this scene for fitting and removed before the
save. Objects are cloth_<part>_<high|low> with geo.finish metadata (tag = main palette tag, piece "cloth", bone "skin"
for cloth that gets weights, level). The lows that deform carry vertex groups named after the body's deforming bones,
transferred from guardian_body (nearest face, interpolated), at most 4 per vertex, normalised; no Armature modifier and
no rig are saved. The tie ends carry obj["chain"] (world points along the free end) and obj["bone"] = their cord chain.
Writes previews/cloth_*.png (Workbench; --render-cycles adds the Cycles clay close-ups). Self-checks print CLOTH check lines; a
failure still saves and renders, then exits 1. No UVs yet. Blender metres, Z up, the man faces -Y, his left is +X.
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gkit import geo, preview  # noqa: E402
from gkit.preview import close_tiles, png, sheet, show, turn_tiles  # noqa: E402
from gkit.shapes import TAU, Checker, catmull, circle, finish, join, rope_profile, stats, sweep  # noqa: E402

import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NOSIM = "--nosim" in ARGS  # debugging only: skip the cloth sims
# Blender 5.2's Cycles add-on reads the args after "--" and rejects a bare --cycles as ambiguous: use --render-cycles
CYCLES = "--render-cycles" in ARGS or "--cycles" in ARGS
PREVIEWS = preview.PREVIEWS
BODY_BLEND = os.path.join(geo.WORK, "body.blend")
LM = geo.landmarks()
check = Checker("cloth")
preview.COLOR_TYPE = "MATERIAL"
MM = 0.001

# Clearance contract (metres off the skin of faces A, B, C; T-pose rest).
GAP_MIN = 3 * MM
UNDER_CUIRASS_MAX, SLEEVE_MAX, CUFF_MAX = 8 * MM, 15 * MM, 25 * MM
HAK_WAIST_MAX, HAK_HIP_MAX = 10 * MM, 30 * MM
# Billow (Kiran, 2026-12-12): z 0.45-0.56 puffs out 60-70 mm off the skin and pinches to 3-8 mm at the knee tie, so a
# bulge hangs below the skirt hem. Above it (z 0.60-0.80, under the skirt) the old 45 mm cap still holds; z 0.56-0.60
# blends between the two. The tie zone is the rope's own height band (rope z 0.441-0.449).
HAK_BILLOW = (60 * MM, 70 * MM)
HAK_UPPER_MAX = 45 * MM
TIE_ZONE, TIE_MAX = (0.437, 0.445), 8 * MM  # the rope's centre (0.445) and below; it overhangs above
WRAP_MAX = 8 * MM
AXIS_MAX = 0.32
BUDGET = 8800  # fix round 2: 8500 + the kinu's 3 new band rows (312 tris); the body cut in assemble.py pays

# Upper garment (kinu). The yoke and sleeves are rings in the planes x = const (the arm runs along X): yoke columns
# at x_i (i = -KI..KI) carry arcs j = 0..KJ from the front band row up over the shoulder to the back band row, with
# the neck hole between KJF and KJB for |i| < KN; each sleeve starts on the arc at |x| = KX_R plus KA edges under the arm.
KI, KX_R, KJ, KJF, KJB, KN, KA = 10, 0.17, 18, 6, 12, 4, 6
K_ROWS = (1.155, 1.195, 1.235, 1.27, 1.283, 1.296)  # band rows (hem first); the top row carries the yoke and the armpits
# fix round 2: the band reaches z 1.155 (was 1.27) so no skin shows through the cuirass armholes (lowest edge 1.187)
K_HEM = K_ROWS[0]
K_OFF = 3.5 * MM  # band and yoke off the skin
K_RELAX = int(next((a[8:] for a in ARGS if a.startswith("--relax=")), 8))
V_APEX, V_TOP, NECK_BACK = 1.345, 1.465, 1.478  # crossed-collar V: apex (the crossing) and corners; back neckline
NECK_AXIS = (0.0, -0.013)
SLEEVE_X = (0.212, 0.25, 0.29, 0.335, 0.38, 0.42, 0.46, 0.50, 0.54, 0.58, 0.615, 0.645, 0.668, 0.686)
COLLAR_W, COLLAR_OVER = 0.034, 0.004  # collar band width; how far it overhangs the neckline toward the neck
COLLAR_STD, COLLAR_UNDER, COLLAR_TOP = (4.8 * MM, 6.4 * MM), (4.8 * MM, 6.0 * MM), (6.4 * MM, 7.8 * MM)

# Trousers (hakama): one tube round both legs down to H_SPLIT (the thighs nearly touch above it), then a leg each.
H_N, H_SEAM = 48, 3
H_TOP = (1.08, 1.02, 0.96, 0.90, 0.85, 0.80, 0.755, 0.71, 0.67)
H_LEG = (0.635, 0.59, 0.55, 0.515, 0.485, 0.466, 0.455, 0.446, 0.438, 0.428, 0.415)
H_SPLIT, H_LEGX = 0.67, 4.5 * MM  # split height; each leg stays this far on its own side of x = 0
H_OFF = ((1.08, 6.0), (0.96, 7.0), (0.93, 11.0), (0.85, 19.0), (0.80, 23.0), (0.71, 27.0), (0.67, 27.0), (0.635, 33.0),
         (0.59, 44.0), (0.55, 56.0), (0.515, 64.0), (0.485, 67.0), (0.466, 63.0), (0.455, 44.0), (0.446, 7.0),
         (0.438, 7.0), (0.428, 11.0), (0.415, 13.5))  # (z, mm off the skin on the outside of the leg)
# review round 3: the billow peaks at z 0.485 and overhangs the tie (ring 0.455 still 44 mm out, 0.446 pinched)
TIE_Z, TIE_D, TIE_ANGLE = 0.445, 0.008, 60.0  # knee tie: height, rope diameter, knot angle from the front (outward)

# Leg wraps and shoes.
W_Z = (0.435, 0.42, 0.38, 0.34, 0.30, 0.26, 0.22, 0.18, 0.14, 0.11, 0.085)  # top under the knee tie (assembly)
W_N = 24
# Hull offset per ring (the true gap is 1-3 mm more in the hollows): 6 mm where they show; tucked in under the hakama
# hem (0.415, 7.5-13.5 mm) and inside the shoe collar (lip 6-7.6 mm), so the layers no longer cross (assembly).
W_OFFS = tuple(x * MM for x in (2.5, 3.0, 5.5, 6.0, 6.0, 6.0, 6.0, 6.0, 5.0, 2.5, 2.5))
W_TUCK, W_TUCK_OFF = (0, 1, 9, 10), 3.5 * MM  # rings under the hakama hem and inside the shoe collar
S_Z = (-0.003, 0.006, 0.012, 0.02, 0.03, 0.04, 0.052, 0.066, 0.082, 0.098, 0.112)
S_N = 28


# ---------------------------------------------------------------- body and skin
def load_body(rig=False):
    """Appends guardian_body (and guardian_rig) from body.blend into this scene; body.blend is never written."""
    with bpy.data.libraries.load(BODY_BLEND, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n == "guardian_body" or (rig and n == "guardian_rig")]
    for o in dst.objects:
        bpy.context.scene.collection.objects.link(o)
    body = next(o for o in dst.objects if o.name.startswith("guardian_body"))
    return body, next((o for o in dst.objects if o.name.startswith("guardian_rig")), None)


class Skin:
    """The body's skin in the three faces: BVH trees, sections, vertex normals and bone weights."""

    def __init__(self, body):
        me = body.data
        n = len(me.vertices)
        self.polys = [tuple(p.vertices) for p in me.polygons]
        kb = me.shape_keys.key_blocks
        self.co = {}
        for k, name in (("A", "Basis"), ("B", "variant_B"), ("C", "variant_C")):
            a = np.empty(n * 3)
            kb[name].data.foreach_get("co", a)
            self.co[k] = a.reshape(-1, 3)
        self.bvh = {k: BVHTree.FromPolygons(c.tolist(), self.polys) for k, c in self.co.items()}
        e = np.empty(len(me.edges) * 2, np.int64)
        me.edges.foreach_get("vertices", e)
        self.edges = e.reshape(-1, 2)
        vn = np.zeros((n, 3))
        A = self.co["A"]
        for p in self.polys:  # area-weighted vertex normals of face A
            c = A[list(p)]
            fn = np.cross(c[2] - c[0], c[3] - c[1]) if len(p) == 4 else np.cross(c[1] - c[0], c[2] - c[0])
            vn[list(p)] += fn
        self.vn = vn / np.linalg.norm(vn, axis=1)[:, None]
        names = {g.index: g.name for g in body.vertex_groups if g.name in LM["bones"]}
        self.bones = sorted(set(names.values()), key=list(LM["bones"]).index)
        col = {gi: self.bones.index(nm) for gi, nm in names.items()}
        self.W = np.zeros((n, len(self.bones)), np.float32)
        for v in me.vertices:
            for g in v.groups:
                if g.group in col:
                    self.W[v.index, col[g.group]] = g.weight

    def normal(self, fi, loc):
        """The skin's smooth normal (face A) at loc on face fi."""
        vs = self.polys[fi]
        c = self.co["A"][list(vs)]
        d = np.linalg.norm(c - np.array(loc), axis=1) + 1e-6
        n = (self.vn[list(vs)] / d[:, None]).sum(0)
        return Vector(n / np.linalg.norm(n))

    def onto(self, p, off, key="A"):
        """p moved to off along the skin normal from its nearest skin point."""
        loc, fn, fi, _ = self.bvh[key].find_nearest(Vector(p))
        return np.array(loc + self.normal(fi, loc) * off)

    def ray(self, o, d):
        loc, fn, fi, _ = self.bvh["A"].ray_cast(Vector(o), Vector(d).normalized())
        return (None, None) if loc is None else (np.array(loc), self.normal(fi, loc))

    def signed(self, P, keys="ABC"):
        """Signed distance of each point to the skin (negative inside): min and max over the faces, and where the
        min is (skin point)."""
        P = np.asarray(P, float)
        dmin, dmax, at = np.full(len(P), 1e9), np.full(len(P), -1e9), np.zeros((len(P), 3))
        for k in keys:
            bvh = self.bvh[k]
            for i, p in enumerate(P):
                v = Vector(p)
                loc, fn, fi, d = bvh.find_nearest(v)
                s = d if (v - loc).dot(fn) >= 0 else -d
                if s < dmin[i]:
                    dmin[i], at[i] = s, loc
                dmax[i] = max(dmax[i], s)
        return dmin, dmax, at

    def section(self, z, xmin=-0.26, xmax=0.26):
        """XY points where face A's edges cross the plane z, with xmin <= x <= xmax."""
        c, (a, b) = self.co["A"], self.edges.T
        za, zb = c[a, 2] - z, c[b, 2] - z
        m = za * zb < 0
        t = za[m] / (za[m] - zb[m])
        p = c[a[m]] + t[:, None] * (c[b[m]] - c[a[m]])
        return p[(p[:, 0] >= xmin) & (p[:, 0] <= xmax)][:, :2]


def hull2d(pts):
    """Counter-clockwise convex hull of 2D points (monotone chain)."""
    P = sorted(map(tuple, np.round(pts, 7)))

    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and ((out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) -
                                     (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(p)
        return out

    lo, hi = half(P), half(P[::-1])
    return np.array(lo[:-1] + hi[:-1])


def hull_hit(H, c, d):
    """Where the ray c + t d (t > 0) leaves the convex polygon H, and the outward normal of the edge it crosses."""
    c, d = np.asarray(c, float), np.asarray(d, float) / np.linalg.norm(d)
    A, B = H, np.roll(H, -1, axis=0)
    E = B - A
    den = d[0] * E[:, 1] - d[1] * E[:, 0]
    with np.errstate(divide="ignore", invalid="ignore"):
        t = ((A[:, 0] - c[0]) * E[:, 1] - (A[:, 1] - c[1]) * E[:, 0]) / den
        u = ((A[:, 0] - c[0]) * d[1] - (A[:, 1] - c[1]) * d[0]) / den
    ok = (t > 0) & (u >= -1e-9) & (u <= 1 + 1e-9) & (np.abs(den) > 1e-12)
    k = np.where(ok)[0][np.argmax(t[ok])]
    n = np.array([E[k, 1], -E[k, 0]])
    return c + t[k] * d, n / np.linalg.norm(n)


def hull_x(H, x, front):
    """Point of H on the vertical line through x (front: smallest y), and its edge normal."""
    A, B = H, np.roll(H, -1, axis=0)
    m = (A[:, 0] - x) * (B[:, 0] - x) <= 0
    t = (x - A[m, 0]) / np.where(np.abs(B[m, 0] - A[m, 0]) > 1e-12, B[m, 0] - A[m, 0], 1e-12)
    ys = A[m, 1] + t * (B[m, 1] - A[m, 1])
    c = np.array([x, (ys.min() + ys.max()) / 2])
    return hull_hit(H, c, (0, -1) if front else (0, 1))


def hull_arc(H, p0, p1, n):
    """n + 1 points from p0 to p1 along H counter-clockwise, evenly spaced by arc length, with normals."""
    ang = lambda p: math.atan2(p[1] - H[:, 1].mean(), p[0] - H[:, 0].mean())  # noqa: E731
    a0, a1 = ang(p0), ang(p1)
    if a1 < a0:
        a1 += TAU
    ts = np.linspace(a0, a1, 400)
    c = H.mean(0)
    pts = np.array([hull_hit(H, c, (math.cos(a), math.sin(a)))[0] for a in ts])
    pts[0], pts[-1] = p0, p1
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    out = [pts[min(np.searchsorted(s, s[-1] * k / n), len(pts) - 1)] for k in range(n + 1)]
    out[0], out[-1] = p0, p1
    return [(p, hull_hit(H, c, p - c)[1]) for p in out]


def interp(table, z):
    zs, vs = zip(*sorted(table))
    return float(np.interp(z, zs, vs))


def smoothstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def sstep(a, b, x):
    """smoothstep over numpy arrays."""
    t = np.clip((np.asarray(x) - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- mesh building
class Mesh:
    """Vertices registered by key (so shared rings are shared), quads by keys."""

    def __init__(self):
        self.P, self.idx, self.F, self.tags = [], {}, [], []

    def v(self, key, p=None):
        if key not in self.idx:
            self.idx[key] = len(self.P)
            self.P.append(None)
        if p is not None:
            self.P[self.idx[key]] = np.array(p, float)
        return self.idx[key]

    def face(self, keys, tag="main"):
        self.F.append([self.idx[k] for k in keys])
        self.tags.append(tag)

    def ring_faces(self, A, B, tag="main"):
        n = len(A)
        for j in range(n):
            self.face([A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]], tag)

    def array(self):
        return np.array(self.P, float)


def to_object(name, V, F, tag_faces=None, mats=("cloth",)):
    """A mesh object from vertices and faces, faces made consistent with normals pointing away from the body axis
    (outward), smooth shaded."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in V], [], [list(f) for f in F])
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    for m in mats:
        me.materials.append(geo.material(m))
    if tag_faces is not None:
        me.polygons.foreach_set("material_index", tag_faces)
    me.shade_smooth()
    return obj


def orient(obj, skin, lips=()):
    """Recalculates face normals consistently, then flips each island so most of its faces point away from the skin
    (lip faces, folded inside a hem, are left out of the vote)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.faces.ensure_lookup_table()
    seen, lips = set(), set(lips)
    for f0 in bm.faces:
        if f0.index in seen:
            continue
        island, stack = [], [f0]
        seen.add(f0.index)
        while stack:
            f = stack.pop()
            island.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen:
                        seen.add(g.index)
                        stack.append(g)
        vote = 0.0
        closed = all(e.is_manifold for f in island for e in f.edges)
        for f in island:
            if closed:  # closed shell: outward means positive volume
                c = [v.co for v in f.verts]
                vote += sum(c[0].dot(c[i].cross(c[i + 1])) for i in range(1, len(c) - 1))
                continue
            if f.index in lips:
                continue
            c = f.calc_center_median()
            loc, _, _, _ = skin.bvh["A"].find_nearest(c)
            vote += f.normal.dot(c - loc) * f.calc_area()
        if vote < 0:
            for f in island:
                f.normal_flip()
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def neighbours(n, F):
    nb = [set() for _ in range(n)]
    edge_faces = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]):
            nb[a].add(b)
            nb[b].add(a)
            edge_faces[frozenset((a, b))] = edge_faces.get(frozenset((a, b)), 0) + 1
    boundary = np.zeros(n, bool)
    bnb = [set() for _ in range(n)]
    for e, c in edge_faces.items():
        if c == 1:
            a, b = tuple(e)
            boundary[a] = boundary[b] = True
            bnb[a].add(b)
            bnb[b].add(a)
    return [sorted(s) for s in nb], boundary, [sorted(s) for s in bnb]


def relax(V, F, skin, target, free, iters, lam=0.55, slide=None):
    """Umbrella smoothing of the free vertices, each step projected back to target off the skin. Boundary vertices
    smooth along the boundary only; slide(i, p) may constrain a vertex after each step."""
    nb, bnd, bnb = neighbours(len(V), F)
    ids = np.where(free)[0]
    for _ in range(iters):
        avg = np.array([V[bnb[i] if bnd[i] else nb[i]].mean(0) for i in ids])
        V[ids] += lam * (avg - V[ids])
        for i in ids:
            V[i] = skin.onto(V[i], target[i])
            if slide:
                V[i] = slide(i, V[i])
    return V


def push_out(V, skin, lo, keys="ABC", ids=None, smooth=False):
    """Moves vertices closer to the skin than lo (in any face) out to lo along the skin normal. smooth: along the line
    from the nearest skin point instead (continuous across skin faces; the interpolated normal jumps from face to
    face, which cut hairline slits into the dense highs)."""
    ids = range(len(V)) if ids is None else ids
    for i in ids:
        for k in keys:
            v = Vector(V[i])
            loc, fn, fi, d = skin.bvh[k].find_nearest(v)
            s = d if (v - loc).dot(fn) >= 0 else -d
            if s < lo[i]:
                n = (v - loc) / d * (1 if s >= 0 else -1) if smooth and d > 2e-4 else skin.normal(fi, loc)
                V[i] = np.array(loc + n * lo[i])
    return V


# ---------------------------------------------------------------- upper garment (kinu)
def kinu_low(skin):
    m = Mesh()
    T = len(K_ROWS) - 1
    X = np.linspace(0, KX_R, KI + 1)

    def yk(i, j):
        return ("tf", T, i) if j == 0 else ("tb", T, i) if j == KJ else ("y", i, j)

    def mirror(key):
        kind = key[0]
        if kind in ("tf", "tb"):
            return (kind, key[1], -key[2])
        if kind == "ts":
            return ("ts", key[1], "R" if key[2] == "L" else "L", KA - key[3])
        if kind == "y":
            return ("y", -key[1], key[2])
        if kind == "s":
            return ("s", "R" if key[1] == "L" else "L", key[2], key[3])
        return key

    def row(r):
        return ([("tf", r, i) for i in range(-KI, KI + 1)] + [("ts", r, "L", q) for q in range(1, KA)] +
                [("tb", r, i) for i in range(KI, -KI - 1, -1)] + [("ts", r, "R", q) for q in range(1, KA)])

    # band rows: hull of the section, columns at x_i front and back, the side gap evenly round the side
    skinpt = {}
    for r, z in enumerate(K_ROWS):
        H = hull2d(skin.section(z, -0.24, 0.24))
        Xr = X * min(1.0, (min(H[:, 0].max(), -H[:, 0].min()) - 0.012) / KX_R)  # the waist is narrower than the yoke
        for i in range(KI + 1):
            for kind, front in (("tf", True), ("tb", False)):
                p, n = hull_x(H, Xr[i], front)
                skinpt[(kind, r, i)] = np.array([p[0], p[1], z])
                m.v((kind, r, i), [*(p + n * K_OFF), z])
        arc = hull_arc(H, skinpt[("tf", r, KI)][:2], skinpt[("tb", r, KI)][:2], KA)
        for q in range(1, KA):
            p, n = arc[q]
            m.v(("ts", r, "L", q), [*(p + n * K_OFF), z])
    # neckline: V in front, the back of the neck, and round the neck's sides at |i| = KN
    zV = lambda x: V_APEX + (V_TOP - V_APEX) * abs(x) / X[KN]  # noqa: E731
    neck = {}
    for i in range(KN + 1):
        p, n = skin.ray((X[i], 0.0, zV(X[i])), (0, -1, 0))
        neck[(i, KJF)] = p + np.array(n) * K_OFF
        p, n = skin.ray((X[i], -0.02, NECK_BACK + 0.004 * i / KN), (0, 1, 0))
        neck[(i, KJB)] = p + np.array(n) * K_OFF
    a0 = math.atan2(neck[(KN, KJF)][1] - NECK_AXIS[1], neck[(KN, KJF)][0])
    a1 = math.atan2(neck[(KN, KJB)][1] - NECK_AXIS[1], neck[(KN, KJB)][0])
    for j in range(KJF + 1, KJB):
        t = (j - KJF) / (KJB - KJF)
        a, z = a0 + (a1 - a0) * t, neck[(KN, KJF)][2] + (neck[(KN, KJB)][2] - neck[(KN, KJF)][2]) * t
        p, n = skin.ray((0, NECK_AXIS[1], z), (math.cos(a), math.sin(a), 0))
        neck[(KN, j)] = p + np.array(n) * K_OFF
    # yoke arcs: rays in the plane x_i from a centre inside the shoulder, angle psi (0 front, 90 up, 180 back)
    def centre(x):
        return np.array([x, 0.0, 1.33 + 0.045 * smoothstep(0.08, KX_R, x)])

    def psi(o, p):
        a = math.atan2(p[2] - o[2], -(p[1] - o[1]))
        return a + TAU if a < -math.pi / 2 else a  # 0 front .. 90 up .. 180 back .. 270 down

    psis = {}
    for i in range(KI + 1):
        o = centre(X[i])
        p0, pJ = psi(o, skinpt[("tf", T, i)]), psi(o, skinpt[("tb", T, i)])
        if i <= KN:
            pf, pb = psi(o, neck[(min(i, KN), KJF)]), psi(o, neck[(min(i, KN), KJB)])
        psis[i] = (p0, pf, pb, pJ)
    for i in range(KN + 1, KI + 1):
        p0, _, _, pJ = psis[i]
        _, pf4, pb4, _ = psis[KN]
        t = (i - KN) / (KI - KN)
        psis[i] = (p0, pf4 + (p0 + (pJ - p0) * KJF / KJ - pf4) * t, pb4 + (p0 + (pJ - p0) * KJB / KJ - pb4) * t, pJ)
    for i in range(KI + 1):
        o = centre(X[i])
        p0, pf, pb, pJ = psis[i]
        for j in range(1, KJ):
            if (i, j) in neck:
                m.v(yk(i, j), neck[(i, j)])
                continue
            if i < KN and KJF < j < KJB:
                continue
            if j <= KJF:
                a = p0 + (pf - p0) * j / KJF
            elif j <= KJB:
                a = pf + (pb - pf) * (j - KJF) / (KJB - KJF)
            else:
                a = pb + (pJ - pb) * (j - KJB) / (KJ - KJB)
            p, n = skin.ray(o, (0, -math.cos(a), math.sin(a)))
            m.v(yk(i, j), p + np.array(n) * K_OFF)
    # sleeves: ring 0 is the yoke's last column plus the side gap; rings at SLEEVE_X round the arm's axis
    ring0 = [yk(KI, j) for j in range(KJ + 1)] + [("ts", T, "L", q) for q in range(KA - 1, 0, -1)]
    secs = LM["arm_sections"]["L"]["sections"]
    sx = np.array([s["centre"][0] for s in secs])

    def axis(x):
        return np.array([x, np.interp(x, sx, [s["centre"][1] for s in secs]),
                         np.interp(x, sx, [s["centre"][2] for s in secs])])

    c0 = axis(SLEEVE_X[0])
    ang0 = np.unwrap([math.atan2(m.P[m.idx[k]][2] - c0[2], -(m.P[m.idx[k]][1] - c0[1])) for k in ring0])
    M = len(ring0)
    uni = ang0[0] + TAU * np.arange(M) / M
    for k, x in enumerate(SLEEVE_X, start=1):
        c = axis(x)
        w = min(1.0, k / 3)
        s = (x - SLEEVE_X[0]) / (SLEEVE_X[-1] - SLEEVE_X[0])
        for j in range(M):
            a = ang0[j] * (1 - w) + uni[j] * w
            p, n = skin.ray(c, (0, -math.cos(a), math.sin(a)))
            off = (7.5 - 3.2 * math.sin(a)) * MM  # looser underneath: the sleeve hangs
            off = off * smoothstep(0.0, 0.25, s) + 4.5 * MM * (1 - smoothstep(0.0, 0.25, s))
            off += 4.0 * MM * smoothstep(0.75, 0.93, s)  # bunched toward the cuff
            if k == len(SLEEVE_X):
                off = 11.5 * MM - 1.5 * MM * math.sin(a)  # the cuff hem itself
            m.v(("s", "L", k, j), p + np.array(n) * off)
    lip = []
    cK, last = axis(SLEEVE_X[-1]), [("s", "L", len(SLEEVE_X), j) for j in range(M)]
    for j in range(M):
        p = m.P[m.idx[last[j]]]
        d = p - cK
        d[0] = 0
        m.v(("s", "L", "lip", j), p - d / np.linalg.norm(d) * 2.2 * MM - np.array([0.010, 0, 0]))
        lip.append(("s", "L", "lip", j))
    # mirror every left key to the right
    for key in list(m.idx):
        mk = mirror(key)
        if mk != key and m.P[m.idx[key]] is not None:
            p = m.P[m.idx[key]].copy()
            p[0] = -p[0]
            m.v(mk, p)
    # faces
    for r in range(T):
        m.ring_faces(row(r), row(r + 1))
    for i in range(-KI, KI):
        for j in range(KJ):
            if -KN <= i and i + 1 <= KN and KJF <= j and j + 1 <= KJB:
                continue
            m.face([yk(i, j), yk(i + 1, j), yk(i + 1, j + 1), yk(i, j + 1)])
    rings = {"L": [ring0], "R": [[mirror(k) for k in ring0]]}
    for side in "LR":
        for k in range(1, len(SLEEVE_X) + 1):
            rings[side].append([("s", side, k, j) for j in range(M)])
        rings[side].append([("s", side, "lip", j) for j in range(M)])
        for k in range(len(rings[side]) - 1):
            m.ring_faces(rings[side][k], rings[side][k + 1], "lip" if k == len(rings[side]) - 2 else "main")
    V = m.array()
    F = m.F
    # relax the band, yoke and the first sleeve rings onto the skin; the neckline and the outer sleeve stay put
    fixed = {m.idx[("y", i, j)] for i in range(-KN, KN + 1) for j in (KJF, KJB)}
    fixed |= {m.idx[("y", s * KN, j)] for s in (-1, 1) for j in range(KJF, KJB + 1)}
    fixed |= {m.idx[("s", side, k, j)] for side in "LR" for k in range(3, len(SLEEVE_X) + 1) for j in range(M)}
    fixed |= {m.idx[k] for side in "LR" for k in rings[side][-1]}
    target = np.full(len(V), K_OFF)
    for side in "LR":
        for k, off in ((1, 4.0 * MM), (2, 4.5 * MM)):
            for j in range(M):
                target[m.idx[("s", side, k, j)]] = off
    hem = {m.idx[k] for k in row(0)}

    def slide(i, p):
        if i in hem:
            p[2] = K_ROWS[0]
        return p

    free = np.array([i not in fixed for i in range(len(V))])
    V = relax(V, F, skin, target, free, K_RELAX, lam=0.3, slide=slide)
    lo = np.full(len(V), K_OFF)
    V = push_out(V, skin, lo, ids=np.where(free)[0])
    info = dict(lips={i for i, t in enumerate(m.tags) if t == "lip"}, mesh=m, rings=rings, yk=yk, row=row,
                sleeve_ids={m.idx[k] for side in "LR" for ring in rings[side][1:] for k in ring},
                cuff_ids={m.idx[k] for side in "LR" for k in rings[side][-2]})
    return V, F, info


def unpoke(V, F, skin, lo=GAP_MIN + 0.4 * MM, iters=4, skip_faces=(), zr=(-1.0, 9.0)):
    """Pushes garment faces out wherever a skin vertex (any face) lies closer than lo under them, measured along the
    skin normal, so the skin can't poke through between garment vertices. Only skin vertices squarely under a face
    count (not ones beyond a hem). Returns how many skin vertices still poke."""
    skip = set(skip_faces)
    keep = [i for i in range(len(F)) if i not in skip]
    bad = 0
    for it in range(iters + 1):
        bvh = BVHTree.FromPolygons(V.tolist(), [F[i] for i in keep])
        push, amount = np.zeros_like(V), np.zeros(len(V))
        bad = 0
        for k in "ABC":
            co = skin.co[k]
            for vi in np.where((co[:, 2] > zr[0]) & (co[:, 2] < zr[1]))[0]:
                p = Vector(co[vi])
                loc, fn, fi, d = bvh.find_nearest(p, 0.03)
                if loc is None:
                    continue
                nb = Vector(skin.vn[vi])
                h = (loc - p).dot(nb)
                if h >= lo or abs(h) < 0.75 * d:
                    continue
                bad += 1
                a = lo - h + 0.2 * MM
                for gi in F[keep[fi]]:
                    amount[gi] = max(amount[gi], a)
                    push[gi] += np.array(nb) * a
        if it == iters or bad == 0:
            return bad
        n = np.linalg.norm(push, axis=1)
        m = n > 0
        V[m] += push[m] / n[m, None] * amount[m, None]
    return bad


def pull_in(V, skin, hi):
    """Moves vertices farther than hi[i] from the skin (face A) back in to hi[i] (inf: no limit)."""
    for i in np.where(np.isfinite(hi))[0]:
        v = Vector(V[i])
        loc, fn, fi, d = skin.bvh["A"].find_nearest(v)
        if d > hi[i]:
            V[i] = np.array(loc + (v - loc) * (hi[i] / d))
    return V


def settle(V, F, skin, hi, skip=(), zr=(-1.0, 9.0), rounds=3, after=None):
    """Alternates unpoke (nothing within 3 mm under a face) and pull_in (the contract's upper limits)."""
    bad = 0
    for _ in range(rounds):
        bad = unpoke(V, F, skin, skip_faces=skip, zr=zr, iters=3)
        push_out(V, skin, np.full(len(V), GAP_MIN + 0.5 * MM))
        pull_in(V, skin, hi)
        if after:
            after(V)
    return unpoke(V, F, skin, skip_faces=skip, zr=zr, iters=3)


def lift_faces(V, F, skin, lo=GAP_MIN + 0.3 * MM, skip=(), iters=4):
    """Pushes out the corners of faces whose centre sits closer than lo to the skin (faces A, B, C): on a tight
    curve a quad's middle sags below its corners. Returns how many face centres are still too close."""
    skip = set(skip)
    ids = [i for i in range(len(F)) if i not in skip]
    bad = []
    for it in range(iters + 1):
        C = np.array([V[F[i]].mean(0) for i in ids])
        dmin, _, at = skin.signed(C)
        bad = np.where(dmin < lo)[0]
        if len(bad) == 0 or it == iters:
            break
        for b in bad:
            loc, fn, fi, _d = skin.bvh["A"].find_nearest(Vector(at[b]))
            n = np.array(skin.normal(fi, loc))
            for gi in F[ids[b]]:
                V[gi] += n * (lo - dmin[b] + 0.1 * MM)
    return len(bad)


# ---------------------------------------------------------------- crossed collar
def collar_low(skin, V, info):
    """The collar band (eri): one doubled strip from under the crossing (the right lapel's end, toward his left), up
    the right V, round the back of the neck (standing a little there), down the left V and over the crossing (left
    over right), ending under the cuirass. Returns verts, faces and the strip's path."""
    m, yk = info["mesh"], info["yk"]
    keys = ([yk(-i, KJF) for i in range(0, KN + 1)] + [yk(-KN, j) for j in range(KJF + 1, KJB)] +
            [yk(i, KJB) for i in range(-KN, KN + 1)] + [yk(KN, j) for j in range(KJB - 1, KJF, -1)] +
            [yk(i, KJF) for i in range(KN, -1, -1)])
    line = [skin.onto(V[m.idx[k]], 0.0) for k in keys]  # apex, up the right V, back, down the left V, apex
    ext = []
    for corner in (line[KN], line[-KN - 1]):  # continue each lapel line past the apex
        d = line[0] - corner
        d /= np.linalg.norm(d)
        ext.append([skin.onto(line[0] + d * s, 0.0) for s in (0.025, 0.05, 0.075)])
    pts = ext[0][::-1] + line + ext[1]  # under end (his left) ... over end (his right)
    path = [np.array(p) for p in catmull([Vector(p) for p in pts], 0.0175)]
    apex = [i for i, p in enumerate(path) if np.linalg.norm(p - line[0]) < 0.006]
    a_under, a_over = apex[0], apex[-1]
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    hole = np.array([0.0, -0.02, 1.50])
    secs, prevB = [], None
    for i, p in enumerate(path):
        T = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        loc, fn, fi, _ = skin.bvh["A"].find_nearest(Vector(p))
        N = np.array(skin.normal(fi, loc))
        B = np.cross(N, T)
        B /= np.linalg.norm(B)
        if prevB is None:
            B *= 1 if B.dot(p - hole) > 0 else -1
        elif B.dot(prevB) < 0:
            B = -B
        prevB = B
        # the under lapel stays low near the crossing, the over lapel rides over it
        wu = 1.0 if i < a_under else 1 - smoothstep(0.03, 0.06, s[i] - s[a_under]) if i < a_over else 0.0
        wo = 1.0 if i > a_over else 1 - smoothstep(0.03, 0.06, s[a_over] - s[i]) if i > a_under else 0.0
        lo_ = COLLAR_STD[0] * (1 - wu - wo) + COLLAR_UNDER[0] * wu + COLLAR_TOP[0] * wo
        hi_ = COLLAR_STD[1] * (1 - wu - wo) + COLLAR_UNDER[1] * wu + COLLAR_TOP[1] * wo
        over = COLLAR_OVER + 0.008 * smoothstep(1.42, 1.46, p[2])  # stands up the neck at the back and sides
        q = [p - B * over, p + B * (COLLAR_W / 2 - over), p + B * (COLLAR_W - over)]
        bot = [skin.onto(x, lo_) for x in q]
        top = [skin.onto(x, hi_) for x in q]
        secs.append(bot + top[::-1])
    Vc = np.array([v for sec in secs for v in sec])
    Fc = []
    n = len(secs)
    for i in range(n - 1):
        a, b = 6 * i, 6 * (i + 1)
        Fc += [[a + j, a + (j + 1) % 6, b + (j + 1) % 6, b + j] for j in range(6)]
    for a in (0, 6 * (n - 1)):
        Fc += [[a, a + 1, a + 4, a + 5], [a + 1, a + 2, a + 3, a + 4]]
    return Vc, Fc, np.array(path)


# ---------------------------------------------------------------- trousers (hakama)
def leg_hull(skin, z, side):
    return hull2d(skin.section(z, 0.0, 0.26) if side == "L" else skin.section(z, -0.26, 0.0))


def hakama_low(skin):
    m = Mesh()
    R = len(H_TOP) - 1
    half = H_N // 2
    for r, z in enumerate(H_TOP):  # one tube round both legs
        H = hull2d(skin.section(z))
        c = np.array([0.0, (H[:, 1].min() + H[:, 1].max()) / 2])
        a, b = H[:, 0].max(), (H[:, 1].max() - H[:, 1].min()) / 2
        off = interp(H_OFF, z) * MM
        for k in range(half + 1):
            t = TAU * k / H_N
            p, n = hull_hit(H, c, (a * math.sin(t), -b * math.cos(t)))
            q = p + n * off
            if k in (0, half):
                q[0] = 0.0
            m.v(("h", r, k), [q[0], q[1], z])
            if 0 < k < half:
                m.v(("h", r, H_N - k), [-q[0], q[1], z])
    f0, b0 = m.P[m.idx[("h", R, 0)]], m.P[m.idx[("h", R, half)]]
    for q in range(1, H_SEAM + 1):  # crotch seam, front to back between the thighs
        m.v(("seam", q), f0 + (b0 - f0) * q / (H_SEAM + 1))
    tops = {"L": [("h", R, k) for k in range(half + 1)] + [("seam", q) for q in range(H_SEAM, 0, -1)],
            "R": [("h", R, k % H_N) for k in range(half, H_N + 1)] + [("seam", q) for q in range(1, H_SEAM + 1)]}
    rings = {}
    for side, sx in (("L", 1), ("R", -1)):
        Hs = leg_hull(skin, H_SPLIT, side)
        cs = (Hs.min(0) + Hs.max(0)) / 2
        top = tops[side]
        ang = np.unwrap([math.atan2(m.P[m.idx[k]][1] - cs[1], m.P[m.idx[k]][0] - cs[0]) for k in top])
        M = len(top)
        step = TAU / M * (1 if ang[1] > ang[0] else -1)
        uni = ang[0] + step * np.arange(M)
        rings[side] = [top]
        for r, z in enumerate(H_LEG):
            H = leg_hull(skin, z, side)
            c = (H.min(0) + H.max(0)) / 2
            w = min(1.0, (r + 1) / 3)
            off = interp(H_OFF, z) * MM
            ring = []
            for j in range(M):
                a = ang[j] * (1 - w) + uni[j] * w
                p, n = hull_hit(H, c, (math.cos(a), math.sin(a)))
                o = off
                if n[0] * sx < 0:  # inner side: never past x = +-H_LEGX
                    o = min(o, max(GAP_MIN + 1 * MM, (abs(p[0]) - H_LEGX) / abs(n[0])))
                q = p + n * o
                m.v(("hl", side, r, j), [q[0], q[1], z])
                ring.append(("hl", side, r, j))
            rings[side].append(ring)
        H = leg_hull(skin, H_LEG[-1], side)
        c = (H.min(0) + H.max(0)) / 2
        lip = []
        for j, k in enumerate(rings[side][-1]):
            p = m.P[m.idx[k]].copy()
            d = p[:2] - c
            p[:2] -= d / np.linalg.norm(d) * 2.2 * MM
            p[2] += 0.009
            m.v(("hl", side, "lip", j), p)
            lip.append(("hl", side, "lip", j))
        rings[side].append(lip)
    for r in range(R):
        m.ring_faces([("h", r, k) for k in range(H_N)], [("h", r + 1, k) for k in range(H_N)])
    for side in "LR":
        rs = rings[side]
        for r in range(len(rs) - 1):
            m.ring_faces(rs[r], rs[r + 1], "lip" if r == len(rs) - 2 else "main")
    return m.array(), m.F, dict(lips={i for i, t in enumerate(m.tags) if t == "lip"}, mesh=m, rings=rings)


def hakama_limits(P):
    """Upper limit off the skin per hakama point: 8 mm above z 1.02 (the skirt's inside is 14 mm off the skin there),
    the waist and hip caps, 45 mm under the skirt (z 0.60-0.80), the billow's 70 mm (z 0.456-0.56, blended over
    0.56-0.60), the tie's 8 mm (z 0.437-0.445, ramping up to the billow over 12 mm: the overhang) and 14 mm on the hem."""
    z = P[:, 2]
    # the ramp starts 1 mm above the tie zone, so a point the clamp nudges down across z 0.445 is still within 8 mm
    leg = np.interp(z, (TIE_ZONE[1] + 0.001, TIE_ZONE[1] + 0.012, 0.56, 0.60), (TIE_MAX, HAK_BILLOW[1], HAK_BILLOW[1], HAK_UPPER_MAX))
    return np.select([z >= 1.02, z >= 0.95, z >= 0.80, z >= TIE_ZONE[0]], [8 * MM, HAK_WAIST_MAX, HAK_HIP_MAX, leg],
                     14 * MM)


# ---------------------------------------------------------------- knee ties, wraps, shoes
def tie_frame(skin, side):
    """The knee tie's closed path (on the hakama at TIE_Z, starting at the knot), the knot point, the path's tangent
    there and the outward direction."""
    H = leg_hull(skin, TIE_Z, side)
    c = (H.min(0) + H.max(0)) / 2
    r_off = interp(H_OFF, TIE_Z) * MM + 1.4 * MM + TIE_D / 2
    sx = 1 if side == "L" else -1
    k0 = math.radians(TIE_ANGLE)
    knot_dir = np.array([sx * math.sin(k0), -math.cos(k0)])
    a0 = math.atan2(knot_dir[1], knot_dir[0])
    path = []
    for j in range(20):
        a = a0 + TAU * j / 20
        p, n = hull_hit(H, c, (math.cos(a), math.sin(a)))
        q = p + n * r_off
        path.append(np.array([q[0], q[1], TIE_Z]))
    tangent = path[1] - path[-1]
    tangent /= np.linalg.norm(tangent)
    return path, path[0], tangent, np.array([knot_dir[0], knot_dir[1], 0.0])


def tie_end_path(skin, knot, tangent, out, k):
    """Control points of one hanging end: from the knot down the shin over the wraps, 9-10 cm long."""
    sgn = 1 if k == 0 else -1
    start = knot + out * 0.004 + tangent * 0.006 * sgn
    pts = [start]
    for z, dx in ((0.03, 0.002), (0.062, 0.006), (0.093 if k == 0 else 0.085, 0.010)):
        pts.append(skin.onto(start + np.array([0, 0, -z]) + tangent * dx * sgn, 11.5 * MM))
    return pts


def lathe_axis(profile, segs, centre, axis, tag="rope"):
    """Surface of revolution of [(r, h)] round axis through centre."""
    from gkit.shapes import lathe
    v, f, _ = lathe(profile, segs, tag)
    M = Matrix.Translation(Vector(centre)) @ Vector((0, 0, 1)).rotation_difference(Vector(axis)).to_matrix().to_4x4()
    return np.array([tuple(M @ Vector(p)) for p in v]), [list(x) for x in f]


def wraps_low(skin):
    m = Mesh()
    for side in "LR":
        rings = []
        for r, z in enumerate(W_Z):
            H = leg_hull(skin, z, side)
            c = (H.min(0) + H.max(0)) / 2
            ring = []
            for j in range(W_N):
                a = -math.pi / 2 + TAU * j / W_N
                p, n = hull_hit(H, c, (math.cos(a), math.sin(a)))
                q = p + n * W_OFFS[r]
                if r in W_TUCK:  # tucked rings sit a true 3.5 mm off the skin, not off the hull (assembly)
                    q = skin.onto([q[0], q[1], z], W_TUCK_OFF)[:2]
                m.v(("w", side, r, j), [q[0], q[1], z])
                ring.append(("w", side, r, j))
            rings.append(ring)
        for r in range(len(rings) - 1):
            m.ring_faces(rings[r], rings[r + 1])
    return m.array(), m.F


def shoe_off(z):
    return interp(((0.0, 8.0), (0.006, 8.0), (0.012, 5.5), (0.02, 5.2), (0.06, 5.2), (0.066, 6.5), (0.082, 12.5),
                   (0.098, 15.0), (0.112, 15.5)), z) * MM  # fix round 2: sole ledge 2.5 mm proud; collar 3.3-4.4 mm
    # wider so the wraps tuck inside it with >= 3 mm between the layers


def shoes_low(skin):
    m = Mesh()
    for side in "LR":
        rings = []
        for r, z in enumerate(S_Z):
            H = leg_hull(skin, max(z, 0.012), side)
            c = (H.min(0) + H.max(0)) / 2
            a, b = (H.max(0) - H.min(0)) / 2
            ring = []
            for j in range(S_N):
                t = TAU * j / S_N
                d = np.array([a * math.sin(t), -b * math.cos(t)])
                if side == "R":
                    d[0] = -d[0]  # mirrored order: toe 0, outer side, heel S_N / 2, inner side
                p, n = hull_hit(H, c, d)
                q = p + n * shoe_off(z)
                m.v(("s", side, r, j), [q[0], q[1], z])
                ring.append(("s", side, r, j))
            rings.append(ring)
        top = rings[-1]
        cc = np.mean([m.P[m.idx[k]] for k in top], axis=0)
        lip = []
        for j, k in enumerate(top):
            p = m.P[m.idx[k]].copy()
            d = p[:2] - cc[:2]
            p[:2] -= d / np.linalg.norm(d) * 1.2 * MM
            p[2] -= 0.010
            m.v(("s", side, "lip", j), p)
            lip.append(("s", side, "lip", j))
        rings.append(lip)
        for r in range(len(rings) - 1):
            m.ring_faces(rings[r], rings[r + 1], "lip" if r == len(rings) - 2 else "main")
        bot, h = rings[0], S_N // 2
        mid = {}
        for k in range(1, h):
            mid[k] = ("sm", side, k)
            m.v(mid[k], (m.P[m.idx[bot[k]]] + m.P[m.idx[bot[S_N - k]]]) / 2)
        m.face([bot[0], bot[1], mid[1], bot[S_N - 1]], "sole")
        for k in range(1, h - 1):
            m.face([bot[k], bot[k + 1], mid[k + 1], mid[k]], "sole")
            m.face([mid[k], mid[k + 1], bot[S_N - k - 1], bot[S_N - k]], "sole")
        m.face([bot[h - 1], bot[h], bot[h + 1], mid[h - 1]], "sole")
    return m.array(), m.F, m.tags


def tie_low(skin):
    """Knee ties: a rope ring and a knot lump per leg (one object), and the four hanging ends with their chains."""
    parts, ends = [], []
    for side in "LR":
        path, knot, tangent, out = tie_frame(skin, side)
        v, f, _ = sweep([Vector(p) for p in path], circle(TIE_D / 2, 6), "rope", closed=True)
        parts.append((np.array([tuple(p) for p in v]), f))
        prof = [(0, -0.013), (0.0045, -0.011), (0.0068, -0.005), (0.0068, 0.005), (0.0045, 0.011), (0, 0.013)]
        parts.append(lathe_axis(prof, 8, knot + out * 0.0025, tangent))
        for k in range(2):
            ctrl = tie_end_path(skin, knot, tangent, out, k)
            v, f, _ = sweep(catmull([Vector(p) for p in ctrl], 0.02), circle(0.0034, 6), "rope")
            ends.append((side, k, np.array([tuple(p) for p in v]), f, ctrl))
    return join_arrays(parts) + (ends,)


def join_arrays(parts):
    V, F = [], []
    for v, f in parts:
        o = len(V)
        V += [tuple(p) for p in v]
        F += [[i + o for i in fc] for fc in f]
    return np.array(V), F


# ---------------------------------------------------------------- weights
def transfer_weights(obj, skin, smooth_ids=(), smooth_iters=0, fix=None):
    """Vertex groups from guardian_body: nearest face (A), interpolated over its corners by inverse distance,
    optionally smoothed over the garment's own edges at smooth_ids, then cut to 4 influences and normalised."""
    me = obj.data
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    W = np.zeros((n, len(skin.bones)), np.float32)
    for i, p in enumerate(co):
        loc, fn, fi, d = skin.bvh["A"].find_nearest(Vector(p))
        vs = list(skin.polys[fi])
        dd = np.linalg.norm(skin.co["A"][vs] - np.array(loc), axis=1) + 1e-5
        w = (1 / dd) / (1 / dd).sum()
        W[i] = (skin.W[vs] * w[:, None]).sum(0)
    if smooth_iters and len(smooth_ids):
        nb = [set() for _ in range(n)]
        for e in me.edges:
            a, b = e.vertices
            nb[a].add(b)
            nb[b].add(a)
        ids = np.array(sorted(smooth_ids))
        for _ in range(smooth_iters):
            W[ids] = 0.5 * W[ids] + 0.5 * np.array([W[list(nb[i])].mean(0) for i in ids])
    if fix:
        fix(co, W)
    top = np.argsort(-W, axis=1)[:, :4]
    W4 = np.zeros_like(W)
    rows = np.arange(n)[:, None]
    W4[rows, top] = W[rows, top]
    W4 /= W4.sum(1)[:, None]
    for g in list(obj.vertex_groups):
        obj.vertex_groups.remove(g)
    for b, name in enumerate(skin.bones):
        ids = np.where(W4[:, b] > 1e-4)[0]
        if len(ids):
            vg = obj.vertex_groups.new(name=name)
            for i in ids:
                vg.add([int(i)], float(W4[i, b]), "REPLACE")
    return W4


# ---------------------------------------------------------------- high-poly helpers
def copy_object(obj, name, drop_faces=()):
    """A plain copy of obj's mesh (no custom properties or groups), without the faces drop_faces."""
    me = obj.data.copy()
    me.name = name
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if drop_faces:
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop_faces], context="FACES")
        bm.to_mesh(me)
        bm.free()
    return o


def apply_mod(obj, kind, **props):
    mod = obj.modifiers.new(kind.lower(), kind)
    for k, v in props.items():
        setattr(mod, k, v)
    with bpy.context.temp_override(object=obj, active_object=obj):
        bpy.ops.object.modifier_apply(modifier=mod.name)


def set_group(obj, name, weights):
    vg = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
    for i, w in enumerate(weights):
        if w > 0:
            vg.add([i], float(min(1.0, w)), "REPLACE")


def drape(obj, collider, frames, grow, mass=0.18, bend=0.4):
    """Blender cloth sim on obj (vertex groups "pin" and "grow" set), colliding with the body, run to the last frame
    and applied. grow: how much bigger the weight-1 parts want to be (their rest is larger than their pinned fit,
    so they buckle into folds). Returns the seconds it took."""
    t = time.time()
    col = collider.modifiers.new("collision", "COLLISION")
    collider.collision.thickness_outer, collider.collision.thickness_inner = 0.0035, 0.004
    collider.collision.cloth_friction = 8.0
    mod = obj.modifiers.new("cloth", "CLOTH")
    s = mod.settings
    s.quality, s.mass, s.air_damping = 8, mass, 2.0
    s.tension_stiffness = s.compression_stiffness = 12.0
    s.shear_stiffness, s.bending_stiffness = 4.0, bend
    s.vertex_group_mass, s.pin_stiffness = "pin", 2.0
    s.vertex_group_shrink, s.shrink_min, s.shrink_max = "grow", 0.0, -grow
    mod.collision_settings.distance_min = 0.0015
    mod.collision_settings.collision_quality = 3
    mod.point_cache.frame_start, mod.point_cache.frame_end = 1, frames
    sc = bpy.context.scene
    for f in range(1, frames + 1):
        sc.frame_set(f)
    with bpy.context.temp_override(object=obj, active_object=obj):
        bpy.ops.object.modifier_apply(modifier=mod.name)
    collider.modifiers.remove(col)
    sc.frame_set(1)
    return time.time() - t


def vnormals(obj):
    n = np.empty(len(obj.data.vertices) * 3)
    obj.data.vertices.foreach_get("normal", n)
    return n.reshape(-1, 3)


def set_coords(obj, P):
    obj.data.vertices.foreach_set("co", np.asarray(P, float).ravel())
    obj.data.update()


def seg_dist(P, path):
    """Distance from each point of P to the polyline path."""
    best = np.full(len(P), 1e9)
    for a, b in zip(path[:-1], path[1:]):
        ab = b - a
        t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
        best = np.minimum(best, np.linalg.norm(P - (a + t[:, None] * ab), axis=1))
    return best


def boundary_dist(obj):
    """Distance from each vertex to the mesh's open edges (hems)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    pts = []
    for e in bm.edges:
        if e.is_boundary:
            a, b = e.verts[0].co, e.verts[1].co
            n = max(1, int((a - b).length / 0.001))
            pts += [a.lerp(b, k / n) for k in range(n + 1)]
    bm.free()
    P = coords(obj)
    if not pts:
        return np.full(len(P), 1e9)
    kd = KDTree(len(pts))
    for i, p in enumerate(pts):
        kd.insert(p, i)
    kd.balance()
    return np.array([kd.find(Vector(p))[2] for p in P])


def detail(obj, seams=(), hem=True):
    """Seams (a sewn groove with the seam allowance raised either side) along the polylines in seams, and rolled
    hems (a raised fold with a stitch line 9 mm in) along the open edges, as displacement along the normals."""
    P, N = coords(obj), vnormals(obj)
    d = np.zeros(len(P))
    for path in seams:
        s = seg_dist(P, np.asarray(path))
        d += -0.7 * MM * np.exp(-(s / (1.3 * MM)) ** 2) + 0.35 * MM * np.exp(-((s - 3.2 * MM) / (1.5 * MM)) ** 2)
    if hem:
        b = boundary_dist(obj)
        d += 0.45 * MM * (1 - np.clip((b - 0.010) / 0.003, 0, 1)) - 0.4 * MM * np.exp(-((b - 0.009) / (1.0 * MM)) ** 2)
    set_coords(obj, P + N * d[:, None])


def follow(low_P, pre, post, radius):
    """Moves each low vertex by the mean drape displacement of the high vertices within radius of it."""
    kd = KDTree(len(pre))
    for i, p in enumerate(pre):
        kd.insert(Vector(p), i)
    kd.balance()
    out = low_P.copy()
    disp = post - pre
    for i, p in enumerate(low_P):
        hits = kd.find_range(Vector(p), radius)
        if hits:
            w = np.array([1 - h[2] / radius for h in hits]) + 1e-3
            out[i] = p + (disp[[h[1] for h in hits]] * w[:, None]).sum(0) / w.sum()
    return out


def clamp_high(obj, lo, hi):
    """Keeps a draped high inside the contract band: lo..hi[i] off the skin (face A; the head-only faces B and C
    don't reach the cloth below the collar)."""
    P = coords(obj)
    push_out(P, SKIN, lo(P) if callable(lo) else np.full(len(P), lo), keys="A", smooth=True)
    pull_in(P, SKIN, hi)
    set_coords(obj, P)


def shell(obj, t, hi_fn, lo=GAP_MIN, dbg=False):
    """Gives a finished high surface its cloth thickness t inside the contract band: the surface is clamped to
    lo + t/2 .. hi - t/2 off the skin (faces A, B, C), solidified (no even offset: it spikes at tight folds), then
    every vertex is clamped once more to lo .. hi with a 0.15 mm margin. hi_fn(P) gives the upper limit per vertex;
    lo is a number or lo(P) per vertex."""
    lof = lo if callable(lo) else (lambda Q: np.full(len(Q), lo))
    P = coords(obj)
    e = np.empty(len(obj.data.edges) * 2, np.int64)
    obj.data.edges.foreach_get("vertices", e)
    a, b = e.reshape(-1, 2).T
    deg = np.bincount(np.r_[a, b], minlength=len(P)).astype(float)[:, None]
    for _ in range(4):  # clamp, then spread each correction over its neighbourhood so a clamp leaves no flat facet
        Q = P.copy()
        push_out(Q, SKIN, lof(Q) + t / 2 + 0.3 * MM, smooth=True)
        pull_in(Q, SKIN, hi_fn(Q) - t / 2 - 0.3 * MM)
        c = Q - P
        if np.abs(c).max() < 1e-6:
            break
        for _ in range(12):
            s = np.zeros_like(c)
            np.add.at(s, a, c[b])
            np.add.at(s, b, c[a])
            avg = s / np.maximum(deg, 1)
            c = np.where((np.linalg.norm(avg, axis=1) > np.linalg.norm(c, axis=1))[:, None], avg, 0.5 * (c + avg))
        P = P + c
    if dbg:
        set_coords(obj, P)
        dih("shell soft clamp", obj)
    push_out(P, SKIN, lof(P) + t / 2 + 0.3 * MM, smooth=True)
    pull_in(P, SKIN, hi_fn(P) - t / 2 - 0.3 * MM)
    set_coords(obj, P)
    if dbg:
        dih("shell hard clamp", obj)
    apply_mod(obj, "SOLIDIFY", thickness=t, offset=0.0, use_rim=True, use_even_offset=False)
    if dbg:
        dih("solidify", obj)
    P = coords(obj)
    for _ in range(3):  # a pull toward the skin can move a point to where the limit is lower: repeat
        push_out(P, SKIN, lof(P) + 0.15 * MM, smooth=True)
        pull_in(P, SKIN, hi_fn(P) - 0.15 * MM)
    set_coords(obj, P)


def low_category(obj_low, P_high, cats):
    """Per high vertex, the category of its nearest low vertex."""
    Pl = coords(obj_low)
    kd = KDTree(len(Pl))
    for i, p in enumerate(Pl):
        kd.insert(Vector(p), i)
    kd.balance()
    return np.array([cats[kd.find(Vector(p))[1]] for p in P_high])


def tube_points(rings, n_around, n_along):
    """Dense points on a tube given its low rings (list of (M, 3) arrays, top first): Catmull-Rom across rings and
    round each ring. Returns an (n_along, n_around, 3) array."""
    R = np.asarray(rings)
    M = R.shape[1]
    cols = []
    for j in range(M):
        pts = catmull([Vector(p) for p in R[:, j]], 0.002)
        pts = np.array([tuple(p) for p in pts])
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        u = np.linspace(0, s[-1], n_along)
        cols.append(np.array([np.interp(u, s, pts[:, k]) for k in range(3)]).T)
    C = np.stack(cols, axis=1)  # (n_along, M, 3)
    out = np.zeros((n_along, n_around, 3))
    for a in range(n_along):
        ring = catmull([Vector(p) for p in C[a]], 0.002, closed=True)
        ring = np.array([tuple(p) for p in ring])
        ring = np.vstack([ring, ring[:1]])
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))])
        u = np.linspace(0, s[-1], n_around, endpoint=False)
        out[a] = np.array([np.interp(u, s, ring[:, k]) for k in range(3)]).T
    return out


def grid_faces(n_along, n_around, closed=True):
    F = []
    for a in range(n_along - 1):
        for j in range(n_around if closed else n_around - 1):
            k = (j + 1) % n_around
            F.append([a * n_around + j, a * n_around + k, (a + 1) * n_around + k, (a + 1) * n_around + j])
    return F


# ---------------------------------------------------------------- build: lows
t0 = time.time()
geo.reset_scene()
body, _ = load_body()
for mod in list(body.modifiers):
    body.modifiers.remove(mod)
SKIN = Skin(body)
print("CLOTH skin ready", round(time.time() - t0, 1), "s")


def made(name, V, F, tag, bone="skin", lips=(), mats=None, face_tags=None):
    obj = to_object(name, V, F, face_tags, mats or (tag,))
    orient(obj, SKIN, lips)
    finish(obj, tag, "cloth", bone, "low" if name.endswith("_low") else "high")
    obj["lips"] = sorted(lips)  # turned-in hem faces (their normals face the body by design)
    return obj


LOW, POKES = {}, {}
# upper garment and its collar
V, F, KINFO = kinu_low(SKIN)
hi = np.full(len(V), UNDER_CUIRASS_MAX - 0.3 * MM)
for i in KINFO["sleeve_ids"]:
    hi[i] = CUFF_MAX - 1 * MM if abs(V[i][0]) > 0.60 else SLEEVE_MAX - 0.5 * MM
POKES["kinu fix"] = settle(V, F, SKIN, hi, KINFO["lips"], (1.13, 1.52))
Vc, Fc, COLLAR_PATH = collar_low(SKIN, V, KINFO)
POKES["collar fix"] = unpoke(Vc, Fc, SKIN, zr=(1.13, 1.56))
POKES["collar sag"] = lift_faces(Vc, Fc, SKIN)
POKES["kinu sag"] = lift_faces(V, F, SKIN, skip=KINFO["lips"])
NK = len(V)
LOW["kinu"] = made("cloth_kinu_low", np.vstack([V, Vc]), F + [[i + NK for i in f] for f in Fc], "cloth",
                   lips=KINFO["lips"])
# trousers
V, F, HINFO = hakama_low(SKIN)
hi = np.where(V[:, 2] < TIE_ZONE[0], np.inf, hakama_limits(V) - np.where(V[:, 2] >= 0.95, 0.5 * MM, 1 * MM))


def legs_apart(V):
    m = V[:, 2] < H_SPLIT - 0.005
    V[m, 0] = np.sign(V[m, 0]) * np.maximum(np.abs(V[m, 0]), H_LEGX)


POKES["hakama fix"] = settle(V, F, SKIN, hi, HINFO["lips"], (0.40, 1.10), after=legs_apart)
LOW["hakama"] = made("cloth_hakama_low", V, F, "cloth", lips=HINFO["lips"])
# leg wraps, shoes, knee ties
V, F = wraps_low(SKIN)
POKES["wraps fix"] = settle(V, F, SKIN, np.full(len(V), WRAP_MAX - 0.4 * MM), (), (0.08, 0.46))
LOW["wraps"] = made("cloth_legwraps_low", V, F, "cloth2")
V, F, STAGS = shoes_low(SKIN)
SHOE_LIPS = {i for i, t in enumerate(STAGS) if t == "lip"}
POKES["shoes fix"] = unpoke(V, F, SKIN, skip_faces=SHOE_LIPS, zr=(0.013, 0.12), iters=6)
LOW["shoes"] = made("cloth_shoes_low", V, F, "leather", lips=SHOE_LIPS)
V, F, TIE_ENDS = tie_low(SKIN)
LOW["kneeties"] = made("cloth_kneeties_low", V, F, "rope")
for side, k, v, f, ctrl in TIE_ENDS:
    name = f"tieend{side}{k + 1}"
    obj = made(f"cloth_{name}_low", v, f, "rope", bone=f"cord_knee_{side.lower()}_{k + 1}")
    obj["chain"] = [list(map(float, p)) for p in ctrl]
    obj["chain_parent"] = f"calf_{side.lower()}"
    LOW[name] = obj
print("CLOTH lows built", round(time.time() - t0, 1), "s;", {k: v for k, v in POKES.items()})


# ---------------------------------------------------------------- checks
def coords(obj):
    co = np.empty(len(obj.data.vertices) * 3)
    obj.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def face_centres(obj, skip=()):
    skip = set(skip)
    return np.array([tuple(p.center) for p in obj.data.polygons if p.index not in skip])


def mm(x):
    return f"{x * 1000:.1f} mm"


def where(p):
    return f"({p[0]:+.3f}, {p[1]:+.3f}, {p[2]:.3f})"


def band(name, P, lo=None, hi=None, extra=""):
    """Checks that the points P sit between lo and hi off the skin (min over faces A, B, C for lo; max for hi)."""
    if len(P) == 0:
        check(name, False, "no points")
        return
    dmin, dmax, at = SKIN.signed(P)
    i, j = int(np.argmin(dmin)), int(np.argmax(dmax))
    ok = (lo is None or dmin[i] >= lo - 1e-5) and (hi is None or dmax[j] <= hi + 1e-5)
    rng = f"[{'' if lo is None else mm(lo)} .. {'' if hi is None else mm(hi)}]"
    check(name, ok, f"min {mm(dmin[i])} at {where(P[i])}, max {mm(dmax[j])} at {where(P[j])}; contract {rng}{extra}")


def billow_checks(lv, P, keep):
    """Kiran's billow rule (2026-12-12) on the hakama points P (keep: not hem-lip points): z 0.45-0.56 peaks 60-70 mm
    off the skin on each leg, the tie zone is 3-8 mm, and each leg's billow stands 25 mm or more outside its tie at the
    front, the back and the outer side (the side and front silhouettes)."""
    z = P[:, 2]
    band(f"hakama {lv} under the skirt z 0.60-0.80 <= 45 mm", P[(z >= 0.60) & (z < 0.80)], GAP_MIN, HAK_UPPER_MAX)
    band(f"hakama {lv} billow z 0.45-0.60 <= 70 mm", P[(z >= 0.45) & (z < 0.60)], GAP_MIN, HAK_BILLOW[1])
    band(f"hakama {lv} pinched at the knee tie z 0.437-0.445 3-8 mm",
         P[(z >= TIE_ZONE[0]) & (z <= TIE_ZONE[1]) & keep], GAP_MIN, TIE_MAX)
    for side, sx in (("L", 1), ("R", -1)):
        mine = P[:, 0] * sx > 0
        zone, tie = P[mine & (z >= 0.45) & (z <= 0.56)], P[mine & (z >= TIE_ZONE[0]) & (z <= TIE_ZONE[1]) & keep]
        peak = SKIN.signed(zone)[1]
        i = int(np.argmax(peak))
        check(f"hakama {lv} {side} billow peak z 0.45-0.56 is 60-70 mm off the skin",
              HAK_BILLOW[0] - 1e-5 <= peak[i] <= HAK_BILLOW[1] + 1e-5, f"peak {mm(peak[i])} at {where(zone[i])}")
        out = {"front": (-zone[:, 1]).max() + tie[:, 1].min(), "back": zone[:, 1].max() - tie[:, 1].max(),
               "outer side": (sx * zone[:, 0]).max() - (sx * tie[:, 0]).max()}
        check(f"hakama {lv} {side} billow's widest point >= 25 mm outside the tie (front, back, outer side)",
              min(out.values()) >= 0.025, ", ".join(f"{k} {mm(v)}" for k, v in out.items()))


def low_checks():
    k = LOW["kinu"]
    Pk = coords(k)
    sleeve = np.zeros(len(Pk), bool)
    sleeve[list(KINFO["sleeve_ids"])] = True
    collar = np.arange(len(Pk)) >= NK
    cuff = sleeve & (np.abs(Pk[:, 0]) > 0.60)
    torso = ~sleeve & ~collar
    band("kinu band and yoke 3-8 mm (under the cuirass)", Pk[torso], GAP_MIN, UNDER_CUIRASS_MAX)
    band("kinu sleeves 3-15 mm", Pk[sleeve & ~cuff], GAP_MIN, SLEEVE_MAX)
    band("kinu cuffs 3-25 mm", Pk[cuff], GAP_MIN, CUFF_MAX)
    cz = Pk[collar]
    band("collar under the cuirass (z < 1.38) 3-8 mm", cz[cz[:, 2] < 1.38], GAP_MIN, UNDER_CUIRASS_MAX)
    band("collar above the cuirass rim >= 3 mm", cz[cz[:, 2] >= 1.38], GAP_MIN)
    band("kinu faces (centres) >= 3 mm", face_centres(k, KINFO["lips"]), GAP_MIN)
    check("kinu hem at z 1.15-1.16 (under the cuirass, below its armholes' lowest edge 1.187)",
          1.15 <= Pk[torso][:, 2].min() <= 1.16, f"lowest {Pk[torso][:, 2].min():.3f}")
    sm = (SKIN.co["A"][:, 2] > K_HEM + 0.006) & (SKIN.co["A"][:, 2] < 1.30) & (np.abs(SKIN.co["A"][:, 0]) < 0.19)
    kb = BVHTree.FromPolygons(Pk.tolist(), [list(p.vertices) for p in k.data.polygons if max(p.vertices) < NK])
    bare = [i for i in np.where(sm)[0] if kb.ray_cast(Vector(SKIN.co["A"][i] + SKIN.vn[i] * 3e-4),
                                                      Vector(SKIN.vn[i]), 0.03)[0] is None]
    check("torso skin z 1.16-1.30 covered by the kinu (no skin through the cuirass armholes)", not bare,
          f"{len(bare)} of {sm.sum()} skin vertices bare" + (f", e.g. {where(SKIN.co['A'][bare[0]])}" if bare else ""))
    check("collar visible above the cuirass rim (z 1.38 .. neck base)", cz[:, 2].max() > 1.47,
          f"collar z {cz[:, 2].min():.3f} .. {cz[:, 2].max():.3f}; neck base {LM['points']['neck_front'][2]:.3f}")
    left_over = COLLAR_PATH[-1][0] < 0 < COLLAR_PATH[0][0]
    check("collar crosses left over right", left_over,
          f"over end x {COLLAR_PATH[-1][0]:+.3f} (his right), under end x {COLLAR_PATH[0][0]:+.3f} (his left)")
    h = LOW["hakama"]
    Ph = coords(h)
    lipv = {v for fi in HINFO["lips"] for v in h.data.polygons[fi].vertices}
    keep = np.array([i not in lipv for i in range(len(Ph))])
    z = Ph[:, 2]
    band("hakama >= 3 mm everywhere", Ph, GAP_MIN)
    band("hakama waist z 0.95-1.05 <= 10 mm", Ph[(z >= 0.95) & (z <= 1.05)], GAP_MIN, HAK_WAIST_MAX)
    band("hakama hips z 0.80-0.95 <= 30 mm", Ph[(z >= 0.80) & (z < 0.95)], GAP_MIN, HAK_HIP_MAX)
    billow_checks("low", Ph, keep)
    band("hakama faces (centres) >= 3 mm", face_centres(h, HINFO["lips"]), GAP_MIN)
    xs = Ph[(z < H_SPLIT - 0.01)]
    check("hakama legs stay apart (each on its own side of x = 0)", np.abs(xs[:, 0]).min() >= H_LEGX - 1e-4,
          f"closest {mm(np.abs(xs[:, 0]).min())} from x = 0")
    Pw = coords(LOW["wraps"])
    band("leg wraps 3-8 mm", Pw, GAP_MIN, WRAP_MAX)
    band("leg wraps faces (centres) >= 3 mm", face_centres(LOW["wraps"]), GAP_MIN)
    s = LOW["shoes"]
    Ps = coords(s)
    band("shoe uppers >= 3 mm", Ps[Ps[:, 2] > 0.0065], GAP_MIN)
    dmin, _, _ = SKIN.signed(Ps[Ps[:, 2] <= 0.0065])
    print("CLOTH note: shoe sole (z <= 6.5 mm) min", mm(dmin.min()), "off the skin: the soles of the feet stand on it")
    Pt = np.vstack([coords(LOW[n]) for n in LOW if n.startswith("tie")] + [coords(LOW["kneeties"])])
    band("knee ties and ends >= 3 mm", Pt, GAP_MIN)
    # skin poking through between vertices (every face, all three faces of the head)
    for name, obj, zr, lips in (("kinu", k, (1.13, 1.52), KINFO["lips"]), ("hakama", h, (0.40, 1.10), HINFO["lips"]),
                                ("wraps", LOW["wraps"], (0.08, 0.46), ()), ("shoes", s, (0.013, 0.12), SHOE_LIPS)):
        V = coords(obj)
        F = [list(p.vertices) for p in obj.data.polygons]
        if name == "kinu":
            F = [f for f in F if max(f) < NK]
        bad = unpoke(V, F, SKIN, lo=GAP_MIN, iters=0, skip_faces=lips, zr=zr)
        check(f"{name}: no skin within 3 mm under it (faces A, B, C)", bad == 0, f"{bad} skin vertices")
    # axis, budget, topology
    allp = np.vstack([coords(o) for o in LOW.values()])
    arm = (np.abs(allp[:, 0]) > KX_R + 0.03) & (allp[:, 2] > 1.25)
    r = np.hypot(allp[~arm, 0], allp[~arm, 1])
    check("everything within 0.32 m of the vertical axis (arms excluded)", r.max() <= AXIS_MAX,
          f"max {r.max():.4f} m at {where(allp[~arm][np.argmax(r)])}")
    tris = {n: geo.triangles(o) for n, o in LOW.items()}
    check("low triangle budget", sum(tris.values()) <= BUDGET, f"{sum(tris.values())} <= {BUDGET}: {tris}")
    for n, o in LOW.items():
        st = stats(o)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        multi = sum(1 for e in bm.edges if len(e.link_faces) > 2)
        bnd = sum(1 for e in bm.edges if e.is_boundary)
        nonq = sum(1 for f in bm.faces if len(f.verts) != 4)
        lips = set(o["lips"])
        out = sum(1 for f in bm.faces if f.index not in lips and
                  f.normal.dot(f.calc_center_median() - SKIN.bvh["A"].find_nearest(f.calc_center_median())[0]) > 0)
        nf = len(bm.faces) - len(lips)
        bm.free()
        closed = n.startswith("tie") or n == "kneeties"
        ok = st["loose"] == 0 and multi == 0 and (bnd == 0 if closed else True)
        check(f"{n} low {'closed shells' if closed else 'clean open surface'}", ok,
              f"loose {st['loose']}, edges on 3+ faces {multi}, boundary edges {bnd}, non-quads {nonq}, "
              f"islands {st['islands']}")
        if closed:
            check(f"{n} low normals outward", st["inward"] == 0, f"{st['inward']} of {st['islands']} shells inward")
        else:
            if n == "kinu":  # the collar band is a closed shell inside this object
                nf = sum(1 for p in o.data.polygons if max(p.vertices) < NK) - len(lips)
                out = sum(1 for p in o.data.polygons if max(p.vertices) < NK and p.index not in lips and
                          p.normal.dot(p.center - SKIN.bvh["A"].find_nearest(p.center)[0]) > 0)
            check(f"{n} low normals face away from the body", out >= 0.97 * nf, f"{out} of {nf} faces")
    for n, o in LOW.items():
        if n.startswith("tieend"):
            ok = "chain" in o and len(o["chain"]) >= 3 and o["bone"].startswith("cord_")
            check(f"{n} chain recorded", ok, f"bone {o['bone']}, {len(o['chain'])} points, parent {o['chain_parent']}")
    return tris




# ---------------------------------------------------------------- build: highs (and the lows follow the drape)
HIGH, SIM_T = {}, {}
KS = len(SLEEVE_X)


def kinu_cats():
    """Per kinu low vertex: sleeve ring number (0 band/yoke/armhole, 1..KS sleeve, KS + 1 lip), -1 collar."""
    m = KINFO["mesh"]
    cats = np.zeros(len(coords(LOW["kinu"])), int)
    cats[NK:] = -1
    for side in "LR":
        for k, ring in enumerate(KINFO["rings"][side]):
            for key in ring:
                cats[m.idx[key]] = k
    return cats


def kinu_limits(P, cats):
    hi = np.where(cats <= 0, UNDER_CUIRASS_MAX, SLEEVE_MAX)
    hi = np.where((cats > 0) & (np.abs(P[:, 0]) > 0.60), CUFF_MAX, hi)
    return hi.astype(float)


def kinu_seams(P):
    m, yk, row = KINFO["mesh"], KINFO["yk"], KINFO["row"]
    paths = []
    for side in "LR":  # under-arm seams: the lowest vertex of each sleeve ring
        paths.append([min((P[m.idx[k]] for k in ring), key=lambda p: p[2]) for ring in KINFO["rings"][side][1:-1]])
    back = [P[m.idx[yk(0, j)]] for j in range(KJB, KJ + 1)] + [P[m.idx[("tb", r, 0)]] for r in range(len(K_ROWS) - 2, -1, -1)]
    return paths + [back]


ARM_Y, ARM_Z, ELBOW_X = -0.009, 1.3847, 0.444  # T-pose arm axis (the arm bones lie along x)
ELBOW_LO = 10.0 * MM  # the sleeve stands at least this far off the skin round the elbow (no pinch)


def elbow_lo(P, base):
    """Per vertex lower limit: ELBOW_LO over |x| 0.40-0.49 (feathered over 2.5 cm), base elsewhere."""
    a = np.abs(P[:, 0])
    w = np.clip(1 - (np.abs(a - ELBOW_X) - 0.040) / 0.060, 0, 1)
    return base + (ELBOW_LO - base) * w


CUFF_ROLL0 = SLEEVE_X[-1] - 0.068  # the cuff rolls start here (|x|); folds fade out 17-32 mm before it
SEAM_FADE = (0.017, 0.032)  # review round 3: every fold is gone 17 mm before a band seam, full 32 mm away
FOLD_SLOPE = math.tan(math.radians(30))  # steepest a fold flank may lean off the sleeve (gradient clamp)


def sleeve_frame(P):
    """Sleeve coordinates per point: |x| along the arm, the angle phi round it (0 front, +pi/2 top, -pi/2 the
    under-arm seam), the radius from the arm axis, and the arc distance from the under-arm seam."""
    a = np.abs(P[:, 0])
    dy, dz = P[:, 1] - ARM_Y, P[:, 2] - ARM_Z
    phi, rr = np.arctan2(dz, -dy), np.hypot(dy, dz)
    under = np.abs((phi + math.pi / 2 + math.pi) % TAU - math.pi) * rr
    return a, phi, rr, under


def raised(q, hw):
    """Raised-cosine cross-section: 1 on the crest, 0 with zero slope at |q| = hw (no step, no edge)."""
    return np.where(np.abs(q) < hw, 0.5 + 0.5 * np.cos(np.pi * np.clip(q / hw, -1, 1)), 0.0)


def edge_arrays(obj):
    e = np.empty(len(obj.data.edges) * 2, np.int64)
    obj.data.edges.foreach_get("vertices", e)
    return e.reshape(-1, 2).T


def taubin(P, edges, w, pairs, lam=0.5, mu=-0.53):
    """Taubin smoothing (no shrink) with per-vertex strength w over the mesh edges."""
    a, b = edges
    deg = np.maximum(np.bincount(np.r_[a, b], minlength=len(P)), 1).astype(float)[:, None]
    for k in range(2 * pairs):
        s = np.zeros_like(P)
        np.add.at(s, a, P[b])
        np.add.at(s, b, P[a])
        P = P + (lam if k % 2 == 0 else mu) * w[:, None] * (s / deg - P)
    return P


def smooth_sleeves(obj):
    """Review round 3: the drape left hairline slits and stepped band outlines on the sleeves (the per-ring pin and
    grow groups, then the hard clamp). Smooths them away (Taubin, so the sleeve keeps its size) before the seams and
    the designed folds go on; the open cuff edge and the yoke stay put."""
    P = coords(obj)
    a = sleeve_frame(P)[0]
    w = sstep(SLEEVE_X[0] - 0.01, SLEEVE_X[0] + 0.02, a) * (P[:, 2] > 1.2) * sstep(0.003, 0.008, boundary_dist(obj))
    set_coords(obj, taubin(P, edge_arrays(obj), w, SLEEVE_SMOOTH))


SLEEVE_SMOOTH = 30


def clamp_gradient(d, P, edges, slope, iters=80):
    """Lowers the steep parts of a displacement field d until no edge's rise over run exceeds slope."""
    a, b = edges
    L = np.maximum(np.linalg.norm(P[a] - P[b], axis=1), 1e-6)
    for _ in range(iters):
        g = (d[b] - d[a]) / L
        ex = np.abs(g) - slope
        m = ex > 1e-4
        if not m.any():
            break
        c = np.zeros_like(d)
        corr = 0.25 * np.sign(g[m]) * ex[m] * L[m]
        np.add.at(c, a[m], corr)
        np.add.at(c, b[m], -corr)
        d = d + c
    return d


def sleeve_folds(obj):
    """Displaces the high sleeves along their normals with soft, rounded folds (review round 3: the old ones read as
    knife cuts). Every fold has a raised-cosine cross-section, the field is gradient-clamped to FOLD_SLOPE, and it
    fades out SEAM_FADE before the armhole seam, the under-arm seam and the cuff rolls:
    - 4 diagonal compression folds fanning out from the inner elbow (front, |x| = ELBOW_X), 5-7.5 mm high;
    - 2 shallow twist folds spiralling round the forearm (2.6-3 mm);
    - 2 soft drag folds from the armpit across the front of the upper arm (2.4-3 mm);
    then the 3 broken cuff rolls (fix round 2), which are left out of the gradient clamp and the dihedral check.
    The elbow's 10 mm lift is left to shell(), which spreads its corrections smoothly. Returns the fold field."""
    P, N = coords(obj), vnormals(obj)
    a, phi, rr, under = sleeve_frame(P)
    side = np.sign(P[:, 0])
    sl = (a > SLEEVE_X[0]) & (P[:, 2] > 1.2)
    s = rr * phi  # arc length round the arm from the front line (+ toward the top)
    fade = (sstep(SLEEVE_X[0] + SEAM_FADE[0], SLEEVE_X[0] + SEAM_FADE[1], a)
            * (1 - sstep(CUFF_ROLL0 - SEAM_FADE[1], CUFF_ROLL0 - SEAM_FADE[0], a))
            * sstep(SEAM_FADE[0], SEAM_FADE[1], under) * sl)
    d = np.zeros(len(P))
    # compression folds: lines out of the inner elbow at theta (deg) from the circumference, up (+s) or down, toward
    # the shoulder (-) or the wrist (+); height mm, start and end (m along the line). The right arm's set is turned
    # and scaled a little so the arms differ.
    # the folds start 20-26 mm out from the crook: starting them at 6-12 mm made them pile up into a dark pucker
    folds = ((+1, -1, 28, 7.5, 0.020, 0.090), (+1, +1, 36, 6.0, 0.024, 0.082),
             (-1, -1, 40, 5.5, 0.022, 0.068), (-1, +1, 30, 5.0, 0.026, 0.062))
    for sgn in (1, -1):
        on = side == sgn
        for k, (ds, da, th, h, t0, t1) in enumerate(folds):
            th = math.radians(th + (4 if sgn < 0 else 0) * (-1) ** k)
            h = h * (1.0 if sgn > 0 else (0.9, 1.1, 1.05, 0.95)[k])
            ua, us = da * math.sin(th), ds * math.cos(th)
            x0 = a - ELBOW_X - (0.004 if sgn < 0 else 0.0)
            u, q = x0 * ua + s * us, -x0 * us + s * ua
            hw = h * MM * math.pi / (2 * FOLD_SLOPE)  # raised cosine: steepest flank = pi h / 2 hw
            env = sstep(t0, t0 + 0.014, u) * (1 - sstep(t1 - 0.03, t1, u)) * (1 - 0.4 * np.clip((u - t0) / (t1 - t0), 0, 1))
            d[on] += (h * MM * env * raised(q, hw))[on]
        # twist folds: helices round the forearm over |x| 0.495-0.615, about 100 deg of turn each
        for s0, turn, h in ((-0.012, 0.75, 3.0), (0.030, 0.62, 2.6)):
            v = a - 0.495
            q = (s - (s0 + sgn * 0.004) - turn * v) * math.cos(math.atan(turn))
            d[on] += (h * MM * raised(v - 0.06, 0.06) * raised(q, h * MM * math.pi / (2 * FOLD_SLOPE)))[on]
        # drag folds from the armpit across the front of the upper arm
        sd = np.clip((phi + math.pi / 2) / math.pi, 0, 1)
        for c0, h in ((0.0, 3.0), (0.03, 2.4)):
            v = (a - (0.245 + c0 + 0.11 * sd)) * 0.8
            env = np.sin(math.pi * sd) * (np.abs(phi) <= math.pi / 2) * (a < 0.40)
            d[on] += (h * MM * env * raised(v, 0.0115))[on]
    d = 8.0 * MM * np.tanh(d / (8.0 * MM)) * fade  # overlapping folds near the crook bunch up, never past 8 mm
    d = clamp_gradient(d, P, edge_arrays(obj), FOLD_SLOPE)
    folds_d = d.copy()
    cuff = SLEEVE_X[-1]
    # fix round 2: cuff bunching as 3 broken folds (not 3 identical rings): each tilted round the arm, 5-7 mm wide,
    # 3-8 mm high varying round it, fading out over part of the circumference; the left and right cuffs differ
    for c, tilt, w, amp, ph, gap in ((0.014, 0.006, 0.0030, 7.5, 0.4, 0.9), (0.033, -0.008, 0.0027, 5.5, 2.3, 1.4),
                                     (0.054, 0.005, 0.0024, 4.0, 4.1, 2.0)):
        ph_s = ph + 1.7 * (side < 0)
        centre = cuff - c + tilt * np.sin(phi + ph_s)
        h = amp * (0.62 + 0.38 * np.cos(2 * phi + ph_s)) * np.clip(1.6 * np.cos(phi - ph_s - gap) + 0.9, 0, 1)
        d += MM * h * np.exp(-((a - centre) / w) ** 2) * (a < cuff - 0.003) * sl
    set_coords(obj, P + N * d[:, None])
    return folds_d


def sleeve_dihedral(obj):
    """Largest angle (deg) between the normals of adjacent faces on the high sleeves outside the cuff rolls: |x| from
    12 mm past the armhole seam to CUFF_ROLL0, more than 8 mm from the under-arm seam's groove. Returns (max, p99,
    where, edges counted, edges over 40 deg)."""
    me = obj.data
    P = coords(obj)
    a, phi, rr, under = sleeve_frame(P)
    vin = (a > SLEEVE_X[0] + 0.012) & (a < CUFF_ROLL0) & (under > 0.008) & (P[:, 2] > 1.2)
    lt = np.empty(len(me.polygons), np.int64)
    me.polygons.foreach_get("loop_total", lt)
    le = np.empty(len(me.loops), np.int64)
    me.loops.foreach_get("edge_index", le)
    lp = np.repeat(np.arange(len(me.polygons)), lt)
    fn = np.empty(len(me.polygons) * 3)
    me.polygons.foreach_get("normal", fn)
    fn = fn.reshape(-1, 3)
    ev = edge_arrays(obj).T
    lps = lp[np.argsort(le, kind="stable")]
    cnt = np.bincount(le, minlength=len(me.edges))
    start = np.r_[0, np.cumsum(cnt)[:-1]]
    two = np.where((cnt == 2) & vin[ev[:, 0]] & vin[ev[:, 1]])[0]
    ang = np.degrees(np.arccos(np.clip((fn[lps[start[two]]] * fn[lps[start[two] + 1]]).sum(1), -1, 1)))
    i = int(np.argmax(ang))
    return float(ang[i]), float(np.percentile(ang, 99)), P[ev[two[i]]].mean(0), len(two), int((ang > 40).sum())


def dih(stage, obj):
    r = sleeve_dihedral(obj)
    print(f"CLOTH sleeve dihedral after {stage}: max {r[0]:.1f} deg at {where(r[2])}, p99 {r[1]:.1f}, {r[4]} of {r[3]} edges > 40")


def build_kinu_high():
    low = LOW["kinu"]
    Pl = coords(low)
    cats = kinu_cats()
    drop = sorted(set(KINFO["lips"]) | {p.index for p in low.data.polygons if max(p.vertices) >= NK})
    sim = copy_object(low, "cloth_kinu_high", drop)
    c = low_category(low, coords(sim), cats)
    pin = np.select([c <= 1, c == 2, c == KS - 1, c >= KS], [1.0, 0.5, 0.4, 1.0], 0.0)
    grow = np.where((c >= 2) & (c <= KS - 1), 0.6 + 0.4 * c / KS, 0.0)
    set_group(sim, "pin", pin)
    set_group(sim, "grow", grow)
    apply_mod(sim, "SUBSURF", levels=2, render_levels=2)
    pre = coords(sim)
    if not NOSIM:
        SIM_T["kinu"] = drape(sim, body, 40, grow=0.10)
    post = coords(sim)
    hc = low_category(low, post, cats)
    set_coords(sim, post)
    dih("drape", sim)
    clamp_high(sim, GAP_MIN + 0.9 * MM, kinu_limits(post, hc) - 0.6 * MM)
    dih("clamp", sim)
    post = coords(sim)
    # the low follows the drape on the sleeves, then is settled into the contract again
    sl = (cats >= 2) & (cats <= KS)
    Pn = Pl.copy()
    Pn[sl] = follow(Pl[sl], pre, post, 0.016)
    Pb = Pn[:NK]
    Fb = [list(p.vertices) for p in low.data.polygons if max(p.vertices) < NK]
    lip_faces = {i for i, p in enumerate([p for p in low.data.polygons if max(p.vertices) < NK]) if p.index in KINFO["lips"]}
    POKES["kinu after drape"] = settle(Pb, Fb, SKIN, kinu_limits(Pb, cats[:NK]) - 0.3 * MM, lip_faces, (1.13, 1.52))
    POKES["kinu sag after drape"] = lift_faces(Pb, Fb, SKIN, skip=lip_faces)
    Pn[:NK] = Pb
    sl_all = (cats >= 1) & (cats <= KS)
    push_out(Pn, SKIN, np.where(sl_all, elbow_lo(Pn, -1.0) + 0.5 * MM, -1.0), keys="A")  # the low: no elbow pinch
    set_coords(low, Pn)
    for v in sim.vertex_groups[:]:
        sim.vertex_groups.remove(v)
    apply_mod(sim, "SUBSURF", levels=1, render_levels=1)
    dih("subsurf", sim)
    smooth_sleeves(sim)
    dih("smooth", sim)
    detail(sim, kinu_seams(Pn))
    dih("seams", sim)
    sleeve_folds(sim)
    dih("folds", sim)
    shell(sim, 1.0 * MM, lambda P: kinu_limits(P, low_category(low, P, cats)),
          lambda P: np.where(np.abs(P[:, 0]) > 0.215, elbow_lo(P, GAP_MIN), GAP_MIN), dbg=True)
    dih("shell", sim)
    collar = copy_object(low, "collar_tmp", [p.index for p in low.data.polygons if max(p.vertices) < NK])
    apply_mod(collar, "SUBSURF", levels=2, render_levels=2)
    Pc = coords(collar)
    push_out(Pc, SKIN, np.full(len(Pc), GAP_MIN + 0.15 * MM))
    pull_in(Pc, SKIN, np.where(Pc[:, 2] < 1.38, UNDER_CUIRASS_MAX - 0.15 * MM, np.inf))
    set_coords(collar, Pc)
    obj = join("cloth_kinu_high", [sim, collar])
    return finish(obj, "cloth", "cloth", "skin", "high")


def hakama_seams(P):
    m, rings = HINFO["mesh"], HINFO["rings"]
    R = len(H_TOP)
    paths = [[P[m.idx[("h", r, k)]] for r in range(R)] for k in (0, H_N // 2)]  # centre front and back
    for side, k in (("L", H_N // 4), ("R", 3 * H_N // 4)):  # outer side seams, then down the leg
        top = [P[m.idx[("h", r, k)]] for r in range(R)]
        leg = [max((P[m.idx[q]] for q in ring), key=lambda p: abs(p[0])) for ring in rings[side][1:-1]]
        inner = [min((P[m.idx[q]] for q in ring), key=lambda p: abs(p[0])) for ring in rings[side][1:-1]]
        paths += [top + leg, inner]
    return paths


def hakama_lo(P):
    """Lower limit of the hakama high: 7 mm round the hem below the tie zone (z < 0.437), over the leg wraps' top
    (6 mm + relief); 3 mm elsewhere (the tie zone has no wraps under it: their top ring is z 0.435)."""
    return np.where(P[:, 2] < TIE_ZONE[0], HEM_LO, GAP_MIN)


HEM_LO = 7.0 * MM


GATHERS, GATHER_H = 15, 4.0 * MM  # vertical gathers round each billow, crest to mean


def hakama_gathers(obj, Pl):
    """Review round 3: the billow is gathered into the knee tie, not a smooth balloon. Displaces the high along its
    normals by GATHERS rounded vertical gathers round each leg (a cosine round the leg, so every crest and valley is
    round), strongest over z 0.47-0.53 and fading out by z 0.61 above and into the tie below (z 0.449), with a slow
    twist, uneven crests, and none on the inner side where the legs meet. Leg centres come from the low's rings."""
    m, rings = HINFO["mesh"], HINFO["rings"]
    P, N = coords(obj), vnormals(obj)
    d = np.zeros(len(P))
    z = P[:, 2]
    env = sstep(0.449, 0.466, z) * (1 - sstep(0.53, 0.61, z))
    for side, sx in (("L", 1), ("R", -1)):
        cs = np.array([Pl[[m.idx[k] for k in ring]].mean(0) for ring in rings[side][1:-1]])[::-1]  # rising z
        sel = (P[:, 0] * sx > 0) & (env > 0)
        cx, cy = np.interp(z[sel], cs[:, 2], cs[:, 0]), np.interp(z[sel], cs[:, 2], cs[:, 1])
        dx, dy = P[sel, 0] - cx, P[sel, 1] - cy
        th = np.arctan2(dy, dx * sx)  # 0 at the outer side, the same way round on both legs
        outer = dx * sx / np.maximum(np.hypot(dx, dy), 1e-9)
        twist = 0.35 * np.sin((z[sel] - 0.45) / 0.16 * math.pi) + (0.9 if side == "R" else 0.0)
        wave = np.cos(GATHERS * th + twist) * (0.75 + 0.25 * np.cos(3 * th + 1.3 + twist))
        d[sel] = GATHER_H * env[sel] * wave * sstep(-0.85, -0.45, outer)
    set_coords(obj, P + N * d[:, None])


def build_hakama_high():
    low = LOW["hakama"]
    Pl = coords(low)
    sim = copy_object(low, "cloth_hakama_high", sorted(HINFO["lips"]))
    P = coords(sim)
    z = P[:, 2]
    crotch = (np.abs(P[:, 0]) < 0.05) & (z > 0.46) & (z < 0.86)  # between the thighs: no room to fold, keep the fit
    tie = (z >= 0.437) & (z <= 0.452)
    pin = np.clip((z - 0.80) / 0.08, 0, 1) + tie + crotch + 0.5 * ((z > 0.452) & (z < 0.47))  # hold the overhang up
    grow = np.where(z < 0.80, np.clip((0.80 - z) / 0.08, 0, 1), 0.0) * (1 - tie) * ~crotch
    set_group(sim, "pin", pin)
    set_group(sim, "grow", grow)
    apply_mod(sim, "SUBSURF", levels=2, render_levels=2)
    pre = coords(sim)
    if not NOSIM:
        SIM_T["hakama"] = drape(sim, body, 45, grow=0.14, mass=0.25, bend=0.6)
    post = coords(sim)
    side = np.sign(pre[:, 0])
    m = pre[:, 2] < H_SPLIT - 0.005
    post[m, 0] = side[m] * np.maximum(side[m] * post[m, 0], H_LEGX - 1 * MM)
    set_coords(sim, post)
    clamp_high(sim, lambda Q: hakama_lo(Q) + 0.9 * MM, hakama_limits(post) - 0.6 * MM)
    post = coords(sim)
    mv = (Pl[:, 2] < 0.86) & (Pl[:, 2] > 0.46)  # review round 3: the overhang and the tie keep their designed rings
    Pn = Pl.copy()
    Pn[mv] = follow(Pl[mv], pre, post, 0.02)
    POKES["hakama after drape"] = settle(Pn, [list(p.vertices) for p in low.data.polygons], SKIN,
                                         hakama_limits(Pn) - 0.5 * MM, HINFO["lips"], (0.40, 1.10), after=legs_apart)
    set_coords(low, Pn)
    for v in sim.vertex_groups[:]:
        sim.vertex_groups.remove(v)
    apply_mod(sim, "SUBSURF", levels=1, render_levels=1)
    detail(sim, hakama_seams(Pn))
    hakama_gathers(sim, Pn)
    shell(sim, 1.2 * MM, hakama_limits, hakama_lo)
    return finish(sim, "cloth", "cloth", "skin", "high")


WRAP_TILT, WRAP_BAND = math.radians(12.5), (0.045, 0.067)  # fix round 2 (was a 4 cm pitch, 6-8 deg)


WRAP_STATS = []


def build_wraps_high():
    low = LOW["wraps"]
    P = coords(low)
    parts = []
    nr = len(W_Z)
    for s in range(2):
        rings = [P[(s * nr + r) * W_N:(s * nr + r + 1) * W_N] for r in range(nr)]
        n_al = int((W_Z[0] - W_Z[-1]) / 0.0018)
        T = tube_points(rings, 128, n_al)
        c = T.mean(axis=1, keepdims=True)
        # band (= rise per turn) follows the girth so the tilt stays near WRAP_TILT: phase(z) = integral dz / band(z)
        girth = np.linalg.norm(np.roll(T, -1, axis=1) - T, axis=2).sum(1)
        band_w = np.clip(girth * math.tan(WRAP_TILT), *WRAP_BAND)
        zc = T[:, :, 2].mean(1)
        phase = np.r_[0, np.cumsum(np.diff(zc) / (0.5 * (band_w[1:] + band_w[:-1])))]
        tilt = np.degrees(np.arctan(band_w / girth))
        WRAP_STATS.append((round(band_w.min(), 4), round(band_w.max(), 4), round(tilt.min(), 1), round(tilt.max(), 1)))
        for a in range(n_al):
            for j in range(128):
                theta = j / 128 * (1 if s == 0 else -1)
                v = (phase[a] + (T[a, j, 2] - zc[a]) / band_w[a] - theta) % 1.0  # 0 at a band's lower (visible) edge
                d = 0.9 * MM * (1 - 2 * v) - 0.8 * MM * max(0.0, 1 - v * band_w[a] / (1.6 * MM)) ** 2
                out = T[a, j] - c[a, 0]
                out[2] = 0
                T[a, j] += out / np.linalg.norm(out) * d
        V = T.reshape(-1, 3)
        F = grid_faces(n_al, 128)
        o = to_object(f"wrap{s}", V, F, mats=("cloth2",))
        orient(o, SKIN)
        shell(o, 0.6 * MM, lambda P: np.full(len(P), WRAP_MAX))
        parts.append(o)
    return finish(join("cloth_legwraps_high", parts), "cloth2", "cloth", "skin", "high")


def build_shoes_high():
    low = LOW["shoes"]
    o = copy_object(low, "cloth_shoes_high")
    apply_mod(o, "SUBSURF", levels=2, render_levels=2)
    P, N = coords(o), vnormals(o)
    # fix round 2: a 9 mm sole (z -0.003..0.006) whose edge stands 2.5 mm proud (the low carries it), a stitched welt
    # groove on top of it, and a turned top hem: a 1.2 mm roll over the last 7 mm of the collar
    d = -0.6 * MM * np.exp(-((P[:, 2] - 0.0072) / (0.7 * MM)) ** 2)
    d += 1.2 * MM * np.clip((P[:, 2] - 0.104) / 0.003, 0, 1) * (P[:, 2] <= 0.1125) * (N[:, 2] > -0.5)
    top = (P[:, 2] > 0.02) & (N[:, 2] > 0.25)
    for sx in (1, -1):  # puckered vamp seam round the toes
        cx = sx * 0.112
        t = np.linspace(-0.2, math.pi + 0.2, 40)
        vamp = np.array([[cx + 0.034 * math.cos(a) * sx, -0.09 - 0.032 * math.sin(a), 0] for a in t])
        s = seg_dist(np.c_[P[:, :2], np.zeros(len(P))], vamp)
        toe = np.array([[cx, -0.122, 0], [cx + 0.002 * sx, -0.20, 0]])  # centre toe seam, vamp to the toe tip
        s = np.minimum(s, seg_dist(np.c_[P[:, :2], np.zeros(len(P))], toe))
        d += np.where(top & (np.sign(P[:, 0]) == sx), -0.6 * MM * np.exp(-(s / (1.2 * MM)) ** 2)
                      + 0.4 * MM * np.exp(-((s - 3.0 * MM) / (1.4 * MM)) ** 2), 0.0)
    P = P + N * d[:, None]
    up = P[:, 2] > 0.0065  # the uppers; the sole is under the foot
    push_out(P, SKIN, np.where(up, GAP_MIN + 0.15 * MM, -1.0))
    set_coords(o, P)
    parts = [o]
    lowP = coords(low)
    for sd in range(2):  # an ankle thong over each shoe's collar
        base = sd * ((len(S_Z) + 1) * S_N + S_N // 2 - 1)  # per shoe: rings, lip, sole midline
        ring = lowP[base + (len(S_Z) - 2) * S_N: base + (len(S_Z) - 1) * S_N]
        cc = ring.mean(0)
        path = [Vector(p + np.r_[(p - cc)[:2] / np.linalg.norm((p - cc)[:2]) * 0.0016, 0.004]) for p in ring]
        v, f, _ = sweep(catmull(path, 0.004, closed=True), circle(0.0016, 8), "leather", closed=True)
        parts.append(part_obj("thong", v, f, "leather"))
    return finish(join("cloth_shoes_high", parts), "leather", "cloth", "skin", "high")


def part_obj(name, v, f, tag):
    return to_object(name, [tuple(p) for p in v], [list(x) for x in f], mats=(tag,))


def rope_end(ctrl, r=0.0034):
    """A hanging cord end: twisted rope with a whipped, frayed tip."""
    pts = catmull([Vector(p) for p in ctrl], 0.0025)
    lay = 3.2 * 2 * r
    v, f, _ = sweep(pts, lambda i, s: rope_profile(r, 12, TAU * s / lay), "rope")
    tip, d = Vector(pts[-1]), (Vector(pts[-1]) - Vector(pts[-4])).normalized()
    wv, wf = lathe_axis([(0, -0.006), (r * 1.15, -0.006), (r * 1.2, 0.0), (r * 1.15, 0.004), (r * 0.6, 0.010),
                         (0, 0.012)], 12, np.array(tip - d * 0.004), d)
    return join_arrays([(np.array([tuple(p) for p in v]), [list(x) for x in f]), (wv, wf)])


def build_ties_high():
    from gkit.shapes import rope_loop, rope_wrap
    parts = []
    for side in "LR":
        path, knot, tangent, out = tie_frame(SKIN, side)
        v, f, _ = rope_loop([Vector(p) for p in path], TIE_D, 14)
        parts.append(part_obj("ring", v, f, "rope"))
        M = Matrix.Translation(Vector(knot + out * 0.0005)) @ \
            Vector((0, 0, 1)).rotation_difference(Vector(tangent)).to_matrix().to_4x4()
        v, f, _ = rope_wrap(-0.012, 0.012, TIE_D / 2 + 0.0005, 0.0048, M, 10)
        parts.append(part_obj("knot", v, f, "rope"))
    obj = finish(join("cloth_kneeties_high", parts), "rope", "cloth", "skin", "high")
    out_objs = {"kneeties": obj}
    for side, k, _, _, ctrl in TIE_ENDS:
        name = f"tieend{side}{k + 1}"
        V, F = rope_end(ctrl)
        o = finish(part_obj(f"cloth_{name}_high", V, F, "rope"), "rope", "cloth", f"cord_knee_{side.lower()}_{k + 1}",
                   "high")
        out_objs[name] = o
    return out_objs


HIGH["kinu"] = build_kinu_high()
print("CLOTH kinu high", round(time.time() - t0, 1), "s")
HIGH["hakama"] = build_hakama_high()
print("CLOTH hakama high", round(time.time() - t0, 1), "s")
HIGH["wraps"] = build_wraps_high()
HIGH["shoes"] = build_shoes_high()
HIGH.update(build_ties_high())
for o in HIGH.values():
    o.data.shade_smooth()
print("CLOTH highs built", round(time.time() - t0, 1), "s; sims", {k: round(v, 1) for k, v in SIM_T.items()}, POKES)


# ---------------------------------------------------------------- checks: lows, then highs
# Pose margins on the lows: where skinning squeezes the skin toward the cloth (the armpit as the arm comes down, the
# back of the crotch in a stride) the low stands a little farther off, still inside the contract.
Pk, kc = coords(LOW["kinu"]), kinu_cats()
m = np.where((kc >= 0) & (kc <= 1) & (np.abs(Pk[:, 0]) > 0.15) & (Pk[:, 2] < 1.37))[0]
lo_k = np.where(np.isin(np.arange(len(Pk)), m), 7.6 * MM, -1.0)
lo_k[(kc >= 1) & (kc <= 3) & (Pk[:, 2] < 1.335)] = 11.0 * MM  # the sleeve's underside where it leaves the armpit
push_out(Pk, SKIN, lo_k)
set_coords(LOW["kinu"], Pk)
Ph = coords(LOW["hakama"])
m = (np.abs(Ph[:, 0]) < 0.045) & (Ph[:, 2] > 0.60) & (Ph[:, 2] < 0.74)
lo_h = np.where(m, 14.0 * MM, -1.0)
lo_h[(np.abs(Ph[:, 0]) < 0.03) & (Ph[:, 1] > 0.03) & (Ph[:, 2] > 0.62) & (Ph[:, 2] < 0.74)] = 30 * MM  # back gusset
push_out(Ph, SKIN, lo_h)
legs_apart(Ph)
set_coords(LOW["hakama"], Ph)
LOW_TRIS = low_checks()


def high_checks():
    k = HIGH["kinu"]
    Pk = coords(k)
    cats = low_category(LOW["kinu"], Pk, kinu_cats())
    collar = cats < 0
    lim = kinu_limits(Pk, cats)
    for name, msk, hi in (("band and yoke", (cats <= 0) & ~collar, UNDER_CUIRASS_MAX),
                          ("sleeves", (cats > 0) & (np.abs(Pk[:, 0]) <= 0.60), SLEEVE_MAX),
                          ("cuffs", (cats > 0) & (np.abs(Pk[:, 0]) > 0.60), CUFF_MAX),
                          ("collar", collar & (Pk[:, 2] < 1.38), UNDER_CUIRASS_MAX)):
        band(f"kinu high {name} 3 mm .. {hi * 1000:.0f} mm", Pk[msk][::2], GAP_MIN, hi)
    del lim
    Ph = coords(HIGH["hakama"])
    z = Ph[:, 2]
    band("hakama high >= 3 mm", Ph[::2], GAP_MIN)
    band("hakama high waist z 0.95-1.05 <= 10 mm", Ph[(z >= 0.95) & (z <= 1.05)], GAP_MIN, HAK_WAIST_MAX)
    band("hakama high hips z 0.80-0.95 <= 30 mm", Ph[(z >= 0.80) & (z < 0.95)][::2], GAP_MIN, HAK_HIP_MAX)
    billow_checks("high", Ph, np.ones(len(Ph), bool))
    band("leg wraps high 3-8 mm", coords(HIGH["wraps"])[::3], GAP_MIN, WRAP_MAX)
    Ps = coords(HIGH["shoes"])
    band("shoes high uppers >= 3 mm", Ps[Ps[:, 2] > 0.0065][::2], GAP_MIN)
    Pt = np.vstack([coords(HIGH[n]) for n in HIGH if n.startswith("tie")] + [coords(HIGH["kneeties"])])
    band("knee ties high >= 3 mm", Pt[::2], GAP_MIN)
    allp = np.vstack([coords(o) for o in HIGH.values()])
    arm = (np.abs(allp[:, 0]) > KX_R + 0.03) & (allp[:, 2] > 1.25)
    r = np.hypot(allp[~arm, 0], allp[~arm, 1])
    check("highs within 0.32 m of the vertical axis (arms excluded)", r.max() <= AXIS_MAX, f"max {r.max():.4f} m")
    tris = {}
    for n in HIGH:
        lo, hi = LOW[n], HIGH[n]
        tris[n] = geo.triangles(hi)
        bvh = BVHTree.FromPolygons(coords(lo).tolist(), [list(p.vertices) for p in lo.data.polygons])
        P = coords(hi)[::3]
        d = np.array([bvh.find_nearest(Vector(p))[3] for p in P])
        Pl = coords(lo)
        el, eh = Pl.min(0), Pl.max(0)
        bh = np.abs(np.r_[P.min(0) - el, P.max(0) - eh]).max()
        p95, dmax = np.percentile(d, 95), d.max()
        limit = 6 * MM if n in ("kinu", "hakama") else 4 * MM
        check(f"{n} high vs low silhouette", p95 <= limit and bh <= 0.012,
              f"high-to-low distance p95 {mm(p95)} (<= {mm(limit)}), max {mm(dmax)}, bounds differ {mm(bh)}")
        st = stats(hi)
        check(f"{n} high has no loose geometry", st["loose"] == 0, f"{tris[n]} tris, islands {st['islands']}")
    print("CLOTH high tris", tris, "total", sum(tris.values()))
    return tris


HIGH_TRIS = high_checks()
DIH = sleeve_dihedral(HIGH["kinu"])
check("kinu high sleeve folds: adjacent faces < 40 deg apart (outside the cuff rolls)", DIH[0] < 40,
      f"max {DIH[0]:.1f} deg at {where(DIH[2])}, p99 {DIH[1]:.1f} deg, {DIH[4]} of {DIH[3]} edges over 40 deg")
for lv, ob in (("high", HIGH["kinu"]), ("low", LOW["kinu"])):
    Pe = coords(ob)
    me_ = (np.abs(Pe[:, 0]) > ELBOW_X - 0.035) & (np.abs(Pe[:, 0]) < ELBOW_X + 0.035)
    de = SKIN.signed(Pe[me_], "A")[0]
    check(f"kinu {lv} sleeve >= {ELBOW_LO / MM - 0.5:.1f} mm off the skin round the elbow (|x| 0.41-0.48, no pinch)",
          de.min() >= ELBOW_LO - 0.5 * MM, f"min {mm(de.min())} over {me_.sum()} vertices")

# fix round 2: the leg wraps tuck inside the shoe collars without touching them
def wrap_shoe_clear(lv):
    W_, S_ = (LOW if lv == "low" else HIGH)["wraps"], (LOW if lv == "low" else HIGH)["shoes"]
    Pw_, Ps_ = coords(W_), coords(S_)
    bw = BVHTree.FromPolygons(Pw_.tolist(), [list(q.vertices) for q in W_.data.polygons])
    bs = BVHTree.FromPolygons(Ps_.tolist(), [list(q.vertices) for q in S_.data.polygons])
    pairs = len(bw.overlap(bs))
    near = Pw_[Pw_[:, 2] < 0.125]
    gaps = [bs.find_nearest(Vector(q))[3] for q in near]
    gap = min(gaps)
    print(f"CLOTH wraps vs shoes {lv}: closest at {where(near[int(np.argmin(gaps))])}")
    lim = 3 * MM if lv == "low" else 1.5 * MM  # the high carries the 1.8 mm band steps and 0.6-1 mm cloth shells
    check(f"leg wraps vs shoes ({lv}): no intersection, >= {mm(lim)} apart", pairs == 0 and gap >= lim,
          f"{pairs} intersecting face pairs, closest wrap vertex {mm(gap)} from the shoe")


for lv in ("low", "high"):
    wrap_shoe_clear(lv)
print("CLOTH wraps helix (band m min, max, tilt deg min, max) per leg", WRAP_STATS)
check("leg wraps helix: bands 4.5-6.7 cm, tilt 9-15 deg", all(0.045 - 1e-6 <= a and b <= 0.067 + 1e-6 and c >= 9 and d <= 15
                                                          for a, b, c, d in WRAP_STATS), str(WRAP_STATS))

# ---------------------------------------------------------------- weights (lows that deform)
kc = kinu_cats()
Pk = coords(LOW["kinu"])
Ph = coords(LOW["hakama"])
crotch = np.where((np.abs(Ph[:, 0]) < 0.03) & (Ph[:, 2] > 0.58) & (Ph[:, 2] < 0.90))[0]


def crotch_fix(co, W):
    """The crotch gusset (fix round 2; one tube round both thighs above the split): within 5 cm of the centre seam,
    z 0.65-0.92 (above the leg split), the cloth is blended toward 40 % pelvis + 60 % thighs (each side its own
    thigh, blended over 10 cm) so in a stride it spans between the legs instead of folding over onto itself or into the inner thigh. Back panel
    only (y > -0.04, full from y 0.01): in front each half follows its own thigh, blended over 3 cm (round 1)."""
    bl, br, bp = SKIN.bones.index("thigh_l"), SKIN.bones.index("thigh_r"), SKIN.bones.index("pelvis")
    for i in np.where((np.abs(co[:, 0]) < 0.04) & (co[:, 2] > 0.60) & (co[:, 2] < 0.80))[0]:
        thighs = W[i, bl] + W[i, br]  # each half follows its own thigh (round 1), front and back
        wl = smoothstep(-0.015, 0.015, co[i, 0])
        W[i, bl], W[i, br] = thighs * wl, thighs * (1 - wl)
    for i in np.where((np.abs(co[:, 0]) < 0.05) & (co[:, 2] > 0.65) & (co[:, 2] < 0.92))[0]:
        x, y, z = co[i]  # the gusset is the back panel only: the front stays on the thighs
        f = (1 - smoothstep(0.0, 0.05, abs(x))) * smoothstep(0.65, 0.72, z) * (1 - smoothstep(0.84, 0.92, z))
        f *= smoothstep(-0.04, 0.01, y)
        if f <= 0 or W[i, bl] + W[i, br] <= 0:
            continue
        wl = smoothstep(-0.05, 0.05, x)
        tgt = np.zeros(W.shape[1], W.dtype)
        tgt[bp], tgt[bl], tgt[br] = 0.4, 0.6 * wl, 0.6 * (1 - wl)
        W[i] = (1 - f) * W[i] + f * tgt * W[i].sum()


def armpit_fix(co, W):
    """The armpit crease under the arm (band and the sleeve's first ring, below the arm): it follows the ribcage,
    not the arm, so when the arm comes down the cloth there isn't folded into the torso along with the skin."""
    cat = kinu_cats()
    for side in ("l", "r"):
        arm = [SKIN.bones.index(f"upperarm_{side}"), SKIN.bones.index(f"clavicle_{side}")]
        sx = 1 if side == "l" else -1
        m = (cat >= 0) & (cat <= 1) & (co[:, 0] * sx > 0.17) & (co[:, 0] * sx < 0.24) & (co[:, 2] < 1.33)
        W[np.ix_(m, arm)] *= 0.25

# review round 3: the armpit rings of the sleeve (|x| 0.19-0.31, below the arm axis) get their weights smoothed
# over the sleeve's own edges, so with the arm down the coarse quads there bend smoothly over the crease
ARMPIT_SMOOTH = int(next((a[11:] for a in ARGS if a.startswith("--apsmooth=")), 4))
ARMPIT_IDS = np.where((kc >= 1) & (np.abs(Pk[:, 0]) > 0.19) & (np.abs(Pk[:, 0]) < 0.31) & (Pk[:, 2] < 1.40))[0]
WEIGHTS = {"kinu": transfer_weights(LOW["kinu"], SKIN, ARMPIT_IDS, ARMPIT_SMOOTH, fix=armpit_fix),
           "hakama": transfer_weights(LOW["hakama"], SKIN, crotch, 4, crotch_fix),
           "wraps": transfer_weights(LOW["wraps"], SKIN),
           "shoes": transfer_weights(LOW["shoes"], SKIN),
           "kneeties": transfer_weights(LOW["kneeties"], SKIN)}
for n, W in WEIGHTS.items():
    infl = (W > 1e-4).sum(1)
    sums = W.sum(1)
    names = {g.name for g in LOW[n].vertex_groups}
    ok = infl.max() <= 4 and infl.min() >= 1 and np.abs(sums - 1).max() < 1e-3 and names <= set(LM["bones"])
    check(f"{n} low weights from the body (<= 4 influences, normalised)", ok,
          f"influences {infl.min()}..{infl.max()}, sums {sums.min():.4f}..{sums.max():.4f}, groups {sorted(names)}")
for n, o in LOW.items():
    if not n.startswith("tieend"):
        o["weights"] = "transferred from guardian_body (nearest face, interpolated), max 4, normalised"

# ---------------------------------------------------------------- save (without the body)
SKIN_CO = SKIN.co
bme = body.data
bpy.data.objects.remove(body, do_unlink=True)
bpy.data.meshes.remove(bme)
for o in list(bpy.data.objects):
    if o.type == "ARMATURE":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.data.orphans_purge(do_recursive=True)
path = geo.save_piece("cloth")
print("CLOTH saved", path)

# ---------------------------------------------------------------- pose test (not saved): arms 80 deg down, thighs +-30
body, rig = load_body(rig=True)
for mod in body.modifiers:
    if mod.type == "ARMATURE":
        mod.object = rig
bpy.context.view_layer.update()
POSE = (("upperarm_l", "Y", 80), ("upperarm_r", "Y", -80), ("thigh_l", "X", -30), ("thigh_r", "X", 30))
for name, axis, ang in POSE:  # a rotation about the bone's head in armature space (the parents stay at rest)
    b = rig.data.bones[name]
    R = Matrix.Translation(b.head_local) @ Matrix.Rotation(math.radians(ang), 4, axis) @ Matrix.Translation(-b.head_local)
    rig.pose.bones[name].matrix_basis = b.matrix_local.inverted() @ R @ b.matrix_local
bpy.context.view_layer.update()
posed = {}
for n in ("kinu", "hakama", "wraps", "shoes", "kneeties"):
    o = copy_object(LOW[n], f"posed_{n}")
    for g in LOW[n].vertex_groups:
        o.vertex_groups.new(name=g.name)
    for v in LOW[n].data.vertices:
        for g in v.groups:
            o.vertex_groups[LOW[n].vertex_groups[g.group].name].add([v.index], g.weight, "REPLACE")
    mod = o.modifiers.new("arm", "ARMATURE")
    mod.object = rig
    posed[n] = o
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()


def evaluated(o):
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    P = np.array([tuple(v.co) for v in me.vertices])
    F = [list(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    return P, F


Pb, _ = evaluated(body)
rest = SKIN_CO["A"]
regions = {"sleeves": (np.abs(rest[:, 0]) >= 0.19) & (np.abs(rest[:, 0]) < 0.70) & (rest[:, 2] > 1.20),
           "kinu band/yoke": (np.abs(rest[:, 0]) < 0.19) & (rest[:, 2] > K_HEM) & (rest[:, 2] < 1.52),
           "hakama": (rest[:, 2] > 0.43) & (rest[:, 2] < 1.10),
           "wraps": (rest[:, 2] > 0.08) & (rest[:, 2] < 0.46)}  # the covered-at-rest test below trims each
src = {"sleeves": "kinu", "kinu band/yoke": "kinu", "hakama": "hakama", "wraps": "wraps"}
POSE_RESULT = {}

def occluder(skin_co, garments):
    """One BVH of everything that can hide skin from a camera: the body and the garments (all faces)."""
    V, F = [skin_co], [list(q) for q in SKIN.polys]
    for G, GF in garments:
        F += [[i + sum(len(v) for v in V) for i in f] for f in GF]
        V.append(G)
    return BVHTree.FromPolygons(np.vstack(V).tolist(), F)


OCCLUDE = {"posed": occluder(Pb, [evaluated(o) for o in posed.values()]),
           "rest": occluder(rest, [(coords(LOW[n]), [list(q.vertices) for q in LOW[n].data.polygons]) for n in posed])}
VIEWS = [Vector(d).normalized() for d in  # 24 directions: level and 35 deg up or down (no camera looks straight
         ((x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1)) if d[0] or d[1]]  # up a cuff)


def seen(vi, state):
    """The camera directions (of 24) that see skin vertex vi, posed or at rest: a ray out of it meets nothing."""
    co, n = (Pb[vi], VN_POSED[vi]) if state == "posed" else (rest[vi], SKIN.vn[vi])
    n = Vector(n)
    p = Vector(co) + n * 1e-3
    return {k for k, d in enumerate(VIEWS) if d.dot(n) > 0.3 and OCCLUDE[state].ray_cast(p, d, 1.5)[0] is None}


VN_POSED = np.zeros_like(Pb)  # area-weighted vertex normals of the posed skin
for poly in SKIN.polys:
    c = Pb[list(poly)]
    VN_POSED[list(poly)] += np.cross(c[2] - c[0], c[3] - c[1]) if len(poly) == 4 else np.cross(c[1] - c[0], c[2] - c[0])
VN_POSED /= np.maximum(np.linalg.norm(VN_POSED, axis=1), 1e-12)[:, None]
side_of = np.zeros(len(rest), int)  # +1 / -1: skin led by the left / right thigh or calf, 0 otherwise
lead = np.argmax(SKIN.W, axis=1)
for b, nm in enumerate(SKIN.bones):
    if nm in ("thigh_l", "calf_l", "thigh_r", "calf_r"):
        side_of[lead == b] = 1 if nm.endswith("_l") else -1


def outer_faces(lo_):
    """Faces of a low that face away from the skin at rest, hem lips left out (so the collar's inner face, which
    looks at the neck, isn't taken for the surface that covers it)."""
    lips = set(lo_["lips"])
    return [p.index for p in lo_.data.polygons if p.index not in lips and
            p.normal.dot(p.center - SKIN.bvh["A"].find_nearest(p.center)[0]) > 0]


for reg, msk in regions.items():
    lo_ = LOW[src[reg]]
    P, F = evaluated(posed[src[reg]])
    keep = outer_faces(lo_)
    if src[reg] == "kinu":  # arm skin is covered by the sleeve, torso skin by the band, yoke and collar
        kc_ = kinu_cats()
        keep = [i for i in keep if (max(kc_[F[i]]) >= 1) == (reg == "sleeves")]
    Pr = coords(lo_)
    rest_bvh = BVHTree.FromPolygons(Pr.tolist(), [F[i] for i in keep])
    # only skin the garment covers at rest counts (not the open V of the neckline or skin beyond a hem)
    # and at least 6 mm in from a hem: past the hem the skin simply carries on, it isn't poking through anything
    hem = boundary_dist(lo_)
    kd_hem = KDTree(len(Pr))
    for i, q in enumerate(Pr):
        kd_hem.insert(Vector(q), i)
    kd_hem.balance()
    covered, deep_in = [], {}
    for vi in np.where(msk)[0]:
        hit = rest_bvh.ray_cast(Vector(rest[vi] + SKIN.vn[vi] * 3e-4), Vector(SKIN.vn[vi]), 0.05)
        if hit[0] is None:
            continue
        to_hem = min(hem[j] + dd for _, j, dd in kd_hem.find_n(hit[0], 4))
        if to_hem >= 0.006:
            covered.append(vi)
            deep_in[vi] = to_hem >= 0.025  # 25 mm in from a hem: a camera can't look in under the edge there
    covered = np.array(covered, int)
    note, squeezed_set = "", set()
    if reg == "sleeves":  # the body's own armpit closes at 80 deg: arm skin posed inside or within 10 mm of the torso
        # skin has no room for the band and the sleeve between them, whatever the cloth does
        tm = (np.abs(rest[:, 0]) < 0.19) & (rest[:, 2] > 1.0) & (rest[:, 2] < 1.45)
        tb = BVHTree.FromPolygons(Pb.tolist(), [q for q in SKIN.polys if tm[list(q)].all()])
        squeezed = []
        for vi in covered:
            loc, fn, fi, d = tb.find_nearest(Vector(Pb[vi]))
            squeezed.append(loc is not None and (Vector(Pb[vi]) - loc).dot(fn) < 0.010)
        squeezed = np.array(squeezed, bool)
        note = (f"; {squeezed.sum()} armpit skin vertices are posed inside or within 10 mm of the torso skin: for "
                f"them only the visibility test counts")
        squeezed_set = set(covered[squeezed].tolist())
    cen = {i: Pr[F[i]].mean(0) for i in keep}
    bvhs = {}
    for sd in (0, 1, -1):  # below the split, each leg's skin is covered by its own trouser leg, not the other's
        kf = [i for i in keep if sd == 0 or src[reg] != "hakama" or cen[i][2] > H_SPLIT + 0.01 or cen[i][0] * sd > -0.002]
        bvhs[sd] = (BVHTree.FromPolygons(P.tolist(), [F[i] for i in kf]), kf)
    bvhs_rest = {sd: BVHTree.FromPolygons(Pr.tolist(), [F[i] for i in kf]) for sd, (_, kf) in bvhs.items()}

    def pokes(vids):
        """Skin vertices through the posed garment (outside the garment face nearest them), and ones a camera can
        see (left bare). Returns both counts and the deepest."""
        through, bare, deep, worst = 0, 0, 0.0, None
        for vi in vids:
            bvh, _ = bvhs[side_of[vi]]
            p = Vector(Pb[vi])
            loc, fn, fi, d = bvh.find_nearest(p, 0.06)
            h = 0.0 if loc is None else (p - loc).dot(fn)
            loc0, fn0, _, d0 = bvhs_rest[side_of[vi]].find_nearest(Vector(rest[vi]), 0.06)
            h0 = 0.0 if loc0 is None else (Vector(rest[vi]) - loc0).dot(fn0)
            if h > 0 and abs(h) > 0.6 * d and not (h0 > 0 and abs(h0) > 0.6 * d0) and vi not in squeezed_set:
                through += 1
            # newly in view from 2+ directions (one grazing ray along a groove is no view), 25 mm or more in from a hem
            elif deep_in[vi] and len(seen(vi, "posed")) >= 2 and not seen(vi, "rest"):
                bare += 1
                h = max(h, 1e-4)
            else:
                continue
            if "--dbg" in ARGS:
                print("DBG", reg, "through" if h > 1e-4 else "bare", where(rest[vi]), "posed", where(Pb[vi]), mm(h))
                hit = rest_bvh.ray_cast(Vector(rest[vi] + SKIN.vn[vi] * 3e-4), Vector(SKIN.vn[vi]), 0.05)
                fv = F[keep[hit[2]]]
                print("DBG   covered by", fv, "at", mm(hit[3]), "posed views", sorted(seen(vi, "posed")),
                      [tuple(round(x, 2) for x in VIEWS[k]) for k in sorted(seen(vi, "posed"))])
                if src[reg] == "kinu":
                    nz = lambda w: {SKIN.bones[b]: round(float(w[b]), 2) for b in np.where(w > 0.01)[0]}
                    print("DBG   skin W", nz(SKIN.W[vi]), "garment W", [nz(WEIGHTS["kinu"][j]) for j in fv])
                    print("DBG   cats", kinu_cats()[fv], [where(Pr[j]) for j in fv], [where(P[j]) for j in fv])
            if h > deep:
                deep, worst = h, vi
        return through, bare, deep, worst

    through, bare, deep, worst = pokes(covered)
    POSE_RESULT[reg] = (len(covered), through, bare, round(deep * 1000, 1))
    if reg == "hakama":  # fix round 2: the crotch gusset spans the stride, no face folds over onto its neighbours
        Nf = np.array([np.cross(P[f[2]] - P[f[0]], P[f[3 % len(f)]] - P[f[1]]) for f in F])
        Nf /= np.maximum(np.linalg.norm(Nf, axis=1), 1e-12)[:, None]
        efs = {}
        for fi, f in enumerate(F):
            for q in range(len(f)):
                efs.setdefault(tuple(sorted((f[q], f[(q + 1) % len(f)]))), []).append(fi)
        folded = []
        for fi, f in enumerate(F):
            nb = {g for q in range(len(f)) for g in efs[tuple(sorted((f[q], f[(q + 1) % len(f)])))] if g != fi}
            if nb and float(np.dot(Nf[fi], Nf[list(nb)].mean(0))) < 0:
                folded.append(where(Pr[F[fi]].mean(0)))
        check("pose test (thighs +-30 deg): no hakama face folded over its neighbours", not folded,
              f"{len(folded)} faces (rest centres {folded[:4]})")
    check(f"pose test (arms 80 deg down, thighs +-30 deg): skin through the {reg}", through + bare == 0,
          f"of {len(covered)} skin vertices covered at rest, {through} poke through the garment and {bare} more "
          f"come into a camera's view; "
          f"deepest {mm(deep)}" + ("" if worst is None else f" at rest {where(rest[worst])}") + note)

# ---------------------------------------------------------------- previews
os.makedirs(PREVIEWS, exist_ok=True)
written = []
yaws = (0, 35, 90, 180)
pose_objs = list(posed.values()) + [body]
written.append(sheet("cloth_pose_test", [turn_tiles(pose_objs, 0.0, (0, 35, 90), 1.9, 0.92, 1.70, size=620),
                                         close_tiles(pose_objs, (0, 0, 1.25), (0, 35, 90), dist=1.5, lens=50) +
                                         close_tiles(pose_objs, (0, 0, 0.72), (0, 35, 90), dist=1.5, lens=50)]))
for o in posed.values():
    remove_obj = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(remove_obj)
for name, b in rig.pose.bones.items():
    b.matrix_basis = Matrix()
bpy.context.view_layer.update()
highs, lows = list(HIGH.values()), list(LOW.values())
written.append(sheet("cloth_turnaround", [turn_tiles(highs + [body], 0.0, yaws, 1.9, 0.92, 1.70),
                                          turn_tiles(lows + [body], 0.0, yaws, 1.9, 0.92, 1.70)]))
for kind, objs in (("high", highs), ("low", lows)):
    written.append(sheet(f"cloth_closeup_{kind}", [
        close_tiles(objs + [body], (0, -0.02, 1.36), yaws, dist=1.5, lens=55),
        close_tiles(objs + [body], (0, -0.01, 0.50), yaws, dist=1.5, lens=55),
        close_tiles(objs, (0.40, 0, 1.38), (0, 180), dist=1.5, lens=70) +
        close_tiles(objs, (0.62, 0, 1.37), (35,), dist=1.5, lens=110) +
        close_tiles(objs, (0.11, -0.02, 0.30), (35,), dist=1.5, lens=70)]))
if CYCLES:
    written.append(sheet("cloth_cycles", [
        close_tiles(highs + [body], (0, -0.02, 1.30), (0, 35), dist=1.5, lens=45, size=760, cycles=True) +
        close_tiles(highs + [body], (0, -0.02, 0.55), (35,), dist=1.5, lens=45, size=760, cycles=True),
        close_tiles(highs + [body], (0, 0, 0.88), (0, 35, 180), dist=4.0, lens=45, size=760, cycles=True)]))
# review round 3: the billow from the side and 3/4 at 4 m (game distance) and 1.5 m, high and low, Workbench
written.append(sheet("cloth_hakama", [
    close_tiles(highs + [body], (0, 0, 0.88), (90, 35), dist=4.0, lens=45) +
    close_tiles(lows + [body], (0, 0, 0.88), (90, 35), dist=4.0, lens=45),
    close_tiles(highs + [body], (0, -0.01, 0.55), (90, 35, 0), dist=1.5, lens=40) +
    close_tiles(lows + [body], (0, -0.01, 0.55), (90,), dist=1.5, lens=40)]))
written.append(sheet("cloth_sleeve", [close_tiles(highs, (x, -0.01, 1.38), (0, 160), dist=0.9, lens=55)
                                      for x in (0.44, -0.44)]))
if CYCLES:
    written.append(sheet("cloth_hakama_cycles", [
        close_tiles(highs + [body], (0, 0, 0.88), (90, 35), dist=4.0, lens=45, size=700, cycles=True),
        close_tiles(highs + [body], (0, -0.01, 0.55), (90, 35), dist=1.5, lens=40, size=700, cycles=True)]))
    looks = preview.LIGHTS
    rows = []
    for x in (0.44, -0.44):  # raking key along the sleeve from the wrist side, a weak fill, no rim
        sx = 1 if x > 0 else -1
        preview.LIGHTS = (("key", (sx * 1.0, -0.33, 0.22), 60.0, 0.25), ("fill", (-sx * 0.3, -1.0, -0.2), 3.0, 1.5),
                          ("rim", (0.0, 1.0, 1.0), 2.0, 1.0))
        rows.append(close_tiles(highs, (x, -0.01, 1.38), (0, 160), dist=0.9, lens=55, size=700, cycles=True))
    preview.LIGHTS = looks
    written.append(sheet("cloth_sleeve_raking", rows))
print("CLOTH previews", written)
print("CLOTH low tris", LOW_TRIS, "total", sum(LOW_TRIS.values()), "| high tris total", sum(HIGH_TRIS.values()))
print("CLOTH pose test", POSE_RESULT)
print("CLOTH done in", round(time.time() - t0, 1), "s;", "all checks passed" if not check.fails else f"FAILED: {check.fails}")
if check.fails:
    sys.exit(1)
