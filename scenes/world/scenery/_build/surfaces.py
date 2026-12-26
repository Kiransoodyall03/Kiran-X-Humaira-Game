"""Draws the bark sheet (four barks side by side, 512 px/m), the rock tile and the three ground tiles.

    python -I source_art/characters/guardian/scripts/blender_run.py scenes/world/scenery/_build/surfaces.py [bark|rock|clay|gravel|sand|mud|crowns|clouds]

Writes textures/T_scenery_<sheet>_{albedo,normal}.png. Every pattern is computed, no photos. Each bark wraps round its own
quarter of the sheet and repeats every 2 m up the trunk; the other tiles repeat both ways every 2 m.
Ground tiles keep their height in the albedo's alpha, so shaders/ground.gdshader can fill dips first. Exits 1 if one doesn't.
"""
import os
import sys

import bpy
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "textures")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
rng = np.random.default_rng(21)
fails = []


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def noise(shape, ny, nx, wx=0.0, wy=0.0):
    """Smooth 0-1 noise that repeats both ways, ny x nx cells; wx, wy push the lookup about (in cells)."""
    g = rng.random((ny, nx)).astype(np.float32)
    y = np.arange(shape[0])[:, None] * ny / shape[0] + wy
    x = np.arange(shape[1])[None, :] * nx / shape[1] + wx
    y, x = np.broadcast_arrays(y, x)
    yi, xi = np.floor(y).astype(int), np.floor(x).astype(int)
    fy, fx = y - yi, x - xi
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b = g[yi % ny, xi % nx], g[yi % ny, (xi + 1) % nx]
    c, d = g[(yi + 1) % ny, xi % nx], g[(yi + 1) % ny, (xi + 1) % nx]
    return ((a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy).astype(np.float32)


def cells(shape, ny, nx, jitter=0.8, warp=(0, 0)):
    """Distance to the nearest cell border (0 at a crack), each cell's random number and the distance to its middle, repeating both ways."""
    ox, oy, val = rng.uniform(0, jitter, (ny, nx)), rng.uniform(0, jitter, (ny, nx)), rng.random((ny, nx))
    y = np.arange(shape[0])[:, None] * ny / shape[0] + warp[0]
    x = np.arange(shape[1])[None, :] * nx / shape[1] + warp[1]
    y, x = np.broadcast_arrays(y, x)
    yi, xi = np.floor(y).astype(int), np.floor(x).astype(int)
    d1, d2, v = np.full(y.shape, 9.0), np.full(y.shape, 9.0), np.zeros(y.shape)
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            cy, cx = (yi + j) % ny, (xi + i) % nx
            d = np.hypot(yi + j + oy[cy, cx] - y, xi + i + ox[cy, cx] - x)
            near = d < d1
            d2 = np.where(near, d1, np.minimum(d2, d))
            v, d1 = np.where(near, val[cy, cx], v), np.where(near, d, d1)
    return (d2 - d1).astype(np.float32), v.astype(np.float32), d1.astype(np.float32)


def mix(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[..., None]


def bark():
    s = (1024, 512)
    hs, cs = [], []
    # evergreen oak: grey, nearly smooth, shallow upright cracks, pale lichen
    w = noise(s, 4, 3) * 1.6
    f = 1 - np.abs(noise(s, 6, 22, wx=w) * 2 - 1)
    g = noise(s, 24, 60, wx=w)
    crack = np.clip((f - 0.86) / 0.14, 0, 1)
    lichen = np.clip((noise(s, 7, 4) * 0.7 + noise(s, 40, 22) * 0.3 - 0.58) * 7, 0, 1)
    c = mix(rgb("#5F574C"), rgb("#7B7264"), 0.6 * g + 0.4 * noise(s, 5, 4))
    c = mix(c, rgb("#8E9282"), lichen * 0.55) * (1 - 0.55 * crack)[..., None]
    hs.append(0.4 * g - 1.2 * crack + 0.3 * lichen)
    cs.append(c)
    # cedar: red-brown, long fibrous strips
    w = noise(s, 3, 3) * 1.2
    strip = noise(s, 2, 26, wx=w)
    fibre = noise(s, 5, 110, wx=w * 3)
    edge = np.clip(1 - np.abs(noise(s, 3, 30, wx=w) * 2 - 1) * 7, 0, 1)
    c = mix(rgb("#5C4030"), rgb("#8E6448"), 0.55 * strip + 0.45 * fibre)
    c = mix(c, rgb("#8A7C6C"), (noise(s, 5, 14, wx=w) - 0.55) * 1.6) * (1 - 0.6 * edge)[..., None]
    hs.append(0.9 * strip + 0.5 * fibre - 1.0 * edge)
    cs.append(c)
    # red pine: tortoise-shell plates with dark cracks; the shader reddens the upper trunk
    border, v, _ = cells(s, 13, 5, warp=(noise(s, 10, 8) * 0.5, noise(s, 14, 7) * 0.5))
    crack = np.clip(1 - border / 0.16, 0, 1)
    flake = noise(s, 34, 26)
    c = mix(rgb("#74594A"), rgb("#A07C66"), 0.55 * v + 0.45 * flake) * (1 - 0.62 * crack)[..., None]
    hs.append(1.3 * np.clip(border / 0.3, 0, 1) + 0.5 * v + 0.35 * flake)
    cs.append(c)
    # smooth pale bark (camellia, zelkova, young trees): faint bands and breathing pores
    pore = np.clip((noise(s, 90, 16) - 0.80) * 6, 0, 1)
    c = mix(rgb("#857A69"), rgb("#A1967F"), 0.5 * noise(s, 9, 5) + 0.3 * noise(s, 40, 8) + 0.2 * noise(s, 60, 50))
    c = c * (1 - 0.35 * pore)[..., None]
    hs.append(0.5 * noise(s, 30, 8) + 0.5 * pore)
    cs.append(c)
    write("bark", np.concatenate(cs, 1), np.concatenate(hs, 1), 0.0035, 512, bands=4)


def rock():
    """Gabbro and granite of the eastern hills: speckled grey, with rusty weathering and shallow pits."""
    s = (1024, 1024)
    broad = 0.6 * noise(s, 4, 4) + 0.4 * noise(s, 9, 9)
    grain, fine = noise(s, 90, 90), noise(s, 260, 260)
    border, v, _ = cells(s, 7, 8, warp=(noise(s, 6, 6) * 0.8, noise(s, 6, 6) * 0.8))
    crack = np.clip(1 - border / 0.05, 0, 1) * np.clip((noise(s, 5, 5) - 0.5) * 4, 0, 1)
    c = mix(rgb("#6C6B66"), rgb("#94918A"), 0.65 * broad + 0.35 * grain)
    c = mix(c, rgb("#3F403E"), np.clip((fine - 0.70) * 5, 0, 1) * 0.55)  # dark crystals
    c = mix(c, rgb("#B9B5AA"), np.clip((noise(s, 230, 230) - 0.76) * 6, 0, 1) * 0.5)  # pale crystals
    c = mix(c, rgb("#8A7257"), np.clip((noise(s, 5, 6) - 0.55) * 3, 0, 1) * 0.45)  # rust
    c = c * (1 - 0.5 * crack)[..., None]
    write("rock", c, 1.6 * broad + 0.35 * grain + 0.12 * fine - 0.8 * crack, 0.010, 512)


def marks(shape, n, length, width, soft, wander=1.0):
    """n long soft dents or straws lying about at random, 0-1, repeating both ways; sizes in pixels."""
    out = np.zeros(shape, np.float32)
    for _ in range(n):
        ll, w, a = length * rng.uniform(0.6, 1.3), width * rng.uniform(0.8, 1.2), rng.uniform(0, np.pi) * wander
        m = int(ll / 2 + w + soft + 2)
        yy, xx = np.mgrid[-m:m + 1, -m:m + 1]
        u, v = xx * np.cos(a) + yy * np.sin(a), yy * np.cos(a) - xx * np.sin(a)
        d = np.hypot(np.maximum(np.abs(u) - ll / 2 + w / 2, 0), v) - w / 2
        cy, cx = rng.integers(0, shape[0]), rng.integers(0, shape[1])
        iy, ix = (yy + cy) % shape[0], (xx + cx) % shape[1]
        out[iy, ix] = np.maximum(out[iy, ix], np.clip(0.5 - d / soft, 0, 1))
    return out


def clay():
    """Yellow-brown trodden clay: soft lumps, old footprints, fine cracks, a few pebbles and dropped straw."""
    s = (1024, 1024)
    broad, fine = 0.6 * noise(s, 5, 5) + 0.4 * noise(s, 13, 13), noise(s, 200, 200)
    lump, lv, _ = cells(s, 24, 24, warp=(noise(s, 20, 20) * 0.9, noise(s, 20, 20) * 0.9))
    lump = np.clip(lump / 0.5, 0, 1) ** 0.5
    border, _, _ = cells(s, 13, 12, warp=(noise(s, 14, 14) * 1.3, noise(s, 14, 14) * 1.3))
    crack = np.clip(1 - border / 0.045, 0, 1) * np.clip((noise(s, 4, 4) - 0.45) * 4, 0, 1)
    feet = marks(s, 15, 105, 46, 46)
    _, pv, mid = cells(s, 48, 48, jitter=0.6)
    peb = np.clip((0.34 - mid) / 0.16, 0, 1) * (pv > 0.95)
    straw = marks(s, 80, 34, 1.6, 1.2)
    c = mix(rgb("#7E6343"), rgb("#A08560"), 0.45 * broad + 0.25 * lv + 0.3 * fine)
    c = mix(c, rgb("#B39A74"), (broad - 0.5) * 1.4 * lump)  # pale dry crust on the high spots
    c = c * (1 - 0.45 * crack)[..., None] * (1 - 0.09 * feet)[..., None]
    c = mix(c, mix(rgb("#8A847A"), rgb("#B5AA98"), (pv * 37) % 1), peb)
    c = mix(c, rgb("#BFA46A"), straw * 0.75)
    write("clay", c, 0.55 * broad + 0.16 * lump + 0.05 * fine - 0.45 * crack - 0.30 * feet + 0.30 * peb + 0.06 * straw, 0.022, 512, height=True)


def gravel():
    """River gravel of the fan: tan granite, dark gabbro and pale quartz stones of 1-6 cm lying in grey sand."""
    s = (1024, 1024)
    h, c = np.zeros(s, np.float32), mix(rgb("#83796A"), rgb("#A1967F"), noise(s, 230, 230))
    for n, keep, tall in ((110, 0.2, 0.30), (62, 0.35, 0.55), (34, 0.45, 1.0)):  # small stones first, big ones on top
        border, v, mid = cells(s, n, n, jitter=0.7, warp=(noise(s, n, n) * 0.5, noise(s, n, n) * 0.5))
        round_ = np.minimum((border - 0.06) / 0.4, (0.62 - mid) / 0.42)  # a rounded stone, not a paving slab
        dome = np.clip(round_, 0, 1) ** 0.5 * (v > keep)
        k = (v * 91.7) % 1
        stone = mix(rgb("#8C7C64"), rgb("#B3A283"), (v * 53.3) % 1)
        stone = np.where((k < 0.28)[..., None], mix(rgb("#55554F"), rgb("#76756E"), (v * 17.1) % 1), stone)
        stone = np.where((k > 0.93)[..., None], rgb("#C9C2B2"), stone) * (0.86 + 0.28 * noise(s, 180, 180))[..., None]
        on = np.clip(dome * 4, 0, 1)
        c = mix(c * (1 - 0.35 * (round_ < 0.12) * (v > keep))[..., None], stone, on)
        h = np.maximum(h, tall * dome * (0.75 + 0.25 * k))
    write("gravel", c, h, 0.018, 512, height=True)


def sand():
    """Grey flood sand of crushed granite: low ripples, dark mica flecks, drying crust."""
    s = (1024, 1024)
    y = np.arange(1024)[:, None] / 1024
    warp = (noise(s, 4, 4) * 1.4 + noise(s, 9, 9) * 0.5)
    ripple = 0.5 + 0.5 * np.sin((y * 15 + warp) * 2 * np.pi)
    ripple = ripple.astype(np.float32) ** 1.6 * np.clip((noise(s, 3, 3) - 0.25) * 2, 0.15, 1)
    grain, broad = noise(s, 420, 420), noise(s, 6, 6)
    c = mix(rgb("#958A76"), rgb("#B7AD98"), 0.45 * broad + 0.3 * ripple + 0.25 * grain)
    c = mix(c, rgb("#4C4A45"), np.clip((noise(s, 380, 380) - 0.86) * 9, 0, 1) * 0.7)
    write("sand", c, 0.75 * ripple + 0.35 * broad + 0.08 * grain, 0.009, 512, height=True)


def mud():
    """Mud churned by bare feet: overlapping prints every way, with pushed-up rims and a wet film in the deep ones."""
    s = (1024, 1024)
    broad, fine = 0.55 * noise(s, 6, 6) + 0.45 * noise(s, 17, 17), noise(s, 150, 150)
    h = 0.5 * broad
    yy, xx = np.mgrid[-90:91, -90:91].astype(np.float32)
    for k in range(120):
        a = rng.uniform(0, 2 * np.pi)
        u, v = xx * np.cos(a) + yy * np.sin(a), (yy * np.cos(a) - xx * np.sin(a)) * (1 if k % 4 < 2 else -1)
        parts = [((-40, 0), (22, 17)), ((-8, 5), (26, 12)), ((26, 0), (22, 24))] + [((54 - 2.2 * t * t, -17 + 9 * t), (6 + 3 * (t == 0), 5 + 2 * (t == 0))) for t in range(5)]
        d = np.min([np.hypot((u - c[0]) / r[0], (v - c[1]) / r[1]) for c, r in parts], 0)  # 1 at the print's edge
        deep = rng.uniform(0.35, 0.8) * np.clip((1.1 - d) / 0.6, 0, 1)
        rim = 0.16 * np.exp(-((d - 1.35) / 0.28) ** 2)
        cy, cx = rng.integers(0, 1024, 2)
        iy, ix = np.ix_(np.arange(cy - 90, cy + 91) % 1024, np.arange(cx - 90, cx + 91) % 1024)
        here = h[iy, ix]
        h[iy, ix] = here * (1 - np.clip(deep * 1.4, 0, 1)) + np.clip(deep * 1.4, 0, 1) * (0.28 - 0.55 * deep) + rim * (1 - np.clip(deep * 3, 0, 1))
    c = mix(rgb("#765B3F"), rgb("#947950"), 0.75 * np.clip((h + 0.1) / 0.75, 0, 1) + 0.25 * fine)
    c = c * (0.84 + 0.16 * np.clip((h + 0.15) / 0.45, 0, 1))[..., None]
    write("mud", c, h + 0.04 * fine, 0.022, 512, height=True)


def crowns():
    """A wood seen from above, for far slopes: domed tree crowns of three sizes, dark between them. Alpha = each crown's own number. Covers 120 m."""
    s = (1024, 1024)
    h, own = np.zeros(s, np.float32), np.zeros(s, np.float32)
    for n, high in ((13, 1.0), (19, 0.80), (27, 0.62)):  # big crowns stand over small ones
        w = (noise(s, 40, 40) * 0.5, noise(s, 40, 40) * 0.5)
        _, v, d = cells(s, n, n, 0.9, w)
        dome = np.sqrt(np.clip(1 - (d / 0.62) ** 2, 0, 1)) * high * (0.75 + 0.35 * v)
        own, h = np.where(dome > h, v, own), np.maximum(h, dome)
    leaf = 0.55 * noise(s, 110, 110) + 0.45 * noise(s, 230, 230)
    h = h + 0.16 * leaf * (h > 0.05)
    lit = np.clip(0.10 + 0.62 * h + 0.16 * (leaf - 0.5) + 0.16 * (own - 0.5), 0, 1)
    write("crowns", np.repeat(lit[..., None], 3, -1), h, 3.2, 1024 / 120, height=own)


def clouds():
    """Broken fair-weather cloud over the whole land, painted by looking up through a real layer of it: 360 degrees round, 60 up
    (the first row is the horizon). Bases 1.2 km up, just over the western mountains. Red = how lit, alpha = cover."""
    h, w = 640, 2560
    a, up = np.arange(w) * 2 * np.pi / w, np.radians((np.arange(h) + 0.5) * 60 / h)
    dx, dy = np.sin(a)[None] / np.tan(up)[:, None], np.cos(a)[None] / np.tan(up)[:, None]  # metres outward for each metre up
    tables = [rng.random((64, 64)).astype(np.float32) for _ in range(6)]

    def lattice(k, x, y, cell):
        g, u, v = tables[k], x / cell, y / cell
        i, j = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32)
        fu, fv = (u - i).astype(np.float32), (v - j).astype(np.float32)
        fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
        p, q = g[j & 63, i & 63], g[j & 63, (i + 1) & 63]
        r, s_ = g[(j + 1) & 63, i & 63], g[(j + 1) & 63, (i + 1) & 63]
        return (p + (q - p) * fu) * (1 - fv) + (r + (s_ - r) * fu) * fv

    base, deep, steps = 1200.0, 800.0, 22
    dither = rng.random((h, w)).astype(np.float32)  # each ray steps at its own heights, or the steps show as stripes

    def thick(x, y, z, fine=True):
        t = (z - base) / deep
        bx, by = x + 900 * (lattice(5, x, y, 1700) - 0.5), y + 900 * (lattice(5, y + 7000, x, 1700) - 0.5)  # bent, or the noise's square grid shows as straight edges
        heap = 0.55 * lattice(0, bx, by, 2600) + 0.45 * lattice(1, bx * 0.8 + by * 0.6, by * 0.8 - bx * 0.6, 1050)
        d = heap - 0.690 - 0.16 * np.clip(2.6 - np.hypot(x, y) / 1500, 0, 1) - 0.30 * t ** 1.6 - 0.25 * np.clip(0.10 - t, 0, 1)
        if fine:  # billows: the same noise folded, sliding with height so no two levels match
            d = d + 0.20 * (0.5 - np.abs(lattice(2, x + z * 0.6, y - z * 0.5, 520) * 2 - 1)) + 0.15 * (0.5 - np.abs(lattice(3, x - z * 0.7, y + z * 0.4, 230) * 2 - 1)) + 0.09 * (0.5 - np.abs(lattice(4, x + z, y + z, 95) * 2 - 1))
        return d
    through, light = np.ones((h, w), np.float32), np.zeros((h, w), np.float32)
    for i in range(steps):
        z = base + deep * (i + dither) / steps
        x, y = dx * z, dy * z
        d = np.clip(thick(x, y, z) * 7, 0, 1)
        shade = np.clip(thick(x + 420, y + 300, z + 260, False) * 4.5, 0, 1)  # cloud between here and the sun
        glow = np.clip(0.04 + 0.62 * (z - base) / deep + 0.46 * (1 - shade), 0, 1)
        stop = 1 - np.exp(-d * 1.15)
        light += through * stop * glow
        through *= 1 - stop
    for a in (through, light):  # smooths the grain the uneven steps leave
        a[1:-1] = (a[:-2] + 2 * a[1:-1] + a[2:]) / 4
        a[:] = (np.roll(a, 1, 1) + 2 * a + np.roll(a, -1, 1)) / 4
    cover = 1 - through
    lit = np.where(cover > 0.01, light / np.maximum(cover, 0.01), 0.8)
    x, y = dx * 7000 + 5000, dy * 7000  # and thin rippled cloud far above it
    ripple = np.clip((0.6 * lattice(2, x + y * 0.35, y * 2.6, 900) + 0.4 * lattice(3, x, y * 1.8, 380) - 0.42) * 2.4, 0, 1) * np.clip((lattice(5, x, y, 9000) - 0.45) * 3.5, 0, 1) * 0.42
    lit = (lit * cover + 0.95 * ripple * (1 - cover)) / np.maximum(cover + ripple * (1 - cover), 1e-3)
    cover = cover + ripple * (1 - cover)
    lit = np.where(cover > 0.02, lit, 0.95)  # empty sky counts as lit, or its black bleeds into the clouds' edges
    img = bpy.data.images.new("clouds", w, h, alpha=True)
    img.alpha_mode = "CHANNEL_PACKED"
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.stack([lit, lit, lit, cover], -1).astype(np.float32).clip(0, 1).ravel())
    img.filepath_raw, img.file_format = os.path.join(OUT, "T_scenery_clouds.png"), "PNG"
    img.save()
    print("SCENERY clouds: %d%% of the band is covered" % (100 * cover.mean()))


