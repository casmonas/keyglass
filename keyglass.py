# -*- coding: utf-8 -*-
"""keyglass - on-screen keystroke display for screen lessons. Windows only.

Run it and a small control panel opens: start and stop capture, choose the
corner, set text size and how long a key stays up, and toggle whether plain
keys show. Settings are remembered in a keyglass.ini under %APPDATA%.

    python keyglass.py                 open the control panel
    python keyglass.py --start         open it and start capturing straight away

Global hotkeys, so you can work while the panel is hidden:

    Ctrl+Alt+S    start / stop capture
    Ctrl+Alt+A    every key / shortcuts only
    Ctrl+Alt+P    next corner
    Ctrl+Alt+Q    quit

The overlay is click-through and stays out of Alt+Tab, so it never blocks what
you are recording. OBS picks it up in a display capture.
"""
import ctypes
import os
import re
import sys
import tkinter as tk
from tkinter import colorchooser, ttk
from ctypes import wintypes

VERSION = '1.0.0'
PUBLISHER = 'Chika Dev Agency'
HOMEPAGE = 'chika.ng'

u32 = ctypes.WinDLL('user32', use_last_error=True)

APP_DIR = (os.path.dirname(sys.executable) if getattr(sys, 'frozen', False)
           else os.path.dirname(os.path.abspath(__file__)))


def _data_dir():
    """Where settings and the crash log live: %APPDATA%\\keyglass.

    Not beside the exe. An installed copy can sit in a read-only folder -
    Program Files, or inside an MSIX package - where a write beside the exe
    either fails outright or is silently redirected into a per-user virtual
    store, so settings appear to save and then behave oddly. %APPDATA% is
    writable in every case. Falls back to the app folder only if the
    environment has no APPDATA at all.
    """
    base = os.environ.get('APPDATA') or os.environ.get('LOCALAPPDATA')
    if not base:
        return APP_DIR
    d = os.path.join(base, 'keyglass')
    try:
        os.makedirs(d, exist_ok=True)
    except OSError:
        return APP_DIR
    return d


DATA_DIR = _data_dir()
INI = os.path.join(DATA_DIR, 'keyglass.ini')

# Settings used to live beside the app. Carry an old file over once, so
# upgrading from a pre-%APPDATA% build keeps the corner, size and colours.
_legacy_ini = os.path.join(APP_DIR, 'keyglass.ini')
if DATA_DIR != APP_DIR and os.path.exists(_legacy_ini) and not os.path.exists(INI):
    try:
        import shutil
        shutil.copyfile(_legacy_ini, INI)
    except OSError:
        pass

# ------------------------------------------------------------------- themes
# UI_THEMES style the control panel. CHIP_THEMES style the overlay chips, which
# are the part that ends up in the video.
UI_THEMES = {
    'dark': dict(bg='#14120f', panel='#1d1a16', line='#2f2a23', ink='#f0ebe2',
                 soft='#c3bbae', faint='#8a8278', accent='#3fc3d6', go='#5fae84',
                 on_accent='#06242a', on_go='#0f1a14', hollow='#1a1714'),
    'light': dict(bg='#e8e3da', panel='#f4f0e8', line='#d6cfc2', ink='#1a1815',
                  soft='#4a443c', faint='#8a8278', accent='#0f7b8a', go='#2f6f4f',
                  on_accent='#eafafd', on_go='#eef6f1', hollow='#ded8cd'),
}
CHIP_THEMES = {
    'ink':    ('#1a1815', '#f0ebe2'),
    'paper':  ('#f4f0e8', '#1a1815'),
    'accent': ('#0f7b8a', '#eafafd'),
    'mono':   ('#000000', '#ffffff'),
    'night':  ('#0b1221', '#cfe3ff'),
}
CHIP_ORDER = ['ink', 'paper', 'accent', 'mono', 'night', 'custom']

C = dict(UI_THEMES['dark'])          # live panel palette

DEFAULTS = {'pos': 'bl', 'size': 28, 'hold': 2.5, 'show_all': False,
            'solid': False, 'ui': 'dark', 'chip': 'ink',
            'chip_bg': '#1a1815', 'chip_fg': '#f0ebe2', 'opacity': 100}
POSITIONS = ['tl', 'tr', 'bl', 'bc', 'br']


