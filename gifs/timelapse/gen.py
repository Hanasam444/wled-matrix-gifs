"""Timelapses for the 128x32 LED matrix: a whole day and night over one view, and a tree's life from
seed to fruit and back to seed. Same rules and helpers as ../lib/pixels.py (../template/README.md):
seamless loops, dim night, things drawn back to front."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from pixels import *  # noqa: E402,F401,F403

EXTRA = 0  # the loop test sets 1: frame N must then equal frame 0
PANEL64 = {  # the 64x32 version: "native" (laid out by W) or where a 64-wide window of the 128 drawing starts
    "daynight": 48, "tree": 8,
}


def keyed(d, keys):
    """Interpolate (position, value) keys over 0..1; values are numbers or colour tuples."""
    for (d0, v0), (d1, v1) in zip(keys, keys[1:]):
        if d0 <= d <= d1:
            u = (d - d0) / max(1e-9, d1 - d0)
            if isinstance(v0, tuple):
                return tuple(a + (b - a) * u for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * u
    return keys[-1][1]


def window(d, a, b):
    return a <= d < b


CAR = ["..RRRR...", ".RRBBRR..", "RRRRRRRRR", ".k.....k."]


# ---------------------------------------------------------------- a day and a night

def daynight_scene():
    N = 240
    hz = 22                                                    # where the sun and moon set
    # sky: (position in the day, top colour, horizon colour); 0 is midnight
    SKY = [(0.00, (6, 8, 26), (16, 20, 48)), (0.19, (8, 10, 30), (24, 26, 60)), (0.23, (40, 40, 95), (180, 90, 100)),
           (0.27, (70, 100, 170), (250, 160, 90)), (0.33, (60, 125, 215), (170, 205, 240)),
           (0.67, (60, 125, 215), (170, 205, 240)), (0.73, (80, 80, 160), (250, 130, 70)),
           (0.77, (40, 30, 90), (150, 70, 90)), (0.82, (10, 12, 36), (30, 28, 64)), (1.00, (6, 8, 26), (16, 20, 48))]
    LIGHT = [(0.0, 0.0), (0.21, 0.0), (0.29, 1.0), (0.71, 1.0), (0.80, 0.0), (1.0, 0.0)]
    WARM = [(0.0, 0.0), (0.22, 0.0), (0.26, 0.6), (0.32, 0.0), (0.69, 0.0), (0.74, 0.7), (0.79, 0.0), (1.0, 0.0)]

    land = layer()
    for x in range(W):                                         # far hills, then the near field
        for y in range(int(ridge(x, 19, ((1.5, 2, 0.8), (0.8, 5, 2)))), H):
            land.set(x, y, (70, 120, 70))
        for y in range(int(ridge(x, 24, ((1, 1, 2.5), (0.5, 4, 1)))), H):
            land.set(x, y, (85, 160, 65) if (x * 3 + y) % 7 else (100, 175, 75))
    land.rect(0, 29, W - 1, 30, (90, 85, 80))                  # the road
    for x in range(2, W, 8):
        land.rect(x, 29, x + 3, 29, (150, 145, 130))
    land.rect(0, 31, W - 1, 31, (85, 150, 60))
    # a tree
    land.rect(22, 15, 24, 26, (100, 65, 35))
    for (cx, cy, rr) in ((23, 11, 6), (18, 14, 4), (28, 14, 4.5), (23, 7, 4)):
        land.disc(cx, cy, rr, (55, 135, 50))
    for (cx, cy) in ((20, 9), (26, 10), (22, 13), (17, 13)):
        land.set(cx, cy, (80, 170, 65))
    # the house
    house, roof = (220, 205, 175), (170, 70, 50)
    land.rect(86, 16, 104, 26, house)
    for i in range(7):
        land.rect(84 + i, 15 - i, 106 - i, 15 - i, roof)
    land.rect(99, 6, 101, 11, (140, 90, 70))                   # chimney
    land.rect(93, 20, 96, 26, (120, 70, 40))                   # door
    WINS = [(88, 18, 0.20, 0.27, 0.77, 0.92), (99, 18, 0.0, 0.0, 0.76, 0.95)]
    for wx, wy, *_ in WINS:
        land.rect(wx, wy, wx + 3, wy + 2, (60, 70, 90))
    # windmill on the hill and a lamp post
    land.rect(58, 10, 58, 21, (150, 150, 155))
    land.line(56, 21, 58, 10, (150, 150, 155)); land.line(60, 21, 58, 10, (150, 150, 155))
    land.rect(112, 18, 112, 28, (60, 60, 65))
    land.rect(111, 17, 113, 17, (60, 60, 65))
    land_px = [(i, c) for i, c in enumerate(land.p) if c != CLEAR]
    is_land = [c != CLEAR for c in land.p]
    stars = [(x, y, k) for (x, y, k) in [(s[0], s[1], s[2]) for s in make_stars(801, 40, ymax=18)]]
    r = random.Random(802)
    clouds = [(10, cloud_shape(0, 5, 7, 803)), (75, cloud_shape(0, 9, 7, 804))]
    flies = [(r.uniform(4, 50), r.uniform(23, 28), r.uniform(0, TAU)) for _ in range(7)]
    frames = []
    for t in range(N + EXTRA):
        t %= N
        d = t / N
        ds = round(d * 120) / 120                              # the sky and light change in small steps
        top, hor = keyed(ds, [(k, a) for k, a, b in SKY]), keyed(ds, [(k, b) for k, a, b in SKY])
        Lt = keyed(ds, LIGHT)
        warm = keyed(ds, WARM)
        f = Frame()
        for y in range(H):
            c = mix(tuple(map(int, top)), tuple(map(int, hor)), min(1.0, y / hz))
            f.rect(0, y, W - 1, y, c)
        if Lt < 1:                                             # stars fade in and out
            for (sx, sy, k) in stars:
                tw = 0.5 + 0.5 * math.sin(TAU * 6 * t / N + k * 7)
                f.add(sx, sy, (210, 215, 255), round((1 - Lt) * (0.5 + 0.4 * tw) * 4) / 4)
        # sun and moon on their arcs; the land hides them as they set
        for (start, rad, col, glo) in ((0.25, 4, (255, 230, 120), (255, 200, 100)), (0.75, 3, (235, 235, 210), (200, 210, 230))):
            u = (d - start) % 1.0
            if u < 0.5:
                a = math.pi * u / 0.5
                cx, cy = round(64 - 60 * math.cos(a)), round(hz + 2 - 20 * math.sin(a))
                glow(f, cx, cy, rad * 3, glo, 0.3)
                f.disc(cx, cy, rad, col)
                if start == 0.75:
                    f.disc(cx + 1.5, cy - 1, rad - 0.5, mix(tuple(map(int, top)), tuple(map(int, hor)), min(1.0, cy / hz)))
        # clouds take the sky's light
        for (cx0, shape) in clouds:
            cx = round(wrap(cx0 + t * (W + 40) / N, W + 40, -20))
            cc = mix(mix((60, 60, 80), (255, 255, 255), Lt), (255, 150, 110), warm)
            for (dx, py, sh) in shape:
                f.add(cx + dx, py, scale(cc, 0.8 + 0.2 * sh), 0.7 if Lt > 0.3 else 0.35)
        # the land, lit by the hour: dark blue at night, warm at sunrise and sunset
        Lq = round(Lt * 10) / 10
        for i, c in land_px:
            c2 = mix(mix(scale(c, 0.3), (22, 30, 55), 0.5), c, Lq)
            if warm:
                c2 = mix(c2, (255, 160, 90), round(warm * 0.35 * 5) / 5)
            f.p[i] = c2
        # windmill blades, always turning
        ang = TAU * 12 * t / N
        for k in range(4):
            a = ang + k * math.pi / 2
            f.line(58, 10, 58 + 5 * math.cos(a), 10 + 5 * math.sin(a), mix((60, 60, 70), (200, 200, 205), Lq))
        # the house: kitchen light before dawn, lights in the evening, bedtime one by one
        for wx, wy, m0, m1, e0, e1 in WINS:
            if window(d, m0, m1) or window(d, e0, e1):
                f.rect(wx, wy, wx + 3, wy + 2, (255, 205, 100))
                glow(f, wx + 1.5, wy + 1, 4, (255, 190, 90), 0.15)
        if d < 0.24 or d >= 0.76:                              # the lamp post
            glow(f, 112, 18, 7, (255, 200, 110), 0.2)
            f.rect(111, 18, 113, 18, (255, 220, 140))
        # chimney smoke at breakfast and dinner
        if window(d, 0.22, 0.40) or window(d, 0.76, 0.90):
            for k in range(4):
                p = ((t / 12) + k / 4) % 1.0
                f.add(100 + round(p * 5 + math.sin(p * 6)), 5 - round(p * 7), (180, 180, 190), q4(0.6 * (1 - p)))
        # morning: birds head out
        if window(d, 0.28, 0.44):
            u = (d - 0.28) / 0.16
            for k, (ox, oy) in enumerate(((0, 0), (-6, 2), (-10, -1))):
                bird(f, round(-10 + u * (W + 20)) + ox, 8 + oy + round(math.sin(u * 12 + k)), (t // 3 + k) % 2, (40, 40, 50))
        # cars: a red one by day, one with its lights on at night (heading left)
        for (a, b, dirn) in ((0.45, 0.53, 1), (0.86, 0.93, -1)):
            if window(d, a, b):
                u = (d - a) / (b - a)
                cx = round(-12 + u * (W + 24)) if dirn > 0 else round(W + 3 - u * (W + 24))
                pal = {"R": mix((60, 20, 30), (210, 40, 40), Lq), "B": mix((60, 80, 110), (170, 210, 240), Lq), "k": (20, 20, 20)}
                f.sprite(CAR, pal, cx, 26, flip=dirn < 0)
                if Lt < 0.5:
                    fx = cx - 1 if dirn < 0 else cx + 9
                    f.set(fx, 28, (255, 240, 180))
                    for k in range(1, 9):
                        f.add(fx + dirn * k, 28 + (k > 5), (255, 230, 160), 0.5 - k * 0.05)
        # dusk: bats; night: fireflies by the tree
        if window(d, 0.78, 0.90):
            u = (d - 0.78) / 0.12
            for k in range(2):
                bx = round(W + 8 - u * (W + 20) - k * 14)
                by = 6 + k * 4 + round(2 * math.sin(u * 20 + k))
                f.set(bx, by, (15, 10, 20))
                f.set(bx - 1, by - (t // 2 % 2), (15, 10, 20)); f.set(bx + 1, by - (t // 2 % 2), (15, 10, 20))
        if d >= 0.82 or d < 0.18:
            for (fx, fy, ph) in flies:
                if math.sin(TAU * 10 * t / N + ph) > 0.3:
                    f.set(fx + math.sin(TAU * 2 * t / N + ph) * 3, fy + math.cos(TAU * 3 * t / N + ph), (190, 255, 90))
        frames.append(f)
    return frames, 80


def q4(a):
    return round(max(0.0, min(1.0, a)) * 4) / 4


# ---------------------------------------------------------------- a tree's life

def tree_branches(seed):
    """The grown tree as branches: (x0, y0, x1, y1, depth, birth), relative to the trunk's base."""
    r = random.Random(seed)
    out = []

    def grow(x, y, ang, ln, depth, birth):
        x1, y1 = x + math.sin(ang) * ln, y - math.cos(ang) * ln
        out.append((x, y, x1, y1, depth, birth))
        if depth < 4:
            for da in (-0.65 - r.uniform(0, 0.25), 0.6 + r.uniform(0, 0.25)) + ((r.uniform(-0.15, 0.15),) if depth < 2 else ()):
                grow(x1, y1, ang + da, ln * r.uniform(0.62, 0.75), depth + 1, birth + 0.15)
    grow(0, 0, 0, 9, 0, 0.0)
    return out


