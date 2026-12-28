<#
    Project status at a glance, plus the session gate.

        powershell -NoProfile -File tools\status.ps1 -Chat planning
        powershell -NoProfile -File tools\status.ps1 -Chat implementation
        powershell -NoProfile -File tools\status.ps1 -Chat art

    The dashboard only reports. The GATE decides: it exits 1 when the project is
    in a state that would lose work or break a phase rule. Fix what it reports
    before doing anything else in the session.

    Every check is derived from the repository and needs no network. Unpushed
    commits are reported but never fail: if the gate cries wolf it gets ignored,
    and then it protects nothing.
#>

param(
    [ValidateSet('planning', 'implementation', 'art', '')]
    [string]$Chat = ''
)

$root = Split-Path -Parent $PSScriptRoot

# GitHub Desktop ships the only git on this machine. Find it wherever it lives
# now, so an app upgrade cannot silently break the gate.
$git = "$env:LOCALAPPDATA\GitHubDesktop\app-3.7.2\resources\app\git\cmd\git.exe"
if (-not (Test-Path $git)) {
    $cand = Get-ChildItem "$env:LOCALAPPDATA\GitHubDesktop" -Directory -ErrorAction SilentlyContinue |
        Sort-Object Name -Descending |
        ForEach-Object { Join-Path $_.FullName 'resources\app\git\cmd\git.exe' } |
        Where-Object { Test-Path $_ } |
        Select-Object -First 1
    $git = if ($cand) { $cand } else { 'git' }
}

function Line($text) { Write-Host $text }

Line "================ MyDoomMod status ================"

$branch     = ''
$ahead      = 0
$openIssues = 0
$chunksDone = 0
$chunksTodo = 0
$checkinTag = ''
$checkinCount = $null

# --- repository -------------------------------------------------------------
Push-Location $root
try {
    $branch = & $git rev-parse --abbrev-ref HEAD 2>$null
    $ahead  = [int](& $git rev-list --count "origin/$branch..$branch" 2>$null)
    $tag    = & $git describe --tags --exclude 'collab-checkin-*' --abbrev=0 2>$null
    $last   = & $git log -1 --format='%h %s' 2>$null
    $checkinTags = @(& $git tag --list 'collab-checkin-*' 2>$null | Sort-Object)
    $checkinTag = if ($checkinTags.Count -gt 0) { $checkinTags[-1] } else { '' }
    $checkinCount = if ($checkinTag) { [int](& $git rev-list --count "$checkinTag..HEAD" 2>$null) } else { $null }
    Line ""
    Line "  branch : $branch"
    Line "  last   : $last"
    Line "  tag    : $(if ($tag) { $tag } else { '(none)' })"
    Line "  unpushed commits: $ahead"
    Line "  check-in: $(if ($checkinTag) { "$checkinCount / 24 commits since $checkinTag" } else { 'no collab-checkin tag' })"
} finally { Pop-Location }

# --- build ------------------------------------------------------------------
$pk3 = Join-Path $root 'dist\PlasmaPistol.pk3'
Line ""
if (Test-Path $pk3) {
    $f = Get-Item $pk3
    Line "  build  : $([math]::Round($f.Length/1kb,1)) KB, built $($f.LastWriteTime.ToString('yyyy-MM-dd HH:mm'))"
    $zsItem = Join-Path $root 'mod\zscript.txt'
    if ((Test-Path $zsItem) -and ($f.LastWriteTime -lt (Get-Item $zsItem).LastWriteTime)) {
        Line "  WARNING: zscript.txt is newer than the build - rebuild before testing"
    }
} else {
    Line "  build  : MISSING - run build.ps1"
}

# --- open issues ------------------------------------------------------------
$statusPath = Join-Path $root 'docs\feature-status.md'
if (Test-Path $statusPath) {
    $text = Get-Content $statusPath -Raw
    $m = [regex]::Match($text, '(?s)## Known issues.*?(?=\r?\n## )')
    if ($m.Success) {
        $openIssues = ([regex]::Matches($m.Value, '(?m)^\| (?!Issue|---)')).Count
        Line ""
        Line "  known issues: $openIssues open"
    }
}