def chip_colours(opts):
    if opts.get('chip') in CHIP_THEMES:
        return CHIP_THEMES[opts['chip']]
    return opts.get('chip_bg', '#1a1815'), opts.get('chip_fg', '#f0ebe2')


def log(msg):
    try:
        if sys.stdout:
            sys.stdout.write(msg + '\n')
            sys.stdout.flush()
    except Exception:
        pass


def resource(name):
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


def read_ini():
    import configparser
    opts = dict(DEFAULTS)
    if not os.path.exists(INI):
        return opts
    try:
        cp = configparser.ConfigParser()
        cp.read(INI, encoding='utf-8')
        g = cp['keyglass'] if cp.has_section('keyglass') else {}
        if g.get('pos') in POSITIONS:
            opts['pos'] = g['pos']
        if 'size' in g:
            opts['size'] = max(14, min(64, int(g['size'])))
        if 'hold' in g:
            opts['hold'] = max(0.5, min(8.0, float(g['hold'])))
        for k in ('show_all', 'solid'):
            if k in g:
                opts[k] = str(g[k]).strip().lower() in ('1', 'true', 'yes')
        if g.get('ui') in UI_THEMES:
            opts['ui'] = g['ui']
        if g.get('chip') in CHIP_ORDER:
            opts['chip'] = g['chip']
        for k in ('chip_bg', 'chip_fg'):
            v = str(g.get(k, '')).strip()
            if re.match(r'^#[0-9a-fA-F]{6}$', v):
                opts[k] = v
        if 'opacity' in g:
            opts['opacity'] = max(30, min(100, int(g['opacity'])))
    except Exception as e:
        log('could not read keyglass.ini (%s) - using defaults' % e)
    return opts


def write_ini(opts):
    try:
        with open(INI, 'w', encoding='utf-8') as f:
            f.write('; keyglass settings - the control panel writes this.\n'
                    '; pos: tl tr bl bc br   size: 14-64   hold: seconds\n'
                    '; ui: dark light   chip: ink paper accent mono night custom\n'
                    '; chip_bg / chip_fg: #rrggbb   opacity: 30-100\n'
                    '[keyglass]\n')
            for k in ('pos', 'size', 'hold', 'show_all', 'solid',
                      'ui', 'chip', 'chip_bg', 'chip_fg', 'opacity'):
                f.write('%s = %s\n' % (k, opts[k]))
    except Exception as e:
        log('could not write keyglass.ini (%s)' % e)


# --------------------------------------------------------------- key tables
NAMED = {
    0x08: 'Backspace', 0x09: 'Tab', 0x0D: 'Enter', 0x13: 'Pause', 0x14: 'Caps',
    0x1B: 'Esc', 0x20: 'Space', 0x21: 'PgUp', 0x22: 'PgDn', 0x23: 'End',
    0x24: 'Home', 0x25: '←', 0x26: '↑', 0x27: '→', 0x28: '↓',
    0x2C: 'PrtSc', 0x2D: 'Insert', 0x2E: 'Delete',
    0x5D: 'Menu', 0x90: 'NumLock', 0x91: 'ScrLock',
    0xBA: ';', 0xBB: '=', 0xBC: ',', 0xBD: '-', 0xBE: '.', 0xBF: '/',
    0xC0: '`', 0xDB: '[', 0xDC: '\\', 0xDD: ']', 0xDE: "'",
    0x6A: 'Num *', 0x6B: 'Num +', 0x6D: 'Num -', 0x6E: 'Num .', 0x6F: 'Num /',
}
for _i in range(24):
    NAMED[0x70 + _i] = 'F%d' % (_i + 1)
for _i in range(10):
    NAMED[0x60 + _i] = 'Num %d' % _i

SPECIAL = set(list(range(0x70, 0x88)) + [
    0x08, 0x09, 0x0D, 0x1B, 0x21, 0x22, 0x23, 0x24,
    0x25, 0x26, 0x27, 0x28, 0x2D, 0x2E,
])

MODS = [(0xA2, 'Ctrl'), (0xA3, 'Ctrl'), (0xA4, 'Alt'), (0xA5, 'Alt'),
        (0xA0, 'Shift'), (0xA1, 'Shift'), (0x5B, 'Win'), (0x5C, 'Win')]
