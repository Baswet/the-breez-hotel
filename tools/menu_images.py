"""Prepare the menu photographs: assets/menu-src/*.jpg -> src/menu/img/<key>.webp (1000 px) and <key>-s.webp (520 px).

One grade for every photograph so they sit together on the dark menu, as in the design references:
a little warmth, a little contrast and a soft vignette. Run once after changing a source photo:
    python tools/menu_images.py
"""
import pathlib
from PIL import Image, ImageEnhance, ImageFilter, ImageChops

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'assets' / 'menu-src'
OUT = ROOT / 'src' / 'menu' / 'img'
SIZES = {'': (1000, 64), '-s': (520, 60)}


def grade(im):
    im = ImageEnhance.Contrast(im).enhance(1.07)
    im = ImageEnhance.Color(im).enhance(1.06)
    r, g, b = im.split()
    r = r.point(lambda v: min(255, int(v * 1.035 + 2)))
    b = b.point(lambda v: int(v * 0.95))
    im = Image.merge('RGB', (r, g, b))
    # soft vignette: darken the edges by up to ~22 %
    w, h = im.size
    m = Image.new('L', (w, h), 0)
    inner = Image.new('L', (int(w * .78), int(h * .78)), 255)
    m.paste(inner, ((w - inner.width) // 2, (h - inner.height) // 2))
    m = m.filter(ImageFilter.GaussianBlur(min(w, h) * .16))
    dark = ImageEnhance.Brightness(im).enhance(.78)
    return Image.composite(im, dark, m)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in sorted(SRC.glob('*.jpg')):
        im = Image.open(f).convert('RGB')
        im = grade(im)
        for suffix, (w, q) in SIZES.items():
            c = im.copy()
            if c.width > w:
                c = c.resize((w, round(c.height * w / c.width)), Image.LANCZOS)
            c.save(OUT / f'{f.stem}{suffix}.webp', 'WEBP', quality=q, method=6)
        n += 1
    total = sum(p.stat().st_size for p in OUT.glob('*.webp'))
    print(f'{n} photographs, {total / 1e6:.2f} MB in {OUT.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
