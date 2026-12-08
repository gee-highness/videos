# Woolworths Just Switched Off Online Shopping: every voice line. Paste the whole block into Termux (needs: pkg install python zip; pip install edge-tts).
# Each line retries up to 5 times, and lines already made are skipped, so it is safe to run again. Send back Downloads/es08-voice.zip
say(){ n=0; until [ -s "$1.mp3" ] || [ $n -ge 5 ]; do rm -f "$1.mp3"; edge-tts --rate=+15% --pitch=-2Hz --voice en-US-BrianMultilingualNeural $3 --text "$2" --write-media "$1.mp3"; n=$((n+1)); [ -s "$1.mp3" ] || sleep 2; done; }
mkdir -p ~/storage/downloads/es08-voice && cd ~/storage/downloads/es08-voice
say 01 'Woolworths has switched off online shopping and its rewards program, across Australia and New Zealand.'
say 02 'Wait. Is that a second hack?' ' --rate=+34% --pitch=+1Hz --voice=en-US-EmmaMultilingualNeural'
say 03 'On Friday, it admitted a breach of its Everyday Rewards database. About fourteen million records.'
say 04 'Names, birthdates, addresses and contact details. Plus rewards card numbers.'
say 05 'Woolworths says card details, passwords and purchase history weren'\''t believed taken.'
say 06 'Then, Tuesday, it flagged a further cyber security incident, and isolated the affected systems.'
say 07 'The shutdown hits Woolworths supermarkets, BIG W and Milkrun. Stores stay open.'
say 09 'Woolworths is working with the Australian Signals Directorate. The Minister, Tony Burke, called the shutdown a responsible step.'
say 10 'A hacker is reportedly claiming to sell millions of records. Woolworths says that sample is unverified.'
say 11 'Be wary of unexpected calls, texts or emails about your account.'
say 12 'Would you shop there again? Tell me below. Check your sources. See you in the next one.' ' --rate=+34% --pitch=+1Hz --voice=en-US-EmmaMultilingualNeural'
cd .. && rm -f es08-voice.zip && zip -qr es08-voice.zip es08-voice && find es08-voice -name "*.mp3" -size 0 && echo "Done: Downloads/es08-voice.zip (a file listed above is empty: run the block again)"
