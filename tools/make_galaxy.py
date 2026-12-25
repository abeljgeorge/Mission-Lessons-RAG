"""Draw the app's galaxy background: static/galaxy.webp (D-044).

    venv/Scripts/python.exe tools/make_galaxy.py

Everything is computed here, from a fixed random seed: no photo or outside image is used,
so there's no image licence to track. It isn't a picture of a real galaxy.
"""

import os

import numpy as np
from PIL import Image

WIDTH, HEIGHT = 2400, 1500
CENTRE = (0.795, 0.215)  # share of width and height: upper right, clear of the heading
RADIUS = 1000  # pixels: where the disc has faded out
TILT = np.radians(-20)  # turn of the long axis
FLATTEN = 0.50  # short axis / long axis, for a disc seen at an angle
WINDING = 2.9  # how tightly the two arms wrap
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "galaxy.webp")

rng = np.random.default_rng(13)


def noise(scale, octaves=5):
    """Cloudy noise from 0 to 1: random grids of rising detail, enlarged smoothly and added up."""
    total, weight = np.zeros((HEIGHT, WIDTH)), 0.0
    for o in range(octaves):
        cell = max(scale / 2**o, 2)
        grid = rng.random((int(HEIGHT / cell) + 3, int(WIDTH / cell) + 3)).astype(np.float32)
        layer = Image.fromarray(grid, mode="F").resize((WIDTH, HEIGHT), Image.BICUBIC)
        total += np.asarray(layer) / 2**o
        weight += 1 / 2**o
    total /= weight
    return np.clip((total - total.min()) / (total.max() - total.min()), 0, 1)


def blur(a, radius):
    """Gaussian blur, done as a multiplication of frequencies (edges wrap round)."""
    fy, fx = np.fft.fftfreq(HEIGHT)[:, None], np.fft.rfftfreq(WIDTH)[None, :]
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * radius) ** 2 * (fx**2 + fy**2)), s=a.shape).clip(0)


def draw():
    y, x = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    dx, dy = x - CENTRE[0] * WIDTH, y - CENTRE[1] * HEIGHT
    # Position on the disc: undo the tilt, then the flattening.
    u = dx * np.cos(TILT) + dy * np.sin(TILT)
    v = (-dx * np.sin(TILT) + dy * np.cos(TILT)) / FLATTEN
    cloud, fine = noise(260), noise(46, 4)
    r = np.hypot(u, v) / RADIUS * (1 + 0.10 * (cloud - 0.5))
    phase = 2 * np.arctan2(v, u) - 2 * WINDING * np.log(r + 0.02)

    arm = (0.5 + 0.5 * np.cos(phase)) ** 1.7
    lane = (0.5 + 0.5 * np.cos(phase + 1.25)) ** 9  # dark dust along the inner edge of each arm
    fade = np.exp(-((r / 0.62) ** 2.2))
    core = np.exp(-((r / 0.125) ** 1.3))
    bulge = np.exp(-((r / 0.31) ** 1.6))

    disc = fade * (0.13 + 0.95 * arm * (0.35 + 0.95 * cloud) * (0.55 + 0.75 * fine))
    dust = 1 - 0.80 * lane * np.clip((r - 0.10) / 0.12, 0, 1) * (0.45 + 0.75 * fine)
    disc *= dust
    # Unresolved stars: fine grain that follows the light of the disc.
    grain = blur(rng.random((HEIGHT, WIDTH)) ** 14, 0.7)
    disc *= 0.80 + 2.6 * grain

    warm, tan, blue = np.array([1.0, 0.93, 0.74]), np.array([0.80, 0.70, 0.62]), np.array([0.46, 0.55, 0.80])
    mix = np.clip((r - 0.12) / 0.42, 0, 1)[..., None]
    img = disc[..., None] * (tan * (1 - mix) + blue * mix) * 0.92
    img += (bulge * 0.62 * dust)[..., None] * warm + (core * 0.95)[..., None] * warm

    # Pink and blue star-forming knots along the arms.
    for count, colour in ((190, (1.0, 0.38, 0.52)), (260, (0.50, 0.70, 1.0))):
        knots = np.zeros((HEIGHT, WIDTH), np.float32)
        weight = (arm**3 * fade**2 * (y < HEIGHT * 0.9) * np.clip((r - 0.24) / 0.2, 0, 1) * cloud).ravel()
        for i in rng.choice(weight.size, count, p=weight / weight.sum(), replace=False):
            knots[i // WIDTH, i % WIDTH] += rng.uniform(0.3, 1.0) ** 2
        img += (blur(knots, 9) * 260 + blur(knots, 3) * 26)[..., None] * np.array(colour) * 0.27

    # Sky: near black with a trace of blue, then stars of a few sizes.
    img += np.array([0.012, 0.018, 0.045]) + (noise(700, 3) ** 3 * 0.035)[..., None] * np.array([0.4, 0.55, 1.0])
    for count, size, low, high in ((1500, 0.8, 0.5, 1.8), (240, 1.3, 2.5, 6.5), (30, 2.2, 12.0, 22.0)):
        stars = np.zeros((HEIGHT, WIDTH), np.float32)
        stars[rng.integers(0, HEIGHT, count), rng.integers(0, WIDTH, count)] = rng.uniform(low, high, count)
        img += blur(stars, size)[..., None] * np.array([0.90, 0.94, 1.0])

    img = 1 - np.exp(-1.75 * np.clip(img, 0, None))  # soft shoulder, so the core glows without clipping
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))


if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    draw().save(OUT, quality=88, method=6)
    print(f"{OUT}: {os.path.getsize(OUT) / 1024:.0f} KB")
