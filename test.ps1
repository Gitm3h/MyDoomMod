# Load-only check: starts UZDoom with the PK3, lets it reach the map, then
# stops it. ZScript errors abort startup and show up in the captured output,
# so a clean run means the mod compiles and the level starts with it loaded.
param(
    [string]$UzExe = 'C:\Users\M3h\Desktop\UZ\uzdoom.exe',
    [string]$Iwad  = 'C:\Users\M3h\Desktop\Wads\Doom2.wad',
    [int]   $WaitSec = 25
)

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$pk3  = Join-Path $root 'dist\PlasmaPistol.pk3'
$out  = Join-Path $root 'uzdoom-test.out.txt'

if (-not (Test-Path $UzExe)) { throw "UZDoom not found: $UzExe  (pass -UzExe)" }
if (-not (Test-Path $Iwad))  { throw "IWAD not found: $Iwad  (pass -Iwad)" }

& (Join-Path $root 'build.ps1') | Out-Host
Remove-Item $out -ErrorAction SilentlyContinue

$a = "-iwad `"$Iwad`" -file `"$pk3`" -nosound +map map01"
Write-Host "test: uzdoom $a"
$p = Start-Process -FilePath $UzExe -ArgumentList $a -PassThru `
        -RedirectStandardOutput $out -WindowStyle Minimized

$p.WaitForExit($WaitSec * 1000) | Out-Null
if (-not $p.HasExited) { $p.Kill() }
Start-Sleep -Milliseconds 400

if (-not (Test-Path $out)) { throw "no output captured: $out" }
$lines = (Get-Content $out -Raw) -split "`r?`n"

$errors    = $lines | Where-Object { $_ -match 'Script error|Execution could not continue' }
$compiled  = $lines | Where-Object { $_ -match 'Load actor definitions|script parsing took' }
$mapStarted = $lines | Where-Object { $_ -match '^MAP01' }

Write-Host ""
if ($errors) {
    Write-Host "FAIL: script errors"
    $errors | Select-Object -First 12 | ForEach-Object { Write-Host "  $_" }
    exit 1
} elseif (-not $compiled) {
    Write-Host "FAIL: never reached actor compilation - startup died earlier"
    exit 1
} elseif (-not $mapStarted) {
    Write-Host "WARN: mod compiled, but the map did not start within ${WaitSec}s"
    exit 1
} else {
    Write-Host "OK: compiled clean and MAP01 started with the PK3 loaded"
}
