# She Walked Out Dressed as Her Daughter: every voice line. Paste the whole block into Termux (needs: pkg install python zip; pip install edge-tts).
# Each line retries up to 5 times, and lines already made are skipped, so it is safe to run again. Send back Downloads/es06-voice.zip
say(){ n=0; until [ -s "$1.mp3" ] || [ $n -ge 5 ]; do rm -f "$1.mp3"; edge-tts --rate=+15% --pitch=-2Hz --voice en-US-BrianMultilingualNeural $3 --text "$2" --write-media "$1.mp3"; n=$((n+1)); [ -s "$1.mp3" ] || sleep 2; done; }
mkdir -p ~/storage/downloads/es06-voice && cd ~/storage/downloads/es06-voice
say 01 'A convicted murderer just walked out of prison. No tunnel. No weapon. She wore her daughter'\''s clothes.'
say 02 'Wait. How does that even work?' ' --rate=+34% --pitch=+1Hz --voice=en-US-EmmaMultilingualNeural'
say 03 'Her boyfriend and two daughters came to visit on Sunday. They got a private room.'
say 04 'In there, she swapped clothes with her fifteen-year-old. The girl stayed behind. Her mother left.'
say 05 'Meticulously planned, a prison spokesperson said. The two look very much alike. By the time staff noticed the change, the exit door was already open.'
say 06 'Ninety minutes later, police found the getaway car in Couvin, near the French border. She wasn'\''t in custody.'
say 07 'She'\''s now on Belgium'\''s and Europe'\''s most wanted lists.'
say 08 'Here'\''s the awkward part. This is a high-tech prison, opened in twenty twenty-two.'
say 09 'A union leader says more human control could'\''ve stopped it.'
say 10 'Would you have spotted the swap? Tell me below.' ' --rate=+34% --pitch=+1Hz --voice=en-US-EmmaMultilingualNeural'
cd .. && rm -f es06-voice.zip && zip -qr es06-voice.zip es06-voice && find es06-voice -name "*.mp3" -size 0 && echo "Done: Downloads/es06-voice.zip (a file listed above is empty: run the block again)"
