"""Draws the city's two shared band sheets (docs/design/city/HOUSE_SMALL_SPEC.md section 5).

    python -I source_art/characters/guardian/scripts/blender_run.py source_art/env/city_house_small/scripts/build_textures.py [thatch|timber]

Writes T_city_thatch_{albedo,normal,orm}.png and T_city_timber_{albedo,normal,orm}.png to assets/env/city_house_small/.
A sheet is 4 x 4 m at 2048 px. U repeats, V is cut into the bands build_house.py maps its parts to (same numbers there).
No scans: every straw, crack and rope strand is drawn into a height map with numpy (Blender is only here for numpy and
PNG writing), and the normal map and occlusion come from that height. Arrays are [v, u], v upward, like Blender images.
Exits 1 if a sheet doesn't repeat or its brightness is off (spec section 10).
"""
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
OUT = os.path.join(REPO, "assets", "env", "city_house_small")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

SIZE, SHEET = 2048, 4.0
N = SIZE * 2  # drawn at twice the size, then halved
PX = N / SHEET  # px per metre while drawing
rng = np.random.default_rng(1215)
fails = []


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def lum(c):
    return c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722


class Sheet:
    def __init__(self, base):
        self.h = np.zeros((N, N), np.float32)  # metres
        self.c = np.empty((N, N, 3), np.float32)
        self.c[:] = rgb(base)
        self.r = np.full((N, N), 0.92, np.float32)


# --- thatch
def straw(sh, u, v, length, width, yaw, bend, lift, col, v0, v1, along_u=False):
    """One stalk: a rounded strip from (u, v), `length` metres along V (or U), kept inside V v0..v1, drawn over
    whatever lies lower. Its far end is raised, so ends overlap starts."""
    n, hw = max(int(length * PX), 2), max(width * PX / 2, 1.0)
    t = np.linspace(0, 1, n)[:, None]
    w = np.arange(-int(hw), int(hw) + 1)[None, :]
    side = (u if not along_u else v) * PX + (t * length * yaw + bend * t * t) * PX + w
    run = np.broadcast_to((v if not along_u else u) * PX + np.arange(n)[:, None], side.shape)
    row, colm = (side, run) if along_u else (run, side)
    row, colm = np.floor(row).astype(np.int64), np.floor(colm).astype(np.int64) % N
    prof = np.sqrt(np.maximum(1 - (w / (hw + 0.5)) ** 2, 0))
    height = lift + 0.006 * t + prof * width * 0.4
    ok = (row >= int(v0 * PX)) & (row < int(v1 * PX))
    row, colm, height = row[ok], colm[ok], np.broadcast_to(height, side.shape)[ok]
    win = height > sh.h[row, colm]
    row, colm = row[win], colm[win]
    sh.h[row, colm] = height[win]
    shade = np.broadcast_to(0.90 + 0.10 * prof + 0.05 * (t - 0.5), side.shape)[ok][win]
    sh.c[row, colm] = col * shade[:, None]


def clumps(cols, n, spread):
    """Colours and height offsets per clump of stalks, so straw varies in tufts rather than one by one."""
    a, b, odd = (rgb(q) for q in cols)
    k = rng.random(n)[:, None]
    c = a + (b - a) * k
    c = np.where(rng.random(n)[:, None] < 0.10, odd, c)
    return c * rng.uniform(1 - spread, 1 + spread, n)[:, None], rng.uniform(0, 0.010, n)


def straw_band(sh, v0, v1, cols, count, yaw, along_u=False):
    span = v1 - v0
    cell = 0.035  # clump width in metres
    nc = int(SHEET / cell)
    rows = max(int(span / 0.35), 1)
    cc, ch = clumps(cols, nc * (rows + 2), 0.10)
    for _ in range(count):
        length = rng.uniform(0.5, 0.9)
        if along_u:
            u, v = rng.uniform(0, SHEET), rng.uniform(v0, v1)
            k = int(v / cell) * 7 + int(u / 0.7)
        else:
            u, v = rng.uniform(0, SHEET), rng.uniform(v0 - 0.6, v1 - 0.12)
            k = int(u / cell) + nc * int((v - v0 + 0.6) / 0.35)
        k %= len(cc)
        straw(sh, u, v, length, rng.uniform(0.006, 0.014), rng.normal(0, yaw), rng.normal(0, 0.012),
              ch[k] + rng.uniform(0.0, 0.010), cc[k] * rng.uniform(0.92, 1.08), v0, v1, along_u)


