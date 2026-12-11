#!/usr/bin/env python3
"""Prepares product images for the Learn store so only safe, small files go on the website.

    python3 scripts/prepare-learn-images.py <product-slug> <folder-with-your-images>

Put in the folder: cover.(png|jpg) 1280x720, thumb.(png|jpg) 1000x1000, and preview images
(any other image files, in name order, max 4). The script writes to assets/learn/<slug>/:
  cover.webp  (1280x720)        thumb.webp (600x600)
  preview-1.webp ... (max 720px wide, low quality, tiled "Learn wid Uyoon" watermark)
and prints the lines to paste into learn/products.json. Needs Pillow (pip install pillow).
Never give this script a PDF and never commit a PDF: the paid files stay on Gumroad / India checkout."""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXTS = {'.png', '.jpg', '.jpeg', '.webp'}
MARK = 'Learn wid Uyoon'

def font(size):
    for f in ('DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 'arialbd.ttf', '/Library/Fonts/Arial Bold.ttf'):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()

def watermark(img):
    img = img.convert('RGBA')
    w, h = img.size
    layer = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font(max(18, w // 16))
    tw = int(d.textlength(MARK, font=f))
    step_x, step_y = tw + w // 6, max(120, h // 6)
    for row, y in enumerate(range(0, h * 2, step_y)):
        for x in range(-step_x + (row % 2) * step_x // 2, w * 2, step_x):
            d.text((x, y), MARK, font=f, fill=(15, 47, 77, 46))
    layer = layer.rotate(28, resample=Image.BICUBIC).crop((w // 2, h // 2, w // 2 + w, h // 2 + h))
    return Image.alpha_composite(img, layer).convert('RGB')

def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    slug, src = sys.argv[1], pathlib.Path(sys.argv[2])
    out = ROOT / 'assets' / 'learn' / slug
    out.mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in src.iterdir() if p.suffix.lower() in EXTS)
    if any(p.suffix.lower() == '.pdf' for p in src.iterdir()):
        print('Note: PDF files in the folder were ignored and must not be committed.')
    lines = {}
    previews = []
    for p in files:
        im = Image.open(p)
        name = p.stem.lower()
        if name == 'cover':
            im.convert('RGB').resize((1280, 720), Image.LANCZOS).save(out / 'cover.webp', quality=82)
            lines['cover'] = f'/assets/learn/{slug}/cover.webp'
        elif name in ('thumb', 'thumbnail'):
            im.convert('RGB').resize((600, 600), Image.LANCZOS).save(out / 'thumb.webp', quality=80)
            lines['thumb'] = f'/assets/learn/{slug}/thumb.webp'
        elif len(previews) < 4:
            im = im.convert('RGB')
            im.thumbnail((720, 1100), Image.LANCZOS)
            n = len(previews) + 1
            watermark(im).save(out / f'preview-{n}.webp', quality=55)
            previews.append(f'/assets/learn/{slug}/preview-{n}.webp')
    if previews:
        lines['previews'] = previews
    import json
    print('Paste into this product in learn/products.json:')
    for k, v in lines.items():
        print(f'  "{k}": {json.dumps(v)},')

if __name__ == '__main__':
    main()
