# -*- coding: utf-8 -*-
"""Draw keyglass.ico.

    python tools/make-icon.py

Writes keyglass.ico at every size Windows asks for. Run tools/make-msix-assets.py
afterwards, since the Store tiles are rendered from this file.

The mark is a keycap with an arrow on it: the key you pressed, and the fact that
it is being sent somewhere you can see. It is drawn here rather than kept as a
binary so the accent can change in one place - which is exactly what happened
when keyglass took its own colour instead of inheriting the chika.ng orange.

Everything is proportional to the canvas, so the 16px icon is the same drawing
rather than a blurry downsample of the 256px one. Each size is drawn at 8x and
reduced with LANCZOS, which keeps the outline crisp at small sizes where a
hairline would otherwise disappear.
"""
import os
import sys

try:
    from PIL import Image, ImageDraw
except ImportError:
    sys.exit('Pillow is missing. Run:  python -m pip install pillow')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'keyglass.ico')

TILE = '#14120f'        # the body of the key
CAP = '#2b2621'         # the keycap face, a touch lighter so the edge reads
ACCENT = '#3fc3d6'      # glass teal - the keycap's edge
MARK = '#f4f0e8'        # the arrow, in the same paper as the chips' text

SIZES = [16, 24, 32, 48, 64, 128, 256]
SS = 8                  # supersampling factor


def draw(px):
    """One icon, drawn at px*SS then reduced."""
    n = px * SS
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # the key body
    d.rounded_rectangle([0, 0, n - 1, n - 1], radius=n * 0.22, fill=TILE)

    # the keycap face, inset, with an accent edge
    pad = n * 0.15
    edge = max(SS, int(round(n * 0.018)))
    d.rounded_rectangle([pad, pad, n - pad, n - pad], radius=n * 0.11,
                        fill=CAP, outline=ACCENT, width=edge)

    # the arrow: a shaft and a head, centred on the cap
    mid = n / 2.0
    x0, x1 = n * 0.29, n * 0.555            # shaft
    tip = n * 0.735                         # head point
    half = n * 0.048                        # shaft half-thickness
    wing = n * 0.118                        # head half-height
    d.rectangle([x0, mid - half, x1, mid + half], fill=MARK)
    d.polygon([(x1 - n * 0.004, mid - wing), (x1 - n * 0.004, mid + wing), (tip, mid)],
              fill=MARK)

    return im.resize((px, px), Image.LANCZOS)


def main():
    frames = [draw(s) for s in SIZES]
    # Pillow writes every requested size from the largest image unless each is
    # supplied; append_images gives it the ones drawn at their own scale.
    frames[-1].save(OUT, format='ICO',
                    sizes=[(s, s) for s in SIZES],
                    append_images=frames[:-1])
    print('wrote %s  (%s)' % (OUT, ', '.join('%dpx' % s for s in SIZES)))


if __name__ == '__main__':
    main()