def stems(sh, v0, v1, cols, pitch):
    """The cut band: straw ends seen head-on."""
    cc, ch = clumps(cols, 900, 0.10)
    sh.c[int(v0 * PX):int(v1 * PX)] = rgb("#5E4F36")
    spots = np.stack(np.meshgrid(np.arange(0, SHEET, pitch), np.arange(v0, v1, pitch * 0.87)), -1)
    spots[1::2, :, 0] += pitch / 2
    spots = (spots + rng.uniform(-0.25, 0.25, spots.shape) * pitch).reshape(-1, 2)
    for u, v in rng.permutation(spots):
        r = rng.uniform(0.0042, 0.0062)
        k = (int(u / 0.05) * 11 + int((v - v0) / 0.04)) % len(cc)
        q = int(r * PX) + 1
        dy, dx = np.mgrid[-q:q + 1, -q:q + 1]
        d = np.sqrt(dx * dx + dy * dy) / (r * PX)
        row, col = int(v * PX) + dy, (int(u * PX) + dx) % N
        ok = (d <= 1) & (row >= int(v0 * PX)) & (row < int(v1 * PX))
        hollow = np.clip((d - 0.15) / 0.3, 0, 1)
        height = 0.4 * ch[k] + rng.uniform(0, 0.0035) + 0.003 * np.sqrt(np.maximum(1 - d * d, 0)) - 0.002 * (1 - hollow)
        row, col, height, hollow = row[ok], col[ok], height[ok], hollow[ok]
        win = height > sh.h[row, col]
        sh.h[row[win], col[win]] = height[win]
        sh.c[row[win], col[win]] = (cc[k] * rng.uniform(0.88, 1.12)) * (0.62 + 0.38 * hollow[win])[:, None]


def thatch():
    sh = Sheet("#3E362B")
    field = ("#A58A5C", "#8A7552", "#7F7668")
    straw_band(sh, 0.0, 0.92, field, 9000, 0.09)
    straw_band(sh, 0.92, 1.84, field, 9000, 0.09)
    straw_band(sh, 1.84, 3.24, ("#9A8B6C", "#857C6A", "#7A7264"), 12000, 0.035)
    stems(sh, 3.24, 3.60, ("#B59A66", "#8C7448", "#7F7668"), 0.0105)
    straw_band(sh, 3.60, 4.0, field, 4500, 0.06, along_u=True)
    v = (np.arange(N) / PX)[:, None, None]
    for v0 in (0.0, 0.92):  # the end of each course that lies under the next one
        hidden = np.clip(1 - (v - v0) / 0.15, 0, 1) * ((v >= v0) & (v < v0 + 0.92))
        sh.c *= (1 - 0.25 * hidden).astype(np.float32)
    sh.r[:] = 0.85 + 0.10 * noise(900, 400)
    write("city_thatch", sh, 0.020, {"field": (0.0, 1.84, 0.44, 0.56)})


# --- timber
def noise(nu, nv, v0=0.0, v1=SHEET, warp=None):
    """Smooth 0-1 value noise over V v0..v1, `nu` cells around U (so it repeats) and `nv` across."""
    rows = np.arange(int(v0 * PX), int(v1 * PX))
    grid = rng.random((nv + 2, nu)).astype(np.float32)
    x = np.arange(N) * (nu / N)
    y = ((rows - rows[0]) / len(rows) * nv)[:, None] + (0 if warp is None else warp * nv)
    y = np.clip(np.broadcast_to(y, (len(rows), N)), 0, nv + 0.999)
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - xi, y - yi
    fx, fy = (fx * fx * (3 - 2 * fx)).astype(np.float32), (fy * fy * (3 - 2 * fy)).astype(np.float32)
    xi = np.broadcast_to(xi, y.shape)
    a, b = grid[yi, xi], grid[yi, (xi + 1) % nu]
    yj = np.minimum(yi + 1, nv + 1)
    c, d = grid[yj, xi], grid[yj, (xi + 1) % nu]
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy


