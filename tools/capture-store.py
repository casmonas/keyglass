# -*- coding: utf-8 -*-
"""Render the Microsoft Store listing images.

    python tools/capture-store.py

Writes design/store/:
    01-panel-dark.png      02-chips-dark.png      03-styles-dark.png   (1366x768)
    01-panel-light.png     02-chips-light.png     03-styles-light.png
    hero-16x9.png          (3840x2160)
    logo-poster-9x16.png   (1440x2160)
    store-logo-300.png     (300x300)     Partner Center "Store logos"
    store-hero-1920.png    (1920x1080)
    store-hero-2400.png    (2400x1200)   the 2:1 "super hero" shape

The three screenshots contain REAL pixels of the running app, captured from the
live windows - a Store screenshot that was drawn rather than captured would be
a lie, however pretty. Only the backdrop and the captions around them are drawn.

Two things make that harder than it sounds.

The overlay is a layered window, and ImageGrab/BitBlt cannot see layered
windows at all: they return the desktop behind it. PrintWindow with
PW_RENDERFULLCONTENT can, and is what is used here.

PrintWindow also needs the window to have been composited at least once. A
window that was just created, or was withdrawn a moment ago, renders as a
uniform rectangle. settle() below deiconifies, lifts, and pumps the event loop
for several frames before any capture, and capture() refuses to return an image
whose pixels are all one colour - which is what a silent failure looks like.

Screenshots are 1366x768, which is a size the Store accepts, and are composed
at the app's native resolution so the text is sharp rather than an upscale of a
small window. The hero and poster are marketing art, drawn at full size.
"""
import ctypes
import io
import os
import sys
import time
from ctypes import wintypes

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit('Pillow is missing. Run:  python -m pip install pillow')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'design', 'store')
FONTS = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts')

u32 = ctypes.WinDLL('user32', use_last_error=True)
g32 = ctypes.WinDLL('gdi32', use_last_error=True)
PW_RENDERFULLCONTENT = 0x2
GA_ROOT = 2

SHOT = (1366, 768)
HERO = (3840, 2160)
POSTER = (1440, 2160)

DARK = dict(bg='#0d0b09', ink='#f0ebe2', faint='#8a8278', accent='#3fc3d6',
            surface='#2e2821', chip='paper')
LIGHT = dict(bg='#e8e3da', ink='#1a1815', faint='#8a8278', accent='#0f7b8a',
             surface='#cfc7b8', chip='ink')


# ----------------------------------------------------------------- capture

class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [('biSize', wintypes.DWORD), ('biWidth', ctypes.c_long),
                ('biHeight', ctypes.c_long), ('biPlanes', wintypes.WORD),
                ('biBitCount', wintypes.WORD), ('biCompression', wintypes.DWORD),
                ('biSizeImage', wintypes.DWORD), ('biXPelsPerMeter', ctypes.c_long),
                ('biYPelsPerMeter', ctypes.c_long), ('biClrUsed', wintypes.DWORD),
                ('biClrImportant', wintypes.DWORD)]


def settle(root, win, frames=8):
    """Make a window real enough for PrintWindow to have something to draw."""
    win.deiconify()
    win.lift()
    for _ in range(frames):
        root.update()
        time.sleep(0.05)


def capture(win, what):
    """The window's own pixels, layered or not. Raises if the result is blank."""
    hwnd = u32.GetAncestor(wintypes.HWND(win.winfo_id()), GA_ROOT) or win.winfo_id()
    rect = wintypes.RECT()
    u32.GetWindowRect(wintypes.HWND(hwnd), ctypes.byref(rect))
    w, h = rect.right - rect.left, rect.bottom - rect.top
    if w <= 0 or h <= 0:
        raise RuntimeError('%s has no rectangle to capture' % what)

    hdc = u32.GetWindowDC(wintypes.HWND(hwnd))
    mdc = g32.CreateCompatibleDC(hdc)
    bmp = g32.CreateCompatibleBitmap(hdc, w, h)
    g32.SelectObject(mdc, bmp)
    u32.PrintWindow(wintypes.HWND(hwnd), mdc, PW_RENDERFULLCONTENT)

    bi = BITMAPINFOHEADER()
    bi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bi.biWidth, bi.biHeight = w, -h              # negative height: top-down rows
    bi.biPlanes, bi.biBitCount, bi.biCompression = 1, 32, 0
    buf = ctypes.create_string_buffer(w * h * 4)
    g32.GetDIBits(mdc, bmp, 0, h, buf, ctypes.byref(bi), 0)
    g32.DeleteObject(bmp)
    g32.DeleteDC(mdc)
    u32.ReleaseDC(wintypes.HWND(hwnd), hdc)

    im = Image.frombuffer('RGBA', (w, h), buf, 'raw', 'BGRA', 0, 1).convert('RGB')
    spread = max(hi - lo for lo, hi in im.getextrema())
    if spread < 8:
        raise RuntimeError('%s captured as a flat colour - it had not been '
                           'composited yet, or it is not really on screen' % what)
    return im


