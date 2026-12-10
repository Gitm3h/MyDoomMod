param(
    [string]$Out = 'dist\PlasmaPistol.pk3'
)

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$src  = Join-Path $root 'mod'
$dest = Join-Path $root $Out
$dir  = Split-Path $dest -Parent

if (-not (Test-Path $src)) { throw "missing mod source folder: $src" }
New-Item -ItemType Directory -Force $dir | Out-Null
# Close UDB and the game before building: both hold the PK3 open as a resource,
# and Remove-Item fails with 'used by another process' rather than anything useful.
if (Test-Path $dest) { Remove-Item $dest -Force }

Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::CreateFromDirectory(
    $src, $dest,
    [System.IO.Compression.CompressionLevel]::Optimal,
    $false   # don't include the containing folder in the archive
)

# A PK3 is a zip; list what actually landed at the archive root.
$zip = [System.IO.Compression.ZipFile]::OpenRead($dest)
$entries = $zip.Entries | ForEach-Object { $_.FullName }
$zip.Dispose()

Write-Host "built $dest"
$entries | ForEach-Object { Write-Host "  $_" }
