# -*- coding: utf-8 -*-
"""Render the MSIX tile assets from keyglass.ico.

    python tools/make-msix-assets.py

Writes every PNG the Store manifest references into installer/msix/assets.
Needs Pillow:  python -m pip install pillow

The source of truth is the 256px frame inside keyglass.ico, so the tiles, the
exe icon and the window icon can never drift apart. Each tile is the logo
centred on a transparent canvas with padding; the manifest's BackgroundColor
supplies the colour behind it, which is what lets Windows tint tiles to match
the user's theme on some surfaces.

The _altform-unplated variants are the same image. "Plated" means Windows
draws its own background behind the logo (taskbar, start); unplated means it
does not. With a transparent canvas both cases want identical pixels - the
separate files exist because Windows looks for them by name, not because they
have to differ.
"""
import os
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit('Pillow is missing. Run:  python -m pip install pillow')

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ICO = os.path.join(ROOT, 'keyglass.ico')
OUT = os.path.join(ROOT, 'installer', 'msix', 'assets')

# name -> (width, height, how much of the tile the logo fills)
TILES = {
    'Square44x44Logo':            (44, 44, 0.80),
    'Square71x71Logo':            (71, 71, 0.70),
    'Square150x150Logo':          (150, 150, 0.62),
    'Square310x310Logo':          (310, 310, 0.58),
    'Wide310x150Logo':            (310, 150, 0.62),
    'StoreLogo':                  (50, 50, 0.80),
}
# Square44x44Logo also ships at these exact pixel sizes, plated and unplated.
TARGET_SIZES = [16, 24, 32, 48, 256]


def source():
    im = Image.open(ICO)
    im.size = (256, 256)          # pick the largest frame in the .ico
    im.load()
    return im.convert('RGBA')


def render(logo, w, h, fill):
    """Logo centred on a transparent w x h canvas, occupying `fill` of the short side."""
    canvas = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    side = max(1, int(round(min(w, h) * fill)))
    scaled = logo.resize((side, side), Image.LANCZOS)
    canvas.alpha_composite(scaled, ((w - side) // 2, (h - side) // 2))
    return canvas


def main():
    if not os.path.exists(ICO):
        sys.exit('keyglass.ico not found at %s' % ICO)
    os.makedirs(OUT, exist_ok=True)
    logo = source()
    written = 0

    for name, (w, h, fill) in TILES.items():
        render(logo, w, h, fill).save(os.path.join(OUT, name + '.png'))
        # scale-200 is the 2x asset Windows picks on a high-DPI display.
        render(logo, w * 2, h * 2, fill).save(
            os.path.join(OUT, name + '.scale-200.png'))
        written += 2

    for size in TARGET_SIZES:
        # Below about 32px the padding costs more than it buys, so fill more.
        fill = 0.92 if size <= 32 else 0.80
        tile = render(logo, size, size, fill)
        tile.save(os.path.join(OUT, 'Square44x44Logo.targetsize-%d.png' % size))
        tile.save(os.path.join(
            OUT, 'Square44x44Logo.targetsize-%d_altform-unplated.png' % size))
        written += 2

    print('wrote %d PNGs to %s' % (written, OUT))


if __name__ == '__main__':
    main()
