# Privacy policy

**keyglass** — last updated 10 December 2026.

Publisher: **Chika Dev Agency**, <https://chika.ng>

## What keyglass reads

keyglass installs a Windows low-level keyboard hook (`WH_KEYBOARD_LL`). This is
the only mechanism Windows provides for an application to observe keys pressed
in other applications, and it is what makes an on-screen keystroke display
possible.

## What it does with it

Each key event is turned into a label and drawn on screen for a few seconds,
then discarded from memory. That is the whole of it.

## What it does not do

- **No logging.** Keystrokes are never written to a file, a database, or the
  Windows clipboard or registry.
- **No network.** keyglass opens no sockets and makes no HTTP requests. It has
  no update check, no telemetry, no crash reporting, and no analytics.
- **No collection.** No personal information of any kind is gathered,
  transmitted, or shared with anyone, including the developer.

## The only file it writes

`%APPDATA%\keyglass\keyglass.ini` — your display preferences: corner, text size,
hold time, colours, opacity. No keystroke data.

If the application fails to start it also writes
`%APPDATA%\keyglass\keyglass-error.log`, containing a Python traceback. This is
written locally and never sent anywhere. You can delete it at any time.

## Third parties

There are none. keyglass has no dependencies beyond the Python standard library
and Windows itself.

## Verifying this

The source is a single Python file in this repository. Searching it for
`socket`, `urllib`, `http` or `requests` returns nothing, because none are
imported.

## Contact

Chika Dev Agency — <https://chika.ng>

For anything specific to the software, raising an issue on this repository is
the fastest route.
