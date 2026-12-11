"""Build the catalogue: an LED-style preview of every GIF (previews/<set>/128x32/<key>.gif, and
previews/<set>/64x32/<key>.gif for a set's 64x32 versions) and the pages that show them (CATALOGUE.md,
catalogue/<set>.md), all from the meta.json in each set's size folders.

    python tools/build_catalogue.py            rebuild what's missing or out of date
    python tools/build_catalogue.py --check    change nothing; exit 1 if anything is out of date
"""
import hashlib
import json
import os
import sys

from PIL import Image, ImageSequence

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GIFS = os.path.join(ROOT, "gifs")
# set folder -> (title, one line about it); the catalogue lists them in this order
SETS = {
    "general": ("Scenes", "Year-round scenes: weather, sea, sky, countryside, cities and animals."),
    "closeup": ("Close-ups", "One subject filling the panel, in more detail than a scene allows."),
    "timelapse": ("Timelapses", "A whole day and night, and a tree's life from seed to seed."),
    "christmas": ("Christmas", "Trees, wreaths, snow, Santa, sleighs and reindeer."),
    "newyear": ("New Year", "Fireworks and a toast."),
    "halloween": ("Halloween", "Pumpkins, ghosts, a witch, skeletons, zombies and eyes in the dark."),
    "easter": ("Easter", "Hatching chicks, a bunny and an egg hunt."),
}
SCALE = 4
# the panel's gamma (2.8) against a screen's (about 2.2): previews look like the LEDs, not the raw file
LUT = [int(255 * (v / 255) ** (2.8 / 2.2)) for v in range(256)]


def led_frame(im):
    """One frame drawn as round LEDs: each pixel a dot in a SCALE x SCALE cell, dark between them."""
    src = im.convert("RGB")
    w, h = src.size
    out = Image.new("RGB", (w * SCALE, h * SCALE))
    px, op = src.load(), out.load()
    for y in range(h):
        for x in range(w):
            r, g, b = (LUT[c] for c in px[x, y])
            for dy in range(SCALE - 1):
                for dx in range(SCALE - 1):
                    corner = dx in (0, SCALE - 2) and dy in (0, SCALE - 2)
                    op[x * SCALE + dx, y * SCALE + dy] = (r // 2, g // 2, b // 2) if corner else (r, g, b)
    return out


def preview(src, dst):
    im = Image.open(src)
    frames, times = [], []
    for fr in ImageSequence.Iterator(im):
        frames.append(led_frame(fr))
        times.append(fr.info.get("duration", 100))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    frames[0].save(dst, save_all=True, append_images=frames[1:], duration=times, loop=0, optimize=True,
                   disposal=1)


def pages(sets):
    """The markdown, as {path: text}."""
    out = {}
    idx = ["# Catalogue", "",
           "Every GIF, as it looks on an LED panel: 128x32, with the 64x32 version beside it where the scene "
           "has one. The previews are drawn as LEDs, four times the size; "
           "the GIFs themselves are the panel's size. Pick a set:", ""]
    for folder, (title, about), entries, small in sets:
        feat = entries[0]
        idx += [f"## [{title}](catalogue/{folder}.md)", "", about + f" {len(entries)} GIFs.", "",
                f"[![{feat['title']}](previews/{folder}/128x32/{feat['key']}.gif)](catalogue/{folder}.md)", ""]
        page = [f"# {title}", "", f"[← All sets](../CATALOGUE.md)", "", about, ""]
        for m in entries:
            secs = m["frames"] * m["ms"] / 1000
            s = small.get(m["key"])
            pics = f"![{m['title']}](../previews/{folder}/128x32/{m['key']}.gif)"
            files = (f"128x32: [`{m['file']}`](../gifs/{folder}/128x32/{m['file']}) · "
                     f"{secs:.1f} s loop · {round(m['bytes'] / 1024)} KB")
            if s:
                pics += f" ![{m['title']} at 64x32](../previews/{folder}/64x32/{s['key']}.gif)"
                files += (f"  \n64x32: [`{s['file']}`](../gifs/{folder}/64x32/{s['file']}) · "
                          f"{s['frames'] * s['ms'] / 1000:.1f} s loop · {round(s['bytes'] / 1024)} KB")
            page += [f"## {m['title']}", "", pics, "", m["desc"], "", files, ""]
        out[os.path.join(ROOT, "catalogue", folder + ".md")] = "\n".join(page).rstrip() + "\n"
    out[os.path.join(ROOT, "CATALOGUE.md")] = "\n".join(idx).rstrip() + "\n"
    return out


def main():
    check = "--check" in sys.argv
    stale = []
    sets = []
    # which source GIF each preview was drawn from, by content (file times mean nothing after a clone)
    man_path = os.path.join(ROOT, "previews", "manifest.json")
    manifest = json.load(open(man_path)) if os.path.exists(man_path) else {}
    new_manifest = {}
    extra = sorted(f for f in os.listdir(GIFS) if f not in SETS and f not in ("lib", "template"))
    for folder, (title, about) in list(SETS.items()) + [(f, (f.replace("-", " ").capitalize(), "")) for f in extra]:
        path = os.path.join(GIFS, folder, "128x32", "meta.json")
        if not os.path.exists(path):
            continue
        entries = json.load(open(path))
        small_path = os.path.join(GIFS, folder, "64x32", "meta.json")
        small = {m["key"]: m for m in json.load(open(small_path))} if os.path.exists(small_path) else {}
        sets.append((folder, (title, about), entries, small))
        for sub, m in [("128x32", m) for m in entries] + [("64x32", m) for m in small.values()]:
            src = os.path.join(GIFS, folder, sub, m["file"])
            dst = os.path.join(ROOT, "previews", folder, sub, m["key"] + ".gif")
            rel = "/".join((folder, sub, m["key"] + ".gif"))
            digest = hashlib.sha256(open(src, "rb").read()).hexdigest()
            new_manifest[rel] = digest
            if not os.path.exists(dst) or manifest.get(rel) != digest:
                stale.append(dst)
                if not check:
                    preview(src, dst)
                    print("preview", os.path.relpath(dst, ROOT))
    man_text = json.dumps(new_manifest, indent=1, sort_keys=True) + "\n"
    if not os.path.exists(man_path) or open(man_path).read() != man_text:
        if check:
            stale.append(man_path)
        else:
            os.makedirs(os.path.dirname(man_path), exist_ok=True)
            open(man_path, "w").write(man_text)
    for path, text in pages(sets).items():
        old = open(path).read() if os.path.exists(path) else None
        if old != text:
            stale.append(path)
            if not check:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                open(path, "w").write(text)
                print("page", os.path.relpath(path, ROOT))
    if check and stale:
        print("Out of date (run tools/build_catalogue.py):", *[os.path.relpath(p, ROOT) for p in stale], sep="\n  ")
        sys.exit(1)


if __name__ == "__main__":
    main()