def tree_scene():
    N = 240
    gy = 27                                                    # top of the soil
    D = 80                                                     # how far the view follows the apple
    TX = 40                                                    # where the seed lies, on screen at the start
    branches = tree_branches(811)
    tips = [(x1, y1) for (x0, y0, x1, y1, dep, b) in branches if dep >= 2]
    r = random.Random(812)
    leaves = []
    for (x, y) in tips:
        for _ in range(5):
            leaves.append((x + r.uniform(-3.5, 3.5), y + r.uniform(-2.5, 2.5), r.random()))
    fruit = [(x + r.uniform(-1.5, 1.5), y + r.uniform(0, 2)) for (x, y) in r.sample(tips, 9)]
    drop = max(fruit, key=lambda p: p[0])                      # the apple that falls: furthest right
    clouds = [(20, cloud_shape(0, 5, 6, 813)), (90, cloud_shape(0, 8, 6, 814))]
    flowers = [(x + r.uniform(-3, 3), y + r.uniform(-2, 2)) for (x, y) in tips for _ in range(2)]
    frames = []
    for t in range(N + EXTRA):
        t %= N
        d = t / N
        cam = round(D * smooth((d - 0.72) / 0.16))
        f = Frame()
        sky = keyed(d, [(0, (60, 130, 210)), (0.6, (70, 140, 215)), (0.8, (110, 130, 180)), (1, (60, 130, 210))])
        vgrad(f, 0, gy, [tuple(map(int, sky)), (170, 205, 235)])
        for x in range(W):                                     # far hills, half speed (period divides D/2)
            wx = x + cam / 2
            for y in range(round(20 + 1.5 * math.sin(TAU * wx / 40) + math.sin(TAU * wx / 20 + 1)), gy):
                f.set(x, y, (90, 140, 110))
        for (cx0, shape) in clouds:
            cx = round(wrap(cx0 + t * (W + 60) / N - cam / 4, W + 40, -20))  # the pan takes 20 px back: one lap in all
            for (dx, py, sh) in shape:
                f.add(cx + dx, py, scale((255, 255, 255), 0.85 + 0.15 * sh), 0.6)
        for x in range(W):                                     # grass and soil, a pattern that repeats every 16 px
            wx = (x + cam) % 16
            f.set(x, gy, (80, 160, 60) if wx % 3 else (100, 180, 70))
            if wx in (3, 11):
                f.set(x, gy - 1, (80, 160, 60))
            for y in range(gy + 1, H):
                f.set(x, y, (95, 60, 35) if (wx * 5 + y) % 7 else (110, 72, 42))
        bx = TX - cam                                          # the tree's base on screen
        g = smooth((d - 0.04) / 0.34)                          # growth
        # the seed, splitting, then roots
        if d < 0.06:
            f.rect(bx, gy + 3, bx + 1, gy + 3, (60, 35, 20))
            if d > 0.02:
                f.set(bx, gy + 2, (150, 200, 90))
        if g > 0:
            for k, (dx, ln) in enumerate(((-3, 3), (0, 4), (3, 3))):
                f.line(bx, gy + 1, bx + dx * g, gy + 1 + ln * min(1.0, g * 2), (170, 130, 90))
        # branches: each grows in after its parent; the trunk thickens
        season_leaf = keyed(d, [(0, 0.0), (1, 0.0)])
        for (x0, y0, x1, y1, dep, birth) in branches:
            u = max(0.0, min(1.0, (g - birth) / 0.3))
            if u <= 0:
                continue
            ex, ey = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            sc = 0.25 + 0.75 * g                               # the whole tree scales up as it grows
            col = (110, 75, 45) if dep < 2 else (120, 85, 55)
            if g < 0.3:
                col = mix((130, 190, 80), col, g / 0.3)        # a green shoot at first
            thick = (3 if dep == 0 else 2 if dep == 1 else 1) if g > 0.6 else 1
            for w in range(thick):
                f.line(bx + x0 * sc + w - thick // 2, gy + y0 * sc, bx + ex * sc + w - thick // 2, gy + ey * sc, col)
        sc = 0.25 + 0.75 * g
        # leaves: in with spring, dark in summer, then turning and falling
        autumn = smooth((d - 0.63) / 0.05)
        for (lx, ly, k) in leaves:
            if g < 0.62 + k * 0.3:
                continue
            fall = smooth((d - 0.69 - k * 0.06) / 0.05)
            if fall >= 1:
                continue
            col = mix((120, 200, 70), (40, 130, 45), smooth((d - 0.40) / 0.1))
            if autumn > 0:                                     # green to yellow to orange and red
                col = mix(col, (230, 200, 50), min(1.0, autumn * 2)) if autumn < 0.5 else \
                    mix((230, 200, 50), mix((235, 120, 30), (205, 55, 30), k), autumn * 2 - 1)
            px, py = bx + lx * sc, gy + ly * sc
            if fall > 0:
                py += fall * (gy - py)
                px += math.sin(fall * 9 + k * 6) * 3
            f.set(px, py, col)
            if k > 0.5 and fall == 0:
                f.set(px + 1, py, scale(col, 0.85))
        # blossom, petals drifting off
        if 0.42 <= d < 0.56:
            for i, (fx, fy) in enumerate(flowers):
                op = smooth((d - 0.42) / 0.03) * (1 - smooth((d - 0.52 - (i % 5) * 0.006) / 0.02))
                if op > 0.3:
                    f.set(bx + fx * sc, gy + fy * sc, (255, 190, 215) if i % 3 else (255, 245, 250))
        # fruit: green and small, then red; one drops and rolls away, and the view follows it
        if 0.53 <= d < 0.90:
            grow_u = smooth((d - 0.53) / 0.08)
            ripe = smooth((d - 0.60) / 0.06)
            col = mix((120, 190, 60), (220, 40, 35), ripe)
            for (fx, fy) in fruit:
                if (fx, fy) == drop and d >= 0.68:
                    continue
                px, py = round(bx + fx * sc), round(gy + fy * sc)
                f.set(px, py, col)
                if grow_u > 0.6:
                    f.set(px + 1, py, col); f.set(px, py + 1, scale(col, 0.8)); f.set(px + 1, py + 1, scale(col, 0.8))
        if 0.68 <= d:
            sx0, sy0 = TX + drop[0], gy + drop[1]              # where it hung (world)
            if d < 0.70:
                u = (d - 0.68) / 0.02
                wx, wy = sx0, sy0 + (gy - 2 - sy0) * u * u
            else:
                u = smooth((d - 0.70) / 0.18)
                wx = sx0 + (TX + D - sx0) * u
                wy = gy - 2 - round(2 * abs(math.sin(min(1.0, (d - 0.70) / 0.05) * math.pi)) * (1 - min(1.0, (d - 0.70) / 0.05)))
            sink = smooth((d - 0.89) / 0.07)
            rot = int(wx) % 4
            ax, ay = round(wx - cam), round(wy + sink * 5)
            ripe_col = mix((220, 40, 35), (110, 60, 30), smooth((d - 0.86) / 0.06))
            if sink < 0.6:
                f.rect(ax, ay, ax + 1, ay + 1, ripe_col)
                f.set(ax + (0, 1, 1, 0)[rot], ay + (0, 0, 1, 1)[rot], (255, 150, 130) if sink < 0.2 else ripe_col)
                for y in range(gy, gy + 1):
                    for x in range(ax - 1, ax + 3):
                        if sink > 0.2:
                            f.set(x, y, (80, 160, 60) if (x + cam) % 16 % 3 else (100, 180, 70))
            else:
                f.rect(ax, gy + 3, ax + 1, gy + 3, (60, 35, 20))    # back to a seed
        frames.append(f)
    return frames, 80


SCENES = [
    ("daynight", "A day and a night", "One countryside view from midnight to midnight: the sun and moon cross, the sky and land change light, kitchen lights before dawn, birds, chimney smoke, cars, bats, bedtime and fireflies.", daynight_scene),
    ("tree", "Tree timelapse", "A seed sprouts and grows into a tree that leafs, blossoms and fruits; an apple drops and rolls away, the view follows it, and it settles into the soil as the next seed.", tree_scene),
]


if __name__ == "__main__":
    render_main(SCENES, prefix="timelapse_")
