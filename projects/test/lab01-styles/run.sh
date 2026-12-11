# Everything, one Blender at a time (the laptop's 2 GB card): save each .blend, render its frames, encode.
# bash projects/lab01-styles/run.sh        (finished frames are kept; delete media/frames/<look> after changing a look)
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
cd "$(dirname "$0")"
run() { "$B" -b --factory-startup --python-exit-code 1 --python build.py -- "$@" 2>&1 | grep -E '^(SAVED|ANIM|PROGRESS|HOST)|Error|Traceback|File ".*line'; return ${PIPESTATUS[0]}; }
for s in comic cinema clay neon toy; do
  run $s save || echo "FAILED save $s"
  run $s anim || run $s anim || echo "FAILED anim $s"
  node post.cjs $s || echo "FAILED post $s"
  echo "LOOK done $s $(date +%H:%M)"
done
run cinema host || echo "FAILED host"
run cinema anim nohost || run cinema anim nohost || echo "FAILED anim nohost"
node post.cjs cinema-picture || echo "FAILED post cinema-picture"
echo "ALL done $(date +%H:%M)"
