"""Builds the land round the city: the plain, the hills and the far ranges (docs/design/scenery/LAND_AROUND.md).

    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/scenery/_build/land.py

Writes models/SM_land.glb (the ground in eight parts), models/SM_land_bits.glb (far trees and roofs), textures/
T_scenery_land_map.png (the plain from above) and _cache/land.json (where trees, homes and smoke stand); land.gd makes
land_around.tscn from them. The three steps can run apart: "-- map", "-- ground", then "-- bits" (needs the ground). Looks only: nobody can walk there. Centre of the city at the
origin, metres, Blender axes: x east, y north, z up. Bearings are clockwise from north.
"""
import json
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Geo

PLAIN = -2.4  # height of the land just past the moat
EDGE = 255.7  # corners of the 12-sided edge where the land starts
# The real skyline from Makimuku, degrees above the horizon every 5 degrees from north, measured on Japan's ground-height
# maps (GSI DEM10B). Raised below, because from inside the fences little under 6 degrees shows.
REAL = [0.5, 0.8, 1.5, 1.6, 1.8, 2.5, 3.8, 3.7, 4.7, 5.2, 6.7, 6.8, 7.5, 7.1, 6.4, 6.7, 6.5, 6.4, 6.6, 6.2, 5.8, 6.0, 7.4, 7.5, 5.9, 4.7, 3.7, 3.4, 3.8, 4.5, 4.9, 3.7, 3.4, 3.5, 3.3, 2.9,
        2.3, 2.1, 1.4, 1.1, 1.0, 1.2, 1.1, 0.7, 1.4, 2.6, 2.4, 2.8, 2.3, 1.9, 1.8, 1.2, 1.2, 0.8, 0.6, 0.15, 0.6, 0.4, 0.8, 1.1, 1.1, 1.0, 1.2, 1.5, 0.9, 0.5, 0.2, 0.4, 0.4, 0.1, 0.0, 0.1]
MIWA = [(100, 5.6), (104, 5.7), (106, 6.3), (108, 6.8), (110, 7.4), (112, 7.75), (113, 7.9), (114, 7.8), (116, 7.2), (118, 6.4), (120, 5.9), (122, 5.7), (124, 4.9), (126, 4.4), (128, 4.0), (130, 3.7), (132, 3.2)]
KONGO = [(219, 1.2), (222, 1.9), (225, 2.6), (227, 2.8), (229, 2.7), (231, 2.26), (234, 2.65), (235, 2.83), (237, 2.65), (240, 2.3), (246, 2.04), (250, 1.8), (252, 1.4), (255, 1.2), (257, 1.0),
         (259.4, 1.05), (260.4, 1.5), (261.1, 1.0), (262.0, 1.75), (263.4, 1.2), (265, 0.76), (270, 0.6), (273.5, 0.1), (277, 0.3), (280, 0.6)]  # Nijo's two peaks: the dip made deeper, or it is a few pixels
RAISE = [(0, 1.9), (20, 1.5), (50, 1.45), (185, 1.5), (212, 2.0), (320, 2.1), (345, 2.0)]
# Three rings of hills: which part of the skyline each one makes (0 none, 1 all of it), its first row, rows, metres a row, columns, how far its slope runs.
RINGS = {
    "near": ([(0, 0.0), (18, 0.0), (30, 0.55), (42, 1.0), (118, 1.0), (124, 0.72), (131, 0.22), (137, 0.22), (150, 0.42), (175, 0.40), (192, 0.25), (203, 0.0)], 860, 92, 9.0, 1280, 420),
    "middle": ([(0, 0.55), (10, 0.95), (45, 1.0), (60, 0.8), (110, 0.7), (124, 0.95), (180, 1.0), (196, 0.8), (208, 0.35), (216, 0.0), (344, 0.0)], 1900, 48, 17.0, 1080, 560),
    "far": ([(0, 1.0)], 2820, 38, 24.0, 960, 640),
}
FOOT = [(0, 1250), (25, 1120), (42, 960), (60, 880), (85, 900), (113, 930), (126, 1080), (134, 1300), (142, 1180), (158, 1080), (178, 1120), (200, 1260)]  # where the eastern hills meet the plain


# What lies on the plain. Points are x east, y north. The river follows the greybox: in at the north, out at bearing 195, then
# west to the gap in the western mountains; the stream comes down from beside the holy mountain.
RIVER = [[(330, 1290), (250, 1010), (150, 780), (120, 560), (40, 390), (0, 250)], [(-64.7, -241.5), (-96, -350), (-190, -500), (-370, -610), (-620, -620), (-900, -500), (-1290, -330)]]
STREAM = [(1010, -90), (800, -150), (640, -250), (450, -330), (300, -430), (110, -500), (-60, -470), (-190, -500)]
OLD_BEDS = [[(-250, 120), (-420, 190), (-640, 180), (-900, 260), (-1250, 270)], [(-240, -110), (-400, -150), (-590, -130), (-850, -190), (-1200, -160)], [(-120, 250), (-240, 420), (-420, 560), (-700, 680), (-1100, 800)]]  # wet green strips
ROADS = [[(192, -192), (250, -262), (330, -330), (400, -455), (520, -590), (640, -760), (900, -960)], [(690, 760), (650, 520), (700, 260), (660, 40), (690, -160), (610, -420), (520, -590), (300, -760)],  # out of the gap to the mountain pass, and the old path along the hill foot
         [(330, -330), (470, -250), (660, 40)], [(-240, 60), (-420, 60), (-560, 80), (-820, 180)], [(-110, -560), (-20, -640), (110, -570), (250, -262)]]
# Key-shaped burial mounds: bearing, distance, length, width of the round end, its height, height of the front, bearing the round end points to, faced with stone.
# The great one (Hashihaka) stands 100 m nearer and a quarter higher than life, or no fence would let it show.
MOUNDS = [(172, 660, 280, 154, 34, 19, 69, 1.0), (147, 500, 84, 58, 11, 4.5, 20, 1.0), (273, 385, 97, 64, 9, 3, 100, 0.0), (287, 520, 116, 70, 10, 4, 60, 0.0), (9, 780, 130, 74, 14, 6, 90, 0.0)]
HAMLETS = [(106, 640, 9), (157, 540, 8), (190, 560, 7), (214, 690, 14), (240, 560, 9), (263, 620, 11), (300, 610, 15), (322, 480, 7), (345, 640, 10), (24, 560, 8), (52, 640, 7), (84, 610, 9)]  # bearing, distance, roofs
# Beyond the Breach (bearings 118 to 150) nobody lights a hearth: a burnt village on the road, crows over it, and one dark
# plume far up the valley, where the refugees and the monsters come from.
BURNT = (131, 455, 10)