MOD_VKS = set(v for v, _ in MODS) | {0x10, 0x11, 0x12}
ORDER = ['Ctrl', 'Alt', 'Shift', 'Win']


def down(vk):
    return bool(u32.GetAsyncKeyState(vk) & 0x8000)


def key_name(vk):
    if vk in NAMED:
        return NAMED[vk]
    if 0x30 <= vk <= 0x5A:
        return chr(vk)
    return None


def held_mods():
    out = []
    for vk, name in MODS:
        if down(vk) and name not in out:
            out.append(name)
    return [m for m in ORDER if m in out]


def dark_titlebar(win):
    """Windows 10 2004+ will paint a window's title bar dark if asked."""
    try:
        dwm = ctypes.WinDLL('dwmapi')
        hwnd = wintypes.HWND(int(win.winfo_id()))
        # the window Tk reports is a child; the title bar belongs to its root
        top = u32.GetAncestor(hwnd, 2) or hwnd       # GA_ROOT
        on = ctypes.c_int(1)
        for attr in (20, 19):                        # 20 current, 19 older builds
            if dwm.DwmSetWindowAttribute(top, attr, ctypes.byref(on),
                                         ctypes.sizeof(on)) == 0:
                break
    except Exception:
        pass


def work_area(fallback_w, fallback_h):
    class RECT(ctypes.Structure):
        _fields_ = [('left', ctypes.c_long), ('top', ctypes.c_long),
                    ('right', ctypes.c_long), ('bottom', ctypes.c_long)]
    r = RECT()
    if u32.SystemParametersInfoW(0x0030, 0, ctypes.byref(r), 0):
        return r.left, r.top, r.right, r.bottom
    return 0, 0, fallback_w, fallback_h


