# chika.ng venture entry — keyglass

Paste-ready values for `/admin/ventures/new`. Mirrors how DevSweep is listed,
since it is the same kind of thing: a Windows desktop utility, free, shipped
through the Microsoft Store.

The privacy policy below publishes to `https://chika.ng/ventures/keyglass/privacy`,
which is the URL to give Partner Center on submission.

---

## Fields

| Field | Value |
| --- | --- |
| **Name** | `keyglass` |
| **Slug** | `keyglass` |
| **Emoji** | ⌨️ |
| **Index** | `04` |
| **Status** | `building` — switch to `active` the day the Store listing goes live |
| **Sort order** | `4` |
| **Tagline** | Shows the keys you press, on screen, while you record. |
| **Display image** | A screenshot of the control panel with chips visible over a real app. Wide/landscape. |
| **Live URL** | Leave blank until release, then the Microsoft Store listing URL |
| **Year** | `2026` |
| **Role** | `Owner & Developer` |
| **Stack** | `Python`, `Tkinter`, `Win32 API`, `PyInstaller` |

## Problem

Nobody watching a tutorial can see the keys you press. Every shortcut you use
has to be narrated — "now I'm pressing Ctrl, Shift, V" — which breaks the pace
of the lesson, or it goes unsaid and the viewer silently loses the thread. The
existing tools for this are either Mac-only, abandoned, or bolted to a
streaming app you have to adopt wholesale.

## Solution

A single Windows app that draws each shortcut as a chip in the corner of the
screen and lets it fade. It is click-through and stays out of Alt+Tab, so it
never blocks what you are recording, and any screen recorder picks it up in a
display capture. One exe, no installer, no account, no network.

It shows shortcuts by default and leaves ordinary typing alone, because the
viewer already watches typed text appear in the app. Everything that affects
how it looks on camera — corner, size, hold time, colour, opacity — is on one
control panel, so it can be matched to whatever is being recorded.

## Highlights

- Click-through overlay that never blocks the app you are demonstrating
- Shortcuts only by default, so ordinary typing stays out of the video
- Five chip themes plus custom colours, matched to the footage you are shooting
- No network connections, no logging — the source is one readable file

## Privacy policy

**Effective date:** `10 December 2026`
**Publisher:** `Chika Dev Agency`
**Contact:** `info@chika.ng`

The markdown body is the contents of [`../PRIVACY.md`](../PRIVACY.md), minus
its top heading and meta block — the venture page renders those from the three
fields above. Start the pasted body at the paragraph beginning "keyglass is a
Windows desktop app…" and end it before the closing footer line.

---

## Before publishing

The venture page will carry a link people click. Nothing is clickable yet:

1. Make the GitHub repo public, or point the Live URL at the Store listing.
2. Cut a release with `keyglass.exe` attached — `python build-app.py`.
3. Take the screenshot for the display image.
4. Then flip **Status** to `active` and tick **Published**.
