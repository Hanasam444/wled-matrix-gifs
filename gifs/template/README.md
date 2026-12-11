# Template for new GIFs

A starting point for a new set of 128x32 LED-matrix GIFs. `gen.py` holds one example scene (a rowboat at
dusk) with comments on every rule below.

## Make a new set

1. Copy this folder to `gifs/<set>/`.
2. In `gen.py`: rename the example scene, change the prefix in `render_main(SCENES, prefix="…")`, and add
   your scenes to `SCENES` as `(key, title, description, function)`.
3. In `test_loops.py`: change `template_gen` to `<set>_gen`.
4. Test, render and preview (below), look at the preview, fix, repeat.

## Commands

Run from `gifs/`. Python and Pillow in a throwaway container, so nothing is installed:

```sh
docker run --rm -u $(id -u):$(id -g) -e HOME=/tmp -v $PWD:/w python:3.13-slim sh -c '
  pip install -q --target /tmp/p pillow==13.0.0 2>/dev/null; cd /w/<set> &&
  PYTHONPATH=/tmp/p python -B test_loops.py [key…] &&
  PYTHONPATH=/tmp/p python -B gen.py /w/<set>/128x32 [key…] &&
  PYTHONPATH=/tmp/p python preview.py /w/<set>/128x32/<prefix><key>.gif /w/<set>/preview.png'
```

- `test_loops.py` draws one extra frame per scene and fails unless it equals frame 0, or if the step from
  the last frame back to frame 0 is far bigger than the steps beside it (a jump at the seam). A seam that is
  big by design (a pose flips, a light flashes on at frame 0) goes in `SEAM_OK` in your `gen.py`, after
  looking at those frames.
- `gen.py <out> [key…]` renders those scenes (all if none) into `<out>` and updates its `meta.json`. Each
  size has its own folder in the set: `128x32/`, and `64x32/` (below).
- `preview.py` makes an enlarged, gamma-adjusted sheet: the GIF viewed raw on a screen looks darker and
  tiny. Don't commit `preview.png`.

## Rules

- **Seamless loops.** Everything that moves completes a whole number of cycles in `N` frames: a sine
  of `TAU * k * t / N` with whole `k`, something crossing the screen wrapping round once (`wrap`), a
  blink every `N / m` frames. The loop test catches what you miss.
- **`t %= N` hides jumps.** Computing a frame from `t % N` (handy for exact sines at the loop's end) makes
  frame N equal frame 0 by construction, so only the seam check can see something that has moved on by the
  last frame, such as clouds shifted by a camera pan (the tree timelapse's clouds jumped 20 px until their
  drift was made to absorb the pan).
- **Brightness.** The panel has a gamma of about 2.8: a channel under ~30 is off, 30-60 faint, 100+ lit.
  Keep backgrounds around 30-70 and make moving things clearly brighter.
- **Back to front.** Draw the far things first. Anything that stands in front of a moving part (reeds,
  a tree, a fence) goes in a `layer()` that is `stamp()`ed after that part. Stars go through
  `sky_stars()` so they never land on a moon, roof or hill.
- **Whole pixels.** Work out a sprite's position once, round it, and place its pixels from that. Rounding
  each pixel separately scrambles the sprite whenever it sits on a half pixel.
- **Blend, don't darken.** Glows, rings, mist and trails use `f.add(x, y, colour, amount)`, which blends
  towards a colour, so they fade into whatever is behind. Setting a fading colour outright goes dark at
  the end and leaves black specks (the shared `ripple()` helper does this on light water).
- **No text.** Scenes, not slogans.
- **File names.** Never put "win" in one: WLED treats such a URL as a command to its own API.
- **Size.** Aim under 150 KB per GIF (the check rejects over 200 KB): fewer frames, fewer colours in fog or glows (round the blend
  to a few steps), less full-screen motion.
- **Fixed seeds.** Use `random.Random(<number>)`, never the global `random`, so a re-render gives
  exactly the same GIF.

## Other panel sizes

Scenes can also be made for a single 64x32 panel (the most common size). List each scene in `PANEL64`
at the top of your `gen.py`, one of two ways:

- **A window** (`"<key>": 40`): the scene is drawn at 128 and the 64 columns from that x are kept. It
  needs no other change and keeps every speed and the loop exactly as they are; pick the x that keeps
  the subject in view for the whole loop.
- **`"native"`**: the scene draws itself at width `W`. Lay it out by `W` instead of fixed x positions
  (`W // 2` for the middle), give a narrow panel a layout of its own where things would collide or
  words wouldn't fit (`if W < 128:`), and make a crossing take as long per pixel as at 128.

Then render that size into its own folder:

```sh
python gen.py 64x32 --size 64x32
```

`test_loops.py` tests every size a scene lists.

## Helpers worth knowing (in `../lib/pixels.py`)

`Frame` (`set`, `add` for blending, `rect`, `disc`, `line`, `sprite`), `vgrad`, `glow`, `ridge`, `pine`,
`cloud_shape`, `make_stars`/`draw_stars`, `make_snow`/`draw_snow`, `ripple`, `shimmer`, `bird`, `wrap`,
`smooth`, `pulse`, `mix`, `scale`, `layer`/`stamp`/`sky_stars`, `render_main`.