def keyed_out(im, key='#010203', tol=12):
    """Drop the overlay's colour-key background, leaving just the chips."""
    kr, kg, kb = (int(key[i:i + 2], 16) for i in (1, 3, 5))
    im = im.convert('RGBA')
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, _ = px[x, y]
            if abs(r - kr) <= tol and abs(g - kg) <= tol and abs(b - kb) <= tol:
                px[x, y] = (0, 0, 0, 0)
    return im.crop(im.getbbox() or (0, 0, w, h))


# ----------------------------------------------------------------- drawing

def font(size, bold=False):
    for name in (('seguisb.ttf', 'segoeuib.ttf') if bold else ('segoeui.ttf',)):
        path = os.path.join(FONTS, name)
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def canvas(size, theme):
    return Image.new('RGB', size, theme['bg'])


def shadowed(base, art, xy, blur=28):
    """Paste art with a soft drop shadow, so a captured window sits on the page."""
    from PIL import ImageFilter
    x, y = xy
    shadow = Image.new('RGBA', base.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([x + 6, y + 14, x + art.size[0] + 6, y + art.size[1] + 14],
                         radius=18, fill=(0, 0, 0, 120))
    shadow = shadow.filter(ImageFilter.GaussianBlur(blur))
    base.paste(Image.alpha_composite(base.convert('RGBA'), shadow).convert('RGB'), (0, 0))
    base.paste(art, (x, y), art if art.mode == 'RGBA' else None)


def footage(im, box, theme):
    """A neutral stand-in for the thing being recorded.

    Chips are designed to sit over other software, so showing them against the
    page background is both unflattering and misleading: ink chips vanish into
    a near-black canvas, and the mono style - which is pure black by definition
    - disappears entirely. A mid-tone surface shows every style honestly.
    """
    ImageDraw.Draw(im).rounded_rectangle(box, radius=16, fill=theme['surface'])


def caption(im, theme, title, sub, x, y, title_px=52, sub_px=26):
    d = ImageDraw.Draw(im)
    d.text((x, y), title, font=font(title_px, True), fill=theme['ink'])
    for i, line in enumerate(sub.split('\n')):
        d.text((x, y + title_px + 18 + i * (sub_px + 10)),
               line, font=font(sub_px), fill=theme['faint'])


# ----------------------------------------------------------------- scenes

def build(ns, theme_name):
    opts = dict(ns['DEFAULTS'])
    opts['ui'] = theme_name
    opts['size'] = 30
    ns['C'].update(ns['UI_THEMES'][theme_name])
    panel = ns['Panel'](opts)
    panel.root.geometry('+60+60')
    settle(panel.root, panel.root)
    return panel


def chips(panel, texts, chip=None, size=30):
    ov = panel.overlay
    if chip:
        ov.set_chip(*ns_chip(chip))
    ov.set_size(size)
    for item in list(ov.items):
        item[0].destroy()
    ov.items = []
    for t in texts:
        ov.add(t)
    settle(panel.root, ov.win)
    return keyed_out(capture(ov.win, 'overlay'))


def ns_chip(name):
    return NS['CHIP_THEMES'][name]


def main():
    global NS
    os.makedirs(OUT, exist_ok=True)
    src = io.open(os.path.join(ROOT, 'keyglass.py'), encoding='utf-8').read()
    NS = {'__name__': 'capture', '__file__': os.path.join(ROOT, 'keyglass.py')}
    exec(compile(src, 'keyglass.py', 'exec'), NS)
    version = NS['VERSION']
    written = []

    for theme_name, theme in (('dark', DARK), ('light', LIGHT)):
        panel = build(NS, theme_name)

        # 01 - the control panel, captured whole
        shot = capture(panel.root, 'panel')
        im = canvas(SHOT, theme)
        shadowed(im, shot.convert('RGBA'), (SHOT[0] - shot.size[0] - 110,
                                            (SHOT[1] - shot.size[1]) // 2))
        caption(im, theme, 'Everything on one panel',
                'Corner, size, hold time, colour and opacity.\n'
                'No settings file, no config to learn.', 90, 250)
        p = os.path.join(OUT, '01-panel-%s.png' % theme_name)
        im.save(p); written.append(p)

        # 02 - the chips, which are what the viewer sees
        art = chips(panel, ['Ctrl + Shift + P', 'Ctrl + S', 'F5'], theme['chip'], 34)
        im = canvas(SHOT, theme)
        box = (700, 150, SHOT[0] - 80, SHOT[1] - 110)
        footage(im, box, theme)
        # bottom-left of the surface: the default corner, where they really land
        im.paste(art, (box[0] + 30, box[3] - art.size[1] - 26), art)
        caption(im, theme, 'Your viewers see the shortcut',
                'Click-through, and out of Alt+Tab, so it never\n'
                'blocks the app you are demonstrating.', 90, 250)
        p = os.path.join(OUT, '02-chips-%s.png' % theme_name)
        im.save(p); written.append(p)

        # 03 - the five chip styles, each really rendered
        im = canvas(SHOT, theme)
        caption(im, theme, 'Five styles, or your own colours',
                'Match the chips to the footage you are shooting.', 90, 150)
        band = (90, 330, SHOT[0] - 90, 470)
        footage(im, band, theme)
        mid = (band[1] + band[3]) // 2
        x = 124
        for name in ('ink', 'paper', 'accent', 'mono', 'night'):
            art = chips(panel, ['Ctrl + ' + name[0].upper()], name, 26)
            im.paste(art, (x, mid - art.size[1] // 2), art)
            ImageDraw.Draw(im).text((x, band[3] + 20), name,
                                    font=font(20), fill=theme['faint'])
            x += art.size[0] + 40
        p = os.path.join(OUT, '03-styles-%s.png' % theme_name)
        im.save(p); written.append(p)

        panel.root.destroy()

    # hero and poster: marketing art, drawn at full size
    icon = Image.open(os.path.join(ROOT, 'keyglass.ico'))
    icon.size = (256, 256)
    icon.load()
    icon = icon.convert('RGBA')

    im = canvas(HERO, DARK)
    mark = icon.resize((520, 520), Image.LANCZOS)
    im.paste(mark, (HERO[0] // 2 - 260, 540), mark)
    d = ImageDraw.Draw(im)
    for text, px, dy, fill, bold in (
            ('keyglass', 210, 1120, DARK['ink'], True),
            ('Shows the keys you press, on screen, while you record.', 76, 1460,
             DARK['faint'], False),
            ('chika.ng', 54, 1900, DARK['accent'], False)):
        f = font(px, bold)
        w = d.textbbox((0, 0), text, font=f)[2]
        d.text((HERO[0] // 2 - w // 2, dy), text, font=f, fill=fill)
    p = os.path.join(OUT, 'hero-16x9.png'); im.save(p); written.append(p)

    im = canvas(POSTER, DARK)
    mark = icon.resize((620, 620), Image.LANCZOS)
    im.paste(mark, (POSTER[0] // 2 - 310, 620), mark)
    d = ImageDraw.Draw(im)
    for text, px, dy, fill, bold in (
            ('keyglass', 170, 1360, DARK['ink'], True),
            ('On-screen keystrokes', 60, 1580, DARK['faint'], False),
            ('for screen recordings', 60, 1660, DARK['faint'], False),
            ('v%s  ·  Chika Dev Agency' % version, 40, 1880, DARK['accent'], False)):
        f = font(px, bold)
        w = d.textbbox((0, 0), text, font=f)[2]
        d.text((POSTER[0] // 2 - w // 2, dy), text, font=f, fill=fill)
    p = os.path.join(OUT, 'logo-poster-9x16.png'); im.save(p); written.append(p)

    # Partner Center asks for exact pixel sizes in its Store logos section.
    # 2400x1200 is 2:1, so it is laid out rather than cropped from the 16:9.
    p = os.path.join(OUT, 'store-logo-300.png')
    icon.resize((300, 300), Image.LANCZOS).convert('RGB').save(p)
    written.append(p)

    hero = Image.open(os.path.join(OUT, 'hero-16x9.png'))
    p = os.path.join(OUT, 'store-hero-1920.png')
    hero.resize((1920, 1080), Image.LANCZOS).save(p)
    written.append(p)

    wide = canvas((2400, 1200), DARK)
    mark = icon.resize((380, 380), Image.LANCZOS)
    wide.paste(mark, (300, 410), mark)
    d = ImageDraw.Draw(wide)
    d.text((800, 470), 'keyglass', font=font(150, True), fill=DARK['ink'])
    d.text((806, 650), 'Shows the keys you press, on screen,',
           font=font(56), fill=DARK['faint'])
    d.text((806, 722), 'while you record.', font=font(56), fill=DARK['faint'])
    d.text((806, 830), 'chika.ng', font=font(44), fill=DARK['accent'])
    p = os.path.join(OUT, 'store-hero-2400.png')
    wide.save(p)
    written.append(p)

    print('wrote %d images to %s' % (len(written), OUT))
    for p in written:
        print('  %-28s %s' % (os.path.basename(p), Image.open(p).size))


if __name__ == '__main__':
    if not sys.platform.startswith('win'):
        sys.exit('capture-store.py is Windows-only.')
    main()
