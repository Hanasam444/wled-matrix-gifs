"""Drawing helpers shared by every set of 128x32 LED-matrix GIFs: the Frame, colours, layers, stars,
snow, clouds, glows, the small font, and render_main(), the command line every gen.py ends with.
Rules for using them: ../template/README.md."""
import json
import math
import os
import random
import sys

from PIL import Image

W, H = 128, 32  # change with set_size(): scenes that lay themselves out by W work at other widths
TAU = math.tau

WHITE = (255, 255, 255)
SNOW = (215, 230, 255)
RED = (235, 20, 30)
GOLD = (255, 185, 0)
YELLOW = (255, 235, 70)
ORANGE = (255, 115, 0)
PEACH = (255, 185, 140)
BLUE = (30, 90, 255)
MAGENTA = (255, 40, 190)
CYAN = (0, 220, 230)
BLACK = (0, 0, 0)

FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    " ": ["....."] * 7,
}


class Frame:
    def __init__(self):
        self.p = [BLACK] * (W * H)

    def set(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < W and 0 <= y < H:
            self.p[y * W + x] = c

    def get(self, x, y):
        return self.p[y * W + x] if 0 <= x < W and 0 <= y < H else BLACK

    def add(self, x, y, c, a=1.0):
        """Blend towards c by a (for glows)."""
        x, y = int(round(x)), int(round(y))
        if 0 <= x < W and 0 <= y < H:
            o = self.p[y * W + x]
            self.p[y * W + x] = tuple(min(255, int(o[i] + (c[i] - o[i]) * a)) for i in range(3))

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def disc(self, cx, cy, r, c):
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.set(x, y, c)

    def line(self, x0, y0, x1, y1, c):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            f = i / n
            self.set(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, c)

    def sprite(self, rows, pal, x, y, flip=False):
        # Snap the origin once: rounding each pixel on its own (round-half-to-even)
        # doubles some rows and skips others when x or y lands on .5.
        x, y = int(round(x)), int(round(y))
        for j, row in enumerate(rows):
            for i, ch in enumerate(row[::-1] if flip else row):
                if ch != "." and ch in pal:
                    self.set(x + i, y + j, pal[ch])

    def text(self, s, x, y, color, scale=1):
        """color: a colour, or f(char_index, px, py) -> colour."""
        cx = x
        for k, ch in enumerate(s.upper()):
            g = FONT.get(ch, FONT[" "])
            for j, row in enumerate(g):
                for i, b in enumerate(row):
                    if b == "#":
                        for sy in range(scale):
                            for sx in range(scale):
                                px, py = cx + i * scale + sx, y + j * scale + sy
                                self.set(px, py, color(k, px, py) if callable(color) else color)
            cx += 6 * scale


def scale(c, f):
    f = max(0.0, min(1.0, f))
    return tuple(int(v * f) for v in c)


def mix(a, b, f):
    f = max(0.0, min(1.0, f))
    return tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3))


def make_snow(seed, n, area=None, speeds=(1, 2)):
    area = area or (0, W)  # read W now, not when this file loaded: set_size() changes it
    r = random.Random(seed)
    return [(r.uniform(*area), r.uniform(0, H), r.choice(speeds), r.uniform(0.5, 2.0), r.uniform(0, TAU), r.random() < 0.3)
            for _ in range(n)]


def draw_snow(fr, flakes, t, N, ground=H):
    for x0, y0, k, amp, ph, dim in flakes:
        y = (y0 + t * k * ground / N) % ground
        x = x0 + amp * math.sin(TAU * t / N + ph)
        fr.set(x, y, (150, 165, 195) if dim else SNOW)


def make_stars(seed, n, ymax=None, xs=None):
    ymax, xs = ymax or H, xs or (0, W)  # read at call time, like make_snow
    r = random.Random(seed)
    return [(r.randrange(*xs), r.randrange(0, ymax), r.uniform(0, TAU), r.choice((1, 2, 3))) for _ in range(n)]


def draw_stars(fr, stars, t, N, base=(170, 180, 255)):
    for x, y, ph, m in stars:
        b = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(TAU * m * t / N + ph))
        fr.set(x, y, scale(base, b))


def pulse(t, N, m=1, ph=0.0):
    return 0.5 + 0.5 * math.sin(TAU * m * t / N + ph)


# ------------------------------------------------- full scenes (with backgrounds)
# The Image effect runs every pixel through gamma 2.8 (cfg.json gc.col), so on the panel a
# channel value under ~30 is off, 30-60 is a faint glow and 100+ is clearly lit. Backgrounds
# stay in 30-70 and the elements in front well above that.

