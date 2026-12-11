"""Easter GIFs for the 128x32 LED matrix: an egg hatching, a bunny hopping through spring, an egg
hunt. Same rules and drawing helpers as ../lib/pixels.py: every loop is seamless, backgrounds
stay dim enough, things are drawn back to front."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from pixels import *  # noqa: E402,F401,F403

EXTRA = 0  # the loop test sets 1: frame N must then equal frame 0
PANEL64 = {  # the 64x32 version: "native" (laid out by W) or where a 64-wide window of the 128 drawing starts
    "hatch": 29, "bunny": 32, "hunt": 56,
}

EGG_COLS = [((255, 120, 170), (255, 230, 120)), ((120, 190, 255), (255, 255, 255)), ((150, 230, 120), (255, 150, 60)),
            ((200, 140, 255), (255, 230, 120)), ((255, 200, 70), (255, 100, 120))]
# faces right, the way it hops
BUNNY = [r[::-1] for r in ["..#.#...", "..#.#...", "..###...", ".##k#...", ".####..#", "..####.#", ".######.", ".######.", "..#..#.."]]
BUNNY_HOP = [r[::-1] for r in ["..#.#...", "..#.#...", "..###...", ".##k#...", ".####..#", "..######", ".######.", "#.....#."]]
CHICK = [".###.", "##k##", "#####>", ".###.", "..^.."]


def egg(f, cx, cy, rx, ry, cols, rows=None):
    """An Easter egg (pointier at the top) with zigzag bands; rows limits which rows are drawn."""
    base, band = cols
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if rows and not rows(y):
            continue
        k = (y - cy) / ry
        w = rx * math.sqrt(max(0.0, 1 - k * k)) * (0.85 + 0.15 * k if k < 0 else 1)
        for x in range(round(cx - w), round(cx + w) + 1):
            zz = abs(((x - cx) % 4) - 2)
            c = band if abs(y - cy + zz - 1) < 1 or abs(y - (cy - ry * 0.5) + zz - 1) < 0.6 else base
            if x > cx + w * 0.5:
                c = scale(c, 0.82)
            f.set(x, y, c)


def grass(bg, y0, seed):
    r = random.Random(seed)
    for x in range(W):
        for y in range(y0, H):
            bg.set(x, y, (70, 150, 55) if (x * 3 + y) % 7 else (55, 125, 45))
        if r.random() < 0.5:
            bg.set(x, y0 - 1, (90, 175, 65))
    for _ in range(18):
        x, y = r.randrange(0, W), r.randint(y0 + 1, H - 1)
        c = r.choice([(255, 255, 255), (255, 230, 80), (255, 150, 200), (190, 150, 255)])
        bg.set(x, y, c)
        bg.set(x, y - 1, scale(c, 0.6))


def spring_sky(bg, h):
    vgrad(bg, 0, h, [(110, 175, 240), (180, 215, 245)])
    glow(bg, 112, 5, 9, (255, 240, 170), 0.4)
    bg.disc(112, 5, 3.5, (255, 240, 160))


# ---------------------------------------------------------------- egg hatching

def hatch_scene():
    N = 96
    bg = Frame()
    spring_sky(bg, 24)
    grass(bg, 24, 601)
    for x in range(50, 79):  # nest
        for y in range(21, 28):
            if ((x - 64) / 14) ** 2 + ((y - 25) / 3.5) ** 2 <= 1 and y >= 23:
                bg.set(x, y, (150, 105, 55) if (x + y * 2) % 3 else (115, 80, 40))
    for x in range(50, 79, 2):
        bg.set(x, 22 + (x % 3 == 0), (170, 120, 60))
    cols = EGG_COLS[0]
    whole = copy_frame(bg)
    egg(whole, 64, 15, 6, 8, cols)
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        cx, cy = 64, 15
        if t < 40:
            wob = round(math.sin(t * 1.3)) if 10 <= t < 36 and (t // 6) % 2 else 0
            egg(f, cx + wob, cy, 6, 8, cols)
            if t >= 18:
                crack = min(5, (t - 18) // 4 + 1)
                pts = [(cx - 5 + wob, 14), (cx - 3 + wob, 12), (cx - 1 + wob, 15), (cx + 1 + wob, 12), (cx + 3 + wob, 15), (cx + 5 + wob, 13)]
                for a, b in zip(pts[:crack], pts[1:crack + 1]):
                    f.line(*a, *b, (90, 60, 50))
        else:
            k = t - 40
            # bottom half stays in the nest, top half flies off and lands beside it
            egg(f, cx, cy, 6, 8, cols, rows=lambda y: y >= 15)
            chick_y = 16 - min(5, k // 2)
            if k > 30:
                chick_y = 11 - round(2 * abs(math.sin((k - 30) * 0.4)))
            f.sprite(CHICK, {"#": (255, 225, 60), "k": BLACK, ">": (255, 140, 30), "^": (255, 140, 30)}, cx - 2, chick_y)
            if (k // 8) % 4 == 1:
                f.set(cx - 3, chick_y + 2, (255, 225, 60)); f.set(cx + 3, chick_y + 1, (255, 225, 60))
            egg(f, cx, cy, 6, 8, cols, rows=lambda y: y >= 19)  # the shell's rim in front of the chick
            u = min(1.0, k / 10)
            tx, ty = cx + round(14 * u), round(7 + 14 * u - 10 * math.sin(math.pi * u))
            egg(f, tx, ty, 5, 5, cols, rows=lambda y: y <= ty)
            if k < 8:
                for i in range(6):
                    a = TAU * i / 6
                    f.add(cx + math.cos(a) * (4 + k), cy + math.sin(a) * (3 + k * 0.6), (255, 250, 200), 0.8 * (1 - k / 8))
            if k >= 52:
                g = 1 - (k - 52) / 4
                f.p = [mix(whole.p[i], c, g) for i, c in enumerate(f.p)]
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- bunny hop

def bunny_scene():
    N = 96
    bg = Frame()
    spring_sky(bg, 22)
    for x in range(W):
        for y in range(int(ridge(x, 18, ((2, 2, 0.7), (1, 5, 2)))), 23):
            bg.set(x, y, (110, 185, 85))
    grass(bg, 23, 611)
    r = random.Random(612)
    for _ in range(9):  # blossom trees on the hill
        x = r.randrange(4, W - 4)
        y = int(ridge(x, 18, ((2, 2, 0.7), (1, 5, 2))))
        bg.rect(x, y - 3, x, y, (110, 75, 50))
        for _ in range(10):
            bg.set(x + r.randint(-2, 2), y - 4 + r.randint(-2, 1), r.choice([(255, 190, 215), (255, 225, 235), (250, 160, 200)]))
    clouds = [(cx, cloud_shape(0, cy, rx, sd)) for cx, cy, rx, sd in ((10, 5, 9, 613), (70, 8, 7, 614))]
    flowers = [(x, r.choice([(255, 240, 90), (255, 255, 255), (255, 140, 190)])) for x in range(3, W, 11)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for cx, pts in clouds:
            ox = round(wrap(cx + t * (W + 40) / N, W + 40, -20))
            for dx, yy, s in pts:
                f.set(ox + dx, yy, mix((215, 230, 250), WHITE, s))
        # butterfly
        bx = round(wrap(t * 2 * (W + 20) / N, W + 20, -10))
        by = 12 + round(3 * math.sin(TAU * 4 * t / N))
        wing = (t // 2) % 2
        for dx in (-1, 1):
            f.set(bx + dx, by - wing, (255, 150, 40))
            f.set(bx + dx * (1 + wing), by, (255, 190, 60))
        f.set(bx, by, (60, 40, 30))
        # the bunny hops across, leaving eggs behind it: 4 hops per screen
        hx = -10 + t * (W + 20) / 80  # crosses in 80 frames; the rest it's gone and its eggs sparkle away
        ph = (t % 12) / 12
        hop = ph < 0.7
        hy = 21 - round(5 * math.sin(math.pi * ph / 0.7)) if hop else 21
        x = round(hx)
        for i, (ex, ec) in enumerate(((20, 1), (52, 2), (84, 3), (116, 4))):
            if hx > ex + 4 and t < 88:
                egg(f, ex, 28, 2, 2.5, EGG_COLS[ec])
            if 86 <= t < 94:
                for k in range(6):
                    a = TAU * k / 6 + t * 0.4
                    rr = 1 + (t - 86) * 0.8
                    f.add(ex + math.cos(a) * rr, 27 + math.sin(a) * rr * 0.7, (255, 255, 210), 0.9 * (1 - (t - 86) / 8))
        if t < 80:
            f.sprite(BUNNY_HOP if hop else BUNNY, {"#": (235, 230, 225), "k": BLACK}, x, hy - 8)
            f.set(x + 4, hy - 7, (255, 170, 190))
        for fx, c in flowers:  # flowers in the front row sway, in front of the bunny
            sw = round(0.6 * math.sin(TAU * 2 * t / N + fx))
            f.set(fx + sw, 29, c)
            f.set(fx, 30, (60, 140, 50)); f.set(fx, 31, (60, 140, 50))
        frames.append(f)
    return frames, 70


# ---------------------------------------------------------------- egg hunt

def hunt_scene():
    N = 96
    bg = Frame()
    spring_sky(bg, 24)
    grass(bg, 24, 621)
    bushes = layer()  # eggs hide behind these
    r = random.Random(622)
    for bx in (20, 58, 100):
        for _ in range(14):
            bushes.disc(bx + r.uniform(-8, 8), 23 + r.uniform(-3, 2), r.uniform(2, 3.5), r.choice([(50, 130, 45), (40, 110, 40), (65, 150, 55)]))
        for _ in range(4):
            bushes.set(bx + r.uniform(-7, 7), 21 + r.uniform(-2, 3), (255, 255, 255))
    hidden = [(26, 1), (54, 3), (64, 0), (94, 2), (101, 4)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for i, (ex, ec) in enumerate(hidden):
            u = t - (8 + i * 16)
            # hidden, pops up, then into the basket (gone) at u=10; hidden again for the next loop from t=88
            if u < 0 or t >= 88:
                egg(f, ex, 25, 2.5, 3.2, EGG_COLS[ec])
            elif u < 10:
                ey = round(25 - 4 * min(1.0, u / 4))
                egg(f, ex, ey, 2.5, 3.2, EGG_COLS[ec])
                if u < 6:
                    for k in range(4):
                        a = TAU * k / 4 + u * 0.5
                        f.add(ex + math.cos(a) * 5, ey - 2 + math.sin(a) * 3, (255, 255, 200), 0.8 * (1 - u / 6))
            elif u < 14:
                for k in range(5):
                    a = TAU * k / 5 + u
                    f.add(ex + math.cos(a) * (u - 8), 20 + math.sin(a) * (u - 8) * 0.6, (255, 255, 210), 0.9 * (1 - (u - 10) / 4))
        stamp(f, bushes)
        # the basket fills along the bottom right
        found = sum(1 for i in range(5) if 8 + i * 16 + 10 <= t < 88)
        f.rect(112, 26, 124, 31, (180, 130, 60))
        for x in range(112, 125, 2):
            f.rect(x, 27, x, 31, (140, 95, 40))
        f.line(112, 26, 118, 19, (160, 110, 50)); f.line(118, 19, 124, 26, (160, 110, 50))
        for i in range(found):
            egg(f, 114 + i * 2.5, 25, 1.4, 1.8, EGG_COLS[hidden[i][1]])
        f.rect(112, 26, 124, 26, (200, 150, 70))
        frames.append(f)
    return frames, 80


SCENES = [
    ("hatch", "Egg hatching", "An Easter egg in a nest wobbles, cracks and pops open: out comes a chick, which hops about.", hatch_scene),
    ("bunny", "Bunny hop", "The Easter bunny hops across a spring meadow with blossom trees, leaving coloured eggs behind.", bunny_scene),
    ("hunt", "Egg hunt", "Eggs peek out from behind bushes one by one, and go into the basket one by one.", hunt_scene),
]


if __name__ == "__main__":
    render_main(SCENES, prefix="easter_")
