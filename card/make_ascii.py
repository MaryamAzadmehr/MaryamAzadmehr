#!/usr/bin/env python3
"""Turn a photo into card/art.txt, the portrait on the left of the card.

    pip install pillow numpy
    python3 card/make_ascii.py photo.jpg --mask mask.png --box 5,35,250,393

--mask   optional black-and-white image of the same photo: white = person, black = background.
--box    the part of the photo to use, as left,top,right,bottom in pixels.
Then run `python3 card/generate.py --offline` to draw the cards again.
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
RAMP = " .'`,:;!|/()1?+*xoXO#%&8B@$"


def glyph_ramp(chars):
    """Each glyph with its share of ink in the card font, 0 to 1."""
    size = 60
    font = ImageFont.truetype(str(HERE / "font.woff2"), size)
    out = []
    for ch in dict.fromkeys(" " + chars):
        img = Image.new("L", (size, size * 2), 0)
        ImageDraw.Draw(img).text((0, size // 2), ch, font=font, fill=255)
        out.append((np.asarray(img, float).sum() / 255 / (size * 0.6 * size), ch))
    top = max(d for d, _ in out)
    return sorted((d / top, c) for d, c in out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("photo")
    ap.add_argument("--mask")
    ap.add_argument("--box", help="left,top,right,bottom")
    ap.add_argument("--cols", type=int, default=64)
    ap.add_argument("--rows", type=int, default=58)
    args = ap.parse_args()

    img = Image.open(args.photo).convert("L")
    mask = Image.open(args.mask).convert("L").resize(img.size) if args.mask else Image.new("L", img.size, 255)
    if args.box:
        box = tuple(int(v) for v in args.box.split(","))
        img, mask = img.crop(box), mask.crop(box)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=160, threshold=2))
    small = img.resize((args.cols, args.rows), Image.BOX)
    small = small.filter(ImageFilter.UnsharpMask(radius=2, percent=120, threshold=0))
    lum = np.asarray(small, float) / 255
    fg = np.asarray(mask.resize((args.cols, args.rows), Image.BOX), float) / 255 > 0.5

    # Spread the person's tones over the whole ramp: half contrast stretch, half equalisation.
    lo, hi = np.percentile(lum[fg], [2, 98])
    stretched = np.clip((lum - lo) / max(hi - lo, 1e-6), 0, 1)
    ranks = np.searchsorted(np.sort(lum[fg]), lum, side="right") / fg.sum()
    level = 1 - (0.45 * stretched + 0.55 * ranks)  # dark parts of the photo get the dense glyphs

    ramp = glyph_ramp(RAMP)
    pick = lambda v: min(ramp, key=lambda dc: abs(dc[0] - v))[1]  # noqa: E731
    lines = ["".join(pick(0.04 + 0.96 * level[r, c]) if fg[r, c] else " " for c in range(args.cols)).rstrip()
             for r in range(args.rows)]
    (HERE / "art.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote card/art.txt ({args.cols}x{args.rows})")


if __name__ == "__main__":
    main()
