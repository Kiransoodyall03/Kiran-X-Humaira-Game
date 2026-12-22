"""Builds the scenery models (docs/design/scenery/SCENERY_PLAN.md lists them).

    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/scenery/_build/pieces.py <piece ...|all> [preview]

Writes models/SM_<piece>.glb: one mesh, or for trees two (SM_<piece> and SM_<piece>_far, which draws beyond ~30 m).
Needs leaves.py to have run. Exits 1 if a piece is over its triangle budget, off its height or not standing on the ground.
"""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import UP, Geo, Skeleton, blade, card, limbs, spun, tube, turned

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
R = kit.R
LEAVES = json.load(open(os.path.join(kit.HERE, "leaves.json")))
BARK = {"oak": (0.0, 0.25), "cedar": (0.25, 0.5), "pine": (0.5, 0.75), "smooth": (0.75, 1.0)}
BLADE, DARK, LEAF, LEAF2, WOOD, ROCK = "scenery_blade", "scenery_blade_dark", "scenery_leaf", "scenery_leaf2", "scenery_bark", "scenery_rock"


def sprig_card(g, kind, base, along, face, scale, sway, shade, dry, normal, mat, bend=0.12, mix=0.75):
    q = LEAVES[kind]
    along = along.normalized()
    card(g, base, along, face, q["size"][0] * scale, q["size"][1] * scale, q["rect"], mat, sway, shade, dry, normal, bend, mix)


def lobes(n, radius, z0, z1, size, seed, flat=0.8, top=0.55):
    """A crown made of overlapping rounded masses: one in the middle, the rest around it at different heights."""
    rng = np.random.default_rng(seed)
    out = [((0, 0, z1 - size * flat), size * 1.05)]
    for k in range(n):
        a = math.tau * (k + rng.uniform(-0.25, 0.25)) / n * (1.618 if n > 6 else 1)
        t = (k + 0.5) / n
        z = z0 + size * flat * 0.8 + (z1 - z0 - size * flat * 1.8) * (t ** 0.8) * rng.uniform(0.85, 1.1)
        r = (radius - size * 0.8) * (1 - top * t * t) * rng.uniform(0.85, 1.1)
        out.append(((math.cos(a) * r, math.sin(a) * r, z), size * rng.uniform(0.75, 1.1)))
    return out


