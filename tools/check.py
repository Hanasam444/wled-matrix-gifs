"""Everything a pull request must pass, run locally and by CI:

- every GIF is its folder's size (a set keeps each size in its own folder: 128x32/, 64x32/), under 200 KB, has no "win" in its name (WLED
  treats such a URL as its own API), and has a meta.json entry (and every entry has its GIF);
- every set's test_loops.py passes: each GIF loops seamlessly, with no jump at the seam;
- re-rendering every set from its gen.py gives the same frames and timings as the committed GIFs, at
  each size (`gen.py <out> --size WxH` for the WxH/ folder);
- a set without a gen.py holds hand-drawn GIFs: their seam (last frame back to the first) is checked
  against the steps beside it, from the GIF itself. That catches a jump in a mostly still scene, but not
  a fast-moving sprite that vanishes or skips (every step of one already changes as many pixels), so a
  reviewer still watches a hand-drawn GIF loop a few times;
- the catalogue (previews and pages) is up to date;
- every link and picture in the markdown files points at a file that exists.

    python tools/check.py            all of it
    python tools/check.py <set>…     only those sets (the catalogue check still covers all)
"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageSequence

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GIFS = os.path.join(ROOT, "gifs")
MAX_BYTES = 200 * 1024
problems = []


def bad(msg):
    problems.append(msg)
    print("  ✖", msg)


def frames(path):
    im = Image.open(path)
    return im.size, [(fr.convert("RGB").tobytes(), fr.info.get("duration")) for fr in ImageSequence.Iterator(im)]


def seam_check(name, f, fr):
    """A hand-drawn GIF: the step from its last frame back to the first must look like the steps beside it."""
    if len(fr) < 3:
        return
    def moved(a, b):
        return sum(max(abs(a[i + k] - b[i + k]) for k in range(3)) > 8 for i in range(0, len(a), 3))
    px = [p for p, _ in fr]
    seam = moved(px[-1], px[0])
    near = max(moved(px[-2], px[-1]), moved(px[0], px[1]))
    if seam > 2 * near + 30:
        bad(f"{name}/{f}: jumps at the loop (last frame to first changes {seam} px, the steps beside it {near})")


def sizes(name):
    """(folder, size) for each size a set has: every <set>/<W>x<H>/ folder with a meta.json."""
    d = os.path.join(GIFS, name)
    out = []
    for sub in sorted(os.listdir(d)):
        w, _, h = sub.partition("x")
        if w.isdigit() and h.isdigit() and os.path.exists(os.path.join(d, sub, "meta.json")):
            out.append((os.path.join(d, sub), (int(w), int(h))))
    return out


def check_set(name):
    src = os.path.join(GIFS, name)
    print(f"{name}/")
    hand_drawn = not os.path.exists(os.path.join(src, "gen.py"))
    if not hand_drawn:
        r = subprocess.run([sys.executable, "-B", "test_loops.py"], cwd=src, capture_output=True, text=True)
        if r.returncode:
            bad(f"{name}: test_loops.py failed:\n" + r.stdout + r.stderr)
    for d, size in sizes(name):
        check_size(name, src, d, size, hand_drawn)


def check_size(name, src, d, size, hand_drawn):
    label = os.path.relpath(d, GIFS)
    meta = json.load(open(os.path.join(d, "meta.json")))
    listed = {m["file"] for m in meta}
    on_disk = {f for f in os.listdir(d) if f.endswith(".gif")}
    for f in sorted(on_disk - listed):
        bad(f"{label}/{f}: not in meta.json")
    for f in sorted(listed - on_disk):
        bad(f"{label}/{f}: in meta.json but missing")
    for m in meta:
        p = os.path.join(d, m["file"])
        if os.path.exists(p) and m.get("bytes") != os.path.getsize(p):
            bad(f"{label}/{m['file']}: meta.json says {m.get('bytes')} bytes, the file is {os.path.getsize(p)}")
    for f in sorted(on_disk):
        p = os.path.join(d, f)
        if "win" in f.lower():
            bad(f"{label}/{f}: the name contains 'win', which WLED takes as a call to its API")
        if os.path.getsize(p) > MAX_BYTES:
            bad(f"{label}/{f}: {os.path.getsize(p) // 1024} KB, over {MAX_BYTES // 1024} KB")
        if Image.open(p).size != size:
            bad(f"{label}/{f}: {Image.open(p).size}, not {size[0]}x{size[1]}")
    if hand_drawn:
        for m in meta:
            if m["file"] not in on_disk:
                continue
            fr = frames(os.path.join(d, m["file"]))[1]
            seam_check(label, m["file"], fr)
            if len(fr) != m.get("frames") or sum(t or 0 for _, t in fr) != m.get("frames", 0) * m.get("ms", 0):
                bad(f"{label}/{m['file']}: meta.json's frames/ms ({m.get('frames')} x {m.get('ms')} ms) don't match "
                    f"the file ({len(fr)} frames, {sum(t or 0 for _, t in fr)} ms in all)")
        return
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [sys.executable, "-B", "gen.py", tmp] + ([] if size == (128, 32) else ["--size", f"{size[0]}x{size[1]}"])
        r = subprocess.run(cmd, cwd=src, capture_output=True, text=True)
        if r.returncode:
            bad(f"{label}: gen.py failed:\n" + r.stderr)
            return
        fresh = {m["key"]: m for m in json.load(open(os.path.join(tmp, "meta.json")))}
        for m in meta:
            n = fresh.get(m["key"])
            if not n:
                bad(f"{label}: gen.py no longer makes '{m['key']}' at this size")
                continue
            for k in ("file", "title", "desc", "frames", "ms"):
                if m[k] != n[k]:
                    bad(f"{label}/{m['file']}: meta.json '{k}' differs from what gen.py makes (re-run gen.py)")
            if frames(os.path.join(d, m["file"])) != frames(os.path.join(tmp, n["file"])):
                bad(f"{label}/{m['file']}: the committed GIF differs from what gen.py draws (re-run gen.py)")
        for k in sorted(set(fresh) - {m["key"] for m in meta}):
            bad(f"{label}: gen.py makes '{k}' but it isn't committed here (re-run gen.py)")


def check_links():
    """Relative links and pictures in every .md file must name a file that's there. Web links, #anchors
    and ../../ (GitHub's own pages, such as issues and releases) are skipped."""
    for md in glob.glob(os.path.join(ROOT, "**", "*.md"), recursive=True):
        for target in re.findall(r"\]\(([^)\s]+)\)", open(md, encoding="utf-8").read()):
            if re.match(r"[a-z]+:|#|\.\./\.\./", target):
                continue
            path = os.path.normpath(os.path.join(os.path.dirname(md), target.split("#")[0]))
            if not os.path.exists(path):
                bad(f"{os.path.relpath(md, ROOT)}: link to {target}, which doesn't exist")


def main():
    only = sys.argv[1:]
    for name in sorted(os.listdir(GIFS)):
        if os.path.isdir(os.path.join(GIFS, name)) and sizes(name) and (not only or name in only):
            check_set(name)
    print("links")
    check_links()
    print("catalogue")
    r = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "tools", "build_catalogue.py"), "--check"],
                       capture_output=True, text=True)
    if r.returncode:
        bad(r.stdout.strip())
    print(f"\n{len(problems)} problem(s)" if problems else "\nAll good.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