def write(name, c, h, depth, px, bands=1, height=False):
    alpha = height[..., None] if isinstance(height, np.ndarray) else ((h - h.min()) / (h.max() - h.min()))[..., None] if height else np.ones((*h.shape, 1))
    h = h * depth
    w = h.shape[1] // bands
    du = np.concatenate([np.roll(q, -1, 1) - np.roll(q, 1, 1) for q in np.split(h, bands, 1)], 1) * px / 2
    dv = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * px / 2
    n = np.stack([-du, -dv, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    for what, a in (("albedo", c), ("normal", n * 0.5 + 0.5)):
        a = np.clip(a, 0, 1).astype(np.float32)
        for ax, parts in ((0, [a]), (1, np.split(a, bands, 1))):
            step = np.mean([np.abs(np.diff(q, axis=ax)).mean() for q in parts])
            seam = np.mean([np.abs(np.take(q, 0, ax) - np.take(q, -1, ax)).mean() for q in parts])
            good = seam <= 1.6 * step + 1e-3
            print("SCENERY check %s %s %s repeats along %s: seam %.4f, neighbours %.4f" % ("ok  " if good else "FAIL", name, what, "vu"[ax], seam, step))
            if not good:
                fails.append(name)
        img = bpy.data.images.new(name + what, a.shape[1], a.shape[0], alpha=True)
        img.alpha_mode = "CHANNEL_PACKED"  # alpha is height, not see-through
        img.colorspace_settings.name = "Non-Color"
        img.pixels.foreach_set(np.concatenate([a, alpha if what == "albedo" else np.ones_like(alpha)], -1).astype(np.float32).ravel())
        img.filepath_raw, img.file_format = os.path.join(OUT, "T_scenery_%s_%s.png" % (name, what)), "PNG"
        img.save()


for sheet in (bark, rock, clay, gravel, sand, mud, crowns, clouds):
    if not ARGS or sheet.__name__ in ARGS:
        if sheet in (crowns, clouds):
            rng = np.random.default_rng(21)  # the same picture whether it is made alone or after the others
        sheet()
if fails:
    sys.exit("SCENERY sheets don't repeat: %s" % fails)
