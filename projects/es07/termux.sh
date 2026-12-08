# The UK Just Banned Social Media for Under-16s: every voice line. Paste the whole block into Termux (needs: pkg install python zip; pip install edge-tts).
# Each line retries up to 5 times, and lines already made are skipped, so it is safe to run again. Send back Downloads/es07-voice.zip
say(){ n=0; until [ -s "$1.mp3" ] || [ $n -ge 5 ]; do rm -f "$1.mp3"; edge-tts --rate=+15% --pitch=-2Hz --voice en-US-BrianMultilingualNeural $3 --text "$2" --write-media "$1.mp3"; n=$((n+1)); [ -s "$1.mp3" ] || sleep 2; done; }
mkdir -p ~/storage/downloads/es07-voice && cd ~/storage/downloads/es07-voice
say 01 'The UK is banning social media for anyone under sixteen. It starts in May, and the fines are huge.'
say 02 'Wait. Which apps?' ' --rate=+34% --pitch=+1Hz --voice=en-US-EmmaMultilingualNeural'
say 03 'YouTube. TikTok. Snapchat. Instagram, Facebook and X. And more, like Reddit and Twitch.'
say 04 'Ofcom will publish the full list. It could run to hundreds.'
say 05 'Messaging like WhatsApp, music streaming like Spotify and school tools are exempt. YouTube Kids isn'\''t covered either.'
say 06 'Platforms must check ages. How, the government hasn'\''t said.'
say 07 'Break the rules and the fine is up to eighteen million pounds, or ten percent of worldwide revenue, whichever is bigger.'
say 09 'The onus is on the tech companies, the Culture Secretary says.'
say 10 'Critics point to Australia, where research suggests age checks are hard to enforce.'
say 11 'YouTube and Meta have warned that blanket bans could push kids to unregulated corners of the internet.'
say 12 'Would a ban work, or just move the problem? Tell me below. Check your sources. See you in the next one.' ' --rate=+34% --pitch=+1Hz --voice=en-US-EmmaMultilingualNeural'
cd .. && rm -f es07-voice.zip && zip -qr es07-voice.zip es07-voice && find es07-voice -name "*.mp3" -size 0 && echo "Done: Downloads/es07-voice.zip (a file listed above is empty: run the block again)"
