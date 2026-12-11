"""Template for a new set of GIFs for a 128x32 LED matrix. Copy this folder to gifs/<your set>/,
rename the example scene, and add your own. README.md here has the rules and the commands.

Every scene follows the same shape:
  1. draw everything that never moves once, into `bg`
  2. for each frame t in range(N + EXTRA): copy bg, draw the moving parts on top, keep the frame
  3. return (frames, milliseconds per frame)
and is listed in SCENES as (key, title, description, function).
"""
import math
import os
import random
import sys

# the drawing helpers (Frame, colours, stars, glow, layers ...) live in ../lib/pixels.py
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from pixels import *  # noqa: E402,F401,F403

EXTRA = 0  # the loop test sets this to 1: the extra frame must then equal frame 0


# ---------------------------------------------------------------- example: rowboat at dusk

def rowboat_scene():
    N = 96                                   # frames in one loop; 96 x 80 ms = 7.7 s
    wl = 20                                  # waterline

    # 1. the still parts, drawn once. Backgrounds stay dim: the panel's gamma (about 2.8) turns a
    #    channel under ~30 off, so sky and water sit around 30-70 and moving things go well above.
    bg = Frame()
    vgrad(bg, 0, wl, [(20, 20, 60), (90, 50, 90), (200, 110, 90)])
    sky = copy_frame(bg)                     # a copy of the bare sky, before anything stands on it
    bg.disc(96, 7, 3, (235, 230, 200))       # the moon
    for x in range(W):                       # far hills: ridge() repeats every W pixels
        for y in range(int(ridge(x, wl - 2, ((1.5, 2, 0.5), (1, 5, 2)))), wl + 1):
            bg.set(x, y, (40, 30, 60))
    vgrad(bg, wl + 1, H - 1, [(50, 40, 80), (20, 20, 50)])
    # stars only where the sky still shows: never on the moon or the hills
    stars = sky_stars(make_stars(1, 25, ymax=wl - 4), bg, sky)

    # things that stand in FRONT of a moving part go in a layer, stamped after that part
    reeds = layer()
    r = random.Random(2)                     # a fixed seed: the same picture every render
    for x in range(0, 30):
        h = r.randint(3, 9)
        reeds.line(x, H - 1, x + r.choice((-1, 0, 1)), H - h, (60, 100, 55))

    # 2. the frames
    frames = []
    for t in range(N + EXTRA):
        f = copy_frame(bg)
        draw_stars(f, stars, t, N)           # twinkles a whole number of times per loop
        shimmer(f, 96, wl + 1, H - 1, 2, 0.6, t, N, (220, 215, 190))  # the moon's path on the water

        # the boat crosses once per loop. Work out its position ONCE and round it, then place
        # every pixel from that: rounding each pixel separately scrambles a sprite on half pixels.
        bx = round(wrap(-20 + t * (W + 40) / N, W + 40, -20))
        by = wl + 3 + round(0.6 * math.sin(TAU * 2 * t / N))   # bobs twice per loop
        f.rect(bx, by, bx + 10, by, (160, 100, 55))
        f.rect(bx + 1, by + 1, bx + 9, by + 1, (120, 72, 40))
        f.rect(bx + 4, by - 4, bx + 5, by - 1, (210, 80, 60))   # the rower, in a red jumper
        f.rect(bx + 4, by - 6, bx + 5, by - 5, (235, 190, 150))
        stroke = TAU * 6 * t / N             # six oar strokes per loop: a whole number
        ox, oy = math.cos(stroke) * 3, math.sin(stroke) * 1.5
        f.line(bx + 5, by - 2, bx + 2 + ox, by + 1 + oy, (200, 170, 120))
        # a ripple from each stroke (every 16 frames: 96 / 16 = 6, the same whole-number cycle).
        # f.add blends towards a colour, so the ring fades into the water rather than to black.
        p = (t % 16) / 16
        for i in range(20):
            a = TAU * i / 20
            f.add(bx + 2 + math.cos(a) * (1 + 5 * p), by + 2 + math.sin(a) * (1 + 5 * p) * 0.4,
                  (170, 160, 220), 0.6 * (1 - p))

        stamp(f, reeds)                      # reeds last: the boat passes behind them
        frames.append(f)
    return frames, 80


SCENES = [
    ("rowboat", "Rowboat at dusk", "A rowboat crosses a lake at dusk, oars dipping, past reeds, under the stars.", rowboat_scene),
]


if __name__ == "__main__":
    render_main(SCENES, prefix="template_")   # writes <prefix><key>.gif and meta.json
