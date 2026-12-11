"""Close-ups for the 128x32 LED matrix: one subject filling the panel, in more detail than a scene
allows. Same rules and drawing helpers as ../lib/pixels.py (../template/README.md): seamless
loops, dim backgrounds, things drawn back to front."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from pixels import *  # noqa: E402,F401,F403

EXTRA = 0  # the loop test sets 1: frame N must then equal frame 0
PANEL64 = {  # the 64x32 version: "native" (laid out by W) or where a 64-wide window of the 128 drawing starts
    "jelly": "native", "bigfish": 36, "koi": 32,
}


def q(a, steps=5):
    """Round a blend amount to a few steps, so soft light doesn't bloat the GIF."""
    return round(max(0.0, min(1.0, a)) * steps) / steps


def caustics(x, y, t, N, sx=1.0):
    """Light rippling through water, -1..1, repeating every W pixels and every N frames."""
    return (math.sin(TAU * 3 * x / W + TAU * t / N + 1.3 * math.sin(y * 0.35 + TAU * 2 * t / N))
            + math.sin(TAU * 5 * x / W - TAU * 2 * t / N + y * 0.5 * sx)) / 2


# ---------------------------------------------------------------- big fish at the glass

def bigfish_scene():
    N = 96
    cy0 = 15
    bg = Frame()
    vgrad(bg, 0, H - 1, [(20, 70, 120), (14, 45, 95), (10, 30, 70)])
    r = random.Random(701)
    weed = layer()                                           # soft weed in the far corners
    for x0 in (2, 6, 118, 123):
        for y in range(H - 1, 12, -1):
            weed.set(x0 + round(1.5 * math.sin(y * 0.5 + x0)), y, (25, 85, 50))
    bubbles = [(r.uniform(0, W), r.uniform(0, H), r.choice((1, 2))) for _ in range(9)]
    L = 58                                                   # tail base to nose
    body = (40, 170, 150)
    belly = (225, 210, 120)
    pink = (235, 95, 150)
    frames = []
    for t in range(N + EXTRA):
        t %= N                                               # exact sines at the loop's end
        f = copy_frame(bg)
        for x in range(W):                                   # light rays from above
            v = caustics(x, 0, t, N)
            if v > 0.3:
                for y in range(0, 10):
                    f.add(x, y, (90, 160, 210), q(0.25 * (v - 0.3) * (1 - y / 10), 4))
        stamp(f, weed)
        for (bx0, by0, rad) in bubbles:
            bx = round(bx0 + math.sin(TAU * 3 * t / N + bx0))
            by = round(wrap(by0 - (t % N) * (H + 4) / N * 2, H + 4, -2))
            f.add(bx, by, (190, 230, 255), 0.6 if rad == 1 else 0.4)
            if rad == 2:
                f.add(bx + 1, by, (190, 230, 255), 0.3); f.add(bx, by + 1, (190, 230, 255), 0.3)
        # the fish hovers, drifting a little
        x0 = 34 + round(3 * math.sin(TAU * t / N))
        cy = cy0 + round(1.2 * math.sin(TAU * 2 * t / N + 0.7))
        beat = math.sin(TAU * 6 * t / N)                     # tail and fins
        def half(u):
            u = max(0.0, min(1.0, u))
            return max(2.5, 11.5 * math.sin(math.pi * min(0.999, u ** 0.8)) ** 0.75)
        # tail fin, a fan behind the body, its length changing as it sweeps side to side
        tl = 13 + 2.5 * beat
        for k in range(-10, 11):
            ey = cy + k * (1.0 + 0.08 * beat) + 0.4 * beat * abs(k) / 10 * 3
            ex = x0 - tl + abs(k) * 0.35
            for i in range(13):
                u = i / 12
                px, py = x0 + (ex - x0) * u, cy + (ey - cy) * u
                c = mix(body, pink, u)
                f.add(px, py, c, 0.85 if (k % 3 == 0 or i > 10) else 0.55)
        # dorsal and anal fins, rippling
        for x in range(x0 + 14, x0 + 44):
            u = (x - x0) / L
            top = cy - half(u) * 0.95
            hgt = 4 + 1.5 * math.sin(TAU * x / 14 - TAU * 3 * t / N) - 2 * abs(u - 0.5)
            for j in range(0, round(hgt) + 1):
                f.add(x, round(top) - j, pink if (x % 3 == 0) else body, 0.7 - j * 0.08)
        for x in range(x0 + 12, x0 + 30):
            u = (x - x0) / L
            bot = cy + half(u)
            hgt = 3 + 1.2 * math.sin(TAU * x / 12 - TAU * 3 * t / N + 1)
            for j in range(0, round(hgt) + 1):
                f.add(x, round(bot) + j, belly if x % 3 else pink, 0.6 - j * 0.1)
        # body with scales, lit from above
        for x in range(x0, x0 + L + 1):
            u = (x - x0) / L
            hh = half(u)
            if u > 0.93:
                hh *= math.sqrt(max(0.0, 1 - ((u - 0.93) / 0.075) ** 2))
            top, bot = cy - hh * 0.95, cy + hh
            for y in range(math.ceil(top), math.floor(bot) + 1):
                v = (y - top) / max(1.0, bot - top)           # 0 back .. 1 belly
                c = mix(scale(body, 1.15), belly, smooth((v - 0.35) / 0.5))
                if u > 0.7 and 0.3 < v < 0.8 and (x + y) % 5 in (0, 1):
                    c = mix(c, pink, 0.7)                     # face markings
                row = y // 3
                cx_, cy_ = (x + (row % 2) * 2) % 4, y % 3
                if u < 0.7 and ((cy_ == 2 and cx_ in (1, 2)) or (cy_ == 1 and cx_ == 0)):
                    c = scale(c, 0.85)                        # overlapping scales
                if y <= top + 1:
                    c = scale(c, 1.2)
                if y >= bot - 0.5:
                    c = scale(c, 0.75)
                lt = caustics(x, y, t, N)
                if lt > 0.55:
                    c = mix(c, (255, 255, 240), q(0.35 * (lt - 0.55) / 0.45, 3))
                f.set(x, y, c)
        # gill cover, opening and closing
        gx = x0 + round(L * 0.7)
        gap = (t // 6) % 4 == 0
        for dy in range(-6, 7):
            xx = gx - round(1.5 * (dy / 6) ** 2 * 3)
            f.set(xx, cy + dy, scale(body, 0.55))
            if gap and abs(dy) < 5:
                f.set(xx - 1, cy + dy, (150, 40, 60))
        # pectoral fin fanning
        pa = 0.6 + 0.5 * math.sin(TAU * 8 * t / N)
        px0, py0 = gx - 3, cy + 3
        for k in range(5):
            ang = pa + k * 0.18
            for i in range(1, 8):
                f.add(px0 - math.cos(ang) * i, py0 + math.sin(ang) * i * 0.6, mix(belly, pink, k / 5), 0.55)
        # eye, looking about
        ex, ey = x0 + round(L * 0.84), cy - 3
        f.disc(ex, ey, 2.6, (230, 190, 60))
        look = (1, 0, 0, -1)[(t // 24) % 4]
        f.rect(ex - 1 + look, ey - 1, ex + look, ey + 1, (5, 5, 10))
        f.set(ex - 1 + look, ey - 1, (255, 255, 255))
        # mouth
        mx_ = x0 + L
        f.rect(mx_ - 1, cy + 1, mx_ + 1, cy + 2, (230, 120, 140))
        if (t // 8) % 3 == 0:
            f.set(mx_, cy + 1, (60, 20, 30))
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- koi from above

def koi(f, path, s0, L, look, t, N, shadow=False):
    """A koi from above, its spine laid along a path. path(s) -> (x, y) for arc length s (head at s0)."""
    wag = TAU * 5 * t / N
    pts = []
    for i in range(L * 2 + 1):
        s = i / 2
        x, y = path(s0 - s)
        nx, ny = path(s0 - s - 0.5)
        dx, dy = x - nx, y - ny
        d = math.hypot(dx, dy) or 1
        dx, dy = dx / d, dy / d
        side = 1.6 * (s / L) ** 2 * math.sin(wag - s * 0.25)   # swimming wave, growing to the tail
        pts.append((x - dy * side, y + dx * side, dx, dy, s))
    for (x, y, dx, dy, s) in pts:
        u = s / L
        w = 3.6 * math.sin(math.pi * min(0.999, (u * 0.85 + 0.08)) ** 0.7) if u < 0.92 else 0
        if u >= 0.82:                                          # tail fin: wide, flowing
            w = 1.0 + 4.5 * ((u - 0.82) / 0.18) ** 0.8 * (0.85 + 0.15 * math.sin(wag * 2))
        for k in range(-round(w * 2), round(w * 2) + 1):
            v = k / 2
            px, py = x - dy * v, y + dx * v
            if shadow:
                f.add(px + 3, py + 3, (0, 0, 0), 0.4)
                continue
            if u >= 0.82:
                f.add(px, py, look["fin"], 0.55)
                continue
            c = look["pattern"](s, v)
            if abs(v) > w - 0.8:
                c = scale(c, 0.8)
            if abs(v) < 0.6:
                c = scale(c, 1.08)
            f.set(px, py, c)
        if not shadow and 6 <= s <= 7:                         # pectoral fins
            flap = 0.6 + 0.4 * math.sin(TAU * 7 * t / N)
            for sd in (-1, 1):
                for ray in (0.3, 0.7, 1.1):                    # a small fan each side
                    for i in range(1, 4):
                        out, back = 2.5 + i * flap * math.cos(ray), i * math.sin(ray)
                        f.add(x - dy * sd * out - dx * back, y + dx * sd * out - dy * back, look["fin"], 0.45)
    if not shadow:
        x, y, dx, dy, _ = pts[4]
        for sd in (-1, 1):
            f.set(x - dy * sd * 1.8, y + dx * sd * 1.8, (20, 20, 25))


def koi_scene():
    N = 160
    bg = Frame()
    r = random.Random(711)
    for y in range(H):
        for x in range(W):
            n = r.random()
            bg.set(x, y, (24, 52, 52) if n > 0.2 else (32, 62, 58))
    for _ in range(40):                                        # pebbles on the bottom
        x, y = r.randrange(W), r.randrange(H)
        c = r.choice([(46, 64, 58), (52, 58, 50), (40, 56, 60)])
        bg.set(x, y, c); bg.set(x + 1, y, c)
    pads = layer()
    for (cx, cy, rr, ang) in ((10, 6, 6, 0.6), (118, 25, 7, 3.6), (104, 4, 4, 2.0), (22, 28, 4, 5.0)):
        for y in range(round(cy - rr), round(cy + rr) + 1):
            for x in range(round(cx - rr), round(cx + rr) + 1):
                d = math.hypot(x - cx, y - cy)
                a = math.atan2(y - cy, x - cx)
                if d <= rr and abs((a - ang + math.pi) % TAU - math.pi) > 0.3:
                    pads.set(x, y, (60, 130, 55) if d < rr - 1 else (45, 105, 45))
        for i in range(round(rr)):                             # veins
            pads.set(cx + math.cos(ang + math.pi) * i, cy + math.sin(ang + math.pi) * i, (80, 150, 70))
    for (dx, dy) in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        pads.set(116 + dx, 23 + dy, (245, 150, 190) if (dx, dy) != (0, 0) else (255, 220, 90))

    def kohaku(s, v):
        red = math.sin(s * 0.5 + 1.2) + 0.6 * math.sin(v * 1.3 + s * 0.2) > 0.3
        return (235, 75, 30) if red and s > 2 else (240, 238, 228)

    def ogon(s, v):
        spot = (round(s) * 7 + round(v) * 3) % 11 == 0 and 4 < s < 22
        return (30, 25, 25) if spot else mix((255, 200, 70), (240, 140, 30), (math.sin(s * 0.3) + 1) / 2)

    fish = [
        (lambda s, off=0: (s + off, 11 + 3.5 * math.sin(TAU * (s + off) / 64)), 1, 30,
         dict(pattern=kohaku, fin=(240, 220, 215)), 0),
        (lambda s, off=0: (W - (s + off), 21 + 3 * math.sin(TAU * (s + off) / 64 + 2)), 1, 26,
         dict(pattern=ogon, fin=(255, 210, 120)), 70),
    ]
    span = W + 70
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        heads = []
        for path, _, L, look, start in fish:
            s0 = wrap(start + t * span / N, span, -35)
            heads.append(s0)
            koi(f, path, s0, L, look, t, N, shadow=True)
        for x in range(W):                                     # light on the bottom
            for y in range(H):
                v = caustics(x, y * 2.5, t, N, 2)
                if v > 0.5:
                    f.add(x, y, (140, 200, 190), q(0.3 * (v - 0.5) / 0.5, 3))
        for (path, _, L, look, start), s0 in zip(fish, heads):
            koi(f, path, s0, L, look, t, N)
        stamp(f, pads)
        frames.append(f)
    return frames, 80


# ---------------------------------------------------------------- jellyfish

def jelly_scene():
    N = 96
    pulses = 3
    bg = Frame()
    vgrad(bg, 0, H - 1, [(12, 24, 60), (8, 14, 42), (4, 8, 28)])
    r = random.Random(721)
    snow = [(r.uniform(0, W), r.uniform(0, H), r.choice((0.35, 0.5))) for _ in range(30)]
    tent = [(r.uniform(-1, 1), r.uniform(0, TAU), r.uniform(50, 85)) for _ in range(9)]
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        for (sx, sy, a) in snow:                               # marine snow drifts past
            x = round(wrap(sx - t * W / N, W, 0))
            y = round(wrap(sy + t * H / N, H, 0))
            f.add(x, y, (170, 190, 220), a)
        p = (t % (N // pulses)) / (N // pulses)                # 0..1 through one pulse
        c = smooth(p / 0.3) if p < 0.3 else 1 - smooth((p - 0.3) / 0.7)   # contraction: quick, then slow release
        R = 13.5 - 3 * c
        D = 10 + 3 * c
        bx = W * 21 // 32 + round(3 * smooth(min(1.0, p / 0.5)) - 3 * smooth(max(0.0, (p - 0.5) / 0.5)))  # surges on the stroke, drifts back
        cy = 16 + round(math.sin(TAU * t / N))
        wph = TAU * 4 * t / N
        # tentacles, from the rim, trailing to the left
        for k, (off, ph, ln) in enumerate(tent):
            y0 = cy + off * (R - 1)
            for i in range(round(ln)):
                x = bx - i
                y = y0 + off * i * 0.08 + (1 + i * 0.05) * math.sin(i * 0.18 - wph + ph)
                f.add(x, y, (200, 170, 255), q(0.55 * (1 - i / ln) + 0.1, 4))
        # oral arms: four frilly ribbons from the middle
        for k in range(4):
            for i in range(55):
                x = bx - 2 - i
                y = cy + (k - 1.5) * 1.6 + 2.5 * math.sin(i * 0.12 - wph + k * 1.3) * (0.3 + i / 55)
                a = q(0.75 * (1 - i / 60), 4)
                col = (240, 120, 200) if k % 2 else (200, 110, 230)
                f.add(x, y, col, a)
                if i % 3 == 0:
                    f.add(x, y + (1 if k > 1 else -1), col, q(a * 0.6, 4))
        # the bell: a glassy dome facing right, brightest at its skin
        for x in range(bx - 2, bx + round(D) + 2):
            a_ = x - bx
            if a_ < 0:
                rad = R - 0.6 * c * (-a_)                      # the rim curls in when it squeezes
            else:
                if a_ > D:
                    continue
                rad = R * math.sqrt(max(0.0, 1 - (a_ / D) ** 2))
            for y in range(round(cy - rad), round(cy + rad) + 1):
                e = abs(y - cy) / max(1.0, rad)
                skin = 0.22 + 0.5 * e ** 3 + (0.25 if a_ > D - 2 else 0)
                f.add(x, y, (170, 200, 255), q(skin, 6))
        # rim, its lights rippling round
        for sd in (-1, 1):
            for j in range(-2, 3):
                rx, ry = bx - 1 + j * 0.3 * c, cy + sd * (R - abs(j) * 0.4)
                f.add(rx, ry, (220, 235, 255), 0.7)
            for i in range(6):
                lx = bx + i * D / 6
                ly = cy + sd * R * math.sqrt(max(0.0, 1 - (i / 6) ** 2))
                lv = 0.5 + 0.5 * math.sin(TAU * 2 * t / N * pulses - i * 0.9)
                f.add(lx, ly, (120, 255, 220), q(0.8 * lv, 4))
        # four gonads, the moon jelly's rings
        for (gx, gy) in ((0.45, -0.38), (0.45, 0.38), (0.3, -0.12), (0.3, 0.12)):
            ccx, ccy = bx + D * gx, cy + R * gy
            for k in range(12):
                ang = TAU * k / 12
                f.add(ccx + 2 * math.cos(ang), ccy + 1.6 * math.sin(ang), (255, 140, 210), 0.6)
        frames.append(f)
    return frames, 80


SCENES = [
    ("bigfish", "Big fish at the glass", "A big parrotfish hovers close to the glass: scales catching the light, fins rippling, gills and mouth working, eye looking about.", bigfish_scene),
    ("koi", "Koi pond", "Two koi glide under the lily pads seen from above, bodies flexing, their shadows on the pebbles and light rippling over the bottom.", koi_scene),
    ("jelly", "Jellyfish", "A big moon jellyfish pulses and surges, its tentacles and frilly arms streaming across the panel through drifting marine snow.", jelly_scene),
]


if __name__ == "__main__":
    render_main(SCENES, prefix="closeup_")
