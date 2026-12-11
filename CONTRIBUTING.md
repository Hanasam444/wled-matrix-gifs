# Contributing

This is mainly a finished collection. Pull requests are read now and then, with no promise of a reply
or a merge. If you'd still like to send one (a fix, a GIF or a whole set, by hand or with AI help), this
is what it needs.

## Setting up

Python 3.11 or newer, then from the repo root:

```sh
pip install -r requirements.txt
```

## Making a GIF with code

1. Copy `gifs/template/` to `gifs/<your set>/` (or add a scene to an existing set's `gen.py`).
2. Follow `gifs/template/README.md`: it explains the rules (seamless loops, brightness for LEDs, drawing
   back to front, whole pixels) and the commands.
3. Render, test and look at it:

   ```sh
   cd gifs/<set>
   python test_loops.py
   python gen.py 128x32 [key…]
   python ../template/preview.py 128x32/<prefix><key>.gif preview.png
   ```

   Don't commit `preview.png`.

## Adding a hand-drawn GIF

Hand-drawn GIFs go in a folder of their own, with no `gen.py`: `gifs/<your-name-or-theme>/128x32/`,
holding the GIFs and a `meta.json` that lists each one:

```json
[
 {"file": "sunset.gif", "key": "sunset", "title": "Sunset", "desc": "What happens in it.",
  "frames": 48, "ms": 80, "bytes": 31234}
]
```

(`frames`: how many; `ms`: per frame; `bytes`: the file's size.) It still needs to be 128x32 and loop
without a jump. A 64x32 version can go in `gifs/<your-name-or-theme>/64x32/`, with a `meta.json` of its own. The check below looks for a jump from the GIF itself, but it can only see one in a
mostly still scene, so watch yours loop a few times too. Say in the pull request that it's
hand-drawn.

## Before you open a pull request

```sh
python tools/build_catalogue.py
python tools/check.py
```

`check.py` is what CI runs. It wants every GIF the size its folder names (`128x32/`, `64x32/`), under 200 KB (aim for 150), with no `win` in its name (WLED
treats such a URL as a call to its own API), listed in `meta.json`, looping seamlessly, matching what its
`gen.py` draws, and shown in the catalogue.

## What we can merge

- **Your own work,** or something you have the right to share under CC0 (GIFs) and MIT (code).
- **No characters, logos or art from games, films, shows or brands,** and nothing traced from someone
  else's art.
- **Say how it was made:** by hand, or with AI help (which tool doesn't matter). Credit goes in the pull
  request and the commit.
- **Ambient scenes work best:** the panel runs for hours, so a scene that only makes sense at one moment
  (a countdown) is a poor fit.
