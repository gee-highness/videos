# He Died Worth $160 Billion. Look at the House.: every voice line. Paste the whole block into Termux (needs: pkg install python zip; pip install edge-tts).
# Each line retries up to 5 times, and lines already made are skipped, so it is safe to run again. Send back Downloads/es02-voice.zip
say(){ n=0; until [ -s "$1.mp3" ] || [ $n -ge 5 ]; do rm -f "$1.mp3"; edge-tts --rate=+15% --pitch=-2Hz --voice en-US-BrianMultilingualNeural $3 --text "$2" --write-media "$1.mp3"; n=$((n+1)); [ -s "$1.mp3" ] || sleep 2; done; }
mkdir -p ~/storage/downloads/es02-voice && cd ~/storage/downloads/es02-voice
say 01 'Warren Buffett died on the first of December. He was ninety-six.' ' --rate=+13%'
say 02 'And he was worth about a hundred and sixty billion dollars.'
say 03 'But here'\''s what nobody expects. He still lived in the house he bought in nineteen fifty-eight, for thirty-one thousand, five hundred dollars.' ' --rate=+13%'
say 04 'So, where does a hundred and sixty billion dollars actually go?' ' --rate=+34% --pitch=+1Hz --voice=en-US-EmmaMultilingualNeural'
say 05 'He often stopped at McDonald'\''s for breakfast.'
say 06 'Even in his eighties, he drove himself to work.'
say 07 'He carried a flip phone until twenty twenty. Be honest, what would you have bought?'
say 08 'At eleven years old, he bought his first shares.'
say 09 'Then, for six decades, he earned nearly twenty percent a year. Almost double the market.'
say 10 'And on the day he died, Berkshire closed that Tuesday worth one point two trillion dollars.'
say 11 'Back in two thousand six, he promised to give away ninety-nine percent of his fortune.'
say 12 'He has already given away more than sixty billion dollars. The rest goes to charities, run by his family.'
say 14 'A hundred and sixty billion dollars. Same front door.' ' --rate=+9% --pitch=-3Hz'
cd .. && rm -f es02-voice.zip && zip -qr es02-voice.zip es02-voice && find es02-voice -name "*.mp3" -size 0 && echo "Done: Downloads/es02-voice.zip (a file listed above is empty: run the block again)"