# ------------------------------------------------------------------ overlay
class Overlay(object):
    """The click-through chip window the viewer sees."""
    KEY = '#010203'

    def __init__(self, master, size=28, hold=2.5, pos='bl', solid=False,
                 chip_bg='#1a1815', chip_fg='#f0ebe2', opacity=100, margin=48):
        self.master = master
        self.size, self.hold, self.pos = size, hold, pos
        self.solid, self.margin = solid, margin
        self.chip_bg, self.chip_fg, self.opacity = chip_bg, chip_fg, opacity
        self.items = []
        self.win = None
        self.build()

    # -- window ------------------------------------------------------------
    def build(self):
        bg = self.chip_bg if self.solid else self.KEY
        self.win = tk.Toplevel(self.master)
        self.win.title('keyglass overlay')
        self.win.overrideredirect(True)
        self.win.attributes('-topmost', True)
        self.win.configure(bg=bg)
        self.box = tk.Frame(self.win, bg=bg)
        self.box.pack()
        self.win.update_idletasks()
        self._style()
        self.win.withdraw()

    def _style(self):
        GWL_EXSTYLE = -20
        LAYERED, TRANSPARENT = 0x00080000, 0x00000020
        NOACTIVATE, TOOLWINDOW = 0x08000000, 0x00000080
        hwnd = wintypes.HWND(self.win.winfo_id())
        wide = hasattr(u32, 'GetWindowLongPtrW')
        getl = u32.GetWindowLongPtrW if wide else u32.GetWindowLongW
        setl = u32.SetWindowLongPtrW if wide else u32.SetWindowLongW
        num = ctypes.c_longlong if wide else ctypes.c_long
        getl.restype, getl.argtypes = num, [wintypes.HWND, ctypes.c_int]
        setl.restype, setl.argtypes = num, [wintypes.HWND, ctypes.c_int, num]
        setl(hwnd, GWL_EXSTYLE,
             getl(hwnd, GWL_EXSTYLE) | LAYERED | TRANSPARENT | NOACTIVATE | TOOLWINDOW)

        # Re-applying LAYERED clears the layered attributes, and asking Tk for an
        # unchanged -transparentcolor is a no-op, so set the key ourselves or the
        # window is never painted.
        sla = u32.SetLayeredWindowAttributes
        sla.argtypes = [wintypes.HWND, wintypes.DWORD, ctypes.c_ubyte, wintypes.DWORD]
        sla.restype = wintypes.BOOL
        a = int(max(30, min(100, self.opacity)) * 2.55)
        if self.solid:
            sla(hwnd, wintypes.DWORD(0), a, 0x2)
        else:
            r, g, b = (int(self.KEY[i:i + 2], 16) for i in (1, 3, 5))
            if not sla(hwnd, wintypes.DWORD(r | (g << 8) | (b << 16)), a, 0x1 | 0x2):
                log('colour key failed - using a solid panel')
                self.solid = True
                self.rebuild()

    def rebuild(self):
        texts = [lab.cget('text') for lab, _ in self.items]
        shown = self.win is not None and self.win.state() != 'withdrawn'
        if self.win is not None:
            self.win.destroy()
        self.items = []
        self.build()
        if shown:
            self.show()
        for t in texts:
            self.add(t)

    # -- state -------------------------------------------------------------
    def show(self):
        self.win.deiconify()
        self.place()

    def hide(self):
        self.clear()
        self.win.withdraw()

    def clear(self):
        for lab, _ in self.items:
            lab.destroy()
        self.items = []

    def set_solid(self, solid):
        if solid != self.solid:
            self.solid = solid
            self.rebuild()

    def set_chip(self, bg, fg):
        self.chip_bg, self.chip_fg = bg, fg
        if self.solid:
            self.rebuild()           # the window background is the chip colour
            return
        for lab, _ in self.items:
            lab.configure(bg=bg, fg=fg)

    def set_opacity(self, pct):
        self.opacity = pct
        if self.win is not None:
            self._style()

    def set_size(self, size):
        self.size = size
        for lab, _ in self.items:
            lab.configure(font=('Segoe UI Semibold', self.size))
        self.place()

    def set_pos(self, pos):
        self.pos = pos
        self.place()

    # -- chips -------------------------------------------------------------
    def add(self, text):
        import time as _t
        lab = tk.Label(self.box, text=text, bg=self.chip_bg, fg=self.chip_fg,
                       font=('Segoe UI Semibold', self.size), padx=18, pady=8)
        lab.pack(anchor='w', pady=(6, 0))
        self.items.append([lab, _t.time() + self.hold])
        while len(self.items) > 4:
            self.items.pop(0)[0].destroy()
        self.place()

    def expire(self):
        import time as _t
        now, keep = _t.time(), []
        for lab, exp in self.items:
            if now > exp:
                lab.destroy()
            else:
                keep.append([lab, exp])
        if len(keep) != len(self.items):
            self.items = keep
            self.place()

    def place(self):
        if self.win is None:
            return
        self.win.update_idletasks()
        # winfo_width/height read 1 until the window is mapped, which put the
        # overlay off the bottom of the screen; the requested size is correct.
        w = max(self.win.winfo_reqwidth(), self.win.winfo_width(), 1)
        h = max(self.win.winfo_reqheight(), self.win.winfo_height(), 1)
        left, top, right, bottom = work_area(self.win.winfo_screenwidth(),
                                             self.win.winfo_screenheight())
        m = self.margin
        x, y = left + m, bottom - h - m
        if self.pos == 'br':
            x = right - w - m
        elif self.pos == 'tl':
            y = top + m
        elif self.pos == 'tr':
            x, y = right - w - m, top + m
        elif self.pos == 'bc':
            x = left + (right - left - w) // 2
        self.win.geometry('+%d+%d' % (max(left, min(x, right - w)),
                                      max(top, min(y, bottom - h))))


