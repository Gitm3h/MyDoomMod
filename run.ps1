param(
    [string]$UzExe = 'C:\Users\M3h\Desktop\UZ\uzdoom.exe',
    [string]$Iwad  = 'C:\Users\M3h\Desktop\Wads\Doom2.wad',
    [string]$Warp  = '1',
    [int]   $Skill = 3,
    [switch]$NoSound
)

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$pk3  = Join-Path $root 'dist\PlasmaPistol.pk3'
$log  = Join-Path $root 'uzdoom.log'

if (-not (Test-Path $UzExe))  { throw "UZDoom not found: $UzExe  (pass -UzExe)" }
if (-not (Test-Path $Iwad))   { throw "IWAD not found: $Iwad  (pass -Iwad)" }
if (-not (Test-Path $pk3))    { & (Join-Path $root 'build.ps1') }

$a = "-iwad `"$Iwad`" -file `"$pk3`" -warp $Warp -skill $Skill -logfile `"$log`""
if ($NoSound) { $a += ' -nosound' }

Write-Host "uzdoom $a"
Start-Process -FilePath $UzExe -ArgumentList $a | Out-Null
