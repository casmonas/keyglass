# Privacy Policy

**keyglass, by Chika Dev Agency**

Effective date: 10 December 2026
Publisher: Chika Dev Agency
Contact: info@chika.ng

keyglass is a Windows desktop app that displays the keys you press on screen,
so that people watching a screen recording can follow the shortcuts you use.
This policy explains what the app does and does not do with your information.
It is written to be verifiable against how the app behaves.

> **The short version.** keyglass runs entirely on your computer and sends
> nothing anywhere. There is no account, no server, no analytics, no
> advertising and no trackers. The app makes no network connections of its
> own, so there is no personal information to collect, transmit or sell.

## What the app reads

keyglass installs a Windows low-level keyboard hook. This is the only
mechanism Windows provides for an application to observe keys pressed in other
applications, and it is what makes an on-screen keystroke display possible.
Through it the app reads:

- which key was pressed, as a virtual-key code
- which modifier keys were held at the time — Ctrl, Alt, Shift, Windows

That is the whole of what it reads. It does not read the contents of any
document, window, clipboard or file.

## What the app shows on screen

Each key event is turned into a short label, drawn in a corner of the screen
for a few seconds, and then discarded from memory. Nothing is kept.

By default the app shows only shortcuts and special keys — Ctrl+S, F5, Esc,
Alt+Tab. Ordinary typed characters are not displayed unless a modifier key is
held.

**Every key** is a setting you can switch on, and while it is on the app
displays ordinary typing as well. If you switch it on, anything you type is
drawn on screen, including passwords, and will appear in any recording you are
making. The app cannot tell a password field from any other field. Switch
**Every key** off before typing anything you would not want in the video.

Windows does not pass keystrokes typed on the secure desktop — the dimmed
screen shown by a User Account Control prompt, or the sign-in screen — to
applications, so keyglass cannot see or display those.

## What the app stores

The app stores one file: your display preferences, at
`%APPDATA%\keyglass\keyglass.ini` — corner, text size, hold time, colours and
opacity. It contains no keystroke data. There is no history, no log of what
you pressed, and no Registry writes for configuration.

If the application fails to start it also writes
`%APPDATA%\keyglass\keyglass-error.log`, containing a technical traceback of
the failure. It is written locally and never sent anywhere. You can delete it
at any time.

## No third-party data sharing

Nothing is shared, because the app makes no network connections. There are no
third-party analytics, advertising or tracking components, and no dependencies
beyond the Python standard library and Windows itself.

## Verifying this

keyglass is open source and is a single readable file. Searching that file for
`socket`, `urllib`, `http` or `requests` returns nothing, because none of them
are imported. You do not have to take any of the above on trust.

## Children

keyglass is a utility for recording software tutorials and is not directed at
children.

## Changes to this policy

An updated version will be posted at this same location with a new effective
date.

## Contact

Questions about this policy can go to <info@chika.ng>.

---

keyglass · Privacy Policy · © 2026 Chika Dev Agency
