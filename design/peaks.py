# /// script
# dependencies = ["numpy"]
# ///
"""Draws static/images/constellation.webp: made-up snowy peaks at dusk, in the colors of the homepage hero photo, behind the homepage services diagram.

The peaks stay in the bottom 40% so the constellation above never touches them, and the sky there stays dark enough for the star colors.
Run from the repo root (needs ImageMagick): uv run design/peaks.py
"""
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

W, H, SS = 1500, 1200, 2  # final size; drawn SS times larger, then shrunk for smooth edges
OUT = "static/images/constellation.webp"
if len(sys.argv) > 1:  # quick half-size preview: uv run design/peaks.py /tmp/preview.png
    W, H, SS, OUT = 750, 600, 1, sys.argv[1]
rng = np.random.default_rng(7)
TABLE = rng.random((256, 256))


def noise(x, z):
    """Smooth random bumps, 0 to 1, with their slopes."""
    xi, zi = np.floor(x).astype(int), np.floor(z).astype(int)
    fx, fz = x - xi, z - zi
    u, v = fx**3 * (fx * (fx * 6 - 15) + 10), fz**3 * (fz * (fz * 6 - 15) + 10)
    du, dv = 30 * fx**2 * (fx - 1) ** 2, 30 * fz**2 * (fz - 1) ** 2
    a, b = TABLE[xi & 255, zi & 255], TABLE[(xi + 1) & 255, zi & 255]
    c, d = TABLE[xi & 255, (zi + 1) & 255], TABLE[(xi + 1) & 255, (zi + 1) & 255]
    k = a - b - c + d
    return a + (b - a) * u + (c - a) * v + k * u * v, du * (b - a + k * v), dv * (c - a + k * u)


def rough(x, z, octaves):
    """Worn mountain rock: small detail fades where the ground is already steep."""
    total, amp, sx, sz = 0, 1, 0, 0
    for _ in range(octaves):
        n, dx, dz = noise(x, z)
        sx, sz = sx + dx * amp, sz + dz * amp
        total = total + amp * (1 - np.abs(2 * n - 1)) / (1 + .6 * (sx * sx + sz * sz))
        amp *= .43
        x, z = 1.6 * x - 1.2 * z + 13.7, 1.2 * x + 1.6 * z + 5.1
    return total


# Each peak: left-right place (-1 to 1 across the picture), distance, height, width
PEAKS = [(-1.02, 11.5, 2.3, 3.2), (-.55, 10.4, 2.6, 3.0), (-.2, 12, 2.4, 2.6), (.14, 10.2, 3.0, 3.3), (.5, 11.8, 2.55, 2.8), (.88, 10.8, 2.75, 3.2)]
SPREAD = .5  # half the picture's width at distance 1


def ground(x, z):
    wx = x + .35 * (noise(x * .9 + 40, z * .9)[0] - .5)
    wz = z + .35 * (noise(x * .9, z * .9 + 70)[0] - .5)
    top = 0
    for i, (px, pz, h, w) in enumerate(PEAKS):
        dx, dz = wx - px * SPREAD * pz, (wz - pz) * .8
        r = np.hypot(dx, dz) / w
        r = r * (.8 + .5 * np.abs(np.sin(2 * np.arctan2(dz, dx) + i * 1.3 + .8 * r)))  # four ridges running up to each summit
        top = np.maximum(top, h * (.55 * np.exp(-3.2 * r) + .5 * (1 - r).clip(0)))
    r = rough(wx * .8 + 3, wz * .8, 8)
    hills = .32 * rough(x * .45 + 20, z * .45, 6) * np.clip((z - 2.2) / 2, 0, 1)
    return top * (.66 + .27 * r) + hills


def mix(a, b, t):
    return a + (b - a) * t[..., None]


def rgb(s):
    return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float)