# ---------------------------------------------------------------- the panel
class Panel(object):
    """The window you actually drive."""

    def __init__(self, opts):
        self.opts = dict(opts)
        self.capturing = False
        self.prev = set()
        self.vars = {}

        self.root = tk.Tk()
        self.root.title('keyglass')
        self.root.configure(bg=C['bg'])
        self.root.resizable(False, False)
        try:
            self.root.iconbitmap(resource('keyglass.ico'))
        except Exception:
            pass
        self.root.protocol('WM_DELETE_WINDOW', self.quit)

        self.root.update_idletasks()
        dark_titlebar(self.root)
        self.root.after(80, self.fit_to_screen)

        self.style_ttk()

        cb, cf = chip_colours(self.opts)
        self.overlay = Overlay(self.root, size=self.opts['size'],
                               hold=self.opts['hold'], pos=self.opts['pos'],
                               solid=self.opts['solid'], chip_bg=cb, chip_fg=cf,
                               opacity=self.opts['opacity'])
        self.build()
        self.root.after(16, self.tick)

    # -- little widget helpers --------------------------------------------
    def heading(self, parent, text):
        tk.Label(parent, text=text, bg=C['bg'], fg=C['faint'],
                 font=('Segoe UI', 8, 'bold'), anchor='w'
                 ).pack(fill='x', padx=18, pady=(11, 4))

    def check(self, parent, text, key, note=None):
        var = tk.BooleanVar(value=self.opts[key])
        cb = tk.Checkbutton(parent, text=text, variable=var, anchor='w',
                            bg=C['bg'], fg=C['ink'], selectcolor=C['panel'],
                            activebackground=C['bg'], activeforeground=C['ink'],
                            highlightthickness=0, bd=0, padx=0,
                            font=('Segoe UI', 10),
                            command=lambda: self.set(key, var.get()))
        cb.pack(fill='x', padx=16)
        self.vars[key] = var
        if note:
            tk.Label(parent, text=note, bg=C['bg'], fg=C['faint'], anchor='w',
                     justify='left', font=('Segoe UI', 8), wraplength=268
                     ).pack(fill='x', padx=38, pady=(0, 2))
        return var

    def slider(self, parent, key, lo, hi, step, suffix=''):
        row = tk.Frame(parent, bg=C['bg'])
        row.pack(fill='x', padx=16)
        val = tk.Label(row, text='', bg=C['bg'], fg=C['accent'], width=5, anchor='e',
                       font=('Consolas', 10, 'bold'))
        val.pack(side='right')

        def on(v):
            v = round(float(v) * 2) / 2 if step < 1 else int(round(float(v)))
            self.set(key, v)
            val.configure(text=('%.1f%s' % (v, suffix)) if step < 1
                          else ('%d%s' % (v, suffix)))
        s = ttk.Scale(row, from_=lo, to=hi, orient='horizontal',
                      command=on, length=206, style='Key.Horizontal.TScale')
        s.set(self.opts[key])
        s.pack(side='left')
        on(self.opts[key])

    # -- layout ------------------------------------------------------------
    def build(self):
        r = self.root

        # start / stop
        self.btn = tk.Button(r, text='Start capture', command=self.toggle,
                             bg=C['go'], fg=C['on_go'], activebackground=C['go'],
                             activeforeground=C['on_go'], relief='flat', bd=0,
                             font=('Segoe UI Semibold', 13), pady=9, cursor='hand2')
        self.btn.pack(fill='x', padx=16, pady=(12, 5))

        self.status = tk.Label(r, text='', bg=C['bg'], fg=C['faint'], anchor='w',
                               font=('Segoe UI', 9))
        self.status.pack(fill='x', padx=18)

        # corner picker
        self.heading(r, 'CORNER')
        # One row, not a 3x3 map. The map spent three rows to place five
        # buttons, and its whole middle row was empty - the panel is tall
        # enough to be clipped on a 1080p screen, and that was dead height.
        # Each glyph already draws its own corner, so the spatial cue
        # survives the flattening. A gap keeps top and bottom readable as
        # two groups.
        grid = tk.Frame(r, bg=C['bg'])
        grid.pack(padx=16, anchor='w')
        self.corner_btns = {}
        marks = [('tl', '◰'), ('tr', '◳'), (None, None),
                 ('bl', '◱'), ('bc', '▬'), ('br', '◲')]
        for col, (pos, mark) in enumerate(marks):
            if pos is None:
                tk.Frame(grid, bg=C['bg'], width=14
                         ).grid(row=0, column=col)
                continue
            b = tk.Button(grid, text=mark, width=3, relief='flat', bd=0,
                          font=('Segoe UI', 13), cursor='hand2',
                          command=lambda pos=pos: self.set('pos', pos))
            b.grid(row=0, column=col, padx=2, pady=2, ipady=1)
            self.corner_btns[pos] = b

        self.heading(r, 'TEXT SIZE')
        self.slider(r, 'size', 14, 64, 1, ' px')
        self.heading(r, 'HOLD ON SCREEN')
        self.slider(r, 'hold', 0.5, 8.0, 0.5, ' s')

        # ---- chip theme ------------------------------------------------
        self.heading(r, 'KEY STYLE')
        sw = tk.Frame(r, bg=C['bg'])
        sw.pack(fill='x', padx=16)
        self.chip_btns = {}
        for name in CHIP_ORDER:
            if name == 'custom':
                bg, fg = self.opts['chip_bg'], self.opts['chip_fg']
            else:
                bg, fg = CHIP_THEMES[name]
            b = tk.Label(sw, text='Aa' if name != 'custom' else '\u270e',
                         bg=bg, fg=fg, font=('Segoe UI Semibold', 11),
                         width=4, pady=5, cursor='hand2',
                         highlightthickness=2, bd=0)
            b.pack(side='left', padx=(0, 5))
            b.bind('<Button-1>', lambda e, n=name: self.pick_chip(n))
            self.chip_btns[name] = b

        self.custom_row = tk.Frame(r, bg=C['bg'])
        tk.Button(self.custom_row, text='Background\u2026',
                  command=lambda: self.pick_colour('chip_bg'),
                  bg=C['panel'], fg=C['soft'], activebackground=C['line'],
                  activeforeground=C['ink'], relief='flat', bd=0,
                  font=('Segoe UI', 9), pady=5, cursor='hand2'
                  ).pack(side='left', expand=True, fill='x', padx=(0, 4))
        tk.Button(self.custom_row, text='Text\u2026',
                  command=lambda: self.pick_colour('chip_fg'),
                  bg=C['panel'], fg=C['soft'], activebackground=C['line'],
                  activeforeground=C['ink'], relief='flat', bd=0,
                  font=('Segoe UI', 9), pady=5, cursor='hand2'
                  ).pack(side='left', expand=True, fill='x', padx=(4, 0))

        self.heading(r, 'OPACITY')
        self.slider(r, 'opacity', 30, 100, 1, ' %')

        self.heading(r, 'WHAT TO SHOW')
        self.check(r, 'Every key', 'show_all',
                   'Off: shortcuts and special keys only.')
        self.check(r, 'Solid background', 'solid',
                   'If the transparent chips ever look wrong.')

        self.heading(r, 'PANEL')
        ui = tk.Frame(r, bg=C['bg'])
        ui.pack(fill='x', padx=16)
        self.ui_btns = {}
        for name, label in (('dark', 'Dark'), ('light', 'Light')):
            b = tk.Button(ui, text=label, relief='flat', bd=0,
                          font=('Segoe UI', 9), pady=6, cursor='hand2',
                          command=lambda n=name: self.set('ui', n))
            b.pack(side='left', expand=True, fill='x', padx=(0, 5))
            self.ui_btns[name] = b

        tk.Frame(r, bg=C['line'], height=1).pack(fill='x', padx=16, pady=(10, 0))
        self.hide_btn = tk.Button(r, text='Hide this panel', command=self.hide_panel,
                                  bg=C['panel'], fg=C['soft'], activebackground=C['line'],
                                  activeforeground=C['ink'], relief='flat', bd=0,
                                  font=('Segoe UI', 9), pady=7, cursor='hand2')
        self.hide_btn.pack(fill='x', padx=16, pady=(9, 3))
        tk.Label(r, text='Ctrl+Alt+S start/stop  ·  Ctrl+Alt+A every key\n'
                         'Ctrl+Alt+P corner  ·  Ctrl+Alt+Q quit',
                 bg=C['bg'], fg=C['faint'], font=('Segoe UI', 8), justify='left', anchor='w'
                 ).pack(fill='x', padx=18, pady=(0, 8))

        # There is no About box and no settings screen, so this line is the
        # only place the app says who made it and which version you are on -
        # which is the first thing anyone asks when reporting a problem.
        tk.Label(r, text='keyglass %s  ·  by %s  ·  %s' % (VERSION, PUBLISHER, HOMEPAGE),
                 bg=C['bg'], fg=C['faint'], font=('Segoe UI', 8), justify='left', anchor='w'
                 ).pack(fill='x', padx=18, pady=(0, 10))

        self.refresh()

    # -- state -------------------------------------------------------------
    def set(self, key, value):
        if self.opts.get(key) == value:
            return
        self.opts[key] = value
        if key == 'pos':
            self.overlay.set_pos(value)
        elif key == 'size':
            self.overlay.set_size(value)
        elif key == 'hold':
            self.overlay.hold = value
        elif key == 'solid':
            self.overlay.set_solid(value)
        elif key == 'opacity':
            self.overlay.set_opacity(value)
        elif key in ('chip', 'chip_bg', 'chip_fg'):
            self.overlay.set_chip(*chip_colours(self.opts))
        elif key == 'ui':
            C.update(UI_THEMES[value])
            self.rebuild_ui()
            write_ini(self.opts)
            return
        self.refresh()
        write_ini(self.opts)
        if key in ('pos', 'size', 'solid', 'chip', 'chip_bg', 'chip_fg',
                   'opacity') and not self.capturing:
            self.sample()

    def pick_chip(self, name):
        if name == 'custom':
            self.set('chip', 'custom')
        else:
            self.set('chip', name)

    def pick_colour(self, key):
        start = self.opts[key]
        rgb, hexval = colorchooser.askcolor(color=start, parent=self.root,
                                            title='keyglass \u2014 ' +
                                            ('key background' if key == 'chip_bg'
                                             else 'key text'))
        if hexval:
            self.opts['chip'] = 'custom'
            self.set(key, hexval)
            self.set('chip', 'custom')
            self.refresh()

    def fit_to_screen(self):
        """The panel must not be taller than the usable desktop, or Windows
        clips the bottom off and the hotkey list disappears."""
        self.root.update_idletasks()
        need = self.root.winfo_reqheight()
        _, top, _, bottom = work_area(self.root.winfo_screenwidth(),
                                      self.root.winfo_screenheight())
        room = bottom - top - 48            # title bar and a little breathing space
        if need > room:
            log('panel wants %dpx but only %dpx fits - check the layout' % (need, room))
        if self.root.winfo_rooty() + need > bottom:
            self.root.geometry('+%d+%d' % (self.root.winfo_rootx(),
                                           max(top, bottom - need - 40)))

    def rebuild_ui(self):
        for w in self.root.winfo_children():
            if w is not self.overlay.win:
                w.destroy()
        self.vars = {}
        self.root.configure(bg=C['bg'])
        self.style_ttk()
        self.build()
        self.root.after(80, self.fit_to_screen)

    def style_ttk(self):
        st = ttk.Style(self.root)
        st.theme_use('clam')          # the only built-in theme that honours colours
        st.configure('Key.Horizontal.TScale', background=C['bg'],
                     troughcolor=C['panel'], bordercolor=C['line'],
                     darkcolor=C['accent'], lightcolor=C['accent'],
                     arrowcolor=C['ink'], gripcount=0)
        st.map('Key.Horizontal.TScale', background=[('active', C['bg'])],
               darkcolor=[('active', C['accent'])],
               lightcolor=[('active', C['accent'])])

    def sample(self):
        """Show a chip so size and corner can be judged without capturing."""
        self.overlay.show()
        self.overlay.clear()
        self.overlay.add('Ctrl + Home')
        self.root.after(int(self.opts['hold'] * 1000) + 60, self.after_sample)

    def after_sample(self):
        if not self.capturing:
            self.overlay.hide()

    def refresh(self):
        for key, var in self.vars.items():
            if var.get() != self.opts[key]:
                var.set(self.opts[key])     # a hotkey changed it behind the UI
        for p, b in self.corner_btns.items():
            on = (p == self.opts['pos'])
            b.configure(bg=C['accent'] if on else C['panel'],
                        fg=C['on_accent'] if on else C['soft'],
                        activebackground=C['accent'] if on else C['line'],
                        activeforeground=C['on_accent'] if on else C['ink'])
        for name, b in self.chip_btns.items():
            if name == 'custom':
                b.configure(bg=self.opts['chip_bg'], fg=self.opts['chip_fg'])
            on = (name == self.opts['chip'])
            b.configure(highlightbackground=C['accent'] if on else C['bg'],
                        highlightcolor=C['accent'] if on else C['bg'])
        if self.opts['chip'] == 'custom':
            self.custom_row.pack(fill='x', padx=16, pady=(8, 0))
        else:
            self.custom_row.pack_forget()
        for name, b in self.ui_btns.items():
            on = (name == self.opts['ui'])
            b.configure(bg=C['accent'] if on else C['panel'],
                        fg=C['on_accent'] if on else C['soft'],
                        activebackground=C['accent'] if on else C['line'],
                        activeforeground=C['on_accent'] if on else C['ink'])

        if self.capturing:
            self.btn.configure(text='Stop capture', bg=C['accent'], fg=C['on_accent'],
                               activebackground=C['accent'],
                               activeforeground=C['on_accent'])
            self.status.configure(
                text='Capturing — %s' % ('every key' if self.opts['show_all']
                                              else 'shortcuts and special keys'),
                fg=C['go'])
        else:
            self.btn.configure(text='Start capture', bg=C['go'], fg=C['on_go'],
                               activebackground=C['go'], activeforeground=C['on_go'])
            self.status.configure(text='Not capturing', fg=C['faint'])

    def toggle(self):
        self.capturing = not self.capturing
        if self.capturing:
            self.prev = set()
            self.overlay.show()
            self.overlay.clear()
            self.overlay.add('keyglass on')
        else:
            self.overlay.hide()
        self.refresh()

    def hide_panel(self):
        self.root.iconify()

    def quit(self):
        write_ini(self.opts)
        self.root.destroy()

    # -- the loop ----------------------------------------------------------
    def tick(self):
        mods = held_mods()
        now = set()
        for vk in range(0x08, 0xFF):
            if vk in MOD_VKS or not down(vk):
                continue
            now.add(vk)
            if vk in self.prev:
                continue                      # auto-repeat
            name = key_name(vk)
            if not name:
                continue
            if 'Ctrl' in mods and 'Alt' in mods and self.hotkey(vk):
                continue
            if not self.capturing:
                continue
            chord = ' + '.join(mods + [name]) if mods else name
            if mods or self.opts['show_all'] or vk in SPECIAL:
                self.overlay.add(chord)
                log('  ' + chord)
            else:
                log('  %s  (hidden - turn on "Every key" to show these)' % chord)
        self.prev = now
        self.overlay.expire()
        try:
            self.root.after(16, self.tick)
        except tk.TclError:
            pass

    def hotkey(self, vk):
        if vk == 0x51:                                   # Q
            self.quit(); return True
        if vk == 0x53:                                   # S
            self.toggle(); return True
        if vk == 0x41:                                   # A
            self.set('show_all', not self.opts['show_all'])
            if self.capturing:
                self.overlay.add('every key: ' + ('on' if self.opts['show_all'] else 'off'))
            return True
        if vk == 0x50:                                   # P
            self.set('pos', POSITIONS[(POSITIONS.index(self.opts['pos']) + 1)
                                      % len(POSITIONS)])
            return True
        return False


