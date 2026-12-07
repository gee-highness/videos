# es02 (Buffett) on the laptop: voices -> timing -> pictures -> clips -> final video. One step at a time, safe to re-run.
#   .\projects\es02\production\laptop-run.ps1 -Step voices [-Voice en-GB-RyanNeural]
#   steps in order: voices, timing, stills, draft, final, assemble, check   (or: all)
param([ValidateSet('voices','timing','stills','draft','final','assemble','check','all')][string]$Step = 'check', [string]$Voice = '', [string[]]$Only = @())
$root = Split-Path (Split-Path (Split-Path $PSScriptRoot)); Set-Location $root
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
function Run($s) {
  switch ($s) {
    'voices' {   # makes every voice line (retries, skips finished) then replaces projects\es02\voice\*.mp3
      node essay\essay.cjs plan es02 | Out-Null
      $d = "$HOME\Downloads\es02-voice"; if (Test-Path $d) { Remove-Item "$d\*.mp3" -ErrorAction SilentlyContinue }
      if ($Voice) { & .\projects\es02\voices.ps1 -Voice $Voice } else { & .\projects\es02\voices.ps1 }
      $bad = Get-ChildItem "$d\*.mp3" | Where-Object Length -eq 0; if ($bad) { "EMPTY: $($bad.Name -join ' ') : run this step again"; return }
      New-Item -ItemType Directory -Force projects\es02\voice | Out-Null; Copy-Item "$d\*.mp3" projects\es02\voice -Force; "voices copied: " + (Get-ChildItem projects\es02\voice\*.mp3).Count }
    'timing' { node essay\essay.cjs render es02 --timing }                         # picture lengths from the new voices (must follow 'voices')
    'stills' { if ($Only) { & .\essay\blender\stills-all.ps1 -Only $Only } else { & .\essay\blender\stills-all.ps1 } }
    'draft'  { & .\essay\blender\animate-all.ps1 draft @Only }                      # 360x640 judge timing and movement: watch projects\es02\media\draft\
    'final'  { & .\essay\blender\animate-all.ps1 final @Only }                      # 720x1280 on twos, upscaled to 1080x1920 -> projects\es02\img\NN.mp4
    'assemble' { node essay\essay.cjs render es02 --vertical }                      # -> projects\es02\out\es02-9x16.mp4
    'check'  { node essay\essay.cjs check es02 }                                    # pacing, SYNC: lines, part length
  }
}
if ($Step -eq 'all') { 'voices','timing','stills','final','assemble','check' | ForEach-Object { "=== $_"; Run $_ } } else { Run $Step }
