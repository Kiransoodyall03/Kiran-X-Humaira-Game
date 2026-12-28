"""Builds the Common ring's flower patches (docs/design/city/COMMON_RING_DRESSING.md, study 2 B): one colour per place.

    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/scenery/_build/flowers.py <piece ...|all>

Writes models/SM_<piece>.glb with a near and a _far mesh. Needs leaves.py to have drawn leaves3. Godot +z (Blender -y) is the
side that faces out: wall_asters starts at the wall, eave_flowers hangs from the eave edge.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pieces import *

LEAF3, LILY = "scenery_leaf3", "scenery_lily"
OUTWARD = Vector((0, -1, 0))


def mass(g, kind, n, w, d, top, size, middle=(0, 0), lean=0.8, push=0.0, mat=0, bend=0.10, sway=0.35, faces=0.55):
    """Sprigs whose tips make one rounded surface, top(u, v) high, so the flowers lie on the outside and the leaves inside."""
    for k in range(n):
        a, r = k * 2.39996 + R.uniform(-0.25, 0.25), math.sqrt((k + 0.5) / n)
        u, v = math.cos(a) * r, math.sin(a) * r
        out = Vector((u, v, 0)) + OUTWARD * push
        tall = top(u, v) * R.uniform(0.80, 1.05)
        along = (UP + out * lean + Vector((R.gauss(0, 0.16), R.gauss(0, 0.16), 0))).normalized()
        s = size * R.uniform(0.85, 1.15)
        s = min(s, (tall + 0.04) / (along.z * LEAVES[kind]["size"][1]))
        base = Vector((middle[0] + u * w / 2, middle[1] + v * d / 2, tall)) - along * s * LEAVES[kind]["size"][1]
        normal = (UP * 0.8 + out * 0.7).normalized()
        face = (normal * 0.7 + spun(R.uniform(0, math.tau)) * faces).normalized()
        sprig_card(g, kind, base, along, face, s, sway, 0.62 + 0.38 * min(1, tall / 0.36), 0, normal, mat, bend)
    g.v = [(x, y, max(z, -0.045)) for x, y, z in g.v]


def grass(g, base, a, length, width, lean, droop, dead, sway):
    """A blade coloured from the leaf sheet: a second material costs a draw call, and its vertex colours are lost in the .glb."""
    at, q = len(g.uv), LEAVES["straw" if R.random() < dead else "grass"]["rect"]
    blade(g, base, a, length, width, lean, droop, 3, shade=(0.45, 1.0), sway=sway, tip_dry=0)
    g.uv[at:] = [((q[0] + q[2]) / 2, q[1] + (q[3] - q[1]) * (0.02 + 0.96 * t)) for _, t in g.uv[at:]]


def tuft(g, p, n, length, width, lean, droop, toward=None, sway=0.5):
    for _ in range(n):
        a = R.uniform(0, math.tau) if toward is None else toward + R.gauss(0, 0.6)
        grass(g, Vector(p) + spun(R.uniform(0, math.tau)) * 0.11 * R.random() - UP * 0.03, a, length * R.uniform(0.6, 1.0), width, lean * R.uniform(0.3, 1.2), droop * R.uniform(0.6, 1.3), 0.25, sway)


def ditch_buckwheat():
    """Froth along a ditch: densest and highest in the middle, thinning to single sprigs at both ends."""
    top = lambda u, v: 0.50 * (1 - 0.62 * abs(u) ** 2.2) * (1 - 0.45 * v * v) * (0.88 + 0.16 * math.sin(u * 7 + v * 3))
    near, far = Geo(), Geo()
    mass(near, "buckwheat", 125, 1.62, 0.84, top, 0.80)
    for x, y in ((-0.72, 0.1), (0.70, -0.12), (0.45, 0.3), (-0.4, -0.32)):
        tuft(near, (x, y, 0), 10, 0.42, 0.015, 0.4, 1.1)
    mass(far, "buckwheat", 45, 1.45, 0.72, top, 1.15, bend=0)
    return near, far


def wall_asters():
    """Asters crowding a wall foot and leaning out for the light, one end taller."""
    top = lambda u, v: (0.45 + 0.16 * u) * (1 - 0.35 * abs(u) ** 3) * (0.78 + 0.24 * v)
    near, far = Geo(), Geo()
    mass(near, "aster", 75, 1.20, 0.46, top, 0.80, (0, -0.32), 0.55, 0.45)
    for x, y in ((-0.58, -0.25), (-0.2, -0.45), (0.25, -0.40), (0.55, -0.2)):
        tuft(near, (x, y, 0), 10, 0.46, 0.015, 0.35, 1.1, toward=-math.pi / 2)
    mass(far, "aster", 30, 1.12, 0.42, top, 1.12, (0, -0.32), 0.55, 0.45, bend=0)
    return near, far


def spider_lily():
    """Bare stems, each with one crown of curled crimson petals and stamens reaching past them; no leaves at this season."""
    near, far = Geo(), Geo()
    spots = []
    for (cx, cy), n, spread in (((-0.80, 0.08), 12, 0.32), ((0.12, -0.16), 9, 0.26), ((0.92, 0.14), 7, 0.22)):
        for _ in range(n):
            p = max((Vector((cx + R.gauss(0, spread * 0.6), max(-0.42, min(0.42, cy + R.gauss(0, spread * 0.6))), 0)) for _ in range(12)), key=lambda q: min([(q - s).length for s in spots] + [0.13]))
            spots.append(p)
    for i, p in enumerate(spots):
        a, h = R.uniform(0, math.tau), R.uniform(0.31, 0.43)
        head = p + spun(a) * R.uniform(0.01, 0.06) + UP * h
        tube(near, [p - UP * 0.03, head], [0.0075, 0.006], 3, 0, sway=[0, 0.4], shade=[0.6, 1.0])
        at, turn = len(near.c), R.uniform(0, 1)
        for j in range(6):
            blade(near, head - UP * 0.005, turn + math.tau * j / 6, R.uniform(0.160, 0.190), 0.052, 0.75, 2.4, 2, dry=R.uniform(0.92, 1), shade=(0.80, 1.20), sway=0, tip_dry=0)
        for j in range(8):
            blade(near, head, turn + math.tau * (j + 0.5) / 8, R.uniform(0.15, 0.19), 0.026, R.uniform(0.7, 1.15), 0, 1, dry=1, shade=(0.9, 1.2), sway=0, tip_dry=0)
        near.c[at:] = [(0.4, *q[1:]) for q in near.c[at:]]  # the flower moves with the end of its stem
        for j in range(3):
            blade(far, head + UP * 0.05, turn + math.tau * j / 3, 0.15, 0.22, 1.95, 0, 1, dry=1, shade=(1.15, 1.15), sway=0.0, tip_dry=0)
        if i % 3 == 0:
            blade(far, p - UP * 0.03, a, h, 0.03, 0.05, 0, 1, shade=(0.7, 0.7), sway=0, tip_dry=0)
    return near, far


def eave_flowers():
    """What seeds itself in old thatch: lilyturf and asters at the edge, long grass spilling over it."""
    near, far = Geo(), Geo()
    for g, n, size, bend in ((near, 24, 0.80, 0.34), (far, 11, 1.15, 0.30)):
        for k in range(n):
            x = -0.46 + 0.92 * (k + 0.5) / n + R.gauss(0, 0.03)
            kind = "liriope" if k % 3 else "aster"
            along = (OUTWARD + Vector((x * 0.3 + R.gauss(0, 0.2), 0, R.uniform(-1.0, 0.3)))).normalized()
            normal = (UP * 0.7 + OUTWARD * 0.7).normalized()
            sprig_card(g, kind, (x, R.uniform(-0.02, 0.12), 0.02), along, normal + Vector((R.gauss(0, 0.2), 0, 0)), size * R.uniform(0.85, 1.1), 0.35, R.uniform(0.82, 1), 0, normal, 0, bend)
    for k in range(48):
        x = R.uniform(-0.52, 0.52)
        grass(near, (x, R.uniform(-0.02, 0.08), 0), -math.pi / 2 + R.gauss(0, 0.35), R.uniform(0.36, 0.60), 0.016, R.uniform(1.1, 1.5), R.uniform(1.3, 1.7), 0.4, 0.4)
    return near, far


PIECES = {
    "ditch_buckwheat": (ditch_buckwheat, 201, (0.42, 0.60), 700, 90, [LEAF3]),
    "wall_asters": (wall_asters, 202, (0.45, 0.65), 500, 60, [LEAF3]),
    "spider_lily": (spider_lily, 203, (0.42, 0.58), 900, 100, [LILY]),
    "eave_flowers": (eave_flowers, 204, (0.03, 0.25), 350, 50, [LEAF3]),
}

if __name__ == "__main__":
    main(PIECES)