CLEAR = (1, 2, 3)  # marks see-through pixels in a layer; nothing is drawn in this colour


def layer():
    """A see-through frame for things that must be drawn in front of moving parts."""
    f = Frame()
    f.p = [CLEAR] * (W * H)
    return f


def stamp(f, lay):
    for i, c in enumerate(lay.p):
        if c != CLEAR:
            f.p[i] = c


def sky_stars(stars, bg, sky):
    """Keep the stars that fall on open sky: where bg still shows the plain sky it was drawn on."""
    return [s for s in stars if bg.get(s[0], s[1]) == sky.get(s[0], s[1])]


def cloud_shape(cx, cy, rx, seed):
    """A list of (x, y, shade) pixels for a puffy cloud centred on cx."""
    r = random.Random(seed)
    puffs = [(cx + r.uniform(-rx, rx), cy + r.uniform(-1.5, 1), r.uniform(2.5, 4.5)) for _ in range(int(rx / 2) + 3)]
    puffs.append((cx, cy - 1.5, 4.5))
    pts = {}
    for px, py, pr in puffs:
        for y in range(int(py - pr) - 1, int(py + pr) + 2):
            for x in range(int(px - pr) - 1, int(px + pr) + 2):
                if (x - px) ** 2 + ((y - py) * 1.3) ** 2 <= pr * pr and y <= cy + 2:
                    shade = 1.0 - max(0, (y - (cy - 3))) * 0.09
                    pts[(x - cx, y)] = max(pts.get((x - cx, y), 0), shade)
    return [(dx, y, s) for (dx, y), s in pts.items()]


def ripple(f, cx, cy, p, rmax, col):
    """An expanding flat ring at progress p (0..1)."""
    if not 0 <= p < 1:
        return
    rx = 1 + p * rmax
    c = scale(col, 1 - p)
    for i in range(24):
        a = TAU * i / 24
        f.set(cx + math.cos(a) * rx, cy + math.sin(a) * rx * 0.3, c)


def shimmer(f, cx, y0, y1, hw0, grow, t, N, col, m=3):
    """A moon or sun reflection: broken horizontal dashes that glint."""
    for y in range(y0, y1 + 1):
        hw = hw0 + (y - y0) * grow
        for x in range(int(cx - hw), int(cx + hw) + 1):
            b = 0.5 + 0.5 * math.sin(x * 0.9 + TAU * m * t / N + y * 2.1)
            if b > 0.55:
                f.add(x, y, col, b * 0.85 * (1 - abs(x - cx) / (hw + 1)))


def copy_frame(bg):
    f = Frame()
    f.p = bg.p[:]
    return f


def vgrad(f, y0, y1, stops, x0=0, x1=None):
    """Vertical gradient through a list of colours."""
    x1 = W - 1 if x1 is None else x1
    for y in range(y0, y1 + 1):
        u = (y - y0) / max(1, y1 - y0) * (len(stops) - 1)
        i = min(int(u), len(stops) - 2)
        c = mix(stops[i], stops[i + 1], u - i)
        for x in range(x0, x1 + 1):
            f.set(x, y, c)


def glow(f, cx, cy, rad, col, a, sy=1.0):
    for y in range(int(cy - rad * sy) - 1, int(cy + rad * sy) + 2):
        for x in range(int(cx - rad) - 1, int(cx + rad) + 2):
            d = math.hypot(x - cx, (y - cy) / sy)
            if d < rad:
                f.add(x, y, col, a * (1 - d / rad) ** 1.5)


def pine(f, px, top, bottom, light, dark, snow=SNOW, slope=0.42):
    for y in range(top, bottom - 1):
        hw = (y - top) * slope + 0.5
        for x in range(int(px - hw), int(px + hw) + 1):
            edge = (y - top) % 4 == 0 and abs(x - px) >= hw - 1.2
            f.set(x, y, snow if (edge and snow) else (dark if x > px else light))
    f.rect(px - 1, bottom - 1, px, bottom, (90, 45, 15))


def fire(f, x0, x1, base, maxh, t, N, seed):
    r = random.Random(seed)
    for x in range(x0, x1 + 1):
        p1, p2, m1, m2 = r.uniform(0, TAU), r.uniform(0, TAU), r.choice((1, 2, 3)), r.choice((2, 3, 4))
        edge = min(x - x0, x1 - x) / ((x1 - x0) / 2)
        hgt = (2 + maxh * min(1, edge * 1.6)) * (0.65 + 0.2 * math.sin(TAU * m1 * t / N + p1) + 0.15 * math.sin(TAU * m2 * t / N + p2))
        for i in range(int(hgt)):
            u = i / max(1, hgt)
            c = mix(WHITE, YELLOW, u * 2.5) if u < 0.35 else (mix(YELLOW, ORANGE, (u - 0.35) / 0.35) if u < 0.7 else mix(ORANGE, RED, (u - 0.7) / 0.3))
            f.set(x, base - i, c)


