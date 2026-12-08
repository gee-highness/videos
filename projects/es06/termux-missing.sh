# She Walked Out Dressed as Her Daughter: every voice line. Paste the whole block into Termux (needs: pkg install python zip; pip install edge-tts).
# Each line retries up to 5 times, and lines already made are skipped, so it is safe to run again. Send back Downloads/es06-voice.zip
say(){ n=0; until [ -s "$1.mp3" ] || [ $n -ge 5 ]; do rm -f "$1.mp3"; edge-tts --rate=+15% --pitch=-2Hz --voice en-US-BrianMultilingualNeural $3 --text "$2" --write-media "$1.mp3"; n=$((n+1)); [ -s "$1.mp3" ] || sleep 2; done; }
mkdir -p ~/storage/downloads/es06-voice && cd ~/storage/downloads/es06-voice
say 03 'She'\''s forty-four, a former psychiatrist. In March, a court convicted her of murdering her then husband in twenty nineteen. Thirty years.'
say 14 'Would you have spotted the swap? Tell me below. Check your sources. See you in the next one.' ' --rate=+34% --pitch=+1Hz --voice=en-US-EmmaMultilingualNeural'
cd .. && rm -f es06-voice.zip && zip -qr es06-voice.zip es06-voice && find es06-voice -name "*.mp3" -size 0 && echo "Done: Downloads/es06-voice.zip (a file listed above is empty: run the block again)"