# --- asset plan progress and working order ----------------------------------
$planPath = Join-Path $root 'docs\asset-plan.md'
$order     = @()
$ticks     = @{}
$nextChunk = $null
if (Test-Path $planPath) {
    $p = Get-Content $planPath -Raw
    $chunksDone = ([regex]::Matches($p, '(?m)^- \[x\]')).Count
    $chunksTodo = ([regex]::Matches($p, '(?m)^- \[ \]')).Count
    Line "  asset chunks: $chunksDone done, $chunksTodo to go"

    foreach ($t in [regex]::Matches($p, '(?m)^- \[([ xX])\] (\d+)\.')) {
        $ticks[[int]$t.Groups[2].Value] = ($t.Groups[1].Value -ne ' ')
    }

    # The working order is the arrow list under "For the vertical slice".
    $i = $p.IndexOf('For the vertical slice')
    if ($i -ge 0) {
        $seg = $p.Substring($i)
        $nl = [regex]::Match($seg, '\r?\n\r?\n')
        if ($nl.Success) { $seg = $seg.Substring(0, $nl.Index) }
        $colon = $seg.LastIndexOf(':')
        if ($colon -ge 0) { $seg = $seg.Substring($colon + 1) }
        $order = @([regex]::Matches($seg, '\d+') | ForEach-Object { [int]$_.Value })
    }
    if ($order.Count -lt 2) {
        $order = 1..15   # fall back to numeric order rather than checking nothing
    }

    foreach ($n in $order) {
        if (-not ($ticks.ContainsKey($n) -and $ticks[$n])) { $nextChunk = $n; break }
    }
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
foreach ($d in 'roadmap.md','asset-plan.md','feature-status.md','process.md','parking-lot.md','handoff.md','prompts.md','regression-checklist.md') {
    $df = Join-Path $root "docs\$d"
    if (Test-Path $df) {
        Line ("    {0,-26} {1}" -f $d, (Get-Item $df).LastWriteTime.ToString('yyyy-MM-dd'))
    } else {
        Line ("    {0,-26} MISSING" -f $d)
    }
}

# --- gate -------------------------------------------------------------------
$fails = New-Object System.Collections.ArrayList
$warns = New-Object System.Collections.ArrayList
function Fail($t) { [void]$fails.Add($t) }
function Warn($t) { [void]$warns.Add($t) }

# Check-in is a warning, not a gate failure: the owner and the implementation
# chat can still be mid-task. It must be done before the next chunk starts.
if ($null -ne $checkinCount) {
    if ($checkinCount -ge 24) {
        Warn "collaboration check-in due ($checkinCount commits since $checkinTag) - pause before the next chunk"
    }
} else {
    Warn "no collab-checkin tag found - create collab-checkin-001 after the next check-in"
}

# Uncommitted knowledge is knowledge about to be lost. Every path counts: art
# sources live in graphics/, and drafts have turned up at the repo root. An
# earlier version of this gate watched only docs/ and mod/, so the most expensive
# work in the project was the one thing it could not see.
Push-Location $root
try {
    $dirty = @(& $git status --porcelain -- . 2>$null | Where-Object { $_ })
    if ($dirty.Count -gt 0) {
        $sample = ($dirty | Select-Object -First 3) -join '; '
        Fail "$($dirty.Count) uncommitted path(s) - commit before working: $sample"
    }
} finally { Pop-Location }

# The three-bug limit governs starting new mechanics work, which is the
# implementation chat's job. Elsewhere it is reported, not enforced: a planning
# or art session is not where a fourth bug gets resolved.
if ($openIssues -gt 3) {
    if ($Chat -eq 'implementation') {
        Fail "$openIssues known issues open (the limit is 3) - fix one or demote it before starting new work"
    } else {
        Warn "$openIssues known issues open (the limit is 3) - the implementation chat must clear this before new mechanics work"
    }
}

# The baton, and chunk order.
$handoffPath = Join-Path $root 'docs\handoff.md'
$holder   = ''
$inFlight = ''
if (-not (Test-Path $handoffPath)) {
    Fail "docs/handoff.md is missing - create it before working (process.md, 'The baton')"
} else {
    $h = Get-Content $handoffPath
    $hm = $h | Select-String -Pattern '^Holder:\s*(\S+)' | Select-Object -First 1
    if ($hm) { $holder = $hm.Matches[0].Groups[1].Value.ToLower() }
    $hm = $h | Select-String -Pattern '^In flight:\s*(.+)$' | Select-Object -First 1
    if ($hm) { $inFlight = $hm.Matches[0].Groups[1].Value.Trim() }

    # `In flight` counts as empty when it is the word nothing/none, or begins
    # with a dash, even if prose follows. Sessions write "nothing - did X" and an
    # earlier exact-match version read that as live work and blocked two chats.
    $empty = (-not $inFlight) -or
             ($inFlight -match '^(nothing|none)\b') -or
             ($inFlight -match '^[\-\u2013\u2014]')
    $flying = -not $empty

    if ($holder -and ($holder -notin @('none', 'planning', 'implementation', 'art'))) {
        Warn "handoff Holder: '$holder' is not one of planning|implementation|art"
    }
    if ($holder -and $holder -ne 'none' -and -not $flying) {
        Fail "handoff says Holder: $holder but nothing is in flight - set Holder: none"
    }
    if ((-not $holder -or $holder -eq 'none') -and $flying) {
        Fail "handoff says work is in flight but Holder is '$(if ($holder) { $holder } else { 'missing' })' - name the owning chat"
    }
    if ($flying -and $Chat -and $holder -and $holder -ne 'none' -and $holder -ne $Chat) {
        Fail "the baton is with '$holder' ($inFlight) - wait, or close that session first"
    }
    if ($flying -and -not $Chat) {
        Warn "work is in flight but no -Chat was given, so the baton was not checked"
    }
    if ($flying) {
        $cm = [regex]::Match($inFlight, 'chunk\s+(\d+)')
        if ($cm.Success) {
            $want = [int]$cm.Groups[1].Value
            if ($null -ne $nextChunk -and $nextChunk -ne $want) {
                Fail "handoff is on chunk $want while chunk $nextChunk is still unticked - finish $nextChunk first"
            }
        }
    }
}

Line ""
Line "==================== GATE ========================"
Line "  chat : $(if ($Chat) { $Chat } else { '(not given)' })"
Line "  next : $(if ($null -ne $nextChunk) { "asset-plan chunk $nextChunk" } else { 'no unticked chunk in the working order' })"
foreach ($w in $warns) { Line "  WARN : $w" }
if ($fails.Count -eq 0) {
    Line "  PASS : clean"
    Line ""
    Line "  OK to work."
    Line "================================================="
    exit 0
}
foreach ($f in $fails) { Line "  FAIL : $f" }
Line ""
Line "  $($fails.Count) failure(s). Fix these before working."
Line "================================================="
exit 1
