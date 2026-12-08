# She Walked Out Dressed as Her Daughter: every voice line for Windows PowerShell (needs: py -m pip install edge-tts). Safe to re-run: finished lines are skipped. Writes %USERPROFILE%\Downloads\es06-voice\NN.mp3
param([string]$Voice = 'en-US-BrianMultilingualNeural', [string]$Rate = '+15%', [string]$Pitch = '-2Hz')
$py = if (Get-Command py -ErrorAction SilentlyContinue) { 'py' } else { "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" }
function Say($n, $t, $x = @()) { $f = "$n.mp3"; for ($i = 0; $i -lt 5 -and -not ((Test-Path $f) -and (Get-Item $f).Length -gt 0); $i++) { Remove-Item $f -ErrorAction SilentlyContinue; $a = @('-m', 'edge_tts', "--rate=$Rate", '--voice', $Voice, '--text', $t, '--write-media', $f); if ($Pitch) { $a += "--pitch=$Pitch" }; $a += $x; & $py @a; if (-not ((Test-Path $f) -and (Get-Item $f).Length -gt 0)) { Start-Sleep 2 } } }
$d = "$HOME\Downloads\es06-voice"; New-Item -ItemType Directory -Force $d | Out-Null; Set-Location $d
Say '01' 'A convicted murderer just walked out of prison. No tunnel. No weapon. She wore her daughter''s clothes.'
Say '02' 'Wait. How does that even work?' @('--rate=+34%','--pitch=+1Hz','--voice=en-US-EmmaMultilingualNeural')
Say '03' 'Her boyfriend and two daughters came to visit on Sunday. They got a private room.'
Say '04' 'In there, she swapped clothes with her fifteen-year-old. The girl stayed behind. Her mother left.'
Say '05' 'Meticulously planned, a prison spokesperson said. The two look very much alike. By the time staff noticed the change, the exit door was already open.'
Say '06' 'Ninety minutes later, police found the getaway car in Couvin, near the French border. She wasn''t in custody.'
Say '07' 'She''s now on Belgium''s and Europe''s most wanted lists.'
Say '08' 'Here''s the awkward part. This is a high-tech prison, opened in twenty twenty-two.'
Say '09' 'A union leader says more human control could''ve stopped it.'
Say '10' 'Would you have spotted the swap? Tell me below.' @('--rate=+34%','--pitch=+1Hz','--voice=en-US-EmmaMultilingualNeural')
Get-ChildItem *.mp3 | Where-Object Length -eq 0 | ForEach-Object { 'EMPTY: ' + $_.Name }
Compress-Archive -Path "$d\*.mp3" -DestinationPath "$HOME\Downloads\es06-voice.zip" -Force
