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
| **Published** | **tick it.** The privacy URL is live only when this is ticked; `status` is not consulted |
| **Sort order** | `4` |
| **Tagline** | Shows the keys you press, on screen, while you record. |
| **Display image** | A screenshot of the control panel with chips visible over a real app. Wide/landscape. |
| **Live URL** | `https://github.com/casmonas/keyglass` — swap for the Store listing when it exists |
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

Paste [`privacy-body.md`](privacy-body.md) whole into the **Privacy policy**
field. It is generated from [`../PRIVACY.md`](../PRIVACY.md) with the heading,
the meta block and the footer already removed, because the venture page renders
those itself from the three fields above. Regenerate it whenever PRIVACY.md
changes, so the repository and the site never disagree.

---

## Before publishing

The repository is public and v0.1.2 is released, so the Live URL now goes
somewhere real. One optional thing is still missing:

- **Display image.** A screenshot of the control panel with chips visible over
  a real app. The card renders without one, so this is not a blocker.

Publishing the entry is what puts the privacy policy at
`https://chika.ng/ventures/keyglass/privacy`, which the Microsoft Store
submission needs. That URL requires **Published** ticked and the policy field
filled — `status` is not consulted, so `building` is fine until the listing is
live.