def grain(sh, v0, v1, light, dark, cells, cracks, facets):
    """Split wood with its grain along U."""
    w = v1 - v0
    rows = slice(int(v0 * PX), int(v1 * PX))
    warp = (noise(5, 2, v0, v1) - 0.5) * 0.22 + (noise(14, 3, v0, v1) - 0.5) * 0.05
    broad = noise(6, max(int(w * 14), 2), v0, v1, warp)
    fine = noise(10, int(w * cells), v0, v1, warp)
    fibre = noise(60, int(w * cells * 4), v0, v1, warp)
    g = 0.45 * broad + 0.35 * fine + 0.20 * fibre
    g = np.clip((g - 0.28) / 0.44, 0, 1)
    crack = np.zeros_like(g)
    for _ in range(cracks):  # drying splits: long, nearly straight, tapered at both ends
        n = int(rng.uniform(0.15, 1.1) * PX)
        t = np.linspace(0, 1, n)
        mid = rng.uniform(0.02, w - 0.02) * PX + np.cumsum(rng.normal(0, 0.03, n)) + rng.normal(0, 0.02) * PX * t
        wide = rng.uniform(1.0, 3.5) * np.sin(np.pi * t) ** 0.6
        cols = (int(rng.uniform(0, N)) + np.arange(n)) % N
        for q in range(-4, 5):
            row = np.round(mid).astype(int) + q
            fine_row = (row >= 0) & (row < len(g))
            deep = np.clip(wide + 0.5 - np.abs(row - mid), 0, 1)
            crack[row[fine_row], cols[fine_row]] = np.maximum(crack[row[fine_row], cols[fine_row]], deep[fine_row])
    tool = np.abs(((noise(44, max(int(w * 14), 2), v0, v1)) * 3) % 1 - 0.5) * 2  # shallow adze scallops
    sh.h[rows] = 0.0016 * g + facets * tool - 0.004 * crack + 0.004
    c = rgb(dark) + (rgb(light) - rgb(dark)) * g[..., None]
    c *= (0.92 + 0.16 * noise(5, 2, v0, v1))[..., None]
    sh.c[rows] = c * (1 - 0.55 * crack)[..., None]
    sh.r[rows] = 0.92 - 0.14 * g


def timber():
    sh = Sheet("#2A2420")
    brown = ("#7C5A3E", "#5E432F")
    # six wall boards the shader swaps per house, then the paler, worn door
    for i, (light, dark) in enumerate([brown] * 4 + [("#7A6450", "#5D4B3D"), ("#75685A", "#5A4D42"), ("#A08463", "#7D6347")]):
        grain(sh, i * 0.28, (i + 1) * 0.28, light, dark, 60, 14, 0.0006)
        a = int(i * 0.28 * PX)
        t = (np.arange(a, a + int(0.04 * PX)) / PX - i * 0.28)[:, None]  # the joint: boards start 16 mm into their band
        line = np.clip(1 - np.abs(t - 0.019 + 0.003 * (noise(40, 1, 0, 1 / PX) - 0.5)) / 0.007, 0, 1) ** 0.6
        sh.c[a:a + len(t)] *= (1 - 0.72 * line)[..., None]
        sh.h[a:a + len(t)] -= 0.004 * line
    grain(sh, 1.96, 2.46, "#7A5A40", "#5C4230", 45, 40, 0.0010)
    # bark: coarse fibres down the slope (along V)
    rows = slice(int(2.46 * PX), int(3.02 * PX))
    f = 0.6 * noise(150, 3, 2.46, 3.02) + 0.4 * noise(420, 5, 2.46, 3.02)
    patch = noise(16, 4, 2.46, 3.02)
    f = np.clip((f - 0.25) / 0.5, 0, 1)
    sh.h[rows] = 0.006 * f + 0.003 * patch
    sh.c[rows] = (rgb("#4A433C") + (rgb("#6B625A") - rgb("#4A433C")) * (0.7 * f + 0.3 * patch)[..., None])
    # rope: ten two-strand cords
    v = np.arange(int(3.02 * PX), int(3.22 * PX))[:, None] / PX - 3.02
    u = np.arange(N)[None, :] / PX
    across = (v / 0.02) % 1 * 2 - 1
    tube = np.sqrt(np.maximum(1 - across ** 2, 0))
    strand = np.abs(np.sin(np.pi * (u * 120 / SHEET + across * 0.55 + np.floor(v / 0.02) * 0.37)))
    rows = slice(int(3.02 * PX), int(3.22 * PX))
    sh.h[rows] = 0.005 * tube + 0.003 * strand * tube
    k = np.clip(0.25 + 0.75 * strand * tube, 0, 1) * (0.85 + 0.3 * noise(300, 40, 3.02, 3.22))
    sh.c[rows] = rgb("#5A4D3A") + (rgb("#9A8560") - rgb("#5A4D3A")) * np.clip(k, 0, 1)[..., None]
    # end grain: 16 discs
    rows = slice(int(3.22 * PX), int(3.48 * PX))
    v = np.arange(int(3.22 * PX), int(3.48 * PX))[:, None] / PX - 3.35
    cell = np.floor(u / 0.25).astype(int)
    x = u - (cell + 0.5) * 0.25 + 0.012 * np.sin(cell * 2.4)
    y = v + 0.010 * np.cos(cell * 1.7)
    d, a = np.sqrt(x * x + y * y), np.arctan2(y, x)
    rings = 0.5 + 0.5 * np.sin(2 * np.pi * (d * 110 + 0.35 * np.sin(a * 3 + cell) + 0.2 * np.sin(a * 7)))
    split = np.clip(1 - np.abs(np.sin((a - cell * 1.1) / 2)) * d * 260, 0, 1) * (d > 0.012)
    sh.h[rows] = 0.004 + 0.001 * rings - 0.004 * split
    c = rgb("#6A4C35") + (rgb("#8C7448") - rgb("#6A4C35")) * rings[..., None]
    sh.c[rows] = c * (1 - 0.6 * split - 0.25 * np.clip((d - 0.07) / 0.05, 0, 1))[..., None]
    # packed earth, with a few pebbles
    rows = slice(int(3.48 * PX), int(3.84 * PX))
    e = 0.5 * noise(24, 3, 3.48, 3.84) + 0.3 * noise(90, 9, 3.48, 3.84) + 0.2 * noise(500, 45, 3.48, 3.84)
    stone = np.clip((noise(170, 16, 3.48, 3.84) - 0.86) * 12, 0, 1)
    sh.h[rows] = 0.005 * e + 0.004 * stone
    sh.c[rows] = rgb("#7A6248") * (0.80 + 0.36 * e)[..., None] + 0.05 * stone[..., None]
    sh.r[rows] = 0.95
    rows = slice(int(3.84 * PX), N)
    sh.c[rows] *= (0.9 + 0.2 * noise(40, 4, 3.84, 4.0))[..., None]
    sh.c[int(3.935 * PX):] = rgb("#0C0A09")  # window and smoke openings
    sh.r[int(3.935 * PX):] = 1.0
    write("city_timber", sh, 0.012, {"boards": (0.0, 1.96, 0.32, 0.42)})


