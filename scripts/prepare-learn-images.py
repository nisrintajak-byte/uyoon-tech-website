#!/usr/bin/env python3
"""Turns a 1280x720 cover into a small WebP for the Learn page (800x450, loads fast on mobile data).

    python3 scripts/prepare-learn-images.py <slug> <cover.png>

Writes assets/learn/covers/<slug>.webp and prints the "cover" line for learn/products.json.
Only cover images go on the website; Gumroad delivers the paid files. Needs Pillow."""
import pathlib, sys
from PIL import Image, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
if len(sys.argv) != 3:
    sys.exit(__doc__)
slug, src = sys.argv[1], pathlib.Path(sys.argv[2])
if src.suffix.lower() not in {'.png', '.jpg', '.jpeg', '.webp'}:
    sys.exit('Give a PNG, JPG or WebP cover image.')
out = ROOT / 'assets' / 'learn' / 'covers' / f'{slug}.webp'
out.parent.mkdir(parents=True, exist_ok=True)
ImageOps.fit(Image.open(src).convert('RGB'), (800, 450), Image.LANCZOS).save(out, quality=80, method=6)
print(f'"cover": "/assets/learn/covers/{slug}.webp"')
