# The UK Just Banned Social Media for Under-16s: every voice line for Windows PowerShell (needs: py -m pip install edge-tts). Safe to re-run: finished lines are skipped. Writes %USERPROFILE%\Downloads\es07-voice\NN.mp3
param([string]$Voice = 'en-US-BrianMultilingualNeural', [string]$Rate = '+15%', [string]$Pitch = '-2Hz')
$py = if (Get-Command py -ErrorAction SilentlyContinue) { 'py' } else { "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" }
function Say($n, $t, $x = @()) { $f = "$n.mp3"; for ($i = 0; $i -lt 5 -and -not ((Test-Path $f) -and (Get-Item $f).Length -gt 0); $i++) { Remove-Item $f -ErrorAction SilentlyContinue; $a = @('-m', 'edge_tts', "--rate=$Rate", '--voice', $Voice, '--text', $t, '--write-media', $f); if ($Pitch) { $a += "--pitch=$Pitch" }; $a += $x; & $py @a; if (-not ((Test-Path $f) -and (Get-Item $f).Length -gt 0)) { Start-Sleep 2 } } }
$d = "$HOME\Downloads\es07-voice"; New-Item -ItemType Directory -Force $d | Out-Null; Set-Location $d
Say '01' 'The UK is banning social media for anyone under sixteen. It starts in May, and the fines are huge.'
Say '02' 'Wait. Which apps?' @('--rate=+34%','--pitch=+1Hz','--voice=en-US-EmmaMultilingualNeural')
Say '03' 'YouTube. TikTok. Snapchat. Instagram, Facebook and X. And more, like Reddit and Twitch.'
Say '04' 'Ofcom will publish the full list. It could run to hundreds.'
Say '05' 'Messaging like WhatsApp, music streaming like Spotify and school tools are exempt. YouTube Kids isn''t covered either.'
Say '06' 'Platforms must check ages. How, the government hasn''t said.'
Say '07' 'Break the rules and the fine is up to eighteen million pounds, or ten percent of worldwide revenue, whichever is bigger.'
Say '09' 'The onus is on the tech companies, the Culture Secretary says.'
Say '10' 'Critics point to Australia, where research suggests age checks are hard to enforce.'
Say '11' 'YouTube and Meta have warned that blanket bans could push kids to unregulated corners of the internet.'
Say '12' 'Would a ban work, or just move the problem? Tell me below. Check your sources. See you in the next one.' @('--rate=+34%','--pitch=+1Hz','--voice=en-US-EmmaMultilingualNeural')
Get-ChildItem *.mp3 | Where-Object Length -eq 0 | ForEach-Object { 'EMPTY: ' + $_.Name }
Compress-Archive -Path "$d\*.mp3" -DestinationPath "$HOME\Downloads\es07-voice.zip" -Force
