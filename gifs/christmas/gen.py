"""Christmas GIFs for a 128x32 LED matrix. Every animation loops seamlessly: anything that moves
is a whole number of cycles over the loop. The first eleven have black backgrounds; the full
scenes after them have backgrounds kept dim (see the note above lounge_scene)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from pixels import *  # noqa: E402,F401,F403
EXTRA = 0  # the loop test sets 1: frame N must then equal frame 0
PANEL64 = {  # the 64x32 version: "native" (laid out by W) or where a 64-wide window of the 128 drawing starts
    "tree": "native", "snowman": "native", "presents": "native", "reindeer": "native",  # no words at 64: hohoho has no 64
    "sleigh": 64, "wreath": 33, "fireplace": 32, "village": 36, "gingerbread": 32, "aurora": 32,
    "lounge": 56, "flyover": 64, "door": 32, "dusk": 0, "view": 32, "aussie": 0, "chimney": 30, "globe": 33,
    "cracker": 32, "lightsup": 32, "workshop": 64, "xmastrain": 0, "fog": 32, "pudding": 34, "takeoff": 40,
}
# big steps at the loop seam by design, checked by eye 2026-12-11: the letters bounce; the dancers flip pose
SEAM_OK = ("hohoho", "gingerbread")
ICE = (120, 200, 255)
DRED = (150, 0, 12)
GREEN = (20, 185, 45)
MGREEN = (10, 130, 30)
DGREEN = (0, 80, 18)
BROWN = (150, 75, 20)
DBROWN = (85, 40, 10)
TAN = (225, 170, 110)


def text_w(s, scale=1):
    return (len(s) * 6 - 1) * scale


# ---------------------------------------------------------------- scenes

def tree_scene():
    N = 48
    cx = 18 if W >= 128 else W // 2  # a narrow panel: the tree alone, in the middle, no words
    tiers = [(3, 10, 1, 6), (9, 18, 2, 9), (16, 27, 3, 13)]

    def half(y):
        h = -1
        for y0, y1, w0, w1 in tiers:
            if y0 <= y <= y1:
                h = max(h, w0 + (w1 - w0) * (y - y0) / (y1 - y0))
        return h

    mask = [(x, y) for y in range(3, 28) for x in range(W) if half(y) >= 0 and abs(x - cx) <= half(y)]
    r = random.Random(7)
    texture = {p: r.random() for p in mask}
    lights = [(x, y, r.choice([RED, BLUE, YELLOW, MAGENTA, CYAN, WHITE]), r.uniform(0, TAU))
              for (x, y) in r.sample([p for p in mask if abs(p[0] - cx) < half(p[1]) - 0.5], 26)]
    snow = make_snow(11, 26)
    star = ["..#..", ".###.", "#####", ".###.", ".#.#."]
    frames = []
    for t in range(N + EXTRA):
        f = Frame()
        draw_snow(f, snow, t, N)
        for (x, y) in mask:
            edge = abs(x - cx) >= half(y) - 1
            f.set(x, y, DGREEN if texture[(x, y)] < 0.18 else (MGREEN if edge or texture[(x, y)] < 0.4 else GREEN))
            if (x - cx + 2 * y) % 11 == 0:
                f.set(x, y, (210, 150, 0))
        for x, y, c, ph in lights:
            b = pulse(t, N, 2, ph)
            f.set(x, y, c if b > 0.35 else scale(c, 0.3))
        f.rect(cx - 2, 28, cx + 2, 31, BROWN)
        f.rect(cx - 12, 25, cx - 5, 31, RED)
        f.rect(cx - 9, 25, cx - 8, 31, GOLD)
        f.rect(cx - 12, 27, cx - 5, 27, GOLD)
        f.rect(cx + 5, 26, cx + 12, 31, BLUE)
        f.rect(cx + 8, 26, cx + 9, 31, WHITE)
        f.rect(cx + 5, 28, cx + 12, 28, WHITE)
        sb = pulse(t, N, 2)
        f.sprite(star, {"#": mix(GOLD, YELLOW, sb)}, cx - 2, 0)
        f.set(cx, 2, mix(YELLOW, WHITE, sb))
        sweep = -20 + (t / N) * 150

        def col(base):
            return lambda k, px, py: WHITE if abs(px - sweep - (py - 10) * 0.5) < 1.5 else base
        if W >= 128:
            f.text("MERRY", 81 - text_w("MERRY") // 2, 6, col(RED))
            f.text("CHRISTMAS", 81 - text_w("CHRISTMAS") // 2, 18, col(GREEN))
        frames.append(f)
    return frames, 80


def wreath_scene():
    N = 48
    cx, cy = 64, 14
    r = random.Random(3)
    ring = [(x, y) for y in range(H) for x in range(W) if 8.5 <= math.hypot(x - cx, y - cy) <= 14.5]
    tex = {p: r.random() for p in ring}
    berries = []
    for a in [0.3, 1.2, 2.2, 3.4, 4.3, 5.3]:
        bx, by = cx + 11.5 * math.cos(a), cy + 11.5 * math.sin(a)
        berries += [(bx, by), (bx + 1, by), (bx, by + 1)]
    lights = [(cx + 13 * math.cos(a), cy + 13 * math.sin(a), r.uniform(0, TAU))
              for a in [i * TAU / 14 + 0.1 for i in range(14)]]
    bow = ["RRR...RRR", "RRRR.RRRR", "RRRRKRRRR", "RRRR.RRRR", "RRR...RRR", "..RR.RR..", ".RR...RR."]
    sparkles = make_snow(5, 14, area=(0, W), speeds=(1,))
    frames = []
    for t in range(N + EXTRA):
        f = Frame()
        for x0, y0, k, amp, ph, dim in sparkles:
            y = (y0 + t * H / N) % H
            x = x0 + 2 * math.sin(TAU * t / N + ph)
            if abs(x - cx) > 17 and not (14 < x < 28 or 98 < x < 112):
                f.set(x, y, scale(GOLD, 0.5 + 0.5 * pulse(t, N, 3, ph)))
        for p in ring:
            f.set(*p, DGREEN if tex[p] < 0.25 else (MGREEN if tex[p] < 0.6 else GREEN))
        for b in berries:
            f.set(*b, RED)
        for x, y, ph in lights:
            f.set(x, y, mix(GOLD, WHITE, pulse(t, N, 2, ph)) if pulse(t, N, 2, ph) > 0.3 else scale(GOLD, 0.35))
        f.sprite(bow, {"R": RED, "K": DRED}, cx - 4, cy + 10)
        for x in (21, 106):
            f.rect(x - 2, 17, x + 1, 29, (245, 235, 210))
            f.rect(x - 2, 17, x - 2, 29, (200, 190, 170))
            f.rect(x - 4, 30, x + 3, 31, GOLD)
            for hx, hy in ((x - 5, 29), (x - 6, 28), (x + 4, 29), (x + 5, 28)):
                f.set(hx, hy, GREEN)
            f.set(x - 4, 28, RED)
            f.set(x + 3, 28, RED)
            fl = 3 + int(round(1.2 * pulse(t, N, 4, x)))
            sway = round(0.6 * math.sin(TAU * 3 * t / N + x))
            for i in range(fl):
                c = mix(WHITE, ORANGE, i / max(1, fl - 1)) if i < fl - 1 else ORANGE
                f.set(x - 1 + (sway if i > 1 else 0), 16 - i, c)
                if i < fl - 2:
                    f.set(x + (sway if i > 1 else 0), 16 - i, mix(YELLOW, ORANGE, i / fl))
            for gy in range(10, 17):
                for gx in range(x - 4, x + 4):
                    d = math.hypot(gx - x + 0.5, gy - 14)
                    if 2 < d < 4.5 and f.get(gx, gy) == BLACK:
                        f.set(gx, gy, scale(ORANGE, 0.18 * (4.5 - d) * (0.7 + 0.3 * pulse(t, N, 4, x))))
        frames.append(f)
    return frames, 80


def snowman_scene():
    N = 48
    snow = make_snow(21, 34)
    narrow = W < 128  # a narrow panel: the snowman and two pines, no words
    stars = make_stars(2, 10, ymax=14, xs=(30, W) if narrow else (44, 128))
    r = random.Random(9)
    ground = [29 + (1 if math.sin(x / 7) > 0.3 else 0) for x in range(W)]
    pines = [(40, 17), (55, 15)] if narrow else [(74, 17), (92, 15), (112, 18)]
    frames = []
    for t in range(N + EXTRA):
        f = Frame()
        draw_stars(f, stars, t, N)
        draw_snow(f, snow, t, N, ground=30)
        for x in range(W):
            for y in range(ground[x], H):
                f.set(x, y, SNOW if (x + y) % 9 else ICE)
        for px, top in pines:
            hgt = ground[px] - top
            for y in range(top, ground[px] - 2):
                hw = (y - top) * 0.45 + 0.5
                for x in range(int(px - hw), int(px + hw) + 1):
                    f.set(x, y, SNOW if (y - top) % 4 == 0 and abs(x - px) >= hw - 1.2 else (MGREEN if x > px else GREEN))
            f.rect(px - 1, ground[px] - 2, px, ground[px] - 1, BROWN)
        for cy, rad in ((24, 7), (15, 5.2), (7.5, 3.6)):
            for y in range(int(cy - rad - 1), int(cy + rad + 2)):
                for x in range(int(20 - rad - 1), int(20 + rad + 2)):
                    d = math.hypot(x - 20, y - cy)
                    if d <= rad:
                        shade = (x - 20) + (y - cy) > rad * 0.9
                        f.set(x, y, (175, 195, 230) if shade else WHITE)
        f.rect(15, 3, 25, 3, (40, 40, 60))
        f.rect(17, 0, 23, 2, (40, 40, 60))
        f.rect(17, 2, 23, 2, RED)
        f.set(18, 6, BLACK)
        f.set(22, 6, BLACK)
        f.rect(21, 8, 24, 8, ORANGE)
        f.set(25, 8, (255, 160, 60))
        for x in (18, 19, 20, 21):
            f.set(x, 10, (60, 60, 70)) if x in (18, 21) else None
        f.set(19, 11, (60, 60, 70))
        f.set(20, 11, (60, 60, 70))
        f.rect(15, 12, 25, 12, RED)
        f.rect(16, 13, 24, 13, DRED)
        f.rect(23, 14, 24, 18, RED)
        for by in (15, 18, 22, 25):
            f.set(20, by, (40, 40, 60))
        f.line(15, 15, 8, 18, BROWN)
        f.line(10, 17, 8, 15, BROWN)
        a = math.radians(-35 + 40 * math.sin(TAU * 2 * t / N))
        ex, ey = 25 + 8 * math.cos(a), 15 + 8 * math.sin(a)
        f.line(25, 15, ex, ey, BROWN)
        f.line(ex, ey, ex + 2 * math.cos(a - 0.9), ey + 2 * math.sin(a - 0.9), BROWN)
        sh = 0.75 + 0.25 * pulse(t, N, 1)
        if not narrow:
            f.text("LET IT SNOW", 88 - text_w("LET IT SNOW") // 2, 4,
                   lambda k, px, py: mix(WHITE, ICE, (py - 4) / 6 * sh))
        frames.append(f)
    return frames, 80


REINDEER_A = ["..........b.b", "..........bb.", ".........BBk.", ".........BBBB", "WBBBBBBBBBB..", ".BBBBBBBBB...",
              ".BBBBBBBBB...", ".b.b....b.b..", "b...b..b...b."]
REINDEER_B = REINDEER_A[:7] + ["..bb....bb...", "..b.b...b.b.."]
SLEIGH = [".......RR.......",
          "......RRRRW.....",
          "......WWWWW.....",
          "......PPkPP.....",
          ".SS..WWWWWWW....",
          "SSSS.RWWWWWRRR..",
          "SSSS.RRKKKRR..G.",
          "GRRRRRRRRRRRRRRG",
          ".RRRRRRRRRRRRRRG",
          "..RRRRRRRRRRRR.G",
          "..G....G....G.G.",
          "GGGGGGGGGGGGGGG."]


def sleigh_scene():
    N = 96
    stars = make_stars(4, 26, ymax=22)
    r = random.Random(12)
    houses = []
    x = -2
    while x < W:
        w = r.randint(10, 16)
        h = r.randint(5, 8)
        houses.append((x, w, h, [(r.randrange(x + 2, x + w - 2), r.randrange(H - h + 2, H - 1), r.random()) for _ in range(2)]))
        x += w + r.randint(1, 4)
    L = 3 * 14 + 18
    frames = []
    for t in range(N + EXTRA):
        f = Frame()
        draw_stars(f, stars, t, N)
        f.disc(110, 6, 4.5, (255, 240, 180))
        f.disc(112, 5, 4.2, BLACK)
        for hx, w, h, wins in houses:
            top = H - h
            f.rect(hx, top, hx + w - 1, H - 1, (45, 35, 90))
            for i in range(w // 2 + 1):
                f.set(hx + i, top - 1 - i * 0.5, SNOW)
                f.set(hx + w - 1 - i, top - 1 - i * 0.5, SNOW)
            for i in range(w):
                for y in range(int(top - 1 - min(i, w - 1 - i) * 0.5) + 1, top):
                    f.set(hx + i, y, (45, 35, 90))
            for wx, wy, ph in wins:
                f.rect(wx, wy, wx + 1, wy, YELLOW if pulse(t, N, 1, ph * TAU) > 0.15 else scale(YELLOW, 0.5))
        gx = -L - 4 + (t / N) * (W + L + 40)  # starts fully off the left; travels far enough that the trail is gone at the end

        def bob(tt):
            return 7 + 3.5 * math.sin(TAU * 2 * tt / N)
        for i in range(1, 16):
            tt = t - i * 0.8
            sx = -L - 4 + (tt / N) * (W + L + 40) + 2
            sy = bob(tt) + 10 + math.sin(i * 1.7) * 1.2
            if random.Random((t % N) * 31 + i).random() < 0.85:  # a twinkle seeded by frame, so the loop closes
                f.set(sx, sy, scale(mix(WHITE, GOLD, i / 8), 1 - i / 17))
        gx = int(round(gx))
        y = int(round(bob(t)))
        legs = REINDEER_A if (t // 3) % 2 == 0 else REINDEER_B
        f.sprite(SLEIGH, {"R": RED, "W": WHITE, "P": PEACH, "k": BLACK, "S": BROWN, "K": BLACK, "G": GOLD}, gx, y - 1)
        for i in range(3):
            rx = gx + 18 + i * 14
            ry = y + 1 - (i % 2)
            f.sprite(legs if i % 2 == 0 else (REINDEER_B if legs is REINDEER_A else REINDEER_A),
                     {"B": BROWN, "b": (110, 60, 20), "k": BLACK, "W": WHITE}, rx, ry)
            if i == 2:
                f.set(rx + 13, ry + 3, RED)
                f.set(rx + 14, ry + 3, scale(RED, 0.4))
        f.line(gx + 14, y + 5, gx + 18 + 2 * 14 + 10, y + 5, GOLD)
        frames.append(f)
    return frames, 60


def fireplace_scene():
    N = 48
    r = random.Random(5)
    cols = {x: (r.uniform(0, TAU), r.uniform(0, TAU), r.choice((1, 2, 3)), r.choice((2, 3, 4))) for x in range(44, 85)}
    garland = [(x, 7 + (1 if (x // 3) % 2 else 0)) for x in range(4, 124)]
    lights = [(x, y, r.choice([RED, YELLOW, BLUE, MAGENTA, GREEN]), r.uniform(0, TAU)) for (x, y) in garland[::6]]
    stockings = [(10, RED, WHITE), (25, GREEN, WHITE), (100, RED, GOLD), (115, GREEN, WHITE)]
    frames = []
    for t in range(N + EXTRA):
        f = Frame()
        for y in range(9, H):
            for x in range(W):
                mortar = (y - 9) % 4 == 3 or (x + (3 if ((y - 9) // 4) % 2 else 0)) % 8 == 0
                f.set(x, y, (60, 15, 8) if mortar else (130, 35, 20))
        f.rect(40, 12, 88, 31, (70, 70, 80))
        f.rect(44, 15, 84, 31, BLACK)
        f.rect(0, 5, W - 1, 6, (120, 60, 25))
        f.rect(0, 7, W - 1, 8, (80, 40, 15))
        for x in range(44, 85):
            p1, p2, m1, m2 = cols[x]
            edge = min(x - 44, 84 - x) / 20.0
            hgt = (5 + 9 * min(1, edge * 2.2)) * (0.65 + 0.2 * math.sin(TAU * m1 * t / N + p1) + 0.15 * math.sin(TAU * m2 * t / N + p2))
            for i in range(int(hgt)):
                fr_ = i / max(1, hgt)
                c = mix(WHITE, YELLOW, fr_ * 2.5) if fr_ < 0.35 else (mix(YELLOW, ORANGE, (fr_ - 0.35) / 0.35) if fr_ < 0.7 else mix(ORANGE, RED, (fr_ - 0.7) / 0.3))
                f.set(x, 28 - i, c)
        f.rect(47, 29, 81, 30, DBROWN)
        f.rect(52, 28, 76, 28, BROWN)
        for x in range(46, 83, 3):
            f.set(x, 31, scale(ORANGE, 0.4 + 0.6 * pulse(t, N, 3, x)))
        for x, y in garland:
            f.set(x, y, GREEN if x % 2 else MGREEN)
        for x, y, c, ph in lights:
            f.set(x, y, c if pulse(t, N, 2, ph) > 0.3 else scale(c, 0.3))
        for sx, c, cuff in stockings:
            f.rect(sx, 9, sx + 5, 10, cuff)
            f.rect(sx + 1, 11, sx + 4, 18, c)
            f.rect(sx + 1, 19, sx + 7, 21, c)
            f.rect(sx + 2, 22, sx + 6, 22, c)
            f.set(sx + 7, 19, scale(c, 0.6))
        for cx_ in (34, 94):
            f.rect(cx_, 1, cx_ + 1, 4, (245, 235, 210))
            fl = pulse(t, N, 5, cx_)
            f.set(cx_, 0, YELLOW if fl > 0.4 else ORANGE)
            f.set(cx_ + 1, 0, ORANGE if fl > 0.6 else BLACK)
        frames.append(f)
    return frames, 80


def village_scene():
    N = 48
    snow = make_snow(31, 30)
    stars = make_stars(8, 14, ymax=12)
    r = random.Random(14)
    houses = [(4, 16, 9, RED), (26, 14, 11, (40, 120, 200)), (46, 18, 8, (200, 140, 40)),
              (78, 14, 12, (150, 60, 160)), (98, 16, 9, (30, 150, 90)), (118, 12, 7, RED)]
    wins = []
    for hx, w, h, c in houses:
        top = 28 - h
        for wx in range(hx + 2, hx + w - 3, 5):
            wins.append((wx, top + 2, r.uniform(0, TAU), r.random() < 0.3))
    frames = []
    for t in range(N + EXTRA):
        f = Frame()
        draw_stars(f, stars, t, N)
        f.disc(66, 4, 3, (255, 245, 200))
        for hx, w, h, c in houses:
            top = 28 - h
            f.rect(hx, top, hx + w - 1, 27, c)
            f.rect(hx + w - 5, top - 6, hx + w - 4, top - 2, (110, 50, 40))
            for i in range(-1, w + 1):
                rh = min(i + 1, w - i) * 0.6
                for y in range(int(top - rh), top):
                    f.set(hx + i, y, SNOW if y <= top - rh + 1.2 else (90, 60, 60))
            f.rect(hx + w // 2 - 1, 24, hx + w // 2, 27, (70, 35, 15))
            for k in range(3):
                ph = (t / N + k / 3) % 1
                sx = hx + w - 4.5 + 3 * ph + math.sin(TAU * ph * 2) * 0.8
                sy = top - 7 - ph * 12
                f.set(sx, sy, scale((200, 200, 210), 0.8 * (1 - ph)))
        for wx, wy, ph, flick in wins:
            on = (pulse(t, N, 3, ph) > 0.25) if flick else True
            f.rect(wx, wy, wx + 1, wy + 1, YELLOW if on else scale(ORANGE, 0.5))
        for x in range(W):
            f.rect(x, 28, x, 31, SNOW if (x * 7) % 11 else ICE)
        tx = 68
        for y in range(14, 27):
            hw = (y - 14) * 0.35
            for x in range(int(tx - hw), int(tx + hw) + 1):
                f.set(x, y, GREEN)
        for i, (lx, ly) in enumerate([(68, 16), (67, 19), (70, 21), (66, 23), (71, 25), (69, 24)]):
            f.set(lx, ly, [RED, YELLOW, BLUE][(i + t // 8) % 3])
        f.set(tx, 13, YELLOW)
        draw_snow(f, snow, t, N, ground=28)
        frames.append(f)
    return frames, 80


def presents_scene():
    N = 48
    boxes = [(6, 18, 13, RED, GOLD), (28, 16, 11, (40, 110, 255), WHITE), (49, 20, 14, GREEN, RED),
             (75, 16, 12, (200, 50, 200), YELLOW), (97, 22, 14, GOLD, RED)]
    if W < 128:  # a narrow panel: three presents, no words
        boxes = [(3, 18, 13, RED, GOLD), (24, 16, 11, (40, 110, 255), WHITE), (44, 18, 14, GREEN, RED)]
    sparkle = make_stars(6, 18, ymax=12)
    frames = []
    for t in range(N + EXTRA):
        f = Frame()
        draw_stars(f, sparkle, t, N, base=(255, 230, 120))
        if W >= 128:
            f.text("HAPPY HOLIDAYS", 64 - text_w("HAPPY HOLIDAYS") // 2, 2,
                   lambda k, px, py: [RED, GREEN, GOLD][(k + t // 16) % 3])
        for i, (bx, w, h, c, rib) in enumerate(boxes):
            ph = (t / N * 2 - i / len(boxes)) % 1
            lift = max(0, math.sin(TAU * ph)) * 5 if ph < 0.5 else 0
            y1 = 31 - int(round(lift))
            y0 = y1 - h + 1
            if lift > 0.5:
                f.rect(bx + 2, 31, bx + w - 3, 31, (40, 40, 50))
            f.rect(bx, y0 + 3, bx + w - 1, y1, c)
            f.rect(bx - 1, y0 + 1, bx + w, y0 + 3, mix(c, WHITE, 0.25))
            mid = bx + w // 2
            f.rect(mid - 1, y0 + 1, mid, y1, rib)
            f.rect(bx - 1, y0 + 2, bx + w, y0 + 2, rib)
            f.sprite(["#..#", "####", ".##."] if True else [], {"#": rib}, mid - 2, y0 - 2)
        frames.append(f)
    return frames, 70


def hohoho_scene():
    N = 32
    frames = []
    msg = "HO HO HO"
    for t in range(N + EXTRA):
        f = Frame()
        for y in list(range(0, 4)) + list(range(28, 32)):
            for x in range(W):
                stripe = ((x + y + (t * 8 // N) * (1 if y < 4 else -1)) // 4) % 2
                f.set(x, y, RED if stripe else WHITE)
        x0 = 64 - text_w(msg, 2) // 2
        bounce = [round(1.5 * math.sin(TAU * (t / N) * 2 - k * 0.7)) for k in range(len(msg))]
        cx = x0
        for k, ch in enumerate(msg):
            g = FONT[ch]
            c = [RED, GREEN, GOLD][k // 3 % 3] if ch != " " else BLACK
            for j, row in enumerate(g):
                for i, b in enumerate(row):
                    if b == "#":
                        for sy in range(2):
                            for sx in range(2):
                                f.set(cx + i * 2 + sx, 9 + j * 2 + sy + bounce[k], c)
            cx += 12
        frames.append(f)
    return frames, 70


GINGER_A = ["...CCCCC...", "..CCCCCCC..", "..CWCCCWC..", "..CCCCCCC..", "..CCWWWCC..", "...CCCCC...",
            "CCCCCCCCCCC", "WCCCCRCCCCW", "...CCCCC...", "...CCGCC...", "...CCCCC...", "..CCCRCCC..",
            "..CCC.CCC..", ".CCC...CCC.", ".WCC...CCW."]
GINGER_B = ["W..CCCCC..W", "C.CCCCCCC.C", "CCCWCCCWCCC", ".CCCCCCCCC.", "..CCWWWCC..", "...CCCCC...",
            "...CCCCC...", "...CCRCC...", "...CCCCC...", "...CCGCC...", "...CCCCC...", "..CCCRCCC..",
            "..CCC.CCC..", ".CCC...CCC.", ".WCC...CCW."]


def gingerbread_scene():
    N = 32
    sprinkles = make_snow(41, 30, speeds=(1,))
    cols = [RED, GREEN, YELLOW, MAGENTA, CYAN, WHITE]
    frames = []
    for t in range(N + EXTRA):
        f = Frame()
        for i, (x0, y0, k, amp, ph, dim) in enumerate(sprinkles):
            y = (y0 + t * H / N) % H
            f.set(x0, y, cols[i % len(cols)])
            f.set(x0 + 1, y + 1, scale(cols[i % len(cols)], 0.6))
        for i, x in enumerate((12, 42, 75, 106)):
            beat = (t // 4 + i) % 2
            hop = 1 if beat else 0
            pal = {"C": (190, 100, 40), "W": WHITE, "R": RED, "G": GREEN}
            f.sprite(GINGER_B if beat else GINGER_A, pal, x, 16 - hop + (i % 2), flip=bool(i % 2))
        frames.append(f)
    return frames, 90


def reindeer_scene():
    N = 48
    snow = make_snow(51, 22)
    frames = []
    cx = 64 if W >= 128 else W // 2  # a narrow panel: the face alone, no words
    for t in range(N + EXTRA):
        f = Frame()
        draw_snow(f, snow, t, N)
        for side in (-1, 1):
            base = (cx + side * 5, 9)
            f.line(*base, cx + side * 13, 0, (170, 120, 60))
            f.line(cx + side * 8, 5, cx + side * 6, 0, (170, 120, 60))
            f.line(cx + side * 11, 2, cx + side * 15, 2, (170, 120, 60))
            f.line(cx + side * 10, 3, cx + side * 9, -1, (170, 120, 60))
            for y in range(9, 14):
                for x in range(cx + side * 9 - 3, cx + side * 9 + 4):
                    if ((x - cx - side * 10) / 3.5) ** 2 + ((y - 11) / 1.8) ** 2 <= 1:
                        f.set(x, y, BROWN)
            f.set(cx + side * 10, 11, (255, 150, 170))
        for y in range(6, 32):
            for x in range(cx - 10, cx + 11):
                if ((x - cx) / 8.5) ** 2 + ((y - 17) / 10.5) ** 2 <= 1:
                    f.set(x, y, BROWN if x < cx + 5 else (125, 60, 15))
        for y in range(20, 32):
            for x in range(cx - 7, cx + 8):
                if ((x - cx) / 6.2) ** 2 + ((y - 25) / 4.5) ** 2 <= 1:
                    f.set(x, y, TAN)
        f.set(cx - 2, 29, (90, 40, 20))
        f.set(cx + 2, 29, (90, 40, 20))
        f.rect(cx - 1, 30, cx + 1, 30, (90, 40, 20))
        blink = t % (N // 2) in (0, 1)
        for ex in (cx - 4, cx + 4):
            if blink:
                f.rect(ex - 1, 15, ex + 1, 15, (60, 25, 5))
            else:
                f.rect(ex - 1, 14, ex + 1, 16, WHITE)
                f.set(ex, 15, BLACK)
                f.set(ex + (0 if ex < cx else 0), 14, BLACK)
        glow = pulse(t, N, 2)
        for y in range(18, 28):
            for x in range(cx - 6, cx + 7):
                d = math.hypot(x - cx, (y - 23) * 1.2)
                if d <= 2.6:
                    f.set(x, y, mix(RED, (255, 90, 90), glow))
                elif d <= 4.5 + glow * 1.2:
                    f.add(x, y, RED, 0.25 + 0.3 * glow)
        f.set(cx - 1, 22, (255, 200, 200))
        if W >= 128:
            f.text("OH", 22, 12, GOLD)
            f.text("DEER", 106 - text_w("DEER") // 2, 12, GOLD)
        frames.append(f)
    return frames, 80


def aurora_scene():
    N = 64
    stars = make_stars(61, 30, ymax=20)
    snow = make_snow(62, 14, speeds=(1,))
    r = random.Random(63)
    pines = sorted([(r.randrange(0, W), r.randint(8, 15)) for _ in range(20)])
    frames = []
    for t in range(N + EXTRA):
        f = Frame()
        draw_stars(f, stars, t, N, base=(200, 200, 255))
        for x in range(W):
            for band, (amp, base_y, col, m, k) in enumerate([(4, 8, (20, 255, 120), 1, 2), (3, 12, (0, 200, 220), 2, 3),
                                                            (3, 5, (170, 60, 255), 1, 1)]):
                cy = base_y + amp * math.sin(TAU * (k * x / W - m * t / N)) + 1.5 * math.sin(TAU * (3 * x / W + t / N))
                inten = 0.5 + 0.5 * math.sin(TAU * (2 * x / W + m * t / N) + band)
                for y in range(int(cy) - 3, int(cy) + 4):
                    d = abs(y - cy)
                    a = max(0, 1 - d / 3.5) * inten * 0.85
                    if a > 0.05:
                        f.add(x, y, col, a)
        for px, ph in pines:
            top = H - ph
            for y in range(top, H):
                hw = (y - top) * 0.38
                for x in range(int(px - hw), int(px + hw) + 1):
                    f.set(x, y, (10, 60, 25) if (y - top) % 3 else SNOW)
        draw_snow(f, snow, t, N)
        for x in range(W):
            f.set(x, 31, SNOW)
        frames.append(f)
    return frames, 70


def xmas_tree(f, cx, top, bottom, t, N, seed):
    """A decorated tree: tiers, tinsel, twinkling lights and a pulsing star."""
    r = random.Random(seed)
    h = bottom - top
    pts = []
    for y in range(top + 2, bottom - 1):
        k = (y - top) / h
        tier = ((y - top) * 3 // h)
        hw = 1 + k * h * 0.42 - (((y - top) % (h // 3 + 1)) < 2 and tier > 0) * 1.5
        for x in range(int(cx - hw), int(cx + hw) + 1):
            pts.append((x, y, abs(x - cx) >= hw - 1))
    for x, y, edge in pts:
        v = r.random()
        f.set(x, y, DGREEN if v < 0.18 else (MGREEN if edge or v < 0.4 else GREEN))
        if (x - cx + 2 * y) % 9 == 0:
            f.set(x, y, (210, 150, 0))
    inner = [(x, y) for x, y, e in pts if not e]
    rl = random.Random(seed + 1)
    for x, y in rl.sample(inner, min(len(inner) // 6, 30)):
        c = rl.choice([RED, BLUE, YELLOW, MAGENTA, CYAN, WHITE])
        ph = rl.uniform(0, TAU)
        f.set(x, y, c if pulse(t, N, 2, ph) > 0.35 else scale(c, 0.3))
    f.rect(cx - 1, bottom - 1, cx + 1, bottom, BROWN)
    sb = pulse(t, N, 2)
    f.sprite(["..#..", ".###.", "#####", ".#.#."], {"#": mix(GOLD, YELLOW, sb)}, cx - 2, top - 1)
    f.set(cx, top, mix(YELLOW, WHITE, sb))


def fairy_lights(f, x0, x1, y, sag, span, t, N, seed, wire=(45, 70, 45)):
    r = random.Random(seed)
    cols = [RED, GOLD, BLUE, GREEN, MAGENTA, CYAN]
    for x in range(x0, x1 + 1):
        f.set(x, y + sag * math.sin(math.pi * ((x - x0) % span) / span), wire)
    for i, x in enumerate(range(x0 + span // 2, x1 + 1, span // 2)):
        yy = y + sag * math.sin(math.pi * ((x - x0) % span) / span) + 1
        c = cols[i % len(cols)]
        on = pulse(t, N, 2, r.uniform(0, TAU)) > 0.3
        f.set(x, yy, c if on else scale(c, 0.3))
        if on:
            glow(f, x, yy, 2.2, c, 0.35)


def stocking(f, sx, top, c, cuff):
    f.rect(sx, top, sx + 4, top + 1, cuff)
    f.rect(sx + 1, top + 2, sx + 3, top + 6, c)
    f.rect(sx + 1, top + 7, sx + 5, top + 8, c)
    f.set(sx + 5, top + 7, scale(c, 0.6))


def present(f, x, y1, w, h, c, rib):
    y0 = y1 - h + 1
    f.rect(x, y0, x + w - 1, y1, c)
    f.rect(x, y0, x + w - 1, y0, mix(c, WHITE, 0.3))
    m = x + w // 2
    f.rect(m, y0, m, y1, rib)
    f.rect(x, y0 + h // 2, x + w - 1, y0 + h // 2, rib)
    f.set(m - 1, y0 - 1, rib)
    f.set(m + 1, y0 - 1, rib)


def snowman(f, x, ground, t, N):
    """The waving snowman from snowman_scene, standing on `ground` with its centre at x."""
    for cy, rad in ((ground - 6, 6), (ground - 15, 4.4), (ground - 21.5, 3.2)):
        for y in range(int(cy - rad - 1), int(cy + rad + 2)):
            for xx in range(int(x - rad - 1), int(x + rad + 2)):
                d = math.hypot(xx - x, y - cy)
                if d <= rad:
                    f.set(xx, y, (175, 195, 230) if (xx - x) + (y - cy) > rad * 0.9 else WHITE)
    hy = ground - 25
    f.rect(x - 4, hy, x + 4, hy, (40, 40, 60))
    f.rect(x - 2, hy - 3, x + 2, hy - 1, (40, 40, 60))
    f.rect(x - 2, hy - 1, x + 2, hy - 1, RED)
    f.set(x - 1, ground - 23, BLACK)
    f.set(x + 2, ground - 23, BLACK)
    f.rect(x + 1, ground - 21, x + 3, ground - 21, ORANGE)
    f.rect(x - 4, ground - 19, x + 4, ground - 19, RED)
    f.rect(x + 2, ground - 18, x + 3, ground - 14, RED)
    for by in (ground - 16, ground - 13, ground - 8, ground - 5):
        f.set(x, by, (40, 40, 60))
    f.line(x - 4, ground - 15, x - 10, ground - 18, BROWN)
    a = math.radians(-35 + 40 * math.sin(TAU * 2 * t / N))
    ex, ey = x + 4 + 7 * math.cos(a), ground - 15 + 7 * math.sin(a)
    f.line(x + 4, ground - 15, ex, ey, BROWN)
    f.line(ex, ey, ex + 2 * math.cos(a - 0.9), ey + 2 * math.sin(a - 0.9), BROWN)


def lounge_scene():
    N = 48
    bg = Frame()
    for y in range(0, 25):
        for x in range(W):
            c = (72, 12, 20) if (x // 3) % 2 else (56, 8, 14)
            if (x + 2 * y) % 12 == 0 and (x // 3) % 2:
                c = (95, 62, 12)
            bg.set(x, y, c)
    for y in range(25, H):
        for x in range(W):
            seam = (x + (7 if (y - 25) % 2 else 0)) % 16 == 0
            bg.set(x, y, (70, 34, 12) if seam else ((105, 55, 22) if (y - 25) % 2 else (92, 47, 18)))
    bg.rect(0, 24, W - 1, 24, (140, 80, 35))
    # window, with night outside
    wx0, wx1, wy0, wy1 = 50, 77, 3, 19
    vgrad(bg, wy0, wy1, [(8, 12, 45), (30, 25, 70), (45, 40, 85)], wx0, wx1)
    for x in range(wx0, wx1 + 1):
        for y in range(wy1 - 3 + (1 if math.sin(x / 4) > 0 else 0), wy1 + 1):
            bg.set(x, y, (170, 185, 220))
    for (px, top) in ((54, 11), (59, 13), (73, 10)):
        pine(bg, px, top, wy1 - 1, (20, 90, 40), (12, 65, 30), snow=(150, 170, 210), slope=0.35)
    bg.disc(70, 6, 2.6, (250, 240, 190))
    bg.rect(wx0 - 1, wy0 - 1, wx1 + 1, wy0 - 1, (210, 200, 180))
    bg.rect(wx0 - 1, wy0 - 1, wx0 - 1, wy1 + 1, (210, 200, 180))
    bg.rect(wx1 + 1, wy0 - 1, wx1 + 1, wy1 + 1, (210, 200, 180))
    bg.rect(63, wy0, 64, wy1, (210, 200, 180))
    bg.rect(wx0, 11, wx1, 11, (210, 200, 180))
    bg.rect(wx0 - 3, wy1 + 1, wx1 + 3, wy1 + 2, (190, 175, 150))
    for side, x0 in ((-1, wx0 - 5), (1, wx1 + 1)):
        for x in range(x0, x0 + 5):
            for y in range(wy0 - 2, wy1 + 1 + (3 if (x == x0 + 2) else 2)):
                bg.set(x, y, (175, 25, 35) if (x - x0) % 2 == 0 else (125, 12, 22))
    bg.rect(wx0 - 6, wy0 - 3, wx1 + 6, wy0 - 3, GOLD)
    # fireplace
    bg.rect(4, 8, 38, 24, (115, 110, 120))
    for y in range(9, 25):
        for x in range(5, 38):
            if (y % 3 == 0) or ((x + (2 if (y // 3) % 2 else 0)) % 6 == 0):
                bg.set(x, y, (85, 80, 92))
    bg.rect(10, 13, 32, 24, BLACK)
    bg.rect(2, 7, 40, 8, (150, 80, 30))
    bg.rect(13, 23, 29, 24, DBROWN)
    # rug in front of the tree
    for x in range(86, 124):
        bg.set(x, 30, (130, 25, 35) if x % 4 else GOLD)
        bg.set(x, 31, (130, 25, 35))
    frames = []
    snow = make_snow(71, 14, area=(wx0, wx1))
    garland = [(x, 1 + (1 if (x // 3) % 2 else 0)) for x in range(0, W)]
    gl = random.Random(72)
    glights = [(x, y, gl.choice([RED, YELLOW, BLUE, MAGENTA, GREEN]), gl.uniform(0, TAU)) for (x, y) in garland[2::7]]
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for x0, y0, k, amp, ph, dim in snow:
            y = wy0 + (y0 + t * k * 16 / N) % 16
            x = x0 + amp * math.sin(TAU * t / N + ph)
            if wx0 <= round(x) <= wx1 and f.get(int(round(x)), int(round(y))) not in ((210, 200, 180),):
                f.set(x, y, (150, 165, 195) if dim else SNOW)
        fire(f, 11, 31, 22, 7, t, N, 5)
        fl = pulse(t, N, 3)
        glow(f, 21, 27, 16, ORANGE, 0.22 + 0.1 * fl, sy=0.35)
        glow(f, 21, 17, 22, ORANGE, 0.08 + 0.05 * fl)
        for x in range(12, 31, 3):
            f.set(x, 24, scale(ORANGE, 0.4 + 0.6 * pulse(t, N, 3, x)))
        for sx, c, cuff in ((8, RED, WHITE), (20, GREEN, WHITE), (31, RED, GOLD)):
            stocking(f, sx, 9, c, cuff)
        candle(f, 4, 4, 6, t, N, 1.0)
        candle(f, 37, 4, 6, t, N, 2.5)
        xmas_tree(f, 104, 3, 27, t, N, 8)
        present(f, 88, 29, 7, 5, RED, GOLD)
        present(f, 96, 29, 5, 4, BLUE, WHITE)
        present(f, 111, 29, 6, 6, GREEN, RED)
        present(f, 118, 29, 6, 4, (200, 50, 200), YELLOW)
        for x, y in garland:
            f.set(x, y, GREEN if x % 2 else MGREEN)
        for x, y, c, ph in glights:
            f.set(x, y, c if pulse(t, N, 2, ph) > 0.3 else scale(c, 0.3))
        frames.append(f)
    return frames, 80


def flyover_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, H - 1, [(6, 10, 46), (22, 18, 66), (48, 26, 80)])
    stars = make_stars(81, 30, ymax=20)
    r = random.Random(82)
    far = [22 + 2.5 * math.sin(x / 13 + 1) + 1.5 * math.sin(x / 5) for x in range(W)]
    near = [27 + 1.5 * math.sin(x / 9) for x in range(W)]
    for x in range(W):
        for y in range(int(far[x]), H):
            bg.set(x, y, (55, 62, 110))
    houses = []
    x = 2
    while x < W - 8:
        w = r.randint(9, 13)
        h = r.randint(5, 7)
        houses.append((x, w, h, r.choice([(130, 40, 45), (60, 95, 140), (140, 100, 45), (100, 55, 120)]), r.uniform(0, TAU)))
        x += w + r.randint(4, 9)
    for hx, w, h, c, _ in houses:
        base = int(near[min(W - 1, hx + w // 2)]) + 1
        top = base - h
        bg.rect(hx, top, hx + w - 1, base, c)
        for i in range(-1, w + 1):
            rh = min(i + 1, w - i) * 0.55
            for y in range(int(top - rh), top):
                bg.set(hx + i, y, SNOW if y <= top - rh + 1.2 else (80, 55, 60))
        bg.rect(hx + w - 4, top - 5, hx + w - 3, top - 2, (100, 50, 40))
    for x in range(W):
        for y in range(int(near[x]) + 2, H):
            bg.set(x, y, SNOW if (x * 7 + y) % 13 else ICE)
    L = 3 * 14 + 18
    trail_r = random.Random(83)
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for x in range(W):
            for band, (amp, base_y, col, m, k) in enumerate([(3, 7, (20, 255, 120), 1, 2), (2, 10, (170, 60, 255), 1, 1)]):
                cy = base_y + amp * math.sin(TAU * (k * x / W - m * t / N)) + math.sin(TAU * (3 * x / W + t / N))
                inten = 0.5 + 0.5 * math.sin(TAU * (2 * x / W + m * t / N) + band)
                for y in range(int(cy) - 3, int(cy) + 4):
                    a = max(0, 1 - abs(y - cy) / 3.5) * inten * 0.4
                    if a > 0.05:
                        f.add(x, y, col, a)
        draw_stars(f, stars, t, N)
        for y in range(1, 12):
            for x in range(104, 117):
                d1 = math.hypot(x - 110, y - 6)
                if d1 <= 4.6 and math.hypot(x - 112.2, y - 4.8) > 4.1:
                    f.set(x, y, (255, 240, 180))
        glow(f, 109, 6, 9, (255, 240, 180), 0.12)
        # a shooting star once per loop
        ss = t - 60
        if 0 <= ss < 8:
            for k in range(5):
                f.set(20 + ss * 4 - k, 2 + ss * 1.2 - k * 0.3, scale(WHITE, 1 - k / 5))
        for hx, w, h, c, ph in houses:
            base = int(near[min(W - 1, hx + w // 2)]) + 1
            top = base - h
            for wx in range(hx + 2, hx + w - 2, 4):
                on = pulse(t, N, 2, ph + wx) > 0.15
                f.rect(wx, top + 2, wx + 1, top + 3, YELLOW if on else scale(ORANGE, 0.6))
            for k in range(3):
                p = (t / N * 2 + k / 3) % 1
                f.set(hx + w - 3.5 + 3 * p, top - 6 - p * 8, scale((190, 190, 210), 0.7 * (1 - p)))
        gx = -L - 6 + (t / N) * (W + L + 34)

        def bob(tt):
            return 7 + 3.5 * math.sin(TAU * 2 * tt / N)
        for i in range(1, 16):
            tt = t - i * 0.8
            if trail_r.random() < 0.85:
                f.set(-L - 6 + (tt / N) * (W + L + 34) + 2, bob(tt) + 10 + math.sin(i * 1.7) * 1.2,
                      scale(mix(WHITE, GOLD, i / 8), 1 - i / 17))
        gx = int(round(gx))
        y = int(round(bob(t)))
        legs = REINDEER_A if (t // 3) % 2 == 0 else REINDEER_B
        f.sprite(SLEIGH, {"R": RED, "W": WHITE, "P": PEACH, "k": BLACK, "S": BROWN, "K": BLACK, "G": GOLD}, gx, y - 1)
        for i in range(3):
            rx = gx + 18 + i * 14
            ry = y + 1 - (i % 2)
            f.sprite(legs if i % 2 == 0 else (REINDEER_B if legs is REINDEER_A else REINDEER_A),
                     {"B": BROWN, "b": (110, 60, 20), "k": BLACK, "W": WHITE}, rx, ry)
            if i == 2:
                f.set(rx + 13, ry + 3, RED)
                glow(f, rx + 13, ry + 3, 2.5, RED, 0.4)
        f.line(gx + 14, y + 5, gx + 18 + 2 * 14 + 10, y + 5, GOLD)
        frames.append(f)
    return frames, 60


def door_scene():
    N = 48
    bg = Frame()
    for y in range(3, 29):
        for x in range(W):
            mortar = (y - 3) % 3 == 2 or (x + (3 if ((y - 3) // 3) % 2 else 0)) % 7 == 0
            bg.set(x, y, (58, 26, 22) if mortar else (100, 34, 24))
    bg.rect(0, 0, W - 1, 2, (50, 45, 70))
    bg.rect(0, 0, W - 1, 0, SNOW)
    # windows with a warm room behind
    for x0, x1 in ((8, 34), (94, 120)):
        bg.rect(x0 - 1, 6, x1 + 1, 21, (215, 205, 185))
        vgrad(bg, 7, 20, [(150, 95, 35), (200, 135, 50)], x0, x1)
        bg.rect((x0 + x1) // 2, 7, (x0 + x1) // 2, 20, (215, 205, 185))
        bg.rect(x0, 13, x1, 13, (215, 205, 185))
        bg.rect(x0 - 2, 22, x1 + 2, 22, (190, 180, 160))
        bg.rect(x0 - 2, 22, x1 + 2, 22, SNOW)
    # door
    bg.rect(52, 5, 75, 28, (215, 205, 185))
    bg.rect(54, 9, 73, 28, (20, 105, 55))
    for px0, py0, px1, py1 in ((56, 11, 62, 18), (65, 11, 71, 18), (56, 21, 62, 27), (65, 21, 71, 27)):
        bg.rect(px0, py0, px1, py1, (15, 80, 42))
        bg.rect(px0, py0, px1, py0, (35, 130, 70))
    bg.rect(54, 6, 73, 8, (200, 150, 60))
    for x in range(55, 73, 3):
        bg.set(x, 7, (230, 200, 120))
    bg.rect(70, 19, 71, 20, GOLD)
    # steps and snow
    bg.rect(50, 29, 77, 29, (150, 150, 160))
    bg.rect(48, 30, 79, 31, (120, 120, 130))
    for x in range(W):
        for y in range(29 + (1 if math.sin(x / 5) > 0.2 else 0), H):
            if not (48 <= x <= 79):
                bg.set(x, y, SNOW if (x * 5 + y) % 11 else ICE)
    snow = make_snow(91, 26)
    rr = random.Random(92)
    tree_l = [(x, y) for y in range(10, 20) for x in range(21 - (y - 10) // 2, 22 + (y - 10) // 2)]
    tlights = [(x, y, rr.choice([RED, BLUE, MAGENTA, WHITE]), rr.uniform(0, TAU)) for (x, y) in rr.sample(tree_l, 9)]
    frames = []
    cx, cy = 64, 16
    ring = [(x, y) for y in range(8, 25) for x in range(55, 74) if 3.6 <= math.hypot(x - cx, y - cy) <= 6.6]
    tex = {p: rr.random() for p in ring}
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        # tree in the left window, a candle in the right
        for x, y in tree_l:
            f.set(x, y, (15, 90, 35))
        f.rect(21, 20, 21, 20, BROWN)
        f.set(21, 9, YELLOW)
        for x, y, c, ph in tlights:
            f.set(x, y, c if pulse(t, N, 2, ph) > 0.35 else scale(c, 0.4))
        sb = pulse(t, N, 2)
        f.line(107, 7, 107, 9, (120, 90, 40))
        f.sprite(["..#..", ".###.", "#####", ".###.", ".#.#."], {"#": mix(WHITE, YELLOW, sb)}, 105, 10)
        for bx, by, c in ((99, 11, RED), (114, 10, BLUE), (102, 16, GREEN), (113, 16, MAGENTA)):
            f.line(bx, 7, bx, by - 1, (120, 90, 40))
            f.rect(bx, by, bx + 1, by + 1, c)
        # wreath
        for p in ring:
            f.set(*p, DGREEN if tex[p] < 0.25 else (MGREEN if tex[p] < 0.6 else GREEN))
        for a in (0.4, 1.5, 2.6, 3.7, 4.8, 5.8):
            f.set(cx + 5 * math.cos(a), cy + 5 * math.sin(a), RED)
        for i in range(10):
            a = i * TAU / 10
            ph = i * 1.3
            if pulse(t, N, 2, ph) > 0.4:
                f.set(cx + 6 * math.cos(a), cy + 6 * math.sin(a), mix(GOLD, WHITE, pulse(t, N, 2, ph)))
        f.sprite(["RR.RR", "RRKRR", ".R.R.", "R...R"], {"R": RED, "K": DRED}, cx - 2, cy + 5)
        # lanterns
        for lx in (44, 83):
            f.rect(lx - 1, 9, lx + 1, 9, (40, 40, 50))
            f.rect(lx - 2, 10, lx + 2, 16, (40, 40, 50))
            fl = pulse(t, N, 4, lx)
            f.rect(lx - 1, 11, lx + 1, 15, mix(ORANGE, YELLOW, fl))
            f.set(lx, 13, mix(YELLOW, WHITE, fl))
            f.rect(lx - 2, 17, lx + 2, 17, (40, 40, 50))
            glow(f, lx, 13, 9, ORANGE, 0.28 + 0.1 * fl)
        # potted pines with lights
        for px in (40, 87):
            pine(f, px, 17, 27, GREEN, MGREEN, snow=None, slope=0.38)
            f.rect(px - 3, 26, px + 3, 28, (160, 70, 40))
            for k, (dx, dy) in enumerate(((-1, 20), (1, 22), (-2, 24), (2, 25), (0, 18))):
                c = [RED, GOLD, BLUE][(k + t // 8) % 3]
                f.set(px + dx, dy, c)
        fairy_lights(f, 0, W - 1, 3, 1.5, 16, t, N, 93)
        draw_snow(f, snow, t, N, ground=30)
        frames.append(f)
    return frames, 80


def dusk_scene():
    N = 48
    bg = Frame()
    vgrad(bg, 0, 24, [(8, 12, 58), (40, 26, 92), (110, 50, 95), (190, 85, 60)])
    stars = make_stars(101, 16, ymax=8)
    hills = [17 + 2.5 * math.sin(x / 11 + 2) + 1.2 * math.sin(x / 4) for x in range(W)]
    for x in range(W):
        for y in range(int(hills[x]), 25):
            bg.set(x, y, (60, 45, 100))
    r = random.Random(102)
    for _ in range(26):
        px = r.randrange(0, W)
        pine(bg, px, r.randint(14, 18), 25, (25, 70, 50), (18, 55, 42), snow=(90, 85, 140), slope=0.3)
    for px, top in ((60, 9), (70, 12), (118, 8), (126, 11), (48, 13)):
        pine(bg, px, top, 26, (30, 120, 55), (20, 90, 42), snow=(200, 200, 235), slope=0.42)
    for x in range(W):
        for y in range(25 + (1 if math.sin(x / 6) > 0.4 else 0), H):
            bg.set(x, y, (205, 200, 240) if (x * 3 + y) % 10 else (160, 150, 215))
    snow = make_snow(103, 30)
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N)
        # lamp post
        lx = 92
        f.rect(lx, 7, lx, 28, (70, 70, 85))
        f.rect(lx - 1, 27, lx + 1, 28, (70, 70, 85))
        f.rect(lx - 2, 4, lx + 2, 4, (70, 70, 85))
        f.rect(lx - 1, 5, lx + 1, 7, (255, 220, 120))
        f.set(lx, 6, WHITE)
        f.rect(lx - 1, 3, lx + 1, 3, (70, 70, 85))
        for y in range(8, 28):
            hw = (y - 7) * 0.55
            for x in range(int(lx - hw), int(lx + hw) + 1):
                f.add(x, y, (255, 210, 120), 0.22 * (1 - (y - 8) / 22) * (1 - abs(x - lx) / (hw + 1)))
        glow(f, lx, 6, 5, (255, 220, 120), 0.45)
        for x in range(lx - 11, lx + 12):
            f.add(x, 25, (255, 220, 150), 0.35 * (1 - abs(x - lx) / 12))
        snowman(f, 28, 30, t, N)
        for x0, y0, k, amp, ph, dim in snow:
            y = (y0 + t * k * 26 / N) % 26
            x = x0 + amp * math.sin(TAU * t / N + ph)
            inlight = abs(x - lx) < (y - 7) * 0.55 + 1 and y > 7
            f.set(x, y, (255, 245, 210) if inlight else ((150, 165, 195) if dim else SNOW))
        frames.append(f)
    return frames, 80


def window_scene():
    N = 96
    wx0, wx1, wy1 = 22, 105, 25
    bg = Frame()
    for y in range(H):
        for x in range(W):
            bg.set(x, y, (16, 62, 34) if (x // 3) % 2 else (12, 50, 28))
    vgrad(bg, 0, wy1, [(6, 10, 46), (24, 20, 70), (52, 40, 96)], wx0, wx1)
    hills = [18 + 2 * math.sin(x / 9) + math.sin(x / 3.5) for x in range(W)]
    for x in range(wx0, wx1 + 1):
        for y in range(int(hills[x]), wy1 + 1):
            bg.set(x, y, (175, 190, 225) if (x + y) % 7 else (140, 160, 210))
    r = random.Random(111)
    for _ in range(9):
        px = r.randrange(wx0 + 2, wx1 - 2)
        pine(bg, px, r.randint(10, 15), int(hills[px]) + 1, (20, 95, 45), (14, 70, 34), snow=(160, 180, 225), slope=0.35)
    cottage = (34, 13)
    bg.rect(cottage[0], 17, cottage[0] + 7, 21, (120, 60, 40))
    for i in range(-1, 9):
        rh = min(i + 1, 8 - i) * 0.6
        for y in range(int(17 - rh), 17):
            bg.set(cottage[0] + i, y, SNOW)
    view = copy_frame(bg)  # the outdoor view, before the frame and curtains go over it
    fr = (215, 205, 185)
    bg.rect(wx0 - 1, 0, wx0 - 1, wy1, fr)
    bg.rect(wx1 + 1, 0, wx1 + 1, wy1, fr)
    bg.rect(63, 0, 64, wy1, fr)
    bg.rect(wx0, 12, wx1, 12, fr)
    bg.rect(wx0 - 4, wy1 + 1, wx1 + 4, wy1 + 3, (160, 105, 55))
    bg.rect(wx0 - 4, wy1 + 1, wx1 + 4, wy1 + 1, (200, 140, 75))
    for x0 in (wx0 - 9, wx1 - 3):
        for x in range(x0, x0 + 13):
            fold = (x - x0) % 3
            for y in range(0, wy1 + 1 + (1 if fold == 1 else 0)):
                bg.set(x, y, (180, 25, 38) if fold == 1 else ((140, 15, 28) if fold == 0 else (110, 10, 22)))
        bg.rect(x0 + 2, 14, x0 + 10, 15, GOLD)
    bg.rect(0, 0, W - 1, 0, (110, 70, 30))
    # the panes: where the view still shows. The sleigh and snow are only drawn there, so they
    # pass behind the window bars and the curtains.
    glass = [bg.p[k] == view.p[k] and wx0 <= k % W <= wx1 for k in range(W * H)]

    def pane(x, y):
        xi, yi = int(round(x)), int(round(y))
        return 0 <= xi < W and 0 <= yi < H and glass[yi * W + xi]
    snow = make_snow(112, 34, area=(wx0, wx1 + 1))
    holly = [(46, 25), (47, 24), (48, 25), (47, 25)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        mx, my = 84, 6
        glow(f, mx, my, 10, (255, 240, 190), 0.18)
        f.disc(mx, my, 4.2, (255, 245, 200))
        f.set(mx - 1, my - 1, (225, 215, 175))
        f.set(mx + 1, my + 2, (225, 215, 175))
        # the cottage window flickers
        f.rect(cottage[0] + 2, 18, cottage[0] + 3, 19, YELLOW if pulse(t, N, 3) > 0.2 else ORANGE)
        for k in range(3):
            p = (t / N * 2 + k / 3) % 1
            f.set(cottage[0] + 6 + 2 * p, 12 - p * 9, scale((190, 190, 210), 0.7 * (1 - p)))
        # sleigh silhouette across the moon, right to left, once per loop
        sx = wx1 + 17 - (t / N) * (wx1 - wx0 + 34)
        sy = 5 + 1.5 * math.sin(TAU * 2 * t / N)
        sil = (20, 14, 30)
        sprites = [(0, ["..#...", "#.##..", "#####.", ".####.", "#....#"]),
                   (7, [".#.#", "..##", "####", "#.#."]), (12, [".#.#", "..##", "####", "#.#."])]
        for dx, rows in sprites:
            for j, row in enumerate(rows):
                for i, ch in enumerate(row[::-1]):
                    if ch == "#":
                        px, py = int(round(sx)) - dx - i, int(round(sy)) + j
                        if pane(px, py):
                            f.set(px, py, sil if math.hypot(px - mx, py - my) <= 4.5 else (170, 150, 90))
        for i in range(1, 10):
            tx_ = sx + 2 + i * 1.5
            ty_ = sy + 4 + math.sin(i * 1.7) * 0.8
            if pane(tx_, ty_):
                f.set(tx_, ty_, scale(GOLD, 1 - i / 10))
        for x0, y0, k, amp, ph, dim in snow:
            y = (y0 + t * k * 2 * 26 / N) % 26
            x = x0 + amp * math.sin(TAU * 2 * t / N + ph)
            xi = int(round(x))
            if pane(x, y) and y < hills[xi]:
                f.set(x, y, (150, 165, 195) if dim else SNOW)
        candle(f, 30, 21, 25, t, N, 0.3)
        candle(f, 97, 20, 25, t, N, 2.1, wax=(235, 60, 60))
        for p in holly:
            f.set(*p, GREEN)
        f.set(47, 23, RED)
        f.set(48, 23, RED)
        # a mug of cocoa
        f.rect(74, 22, 78, 25, (230, 230, 235))
        f.set(79, 23, (230, 230, 235))
        f.rect(75, 22, 77, 22, (120, 70, 40))
        for k in range(2):
            p = (t / N * 4 + k / 2) % 1
            f.set(76 + math.sin(TAU * p) * 0.8, 21 - p * 4, scale((200, 200, 210), 0.6 * (1 - p)))
        frames.append(f)
    return frames, 60


SANTA_PAL = {"R": RED, "W": WHITE, "P": PEACH, "K": (95, 70, 55), "G": GOLD, "k": BLACK}  # boots/belt: dark leather, so they show against a night sky
SANTA_A = ["..RRRW", ".RRRR.", ".PPkP.", ".WWWW.", "RRWWRR", "RRRRRR", "RKGKKR", ".RRRR.", ".R..R.", ".K..KK"]
SANTA_B = SANTA_A[:8] + ["..RR..", "..KKK."]
SURF_SANTA = ["...RRW.", "..RRRR.", "..PPkP.", "..WWWW.", "RRRWWRR", "..RRRR.", "..KGKK.", "..RRRR.", "..R..R.", "..K..K."]


# ---- Aussie Christmas: Santa surfing past a decorated palm

def aussie_scene():
    """Back to front: sky and sun, sea and whitecaps, Santa's wave, then the beach as a layer in
    front of him (sand, sandcastle, cool box, umbrella, palm), then the gulls."""
    N = 96
    bg = Frame()
    vgrad(bg, 0, 15, [(40, 110, 215), (120, 180, 235)])
    glow(bg, 58, 5, 9, (255, 240, 170), 0.55)
    bg.disc(58, 5, 3.5, (255, 245, 180))
    vgrad(bg, 15, 25, [(25, 110, 190), (35, 140, 190)])
    beach = layer()
    for x in range(W):
        for y in range(int(25 + 0.8 * math.sin(x / 6)), H):
            beach.set(x, y, (215, 185, 125) if (x * 5 + y * 3) % 9 else (190, 160, 105))
    # sandcastle wearing a Santa hat
    beach.rect(18, 22, 31, 27, (200, 165, 100))
    for cx in (18, 22, 26, 30):
        beach.set(cx, 21, (200, 165, 100))
    beach.rect(21, 17, 28, 21, (180, 145, 85))
    beach.rect(24, 19, 25, 21, (120, 90, 50))
    for i in range(5):
        beach.rect(22 + i // 2, 12 + i, 27 - i // 3, 12 + i, RED)
    beach.rect(21, 16, 28, 16, WHITE)
    beach.set(27, 11, WHITE)
    # a cool box
    beach.rect(40, 23, 48, 28, (40, 110, 230))
    beach.rect(40, 23, 48, 23, WHITE)
    beach.rect(43, 22, 45, 22, WHITE)
    # beach umbrella, planted in the sand
    beach.line(84, 28, 81, 16, (210, 210, 210))
    for i in range(5):
        y = 12 + i
        hw = 2 + i * 2
        for x in range(82 - hw, 82 + hw + 1):
            beach.set(x, y, RED if ((x - 82) // 3) % 2 == 0 else WHITE)
    beach.set(82, 11, RED)
    # palm: a thick ringed trunk leaning left, coconuts
    trunk = [(116 - 7 * (u ** 1.4), 29 - 17 * u) for u in (i / 26 for i in range(27))]
    for i, (x, y) in enumerate(trunk):
        ring = int(29 - y) % 3 == 0
        beach.set(x, y, (120, 80, 40) if ring else (165, 115, 60))
        beach.set(x + 1, y, (100, 65, 30) if ring else (140, 95, 50))
    topx, topy = round(trunk[-1][0]), round(trunk[-1][1])
    lights = [(round(trunk[i][0]) + (0 if (i // 3) % 2 else 1), round(trunk[i][1])) for i in range(2, 24, 3)]
    cols = [RED, GOLD, BLUE, GREEN, MAGENTA, CYAN]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        sx = round(wrap(-20 + t * (W + 40) / N, W + 40, -20))
        for k in range(14):
            x = (k * 23 + 7 - t * W * 2 / N) % W
            y = 17 + (k * 5) % 7
            for i in range(3):
                f.set(x + i, y, (190, 220, 245))
        for x in range(sx - 14, sx + 10):
            hump = 6 * math.exp(-((x - sx) / 7) ** 2)
            top = 21 - hump
            for y in range(int(top), 25):
                f.set(x, y, (25, 120, 195) if y > top + 1 else (60, 170, 220))
            if x > sx and hump > 1.5:
                f.set(x, top, WHITE)
        for i in range(1, 14):
            f.add(sx - 6 - i, 21 + math.sin(i * 1.9 + TAU * 8 * t / N) * 0.6, WHITE, 0.9 * (1 - i / 14))
        sy = 5 + round(math.sin(TAU * 4 * t / N))
        f.rect(sx - 5, sy + 10, sx + 5, sy + 10, (255, 200, 40))
        f.set(sx + 6, sy + 9, (255, 200, 40))
        f.sprite(SURF_SANTA, SANTA_PAL, sx - 3, sy)
        stamp(f, beach)
        for i, (lx, ly) in enumerate(lights):
            f.set(lx, ly, cols[(i + t // 8) % len(cols)])
        # fronds fan out both ways, rising first, then drooping, with leaflets hanging under them
        for i, (dirx, up, ln) in enumerate(((-1, 0.75, 11), (-1, 0.25, 10), (-0.45, 1.0, 6), (0.45, 1.0, 6), (1, 0.75, 11), (1, 0.25, 9))):
            sway = 0.12 * math.sin(TAU * 2 * t / N + i)
            for s_ in range(1, ln + 1):
                x = topx + (dirx + sway) * s_
                y = topy - up * s_ + 0.085 * s_ * s_
                f.set(x, y, (45, 170, 60))
                if s_ > 2 and s_ % 2 == 1:
                    f.set(x, y + 1, (30, 130, 50))
                    f.set(x - (dirx > 0) + (dirx < 0), y + 2, (20, 100, 40))
        f.set(topx - 1, topy + 1, (110, 70, 30))
        f.set(topx + 1, topy + 1, (110, 70, 30))
        f.set(topx, topy - 2, YELLOW if pulse(t, N, 4) > 0.3 else GOLD)
        for k, (x0, y0) in enumerate(((10, 4), (18, 7))):
            gx = round(wrap(x0 + W + 20 - t * (W + 20) / N, W + 20, -10))
            bird(f, gx, y0, math.sin(TAU * 8 * t / N + k) > 0, (240, 240, 240))
        frames.append(f)
    return frames, 70


# ---- Santa down the chimney

def chimney_scene():
    N = 80
    bg = Frame()
    vgrad(bg, 0, 19, [(6, 8, 38), (20, 22, 66)])
    sky = copy_frame(bg)
    stars = make_stars(201, 24, ymax=16)
    bg.disc(20, 6, 4, (240, 240, 210))
    glow(bg, 20, 6, 9, (200, 200, 255), 0.25)
    for x in range(W):
        for y in range(20, H):
            bg.set(x, y, (110, 40, 40) if (y - 20) % 3 else (80, 28, 30))
            if (y - 20) % 3 and (x + (y // 3) * 3) % 6 == 0:
                bg.set(x, y, (80, 28, 30))
        bg.set(x, 19, SNOW)
        bg.set(x, 20, SNOW if (x * 7) % 5 else (170, 180, 220))
    stars = sky_stars(stars, bg, sky)
    snow = make_snow(202, 26)
    cx0, cx1 = 72, 81

    rim = 11  # top of the chimney's snowy rim

    def chimney(f):
        f.rect(cx0, rim + 2, cx1, 19, (150, 60, 45))
        for y in range(rim + 2, 20):
            if (y - rim - 2) % 3 == 2:
                f.rect(cx0, y, cx1, y, (95, 45, 35))
            else:
                for x in range(cx0 + ((y // 3) % 2) * 2, cx1 + 1, 4):
                    f.set(x, y, (95, 45, 35))
        f.rect(cx0 - 1, rim + 1, cx1 + 1, rim + 1, SNOW)
        f.rect(cx0 - 1, rim, cx1 + 1, rim, (190, 200, 235))

    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N)
        draw_snow(f, snow, t, N, ground=19)
        bx, by = 74, rim - 4          # where the boots stick out of the chimney
        if t < 28:                       # walks along the roof
            spr = SANTA_A if (t // 2) % 2 == 0 else SANTA_B
            f.sprite(spr, SANTA_PAL, -8 + t * 68 / 28, 9 + (t // 2) % 2)
        elif t < 35:                     # hops up until he is right above the opening
            u = (t - 28) / 6
            f.sprite(SANTA_A, SANTA_PAL, 60 + 14 * smooth(u), 9 - 9 * math.sin(math.pi / 2 * min(1, u)))
        elif t < 40:                     # flips and dives straight down, head first
            u = (t - 35) / 5
            f.sprite(SANTA_A[::-1], SANTA_PAL, bx, round(u * (by - 1)))
        elif t < 62:                     # stuck: boots wiggle, then he slips in
            sink = 0 if t < 56 else (t - 56) * 1.2
            wig = (t // 2) % 2
            yb = by + round(sink)
            for i, lx in enumerate((bx, bx + 4)):
                up = wig if i == 0 else 1 - wig
                boot = (95, 70, 55)
                f.rect(lx, yb + 3 - up, lx + 1, yb + 6, RED)
                f.rect(lx, yb + 2 - up, lx + 1, yb + 2 - up, WHITE)  # fur cuff
                f.rect(lx - (1 if i == 0 else 0), yb + 1 - up, lx + 1 + (1 if i == 1 else 0), yb + 1 - up, boot)
                f.rect(lx, yb - up, lx + 1, yb - up, boot)
            f.rect(bx - 1, yb + 6, bx + 6, yb + 6, WHITE)
        chimney(f)
        if 60 <= t < 76:                 # a puff of soot
            u = (t - 60) / 16
            for k in range(9):
                a = TAU * k / 9
                rad = 1 + u * 5
                px = 76.5 + math.cos(a) * rad * 0.8 + u * 3
                py = rim - 2 - u * 7 + math.sin(a) * rad * 0.5
                for dx, dy in ((0, 0), (1, 0), (0, 1)):
                    f.add(px + dx, py + dy, (90, 90, 100), 0.85 * (1 - u))
        fairy_lights(f, 0, W - 1, 29, 1.5, 16, t, N, 203)
        frames.append(f)
    return frames, 80


# ---- Snow globe

def snowglobe_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 31, [(25, 18, 45), (40, 25, 55)])
    for bx, by, c in ((14, 8, RED), (30, 20, GOLD), (100, 6, GREEN), (116, 18, BLUE), (22, 28, MAGENTA), (108, 28, GOLD)):
        glow(bg, bx, by, 5, c, 0.35)
    bg.rect(0, 29, W - 1, 31, (70, 40, 30))
    gx0, gy, R = 64, 13, 12
    r = random.Random(211)
    settled = [(r.uniform(gx0 - 9, gx0 + 9), r.choice((19, 20)), r.uniform(0, TAU), r.uniform(2, 10), r.choice((1, -1))) for _ in range(40)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        dx = round(2 * math.sin(TAU * 3 * t / 12)) if t < 12 else 0
        cx = gx0 + dx
        # base
        for y in range(25, 30):
            hw = 9 + (y - 25)
            f.rect(cx - hw, y, cx + hw, y, (120, 70, 35) if y != 27 else GOLD)
        # inside the glass
        for y in range(gy - R, gy + R + 1):
            for x in range(cx - R, cx + R + 1):
                d = math.hypot(x - cx, y - gy)
                if d <= R:
                    f.set(x, y, (28, 40, 90) if y < 20 else (200, 205, 235))
        # tiny house and tree
        hx = cx - 7
        f.rect(hx, 15, hx + 7, 19, (190, 40, 40))
        for i in range(5):
            f.rect(hx - 1 + i, 14 - i, hx + 8 - i, 14 - i, SNOW)
        f.rect(hx + 2, 16, hx + 3, 17, (255, 210, 90))
        f.rect(hx + 5, 17, hx + 6, 19, (90, 50, 30))
        pine(f, cx + 5, 9, 20, (40, 170, 60), (25, 120, 45), slope=0.4)
        f.set(cx + 5, 8, YELLOW)
        # snow: stirred up by the shake, swirls, then settles
        if t < 12:
            e = smooth(t / 12)
        else:
            e = max(0.0, 1 - (t - 12) / 72) ** 2
        for sx, sy, a0, rr, d in settled:
            ang = a0 + d * TAU * 1.5 * t / N
            wx, wy = cx + rr * math.cos(ang), gy - 2 + rr * math.sin(ang) * 0.8
            x, y = (sx + dx) + (wx - sx - dx) * e, sy + (wy - sy) * e
            if math.hypot(x - cx, y - gy) < R - 0.5:
                f.set(x, y, WHITE)
        # glass rim and highlight
        for i in range(90):
            a = TAU * i / 90
            x, y = cx + math.cos(a) * R, gy + math.sin(a) * R
            if y < 25:
                f.add(x, y, (170, 200, 255), 0.45)
        for i in range(10):
            a = math.radians(200 + i * 6)
            f.add(cx + math.cos(a) * (R - 2), gy + math.sin(a) * (R - 2), WHITE, 0.6)
        frames.append(f)
    return frames, 70


# ---- Christmas cracker

CROWN = ["Y...Y...Y", "YY.YYY.YY", "YYYYYYYYY", "yyyyyyyyy"]


def cracker_half(f, x0, side, torn):
    """One half, from its middle edge at x0 outwards (side -1 = left): starred red body, gold
    tie, green end with a glitter band, frilled gold edge. Shaded top to bottom."""
    x0 = round(x0)
    shade_r = {11: (255, 130, 130), 12: (235, 60, 65), 18: (160, 10, 20), 19: (120, 5, 15)}
    shade_g = {11: (110, 220, 130), 12: (50, 170, 80), 18: (15, 95, 40), 19: (10, 70, 30)}
    for i in range(31):
        x = x0 + side * i
        if i < 16:
            for y in range(11, 20):
                if torn and i < 2 and (y * 3 + i) % 4 == 0:
                    continue
                f.set(x, y, shade_r.get(y, (210, 25, 35)))
            if i % 6 == 3 or i % 6 == 0:
                sy = 14 if i % 6 == 3 else 17
                f.set(x, sy, (255, 215, 60))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    f.set(x + dx, sy + dy, (200, 140, 20))
        elif i < 19:
            for y in range(14, 17):
                f.set(x, y, (255, 200, 40) if y == 14 else (210, 150, 20))
            if i == 17:
                for y in (12, 13, 17, 18):
                    f.set(x, y, (230, 170, 30))
        elif i < 29:
            for y in range(11, 20):
                f.set(x, y, shade_g.get(y, (30, 140, 60)))
            if i % 2:
                f.set(x, 15, (255, 230, 120))
        else:
            for y in range(10, 21):
                if (y + i) % 2 == 0 or 11 <= y <= 19:
                    f.set(x, y, (255, 205, 50) if y % 2 else (220, 160, 25))


def cracker_hand(f, xc, side):
    """A fist round the cracker's end at xc, with its sleeve running off the screen."""
    if side < 0:
        jumper, band, dots = (30, 120, 55), WHITE, RED
    else:
        jumper, band, dots = (185, 30, 40), WHITE, (40, 160, 70)
    for k in range(4, 70):
        x = xc + side * k
        for y in range(9, 22):
            c = jumper
            if k < 6:
                c = (240, 240, 245) if y % 2 else (200, 200, 215)
            elif 13 <= y <= 15 and ((x + y) % 4 == 0 or y == 14):
                c = band
            elif y == 18 and x % 4 == 0:
                c = dots
            f.set(x, y, c)
    for x in range(xc - 3, xc + 4):
        for y in range(10, 21):
            c = (255, 190, 150)
            if (x - xc) * side >= 2 or y >= 19:
                c = (220, 150, 110)
            if y in (12, 14, 16, 18) and (x - xc) * side >= 0:
                c = (200, 125, 90)
            f.set(x, y, c)
    for x in range(xc - 2, xc + 3):
        if (x - xc) * side <= 1:
            f.set(x, 9, (255, 210, 175))


