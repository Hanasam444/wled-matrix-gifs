"""New Year's Eve GIFs for the 128x32 LED matrix: fireworks over the city and a champagne toast.
Same rules and drawing helpers as ../lib/pixels.py: every loop is seamless, backgrounds stay dim, things are drawn back to front."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from pixels import *  # noqa: E402,F401,F403

EXTRA = 0  # the loop test sets 1: frame N must then equal frame 0
PANEL64 = {  # the 64x32 version: "native" (laid out by W) or where a 64-wide window of the 128 drawing starts
    "fireworks": 32, "toast": 32,
}

BURST_COLS = [(255, 60, 60), (80, 160, 255), (255, 210, 60), (120, 255, 120), (255, 90, 220), (255, 255, 255), (60, 240, 240)]


def burst(f, u, x, y, col, kind, rad=10, ground=27):
    """One firework, u frames after its launch: an 8-frame climb, then 24 frames of burst."""
    if u < 0:
        return
    if u < 8:
        hy = ground - (ground - y) * smooth(u / 8)
        f.set(x, hy, (255, 240, 200))
        for k in range(1, 4):
            f.add(x, hy + k, (255, 180, 90), 0.6 - k * 0.15)
        return
    s = (u - 8) / 24
    if s >= 1:
        return
    if s < 0.1:
        glow(f, x, y, 6, col, 0.6)
    n = 18
    grav = 12 if kind == "willow" else 5
    rings = ((1.0, col), (0.55, BURST_COLS[(BURST_COLS.index(col) + 3) % len(BURST_COLS)])) if kind == "double" else ((1.0, col),)
    for rr, c in rings:
        radius = rad * rr * (1 - (1 - s) ** 2.5)
        for i in range(n):
            a = TAU * i / n
            trail = 4 if kind == "willow" else 2
            for k in range(trail):
                sk = max(0.0, s - k * 0.03)
                rk = rad * rr * (1 - (1 - sk) ** 2.5)
                px = x + math.cos(a) * rk
                py = y + math.sin(a) * rk * 0.85 + grav * sk * sk
                b = (1 - s) ** 1.2 * (1 - k / trail)
                cc = (255, 200, 90) if kind == "willow" else c
                if kind == "crackle" and s > 0.45 and (i * 7 + u) % 3 == 0:
                    cc = WHITE
                f.add(px, py, cc, min(1.0, b * 1.2))


# ---------------------------------------------------------------- fireworks over the city

def fireworks_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 27, [(5, 6, 30), (18, 16, 50), (35, 25, 60)])
    sky = copy_frame(bg)
    r = random.Random(401)
    city = layer()  # the skyline stands in front of the fireworks
    x = 0
    while x < W:
        w, h = r.randint(5, 11), r.randint(5, 16)
        for xx in range(x, min(W, x + w)):
            for y in range(27 - h, 28):
                city.set(xx, y, (22, 22, 38))
        for wy in range(27 - h + 2, 27, 2):
            for wx in range(x + 1, x + w - 1, 2):
                if r.random() < 0.3:
                    city.set(wx, wy, (150, 120, 70))
        x += w + r.randint(0, 2)
    vgrad(bg, 28, 31, [(12, 16, 42), (8, 10, 32)])
    stamp(bg, city)
    stars = sky_stars(make_stars(402, 20, ymax=12), bg, sky)
    shots = [(0, 30, 8, 0, "ring"), (12, 92, 6, 1, "double"), (24, 60, 5, 2, "willow"), (36, 16, 9, 3, "crackle"),
             (48, 106, 7, 4, "ring"), (60, 46, 6, 6, "double"), (72, 78, 8, 2, "willow"), (84, 118, 5, 5, "crackle")]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N)
        for t0, x, y, ci, kind in shots:
            burst(f, (t - t0) % N, x, y, BURST_COLS[ci], kind)
        stamp(f, city)
        for y in range(28, H):
            sy = 27 - (y - 27) * 5
            for x in range(W):
                c = f.get(x + round(math.sin(y * 2.3 + TAU * 4 * t / N)), sy)
                f.add(x, y, c, 0.35)
        frames.append(f)
    return frames, 60


# ---------------------------------------------------------------- champagne toast

def flute(f, cx, top, lean, t, N, seed):
    """A champagne flute; lean shifts the bowl sideways towards its rim (clinking tilt)."""
    r = random.Random(seed)
    glass = (180, 195, 225)
    for i in range(11):
        y = top + i
        off = round(lean * (10 - i) / 10)
        for x in range(cx - 2 + off, cx + 3 + off):
            edge = x in (cx - 2 + off, cx + 2 + off)
            if i >= 3 and not edge:
                f.set(x, y, (255, 240, 190) if i == 3 else (235, 185, 60))
            elif edge:
                f.add(x, y, glass, 0.8)
        if i == 10:
            f.rect(cx - 1 + off, y, cx + 1 + off, y, glass)
    for y in range(top + 11, top + 18):
        f.set(cx, y, glass)
    f.rect(cx - 3, top + 18, cx + 3, top + 18, glass)
    for k in range(4):
        p = (t * 2 / N + k / 4 + r.random()) % 1
        y = top + 10 - p * 6
        off = round(lean * (10 - (y - top)) / 10)
        f.set(cx - 1 + (k % 3) + off, y, (255, 250, 220))


def toast_scene():
    N = 64
    bg = Frame()
    vgrad(bg, 0, 31, [(42, 20, 32), (26, 12, 24)])
    for bx, by, c in ((14, 8, GOLD), (30, 22, (255, 150, 80)), (100, 6, GOLD), (116, 20, MAGENTA), (64, 4, (255, 220, 150))):
        glow(bg, bx, by, 5, c, 0.3)
    r = random.Random(421)
    streamers = [(r.uniform(0, W), r.uniform(0, H), r.choice(BURST_COLS), r.uniform(0, TAU), r.choice((1, 2))) for _ in range(22)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for x0, y0, c, ph, k in streamers:
            y = (y0 + t * k * H / N) % H
            f.set(x0 + 1.5 * math.sin(TAU * 2 * t / N + ph), y, c)
        a = smooth(t / 14) if t < 36 else 1 - smooth((t - 36) / 20)
        lean = 2 * a
        lx, rx = round(40 + 21 * a), round(88 - 21 * a)
        flute(f, lx, 6, lean, t, N, 1)
        flute(f, rx, 6, -lean, t, N, 2)
        k = t - 14
        if 0 <= k < 12:
            for i in range(10):
                ang = TAU * i / 10
                for s_ in range(1, 2 + min(k, 6)):
                    f.add(64 + math.cos(ang) * s_, 7 + math.sin(ang) * s_ * 0.8, (255, 250, 210), 0.8 * (1 - k / 12))
            for i in range(5):
                f.set(62 + i - k * 0.3 * (i - 2), 6 - k * 0.6 + 0.1 * k * k, (255, 225, 120))
        frames.append(f)
    return frames, 70


SCENES = [
    ("fireworks", "Fireworks over the city", "Fireworks of every kind burst over a city skyline and reflect in the river.", fireworks_scene),
    ("toast", "Champagne toast", "Two champagne flutes clink with a sparkle and a splash, bubbles rising, streamers falling.", toast_scene),
]


if __name__ == "__main__":
    render_main(SCENES, prefix="nye_")