def spot(b, r):
    return r * math.sin(math.radians(b)), r * math.cos(math.radians(b))


def way(points, step=14.0):
    """A bending line through the points."""
    q = np.array([points[0], *points, points[-1]], float)
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        t = np.linspace(0, 1, max(2, int(np.hypot(*(c - b)) / step)), endpoint=False)[:, None]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate([*out, q[-1:]])


def away(x, y, line):
    """Metres from each point to a line."""
    d = np.full(x.shape, 1e9, np.float32)
    for a, b in zip(line[:-1], line[1:]):
        v = b - a
        t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / (v @ v), 0, 1)
        d = np.minimum(d, np.hypot(x - a[0] - t * v[0], y - a[1] - t * v[1]))
    return d


def skyline(b):
    """How high the land stands all round, in degrees, as built."""
    real = np.interp(b, np.arange(73) * 5, REAL + REAL[:1])
    for detail in (MIWA, KONGO):
        q = [d[0] for d in detail]
        real = np.where((b >= q[0]) & (b <= q[-1]), np.interp(b, q, [d[1] for d in detail]), real)
    return np.maximum(real, 0.12) * table(RAISE, b)


def table(points, bearing):
    b, v = [p[0] for p in points], [p[1] for p in points]
    return np.interp(bearing % 360, [b[-1] - 360, *b, b[0] + 360], [v[-1], *v, v[0]])


def pad(h, fill):
    """One row or column more on every side: joined round the circle, `fill` towards the plain and the back."""
    h = np.concatenate([h[:, -1:], h, h[:, :1]], 1)
    e = np.full((1, h.shape[1]), fill, h.dtype)
    return np.concatenate([e, h, e], 0)


def soft(a, rounds=1):
    for _ in range(rounds):
        p = pad(a, 0.0)
        p[0], p[-1] = p[1], p[-2]
        a = (p[1:-1, 1:-1] * 4 + (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) * 2 + p[:-2, :-2] + p[:-2, 2:] + p[2:, :-2] + p[2:, 2:]) / 16
    return a


def lumps(rng, n, w, round_, out):
    """Smooth 0-1 noise on an n x w ring grid: `round_` cells round the circle, `out` cells outward."""
    g = rng.random((out + 2, round_))
    v, u = np.arange(n) * out / n, np.arange(w) * round_ / w
    i, j = v.astype(int), u.astype(int)
    a, b = (v - i)[:, None], (u - j)[None]
    a, b, k = a * a * (3 - 2 * a), b * b * (3 - 2 * b), (j + 1) % round_
    return (g[i][:, j] * (1 - b) + g[i][:, k] * b) * (1 - a) + (g[i + 1][:, j] * (1 - b) + g[i + 1][:, k] * b) * a


def carve(want, cu, cv, seed, steps=70, dt=3.0, bite=0.05, creep=0.2):
    """Hills roughly shaped like `want` on a ring grid (rows outward, columns round; cells cu x cv metres): the land rises a
    little each step while streams cut it down, until spurs and valleys stand. Where want is 0 stays plain. Returns heights and how much land drains through each cell."""
    n, w = want.shape
    rng, plain = np.random.default_rng(seed), want <= 0.5
    d = np.where(plain, 0.0, 1e9)  # steps from the plain, so the first land already slopes to it
    for _ in range(n + w):
        p = pad(d, 1e9)
        q = np.minimum(d, 1 + np.minimum.reduce([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]]))
        if (q == d).all():
            break
        d = q
    c = int(w * cu / 420)
    lump = 28 * lumps(rng, n, w, c, max(2, int(n * cv / 420))) + 14 * lumps(rng, n, w, c * 2, max(3, int(n * cv / 200))) + 6 * lumps(rng, n, w, c * 5, max(4, int(n * cv / 90)))
    h = (np.minimum(d, n) * 0.25 + lump) * ~plain
    rise = want / 60 * (0.6 + 0.8 * lump / lump.max()) * ~plain
    idx = np.arange(n * w).reshape(n, w)
    flat, near = idx.ravel(), pad(idx, -1)
    sides = [(j, i) for j in (-1, 0, 1) for i in (-1, 0, 1) if i or j]

    def side(p, j, i):
        return p[1 + j:1 + j + n, 1 + i:1 + i + w]
    for step in range(steps):
        for _ in range(12 if step < 6 else 2):  # fill the pits, so water always finds a way out
            p = pad(h, 1e9)
            low = np.minimum.reduce([side(p, j, i) for j, i in sides])
            h = np.where((h <= low) & ~plain, low + 0.02, h)
        p, best, to, far = pad(h, 1e9), np.zeros((n, w)), idx.copy(), np.ones((n, w))
        for j, i in sides:
            run = math.hypot(j * cv, i * cu)
            fall = (h - side(p, j, i)) / run
            more = fall > best
            best, to, far = np.where(more, fall, best), np.where(more, side(near, j, i), to), np.where(more, run, far)
        to = np.where(plain, idx, to).ravel()
        level, jump = (to != flat).astype(np.int32), to.copy()  # how many cells each is from its outlet
        while True:
            hop = jump[jump]
            if (hop == jump).all():
                break
            level, jump = level + level[jump], hop
        order = np.argsort(level, kind="stable")
        cuts = np.searchsorted(level[order], np.arange(level.max() + 2))
        rows = [order[cuts[q]:cuts[q + 1]] for q in range(1, level.max() + 1)]
        area = np.ones(n * w)
        for c in reversed(rows):
            np.add.at(area, to[c], area[c])
        z = (h + rise * dt).ravel()
        f = bite * dt * (area * cu * cv) ** 0.45 / far.ravel()
        for c in rows:
            z[c] = (z[c] + f[c] * z[to[c]]) / (1 + f[c])
        h = np.where(plain, 0.0, z.reshape(n, w))
        h = np.where(plain, 0.0, h + creep * 4 * (soft(h) - h))
    return h, area.reshape(n, w)


def fit(z, floor, r, degrees, wide):
    """Scales the carved hills so their skyline stands `degrees` high round the circle, smoothly over `wide` columns each way, so spurs keep their own heights."""
    for _ in range(5):
        sky = np.degrees(np.arctan2(z + floor, r)).max(0)
        top = np.max([np.roll(sky, s) for s in range(-wide, wide + 1)], 0)
        k = np.where(degrees > 0.2, np.tan(np.radians(np.maximum(degrees, 0.2))) / np.tan(np.radians(np.maximum(top, 0.4))), 1.0)
        for _ in range(wide * wide):
            k = (np.roll(k, 1) + 2 * k + np.roll(k, -1)) / 4
        z = z * k[None]
    return z


