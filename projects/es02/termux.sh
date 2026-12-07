# He Died Worth $160 Billion. Look at the House.: every voice line. Paste the whole block into Termux (needs: pkg install python zip; pip install edge-tts).
# Each line retries up to 5 times, and lines already made are skipped, so it is safe to run again. Send back Downloads/es02-voice.zip
say(){ n=0; until [ -s "$1.mp3" ] || [ $n -ge 5 ]; do rm -f "$1.mp3"; edge-tts --rate=-2% --voice en-US-AndrewMultilingualNeural --text "$2" --write-media "$1.mp3"; n=$((n+1)); [ -s "$1.mp3" ] || sleep 2; done; }
mkdir -p ~/storage/downloads/es02-voice && cd ~/storage/downloads/es02-voice
say 01 'Warren Buffett died on the first of December. He was ninety-six.'
say 02 'His fortune was about a hundred and sixty billion dollars.'
say 03 'And he still lived in the house he bought in 1958, for thirty-one thousand dollars.'
say 04 'So where does a hundred and sixty billion dollars go?'
say 05 'He often stopped at McDonald'\''s for breakfast.'
say 06 'Even in his eighties, he drove himself to work.'
say 07 'He used a flip phone until twenty twenty. What would you have bought?'
say 08 'At eleven, he bought his first shares.'
say 09 'Then he earned nearly twenty percent a year for six decades. Almost double the market.'
say 10 'Berkshire closed that Tuesday worth one point two trillion dollars.'
say 11 'In two thousand six, he promised to give away ninety-nine percent of his fortune.'
say 12 'He has already given away more than sixty billion dollars. The rest goes to charities run by his family.'
say 14 'A hundred and sixty billion dollars. Same front door.'
cd .. && rm -f es02-voice.zip && zip -qr es02-voice.zip es02-voice && find es02-voice -name "*.mp3" -size 0 && echo "Done: Downloads/es02-voice.zip (a file listed above is empty: run the block again)"
