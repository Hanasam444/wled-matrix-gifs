"""Year-round GIFs for the 128x32 LED matrix: weather, sea, night, travel and landscape scenes.
Same rules as ../lib/pixels.py, whose drawing helpers this reuses: every animation loops
seamlessly (anything that moves does whole cycles per loop), and backgrounds stay in the 30-70
range with the elements well above it (the panel's gamma 2.8 turns anything under ~30 off)."""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from pixels import (W, H, TAU, WHITE, YELLOW, ORANGE, RED, GOLD, BLACK, CYAN, MAGENTA, BLUE,  # noqa: E402
                 Frame, scale, mix, pulse, make_stars, draw_stars, copy_frame, vgrad, glow, fire, save,
                 layer, stamp, sky_stars, wrap, bird, ridge, cloud_shape, ripple, shimmer,
                 smooth, pine, make_snow, draw_snow, PEACH, SNOW, render_main)

EXTRA = 0  # the loop test sets 1: frame N must then equal frame 0
# big steps at the loop seam by design, checked by eye 2026-12-11: the light flashes on at frame 0 (and 32, 64)
SEAM_OK = ("harbour",)
PANEL64 = {  # the 64x32 version: "native" (laid out by W) or where a 64-wide window of the 128 drawing starts
    "dogrun": "native", "storm": 0, "sunny": 0, "aquarium": 32, "campfire": 20, "space": 56, "beach": 24,
    "city": 0, "bush": 60, "deepsea": 48, "lake": 8, "train": 0, "balloons": 16, "hill": 0, "outback": 56,
    "reef": 24, "rainglass": 0, "nightdrive": 32, "lighthouse": 64, "plane": 40, "snowday": 62, "autumn": 8,
    "harbour": 0, "mistforest": 40, "moonrise": 40, "desertnight": 32, "aurora": 0, "fireflies": 0,
    "ninjaduel": 32, "bamboo": 0, "tulips": 60, "icebergs": 16, "volcano": 20, "lavender": 56,
    "rainforest": 24, "lilypond": 48, "savanna": 0, "blossom": 32, "sunflowers": 0, "meteors": 48,
    "foghills": 16, "cloudrise": 32,
}


# ---------------------------------------------------------------- weather

