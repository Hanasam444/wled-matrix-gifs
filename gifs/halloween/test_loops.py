"""Every GIF must loop seamlessly: one extra frame must equal frame 0, and the step from the last frame
back to frame 0 must look like the steps beside it. The second check catches what the first can't: a scene
that computes from `t % N` gets frame N equal to frame 0 for free, even when something (a camera pan, a
drift) has moved on by the last frame and jumps back. A scene whose seam is big by design (a pose that
flips there) goes in its gen.py's SEAM_OK, after a look at those frames. Scenes drawn at other panel
sizes too (PANEL64 in gen.py) are tested at each of them."""
import os
import sys
ONLY = set(sys.argv[1:])  # optional: scene keys to test
sys.argv = ["gen.py", "/tmp/x"]
import importlib.util
spec = importlib.util.spec_from_file_location("halloween_gen", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen.py"))
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)
gen.EXTRA = 1
import pixels  # noqa: E402  (gen.py put lib/ on the path)
bad = 0


def moved(a, b):
    return sum(max(abs(u - v) for u, v in zip(p, q)) > 8 for p, q in zip(a.p, b.p))


def test(key, fn, size, how="native"):
    global bad
    frames, ms = pixels.draw_at(fn, size, how)
    label = f"{key:9}" + (f" at {size[0]}x{size[1]}" if size != (128, 32) else "")
    if len(frames[0].p) != size[0] * size[1]:
        print(f"{label}: drew {len(frames[0].p)} px, not {size[0] * size[1]}")
        bad += 1
        return
    N = len(frames) - 1
    # within 2 per channel: float rounding in a colour blend, invisible on the panel
    diff = sum(max(abs(u - v) for u, v in zip(a, b)) > 2 for a, b in zip(frames[0].p, frames[N].p))
    # the seam: last frame to frame 0, against the steps just before and after it
    seam, near = moved(frames[N - 1], frames[0]), max(moved(frames[N - 2], frames[N - 1]), moved(frames[0], frames[1]))
    jump = seam > 2 * near + 30 and key not in getattr(gen, "SEAM_OK", ())
    print(f"{label} N={N}: frame N vs 0 differs in {diff} px; the seam changes {seam} px (steps beside it: {near})"
          + ("  <- JUMP at the seam" if jump else ""))
    bad += diff > 0 or jump


for key, *_, fn in gen.SCENES:
    if ONLY and key not in ONLY:
        continue
    test(key, fn, (128, 32))
    for size, how in pixels.other_sizes(gen, key).items():
        test(key, fn, size, how)
sys.exit(1 if bad else 0)