def seen(p):
    """Which corners of a ring grid show from the city: looked at from the highest places she can stand, all round."""
    # shortcut: eyes up to 12 m in the middle and 6 m at the edge; raise them and rebuild if a level lets her stand higher
    n, w, _ = p.shape
    keep = np.zeros(n * w, bool)
    q = p.reshape(-1, 3)
    for eye in [(0.0, 0.0, 12.0)] + [(245 * math.sin(a), 245 * math.cos(a), 6.0) for a in np.arange(0, math.tau, math.pi / 6)]:
        d = q - np.array(eye)
        run = np.hypot(d[:, 0], d[:, 1])
        way = np.floor((np.arctan2(d[:, 0], d[:, 1]) / math.tau % 1) * w).astype(np.int64)
        up = d[:, 2] / run
        order = np.lexsort((run, way))
        g, u = way[order], up[order]
        lift = g * 10.0  # each direction above the one before, so one running maximum serves them all
        top = np.maximum.accumulate(u + lift) - lift
        keep[order] |= u >= top - 0.003
    return grown(keep.reshape(n, w))


def grown(keep):
    q = pad(keep.astype(float), 0.0)
    n, w = keep.shape
    return np.maximum.reduce([q[1 + j:1 + j + n, 1 + i:1 + i + w] for j in (-1, 0, 1) for i in (-1, 0, 1)]) > 0


