# Animate es02 pictures one Blender process at a time (the 2 GB card crashes on long batches).
#   .\essay\blender\animate-all.ps1 draft 01 04 06
#   .\essay\blender\animate-all.ps1 final              (every picture)
# Finished drawings are kept in projects\es02\media\frames, so running it again continues.
# After changing a scene or a move, delete that picture's frames folder first.
param([ValidateSet('draft', 'final')][string]$Mode = 'draft', [Parameter(ValueFromRemainingArguments)][string[]]$Ids)

$root = Split-Path (Split-Path $PSScriptRoot)
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
if (-not $Ids) { $Ids = '01 01b 02 02b 03 03b 03c 04 05 05b 06 06b 07 07b 07c 08 08b 09 09b 09c 10 10b 11 11b 12 12b 12c 12d 13 14 14b' -split ' ' }

$failed = @()
foreach ($id in $Ids) {
    $ok = $false
    foreach ($try in 1..4) {
        $log = & $blender -b --factory-startup --python "$root\essay\blender\animate.py" -- $Mode $id
        $line = $log | Select-String "^ANIM ok $id`:"
        if ($line) { $line.Line; $ok = $true; break }
        "retry $try for $id"
    }
    if (-not $ok) { $failed += $id; $log | Select-Object -Last 15 }
}
if ($failed) { "FAILED: $($failed -join ' ')" } else { 'All done.' }