def candle(f, x, top, bottom, t, N, ph, wax=(245, 235, 210)):
    f.rect(x, top, x + 1, bottom, wax)
    f.rect(x, top, x, bottom, scale(wax, 0.8))
    fl = pulse(t, N, 5, ph)
    f.set(x, top - 1, YELLOW if fl > 0.3 else ORANGE)
    f.set(x + (1 if fl > 0.6 else 0), top - 2, ORANGE)
    glow(f, x + 0.5, top - 2, 4.5, ORANGE, 0.25 + 0.15 * fl)


# ------------------------------------------------- more scenes (December 2026)

def wrap(x, period, lo=-16):
    return (x - lo) % period + lo


def ridge(x, base, terms):
    """A skyline that repeats every W pixels: terms are (amplitude, cycles per W, phase)."""
    return base + sum(a * math.sin(TAU * k * x / W + ph) for a, k, ph in terms)


def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def bird(f, x, y, up, col):
    f.set(x, y, col)
    for s in (-1, 1):
        f.set(x + s, y - 1, col)
        f.set(x + 2 * s, y + (-2 if up else 0), col)


# ---------------------------------------------------------------- take-off (a close, detailed sleigh)

DEER = {"coat": (150, 95, 55), "light": (175, 120, 75), "belly": (215, 190, 160), "dark": (95, 60, 35),
        "antler": (220, 190, 135), "hoof": (50, 40, 35)}


def deer_leg(f, jx, jy, ang, low, col, hoof):
    kx, ky = jx + math.sin(ang) * 4, jy + math.cos(ang) * 4
    fx, fy = kx + math.sin(low) * 4, ky + math.cos(low) * 4
    f.line(jx, jy, kx, ky, col); f.line(jx + 1, jy, kx + 1, ky, col)
    f.line(kx, ky, fx, fy, col)
    f.set(fx, fy, hoof); f.set(fx + 1, fy, hoof)
    return round(fx), round(fy)


