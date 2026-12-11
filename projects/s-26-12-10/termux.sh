# This Week: Five Stories You Can't Ignore: every voice line. Paste the whole block into Termux (needs: pkg install python zip; pip install edge-tts).
# Each line retries up to 5 times, and lines already made are skipped, so it is safe to run again. Send back Downloads/s-26-12-10-voice.zip
say(){ n=0; until [ -s "$1.mp3" ] || [ $n -ge 5 ]; do rm -f "$1.mp3"; edge-tts --rate=+15% --pitch=-2Hz --voice en-US-BrianMultilingualNeural $3 --text "$2" --write-media "$1.mp3"; n=$((n+1)); [ -s "$1.mp3" ] || sleep 2; done; }
mkdir -p ~/storage/downloads/s-26-12-10-voice && cd ~/storage/downloads/s-26-12-10-voice
say 01 'Did billions of dollars of Nvidia servers end up in China?'
say 02 'Prosecutors say some did, and this week they charged a Chinese businessman, Sam Shao.'
say 03 'The company that got the servers says he never worked for it.'
say 04 'Nvidia'\''s boss spent twelve hours behind closed doors with Congress.'
say 05 'He answered "I don'\''t know" or "I don'\''t recall" over two hundred and fifty times, lawmakers say. Nvidia isn'\''t charged.'
say 06 'Okay. What else happened this week?' ' --rate=+34% --pitch=+1Hz --voice=en-US-EmmaMultilingualNeural'
say 07 'An AI lab, Anthropic, is delaying its next model by at least six weeks.'
say 08 'Its boss wants a law making labs wait before AI builds its successors.'
say 09 'In Israel, a former army chief, Gadi Eisenkot, set out to replace Netanyahu.'
say 10 'His government doesn'\''t have a majority of its own, so parliament voted on it Thursday.'
say 11 'In Washington, the government runs out of money at midnight Friday.'
say 12 'The president says a shutdown would force him to move troops.'
say 13 'That'\''s tied to the Iran war. A Houthi strike hit a Saudi skyscraper, and a tanker caught fire near Hormuz.'
say 14 'Oil sits near ninety dollars a barrel.'
say 15 'And the Fed made its call on rates. So which of these changes your year? Full breakdown, Sunday.'
cd .. && rm -f s-26-12-10-voice.zip && zip -qr s-26-12-10-voice.zip s-26-12-10-voice && find s-26-12-10-voice -name "*.mp3" -size 0 && echo "Done: Downloads/s-26-12-10-voice.zip (a file listed above is empty: run the block again)"
