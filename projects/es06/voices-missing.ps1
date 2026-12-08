# She Walked Out Dressed as Her Daughter: every voice line for Windows PowerShell (needs: py -m pip install edge-tts). Safe to re-run: finished lines are skipped. Writes %USERPROFILE%\Downloads\es06-voice\NN.mp3
param([string]$Voice = 'en-US-BrianMultilingualNeural', [string]$Rate = '+15%', [string]$Pitch = '-2Hz')
$py = if (Get-Command py -ErrorAction SilentlyContinue) { 'py' } else { "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" }
function Say($n, $t, $x = @()) { $f = "$n.mp3"; for ($i = 0; $i -lt 5 -and -not ((Test-Path $f) -and (Get-Item $f).Length -gt 0); $i++) { Remove-Item $f -ErrorAction SilentlyContinue; $a = @('-m', 'edge_tts', "--rate=$Rate", '--voice', $Voice, '--text', $t, '--write-media', $f); if ($Pitch) { $a += "--pitch=$Pitch" }; $a += $x; & $py @a; if (-not ((Test-Path $f) -and (Get-Item $f).Length -gt 0)) { Start-Sleep 2 } } }
$d = "$HOME\Downloads\es06-voice"; New-Item -ItemType Directory -Force $d | Out-Null; Set-Location $d
Say '03' 'She''s forty-four, a former psychiatrist. In March, a court convicted her of murdering her then husband in twenty nineteen. Thirty years.'
Say '14' 'Would you have spotted the swap? Tell me below. Check your sources. See you in the next one.' @('--rate=+34%','--pitch=+1Hz','--voice=en-US-EmmaMultilingualNeural')
Get-ChildItem *.mp3 | Where-Object Length -eq 0 | ForEach-Object { 'EMPTY: ' + $_.Name }
Compress-Archive -Path "$d\*.mp3" -DestinationPath "$HOME\Downloads\es06-voice.zip" -Force
