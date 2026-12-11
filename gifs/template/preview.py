"""Preview a GIF the way the panel shows it: gamma-adjusted, each pixel enlarged.
    python preview.py <gif> <out.png> [frame,frame,…]   (default: four frames spread over the loop)"""
import sys
from PIL import Image, ImageSequence

src, out = sys.argv[1], sys.argv[2]
frames = [f.convert("RGB") for f in ImageSequence.Iterator(Image.open(src))]
picks = [int(k) for k in sys.argv[3].split(",")] if len(sys.argv) > 3 else [len(frames) * i // 4 for i in range(4)]
lut = [int(255 * (v / 255) ** (2.8 / 2.2)) for v in range(256)] * 3   # the panel's gamma vs a screen's
S = 8
w, h = frames[0].size
sheet = Image.new("RGB", (w * S, len(picks) * (h * S + 6)))
for i, k in enumerate(picks):
    sheet.paste(frames[k % len(frames)].point(lut).resize((w * S, h * S), Image.NEAREST), (0, i * (h * S + 6)))
sheet.save(out)
