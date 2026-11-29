"""Face detection + identity embeddings.

Backends:
  insightface : real ArcFace embeddings (needs python-insightface + onnxruntime + models/insightface)
  mock        : deterministic stand-in so the whole workflow can be used before models are installed
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from PIL import Image

from . import config


@dataclass
class Face:
    bbox: tuple[int, int, int, int]
    embedding: np.ndarray
    quality: float                      # 0..1, blur/size/pose
    det_score: float = 1.0
    angle: str = "front"                # front | three_quarter | profile
    issues: list[str] = field(default_factory=list)


def _normalize(v: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(v)
    return v / n if n else v


def sharpness(img: Image.Image) -> float:
    """Variance of a 4-neighbour Laplacian on a 128px grayscale copy (no OpenCV needed)."""
    g = np.asarray(img.convert("L").resize((128, 128)), dtype=np.float32)
    lap = -4 * g[1:-1, 1:-1] + g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:]
    return float(lap.var())


def quality_score(crop: Image.Image, face_px: int) -> tuple[float, list[str]]:
    issues = []
    sharp = min(1.0, sharpness(crop) / 250.0)
    size = min(1.0, face_px / 160.0)
    if sharp < 0.25:
        issues.append("too blurry")
    if face_px < 80:
        issues.append("face too small")
    return round(0.6 * sharp + 0.4 * size, 3), issues


class MockBackend:
    """Demo backend. A wide photo (aspect >= 2.2) is treated as a group shot with one face per
    equal-width panel, so multi-person flows can be tried. Same pixels => same embedding."""

    name = "mock"
    _proj = np.random.default_rng(1234).standard_normal((64, 512)).astype(np.float32)

    def detect(self, img: Image.Image) -> list[Face]:
        w, h = img.size
        n = max(1, min(6, round(w / h))) if w / h >= 2.2 else 1
        out = []
        pw = w / n
        for i in range(n):
            side = int(min(pw, h) * 0.7)
            cx, cy = int(pw * (i + 0.5)), int(h * 0.42)
            x0, y0 = max(0, cx - side // 2), max(0, cy - side // 2)
            box = (x0, y0, min(w, x0 + side), min(h, y0 + side))
            crop = img.crop(box)
            thumb = np.asarray(crop.convert("L").resize((8, 8)), dtype=np.float32).reshape(-1)
            emb = _normalize((thumb - thumb.mean()) @ self._proj)
            q, issues = quality_score(crop, side)
            out.append(Face(box, emb, q, 0.99, "front", issues))
        return out


class InsightFaceBackend:
    name = "insightface"

    def __init__(self):
        config.go_offline()
        from insightface.app import FaceAnalysis  # lazy: heavy import

        root = config.MODELS / "insightface"
        self.app = FaceAnalysis(name="buffalo_l", root=str(root), providers=["CPUExecutionProvider"],
                                allowed_modules=["detection", "recognition"])
        self.app.prepare(ctx_id=-1, det_size=(640, 640))

    def detect(self, img: Image.Image) -> list[Face]:
        arr = np.asarray(img.convert("RGB"))[:, :, ::-1]  # RGB -> BGR
        out = []
        for f in sorted(self.app.get(arr), key=lambda f: f.bbox[0]):
            x0, y0, x1, y1 = [int(v) for v in f.bbox]
            x0, y0 = max(0, x0), max(0, y0)
            crop = img.crop((x0, y0, x1, y1))
            q, issues = quality_score(crop, min(x1 - x0, y1 - y0))
            if f.det_score < 0.6:
                issues.append("low detection confidence")
            yaw = abs(float(getattr(f, "pose", [0, 0, 0])[1])) if getattr(f, "pose", None) is not None else 0.0
            angle = "front" if yaw < 20 else "three_quarter" if yaw < 50 else "profile"
            if angle == "profile":
                issues.append("face turned away")
            out.append(Face((x0, y0, x1, y1), _normalize(np.asarray(f.normed_embedding, dtype=np.float32)),
                            q, float(f.det_score), angle, issues))
        return out


_backend = None


def get_backend(force: str | None = None):
    """insightface if it imports and its models are present, else the demo backend."""
    global _backend
    want = force or config.load_settings().get("engine", "auto")
    if _backend is not None and (force is None):
        return _backend
    if want != "mock":
        try:
            if (config.MODELS / "insightface" / "models" / "buffalo_l").exists():
                _backend = InsightFaceBackend()
                return _backend
        except Exception:
            pass
    _backend = MockBackend()
    return _backend


def reset_backend() -> None:
    global _backend
    _backend = None