def main(argv):
    opts = read_ini()
    start = False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ('-h', '--help', '/?'):
            log(__doc__); return
        elif a == '--start':
            start = True
        elif a == '--all':
            opts['show_all'] = True
        elif a == '--solid':
            opts['solid'] = True
        elif a == '--pos':
            i += 1; opts['pos'] = argv[i]
        elif a == '--size':
            i += 1; opts['size'] = int(argv[i])
        elif a == '--hold':
            i += 1; opts['hold'] = float(argv[i])
        else:
            log('Unknown option: %s  (try --help)' % a); return
        i += 1
    if opts['pos'] not in POSITIONS:
        opts['pos'] = 'bl'
    if not os.path.exists(INI):
        write_ini(opts)
    p = Panel(opts)
    if start:
        p.toggle()
    p.root.mainloop()


def crash(exc):
    """A windowed build has no console, so put the traceback where it can be read."""
    import traceback
    path = os.path.join(DATA_DIR, 'keyglass-error.log')
    try:
        with open(path, 'w', encoding='utf-8') as f:
            f.write('keyglass failed to start\n\n')
            traceback.print_exception(type(exc), exc, exc.__traceback__, file=f)
    except Exception:
        path = None
    try:
        u32.MessageBoxW(None, 'keyglass could not start.\n\n%s: %s%s'
                        % (type(exc).__name__, exc,
                           ('\n\nDetails: ' + path) if path else ''),
                        'keyglass', 0x10)
    except Exception:
        pass


if __name__ == '__main__':
    if not sys.platform.startswith('win'):
        sys.exit('keyglass is Windows-only.')
    try:
        main(sys.argv[1:])
    except SystemExit:
        raise
    except BaseException as e:
        crash(e)
        sys.exit(1)
