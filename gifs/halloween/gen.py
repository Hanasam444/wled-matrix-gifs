"""Halloween GIFs for the 128x32 LED matrix: pumpkin patch, haunted house, graveyard ghost, a witch
across the moon. Same rules and drawing helpers as ../lib/pixels.py: every loop is seamless,
backgrounds stay dim, things are drawn back to front."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from pixels import *  # noqa: E402,F401,F403

EXTRA = 0  # the loop test sets 1: frame N must then equal frame 0
PANEL64 = {  # the 64x32 version: "native" (laid out by W) or where a 64-wide window of the 128 drawing starts
    "eyes": "native", "pumpkin": 33, "haunted": 46, "graveyard": 32, "witch": 32, "dance": 52, "shuffle": 32,
    "row": 40,
}

BAT_UP = ["#.....#", "##...##", ".#####.", "...#..."]
BAT_DN = ["...#...", ".#####.", "##...##", "#.....#"]
BAT_COL = (20, 12, 28)
GHOST = ["..###..", ".#####.", "##k#k##", "#######", "##kk###", "#######", "#######"]
GHOST_FEET = (["#.##.##", "#..#..#"], [".##.##.", "#..#..#"])


def bats(f, t, N, specs):
    for k, (x0, y0, laps) in enumerate(specs):
        x = round(wrap(x0 + W + 20 - t * laps * (W + 20) / N, W + 20, -10))
        y = y0 + round(2 * math.sin(TAU * 2 * t / N + k))
        f.sprite(BAT_UP if (t // 2 + k) % 2 else BAT_DN, {"#": BAT_COL}, x, y)


def ghost(f, x, y, t, alpha=0.8):
    rows = GHOST + GHOST_FEET[(t // 4) % 2]
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == "#":
                f.add(x + i, y + j, (235, 240, 255), alpha)
            elif ch == "k":
                f.set(x + i, y + j, (30, 20, 40))


def pumpkin(f, cx, cy, rx, ry):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                rib = int((x - cx + rx) / max(2, rx / 2.5)) % 2
                c = (235, 115, 20) if rib else (200, 85, 10)
                if x > cx + rx * 0.5 or y > cy + ry * 0.6:
                    c = scale(c, 0.8)
                f.set(x, y, c)
    sy = round(cy - ry)
    f.rect(round(cx) - 1, sy - 2, round(cx), sy, (60, 120, 40))
    f.set(round(cx) + 1, sy - 2, (60, 120, 40))


# ---------------------------------------------------------------- pumpkin patch

def pumpkin_scene():
    N = 48
    bg = Frame()
    vgrad(bg, 0, 24, [(18, 8, 42), (45, 20, 65), (70, 30, 70)])
    sky = copy_frame(bg)
    glow(bg, 104, 8, 12, (240, 220, 150), 0.3)
    bg.disc(104, 8, 6, (235, 225, 160))
    bg.set(102, 6, (200, 190, 130)); bg.set(106, 10, (200, 190, 130)); bg.set(105, 6, (210, 200, 140))
    for x in range(W):
        for y in range(int(ridge(x, 23, ((1, 3, 1), (0.6, 7, 0)))), H):
            bg.set(x, y, (32, 24, 22) if (x + y) % 5 else (40, 30, 26))
    for i in range(W):
        y = 27 + 1.5 * math.sin(i / 5)
        if i % 3:
            bg.set(i, y, (40, 90, 35))
    pumpkin(bg, 30, 27, 6, 4.5)
    pumpkin(bg, 46, 29, 3.5, 2.5)
    pumpkin(bg, 98, 27, 5, 4)
    stars = sky_stars(make_stars(501, 20, ymax=18), bg, sky)
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N, base=(200, 180, 255))
        bats(f, t, N, ((0, 5, 1), (30, 10, 1), (70, 3, 1)))
        flick = 0.55 + 0.25 * math.sin(TAU * 5 * t / N) + 0.2 * math.sin(TAU * 7 * t / N + 1)
        glow(f, 64, 22, 20, (255, 140, 30), 0.25 * flick, sy=0.6)
        pumpkin(f, 64, 21, 13, 8.5)
        face = mix((255, 120, 20), (255, 230, 90), flick)
        for (ex, ey) in ((58, 17), (70, 17)):
            for j in range(4):
                f.rect(ex - j // 2, ey + j, ex + j // 2 + (1 if j % 2 else 0), ey + j, face)
        f.rect(63, 21, 65, 21, face); f.set(64, 22, face)
        for x in range(55, 74):
            top = 24 if (x - 55) % 4 in (0, 1) else 25
            for y in range(top, 28 - (1 if x in (55, 73) else 0)):
                f.set(x, y, face)
        for x in (59, 66, 70):
            f.set(x, 24, (200, 85, 10))
        # little carved one on the right
        f.set(96, 26, face); f.set(100, 26, face); f.rect(96, 28, 100, 28, face)
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- haunted house

def haunted_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 31, [(12, 18, 38), (30, 40, 58), (45, 55, 62)])
    sky = copy_frame(bg)
    glow(bg, 110, 9, 12, (210, 220, 200), 0.3)
    bg.disc(110, 9, 6, (215, 222, 200))
    sky_moon = copy_frame(bg)
    for x in range(W):
        for y in range(int(ridge(x, 24, ((2, 1, 2.2), (1, 4, 0)))), H):
            bg.set(x, y, (14, 12, 22))
    house = (48, 40, 66)
    hx0, hx1 = 62, 98
    for y in range(11, 26):
        lean = (25 - y) * 0.12
        bg.rect(round(hx0 + lean), y, round(hx1 + lean), y, house)
    for i in range(10):
        bg.rect(round(hx0 - 1 + i * 1.5 + 1.5), 10 - i, round(hx1 + 2 - i * 1.5 + 1.5), 10 - i, (38, 30, 54))
    bg.rect(66, 2, 72, 24, house)
    for i in range(6):
        bg.rect(69 - i // 2 - 1, i - 4, 69 + i // 2 + 1, i - 4, (38, 30, 54))
    wins = [(68, 8, 0.0), (68, 15, 2.0), (78, 14, 1.0), (88, 14, 3.0), (78, 20, 4.0), (92, 20, 5.0)]
    bg.rect(84, 19, 87, 25, (45, 30, 25))
    # dead tree
    tc = (26, 18, 26)
    bg.rect(20, 10, 22, 26, tc)
    for (x0, y0, x1, y1) in ((21, 14, 12, 6), (21, 12, 30, 4), (16, 9, 13, 2), (27, 6, 33, 7), (21, 18, 9, 15)):
        bg.line(x0, y0, x1, y1, tc)
    stars = sky_stars(make_stars(511, 24, ymax=18), bg, sky)
    is_sky = [bg.p[i] == sky_moon.p[i] for i in range(W * H)]
    r = random.Random(512)
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N, base=(190, 200, 230))
        fl = t - 60
        flash = {0: 0.55, 1: 0.15, 2: 0.4, 3: 0.1}.get(fl, 0.0)
        if flash:
            for i in range(W * H):
                if is_sky[i]:
                    f.p[i] = mix(f.p[i], (190, 190, 230), flash)
        if fl in (0, 2):
            x, y = 46.0, 0
            rb = random.Random(513)
            while y < 24:
                nx = x + rb.choice((-2, -1, 1, 2))
                f.line(x, y, nx, y + 3, WHITE)
                x, y = nx, y + 3
        for wx, wy, ph in wins:
            v = pulse(t, N, 3, ph)
            c = (255, 210, 90) if wx != 88 else (120, 255, 140)
            f.rect(wx, wy, wx + 2, wy + 2, c if v > 0.3 else scale(c, 0.35))
        bats(f, t, N, ((10, 6, 1), (60, 3, 2)))
        gx = 64 + round(34 * math.sin(TAU * t / N))
        gy = 9 + round(3 * math.sin(TAU * 2 * t / N))
        ghost(f, gx, gy, t, 0.75)
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- graveyard ghost

def graveyard_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 31, [(10, 14, 36), (30, 34, 58)])
    sky = copy_frame(bg)
    bg.disc(24, 7, 5, (225, 225, 200))
    glow(bg, 24, 7, 11, (200, 210, 230), 0.25)
    for x in range(W):
        for y in range(int(ridge(x, 21, ((1, 2, 1), (0.5, 6, 0)))), H):
            bg.set(x, y, (24, 34, 26) if (x + y) % 4 else (30, 42, 30))
    for x in range(0, W, 4):
        bg.rect(x, 13, x, 21, (36, 36, 48))
        bg.set(x, 12, (50, 50, 64))
    bg.rect(0, 14, W - 1, 14, (36, 36, 48))
    bg.rect(0, 19, W - 1, 19, (36, 36, 48))
    stones = [(10, 6, 9), (30, 7, 10), (48, 5, 7), (80, 6, 9), (98, 7, 11), (116, 5, 8)]
    for sx, w, h in stones:
        top = 25 - h
        for y in range(top, 26):
            for x in range(sx, sx + w):
                if y == top and x in (sx, sx + w - 1):
                    continue
                bg.set(x, y, (120, 120, 130) if x < sx + w - 1 else (90, 90, 100))
        bg.rect(sx + w // 2 - 1, top + 2, sx + w // 2 - 1, top + 5, (75, 75, 85))
        bg.rect(sx + w // 2 - 2, top + 3, sx + w // 2, top + 3, (75, 75, 85))
    # the ghost's own grave, front and centre
    gs = 59
    for y in range(13, 26):
        for x in range(gs, gs + 10):
            if y == 13 and x in (gs, gs + 9):
                continue
            bg.set(x, y, (140, 140, 150) if x < gs + 9 else (100, 100, 112))
    bg.rect(gs + 4, 15, gs + 4, 20, (80, 80, 92)); bg.rect(gs + 2, 17, gs + 6, 17, (80, 80, 92))
    ground = layer()
    for x in range(W):
        for y in range(26, H):
            ground.set(x, y, (28, 40, 28) if (x * 3 + y) % 5 else (36, 50, 34))
    stamp(bg, ground)
    stars = sky_stars(make_stars(521, 20, ymax=12), bg, sky)
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N)
        if 12 <= t < 84:
            rise = smooth((t - 12) / 20) - smooth((t - 64) / 20)
            gy = round(27 - 17 * rise)
            gx = 61 + round(math.sin(TAU * 2 * t / N))
            ghost(f, gx, gy, t, 0.8)
            stamp(f, ground)
        candle(f, 90, 22, 25, t, N, 0.6)
        for x in range(W):
            for y in range(20, H):
                n = math.sin(TAU * 2 * (x + t * W / N) / W + y * 0.8) + math.sin(TAU * 3 * (x - t * W / N) / W - y * 0.5)
                a = round(max(0.0, 0.18 + 0.14 * n) * 5) / 5
                if a > 0:
                    f.add(x, y, (120, 130, 150), a)
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- witch across the moon

def witch(f, wx, wy, t):
    brown, straw, purple, dpurple, green = (140, 90, 40), (220, 180, 60), (120, 45, 160), (80, 30, 110), (90, 210, 90)
    f.line(wx - 2, wy + 6, wx + 13, wy + 5, brown)
    for dy in (-2, 0, 2):
        f.line(wx - 2, wy + 6, wx - 6, wy + 6 + dy, straw)
    flap = (t // 3) % 2
    f.rect(wx + 1, wy + 2 + flap, wx + 2, wy + 4 + flap, dpurple)
    f.rect(wx + 3, wy + 2, wx + 7, wy + 5, purple)
    f.rect(wx + 7, wy, wx + 8, wy + 1, green)
    f.set(wx + 9, wy + 1, green)
    f.line(wx + 7, wy + 3, wx + 9, wy + 4, green)
    f.rect(wx + 5, wy - 1, wx + 10, wy - 1, dpurple)
    f.rect(wx + 6, wy - 2, wx + 8, wy - 2, dpurple)
    f.rect(wx + 6, wy - 3, wx + 7, wy - 3, dpurple)
    f.set(wx + 5, wy - 4, dpurple)
    f.set(wx + 6, wy + 0, (255, 140, 30))


def witch_scene():
    N = 96
    bg = Frame()
    vgrad(bg, 0, 31, [(8, 8, 32), (30, 18, 55)])
    sky = copy_frame(bg)
    mx, my, mr = 64, 18, 13
    glow(bg, mx, my, 20, (240, 220, 150), 0.3)
    bg.disc(mx, my, mr, (240, 228, 165))
    for cx, cy, rr in ((58, 12, 2), (70, 16, 2.5), (62, 22, 1.5), (68, 9, 1.2)):
        bg.disc(cx, cy, rr, (215, 200, 140))
    fence = layer()
    fc = (30, 22, 36)
    for x in range(W):
        fence.set(x, 25, fc)
        fence.set(x, 29, fc)
    for x in range(2, W, 7):
        fence.rect(x, 23, x + 1, 31, fc)
        fence.set(x, 22, fc)
    stamp(bg, fence)
    stars = sky_stars(make_stars(531, 30, ymax=22), bg, sky)
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N)
        bats(f, t, N, ((20, 4, 1), (70, 8, 1)))
        wx = round(wrap(-20 + t * (W + 40) / N, W + 40, -24))
        wy = 7 + round(2 * math.sin(TAU * 2 * t / N))
        witch(f, wx, wy, t)
        # black cat on the fence rail, in front of the moon
        cx, cy = 72, 24
        cat = (22, 16, 26)
        f.rect(cx, cy - 4, cx + 3, cy, cat)
        f.rect(cx + 1, cy - 7, cx + 3, cy - 5, cat)
        f.set(cx + 1, cy - 8, cat); f.set(cx + 3, cy - 8, cat)
        sw = round(1.5 * math.sin(TAU * 4 * t / N))
        f.line(cx - 1, cy, cx - 3, cy - 3 + sw, cat)
        f.set(cx - 3 + (1 if sw > 0 else 0), cy - 4 + sw, cat)
        if t % 32 not in (20, 21):
            f.set(cx + 1, cy - 6, (255, 220, 40)); f.set(cx + 3, cy - 6, (255, 220, 40))
        frames.append(f)
    return frames, 70



# ---------------------------------------------------------------- skeletons and zombies: shared pieces

BONE = (232, 226, 205)
BONE_D = (165, 158, 140)


def mist(f, y0, y1, t, N, col, base, amp, k=(2, 3)):
    """A drifting band of fog, blended in a few steps so the GIF stays small."""
    for x in range(W):
        for y in range(y0, y1 + 1):
            n = math.sin(TAU * k[0] * (x + t * W / N) / W + y * 0.8) + math.sin(TAU * k[1] * (x - t * W / N) / W - y * 0.5)
            a = round(max(0.0, base + amp * n) * 5) / 5
            if a > 0:
                f.add(x, y, col, a)


def limb(f, jx, jy, side, a1, a2, l1, l2, col):
    """Two bones from a joint. Angles from straight down; positive swings outward (side -1 left, +1 right).
    Returns the end point."""
    kx, ky = round(jx + side * math.sin(a1) * l1), round(jy + math.cos(a1) * l1)
    a = a1 + a2
    ex, ey = round(kx + side * math.sin(a) * l2), round(ky + math.cos(a) * l2)
    f.line(jx, jy, kx, ky, col)
    f.line(kx, ky, ex, ey, col)
    return ex, ey


SKULL_FRONT = [".###.", "#####", "#k#k#", "##.##", ".#.#."]
SKULL_SIDE = [".###.", "#####", "k####", "#####", "#.#.."]  # facing left


def skeleton(f, x, y, arms, legs, tilt=0, lean=0, jaw=0):
    """A dancing skeleton facing out. (x, y): pelvis (whole pixels). arms/legs: ((a1, a2), (a1, a2)) left, right."""
    sx, sy = x + lean, y - 8                                   # top of the spine
    for (side, (a1, a2)) in zip((-1, 1), legs):
        ex, ey = limb(f, x + side * 2, y + 1, side, a1, a2, 5, 5, BONE)
        f.set(ex + side, ey, BONE)                             # foot
    f.rect(x - 2, y, x + 2, y, BONE)                           # pelvis
    f.set(x - 2, y + 1, BONE); f.set(x + 2, y + 1, BONE)
    f.line(x, y, sx, sy, BONE_D)                               # spine
    for j, w in ((sy + 2, 2), (sy + 4, 2), (sy + 6, 1)):       # ribs
        cx = round(x + (sx - x) * (y - j) / 8)
        f.rect(cx - w, j, cx + w, j, BONE)
    f.rect(sx - 3, sy, sx + 3, sy, BONE)                       # collarbones
    for (side, (a1, a2)) in zip((-1, 1), arms):
        ex, ey = limb(f, sx + side * 3, sy, side, a1, a2, 4, 4, BONE)
        f.set(ex, ey + 1, BONE)                                # hand
    f.set(sx, sy - 1, BONE_D)                                  # neck
    f.sprite(SKULL_FRONT, {"#": BONE, "k": (10, 5, 15)}, sx - 2 + tilt, sy - 6 + jaw * 0)
    if jaw:
        f.set(sx - 1 + tilt, sy - 1, BONE); f.set(sx + 1 + tilt, sy - 1, BONE)


# ---------------------------------------------------------------- skeleton dance

def dance_scene():
    N = 64
    gy = 28
    bg = Frame()
    vgrad(bg, 0, 31, [(16, 8, 40), (40, 20, 62), (62, 32, 66)])
    sky = copy_frame(bg)
    glow(bg, 112, 8, 12, (230, 230, 200), 0.3)
    bg.disc(112, 8, 6, (230, 228, 195))
    bg.set(110, 6, (200, 198, 170)); bg.set(114, 10, (200, 198, 170))
    for x in range(W):
        for y in range(int(ridge(x, 22, ((1.2, 2, 0.4), (0.6, 7, 1)))), H):
            bg.set(x, y, (36, 30, 42))
    for x in range(W):
        for y in range(gy - 1, H):
            bg.set(x, y, (30, 40, 30) if (x * 3 + y) % 5 else (38, 50, 36))
    for sx, w, h in ((6, 6, 8), (118, 6, 9), (16, 4, 5)):
        top = gy - h
        for y in range(top, gy):
            for xx in range(sx, sx + w):
                if not (y == top and xx in (sx, sx + w - 1)):
                    bg.set(xx, y, (95, 95, 108) if xx < sx + w - 1 else (70, 70, 82))
    # a lantern on a post, lighting the dance floor
    bg.rect(103, 14, 103, gy - 1, (60, 45, 35))
    bg.rect(101, 13, 104, 13, (60, 45, 35))
    stars = sky_stars(make_stars(541, 26, ymax=16), bg, sky)
    dancers = [  # x, phase offset, style
        (36, 0.0, "wave"),
        (64, 0.5, "jazz"),
        (90, 0.25, "kick"),
    ]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N)
        fl = 0.7 + 0.2 * math.sin(TAU * 4 * t / N) + 0.1 * math.sin(TAU * 7 * t / N)
        glow(f, 101, 15, 10, (255, 170, 60), 0.22 * fl)
        f.rect(101, 14, 102, 16, mix((255, 150, 40), (255, 230, 120), fl))
        bats(f, t, N, ((10, 4, 1), (60, 7, 1)))
        for x0, off, style in dancers:
            ph = TAU * (4 * t / N + off)
            s, c = math.sin(ph), math.cos(ph)
            bob = round(1.2 * abs(s))
            y = gy - 12 + bob
            x = x0 + round(2 * math.sin(TAU * t / N + off * TAU))
            if style == "wave":      # arms up, waving side to side, knees bouncing
                arms = ((2.4 + 0.5 * s, -0.8 - 0.6 * c), (2.4 - 0.5 * s, 0.8 - 0.6 * c))
                legs = ((0.15 + 0.2 * abs(s), -0.4 * abs(s)), (0.15 + 0.2 * abs(s), -0.4 * abs(s)))
                tilt, lean = round(s), round(0.8 * s)
            elif style == "jazz":    # jazz hands out to the sides, crossing knees
                arms = ((1.5 + 0.3 * c, 0.9 + 0.5 * s), (1.5 - 0.3 * c, 0.9 - 0.5 * s))
                legs = ((0.3 + 0.35 * s, -0.7 * max(0, s)), (0.3 - 0.35 * s, -0.7 * max(0, -s)))
                tilt, lean = round(-c), 0
            else:                    # high kicks, arms pumping
                arms = ((0.6 + 0.9 * max(0, -s), 1.6 * max(0, -s)), (0.6 + 0.9 * max(0, s), 1.6 * max(0, s)))
                legs = ((0.2 + 1.2 * max(0, s), -0.3 * max(0, s)), (0.2 + 1.2 * max(0, -s), -0.3 * max(0, -s)))
                tilt, lean = 0, round(-0.8 * s)
            skeleton(f, x, y, arms, legs, tilt=tilt, lean=lean, jaw=(t // 4) % 2)
        frames.append(f)
    return frames, 70


# ---------------------------------------------------------------- zombie shuffle

def zombie(f, x, y, ph, look):
    """A zombie shuffling right, arms out in front. (x, y): hip. look: shirt, trousers, skin, hair, drag."""
    skin, shirt, pants, hair = look["skin"], look["shirt"], look["pants"], look["hair"]
    s = math.sin(ph)
    lurch = round(0.8 * max(0.0, s))
    y += lurch
    # the dragging leg swings little and trails; the good leg steps
    for k, (amp, off) in enumerate(((0.55, 0.0), (look["drag"], math.pi))):
        a = amp * math.sin(ph + off)
        kx, ky = round(x + math.sin(a) * 4), round(y + 1 + math.cos(a) * 4)
        fx, fy = round(kx + math.sin(a * 0.4 - (0.3 if k else 0)) * 4), round(ky + 4)
        col = scale(pants, 0.75) if k else pants
        f.line(x, y + 1, kx, ky, col); f.line(x + 1, y + 1, kx + 1, ky, col)
        f.line(kx, ky, fx, fy, col)
        f.rect(fx, fy, fx + 2, fy, (60, 50, 45))              # shoe
    sx = x + 2                                                 # hunched forward
    f.rect(x - 1, y - 7, x + 2, y, shirt)                      # torso
    f.rect(sx, y - 8, sx + 1, y - 7, shirt)
    f.set(x - 1, y, scale(shirt, 0.6)); f.set(x + 1, y - 2, scale(shirt, 0.6))  # rips
    f.rect(x - 1, y + 1, x + 2, y + 1, pants)
    # arms straight out, rising and falling out of step
    for k, (ay, col) in enumerate(((0, scale(skin, 0.75)), (1, skin))):
        rise = round(1.2 * math.sin(ph + k * 1.7))
        f.line(sx, y - 6 + ay, sx + 3, y - 6 + ay, shirt)
        f.line(sx + 3, y - 6 + ay, sx + 7, y - 6 + ay + rise, col)
        f.set(sx + 8, y - 6 + ay + rise + 1, col)              # drooping fingers
    hx, hy = sx + 1, y - 13 + round(0.6 * math.sin(ph * 2))    # head lolls
    hx += round(0.6 * math.sin(ph))
    f.rect(hx, hy, hx + 3, hy + 4, skin)
    f.rect(hx, hy, hx + 3, hy, hair); f.set(hx, hy + 1, hair); f.set(hx + 1, hy - 1, hair)
    f.set(hx + 3, hy + 1, (255, 60, 40))                       # one glowing eye
    f.set(hx + 2, hy + 3, (40, 10, 10)); f.set(hx + 3, hy + 3, (40, 10, 10))  # mouth
    f.set(hx + 1, hy + 5, skin)                                 # neck


def shuffle_scene():
    N = 160
    gy = 29
    bg = Frame()
    vgrad(bg, 0, 31, [(10, 16, 30), (28, 40, 52), (46, 56, 58)])
    sky = copy_frame(bg)
    glow(bg, 20, 8, 12, (210, 230, 200), 0.3)
    bg.disc(20, 8, 6, (220, 232, 200))
    bg.set(18, 7, (180, 195, 165)); bg.set(22, 10, (180, 195, 165))
    for x in range(W):
        for y in range(int(ridge(x, 19, ((1.5, 2, 1.2), (0.7, 6, 0.3)))), H):
            bg.set(x, y, (26, 30, 34))
    # dead trees on the skyline
    tc = (22, 20, 26)
    for tx, top in ((50, 5), (98, 8)):
        bg.rect(tx, top, tx + 1, 22, tc)
        for (dx0, dy0, dx1, dy1) in ((0, 6, -6, 1), (1, 4, 7, -1), (-3, 3, -5, 0), (4, 1, 8, 2), (0, 10, 5, 7)):
            bg.line(tx + dx0, top + dy0, tx + dx1, top + dy1, tc)
    for x in range(W):
        for y in range(22, H):
            bg.set(x, y, (34, 40, 30) if (x * 5 + y) % 6 else (42, 48, 34))
    stars = sky_stars(make_stars(551, 22, ymax=14), bg, sky)
    horde = [  # starting x, step cycles per loop, look
        (0, 9, dict(skin=(120, 170, 100), shirt=(70, 85, 130), pants=(95, 80, 62), hair=(40, 30, 20), drag=0.15)),
        (60, 8, dict(skin=(140, 165, 110), shirt=(130, 60, 55), pants=(75, 85, 120), hair=(90, 70, 40), drag=0.3)),
        (112, 10, dict(skin=(110, 155, 120), shirt=(110, 100, 80), pants=(85, 85, 100), hair=(25, 25, 25), drag=0.1)),
    ]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N, base=(180, 200, 220))
        mist(f, 16, 22, t, N, (110, 125, 130), 0.1, 0.1)
        for x0, steps, look in horde:
            x = round(wrap(x0 + t * (W + 40) / N, W + 40, -24))
            zombie(f, x, gy - 9, TAU * steps * t / N, look)
        mist(f, 27, H - 1, t, N, (120, 135, 140), 0.08, 0.1, k=(3, 2))
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- skeleton rowing

def row_scene():
    N = 192
    wy = 20                                                    # waterline
    bg = Frame()
    vgrad(bg, 0, wy, [(8, 12, 34), (26, 32, 60), (44, 50, 72)])
    sky = copy_frame(bg)
    mx = 96
    glow(bg, mx, 7, 11, (220, 225, 200), 0.3)
    bg.disc(mx, 7, 5, (230, 232, 205))
    for x in range(W):
        for y in range(int(ridge(x, 16, ((2, 2, 2.5), (1, 5, 0.5)))), wy):
            bg.set(x, y, (24, 26, 40))
    vgrad(bg, wy, H - 1, [(30, 36, 62), (18, 24, 46)])
    water = copy_frame(bg)
    stars = sky_stars(make_stars(561, 26, ymax=13), bg, sky)
    strokes = 10
    hull, hull_d = (110, 72, 42), (78, 50, 30)
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N)
        for y in range(wy + 1, H):                             # the moon's broken path on the water
            k = y - wy
            w = 1 + round(1.5 + 1.5 * math.sin(TAU * 3 * t / N + k * 1.9))
            c = mx + round(1.5 * math.sin(TAU * 2 * t / N + k * 2.7))
            f.rect(c - w, y, c + w, y, mix(f.get(c, y), (200, 205, 185), 0.55 - k * 0.03))
        ph = TAU * strokes * t / N
        drive = math.sin(ph)
        bx = round(wrap(-28 + t * (W + 44) / N, W + 44, -28) + 1.0 * math.sin(ph - 0.8))
        by = wy + 1 + round(0.5 * math.sin(TAU * 2 * strokes * t / N))
        # wake behind the boat
        for k in range(1, 5):
            for side in (-1, 1):
                f.add(bx - k * 3, by + 1 + (k // 2) * (1 if side > 0 else 0), (140, 150, 170), 0.35 - k * 0.07)
        # lantern on a pole at the bow, with its reflection
        lx = bx + 17
        fl = 0.75 + 0.15 * math.sin(TAU * 7 * t / N) + 0.1 * math.sin(TAU * 11 * t / N)
        lamp = mix((255, 140, 30), (255, 225, 110), fl)
        glow(f, lx, by - 7, 9, (255, 170, 60), 0.25 * fl)
        for y in range(wy + 2, H):
            if math.sin(TAU * 5 * t / N + y * 2.1) > -0.2:
                f.add(lx + round(math.sin(TAU * 4 * t / N + y)), y, (255, 170, 60), 0.45 * fl - (y - wy) * 0.02)
        # the rower sits facing the stern (left): reaches forward, then pulls the handle to its chest
        u = 0.5 + 0.5 * math.cos(ph)                           # 1 reaching, 0 pulled in
        ox, oy = bx + 6, by - 1                                # oarlock
        hip_x, hip_y = bx + 11, by - 1
        sx, sy = hip_x - round(2 * u), hip_y - 7               # leans forward on the reach
        hx, hy = round(sx - 2 - 3 * u), sy + 3
        dxo, dyo = ox - hx, oy - hy
        n = math.hypot(dxo, dyo)
        blade_x = round(ox + dxo / n * 9)
        blade_y = by + 4 if drive > 0 else by + 1
        f.line(hip_x, hip_y, hip_x - 5, hip_y - 2, BONE)       # thigh, knee up
        f.line(hip_x - 5, hip_y - 2, hip_x - 6, hip_y, BONE)
        f.line(hip_x, hip_y, sx, sy, BONE_D)                   # spine
        for j in (1, 3, 5):                                    # ribs, curving forward
            cx = round(sx + (hip_x - sx) * j / 7)
            f.rect(cx - 2, sy + j, cx, sy + j, BONE)
        f.line(sx, sy, round((sx + hx) / 2) + 1, sy + 3, BONE)  # upper arm
        f.line(round((sx + hx) / 2) + 1, sy + 3, hx, hy, BONE)  # forearm to the handle
        f.set(sx, sy - 1, BONE_D)
        f.sprite(SKULL_FRONT, {"#": BONE, "k": (10, 5, 15)}, sx - 3, sy - 6)
        # hull, in front of the rower's legs and the oar's root
        f.rect(bx, by, bx + 17, by, hull)
        f.rect(bx + 1, by + 1, bx + 16, by + 1, hull_d)
        f.rect(bx + 3, by + 2, bx + 14, by + 2, hull_d)
        f.set(bx - 1, by - 1, hull); f.set(bx + 18, by - 1, hull)
        oar = (175, 135, 85)
        f.line(hx, hy, blade_x, blade_y, oar)
        f.rect(blade_x - 1, blade_y, blade_x + 1, blade_y, oar)
        f.rect(blade_x - 1, blade_y + 1, blade_x + 1, blade_y + 1, scale(oar, 0.8))
        if drive > 0.2:
            f.add(blade_x - 2, wy + 1, (190, 200, 220), 0.5); f.add(blade_x + 2, wy + 1, (190, 200, 220), 0.4)
        f.rect(lx, by - 6, lx, by - 1, (70, 50, 35))
        f.rect(lx - 1, by - 8, lx + 1, by - 6, lamp)
        f.set(lx, by - 9, (70, 50, 35))
        mist(f, wy - 3, wy + 3, t, N, (120, 130, 150), 0.08, 0.1)
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- eyes in the dark

def keyed(t, keys):
    """Linear between (frame, value) keys."""
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return v0 + (v1 - v0) * (t - t0) / max(1, t1 - t0)
    return keys[-1][1]


def big_eye(f, cx, cy, side, op, look, pw):
    """An almond eye, slanted down to the nose for a glare. op: 0 shut .. 1 open; look: pupil offset px."""
    a = 11
    for dx in range(-a, a + 1):
        u = 1 - (dx / a) ** 2
        if u <= 0:
            continue
        mid = cy + side * -0.28 * dx                           # inner corner lower
        top, bot = mid - 6 * u, mid + 4.5 * u
        lid = top + (bot - top) * (1 - op)
        for y in range(math.ceil(lid), math.floor(bot) + 1):
            r = math.hypot(dx / a, (y - mid) / 5.5)
            col = mix((255, 235, 90), (225, 80, 10), min(1.0, r * 1.2))
            if y < lid + 1:                                    # shadow under the lid
                col = scale(col, 0.6)
            if abs(dx - look) * 2 < pw:
                col = (25, 0, 0)
            f.set(cx + dx, y, col)
    if op > 0.5:                                               # a glint
        f.set(cx + look - 3, round(cy - 1.5), (255, 255, 230))


def eyes_scene():
    N = 112
    bg = Frame()
    # a dark wood: only the edges of trunks and leaves catch a little moonlight
    r = random.Random(571)
    for tx in ((8, 30, 100, 121) if W >= 128 else (0, W - 2)):
        for y in range(H):
            bg.set(tx, y, (40, 40, 52)); bg.set(tx + 1, y, (30, 30, 40))
    for _ in range(70):
        x, y = r.randrange(W), r.randrange(H)
        if abs(x - W // 2) < 30 and 6 < y < 26:
            continue
        bg.set(x, y, r.choice([(30, 48, 30), (36, 56, 34), (28, 40, 34)]))
    leaves = layer()                                           # foliage in front, framing the eyes
    lc = (6, 12, 6)
    c = W // 2
    for (lx, ly, rx, ry) in ((c - 28, 4, 6, 3), (c + 26, 27, 7, 3), (c - 22, 28, 5, 2), (c + 24, 3, 4, 2), (c - 4, 30, 8, 2)):
        for y in range(ly - ry, ly + ry + 1):
            for x in range(lx - rx, lx + rx + 1):
                if ((x - lx) / rx) ** 2 + ((y - ly) / ry) ** 2 <= 1:
                    leaves.set(x, y, lc)
    op_keys = [(0, 0), (8, 0), (18, 1), (44, 1), (46, 0), (48, 1), (60, 1), (64, 0.6), (76, 0.6), (79, 1),
               (90, 1), (91, 0), (93, 1), (94, 0), (96, 1), (100, 1), (110, 0), (112, 0)]
    look_keys = [(0, 0), (22, 0), (26, -5), (38, -5), (42, 0), (52, 0), (56, 5), (74, 5), (80, 0), (112, 0)]
    pw_keys = [(0, 3), (22, 3), (26, 2), (56, 2), (60, 1), (76, 1), (82, 4), (96, 4), (104, 3), (112, 3)]
    small = [  # x, y, colour, visible from, to (frames)
        (14, 10, (200, 40, 20), 4, 40),
        (112, 20, (120, 220, 60), 30, 70),
        (22, 23, (220, 120, 20), 62, 100),
        (106, 7, (200, 40, 20), 84, 108),
    ] if W >= 128 else [  # a narrow panel: only its corners are free of the big eyes
        (1, 3, (200, 40, 20), 4, 40),
        (W - 5, 27, (120, 220, 60), 30, 70),
        (2, 27, (220, 120, 20), 62, 100),
        (W - 5, 2, (200, 40, 20), 84, 108),
    ]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        tt = t % N
        op = keyed(tt, op_keys)
        look = round(keyed(tt, look_keys))
        pw = round(keyed(tt, pw_keys))
        dx = round(2 * math.sin(TAU * tt / N))
        dy = round(math.sin(TAU * 2 * tt / N + 0.5))
        if op > 0:
            g = round(0.12 * op * 10) / 10
            glow(f, W // 2 + dx, 15 + dy, 30, (200, 60, 10), g, sy=0.35)
        for sxe, side in ((-16, -1), (16, 1)):
            big_eye(f, W // 2 + dx + sxe, 15 + dy, side, op, look, pw)
        for (ex, ey, col, a, b) in small:
            if a <= tt < b and not (a + 12 <= tt < a + 14):     # each blinks once while it's out
                f.set(ex, ey, col); f.set(ex + 3, ey, col)
        stamp(f, leaves)
        frames.append(f)
    return frames, 80

SCENES = [
    ("pumpkin", "Pumpkin patch", "A big jack-o'-lantern flickers in a pumpkin patch under the moon, as bats flap by.", pumpkin_scene),
    ("haunted", "Haunted house", "A crooked house on the hill with flickering windows, a ghost drifting round it, bats and a lightning strike.", haunted_scene),
    ("graveyard", "Graveyard ghost", "A ghost rises from its grave in the drifting mist, looks about, and sinks back down.", graveyard_scene),
    ("witch", "Witch across the moon", "A witch on her broomstick flies across a huge moon while a black cat watches from the fence.", witch_scene),
    ("dance", "Skeleton dance", "Three skeletons dance a jangly jig on a graveyard hill by lantern light, as bats flap by.", dance_scene),
    ("shuffle", "Zombie shuffle", "Zombies shuffle across a foggy field under a green moon, arms out, one dragging a leg.", shuffle_scene),
    ("row", "Skeleton rowing", "A skeleton rows a little boat across a misty moonlit lake, its bow lantern glowing on the water.", row_scene),
    ("eyes", "Eyes in the dark", "Big glowing eyes open in the dark wood, look about, narrow and blink, while smaller eyes peer from the trees.", eyes_scene),
]


if __name__ == "__main__":
    render_main(SCENES, prefix="halloween_")
