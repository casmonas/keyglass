<#
.SYNOPSIS
    Builds the keyglass MSIX package for Microsoft Store submission.

.DESCRIPTION
    The Store distribution path. The GitHub-download path stays the loose
    single-file keyglass.exe that build-app.py produces by default; this script
    uses the ONE-FOLDER build instead, because a single-file exe unpacks itself
    to %TEMP% on every launch, which inside a package is slower and harder for
    certification to reason about.

    It signs nothing. For the Store you upload the UNSIGNED .msix and Microsoft
    signs it on your behalf. For a local sideload test you sign it yourself with
    a self-signed certificate whose subject matches Identity/Publisher - the two
    next-step blocks at the end spell out both.

    makeappx comes from the Windows SDK if installed, otherwise from the
    Microsoft.Windows.SDK.BuildTools NuGet package (~40 MB, restored once), so a
    machine without the full SDK can still build the package. That fallback
    needs the dotnet CLI; without it, install the Windows SDK.

.EXAMPLE
    powershell -File installer/build-msix.ps1 -Version 0.1.2
#>
[CmdletBinding()]
param(
    [ValidatePattern('^\d+\.\d+\.\d+$')]
    [string]$Version,

    [switch]$SkipBuild,

    # Pack while the manifest still holds REPLACE_ identity placeholders. For a
    # local layout check only - the result cannot be submitted to the Store or
    # signed to match a certificate.
    [switch]$AllowPlaceholderIdentity
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$repo    = Split-Path -Parent $PSScriptRoot
$source  = Join-Path $repo 'keyglass.py'
$publish = Join-Path $repo 'app\keyglass'
$msixDir = Join-Path $repo 'installer\msix'
$assets  = Join-Path $msixDir 'assets'
$out     = Join-Path $repo 'installer\out'
$stage   = Join-Path $out 'msix-stage'

function Step([string]$message) {
    Write-Host ''
    Write-Host "== $message" -ForegroundColor Cyan
}

# -- 1. one version number ----------------------------------------------------

# keyglass.py prints its VERSION in the control panel, the manifest stamps it
# into the package, and the GitHub release tags it. They come from one place so
# a user reporting a bug and the Store listing cannot disagree.
Step 'Reading the version from keyglass.py'
$declared = (Select-String -Path $source -Pattern "^VERSION = '([^']+)'").Matches[0].Groups[1].Value
if (-not $declared) { throw "Could not read VERSION from $source." }
Write-Host "  keyglass.py declares $declared" -ForegroundColor DarkGray

if (-not $Version) {
    $Version = $declared
} elseif ($Version -ne $declared) {
    throw "-Version $Version does not match VERSION '$declared' in keyglass.py. Change the source, not the flag."
}

# -- 2. the application -------------------------------------------------------

if (-not $SkipBuild) {
    Step 'Building the one-folder application'
    if (Test-Path $publish) { Remove-Item $publish -Recurse -Force }
    python (Join-Path $repo 'build-app.py') --dir
    if ($LASTEXITCODE -ne 0) { throw 'The PyInstaller build failed.' }
}
if (-not (Test-Path (Join-Path $publish 'keyglass.exe'))) {
    throw "The build output is missing keyglass.exe. Run without -SkipBuild."
}

# -- 3. the tile assets -------------------------------------------------------

Step 'Checking the tile assets'
if (-not (Test-Path (Join-Path $assets 'Square150x150Logo.png'))) {
    throw "MSIX assets are missing. Generate them first:`n  python tools/make-msix-assets.py"
}
Write-Host ("  {0} PNG assets present" -f (Get-ChildItem $assets -Filter *.png).Count) -ForegroundColor DarkGray

# -- 4. resolve makeappx ------------------------------------------------------

function Resolve-MakeAppx {
    $cmd = Get-Command makeappx.exe -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }

    $sdk = "${env:ProgramFiles(x86)}\Windows Kits\10\bin"
    if (Test-Path $sdk) {
        $found = Get-ChildItem $sdk -Recurse -Filter makeappx.exe -ErrorAction SilentlyContinue |
            Where-Object { $_.FullName -match '\\x64\\' } |
            Sort-Object FullName -Descending | Select-Object -First 1
        if ($found) { return $found.FullName }
    }

    if (-not (Get-Command dotnet -ErrorAction SilentlyContinue)) {
        throw 'makeappx.exe was not found and the dotnet CLI is absent, so the BuildTools fallback cannot run. Install the Windows SDK.'
    }

    Write-Host '  makeappx not found; restoring Microsoft.Windows.SDK.BuildTools (~40 MB, once)...' -ForegroundColor DarkGray
    $tmp = Join-Path $env:TEMP 'keyglass-sdktools'
    New-Item -ItemType Directory -Force -Path $tmp | Out-Null
    @'
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup><TargetFramework>net8.0</TargetFramework><OutputType>Library</OutputType></PropertyGroup>
  <ItemGroup><PackageReference Include="Microsoft.Windows.SDK.BuildTools" Version="10.0.*" /></ItemGroup>
</Project>
'@ | Set-Content (Join-Path $tmp 'tools.csproj') -Encoding utf8
    dotnet restore (Join-Path $tmp 'tools.csproj') --nologo | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Could not restore the SDK BuildTools package.' }

    $pkgRoot = Join-Path $env:USERPROFILE '.nuget\packages\microsoft.windows.sdk.buildtools'
    $found = Get-ChildItem $pkgRoot -Recurse -Filter makeappx.exe -ErrorAction SilentlyContinue |
        Where-Object { $_.FullName -match '\\x64\\' } |
        Sort-Object FullName -Descending | Select-Object -First 1
    if (-not $found) { throw 'makeappx.exe still not found after restoring BuildTools.' }
    return $found.FullName
}

