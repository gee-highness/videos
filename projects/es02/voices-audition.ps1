# Audition 6 natural voices on one line. Run in PowerShell (edge-tts installed), open the mp3s in Downloads\es02-audition, tell me the winner.
$py = if(Get-Command py -ErrorAction SilentlyContinue){'py'} else {"$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"}
$d="$HOME\Downloads\es02-audition"; New-Item -ItemType Directory -Force $d | Out-Null; Set-Location $d
$t='He died worth a hundred and sixty billion dollars. And he still lived in the house he bought in 1958, for thirty-one thousand dollars.'
foreach($v in 'en-US-AvaMultilingualNeural','en-US-BrianMultilingualNeural','en-US-EmmaMultilingualNeural','en-US-ChristopherNeural','en-GB-RyanNeural','en-AU-WilliamMultilingualNeural'){ & $py -m edge_tts --rate=-4% --voice $v --text $t --write-media "$v.mp3" }
Get-ChildItem *.mp3 | Select Name,Length