def ring(g, p, col, nor, keep, sector):
    """One eighth of a ring grid as triangles, without the cells nobody can see."""
    n, w, _ = p.shape
    use = keep[:-1] & keep[1:]
    use = use | np.roll(use, -1, 1)
    use = use & ((np.arange(w) * 8 // w) == sector)
    i, j = np.nonzero(use)
    a, b, c, d = i * w + j, i * w + (j + 1) % w, (i + 1) * w + (j + 1) % w, (i + 1) * w + j
    quads = np.stack([a, b, c, d], 1)
    ids, inv = np.unique(quads, return_inverse=True)
    quads = inv.reshape(-1, 4)
    g.add(p.reshape(-1, 3)[ids], quads.tolist(), [(0.0, 0.0)] * len(ids), col.reshape(-1, 4)[ids].tolist(), nor.reshape(-1, 3)[ids], 0)


def slopes(p):
    du, dv = np.roll(p, -1, 1) - np.roll(p, 1, 1), np.gradient(p, axis=0)
    n = np.cross(du, dv)
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
    return n * np.sign(n[..., 2:] + 1e-9)


def plain_height(x, y):
    """The plain climbs gently to the eastern hills and is almost level elsewhere."""
    r, b = np.hypot(x, y), np.degrees(np.arctan2(x, y))
    east = np.exp(-(((b - 80 + 180) % 360 - 180) / 75) ** 4)
    t = np.clip((r - 300) / 800, 0, 1.6)
    return PLAIN + t ** 1.5 * (5 + 21 * east)


def plain():
    """Rings that grow outward, so cells look equally big from the city at every distance."""
    w = 256
    r = EDGE * (1 + math.tau / w) ** np.arange(-1, 110)
    r[0] = 243.0  # the bank down into the moat
    b = np.arange(w) * 360 / w
    b = np.where(np.arange(w) % 64 == 21, 30.0, np.where(np.arange(w) % 64 == 43, 60.0, b % 90)) + b // 90 * 90  # a point on every corner of the edge
    corner = math.cos(math.radians(15)) / np.cos(np.radians((b % 30) - 15))  # 12-sided, corners at 0, 30, 60...
    k = np.clip((r - EDGE) / 60, 0, 1)[:, None]
    rr = r[:, None] * (corner * (1 - k) + k)
    x, y = rr * np.sin(np.radians(b)), rr * np.cos(np.radians(b))
    p = np.stack([x, y, plain_height(x, y)], -1)
    p[0, :, 2] = -6.6
    col = np.zeros((*x.shape, 4))
    col[..., 1], col[..., 2] = 1.0, 0.5
    return p, col, slopes(p), np.ones(x.shape, bool)


def mound(g, b, dist, length, wide, high, front, axis, stone):
    """A key-shaped mound in steps: a round end and a low front that widens away from it."""
    x0, y0 = spot(b, dist)
    z0 = float(plain_height(np.float64(x0), np.float64(y0)))
    a = math.radians(axis)
    ax, side = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)])
    steps = 5 if high > 30 else 3
    for part, h in (("round", high), ("front", front)):
        rows = []
        for i in range(steps):
            rows += [(i / steps * 0.9, i / steps), (i / steps * 0.9 + 0.52 / steps, (i + 1) / steps)]  # up the face, then along the step
        rows = [(-0.03, -0.12)] + rows  # its foot goes into the ground
        ring_, n = [], 48 if part == "round" else 28
        for inset, up in rows:
            if part == "round":
                t = np.arange(n) * math.tau / n
                q = np.stack([np.cos(t), np.sin(t)], 1) * wide / 2 * (1 - inset * 0.86)
            else:  # a trapezium from the waist to the wide front edge
                run, c = length - wide / 2, inset * wide * 0.30
                near, far_ = wide * 0.24 - c * 0.62, wide * 0.43 - c
                edge = np.array([(-wide * 0.15, near), (-run + c, far_), (-run + c, -far_), (-wide * 0.15, -near)])
                t = np.arange(n) * 4 / n
                i = t.astype(int)
                q = edge[i] + (edge[(i + 1) % 4] - edge[i]) * (t - i)[:, None]
            rough = high * 0.13 * up ** 3 * np.sin(q[:, 0] * 0.11 + 1.0) * np.cos(q[:, 1] * 0.09 + 0.4) if high > 30 else 0.0  # still being heaped up
            ring_.append(np.column_stack([np.array([x0, y0]) + q[:, :1] * ax + q[:, 1:] * side, z0 + up * h + rough + np.zeros(n)]))
        v = np.concatenate([*ring_, [np.append(ring_[-1][:, :2].mean(0), z0 + h * (1.12 if part == "round" else 1.0))]])
        faces, nor, k = [], np.zeros((len(v), 3)), len(rows)
        for i in range(k - 1):
            for j in range(n):
                faces.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
        faces += [((k - 1) * n + j, (k - 1) * n + (j + 1) % n, k * n) for j in range(n)]
        if np.cross(v[faces[0][1]] - v[faces[0][0]], v[faces[0][3]] - v[faces[0][0]]) @ np.append(v[0, :2] - [x0, y0], 0.0) < 0 and part == "round" or part == "front" and np.cross(v[faces[-1][1]] - v[faces[-1][0]], v[-1] - v[faces[-1][0]])[2] < 0:
            faces = [f[::-1] for f in faces]
        flat, cols = [], []
        for f in faces:  # each face on its own, so the steps keep hard edges
            c = np.cross(v[f[1]] - v[f[0]], v[f[-1]] - v[f[0]])
            c /= np.linalg.norm(c) + 1e-9
            flat.append((f, c))
        vs, fs, ns = [], [], []
        for f, c in flat:
            fs.append(tuple(range(len(vs), len(vs) + len(f))))
            vs += [v[i] for i in f]
            ns += [c] * len(f)
            cols += [(0.0, 1.0 if c[2] > 0.9 or i // n % 2 == 0 else 0.42, 0.5, 0.0) for i in f]  # each step dark at its foot and light at its lip, or it is one grey slab from afar
        g.add(vs, fs, [(0.0, 0.0)] * len(vs), cols, ns, 0)


def on_mound(x, y, m, grow=0.0):
    """Which points lie on a mound, or within `grow` metres of it."""
    b, dist, length, wide, _, _, axis, _ = m
    x0, y0 = spot(b, dist)
    a = math.radians(axis)
    u, v = (x - x0) * math.sin(a) + (y - y0) * math.cos(a), (x - x0) * math.cos(a) - (y - y0) * math.sin(a)
    run = length - wide / 2
    half = wide * (0.24 + 0.19 * np.clip((-u - wide * 0.15) / (run - wide * 0.15), 0, 1))
    return (np.hypot(u, v) < wide / 2 + grow) | ((u < 0) & (u > -run - grow) & (np.abs(v) < half + grow))


def rgb(*hexes):
    return np.array([[int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)] for h in hexes], np.float32)


def draw_map(rng):
    """The plain from above, 2.8 km across: rough grass round the moat, small uneven paddies on the low ground to the west and
    south, dry plots and scrub to the east. Rice ripens patch by patch and is picked by hand, so no two blocks look alike."""
    n, size = 2048, 2800.0
    t = (np.arange(n) + 0.5) * size / n - size / 2
    x, y = np.meshgrid(t, -t)  # row 0 is the north edge
    x, y = x.astype(np.float32), y.astype(np.float32)

    def noise(cell):
        k = int(size / cell) + 2
        g = rng.random((k + 1, k + 1)).astype(np.float32)
        u = (np.arange(n) * (k - 1) / n)
        i = u.astype(int)
        f = (u - i).astype(np.float32)
        f = f * f * (3 - 2 * f)
        a = g[i] * (1 - f)[:, None] + g[i + 1] * f[:, None]
        return a[:, i] * (1 - f) + a[:, i + 1] * f

    def patches(wx, wy, px, py):
        """Uneven four-sided patches about wx by wy metres: how far in from the border (0 at it) and each one's number."""
        ny, nx = int(size / wy) + 3, int(size / wx) + 3
        ox, oy, num = rng.uniform(0.15, 0.85, (ny, nx)), rng.uniform(0.15, 0.85, (ny, nx)), rng.random((ny, nx))
        u, v = (px + size / 2) / wx + 1, (py + size / 2) / wy + 1
        i, j = np.clip(u.astype(int), 1, nx - 2), np.clip(v.astype(int), 1, ny - 2)
        d1, d2, own = np.full(u.shape, 9.0, np.float32), np.full(u.shape, 9.0, np.float32), np.zeros(u.shape, np.float32)
        for dj in (-1, 0, 1):
            for di in (-1, 0, 1):
                a, b = np.clip(j + dj, 0, ny - 1), np.clip(i + di, 0, nx - 1)
                d = np.maximum(np.abs(b + ox[a, b] - u), np.abs(a + oy[a, b] - v)).astype(np.float32)
                near = d < d1
                d2 = np.where(near, d1, np.minimum(d2, d))
                own, d1 = np.where(near, num[a, b], own).astype(np.float32), np.where(near, d, d1)
        return d2 - d1, own

    def lay(c, colour, k):
        return c + (colour - c) * np.clip(k, 0, 1)[..., None]

    def line(points, half, edge=2.0):
        d, q, reach = np.full((n, n), 1e9, np.float32), way(points), half * 1.5 + edge + 2
        for i in range(0, len(q) - 1, 4):  # look only at the part of the map near these few pieces
            part = q[i:i + 5]
            lo, hi = part.min(0) - reach, part.max(0) + reach
            cut = (slice(*np.clip([(size / 2 - hi[1]) / size * n, (size / 2 - lo[1]) / size * n + 1], 0, n).astype(int)), slice(*np.clip([(lo[0] + size / 2) / size * n, (hi[0] + size / 2) / size * n + 1], 0, n).astype(int)))
            if d[cut].size:
                d[cut] = np.minimum(d[cut], away(x[cut], y[cut], part))
        return 1 - np.clip((d + (noise(40) - 0.5) * half * 0.8 - half) / edge, 0, 1)
    r, b = np.hypot(x, y), np.degrees(np.arctan2(x, y)) % 360
    broad, small, fine = noise(130), noise(34), noise(7)
    c = lay(np.broadcast_to(rgb("6b613e"), (n, n, 3)).copy(), rgb("86764c"), np.clip((small - 0.45) * 3, 0, 1))  # weedy grass, dry in places
    c = lay(c, rgb("575a35"), np.clip((broad - 0.58) * 4, 0, 1) * 0.7)
    c = lay(c, rgb("77592f"), np.clip((noise(55) - 0.72) * 6, 0, 1) * 0.6)  # bracken
    px, py = x + (noise(170) - 0.5) * 110, y + (noise(170) - 0.5) * 110  # the plots bend with the ground
    west = table([(0, 0.35), (20, 0.0), (100, 0.0), (134, 0.3), (146, 0.95), (185, 1.0), (325, 1.0), (345, 0.7)], b)
    wet = np.clip((west + (broad - 0.5) * 0.5 - 0.5) * 6, 0, 1) * np.clip((r - 330 - 80 * small) / 25, 0, 1)
    edge, block = patches(74, 46, px, py)
    ridge, plot = patches(17, 8.5, px, py)
    kinds = rgb("a5873f", "a08a48", "7f8640", "8b8c46", "ac9562", "b09c6c", "8a5a40", "6f7345", "5d5443", "9c9176")  # ripe, half ripe, picked straw, red-headed, fallow, mud, flood sand
    share = np.cumsum([0.20, 0.13, 0.15, 0.10, 0.13, 0.08, 0.05, 0.10, 0.04, 0.02])
    pick = np.searchsorted(share, np.clip(np.where(plot > 0.80, (plot - 0.8) * 5, block), 0, 0.999))
    field = kinds[pick] * (0.90 + 0.20 * plot[..., None]) * (0.94 + 0.12 * fine[..., None])
    field = lay(field, rgb("6c6b3a"), (0.10 - ridge) * 9 * 0.6)
    field = lay(field, rgb("5a6a35"), (0.070 - edge) * 40)  # the big banks, grown over
    field = lay(field, rgb("5f6e70"), (0.020 - edge) * 90)  # and the water between two of them
    c = lay(c, field, wet)
    dry = np.clip((table([(0, 0.2), (40, 0.75), (120, 0.85), (160, 0.4), (190, 0.0), (330, 0.0)], b) + (noise(150) - 0.5) * 1.5 - 0.62) * 8, 0, 1) * np.clip((r - 400) / 30, 0, 1) * np.clip((820 - r) / 60, 0, 1)
    dedge, dblock = patches(38, 27, px * 0.9 + py * 0.4, py * 0.9 - px * 0.4)
    crop = rgb("8d7440", "6f7a3c", "7c6646", "9a854e", "64592f")[np.minimum((dblock * 5).astype(int), 4)] * (0.9 + 0.2 * fine[..., None])
    c = lay(c, lay(crop, rgb("5c6836"), (0.12 - dedge) * 20), dry)  # millet, beans and bare earth on the higher ground
    for bed in OLD_BEDS:
        c = lay(c, rgb("4f6233"), line(bed, 13, 8) * 0.85)
        c = lay(c, rgb("5b6a68"), line(bed, 2.2) * (noise(60) > 0.4))
    for points, half in ((RIVER[0], 11), (RIVER[1], 12), (STREAM, 4)):
        c = lay(c, rgb("55663a"), line(points, half * 2.6 + 6, 8))
        c = lay(c, rgb("a09674"), line(points, half * 1.35, 3) * np.clip((small - 0.35) * 4, 0, 1))  # gravel bars
        c = lay(c, rgb("6d8088"), line(points, half * 0.8, 2))
    for road in ROADS:
        c = lay(c, rgb("a18a64"), line(road, 2.0, 1.5) * 0.9)
    c = lay(c, rgb("6e5a40"), (62 - np.hypot(x - 186, y + 186) + (small - 0.5) * 60 + (fine - 0.5) * 16) / 18)  # trodden bare outside the gap, so the city's own ground doesn't end in a line
    for hb, hr, roofs in HAMLETS:
        hx, hy = spot(hb, hr)
        d = np.hypot(x - hx, y - hy) + (small - 0.5) * 30
        c = lay(c, rgb("8d7855"), np.clip((14 + roofs * 2.2 - d) / 10, 0, 1) * 0.85)
    hx, hy = spot(*BURNT[:2])
    d = np.hypot(x - hx, y - hy) + (small - 0.5) * 34
    c = lay(c, rgb("2f2a26"), np.clip((40 - d) / 14, 0, 1) * 0.85)
    for m in MOUNDS:
        stone = m[-1]
        moat = 12 if m[2] > 200 else 9
        c = lay(c, rgb("5d6b38"), on_mound(x, y, m, moat + 13).astype(np.float32))
        c = lay(c, rgb("66797c"), on_mound(x, y, m, moat).astype(np.float32))
        face = rgb("a39a86")[0] * (0.86 + 0.28 * fine[..., None]) if stone else rgb("66713a")[0] * (0.9 + 0.2 * fine[..., None])
        c = lay(c, lay(face, rgb("7f8052"), np.clip((small - 0.55) * 5, 0, 1) * 0.7), on_mound(x, y, m, 1.0).astype(np.float32))  # grass gets a hold between the stones
        if m[2] > 200:  # the great one isn't finished: bare earth above the third step
            c = lay(c, rgb("8b6f4e") * (0.88 + 0.24 * fine[..., None]), on_mound(x, y, m, -m[3] * 0.235).astype(np.float32))
    c = c * (0.93 + 0.14 * noise(15)[..., None])
    c = lay(c, rgb("66603f"), (np.maximum(np.abs(x), np.abs(y)) - 1250) / 100)  # one colour at the border, where the map ends
    img = bpy.data.images.new("map", n, n, alpha=False)
    img.pixels.foreach_set(np.concatenate([np.clip(c, 0, 1), np.ones((n, n, 1), np.float32)], -1)[::-1].astype(np.float32).ravel())
    img.filepath_raw, img.file_format = os.path.join(kit.OUT, "textures", "T_scenery_land_map.png"), "PNG"
    img.save()


def hills(name, seed):
    share, r0, rows, cv, w, run = RINGS[name]
    near, b = name == "near", np.arange(RINGS[name][4]) * 360 / RINGS[name][4]
    r = (r0 + np.arange(rows) * cv)[:, None] * np.ones((1, w))
    x, y = r * np.sin(np.radians(b)), r * np.cos(np.radians(b))
    rng = np.random.default_rng(seed)
    sky = skyline(b) * table(share, b)
    foot = table(FOOT, b) if near else np.full(w, r0 + 60.0)
    foot = foot + r0 * 0.09 * (lumps(rng, 2, w, 41, 1)[0] - 0.5) + r0 * 0.06 * (lumps(rng, 2, w, 97, 1)[0] - 0.5)
    floor = plain_height(x, y)
    crest = np.maximum(np.tan(np.radians(sky)) * (foot + run * 0.8) - np.interp(foot + run * 0.8, r[:, 0], floor.max(1)) * 0.5, 0)
    e = np.clip((r - foot) / run, 0, 1)
    want = np.where((r < foot) | (sky < 0.1), 0, crest * e * (2 - e) + 2)
    z, _ = carve(want, 2 * math.pi * r.mean() / w, cv, seed)
    z = fit(z, floor, r, sky, 2 if name == "far" else w // 130)  # finer far off, or Nijo's two peaks melt into one
    wood = np.clip(z / 5, 0, 1)
    valley = np.clip((soft(z, 6) - z) / (0.0065 * r0), -1, 1)  # valleys dark, spurs light
    shade = np.clip(0.82 - 0.30 * valley, 0.4, 1.0)
    patch = 0.6 * lumps(rng, rows, w, 67, 9) + 0.4 * lumps(rng, rows, w, 190, 20)
    if near:  # nobody cuts wood on the holy mountain: dark, even, old forest; elsewhere the lower slopes are cut and growing back
        holy = np.exp(-(((b - 113) / 11) ** 4))
        low = np.clip(1.3 - z / 55, 0, 1)
        patch = patch * (0.55 + 0.75 * low) * (1 - 0.75 * holy)
    p = np.stack([x, y, floor + z - np.clip(1 - z / 3, 0, 1)], -1)  # the foot dips under the plain instead of lying in it
    print("LAND %s: %.0f m high, steepest %.0f degrees" % (name, z.max(), np.degrees(np.arctan(np.abs(np.gradient(z, cv, axis=0)).max()))))
    return p, np.stack([wood, shade, patch, np.full_like(z, {"near": 0.0, "middle": 0.6, "far": 1.0}[name])], -1), slopes(np.stack([x, y, floor + soft(z, 1)], -1)), z > 0.4


LEAF, BARK = 1.0, 0.0  # vertex alpha: leaves get their colour copy by copy in the shader, the rest is as painted


def ball(g, middle, size, rng, under=0.35, uv=24.0):
    """A lumpy crown: an icosphere without its underside, dark below."""
    me = bpy.data.meshes.new("ball")
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    v = np.array([q.co for q in bm.verts])
    f = [[q.index for q in face.verts] for face in bm.faces]
    bm.free()
    bpy.data.meshes.remove(me)
    k = rng.normal(0, 1, (5, 3))
    v = v * (1 + 0.15 * np.sin(v @ k.T * 2.6 + rng.uniform(0, 6, 5)).sum(1) / 2)[:, None]
    f = [q for q in f if v[q].mean(0)[2] > -0.55]
    p = v * size + middle
    n = v / size + np.array([0, 0, 0.35]) / np.mean(size)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    shade = under + (1 - under) * np.clip((v[:, 2] + 0.7) / 1.3, 0, 1) ** 0.8
    turn = np.arctan2(v[:, 0], v[:, 1]) * size[0] / uv
    g.add(p, f, np.stack([turn, p[:, 2] / uv], 1).tolist(), [(q, q, q, LEAF) for q in shade], n, 0)


def solid(g, pts, faces, colour):
    """Flat faces in one colour."""
    pts = [np.array(q, float) for q in pts]
    for f in faces:
        c = np.cross(pts[f[1]] - pts[f[0]], pts[f[2]] - pts[f[0]])
        c /= np.linalg.norm(c) + 1e-9
        g.add([pts[i] for i in f], [tuple(range(len(f)))], [(0.0, 0.0)] * len(f), [(*(np.array(colour) * (0.8 + 0.2 * c[2])), BARK)] * len(f), [c] * len(f), 0)


def bits():
    """Far trees and roofs. Seen from 300 m and more, so a few big shapes each."""
    rng, out = np.random.default_rng(4), []
    bark = [0.075, 0.058, 0.042]
    for name, crowns_, trunk in (
            ("tree", [((0.2, 0.1, 6.0), (3.7, 3.5, 4.6)), ((2.3, 1.0, 4.0), (2.8, 3.0, 2.8)), ((-2.1, -1.3, 4.4), (3.0, 2.7, 3.2))], 2.2),
            ("bush", [((0, 0, 1.0), (2.1, 1.8, 1.6))], 0),
            ("grove", [((0, 0, 4.6), (5.6, 5.2, 5.0)), ((6.2, 2.2, 3.7), (4.4, 4.6, 4.4)), ((-5.4, 3.0, 3.4), (4.6, 4.2, 4.0)), ((0.8, -5.0, 3.0), (4.6, 4.0, 3.8))], 0),
            ("cedar", [((0, 0, 4.4), (2.5, 2.5, 2.7)), ((0.15, 0.1, 7.6), (2.0, 2.0, 3.0)), ((0, 0, 11.2), (1.15, 1.15, 3.3))], 2.6)):
        g = Geo()
        for middle, size in crowns_:
            ball(g, np.array(middle, float), np.array(size, float), rng, 0.6 if name == "bush" else 0.35)
        if trunk:
            r = 0.34
            pts = [(r * math.cos(a) * k, r * math.sin(a) * k, z) for z, k in ((-0.6, 1.4), (trunk, 0.8)) for a in (0, math.tau / 3, math.tau * 2 / 3)]
            solid(g, pts, [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], bark)
        out.append((name, g))
    straw, wall = [0.21, 0.165, 0.10], [0.16, 0.12, 0.08]
    g = Geo()  # a thatched house: roof nearly to the ground, ends cut back under the ridge
    solid(g, [(-4.2, -3.2, 0.7), (4.2, -3.2, 0.7), (4.2, 3.2, 0.7), (-4.2, 3.2, 0.7), (-3.3, 0, 5.3), (3.3, 0, 5.3), (-2.5, -1.0, 3.8), (-2.5, 1.0, 3.8), (2.5, -1.0, 3.8), (2.5, 1.0, 3.8)],
          [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 6, 7), (6, 4, 7), (1, 2, 9, 8), (8, 9, 5), (0, 4, 6), (3, 7, 4), (1, 8, 5), (2, 5, 9)], straw)
    solid(g, [(-3.6, -2.6, -0.5), (3.6, -2.6, -0.5), (3.6, 2.6, -0.5), (-3.6, 2.6, -0.5), (-3.6, -2.6, 1.2), (3.6, -2.6, 1.2), (3.6, 2.6, 1.2), (-3.6, 2.6, 1.2)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], wall)
    out.append(("house", g))
    g = Geo()  # a storehouse on legs
    for sx in (-1.5, 1.5):
        for sy in (-1.1, 1.1):
            solid(g, [(sx + a * 0.16, sy + b * 0.16, z) for z in (-0.5, 2.2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], bark)
    solid(g, [(x, y, z) for z in (2.1, 3.9) for x, y in ((-1.9, -1.4), (1.9, -1.4), (1.9, 1.4), (-1.9, 1.4))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)], wall)
    solid(g, [(-2.6, -2.2, 3.5), (2.6, -2.2, 3.5), (2.6, 2.2, 3.5), (-2.6, 2.2, 3.5), (-3.1, 0, 6.3), (3.1, 0, 6.3)], [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5), (3, 2, 1, 0)], straw)
    out.append(("store", g))
    g, char = Geo(), [0.018, 0.016, 0.015]  # a burnt house: black posts, one side of the roof fallen in
    for x, y, z in ((-3.4, -2.4, 2.1), (-1.0, -2.4, 1.2), (3.3, -2.4, 2.4), (3.3, 2.4, 1.0), (0.2, 2.4, 2.7), (-3.4, 2.4, 3.0), (-2.4, 0.0, 4.6), (2.5, 0.0, 3.2)):
        solid(g, [(x + a * 0.14, y + b * 0.14, h) for h in (-0.4, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], char)
    solid(g, [(-3.9, 3.0, 0.2), (1.2, 3.0, 0.0), (0.6, 0.2, 1.5), (-2.8, 0.1, 3.4)], [(0, 1, 2, 3), (3, 2, 1, 0)], [0.035, 0.03, 0.026])
    out.append(("ruin", g))
    g = Geo()  # a tussock of dry autumn grass
    for _ in range(26):
        a, lean, long_ = rng.uniform(0, math.tau), rng.uniform(0.08, 0.62), rng.uniform(0.6, 1.35)
        d, s_ = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        foot = d * rng.uniform(0, 0.28) + s_ * rng.normal(0, 0.12)
        mid, tip = foot + d * math.sin(lean) * long_ * 0.5 + [0, 0, math.cos(lean) * long_ * 0.6], foot + d * math.sin(lean * 1.9) * long_ + [0, 0, math.cos(lean * 1.5) * long_]
        w = s_ * rng.uniform(0.018, 0.034)
        low, high = np.array([0.075, 0.080, 0.032]) * rng.uniform(0.8, 1.2), np.array([0.34, 0.26, 0.115]) * rng.uniform(0.75, 1.15)
        nor, pts = d * -0.3 + np.array([0, 0, 1.0]), [foot - w, foot + w, mid + w * 0.8, mid - w * 0.8, tip]
        for order in ((0, 1, 2, 3), (3, 2, 4)), ((3, 2, 1, 0), (4, 2, 3)):
            g.add(pts, list(order), [(0.0, 0.0)] * 5, [(*low, BARK)] * 2 + [(*(low * 0.5 + high * 0.5), BARK)] * 2 + [(*high, BARK)], [nor] * 5, 0)
    out.append(("tuft", g))
    print("LAND bits:", {name: g.tris() for name, g in out})
    kit.export([g.build("SM_land_" + name, ["scenery_land_bits"]) for name, g in out], "SM_land_bits", tangents=False)


def scatter():
    """Where everything stands. Each entry: x, height, z (Godot axes), size, turn, stretch upward."""
    rng = np.random.default_rng(6)
    near = np.load(os.path.join(kit.CACHE, "land_near.npz"))
    hill, r0, cv = near["z"], RINGS["near"][1], RINGS["near"][3]  # heights of the near hills over the plain
    lines = [(way(q), half) for q, half in ((RIVER[0], 24), (RIVER[1], 24), (STREAM, 9), *((road, 5) for road in ROADS))]
    put = {k: [] for k in ("tree", "grove", "cedar", "bush", "tuft", "house", "store", "ruin", "smoke", "close_tree")}

    def height(x, y):
        z = float(plain_height(np.float64(x), np.float64(y)))
        i, j = (math.hypot(x, y) - r0) / cv, math.degrees(math.atan2(x, y)) % 360 / 360 * hill.shape[1]
        return z + float(hill[int(i), int(j) % hill.shape[1]]) if 0 <= i < len(hill) else z

    def free(x, y, gap=0.0):
        q = np.array([x]), np.array([y])
        return not any(away(*q, line)[0] < half + gap for line, half in lines) and not any(on_mound(*q, m, 24)[0] for m in MOUNDS) and all(math.hypot(x - spot(b, r)[0], y - spot(b, r)[1]) > 16 + n * 1.6 for b, r, n in HAMLETS)

    def add(kind, x, y, size, tall=None, sink=0.0):
        put[kind].append([round(float(v), 3) for v in (x, height(x, y) - sink, -y, size, rng.uniform(0, math.tau), tall or rng.uniform(0.85, 1.2))])

    def wood(kind, x, y, size, gap=0.0):
        if free(x, y, gap):
            add(kind, x, y, size, sink=0.3)
    for points, reach, chance in ((RIVER[0], 26, 0.62), (RIVER[1], 27, 0.62), (STREAM, 11, 0.6), (OLD_BEDS[0], 7, 0.35), (OLD_BEDS[1], 7, 0.35), (OLD_BEDS[2], 7, 0.35)):  # belts of trees on the banks, broken by gaps
        line, phase = way(points, 11), rng.uniform(0, 9)
        for i in range(1, len(line) - 1):
            along = line[i + 1] - line[i - 1]
            side = np.array([along[1], -along[0]]) / (np.linalg.norm(along) + 1e-9)
            for s in (-1, 1):
                if rng.random() < chance * np.clip(0.75 + 1.1 * math.sin(i * 0.17 + phase + s), 0, 1.4) and np.hypot(*line[i]) > 275:
                    x, y = line[i] + side * s * (reach + abs(rng.normal(0, 7)))
                    add("close_tree" if math.hypot(x, y) < 350 else rng.choice(["tree", "grove", "cedar"], p=[0.6, 0.28, 0.12]), x, y, rng.uniform(0.75, 1.3), sink=0.2)
    for b, r, n in HAMLETS:
        x0, y0 = spot(b, r)
        lean = rng.uniform(0, math.tau)
        put_ = []
        for i in range(n):  # two clumps of homes with a store or two, all facing much the same way
            for _ in range(60):
                c = np.array([math.cos(lean), math.sin(lean)]) * (12 + n * 0.9) * (1 if i % 2 else -1)
                x, y = np.array([x0, y0]) + c + rng.normal(0, 6 + n * 0.7, 2)
                if all(math.hypot(x - q[0], y - q[1]) > 10.5 for q in put_):
                    break
            put_.append((x, y))
            put["store" if i % 5 == 4 else "house"].append([round(float(v), 3) for v in (x, height(x, y), -y, rng.uniform(0.85, 1.2), -math.radians(b) + rng.normal(0, 0.35), rng.uniform(0.9, 1.1))])
            if i % 4 == 0:
                put["smoke"].append([round(float(v), 3) for v in (x, height(x, y) + 4, -y, rng.uniform(0.8, 1.25), 0, rng.uniform(0.75, 1.25))])
        for _ in range(10 + n):  # the grove that shelters them
            a, d = lean + math.pi / 2 + rng.normal(0, 0.9), 16 + n * 1.8 + abs(rng.normal(0, 13))
            add(rng.choice(["tree", "tree", "tree", "cedar", "grove"]), x0 + d * math.cos(a), y0 + d * math.sin(a), rng.uniform(0.75, 1.25), sink=0.2)
    for m in MOUNDS:  # young wood on the earth mounds; the stone ones are kept clear
        b, dist, length, wide, high, front, axis, stone = m
        x0, y0 = spot(b, dist)
        a = math.radians(axis)
        for _ in range(0 if stone else int(length * 0.42)):
            u, v = rng.uniform(-(length - wide / 2), wide / 2) * 0.92, rng.uniform(-1, 1) * wide * 0.4
            x, y = x0 + u * math.sin(a) + v * math.cos(a), y0 + u * math.cos(a) - v * math.sin(a)
            if on_mound(np.array([x]), np.array([y]), m)[0]:
                d = math.hypot(u, v) / (wide / 2)
                up = max(high * np.clip((1 - d) / 0.8, 0, 1), front * 0.55 if u < 0 else 0)
                put["tree"].append([round(float(q), 3) for q in (x, plain_height(np.float64(x), np.float64(y)) + up - 0.8, -y, rng.uniform(0.6, 1.0), rng.uniform(0, math.tau), 1.0)])
    foot = lambda b: table(FOOT, np.array([b]))[0]
    for _ in range(1500):  # the wood's edge at the foot of the eastern hills: thicker towards the slope, cut back near the fields
        b = rng.uniform(14, 203)
        k = rng.random() ** 0.55
        r = foot(b) - 230 + 270 * k
        if rng.random() < 0.25 + 0.9 * math.sin(b * 0.9 + r * 0.011) ** 2:
            wood("cedar" if rng.random() < 0.16 else "grove" if k > 0.45 else "tree", *spot(b, r), rng.uniform(0.7, 1.15))
    for _ in range(620):  # the north lies almost open: broken woods stand in for hills there
        b, r = rng.normal(350, 17), rng.uniform(430, 1500)
        if math.sin(b * 0.33 + r * 0.013) + 0.5 * math.sin(r * 0.05) > 0.25:
            wood("cedar" if rng.random() < 0.14 else "grove" if r > 560 else "tree", *spot(b, r), rng.uniform(0.75, 1.25))
    for _ in range(420):  # far lines of trees between the western fields
        b, r = rng.uniform(205, 335), rng.uniform(850, 2100)
        if math.sin(r * 0.021 + math.sin(b * 0.12) * 3) > 0.80:
            wood("grove", *spot(b, r), rng.uniform(0.7, 1.1))
    for _ in range(95):  # thickets in the rough grass, a few of them round an old tree
        b, r = rng.uniform(0, 360), rng.uniform(410, 1000)  # nearer than this the plain shapes look like clipped hedges
        if 195 < b < 325 and rng.random() < 0.6:
            continue
        x, y = spot(b, r)
        for _ in range(int(rng.integers(4, 13))):
            wood("bush", x + rng.normal(0, 13), y + rng.normal(0, 8), rng.uniform(0.6, 1.5))
        if rng.random() < 0.5 and r > 380:
            for _ in range(int(rng.integers(1, 4))):
                wood(rng.choice(["tree", "grove", "cedar"], p=[0.5, 0.25, 0.25]), x + rng.normal(0, 9), y + rng.normal(0, 7), rng.uniform(0.6, 1.15), 6)
    x0, y0 = spot(*BURNT[:2])
    for i in range(BURNT[2]):
        a = i * 2.4
        x, y = x0 + 9.5 * math.sqrt(i + 0.6) * math.cos(a), y0 + 7.5 * math.sqrt(i + 0.6) * math.sin(a)
        put["ruin"].append([round(float(v), 3) for v in (x, height(x, y), -y, rng.uniform(0.85, 1.15), rng.uniform(0, math.tau), rng.uniform(0.7, 1.1))])
    for _ in range(1500):  # rough grass where she can look out through the gap, in drifts
        b, r = rng.normal(135, 19), 273 + 130 * rng.random() ** 1.5
        if 96 < b < 178 and math.sin(b * 1.7 + r * 0.09) + math.sin(b * 0.6 - r * 0.21) > -0.5 and free(*spot(b, r), -2.5):
            add("tuft", *spot(b, r), rng.uniform(0.7, 1.35), sink=0.03)
    crest = np.argwhere((hill > 14) & (hill - soft(hill, 5) > 1.2) & near["seen"])  # crowns along the crests, so they don't end in a smooth line
    taken = set()
    for i, j in rng.permutation(crest):
        r, b = r0 + i * cv, j * 360 / hill.shape[1]
        x, y = spot(b, r)
        cell = (int(x // 10), int(y // 10))
        if cell not in taken and len(taken) < 2300:
            taken.add(cell)
            put["bush"].append([round(float(v), 3) for v in (x, plain_height(np.float64(x), np.float64(y)) + hill[i, j] - 1.6, -y, rng.uniform(1.1, 2.1), rng.uniform(0, math.tau), rng.uniform(0.85, 1.15))])
    for _ in range(400):  # good trees close to the moat, most of them where the gap looks out
        b = rng.normal(140, 42) if rng.random() < 0.6 else rng.uniform(0, 360)
        r = rng.uniform(275, 380)
        x, y = spot(b, r)
        if len(put["close_tree"]) < 60 and free(x, y, 5) and abs((b - 135 + 180) % 360 - 180) > 5 and all(math.hypot(x - q[0], -y - q[2]) > 13 for q in put["close_tree"]):
            add("close_tree", x, y, rng.uniform(0.8, 1.2), 1.0)
    with open(os.path.join(kit.CACHE, "land.json"), "w", encoding="utf8", newline="\n") as out:
        json.dump(put, out, separators=(",", ":"))
    print("LAND placed:", {k: len(v) for k, v in put.items()})


def ground():
    sectors = [Geo() for _ in range(8)]
    for m in MOUNDS:
        mound(sectors[int(m[0] // 45)], *m)
    parts = [("plain", *plain())] + [(name, *hills(name, seed)) for name, seed in (("near", 3), ("middle", 8), ("far", 5))]
    for name, p, col, nor, there in parts:
        keep = seen(p) & grown(there)
        if name == "plain":
            keep[:3] = True
        for i, g in enumerate(sectors):
            ring(g, p, col, nor, keep, i)
        if name == "near":
            np.savez_compressed(os.path.join(kit.CACHE, "land_near.npz"), z=(p[..., 2] - plain_height(p[..., 0], p[..., 1])).astype(np.float32), seen=keep)
        print("LAND %s: %d%% of the grid kept" % (name, 100 * keep.mean()))
    print("LAND triangles in each eighth:", [g.tris() for g in sectors])
    kit.export([g.build("SM_land_%d" % i, ["scenery_land"]) for i, g in enumerate(sectors)], "SM_land", tangents=False)


def main():
    kit.reset(1)
    todo = [a for a in ("map", "ground", "bits") if a in sys.argv] or ["map", "ground", "bits"]
    if "map" in todo:
        draw_map(np.random.default_rng(11))
    if "ground" in todo:
        ground()
    if "bits" in todo:
        bits()
        scatter()


main()
