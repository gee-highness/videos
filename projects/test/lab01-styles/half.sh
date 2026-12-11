# Half 3D, half studio board: grade each kind of frame its own way, interleave them by frame number, then add sound and captions.
# Needs media/frames/cinema-me (build.py with HOST_VRM) and media/frames/studio (studio.py anim).
set -e
cd "$(dirname "$0")"
rm -rf media/frames/half && mkdir -p media/frames/half
ffmpeg -y -v error -i media/frames/cinema-me/%04d.png -vf "scale=1080:1920:flags=lanczos,format=gbrp,split[a][b];[b]gblur=sigma=22,eq=brightness=-0.1[g];[a][g]blend=all_mode=screen:all_opacity=0.28,vignette=PI/5,noise=alls=5:allf=t" media/frames/half/%04d.png
for f in media/frames/studio/*.png; do
  ffmpeg -y -v error -i "$f" -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.4,vignette=PI/4.2,noise=alls=7:allf=t" "media/frames/half/$(basename "$f")"
done
node post.cjs half