def mountains(sx, h):
    """Follow each column of the picture out into the land, and keep the first ground it meets."""
    z = 2.2 * (15 / 2.2) ** np.linspace(0, 1, 1500)
    Z = np.ones(len(sx))[:, None] * z
    X = sx[:, None] * SPREAD * Z
    G = ground(X, Z)
    e = .006
    gx, gz = (ground(X + e, Z) - G) / e, (ground(X, Z + e) - G) / e
    cam, horizon, zoom = .95, .89, 1.25
    Y = (horizon - (G - cam) / Z * zoom) * h
    near = np.minimum.accumulate(Y, axis=1)
    flat = np.sqrt(1 + gx**2 + gz**2)
    nx, ny, nz = -gx / flat, 1 / flat, -gz / flat
    sun = np.clip(nx * .80 + ny * .30 + nz * .50, 0, 1)  # last light, low on the right
    up = .5 + .5 * ny
    grain = noise(X * 5, Z * 5)[0]
    snow = np.clip((ny - .42 + .2 * (grain - .5)) * 4, 0, 1) * np.clip((G - .7 - .35 * grain) * 2, 0, 1)
    rock = rgb("0f1530") * up[..., None] + rgb("5a4358") * (sun * .55)[..., None]
    white = rgb("55628e") * (up**2)[..., None] + rgb("c08f98") * (sun**1.3 * .85)[..., None]
    land = mix(rock, white, snow)
    land = mix(land, rgb("3a3a5c"), np.clip((Z - 6) / 26, 0, .3))  # haze far away
    land = land * np.clip((G - .1) / 1.1, .12, 1)[..., None]  # valleys sink into the night
    rows = np.arange(h)
    k = np.stack([np.searchsorted(-n, -rows, side="left") for n in near], 1)
    return land[np.arange(len(sx)), np.minimum(k, len(z) - 1)], k < len(z)


def main():
    w, h = W * SS, H * SS
    sx = np.linspace(-1, 1, w)
    v = np.linspace(0, 1, h)[:, None] * np.ones(w)
    u = np.ones(h)[:, None] * sx

    # Sky: navy at the top left to lilac, then pink and orange low on the right, like the hero photo
    stops, colors = [0, .3, .52, .64, .76, .86], [rgb(c) for c in ("0c1330", "1c2547", "303457", "5f5070", "a87480", "e0a07c")]
    t = v + .07 * u * np.clip(v * 2, 0, 1)
    sky = np.stack([np.interp(t, stops, [c[i] for c in colors]) for i in range(3)], -1)
    sky *= (.86 + .14 * u)[..., None]
    for _ in range(95):  # small stars, fewer near the horizon
        y, x, s = rng.random() ** 1.4 * .56 * h, rng.random() * w, rng.random() ** 5
        r = SS * (.55 + .75 * s)
        y0, x0 = int(max(0, y - 6 * SS)), int(max(0, x - 6 * SS))
        yy, xx = np.mgrid[y0:int(y + 6 * SS), x0:min(w, int(x + 6 * SS))]
        glow = np.exp(-((yy - y) ** 2 + (xx - x) ** 2) / (2 * r * r)) * (.35 + .6 * s)
        sky[y0:int(y + 6 * SS), x0:min(w, int(x + 6 * SS))] += glow[..., None] * np.array([190, 200, 225])

    strips = np.array_split(np.arange(w), w // 50)  # narrow strips keep memory use small
    with ProcessPoolExecutor(4) as pool:
        for cols, (land, hit) in zip(strips, pool.map(mountains, [sx[c] for c in strips], [h] * len(strips))):
            sky[:, cols] = np.where(hit[..., None], land, sky[:, cols])
    img = sky
    # The bottom fades to the hero's near-black, for "Pause motion"
    img = mix(img, rgb("060818"), np.clip((v - .84) / .13, 0, 1) * .88)

    img = img.reshape(H, SS, W, SS, 3).mean((1, 3)) + rng.normal(0, .6, (H, W, 1))  # a little grain stops the sky showing bands
    ppm = b"P6 %d %d 255\n" % (W, H) + np.clip(img, 0, 255).astype(np.uint8).tobytes()
    subprocess.run(["magick", "ppm:-", "-quality", "68", "-define", "webp:method=6", OUT], input=ppm, check=True)


if __name__ == "__main__":
    main()