def cracker_scene():
    N = 64
    bg = Frame()
    vgrad(bg, 0, 22, [(48, 20, 40), (34, 14, 30)])
    for bx, by, c in ((10, 5, GOLD), (40, 3, RED), (88, 4, GREEN), (118, 6, GOLD), (64, 2, MAGENTA)):
        glow(bg, bx, by, 4.5, c, 0.3)
    for x in range(W):
        bg.set(x, 23, (235, 235, 240) if x % 2 else (190, 190, 200))
        for y in range(24, H):
            bg.set(x, y, (125, 22, 30) if (x + 2 * y) % 8 else (175, 140, 40))
        if x % 4 == 1:
            bg.set(x, 24, (235, 235, 240))
    r = random.Random(221)
    confetti = [(r.uniform(-1.3, 1.3), r.uniform(-1.7, -0.3), r.choice([RED, GOLD, CYAN, GREEN, MAGENTA, WHITE])) for _ in range(36)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        if t < 22:
            pull = 3 * smooth((t - 4) / 16)
            jit = (1 if (t // 2) % 2 else -1) if 14 <= t < 22 else 0
            lx, rx = 64 - pull + jit, 64 + pull + jit
            cracker_half(f, lx, -1, False)
            cracker_half(f, rx, 1, False)
            hh = 4.5 * (1 - pull / 4.5)
            for x in range(round(lx), round(rx) + 1):
                for y in range(int(15 - hh), int(15 + hh) + 1):
                    f.set(x, y, (225, 60, 65) if y < 15 else (190, 20, 30))
            cracker_hand(f, round(lx) - 24, -1)
            cracker_hand(f, round(rx) + 24, 1)
        else:
            u = (t - 22) / 6
            d = 3 + 11 * smooth(u) + 3 * math.sin(math.pi * min(1.0, (t - 22) / 5))
            for side in (-1, 1):
                xo = round(64 + side * d)
                cracker_half(f, xo, side, True)
                cracker_hand(f, xo + side * 24, side)
            # paper crown pops up and floats down onto the table
            ct = t - 22
            if ct < 8:
                cy = 15 - 13 * math.sin(math.pi / 2 * ct / 8)
            else:
                cy = min(20.0, 2 + (ct - 8) * 0.75)
            cxr = 64 + (round(2 * math.sin(TAU * ct / 12)) if 8 <= ct and cy < 20 else 0)
            f.sprite(CROWN, {"Y": (255, 215, 60), "y": (210, 160, 30)}, cxr - 4, round(cy))
            # the joke slip and a little toy drop on the cloth
            jy = min(22.0, 15 + 0.03 * ct * ct)
            jx = round(64 - min(ct, 12) * 0.9)
            f.rect(jx - 2, round(jy), jx + 2, round(jy) + 1, (240, 240, 235))
            f.rect(jx - 1, round(jy), jx + 1, round(jy), (150, 150, 160))
            ty = min(21.0, 15 + 0.05 * ct * ct)
            bounce = 1 if 21 <= 15 + 0.05 * ct * ct < 23 else 0
            tx = round(64 + min(ct, 14) * 0.8)
            f.rect(tx, round(ty) - bounce, tx + 2, round(ty) + 1 - bounce, (40, 120, 255))
            f.set(tx + 1, round(ty) - 1 - bounce, YELLOW)
            for vx, vy, c in confetti:
                x = 64 + vx * ct * 1.6
                y = min(23.0, 15 + vy * ct * 1.6 + 0.05 * ct * ct)
                f.set(x, y, c)
            if ct < 5:
                k = 1 - ct / 5
                for i in range(12):
                    a = TAU * i / 12
                    for s_ in range(2, int(4 + 11 * (1 - k)) + 1):
                        f.add(64 + math.cos(a) * s_, 15 + math.sin(a) * s_ * 0.7, (255, 250, 200), k)
            if ct < 14:
                f.text("BANG!", 64 - text_w("BANG!") // 2, 1,
                       lambda k_, px, py: (255, 230, 60) if (k_ + ct // 2) % 2 else (255, 130, 20))
            if ct < 2:
                f.p = [mix(c, WHITE, 0.5 - ct * 0.2) for c in f.p]
            if ct < 6:
                dx = 1 if ct % 2 else -1
                f.p = [f.p[y * W + x - dx] if 0 <= x - dx < W else bg.p[y * W + x] for y in range(H) for x in range(W)]
        g = min(1.0, t / 4, (N - t) / 6)
        if g < 1:
            f.p = [scale(c, g) for c in f.p]
        frames.append(f)
    return frames, 70


# ---- The lights switching on

def lightsup_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 27, [(20, 22, 75), (60, 45, 105), (130, 75, 100)])
    sky = copy_frame(bg)
    stars = make_stars(231, 14, ymax=8)
    for x in range(W):
        for y in range(27, H):
            bg.set(x, y, (150, 155, 200) if (x * 3 + y) % 8 else (120, 125, 175))
    bg.rect(36, 15, 92, 27, (52, 46, 72))
    for y in range(4, 16):
        hw = (y - 4) * 32 / 11
        for x in range(int(64 - hw), int(64 + hw) + 1):
            bg.set(x, y, (42, 36, 58))
    for i in range(33):
        bg.set(32 + i, 15 - i / 32 * 11, (150, 150, 195))
        bg.set(96 - i, 15 - i / 32 * 11, (150, 150, 195))
    bg.rect(80, 3, 84, 9, (70, 45, 45))
    bg.rect(61, 20, 66, 27, (90, 55, 40))
    for wx in (42, 79):
        bg.rect(wx, 18, wx + 7, 23, (220, 170, 90))
        bg.rect(wx + 3, 18, wx + 4, 23, (80, 60, 50))
        bg.rect(wx, 20, wx + 7, 20, (80, 60, 50))
    pine(bg, 14, 8, 28, (30, 110, 50), (22, 85, 40), slope=0.42)
    pine(bg, 113, 10, 28, (30, 110, 50), (22, 85, 40), slope=0.42)
    for bxx in (28, 100):
        bg.disc(bxx, 26, 3, (35, 90, 45))
    stars = sky_stars(stars, bg, sky)
    strands = []
    strands.append([(round(33 + i), round(15 - i / 32 * 11)) for i in range(0, 32, 3)])
    strands.append([(round(95 - i), round(15 - i / 32 * 11)) for i in range(0, 32, 3)])
    strands.append([(x, 16) for x in range(37, 92, 3)])
    strands.append([(60, y) for y in range(20, 28, 2)] + [(x, 19) for x in range(61, 67, 2)] + [(67, y) for y in range(20, 28, 2)])
    strands.append([(x, 17) for x in range(41, 50, 2)] + [(x, 17) for x in range(78, 87, 2)])
    for tx_, top in ((14, 8), (113, 10)):
        pts = []
        for i in range(14):
            y = top + 3 + i * 1.25
            hw = (y - top) * 0.42
            pts.append((round(tx_ + hw * math.sin(i * 1.3)), round(y)))
        strands.append(pts)
    strands.append([(26, 24), (28, 23), (30, 24), (98, 24), (100, 23), (102, 24)])
    cols = [RED, GOLD, BLUE, GREEN, MAGENTA, CYAN]
    snow = make_snow(232, 18)
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N)
        n = 0
        for k, strand in enumerate(strands):
            on_at = 10 + k * 7
            on = on_at <= t < 88 and t != on_at + 1
            for i, (x, y) in enumerate(strand):
                c = cols[(n + i + (t // 6 if 66 <= t < 88 else 0)) % len(cols)]
                if on:
                    f.set(x, y, c)
                    glow(f, x, y, 1.8, c, 0.25)
                else:
                    f.set(x, y, scale(c, 0.15))
            n += len(strand)
        for tx_, top in ((14, 8), (113, 10)):
            lit = 10 + 7 * 7 <= t < 88
            f.sprite(["..#..", ".###.", "..#.."], {"#": YELLOW if lit else (60, 55, 30)}, tx_ - 2, top - 3)
            if lit:
                glow(f, tx_, top - 2, 3, YELLOW, 0.35)
        draw_snow(f, snow, t, N, ground=27)
        frames.append(f)
    return frames, 80


# ---- Elf workshop

def toy(f, kind, x, y1):
    if kind == 0:     # teddy
        f.disc(x + 3, y1 - 2, 2.5, (150, 95, 45))
        f.disc(x + 3, y1 - 6, 2, (150, 95, 45))
        f.set(x + 1, y1 - 8, (150, 95, 45)); f.set(x + 5, y1 - 8, (150, 95, 45))
        f.set(x + 2, y1 - 6, BLACK); f.set(x + 4, y1 - 6, BLACK)
        f.set(x + 3, y1 - 5, (220, 180, 140))
    elif kind == 1:   # ball
        f.disc(x + 3, y1 - 3, 3, RED)
        f.rect(x, y1 - 3, x + 6, y1 - 3, WHITE)
        f.set(x + 2, y1 - 5, (255, 160, 160))
    elif kind == 2:   # robot
        f.rect(x + 1, y1 - 4, x + 5, y1, (160, 165, 180))
        f.rect(x + 2, y1 - 7, x + 4, y1 - 5, (190, 195, 210))
        f.set(x + 2, y1 - 6, CYAN); f.set(x + 4, y1 - 6, CYAN)
        f.set(x + 3, y1 - 8, RED)
        f.set(x + 3, y1 - 2, GOLD)
    else:             # drum
        f.rect(x, y1 - 5, x + 6, y1, RED)
        f.rect(x, y1 - 5, x + 6, y1 - 5, WHITE)
        f.rect(x, y1, x + 6, y1, WHITE)
        for i in range(0, 7, 2):
            f.set(x + i, y1 - 3 + (i // 2) % 2, GOLD)


def workshop_scene():
    N = 64
    bg = Frame()
    for x in range(W):
        for y in range(0, 28):
            bg.set(x, y, (72, 45, 30) if x % 7 else (55, 34, 22))
    bg.rect(0, 28, W - 1, 31, (50, 35, 28))
    bg.rect(6, 4, 21, 14, (20, 25, 60))
    bg.rect(5, 3, 22, 3, (110, 75, 45)); bg.rect(5, 15, 22, 15, (110, 75, 45))
    bg.rect(13, 4, 14, 14, (110, 75, 45))
    bg.rect(26, 10, 48, 10, (120, 80, 45))
    toy(bg, 0, 27, 9); toy(bg, 2, 35, 9); toy(bg, 3, 42, 9)
    bg.rect(84, 10, 104, 10, (120, 80, 45))
    present(bg, 85, 9, 6, 5, (40, 110, 255), WHITE); present(bg, 93, 9, 5, 4, GREEN, RED); present(bg, 99, 9, 5, 6, GOLD, RED)
    win_snow = make_snow(241, 6, area=(6, 21), speeds=(1,))
    pres = [(RED, GOLD), (GREEN, RED), ((40, 110, 255), WHITE), ((170, 60, 200), YELLOW)]
    mx0, mx1 = 54, 74
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for x0, y0, k, amp, ph, dim in win_snow:
            y = 4 + (y0 + t * 10 / N) % 10
            x = x0 + amp * 0.5 * math.sin(TAU * t / N + ph)
            if 6 <= round(x) <= 21 and round(x) not in (13, 14):
                f.set(x, y, SNOW)
        fairy_lights(f, 0, W - 1, 0, 2, 16, t, N, 242)
        # belt and rollers
        f.rect(0, 23, 104, 24, (70, 70, 85))
        for x in range(0, 105):
            if (x - t * 2) % 8 == 0:
                f.set(x, 23, (110, 110, 125))
        for rx in range(3, 104, 10):
            f.disc(rx, 26, 1.5, (90, 90, 100))
            a = TAU * 4 * t / N
            f.set(rx + round(math.cos(a)), 26 + round(math.sin(a)), (40, 40, 50))
        # the sack's open mouth and back rim, behind anything dropping in
        sk = 110
        f.rect(sk - 5, 20, sk + 5, 21, (70, 12, 14))
        f.rect(sk - 5, 19, sk + 5, 19, (200, 150, 40))
        # items: toys in, presents out; each does one lap per loop
        # Every item is drawn wherever it is; the machine, drawn after, hides the ones inside it,
        # so they slide in and out of it. Each becomes a present at the machine's middle.
        for i in range(4):
            x = (i * 32 + t * 2) % 128 - 8
            if x + 3 < (mx0 + mx1) // 2:
                toy(f, i, x, 22)
            elif x <= 97:
                c, rib = pres[i]
                present(f, x, 22, 7, 6, c, rib)
            else:
                # tips off the belt, arcs over to line up with the sack's mouth, drops in
                c, rib = pres[i]
                s_ = x - 97
                px = round(97 + min(10, s_ * 0.9))
                y1 = 22 - round(2 * math.sin(math.pi * min(1, s_ / 8))) + round(0.06 * max(0, s_ - 6) ** 2)
                if y1 - 5 < 22:
                    present(f, px, y1, 7, 6, c, rib)
        # the sack's front, in front of whatever has dropped in
        f.disc(sk, 26, 5.5, (170, 40, 40))
        f.rect(sk - 5, 22, sk + 5, 22, (200, 150, 40))
        f.set(sk - 2, 25, (120, 25, 28)); f.set(sk + 1, 27, (120, 25, 28)); f.set(sk + 3, 24, (120, 25, 28))
        # the wrapping machine, with a press that stamps each toy
        f.rect(mx0, 6, mx1, 24, (160, 40, 45))
        f.rect(mx0, 6, mx1, 6, GOLD)
        f.rect(mx0 + 2, 14, mx1 - 2, 22, (40, 22, 24))
        phase = (t * 2 + 0) % 32
        press = max(0, 4 - abs(phase - 0) if phase < 16 else 4 - abs(phase - 32))
        f.rect(63, 7, 65, 13 + press, (180, 180, 195))
        for i, lx in enumerate(range(mx0 + 3, mx1 - 1, 4)):
            f.set(lx, 9, [RED, GREEN, YELLOW, CYAN][(i + t // 4) % 4])
        a = TAU * 4 * t / N
        for gx_, gy_, sgn in ((mx0 + 4, 12, 1), (mx1 - 4, 12, -1)):
            f.disc(gx_, gy_, 2, GOLD)
            f.set(gx_ + round(1.5 * math.cos(sgn * a)), gy_ + round(1.5 * math.sin(sgn * a)), (120, 80, 0))
        if phase in (30, 31, 0, 1):
            glow(f, 64, 4, 4, YELLOW, 0.6)
            f.set(64, 3, WHITE)
        # an elf cheers each present into the sack
        ex = 120
        cheer = phase < 8 and True
        f.rect(ex - 2, 20, ex + 2, 27, (30, 150, 60))
        f.rect(ex - 2, 24, ex + 2, 24, BROWN)
        f.disc(ex, 17, 2, PEACH)
        f.set(ex - 1, 17, BLACK); f.set(ex + 1, 17, BLACK)
        for i in range(4):
            f.rect(ex - 2 + i // 2, 14 - i, ex + 2 - i // 2, 14 - i, (30, 150, 60))
        f.set(ex + 2, 10, WHITE)
        f.set(ex - 3, 17, PEACH); f.set(ex + 3, 17, PEACH)
        arm = -2 if cheer else 1
        f.line(ex - 3, 21, ex - 5, 21 + arm, (30, 150, 60))
        f.line(ex + 3, 21, ex + 5, 21 + arm, (30, 150, 60))
        f.set(ex - 5, 20 + arm, PEACH); f.set(ex + 5, 20 + arm, PEACH)
        frames.append(f)
    return frames, 70


# ---- Christmas train through the snow

def xmastrain_scene():
    N = 96  # layers move 1, 2, 3 and 4 screen-widths per loop: ~19 to ~76 px a second
    sky = Frame()
    vgrad(sky, 0, 22, [(15, 18, 60), (55, 45, 110), (130, 90, 130)])
    stars = make_stars(251, 20, ymax=10)
    far = [ridge(x, 13, ((3, 1, 0.3), (2, 3, 1.1), (1, 7, 2.0))) for x in range(W)]
    mid = [ridge(x, 19, ((2, 2, 0.5), (1, 5, 2.2))) for x in range(W)]
    r = random.Random(252)
    trees = [(r.randrange(0, W), r.randint(6, 9)) for _ in range(8)]
    snow = [(r.uniform(0, W), r.uniform(0, H), r.choice((1, 2))) for _ in range(30)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(sky)
        draw_stars(f, stars, t, N)
        o1, o2, o3, o4 = (round(t * W * k / N) for k in (1, 2, 3, 4))
        for x in range(W):
            top = far[(x + o1) % W]
            for y in range(int(top), 23):
                f.set(x, y, (175, 180, 225) if y < top + 2 else (75, 75, 125))
            for y in range(int(mid[(x + o2) % W]), 27):
                f.set(x, y, (150, 155, 200) if (x + y) % 9 else (130, 135, 185))
        for x0, h in trees:
            x = (x0 - o3) % W
            for xx in (x, x - W):
                pine(f, xx, 26 - h, 27, (30, 110, 55), (22, 85, 45), snow=SNOW, slope=0.4)
        f.rect(0, 27, W - 1, 31, (200, 205, 235))
        for x in range(W):
            f.set(x, 27, (150, 140, 130))
            if (x + o4) % 4 == 0:
                f.set(x, 28, (110, 80, 60))
        dy = 1 if t % 8 < 2 else 0
        # flatcar with a lit tree and presents
        f.rect(8, 23 + dy, 27, 24 + dy, (90, 60, 40))
        xmas_tree(f, 14, 9 + dy, 22 + dy, t, N, 253)
        present(f, 20, 22 + dy, 5, 4, RED, GOLD)
        present(f, 25, 22 + dy, 3, 3, (40, 110, 255), WHITE)
        for c in range(2):
            cx = 30 + c * 22
            f.rect(cx, 17 + dy, cx + 19, 24 + dy, (30, 120, 60))
            f.rect(cx, 16 + dy, cx + 19, 16 + dy, (200, 40, 40))
            for wx in range(cx + 2, cx + 18, 4):
                f.rect(wx, 19 + dy, wx + 2, 21 + dy, (255, 225, 150))
            f.rect(cx + 20, 22 + dy, cx + 21, 22 + dy, (40, 40, 40))
            f.disc(cx + 10, 13 + dy, 1.5, (30, 150, 60))
            f.set(cx + 10, 13 + dy, (40, 20, 30))
            f.set(cx + 10, 15 + dy, RED)
        lx = 76
        body = (200, 40, 45)
        f.rect(lx, 15 + dy, lx + 9, 24 + dy, body)
        f.rect(lx - 1, 14 + dy, lx + 10, 14 + dy, (25, 25, 30))
        f.rect(lx + 2, 17 + dy, lx + 7, 19 + dy, (255, 225, 150))
        f.rect(lx + 10, 18 + dy, lx + 28, 24 + dy, body)
        f.rect(lx + 10, 21 + dy, lx + 28, 21 + dy, GOLD)
        f.rect(lx + 26, 18 + dy, lx + 28, 24 + dy, (25, 25, 30))
        f.disc(lx + 27, 20 + dy, 1.5, (30, 150, 60))
        f.set(lx + 27, 20 + dy, RED)
        f.rect(lx + 22, 14 + dy, lx + 24, 17 + dy, (25, 25, 30))
        f.rect(lx + 15, 16 + dy, lx + 17, 17 + dy, GOLD)
        f.set(lx + 29, 22 + dy, (255, 250, 210))
        glow(f, lx + 31, 22 + dy, 4, (255, 240, 180), 0.35)
        for wx in list(range(11, 26, 7)) + list(range(32, 70, 7)) + [lx + 4, lx + 13, lx + 19, lx + 25]:
            big = wx > lx
            rr = 2.2 if big else 1.6
            f.disc(wx, 25, rr, (40, 35, 35))
            a = TAU * 30 * t / N  # turns in step with the ground going by
            f.set(wx + round(math.cos(a) * (rr - 0.8)), 25 + round(math.sin(a) * (rr - 0.8)), GOLD)
        for k in range(5):
            p = (t * 2 / N + k / 5) % 1
            px, py = lx + 23 - p * 70, 12 + dy - p * 9 + 2 * math.sin(p * 9)
            rad = 1.2 + p * 3
            for yy in range(int(py - rad), int(py + rad) + 1):
                for xx in range(int(px - rad), int(px + rad) + 1):
                    if (xx - px) ** 2 + (yy - py) ** 2 <= rad * rad:
                        f.add(xx, yy, (235, 235, 245), 0.7 * (1 - p))
        for x0, y0, k in snow:
            y = (y0 + t * k * H / N) % H
            x = (x0 - t * W * 2 / N - y * 0.8) % W
            f.set(x, y, SNOW)
        frames.append(f)
    return frames, 70


# ---- a red-nosed reindeer leads the sleigh through the fog

def fog_scene():
    N = 64
    bg = Frame()
    vgrad(bg, 0, 31, [(10, 12, 40), (24, 26, 62), (30, 32, 66)])
    stars = make_stars(261, 18, ymax=14)
    L = 3 * 14 + 18
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N, base=(110, 115, 160))
        f.disc(104, 7, 3.5, (150, 150, 140))
        gx = round(-L - 12 + (t / N) * (W + L + 24))
        y = round(13 + 3 * math.sin(TAU * 2 * t / N))
        legs = REINDEER_A if (t // 3) % 2 == 0 else REINDEER_B
        f.sprite(SLEIGH, {"R": RED, "W": WHITE, "P": PEACH, "k": BLACK, "S": BROWN, "K": BLACK, "G": GOLD}, gx, y - 1)
        nose = None
        for i in range(3):
            rx = gx + 18 + i * 14
            ry = y + 1 - (i % 2)
            f.sprite(legs if i % 2 == 0 else (REINDEER_B if legs is REINDEER_A else REINDEER_A),
                     {"B": BROWN, "b": (110, 60, 20), "k": BLACK, "W": WHITE}, rx, ry)
            if i == 2:
                nose = (rx + 13, ry + 3)
        f.line(gx + 14, y + 5, gx + 18 + 2 * 14 + 10, y + 5, GOLD)
        # fog drifts over everything; only the nose shines through
        for x in range(W):
            for yy in range(H):
                n = (math.sin(TAU * 2 * (x + t * W / N) / W + yy * 0.35) + math.sin(TAU * 3 * (x + 2 * t * W / N) / W - yy * 0.2 + 1)
                     + 0.6 * math.sin(TAU * 5 * (x + t * W / N) / W + yy * 0.6 + 2))
                a = round((0.35 + 0.22 * n) * 6) / 6  # a few fog levels keep the GIF small
                if a > 0:
                    f.add(x, yy, (100, 105, 135), min(0.85, a))
        if nose:
            nb = 0.75 + 0.25 * pulse(t, N, 8)
            glow(f, nose[0], nose[1], 9 * nb, (255, 40, 30), 0.55)
            glow(f, nose[0], nose[1], 3, (255, 90, 70), 0.8)
            f.set(*nose, (255, 60, 50))
            f.set(nose[0] + 1, nose[1], (255, 120, 100))
        frames.append(f)
    return frames, 80


# ---- Flaming Christmas pudding

def pudding_scene():
    N = 64
    bg = Frame()
    vgrad(bg, 0, 26, [(50, 24, 30), (36, 18, 28)])
    bg.rect(0, 27, W - 1, 31, (85, 48, 28))
    for x in range(W):
        if x % 9 == 0:
            bg.rect(x, 28, x, 31, (70, 38, 22))
    for x in range(36, 93):
        u = (x - 64) / 28
        hw = 2.2 * math.sqrt(max(0, 1 - u * u))
        for y in range(int(26 - hw), int(26 + hw) + 1):
            bg.set(x, y, (220, 220, 232) if y >= 25 else (190, 190, 205))
    r = random.Random(271)
    for y in range(14, 26):
        for x in range(53, 76):
            if (x - 64) ** 2 + ((y - 25) * 1.05) ** 2 <= 110:
                bg.set(x, y, (95, 48, 25) if r.random() > 0.12 else (45, 22, 15))
    for x in range(55, 74):
        top = 25 - math.sqrt(max(0, 110 - (x - 64) ** 2)) / 1.05
        drip = 2 + (2 if x % 4 == 1 else 0) + (1 if x % 3 == 0 else 0)
        for y in range(int(top), int(top) + drip):
            bg.set(x, y, (240, 228, 180))
    for lx, ly in ((61, 13), (62, 12), (66, 13), (67, 12), (60, 14), (68, 14)):
        bg.set(lx, ly, (30, 150, 55))
    for bx in (63, 64, 65):
        bg.set(bx, 13 - (1 if bx == 64 else 0), RED)
    surface = {x: int(25 - math.sqrt(max(0, 110 - (x - 64) ** 2)) / 1.05) for x in range(54, 75)}
    rf = random.Random(272)
    tongues = {x: (rf.uniform(0, TAU), rf.choice((2, 3, 4)), rf.uniform(0.6, 1.2)) for x in surface}
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        fairy_lights(f, 0, W - 1, 1, 2, 16, t, N, 273)
        candle(f, 20, 17, 26, t, N, 0.4)
        candle(f, 106, 19, 26, t, N, 2.0, wax=(235, 60, 60))
        # the brandy jug pours
        if 0 <= t < 16:
            tilt = smooth(t / 4) - smooth((t - 12) / 4)
            jx, jy = 82, round(-9 + 12 * smooth(t / 4) - 12 * smooth((t - 12) / 4)) + round(2 * (1 - tilt))
            f.rect(jx, jy, jx + 5, jy + 5, (200, 200, 215))
            f.rect(jx + 6, jy + 1, jx + 6, jy + 3, (200, 200, 215))
            f.set(jx - 1, jy + round(1 - tilt), (200, 200, 215))
            if 4 <= t < 13:
                for i in range(10):
                    u = i / 9
                    sx = jx - 1 - u * 15
                    sy = jy + 1 + u * 8 + u * u * 2
                    if (i + t) % 3:
                        f.set(sx, sy, (210, 140, 40))
        # light it: blue flames dance over the pudding, then die down
        k = smooth((t - 14) / 4) * (1 - smooth((t - 46) / 10))
        if t == 14:
            glow(f, 64, 14, 10, (255, 250, 220), 0.7)
        if k > 0:
            glow(f, 64, 16, 16 * k, (60, 90, 255), 0.35)
            for x, top in surface.items():
                ph, m, a = tongues[x]
                h = k * a * (3 + 3 * pulse(t, N, m, ph))
                for i in range(int(h) + 1):
                    u = i / max(1.0, h)
                    c = mix((40, 70, 255), (170, 150, 255), u)
                    f.add(x, top - 1 - i, c, 0.85 * (1 - u * 0.6))
        frames.append(f)
    return frames, 80


SLEIGH_ROWS = [
    "..........hhh.......",
    "....y....hhhhh......",
    "...gyg..hhhhhh......",
    "..ggyggWWWWWWW......",
    ".BBBBB...PPPkP......",
    "BBBBBBB.wwPPPPP.....",
    "BBBBBBB.wwwwwwm.....",
    "BBBBBBBRwwwwwRRRWm..",
    "BBBBBBBRRwwwRRR.....",
]


def takeoff_sleigh(f, x, y, t):
    """Santa in a sleigh, facing right; (x, y) is the top-left; the runners are 19 rows down."""
    red, dred, gold = (205, 25, 30), (140, 15, 20), (240, 190, 50)
    pal = {"h": red, "y": (255, 215, 60), "g": (40, 170, 60), "W": (245, 245, 245), "P": (255, 190, 150),
           "k": (30, 20, 20), "w": (250, 250, 250), "m": (60, 120, 50), "R": red, "B": (160, 115, 65)}
    f.sprite(SLEIGH_ROWS, pal, x + 4, y + 1)
    tip = (t // 3) % 2                                               # the hat's tip flaps back
    f.set(x + 13, y + 1 + tip, red); f.set(x + 12, y + 2 + tip, red); f.set(x + 11, y + 2 + tip, (245, 245, 245))
    for i in range(1, 29):                                           # the sleigh body
        top = 4 if i <= 3 else 10 if i <= 21 else round(10 - (i - 21) * 0.7)
        bot = 15 if i <= 25 else 15 - (i - 25)
        for yy in range(top, bot + 1):
            f.set(x + i, y + yy, dred if yy == bot else red)
        f.set(x + i, y + top, gold)
    for (gx, gy) in ((8, 12), (9, 12), (10, 13), (11, 12), (10, 11), (18, 12), (19, 13), (20, 12)):  # gold scrolls
        f.set(x + gx, y + gy, gold)
    f.set(x + 29, y + 4, gold); f.set(x + 30, y + 5, gold); f.set(x + 29, y + 6, gold)  # the front curl
    for i in range(2, 29):                                           # runners and struts
        f.set(x + i, y + 19, (210, 210, 225))
    for sxx in (6, 14, 22):
        f.rect(x + sxx, y + 16, x + sxx, y + 18, (170, 170, 185))
    f.set(x + 29, y + 18, (210, 210, 225)); f.set(x + 30, y + 17, (210, 210, 225)); f.set(x + 30, y + 16, (210, 210, 225))


def takeoff_scene():
    N = 168
    gy = 29                                                          # the snow's surface
    bg = Frame()
    vgrad(bg, 0, gy, [(8, 10, 34), (24, 28, 62), (44, 48, 82)])
    sky = copy_frame(bg)
    glow(bg, 104, 10, 13, (230, 230, 210), 0.3)
    bg.disc(104, 10, 8, (238, 236, 212))
    for (cx, cy, rr) in ((101, 8, 1.5), (107, 12, 2), (103, 14, 1)):
        bg.disc(cx, cy, rr, (215, 212, 190))
    for x in range(W):                                               # snowy hills and a pine wood
        for y in range(int(ridge(x, 23, ((1.5, 2, 0.6), (0.8, 5, 2)))), gy):
            bg.set(x, y, (60, 66, 100))
    for px, top in ((8, 14), (16, 17), (30, 15), (118, 16), (124, 13)):
        pine(bg, px, top, gy, (25, 60, 40), (18, 45, 30), snow=(150, 160, 190))
    for x in range(W):
        for y in range(gy, H):
            bg.set(x, y, (175, 185, 215) if (x * 3 + y) % 9 else (150, 160, 195))
    stars = sky_stars(make_stars(901, 30, ymax=20), bg, sky)
    flakes = make_snow(902, 18)
    TRAVEL = 260                                                     # far enough that the sparkle trail has gone too

    def alt(x):                                                      # height above the snow at screen x
        return 0.0 if x < 50 else 42 * ((x - 50) / 72) ** 1.5

    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N)
        X = round(-26 + t * TRAVEL / N)                              # the lead reindeer's hip
        sleigh_x = X - 86
        # sparkles behind everything that has left the ground
        for k in range(1, 11):
            px = sleigh_x + 2 - k * 3
            if alt(px + 15) > 0 or alt(sleigh_x + 15) > 2:
                py = gy - round(alt(px + 15)) - 1 + (k % 3) - 1
                if (k * 7 + t) % 5 > 1:
                    f.add(px, py, (255, 230, 120) if k % 2 else (255, 255, 255), max(0.2, 0.9 - k * 0.05))
        # traces and reins: Santa's hands to the team
        hy = gy - round(alt(sleigh_x + 15)) - 19 + 8
        hands = (sleigh_x + 22, hy)
        prev = hands
        for k in (2, 1, 0):
            dx = X - 25 * k
            dy = gy - 11 - round(alt(dx + 6))
            f.line(prev[0], prev[1], dx + 8, dy - 1, (150, 40, 35))
            prev = (dx + 13, dy - 2)
        # the team, leader last so it's drawn over its traces
        for k in (2, 1, 0):
            dx = X - 25 * k
            a = alt(dx + 6)
            fly = min(1.0, a / 3)
            dy = gy - 11 - round(a)
            ph = TAU * 15 * t / N + k * 1.9
            feet = deer(f, dx, dy, ph, fly, t)
            if fly < 0.3:
                for fx, fy in feet:                                  # snow kicked up
                    if fy >= gy - 1:
                        for j in range(3):
                            f.add(fx - 2 - j, gy - 1 - (j % 2), (230, 235, 250), 0.6 - j * 0.15)
        sa = alt(sleigh_x + 15)
        sy = gy - 19 - round(sa)
        if sa < 1:                                                   # the runners throw up snow
            for j in range(5):
                f.add(sleigh_x - j, gy - 1 - ((j + t) % 3 == 0), (235, 240, 255), 0.6 - j * 0.1)
        takeoff_sleigh(f, sleigh_x, sy + (round(0.5 * math.sin(TAU * 15 * t / N)) if sa < 1 else 0), t)
        draw_snow(f, flakes, t, N)
        frames.append(f)
    return frames, 60


SCENES = [
    ("tree", "Christmas tree", "Twinkling lights, a pulsing star, presents and falling snow, with MERRY CHRISTMAS.", tree_scene),
    ("sleigh", "Santa's sleigh", "Three reindeer pull the sleigh across a starry sky over snowy rooftops, leaving a sparkle trail.", sleigh_scene),
    ("wreath", "Wreath and candles", "A wreath with berries, twinkling lights and a red bow, between two flickering candles.", wreath_scene),
    ("snowman", "Snowman", "A waving snowman in the snow beside a little pine wood, with LET IT SNOW.", snowman_scene),
    ("fireplace", "Fireplace", "A crackling fire, stockings on the mantel and a garland of lights.", fireplace_scene),
    ("village", "Snowy village", "Lit windows, smoking chimneys and a little tree, under falling snow.", village_scene),
    ("presents", "Bouncing presents", "Five wrapped presents hop in turn under HAPPY HOLIDAYS.", presents_scene),
    ("hohoho", "Ho ho ho", "Big bouncing HO HO HO between candy-cane stripes.", hohoho_scene),
    ("gingerbread", "Gingerbread dance", "Four gingerbread people dancing in a shower of sprinkles.", gingerbread_scene),
    ("reindeer", "Oh deer", "A reindeer face that blinks, with a glowing red nose.", reindeer_scene),
    ("aurora", "Northern lights", "Aurora ribbons ripple over a snowy pine forest.", aurora_scene),
    ("lounge", "Cosy lounge", "Fire and stockings, the decorated tree with presents, and snow falling past the window.", lounge_scene),
    ("flyover", "Sleigh over the village", "Santa's sleigh crosses a moonlit sky with faint northern lights, over a village on the hills.", flyover_scene),
    ("door", "Front door", "A wreath on the front door, glowing lanterns, fairy lights and lit windows, in the snow.", door_scene),
    ("dusk", "Snowman at dusk", "The waving snowman under a sunset sky, by a lamp post with snow falling through its light.", dusk_scene),
    ("view", "Window view", "Candles and cocoa on the sill; outside, snow, the moon and the sleigh flying past it.", window_scene),
    ("aussie", "Aussie Christmas", "Santa surfs a wave past a palm tree in fairy lights, a sandcastle in a Santa hat, a cool box and an umbrella.", aussie_scene),
    ("chimney", "Down the chimney", "Santa walks across a snowy roof, dives into the chimney, his boots wiggle, then a puff of soot.", chimney_scene),
    ("globe", "Snow globe", "A snow globe shakes, its snow swirls round a tiny house and tree, then settles.", snowglobe_scene),
    ("cracker", "Christmas cracker", "Two hands pull a cracker until it bangs, with confetti and a paper crown.", cracker_scene),
    ("lightsup", "Lights on", "A house at dusk lights up one strand at a time, twinkles, then switches off.", lightsup_scene),
    ("workshop", "Elf workshop", "Toys ride a conveyor through a wrapping machine and come out as presents, cheered into the sack by an elf.", workshop_scene),
    ("xmastrain", "Christmas train", "A red engine pulls lit carriages and a decorated tree through snowy hills and falling snow.", xmastrain_scene),
    ("fog", "Reindeer in the fog", "The sleigh flies through drifting fog, a glowing red nose leading the way.", fog_scene),
    ("pudding", "Christmas pudding", "Brandy is poured over the pudding and blue flames dance over it, by candlelight.", pudding_scene),
    ("takeoff", "Take-off", "A close-up of Santa's sleigh: the reindeer gallop across the snow in harness, bells jingling, then lift off one by one and climb past the moon.", takeoff_scene),
]


if __name__ == "__main__":
    render_main(SCENES, prefix="xmas_")
