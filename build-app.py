# -*- coding: utf-8 -*-
"""Build keyglass.exe from keyglass.py.

    python build-app.py            one file:  app/keyglass.exe (~11 MB)
    python build-app.py --dir      one folder: app/keyglass/keyglass.exe

Needs PyInstaller once:  python -m pip install pyinstaller

--onefile is the convenient form: a single exe you can drop anywhere. It
unpacks itself to a temp folder on every launch, which costs about a second
and is the shape antivirus heuristics complain about most. --dir is the form
to use for an installer or an MSIX package: it starts faster and the files
are there to be signed and inspected.

Settings are not written beside the exe - they live in %APPDATA%\\keyglass, so
the app works from a read-only install folder. The build output is an
artifact and is not committed; rebuild it with this script.
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)).replace(chr(92), '/')


def main(argv):
    onedir = '--dir' in argv or '--onedir' in argv
    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        sys.exit('PyInstaller is missing. Run:  python -m pip install pyinstaller')
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--noconfirm', '--onedir' if onedir else '--onefile', '--windowed', '--clean',
        '--icon', HERE + '/keyglass.ico',
        # bundle the icon too, so the control panel's own window has it
        '--add-data', HERE + '/keyglass.ico' + os.pathsep + '.',
        '--name', 'keyglass',
        '--distpath', HERE + '/app',
        '--workpath', HERE + '/build/work',
        '--specpath', HERE + '/build',
        HERE + '/keyglass.py',
    ]
    print('building %s...' % ('one folder' if onedir else 'one file'))
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode != 0:
        print(r.stdout[-3000:])
        sys.exit('build failed')
    exe = HERE + ('/app/keyglass/keyglass.exe' if onedir else '/app/keyglass.exe')
    print('built %s (%.1f MB)' % (exe, os.path.getsize(exe) / 1048576.0))


if __name__ == '__main__':
    main(sys.argv[1:])
