# es02 voices for Windows PowerShell. One-time setup:  winget install Python.Python.3.12  then  py -m pip install edge-tts
# Safe to re-run: finished lines are skipped. Sends nothing; send back es02-voice.zip from your Downloads folder.
$script:py = if(Get-Command py -ErrorAction SilentlyContinue){'py'} else {"$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"}
function Say($n,$t){ $f="$n.mp3"; for($i=0;$i -lt 5 -and -not ((Test-Path $f) -and (Get-Item $f).Length -gt 0);$i++){ Remove-Item $f -ErrorAction SilentlyContinue; & $script:py -m edge_tts --rate=-2% --voice en-US-AndrewMultilingualNeural --text $t --write-media $f; if(-not ((Test-Path $f) -and (Get-Item $f).Length -gt 0)){Start-Sleep 2} } }
$d="$HOME\Downloads\es02-voice"; New-Item -ItemType Directory -Force $d | Out-Null; Set-Location $d
Say 01 'Warren Buffett died on the first of December. He was ninety-six.'
Say 02 'His fortune was about a hundred and sixty billion dollars.'
Say 03 'And he still lived in the house he bought in 1958, for thirty-one thousand dollars.'
Say 04 'So where does a hundred and sixty billion dollars go?'
Say 05 'He often stopped at McDonald''s for breakfast.'
Say 06 'Even in his eighties, he drove himself to work.'
Say 07 'He used a flip phone until twenty twenty. What would you have bought?'
Say 08 'At eleven, he bought his first shares.'
Say 09 'Then he earned nearly twenty percent a year for six decades. Almost double the market.'
Say 10 'Berkshire closed that Tuesday worth one point two trillion dollars.'
Say 11 'In two thousand six, he promised to give away ninety-nine percent of his fortune.'
Say 12 'He has already given away more than sixty billion dollars. The rest goes to charities run by his family.'
Say 14 'A hundred and sixty billion dollars. Same front door.'
Get-ChildItem *.mp3 | Where-Object Length -eq 0 | ForEach-Object { "EMPTY: " + $_.Name }
Compress-Archive -Path "$d\*.mp3" -DestinationPath "$HOME\Downloads\es02-voice.zip" -Force
"Done: $HOME\Downloads\es02-voice.zip"
