<#
    Project status at a glance. Run at the start and end of a session.

        powershell -NoProfile -File tools\status.ps1

    Read-only: it reports, it does not change anything.
#>

$root = Split-Path -Parent $PSScriptRoot
$git = "$env:LOCALAPPDATA\GitHubDesktop\app-3.7.2\resources\app\git\cmd\git.exe"
if (-not (Test-Path $git)) { $git = "git" }

function Line($text) { Write-Host $text }

Line "================ MyDoomMod status ================"

# --- repository -------------------------------------------------------------
Push-Location $root
try {
    $branch = & $git rev-parse --abbrev-ref HEAD 2>$null
    $ahead  = & $git rev-list --count "origin/$branch..$branch" 2>$null
    $tag    = & $git describe --tags --abbrev=0 2>$null
    $last   = & $git log -1 --format='%h %s' 2>$null
    Line ""
    Line "  branch : $branch"
    Line "  last   : $last"
    Line "  tag    : $(if ($tag) { $tag } else { '(none)' })"
    Line "  unpushed commits: $(if ($ahead) { $ahead } else { 0 })"
} finally { Pop-Location }

# --- build ------------------------------------------------------------------
$pk3 = Join-Path $root 'dist\PlasmaPistol.pk3'
Line ""
if (Test-Path $pk3) {
    $f = Get-Item $pk3
    Line "  build  : $([math]::Round($f.Length/1kb,1)) KB, built $($f.LastWriteTime.ToString('yyyy-MM-dd HH:mm'))"
    if ($f.LastWriteTime -lt (Get-Item (Join-Path $root 'mod\zscript.txt')).LastWriteTime) {
        Line "  WARNING: zscript.txt is newer than the build - rebuild before testing"
    }
} else {
    Line "  build  : MISSING - run build.ps1"
}

# --- open issues ------------------------------------------------------------
$status = Join-Path $root 'docs\feature-status.md'
if (Test-Path $status) {
    $text = Get-Content $status -Raw
    $m = [regex]::Match($text, '(?s)## Known issues.*?(?=\r?\n## )')
    if ($m.Success) {
        $rows = ([regex]::Matches($m.Value, '(?m)^\| [^|]+ \| [^|]+ \|')).Count
        $open = ([regex]::Matches($m.Value, '(?m)^\| (?!Issue|---)')).Count
        Line ""
        Line "  known issues: $open open"
    }
}

# --- asset plan progress ----------------------------------------------------
$plan = Join-Path $root 'docs\asset-plan.md'
if (Test-Path $plan) {
    $p = Get-Content $plan -Raw
    $done = ([regex]::Matches($p, '(?m)^- \[x\]')).Count
    $todo = ([regex]::Matches($p, '(?m)^- \[ \]')).Count
    Line "  asset chunks: $done done, $todo to go"
}

# --- diagnostics ------------------------------------------------------------
$zs = Join-Path $root 'mod\zscript.txt'
if (Test-Path $zs) {
    $dbg = (Select-String -Path $zs -Pattern 'Console\.Printf').Count
    Line "  debug lines in code: $dbg (silent unless 'set plp_debug 1')"
}

# --- documents freshness ----------------------------------------------------
Line ""
Line "  documents (last modified):"
foreach ($d in 'roadmap.md','asset-plan.md','feature-status.md','process.md','parking-lot.md','regression-checklist.md') {
    $f = Join-Path $root "docs\$d"
    if (Test-Path $f) {
        Line ("    {0,-26} {1}" -f $d, (Get-Item $f).LastWriteTime.ToString('yyyy-MM-dd'))
    } else {
        Line ("    {0,-26} MISSING" -f $d)
    }
}

Line ""
Line "  next step: docs/roadmap.md (phase) + docs/asset-plan.md (chunk)"
Line "==================================================="
