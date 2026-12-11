# Woolworths Just Switched Off Online Shopping: every voice line for Windows PowerShell (needs: py -m pip install edge-tts). Safe to re-run: finished lines are skipped. Writes %USERPROFILE%\Downloads\es08-voice\NN.mp3
param([string]$Voice = 'en-US-BrianMultilingualNeural', [string]$Rate = '+15%', [string]$Pitch = '-2Hz')
$py = if (Get-Command py -ErrorAction SilentlyContinue) { 'py' } else { "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" }
function Say($n, $t, $x = @()) { $f = "$n.mp3"; for ($i = 0; $i -lt 5 -and -not ((Test-Path $f) -and (Get-Item $f).Length -gt 0); $i++) { Remove-Item $f -ErrorAction SilentlyContinue; $a = @('-m', 'edge_tts', "--rate=$Rate", '--voice', $Voice, '--text', $t, '--write-media', $f); if ($Pitch) { $a += "--pitch=$Pitch" }; $a += $x; & $py @a; if (-not ((Test-Path $f) -and (Get-Item $f).Length -gt 0)) { Start-Sleep 2 } } }
$d = "$HOME\Downloads\es08-voice"; New-Item -ItemType Directory -Force $d | Out-Null; Set-Location $d
Say '01' 'Woolworths has switched off online shopping and its rewards program, across Australia and New Zealand.'
Say '02' 'Wait. Is that a second hack?' @('--rate=+34%','--pitch=+1Hz','--voice=en-US-EmmaMultilingualNeural')
Say '03' 'On Friday, it admitted a breach of its Everyday Rewards database. About fourteen million records.'
Say '04' 'Names, birthdates, addresses and contact details. Plus rewards card numbers.'
Say '05' 'Woolworths says card details, passwords and purchase history weren''t believed taken.'
Say '06' 'Then, Tuesday, it flagged a further cyber security incident, and isolated the affected systems.'
Say '07' 'The shutdown hits Woolworths supermarkets, BIG W and Milkrun. Stores stay open.'
Say '09' 'Woolworths is working with the Australian Signals Directorate. The Minister, Tony Burke, called the shutdown a responsible step.'
Say '10' 'A hacker is reportedly claiming to sell millions of records. Woolworths says that sample is unverified.'
Say '11' 'Be wary of unexpected calls, texts or emails about your account.'
Say '12' 'Would you shop there again? Tell me below. Check your sources. See you in the next one.' @('--rate=+34%','--pitch=+1Hz','--voice=en-US-EmmaMultilingualNeural')
Get-ChildItem *.mp3 | Where-Object Length -eq 0 | ForEach-Object { 'EMPTY: ' + $_.Name }
Compress-Archive -Path "$d\*.mp3" -DestinationPath "$HOME\Downloads\es08-voice.zip" -Force
