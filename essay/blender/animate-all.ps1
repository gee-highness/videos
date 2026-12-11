# Animate a project's pictures one Blender process at a time (the 2 GB card crashes on long batches).
#   .\essay\blender\animate-all.ps1 -Project es06 draft 01 04 06
#   .\essay\blender\animate-all.ps1 -Project es06 final      (every picture in projects\<id>\blender\shots.txt)
# Default project es02.
# Finished drawings are kept in projects\<id>\media\frames, so running it again continues.
# After changing a scene or a move, delete that picture's frames folder first.
param([string]$Project = 'es02', [ValidateSet('draft', 'final')][string]$Mode = 'draft', [Parameter(ValueFromRemainingArguments)][string[]]$Ids)

$root = Split-Path (Split-Path $PSScriptRoot)
if ($Mode -eq 'final' -and -not $env:RENDER_APPROVED) { Write-Host "A final render needs the owner's approval (CLAUDE.md). Approve it in the V-Me Studio queue, or set `$env:RENDER_APPROVED = '1' after the owner says yes in chat, then run again."; exit 1 }
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
$pd = if (Test-Path "$root\projects\$Project") { "$root\projects\$Project" } else { "$root\projects\test\$Project" }   # old projects live in projects\test
if (-not $Ids) { $Ids = (Get-Content "$pd\blender\shots.txt" -Raw).Trim() -split '\s+' }

$failed = @()
foreach ($id in $Ids) {
    $ok = $false
    foreach ($try in 1..4) {
        $log = & $blender -b --factory-startup --python "$root\essay\blender\animate.py" -- --project $Project $Mode $id
        $line = $log | Select-String "^ANIM ok $id`:"
        if ($line) { $line.Line; $ok = $true; break }
        "retry $try for $id"
    }
    if (-not $ok) { $failed += $id; $log | Select-Object -Last 15 }
}
if ($failed) { "FAILED: $($failed -join ' ')" } else { 'All done.' }