def deer(f, x, y, ph, fly, t, c=DEER):
    """A reindeer galloping right in harness. (x, y): hip, whole pixels. fly: 0 on the ground .. 1 in the air
    (legs stretch out fore and aft). Returns where the hooves are."""
    s = math.sin(ph)
    y += round(0.8 * s * (1 - fly))
    sx = x + 11                                                      # shoulder
    feet = []
    def legs(far):
        col = c["dark"] if far else c["coat"]
        off = 0.6 if far else 0.0
        a = 0.9 * math.sin(ph + off)
        back = (-a, -a * 0.2 - 0.5) if fly < 0.5 else (-1.3 + 0.15 * s, -0.9)
        front = (a, a * 0.5 + 0.3) if fly < 0.5 else (1.3 + 0.15 * s, 0.4)
        feet.append(deer_leg(f, x + 1, y + 2, back[0], back[1], col, c["hoof"]))
        feet.append(deer_leg(f, sx, y + 2, front[0], front[1], col, c["hoof"]))
    legs(True)
    f.set(x - 3, y - 3, (240, 235, 225)); f.set(x - 4, y - 4, (240, 235, 225)); f.set(x - 3, y - 4, (240, 235, 225))  # tail
    for i in range(-2, 14):                                          # body
        u = (i + 2) / 16
        top = round(y - 3 - 0.6 * math.sin(math.pi * u))
        bot = round(y + 2 + 0.4 * math.sin(math.pi * u))
        for yy in range(top, bot + 1):
            col = c["light"] if yy == top else c["belly"] if yy == bot else c["coat"]
            f.set(x + i, yy, col)
    for yy in range(y - 4, y + 3):                                   # harness band and its bell
        f.set(x + 8, yy, (205, 30, 35))
    bell = (255, 215, 60) if (t // 3) % 2 else (210, 160, 30)
    f.set(x + 8, y + 3, bell)
    for k in range(4):                                               # neck, up and forward
        f.line(sx - 1 + k, y - 2, sx + 2 + k, y - 7, c["coat"] if k < 3 else c["light"])
    hb = round(0.6 * math.sin(ph * 2)) if fly < 0.5 else 0
    hx, hy = sx + 3, y - 10 + hb
    f.rect(hx, hy, hx + 3, hy + 2, c["coat"])                        # head
    f.rect(hx + 4, hy + 1, hx + 5, hy + 2, c["light"])               # muzzle
    f.set(hx + 6, hy + 1, (40, 30, 30))                              # nose
    f.set(hx + 2, hy, (20, 15, 15))                                  # eye
    f.set(hx, hy - 1, c["dark"])                                     # ear
    for yy in range(y - 5, y - 1):                                   # collar of bells
        f.set(sx + 1 + (y - 2 - yy) * 0.6, yy, (205, 30, 35))
    f.set(sx + 1, y - 2, bell)
    a = c["antler"]                                                  # antlers, swept back
    for d in (0, 1):
        bx, by = hx + 1 + d, hy - 1
        f.line(bx, by, bx - 3, by - 5, a)
        f.line(bx - 1, by - 2, bx + 1, by - 4, a)
        f.line(bx - 2, by - 4, bx - 1, by - 6, a)
        f.set(bx - 4, by - 5, a)
    legs(False)
    return feet

def save(frames, ms, path):
    w = len(frames[0].p) // H  # the frames' own width: a cropped scene's differs from W
    imgs = []
    for fr in frames:
        im = Image.new("RGB", (w, H))
        im.putdata(fr.p)
        imgs.append(im)
    strip = Image.new("RGB", (w, H * len(imgs)))
    for i, im in enumerate(imgs):
        strip.paste(im, (0, i * H))
    pal_img = strip.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = [im.quantize(palette=pal_img, dither=Image.Dither.NONE) for im in imgs]
    q[0].save(path, save_all=True, append_images=q[1:], duration=ms, loop=0, disposal=1)


def set_size(fn, w, h=32):
    """Draw at another panel size: sets W and H here and in the module the scene function lives in
    (its own `from pixels import *` copied them). Only scenes written to lay themselves out by W
    ("native" in their gen.py's PANEL64) look right at other widths."""
    global W, H
    W, H = w, h
    fn.__globals__["W"], fn.__globals__["H"] = w, h


def other_sizes(module, key):
    """{size: how} for the other panel sizes a scene is made at. A set's gen.py lists its 64x32
    versions in PANEL64: "native" (the scene lays itself out by W) or the x where a 64-wide window
    of the 128-wide drawing starts."""
    how = getattr(module, "PANEL64", {}).get(key)
    return {} if how is None else {(64, 32): how}


def draw_at(fn, size=(128, 32), how="native"):
    """A scene's frames and frame time at a panel size. "native" draws it at that size; a number
    draws it at 128x32 and keeps the size[0]-wide window starting at that x, so speeds, strides and
    the loop are exactly the 128 version's. W is back to 128 afterwards either way."""
    if how == "native":
        set_size(fn, *size)
        try:
            return fn()
        finally:
            set_size(fn, 128, 32)
    frames, ms = fn()
    x0, w = how, size[0]
    assert 0 <= x0 <= 128 - w, f"window {x0}..{x0 + w} is off the 128-wide drawing"
    out = []
    for f in frames:
        c = Frame.__new__(Frame)
        c.p = [px for y in range(H) for px in f.p[y * 128 + x0:y * 128 + x0 + w]]
        out.append(c)
    return out, ms


def render_main(scenes, prefix=""):
    """The command line every generator shares: gen.py <out dir> [key…] [--size WxH]. Rendering only
    some keys keeps the others' entries in meta.json. With --size, only scenes made at that size
    (other_sizes) are drawn."""
    size = None
    if "--size" in sys.argv:
        i = sys.argv.index("--size")
        size = tuple(int(v) for v in sys.argv[i + 1].lower().split("x"))
        del sys.argv[i:i + 2]
    hows = {}
    if size:
        main = sys.modules["__main__"]
        hows = {s[0]: other_sizes(main, s[0])[size] for s in scenes if size in other_sizes(main, s[0])}
        scenes = [s for s in scenes if s[0] in hows]
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    only = set(sys.argv[2:])
    try:
        with open(os.path.join(out, "meta.json")) as fh:
            kept = {m["key"]: m for m in json.load(fh)} if only else {}
    except FileNotFoundError:
        kept = {}
    meta = []
    for key, title, desc, fn in scenes:
        if only and key not in only:
            if key in kept:
                meta.append(kept[key])
            continue
        frames, ms = draw_at(fn, size, hows[key]) if size else fn()
        name = f"{prefix}{key}.gif"
        path = os.path.join(out, name)
        save(frames, ms, path)
        meta.append({"file": name, "key": key, "title": title, "desc": desc,
                     "frames": len(frames), "ms": ms, "bytes": os.path.getsize(path)})
        print(key, len(frames), "frames", os.path.getsize(path), "bytes")
    with open(os.path.join(out, "meta.json"), "w") as fh:
        json.dump(meta, fh, indent=1)
