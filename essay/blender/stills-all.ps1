# Render a project's final pictures one Blender run each, so a GPU crash costs one picture, not the batch.
# Usage: powershell -ExecutionPolicy Bypass -File essay\blender\stills-all.ps1 [-Project es06] [-Only 01,04] [-Mode final|draft]
# Default project es02. The shot ids come from projects\<id>\blender\shots.txt.
param([string]$Project = 'es02', [string[]]$Only, [ValidateSet('draft', 'final')][string]$Mode = 'final')
$blender = (Get-ChildItem "C:\Program Files\Blender Foundation\Blender *\blender.exe" | Sort-Object FullName -Descending | Select-Object -First 1).FullName
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $root
$pd = if (Test-Path "projects\$Project") { "projects\$Project" } else { "projects\test\$Project" }   # old projects live in projects\test
if (-not $Only) { $Only = (Get-Content "$pd\blender\shots.txt" -Raw).Trim() -split '\s+' }
$failed = @()
foreach ($id in $Only) {
    $ok = $false
    foreach ($try in 1, 2) {
        $lines = & $blender -b --factory-startup --python essay\blender\stills.py -- --project $Project $Mode $id
        if ($lines -match "^STILL ok $id ") { $ok = $true; break }
        "retry $id (attempt $try failed)"
    }
    if ($ok) { "ok $id" } else { "FAILED $id"; $failed += $id }
}
"done, failed: $($failed -join ' ')"
