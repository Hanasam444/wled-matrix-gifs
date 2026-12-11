# LED matrix GIFs for WLED, 128x32 and 64x32

[![check](../../actions/workflows/check.yml/badge.svg)](../../actions/workflows/check.yml)

Looping animated GIFs for an **LED matrix running [WLED](https://kno.wled.ge), 128x32 or a single
64x32 panel**: year-round
scenes, close-ups, timelapses, and Christmas, New Year, Halloween and Easter sets. Every one is drawn by
a short Python script you can read, change and re-run. **They were made with AI:** an AI coding assistant
wrote the scripts, and a person picked the scenes and checked each one on a real panel (more
[below](#how-these-were-made)).

![Take-off](previews/christmas/128x32/takeoff.gif)

## Browse the catalogue

**[CATALOGUE.md](CATALOGUE.md)** shows every GIF with an animated preview, its title and what happens in
it, set by set, at both sizes. The previews are drawn as LEDs, four times the size; the GIFs themselves
are the panel's size.

## What this is for

They were made on a 128x32 HUB75 matrix driven by an ESP32-S3 running
[WLED-MM](https://github.com/MoonModules/WLED-MM), but any WLED build that has the **Image**
effect and a 2D matrix of either size can play them.

- **Two sizes.** Each set keeps a folder per size: `gifs/<set>/128x32/`, and `gifs/<set>/64x32/` for a
  single panel, where every scene but one has a version. Most of those are a 64-wide window of the 128
  scene, placed on its subject; a few are laid out again for the narrow panel (the ones with words lose them). On
  other sizes WLED will crop or stretch them.
- **Every GIF loops seamlessly,** so they can play for hours without a visible restart.
- **Tuned for LEDs, not screens.** WLED applies gamma correction, so dim colours drop out on the panel.
  The backgrounds are brighter than they'd need to be on a monitor, and they look a little washed out in
  a browser.
- **Small:** most are under 150 KB, because the board's filesystem only holds a few MB.

### How WLED plays them

WLED plays a GIF through its **Image** effect: a GIF player built into the firmware, which reads the
file from the controller's own filesystem and shows it on a segment, frame by frame at the GIF's own
timings. It needs no computer or app running once the file is uploaded. It came to the main WLED
project as a headline feature of WLED 16 (earlier builds and forks may or may not have it), and
[WLED-MM](https://github.com/MoonModules/WLED-MM) has it too. If
**Image** isn't in your effect list, your build doesn't include it: update, or flash a build that does.

A few things follow from how it works:

- **It doesn't resize well.** Give it a GIF at the matrix's exact size (these are made at 128x32 and
  64x32): a bigger one slows the effect down.
- **The file is chosen by the segment's name**, not from a list, which is why step 3 below names the
  segment after the file.

### Putting one on your panel

1. Download a GIF from `gifs/<set>/128x32/` or `gifs/<set>/64x32/`, or a whole set from the
   [releases](../../releases).
2. Upload it to WLED's filesystem, through `http://<your WLED>/edit` (or the PixelForge page in recent
   builds).
3. Set a segment's effect to **Image** and name the segment the same as the file, e.g.
   `xmas_takeoff.gif`. Leave the effect speed in the middle (128) to play the GIF at its own frame times.
4. Save it as a preset. Add several presets to a playlist to rotate through them.

Don't rename a file to something containing `win`: WLED treats any URL containing those letters as a
call to its own API, so a file named like that uploads but can't be fetched or opened again from WLED's
web pages. Avoid it.

## How these were made

**These animations were made with AI, not by an artist.** Each GIF is drawn by a Python script
(`gen.py` in each folder) written by an AI coding assistant; a person chose the scenes, reviewed them on
a real LED panel and asked for changes. They aren't traced from existing artwork, but if you think one is
too close to yours, [open an issue](../../issues/new?template=similar-to-my-work.md) and we'll take it
down. Please don't present them as hand-made, and if you want something special for your own display,
consider commissioning a pixel artist.

## Make your own

You don't need to be an artist or a programmer to make one for your own panel.

1. Copy `gifs/template/` to a new folder. Its `gen.py` has one example scene (a rowboat at dusk) with a
   comment on every step, and its `README.md` has the rules and the commands.
2. Change the scene, or describe what you want to an AI assistant and let it change the code, then
   look at the preview (`preview.py` shows it the way an LED panel does) and keep adjusting.
3. Run `test_loops.py`: it checks your GIF loops without a jump. Then upload it like any of these.

This is a finished collection rather than an active project. Pull requests may be looked at now and
then, with no promises ([CONTRIBUTING.md](CONTRIBUTING.md) has what one would need). Issues are open for
a GIF that doesn't play or looks wrong, and for anything that looks too close to someone else's work.

## What's in here

```
gifs/<set>/        a set: gen.py, which draws its scenes, and test_loops.py
gifs/<set>/128x32/ the GIFs for a 128x32 matrix, with meta.json (titles, timings)
gifs/<set>/64x32/  the same scenes for a single 64x32 panel, with their own meta.json
gifs/lib/          pixels.py: the drawing helpers every gen.py uses
gifs/template/     a commented starting point for a new set, with the rules
previews/          the LED-style previews the catalogue shows, by set and size
catalogue/         a page per set
tools/             build_catalogue.py (previews and pages), check.py (what every pull request must pass)
```

Everything needs Python 3 and Pillow (`pip install -r requirements.txt`). To redraw a set:
`python gen.py 128x32 [key…]` in the set's folder, and `python gen.py 64x32 --size 64x32` for its 64x32
versions; then `python tools/build_catalogue.py` and
`python tools/check.py`.

## Licence

- **The GIFs and previews: [CC0](LICENSE-GIFS)** (public domain). Use them for anything, no credit
  needed.
- **The code: [MIT](LICENSE).**
- Contributions are accepted under the same licences.
