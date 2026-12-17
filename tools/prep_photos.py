"""Prepare invitation photos: crop to 4:5, resize, encode as WebP; also make the pre-blurred hero background.

Usage: python3 -I tools/prep_photos.py <src_dir> <out_dir>
<src_dir> must contain 1.jpg ... 8.jpg (any format Pillow can read: jpg/png/webp).
Optional focal points can be set in FOCUS below (x, y as 0..1 of the image).
"""
import sys
from pathlib import Path
from PIL import Image, ImageFilter, ImageOps

src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)

FOCUS = {1: (0.55, 0.55), 5: (0.58, 0.5)}  # photo number -> focal point
CARD_W, CARD_H = 720, 900  # 4:5 story cards
HERO_W, HERO_H = 420, 760  # blurred arch background


def find(n):
    for ext in (".jpg", ".jpeg", ".png", ".webp", ".JPG", ".JPEG", ".PNG"):
        p = src / f"{n}{ext}"
        if p.exists():
            return p
    raise SystemExit(f"missing photo {n} in {src}")


def crop_to(im, w, h, focus=(0.5, 0.5)):
    im = ImageOps.exif_transpose(im).convert("RGB")
    target = w / h
    iw, ih = im.size
    if iw / ih > target:  # too wide
        cw, ch = round(ih * target), ih
    else:
        cw, ch = iw, round(iw / target)
    fx, fy = focus
    left = min(max(round(fx * iw - cw / 2), 0), iw - cw)
    top = min(max(round(fy * ih - ch / 2), 0), ih - ch)
    return im.crop((left, top, left + cw, top + ch)).resize((w, h), Image.LANCZOS)


for n in range(1, 9):
    im = Image.open(find(n))
    card = crop_to(im, CARD_W, CARD_H, FOCUS.get(n, (0.5, 0.5)))
    card.save(out / f"photo{n}.webp", "WEBP", quality=72, method=6)
    if n == 1:
        hero = crop_to(im, HERO_W, HERO_H, FOCUS.get(1, (0.5, 0.5)))
        hero = hero.filter(ImageFilter.GaussianBlur(7))
        hero.save(out / "hero-bg.webp", "WEBP", quality=62, method=6)

for p in sorted(out.glob("*.webp")):
    print(p.name, p.stat().st_size)
