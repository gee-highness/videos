# test stills for one or more looks, joined into one sheet each:  bash projects/lab01-styles/stills.sh comic clay
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
cd "$(dirname "$0")"
for s in "$@"; do
  "$B" -b --factory-startup --python-exit-code 1 --python build.py -- $s still 1.9 5.6 8.1 10.9 2>&1 | grep -E '^STILL|Error|Traceback|line [0-9]+' | head -12
  ffmpeg -y -v error -i media/stills/$s-1.9.png -i media/stills/$s-5.6.png -i media/stills/$s-8.1.png -i media/stills/$s-10.9.png -filter_complex "hstack=4,scale=1800:-1" -q:v 3 media/stills/$s-sheet.jpg
done
