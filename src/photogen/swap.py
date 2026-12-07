"""Identity lock for the sd.cpp engines: after FLUX or Realistic Vision draws the picture, put each person's real face
(from their saved photos) onto the drawn one with inswapper_128. The same source face goes onto every model's output,
so FLUX and Realistic Vision images show the same face. Needs models/inswapper/inswapper_128.onnx
(photogen models install --group identity). Skips quietly when it is missing."""
from __future__ import annotations

import gc
from types import SimpleNamespace

import numpy as np
from PIL import Image

from . import config

MODEL = "inswapper_128.onnx"


def model_path():
    return config.MODELS / "inswapper" / MODEL


def available() -> bool:
    return model_path().exists() and (config.MODELS / "insightface" / "models" / "buffalo_l").exists()


def _app():
    from insightface.app import FaceAnalysis
    config.go_offline()
    app = FaceAnalysis(name="buffalo_l", root=str(config.MODELS / "insightface"), providers=["CPUExecutionProvider"],
                       allowed_modules=["detection", "recognition"])
    app.prepare(ctx_id=-1, det_size=(640, 640))
    return app


def source_embedding(app, lib, slug: str, best: int = 4) -> np.ndarray | None:
    """Average real face embedding from the person's best saved crops. Re-measured here, not read from the library file."""
    prof = lib.get(slug)
    embs = []
    for f in sorted(prof["faces"], key=lambda f: -f["quality"])[:best * 2]:
        p = config.CHARS / slug / "faces" / f["file"]
        if not p.is_file():
            continue
        found = app.get(np.asarray(Image.open(p).convert("RGB"))[:, :, ::-1].copy())
        if found:
            big = max(found, key=lambda x: (x.bbox[2] - x.bbox[0]) * (x.bbox[3] - x.bbox[1]))
            embs.append(np.asarray(big.normed_embedding, dtype=np.float32))
        if len(embs) >= best:
            break
    if not embs:
        return None
    m = np.mean(embs, axis=0)
    return m / (np.linalg.norm(m) or 1.0)


def apply(img: Image.Image, spec, lib, ctx) -> Image.Image:
    chars = [c for c in sorted(spec.characters, key=lambda c: c.pose_slot if c.pose_slot is not None else 99)]
    if not (spec.post.identity_lock and chars):
        return img
    if not available():
        ctx.stage("Identity lock", "inswapper model not installed, skipped (photogen models install --group identity)")
        return img
    ctx.stage("Identity lock")
    import insightface
    app = _app()
    swapper = insightface.model_zoo.get_model(str(model_path()), providers=["CPUExecutionProvider"])
    bgr = np.asarray(img.convert("RGB"))[:, :, ::-1].copy()
    faces = sorted(app.get(bgr), key=lambda f: f.bbox[0])
    srcs = []
    for c in chars:
        try:
            e = source_embedding(app, lib, c.slug)
        except KeyError:
            e = None
        if e is not None:
            srcs.append(e)
    if len(srcs) == 1 and len(faces) > 1:
        faces = [max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))]
    for face, e in zip(faces, srcs):
        bgr = swapper.get(bgr, face, SimpleNamespace(normed_embedding=e), paste_back=True)
    del swapper, app
    gc.collect()
    return Image.fromarray(bgr[:, :, ::-1])
