"""Repaints T_city_timber_albedo.png as eight wood looks with the same bands, so every model's UVs and the shared normal and
ORM sheets still fit. Writes one PNG of 4 x 2 layers, 1024 x 2048 each (grain runs along U, so U needs half the pixels).
    python wood_looks.py <T_city_timber_albedo.png> <out.png>"""
import sys
import numpy as np
from PIL import Image

SRC, OUT = sys.argv[1:3]
S, PX = 2048, 512
src = np.asarray(Image.open(SRC).convert("RGB"), np.float32)[::-1] / 255  # row 0 = V 0
W = np.array([.2126, .7152, .0722], np.float32)
BOARDS = [(i * .28, (i + 1) * .28) for i in range(7)]  # 6 = the door
ROUND, BARK = (1.96, 2.46), (2.46, 3.02)
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255

# name: six boards (light, dark), door, round poles, bark or None, then what is painted on:
# knots = per board band; runs = (colour, count, strength); blots = (colour, share, strength)
P = {
    "brown": dict(boards=["#8A6240 #5E412B", "#7C5637 #523825", "#9A7049 #6B4B31", "#7C5A3E #5E432F", "#6A4A33 #452F21", "#93765A #6A5340"], door="#A08463 #7D6347", poles="#6B4C34 #49331F", knots=2),
    "silver": dict(boards=["#A9997A #7E7056", "#B8A888 #8D7E62", "#98886A #70624A", "#A9997A #7E7056", "#C4B594 #988A6C", "#857658 #5F533C"], door="#7A5A40 #573E2B", poles="#7A6E58 #564C3A", knots=2, runs=("#4A4238", 5, .55)),
    "pitch": dict(boards=["#3B332C #211C19", "#332C27 #1C1816", "#453A30 #28211C", "#382F28 #1F1A17", "#5C4632 #35281D", "#2E2824 #1A1715"], door="#A88758 #7F623E", poles="#8A6B48 #634A31", knots=0, runs=("#120F0D", 7, .8)),
    "mended": dict(boards=["#D9B27A #B98F5A", "#6F523C #4B3626", "#7F6149 #594231", "#E2C08C #C49C66", "#6A4F3B #463325", "#8E7C62 #675A45"], door="#D3AD78 #AF8753", poles="#6B4C34 #49331F", knots=2),
    "smoked": dict(boards=["#4F3C2D #33261C", "#3B2D22 #231B15", "#584332 #3A2C20", "#2F241C #1B1611", "#47362A #2D221B", "#36291F #201913"], door="#2E231B #1B1510", poles="#271E18 #18120F", knots=2, runs=("#0E0B08", 6, .6)),
    "mossy": dict(boards=["#64553C #3E3325", "#4F4630 #302A1D", "#70614A #49402F", "#585036 #363020", "#52462F #32291C", "#625A3C #3C3625"], door="#6F6248 #4A4130", poles="#4D4A33 #2F2D20", bark="#5E6A3A #363B24", knots=1, blots=("#55592F", .28, .55)),
    "daubed": dict(boards=["#A88C62 #8A7150", "#9E8259 #816848", "#B0956C #927A57", "#A4875C #866C4A", "#957A53 #786041", "#AC9066 #8E7553"], door="#6A4C35 #48331F", poles="#5C422D #3E2C1D", knots=0, daub=.12),
    "lichen": dict(boards=["#786E56 #524A37", "#6C634C #48412F", "#817556 #5A5139", "#706852 #4B4534", "#8A7E62 #635945", "#635A44 #423B2B"], door="#8C7656 #66543B", poles="#6A614C #484130", bark="#7C7A62 #4E4C3E", knots=2, blots=("#988C64", .20, .50), blots2=("#8C7440", .04, .60)),
}
u = np.arange(S)[None, :] / PX


def noise(rng, nu, nv, rows):
    g = rng.random((nv + 2, nu)).astype(np.float32)
    x, y = np.arange(S) * nu / S, np.arange(rows)[:, None] * nv / rows
    xi, yi = x.astype(int), y.astype(int)
    f, h = (x - xi) ** 2 * (3 - 2 * (x - xi)), (y - yi) ** 2 * (3 - 2 * (y - yi))
    return ((g[yi, xi] * (1 - f) + g[yi, (xi + 1) % nu] * f) * (1 - h) + (g[yi + 1, xi] * (1 - f) + g[yi + 1, (xi + 1) % nu] * f) * h).astype(np.float32)


def over(c, col, k):
    return c + (rgb(col) - c) * np.clip(k, 0, 1)[..., None]


