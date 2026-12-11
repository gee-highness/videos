# He Died Worth $160 Billion. Look at the House.: every voice line for Windows PowerShell (needs: py -m pip install edge-tts). Safe to re-run: finished lines are skipped. Writes %USERPROFILE%\Downloads\es02-voice\NN.mp3
param([string]$Voice = 'en-US-BrianMultilingualNeural', [string]$Rate = '+15%', [string]$Pitch = '-2Hz')
$py = if (Get-Command py -ErrorAction SilentlyContinue) { 'py' } else { "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" }
function Say($n, $t, $x = @()) { $f = "$n.mp3"; for ($i = 0; $i -lt 5 -and -not ((Test-Path $f) -and (Get-Item $f).Length -gt 0); $i++) { Remove-Item $f -ErrorAction SilentlyContinue; $a = @('-m', 'edge_tts', "--rate=$Rate", '--voice', $Voice, '--text', $t, '--write-media', $f); if ($Pitch) { $a += "--pitch=$Pitch" }; $a += $x; & $py @a; if (-not ((Test-Path $f) -and (Get-Item $f).Length -gt 0)) { Start-Sleep 2 } } }
$d = "$HOME\Downloads\es02-voice"; New-Item -ItemType Directory -Force $d | Out-Null; Set-Location $d
Say '01' 'Warren Buffett died on the first of December. He was ninety-six.' @('--rate=+13%')
Say '02' 'And he was worth about a hundred and sixty billion dollars.'
Say '03' 'But here''s what nobody expects. He still lived in the house he bought in nineteen fifty-eight, for thirty-one thousand, five hundred dollars.' @('--rate=+13%')
Say '04' 'So, where does a hundred and sixty billion dollars actually go?' @('--rate=+34%','--pitch=+1Hz','--voice=en-US-EmmaMultilingualNeural')
Say '05' 'He often stopped at McDonald''s for breakfast.'
Say '06' 'Even in his eighties, he drove himself to work.'
Say '07' 'He carried a flip phone until twenty twenty. Be honest, what would you have bought?'
Say '08' 'At eleven years old, he bought his first shares.'
Say '09' 'Then, for six decades, he earned nearly twenty percent a year. Almost double the market.'
Say '10' 'And on the day he died, Berkshire closed that Tuesday worth one point two trillion dollars.'
Say '11' 'Back in two thousand six, he promised to give away ninety-nine percent of his fortune.'
Say '12' 'He has already given away more than sixty billion dollars. The rest goes to charities, run by his family.'
Say '14' 'A hundred and sixty billion dollars. Same front door.' @('--rate=+9%','--pitch=-3Hz')
Get-ChildItem *.mp3 | Where-Object Length -eq 0 | ForEach-Object { 'EMPTY: ' + $_.Name }
Compress-Archive -Path "$d\*.mp3" -DestinationPath "$HOME\Downloads\es02-voice.zip" -Force
