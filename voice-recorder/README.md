# My Voice (phone recorder)

A small Capacitor app that records one person's voice on an Android phone, sentence by sentence, and exports zips of 22.05 kHz mono WAV takes plus `takes.json`. No network use, no accounts. Takes stay on the phone until exported.

## Build the APK (for an online session or any machine with JDK 21 + Android SDK)
```
cd voice-recorder
npm install
npx cap add android
node scripts/patch-android.cjs          # adds the microphone permission to AndroidManifest.xml
npx cap sync android
cd android && ./gradlew assembleDebug   # gradlew.bat on Windows
```
The APK is `android/app/build/outputs/apk/debug/app-debug.apk` (debug-signed, fine for installing on one's own phone).
Do not commit `android/` or `node_modules/`. Plugins used: `@capacitor/filesystem`, `@capacitor/share` (export). The page is plain HTML in `www/index.html`, no bundler.

## Notes
- Mic permission is requested at the first Record tap. Echo cancellation, noise suppression and auto gain are switched off on purpose (raw sound gives a closer voice clone).
- `www/prompts.json` is the starting sentence list. New sentences never need a rebuild: Menu > "Add sentences from a file" (JSON array or one sentence per line) appends only the ones not already there and keeps every recording. "Replace the whole sentence list" swaps it and warns if recordings would stop matching their sentence.
- Export: Menu > Export takes. Zips go to `Documents/VMeVoice` on the phone and the share sheet opens.
