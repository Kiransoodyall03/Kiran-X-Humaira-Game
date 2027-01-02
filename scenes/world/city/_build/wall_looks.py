"""Paints what the city's walls are made of besides boards: fieldstone, river cobbles set in clay, clay plaster, woven reed.
Writes T_wall_looks.png (colour) and T_wall_looks_normal.png next to T_wood_looks.png: 2 x 2 layers of 1024 x 1024, each 2.4 m
of wall, repeating both ways. city_timber.gdshader lays them over the wall boards; MATS in layout_common.gd says where.
    python scenes/world/city/_build/wall_looks.py"""
import os
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures")
N, SIZE = 1024, 2.4
rng = np.random.default_rng(1027)
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
Y, X = np.mgrid[0:N, 0:N].astype(np.float32) * (SIZE / N)  # metres, Y up


def noise(cells_x, cells_y):
    g = rng.random((cells_y, cells_x)).astype(np.float32)
    x, y = np.arange(N) * cells_x / N, np.arange(N)[:, None] * cells_y / N
    xi, yi = x.astype(int), y.astype(int)
    f, h = (x - xi) ** 2 * (3 - 2 * (x - xi)), (y - yi) ** 2 * (3 - 2 * (y - yi))
    x1, y1 = (xi + 1) % cells_x, (yi + 1) % cells_y
    return (g[yi, xi] * (1 - f) + g[yi, x1] * f) * (1 - h) + (g[y1, xi] * (1 - f) + g[y1, x1] * f) * h


def fine():
    return .5 * noise(24, 24) + .3 * noise(80, 80) + .2 * noise(256, 256)


def stones(rows, wide, jitter, flat):
    """Cells laid in rough courses. Returns which stone each pixel is in, and how deep inside it (0 = the joint)."""
    pts = []
    for r in range(rows):
        n = max(3, round(SIZE / wide * rng.uniform(.8, 1.25)))
        for k in range(n):
            pts.append(((k + .5 * (r % 2) + rng.uniform(-jitter, jitter)) * SIZE / n, (r + .5 + rng.uniform(-jitter, jitter) * .6) * SIZE / rows))
    near, second, who = np.full((N, N), 9e9, np.float32), np.full((N, N), 9e9, np.float32), np.zeros((N, N), int)
    wx, wy = X + .05 * (noise(14, 14) - .5), Y + .05 * (noise(14, 14) - .5)
    for i, (px, py) in enumerate(pts):
        dx, dy = (wx - px + 1.5 * SIZE) % SIZE - SIZE / 2, (wy - py + 1.5 * SIZE) % SIZE - SIZE / 2
        d = np.sqrt((dx / flat) ** 2 + dy ** 2)
        closer = d < near
        second = np.where(closer, near, np.minimum(second, d))
        who[closer] = i
        near = np.minimum(near, d)
    return who, second - near, len(pts)


def shade(height, strength):
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * N / SIZE / 2
    gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * N / SIZE / 2
    n = np.dstack([-gx * strength, -gy * strength, np.ones_like(gx)])
    return n / np.linalg.norm(n, axis=2, keepdims=True)


def masonry(rows, wide, flat, joint, round_, cols, mortar, mortar_h):
    who, inside, n = stones(rows, wide, .28, flat)
    k = np.clip((inside - joint) / round_, 0, 1)
    body = np.sqrt(1 - (1 - k) ** 2)
    f = fine()
    tone = np.array([rgb(cols[i % len(cols)]) * rng.uniform(.80, 1.15) for i in range(n)], np.float32)[who]
    lean = rng.uniform(-.05, .05, (n, 2))[who]  # no two faces quite in line
    height = body * .045 + k * (lean[..., 0] * np.sin(X * 2.62) + lean[..., 1] * np.sin(Y * 2.62)) * .25 + .006 * f
    col = tone * (.72 + .5 * f)[..., None] * (.62 + .38 * body)[..., None]
    lichen = np.clip((noise(9, 9) * .6 + noise(60, 60) * .4 - .62) / .08, 0, 1) * k
    col += (rgb("#9A9468") - col) * (.45 * lichen)[..., None]
    gap = k <= 0
    col[gap] = (rgb(mortar) * (.75 + .5 * f)[..., None])[gap]
    return col, np.where(gap, mortar_h + .006 * f, height)


