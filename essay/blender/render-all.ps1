# Overnight render on the laptop (Windows PowerShell). Resumable: run it again and it skips finished shots.
# Usage: powershell -ExecutionPolicy Bypass -File essay\blender\render-all.ps1 [-Device gpu|cpu] [-Only 04,07]
param([string]$Device = "cpu", [string]$Only = "", [string]$Project = "es02")
Set-Location (Split-Path -Parent (Split-Path -Parent $PSScriptRoot))
$py = if (Get-Command py -ErrorAction SilentlyContinue) { "py" } else { "python" }
& $py essay\blender\queue.py "projects\$Project\production\render-manifest.json" --device $Device --only $Only
