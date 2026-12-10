# Puts a keyglass shortcut on the Desktop. Run once, after build-app.py.
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$exe = Join-Path $root 'app\keyglass.exe'
if (-not (Test-Path $exe)) { $exe = Join-Path $root 'app\keyglass\keyglass.exe' }
if (-not (Test-Path $exe)) { Write-Host "Build it first: python build-app.py"; exit 1 }
$link = Join-Path ([Environment]::GetFolderPath('Desktop')) 'keyglass.lnk'
$s = (New-Object -ComObject WScript.Shell).CreateShortcut($link)
$s.TargetPath = $exe
$s.WorkingDirectory = (Split-Path -Parent $exe)
$s.IconLocation = $exe
$s.Description = 'On-screen keystroke display for screen recordings'
$s.Save()
Write-Host "Shortcut created: $link"
