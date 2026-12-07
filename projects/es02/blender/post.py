"""Archive-noir grade: partial desaturation, vignette, film grain, JPG. python post.py <in_dir> <out_dir>"""
import sys, glob, os, numpy as np
from PIL import Image
rng = np.random.default_rng(3)
for f in sorted(glob.glob(os.path.join(sys.argv[1], "[0-9][0-9].png"))):
    a = np.asarray(Image.open(f).convert("RGB"), dtype=np.float32) / 255
    g = (a @ np.array([0.3, 0.59, 0.11], dtype=np.float32))[..., None]
    a = g * 0.5 + a * 0.5
    h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]; r = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2))
    a = a * (1 - 0.38 * np.clip(r - 0.35, 0, 1) ** 1.5)[..., None]
    a = a + rng.normal(0, 0.022, (h, w, 1)).astype(np.float32)
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(os.path.join(sys.argv[2], os.path.basename(f)[:-4] + ".jpg"), quality=93)
