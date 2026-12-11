# keyglass

On-screen keystroke display for Windows screen recordings. Shows the keys you
press as chips in a corner of the screen, so viewers can follow along with
shortcuts they cannot see you type.

Built for recording software tutorials. It is a single Python file with no
dependencies outside the standard library, and it ships as one exe.

## What it does

A small control panel opens. Press **Start capture** and every shortcut you
press appears as a chip in the corner you chose, then fades. The overlay is
click-through and stays out of Alt+Tab, so it never gets in the way of the
thing you are recording. OBS and every other recorder pick it up in a
**display** capture.

By default only shortcuts and special keys show — `Ctrl`+`S`, `F5`, `Esc`,
`Alt`+`Tab`. Plain typing is hidden, because the viewer already sees typed text
appear in the app. **Every key** turns that off when you want it.

## Install

Grab `keyglass.exe` from [Releases](../../releases) and run it. Nothing to
install, no admin rights.

Windows will show a SmartScreen warning the first time — the exe is not code
signed. **More info → Run anyway.** If that bothers you, build it yourself:

    python -m pip install pyinstaller
    python build-app.py
    powershell -File make-shortcut.ps1     # desktop shortcut, optional

Or just run the source:

    python keyglass.py

A Microsoft Store listing is in preparation. Installing from the Store will
drop the SmartScreen warning entirely, because Store packages are signed by
Microsoft.

Needs Python 3.8+ with Tkinter, which the python.org installer includes.
Windows only — it uses Win32 layered windows and a low-level keyboard hook.

## Controls

| Control | Does |
| --- | --- |
| **Start / Stop capture** | the big button: green when idle, orange while capturing |
| **Corner** | which corner the keys appear in |
| **Text size** | 14–64 px |
| **Hold on screen** | 0.5–8 seconds before a key fades |
| **Key style** | five presets for the chips, plus **Custom** |
| **Opacity** | 30–100%, for chips over busy footage |
| **Every key** | show plain typing too, not just shortcuts — see the warning below |
| **Solid background** | opaque chips, if the transparent ones ever look wrong |
| **Panel** | dark or light, for the control panel itself |
| **Hide this panel** | minimises it; capture keeps running |

Changing the corner or size while idle flashes a sample chip, so you can judge
it without starting a capture.

### Global hotkeys

The panel will be minimised while you record, so these work from anywhere:

| Keys | Does |
| --- | --- |
| `Ctrl`+`Alt`+`S` | start / stop capture |
| `Ctrl`+`Alt`+`A` | every key / shortcuts only |
| `Ctrl`+`Alt`+`P` | next corner |
| `Ctrl`+`Alt`+`Q` | quit |

### Theming

The chips end up in the video, so they theme separately from the panel.

| Style | Chip | Use for |
| --- | --- | --- |
| **Ink** | dark chip, warm off-white text | the default; sits well on most footage |
| **Paper** | light chip, dark text | dark apps, terminals, dark-mode editors |
| **Accent** | orange | when you want the keys to be the loud thing |
| **Mono** | pure black and white | maximum contrast, small screens |
| **Night** | deep blue | editors with blue syntax themes |

**Custom** opens a colour picker for chip background and text. Both are stored
as hex and can be typed in by hand.

## Recording with it

Minimise the control panel before you record. A minimised window is not in a
display capture; a visible one is.

The overlay is a normal top-level window, so a **display** capture picks it up.
If you capture a single application window instead, either switch to a display
capture or add the overlay as a second source.

## Settings

Saved to `%APPDATA%\keyglass\keyglass.ini` and restored next time. It is a plain
ini file; the comments at the top of it list the valid values.

If the app fails to start it writes `%APPDATA%\keyglass\keyglass-error.log` and
shows a message box — a windowed build has no console to print to.

## Privacy

keyglass reads keyboard input through a Windows low-level keyboard hook, which
is the only way to see keys pressed in other applications. That input is used
to draw a chip on screen and nothing else. No keystroke is written to disk, and
the app makes no network connections of any kind — there are no network imports
in the source. The only file it writes is the settings ini above.

**One thing to know before you record.** With **Every key** switched on, the
app draws ordinary typing too, and it cannot tell a password field from any
other field. Anything you type goes on screen and into the recording. Leave it
off, which is the default, unless you are deliberately showing typing.

Keystrokes typed on the Windows secure desktop — a UAC prompt, the sign-in
screen — are never passed to applications, so keyglass cannot see them.

Full policy: [PRIVACY.md](PRIVACY.md), also published at
<https://chika.ng/ventures/keyglass/privacy>.

## Known limits

- Windows only.
- Tested on a single 1920×1080 display at 125% scaling. Multi-monitor and
  high-DPI placement are plausible but unverified — [issues welcome](../../issues).
- The process is DPI-unaware by design, so it sees the same virtualised
  coordinates Windows reports for the work area and stays consistent with
  them. On a mixed-DPI setup that may put chips in the wrong place.
- No per-application profiles, no key logging history, no replay. It shows
  what you just pressed and forgets it.

## Packaging

`installer/` holds the Microsoft Store path.

    python tools/make-icon.py                     # keyglass.ico, drawn
    python tools/make-msix-assets.py              # tile PNGs, from keyglass.ico
    python tools/capture-store.py                 # listing images -> design/store
    powershell -File installer/build-msix.ps1     # -> installer/out/*.msix

The icon is drawn by a script rather than kept only as a binary, so the accent
colour lives in one place. The listing screenshots are captured from the
running app, not mocked up — the overlay is a layered window, which `ImageGrab`
cannot see, so they go through `PrintWindow` with `PW_RENDERFULLCONTENT`.

The package wraps the **one-folder** build, not the single-file exe: a
single-file build unpacks itself to `%TEMP%` on every launch, which inside a
package is slower and harder for certification to reason about. The version is
read from `VERSION` in `keyglass.py` rather than passed in, so the panel, the
package and the release tag cannot disagree.

Three identity fields belong to Partner Center and ship as `REPLACE-`
placeholders; the build refuses to pack while they remain. The manifest
documents where each comes from, and carries the written justification for
`runFullTrust` and for the keyboard hook — expect to be asked about both
during certification.

## Licence

MIT — see [LICENSE](LICENSE).

---

Made by [Chika Dev Agency](https://chika.ng).
