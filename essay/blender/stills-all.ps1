# Render the es02 final pictures one Blender run each, so a GPU crash costs one picture, not the batch.
# Usage: powershell -ExecutionPolicy Bypass -File essay\blender\stills-all.ps1 [-Only 02,02b]
param([string[]]$Only = @("01","01b","02","02b","03","03b","03c","04","05","05b","06","06b","07","07b","07c","08","08b","09","09b","09c","10","10b","11","11b","12","12b","12c","12d","13","14","14b"))
$blender = (Get-ChildItem "C:\Program Files\Blender Foundation\Blender *\blender.exe" | Sort-Object FullName -Descending | Select-Object -First 1).FullName
Set-Location (Split-Path -Parent (Split-Path -Parent $PSScriptRoot))
$failed = @()
foreach ($id in $Only) {
    $ok = $false
    foreach ($try in 1, 2) {
        $lines = & $blender -b --factory-startup --python essay\blender\stills.py -- final $id
        if ($lines -match "^STILL ok $id ") { $ok = $true; break }
        "retry $id (attempt $try failed)"
    }
    if ($ok) { "ok $id" } else { "FAILED $id"; $failed += $id }
}
"done, failed: $($failed -join ' ')"