def crown_tree(kinds, bark, height, radius, clear, trunk, n_lobes, lobe, cards, seed, lean=(0, 0), flat=0.8, step=0.32, reach=2.6, kill=0.62,
               scale=1.2, far=None, droop=0.0, tip=0.012, min_r=0.018, top=0.55, wander=0.08, points=750, shell=0.45, far_scale=1.9, dry=0.0, px=0.5, trunks=1, splay=0.0):
    """A broad tree: limbs grown into a lumpy crown, leaf sprigs on every twig. Returns near and far meshes."""
    crown = lobes(n_lobes, radius, clear, height, lobe, seed, flat, top)
    rng = np.random.default_rng(seed + 1)
    pts = []
    while len(pts) < points:  # mostly near each mass's surface, where the light is
        c, s = crown[rng.integers(len(crown))]
        d = rng.normal(size=3)
        d /= np.linalg.norm(d)
        p = np.array(c) + d * np.array([1, 1, flat]) * s * rng.uniform(shell, 0.95)
        if p[2] > clear:
            pts.append(p)
    feet = []
    for k in range(trunks):  # several stems from one stool splay apart
        a = math.tau * k / trunks + seed
        s = splay * (0.75 + 0.5 * ((k * 0.618) % 1))
        feet.append([(lean[0] * t * t + math.sin(t * 4 + seed) * 0.05 + math.cos(a) * s * t, lean[1] * t * t + math.cos(t * 3 + seed) * 0.05 - math.cos(seed) * 0.05 + math.sin(a) * s * t, clear * 1.05 * t) for t in np.linspace(0, 1, 7)])
        feet[k][0] = (feet[k][0][0], feet[k][0][1], -0.15)
    sk = Skeleton(feet, pts, step, reach, kill, seed, pull=0.10, wander=wander)
    radii = sk.radii(tip, trunk=trunk)
    mid = np.array([lean[0], lean[1], clear + (height - clear) * 0.42])

    def leaves(g, count, size, mat, inward=0.05):
        twigs = [i for i in range(trunks * 6 + 1, len(sk.pos)) if radii[i] < tip * 3.2]
        ends = [i for i in twigs if not sk.kids[i]]
        for k in range(count):
            i = ends[k] if k < len(ends) else twigs[R.randrange(len(twigs))]
            p = Vector(sk.pos[i])
            c, s = min(crown, key=lambda q: (Vector(q[0]) - p).length / q[1])
            out = Vector((p.x - c[0], p.y - c[1], (p.z - c[2]) / flat))
            deep = min(1.0, out.length / s)
            broad = Vector((p.x - mid[0], p.y - mid[1], (p.z - mid[2]) * 1.1))
            normal = (out.normalized() * 0.6 + broad.normalized() * 0.4 + UP * 0.25).normalized()
            grow = Vector(sk.pos[i]) - Vector(sk.pos[sk.par[i]])
            along = (grow.normalized() * 0.5 + out.normalized() * 0.6 + Vector((R.gauss(0, 0.5), R.gauss(0, 0.5), R.gauss(0, 0.35) - droop))).normalized()
            face = (normal + Vector((R.gauss(0, 0.45), R.gauss(0, 0.45), R.gauss(0, 0.45)))).normalized()
            if abs(face.dot(along)) > 0.92:
                face = along.orthogonal()
            low = min(1, max(0, (p.z - clear) / (height - clear)))
            shade = (0.42 + 0.58 * deep ** 1.5) * (0.72 + 0.28 * low)
            sprig_card(g, kinds[R.randrange(len(kinds))], p - along * inward, along, face, size * R.uniform(0.85, 1.15), 0.35 + 0.65 * low * deep, shade, dry * R.random(), normal, mat, 0.12 if g is near and size > 1 or droop else 0)
    near = Geo()
    limbs(near, sk, radii, 0, BARK[bark], px, min_r, height, sides=(10, 3), flare=0.45)
    leaves(near, cards, scale, 1)
    lod = Geo()
    limbs(lod, sk, radii, 0, BARK[bark], px, trunk * 0.34, height, sides=(5, 3), flare=0.3)
    leaves(lod, far or cards // 6, scale * far_scale, 1, 0.45)
    return near, lod


def cedar(height, radius, clear, trunk, boughs, seed, far=False):
    """Japanese cedar: a straight pole and a dense, narrow crown of heavy boughs that droop and turn up at the ends."""
    g = Geo()
    pts = [(0.04 * math.sin(z), 0.04 * math.cos(z * 0.8), z) for z in np.linspace(-0.2, height, 10)]
    rr = [max(0.012, trunk * (1 - max(0, p[2]) / height) ** 0.85 * (1 + 0.5 * max(0, 1 - p[2] / 0.7) ** 2)) for p in pts]
    tube(g, pts, rr, 6 if far else 12, 0, BARK["cedar"], 0.5, [0.35 * (max(0, p[2]) / height) ** 2 for p in pts], [0.75] * len(pts))
    a = seed
    for k in range(boughs):
        t = ((k + 0.5) / boughs) ** 1.12
        z = clear + (height - clear) * t
        reach = radius * (1 - t) ** 0.62 * R.uniform(0.70, 1.12) + 0.22
        a += 2.399 + R.uniform(-0.35, 0.35)
        d, limb = spun(a), []
        for j in range(4):
            s = j / 3
            limb.append(Vector((0, 0, z)) + d * reach * s + UP * reach * (-0.45 * math.sin(s * 2.5) * (0.4 + 0.6 * (1 - t)) + 0.14 * s * s))
        if not far and k % 2 == 0 and t < 0.7:
            tube(g, limb, [0.04 * (1 - t) + 0.012 - 0.010 * s / 3 for s in range(4)], 3, 0, BARK["cedar"], 0.5, [0.35 * t * t + 0.5 * s / 3 for s in range(4)], [0.45] * 4)
        n = max(3, int(round(reach * (3.2 if far else 8.5))))
        for j in range(n):
            s = 0.30 + 0.70 * ((j + 0.5) / n) ** 0.8
            i = min(int(s * 3), 2)
            p = limb[i].lerp(limb[i + 1], s * 3 - i)
            out = (d * 0.75 + spun(a + math.pi / 2) * R.uniform(-1, 1) * 1.2 * (1.2 - s) + UP * R.uniform(-0.75, 0.25)).normalized()
            normal = (Vector((p.x, p.y, 0)).normalized() * 0.8 + UP * 0.45 + out * 0.2).normalized()
            face = (normal + UP * 0.35 + Vector((R.gauss(0, 0.4), R.gauss(0, 0.4), R.gauss(0, 0.3)))).normalized()
            size = (3.0 if far else 1.75) * (0.55 + 0.45 * (1 - t)) * R.uniform(0.85, 1.15)
            sprig_card(g, "cedar_a" if R.random() < 0.75 else "cedar_b", p - out * (0.25 * size), out, face, size, 0.35 * t * t + 0.4 * s,
                       (0.36 + 0.64 * s ** 1.3) * (0.78 + 0.22 * t), 0, normal, 1, 0 if far else 0.18)
    for q in range(6):
        sprig_card(g, "cedar_a", (0, 0, height - 0.45 - 0.10 * q), spun(q * 1.3, 1.15), spun(q * 1.3 + 1.6), 0.95, 0.5, 1, 0, spun(q * 1.3, 0.8), 1)
    return g


def susuki(blades, plumes, height, seed):
    """Pampas grass: a fountain of thin arching leaves with a pale rib, and silver plumes standing over it."""
    g = Geo()
    for i in range(blades):
        a, r = R.uniform(0, math.tau), 0.20 * math.sqrt(R.random())
        k = r / 0.20
        blade(g, spun(a + R.uniform(-0.5, 0.5)) * r, a, height * R.uniform(0.55, 0.95), R.uniform(0.012, 0.020), 0.06 + 0.35 * k * R.uniform(0.6, 1.2), R.uniform(0.9, 1.9), 5,
              dry=max(0, R.gauss(0.12, 0.14)) + (0.6 if R.random() < 0.10 else 0), shade=(0.35, 1.0), sway=1.0)
    for i in range(plumes):
        a, r = R.uniform(0, math.tau), 0.15 * math.sqrt(R.random())
        h, lean = height * R.uniform(1.0, 1.22), R.uniform(0.03, 0.22)
        base, d = spun(a) * r, spun(a)
        pts = [base + d * (math.sin(lean) * h * t * (0.6 + 0.6 * t)) + UP * (h * t * math.cos(lean * t)) for t in np.linspace(0, 1, 5)]
        tube(g, pts, [0.0040, 0.0036, 0.0032, 0.0028, 0.0020], 3, 0, sway=[(t / 4) ** 1.5 for t in range(5)], shade=[0.5, 0.8, 1, 1, 1], dry=0.55)
        top, up = pts[-1], (pts[-1] - pts[-2]).normalized()
        b = R.uniform(0, math.tau)  # the plume blows to one side
        for j in range(11):
            t = j / 11
            blade(g, top - up * 0.10 * (1 - t), b + R.gauss(0, 0.9), R.uniform(0.18, 0.27) * (1 - 0.25 * t), 0.011, 0.10 + 0.35 * R.random(), R.uniform(0.3, 1.0), 3, dry=0.95, shade=(0.92, 1.05), sway=1.0, tip_dry=0.05)
            g.c[-7:] = [(1.0, q[1], q[2], q[3]) for q in g.c[-7:]]  # it moves with the end of its stalk
    return g


def stems(kinds, n, height, spread, cards, base=0.22, bow=0.5, first=0.15, scale=1.0, thick=0.014, bark="smooth", up=0.55, wood=1, sway=1.0, twig=0.30, flat=0.0, far=0, foot=0.45, lean=0.10):
    """A bush of many stems from one root, each bowing outward, with leaf sprigs up its length. Returns near and far meshes."""
    lines, middle = [], Vector((0, 0, height * 0.5))
    for k in range(n):
        a = math.tau * (k * 0.618 + R.uniform(-0.08, 0.08))
        r = math.sqrt((k + 0.5) / n)
        d, h = spun(a), height * R.uniform(0.78, 1.0) * (1 - 0.22 * r * (1 - flat))
        b = d * base * r * R.uniform(0.5, 1)
        out = spread * r * R.uniform(0.75, 1.1)
        lines.append([b + d * out * (lean * t + (1 - lean) * t ** (1 + bow * 2)) + UP * (h * (t - bow * 0.22 * r * t ** 3)) - UP * 0.04 * (t == 0) for t in np.linspace(0, 1, 6)])

    def leaves(g, count, size, mat):
        for k in range(count):
            line = lines[k % n]
            t = first + (1 - first) * ((k // n + R.random()) / max(1, count / n))
            i = min(int(t * 5), 4)
            p = line[i].lerp(line[i + 1], t * 5 - i)
            grow = (line[i + 1] - line[i]).normalized()
            out = Vector((p.x, p.y, (p.z - middle.z) * 0.6))
            out = (out / (out.length + 1e-6) + spun(R.uniform(0, math.tau)) * 0.9).normalized()
            along = (grow * up + out * (1 - up) + Vector((R.gauss(0, 0.2), R.gauss(0, 0.2), R.gauss(0, 0.15)))).normalized()
            edge = min(1, math.hypot(p.x, p.y) / (spread * 0.8 + base))
            normal = (Vector((p.x, p.y, 0)) * (1 / (spread + base)) + UP * (0.45 + 0.5 * t) + along * 0.2).normalized()
            face = (normal + Vector((R.gauss(0, 0.5), R.gauss(0, 0.5), R.gauss(0, 0.3)))).normalized()
            if abs(face.dot(along)) > 0.92:
                face = along.orthogonal()
            sprig_card(g, kinds[R.randrange(len(kinds))], p - along * twig * 0.15 * size, along, face, size * R.uniform(0.8, 1.15), sway * t, foot + (1 - foot) * min(1, 0.25 + 0.55 * t + 0.35 * edge), 0, normal, mat, 0.12 if g is near else 0)
    near = Geo()
    if wood:
        for line in lines:
            tube(near, line, [thick * (1 - 0.7 * t / 5) for t in range(6)], 3, 0, BARK[bark], 0.5, [sway * (t / 5) ** 1.5 for t in range(6)], [0.85] * 6)
    leaves(near, cards, scale, 1)
    lod = Geo()
    if far:
        leaves(lod, far, scale * 1.9, 1)
    return near, (lod if far else None)


def reeds(n, height, w, d, plumes=0.6):
    """Common reed: single upright stems from runners, leaves held to the sides all the way up, drooping purple-brown heads."""
    g = Geo()
    for i in range(n):
        x, y = R.uniform(-w / 2, w / 2), R.uniform(-d / 2, d / 2)
        h, a, lean = height * R.uniform(0.72, 1.08), R.uniform(0, math.tau), R.uniform(0.02, 0.12)
        dr = spun(a)
        pts = [Vector((x, y, -0.05)) + dr * (math.sin(lean) * h * t * t) + UP * h * t for t in np.linspace(0, 1, 4)]
        tube(g, pts, [0.0055, 0.005, 0.004, 0.0025], 3, 0, sway=[(t / 3) ** 1.5 for t in range(4)], shade=[0.4, 0.65, 0.9, 1], dry=0.45)
        side = R.uniform(0, math.tau)
        for j in range(7):
            t = 0.22 + 0.72 * j / 7
            k = min(int(t * 3), 2)
            p = pts[k].lerp(pts[k + 1], t * 3 - k)
            at = len(g.c)
            blade(g, p, side + math.pi * (j % 2) + R.gauss(0, 0.35), R.uniform(0.34, 0.52), 0.034, 0.55, R.uniform(0.7, 1.3), 3, dry=(0.75 if j < 2 and R.random() < 0.6 else max(0, R.gauss(0.10, 0.08))), shade=(0.45 + 0.5 * t, 0.6 + 0.45 * t), tip_dry=0.3)
            g.c[at:] = [((t ** 1.5) + 0.25 * q[0], q[1], q[2], q[3]) for q in g.c[at:]]
        if R.random() < plumes:
            for j in range(8):
                at = len(g.c)
                blade(g, pts[-1] - UP * 0.03 * j, side + R.gauss(0, 0.7), R.uniform(0.14, 0.22), 0.016, 0.25 + 0.05 * j, R.uniform(0.6, 1.4), 3, dry=0.8, shade=(0.52, 0.62), tip_dry=0)
                g.c[at:] = [(1.0, q[1], q[2], q[3]) for q in g.c[at:]]
    return g


def cattails(n, height, heads, sedge):
    """Ditch edge: stiff cattail straps with brown heads, and arching sedge tufts at their feet."""
    g = Geo()
    for i in range(n):
        p, a = spun(R.uniform(0, math.tau)) * 0.55 * math.sqrt(R.random()), R.uniform(0, math.tau)
        for j in range(6):
            blade(g, p + spun(a + j) * 0.02 - UP * 0.04, a + math.pi * (j % 2) + R.gauss(0, 0.3), height * R.uniform(0.6, 1.0), 0.024, R.uniform(0.02, 0.16), R.uniform(0.05, 0.45), 4, dry=max(0, R.gauss(0.08, 0.1)), shade=(0.4, 1), tip_dry=0.45)
        if i < heads:
            h = height * R.uniform(0.85, 1.05)
            top = p + spun(a) * 0.08 + UP * h
            tube(g, [p, p.lerp(top, 0.55), top], [0.005, 0.0045, 0.0035], 3, 0, sway=[0, 0.4, 0.9], shade=[0.5, 0.8, 1], dry=0.4)
            tube(g, [top, top + UP * 0.012, top + UP * 0.15, top + UP * 0.165], [0.004, 0.0125, 0.0125, 0.003], 6, 0, sway=[0.9, 0.9, 1, 1], shade=[0.30, 0.36, 0.36, 0.40], dry=1.0)
            tube(g, [top + UP * 0.165, top + UP * 0.30], [0.003, 0.001], 3, 0, sway=[1, 1], shade=[0.8, 0.8], dry=0.8)
    for i in range(sedge):
        p = spun(i * 2.4) * R.uniform(0.35, 0.75)
        for j in range(26):
            blade(g, p + spun(j * 1.1) * 0.03, j * 2.4, R.uniform(0.35, 0.65), 0.008, R.uniform(0.1, 0.6), R.uniform(0.6, 1.5), 3, dry=0.7 if j % 7 == 0 else 0.03, shade=(0.35, 0.95), sway=0.6)
    return g


def carpet(n, w, d, lo, hi, width, lean, droop, segs=3, dry=0.05, tip=0.3, tufts=0, mat=0, dead=0.06):
    """Upright short grass over an area; `tufts` > 0 gathers it into that many clumps."""
    g = Geo()
    spots = [(R.uniform(-w / 2, w / 2), R.uniform(-d / 2, d / 2)) for _ in range(tufts)]
    for i in range(n):
        if spots:
            x, y = spots[i % tufts]
            a, r = R.uniform(0, math.tau), 0.05 * math.sqrt(R.random())
            x, y = x + math.cos(a) * r, y + math.sin(a) * r
        else:
            x, y = R.uniform(-w / 2, w / 2), R.uniform(-d / 2, d / 2)
            a = R.uniform(0, math.tau)
        edge = 1 - 0.45 * max(abs(x) / (w / 2), abs(y) / (d / 2)) ** 3
        blade(g, (x, y, -0.02), a, R.uniform(lo, hi) * edge, width * R.uniform(0.7, 1.2), lean * R.uniform(0.3, 1.3), droop * R.uniform(0.4, 1.4), segs, dry=0.8 if R.random() < dead else max(0, R.gauss(dry, 0.05)),
              mat=mat, shade=(0.45, 1.0), sway=0.7, tip_dry=tip * R.uniform(0.4, 1.4))
    return g


def lane_weeds():
    """What survives where people walk: flat goosegrass stars and broad plantain rosettes with rat-tail spikes."""
    g, put = Geo(), []
    for k in range(13):
        for _ in range(40):
            p = Vector((R.uniform(-0.75, 0.75), R.uniform(-0.45, 0.45), 0))
            if all((p - q).length > 0.26 for q in put):
                break
        put.append(p)
        if k % 2:
            for j in range(9):  # plantain
                a = j * 2.4 + R.uniform(-0.2, 0.2)
                blade(g, p + spun(a) * 0.012, a, R.uniform(0.10, 0.17), 0.066, 1.05, 0.45, 4, dry=0.55 if j == 0 else R.uniform(0, 0.12), shade=(0.55, 0.95), sway=0.05, fold=0.12, tip_dry=0.12)
            for j in range(3):
                a = R.uniform(0, math.tau)
                top = p + spun(a) * 0.03 + UP * R.uniform(0.12, 0.20)
                tube(g, [p, p.lerp(top, 0.45), top], [0.0016, 0.0042, 0.0022], 4, 0, sway=[0, 0.1, 0.25], shade=[0.6, 0.62, 0.7], dry=0.75)
        else:
            for j in range(24):  # goosegrass
                a = R.uniform(0, math.tau)
                blade(g, p + spun(a) * 0.015, a, R.uniform(0.10, 0.19), 0.0095, R.uniform(0.7, 1.35), -0.5, 3, dry=0.6 if j % 6 == 0 else 0.05, shade=(0.6, 1), sway=0.08, tip_dry=0.35)
            for j in range(4):
                a = R.uniform(0, math.tau)
                top = p + spun(a) * 0.09 + UP * R.uniform(0.10, 0.17)
                tube(g, [p, top], [0.0016, 0.0012], 3, 0, sway=[0, 0.2], shade=[0.7, 0.9], dry=0.5)
                for q in range(4):
                    blade(g, top, a + (q - 1.5) * 0.7, 0.05, 0.0045, 0.75, 0.2, 2, dry=0.7, shade=(0.8, 0.95), sway=0.2)
    return g


def ferns(kind, n, length, scale):
    """Autumn fern: a shuttlecock of arching fronds from one crown."""
    g = Geo()
    for ring, (count, lean, k) in enumerate(((n, 0.95, 1.0), (n - 2, 0.50, 0.85))):
        for i in range(count):
            a = math.tau * (i + 0.5 * ring) / count + R.uniform(-0.2, 0.2)
            frond(g, kind, (0, 0, 0), a, lean * R.uniform(0.8, 1.1), 1.0, length * k * R.uniform(0.85, 1.1), scale)
    return g


def frond(g, kind, base, a, lean, arch, length, scale=1.0, sway=0.0, foot=0.45):
    """One fern leaf: a strip that starts `lean` off vertical toward `a` and arches over by `arch` more."""
    q, d, side, p, vs, uv, col, nor, rnd = LEAVES[kind], spun(a), spun(a + math.pi / 2), Vector(base), [], [], [], [], R.random()
    w = length * q["size"][0] / q["size"][1] * scale
    for j in range(6):
        t = j / 5
        g0 = d * math.sin(lean + arch * t) + UP * math.cos(lean + arch * t)
        if j:
            p = p + g0 * length / 5
        face = side.cross(g0).normalized()
        face = face if face.z > 0 else -face
        for s in (-1, 1):
            vs.append(p + side * s * w / 2 + UP * 0.02 * (1 - t))
            uv.append((q["rect"][0 if s < 0 else 2], q["rect"][1] + (q["rect"][3] - q["rect"][1]) * t))
            col.append((sway + 0.45 * t, foot + (1 - foot) * min(1, t * 2), rnd, 0))
            nor.append((face * 0.6 + UP * 0.6).normalized())
    g.add(vs, [(j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2) for j in range(5)], uv, col, nor, 1)


def blanket(kind, n, w, h, d, scale, seed, wall=False):
    """Vines smothering what is under them: a lumpy mound, or (`wall`) a curtain down a 3 m fence with its face at y = 0."""
    g, rng = Geo(), np.random.default_rng(seed)
    ph = rng.uniform(0, 6.28, 6)

    def lump(u, v):
        return 0.5 + 0.25 * math.sin(u * 2.3 + ph[0]) * math.sin(v * 2.9 + ph[1]) + 0.25 * math.sin(u * 4.7 + ph[2] + v * 1.7)
    for i in range(n):
        if wall:
            x = R.uniform(-w / 2, w / 2)
            top = h * (0.45 + 0.55 * max(0, 1 - (abs(x) / (w / 2)) ** 2.2)) * (0.75 + 0.35 * lump(x * 1.3, 0))
            z = top * (1 - R.random() ** 1.3 * 0.98)
            deep = R.random()
            p = Vector((x, -d * lump(x, z) * (0.35 + 0.65 * deep) - 0.03, z))
            normal = Vector((0.25 * math.sin(x * 3), -1, 0.45)).normalized()
            hang = -0.55
        else:
            a, r = R.uniform(0, math.tau), math.sqrt(R.random())
            x, y = math.cos(a) * r * w / 2, math.sin(a) * r * d / 2
            deep = R.random()
            p = Vector((x, y, h * (1 - r ** 2.4) * (0.55 + 0.6 * lump(x, y)) * (0.45 + 0.55 * deep) + 0.03))
            normal = Vector((x / w, y / d, 0.75)).normalized()
            hang = -0.1
        along = (spun(R.uniform(0, math.tau)) * 0.8 + UP * (hang + R.gauss(0, 0.25)))
        along = (along - normal * along.dot(normal) * 0.75).normalized()
        face = (normal + Vector((R.gauss(0, 0.28), R.gauss(0, 0.28), R.gauss(0, 0.28)))).normalized()
        sprig_card(g, kind, p, along, face, scale * R.uniform(0.75, 1.15), 0.25 * deep, (0.45 + 0.55 * deep) * (0.8 + 0.2 * min(1, p.z / 0.4)), 0, normal, 1, 0.12)
    return g


def brush_fence(fallen):
    """A 2 m panel of cut oak branches, dead leaves still on, pinched upright between lashed poles (Kuroimine, 6th century)."""
    near, lod = Geo(), Geo()
    for x in (-0.94, 0.02, 0.96):
        k, t = R.uniform(-0.04, 0.04), R.uniform(1.42, 1.62)
        for g, sides in ((near, 5), (lod, 3)):
            tube(g, [(x, 0, -0.25), (x + k, 0.01, t * 0.5), (x + k * 0.4, 0, t)], [0.030, 0.027, 0.022], sides, 0, BARK["oak"], 0.5, shade=[0.5, 0.85, 1], cap=True)
        for z in (0.44, 1.02):
            ring = [Vector((x + k * z + 0.055 * math.cos(b), 0.115 * math.sin(b), z + 0.025 * math.sin(b * 2 + x))) for b in np.linspace(0, math.tau, 8)]
            tube(near, ring, [0.007] * 8, 3, 0, BARK["cedar"], 0.5, shade=[0.8] * 8, dry=0.3)
    for z in (0.44, 1.02):
        for y in (-0.085, 0.085):
            w = R.uniform(0, 6)
            for g, sides in ((near, 5), (lod, 3)):
                tube(g, [(x, y, z + 0.025 * math.sin(x * 2 + w)) for x in np.linspace(-1.05, 1.05, 5)], [0.017, 0.016, 0.015, 0.014, 0.012], sides, 0, BARK["smooth"], 0.5, shade=[0.9] * 5, cap=True)
    twigs = []
    for i in range(64):
        x, h, lean = -0.98 + 1.96 * (i + R.uniform(0.1, 0.9)) / 64, R.uniform(1.10, 1.58), R.gauss(0, 0.10)
        y = R.uniform(-0.05, 0.05)
        line = [Vector((x, y, -0.03)), Vector((x + lean * 0.4, y * 0.5, h * 0.45)), Vector((x + lean * 1.1, y + R.gauss(0, 0.03), h))]
        tube(near, line, [0.014, 0.010, 0.004], 3, 0, BARK["oak"], 0.5, sway=[0, 0.02, 0.12], shade=[0.55, 0.85, 1])
        twigs.append(line)
        fork = line[1].lerp(line[2], 0.2)
        tube(near, [fork, fork + Vector((R.choice((-1, 1)) * 0.10, R.gauss(0, 0.05), 0.26))], [0.005, 0.002], 3, 0, BARK["oak"], 0.5, sway=[0.03, 0.12], shade=[0.7, 0.9])
    for g, count, size in ((near, 118, 0.62), (lod, 40, 1.15)):
        for i in range(count):
            line, t = twigs[(i * 7) % 64], 0.12 + 0.88 * R.random() ** 0.55
            p = line[0].lerp(line[1], t * 2) if t < 0.5 else line[1].lerp(line[2], t * 2 - 1)
            s = 1 if i % 2 else -1
            normal = Vector((R.gauss(0, 0.35), s, 0.35)).normalized()
            along = Vector((R.gauss(0, 0.5), s * R.uniform(0.05, 0.4), R.uniform(0.35, 1.0))).normalized()
            sprig_card(g, "dead_oak", p - along * 0.08, along, normal, size * R.uniform(0.7, 1.1), 0.10 * t, 0.50 + 0.5 * R.random() * (0.4 + 0.6 * t), 0, normal, 1, 0.15 if g is near else 0)
    if fallen:  # the ties went first: one half flat on the ground, the other leaning after it
        for g in (near, lod):
            for i, (v, n) in enumerate(zip(g.v, g.n)):
                q = min(1, max(0, (v[0] + 0.75) / 1.5))
                a = 1.42 - 0.50 * q * q * (3 - 2 * q)
                c, s = math.cos(a), math.sin(a)
                z = max(v[2], -0.02)
                g.v[i] = (v[0] + 0.10 * z * (1 - q), -s * z + c * v[1], max(c * z + s * v[1], 0) + 0.02 * (v[2] > 0.05))
                g.n[i] = (n[0], -s * n[2] + c * n[1], c * n[2] + s * n[1])
    return near, lod


def wild_lettuce():
    """Tall wild lettuce: single stems, big cut leaves low down, an open head of pale yellow flowers above everything else."""
    g = Geo()
    for i in range(5):
        a, h = i * 2.4, R.uniform(1.05, 1.65)
        b, d = spun(a) * 0.16 * math.sqrt(i / 5), spun(a, 0)
        line = [b - UP * 0.03, b + d * 0.03 + UP * h * 0.35, b + d * 0.09 + UP * h * 0.72]
        tube(g, line, [0.0075, 0.006, 0.004], 4, 0, BARK["smooth"], 0.5, sway=[0, 0.15, 0.45], shade=[0.5, 0.8, 0.95])
        for j in range(12):
            t = (j + 0.4) / 12
            p = line[0].lerp(line[1], t * 2) if t < 0.5 else line[1].lerp(line[2], t * 2 - 1)
            c = a + j * 2.4
            along = (spun(c) + UP * (0.55 - 0.5 * (1 - t))).normalized()
            sprig_card(g, "lettuce_leaf", p, along, (UP + spun(c) * -0.3).normalized(), 1.15 - 0.62 * t, 0.1 + 0.4 * t, 0.55 + 0.4 * t, 0, (UP + spun(c) * 0.5).normalized(), 1, 0.30)
        top = line[2] - UP * 0.08
        for j in range(3):
            c = a + j * math.pi / 3
            up = (UP + d * 0.10 + Vector((R.gauss(0, 0.05), R.gauss(0, 0.05), 0))).normalized()
            sprig_card(g, "lettuce_top", top, up, spun(c), h * 0.38 / LEAVES["lettuce_top"]["size"][1] * R.uniform(0.9, 1.05), 0.75, 1.0, 0, (UP + spun(c)).normalized(), 1, 0)
    return g


def ground_vine(kind, runners, radius, size, every, fruit, seed, high=0.10):
    """A vine lying on a dry plot: runners wandering out from one root, leaves held up in a single layer, a few fruits."""
    g, rng = Geo(), np.random.default_rng(seed)
    q = LEAVES[kind]
    for i in range(runners):
        a, p, pts = math.tau * (i + R.uniform(-0.25, 0.25)) / runners, Vector((0, 0, 0.01)), []
        turn = R.uniform(-0.35, 0.35)
        ll = radius * R.uniform(0.7, 1.05)
        for j in range(8):
            pts.append(p.copy())
            a += turn * 0.5 + R.gauss(0, 0.16)
            p = p + spun(a) * ll / 7
            p.z = 0.012 + 0.015 * R.random()
        tube(g, pts, [0.006 - 0.0005 * j for j in range(8)], 3, 0, BARK["smooth"], 0.5, shade=[0.7] * 8)
        for j in range(int(ll / every)):
            t = (j + R.uniform(0.2, 0.8)) / int(ll / every) * 6.98
            k = int(t)
            b, d = pts[k].lerp(pts[k + 1], t - k), (pts[k + 1] - pts[k]).normalized()
            side = R.choice((-1, 1))
            along = (d * 0.9 + spun(math.atan2(d.y, d.x) + side * 1.1) * 0.5 + UP * 0.10).normalized()
            up = (UP + Vector((R.gauss(0, 0.22), R.gauss(0, 0.22), 0))).normalized()
            lift = high * R.uniform(0.6, 1.4) * (1 - 0.4 * t / 7)
            sprig_card(g, kind, b - along * 0.12 * size + UP * lift, along, up, size * R.uniform(0.8, 1.1) * (1 - 0.25 * t / 7), 0.12, R.uniform(0.75, 1.0), 0, up, 1, 0.12)
    for i in range(fruit[0]):
        a, r = rng.uniform(0, 6.28), radius * rng.uniform(0.25, 0.8)
        c, turn, k = spun(a) * r, rng.uniform(0, 3.1), fruit[1] * rng.uniform(0.85, 1.15)
        solid(g, c + UP * k * fruit[2][0], spun(turn), [k * w for w in fruit[2]], k * fruit[3], fruit[4], 2)
    return g


def solid(g, middle, axis, widths, length, dry, mat, sides=7):
    """A gourd or melon lying on its side: rings of the given radii along `axis`. Uses the untextured blade material."""
    n = len(widths)
    pts = [Vector(middle) + axis * length * (i / (n + 1) - 0.5) for i in range(n + 2)]
    k = len(g.n)
    tube(g, pts, [widths[0] * 0.15, *widths, widths[-1] * 0.12], sides, mat, shade=[0.75] + [0.95] * n + [0.8], dry=dry)
    for i in range(k, len(g.n)):  # darker underneath
        g.c[i] = (0, g.c[i][1] * (0.72 + 0.28 * max(0, g.n[i][2] * 0.5 + 0.5)), g.c[i][2], g.c[i][3])


def carried(g, start, sway):
    """Everything added since vertex `start` hangs on a stalk that sways: it moves with it."""
    g.c[start:] = [(min(1, sway + 0.25 * q[0]), q[1], q[2], q[3]) for q in g.c[start:]]


def gourd_fence():
    """Bottle gourd over a fence or wall whose face is at y = 0: leaves dying back, pale fruit hanging."""
    g = blanket("gourd", 115, 2.2, 1.7, 0.30, 0.72, 91, wall=True)
    for i in range(6):
        x = -0.9 + 0.36 * i + R.uniform(-0.1, 0.1)
        line = [Vector((x, -0.05, -0.02))]
        for j in range(1, 6):
            line.append(Vector((x + R.gauss(0, 0.05) * j, -0.06 - 0.05 * R.random(), (1.55 - 0.5 * abs(x)) * j / 5)))
        tube(g, line, [0.009, 0.008, 0.007, 0.006, 0.005, 0.003], 3, 0, BARK["smooth"], 0.5, shade=[0.7] * 6)
    for x, z, k in ((-0.72, 0.52, 0.95), (-0.36, 1.02, 0.8), (-0.10, 0.45, 1.1), (0.30, 0.86, 1.0), (0.55, 0.40, 0.75), (0.80, 0.72, 0.9)):
        axis = (UP + Vector((R.gauss(0, 0.10), R.gauss(0, 0.06), 0))).normalized()
        middle = Vector((x, -0.30, z))
        solid(g, middle, axis, [w * k for w in (0.062, 0.094, 0.100, 0.076, 0.044, 0.040, 0.026)], 0.34 * k, 0.80 + 0.2 * R.random(), 2, 9)
        tube(g, [middle + axis * 0.16 * k, middle + axis * 0.26 * k + Vector((0, 0.10, 0.04))], [0.006, 0.005], 3, 0, BARK["smooth"], 0.5, shade=[0.8, 0.7])
    return g


def millet(n, wide=1.0):
    """Ripe foxtail millet in a small hand-sown patch: broad yellowing leaves, heavy heads bent over."""
    g = Geo()
    for i in range(n):
        a, r = i * 2.39996, math.sqrt((i + 0.5) / n)
        p = Vector((min(0.85, max(-0.85, math.cos(a) * r * 1.02)) + R.gauss(0, 0.04), min(0.85, max(-0.85, math.sin(a) * r * 1.02)) + R.gauss(0, 0.04), -0.03))
        h, b, lean = R.uniform(0.92, 1.22) * (1 - 0.12 * r), R.gauss(0.8, 0.9), R.uniform(0.03, 0.16)  # the heads mostly lean with the wind
        line = [p + spun(b) * math.sin(lean) * h * t * t + UP * h * t for t in (0, 0.5, 1)]
        tube(g, line, [0.0050 * wide, 0.0042 * wide, 0.0028 * wide], 3, 0, sway=[0, 0.3, 0.8], shade=[0.45, 0.75, 1], dry=0.5)
        for j in range(5 if wide == 1 else 3):
            t, k = 0.22 + 0.66 * j / 5, len(g.c)
            q = line[0].lerp(line[1], t * 2) if t < 0.5 else line[1].lerp(line[2], t * 2 - 1)
            blade(g, q, i + j * 2.6, R.uniform(0.28, 0.42), 0.026 * wide, 0.5, R.uniform(0.9, 1.5), 3, dry=min(1, max(0, R.gauss(0.62 - 0.45 * t, 0.12))), shade=(0.4 + 0.45 * t, 0.6 + 0.4 * t), tip_dry=0.4)
            carried(g, k, 0.8 * t ** 1.5)
        top, length = line[2], R.uniform(0.15, 0.23)
        head, d = [top - UP * 0.02], spun(b)
        for j in range(4):
            c = 0.5 + 0.62 * j
            head.append(head[-1] + (d * math.sin(c) + UP * math.cos(c)) * length / 4)
        tube(g, head, [w * (1 + 0.5 * (wide - 1)) for w in (0.004, 0.013, 0.016, 0.013, 0.003)], 5 if wide == 1 else 4, 0, sway=[0.8, 0.85, 0.9, 0.95, 1], shade=[0.75, 0.9, 0.95, 0.88, 0.75], dry=R.uniform(0.80, 1.0))
    return g


def hemp_bundles():
    """Cut hemp, stripped and tied, leaning on a wall whose face is at y = 0 to dry."""
    g = Geo()
    for i, x in enumerate((-0.92, -0.50, -0.02, 0.44, 0.90)):
        h, foot, tilt = R.uniform(1.55, 1.95), Vector((x, -0.52 + R.uniform(-0.05, 0.05), 0)), R.uniform(-0.18, 0.18)
        top = Vector((x + tilt, -0.13, h))
        tie, dry = foot.lerp(top, 0.62), R.uniform(0.45, 0.85)
        for j in range(17):
            o = spun(j * 2.4) * math.sqrt((j + 0.5) / 17)
            ends = [foot + o * 0.165 - UP * 0.02, tie + o * 0.085, top + Vector((o.x * 0.21, o.y * 0.09, R.uniform(-0.20, 0.10)))]
            tube(g, ends, [0.0140, 0.0120, 0.0050], 3, 2, shade=[0.62, 0.9, 1.0], dry=dry + R.gauss(0, 0.1))
        for z in (0.0, 0.025):
            tube(g, [tie + UP * z + Vector((math.cos(b) * 0.100, math.sin(b) * 0.100, 0)) for b in np.linspace(0, math.tau, 9)], [0.007] * 9, 3, 0, BARK["cedar"], 0.5, shade=[0.8] * 9)
        for j in range(3):  # leaves the stripping missed
            along = (UP * R.uniform(-0.9, 0.3) + spun(-math.pi / 2 + R.gauss(0, 0.8))).normalized()
            sprig_card(g, "hemp", top - UP * R.uniform(0.05, 0.35), along, Vector((0, -1, 0.2)), 0.42, 0.2, 0.8, 0.7, Vector((0, -1, 0.5)).normalized(), 1)
    return g


def bough(g, base, a, length, r, forks, band, rise=0.0):
    """A dead limb lying where it was left, its side branches snapped short."""
    p, pts, start = Vector(base), [], a
    for j in range(6):
        pts.append(p + UP * r * (1 - 0.6 * j / 5))
        a += R.gauss(0, 0.20)
        p = p + (spun(a) + UP * rise * (1 - j / 4)) * length / 5
        p.z = max(p.z, 0)
    rr = [r * (1 - 0.72 * j / 5) for j in range(6)]
    tube(g, pts, rr, 6 if r > 0.03 else 4, 0, BARK[band], 0.5, shade=[0.75, 0.95, 1, 1, 1, 1], cap=True)
    for i in range(forks):
        t = 0.6 + 3.9 * (i + 0.5) / forks
        k = int(t)
        q, side = pts[k].lerp(pts[k + 1], t - k), R.choice((-1, 1)) if i else 1
        d = spun(start + side * R.uniform(0.6, 1.1), R.uniform(0.0, 0.75))
        n = length * R.uniform(0.18, 0.34)
        tube(g, [q, q + d * n * 0.5 + UP * 0.02, q + d * n + spun(start) * n * 0.25], [rr[k + 1] * 0.75, rr[k + 1] * 0.5, rr[k + 1] * 0.22], 4, 0, BARK[band], 0.5, shade=[0.8, 1, 1], cap=True)


def driftwood():
    """What the last flood left: a willow limb, broken branches and a mat of dead reed."""
    g = Geo()
    bough(g, (-1.05, 0.10, 0), 0.05, 2.2, 0.062, 5, "smooth", 0.10)
    bough(g, (-0.55, -0.32, 0.03), 0.55, 1.5, 0.034, 4, "oak", 0.12)
    bough(g, (0.75, -0.38, 0), 2.6, 1.3, 0.026, 3, "smooth", 0.08)
    for i in range(9):
        bough(g, (R.uniform(-0.8, 0.6), R.uniform(-0.35, 0.30), 0.02 + 0.05 * R.random()), R.gauss(0.2, 0.5) + math.pi * (i % 2), R.uniform(0.35, 0.8), R.uniform(0.007, 0.014), 1, "oak", 0.1)
    for i in range(110):
        x = R.gauss(-0.1, 0.45)
        blade(g, (x, R.gauss(0.02, 0.14), 0.015 + 0.09 * R.random() * max(0, 1 - abs(x))), R.gauss(0.15, 0.45) + math.pi * (i % 2), R.uniform(0.25, 0.65), 0.012, 1.50, 0.12, 2, dry=R.uniform(0.6, 1.0), mat=1, shade=(0.55, 0.8), sway=0.0, tip_dry=0)
    return g


def fountain_grass():
    """Fountain grass: a tight dark-green tussock with black-purple bottle-brush heads."""
    g = Geo()
    for i in range(110):
        a, r = R.uniform(0, math.tau), 0.10 * math.sqrt(R.random())
        blade(g, spun(a) * r - UP * 0.02, a + R.gauss(0, 0.4), R.uniform(0.45, 0.78), 0.0105, 0.10 + 0.70 * R.random() * r / 0.10, R.uniform(0.8, 1.7), 4, dry=0.8 if i % 13 == 0 else 0.0, shade=(0.28, 0.85), sway=0.7, tip_dry=0.2)
    for i in range(14):
        a, h, lean = i * 2.4 + R.uniform(-0.3, 0.3), R.uniform(0.40, 0.62), R.uniform(0.08, 0.42)
        d = (spun(a) * math.sin(lean) + UP * math.cos(lean)).normalized()
        top = spun(a) * 0.05 + d * h
        tube(g, [spun(a) * 0.04, top], [0.0030, 0.0024], 3, 0, sway=[0, 0.7], shade=[0.5, 0.95], dry=0.35)
        up, length = (d + spun(a) * 0.18).normalized(), R.uniform(0.12, 0.18)
        at = [top + up * length * t for t in (0, 0.25, 0.75, 1)]
        tube(g, at, [0.003, 0.0120, 0.0110, 0.003], 5, 1, sway=[0.7, 0.75, 0.8, 0.85], shade=[0.8, 0.9, 1, 1], dry=0.7)
        k = len(g.c)
        for j in range(30):
            blade(g, top + up * length * (j + 0.5) / 30, j * 2.4, R.uniform(0.042, 0.062), 0.0075, lean + 0.65, -0.2, 1, dry=R.uniform(0.0, 0.8), mat=1, shade=(0.8, 1.1), sway=0.2, tip_dry=0)
        carried(g, k, 0.78)
    return g


def chestnut():
    """Japanese chestnut with its first spiny husks on the ground."""
    near, lod = crown_tree(["chestnut"], "oak", 7.6, 3.4, 1.9, 0.21, 10, 1.45, 1500, 27, lean=(0.25, -0.1), far=430, min_r=0.028, scale=1.25, wander=0.12, top=0.45, flat=0.75)
    for i in range(16):
        p, dry = spun(R.uniform(0, math.tau)) * R.uniform(0.7, 2.7) + UP * 0.028, R.uniform(0.35, 0.95)
        for j in range(26):
            d = spun(j * 2.4, math.asin(0.96 - 1.5 * (j + 0.5) / 26))
            blade(near, p, math.atan2(d.y, d.x), 0.040, 0.014, math.acos(d.z), 0, 1, dry=dry, mat=2, shade=(0.7, 1.05), sway=0, tip_dry=0)
    return near, lod


def stump_sprouting():
    """An evergreen oak felled with an axe: a chopped cone above the bark, and new shoots round the rim."""
    g = Geo()
    tube(g, [(0, 0, -0.15), (0, 0, 0.0), (0.005, 0, 0.12), (0.01, 0, 0.30), (0.012, 0, 0.37)], [0.34, 0.31, 0.235, 0.21, 0.205], 11, 0, BARK["oak"], 0.7, shade=[0.5, 0.6, 0.8, 0.95, 1])
    tube(g, [(0.012, 0, 0.365), (0.02, 0.01, 0.44), (0.04, 0.015, 0.515), (0.05, 0.02, 0.53)], [0.205, 0.145, 0.070, 0.030], 7, 2, shade=[0.62, 0.80, 0.92, 0.85], dry=0.85, cap=True)
    for i in range(6):
        a = i * 1.05 + R.uniform(-0.25, 0.25)
        tube(g, [spun(a) * 0.20 + UP * 0.10, spun(a) * 0.38 + UP * 0.02, spun(a + 0.15) * R.uniform(0.55, 0.75) - UP * 0.06], [0.075, 0.055, 0.02], 5, 0, BARK["oak"], 0.6, shade=[0.75, 0.75, 0.6])
    for i in range(10):
        a, h = i * 0.63 + R.uniform(-0.2, 0.2), R.uniform(0.45, 0.85)
        base = spun(a) * 0.215 + UP * R.uniform(0.18, 0.34)
        line = [base, base + spun(a) * 0.12 + UP * h * 0.45, base + spun(a) * 0.20 + UP * h]
        tube(g, line, [0.008, 0.006, 0.003], 3, 0, BARK["smooth"], 0.5, sway=[0, 0.12, 0.35], shade=[0.7, 0.9, 1])
        for j in range(5):
            t = 0.25 + 0.75 * j / 4
            p = line[0].lerp(line[1], t * 2) if t < 0.5 else line[1].lerp(line[2], t * 2 - 1)
            c = a + (j * 2.4 if j < 4 else 0)
            along = (spun(c) * (1.0 if j < 4 else 0.2) + UP * 0.8).normalized()
            normal = (spun(c) * 0.5 + spun(a) * 0.3 + UP * 0.7).normalized()
            sprig_card(g, "oak", p - along * 0.05, along, (UP + spun(c) * -0.2 + spun(c + 1.5) * 0.3).normalized() if j < 4 else spun(c), R.uniform(0.50, 0.70), 0.12 + 0.28 * t, 0.6 + 0.4 * t, 0, normal, 1, 0.15)
    return g


def stubble(w, d):
    """Cut rice stubble in rows, with straw dropped between them."""
    g, nx, ny = Geo(), int(w / 0.27), int(d / 0.27)
    for i in range(nx * ny):
        p = Vector(((i % nx + 0.5) * w / nx - w / 2 + R.gauss(0, 0.03), (i // nx + 0.5) * d / ny - d / 2 + R.gauss(0, 0.03), -0.02))
        for k in range(13):
            blade(g, p + spun(k * 2.4) * 0.036 * math.sqrt(k / 13), k * 2.4, R.uniform(0.09, 0.16), 0.0095, 0.03 + 0.30 * k / 13, 0, 2, dry=R.uniform(0.55, 1.0), shade=(0.45, 0.95), sway=0.05, tip_dry=0)
        if i % 4 == 0:  # green shoots from the cut base
            for k in range(4):
                blade(g, p, R.uniform(0, math.tau), R.uniform(0.14, 0.24), 0.009, 0.15, 0.6, 2, dry=0.05, shade=(0.6, 1), sway=0.2)
    for i in range(120):
        blade(g, (R.uniform(-w / 2, w / 2) * 0.95, R.uniform(-d / 2, d / 2) * 0.95, 0.012 + 0.02 * R.random()), R.uniform(0, math.tau), R.uniform(0.18, 0.45), 0.008, 1.50, 0.08, 2, dry=R.uniform(0.8, 1.0), shade=(0.7, 0.95), sway=0, tip_dry=0)
    return g


def bracken():
    """Bracken: single fronds from underground runners, each held out flat on its own stalk."""
    g = Geo()
    for i in range(13):
        p, a, h = spun(i * 2.4) * 0.75 * math.sqrt((i + 0.3) / 13), i * 2.4 + R.gauss(0, 0.7), R.uniform(0.34, 0.66)
        top = p + spun(a) * h * 0.22 + UP * h
        tube(g, [p - UP * 0.04, p + spun(a) * h * 0.05 + UP * h * 0.5, top], [0.0055, 0.0050, 0.0042], 3, 0, BARK["smooth"], 0.5, sway=[0, 0.12, 0.35], shade=[0.5, 0.8, 0.95])
        frond(g, "bracken", top - (spun(a) + UP) * 0.02, a, R.uniform(0.65, 0.95), R.uniform(0.7, 1.0), R.uniform(0.58, 0.85), 0.95, sway=0.35, foot=0.8)
    return g


def patrinia():
    """Yellow patrinia: a few thin, stiff stems with flat-topped yellow flower heads."""
    g, q = Geo(), LEAVES["patrinia"]
    for i in range(7):
        p, h, a = spun(i * 2.4) * 0.34 * math.sqrt(i / 7), R.uniform(0.80, 1.18), i * 1.7
        up = (UP + spun(i * 2.4) * R.uniform(0.02, 0.14)).normalized()
        for j in range(3):
            c = a + j * math.pi / 3
            sprig_card(g, "patrinia", p - UP * 0.03, up, spun(c), h / q["size"][1], 0.55, 1.0, 0, (UP * 1.2 + spun(c) * 0.4).normalized(), 1, 0.0, 0.9)
            g.c[-4:] = [(0.0 if k < 2 else 0.55, v[1], v[2], v[3]) for k, v in enumerate(g.c[-4:])]  # rooted at the foot
    return g


def sedge(tufts, blades):
    """Sedge at the waterline: arching tussocks with drooping brown spikes."""
    g, spots = Geo(), []
    for i in range(tufts):
        p = Vector((-0.62 + 1.24 * (i + 0.5) / tufts, R.uniform(-0.18, 0.18), 0))
        k = R.uniform(0.75, 1.1)
        for j in range(blades):
            a, r = R.uniform(0, math.tau), 0.09 * math.sqrt(R.random())
            q = r / 0.09
            blade(g, p + spun(a) * r - UP * 0.05, a + R.gauss(0, 0.4), k * R.uniform(0.50, 0.85), 0.0105, 0.05 + 0.45 * q * R.random(), R.uniform(0.9, 2.0), 4, dry=0.75 if j % 9 == 0 else max(0, R.gauss(0.06, 0.05)), shade=(0.30, 1.0), sway=0.7)
        for j in range(5):
            a = R.uniform(0, math.tau)
            top = blade(g, p, a, k * R.uniform(0.60, 0.80), 0.006, 0.15, 0.7, 3, dry=0.25, shade=(0.4, 1), sway=0.7)
            for m in range(3):
                q = top - spun(a) * 0.05 * m - UP * 0.02 * m
                tube(g, [q, q + spun(a) * 0.010 - UP * 0.025, q + spun(a) * 0.012 - UP * 0.055], [0.002, 0.005, 0.001], 3, 0, sway=[0.7] * 3, shade=[0.55] * 3, dry=0.85)
    return g


def arrowhead(plants):
    """Arrowhead standing in shallow, silted water: glossy arrow-shaped leaves on soft stalks. The origin is the mud."""
    g, q = Geo(), LEAVES["arrowhead"]
    for i in range(plants):
        p = spun(i * 2.4) * 0.55 * math.sqrt((i + 0.4) / plants)
        for j in range(5):
            a, h = i + j * 1.26 + R.uniform(-0.3, 0.3), R.uniform(0.26, 0.56)
            top = p + spun(a) * h * R.uniform(0.22, 0.42) + UP * h
            tube(g, [p - UP * 0.06, p.lerp(top, 0.55) + UP * 0.05, top], [0.006, 0.005, 0.0035], 3, 0, sway=[0, 0.25, 0.5], shade=[0.5, 0.8, 1], dry=0.12)
            along = (spun(a) * 0.8 + UP * R.uniform(0.25, 0.75)).normalized()
            face = (UP * 0.8 - spun(a) * along.z).normalized()
            k = R.uniform(0.85, 1.35)
            sprig_card(g, "arrowhead", top - along * 0.125 * k, along, face, k, 0.5, R.uniform(0.85, 1.05), 0, (face + UP * 0.5).normalized(), 1, 0.05)
    return g


def rice(w, d):
    """Ripening rice, planted by hand: uneven tufts bowed over with grain, one patch blown flat."""
    g = Geo()
    nx, ny = int(w / 0.27), int(d / 0.27)
    for i in range(nx):
        for j in range(ny):
            p = Vector(((i + 0.5) * w / nx - w / 2 + R.gauss(0, 0.03), (j + 0.5) * d / ny - d / 2 + R.gauss(0, 0.03), -0.02))
            ripe, fallen = min(1, max(0.25, 0.62 + 0.3 * math.sin(p.x * 2.1) * math.cos(p.y * 2.7) + R.gauss(0, 0.1))), (p - Vector((w * 0.28, d * 0.2, 0))).length < 0.42
            for k in range(11):
                a = R.gauss(0.6, 0.5) if fallen else R.uniform(0, math.tau)
                blade(g, p + spun(k * 2.4) * 0.025, a, R.uniform(0.55, 0.95), 0.017, 0.8 if fallen else R.uniform(0.05, 0.35), R.uniform(0.7, 1.4), 4, dry=max(0, ripe - 0.22 + R.gauss(0, 0.1)), shade=(0.4, 1), sway=0.7, tip_dry=0.3)
            for k in range(4):
                a, h = (R.gauss(0.6, 0.4) if fallen else R.uniform(0, math.tau)), R.uniform(0.70, 0.98)
                tip = blade(g, p, a, h, 0.005, 0.7 if fallen else 0.12, 0.7, 3, dry=ripe * 0.7, shade=(0.45, 0.95), sway=0.7)
                blade(g, tip, a, 0.19, 0.030, 1.2, 1.5, 3, dry=0.55 + 0.4 * ripe, shade=(0.80, 0.92), sway=0.9, tip_dry=0)
                g.c[-7:] = [(0.7, q[1], q[2], q[3]) for q in g.c[-7:]]
    return g


def stone(g, at, size, seed, tris, cuts=9, rounded=0.0, sink=0.12, moss=1.0, turn=0.0):
    """One stone: a ball sliced by random planes (weathered blocks) or left smooth (`rounded`, river-worn), then roughened."""
    rng = np.random.default_rng(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4 if tris > 150 else 3, radius=1.0)
    v = np.array([q.co for q in bm.verts])
    for _ in range(cuts):
        d = rng.normal(size=3)
        d[2] *= 0.7
        d /= np.linalg.norm(d)
        over = v @ d - rng.uniform(0.62, 0.92)
        v -= np.clip(over, 0, None)[:, None] * d * (1 - rounded)
    for f, k in ((1.7, 0.10), (4.0, 0.035)):
        ph, w = rng.uniform(0, 6.28, 3), rng.normal(size=(3, 3))
        v *= 1 + k * (1 - 0.6 * rounded) * np.sin(v @ w.T * f + ph).mean(1, keepdims=True) * 1.7
    v *= np.array(size) / 2 / np.abs(v).max(0)
    for q, co in zip(bm.verts, v):
        q.co = co
    me = bpy.data.meshes.new("stone")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("stone", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.modifiers.new("d", "DECIMATE").ratio = min(1, tris / len(me.polygons))
    done = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    lift = size[2] * (0.5 - sink)
    rnd = R.random()
    vs = [turned(q.co, "Z", turn) + Vector(at) + UP * lift for q in done.vertices]
    nor = [turned(q.normal, "Z", turn) for q in done.vertices]
    foot = [min(1, max(0, (q.z - at[2]) / (0.25 * size[2] + 0.03))) for q in vs]
    g.add(vs, [tuple(f.vertices) for f in done.polygons], [(0, 0)] * len(vs), [(moss, (0.55 + 0.45 * f) * (0.75 + 0.25 * max(0, n.z + 0.4)), rnd, 0) for f, n in zip(foot, nor)], nor, 0)
    bpy.data.objects.remove(ob)


def boulders(parts):
    g = Geo()
    for k, (at, size, tris, turn) in enumerate(parts):
        stone(g, at, size, R.randrange(9999), tris, turn=turn)
    return g


def cobbles(n, radius, lo, hi, seed, tris=36):
    """A patch of river-worn stones: big ones first, small ones filling the gaps, none on top of another."""
    g, put = Geo(), []
    sizes = sorted((lo + (hi - lo) * R.random() ** 2.2 for _ in range(n)), reverse=True)
    for s in sizes:
        for _ in range(60):
            a, r = R.uniform(0, math.tau), radius * math.sqrt(R.random())
            p = (math.cos(a) * r, math.sin(a) * r)
            if all(math.dist(p, q) > (s + t) * 0.43 for q, t in put):
                put.append((p, s))
                stone(g, (p[0], p[1], 0), (s * R.uniform(0.9, 1.2), s * R.uniform(0.65, 0.9), s * R.uniform(0.42, 0.62)), R.randrange(9999), tris if s < hi * 0.6 else tris * 2,
                      cuts=4, rounded=0.7, sink=0.30, moss=0.25, turn=R.uniform(0, 3))
                break
    return g


def litter_straw():
    """Thatch straw the wind pulled off a roof: a trodden mat with single stalks round it.
    (A width below 0 turns a blade that lies flat face up.)"""
    g = Geo()
    for i in range(170):
        near = i % 3
        x, y = (R.gauss(-0.2, 0.22), R.gauss(0.05, 0.13)) if near else (R.gauss(0.05, 0.50), R.gauss(0, 0.34))
        blade(g, (x, y, 0.008 + (0.030 * R.random() if near else 0)), R.gauss(0.3, 0.75) + math.pi * (i % 2), R.uniform(0.14, 0.42), -0.013, 1.52, 0.10, 2, dry=R.uniform(0.65, 1.0), shade=(0.42, 0.70), sway=0, tip_dry=0)
    return g


def litter_wood():
    """By a chopping place: split billets nobody stacked, pale chips, bits of brushwood."""
    g = Geo()
    for x, y, a, n, r in ((-0.30, 0.12, 0.35, 0.62, 0.055), (0.10, -0.16, 1.15, 0.52, 0.048), (0.42, 0.24, 2.7, 0.40, 0.042)):
        d = spun(a) * n / 2
        p = Vector((x, y, r * 0.55))
        tube(g, [p - d, p, p + d], [r, r * 1.04, r * 0.96], 5, 0, BARK["oak"], 0.5, shade=[0.8, 0.95, 0.85], cap=True)
    for i in range(6):
        bough(g, (R.uniform(-0.6, 0.6), R.uniform(-0.4, 0.4), 0), R.uniform(0, math.tau), R.uniform(0.25, 0.55), R.uniform(0.006, 0.012), 1, "smooth", 0.04)
    for i in range(95):
        a, r = R.uniform(0, math.tau), 0.62 * R.random() ** 0.7
        blade(g, spun(a) * r + UP * (0.008 + 0.012 * R.random()), R.uniform(0, math.tau), R.uniform(0.04, 0.12), -R.uniform(0.018, 0.034), R.uniform(1.38, 1.54), 0, 1, dry=R.uniform(0.75, 1.0), mat=1, shade=(0.8, 1.05), sway=0, tip_dry=0)
    return g


def sherd(g, at, size, turn, tip, seed):
    """A broken piece of a pot wall: a bent, ragged plate 8 mm thick."""
    rng, n = np.random.default_rng(seed), 7
    rim = [spun(math.tau * (k + rng.uniform(-0.3, 0.3)) / n) * size / 2 * rng.uniform(0.65, 1.1) for k in range(n)]
    face = [Vector((0, 0, 0))] + rim
    top = [Vector((q.x, q.y, 0.010 + size * 0.16 - q.x * q.x * 1.3 / size)) for q in face]
    vs = top + [q - UP * 0.009 for q in top]
    put = lambda q: turned(turned(q, "X", tip), "Z", turn)
    out = [put(Vector((q.x * 2.4 / size, 0, 1)).normalized()) for q in face]
    side = [put(Vector((q.x, q.y, 0.0)).normalized()) for q in rim]
    shade = [0.95] + [0.85] * n
    g.add([put(q) + Vector(at) for q in vs], [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] + [(n + 1, n + 2 + (k + 1) % n, n + 2 + k) for k in range(n)], [(0, 0)] * len(vs),
          [(0, s, (seed * 0.37) % 1, 0) for s in shade] + [(0, 0.55, (seed * 0.37) % 1, 0)] * (n + 1), out + [-q for q in out], 0)
    g.add([put(q) + Vector(at) for q in vs[1:n + 1] + vs[n + 2:]], [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)], [(0, 0)] * (2 * n), [(0, 0.7, (seed * 0.37) % 1, 0)] * (2 * n), side * 2, 0)


def litter_sherds():
    """A cooking pot broken and kicked aside: thin orange-buff sherds, a few stones among them."""
    g = Geo()
    for i in range(17):
        a, r = R.uniform(0, math.tau), 0.55 * math.sqrt(R.random())
        sherd(g, spun(a) * r - UP * 0.004, R.uniform(0.06, 0.17), R.uniform(0, math.tau), R.uniform(-0.25, 0.25) + math.pi * (i % 3 == 0), 7 + i)
    for i in range(6):
        a, s = R.uniform(0, math.tau), R.uniform(0.04, 0.09)
        k = len(g.f)
        stone(g, spun(a) * R.uniform(0.2, 0.75), (s, s * 0.8, s * 0.6), R.randrange(9999), 24, cuts=4, rounded=0.5, sink=0.35, moss=0.1)
        g.m[k:] = [1] * (len(g.f) - k)
    return g


def litter_stones():
    """Stones washed out of the clay: a loose string of them, half sunk, the size of a fist or two."""
    g = Geo()
    for i in range(19):
        s = 0.045 + 0.13 * R.random() ** 2.4
        stone(g, (R.uniform(-1.0, 1.0), R.gauss(0, 0.17), 0), (s * R.uniform(0.9, 1.2), s * R.uniform(0.7, 0.95), s * R.uniform(0.5, 0.7)), R.randrange(9999), 30 if s < 0.1 else 60, cuts=5, rounded=0.6, sink=0.38, moss=0.15, turn=R.uniform(0, 3))
    return g


def litter_twigs():
    """What drops from a tree or a brush fence in early autumn: twigs and the first brown leaves."""
    g = Geo()
    for i in range(11):
        a, r = R.uniform(0, math.tau), 0.75 * math.sqrt(R.random())
        bough(g, spun(a) * r, R.uniform(0, math.tau), R.uniform(0.25, 0.70), R.uniform(0.005, 0.011), 2, "smooth", 0.05)
    for i in range(66):
        a, r = R.uniform(0, math.tau), 0.95 * R.random() ** 0.6
        blade(g, spun(a) * r + UP * 0.006, R.uniform(0, math.tau), R.uniform(0.06, 0.11), -R.uniform(0.028, 0.045), R.uniform(1.35, 1.52), R.uniform(-0.3, 0.3), 2, dry=R.uniform(0.35, 1.0), mat=1, shade=(0.45, 0.75), sway=0, tip_dry=0.3)
    return g


def hills(cols=420, seed=71):
    """The basin's rim, looks only: the wooded eastern hills with a cone-shaped holy mountain, low blue ridges elsewhere, and the
    plain up to them. Centre of the city at the origin; east is +X. Dryness carries the haze of distance."""
    g, rng = Geo(), np.random.default_rng(seed)
    grid = rng.random((64, 512))

    def noise(cells, v):  # `cells` round the circle: a whole number, so the last joins the first
        u = turn * cells
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        f, k = u - i, v - j
        f, k = f * f * (3 - 2 * f), k * k * (3 - 2 * k)
        a, b, c, d = grid[j % 64, i % cells], grid[j % 64, (i + 1) % cells], grid[(j + 1) % 64, i % cells], grid[(j + 1) % 64, (i + 1) % cells]
        return (a + (b - a) * f) * (1 - k) + (c + (d - c) * f) * k
    th = np.linspace(0, math.tau, cols + 1)[None, :]
    rad = np.concatenate([[258, 420, 640, 880], np.linspace(960, 1500, 17)])[:, None]
    x, y = rad * np.cos(th), rad * np.sin(th)
    turn = th / math.tau
    east = np.exp(-(np.angle(np.exp(1j * th)) / 1.05) ** 4)
    rise = np.clip((rad - 900) / 420, 0, 1)
    rise = rise * rise * (3 - 2 * rise)
    ridge = (0.66 + 0.34 * noise(23, rad / 420)) * (0.90 + 0.16 * noise(73, rad / 200))  # old, rounded hills
    z = rise * ridge * (48 + 150 * east)
    peak = np.hypot(x - 1085, y + 330)
    z = np.maximum(z, 262 * np.exp(-(peak / 250) ** 1.5))
    wood = np.clip(z / 14, 0, 1)
    bump = noise(159, rad / 62 + 7)  # clumps of crowns, about 40 m
    z = z + wood * bump * 11 - 4.6 * (rad < 900)
    z[-1] -= 60
    assert np.allclose(z[:, 0], z[:, -1], atol=0.01), "the hills have a step where the circle closes"
    n, m = z.shape
    p = np.stack([np.broadcast_to(x, z.shape), np.broadcast_to(y, z.shape), z], -1)
    du, dv = np.roll(p[:, :-1], -1, 1) - np.roll(p[:, :-1], 1, 1), np.gradient(p, axis=0)
    nor = np.cross(dv[:, :-1], du)
    nor /= np.linalg.norm(nor, axis=-1, keepdims=True)
    nor = nor * np.sign(nor[..., 2:] + 1e-9) + np.array([0, 0, 0.9])  # treetops catch light from every side, so slopes shade softly
    nor /= np.linalg.norm(nor, axis=-1, keepdims=True)
    nor = np.concatenate([nor, nor[:, :1]], 1)
    haze = np.clip(0.18 + (rad - 300) / 2300 + 0.25 * (1 - east) * (rad > 900), 0, 0.85) * np.ones_like(z)
    shade = np.where(wood > 0.3, 0.60 + 0.34 * bump + 0.18 * noise(410, rad / 30), 1.45 + 0.35 * noise(341, rad / 40))
    cols4 = np.stack([np.zeros_like(z), shade / 2, noise(171, rad / 90), haze], -1)  # shade is halved to fit 0-1; the material doubles it
    faces = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]
    g.add(p.reshape(-1, 3), [f[::-1] for f in faces], [(0, 0)] * (n * m), cols4.reshape(-1, 4), nor.reshape(-1, 3), 0)
    return g


def pair(near, far):
    return near, far


# name: (builder, seed, height range, most triangles near, most triangles far)


# materials come after the seed when they aren't bark + leaves
PIECES = {
    # trees: few and single in the city, more on the hills
    "oak_large": (lambda: crown_tree(["oak"], "oak", 9.6, 3.9, 2.3, 0.27, 10, 1.75, 1850, 3, far=520, min_r=0.030), 3, (8.8, 10.6), 10000, 1500),
    "hackberry": (lambda: crown_tree(["hackberry"], "smooth", 8.2, 4.8, 2.4, 0.30, 12, 1.65, 1880, 12, flat=0.62, far=520, min_r=0.030, top=0.35, scale=1.35, wander=0.16), 12, (7.2, 9.4), 10000, 1500),
    "willow_bank": (lambda: crown_tree(["willow"], "oak", 5.6, 3.0, 1.3, 0.19, 9, 1.35, 1500, 14, lean=(0.9, 0.2), far=430, min_r=0.022, wander=0.12, step=0.28, reach=2.2, kill=0.5, points=600), 14, (4.8, 6.6), 8000, 1300),
    "peach": (lambda: crown_tree(["peach"], "smooth", 3.7, 1.9, 0.85, 0.085, 7, 0.85, 620, 18, lean=(0.15, 0.1), far=190, min_r=0.012, tip=0.007, step=0.18, reach=1.4, kill=0.33, points=420, scale=1.0, wander=0.14, top=0.4), 18, (3.1, 4.4), 4500, 700),
    "camellia": (lambda: crown_tree(["camellia"], "smooth", 3.4, 1.25, 0.45, 0.085, 7, 0.85, 900, 22, flat=1.0, far=260, min_r=0.012, tip=0.007, step=0.18, reach=1.4, kill=0.33, points=420, scale=1.05, top=0.6), 22, (2.9, 4.0), 5000, 900),
    "cedar_tall": (lambda: pair(cedar(14.5, 2.1, 2.4, 0.26, 155, 5), cedar(14.5, 2.1, 2.4, 0.26, 105, 5, True)), 5, (14.0, 15.5), 10000, 1500),
    "willow_many": (lambda: crown_tree(["willow"], "oak", 5.0, 2.7, 1.5, 0.12, 9, 1.15, 1250, 24, far=380, min_r=0.020, wander=0.12, step=0.26, reach=2.2, kill=0.5, points=560, trunks=6, splay=0.95), 24, (4.2, 6.0), 8500, 1500),
    "wild_mulberry": (lambda: crown_tree(["wild_mulberry"], "smooth", 4.9, 2.1, 1.25, 0.105, 8, 1.0, 780, 26, lean=(-0.3, 0.15), far=215, min_r=0.014, tip=0.008, step=0.2, reach=1.6, kill=0.36, points=460, scale=1.05, wander=0.13, top=0.45), 26, (4.2, 5.7), 5500, 800, [WOOD, LEAF2]),
    "chestnut": (chestnut, 27, (6.8, 8.6), 10000, 1500, [WOOD, LEAF2, BLADE]),
    # bushes, hedges, thickets
    "paper_mulberry": (lambda: stems(["mulberry"], 9, 2.6, 0.85, 200, base=0.16, bow=0.25, first=0.22, scale=1.0, thick=0.017, up=0.35, far=60, foot=0.5), 41, (2.2, 3.1), 1500, 200),
    "deutzia_hedge": (lambda: stems(["deutzia"], 24, 1.55, 0.85, 420, base=0.35, bow=0.7, first=0.12, scale=1.1, thick=0.010, up=0.5, far=110), 42, (1.2, 1.9), 2700, 400),
    "bush_clover": (lambda: stems(["hagi"], 20, 1.35, 0.80, 300, base=0.16, bow=0.9, first=0.25, scale=1.0, thick=0.006, up=0.6, far=80), 43, (1.0, 1.7), 2000, 300),
    "dwarf_bamboo": (lambda: stems(["sasa"], 60, 0.72, 0.12, 230, base=0.85, bow=0.2, first=0.35, scale=0.72, thick=0.004, up=0.62, far=60, flat=1.0, sway=0.6, foot=0.35), 44, (0.6, 1.1), 3200, 300),
    "river_bamboo": (lambda: stems(["sasa"], 34, 3.5, 0.75, 420, base=0.62, bow=0.55, first=0.30, scale=1.15, thick=0.011, up=0.45, far=110, flat=0.6, foot=0.4), 45, (3.0, 4.2), 3000, 400),
    # grass and weeds
    "susuki": (lambda: (susuki(105, 9, 1.45, 7), None), 7, (1.5, 2.3), 2400, 0, [BLADE]),
    "reeds": (lambda: (reeds(40, 2.2, 1.5, 0.9), None), 51, (1.9, 2.8), 3600, 0, [BLADE]),
    "cattails": (lambda: (cattails(11, 1.55, 6, 4), None), 52, (1.3, 2.2), 1800, 0, [BLADE]),
    "cogon_grass": (lambda: (carpet(620, 1.8, 1.3, 0.22, 0.46, 0.015, 0.30, 0.45, segs=2, dry=0.04, tip=0.75), None), 53, (0.3, 0.5), 1900, 0, ["scenery_blade_red"]),
    "short_grass": (lambda: (carpet(640, 1.7, 1.2, 0.11, 0.27, 0.013, 0.60, 0.7, segs=2, dry=0.10, tip=0.35, tufts=42, dead=0.14), None), 54, (0.1, 0.3), 2000, 0, [BLADE]),
    "lane_weeds": (lambda: (lane_weeds(), None), 55, (0.1, 0.3), 2500, 0, [BLADE]),
    "mugwort": (lambda: stems(["mugwort"], 16, 0.98, 0.22, 95, base=0.40, bow=0.15, first=0.10, scale=1.0, thick=0.004, up=0.75, flat=0.4, sway=0.7), 56, (0.8, 1.5), 900, 0),
    "knotweed": (lambda: stems(["knotweed"], 26, 0.30, 0.42, 90, base=0.34, bow=0.6, first=0.15, scale=0.9, thick=0.002, up=0.6, wood=0, sway=0.35, foot=0.5), 57, (0.25, 0.7), 500, 0),
    "fern": (lambda: (ferns("fern", 8, 0.62, 1.15), None), 58, (0.25, 0.7), 400, 0),
    "rice_patch": (lambda: (rice(2.0, 2.0), None), 59, (0.6, 1.05), 8500, 0, [BLADE]),
    "cocklebur": (lambda: stems(["cocklebur"], 8, 0.62, 0.30, 64, base=0.38, bow=0.35, first=0.12, scale=0.85, thick=0.006, up=0.5, sway=0.6), 81, (0.6, 1.1), 700, 0, [WOOD, LEAF2]),
    "wild_lettuce": (lambda: (wild_lettuce(), None), 82, (1.3, 2.0), 900, 0, [WOOD, LEAF2]),
    "goosefoot": (lambda: stems(["goosefoot"], 12, 0.80, 0.24, 96, base=0.42, bow=0.2, first=0.14, scale=0.95, thick=0.005, up=0.7, flat=0.3, sway=0.6), 83, (0.7, 1.4), 800, 0, [WOOD, LEAF2]),
    "sedge": (lambda: (sedge(4, 62), None), 84, (0.4, 0.95), 2800, 0, [BLADE]),
    "arrowhead": (lambda: (arrowhead(8), None), 85, (0.4, 0.95), 700, 0, [BLADE, LEAF2]),
    "fountain_grass": (lambda: (fountain_grass(), None), 92, (0.5, 1.0), 2000, 0, [BLADE, DARK]),
    "bracken": (lambda: (bracken(), None), 93, (0.6, 1.3), 500, 0, [WOOD, LEAF2]),
    "patrinia": (lambda: (patrinia(), None), 94, (0.8, 1.3), 100, 0, [WOOD, LEAF2]),
    "stubble": (lambda: (stubble(1.9, 1.9), None), 95, (0.12, 0.3), 3000, 0, [BLADE]),
    # wood on the ground
    "driftwood": (lambda: (driftwood(), None), 96, (0.2, 0.9), 1700, 0, [WOOD, BLADE]),
    # litter, so the ground looks lived on
    "litter_straw": (lambda: (litter_straw(), None), 110, (0.02, 0.15), 1000, 0, [BLADE]),
    "litter_wood": (lambda: (litter_wood(), None), 111, (0.05, 0.25), 900, 0, [WOOD, BLADE]),
    "litter_sherds": (lambda: (litter_sherds(), None), 112, (0.02, 0.15), 700, 0, ["scenery_sherd", ROCK]),
    "litter_stones": (lambda: (litter_stones(), None), 113, (0.02, 0.15), 1000, 0, [ROCK]),
    "litter_twigs": (lambda: (litter_twigs(), None), 114, (0.02, 0.25), 1100, 0, [WOOD, BLADE]),
    "stump_sprouting": (lambda: (stump_sprouting(), None), 97, (0.8, 1.6), 900, 0, [WOOD, LEAF, BLADE]),
    # house plots
    "gourd_fence": (lambda: (gourd_fence(), None), 91, (1.3, 2.1), 1600, 0, [WOOD, LEAF2, BLADE]),
    "millet_plot": (lambda: pair(millet(68), millet(20, 2.4)), 98, (0.95, 1.5), 5500, 1200, [BLADE]),
    "hemp_bundles": (lambda: (hemp_bundles(), None), 99, (1.5, 2.2), 1600, 0, [WOOD, LEAF2, BLADE]),
    "hemp_plants": (lambda: stems(["hemp"], 5, 1.95, 0.22, 76, base=0.42, bow=0.12, first=0.24, scale=0.85, thick=0.010, up=0.42, flat=0.5, far=24), 100, (1.8, 2.5), 700, 100, [WOOD, LEAF2]),
    "melon_vine": (lambda: (ground_vine("melon", 9, 1.25, 0.72, 0.21, (5, 0.045, (0.8, 1.0, 1.0, 0.8), 2.7, 0.62), 86), None), 86, (0.08, 0.35), 900, 0, [WOOD, LEAF2, BLADE]),
    "brush_fence": (lambda: brush_fence(False), 87, (1.4, 2.0), 2700, 300, [WOOD, LEAF2]),
    "brush_fence_fallen": (lambda: brush_fence(True), 88, (0.6, 1.5), 2700, 300, [WOOD, LEAF2]),
    # vines
    "hop_fence": (lambda: (blanket("hop", 260, 3.6, 2.5, 0.35, 0.75, 61, wall=True), None), 61, (1.8, 3.0), 1200, 0),
    "hop_mound": (lambda: (blanket("hop", 230, 2.6, 0.62, 1.9, 0.75, 62), None), 62, (0.4, 1.1), 1100, 0),
    "kudzu_mound": (lambda: (blanket("kudzu", 260, 3.4, 1.10, 2.6, 0.95, 63), None), 63, (0.8, 1.7), 1200, 0),
    "basin_hills": (lambda: (hills(), None), 71, (200, 340), 18000, 0, ["scenery_hills"]),
    # stone
    "boulder_large": (lambda: (boulders([((0, 0, -0.42), (1.9, 1.45, 1.6), 420, 0.3)]), None), 31, (0.7, 1.4), 500, 0, [ROCK]),
    "rock_group": (lambda: (boulders([((0, 0, -0.12), (0.95, 0.75, 0.75), 260, 0.4), ((0.72, -0.22, -0.05), (0.55, 0.48, 0.36), 140, 1.9), ((-0.42, -0.50, -0.04), (0.42, 0.34, 0.24), 110, 0.9),
                                      ((0.30, 0.52, -0.03), (0.36, 0.30, 0.22), 90, 2.5)]), None), 32, (0.4, 0.75), 700, 0, [ROCK]),
    "cobbles": (lambda: (cobbles(42, 0.95, 0.07, 0.34, 33), None), 33, (0.05, 0.2), 2400, 0, [ROCK]),
}


def textured():
    """Preview only: the leaf sheet on the leaf material, plain colours on the rest."""
    for m in bpy.data.materials:
        m.use_nodes = True
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Roughness"].default_value = 0.8
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Color"
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(vc.outputs[0], sep.inputs[0])
        mul = nt.nodes.new("ShaderNodeVectorMath")
        mul.operation = "SCALE"
        nt.links.new(sep.outputs[1], mul.inputs["Scale"])
        nt.links.new(mul.outputs[0], b.inputs["Base Color"])
        if m.name in (LEAF, LEAF2):
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(os.path.join(kit.OUT, "textures", "T_scenery_leaves%s_albedo.png" % ("2" if m.name == LEAF2 else "")))
            nt.links.new(t.outputs[0], mul.inputs[0])
            nt.links.new(t.outputs[1], b.inputs["Alpha"])
        elif m.name.startswith(BLADE):
            mix = nt.nodes.new("ShaderNodeMixRGB")
            mix.inputs[1].default_value, mix.inputs[2].default_value = (0.13, 0.17, 0.045, 1), (0.52, 0.42, 0.24, 1)
            nt.links.new(vc.outputs[1], mix.inputs[0])
            nt.links.new(mix.outputs[0], mul.inputs[0])
        else:
            mul.inputs[0].default_value = (0.13, 0.10, 0.075)


def preview(name, obs, height):
    sc = bpy.context.scene
    textured()
    sc.camera = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(sc.camera)
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.rotation_euler = 4, (math.radians(48), 0, math.radians(35))
    sc.collection.objects.link(sun)
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.5, 0.6, 0.75, 1)
    bpy.ops.mesh.primitive_plane_add(size=200)
    far = max(height * 1.5, 1.2)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=1.7, location=(-max(0.9, height * 0.28), -0.6, 0.85))
    if len(obs) > 1:
        obs[1].location.x = height * 0.85
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.transparent_max_bounces = 32, False, 24
    sc.view_settings.view_transform = "Standard"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    try:
        prefs.compute_device_type = "OPTIX"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        sc.cycles.device = "GPU"
    except TypeError:
        pass
    sc.camera.location = (height * (0.42 if len(obs) > 1 else 0), -far * 1.15, max(1.6, height * 0.42))
    sc.camera.rotation_euler = (Vector((height * (0.42 if len(obs) > 1 else 0), 0, height * 0.5)) - sc.camera.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera.data.lens = 26
    sc.render.resolution_x, sc.render.resolution_y = 1200, 900
    sc.render.filepath = os.path.join(kit.CACHE, "previews", name + ".png")
    bpy.ops.render.render(write_still=True)


def main():
    names = [a for a in ARGS if a in PIECES] or (list(PIECES) if "all" in ARGS else sys.exit("name a piece: " + ", ".join(PIECES)))
    fails = []
    for name in names:
        make, seed, (lo, hi), most, most_far, *mats = PIECES[name]
        kit.reset(seed)
        near, far = make()
        mats = mats[0] if mats else [WOOD, LEAF]
        obs = [near.build("SM_" + name, mats)]
        low = min(q[2] for q in near.v)
        for what, good in (("triangles %d of %d" % (near.tris(), most), near.tris() <= most), ("height %.2f m" % near.top(), lo <= near.top() <= hi), ("foot at %.2f m" % low, -0.75 <= low <= 0.06 or name == "basin_hills")):
            print("SCENERY check %s %s: %s" % ("ok  " if good else "FAIL", name, what))
            fails += [] if good else [name + " " + what]
        if far:
            obs.append(far.build("SM_%s_far" % name, mats))
            good = far.tris() <= most_far
            print("SCENERY check %s %s far: triangles %d of %d" % ("ok  " if good else "FAIL", name, far.tris(), most_far))
            fails += [] if good else [name + " far triangles"]
        kit.export(obs, "SM_" + name)
        if "preview" in ARGS:
            preview(name, obs, near.top())
    if fails:
        sys.exit("SCENERY checks failed: %s" % fails)


main()