def storm_scene():
    N = 64
    bg = Frame()
    vgrad(bg, 0, 27, [(22, 24, 40), (38, 40, 60), (50, 52, 70)])
    hills = [24 + 1.5 * math.sin(x / 9) + math.sin(x / 3.5) * 0.6 for x in range(W)]
    for x in range(W):
        for y in range(int(hills[x]), H):
            bg.set(x, y, (30, 50, 38) if y < 28 else (36, 40, 52))
    # a house with a lit window, and a street lamp
    hx = 18
    bg.rect(hx, 19, hx + 14, 27, (70, 60, 60))
    for i in range(9):
        bg.rect(hx - 1 + i, 18 - i, hx + 15 - i, 18 - i, (95, 45, 45))
    bg.rect(hx + 3, 21, hx + 5, 23, (255, 200, 90))
    bg.rect(hx + 10, 22, hx + 12, 27, (60, 40, 25))
    lx = 104
    bg.rect(lx, 12, lx, 28, (80, 80, 95))
    bg.rect(lx - 1, 10, lx + 1, 11, (255, 215, 120))
    bg.rect(lx - 2, 9, lx + 2, 9, (80, 80, 95))
    puddles = [(46, 9), (78, 7), (114, 6)]
    for px, pw in puddles:
        for x in range(px - pw // 2, px + pw // 2 + 1):
            bg.set(x, 30, (55, 65, 95))
            bg.set(x, 29 if abs(x - px) < pw // 2 - 1 else 30, (55, 65, 95))
    r = random.Random(5)
    drops = [(r.uniform(0, W + 12), r.uniform(0, H), r.choice((5, 6, 7)), r.random() < 0.35) for _ in range(85)]
    clouds = [(cx, cy, rx, sd) for cx, cy, rx, sd in ((10, 3, 12, 1), (40, 2, 14, 2), (72, 4, 12, 3), (100, 2, 14, 4), (124, 3, 10, 5))]
    shapes = [(cx, cloud_shape(0, cy, rx, sd)) for cx, cy, rx, sd in clouds]
    bolt = []
    x, y = 62.0, 6
    while y < 27:
        nx = x + r.choice((-2, -1, -1, 1, 1, 2))
        bolt.append((x, y, nx, y + 3))
        x, y = nx, y + 3
    branch = [(x0 + 1, y0, x0 + 4, y0 + 3) for x0, y0, _, _ in bolt[2:3]] + [(x0 + 4, y0 + 3, x0 + 6, y0 + 6) for x0, y0, _, _ in bolt[2:3]]
    flash_at = 40
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        since = t - flash_at
        flash = {0: 1.0, 1: 0.35, 2: 0.7, 3: 0.25, 4: 0.1}.get(since, 0.0)
        if flash:
            for i, c in enumerate(f.p):
                f.p[i] = mix(c, (150, 150, 190), flash * 0.45)
        # clouds drift left, one lap of their period per loop
        for cx, pts in shapes:
            ox = round(wrap(cx - t * (W + 24) / N, W + 24, -12))
            for dx, yy, s in pts:
                c = mix((40, 42, 58), (95, 98, 120), s)
                if flash:
                    c = mix(c, (220, 220, 255), flash * 0.6)
                f.set(ox + dx, yy, c)
        if 0 <= since <= 3 and since != 1:
            for x0, y0, x1, y1 in bolt + branch:
                f.line(x0, y0, x1, y1, WHITE)
                glow(f, x0, y0, 3, (180, 180, 255), 0.25)
            for x in range(54, 72):
                f.add(x, 28, (200, 200, 255), 0.6 * (1 - abs(x - 63) / 9))
        # lamp glow
        glow(f, lx, 11, 6, (255, 210, 120), 0.3)
        # rain
        for x0, y0, k, dim in drops:
            yy = (y0 + t * k * H / N) % H
            xx = (x0 - yy * 0.35) % (W + 12) - 4
            c = (110, 130, 180) if dim else (160, 185, 235)
            f.set(xx, yy, c)
            f.set(xx + 0.35, yy - 1, scale(c, 0.6))
            if not dim:
                f.set(xx + 0.7, yy - 2, scale(c, 0.35))
        # ripples in the puddles
        for j, (px, pw) in enumerate(puddles):
            for k2 in range(2):
                p = ((t / N) * 8 + j * 0.37 + k2 * 0.5) % 1
                rad = p * (pw / 2 - 0.5)
                c = scale((170, 190, 240), 1 - p)
                f.set(px - rad, 30, c)
                f.set(px + rad, 30, c)
        frames.append(f)
    return frames, 70


def sunny_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 31, [(20, 60, 150), (45, 100, 190), (110, 160, 220)])
    far = [22 + 2 * math.sin(x / 14 + 1) + math.sin(x / 6) for x in range(W)]
    near = [26 + 1.5 * math.sin(x / 10 + 3) + 0.8 * math.sin(x / 4.3) for x in range(W)]
    for x in range(W):
        for y in range(int(far[x]), H):
            bg.set(x, y, (40, 120, 60))
        for y in range(int(near[x]), H):
            bg.set(x, y, (60, 165, 50) if (x + y) % 7 else (80, 185, 60))
    # a tree
    tx = 96
    tree = layer()  # drawn after the clouds, which pass behind it
    tree.rect(tx, 18, tx + 1, 27, (110, 65, 25))
    for (cx, cy, rr) in ((tx, 14, 5), (tx - 4, 17, 4), (tx + 5, 16, 4.5), (tx + 1, 11, 3.5)):
        tree.disc(cx, cy, rr, (30, 130, 40))
    for (cx, cy) in ((tx - 1, 12), (tx + 4, 14), (tx - 4, 16)):
        tree.disc(cx, cy, 1.5, (60, 170, 55))
    r = random.Random(8)
    flowers = [(r.randrange(0, W), r.randrange(27, 31), r.choice([(255, 80, 120), YELLOW, WHITE, (200, 110, 255)]), r.uniform(0, TAU))
               for _ in range(26)]
    clouds = [(c, cloud_shape(0, cy, rx, sd)) for c, cy, rx, sd in ((30, 7, 9, 11), (78, 5, 11, 12), (118, 9, 7, 13))]
    sx, sy = 18, 7
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        # sun with turning rays
        glow(f, sx, sy, 11, (255, 230, 130), 0.4)
        for i in range(10):
            a = TAU * i / 10 + TAU * t / N / 5  # rays turn a fifth per loop: the pattern repeats every 1/10
            ln = 8.5 + (1.2 if i % 2 else 0) + 0.6 * math.sin(TAU * 2 * t / N + (i % 2) * 2)
            for d in range(7, int(ln) + 1):
                f.set(sx + math.cos(a) * d, sy + math.sin(a) * d, (255, 215, 60))
        f.disc(sx, sy, 5, (255, 220, 50))
        f.disc(sx - 1, sy - 1, 3, (255, 245, 150))
        # clouds drift right, a whole lap per loop
        for cx, pts in clouds:
            ox = round(wrap(cx + t * (W + 30) / N, W + 30, -15))
            for dx, yy, s in pts:
                f.set(ox + dx, yy, mix((175, 195, 225), (250, 250, 255), s))
        stamp(f, tree)
        # birds
        for i, (bx0, by, ph) in enumerate(((0, 6, 0.0), (10, 9, 1.3), (6, 4, 2.4))):
            bx = round(wrap(bx0 + 140 - t * 140 * 2 / N, 140, -8))
            yy = by + math.sin(TAU * 2 * t / N + ph) * 1.2
            up = math.sin(TAU * 8 * t / N + ph) > 0
            col = (25, 25, 45)
            yy = int(round(yy))
            f.set(bx, yy, col)
            tip = -2 if up else 0  # wings up: a "v"; down: a flatter "^" droop
            for s in (-1, 1):
                f.set(bx + s, yy - 1, col)
                f.set(bx + 2 * s, yy + tip, col)
        # flowers nod
        for x, y, c, ph in flowers:
            dx = 0.6 * math.sin(TAU * 2 * t / N + ph)
            f.set(x, y + 1, (40, 120, 40))
            f.set(x + dx, y, c)
        # a butterfly
        bx = round(60 + 14 * math.sin(TAU * t / N))
        by = round(19 + 3 * math.sin(TAU * 2 * t / N + 1))
        open_ = (t // 3) % 2 == 0
        f.set(bx, by, (60, 30, 20))
        wc = (255, 140, 30)
        if open_:
            f.set(bx - 1, by - 1, wc); f.set(bx + 1, by - 1, wc); f.set(bx - 1, by, wc); f.set(bx + 1, by, wc)
        else:
            f.set(bx, by - 1, wc)
        frames.append(f)
    return frames, 70


# ---------------------------------------------------------------- aquarium

FISH = {
    # facing right; tail on the left
    "clown": (["..ooo...", "o.wowoo.", "oowowoek", "o.wowoo.", "..ooo..."],
              {"o": (255, 110, 0), "w": (255, 255, 255), "e": (255, 255, 255), "k": (255, 110, 0)}),
    "tang": (["...bbb...", "b.bbbbbb.", "bbbbbbbek", "b.bbbbbb.", "y..bbb..."],
             {"b": (30, 80, 255), "y": (255, 220, 0), "e": (255, 255, 255), "k": (30, 80, 255)}),
    "small": (["..yy.", "y.yye", "..yy."], {"y": (255, 225, 40), "e": BLACK}),
    "pink": (["..ppp..", "p.ppppp", "pppppep", "p.ppppp", "..ppp.."], {"p": (255, 70, 170), "e": WHITE}),
    "cyan": (["..cc..", "c.ccce", "..cc.."], {"c": (0, 220, 210), "e": BLACK}),
}


def aquarium_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 27, [(10, 60, 110), (8, 42, 92), (6, 30, 70)])
    sand = [27 + 1.2 * math.sin(x / 7) + 0.6 * math.sin(x / 2.7) for x in range(W)]
    r = random.Random(21)
    for x in range(W):
        for y in range(int(sand[x]), H):
            bg.set(x, y, (150, 125, 70) if r.random() > 0.15 else (120, 95, 55))
    # rocks and a little chest
    for cx, cy, rr, c in ((14, 29, 4, (70, 70, 85)), (20, 30, 3, (85, 80, 95)), (112, 29, 5, (75, 70, 90)), (104, 30, 3, (90, 85, 100))):
        bg.disc(cx, cy, rr, c)
    chx = 70
    bg.rect(chx, 26, chx + 8, 30, (130, 70, 25))
    bg.rect(chx, 28, chx + 8, 28, (200, 150, 30))
    bg.rect(chx + 4, 27, chx + 4, 29, (220, 180, 40))
    coral = [(36, (255, 90, 110)), (40, (255, 150, 60)), (88, (230, 80, 200))]
    for cx, c in coral:
        rc = random.Random(cx)
        base = int(sand[cx])
        bg.line(cx, base, cx, base - 6, c)
        for k in range(3):
            yy = base - 2 - k * 2
            d = rc.choice((-1, 1)) * rc.randint(1, 2)
            bg.line(cx, yy, cx + d, yy - 2, c)
    weeds = [(r.randrange(2, W - 2), r.randint(9, 17), r.uniform(0, TAU), r.choice([(30, 170, 60), (60, 200, 80), (20, 130, 70)]))
             for _ in range(11)]
    fish = [("clown", 0, 11, 1, 0.0), ("tang", 50, 18, -1, 1.0), ("small", 20, 6, 2, 2.0), ("small", 28, 8, 2, 2.4),
            ("small", 24, 5, 2, 2.9), ("pink", 90, 14, -1, 3.0), ("cyan", 70, 22, 1, 4.0)]
    bubbles = [(r.uniform(0, 1), r.uniform(-0.8, 0.8), r.uniform(0, TAU)) for _ in range(10)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        # slow light rays from the surface
        for k in range(4):
            ox = k * 32 + t * 32 / N  # moves one ray-spacing per loop
            for y in range(0, 26):
                for w in range(3):
                    f.add(round(ox + w - y * 0.5) % W, y, (90, 160, 210), 0.12 * (1 - y / 26))
        # surface shimmer
        for x in range(W):
            if math.sin(x / 3 + TAU * 2 * t / N) > 0.7:
                f.set(x, 0, (90, 170, 230))
        # seaweed sways
        for wx, hgt, ph, c in weeds:
            base = int(sand[wx])
            for i in range(hgt):
                k = i / hgt
                dx = 2.2 * k * math.sin(TAU * t / N * 2 + ph - i * 0.25)
                f.set(wx + dx, base - i, c if i % 3 else scale(c, 0.75))
        # fish
        for kind, x0, y0, dirn, ph in fish:
            rows, pal = FISH[kind]
            span = W + 16
            laps = abs(dirn)
            x = wrap(x0 + (1 if dirn > 0 else -1) * t * span * laps / N, span, -12)
            y = y0 + 1.2 * math.sin(TAU * 2 * t / N + ph)
            f.sprite(rows, pal, x, y, flip=dirn < 0)
        # a jellyfish bobs up and down
        jx = round(48 + 3 * math.sin(TAU * t / N))
        jy = round(8 + 3 * math.sin(TAU * t / N * 2))
        squeeze = pulse(t, N, 4)
        jc = (210, 150, 255)
        for dx in range(-3, 4):
            f.set(jx + dx, jy + (1 if abs(dx) == 3 else 0), jc)
        for dx in range(-2, 3):
            f.set(jx + dx, jy - 1, jc)
        f.set(jx, jy - 2, (240, 210, 255))
        for i, dx in enumerate((-2, 0, 2)):
            for j in range(4):
                f.set(jx + dx * (1 - 0.3 * squeeze) + 0.6 * math.sin(TAU * 4 * t / N + j + i), jy + 2 + j, scale(jc, 0.8 - j * 0.15))
        # bubbles from the chest
        for p0, dx, ph in bubbles:
            p = (p0 + t * 3 / N) % 1
            bx = chx + 4 + dx + 1.2 * math.sin(TAU * p * 3 + ph)
            by = 26 - p * 26
            f.set(bx, by, (170, 220, 255) if p < 0.85 else (220, 240, 255))
        frames.append(f)
    return frames, 60


# ---------------------------------------------------------------- campfire

def campfire_scene():
    N = 48
    bg = Frame()
    vgrad(bg, 0, 24, [(6, 8, 40), (18, 20, 62), (34, 30, 72)])
    sky = copy_frame(bg)
    stars = make_stars(31, 40, ymax=16)
    # moon
    bg.disc(108, 6, 3.5, (230, 225, 190))
    bg.disc(110, 5, 3.0, (18, 20, 58))
    ridge = [17 + 3 * math.sin(x / 16 + 1) + 1.5 * math.sin(x / 5) for x in range(W)]
    for x in range(W):
        for y in range(int(ridge[x]), 26):
            bg.set(x, y, (30, 34, 68))
    r = random.Random(32)
    for _ in range(22):
        px = r.choice([r.randrange(0, 36), r.randrange(92, W)])
        top = r.randint(9, 16)
        for y in range(top, 27):
            hw = (y - top) * 0.33 + 0.5
            for x in range(int(px - hw), int(px + hw) + 1):
                bg.set(x, y, (18, 40, 34))
    for x in range(W):
        for y in range(26, H):
            bg.set(x, y, (44, 36, 30) if (x * 7 + y * 3) % 11 else (52, 42, 34))
    # tent on the left, lit on the side facing the fire
    tx = 30
    for i in range(10):
        y = 17 + i
        for x in range(tx - i, tx + i + 1):
            bg.set(x, y, (120, 70, 40) if x > tx else (80, 45, 30))
    for i in range(5):
        y = 22 + i
        for x in range(tx - i // 2, tx + i // 2 + 1):
            bg.set(x, y, (30, 18, 14))
    bg.line(tx, 16, tx, 17, (90, 90, 90))
    # a log to sit on
    bg.rect(86, 27, 100, 28, (110, 60, 25))
    bg.set(86, 27, (170, 120, 70)); bg.set(86, 28, (170, 120, 70))
    stars = sky_stars(stars, bg, sky)
    fx = 64
    rs = random.Random(33)
    sparks = [(rs.uniform(0, 1), rs.uniform(-3, 3), rs.uniform(0, TAU), rs.choice((1, 2))) for _ in range(14)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N, base=(190, 195, 255))
        flick = 0.75 + 0.15 * math.sin(TAU * 3 * t / N) + 0.1 * math.sin(TAU * 5 * t / N + 1)
        glow(f, fx, 24, 26 * flick, (255, 120, 30), 0.35, sy=0.45)
        glow(f, fx, 22, 9, (255, 170, 60), 0.4)
        # light on the tent's near side
        for i in range(10):
            for x in range(tx + 1, tx + i + 1):
                f.add(x, 17 + i, (255, 150, 60), 0.18 * flick)
        # stones and logs
        for sxp in range(fx - 9, fx + 10, 3):
            f.rect(sxp, 28, sxp + 1, 29, (110, 105, 105) if sxp % 2 else (90, 85, 90))
            f.add(sxp, 28, (255, 140, 50), 0.4 * flick)
        f.line(fx - 7, 28, fx + 6, 25, (120, 65, 25))
        f.line(fx - 6, 25, fx + 7, 28, (100, 55, 20))
        f.set(fx - 7, 28, (190, 130, 80)); f.set(fx + 7, 28, (190, 130, 80))
        fire(f, fx - 6, fx + 6, 26, 11, t, N, 34)
        for x in range(fx - 4, fx + 5):
            f.set(x, 27, (255, 90 + 40 * ((x + t) % 3 == 0), 10))
        # sparks drift up
        for p0, dx, ph, m in sparks:
            p = (p0 + t * m / N) % 1
            x = fx + dx + 2.5 * math.sin(TAU * p * 2 + ph)
            y = 20 - p * 18
            f.set(x, y, mix(YELLOW, (200, 40, 0), p))
        # smoke wisps above
        for k in range(3):
            p = (t / N + k / 3) % 1
            f.add(fx + 3 * math.sin(TAU * p + k) + p * 6, 10 - p * 10, (120, 110, 130), 0.4 * (1 - p))
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- space

ROCKET = (["....rr......", "..rwwwww.k..", "fwwwbbwwwwn.", "fwwwbbwwwwnn", "fwwwwwwwwwn.", "..rwwwww.k..", "....rr......"],
          {"r": (230, 30, 40), "w": (225, 225, 235), "b": (60, 170, 255), "n": (230, 30, 40), "k": (150, 150, 165), "f": (120, 120, 135)})


def space_scene():
    N = 128
    r = random.Random(41)
    layers = [([(r.uniform(0, W), r.randrange(0, H)) for _ in range(n)], laps, c)
              for n, laps, c in ((40, 1, (80, 85, 130)), (18, 2, (150, 155, 210)), (8, 4, (255, 255, 255)))]
    px, py, pr = 104, 16, 10
    planet = Frame()
    for y in range(H):
        for x in range(W):
            d = math.hypot(x - px, y - py)
            if d <= pr:
                band = math.sin((y - py) * 0.9 + math.sin((x - px) * 0.3) * 0.6)
                c = mix((200, 120, 60), (240, 190, 120), 0.5 + 0.5 * band)
                lit = max(0.25, min(1, 1.1 - (x - px + pr * 0.5) / (pr * 2.2)))
                planet.set(x, y, scale(c, lit))

    def ring(f, front):
        for i in range(160):
            a = TAU * i / 160
            for rr, c in ((15, (200, 190, 160)), (16.5, (150, 140, 120))):
                x = px + math.cos(a) * rr
                y = py + math.sin(a) * rr * 0.28 - math.cos(a) * 2.2
                is_front = math.sin(a) > 0
                if is_front == front and not (not front and math.hypot(x - px, y - py) < pr):
                    f.set(x, y, c)

    frames = []
    for t in range(N + EXTRA):
        f = Frame()
        for stars, laps, c in layers:
            for sx, sy in stars:
                x = (sx - t * W * laps / N) % W
                f.set(x, sy, c)
                if laps == 4:
                    f.set(x + 1, sy, scale(c, 0.4))
                    f.set(x + 2, sy, scale(c, 0.15))
        # a shooting star once per loop, far behind everything else
        s = t - 70
        if 0 <= s < 10:
            hx, hy = 70 - s * 4, 2 + s * 1.6
            for k in range(6):
                f.set(hx + k * 1.2, hy - k * 0.5, scale(WHITE, 1 - k / 6))
        ring(f, False)
        for i, c in enumerate(planet.p):
            if c != BLACK:
                f.p[i] = c
        ring(f, True)
        # a moon orbits the planet
        a = TAU * t / N
        mx, my = px + math.cos(a) * 21, py + math.sin(a) * 6
        if math.sin(a) > 0 or math.hypot(mx - px, my - py) > pr + 1:
            f.disc(mx, my, 1.6, (170, 170, 190))
            f.set(mx - 1, my - 1, (220, 220, 235))
        # the rocket cruises, bobbing, with a flickering flame
        rx = round(34 + 4 * math.sin(TAU * t / N))
        ry = round(12 + 2.5 * math.sin(TAU * 2 * t / N))
        fl = 3 + int(3 * pulse(t, N, 16)) + (t % 4 == 0)
        for i in range(fl):
            c = mix(WHITE, YELLOW, i / 2) if i < 2 else mix(ORANGE, RED, (i - 2) / 4)
            f.set(rx - 1 - i, ry + 3, c)
            if i < fl - 2:
                f.set(rx - 1 - i, ry + 2, scale(c, 0.8))
                f.set(rx - 1 - i, ry + 4, scale(c, 0.8))
        glow(f, rx - 2, ry + 3, 4, (255, 150, 50), 0.3)
        f.sprite(*ROCKET, rx, ry)
        frames.append(f)
    return frames, 60


# ---------------------------------------------------------------- shared bits for the scenes below

# ---------------------------------------------------------------- beach sunset

def beach_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 18, [(45, 20, 85), (120, 40, 95), (220, 90, 60), (255, 165, 70)])
    glow(bg, 64, 18, 22, (255, 170, 80), 0.45, sy=0.5)
    bg.disc(64, 18, 7, (255, 205, 90))
    bg.disc(64, 17, 5, (255, 235, 150))
    for y, x0, x1 in ((5, 10, 40), (7, 80, 118), (9, 22, 50), (11, 88, 104)):
        for x in range(x0, x1):
            bg.set(x, y, (210, 95, 120) if y < 8 else (240, 130, 90))
    vgrad(bg, 19, 27, [(110, 50, 80), (50, 35, 85), (35, 30, 75)])
    vgrad(bg, 26, 31, [(200, 140, 90), (150, 100, 60)])
    # palm tree trunk
    pts = [(116 - 7 * (u ** 1.6), 30 - 20 * u) for u in (i / 24 for i in range(25))]
    for i, (x, y) in enumerate(pts):
        bg.set(x, y, (60, 30, 30))
        bg.set(x + 1, y, (80, 40, 35) if i % 3 else (50, 25, 25))
    topx, topy = round(pts[-1][0]), round(pts[-1][1])
    gulls = [(10, 6, 0.0), (22, 9, 1.7)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        shimmer(f, 64, 19, 25, 4, 1.0, t, N, (255, 190, 90))
        # the sea washes up and back over the sand, twice per loop
        for x in range(W):
            edge = 26.5 + 1.3 * math.sin(TAU * 2 * t / N + x * 0.07) + 0.4 * math.sin(x * 0.3)
            for y in range(26, int(edge)):
                f.set(x, y, (40, 40, 85))
            ey = int(edge)
            if math.sin(x * 0.7 + TAU * 4 * t / N) > -0.4:
                f.set(x, ey, (230, 220, 235))
            f.set(x, ey + 1, (150, 105, 75))
        # a sailboat bobbing on the horizon
        by = 15 + round(0.6 * math.sin(TAU * 2 * t / N))
        f.rect(26, by + 3, 33, by + 3, (40, 20, 50))
        f.rect(27, by + 4, 32, by + 4, (40, 20, 50))
        for i in range(5):
            f.rect(30 - i // 2, by - 1 + i, 30, by - 1 + i, (60, 30, 60))
        f.set(30, by - 2, (60, 30, 60))
        # palm fronds sway
        for i, a0 in enumerate((-2.9, -2.4, -1.8, -1.2, -0.5, 0.0)):
            a = a0 + 0.12 * math.sin(TAU * 2 * t / N + i)
            for s in range(1, 10):
                f.set(topx + math.cos(a) * s, topy + math.sin(a) * s + 0.05 * s * s, (25, 55, 35))
        f.set(topx, topy, (50, 30, 25))
        for x0, y0, ph in gulls:
            gx = round(wrap(x0 + W + 20 - t * (W + 20) / N, W + 20, -10))
            gy = y0 + round(math.sin(TAU * 2 * t / N + ph))
            bird(f, gx, gy, math.sin(TAU * 6 * t / N + ph) > 0, (40, 20, 40))
        frames.append(f)
    return frames, 70


# ---------------------------------------------------------------- city at night

def city_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 31, [(8, 8, 38), (22, 18, 58), (55, 32, 72)])
    sky = copy_frame(bg)
    stars = make_stars(61, 20, ymax=9)
    bg.disc(16, 5, 3, (230, 230, 200))
    r = random.Random(62)
    x = 0
    while x < W:
        w, h = r.randint(5, 10), r.randint(8, 16)
        bg.rect(x, 26 - h, x + w - 1, 27, (32, 34, 62))
        for wy in range(26 - h + 2, 26, 3):
            for wx in range(x + 1, x + w - 1, 2):
                if r.random() < 0.25:
                    bg.set(wx, wy, (90, 80, 60))
        x += w
    wins, x, tall = [], 2, None
    while x < W - 4:
        w, h = r.randint(8, 14), r.randint(10, 24)
        c = r.choice([(48, 48, 74), (40, 42, 66), (55, 50, 70)])
        bg.rect(x, 27 - h, x + w - 1, 27, c)
        if tall is None or h > tall[1]:
            tall = (x + w // 2, h)
        for wy in range(27 - h + 2, 26, 3):
            for wx in range(x + 1, x + w - 1, 2):
                v = r.random()
                if v < 0.5:
                    col = r.choice([(255, 210, 110), (255, 220, 150), (180, 210, 255)])
                    wins.append((wx, wy, col, r.uniform(0, TAU), r.random() < 0.12))
        x += w + r.randint(1, 4)
    ax, ah = tall
    bg.rect(ax, 27 - ah - 4, ax, 27 - ah - 1, (80, 80, 100))
    # elevated railway and the road
    for xx in range(W):
        bg.set(xx, 21, (85, 85, 105))
    for px in range(4, W, 20):
        bg.rect(px, 22, px + 1, 27, (70, 70, 90))
    bg.rect(0, 28, W - 1, 31, (34, 34, 46))
    for xx in range(0, W, 8):
        bg.rect(xx, 30, xx + 3, 30, (110, 100, 60))
    stars = sky_stars(stars, bg, sky)
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N)
        for wx, wy, col, ph, flips in wins:
            on = (math.sin(TAU * t / N + ph) > -0.3) if flips else True
            f.set(wx, wy, col if on else (60, 55, 50))
        if t % 24 < 6:
            f.set(ax, 27 - ah - 5, (255, 40, 40))
            glow(f, ax, 27 - ah - 5, 3, (255, 40, 40), 0.4)
        # a train crosses the bridge once per loop
        tx = round(wrap(-60 + t * (W + 70) / N, W + 70, -62))
        for car in range(3):
            cx = tx + car * 20
            f.rect(cx, 17, cx + 18, 20, (150, 155, 175))
            f.rect(cx, 17, cx + 18, 17, (110, 115, 140))
            for wx in range(cx + 2, cx + 17, 3):
                f.rect(wx, 18, wx + 1, 19, (255, 230, 150))
        f.rect(tx + 58, 18, tx + 59, 20, (150, 155, 175))
        f.set(tx + 59, 19, (255, 255, 220))
        # cars: headlights going right in the near lane, tail lights going left in the far one
        for k in range(3):
            cx = round(wrap(k * 50 + t * 2 * (W + 10) / N, W + 10, -6))
            f.rect(cx, 29, cx + 4, 29, (60, 60, 80))
            f.set(cx + 5, 29, (255, 255, 230))
            f.add(cx + 6, 29, (255, 255, 200), 0.5)
            dx = round(wrap(k * 47 + 20 - t * 3 * (W + 10) / N, W + 10, -6))
            f.rect(dx, 31, dx + 4, 31, (60, 60, 80))
            f.set(dx - 1, 31, (255, 30, 30))
        frames.append(f)
    return frames, 60


# ---------------------------------------------------------------- the bush: kookaburra and a waterfall

def bush_scene():
    N = 64
    bg = Frame()
    vgrad(bg, 0, 31, [(70, 130, 210), (150, 190, 230), (190, 210, 220)])
    for x in range(W):
        for y in range(int(ridge(x, 19, ((2, 2, 1), (1, 5, 0)))), H):
            bg.set(x, y, (80, 120, 105))
        for y in range(int(ridge(x, 27, ((0.8, 7, 2),))), H):
            bg.set(x, y, (140, 115, 60) if (x + y) % 5 else (120, 100, 50))
    # gum trees: pale trunks, grey-green canopies
    for tx_, top, lean in ((30, 8, 0), (66, 6, 1), (84, 11, -1)):
        for y in range(top + 3, 28):
            xx = tx_ + lean * (28 - y) // 8
            bg.set(xx, y, (215, 210, 195))
            bg.set(xx + 1, y, (170, 160, 150))
        r = random.Random(tx_)
        for _ in range(7):
            bg.disc(tx_ + r.uniform(-8, 8), top + r.uniform(-2, 4), r.uniform(2, 3.5), r.choice([(80, 120, 85), (100, 140, 95), (70, 105, 80)]))
    # the branch the kookaburra sits on
    bg.line(31, 22, 46, 20, (160, 150, 135))
    # a rocky cliff on the right, a creek spilling over a notch in it into a pool
    rock, rock_dk, rock_lt = (110, 95, 82), (82, 70, 62), (140, 125, 108)
    for x in range(96, W):
        top = 7 + 2 * math.sin(x * 0.45) + (3 if x < 100 else 0) + max(0, 100 - x) * 2
        for y in range(int(top), H):
            ledge = (y + (x // 5) * 2) % 6 == 0
            c = rock_lt if ledge else (rock_dk if (x * 3 + y * 5) % 7 == 0 or x > 118 else rock)
            bg.set(x, y, c)
        bg.set(x, int(top), (90, 130, 70))                      # grass along the top
        if x % 4 == 0:
            bg.set(x, int(top) - 1, (70, 115, 60))
    for fx, fy in ((99, 17), (101, 22), (117, 14), (121, 20)):  # ferns in the cracks
        for d in (-1, 0, 1):
            bg.set(fx + d, fy - (1 if d == 0 else 0), (70, 130, 60))
    wx0, wx1 = 105, 111                                           # the fall, between these columns
    for x in range(wx0 - 1, wx1 + 2):
        bg.set(x, 7, (60, 110, 170))                              # the creek in its notch
        bg.set(x, 6, rock_dk if x in (wx0 - 1, wx1 + 1) else (40, 100, 160))
    for y in range(26, H):                                        # a rounded pool with rocks round it
        for x in range(99, W):
            if ((x - 110) / 14) ** 2 + ((y - 31) / 5) ** 2 <= 1:
                bg.set(x, y, mix((50, 120, 190), (30, 80, 150), (y - 26) / 5))
    for rx_, ry_ in ((99, 28), (101, 30), (122, 27), (125, 29)):
        bg.rect(rx_, ry_, rx_ + 2, ry_ + 1, rock_dk)
        bg.rect(rx_, ry_, rx_ + 1, ry_, rock_lt)
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        # falling water: vertical streaks, every column at one speed but its own offset (so they never band),
        # widening a little as it falls
        for y in range(8, 28):
            spread = (y - 8) / 20
            xa, xb = wx0 - round(spread), wx1 + round(spread * 1.5)
            for x in range(xa, xb + 1):
                v = math.sin(TAU * ((y - 8) / 7 - 4 * t / N) + (x * 97 % 13) * 0.48)  # same speed, own offset
                edge = x in (xa, xb)
                c = (240, 248, 255) if v > 0.5 else ((150, 200, 245) if v > -0.3 else (100, 165, 230))
                f.set(x, y, scale(c, 0.85) if edge else c)
        for x in range(wx0, wx1 + 1):                             # the bright lip where it tips over
            f.set(x, 7, (200, 230, 255))
        # foam and mist where it lands
        for k in range(10):
            p = (t * 4 / N + k / 10) % 1
            x = 108 + (k - 4.5) * (1 + p * 1.6)
            f.add(x, 27 - math.sin(math.pi * p) * 3, (240, 248, 255), 0.9 * (1 - p))
        glow(f, 108, 27, 7, (220, 235, 255), 0.25 + 0.08 * math.sin(TAU * 2 * t / N))
        for x in range(100, W):                                   # rings spreading over the pool
            if math.sin(x * 0.7 - TAU * 4 * t / N) > 0.7 and abs(x - 108) > 4:
                f.set(x, 28, (150, 200, 245))
        # kookaburra: laughs (head bobs, beak opens, HA rises) in the middle of the loop
        laughing = 16 <= t < 44
        bob = (1 if (t // 2) % 2 else 0) if laughing else 0
        kx, ky = 38, 13 + bob
        f.disc(kx - 1, ky + 5, 2.5, (125, 85, 45))         # body
        f.set(kx - 2, ky + 4, (70, 120, 200))               # blue wing fleck
        f.set(kx - 1, ky + 4, (70, 120, 200))
        f.rect(kx - 4, ky + 6, kx - 3, ky + 9, (130, 70, 40))  # tail
        f.set(kx - 4, ky + 7, (60, 40, 30))
        f.disc(kx + 1, ky + 1, 2.2, (235, 225, 195))        # head
        f.rect(kx, ky + 1, kx + 2, ky + 1, (90, 60, 35))    # eye stripe
        f.set(kx + 1, ky + 1, (20, 15, 10))
        f.rect(kx + 3, ky + 1, kx + 5, ky + 1, (50, 45, 40))  # beak
        if laughing and (t // 2) % 2:
            f.rect(kx + 3, ky + 3, kx + 5, ky + 3, (200, 190, 150))
        else:
            f.rect(kx + 3, ky + 2, kx + 4, ky + 2, (200, 190, 150))
        # a rosella flies past
        rx = round(wrap(W + 10 - t * (W + 20) / N, W + 20, -10))
        ry = 4 + round(1.5 * math.sin(TAU * 2 * t / N))
        up = (t // 2) % 2
        f.rect(rx, ry, rx + 3, ry, (230, 30, 30))
        f.set(rx, ry - 1, (230, 30, 30))
        f.set(rx - 1, ry, (240, 180, 60))
        f.set(rx + 4, ry + 1, (40, 90, 230))
        f.set(rx + 5, ry + 1, (40, 90, 230))
        f.set(rx + 1, ry - 1 if up else ry + 1, (40, 90, 230))
        f.set(rx + 2, ry - 2 if up else ry + 2, (40, 90, 230))
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- deep sea

def deepsea_scene():
    N = 160
    bg = Frame()
    vgrad(bg, 0, 31, [(12, 28, 70), (6, 14, 44), (3, 6, 26)])
    rb = random.Random(71)
    for x in range(W):
        for y in range(int(29 + math.sin(x / 9) + 0.5 * math.sin(x / 3)), H):
            bg.set(x, y, (40, 34, 46) if rb.random() > 0.2 else (55, 46, 58))
    worms = [(rb.randrange(4, W - 4), rb.choice([(255, 60, 200), (60, 240, 220), (120, 255, 120)]), rb.uniform(0, TAU)) for _ in range(9)]
    snow = [(rb.uniform(0, W), rb.uniform(0, H), rb.uniform(0, TAU)) for _ in range(30)]
    lantern = [(rb.uniform(0, 30), rb.uniform(-3, 3)) for _ in range(6)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        # a whale glides past in the dark, far back
        wx = round(wrap(-40 + t * (W + 60) / N, W + 60, -45))
        wc = (26, 48, 90)
        for i in range(36):
            hh = 4.5 * math.sin(math.pi * min(1, (i + 2) / 34)) ** 0.7
            for j in range(int(-hh), int(hh * 0.8) + 1):
                f.set(wx + i, 11 + j, wc)
        fl = round(2 * math.sin(TAU * 4 * t / N))
        f.line(wx, 11, wx - 4, 8 + fl, wc)
        f.line(wx, 11, wx - 4, 13 + fl, wc)
        f.line(wx + 20, 14, wx + 16, 17, wc)
        # marine snow drifts down
        for x0, y0, ph in snow:
            y = (y0 + t * H / N) % H
            f.set(x0 + math.sin(TAU * 2 * t / N + ph), y, (80, 90, 110))
        # glowing tube worms on the floor
        for x, c, ph in worms:
            base = int(29 + math.sin(x / 9) + 0.5 * math.sin(x / 3))
            f.rect(x, base - 2, x, base - 1, (70, 60, 70))
            b = pulse(t, N, 2, ph)
            f.set(x, base - 3, scale(c, 0.4 + 0.6 * b))
            if b > 0.6:
                glow(f, x, base - 3, 2.5, c, 0.3)
        # a glowing jellyfish rising and sinking
        jx, jy = 92, 12 + round(4 * math.sin(TAU * t / N))
        jc = mix((80, 220, 255), (255, 90, 230), pulse(t, N, 2))
        glow(f, jx, jy, 6, jc, 0.25)
        for dx in range(-3, 4):
            f.set(jx + dx, jy + (1 if abs(dx) == 3 else 0), jc)
        for dx in range(-2, 3):
            f.set(jx + dx, jy - 1, scale(jc, 0.7))
        for dx in (-2, 0, 2):
            for j in range(5):
                f.set(jx + dx + round(0.6 * math.sin(TAU * 4 * t / N + j + dx)), jy + 2 + j, scale(jc, 0.7 - j * 0.12))
        # lanternfish school
        sx = round(wrap(W + t * 2 * (W + 40) / N, W + 40, -35))
        for dx, dy in lantern:
            x, y = sx + round(dx), 6 + round(dy + math.sin(TAU * 4 * t / N + dx))
            f.set(x, y, (90, 110, 140))
            f.set(x + 1, y, (170, 255, 230))
        # an anglerfish with its lure
        ax = round(wrap(W + 10 - t * (W + 30) / N, W + 30, -20))
        ay = 20 + round(1.5 * math.sin(TAU * 2 * t / N))
        body = (130, 105, 150)
        f.disc(ax + 4, ay + 2, 3.5, body)
        f.rect(ax + 7, ay, ax + 9, ay + 4, body)
        f.line(ax + 9, ay, ax + 11, ay - 2, body)
        f.line(ax + 9, ay + 4, ax + 11, ay + 6, body)
        f.rect(ax, ay + 3, ax + 2, ay + 3, (20, 15, 25))      # mouth
        for i in range(0, 3, 2):
            f.set(ax + i, ay + 2, WHITE)
            f.set(ax + 1 + i, ay + 4, WHITE)
        f.set(ax + 3, ay, (255, 255, 200))                    # eye
        f.line(ax + 4, ay - 1, ax + 1, ay - 5, (110, 95, 120))
        f.line(ax + 1, ay - 5, ax - 2, ay - 4, (110, 95, 120))
        lb = pulse(t, N, 3)
        f.set(ax - 3, ay - 3, mix((120, 200, 160), (240, 255, 220), lb))
        glow(f, ax - 3, ay - 3, 4 + 2 * lb, (170, 255, 210), 0.5)
        frames.append(f)
    return frames, 70


# ---------------------------------------------------------------- moonlit lake, fishing off the jetty

def lake_scene():
    N = 64
    bg = Frame()
    vgrad(bg, 0, 17, [(8, 10, 42), (22, 26, 70)])
    glow(bg, 92, 6, 10, (160, 170, 220), 0.3)
    bg.disc(92, 6, 3.5, (235, 235, 210))
    for x in range(W):
        top = int(ridge(x, 14, ((1.5, 3, 1), (1, 11, 0))))
        for y in range(top, 18):
            bg.set(x, y, (14, 34, 34))
        if (x * 7) % 9 == 0:
            for y in range(top - 3, top):
                bg.set(x, y, (14, 34, 34))
    vgrad(bg, 18, 31, [(22, 30, 72), (10, 16, 46)])
    # jetty and the angler
    bg.rect(0, 22, 30, 23, (100, 72, 48))
    for px in (3, 14, 26):
        bg.rect(px, 24, px + 1, 31, (70, 50, 35))
    ac = (60, 62, 88)
    bg.rect(21, 15, 24, 21, ac)            # back
    bg.disc(23, 13, 1.6, ac)               # head
    bg.rect(25, 18, 28, 19, ac)            # legs over the edge
    bg.rect(28, 20, 28, 24, ac)
    bg.line(25, 17, 40, 9, (150, 130, 100))   # rod
    reeds = [(rx, random.Random(rx).randint(4, 8), random.Random(rx).uniform(0, TAU)) for rx in range(33, 46, 2)]
    flies = [(random.Random(k).uniform(30, 50), random.Random(k + 9).uniform(14, 22), k) for k in range(4)]
    bx = 54
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        shimmer(f, 92, 18, 30, 2, 0.6, t, N, (200, 205, 240))
        # bobber: bobs, then a bite pulls it under once per loop
        bite = 40 <= t < 46
        by = 22 + round(0.5 * math.sin(TAU * 4 * t / N)) + (2 if bite else 0)
        f.line(40, 9, bx, by - 1, (110, 110, 130))
        if not bite:
            f.set(bx, by - 1, (255, 40, 40))
        f.set(bx, by, (240, 240, 240) if not bite else (60, 70, 110))
        ripple(f, bx, 22, (t - 40) / 20, 6, (150, 160, 220))
        ripple(f, bx, 22, (t - 48) / 16, 5, (150, 160, 220))
        # a fish jumps
        if 8 <= t < 20:
            p = (t - 8) / 12
            fx_, fy = 66 + p * 12, 23 - math.sin(math.pi * p) * 7
            ang = math.cos(math.pi * p)
            for k in range(3):
                f.set(fx_ - k, fy + ang * k * 0.8, (210, 220, 240))
        ripple(f, 66, 23, (t - 8) / 14, 5, (170, 180, 230))
        ripple(f, 78, 23, (t - 20) / 16, 6, (170, 180, 230))
        # reeds sway, fireflies drift
        for rx, h, ph in reeds:
            for i in range(h):
                f.set(rx + 0.12 * i * math.sin(TAU * t / N + ph), 24 - i, (30, 70, 45))
        for x0, y0, k in flies:
            x = x0 + 4 * math.sin(TAU * t / N + k)
            y = y0 + 2 * math.sin(TAU * 2 * t / N + k * 2)
            b = pulse(t, N, 3, k * 1.7)
            if b > 0.4:
                f.set(x, y, mix((60, 80, 20), (220, 255, 90), b))
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- steam train through the hills

def train_scene():
    N = 96  # layers move 1, 2, 3 and 4 screen-widths per loop: ~19 to ~76 px a second
    sky = Frame()
    vgrad(sky, 0, 22, [(70, 110, 200), (160, 170, 210), (250, 190, 130)])
    glow(sky, 104, 12, 9, (255, 220, 150), 0.5)
    sky.disc(104, 12, 3, (255, 235, 170))
    far = [ridge(x, 13, ((3, 1, 0.3), (2, 3, 1.1), (1, 7, 2.0))) for x in range(W)]
    mid = [ridge(x, 19, ((2, 2, 0.5), (1, 5, 2.2))) for x in range(W)]
    r = random.Random(81)
    trees = [(r.randrange(0, W), r.randint(4, 7)) for _ in range(9)]
    tufts = [r.randrange(0, W) for _ in range(14)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(sky)
        o1, o2, o3, o4 = (round(t * W * k / N) for k in (1, 2, 3, 4))
        for x in range(W):
            for y in range(int(far[(x + o1) % W]), 23):
                f.set(x, y, (95, 90, 150))
            for y in range(int(mid[(x + o2) % W]), 27):
                f.set(x, y, (60, 125, 70))
        for x0, h in trees:
            x = (x0 - o3) % W
            for xx in (x, x - W, x + W):
                f.rect(xx, 26 - 2, xx, 26, (70, 45, 25))
                f.disc(xx, 23 - h // 2, h / 2.2, (35, 95, 45))
        f.rect(0, 27, W - 1, 31, (95, 80, 55))
        for x in range(W):
            f.set(x, 27, (150, 140, 130))
            if (x + o4) % 4 == 0:
                f.set(x, 28, (90, 60, 40))
        for x0 in tufts:
            x = (x0 - o4) % W
            f.set(x, 30, (90, 150, 60))
            f.set(x + 1, 31, (70, 130, 50))
        # the train stays put, rocking on the rail joints
        dy = 1 if t % 8 < 2 else 0
        for c in range(3):
            cx = 10 + c * 22
            f.rect(cx, 17 + dy, cx + 19, 24 + dy, (150, 40, 45))
            f.rect(cx, 16 + dy, cx + 19, 16 + dy, (90, 30, 35))
            for wx in range(cx + 2, cx + 18, 4):
                f.rect(wx, 19 + dy, wx + 2, 21 + dy, (255, 225, 150))
            f.rect(cx + 20, 22 + dy, cx + 21, 22 + dy, (40, 40, 40))
        lx = 76
        f.rect(lx, 15 + dy, lx + 9, 24 + dy, (30, 110, 60))      # cab
        f.rect(lx - 1, 14 + dy, lx + 10, 14 + dy, (25, 25, 30))
        f.rect(lx + 2, 17 + dy, lx + 7, 19 + dy, (255, 225, 150))
        f.rect(lx + 10, 18 + dy, lx + 28, 24 + dy, (30, 110, 60))  # boiler
        f.rect(lx + 26, 18 + dy, lx + 28, 24 + dy, (25, 25, 30))
        f.rect(lx + 22, 14 + dy, lx + 24, 17 + dy, (25, 25, 30))   # chimney
        f.rect(lx + 15, 16 + dy, lx + 17, 17 + dy, (200, 170, 60))  # dome
        f.set(lx + 29, 21 + dy, (255, 250, 210))
        for wx in list(range(12, 70, 7)) + [lx + 4, lx + 13, lx + 19, lx + 25]:
            big = wx > lx
            rr = 2.2 if big else 1.6
            f.disc(wx, 25 - (0.4 if big else 0), rr, (40, 35, 35))
            a = TAU * 30 * t / N  # turns in step with the ground going by
            f.set(wx + round(math.cos(a) * (rr - 0.8)), 25 + round(math.sin(a) * (rr - 0.8)), (200, 50, 40))
        # steam puffs stream back over the carriages
        for k in range(5):
            p = (t * 2 / N + k / 5) % 1
            px, py = lx + 23 - p * 70, 12 + dy - p * 9 + 2 * math.sin(p * 9)
            rad = 1.2 + p * 3
            for yy in range(int(py - rad), int(py + rad) + 1):
                for xx in range(int(px - rad), int(px + rad) + 1):
                    if (xx - px) ** 2 + (yy - py) ** 2 <= rad * rad:
                        f.add(xx, yy, (240, 240, 240), 0.75 * (1 - p))
        frames.append(f)
    return frames, 70


# ---------------------------------------------------------------- hot air balloons at sunrise

def balloon(f, cx, cy, rad, c1, c2, flame):
    for y in range(int(cy - rad), int(cy + rad * 1.3) + 1):
        dy = y - cy
        hw = math.sqrt(max(0, rad * rad - dy * dy)) if dy < 0 else rad * (1 - dy / (rad * 1.45))
        for x in range(int(cx - hw), int(cx + hw) + 1):
            stripe = int((x - cx) / max(1, hw) * 2 + 2.5) % 2
            c = c1 if stripe else c2
            f.set(x, y, scale(c, 0.65) if x > cx + hw * 0.5 else c)
    bot = int(cy + rad * 1.3)
    gap = max(1, int(rad * 0.4))
    f.line(cx - gap, bot, cx - 1, bot + 2, (110, 90, 70))
    f.line(cx + gap, bot, cx + 1, bot + 2, (110, 90, 70))
    f.rect(cx - 1, bot + 3, cx + 1, bot + 4 if rad > 4 else bot + 3, (140, 90, 45))
    if flame:
        f.set(cx, bot + 1, (255, 220, 80))
        glow(f, cx, bot, 3, (255, 180, 60), 0.5)


def balloons_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 24, [(40, 60, 140), (140, 110, 165), (255, 170, 110)])
    glow(bg, 98, 22, 16, (255, 200, 120), 0.5, sy=0.6)
    bg.disc(98, 22, 5, (255, 225, 140))
    for x in range(W):
        for y in range(int(ridge(x, 21, ((2, 2, 0.4), (1, 5, 1)))), H):
            bg.set(x, y, (70, 90, 120))
        for y in range(int(ridge(x, 26, ((1.5, 3, 2), (0.7, 9, 0)))), H):
            bg.set(x, y, (45, 100, 60))
    for x in range(W):
        bg.add(x, 23, (230, 200, 220), 0.35)
        bg.add(x, 24, (230, 200, 220), 0.2)
    balls = [(24, 10, 6, (230, 40, 40), (255, 210, 60), 0.0, 10),
             (58, 15, 4, (60, 120, 255), (255, 255, 255), 1.6, 40),
             (82, 6, 3, (40, 190, 90), (255, 150, 30), 3.1, 70),
             (112, 12, 2.5, (200, 60, 220), (255, 230, 120), 4.4, 25)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for x0, y0, rad, c1, c2, ph, burn in sorted(balls, key=lambda b: b[2]):  # far (small) first
            x = x0 + round(2 * math.sin(TAU * t / N + ph))
            y = y0 + round(2 * math.sin(TAU * 2 * t / N + ph))
            balloon(f, x, y, rad, c1, c2, burn <= t < burn + 8 and rad > 3)
        for k, (x0, y0) in enumerate(((10, 4), (16, 6))):
            bx = round(wrap(x0 + t * (W + 20) / N, W + 20, -10))
            bird(f, bx, y0 + round(math.sin(TAU * 2 * t / N + k)), math.sin(TAU * 6 * t / N + k) > 0, (60, 40, 70))
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- green hill (a take on the classic desktop view)

def hill_scene():
    """A broad hill cresting left of centre and falling away gently to the right, a hazy hill
    behind, a cobalt sky paling to the horizon, puffy clouds whose shadows cross the grass."""
    N = 128
    bg = Frame()
    vgrad(bg, 0, 24, [(8, 45, 165), (30, 95, 215), (120, 170, 235), (175, 205, 240)])
    crest_x = 42
    front = [15.5 + 3 * ((x - crest_x) / crest_x) ** 2 if x < crest_x else 15.5 + 9 * ((x - crest_x) / (W - crest_x)) ** 1.6
             for x in range(W)]
    back = [20.5 + 4 * ((x - 112) / 40) ** 2 for x in range(W)]
    for x in range(W):
        for y in range(int(back[x]), H):
            bg.set(x, y, mix((110, 160, 120), (80, 140, 80), (y - back[x]) / 6))
    grass = Frame()
    for x in range(W):
        for y in range(int(front[x]), H):
            d = y - front[x]
            c = mix((175, 225, 60), (85, 180, 35), d / 4) if d < 4 else mix((85, 180, 35), (30, 110, 20), (d - 4) / 12)
            bg.set(x, y, c)
            grass.set(x, y, WHITE)
    clouds = [(c, cloud_shape(0, cy, rx, sd)) for c, cy, rx, sd in ((18, 6, 13, 95), (70, 4, 9, 96), (112, 8, 11, 97), (156, 5, 7, 98))]
    wisps = [(40, 2, 22), (100, 11, 16)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for x0, y, ln in wisps:
            ox = round(wrap(x0 + t * (W + 50) / N, W + 50, -25))
            for i in range(ln):
                f.add(ox + i, y, (235, 245, 255), 0.5 * math.sin(math.pi * i / ln))
        for cx, pts in clouds:
            ox = round(wrap(cx + t * (W + 50) / N, W + 50, -25))
            for dx, yy, s in pts:
                f.set(ox + dx, yy, mix((175, 195, 225), (255, 255, 255), s))
            # its shadow on the hill, a little behind and below
            sx = ox - 6
            for x in range(sx - 18, sx + 19):
                if 0 <= x < W:
                    sy = front[x] + 7
                    for y in range(int(sy - 4), int(sy + 5)):
                        if grass.get(x, y) == WHITE:
                            k = 1 - ((x - sx) / 18) ** 2 - ((y - sy) / 4.5) ** 2
                            if k > 0:
                                f.add(x, y, (25, 80, 20), 0.3 * k)
        frames.append(f)
    return frames, 70


# ---------------------------------------------------------------- outback sunset

ROO_UP = ["......##.", ".....###.", ".....####", "...####..", "..#####..", ".######..", "##..#....", "#....#..."]
ROO_DOWN = ["......##.", ".....###.", ".....####", "...####..", "..#####..", ".######..", "###.##..."]


def outback_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 20, [(55, 30, 100), (190, 75, 70), (255, 140, 60), (255, 190, 90)])
    glow(bg, 40, 19, 18, (255, 170, 70), 0.5, sy=0.6)
    bg.disc(40, 19, 6, (255, 215, 110))
    for x in range(66, 116):
        top = 15 if 74 <= x <= 104 else 15 + (74 - x if x < 74 else x - 104) * 0.6
        for y in range(int(top), 21):
            bg.set(x, y, (105, 50, 65) if x < 100 else (85, 40, 55))
    r = random.Random(301)
    for x in range(W):
        for y in range(20, H):
            c = mix((175, 75, 38), (115, 42, 24), (y - 20) / 11)
            bg.set(x, y, c if r.random() > 0.12 else scale(c, 0.8))
    for _ in range(14):
        x, y = r.randrange(0, W), r.randint(22, 30)
        for dx in (-1, 0, 1):
            bg.set(x + dx, y, (115, 110, 50))
        bg.set(x, y - 1, (130, 125, 60))
    # windmill: lattice tower, tail vane
    dark = (45, 25, 35)
    hx, hy = 100, 8
    bg.line(96, 28, hx - 1, hy + 2, dark)
    bg.line(104, 28, hx + 1, hy + 2, dark)
    for y in range(12, 28, 4):
        hw = 1 + (y - hy) * 4 / 20
        bg.line(hx - hw, y, hx + hw, y + 3, dark)
        bg.line(hx + hw, y, hx - hw, y + 3, dark)
    bg.rect(hx, hy - 1, hx + 6, hy - 1, dark)
    bg.rect(hx + 5, hy - 3, hx + 7, hy, dark)
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for i in range(8):
            a = TAU * i / 8 + TAU * 2 * t / N / 8  # two blade-spacings per loop; 8 blades look the same each step
            for d in range(2, 7):
                f.set(hx + math.cos(a) * d, hy + math.sin(a) * d, dark)
        f.disc(hx, hy, 1.2, dark)
        for k, x0 in enumerate((0, 38)):
            x = round(wrap(x0 - 20 + t * (W + 40) / N, W + 40, -20))
            ph = ((t + k * 3) % 8) / 8
            up = 0.15 < ph < 0.85
            y = 22 - round(4 * math.sin(math.pi * ph)) if up else 22
            f.sprite(ROO_UP if up else ROO_DOWN, {"#": (60, 28, 28)}, x, y)
        for k, (x0, y0) in enumerate(((0, 4), (8, 6), (14, 3))):
            gx = round(wrap(x0 + W + 20 - t * (W + 20) / N, W + 20, -10))
            bird(f, gx, y0 + round(math.sin(TAU * 2 * t / N + k)), math.sin(TAU * 8 * t / N + k) > 0, (240, 160, 175))
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- Great Barrier Reef

def reef_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 27, [(50, 180, 225), (25, 130, 200), (15, 90, 165)])
    r = random.Random(311)
    sand = [27 + math.sin(x / 8) + 0.5 * math.sin(x / 3) for x in range(W)]
    for x in range(W):
        for y in range(int(sand[x]), H):
            bg.set(x, y, (225, 205, 150) if r.random() > 0.12 else (200, 180, 130))
    # brain corals, staghorn, a sea fan
    for cx, rad, c in ((14, 4, (240, 140, 170)), (60, 3.5, (240, 210, 90)), (112, 4.5, (200, 120, 230))):
        base = int(sand[cx])
        for y in range(int(base - rad), base + 1):
            for x in range(int(cx - rad * 1.3), int(cx + rad * 1.3) + 1):
                if ((x - cx) / 1.3) ** 2 + (y - base) ** 2 <= rad * rad:
                    bg.set(x, y, c if (x + 2 * y) % 3 else scale(c, 0.75))
    for cx, c in ((30, (255, 130, 60)), (36, (170, 90, 255)), (90, (255, 100, 120)), (122, (255, 160, 60))):
        base = int(sand[cx])
        rc = random.Random(cx)
        for k in range(4):
            dx = rc.choice((-1, 1)) * rc.uniform(0.3, 0.9)
            for s_ in range(rc.randint(5, 9)):
                bg.set(cx + dx * s_ + k - 1.5, base - s_, c)
    fx, fbase = 74, int(sand[74])
    for i in range(-5, 6):
        for s_ in range(9):
            if abs(i) <= s_ * 0.7:
                bg.set(fx + i, fbase - s_, (170, 60, 170) if (i + s_) % 2 else (130, 40, 140))
    anem = [(46 + k, r.uniform(0, TAU), 4 + (k % 2)) for k in range(-4, 5, 2)]
    school = [(r.uniform(0, 18), r.uniform(-3, 3)) for _ in range(9)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for k in range(4):
            ox = k * 32 + t * 32 / N
            for y in range(0, 26):
                for w in range(2):
                    f.add(round(ox + w - y * 0.5) % W, y, (200, 240, 255), 0.13 * (1 - y / 26))
        for x in range(W):
            if math.sin(x / 3 + TAU * 2 * t / N) > 0.7:
                f.set(x, 0, (170, 230, 255))
            v = math.sin(x * 0.45 + 2 * math.sin(TAU * 2 * t / N + x * 0.1))
            if v > 0.85:
                f.add(x, int(sand[x]) + 1, (255, 250, 220), 0.5)
        f.rect(43, int(sand[46]) - 1, 49, int(sand[46]), (200, 60, 120))
        for ax_, ph, ln in anem:
            base = int(sand[46]) - 1
            for i in range(ln):
                f.set(ax_ + 1.2 * (i / ln) * math.sin(TAU * 2 * t / N + ph + i * 0.4), base - 1 - i,
                      (255, 130, 200) if i == ln - 1 else (110, 240, 220))
        # a manta ray, the other way, further back: drawn before the turtle
        mx = round(wrap(-20 + t * (W + 40) / N, W + 40, -20))
        my = 17 + round(math.sin(TAU * 2 * t / N + 1))
        wing = 1.5 * math.sin(TAU * 4 * t / N)
        mc, mb = (35, 70, 115), (25, 50, 85)
        for k in range(-7, 8):
            hw = 3.2 * (1 - abs(k) / 8)
            yk = my + k * 0.6 - wing * abs(k) / 7
            for dx in range(round(-hw), round(hw) + 1):
                f.set(mx + dx, yk, mc if abs(dx) < hw - 0.8 else mb)
        f.line(mx - 3, my, mx - 10, my, mb)
        f.set(mx + 3, my - 1, (90, 140, 190))
        f.set(mx + 3, my + 1, (90, 140, 190))
        # turtle glides right to left
        tx = round(wrap(W + 10 - t * (W + 40) / N, W + 40, -20))
        ty = 9 + round(1.5 * math.sin(TAU * 2 * t / N))
        flap = round(2 * math.sin(TAU * 6 * t / N))
        for dx, dy in ((2, 0), (8, 0)):
            f.line(tx + dx, ty + 2, tx + dx + 2, ty - 1 + flap if dx == 2 else ty + 5 - flap, (120, 160, 90))
        for y in range(ty, ty + 5):
            for x in range(tx + 1, tx + 11):
                if ((x - tx - 6) / 5) ** 2 + ((y - ty - 2) / 2.5) ** 2 <= 1:
                    f.set(x, y, (110, 90, 45) if (x + y) % 3 else (150, 125, 60))
        f.disc(tx, ty + 2, 1.4, (130, 170, 100))
        f.set(tx - 1, ty + 1, BLACK)
        # a school of yellow fish
        sx = round(wrap(30 + t * 2 * (W + 30) / N, W + 30, -25))
        for dx, dy in school:
            x, y = sx + round(dx), 20 + round(dy + math.sin(TAU * 4 * t / N + dx))
            f.set(x, y, (255, 225, 40))
            f.set(x - 1, y, (40, 90, 230))
        frames.append(f)
    return frames, 70


# ---------------------------------------------------------------- rain on the glass

def rainglass_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 31, [(14, 16, 40), (24, 22, 50), (40, 30, 55)])
    r = random.Random(321)
    for _ in range(26):
        x, y = r.uniform(0, W), r.uniform(6, 30)
        c = r.choice([(255, 190, 90), (255, 140, 60), (255, 240, 200), (230, 50, 50), (80, 140, 255), (255, 220, 120)])
        glow(bg, x, y, r.uniform(3, 6), c, r.uniform(0.2, 0.4))
    for x in range(W):
        bg.set(x, 31, (70, 50, 40))
    beads = [(r.randrange(0, W), r.randrange(0, 31)) for _ in range(70)]
    runs = [(r.uniform(4, W - 4), r.uniform(0, H + 12), r.choice((1, 2)), r.uniform(0, TAU)) for _ in range(8)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for x, y in beads:
            c = bg.get(x, y)
            f.set(x, y, mix(c, (190, 205, 235), 0.45))
        for x0, y0, k, ph in runs:
            yh = (y0 + t * k * (H + 12) / N) % (H + 12) - 4
            for j in range(7):
                y = yh - j
                x = x0 + 0.6 * math.sin(y * 0.4 + ph)
                if j == 0:
                    f.set(x, y, (225, 235, 255))
                    f.set(x, y + 1, (160, 180, 220))
                else:
                    f.add(x, y, (170, 190, 230), 0.35 * (1 - j / 7))
        frames.append(f)
    return frames, 70


# ---------------------------------------------------------------- night drive

def nightdrive_scene():
    N = 48
    hz = 13
    bg = Frame()
    vgrad(bg, 0, hz, [(6, 8, 36), (24, 22, 60)])
    sky = copy_frame(bg)
    glow(bg, 64, hz, 40, (255, 150, 70), 0.3, sy=0.15)
    for x in range(W):
        top = ridge(x, hz - 1, ((1.5, 2, 0.4), (1, 5, 1.7)))
        for y in range(int(top), hz + 1):
            bg.set(x, y, (20, 22, 40))
        if x % 3 == 0 and 40 < x < 90 and random.Random(x).random() < 0.6:
            bg.set(x, hz, (255, 200, 120))
    bg.disc(108, 4, 2.5, (230, 230, 210))
    stars = sky_stars(make_stars(331, 22, ymax=hz - 2), bg, sky)

    def hw(y):
        return 1.5 + (y - hz) * 3.2

    for y in range(hz + 1, H):
        for x in range(W):
            d = abs(x - 64)
            if d <= hw(y):
                bg.set(x, y, (36, 36, 46))
            else:
                bg.set(x, y, (18, 30, 22))
        for s_ in (-1, 1):
            bg.set(64 + s_ * hw(y), y, (170, 170, 180))
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N)
        # centre dashes rush towards us: world distance d maps to y = hz + 60 / d
        for i in range(8):
            d0 = (i * 4 - t * 8 / N) % 32 + 3
            ya, yb = hz + 60 / (d0 + 1.6), hz + 60 / d0
            for y in range(int(ya), int(yb) + 1):
                if hz < y < H:
                    w = 0 if y < 20 else 1
                    for dx in range(-w, w + 1):
                        f.set(64 + dx, y, (230, 220, 150))
        # streetlights both sides
        for i in range(4):
            d0 = (i * 8 - t * 8 / N) % 32 + 3
            yb = hz + 60 / d0
            s = (yb - hz) / (H - hz)
            for side in (-1, 1):
                x = 64 + side * (hw(yb) + 3 + 6 * s)
                h = 3 + 16 * s
                f.line(x, yb, x, yb - h, (70, 70, 80))
                lx = x - side * (1 + 3 * s)
                f.line(x, yb - h, lx, yb - h, (70, 70, 80))
                glow(f, lx, yb - h + 1, 1.5 + 4 * s, (255, 190, 90), 0.5)
                f.set(lx, yb - h + 1, (255, 230, 160))
        # the car ahead
        cx = 64 + round(1.5 * math.sin(TAU * t / N))
        f.rect(cx - 3, 16, cx + 3, 18, (30, 30, 40))
        for dx in (-3, 3):
            f.set(cx + dx, 17, (255, 40, 30))
            glow(f, cx + dx, 17, 2.5, (255, 30, 20), 0.4)
        frames.append(f)
    return frames, 60


# ---------------------------------------------------------------- lighthouse

def lighthouse_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 20, [(6, 10, 40), (20, 28, 70)])
    sky = copy_frame(bg)
    bg.disc(22, 5, 2.5, (220, 220, 200))
    vgrad(bg, 20, 31, [(18, 35, 75), (10, 20, 50)])
    cliff = [20 if x > 100 else 20 + (100 - x) * 0.9 for x in range(W)]
    for x in range(88, W):
        for y in range(int(cliff[x]), H):
            bg.set(x, y, (65, 58, 62) if (x * 3 + y * 5) % 7 else (50, 45, 50))
        if cliff[x] < 31:
            bg.set(x, int(cliff[x]), (50, 90, 50))
    lx = 112
    for y in range(6, 20):
        hw = 2 + (y - 6) * 0.15
        for x in range(int(lx - hw), int(lx + hw) + 1):
            band = ((y - 6) // 3) % 2
            c = (220, 40, 40) if band else (230, 230, 235)
            bg.set(x, y, scale(c, 0.7) if x > lx else c)
    bg.rect(lx - 3, 5, lx + 3, 5, (60, 60, 70))
    bg.rect(lx - 2, 3, lx + 2, 4, (255, 230, 150))
    bg.rect(lx - 1, 1, lx + 1, 2, (180, 30, 30))
    bg.set(lx, 0, (180, 30, 30))
    stars = sky_stars(make_stars(341, 26, ymax=18), bg, sky)
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N)
        a = TAU * 2 * t / N
        reach = math.cos(a)
        if reach < -0.05:
            ln = 115 * -reach
            for d in range(3, int(ln)):
                spread = 1 + d * 0.06
                for k in range(-int(spread), int(spread) + 1):
                    y = 3.5 + d * 0.03 + k
                    if 0 <= y < 20:
                        f.add(lx - d, y, (255, 240, 180), 0.55 * (1 - d / (ln + 1)) ** 0.7 * (1 - abs(k) / (spread + 1)))
        towards = max(0.0, math.sin(a))
        glow(f, lx, 3.5, 3 + 8 * towards ** 4, (255, 240, 180), 0.35 + 0.5 * towards ** 4)
        # waves and a ship's lights on the horizon
        for k in range(16):
            x = (k * 13 + 5 - t * W / N) % W
            y = 22 + (k * 7) % 9
            if y < cliff[int(x)]:
                f.set(x, y, (90, 120, 170))
                f.set(x + 1, y, (60, 90, 140))
        by = 19 + round(0.4 * math.sin(TAU * 2 * t / N))
        f.rect(34, by, 44, by + 1, (30, 30, 40))
        f.rect(40, by - 2, 42, by - 1, (30, 30, 40))
        for x in (35, 37, 39, 43):
            f.set(x, by, (255, 220, 120))
        if t % 24 < 4:
            f.set(41, by - 3, (255, 40, 40))
        # spray where the sea meets the cliff
        for k in range(6):
            p = (t * 4 / N + k / 6) % 1
            f.add(96 - p * 4 + k % 3, 29 - math.sin(math.pi * p) * 5, (220, 230, 255), 0.8 * (1 - p))
        frames.append(f)
    return frames, 70


# ---------------------------------------------------------------- plane at night

def plane_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 31, [(6, 8, 36), (22, 22, 62), (55, 40, 75)])
    sky = copy_frame(bg)
    bg.disc(100, 5, 3, (230, 230, 210))
    r = random.Random(351)
    city = []
    for x in range(W):
        for y in range(28, H):
            bg.set(x, y, (20, 18, 30))
        for y in range(26, 32):
            if r.random() < 0.12:
                c = r.choice([(255, 200, 110), (255, 230, 170), (255, 150, 80), (200, 220, 255)])
                city.append((x, y, c, r.uniform(0, TAU), r.random() < 0.15))
    glow(bg, 64, 31, 60, (255, 150, 80), 0.25, sy=0.12)
    stars = sky_stars(make_stars(352, 30, ymax=20), bg, sky)
    clouds = [(c, cloud_shape(0, cy, rx, sd)) for c, cy, rx, sd in ((20, 16, 10, 353), (80, 19, 13, 354), (140, 14, 8, 355))]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N)
        for x, y, c, ph, tw in city:
            f.set(x, y, c if not tw or pulse(t, N, 3, ph) > 0.3 else scale(c, 0.4))
        for cx, pts in clouds:
            ox = round(wrap(cx + t * (W + 40) / N, W + 40, -20))
            for dx, yy, s in pts:
                f.set(ox + dx, yy, mix((30, 32, 58), (70, 72, 100), s))
        px = round(wrap(-24 + t * (W + 40) / N, W + 40, -24))
        py = 8 + round(math.sin(TAU * t / N))
        body = (110, 112, 135)
        f.rect(px, py, px + 15, py + 1, body)
        f.set(px + 16, py + 1, body)
        f.rect(px, py - 3, px + 1, py - 1, body)
        f.line(px + 9, py + 1, px + 5, py + 4, (80, 82, 105))
        for wx in range(px + 4, px + 14, 2):
            f.set(wx, py, (255, 220, 140))
        f.set(px + 5, py + 4, (255, 40, 40))
        if t % 12 < 1:
            f.set(px, py - 3, WHITE)
            f.set(px + 5, py + 4, WHITE)
            glow(f, px + 5, py + 4, 3, WHITE, 0.5)
        if t % 16 < 3:
            f.set(px + 8, py - 1, (255, 50, 50))
            glow(f, px + 8, py - 1, 2.5, (255, 50, 50), 0.4)
        frames.append(f)
    return frames, 60


# ---------------------------------------------------------------- snow day

KID = [".RR.", "RRRR", ".PP.", "BBBB", "BBBB"]


def snowday_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 20, [(120, 130, 165), (175, 180, 205)])
    for x in range(W):
        for y in range(int(ridge(x, 15, ((2, 2, 0.5), (1, 5, 2)))), H):
            bg.set(x, y, (185, 190, 215))
    r = random.Random(361)
    for _ in range(14):
        px = r.randrange(0, W)
        pine(bg, px, r.randint(7, 12), r.randint(17, 19), (35, 90, 60), (25, 70, 50), snow=(230, 235, 250), slope=0.35)
    slope = [min(25.0, 13 + 12 * smooth(x / 105)) for x in range(W)]
    for x in range(W):
        for y in range(int(slope[x]), H):
            bg.set(x, y, (235, 238, 250) if (x + 3 * y) % 11 else (205, 212, 238))
    # cabin
    cx0, cx1 = 102, 120
    bg.rect(cx0, 18, cx1, 25, (110, 65, 35))
    for y in range(19, 26, 2):
        bg.rect(cx0, y, cx1, y, (85, 50, 28))
    for i in range(6):
        bg.rect(cx0 - 2 + i, 17 - i, cx1 + 2 - i, 17 - i, (240, 242, 252))
    bg.rect(cx0 + 3, 20, cx0 + 6, 22, (255, 200, 100))
    bg.rect(cx1 - 6, 20, cx1 - 3, 25, (70, 40, 25))
    bg.rect(cx1 - 4, 9, cx1 - 3, 13, (90, 50, 40))
    snow = make_snow(362, 34)
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for k in range(3):
            p = (t / N * 2 + k / 3) % 1
            f.add(cx1 - 3.5 + 3 * p + math.sin(p * 7), 8 - p * 9, (215, 215, 225), 0.7 * (1 - p))
        # a sledder comes down the slope once per loop
        if 20 <= t < 76:
            u = (t - 20) / 56
            x = -8 + u * u * 140
            xi = round(x)
            y = round(slope[min(W - 1, max(0, xi + 2))]) - 1
            f.rect(xi - 1, y, xi + 5, y, (200, 30, 30))
            f.set(xi + 6, y - 1, (200, 30, 30))
            f.sprite(KID, {"R": RED, "P": PEACH, "B": (40, 90, 220)}, xi + 1, y - 5)
            for i in range(1, 6):
                f.add(xi - 2 - i * 2, y - 1 - (i % 2), WHITE, 0.6 * (1 - i / 6))
        draw_snow(f, snow, t, N)
        frames.append(f)
    return frames, 70


# ---------------------------------------------------------------- autumn

def autumn_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 24, [(90, 140, 210), (190, 190, 175)])
    for x in range(W):
        for y in range(int(ridge(x, 24, ((0.8, 3, 1),))), H):
            bg.set(x, y, (95, 125, 50) if (x + y) % 6 else (80, 105, 45))
    r = random.Random(371)
    leaf_cols = [(235, 110, 30), (205, 50, 30), (245, 190, 40), (170, 70, 25)]
    for _ in range(60):
        x, y = r.randrange(0, W), r.randint(25, 31)
        bg.set(x, y, r.choice(leaf_cols))
    for fx in range(92, W, 6):
        bg.rect(fx, 18, fx, 26, (130, 95, 60))
    bg.rect(90, 20, W - 1, 20, (130, 95, 60))
    bg.rect(90, 23, W - 1, 23, (130, 95, 60))
    tx = 40
    tree = layer()  # in front of the geese, which are far off
    tree.rect(tx - 1, 14, tx + 1, 26, (95, 60, 35))
    tree.line(tx, 16, tx - 9, 10, (95, 60, 35))
    tree.line(tx, 15, tx + 10, 9, (95, 60, 35))
    canopy = []
    for _ in range(22):
        cx, cy, rad = tx + r.uniform(-16, 16), r.uniform(3, 12), r.uniform(2.5, 4.5)
        c = r.choice(leaf_cols)
        tree.disc(cx, cy, rad, c)
        canopy.append((cx, cy))
    for _ in range(40):
        cx, cy = r.choice(canopy)
        tree.set(cx + r.uniform(-3, 3), cy + r.uniform(-3, 3), r.choice(leaf_cols))
    leaves = [(r.choice(canopy), r.uniform(0, 1), r.choice((1, 2)), r.choice(leaf_cols), r.uniform(0, TAU), r.uniform(10, 40)) for _ in range(18)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        gx = round(wrap(-30 + t * (W + 40) / N, W + 40, -30))
        for i, (dx, dy) in enumerate(((0, 0), (-3, -1), (-6, -2), (-3, 1), (-6, 2))):
            bird(f, gx + dx * 2, 4 + dy * 2, math.sin(TAU * 8 * t / N + i) > 0, (60, 50, 50))
        stamp(f, tree)
        for (cx, cy), p0, k, c, ph, drift in leaves:
            p = (p0 + t * k / N) % 1
            y = cy + p * (27 - cy)
            x = cx + p * drift + 3 * math.sin(TAU * 3 * p + ph)
            flip = math.sin(TAU * 6 * p + ph) > 0
            f.set(x, y, c if flip else scale(c, 0.7))
            if flip:
                f.set(x + 1, y, scale(c, 0.85))
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- harbour at night

def boat_sprite(f, x, y, hull, cabin, mast_h, light_col, t, ph):
    """A moored boat at waterline y; its mast light swings a little with the bob."""
    f.rect(x, y - 1, x + 10, y, hull)
    f.set(x - 1, y - 1, hull)
    f.set(x + 11, y - 2, hull)
    f.rect(x + 3, y - 3, x + 6, y - 2, cabin)
    f.set(x + 4, y - 3, (255, 210, 120))
    lean = round(0.6 * math.sin(ph))
    f.line(x + 5, y - 3, x + 5 + lean, y - 3 - mast_h, (90, 90, 110))
    f.set(x + 5 + lean, y - 4 - mast_h, light_col)


def harbour_scene():
    N = 96
    wl = 20  # waterline
    bg = Frame()
    vgrad(bg, 0, wl, [(6, 8, 34), (20, 22, 60), (36, 30, 70)])
    sky = copy_frame(bg)
    r = random.Random(701)
    for x in range(W):
        top = int(ridge(x, 16, ((1.5, 2, 0.3), (1, 5, 1.2))))
        for y in range(top, wl):
            bg.set(x, y, (16, 18, 34))
    lights = []
    for _ in range(30):
        x = r.randrange(0, W)
        y = r.randint(int(ridge(x, 16, ((1.5, 2, 0.3), (1, 5, 1.2)))) + 1, wl - 1)
        c = r.choice([(255, 200, 110), (255, 170, 80), (255, 230, 170), (200, 220, 255)])
        bg.set(x, y, c)
        lights.append((x, c))
    # pier on the right with lamps
    bg.rect(96, wl - 2, W - 1, wl - 1, (60, 45, 35))
    for px in range(98, W, 8):
        bg.rect(px, wl, px, wl + 6, (45, 34, 28))
    lamps = [(100, wl - 7), (114, wl - 7)]
    for lx, ly in lamps:
        bg.rect(lx, ly, lx, wl - 3, (70, 70, 80))
        glow(bg, lx, ly - 1, 4, (255, 190, 90), 0.45)
        bg.set(lx, ly - 1, (255, 230, 160))
    stars = sky_stars(make_stars(702, 26, ymax=14), bg, sky)
    vgrad(bg, wl, H - 1, [(18, 22, 56), (8, 12, 38)])
    boats = [(14, 26, (170, 170, 185), (120, 120, 140), 9, (255, 60, 60), 0.0),
             (42, 23, (130, 60, 50), (150, 140, 120), 7, (90, 255, 120), 1.7),
             (70, 28, (190, 190, 200), (100, 110, 140), 11, (255, 255, 230), 3.1)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N)
        # reflections of the town lights: broken dashes straight down
        for x, c in lights:
            for y in range(wl + 1, wl + 7):
                v = math.sin(y * 1.9 + TAU * 3 * t / N + x)
                if v > 0.2:
                    f.add(x + round(0.6 * math.sin(y + TAU * 2 * t / N)), y, c, 0.35 * (1 - (y - wl) / 8))
        for lx, ly in lamps:
            for y in range(wl + 1, H):
                v = math.sin(y * 1.3 + TAU * 3 * t / N + lx)
                if v > 0:
                    f.add(lx + round(math.sin(y * 0.7 + TAU * 2 * t / N)), y, (255, 190, 90), 0.5 * v * (1 - (y - wl) / 14))
        # gentle swell lines
        for k in range(10):
            x = (k * 23 + t * W / N) % W
            y = wl + 2 + (k * 5) % 10
            for dx in range(3):
                f.add(x + dx, y, (80, 100, 160), 0.5)
        # far lighthouse on the left headland
        f.set(4, 13, (200, 200, 210))
        if t % 32 < 3:
            glow(f, 4, 12, 4, (255, 240, 180), 0.8)
            f.set(4, 12, (255, 250, 210))
        for bx, by, hull, cabin, mh, lc, ph in boats:
            a = TAU * 2 * t / N + ph
            yy = by + round(0.7 * math.sin(a))
            for y in range(yy + 1, yy + 4):  # hull reflection
                if (y + t // 4) % 2:
                    for x in range(bx, bx + 11):
                        f.add(x, y, hull, 0.18)
            boat_sprite(f, bx, yy, hull, cabin, mh, lc, t, a)
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- misty forest morning

def mistforest_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 31, [(150, 165, 185), (200, 195, 180), (215, 200, 170)])
    glow(bg, 96, 6, 16, (255, 235, 180), 0.45)
    bg.disc(96, 6, 3, (255, 245, 210))
    r = random.Random(711)
    rows = [(15, (125, 140, 152), 3, 8), (21, (88, 108, 112), 4, 11)]
    bands = []
    for depth, (base, col, step, hmax) in enumerate(rows):
        x = -r.uniform(0, step * 2)
        while x < W + 4:
            top = base - r.randint(hmax // 2, hmax)
            pine(bg, round(x), top, base + 6, col, scale(col, 0.9), snow=None, slope=0.32)
            x += step * r.uniform(1.4, 2.6)
        for y in range(base + 2, H):
            bg.rect(0, y, W - 1, y, col)
        bands.append((base, depth))
    for y in range(25, H):  # the clearing
        for x in range(W):
            bg.set(x, y, (70, 92, 70) if (x * 3 + y) % 7 else (78, 102, 76))
    bands.append((26, 2))
    near = layer()  # tall dark pines framing the clearing, in front of the fog
    for px, top in ((4, 1), (15, 5), (112, 3), (123, 0)):
        pine(near, px, top, H + 1, (22, 38, 34), (16, 30, 28), snow=None, slope=0.3)
    deer = (40, 52, 46)
    dx, dy = 70, 28
    bg.rect(dx, dy - 3, dx + 5, dy - 1, deer)
    for lx in (dx, dx + 1, dx + 4, dx + 5):
        bg.rect(lx, dy, lx, dy + 2, deer)
    bg.rect(dx + 6, dy - 5, dx + 7, dy - 3, deer)
    bg.set(dx + 8, dy - 4, deer)
    bg.set(dx + 6, dy - 6, deer); bg.set(dx + 7, dy - 7, deer); bg.set(dx + 5, dy - 7, deer)
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        # sun rays fanning down from the sun, breathing slowly
        for k in range(7):
            ang = 1.95 + k * 0.17
            b = 0.10 + 0.07 * math.sin(TAU * t / N + k * 1.3)
            for d in range(4, 46):
                x, y = 96 + math.cos(ang) * d, 6 + math.sin(ang) * d
                f.add(x, y, (255, 240, 200), b * (1 - d / 46))
        # fog bands drifting between the rows, each its own speed and way
        for base, depth in bands:
            sgn = 1 if depth % 2 else -1
            for y in range(base - 3, base + 3):
                for x in range(W):
                    n = (math.sin(TAU * (2 * x / W + sgn * (depth + 1) * t / N) + depth)
                         + 0.6 * math.sin(TAU * (5 * x / W - sgn * t / N) + y))
                    a = 0.32 + 0.14 * n - 0.05 * abs(y - base)
                    a = round(max(0.0, a) * 6) / 6
                    if a > 0:
                        f.add(x, y, (225, 225, 220), a)
        # a few birds crossing high up
        for k, (x0, y0) in enumerate(((0, 4), (7, 6), (13, 3))):
            gx = round(wrap(x0 - 20 + t * (W + 40) / N, W + 40, -20))
            bird(f, gx, y0 + round(math.sin(TAU * 2 * t / N + k)), math.sin(TAU * 8 * t / N + k) > 0, (60, 65, 75))
        stamp(f, near)
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- moonrise over the sea

def moonrise_scene():
    N = 96
    hz = 18
    bg = Frame()
    vgrad(bg, 0, hz, [(8, 10, 38), (30, 26, 70), (80, 50, 80)])
    sky = copy_frame(bg)
    mx, my, mr = 64, 13, 10
    glow(bg, mx, my, 22, (255, 200, 140), 0.35)
    for y in range(int(my - mr), hz):
        for x in range(int(mx - mr), int(mx + mr) + 1):
            if (x - mx) ** 2 + (y - my) ** 2 <= mr * mr:
                u = (y - (my - mr)) / (hz - (my - mr))
                bg.set(x, y, mix((255, 230, 170), (255, 160, 90), u))
    for cx, cy, rr in ((60, 8, 1.8), (69, 11, 2.3), (57, 14, 1.3)):
        bg.disc(cx, cy, rr, (235, 200, 140))
    stars = sky_stars(make_stars(721, 26, ymax=hz - 3), bg, sky)
    vgrad(bg, hz, H - 1, [(30, 26, 62), (10, 12, 40)])
    clouds = [(c, cloud_shape(0, cy, rx, sd)) for c, cy, rx, sd in ((0, 9, 12, 722), (60, 4, 8, 723), (110, 12, 10, 724))]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N)
        for cx, pts in clouds:  # thin dark clouds slide across the moon
            ox = round(wrap(cx + t * (W + 40) / N, W + 40, -20))
            for dx, yy, s in pts:
                f.add(ox + dx, yy, (60, 40, 72), 0.35 + 0.3 * s)
        shimmer(f, mx, hz + 1, H - 1, 4, 0.9, t, N, (255, 200, 130))
        for k in range(12):
            x = (k * 29 + 7 - t * W / N) % W
            y = hz + 2 + (k * 7) % 12
            for d in range(2 + k % 3):
                f.add(x + d, y, (90, 90, 150), 0.45)
        # a yacht sails through the light path
        sx = round(wrap(W + 20 - t * (W + 40) / N, W + 40, -20))
        sy = hz + 3 + round(0.5 * math.sin(TAU * 3 * t / N))
        dark = (14, 12, 30)
        f.rect(sx, sy, sx + 8, sy + 1, dark)
        f.set(sx - 1, sy, dark)
        f.line(sx + 4, sy - 1, sx + 4, sy - 10, dark)
        for i in range(9):
            f.rect(sx + 5, sy - 10 + i, sx + 5 + i * 4 // 9, sy - 10 + i, dark)
            f.rect(sx + 3 - i * 3 // 9, sy - 9 + i, sx + 3, sy - 9 + i, dark)
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- desert night

CAMEL = ["....##.....", "...####....", "..######.##", ".########.#", "#########..", "#.#....#.#.", "#.#....#.#."]


def desertnight_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 31, [(4, 4, 22), (12, 12, 40), (30, 22, 50)])
    sky = copy_frame(bg)
    r = random.Random(731)
    # the Milky Way: a faint diagonal band with dust and dense small stars
    for x in range(W):
        for y in range(H):
            d = (y - (28 - x * 0.22)) / 5
            if abs(d) < 2:
                a = 0.22 * math.exp(-d * d) * (0.6 + 0.4 * math.sin(x * 0.4 + y * 0.9) * math.sin(x * 0.13))
                bg.add(x, y, (180, 170, 220), max(0.0, a))
                if abs(d) < 0.4 and math.sin(x * 0.7 + y * 1.7) > 0.8:
                    bg.add(x, y, (20, 10, 30), 0.6)  # dark dust lane
    dense = []
    for _ in range(90):
        x = r.uniform(0, W)
        y = 28 - x * 0.22 + r.gauss(0, 3)
        dense.append((round(x), round(y)))
    dunes = [(20, (100, 78, 92), ((2, 1, 0.4), (1.5, 3, 2))), (25, (76, 58, 72), ((2.5, 2, 1.9), (1, 5, 0.3))),
             (29, (52, 40, 52), ((1.5, 1, 3.1), (1, 4, 1)))]
    crest = []
    for base, col, terms in dunes:
        ys = [ridge(x, base, terms) for x in range(W)]
        crest.append(ys)
        for x in range(W):
            for y in range(int(ys[x]), H):
                lit = x < W - 1 and ys[x + 1] < ys[x]  # sunward faces a touch lighter
                bg.set(x, y, scale(col, 1.15) if lit and y < ys[x] + 3 else col)
    stars = sky_stars(make_stars(732, 50, ymax=24), bg, sky)
    dense = [(x, y) for x, y in dense if 0 <= x < W and 0 <= y < H and bg.get(x, y) != dunes[0][1]
             and y < crest[0][x]]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for x, y in dense:
            f.add(x, y, (220, 215, 255), 0.35 + 0.25 * math.sin(TAU * 2 * t / N + x * 1.7))
        draw_stars(f, stars, t, N, base=(210, 215, 255))
        # a slow satellite
        st = round(-4 + t * (W + 8) / N)
        f.set(st, round(3 + st * 0.05), (200, 200, 210))
        # one shooting star per loop
        if 30 <= t < 38:
            u = (t - 30) / 8
            hx, hy = 30 + 40 * u, 2 + 9 * u
            for k in range(6):
                f.add(hx - k * 2, hy - k * 0.45, WHITE, (1 - k / 6) * (1 - u * 0.6))
        # a camel train along the far dune crest, drawn in front of the sky only
        for k in range(3):
            cx = round(wrap(-15 + t * (W + 40) / N - k * 14, W + 40, -25))
            if 0 <= cx + 5 < W:
                cy = round(crest[0][max(0, min(W - 1, cx + 5))]) - 7
                bob = 1 if (t // 4 + k) % 2 else 0
                rows = CAMEL[:5] + (CAMEL[5:] if not bob else [r_[1:] + "." for r_ in CAMEL[5:]])
                f.sprite(rows, {"#": (18, 12, 22)}, cx, cy)
        # nearer dunes in front of the camels again
        for (base, col, terms), ys in zip(dunes[1:], crest[1:]):
            for x in range(W):
                for y in range(int(ys[x]), min(H, int(crest[0][x]) + 8)):
                    if y >= ys[x]:
                        f.set(x, y, bg.get(x, y))
        # sand blowing off the near crest
        for k in range(8):
            p = (t * 2 / N + k / 8) % 1
            x0 = (k * 16 + 6) % W
            f.add(x0 + p * 10, crest[2][x0] - 1 - math.sin(math.pi * p) * 2, (150, 110, 90), 0.6 * (1 - p))
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- aurora

def aurora_scene():
    N = 96
    wl = 22  # lake surface
    bg = Frame()
    vgrad(bg, 0, wl, [(3, 6, 20), (8, 14, 34), (14, 22, 44)])
    sky = copy_frame(bg)
    peaks = layer()  # mountains stand in front of the aurora's lower edge
    for x in range(W):
        top = ridge(x, 17, ((3, 1, 0.5), (2.5, 3, 2.0), (1, 7, 0.3)))
        for y in range(int(top), wl):
            snowy = y < top + 1.5 + max(0.0, 16 - top) * 0.6  # thin snow, deeper on the high peaks
            lit = x < W - 1 and ridge(x + 1, 17, ((3, 1, 0.5), (2.5, 3, 2.0), (1, 7, 0.3))) > top
            c = (170, 180, 210) if snowy else (34, 40, 64)
            peaks.set(x, y, scale(c, 0.75) if lit else c)
    stamp(bg, peaks)
    stars = sky_stars(make_stars(801, 40, ymax=wl - 4), bg, sky)
    vgrad(bg, wl, H - 1, [(8, 12, 30), (4, 6, 20)])
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N, base=(190, 200, 240))
        light = {}
        for x in range(W):
            # two curtains: a wavy lower edge, rays rising from it, brightness running along them
            for k, (base, amp, cyc, spd, ph) in enumerate(((12, 2.5, 2, 1, 0.0), (8, 2, 3, -1, 1.7))):
                edge = base + amp * math.sin(TAU * (cyc * x / W + spd * t / N) + ph)
                b = 0.55 + 0.45 * math.sin(TAU * (4 * x / W - 2 * t / N) + ph + k)
                b *= 0.7 + 0.3 * math.sin(TAU * (19 * x / W + (k + 1) * t / N) + k)  # fine rays
                for y in range(max(0, int(edge) - 12), min(wl, int(edge) + 2)):
                    d = edge - y  # height above the lower edge
                    a = b * (math.exp(-max(0.0, d) / 5) if d >= 0 else 0.5 * (1 + d))
                    if a > light.get((x, y), (0, 0))[0]:
                        light[(x, y)] = (a, d)
        for (x, y), (a, d) in light.items():
            a = round(a * 6) / 6
            if a > 0:
                c = mix((80, 255, 140), (190, 80, 255), min(1.0, max(0.0, (d - 2) / 8)))
                f.add(x, y, c, min(1.0, a))
        stamp(f, peaks)
        # the lake mirrors it, rippled and dimmer
        for y in range(wl, H):
            sy = 2 * wl - y - 1
            for x in range(W):
                if 0 <= sy:
                    c = f.get(x + round(0.8 * math.sin(y * 1.7 + TAU * 2 * t / N)), sy)
                    f.add(x, y, c, 0.38 if (y + x // 3) % 3 else 0.25)
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- fireflies

def fireflies_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 31, [(18, 22, 60), (30, 40, 70), (40, 50, 62)])
    sky = copy_frame(bg)
    bg.disc(24, 6, 2, (215, 220, 200))
    r = random.Random(811)
    for x in range(W):
        top = ridge(x, 15, ((2, 3, 0.5), (1.5, 7, 2)))
        for y in range(int(top), 25):
            bg.set(x, y, (18, 30, 30))
        if r.random() < 0.3:  # tree tufts
            for y in range(int(top) - r.randint(1, 4), int(top)):
                bg.set(x, y, (18, 30, 30))
    oak = (14, 24, 24)
    bg.rect(98, 12, 100, 25, oak)
    for _ in range(18):
        bg.disc(99 + r.uniform(-11, 11), 8 + r.uniform(-4, 4), r.uniform(2, 4), oak)
    for y in range(25, H):
        for x in range(W):
            bg.set(x, y, (30, 50, 36) if (x * 3 + y) % 5 else (36, 58, 40))
    grass = layer()  # tall grass in front, some fireflies dip behind it
    for x in range(W):
        h = r.randint(1, 5)
        for y in range(H - h, H):
            grass.set(x + (1 if y < H - 3 and x % 3 == 0 else 0), y, (20, 38, 26) if x % 2 else (26, 46, 30))
    stars = sky_stars(make_stars(812, 18, ymax=12), bg, sky)
    flies = []
    for _ in range(40):
        flies.append((r.uniform(0, W), r.uniform(12, 29), r.uniform(4, 14), r.uniform(1.5, 4),
                      r.choice((1, 2)), r.choice((1, 2, 3)), r.uniform(0, TAU), r.uniform(0, TAU),
                      sorted(r.sample(range(N), 4))))
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N)
        for cx, cy, ax, ay, mx_, my_, px, py, blinks in flies:
            x = cx + ax * math.sin(TAU * mx_ * t / N + px)
            y = cy + ay * math.sin(TAU * my_ * t / N + py)
            # each blinks three times a loop: a soft swell over ~10 frames
            b = 0.0
            for t0 in blinks:
                d = (t - t0) % N
                if d < 10:
                    b = max(b, math.sin(math.pi * d / 10))
            if b > 0.05:
                glow(f, x, y, 1.5 + 3 * b, (190, 255, 90), 0.7 * b)
                f.add(x, y, (230, 255, 140), min(1.0, 0.4 + 0.6 * b))
            else:
                f.add(x, y, (120, 150, 60), 0.35)
        stamp(f, grass)
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- ninja duel

# Poses for a figure facing right, in pixels from the point between its feet (y up is negative):
# hip, neck, front/back hand, front/back foot.
NINJA_POSES = {
    "stance": dict(hip=(0, -7), neck=(1, -13), fh=(4, -10), bh=(3, -9), ff=(3, 0), bf=(-3, 0)),
    "punch":  dict(hip=(1, -7), neck=(3, -13), fh=(9, -11), bh=(1, -9), ff=(5, 0), bf=(-3, 0)),
    "block":  dict(hip=(-1, -7), neck=(-1, -13), fh=(2, -13), bh=(2, -11), ff=(2, 0), bf=(-4, 0)),
    "kick":   dict(hip=(0, -7), neck=(-3, -12), fh=(0, -9), bh=(-5, -10), ff=(8, -11), bf=(0, 0)),
    "duck":   dict(hip=(-1, -4), neck=(1, -9), fh=(4, -8), bh=(3, -6), ff=(3, 0), bf=(-4, 0)),
    "tuck":   dict(hip=(0, -7), neck=(2, -12), fh=(5, -11), bh=(-2, -9), ff=(3, -3), bf=(-2, -4)),
}


def blend_pose(a, b, u):
    pa, pb = NINJA_POSES[a], NINJA_POSES[b]
    return {k: (pa[k][0] + (pb[k][0] - pa[k][0]) * u, pa[k][1] + (pb[k][1] - pa[k][1]) * u) for k in pa}


def ninja(f, x, y, face, pose, body, trim, skin, t, roll=None):
    """Draw a ninja whose feet are at (x, y), facing +1 (right) or -1. roll: draw as a tumbling ball."""
    x, y = round(x), round(y)
    if roll is not None:
        f.disc(x, y - 3, 3, body)
        a = roll
        f.set(x + round(2 * math.cos(a)), y - 3 + round(2 * math.sin(a)), skin)
        f.line(x + round(3 * math.cos(a + 2.5)), y - 3 + round(3 * math.sin(a + 2.5)),
               x + round(3 * math.cos(a + 2.9)) - face * 2, y - 3 + round(3 * math.sin(a + 2.9)), trim)
        return

    def P(k):
        px, py = pose[k]
        return x + face * round(px), y + round(py)  # whole pixels: blended poses are fractional

    hx, hy = P("hip")
    nx, ny = P("neck")
    for k in ("bf", "bh"):  # far limbs first, a shade darker
        sx, sy = (hx, hy) if k == "bf" else (nx + (hx - nx) * 0.2, ny + (hy - ny) * 0.2)
        ex, ey = P(k)
        mx_, my_ = (sx + ex) / 2 - face * (0.8 if k == "bf" else 0), (sy + ey) / 2 + (0 if k == "bf" else 1)
        f.line(sx, sy, mx_, my_, scale(body, 0.75))
        f.line(mx_, my_, ex, ey, scale(body, 0.75))
    f.line(hx, hy, nx, ny, body)
    f.line(hx + 1, hy, nx + 1, ny, body)
    f.rect(min(hx, hx + 1), round(hy) - 1, max(hx, hx + 1), round(hy), trim)  # sash
    f.set(hx - face * 2, hy + 1 + (t // 3) % 2, trim)
    for k in ("ff", "fh"):
        sx, sy = (hx + 0.5, hy) if k == "ff" else (nx + (hx - nx) * 0.2 + 0.5, ny + (hy - ny) * 0.2)
        ex, ey = P(k)
        mx_, my_ = (sx + ex) / 2 + face * (0.8 if k == "ff" else 0), (sy + ey) / 2 + (0 if k == "ff" else 1)
        f.line(sx, sy, mx_, my_, body)
        f.line(mx_, my_, ex, ey, body)
    cx, cy = nx + face * 0.5, ny - 2
    f.disc(cx, cy, 1.6, body)
    f.set(cx + face, cy - 0.3, skin)   # eye slit
    f.set(cx, cy - 0.3, skin)
    # headband with a tail streaming back
    f.set(cx - face, cy - 1, trim)
    w = (t // 2) % 2
    f.set(cx - face * 2, cy - 1 + w, trim)
    f.set(cx - face * 3, cy - w, trim)
    f.set(cx - face * 4, cy - 1 + w, trim)


def spark(f, x, y, u):
    if not 0 <= u < 1:
        return
    for i in range(8):
        a = TAU * i / 8 + 0.4
        rr = 1 + 4 * u
        f.add(x + math.cos(a) * rr, y + math.sin(a) * rr, (255, 240, 170), 1 - u)
    if u < 0.3:
        glow(f, x, y, 4, (255, 230, 150), 0.8)
        f.set(x, y, WHITE)


def ninjaduel_scene():
    N = 96
    deck = 26
    bg = Frame()
    vgrad(bg, 0, 21, [(36, 18, 64), (120, 50, 90), (230, 110, 80), (250, 170, 100)])
    glow(bg, 64, 16, 18, (255, 170, 90), 0.35)
    bg.disc(64, 16, 7, (255, 215, 140))
    for x in range(W):  # far hills
        for y in range(int(ridge(x, 18, ((2, 2, 0.4), (1, 5, 2)))), 22):
            bg.set(x, y, (90, 45, 80))
    # pagoda on the left
    pc = (50, 24, 52)
    for i, (w, y0) in enumerate(((9, 7), (7, 11), (5, 15))):
        bg.rect(18 - w, y0 + 2, 18 + w, y0 + 2, pc)
        bg.rect(18 - w + 1, y0 + 1, 18 + w - 1, y0 + 1, pc)
        bg.set(18 - w - 1, y0 + 1, pc); bg.set(18 + w + 1, y0 + 1, pc)
        bg.rect(18 - w + 3, y0 + 3, 18 + w - 3, y0 + 5, pc)
    bg.rect(18, 3, 18, 7, pc)
    bg.rect(13, 20, 23, 22, pc)
    # a pine on the right
    pine(bg, 112, 6, 23, (40, 30, 50), (34, 24, 44), snow=None, slope=0.5)
    vgrad(bg, 22, H - 1, [(120, 60, 80), (50, 25, 50)])
    # bridge: far rail behind the fighters
    red, dred = (170, 40, 35), (120, 28, 28)
    bg.rect(26, deck - 5, 102, deck - 5, red)
    for px in range(28, 103, 12):
        bg.rect(px, deck - 5, px, deck - 1, dred)
    bg.rect(24, deck, 104, deck + 1, red)
    bg.rect(24, deck + 2, 104, deck + 2, dred)
    for px in (30, 64, 98):
        bg.rect(px, deck + 3, px + 1, H - 1, dred)
    for lx in (34, 94):  # lantern posts with an arm over the deck
        side = -1 if lx < 64 else 1
        bg.rect(lx + side * 3, deck - 13, lx + side * 3, deck - 1, dred)
        bg.rect(min(lx, lx + side * 3), deck - 13, max(lx, lx + side * 3), deck - 13, dred)
    for x in range(20, 109):  # arch shadow
        y = deck + 3 + round(2 * (1 - ((x - 64) / 44) ** 2))
        if y < H:
            bg.set(x, y, (70, 20, 30))
    r = random.Random(902)
    petals = [(r.uniform(0, W), r.uniform(0, 24), r.choice((1, 2)), r.uniform(0, TAU), r.choice([(255, 190, 210), (255, 220, 230)])) for _ in range(16)]
    A = dict(body=(40, 48, 110), trim=(230, 60, 50), skin=(240, 200, 160))
    B = dict(body=(225, 220, 205), trim=(40, 170, 150), skin=(200, 150, 110))
    L, R = 57, 71

    def exchange(t):
        """One 12-frame attack with its block; returns (A pose, B pose, A dx, spark u)."""
        if t < 4:
            u = smooth(t / 4)
            return ("stance", "punch", u), ("stance", "block", u), u * 2, -1
        if t < 8:
            return ("punch", "punch", 1), ("block", "block", 1), 2, (t - 4) / 5
        u = smooth((t - 8) / 4)
        return ("punch", "stance", u), ("block", "stance", u), 2 * (1 - u), -1

    def kick_x(t):
        if t < 4:
            u = smooth(t / 4)
            return ("stance", "kick", u), ("stance", "duck", u), -1
        if t < 8:
            return ("kick", "kick", 1), ("duck", "duck", 1), (t - 4) / 5
        u = smooth((t - 8) / 4)
        return ("kick", "stance", u), ("duck", "stance", u), -1

    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for k in range(10):  # water glints
            x = (k * 13 + t * W / N) % W
            y = 28 + k % 4
            if not 24 <= x <= 104 or y > deck + 3 + 2:
                f.add(x, y, (255, 180, 120), 0.5)
        lanterns = []
        for lx in (34, 94):
            sw = math.sin(TAU * 2 * t / N + lx)
            lanterns.append((lx + round(sw), deck - 9))
        for lx, ly in lanterns:
            f.line(lx - round(math.sin(TAU * 2 * t / N + lx)), deck - 12, lx, ly - 1, (60, 30, 30))
            glow(f, lx, ly + 1, 4, (255, 150, 60), 0.4)
            f.rect(lx - 1, ly, lx + 1, ly + 2, (255, 110, 50))
            f.set(lx, ly + 1, (255, 200, 120))
        # the fight: two halves, the fighters trade sides in each leap
        half, tt = divmod(t % N, 48)
        left, right = (A, B) if half == 0 else (B, A)
        lx_, rx_ = L, R
        lpose = rpose = blend_pose("stance", "stance", 0)
        ly_ = ry_ = deck
        bob = round(0.5 + 0.5 * math.sin(TAU * 4 * t / N))
        sp = None
        if tt < 8:  # stance, a small bounce
            lpose = dict(lpose, hip=(0, -7 + bob), neck=(1, -13 + bob), fh=(4, -10 + bob), bh=(3, -9 + bob))
            rpose = lpose
        elif tt < 20:
            (pa, pb, u), (qa, qb, v), dx, su = exchange(tt - 8)
            lpose, rpose = blend_pose(pa, pb, u), blend_pose(qa, qb, v)
            lx_ += round(dx)
            sp = (lx_ + 9, deck - 11, su)
        elif tt < 32:
            (pa, pb, u), (qa, qb, v), su = kick_x(tt - 20)
            rpose, lpose = blend_pose(pa, pb, u), blend_pose(qa, qb, v)
        else:
            # the leap: the left one flies over, the right one rolls under; they land swapped and turned
            u = (tt - 32) / 16
            jx = L + (R - L) * smooth(u)
            jy = deck - 9 * math.sin(math.pi * u)
            rxx = R + (L - R) * smooth(u)
            if u < 0.15:
                lp = blend_pose("stance", "tuck", u / 0.15)
            elif u > 0.85:
                lp = blend_pose("tuck", "stance", (u - 0.85) / 0.15)
            else:
                lp = NINJA_POSES["tuck"]
            if u < 0.1:
                ninja(f, rxx, deck, -1, blend_pose("stance", "duck", u / 0.1), *right.values(), t)
            elif u < 0.8:
                ninja(f, rxx, deck, -1, None, *right.values(), t, roll=-TAU * 2 * (u - 0.1) / 0.7)
            else:
                ninja(f, rxx, deck, 1, blend_pose("duck", "stance", (u - 0.8) / 0.2), *right.values(), t)
            ninja(f, jx, jy, 1 if u < 0.5 else -1, lp, *left.values(), t)
            lpose = None
        if lpose is not None:
            ninja(f, lx_, ly_, 1, lpose, *left.values(), t)
            ninja(f, rx_, ry_, -1, rpose, *right.values(), t)
        if sp:
            spark(f, sp[0], sp[1], sp[2])
        for x0, y0, k, ph, c in petals:
            px = (x0 + t * k * W / N) % W
            py = y0 + 3 * math.sin(TAU * 2 * t / N + ph) + (px / W) * 6
            f.set(px, py, c)
        frames.append(f)
    return frames, 70


# ---------------------------------------------------------------- bamboo forest

def bamboo_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 31, [(150, 195, 140), (110, 160, 105), (70, 115, 70)])
    r = random.Random(1001)
    stalks = []
    for depth, n, col in ((0, 16, (120, 170, 110)), (1, 11, (80, 135, 70)), (2, 6, (45, 95, 45))):
        for _ in range(n):
            stalks.append((depth, r.uniform(0, W), col, r.uniform(0, TAU), r.randrange(0, 6)))
    stalks.sort(key=lambda s_: s_[0])
    leaves = [(r.uniform(0, W), r.uniform(0, H), r.choice((1, 2)), r.uniform(0, TAU)) for _ in range(9)]
    for y in range(26, H):  # forest floor
        for x in range(W):
            bg.set(x, y, mix((60, 90, 50), (40, 65, 35), (y - 26) / 6) if (x + y) % 4 else (70, 100, 55))
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for k in range(4):  # light shafts
            x0 = 20 + k * 30
            b = 0.10 + 0.06 * math.sin(TAU * t / N + k * 1.7)
            for y in range(H):
                for w in range(3):
                    f.add(x0 + w + y * 0.6, y, (255, 250, 200), b * (1 - y / H))
        for depth, x0, col, ph, node in stalks:
            amp = (0.6, 1.2, 2.0)[depth]
            wdt = (1, 2, 3)[depth]
            for y in range(H):
                sway = amp * math.sin(TAU * t / N + ph) * (1 - y / H) ** 2
                x = round(x0 + sway)
                c = col if (y + node) % 7 else scale(col, 0.6)
                for w in range(wdt):
                    f.set(x + w, y, c if w < wdt - 1 or wdt == 1 else scale(c, 0.8))
                if depth and (y + node) % 7 == 0 and y < 22 and (int(x0) + y) % 3 == 0:  # a leaf spray off a node
                    side = 1 if (int(x0) + y) % 2 else -1
                    for i in range(1, 4 + depth):
                        f.set(x + (wdt if side > 0 else -1) + side * i, y + i // 2, scale((70, 150, 60), 0.8 + 0.1 * depth))
        for x0, y0, k, ph in leaves:
            y = (y0 + t * k * H / N) % H
            x = x0 + 3 * math.sin(TAU * 2 * t / N + ph)
            f.set(x, y, (180, 200, 90))
            f.set(x + 1, y, (150, 180, 70))
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- tulip fields

def tulips_scene():
    N = 96
    hz = 15
    bg = Frame()
    vgrad(bg, 0, hz, [(70, 140, 230), (170, 205, 240)])
    for x in range(W):  # a far line of trees
        for y in range(hz - 1 - (1 if (x * 7) % 5 == 0 else 0), hz + 1):
            bg.set(x, y, (60, 100, 60))
    cols = [(230, 40, 50), (255, 210, 40), (255, 120, 170), (250, 250, 240), (170, 60, 200), (255, 120, 40)]
    # rows in perspective: each band of colour gets thicker towards us
    y = hz + 1
    i = 0
    bands = []
    while y < H:
        h = 1 + (y - hz) // 4
        c = cols[i % len(cols)]
        for yy in range(y, min(H, y + h)):
            for x in range(W):
                bg.set(x, yy, c if (x + yy) % 5 else scale(c, 0.8))
        bands.append((y, h, c))
        y += h
        for x in range(W):  # a green gap
            if y < H:
                bg.set(x, y, (60, 130, 50))
        y += 1
        i += 1
    clouds = [(c, cloud_shape(0, cy, rx, sd)) for c, cy, rx, sd in ((10, 4, 10, 1011), (75, 7, 8, 1012))]
    mx, my = 96, 9  # windmill
    mill = (85, 60, 50)
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for cx, pts in clouds:
            ox = round(wrap(cx + t * (W + 40) / N, W + 40, -20))
            for dx, yy, s in pts:
                f.set(ox + dx, yy, mix((220, 232, 250), WHITE, s))
        for yy in range(my, hz + 2):
            hw = 2 + (yy - my) * 0.3
            f.rect(round(mx - hw), yy, round(mx + hw), yy, mill)
        f.rect(mx - 2, my - 2, mx + 2, my - 1, (60, 45, 40))
        f.rect(mx - 1, hz - 1, mx, hz + 1, (50, 30, 25))
        for k in range(4):
            a = TAU * k / 4 + TAU * t / N
            for d in range(1, 11):
                sx, sy = mx + math.cos(a) * d, my - 2 + math.sin(a) * d
                f.set(sx, sy, (235, 230, 215))
                if d > 3:
                    f.set(sx + math.cos(a + 1.57) * 1.5, sy + math.sin(a + 1.57) * 1.5, (200, 190, 170))
        # near row: tulip heads sway in the breeze
        for x in range(1, W, 3):
            sw = round(0.6 * math.sin(TAU * 2 * t / N + x * 0.3))
            c = cols[(x // 3) % len(cols)]
            f.rect(x, 29, x, 31, (60, 140, 50))
            f.rect(x - 1 + sw, 27, x + sw, 28, c)
            f.set(x + 1 + sw, 27, scale(c, 0.8))
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- icebergs and whales

def icebergs_scene():
    N = 96
    wl = 17
    bg = Frame()
    vgrad(bg, 0, wl, [(150, 180, 220), (215, 225, 235)])
    glow(bg, 30, 12, 14, (255, 240, 200), 0.4)
    bg.disc(30, 12, 3, (255, 245, 220))
    vgrad(bg, wl, H - 1, [(60, 110, 150), (20, 55, 95)])
    bergs = []
    for bx, w, h in ((16, 9, 5), (60, 14, 9), (108, 8, 4)):
        bergs.append((bx, w, h))
        for x in range(bx - w, bx + w + 1):
            top = wl - h * (1 - abs(x - bx) / (w + 1)) ** 0.7 + (1 if (x * 3) % 5 == 0 else 0)
            for y in range(int(top), wl + 1):
                bg.set(x, y, (245, 250, 255) if x < bx + w * 0.3 else (190, 215, 240))
            for y in range(wl + 1, wl + 1 + round(h * 0.7 * (1 - abs(x - bx) / (w + 1)))):  # under the water
                bg.set(x, y, mix(bg.get(x, y), (120, 200, 230), 0.45))
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for k in range(14):
            x = (k * 19 + 3 + t * W / N) % W
            y = wl + 2 + (k * 5) % 13
            f.add(x, y, (200, 230, 255), 0.4)
            f.add(x + 1, y, (200, 230, 255), 0.4)
        # a whale surfaces and blows
        if 12 <= t < 40:
            u = (t - 12) / 28
            bx = 36 + round(6 * u)
            back = math.sin(math.pi * u)
            for x in range(bx - 8, bx + 9):
                hh = back * 3 * (1 - (abs(x - bx) / 9) ** 2)
                if hh > 0.4:
                    f.rect(x, round(wl + 1 - hh), x, wl + 1, (25, 32, 45))
                    f.set(x, round(wl + 1 - hh), (70, 85, 105))
            if back > 0.5:
                f.set(bx + 5, round(wl - 1.5 * back), (25, 32, 45))  # dorsal bump
            if 0.2 < u < 0.7:
                v = (u - 0.2) / 0.5
                top = wl - 2 - round(9 * math.sin(math.pi * min(1.0, v * 1.6)))
                for y in range(top, wl - 1):
                    f.add(bx - 3 + (y % 2), y, (255, 255, 255), 0.95 * (1 - v * 0.6))
                for dx in (-2, 2):
                    f.add(bx - 3 + dx, top + 1, (255, 255, 255), 0.8 * (1 - v))
                    f.add(bx - 3 + dx * 1.5, top + 3, (255, 255, 255), 0.6 * (1 - v))
        # then a tail rises and slips under
        if 52 <= t < 84:
            u = (t - 52) / 32
            hgt = round(8 * math.sin(math.pi * u))
            tx = 88
            dark = (25, 32, 45)
            for y in range(wl + 1 - hgt, wl + 1):
                f.rect(tx, y, tx + 1, y, dark)
            if hgt > 2:  # flukes: a wide V, tips up
                fy = wl + 1 - hgt
                f.rect(tx - 2, fy, tx + 3, fy, dark)
                f.rect(tx - 4, fy - 1, tx - 2, fy - 1, dark)
                f.rect(tx + 3, fy - 1, tx + 5, fy - 1, dark)
                f.set(tx - 5, fy - 2, dark)
                f.set(tx + 6, fy - 2, dark)
                for k in range(3):
                    f.add(tx - 2 + k * 2, fy + 2 + (t + k) % 3, (220, 235, 255), 0.6)
            if u > 0.85:
                ripple(f, tx, wl + 1, (u - 0.85) / 0.15 * 0.9, 6, (200, 225, 255))
        for k, (x0, y0) in enumerate(((0, 4), (8, 6))):
            gx = round(wrap(x0 + W + 20 - t * (W + 20) / N, W + 20, -10))
            bird(f, gx, y0 + round(math.sin(TAU * 2 * t / N + k)), math.sin(TAU * 8 * t / N + k) > 0, (90, 95, 110))
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- volcano at night

def volcano_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 31, [(10, 6, 24), (40, 14, 30), (80, 24, 30)])
    sky = copy_frame(bg)
    cx, top = 52, 8
    glow(bg, cx, top, 26, (255, 90, 30), 0.35, sy=0.7)
    for x in range(W):
        h = max(0.0, 1 - abs(x - cx) / 40) ** 1.4
        ty = int(H - 1 - (H - 1 - top) * h) if abs(x - cx) > 3 else top + 1
        for y in range(ty, H):
            bg.set(x, y, (28, 14, 22) if (x + y) % 6 else (34, 18, 26))
    for x in range(cx - 3, cx + 4):
        bg.set(x, top, (255, 140, 40))
        bg.set(x, top + 1, (220, 70, 20))
    for x in range(W):  # near trees
        for y in range(int(ridge(x, 27, ((1, 4, 1), (1, 11, 0)))), H):
            bg.set(x, y, (12, 8, 14))
    stars = sky_stars(make_stars(1031, 22, ymax=14), bg, sky)
    streams = [[(cx - 2, top + 1), (cx - 6, top + 7), (cx - 9, top + 12), (cx - 15, top + 18)],
               [(cx + 2, top + 1), (cx + 5, top + 6), (cx + 11, top + 11), (cx + 14, top + 17)]]
    r = random.Random(1032)
    embers = [(r.uniform(-3, 3), r.uniform(0, 1), r.choice((1, 2)), r.uniform(-6, 10)) for _ in range(14)]
    plume = [(i / 28 + r.uniform(0, 0.02), r.uniform(2, 3.5), r.uniform(-1, 1)) for i in range(28)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N, base=(200, 180, 220))
        for p0, rad, dy in plume:  # smoke drifting right, lit from below
            p = (p0 + t / N) % 1
            x, y = cx + p * 70, top - 2 - p * 6 + dy + 2 * math.sin(TAU * p * 2)
            f.disc(x, y, rad * (0.6 + p), mix((110, 50, 45), (45, 25, 40), p))
        for pts in streams:
            seg = list(zip(pts, pts[1:]))
            total = len(seg)
            for i, ((x0, y0), (x1, y1)) in enumerate(seg):
                n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
                for j in range(n):
                    s_ = (i + j / n) / total
                    b = 0.55 + 0.45 * math.sin(TAU * (3 * s_ - 2 * t / N))
                    c = mix((150, 30, 10), (255, 170, 50), b * (1 - s_ * 0.5))
                    f.set(x0 + (x1 - x0) * j / n, y0 + (y1 - y0) * j / n, c)
        glow(f, cx, top, 6, (255, 120, 40), 0.3 + 0.2 * math.sin(TAU * 3 * t / N))
        for dx, p0, k, drift in embers:
            p = (p0 + t * k / N) % 1
            f.add(cx + dx + drift * p, top - p * 14, (255, 180, 60), 1 - p)
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- lavender field

def lavender_scene():
    N = 96
    hz = 14
    bg = Frame()
    vgrad(bg, 0, hz, [(90, 80, 150), (240, 150, 110), (255, 200, 130)])
    glow(bg, 30, hz, 18, (255, 200, 120), 0.5, sy=0.6)
    bg.disc(30, hz - 1, 4, (255, 225, 150))
    for x in range(W):
        for y in range(int(ridge(x, hz - 1, ((1, 2, 1), (0.6, 5, 0)))), hz + 1):
            bg.set(x, y, (100, 80, 110))
    # farmhouse and a lone tree on the horizon
    bg.rect(100, hz - 4, 108, hz, (150, 110, 90))
    for i in range(4):
        bg.rect(99 + i, hz - 5 - i, 109 - i, hz - 5 - i, (120, 60, 50))
    bg.set(103, hz - 2, (255, 210, 120))
    bg.rect(78, hz - 5, 78, hz, (60, 45, 50))
    bg.disc(78, hz - 7, 3, (70, 80, 60))
    vx = 64  # rows run to a point on the horizon
    for y in range(hz + 1, H):
        d = y - hz
        for x in range(W):
            u = (x - vx) / d
            stripe = (u * 0.6) % 1
            haze = max(0.0, 0.6 - d / 14)  # far rows melt into a purple haze
            if stripe < 0.62 or d < 4:
                c = (140, 92, 205) if stripe > 0.06 or d < 4 else (175, 130, 230)  # a lit edge on each row
            else:
                c = (80, 110, 60)
            c = mix(c, (190, 130, 190), haze)
            bg.set(x, y, c)
    r = random.Random(1041)
    bees = [(r.uniform(10, 120), r.uniform(18, 28), r.uniform(3, 8), r.choice((1, 2)), r.choice((2, 3)), r.uniform(0, TAU)) for _ in range(5)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for x in range(0, W, 2):  # the nearest stalks nod
            sw = round(0.6 * math.sin(TAU * 2 * t / N + x * 0.2))
            if bg.get(x, 29) != (80, 110, 60):
                f.set(x + sw, 26, (190, 140, 240))
                f.set(x + sw, 27, (150, 100, 220))
        for cx, cy, ax, m1, m2, ph in bees:
            x = cx + ax * math.sin(TAU * m1 * t / N + ph)
            y = cy + 2 * math.sin(TAU * m2 * t / N + ph * 2)
            f.set(x, y, (255, 210, 40))
            f.set(x + 1, y, (40, 30, 20))
            if t % 2:
                f.set(x, y - 1, (230, 230, 255))
        for k, (x0, y0) in enumerate(((0, 4), (7, 6), (12, 3))):
            gx = round(wrap(x0 - 20 + t * (W + 40) / N, W + 40, -20))
            bird(f, gx, y0 + round(math.sin(TAU * 2 * t / N + k)), math.sin(TAU * 8 * t / N + k) > 0, (80, 60, 90))
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- rainforest canopy

PARROT_UP = [".RR..", "RRRRy", ".RBB.", "BB..."]
PARROT_DN = [".RR..", "RRRRy", ".RBB.", "..BB."]


def rainforest_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 31, [(120, 170, 130), (60, 110, 70), (25, 55, 35)])
    r = random.Random(1051)
    for depth, n, col in ((0, 22, (70, 120, 80)), (1, 18, (45, 95, 55)), (2, 14, (30, 70, 40))):
        for _ in range(n):
            x, y = r.uniform(0, W), r.uniform(0, 30)
            for _ in range(5):
                bg.disc(x + r.uniform(-4, 4), y + r.uniform(-2, 2), r.uniform(1.5, 3), scale(col, r.uniform(0.85, 1.1)))
    trunk = (55, 40, 30)
    for tx in (14, 104):
        bg.rect(tx, 0, tx + 3, H - 1, trunk)
        bg.rect(tx + 3, 0, tx + 3, H - 1, scale(trunk, 0.7))
    branch = layer()
    branch.line(17, 18, 60, 15, trunk)
    branch.line(17, 19, 60, 16, scale(trunk, 0.75))
    for _ in range(14):
        branch.disc(r.uniform(20, 60), r.uniform(12, 15), r.uniform(1, 2), (40, 110, 50))
    stamp(bg, branch)
    vines = [(r.uniform(22, 100), r.randint(8, 22), r.uniform(0, TAU)) for _ in range(7)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for k in range(3):
            x0 = 30 + k * 32
            b = 0.10 + 0.05 * math.sin(TAU * t / N + k)
            for y in range(H):
                for w in range(2):
                    f.add(x0 + w - y * 0.5, y, (255, 255, 210), b * (1 - y / H))
        for y in range(18, 26):  # a band of mist drifting
            for x in range(W):
                a = (0.14 + 0.08 * math.sin(TAU * (2 * x / W + t / N) + y * 0.4)) * (1 - abs(y - 22) / 5)
                a = round(max(0.0, a) * 8) / 8
                if a > 0:
                    f.add(x, y, (220, 235, 220), a)
        for vx, ln, ph in vines:
            for i in range(ln):
                sw = 1.2 * math.sin(TAU * t / N + ph) * (i / ln) ** 1.5
                f.set(vx + sw, i, (60, 120, 50))
                if i % 3 == 0:
                    f.set(vx + sw + 1, i, (80, 150, 60))
        # a parrot perched on the branch, bobbing its head
        px, py = 44, 10
        bob = 1 if (t // 6) % 4 == 1 else 0
        f.rect(px, py + 1, px + 2, py + 4, (220, 40, 40))
        f.rect(px + 1, py + 2, px + 2, py + 4, (40, 90, 220))
        f.set(px + 1, py + 5, (40, 90, 220)); f.set(px + 1, py + 6, (240, 200, 40))
        f.rect(px, py + bob - 1, px + 1, py + bob, (220, 40, 40))
        f.set(px - 1, py + bob, (230, 220, 200))
        f.set(px, py + bob - 1, WHITE)
        # another flies through
        fx = round(wrap(W + 10 - t * (W + 30) / N, W + 30, -15))
        fy = 6 + round(3 * math.sin(TAU * t / N))
        f.sprite(PARROT_UP if (t // 2) % 2 else PARROT_DN, {"R": (60, 200, 70), "y": (255, 210, 40), "B": (40, 120, 230)}, fx, fy)
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- lily pond (from above)

def lilypond_scene():
    N = 96
    bg = Frame()
    for y in range(H):
        for x in range(W):
            v = 0.5 + 0.25 * math.sin(x * 0.11 + y * 0.3) + 0.25 * math.sin(x * 0.05 - y * 0.2)
            bg.set(x, y, mix((14, 50, 50), (24, 72, 66), v))
    r = random.Random(1061)
    pads = []
    for cx, cy, rad in ((14, 8, 5), (30, 22, 6), (50, 10, 4), (70, 24, 5.5), (88, 7, 4.5), (104, 20, 6.5), (122, 9, 4), (62, 2, 3), (40, 30, 3.5)):
        ang = r.uniform(0, TAU)
        pads.append((cx, cy, rad))
        for y in range(int(cy - rad), int(cy + rad) + 1):
            for x in range(int(cx - rad), int(cx + rad) + 1):
                d = math.hypot(x - cx, y - cy)
                a = math.atan2(y - cy, x - cx)
                notch = abs((a - ang + math.pi) % TAU - math.pi) < 0.35
                if d <= rad and not notch:
                    c = (60, 140, 55) if d < rad - 1 else (40, 110, 45)
                    if abs((a * 6) % 1 - 0.5) < 0.08 and d > 1.5:
                        c = (50, 125, 50)
                    bg.set(x, y, c)
    # lotus flower on one pad
    fx, fy = 50, 10
    for a_ in range(6):
        a = TAU * a_ / 6
        bg.line(fx, fy, fx + 2.6 * math.cos(a), fy + 2.6 * math.sin(a), (250, 160, 200))
    bg.disc(fx, fy, 1, (255, 220, 120))
    # reeds at the top edge
    for x in range(W):
        if r.random() < 0.4:
            bg.rect(x, 0, x, r.randint(0, 2), (80, 120, 60))
    fish = [(0.0, 9, (255, 130, 40)), (0.5, 15, (240, 240, 230))]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        # koi gliding under the pads, drawn before the pads by masking: only where the bg is water
        for p0, yy, col in fish:
            p = (p0 + t / N) % 1
            hx = -10 + p * (W + 20)
            hy = yy + 3 * math.sin(TAU * 2 * p)
            for i in range(8):
                x, y = round(hx - i), round(hy + 0.8 * math.sin(TAU * 4 * t / N + i * 0.7))
                for dy in ((0, 1) if i < 5 else (0,)):
                    if 0 <= x < W and 0 <= y + dy < H and bg.get(x, y + dy)[1] < 80:  # hidden under the pads
                        f.set(x, y + dy, scale(col, 1 - i * 0.08))
        # rings from a few surface touches
        for rx_, ry_, off in ((80, 14, 0), (20, 27, 24), (116, 30, 12)):
            p = ((t + off) % 48) / 40
            if p < 1:
                for i in range(28):
                    a = TAU * i / 28
                    f.add(rx_ + math.cos(a) * (1 + 7 * p), ry_ + math.sin(a) * (1 + 7 * p) * 0.6, (140, 200, 190), 0.6 * (1 - p))
        # the frog on the big pad: throat pulses, blinks
        gx, gy = 104, 20
        f.disc(gx, gy, 2.4, (90, 170, 60))
        f.set(gx - 2, gy - 2, (110, 190, 70)); f.set(gx + 2, gy - 2, (110, 190, 70))
        eye = (20, 20, 20) if t % 32 not in (10, 11) else (90, 170, 60)
        f.set(gx - 2, gy - 2, eye); f.set(gx + 2, gy - 2, eye)
        if (t // 4) % 3 == 0:
            f.disc(gx, gy + 2, 1.3, (230, 230, 170))
        for dx in (-3, 3):
            f.set(gx + dx, gy + 2, (80, 150, 50))
        # two dragonflies: hover, dart, hover
        for k, (ax_, ay_, bx_, by_) in enumerate(((20, 6, 60, 18), (110, 28, 76, 4))):
            u = (t / N + k * 0.5) % 1
            if u < 0.4:
                x, y = ax_, ay_
            elif u < 0.5:
                s_ = smooth((u - 0.4) / 0.1)
                x, y = ax_ + (bx_ - ax_) * s_, ay_ + (by_ - ay_) * s_
            elif u < 0.9:
                x, y = bx_, by_
            else:
                s_ = smooth((u - 0.9) / 0.1)
                x, y = bx_ + (ax_ - bx_) * s_, by_ + (ay_ - by_) * s_
            x, y = round(x + 0.6 * math.sin(TAU * 6 * t / N + k)), round(y)
            col = (60, 200, 230) if k == 0 else (230, 80, 60)
            f.rect(x, y, x + 3, y, col)
            wing = (200, 230, 255) if t % 2 else (150, 180, 210)
            f.set(x + 1, y - 1, wing); f.set(x + 1, y + 1, wing); f.set(x + 2, y - 1, wing); f.set(x + 2, y + 1, wing)
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- savanna sunset

GIRAFFE = ["......##", ".....###", ".....#..", "....##..", "....#...", "...##...", "..###...", "#######.", "########", ".######."]
GIRAFFE_LEGS = ([".#.#..#.", ".#.#..#.", ".#..#.#."], [".#.#..#.", "#..#.#..", "#...#.#."])
ELEPHANT = ["..#######...", ".#########..", "###########.", "############", "##########.#"]
ELEPHANT_LEGS = ([".##.##..##.#", ".##.##..##.."], [".##..##.##.#", ".##..##.##.."])


def savanna_scene():
    N = 96
    gy = 25  # ground line
    bg = Frame()
    vgrad(bg, 0, gy, [(70, 30, 70), (200, 70, 50), (255, 140, 50), (255, 190, 90)])
    glow(bg, 84, 18, 22, (255, 170, 60), 0.45)
    bg.disc(84, 18, 9, (255, 205, 100))
    for x in range(W):
        for y in range(int(ridge(x, gy - 1, ((0.8, 2, 0.4), (0.5, 7, 1)))), H):
            bg.set(x, y, (45, 18, 22) if (x + y) % 7 else (55, 24, 26))
    sil = (30, 12, 18)
    # acacia: a thin trunk and a flat, layered crown
    bg.line(30, gy, 31, 14, sil)
    bg.line(31, 17, 25, 12, sil)
    bg.line(31, 16, 38, 12, sil)
    for y, x0, x1 in ((10, 18, 44), (11, 16, 46), (12, 20, 42), (9, 22, 38)):
        bg.rect(x0, y, x1, y, sil)
    for x in range(16, 47, 3):
        bg.set(x, 13, sil)
    r = random.Random(1101)
    for _ in range(30):  # grass tufts
        x = r.randrange(0, W)
        bg.set(x, gy - 1, sil)
        bg.set(x + 1, gy - 2, sil)
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for x in range(W):  # heat shimmer just above the ground
            if math.sin(x * 0.7 + TAU * 4 * t / N) > 0.85:
                f.add(x, gy - 3, (255, 200, 120), 0.25)
        step = (t // 6) % 2
        # a giraffe and, a little behind, two elephants walking left to right
        gx = round(wrap(-20 + t * (W + 40) / N, W + 40, -20))
        f.sprite(GIRAFFE + list(GIRAFFE_LEGS[step]), {"#": sil}, gx, gy - 12)
        for k, (off, sc) in enumerate(((-34, 1.0), (-48, 0.7))):
            ex = round(wrap(-20 + off + t * (W + 40) / N, W + 40, -20))
            rows = ELEPHANT + list(ELEPHANT_LEGS[(step + k) % 2])
            if sc < 1:  # the calf: every other column and row dropped
                rows = [row[::2] + row[-1] for row in rows[::2]] + [rows[-1][::2]]
            f.sprite(rows, {"#": sil}, ex, gy - len(rows) + 1)
        for k, (x0, y0) in enumerate(((0, 4), (6, 6), (11, 3), (17, 5))):
            bx = round(wrap(x0 + W + 20 - t * (W + 20) / N, W + 20, -10))
            bird(f, bx, y0 + round(math.sin(TAU * 2 * t / N + k)), math.sin(TAU * 8 * t / N + k) > 0, sil)
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- cherry blossom path

def blossom_scene():
    N = 96
    hz = 14
    bg = Frame()
    vgrad(bg, 0, hz, [(60, 50, 110), (170, 120, 170), (240, 180, 190)])
    for y in range(hz, H):  # grass and the path running to the middle
        d = y - hz
        for x in range(W):
            on_path = abs(x - 64) <= 1 + d * 1.6
            c = (205, 180, 170) if on_path else (70, 110, 70)
            if on_path and (x + y) % 5 == 0:
                c = (190, 165, 160)
            bg.set(x, y, mix(c, (220, 180, 200), max(0.0, 0.5 - d / 10)))
    trees = layer()
    r = random.Random(1111)
    rows = []
    for k in range(5):  # pairs of trees, far to near
        d = 2 + k * k * 1.6
        y0 = hz + d * 0.9
        s = 0.3 + k * 0.32
        for side in (-1, 1):
            x0 = 64 + side * (6 + d * 2.6)
            rows.append((x0, y0, s))
            trees.rect(round(x0), round(y0 - 6 * s), round(x0 + max(0, s - 0.5)), round(y0), (70, 45, 50))
            for _ in range(int(6 + 10 * s)):
                c = r.choice([(255, 180, 210), (250, 150, 190), (255, 210, 225), (230, 130, 175)])
                trees.disc(x0 + r.uniform(-8, 8) * s + side * 3 * s, y0 - 8 * s + r.uniform(-4, 3) * s, r.uniform(1, 3) * s + 0.6, c)
    stamp(bg, trees)
    lanterns = [(64 + side * (3 + d * 1.7), hz + d) for d in (3, 7, 12, 17) for side in (-1, 1)]
    petals = [(r.uniform(0, W), r.uniform(0, H), r.choice((1, 2)), r.uniform(0, TAU), r.choice([(255, 200, 220), (255, 230, 240), (245, 160, 195)])) for _ in range(30)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for i, (lx, ly) in enumerate(lanterns):
            s = (ly - hz) / 17
            flick = 0.8 + 0.2 * math.sin(TAU * 3 * t / N + i)
            glow(f, lx, ly - 2 * s - 1, 1 + 3 * s, (255, 180, 90), 0.5 * flick)
            f.rect(round(lx), round(ly - 2 * s - 1), round(lx), round(ly), (60, 40, 40))
            f.set(lx, ly - 2 * s - 1, (255, 220, 140))
        for x0, y0, k, ph, c in petals:
            y = (y0 + t * k * H / N) % H
            x = x0 + 3 * math.sin(TAU * 2 * t / N + ph) + 2 * math.sin(TAU * k * t / N + y * 0.3)
            f.set(x, y, c if (t // 4 + int(ph * 3)) % 3 else scale(c, 0.8))  # 96 / 4 = 24 steps: whole cycles of 3
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- sunflower field

def sunflowers_scene():
    N = 96
    hz = 16
    bg = Frame()
    vgrad(bg, 0, hz, [(60, 130, 230), (160, 200, 240)])
    for y in range(hz, H):
        for x in range(W):
            bg.set(x, y, (70, 120, 40) if (x + y) % 3 else (85, 135, 45))
    r = random.Random(1121)
    for y in range(hz, 22, 2):  # back rows: dots of yellow, sparser nearer
        for x in range(0, W, 2 if y < 19 else 3):
            if r.random() < 0.7:
                bg.set(x + r.randint(0, 1), y, (255, 205, 40) if r.random() < 0.8 else (200, 150, 30))
    clouds = [(c, cloud_shape(0, cy, rx, sd)) for c, cy, rx, sd in ((0, 5, 10, 1122), (70, 8, 8, 1123))]
    heads = [(x, 24 + (x * 7) % 2, r.uniform(0, TAU)) for x in range(6, W, 13)]
    bees = [(r.uniform(10, 120), r.uniform(12, 22), r.uniform(4, 9), r.choice((1, 2)), r.choice((2, 3)), r.uniform(0, TAU)) for _ in range(3)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for cx, pts in clouds:
            ox = round(wrap(cx + t * (W + 40) / N, W + 40, -20))
            for dx, yy, s in pts:
                f.set(ox + dx, yy, mix((215, 230, 250), WHITE, s))
        for hx, hy, ph in heads:  # the near row: big heads on stems, nodding
            sw = round(0.8 * math.sin(TAU * 2 * t / N + ph))
            f.line(hx, H - 1, hx + sw, hy + 3, (60, 120, 40))
            f.set(hx - 1, hy + 6, (80, 150, 50)); f.set(hx - 2, hy + 5, (80, 150, 50))
            f.set(hx + 1, hy + 8, (80, 150, 50)); f.set(hx + 2, hy + 7, (80, 150, 50))
            cx, cy = hx + sw, hy
            for i in range(12):
                a = TAU * i / 12
                f.set(cx + math.cos(a) * 3.2, cy + math.sin(a) * 3.2, (255, 210, 40) if i % 2 else (250, 180, 30))
                f.set(cx + math.cos(a) * 2.3, cy + math.sin(a) * 2.3, (255, 200, 30))
            f.disc(cx, cy, 1.6, (110, 70, 30))
            f.set(cx - 1, cy - 1, (140, 95, 40))
        for cx, cy, ax, m1, m2, ph in bees:
            x = cx + ax * math.sin(TAU * m1 * t / N + ph)
            y = cy + 2 * math.sin(TAU * m2 * t / N + ph * 2)
            f.set(x, y, (255, 220, 40)); f.set(x + 1, y, (40, 30, 20))
            if t % 2:
                f.set(x, y - 1, (230, 240, 255))
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- meteor shower

def meteors_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 31, [(4, 4, 20), (10, 12, 36), (24, 24, 52)])
    sky = copy_frame(bg)
    for x in range(W):  # a faint band of Milky Way
        for y in range(H):
            d = (y - (4 + x * 0.12)) / 4
            if abs(d) < 2:
                bg.add(x, y, (150, 150, 200), 0.12 * math.exp(-d * d))
    for x in range(W):
        top = 24 - 6 * math.exp(-((x - 84) / 22) ** 2) + 0.6 * math.sin(x / 5)
        for y in range(int(top), H):
            bg.set(x, y, (30, 34, 52) if y < top + 1 else (22, 26, 42))
    stars = sky_stars(make_stars(1131, 70, ymax=22), bg, sky)
    # tent on the hilltop, glowing from inside
    tx, ty = 82, 18
    for i in range(6):
        bg.rect(tx - i, ty - 5 + i, tx + i, ty - 5 + i, (60, 50, 70))
    bg.line(tx, ty - 6, tx, ty - 5, (90, 80, 90))
    for i in range(3):
        bg.rect(tx - i, ty - 2 + i, tx + i, ty - 2 + i, (255, 170, 80))
    # a figure sitting beside it, looking up
    bg.rect(92, ty - 1, 94, ty, (6, 6, 12))
    bg.rect(92, ty - 3, 93, ty - 2, (6, 6, 12))
    bg.set(92, ty - 4, (6, 6, 12))
    bg.set(93, ty - 4, (6, 6, 12))
    meteors = [(4, 10, 2, 1.0), (14, 64, 0, 0.8), (26, 36, 5, 1.0), (40, 92, 1, 0.9), (52, 18, 3, 0.8), (64, 70, 4, 1.0), (78, 44, 0, 0.9), (88, 100, 6, 0.8)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N, base=(200, 205, 255))
        glow(f, tx, ty - 1, 6, (255, 150, 60), 0.25 + 0.08 * math.sin(TAU * 5 * t / N))
        for t0, x0, y0, br in meteors:  # all from one point up and to the left
            u = (t - t0) % N
            if u < 8:
                p = u / 8
                hx, hy = x0 + 30 * p + 6, y0 + 13 * p + 2.5
                for k in range(12):
                    a = br * (1 - k / 12) * (1 - p * 0.6)
                    if hy - k * 0.42 < 22:
                        f.add(hx - k, hy - k * 0.42, (240, 245, 255) if k < 3 else (170, 205, 255), min(1.0, a * 1.5))
                if hy < 22:
                    glow(f, hx, hy, 2, (220, 235, 255), 0.5 * (1 - p))
                    f.set(hx, hy, WHITE)
                    f.set(hx - 1, hy - 0.42, (230, 240, 255))
        frames.append(f)
    return frames, 70


# ---------------------------------------------------------------- fog over the hills

def foghills_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 31, [(150, 170, 200), (225, 215, 205)])
    glow(bg, 100, 7, 14, (255, 235, 190), 0.5)
    bg.disc(100, 7, 3, (255, 245, 215))
    hills = []
    for k, (base, col, terms) in enumerate(((14, (120, 135, 150), ((3, 1, 0.3), (2, 3, 1.2))),
                                            (19, (85, 105, 100), ((3, 2, 2.0), (1.5, 5, 0.4))),
                                            (25, (50, 75, 60), ((3, 1, 4.1), (1.5, 4, 1.0))))):
        ys = [ridge(x, base, terms) for x in range(W)]
        hills.append(ys)
        for x in range(W):
            for y in range(int(ys[x]), H):
                bg.set(x, y, col)
    # trees and a farmhouse on the ridges, so they poke out of the fog
    r = random.Random(1141)
    for k, ys in enumerate(hills[:2]):
        for _ in range(7):
            x = r.randrange(2, W - 2)
            y = int(ys[x])
            c = scale((60, 80, 75), 1.5 - k * 0.4)
            bg.rect(x, y - 3, x, y, c)
            bg.disc(x, y - 4, 1.6, c)
    hx = 40
    hy = int(hills[2][hx])
    bg.rect(hx, hy - 4, hx + 6, hy, (150, 120, 100))
    for i in range(3):
        bg.rect(hx - 1 + i, hy - 5 - i, hx + 7 - i, hy - 5 - i, (110, 60, 50))
    bg.set(hx + 2, hy - 2, (255, 220, 140))
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        # fog lying in each valley, rolling along at its own pace
        for k, ys in enumerate(hills):
            sgn = 1 if k % 2 else -1
            for x in range(W):
                top = ys[x]
                for y in range(int(top), int(top) + 5):  # only in the valley below each ridge
                    n = (math.sin(TAU * (2 * x / W + sgn * (k + 1) * t / N) + k)
                         + 0.6 * math.sin(TAU * (5 * x / W - sgn * t / N) + y * 0.5))
                    a = (0.3 + 0.18 * n) * (1 - abs(y - top - 2.5) / 3.5)
                    a = round(max(0.0, a) * 5) / 5
                    if a > 0:
                        f.add(x, y, (235, 235, 235), a)
        for k, (x0, y0) in enumerate(((0, 6), (7, 8), (12, 5))):
            gx = round(wrap(x0 - 20 + t * (W + 40) / N, W + 40, -20))
            bird(f, gx, y0 + round(math.sin(TAU * 2 * t / N + k)), math.sin(TAU * 8 * t / N + k) > 0, (70, 75, 90))
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- sunrise over the clouds

def cloudrise_scene():
    N = 96
    hz = 15
    bg = Frame()
    vgrad(bg, 0, hz, [(40, 40, 100), (150, 90, 140), (255, 150, 90), (255, 200, 120)])
    glow(bg, 64, hz, 30, (255, 190, 100), 0.45, sy=0.5)
    for y in range(hz - 6, hz + 1):
        for x in range(56, 73):
            if (x - 64) ** 2 + (y - hz) ** 2 <= 49:
                bg.set(x, y, (255, 225, 150))
    vgrad(bg, hz + 1, H - 1, [(160, 110, 150), (110, 90, 130)])  # cloud colour under the bands
    stars = make_stars(1151, 10, ymax=5)
    peaks = layer()  # far peaks poking out of the cloud sea, and the near rock
    for px, h, w in ((22, 7, 10), (100, 9, 12), (116, 5, 7)):
        for x in range(px - w, px + w + 1):
            top = hz + 3 - h * (1 - abs(x - px) / w)
            for y in range(int(top), hz + 4):
                peaks.set(x, y, (70, 50, 80) if x < px else (55, 40, 65))
            if top < hz:
                peaks.set(x, int(top), (255, 170, 120) if x < px else (180, 110, 110))
    for x in range(0, 34):  # the rock we stand on, bottom left
        top = 19 + x * 0.35 + (0.4 * x * x / 34 if x > 20 else 0) + 0.6 * math.sin(x * 0.9)
        for y in range(int(top), H):
            peaks.set(x, y, (24, 18, 28) if y > top + 1 else (90, 60, 70))
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N, base=(160, 160, 220))
        # rays fanning up from the sun
        for k in range(9):
            ang = math.pi + 0.35 + k * 0.3
            b = 0.08 + 0.05 * math.sin(TAU * t / N + k)
            for d in range(9, 50):
                f.add(64 + math.cos(ang) * d, hz + math.sin(ang) * d * 0.6, (255, 220, 160), b * (1 - d / 50))
        # the cloud sea: rolling bands, lit pink and gold on top
        for x in range(W):
            for band, (base, spd, amp) in enumerate(((hz + 2, 1, 1.5), (hz + 6, 2, 2.0), (hz + 11, 3, 2.5))):
                top = base + amp * math.sin(TAU * (3 * x / W + spd * t / N) + band) + 0.8 * math.sin(TAU * (7 * x / W - spd * t / N))
                for y in range(int(top), H):
                    lit = y - top < 1.5
                    near_sun = max(0.0, 1 - abs(x - 64) / 50)
                    c = mix((150, 110, 150), (255, 190, 140), near_sun * 0.8) if lit else mix((110, 90, 130), (180, 130, 150), 1 - band / 3)
                    f.set(x, y, c)
            if band == 0:
                pass
        stamp(f, peaks)
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- dog running

# a red dog: the face, ears and tail a deeper brown
DOG = dict(coat=(185, 85, 36), dark=(120, 52, 24), deep=(150, 66, 28), light=(205, 120, 70), nose=(25, 15, 12), collar=(255, 40, 150))


def dog(f, x, y, ph, c=DOG):
    """A dog in mid-gallop, facing right. (x, y): hip joint; ph: stride phase in radians.
    sin(ph) = +1 stretched out (front legs reaching, back legs pushing off), -1 gathered under."""
    st = math.sin(ph)
    y += round(1.2 * st)                      # low on the stretch, up in the air when gathered
    sx, sy = x + 17 + round(1.5 * st), y - 1  # shoulder

    def leg(jx, jy, ang, col, front, thick):
        """Upper and lower leg from the joint; ang > 0 swings the paw forward."""
        kx, ky = jx + math.sin(ang) * 5, jy + math.cos(ang) * 5
        low = ang * 0.4 if front else ang - 0.6 * (1 - abs(ang))  # back legs bend at the hock
        fx, fy = kx + math.sin(low) * 5, ky + math.cos(low) * 5
        for w in range(thick):
            f.line(jx + w, jy, kx + w, ky, col)
            f.line(kx + w * 0.5, ky, fx, fy, col)
        f.set(fx + 1, fy, col)  # paw
        return round(fx), round(fy)

    feet = [leg(x + 1, y + 3, -0.9 * math.sin(ph + 0.5), c["dark"], False, 2),
            leg(sx - 1, sy + 4, 0.9 * math.sin(ph + 0.5), c["dark"], True, 2)]
    for i in range(1, 8):  # a thick otter tail, tapering, held out and waving
        ty = y - 2 - i * 0.35 + 0.7 * math.sin(ph * 2 + i * 0.6)
        f.set(x - i, ty, c["deep"])
        if i < 5:
            f.set(x - i, ty + 1, c["deep"])
        if i < 2:
            f.set(x - i, ty - 1, c["deep"])
    # body: broad and solid, a deep chest, only a slight tuck
    n = sx - x + 2
    for i in range(-2, n + 2):
        u = (i + 2) / (n + 4)
        top = y - 3 - 0.6 * math.sin(math.pi * u)
        bottom = y + 2 + 1.8 * u ** 2 - 0.5 * math.sin(math.pi * u) * (1 - u)
        if i in (-2, n + 1):
            top, bottom = top + 1.5, bottom - 1.5
        for yy in range(round(top), round(bottom) + 1):
            col = c["coat"]
            if yy == round(top):
                col = scale(c["coat"], 1.12)
            elif yy == round(bottom) and u > 0.5:
                col = c["light"]
            f.set(x + i, yy, col)
    # neck: thick, into a broad head with a short, square muzzle
    hx, hy = sx + 4, sy - 6 + round(0.6 * math.cos(2 * ph))
    for k in range(-2, 3):
        f.line(sx - 1 + k, sy, hx - 2 + k, hy + 2, c["coat"])
    f.line(sx + 2, sy - 3, sx + 1, sy, c["collar"])
    f.rect(hx - 3, hy - 2, hx + 2, hy + 2, c["deep"])        # head
    f.rect(hx - 2, hy - 2, hx + 1, hy - 2, scale(c["deep"], 1.15))
    f.rect(hx + 3, hy, hx + 5, hy + 2, c["deep"])            # muzzle: blunt and deep
    f.set(hx + 6, hy, c["nose"]); f.set(hx + 6, hy + 1, c["nose"])
    f.rect(hx + 3, hy + 2, hx + 5, hy + 2, scale(c["deep"], 0.85))  # mouth line
    if st > -0.3:
        f.set(hx + 4, hy + 3, (235, 95, 115))               # tongue out
    f.set(hx + 1, hy - 1, c["nose"])                         # eye
    ear = round(0.8 * math.sin(ph * 2 + 1))                  # drop ears, bouncing a little
    f.rect(hx - 2, hy - 1 + ear, hx - 1, hy + 3 + ear, scale(c["deep"], 0.7))
    feet += [leg(x + 2, y + 3, -0.9 * math.sin(ph), c["coat"], False, 3),
             leg(sx, sy + 4, 0.9 * math.sin(ph), c["coat"], True, 3)]
    return feet


def dogrun_scene():
    # the dog keeps its pace and stride on any width: the loop is as long as its crossing takes
    N = round(96 * (W + 48) / 176)
    gy = 27
    bg = Frame()
    vgrad(bg, 0, gy, [(80, 120, 190), (230, 180, 140), (255, 205, 140)])
    glow(bg, W - 28, 14, 14, (255, 220, 150), 0.4)
    for x in range(W):
        top = int(ridge(x, 17, ((1.5, 3, 0.5), (1, 9, 2))))
        for y in range(top, gy):
            bg.set(x, y, (90, 110, 80) if y < top + 4 else (110, 140, 80))
    for x in range(W):
        for y in range(gy - 3, H):
            bg.set(x, y, (100, 150, 60) if (x * 3 + y) % 7 else (115, 165, 70))
    r = random.Random(1201)
    for _ in range(20):
        bg.set(r.randrange(0, W), r.randint(gy - 2, H - 1), r.choice([(255, 255, 255), (255, 230, 80), (240, 140, 180)]))
    strides = round(8 * (W + 48) / 176)
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        ph = TAU * strides * t / N
        x = round(wrap(-36 + t * (W + 48) / N, W + 48, -36))
        feet = dog(f, x, gy - 12, ph)
        for fx, fy in feet:  # a puff of dust where a paw lands
            if fy >= gy - 1:
                for k in range(3):
                    f.add(fx - 2 - k, gy - 1 - (k % 2), (210, 190, 150), 0.5 - k * 0.12)
        frames.append(f)
    return frames, 50


SCENES = [
    ("storm", "Thunderstorm", "Rain on the street, a lit house and lamp, ripples in the puddles and a lightning strike.", storm_scene),
    ("sunny", "Sunny day", "A turning sun, drifting clouds, birds, a tree, nodding flowers and a butterfly.", sunny_scene),
    ("aquarium", "Aquarium", "Fish swimming both ways, swaying seaweed, coral, a jellyfish and bubbles from a treasure chest.", aquarium_scene),
    ("campfire", "Campfire", "A crackling campfire with rising sparks by a tent, under the stars and a crescent moon.", campfire_scene),
    ("space", "Space", "A rocket cruising past a ringed planet with an orbiting moon, through layered stars.", space_scene),
    ("beach", "Beach sunset", "The sun sets into the sea with its reflection, waves wash the sand, a palm sways, a sailboat bobs and gulls fly over.", beach_scene),
    ("city", "City at night", "A skyline with lit windows, a blinking mast, a train crossing the bridge and car lights on the road.", city_scene),
    ("bush", "Kookaburra", "A kookaburra bobbing and laughing on a gum tree branch, a waterfall, and a rosella flying past.", bush_scene),
    ("deepsea", "Deep sea", "An anglerfish with its glowing lure, a whale in the dark, a glowing jellyfish, lanternfish and marine snow.", deepsea_scene),
    ("lake", "Moonlit lake", "Fishing off a jetty under the moon: the bobber bites, a fish jumps, reeds sway and fireflies glow.", lake_scene),
    ("train", "Steam train", "A steam train puffs through layered hills, mountains and trees scrolling past at different speeds.", train_scene),
    ("balloons", "Hot air balloons", "Striped balloons drift and fire their burners over misty hills at sunrise.", balloons_scene),
    ("hill", "Green hill", "A broad green hill under a cobalt sky paling to the horizon, puffy clouds drifting and their shadows crossing the grass.", hill_scene),
    ("outback", "Outback sunset", "Kangaroos hop across red earth as the sun sets behind a mesa, a windmill turning and galahs flying over.", outback_scene),
    ("reef", "Great Barrier Reef", "A turtle and a manta ray glide over bright coral, an anemone sways, yellow fish dart and sunlight ripples on the sand.", reef_scene),
    ("rainglass", "Rain on the glass", "Raindrops run down a window over the blurred lights of a city at night.", rainglass_scene),
    ("nightdrive", "Night drive", "Driving at night: road lines and streetlights rush past, a car's tail lights ahead, a town glowing on the horizon.", nightdrive_scene),
    ("lighthouse", "Lighthouse", "A lighthouse on the cliff sweeps its beam over a dark sea, with a ship's lights on the horizon and spray below.", lighthouse_scene),
    ("plane", "Plane at night", "A jet with blinking lights crosses a starry sky over moonlit clouds and the lights of a city.", plane_scene),
    ("snowday", "Snow day", "Snow falls on a cabin and pines, chimney smoke drifts, and a kid sleds down the hill.", snowday_scene),
    ("autumn", "Autumn", "Orange and red leaves drift down from a big tree onto the grass, as geese fly over.", autumn_scene),
    ("harbour", "Harbour at night", "Boats bob at their moorings, town lights and pier lamps shimmer on the water, a far lighthouse blinks.", harbour_scene),
    ("mistforest", "Misty forest morning", "Layers of pines fade into the morning fog, mist drifts between them, sun rays fan down and a deer stands still.", mistforest_scene),
    ("moonrise", "Moonrise over the sea", "A huge low moon over the sea, thin clouds sliding across it, its light path glittering, a yacht sailing through.", moonrise_scene),
    ("desertnight", "Desert night", "The Milky Way over the dunes: stars twinkle, a satellite crawls over, a shooting star, a camel train on the crest, sand blowing.", desertnight_scene),
    ("aurora", "Aurora", "Green and violet aurora curtains ripple over snowy mountains, mirrored in a still lake.", aurora_scene),
    ("fireflies", "Fireflies at dusk", "Fireflies drift and softly blink over a dusky meadow with an old oak and tall grass.", fireflies_scene),
    ("ninjaduel", "Ninja duel", "Two ninjas spar on a red bridge at sunset: punch and block, a high kick ducked, one leaps over as the other rolls under, then again the other way. Lanterns sway, cherry petals blow past.", ninjaduel_scene),
    ("bamboo", "Bamboo forest", "Bamboo stalks sway in layers of green, light shafts slant through and leaves drift down.", bamboo_scene),
    ("tulips", "Tulip fields", "Bands of tulips run back to a turning windmill under a blue sky with drifting clouds.", tulips_scene),
    ("icebergs", "Icebergs and whales", "Icebergs on a pale sea: a whale surfaces and blows, then a tail rises and slips under.", icebergs_scene),
    ("volcano", "Volcano at night", "A volcano glows in the dark: lava pulses down its sides, embers rise, a lit plume of smoke drifts away.", volcano_scene),
    ("lavender", "Lavender field", "Rows of lavender run to a farmhouse at golden hour; bees drift and birds fly over.", lavender_scene),
    ("rainforest", "Rainforest canopy", "Layers of green with mist and swaying vines; a parrot bobs on a branch while another flies through.", rainforest_scene),
    ("lilypond", "Lily pond", "Looking down on a lily pond: koi glide under the pads, a frog blinks, dragonflies hover and dart, ripples spread.", lilypond_scene),
    ("savanna", "Savanna sunset", "A giraffe and two elephants walk past an acacia, dark against a huge setting sun; birds fly home.", savanna_scene),
    ("blossom", "Cherry blossom path", "A path runs between cherry trees in bloom at dusk, lanterns glowing along it, petals drifting down.", blossom_scene),
    ("sunflowers", "Sunflower field", "Big sunflowers nod in the breeze in front of a field of yellow under a blue sky; bees and clouds drift.", sunflowers_scene),
    ("meteors", "Meteor shower", "Shooting stars streak across a starry sky over a hilltop tent glowing from inside, someone sitting out to watch.", meteors_scene),
    ("foghills", "Fog over the hills", "Morning fog rolls through the valleys between hills, trees and a farmhouse poking out; birds fly over.", foghills_scene),
    ("cloudrise", "Sunrise over the clouds", "The sun at the edge of a sea of clouds seen from a mountain: rays fan up, the cloud tops glow and roll.", cloudrise_scene),
    ("dogrun", "Dog running", "A red dog gallops across a park at golden hour, ears bouncing, thick tail out behind, tongue out.", dogrun_scene),
]


if __name__ == "__main__":
    render_main(SCENES)