Step 'Resolving makeappx'
$makeappx = Resolve-MakeAppx
Write-Host "  $makeappx" -ForegroundColor DarkGray

# -- 5. stage the package layout ----------------------------------------------

Step 'Staging the package layout'
if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory -Force -Path $stage | Out-Null

Copy-Item (Join-Path $publish '*') $stage -Recurse -Force
New-Item -ItemType Directory -Force -Path (Join-Path $stage 'assets') | Out-Null
Copy-Item (Join-Path $assets '*.png') (Join-Path $stage 'assets') -Force

# The manifest's version is four-part and its revision must be 0 - Microsoft
# reserves the last part.
$manifest = Get-Content (Join-Path $msixDir 'AppxManifest.xml') -Raw
$manifest = $manifest -replace 'Version="1\.0\.0\.0"', ('Version="{0}.0"' -f $Version)

# Check only the live markup, not the comments - the manifest's own comment
# explains the REPLACE_ convention and must not trip the guard.
$liveMarkup = [regex]::Replace($manifest, '(?s)<!--.*?-->', '')
if ($liveMarkup -match 'REPLACE-' -and -not $AllowPlaceholderIdentity) {
    throw @"
The manifest still holds identity placeholders (REPLACE-...).
Fill them from Partner Center -> your app -> Product management -> Product identity:
  Identity Name                        <- Package/Identity/Name
  Identity Publisher (CN=...)          <- Package/Identity/Publisher
  Properties/PublisherDisplayName      <- Package/Properties/PublisherDisplayName
Then re-run. (Or pass -AllowPlaceholderIdentity for a throwaway local layout check.)
"@
}
$manifest | Set-Content (Join-Path $stage 'AppxManifest.xml') -Encoding utf8

# -- 6. pack ------------------------------------------------------------------

Step 'Packing the MSIX'
New-Item -ItemType Directory -Force -Path $out | Out-Null
$msix = Join-Path $out "keyglass-$Version-x64.msix"
if (Test-Path $msix) { Remove-Item $msix -Force }

& $makeappx pack /o /d $stage /p $msix
if ($LASTEXITCODE -ne 0) { throw 'makeappx failed.' }

$size = (Get-Item $msix).Length / 1MB
Write-Host ''
Write-Host ("Built {0} ({1:N1} MB)" -f $msix, $size) -ForegroundColor Green

# -- next steps ---------------------------------------------------------------

Write-Host ''
Write-Host 'NEXT - Microsoft Store:' -ForegroundColor Cyan
Write-Host '  Upload this UNSIGNED .msix to Partner Center. Microsoft signs it; do NOT sign it yourself.'
Write-Host '  Its Identity must already match the values Partner Center assigned (see the manifest).'
Write-Host '  Privacy policy URL for the listing: https://chika.ng/ventures/keyglass/privacy'
Write-Host '  Expect to justify runFullTrust and the keyboard hook - the manifest holds the wording.'
Write-Host ''
Write-Host 'NEXT - local sideload test (optional):' -ForegroundColor Cyan
Write-Host '  Sign with a self-signed cert whose subject EXACTLY equals Identity/Publisher, then install:'
Write-Host '    $c = New-SelfSignedCertificate -Type Custom -Subject "<Identity/Publisher>" `'
Write-Host '           -KeyUsage DigitalSignature -CertStoreLocation Cert:\CurrentUser\My `'
Write-Host '           -TextExtension @("2.5.29.37={text}1.3.6.1.5.5.7.3.3")'
Write-Host "    signtool sign /fd SHA256 /a /f <exported.pfx> /p <pw> `"$msix`""
Write-Host "    Add-AppxPackage `"$msix`""