def clay():
    f, big = fine(), noise(5, 5)
    col = rgb("#B79B72") * (.82 + .28 * f + .14 * (big - .5))[..., None]
    height = .012 * noise(7, 7) + .004 * f
    for _ in range(900):  # chopped straw
        x, y, a, l = rng.uniform(0, SIZE), rng.uniform(0, SIZE), rng.uniform(0, 3.14), rng.uniform(.02, .06)
        t = np.linspace(-l / 2, l / 2, 40)
        i, j = ((y + np.sin(a) * t) * N / SIZE).astype(int) % N, ((x + np.cos(a) * t) * N / SIZE).astype(int) % N
        col[i, j] = rgb("#D9C591") if rng.random() < .6 else rgb("#7D6544")
        height[i, j] += .002
    _, crack, _ = stones(5, .55, .45, 1.0)
    line = np.clip(1 - crack / .012, 0, 1) * (noise(6, 6) > .48)
    col *= (1 - .55 * line)[..., None]
    height -= .010 * line
    fallen = np.clip((.65 * noise(4, 4) + .25 * noise(20, 20) + .1 * noise(90, 90) - .68) / .03, 0, 1)  # the coat dropped: twigs behind
    twig = .5 + .5 * np.sin(Y * 2 * np.pi * 30 / SIZE)
    under = rgb("#6E5638") * (.45 + .7 * twig)[..., None]
    col += (under - col) * fallen[..., None]
    return col, height + fallen * (-.030 + .012 * twig)


def reed():
    """Split reed woven over and under in a slant, so it can't be taken for boards from afar; a rod across every 0.8 m."""
    n = 44  # strips each way, 5.5 cm wide
    gx, gy = X * n / SIZE, Y * n / SIZE
    i, j = gx.astype(int) % n, gy.astype(int) % n
    level = (i + j) % 4 < 2  # two over, two under
    t = np.where(level, gy % 1, gx % 1)
    along = np.where(level, gx, gy)
    round_ = np.sqrt(np.clip(1 - (2 * t - 1) ** 2 * .92, 0, 1))
    tone = np.where(level, rng.uniform(.80, 1.10, n)[j] * 1.02, rng.uniform(.72, 1.02, n)[i] * .86)
    col = rgb("#BBA778") * (tone * (.55 + .45 * round_) * (.80 + .4 * fine()) * (1 - .08 * (np.sin(along * 23) > .6)))[..., None]
    height = .010 * round_ + .004 * level
    for k in range(3):
        d = np.abs(Y - (.4 + .8 * k) - .012 * np.sin(X * 2 * np.pi * 3 / SIZE + k))
        rod = np.sqrt(np.clip(1 - (d / .022) ** 2, 0, 1))
        on = rod > 0
        col[on] = (rgb("#6B5238") * (.5 + .6 * rod)[..., None])[on]
        height = np.maximum(height, .035 * rod)
    return col, height


LAYERS = [
    masonry(11, .34, 1.45, .006, .045, ["#857C6C", "#746D60", "#958A76", "#6A665C", "#8A7B66", "#7B7668"], "#4A4034", -.006),
    masonry(14, .21, 1.25, .030, .045, ["#8C8272", "#9C907C", "#77705F", "#A59781", "#82735E"], "#8E7452", .012),
    clay(), reed()]
colour, normal = np.zeros((2 * N, 2 * N, 3), np.float32), np.zeros((2 * N, 2 * N, 3), np.float32)
for i, (c, h) in enumerate(LAYERS):
    seam, step = np.abs(c[:, 0] - c[:, -1]).mean(), np.abs(np.diff(c, axis=1)).mean((0, 2)).max()
    assert seam < 1.2 * step + .01, "layer %d does not repeat: %.3f against %.3f" % (i, seam, step)
    y, x = i // 2 * N, i % 2 * N
    colour[y:y + N, x:x + N] = c[::-1]  # pictures count rows from the top
    normal[y:y + N, x:x + N] = shade(h, 1.0)[::-1] * .5 + .5
    print("WALL %d mean lum %.3f" % (i, (c @ np.array([.2126, .7152, .0722])).mean()))
for name, a in (("T_wall_looks.png", colour), ("T_wall_looks_normal.png", normal)):
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, name), optimize=True)
