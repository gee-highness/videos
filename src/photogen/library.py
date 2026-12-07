"""Character library: saved people, their face references and identity matching."""
from __future__ import annotations

import json
import shutil
import time
from pathlib import Path

import numpy as np
from PIL import Image

from . import config
from .files import new_id, slugify

ANGLES = ("front", "three_quarter", "profile")
TAG_KEYS = ("gender", "age", "hair", "eyes", "skin", "build")


NO_CONSENT = {"given": False, "scope": [], "by": "", "date": ""}      # scope: "private" (render) and/or "publish" (export)


class Library:
    def __init__(self, root: Path | None = None, settings: dict | None = None):
        self.root = Path(root) if root else config.CHARS
        self.root.mkdir(parents=True, exist_ok=True)
        self._settings = settings

    @property
    def settings(self) -> dict:
        return self._settings or config.load_settings()

    # ---- storage -------------------------------------------------------------------------
    def _dir(self, slug: str) -> Path:
        return self.root / slug

    def _read(self, slug: str) -> dict:
        try:
            return json.loads((self._dir(slug) / "profile.json").read_text())
        except (OSError, ValueError):
            raise KeyError(slug)

    def _write(self, slug: str, prof: dict) -> None:
        prof["updated"] = time.time()
        (self._dir(slug) / "profile.json").write_text(json.dumps(prof, indent=2))

    def _embeddings(self, slug: str) -> np.ndarray:
        p = self._dir(slug) / "embeddings.npy"
        return np.load(p) if p.exists() else np.zeros((0, 512), dtype=np.float32)

    def exists(self, slug: str) -> bool:
        return (self._dir(slug) / "profile.json").exists()

    # ---- CRUD ----------------------------------------------------------------------------
    def create(self, name: str) -> dict:
        name = name.strip() or "Unnamed"
        slug, i = slugify(name), 2
        while self.exists(slug):
            slug, i = f"{slugify(name)}-{i}", i + 1
        d = self._dir(slug)
        (d / "refs").mkdir(parents=True)
        (d / "faces").mkdir()
        prof = {"slug": slug, "name": name, "aliases": [], "notes": "", "tags": {k: "" for k in TAG_KEYS},
                "faces": [], "created": time.time(), "consent": dict(NO_CONSENT)}
        self._write(slug, prof)
        np.save(d / "embeddings.npy", np.zeros((0, 512), dtype=np.float32))
        return self.get(slug)

    def has_consent(self, slug: str, scope: str = "private") -> bool:
        c = self._read(slug).get("consent") or NO_CONSENT
        return bool(c.get("given")) and (scope in c.get("scope", []) or ("publish" in c.get("scope", []) and scope == "private"))

    def get(self, slug: str) -> dict:
        prof = self._read(slug)
        prof.setdefault("consent", dict(NO_CONSENT))
        prof["health"] = self.health(slug, prof)
        c = self.cover(slug, prof)
        prof["cover"] = c
        return prof

    def list(self) -> list[dict]:
        out = []
        for d in sorted(self.root.iterdir()):
            if (d / "profile.json").exists():
                out.append(self.get(d.name))
        return out

    def profiles(self) -> dict[str, dict]:
        return {c["slug"]: c for c in self.list()}

    def update(self, slug: str, patch: dict) -> dict:
        prof = self._read(slug)
        if "name" in patch and patch["name"].strip():
            prof["name"] = patch["name"].strip()
        if "aliases" in patch:
            prof["aliases"] = [a.strip() for a in patch["aliases"] if a.strip()]
        if "notes" in patch:
            prof["notes"] = patch["notes"]
        if "consent" in patch:
            c = patch["consent"] or {}
            given = bool(c.get("given"))
            scope = [x for x in c.get("scope", ["private"]) if x in ("private", "publish")] if given else []
            prof["consent"] = {"given": given, "scope": scope or (["private"] if given else []), "by": str(c.get("by", ""))[:80],
                               "date": time.strftime("%Y-%m-%d") if given else ""}
        if "tags" in patch:
            prof["tags"].update({k: str(v) for k, v in patch["tags"].items() if k in TAG_KEYS})
        self._write(slug, prof)
        return self.get(slug)

    def delete(self, slug: str) -> None:
        self._read(slug)
        shutil.rmtree(self._dir(slug))

    def redetect(self, slug: str, backend) -> dict:
        """Re-scan a person's original photos with the real face model and rebuild each saved face (crop, quality, angle, fingerprint).
        People saved while the demo backend was active have fixed centre-box 'faces' that are not faces. Photos where no face is found are
        kept but marked unusable. The previous data is copied to .backup-before-rescan first."""
        prof = self._read(slug)
        d = self._dir(slug)
        bak = d / ".backup-before-rescan"
        if not bak.exists():
            bak.mkdir()
            for name in ("profile.json", "embeddings.npy"):
                if (d / name).exists():
                    shutil.copy2(d / name, bak / name)
            shutil.copytree(d / "faces", bak / "faces")
        old = self._embeddings(slug)
        rows, changed, nofind = [], 0, 0
        for i, f in enumerate(prof["faces"]):
            vec = old[i] if i < len(old) else np.zeros(512, dtype=np.float32)
            ref = d / "refs" / f.get("ref", "")
            found = backend.detect(Image.open(ref).convert("RGB")) if ref.is_file() else []
            if not found:
                f["quality"], f["issues"] = 0.0, ["no face found in the original photo"]
                nofind += 1
                rows.append(vec)
                continue
            img = Image.open(ref).convert("RGB")
            face = max(found, key=lambda x: (x.bbox[2] - x.bbox[0]) * (x.bbox[3] - x.bbox[1]) * x.det_score)
            x0, y0, x1, y1 = face.bbox
            pad = int(0.25 * max(x1 - x0, y1 - y0))
            crop = img.crop((max(0, x0 - pad), max(0, y0 - pad), min(img.width, x1 + pad), min(img.height, y1 + pad)))
            crop.thumbnail((512, 512), Image.LANCZOS)
            crop.save(d / "faces" / f["file"], quality=92)
            f.update({"quality": face.quality, "angle": face.angle, "issues": face.issues})
            rows.append(face.embedding)
            changed += 1
        np.save(d / "embeddings.npy", np.vstack(rows).astype(np.float32))
        self._write(slug, prof)
        return {"slug": slug, "faces": len(prof["faces"]), "rebuilt": changed, "no_face_found": nofind}

    def merge(self, src: str, dst: str) -> dict:
        """Move all faces of `src` into `dst`, then delete `src`."""
        if src == dst:
            raise ValueError("cannot merge a character into itself")
        s, d = self._read(src), self._read(dst)
        se, de = self._embeddings(src), self._embeddings(dst)
        for f in s["faces"]:
            new = f"{new_id('f')}.jpg"
            shutil.copy(self._dir(src) / "faces" / f["file"], self._dir(dst) / "faces" / new)
            f["file"] = new
            d["faces"].append(f)
        np.save(self._dir(dst) / "embeddings.npy", np.vstack([de, se]) if len(de) else se)
        for r in (self._dir(src) / "refs").glob("*"):
            shutil.copy(r, self._dir(dst) / "refs" / r.name)
        d["aliases"] = sorted(set(d["aliases"] + [s["name"]] + s["aliases"]))
        self._write(dst, d)
        self.delete(src)
        return self.get(dst)

    # ---- faces ---------------------------------------------------------------------------
    def add_face(self, slug: str, source_img: Image.Image, face, source_name: str = "") -> dict:
        prof = self._read(slug)
        d = self._dir(slug)
        fid = new_id("f")
        x0, y0, x1, y1 = face.bbox
        pad = int(0.25 * max(x1 - x0, y1 - y0))
        crop = source_img.crop((max(0, x0 - pad), max(0, y0 - pad),
                                min(source_img.width, x1 + pad), min(source_img.height, y1 + pad)))
        crop.thumbnail((512, 512), Image.LANCZOS)
        crop.save(d / "faces" / f"{fid}.jpg", quality=92)
        src = d / "refs" / f"{fid}.jpg"
        source_img.save(src, quality=95)
        rec = {"id": fid, "file": f"{fid}.jpg", "ref": src.name, "quality": face.quality,
               "angle": face.angle, "issues": face.issues, "source": source_name, "added": time.time()}
        prof["faces"].append(rec)
        emb = self._embeddings(slug)
        np.save(d / "embeddings.npy", np.vstack([emb, face.embedding[None]]) if len(emb) else face.embedding[None])
        self._write(slug, prof)
        return rec

    def remove_face(self, slug: str, face_id: str) -> dict:
        prof = self._read(slug)
        idx = next((i for i, f in enumerate(prof["faces"]) if f["id"] == face_id), None)
        if idx is None:
            raise KeyError(face_id)
        rec = prof["faces"].pop(idx)
        emb = np.delete(self._embeddings(slug), idx, axis=0)
        np.save(self._dir(slug) / "embeddings.npy", emb)
        for p in (self._dir(slug) / "faces" / rec["file"], self._dir(slug) / "refs" / rec["ref"]):
            p.unlink(missing_ok=True)
        self._write(slug, prof)
        return self.get(slug)

    def usable_indices(self, slug: str, prof: dict | None = None) -> list[int]:
        prof = prof or self._read(slug)
        minq = self.settings["min_face_quality"]
        return [i for i, f in enumerate(prof["faces"]) if f["quality"] >= minq]

    def centroid(self, slug: str) -> np.ndarray | None:
        """Mean of usable embeddings, with outliers (> 2 sigma below the mean similarity) dropped."""
        idx = self.usable_indices(slug)
        emb = self._embeddings(slug)
        if not idx or len(emb) <= max(idx):
            return None
        e = emb[idx]
        c = e.mean(0)
        c /= np.linalg.norm(c) or 1
        if len(e) >= 4:
            sims = e @ c
            keep = sims >= sims.mean() - 2 * sims.std()
            if keep.sum() >= 2:
                c = e[keep].mean(0)
                c /= np.linalg.norm(c) or 1
        return c

    def health(self, slug: str, prof: dict | None = None) -> dict:
        prof = prof or self._read(slug)
        usable = self.usable_indices(slug, prof)
        angles = {prof["faces"][i]["angle"] for i in usable}
        tips = []
        if not usable:
            tips.append("Add at least one clear, well-lit face photo.")
        elif len(usable) < 3:
            tips.append("Add a few more photos in different lighting for a better likeness.")
        if usable and "three_quarter" not in angles and "profile" not in angles:
            tips.append("Add a three-quarter or profile shot to improve likeness for angled poses.")
        return {"faces": len(prof["faces"]), "usable": len(usable), "angles": sorted(angles), "tips": tips}

    def cover(self, slug: str, prof: dict | None = None) -> str | None:
        prof = prof or self._read(slug)
        if not prof["faces"]:
            return None
        best = max(prof["faces"], key=lambda f: f["quality"])
        from .files import url_for
        return url_for(self._dir(slug) / "faces" / best["file"])

    def face_url(self, slug: str, rec: dict) -> str:
        from .files import url_for
        return url_for(self._dir(slug) / "faces" / rec["file"])

    # ---- matching ------------------------------------------------------------------------
    def match(self, embedding: np.ndarray) -> dict:
        """Compare to every character centroid.
        decision: auto (>= match_auto) | ask (>= match_ask) | new (below)."""
        s = self.settings
        ranked = []
        for c in self.list():
            cen = self.centroid(c["slug"])
            if cen is not None:
                ranked.append({"slug": c["slug"], "name": c["name"], "score": round(float(embedding @ cen), 3)})
        ranked.sort(key=lambda r: -r["score"])
        top = ranked[0]["score"] if ranked else 0.0
        decision = "auto" if top >= s["match_auto"] else "ask" if top >= s["match_ask"] else "new"
        return {"decision": decision, "best": ranked[0] if ranked else None, "ranked": ranked[:4]}

    def similarity(self, a: str, b: str) -> float:
        ca, cb = self.centroid(a), self.centroid(b)
        return float(ca @ cb) if ca is not None and cb is not None else 0.0

    def analyze(self, image: Image.Image, backend, name: str = "") -> list[dict]:
        """Detect faces in one photo and propose who each one is. Resolves same-photo conflicts:
        if two faces auto-match the same character, only the better match keeps auto."""
        faces = backend.detect(image)
        out = []
        for i, f in enumerate(faces):
            m = self.match(f.embedding)
            out.append({"index": i, "bbox": list(f.bbox), "quality": f.quality, "angle": f.angle,
                        "issues": f.issues, "match": m, "usable": f.quality >= self.settings["min_face_quality"]})
        best_for: dict[str, int] = {}
        for o in out:
            if o["match"]["decision"] == "auto":
                slug = o["match"]["best"]["slug"]
                if slug not in best_for or o["match"]["best"]["score"] > out[best_for[slug]]["match"]["best"]["score"]:
                    best_for[slug] = o["index"]
        for o in out:
            if o["match"]["decision"] == "auto" and best_for[o["match"]["best"]["slug"]] != o["index"]:
                o["match"]["decision"] = "ask"
                o["conflict"] = True
        return out
