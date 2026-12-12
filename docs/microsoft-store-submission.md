# Publishing keyglass to the Microsoft Store

Everything to paste into Partner Center, section by section, in the order the
left-hand nav lists them. Where a choice is genuinely yours, the reasoning is
given rather than just a value.

Built already, in this repo:

- **Package** — `powershell -File installer/build-msix.ps1` → `installer/out/keyglass-<version>-x64.msix`
- **Tiles** — `installer/msix/assets/`, 22 PNGs from `tools/make-msix-assets.py`
- **Listing images** — `design/store/`, from `tools/capture-store.py`
- **Privacy policy** — live at <https://chika.ng/ventures/keyglass/privacy>

---

## 0. Before anything else: reserve the name

Partner Center → **Create a new app** → reserve **keyglass**.

Then **Product management → Product identity** gives you three values. Put them
in `installer/msix/AppxManifest.xml` over the `REPLACE-` placeholders:

| Partner Center shows | Goes in |
| --- | --- |
| Package/Identity/Name | `<Identity Name="…">` |
| Package/Identity/Publisher | `<Identity Publisher="CN=…">` |
| Package/Properties/PublisherDisplayName | `<PublisherDisplayName>` |

`build-msix.ps1` refuses to pack until they are real, so you cannot upload a
package carrying someone else's identity by accident.

---

## 1. Pricing and availability

| Field | Value |
| --- | --- |
| Markets | All markets |
| Visibility | Public — available in the Store and in search |
| Schedule | Release as soon as it passes certification |
| Pricing | **Free** |
| Free trial | No trial (the whole app is free) |
| Sale pricing | None |
| Organisational licensing | Leave the defaults — nothing here is store-managed |

---

## 2. Properties

### Does this product access, collect, or transmit personal information?

**Yes** — and then give the privacy policy URL it asks for:
`https://chika.ng/ventures/keyglass/privacy`

This one deserves a paragraph, because the instinctive answer is No and the
instinct is wrong. Read the question again: it says *access*, collect, or
transmit. keyglass installs a system-wide keyboard hook, so it unambiguously
accesses whatever you type, which can include anything identifying. It does not
retain or transmit a byte of it — but that is not the only thing being asked.

**This does not contradict the age-ratings answer in section 3**, though it
looks like it should. IARC asks whether the app *collects or shares* personal
information: that is about retention and transmission, and No is correct there.
Partner Center asks whether it *accesses* it. Two different questions.

The risk is lopsided, which is what settles it. Answering Yes costs nothing,
because the privacy policy it then requires already exists and is live.
Answering No, for an app whose entire function is reading the keyboard, is the
easiest possible way for a reviewer to decide the product was misrepresented —
and that is a worse conversation than any amount of disclosure. For software in
this category a visible privacy policy is a trust asset, not an admission.

### Category

| Field | Value |
| --- | --- |
| Category | **Photo & video** |
| Subcategory | **Video production** |

Developer tools would put keyglass next to DevSweep, which is tidy but wrong:
the people who need it are making screencasts, tutorials and course videos, not
writing code. Video production is where they look. Choose Developer tools
instead only if you would rather the two products sit together.

### Support info (optional) — and public

Everything in this block is **displayed on the public Store listing**. Fill in
only what you are content for strangers to have.

| Field | Value |
| --- | --- |
| Website | `https://chika.ng/ventures/keyglass` |
| Support contact info | `info@chika.ng` |
| Phone number | Leave blank unless it is a business line |
| Address | Leave blank unless it is a business address |

A support email is enough for a free utility. A street address and phone number
on a public listing are a standing invitation, and they cannot be unpublished
from whatever has already scraped them.

### Display mode

Leave **PC** and **HoloLens** both unchecked, and ignore the "secondary setup"
radio beneath them. That whole section describes immersive Windows Mixed
Reality experiences. Ticking either misclassifies the app.

### Product declarations

| Declaration | Answer |
| --- | --- |
| Allows purchases but does not use the Microsoft Store commerce system | Unticked |
| Has been tested to meet accessibility guidelines | **Unticked** — it has not been. Do not tick this. |
| Customers can install to alternate drives or removable storage | Ticked (the default; harmless) |
| Windows can include this product's data in automatic OneDrive backups | Ticked (the default; for keyglass that is one ini of display preferences) |
| Customers can use Windows record/broadcast features on this product | Ticked (the default, and inert — the greyed note says it applies only to the Games category) |
| Supports pen and ink input | Unticked |
| Incorporates generative AI features | **Unticked** — there are none |