def paint(p, rng):
    out = src.copy()

    def recolour(band, pair):
        r = slice(round(band[0] * PX), round(band[1] * PX))
        light, dark = (rgb(q) for q in pair.split())
        L = src[r] @ W
        lo, hi = np.percentile(L, 14), np.percentile(L, 97)
        g = np.clip((L - lo) / (hi - lo), 0, 1)
        out[r] = (dark + (light - dark) * g[..., None]) * np.clip(L / lo, 0, 1)[..., None]  # splits and joints stay dark
        return r

    for i, (v0, v1) in enumerate(BOARDS):
        r = recolour((v0, v1), p["door"] if i == 6 else p["boards"][i])
        c, n = out[r], r.stop - r.start
        v = np.arange(n)[:, None] / PX
        near = lambda at: (u - at + 2) % 4 - 2  # distance along U that wraps, so the sheet repeats
        for _ in range(p["knots"]):
            a, b, s = rng.uniform(0, 4), rng.uniform(.06, .24), rng.uniform(.018, .034)
            d = np.sqrt((near(a) / 1.7) ** 2 + (v - b) ** 2) / s
            c *= 1 - .55 * np.clip(1.25 - d, 0, 1)[..., None] - .12 * (np.sin(d * 7) > .3)[..., None] * np.clip(2.6 - d, 0, 1)[..., None]
        if i == 6:
            continue
        if "daub" in p:  # clay smeared over the boards: it has dropped off in ragged patches, and wood shows through
            k = .65 * noise(rng, 8, 1, n) + .25 * noise(rng, 40, 4, n) + .1 * noise(rng, 200, 16, n)
            t = np.quantile(k, 1 - p["daub"])
            bare = np.clip((k - t) / .06, 0, 1)
            edge = np.clip(1 - np.abs(k - t) / .035, 0, 1)
            L = (src[r] @ W)[..., None]
            wood = rgb("#7A5C42") * L / L.mean()
            clay = c * .45 + rgb(p["boards"][i].split()[0]) * .55 * (.86 + .28 * noise(rng, 90, 9, n))[..., None]
            c[:] = clay + (wood - clay) * bare[..., None]
            c *= 1 - .3 * edge[..., None]
        if "runs" in p:  # water or pitch running down the grain
            col, count, strength = p["runs"]
            for _ in range(count):
                a, b, long, wide = rng.uniform(0, 4), rng.uniform(.03, .25), rng.uniform(.4, 1.3), rng.uniform(.012, .035)
                x = near(a) / long
                k = np.clip(1 - np.abs(v - b - .006 * np.sin(u * 9)) / wide, 0, 1) * np.where((x > 0) & (x < 1), np.minimum(x * 12, 1) * (1 - x), 0)
                c[:] = over(c, col, k * strength * 1.4)
        for key in ("blots", "blots2"):
            if key in p:
                col, share, strength = p[key]
                k = .45 * noise(rng, 12, 1, n) + .30 * noise(rng, 90, 7, n) + .25 * noise(rng, 330, 24, n)
                t = np.quantile(k, 1 - share)
                c[:] = over(c, col, np.clip((k - t) / .10, 0, 1) * strength * (.8 + .4 * noise(rng, 200, 18, n)))
    recolour(ROUND, p["poles"])
    if "bark" in p:
        recolour(BARK, p["bark"])
    return np.clip(out, 0, 1)


grid = np.zeros((2 * S, 4 * S // 2, 3), np.float32)
for i, (name, p) in enumerate(P.items()):
    a = paint(p, np.random.default_rng(1227 + i))
    b = a[:int(1.68 * PX)]
    step, seam = np.abs(np.diff(a, axis=1)).mean(), np.abs(a[:, 0] - a[:, -1]).mean()
    assert seam <= 2 * step + .002, "%s does not repeat along U: %.4f against %.4f" % (name, seam, step)
    print("LOOK %d %-7s mean #%02X%02X%02X lum %.3f, boards %s" % (i, name, *(int(q * 255) for q in b.mean((0, 1))), (b @ W).mean(), " ".join("%.2f" % (a[int(k * .28 * PX):int((k + 1) * .28 * PX)] @ W).mean() for k in range(6))))
    half = (a[:, 0::2] + a[:, 1::2]) / 2
    y, x = i // 4 * S, i % 4 * 1024
    grid[y:y + S, x:x + 1024] = half[::-1]
Image.fromarray((grid * 255 + .5).astype(np.uint8)).save(OUT, optimize=True)
