# This Week: Five Stories You Can't Ignore: every voice line for Windows PowerShell (needs: py -m pip install edge-tts). Safe to re-run: finished lines are skipped. Writes %USERPROFILE%\Downloads\s-26-12-10-voice\NN.mp3
param([string]$Voice = 'en-US-BrianMultilingualNeural', [string]$Rate = '+15%', [string]$Pitch = '-2Hz')
$py = if (Get-Command py -ErrorAction SilentlyContinue) { 'py' } else { "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" }
function Say($n, $t, $x = @()) { $f = "$n.mp3"; for ($i = 0; $i -lt 5 -and -not ((Test-Path $f) -and (Get-Item $f).Length -gt 0); $i++) { Remove-Item $f -ErrorAction SilentlyContinue; $a = @('-m', 'edge_tts', "--rate=$Rate", '--voice', $Voice, '--text', $t, '--write-media', $f); if ($Pitch) { $a += "--pitch=$Pitch" }; $a += $x; & $py @a; if (-not ((Test-Path $f) -and (Get-Item $f).Length -gt 0)) { Start-Sleep 2 } } }
$d = "$HOME\Downloads\s-26-12-10-voice"; New-Item -ItemType Directory -Force $d | Out-Null; Set-Location $d
Say '01' 'Did billions of dollars of Nvidia servers end up in China?'
Say '02' 'Prosecutors say some did, and this week they charged a Chinese businessman, Sam Shao.'
Say '03' 'The company that got the servers says he never worked for it.'
Say '04' 'Nvidia''s boss spent twelve hours behind closed doors with Congress.'
Say '05' 'He answered I don''t know or I don''t recall over two hundred and fifty times, lawmakers say. Nvidia isn''t charged.'
Say '06' 'Okay. What else happened this week?' @('--rate=+34%','--pitch=+1Hz','--voice=en-US-EmmaMultilingualNeural')
Say '07' 'An AI lab, Anthropic, is delaying its next model by at least six weeks.'
Say '08' 'Its boss wants a law making labs wait before AI builds its successors.'
Say '09' 'In Israel, a former army chief, Gadi Eisenkot, set out to replace Netanyahu.'
Say '10' 'His government doesn''t have a majority of its own, so parliament voted on it Thursday.'
Say '11' 'In Washington, the government runs out of money at midnight Friday.'
Say '12' 'The president says a shutdown would force him to move troops.'
Say '13' 'That''s tied to the Iran war. A Houthi strike hit a Saudi skyscraper, and a tanker caught fire near Hormuz.'
Say '14' 'Oil sits near ninety dollars a barrel.'
Say '15' 'And the Fed made its call on rates. So which of these changes your year? Full breakdown, Sunday.'
Get-ChildItem *.mp3 | Where-Object Length -eq 0 | ForEach-Object { 'EMPTY: ' + $_.Name }
Compress-Archive -Path "$d\*.mp3" -DestinationPath "$HOME\Downloads\s-26-12-10-voice.zip" -Force