### System requirements

| Field | Value |
| --- | --- |
| Minimum OS | Windows 10 version 2004 (10.0.19041.0), x64 |
| Keyboard | Tick under **Recommended hardware** only |
| Everything else | Leave unset — none of it applies |

Keyboard belongs under Recommended rather than Minimum. It is the honest
signal, since a physical keyboard is the entire point of the app, but Minimum
makes Windows warn customers whose device lacks one, which would flag every
touch-only tablet — and the hook sees on-screen keyboard input anyway, so the
app is not actually broken there.

The Windows floor comes from the manifest and matches DevSweep's, not from
anything keyglass itself needs; its Win32 calls are far older than that.

## 3. Age ratings

The IARC questionnaire. There is nothing in this app that moves a rating, so
the answers are all the dull ones:

| Question | Answer |
| --- | --- |
| Violence, sexual content, profanity, drugs, gambling | None of the above |
| Users can interact or communicate with each other | No |
| Users can share their location | No |
| Does the app collect or transmit personal information? | **No** |
| Does the app share personal information with third parties? | **No** |
| Does the app contain advertising? | No |
| Does the app provide access to the internet? | No |

**On "collects personal information".** keyglass reads keyboard input through a
system hook, and it would be reasonable to wonder whether that counts. It does
not: *collect* means retain or transmit, and keyglass does neither. A key event
becomes a label on screen for a few seconds and is then gone. Nothing is
written to disk and the app opens no network connection of any kind. Answering
No here is accurate — and the certification note in section 6 says so plainly
so that nobody has to guess what you meant.

**Why this differs from Properties.** Section 2 answers Yes to a
similar-sounding question, and the two are not in conflict. That one asks
whether the product *accesses* personal information, which a keyboard hook
plainly does. This one asks whether it *collects or shares* it, which it does
not. Answer each question as written rather than making them match.

Expected outcome: rated for all ages (PEGI 3 / ESRB Everyone).

---

## 4. Packages

Upload `installer/out/keyglass-<version>-x64.msix`.

**Upload it unsigned.** Microsoft signs Store packages on your behalf. Signing
it yourself before upload breaks it. (Self-signing is only for a local sideload
test; `build-msix.ps1` prints that recipe separately.)

| Field | Value |
| --- | --- |
| Device family | Windows 10 Desktop, minimum 10.0.19041.0 |
| Architecture | x64 |

---

## 5. Store listings (en-US)

### Product name

`keyglass`

Lowercase, deliberately — it matches the panel, the icon, the releases and the
poster art. If Partner Center title-cases it in the listing, that is the Store's
display convention and not worth fighting.

### Short description

> Shows the keys you press on screen, so people watching your recording can
> follow the shortcuts they can't see you type.

### Description

> Nobody watching a tutorial can see the keys you press. Every shortcut either
> has to be narrated — "now I'm pressing Ctrl, Shift, V" — which breaks the pace
> of the lesson, or it goes unsaid and the viewer quietly loses the thread.
>
> keyglass draws each shortcut as a chip in the corner of your screen and lets
> it fade. The overlay is click-through and stays out of Alt+Tab, so it never
> blocks the app you are demonstrating, and any screen recorder picks it up in a
> display capture — OBS, Camtasia, Game Bar, whatever you already use.
>
> By default it shows only shortcuts and special keys. Ordinary typing stays
> hidden, because your viewers already watch typed text appear in the app. One
> switch turns that off when you do want to show typing.
>
> Everything that affects how it looks on camera is on a single panel: which
> corner, text size, how long a key stays up, opacity, and the colour of the
> chips themselves. Five styles are built in, and a colour picker handles the
> rest, so the chips can be matched to whatever you are recording — a dark
> editor, a bright spreadsheet, a browser.
>
> It needs no account, no installer and no setup, and it never touches the
> network. There is no telemetry, no update check and no analytics. Keystrokes
> are drawn on screen and then discarded: nothing is logged and nothing leaves
> your machine. The source is public, and it imports no networking module at
> all, so you do not have to take that on trust —
> github.com/casmonas/keyglass
>
> One thing to know before you record: with "Every key" switched on, keyglass
> draws ordinary typing too, and it cannot tell a password field from any other
> field. Leave it off, which is the default, unless you are deliberately showing
> typing.

