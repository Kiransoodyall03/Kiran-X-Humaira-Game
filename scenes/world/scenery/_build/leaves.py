"""Draws the three shared leaf sheets: up to 16 sprigs each, modelled as real leaves and rendered flat from above.

    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/scenery/_build/leaves.py [leaves|leaves2|leaves3]

Writes textures/T_scenery_<sheet>_{albedo,normal}.png (2048 px, 4 x 4 cells) and _build/leaves.json: where each sprig sits
on the sheet, its real size and where its stem starts, so pieces.py makes cards that show every leaf at its true size.
"""
import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "textures")
SIZE, GRID = 2048, 4
R = random.Random(4)
SHEETS = {"leaves": ["oak", "hackberry", "willow", "camellia", "cedar_a", "cedar_b", "peach", "mulberry", "deutzia", "hagi", "kudzu", "sasa",
                     "fern", "mugwort", "hop", "knotweed"],  # left to right, bottom row first
          "leaves2": ["dead_oak", "cocklebur", "lettuce_leaf", "lettuce_top", "goosefoot", "melon", "wild_mulberry", "arrowhead", "gourd", "chestnut", "bracken",
                      "patrinia", "hemp"],
          "leaves3": ["buckwheat", "aster", "liriope", "grass", "straw"]}  # its own sheet: redrawing leaves2 shifts the bracken


def lin(h, k=1.0):
    q = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return np.array([((x + 0.055) / 1.055) ** 2.4 if x > 0.04 else x / 12.92 for x in q]) * k


