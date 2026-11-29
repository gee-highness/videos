#!/usr/bin/env bash
# PhotoGen system dependencies (pacman first, then AUR). Run in a normal terminal:
#
#   bash install-deps.sh          recommended: sd-cli (FLUX.2 / Z-Image / Wan), face recognition, ffmpeg, downloader
#   bash install-deps.sh sd15     ALSO the PyTorch/diffusers stack (older SD 1.5 route, ~3 GB)
#   bash install-deps.sh upscale  ALSO Real-ESRGAN (Vulkan) for better upscaling
#   bash install-deps.sh all      everything above
set -e
want="${1:-core}"

echo "==> Checking ffmpeg"
if command -v ffmpeg >/dev/null && ! ffmpeg -version >/dev/null 2>&1; then
  echo "    ffmpeg is installed but cannot start (a half-finished system update, usually a missing library)."
  echo "    Fix it with:  sudo pacman -Syu     (then re-run this script)"
  echo "    Video still works without it: camera moves are written as animated WebP instead of MP4."
fi

echo "==> [1/3] Official repos (pacman)"
sudo pacman -S --needed \
  python-huggingface-hub python-numpy python-scipy python-pillow python-opencv python-scikit-image \
  python-tqdm python-requests python-onnx python-onnxruntime-cpu ffmpeg vulkan-icd-loader vulkan-tools

echo "==> [2/3] AUR (yay): review each PKGBUILD when asked"
yay -S --needed stable-diffusion.cpp-vulkan-bin python-insightface

if [[ "$want" == "sd15" || "$want" == "all" ]]; then
  echo "==> [3/3] SD 1.5 stack (PyTorch + diffusers)"
  sudo pacman -S --needed python-pytorch python-torchvision python-safetensors python-fastapi uvicorn python-jinja
  yay -S --needed python-transformers python-tokenizers python-accelerate python-diffusers python-peft
fi
if [[ "$want" == "upscale" || "$want" == "all" ]]; then
  yay -S --needed realesrgan-ncnn-vulkan
fi

echo
echo "==> Done. Next:  ./photogen doctor"
echo "                 ./photogen models install --group klein    (FLUX.2 klein, ~5 GB, the only online step)"
echo "                 ./photogen models install --group tools    (face recognition model)"
echo "                 ./photogen bench"