# --- output
def blur(a, sigma):
    """Gaussian blur that wraps (sigma in metres)."""
    f = np.fft.rfft2(a)
    fy, fx = np.fft.fftfreq(N)[:, None] * PX, np.fft.rfftfreq(N)[None, :] * PX
    return np.fft.irfft2(f * np.exp(-2 * (np.pi * sigma) ** 2 * (fx * fx + fy * fy)), s=a.shape).astype(np.float32)


def half(a):
    return (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4


def save(name, a):
    a = np.clip(a, 0, 1)
    px = np.ones((SIZE, SIZE, 4), np.float32)
    px[..., :3] = a
    img = bpy.data.images.new(name, SIZE, SIZE)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw, img.file_format = os.path.join(OUT, name + ".png"), "PNG"
    img.save()
    step = np.abs(np.diff(a, axis=1)).mean()
    seam = np.abs(a[:, 0] - a[:, -1]).mean()
    ok(name + " repeats along U", seam <= 1.5 * step + 1e-4, "seam %.4f, neighbours %.4f" % (seam, step))


def ok(name, cond, detail):
    print("TEX check %s %s: %s" % ("ok  " if cond else "FAIL", name, detail))
    if not cond:
        fails.append(name)


def write(name, sh, ao_depth, bright):
    cavity = 0.6 * (blur(sh.h, 0.006) - sh.h) + 0.4 * (blur(sh.h, 0.025) - sh.h)
    ao = np.clip(1 - np.maximum(cavity, 0) / ao_depth * 2.2, 0.25, 1)
    h = half(sh.h)
    du = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * (SIZE / SHEET) / 2
    dv = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * (SIZE / SHEET) / 2
    n = np.stack([-du, -dv, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    albedo = half(sh.c * (0.70 + 0.30 * ao)[..., None])
    save("T_%s_albedo" % name, albedo)
    save("T_%s_normal" % name, n * 0.5 + 0.5)
    save("T_%s_orm" % name, np.stack([half(ao), half(sh.r), np.zeros_like(h)], -1))
    for part, (v0, v1, lo, hi) in bright.items():
        m = lum(albedo[int(v0 * SIZE / SHEET):int(v1 * SIZE / SHEET)]).mean()
        ok("%s %s brightness" % (name, part), lo <= m <= hi, "%.3f (want %.2f-%.2f)" % (m, lo, hi))


os.makedirs(OUT, exist_ok=True)
for sheet in (thatch, timber):
    if not ARGS or sheet.__name__ in ARGS:
        rng = np.random.default_rng(1215)  # so one sheet alone comes out the same as both
        sheet()
if fails:
    sys.exit("TEX checks failed: %s" % fails)
