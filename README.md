# PhotoGen

Local, offline, photorealistic image and video generation with saved characters (face-consistent), pose / location / outfit references, and a review step that asks before anything slow runs. Runs "GPU-class" models (FLUX.2 klein, Z-Image, Wan) on a CPU through quantized weights (stable-diffusion.cpp).

```
./photogen serve            # opens http://localhost:7860
./photogen doctor           # what's installed / missing / broken
```

**Works today (demo engine):** the whole UI and workflow, camera-move video, with placeholder images.

**To get real photos** (normal terminal; sudo/yay ask for your password):
1. `sudo pacman -Syu`                                 (fixes the half-updated system: ffmpeg can't start right now)
2. `bash install-deps.sh`                             (sd-cli, face recognition, ffmpeg)
3. `./photogen models install --group klein`          (~5 GB, the only online step)
4. `./photogen models install --group tools`          (face model)
5. `./photogen doctor` then `./photogen bench`

Optional: `--group zimage` (max realism), `--group video` (Wan AI video), `bash install-deps.sh all`.
See `PLAN.md` (design, section 15 is current) and `CLAUDE.md` (how Claude Code drives it).
