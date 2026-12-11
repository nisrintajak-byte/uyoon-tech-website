#!/usr/bin/env python3
"""Resizes a cover image for the Learn page so the site stays fast.

    python3 scripts/prepare-learn-images.py <name> <cover-image>

Writes assets/learn/<name>.webp (1280x720) and prints the path to paste into learn/products.json
as "cover". Only cover images go on the website; Gumroad delivers the paid files. Needs Pillow."""
import pathlib, sys
from PIL import Image, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
if len(sys.argv) != 3:
    sys.exit(__doc__)
name, src = sys.argv[1], pathlib.Path(sys.argv[2])
if src.suffix.lower() not in {'.png', '.jpg', '.jpeg', '.webp'}:
    sys.exit('Give a PNG, JPG or WebP cover image.')
out = ROOT / 'assets' / 'learn' / f'{name}.webp'
out.parent.mkdir(parents=True, exist_ok=True)
ImageOps.fit(Image.open(src).convert('RGB'), (1280, 720), Image.LANCZOS).save(out, quality=82)
print(f'"cover": "/assets/learn/{name}.webp"')