class Sheet:
    def __init__(self, cells=()):
        self.cells, self.v, self.f, self.c, self.n = cells, {}, [], [], 0
        self.cell = None

    def put(self, verts, faces, cols):
        self.v.setdefault(self.cell, []).append(np.asarray(verts, float))
        self.f += [tuple(i + self.n for i in f) for f in faces]
        self.c.append(np.asarray(cols, float))
        self.n += len(verts)

    def fit(self):
        """Scales each sprig to fill its cell and writes down the size it really is."""
        out, info = [], {}
        for name, parts in self.v.items():
            v, i = np.concatenate(parts), self.cells.index(name)
            lo, hi = v.min(0), v.max(0)
            m = max(hi[:2] - lo[:2]) / 0.97
            mid = np.array([(lo[0] + hi[0]) / 2, lo[1], 0])
            v = (v - mid) / m + np.array([i % GRID + 0.5, i // GRID + 0.015, 0])
            a, b = v.min(0) / GRID, v.max(0) / GRID
            info[name] = {"rect": [round(float(q), 5) for q in (a[0], a[1], b[0], b[1])],
                          "size": [round(float(q), 4) for q in hi[:2] - lo[:2]], "stem": round(float(-lo[0] / (hi[0] - lo[0])), 4)}
            out.append(v)
        path = os.path.join(HERE, "leaves.json")
        known = json.load(open(path)) if os.path.exists(path) else {}
        with open(path, "w", newline="\n") as f:
            json.dump({**known, **info}, f, indent=1)
        return np.concatenate(out)


S = Sheet()


def ovate(t, at, tip):
    """Leaf half-width along its length: widest at `at`; `tip` > 1 draws the end out into a point."""
    return np.where(t < at, np.sin(np.pi / 2 * np.minimum(t / at, 1)) ** 0.75, np.cos(np.pi / 2 * (np.maximum(t - at, 0) / (1 - at)) ** (1 / tip)))


def leaf(base, a, length, width, col, z=0.0, at=0.42, tip=1.0, teeth=0.0, n_teeth=9, teeth_from=0.0, fold=0.25, curl=0.15, roll=0.0,
         veins=7, vein=0.16, rib=0.35, stalk=0.0, notch=0.0, wear=True):
    """One leaf on the sheet, growing toward angle `a` (0 = up the sheet)."""
    nt, nw = 26, 9
    t = np.linspace(0, 1, nt)[:, None]
    s = np.linspace(-1, 1, nw)[None, :]
    w = ovate(t, at, tip) * width / 2
    if teeth:
        saw = 1 - (t * n_teeth) % 1
        w = w * (1 + teeth * saw * (t > teeth_from) * (t < 0.97))
    x = s * w
    y = t * length - notch * length * np.abs(s) * (1 - t) ** 6
    h = -fold * np.abs(x) * -1 - curl * length * t * t + roll * x
    v = np.stack(np.broadcast_arrays(x, y + stalk, h), -1).reshape(-1, 3)
    m = Matrix.Rotation(-a, 3, "Z")
    v = v @ np.array(m).T + np.array([base[0], base[1], z])
    side = np.abs(s)
    lines = np.abs(((t * (veins + 1) - side * 0.9) % 1) - 0.5) * 2  # side veins leaving the midrib at a slant
    k = 1 + rib * np.exp(-(side / 0.10) ** 2) + vein * np.clip((lines - 0.72) / 0.28, 0, 1) * (side > 0.1) - 0.10 * side ** 2
    k = k * (0.92 + 0.16 * t)
    c = np.asarray(col)[None, None, :] * k[..., None] * R.uniform(0.80, 1.18)
    if wear and R.random() < 0.25:  # a dry edge or tip
        c = c + (lin("#8A7440") - c) * (np.clip((np.broadcast_to(t, k.shape) - R.uniform(0.6, 0.85)) * 5, 0, 1) * 0.8)[..., None]
    f = [(i * nw + j, i * nw + j + 1, (i + 1) * nw + j + 1, (i + 1) * nw + j) for i in range(nt - 1) for j in range(nw - 1)]
    S.put(v, f, c.reshape(-1, 3))
    if stalk:
        stem([(base[0], base[1]), (base[0] + math.sin(a) * stalk, base[1] + math.cos(a) * stalk)], 0.0012, 0.0010, "#7C7A48", z)


def stem(pts, r0, r1, col, z=0.0):
    pts = np.asarray(pts, float)
    d = np.gradient(pts, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    n = np.stack([d[:, 1], -d[:, 0]], -1)
    rad = np.linspace(r0, r1, len(pts))[:, None]
    v, c = [], []
    for s, h in ((-1, 0.0), (-0.5, 0.8), (0.5, 0.8), (1, 0.0)):
        v.append(np.concatenate([pts + n * rad * s, z + rad * h], 1))
        c.append(np.tile(lin(col) * (1.0 if h else 0.7), (len(pts), 1)))
    v, c = np.stack(v, 1).reshape(-1, 3), np.stack(c, 1).reshape(-1, 3)
    S.put(v, [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(len(pts) - 1) for j in range(3)], c)


def curve(p0, a, length, bend, n=14):
    """A twig: points from p0 heading to angle `a`, turning by `bend` radians on the way."""
    p, out = np.array(p0, float), [np.array(p0, float)]
    for i in range(n):
        q = a + bend * (i + 0.5) / n
        p = p + np.array([math.sin(q), math.cos(q)]) * length / n
        out.append(p)
    return np.array(out)


def at(pts, t):
    x = t * (len(pts) - 1)
    i = min(int(x), len(pts) - 2)
    d = pts[i + 1] - pts[i]
    return pts[i] + d * (x - i), math.atan2(d[0], d[1])


def sprig(length, twigs, spacing, make, spread=1.0, col="#5E5138", r=0.0035, bend=0.25, side_len=0.55, side_from=0.2, opposite=False):
    """A main twig with side twigs, leaves placed alternately by make(pos, angle, z, size)."""
    main = curve((0, 0), R.uniform(-0.05, 0.05), length, R.uniform(-bend, bend))
    runs = [(main, length, 0.030)]
    for k in range(twigs):
        t = side_from + (0.92 - side_from) * (k + 0.3) / max(twigs, 1)
        p, a = at(main, t)
        s = 1 if k % 2 else -1
        ll = length * side_len * (1.05 - 0.65 * t) * R.uniform(0.85, 1.1)
        runs.append((curve(p, a + s * R.uniform(0.7, 1.0) * spread, ll, -s * R.uniform(0.2, 0.5)), ll, 0.012 + 0.003 * k))
    for pts, ll, z in runs[1:] + runs[:1]:
        stem(pts, r * max(0.45, ll / length), r * 0.35, col, z)
        n = max(2, int(ll / spacing))
        for i in range(n):
            t = (i + 0.8) / n
            if pts is main and t < side_from * 0.7:
                continue
            p, a = at(pts, min(t, 0.995))
            last = i == n - 1
            for s in (0,) if last else (-1, 1) if opposite else (1 if i % 2 else -1,):
                make(p, a + s * R.uniform(0.65, 1.05), z + 0.004 + 0.0012 * i, 0.75 + 0.35 * math.sin(math.pi * min(1, t * 0.9 + 0.1)))


def broad(cols, length, width, **kw):
    def make(p, a, z, size):
        k = size * R.uniform(0.85, 1.12)
        leaf(p, a, length * k, width * k, lin(R.choice(cols)), z, roll=R.uniform(-0.35, 0.35), stalk=kw.get("st", 0.008), **{q: w for q, w in kw.items() if q != "st"})
    return make


def needles(pts, n, length, width, a_out, col, z):
    """Short stiff needles all round a shoot (cedar)."""
    for i in range(n):
        t = i / n
        p, a = at(pts, t)
        s = (-1, 1, -0.45, 0.45)[i % 4]
        leaf(p, a + s * a_out, length * (1 - 0.35 * t) * R.uniform(0.8, 1.15), width, lin(col) * R.uniform(0.75, 1.2) * (1.0 if abs(s) == 1 else 1.18), z + (0 if abs(s) == 1 else 0.003),
             at=0.2, tip=1.0, fold=0, curl=0, veins=0, vein=0, rib=0.15, wear=False)


def cedar(brown):
    main = curve((0, 0), 0, 0.50, R.uniform(-0.15, 0.15))
    stem(main, 0.005, 0.0015, "#6B4F35", 0.02)
    for k in range(22):
        t = 0.05 + 0.93 * k / 22
        p, a = at(main, t)
        s = 1 if k % 2 else -1
        ll = (0.27 - 0.17 * t) * R.uniform(0.8, 1.1) * (0.6 + 0.4 * min(1, t * 5))
        pts = curve(p, a + s * R.uniform(0.75, 1.0), ll, -s * R.uniform(0.35, 0.7))
        col = "#7E6238" if R.random() < brown else R.choice(["#4E6234", "#43582F", "#5A6C3A"])
        stem(pts, 0.0022, 0.001, "#6A6238", 0.012 + 0.001 * k)
        needles(pts, int(ll / 0.0036), 0.024, 0.0046, 0.55, col, 0.014 + 0.001 * k)
        for j in range(4):
            q, b = at(pts, 0.22 + 0.18 * j)
            sub = curve(q, b + (1 if j % 2 else -1) * 0.6, ll * 0.5, 0.2)
            needles(sub, int(ll * 0.5 / 0.0038), 0.021, 0.0044, 0.55, col, 0.016 + 0.001 * k)
    needles(main[len(main) // 2:], 60, 0.016, 0.003, 0.5, "#5A6C3A", 0.03)


def palm(p, a, z, size, length, width, col, lobes, step, **kw):
    """A hand-shaped leaf: lobes fanned from one point."""
    c = lin(R.choice(col)) * R.uniform(0.85, 1.12)
    for q in sorted(range(-lobes, lobes + 1), key=lambda q: -abs(q)):
        k = 1 - 0.13 * abs(q)
        leaf(p, a + q * step, length * size * k, width * size * k, c, z + 0.0006 * (lobes - abs(q)), wear=False, curl=0.05, **kw)


def draw():
    S.cell = "oak"  # ring-cupped oak: leathery, toothed only in the outer half
    sprig(0.50, 7, 0.033, broad(["#4A5E36", "#42552F", "#56683C", "#506239"], 0.105, 0.040, at=0.55, tip=1.3, teeth=0.10, n_teeth=16, teeth_from=0.5, veins=9))
    S.cell = "hackberry"  # broad, lopsided, tiring to yellow, with orange-brown berries

    def enoki(p, a, z, size):
        broad(["#56673A", "#5E6E3C", "#6C733E", "#506237", "#56673A"], 0.072, 0.044, at=0.42, tip=1.35, teeth=0.09, n_teeth=12, teeth_from=0.45, veins=4, vein=0.2, st=0.006)(p, a, z, size)
        if R.random() < 0.16:
            leaf((p[0] + 0.01, p[1]), a, 0.009, 0.009, lin("#A5622C"), z + 0.02, at=0.5, veins=0, vein=0, wear=False)
    sprig(0.42, 7, 0.028, enoki)
    S.cell = "willow"  # round-leaf bank willow (not the weeping one): red shoot tips

    def bank(p, a, z, size):
        broad(["#586B3C", "#62743F", "#506438", "#586B3C", "#7C7A42"], 0.080, 0.030, at=0.42, tip=1.25, teeth=0.05, n_teeth=22, veins=8, vein=0.08, st=0.007)(p, a, z, size)
        if size < 0.85:
            leaf(p, a, 0.03, 0.009, lin("#8E4A34"), z + 0.01, veins=0, vein=0, wear=False)
    sprig(0.48, 6, 0.027, bank, spread=0.8, side_len=0.6)
    S.cell = "camellia"  # the darkest, shiniest leaf; seed capsules flushed red

    def tsubaki(p, a, z, size):
        broad(["#374F2D", "#30492A", "#425C35"], 0.082, 0.043, at=0.48, tip=1.2, teeth=0.05, n_teeth=22, veins=6, vein=0.08, rib=0.4)(p, a, z, size)
        if R.random() < 0.06:
            leaf(p, a, 0.030, 0.030, lin("#7E3A2A"), z + 0.02, at=0.5, veins=0, vein=0, rib=0.2, wear=False)
    sprig(0.40, 6, 0.031, tsubaki)
    S.cell = "cedar_a"
    cedar(0.0)
    S.cell = "cedar_b"
    cedar(0.10)
    S.cell = "peach"  # worn and curling, thinning out by now
    sprig(0.46, 5, 0.032, broad(["#5E6C3A", "#6A733E", "#566638", "#80743F"], 0.115, 0.029, at=0.45, tip=1.3, teeth=0.05, n_teeth=26, veins=11, vein=0.1, rib=0.4, fold=0.35, curl=0.3))
    S.cell = "mulberry"  # paper mulberry: whole and lobed leaves on the same shoot

    def kozo(p, a, z, size):
        cols = ["#5C6A3E", "#56643A", "#667244", "#747442"]
        if R.random() < 0.45:
            palm(p, a, z, size, 0.140, 0.062, cols, 1, 0.72, at=0.5, tip=1.3, teeth=0.10, n_teeth=10, veins=5, vein=0.2)
        else:
            leaf(p, a, 0.145 * size, 0.098 * size, lin(R.choice(cols)), z, at=0.34, tip=1.45, teeth=0.09, n_teeth=16, veins=5, vein=0.22, notch=0.10, stalk=0.03)
    sprig(0.50, 4, 0.052, kozo, col="#6E5F48")
    S.cell = "deutzia"  # hedge deutzia: matt leaves in opposite pairs
    sprig(0.42, 6, 0.034, broad(["#55643C", "#5E6C44", "#4E5E36", "#6A6C3E"], 0.052, 0.024, at=0.36, tip=1.4, teeth=0.07, n_teeth=16, veins=5, vein=0.14, st=0.004), opposite=True, spread=0.75, col="#7E6A4C")
    S.cell = "hagi"  # bush clover: three round leaflets, the last few pink-purple pea flowers

    def three(p, a, z, size):
        for q in (-1, 1, 0):
            b = a + q * 1.15
            leaf((p[0] + math.sin(a) * 0.012, p[1] + math.cos(a) * 0.012), b, 0.028 * size * (1.15 if q == 0 else 1), 0.019 * size, lin(R.choice(["#566638", "#4E5E35", "#647040"])), z + 0.001 * (q == 0), at=0.5, veins=6, vein=0.08, stalk=0.002)
        if p[1] > 0.17 and R.random() < 0.34:
            for j in range(4):
                q = (p[0] + R.uniform(-0.017, 0.017), p[1] + R.uniform(-0.006, 0.034))
                leaf(q, a + R.uniform(-0.9, 0.9), 0.013, 0.009, lin(R.choice(["#96457A", "#A4558A", "#7E3A6A"])), z + 0.012 + 0.001 * j, at=0.6, veins=0, vein=0, rib=0.25, wear=False)
    sprig(0.46, 7, 0.026, three, r=0.0018, spread=0.7, side_len=0.6, col="#7A6A45")
    S.cell = "kudzu"

    def kudzu(p, a, z, size):
        for q in (-1, 1, 0):
            b = a + q * 1.25
            leaf((p[0] + math.sin(a) * (0.05 if q == 0 else 0.03), p[1] + math.cos(a) * (0.05 if q == 0 else 0.03)), b, 0.115 * size, 0.098 * size, lin(R.choice(["#5E7038", "#6A7A40", "#53663A"])), z + 0.003 * (q == 0), at=0.42, tip=1.35, veins=5, vein=0.2, rib=0.4)
        stem([p, (p[0] + math.sin(a) * 0.06, p[1] + math.cos(a) * 0.06)], 0.002, 0.0015, "#8A8250", z)
    sprig(0.46, 2, 0.085, kudzu, r=0.0035, side_len=0.6, col="#7A6A40")
    S.cell = "sasa"  # dwarf bamboo: long leaves fanned from the cane's end, pale dry edges
    for q in range(4):
        a0 = (-0.55, 0.5, -0.15, 0.2)[q]
        pts = curve((0, 0), a0 * 0.4, (0.20, 0.24, 0.32, 0.28)[q], a0 * 0.8)
        stem(pts, 0.0028, 0.0015, "#8C8450", 0.01 * q)
        for i in range(6):
            p, a = at(pts, 0.55 + 0.44 * i / 5)
            leaf(p, a + (i % 2 * 2 - 1) * (1.0 - 0.15 * i) * R.uniform(0.7, 1.0), R.uniform(0.14, 0.19), 0.021, lin(R.choice(["#6B7642", "#5F6C3A", "#788046", "#A08E58"])),
                 0.01 * q + 0.002 * i, at=0.25, tip=1.2, veins=0, vein=0, rib=0.35, fold=0.15)
    S.cell = "fern"
    main = curve((0, 0), 0.0, 0.53, 0.18)
    stem(main, 0.0032, 0.001, "#7A6A3C", 0.03)
    for k in range(34):
        t = 0.14 + 0.85 * k / 34
        p, a = at(main, t)
        s = 1 if k % 2 else -1
        ll = 0.15 * min(1, 0.55 + 1.6 * (t - 0.14)) * (1 - ((t - 0.14) / 0.87) ** 1.7) + 0.008
        pts = curve(p, a + s * 1.25, ll, -s * 0.25, 10)
        col = lin(R.choice(["#4C6234", "#465A30", "#566A38"])) * R.uniform(0.9, 1.1)
        leaf(p, a + s * 1.17, ll, 0.007, col * 0.9, 0.01, at=0.2, veins=0, vein=0, fold=0, curl=0, wear=False)
        m = max(2, int(ll / 0.0082))
        for i in range(m):
            q, b = at(pts, (i + 0.5) / m)
            for w in (-1, 1):
                leaf(q, b + w * 1.25, 0.016 * (1.1 - (i / m) * 0.75), 0.0075, col, 0.012, at=0.35, veins=0, vein=0, fold=0, curl=0, rib=0.1, wear=False)
    S.cell = "mugwort"  # deeply cut dull leaves with pale undersides, a plume of small dull flowers on top

    def yomogi(p, a, z, size):
        if p[1] > 0.30:
            for j in range(9):
                leaf((p[0] + R.gauss(0, 0.010), p[1] + R.gauss(0, 0.012)), a + R.uniform(-1, 1), 0.010, 0.006, lin(R.choice(["#8E7F58", "#A08F66", "#77704A"])), z + 0.01, veins=0, vein=0, wear=False)
            return
        c = "#878E72" if R.random() < 0.10 else R.choice(["#5E6B44", "#54623E", "#68744C"])
        for q in (0, -1, 1, -2, 2):
            b, o = a + q * 0.55, 0.03 * (1 - abs(q) * 0.3)
            leaf((p[0] + math.sin(a) * o, p[1] + math.cos(a) * o), b, 0.070 * size * (1 - 0.18 * abs(q)), 0.018 * size, lin(c), z, at=0.55, tip=1.1, teeth=0.35, n_teeth=4, veins=3)
        leaf(p, a, 0.05 * size, 0.012, lin(c), z, at=0.6, veins=0, vein=0)
    sprig(0.46, 6, 0.032, yomogi, r=0.003, col="#7E6A4A", side_len=0.42)
    S.cell = "hop"  # Japanese hop: hand-shaped leaves in pairs along a rough vine
    sprig(0.48, 4, 0.070, lambda p, a, z, size: palm((p[0] + math.sin(a) * 0.03, p[1] + math.cos(a) * 0.03), a, z, size, 0.078, 0.032, ["#5C6E38", "#66763C", "#526434", "#7C7E40"], 2, 0.62, at=0.55, tip=1.2, teeth=0.16, n_teeth=7, veins=4, vein=0.16),
          opposite=True, col="#7A6A40", r=0.0028)
    S.cell = "knotweed"  # red knotweed: narrow leaves, crimson-pink grain-like spikes

    def tade(p, a, z, size):
        leaf(p, a, 0.060 * size, 0.015 * size, lin(R.choice(["#66743F", "#707C44", "#7E6A42"])), z, at=0.4, tip=1.2, veins=4, vein=0.08)
        if p[1] > 0.12 and R.random() < 0.5:
            b = a * 0.4
            for j in range(16):
                t = j / 16
                q = (p[0] + math.sin(b) * (0.015 + 0.040 * t) + R.gauss(0, 0.0022), p[1] + math.cos(b) * (0.015 + 0.040 * t))
                leaf(q, b + R.uniform(-1, 1), 0.0062, 0.0050, lin(R.choice(["#A84A5C", "#B8606E", "#8E3C4E"])), z + 0.012, veins=0, vein=0, rib=0.2, wear=False)
    sprig(0.32, 7, 0.022, tade, r=0.0018, col="#8A4A3A", side_len=0.7, side_from=0.08)


def flower(p, r, n, col, centre, z, a=0.0):
    for i in range(n):
        leaf(p, a + math.tau * i / n, r, r * 2.6 / n + 0.001, lin(col) * R.uniform(0.92, 1.05), z, at=0.7, veins=0, vein=0, rib=-0.1, fold=0, curl=0, wear=False)
    leaf((p[0], p[1] - r * 0.22), 0, r * 0.44, r * 0.44, lin(centre), z + 0.004, at=0.5, veins=0, vein=0, rib=0, fold=0, wear=False)


def draw2():
    S.cell = "dead_oak"  # cut oak branches in a fence: the brown leaves hang on, curled
    sprig(0.46, 8, 0.030, broad(["#6B5744", "#7A6550", "#594839", "#857259", "#705B45"], 0.092, 0.040, at=0.58, tip=1.2, teeth=0.12, n_teeth=9, teeth_from=0.2, veins=8, vein=0.2, fold=0.55, curl=0.5, rib=0.25), col="#5A4936", r=0.004)
    S.cell = "cocklebur"  # rough, broad, shallow-lobed leaves; hooked burs clustered where they join

    def onamomi(p, a, z, size):
        cols = ["#57643C", "#4E5B35", "#5F6B42", "#6C6C44"]
        leaf(p, a, 0.105 * size, 0.092 * size, lin(R.choice(cols)), z, at=0.36, tip=1.15, teeth=0.16, n_teeth=8, veins=4, vein=0.22, notch=0.12, stalk=0.04)
        if R.random() < 0.6:
            for j in range(4):
                leaf((p[0] + R.gauss(0, 0.007), p[1] + R.gauss(0, 0.007)), R.uniform(0, 6.28), 0.015, 0.010, lin(R.choice(["#8A8550", "#7C6E44", "#96905A"])), z + 0.02 + 0.002 * j, at=0.5, teeth=0.4, n_teeth=5, veins=0, vein=0, wear=False)
    sprig(0.44, 4, 0.058, onamomi, r=0.0045, col="#6E5A48", side_len=0.5)
    S.cell = "lettuce_leaf"  # tall wild lettuce, lower leaves: long, cut back toward the stalk
    c = lin("#6A7A48")
    leaf((0, 0), 0.0, 0.27, 0.034, c, 0.006, at=0.55, tip=1.3, veins=0, vein=0, rib=0.7, curl=0.05, wear=False)
    for i in range(5):
        y, k = 0.055 + 0.040 * i, (0.7, 1.0, 1.0, 0.85, 0.6)[i]
        for s in (-1, 1):
            leaf((s * 0.006, y + 0.012), s * R.uniform(1.75, 2.0), 0.062 * k, 0.024 * k, c * R.uniform(0.92, 1.05), 0.002 + 0.0005 * i, at=0.4, tip=1.3, veins=2, vein=0.1, curl=0.05, wear=R.random() < 0.5)
    S.cell = "lettuce_top"  # its open head of pale yellow flowers

    def akino(p, a, z, size):
        if p[1] < 0.20:
            leaf(p, a * 0.8, 0.085 * size, 0.013, lin("#6E7C4A"), z, at=0.35, tip=1.2, veins=0, vein=0, rib=0.6)
        elif R.random() < 0.42:
            flower((p[0], p[1]), 0.0125, 11, "#DDD69A", "#C9AE58", z + 0.01, R.random())
        else:
            leaf(p, a, 0.014, 0.006, lin(R.choice(["#75804C", "#8A8656"])), z + 0.006, at=0.4, veins=0, vein=0, wear=False)
    sprig(0.46, 8, 0.024, akino, r=0.0026, col="#77794C", side_len=0.55, side_from=0.35, spread=0.75)
    S.cell = "goosefoot"  # small mealy diamond leaves, dense seed heads going red

    def akaza(p, a, z, size):
        if p[1] > 0.22 or abs(p[0]) > 0.07:
            for j in range(8):
                leaf((p[0] + R.gauss(0, 0.006), p[1] + R.gauss(0, 0.010)), a + R.uniform(-1, 1), 0.0085, 0.0075, lin(R.choice(["#7F8456", "#8E7A52", "#93604C", "#6E7A4C"])), z + 0.01, veins=0, vein=0, wear=False)
            if R.random() < 0.55:
                return
        leaf(p, a, 0.052 * size, 0.030 * size, lin(R.choice(["#74805A", "#66754C", "#7E8662", "#8C6A50"])), z, at=0.36, tip=1.1, teeth=0.18, n_teeth=5, teeth_from=0.2, veins=3, vein=0.14, stalk=0.018)
    sprig(0.46, 8, 0.024, akaza, r=0.003, col="#8A6A54", side_len=0.42)
    S.cell = "melon"  # round, shallow-lobed leaves standing along a runner, tired by September

    def uri(p, a, z, size):
        leaf(p, a, 0.088 * size, 0.104 * size, lin(R.choice(["#667441", "#5C6B3A", "#7C7D45", "#948A4E"])), z, at=0.48, tip=0.8, teeth=0.07, n_teeth=5, veins=3, vein=0.28, rib=0.45, notch=0.30, stalk=0.045, fold=0.1)
        if R.random() < 0.22:
            flower((p[0], p[1]), 0.013, 5, "#D9B444", "#B98A2C", z + 0.03, R.random())
    sprig(0.50, 1, 0.060, uri, r=0.0032, col="#7C7E4C", bend=0.5)
    S.cell = "wild_mulberry"  # thin leaves with a long tail; some lobed

    def yamaguwa(p, a, z, size):
        cols = ["#586A38", "#5F713C", "#4E6032", "#667440", "#7C7A42"]
        if R.random() < 0.25:
            palm(p, a, z, size, 0.100, 0.050, cols, 1, 0.70, at=0.5, tip=1.6, teeth=0.10, n_teeth=9, veins=4, vein=0.2)
        else:
            leaf(p, a, 0.108 * size, 0.064 * size, lin(R.choice(cols)), z, at=0.32, tip=1.75, teeth=0.09, n_teeth=14, veins=4, vein=0.22, notch=0.08, stalk=0.022)
    sprig(0.48, 6, 0.038, yamaguwa, col="#6C5C44")
    S.cell = "arrowhead"  # one leaf: a blade and two long tails behind the stalk
    c = lin("#54673C")
    for a, ll, w in ((2.82, 0.125, 0.030), (-2.82, 0.125, 0.030), (0.0, 0.115, 0.052)):
        leaf((0, 0), a, ll, w, c * R.uniform(0.95, 1.05), 0.001 * (a == 0), at=0.28, tip=1.35, veins=0, vein=0, rib=0.25, fold=0.1, curl=0.05, wear=False)
    S.cell = "gourd"  # big soft kidney-shaped leaves, yellowing with pale spots

    def hisago(p, a, z, size):
        leaf(p, a, 0.125 * size, 0.150 * size, lin(R.choice(["#5A6C3A", "#526436", "#647040", "#7E7C46"])), z, at=0.46, tip=0.75, teeth=0.04, n_teeth=7, veins=3, vein=0.25, rib=0.4, notch=0.34, stalk=0.07, fold=0.08)
        pts = curve(p, a + 1.2, 0.05, 5.0)
        stem(pts, 0.0010, 0.0006, "#8A8C5A", z + 0.02)
    sprig(0.52, 1, 0.105, hisago, r=0.0038, col="#7E8250", bend=0.4)
    S.cell = "chestnut"  # long bristle-toothed leaves, and spiny husks turning yellow

    def kuri(p, a, z, size):
        broad(["#5E7038", "#6A7A3E", "#7E7E40", "#566833"], 0.118, 0.036, at=0.45, tip=1.3, teeth=0.16, n_teeth=16, veins=13, vein=0.16)(p, a, z, size)
        if R.random() < 0.07:
            for j in range(46):
                leaf((p[0], p[1] - 0.02), j * 2.4, 0.030 * R.uniform(0.8, 1.05), 0.0028, lin(R.choice(["#9A9A52", "#A89A58", "#86904A"])), z + 0.03 + 0.0004 * j, at=0.2, veins=0, vein=0, rib=0, fold=0, curl=0, wear=False)
            leaf((p[0], p[1] - 0.036), 0, 0.032, 0.032, lin("#8C8A4A"), z + 0.028, at=0.5, veins=0, vein=0, rib=0, wear=False)
    sprig(0.48, 6, 0.036, kuri, col="#5E5446")
    S.cell = "bracken"  # one three-cornered frond, twice divided
    main = curve((0, 0), 0.0, 0.50, 0.12)
    stem(main, 0.0032, 0.001, "#8C8450", 0.03)
    for k in range(22):
        t = 0.10 + 0.88 * (k // 2 * 2) / 22
        p, a = at(main, t)
        s = 1 if k % 2 else -1
        ll = 0.27 * (1 - (t - 0.10) / 0.92) ** 0.9 + 0.012
        pts = curve(p, a + s * 1.15, ll, -s * 0.25, 10)
        stem(pts, 0.0016, 0.0006, "#8C8450", 0.02)
        col = lin(R.choice(["#6E7E40", "#7A8444", "#667839", "#8E8648"]))
        m = max(2, int(ll / 0.013))
        for i in range(m):
            q, b = at(pts, (i + 0.4) / m)
            for w in (-1, 1):
                k = (0.052 * (1 - i / m) + 0.007) * min(1, ll / 0.14 + 0.3)
                leaf(q, b + w * 1.2, k, min(0.0125, k * 0.5), col * R.uniform(0.92, 1.08), 0.012, at=0.3, teeth=0.30, n_teeth=6, veins=0, vein=0, fold=0, curl=0, rib=0.15, wear=False)
    S.cell = "patrinia"  # flat heads of tiny yellow flowers over a few feather-cut leaves
    main = curve((0, 0), 0.0, 0.40, 0.05)
    stem(main, 0.0022, 0.0014, "#8A8A48", 0.02)
    for t in (0.18, 0.45):
        p, a = at(main, t)
        for s in (-1, 1):
            for q in (0, -1, 1):
                leaf(p, a + s * (0.85 + 0.30 * q), 0.085 * (1 - 0.3 * abs(q)) * (1.1 - t), 0.012, lin("#68763E"), 0.004 * q, at=0.5, teeth=0.2, n_teeth=4, veins=0, vein=0, wear=False)
    for k in range(9):
        p, a = at(main, 0.62 + 0.37 * k / 8)
        s = 1 if k % 2 else -1
        ll = 0.150 * (1 - 0.75 * k / 8) + 0.02
        pts = curve(p, a + s * 0.85, ll, -s * 0.5, 8)
        stem(pts, 0.0011, 0.0006, "#96963F", 0.02)
        for i in range(26):
            q, b = at(pts, R.uniform(0.6, 1))
            flower((q[0] + R.gauss(0, 0.013), q[1] + R.gauss(0, 0.006)), 0.0038, 5, R.choice(["#D2B030", "#C9A528", "#DBC04A"]), "#A88A20", 0.03 + 0.0005 * i)
    S.cell = "hemp"  # hand-shaped leaves of narrow toothed fingers, in pairs
    sprig(0.50, 2, 0.085, lambda p, a, z, size: palm((p[0] + math.sin(a) * 0.03, p[1] + math.cos(a) * 0.03), a, z, size, 0.115, 0.015, ["#5E6E3C", "#6A7842", "#7C7E46"], 3, 0.42, at=0.5, tip=1.2, teeth=0.22, n_teeth=12, veins=0, vein=0, rib=0.4),
          opposite=True, col="#7C7E4C", r=0.003)


def draw3():
    S.cell = "buckwheat"  # ditch buckwheat: arrow-shaped leaves under tight pink-white pom-poms

    def mizosoba(p, a, z, size):
        c = lin(R.choice(["#55683A", "#4C5F35", "#606E3E", "#74643E"]))
        for q, ll, w in ((2.5, 0.030, 0.026), (-2.5, 0.030, 0.026), (0.0, 0.078, 0.046)):  # two barbs behind the stalk, then the blade
            leaf((p[0] + math.sin(a) * 0.018, p[1] + math.cos(a) * 0.018), a + q, ll * size, w * size, c, z + 0.001 * (q == 0), at=0.3, tip=1.4, veins=4 if q == 0 else 0, vein=0.16)
        if p[1] > 0.10 and R.random() < 0.85:
            o = (p[0] + R.gauss(0, 0.012), p[1] + R.uniform(0.0, 0.03))
            r = R.uniform(0.018, 0.024)
            stem([p, o], 0.0012, 0.0010, "#94604C", z + 0.02)
            for j in range(34):  # buds from the rim inward, pinker at the rim
                k = 1 - j / 34
                b = j * 2.4
                q = (o[0] + math.sin(b) * r * 0.75 * k, o[1] + math.cos(b) * r * 0.75 * k)
                leaf(q, b, 0.0125, 0.0096, lin("#D98CA8") + (lin("#F8E6EA") - lin("#D98CA8")) * min(1, 1.5 * (1 - k) + R.uniform(0, 0.35)), z + 0.03 + 0.0006 * j, at=0.55, veins=0, vein=0, rib=0.05, wear=False)
    sprig(0.34, 8, 0.036, mizosoba, r=0.0022, col="#8A5A46", side_len=0.72, side_from=0.05, spread=0.85)
    S.cell = "aster"  # wild aster: a branching leafy stem opening into a flat spray of pale violet daisies
    heads = []

    def nogiku(p, a, z, size):
        leaf(p, a, 0.072 * size, 0.022 * size, lin(R.choice(["#5C6C40", "#526238", "#68744A", "#7C7446"])), z, at=0.5, tip=1.2, teeth=0.14, n_teeth=5, teeth_from=0.3, veins=3, vein=0.12)
        if p[1] > 0.15:
            for _ in range(8):
                q = np.array([p[0] + R.gauss(0, 0.022), p[1] + R.uniform(-0.01, 0.045)])
                if all(np.linalg.norm(q - w) > 0.031 for w in heads):
                    heads.append(q)
                    stem([p, q], 0.0011, 0.0009, "#7A7448", z + 0.02)
                    flower(q, R.uniform(0.019, 0.023), 13, R.choice(["#B7A3DA", "#A690CF", "#C5B5E2"]), "#DDB340", 0.05 + 0.001 * len(heads), R.random())
                    break
    sprig(0.36, 8, 0.028, nogiku, r=0.0022, col="#7A6646", side_len=0.66, side_from=0.10, spread=0.72)
    S.cell = "liriope"  # lilyturf: strap leaves arching both ways, violet flower spikes standing through them
    for k in range(22):
        s = 1 if k % 2 else -1
        ll, b = R.uniform(0.24, 0.36), s * R.uniform(0.05, 0.55)
        pts = curve((R.gauss(0, 0.010), 0), b, ll, s * R.uniform(0.5, 1.5), 12)
        c = lin(R.choice(["#4E6236", "#5A6C3C", "#465A32", "#7E7644"])) * R.uniform(0.85, 1.12)
        w = 0.0062 * np.sin(np.pi * np.linspace(0.12, 0.98, 13)) ** 0.5
        d = np.gradient(pts, axis=0)
        n = np.stack([d[:, 1], -d[:, 0]], -1) / np.linalg.norm(d, axis=1, keepdims=True)
        v = np.stack([np.concatenate([pts + n * (w * q)[:, None], np.full((13, 1), 0.001 * k + 0.002 * abs(q))], 1) for q in (-1, 0, 1)], 1).reshape(-1, 3)
        S.put(v, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(12) for j in range(2)], np.tile(np.stack([c * 0.9, c * 1.25, c * 0.9]), (13, 1)))
    for k in range(7):
        b = (k - 3) * 0.13 + R.gauss(0, 0.03)
        pts = curve((0.004 * (k - 3), 0), b, R.uniform(0.29, 0.37) - 0.012 * abs(k - 3), b * 0.4, 12)
        stem(pts, 0.0018, 0.0012, "#6E5570", 0.04)
        for j in range(64):
            t = 0.42 + 0.58 * j / 64
            q, a = at(pts, t)
            r = 0.0105 * (1.15 - 0.75 * (t - 0.42) / 0.58)
            leaf((q[0] + R.gauss(0, r * 0.5), q[1]), a + R.uniform(-1.5, 1.5), 0.0115, 0.0092, lin(R.choice(["#8F6CBC", "#A585CE", "#7C5AA8", "#B79CDA"])), 0.045 + 0.0004 * R.randrange(20), at=0.55, veins=0, vein=0, rib=0.15, wear=False)
    for S.cell, foot, tip in (("grass", "#5C6A36", "#8A8450"), ("straw", "#8A774C", "#BCA878")):  # plain strips: blades take their colour from here, so a patch is one material
        S.put([(-0.1, 0, 0), (0.1, 0, 0), (0.1, 1, 0), (-0.1, 1, 0)], [(0, 1, 2, 3)], [lin(foot)] * 2 + [lin(tip)] * 2)


def render(sheet):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    me = bpy.data.meshes.new("sheet")
    me.from_pydata(S.fit().tolist(), [], S.f)
    me.polygons.foreach_set("use_smooth", [True] * len(S.f))
    col = me.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
    c = np.concatenate(S.c)
    col.data.foreach_set("color", np.concatenate([c, np.ones((len(c), 1))], 1).astype(np.float32).ravel())
    ob = bpy.data.objects.new("sheet", me)
    sc.collection.objects.link(ob)
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, em = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission")
    vc, ao, mul = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeAmbientOcclusion"), nt.nodes.new("ShaderNodeVectorMath")
    ramp, geo, half = nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeVectorMath")
    vc.layer_name = "Color"
    ao.inputs["Distance"].default_value = 0.06
    ao.samples = 16
    ramp.inputs["To Min"].default_value, ramp.inputs["To Max"].default_value = 0.42, 1.05
    nt.links.new(ao.outputs["AO"], ramp.inputs["Value"])
    mul.operation, half.operation = "SCALE", "MULTIPLY_ADD"
    nt.links.new(vc.outputs["Color"], mul.inputs[0])
    nt.links.new(ramp.outputs[0], mul.inputs["Scale"])
    nt.links.new(geo.outputs["Normal"], half.inputs[0])
    half.inputs[1].default_value = half.inputs[2].default_value = (0.5, 0.5, 0.5)
    nt.links.new(em.outputs[0], out.inputs[0])
    me.materials.append(m)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.type, cam.data.ortho_scale, cam.location = "ORTHO", GRID, (GRID / 2, GRID / 2, 5)
    sc.camera = cam
    sc.render.engine = "CYCLES"
    sc.cycles.use_denoising = False
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = SIZE
    sc.render.image_settings.color_mode = "RGBA"
    try:
        p = bpy.context.preferences.addons["cycles"].preferences
        p.compute_device_type = "OPTIX"
        p.get_devices()
        for d in p.devices:
            d.use = True
        sc.cycles.device = "GPU"
    except (TypeError, KeyError) as e:
        print("SCENERY no GPU, rendering on the CPU:", e)
    os.makedirs(OUT, exist_ok=True)
    for name, src, how, spp in (("albedo", mul, "Standard", 48), ("normal", half, "Raw", 16)):
        nt.links.new(src.outputs[0], em.inputs["Color"])
        sc.view_settings.view_transform = how
        sc.cycles.samples = spp
        path = os.path.join(OUT, "T_scenery_%s_%s.png" % (sheet, name))
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        fill(path, name == "normal")


def fill(path, solid):
    """Spreads leaf colour into the empty pixels, so distant (smaller) copies of the sheet don't get dark edges."""
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = "Non-Color"
    img.alpha_mode = "STRAIGHT"
    a = np.empty(SIZE * SIZE * 4, np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(SIZE, SIZE, 4)
    w = (a[..., 3:] > 0.5).astype(np.float32)
    levels = [(a[..., :3] * w, w)]
    while levels[-1][0].shape[0] > 4:
        c, q = levels[-1]
        s = lambda z: z[0::2, 0::2] + z[1::2, 0::2] + z[0::2, 1::2] + z[1::2, 1::2]
        levels.append((s(c), s(q)))
    c = levels[-1][0] / np.maximum(levels[-1][1], 1e-6)
    for col, q in reversed(levels[:-1]):
        c = np.where(q > 0, col / np.maximum(q, 1e-6), np.repeat(np.repeat(c, 2, 0), 2, 1))
    alpha = np.ones_like(w) if solid else a[..., 3:]
    img.pixels.foreach_set(np.concatenate([c, alpha], -1).astype(np.float32).ravel())
    img.filepath_raw, img.file_format = path, "PNG"
    img.save()
    cover = [float(a[r * 512:(r + 1) * 512, k * 512:(k + 1) * 512, 3].mean()) for r in range(4) for k in range(4)]
    print("SCENERY sheet", os.path.basename(path), "cover per cell", [round(q, 2) for q in cover])
    if not solid and min(cover[:len(S.cells)]) < 0.05:
        sys.exit("SCENERY a leaf cell is nearly empty")


if __name__ == "__main__":
    for number, sheet in enumerate(SHEETS):
        if sheet in sys.argv or not set(SHEETS) & set(sys.argv):
            S = Sheet(SHEETS[sheet])
            R.seed(4 + number)
            (draw, draw2, draw3)[number]()
            render(sheet)