### Product features

- Draws each shortcut as a chip in the corner you choose
- Click-through, and out of Alt+Tab — never blocks the app you're demonstrating
- Works with any screen recorder that does a display capture
- Shortcuts only by default, so ordinary typing stays out of your video
- Five chip styles plus a colour picker, to match the footage you're shooting
- Text size, hold time and opacity all adjustable while you watch
- Global hotkeys, so you can drive it with the panel hidden
- No account, no network, no telemetry — the source is public

### What's new in this version

> First Store release. Glass teal throughout, a single-row corner picker, and
> the version and publisher now shown on the panel itself.

### Screenshots

From `design/store/`, in this order — the first is the one most people see:

1. `01-panel-dark.png` — "Everything on one panel"
2. `02-chips-dark.png` — "Your viewers see the shortcut"
3. `03-styles-dark.png` — "Five styles, or your own colours"
4. `01-panel-light.png`
5. `02-chips-light.png`
6. `03-styles-light.png`

All 1366×768, a size the Store accepts. They are captures of the running app,
not mockups.

### Store logos

| Asset | File |
| --- | --- |
| 300×300 | `design/store/store-logo-300.png` |
| 1920×1080 | `design/store/store-hero-1920.png` |
| 2400×1200 | `design/store/store-hero-2400.png` |

If Partner Center asks for a size that isn't here, say which and it can be
rendered — `tools/capture-store.py` produces the whole set from one source.

### Search terms (7 maximum)

`keystroke` · `screen recording` · `screencast` · `overlay` · `tutorial` ·
`shortcuts` · `OBS`

These matter more than the product name does for discovery, because nobody is
searching for "keyglass" yet.

### Copyright and additional terms

| Field | Value |
| --- | --- |
| Copyright and trademark info | © 2026 Chika Dev Agency |
| Additional licence terms | MIT — <https://github.com/casmonas/keyglass/blob/main/LICENSE> |
| Developed by | Chika Dev Agency |

---

## 6. Submission options

**Publishing hold:** publish as soon as it passes certification, unless you want
to line it up with something.

**Notes for certification** — this is the section that decides how smoothly this
goes. keyglass declares `runFullTrust` and reads the keyboard, and both will be
looked at. Paste this:

> keyglass is an on-screen keystroke display for people recording software
> tutorials. It draws the shortcut you just pressed in a corner of the screen so
> that viewers of the recording can follow along.
>
> **Why it reads the keyboard.** The app installs a Windows low-level keyboard
> hook (WH_KEYBOARD_LL). This is the only mechanism Windows provides for
> observing keys pressed in other applications, and observing them is the entire
> function of the product. Key events are turned into a label, drawn on screen
> for a few seconds, and discarded. Nothing is written to disk, nothing is
> retained, and the app makes no network connection of any kind — it imports no
> networking module at all. The full source is public at
> github.com/casmonas/keyglass and is a single readable file.
>
> **Why runFullTrust.** A low-level keyboard hook cannot be installed from
> inside the AppContainer sandbox, so the packaged app must run with the user's
> ordinary rights, exactly as the unpackaged version does.
>
> **Disclosure to the user.** The behaviour is described in the listing, in the
> app's README, and in the privacy policy at
> https://chika.ng/ventures/keyglass/privacy. By default the app displays only
> shortcuts and special keys; ordinary typing is shown only if the user turns on
> the "Every key" option, and the documentation tells them to leave it off while
> typing anything private. Keys entered on the Windows secure desktop are never
> delivered to applications and so cannot be displayed.
>
> **To test it:** launch the app, press "Start capture", then press any
> shortcut — Ctrl+S, Alt+Tab, F5. A chip appears in the bottom-left corner and
> fades after a few seconds. The settings panel changes corner, size, colour and
> hold time live.

---

## If certification pushes back

The likely objection is the keyboard hook, not the capability. If it comes,
answer with specifics rather than reassurance: the source is public, it has no
network imports, it writes one ini of display preferences and nothing else, and
the default configuration does not display typed characters at all. Offer the
repository link. An app that reads the keyboard and *can be checked* is in a
different position from one that merely promises.

Do not respond by removing `runFullTrust` — without it the app cannot work.
