"""Single-worker job queue with live progress, previews, cancellation and change notification."""
from __future__ import annotations

import json
import queue
import shutil
import threading
import time
import traceback

from PIL import Image

from . import config, outputs, post as post_mod
from .engines.base import Cancelled, JobContext, stages_for
from .files import new_id, url_for

SEED_STEP = 7919


class Job:
    def __init__(self, spec: dict, mode: str, engine: str, estimate: dict, kind: str = "image"):
        self.id = new_id("j")
        self.spec, self.mode, self.engine_name, self.estimate, self.kind = spec, mode, engine, estimate, kind
        self.status = "queued"          # queued | running | done | error | cancelled
        self.stage = ""
        self.detail = ""
        self.stages = [{"name": n, "state": "pending"} for n in stages_for(mode, engine, spec, kind)]
        self.step = self.total = 0
        self.preview_v = 0
        self.outputs: list[dict] = []
        self.error = ""
        self.created = time.time()
        self.started = self.finished = None
        self.cancel = threading.Event()
        self.candidates: list[dict] = []   # every likeness attempt: {url, score, seed, chosen}

    def record(self) -> dict:
        """What survives a restart."""
        return {"id": self.id, "spec": self.spec, "mode": self.mode, "engine": self.engine_name, "estimate": self.estimate, "kind": self.kind,
                "status": self.status, "outputs": self.outputs, "error": self.error, "created": self.created, "started": self.started,
                "finished": self.finished, "candidates": self.candidates, "stage": self.stage}

    @classmethod
    def from_record(cls, r: dict) -> "Job":
        j = cls(r["spec"], r["mode"], r["engine"], r["estimate"], r.get("kind", "image"))
        j.id, j.status, j.outputs, j.error = r["id"], r["status"], r.get("outputs", []), r.get("error", "")
        j.created, j.started, j.finished = r.get("created", time.time()), r.get("started"), r.get("finished")
        j.candidates, j.stage = r.get("candidates", []), r.get("stage", "")
        return j

    def snapshot(self) -> dict:
        elapsed = (time.time() - self.started) if self.started and not self.finished else ((self.finished or 0) - (self.started or 0))
        eta = None
        if self.status == "running" and self.total and self.step and self.engine_name != "mock":
            eta = max(0, round(self.estimate["seconds"] - elapsed)) if elapsed < self.estimate["seconds"] else None
        return {
            "id": self.id, "mode": self.mode, "kind": self.kind, "status": self.status, "stage": self.stage, "detail": self.detail,
            "stages": self.stages, "step": self.step, "total": self.total, "title": self.spec.get("title") or self.spec.get("id"),
            "preview": f"/files/jobs/{self.id}/preview.jpg?v={self.preview_v}" if self.preview_v else None,
            "outputs": self.outputs, "error": self.error, "created": self.created, "elapsed": round(elapsed or 0),
            "estimate": self.estimate, "eta": eta, "engine": self.engine_name,
            "candidates": self.candidates, "spec": self.spec if self.status in ("error", "cancelled") else None,
        }


class JobManager:
    def __init__(self, get_engine):
        self.get_engine = get_engine          # callable (name) -> engine instance
        self.jobs: dict[str, Job] = {}
        self.order: list[str] = []
        self.q: queue.Queue[str] = queue.Queue()
        self.version = 0
        self.cond = threading.Condition()
        self._last_notify = 0.0
        self._load()
        threading.Thread(target=self._worker, daemon=True, name="photogen-worker").start()

    # ---- persistence: a restart never loses the queue and never silently re-runs an interrupted render ----
    def _save(self, job: Job) -> None:
        try:
            d = config.JOBS / job.id
            d.mkdir(parents=True, exist_ok=True)
            tmp = d / "job.json.tmp"
            tmp.write_text(json.dumps(job.record()))
            tmp.replace(d / "job.json")
        except OSError:
            pass

    def _load(self) -> None:
        recs = []
        for f in config.JOBS.glob("*/job.json"):
            try:
                recs.append(json.loads(f.read_text()))
            except (OSError, ValueError):
                continue
        for r in sorted(recs, key=lambda r: r.get("created", 0)):
            j = Job.from_record(r)
            if j.status == "running":
                j.status, j.error = "interrupted", "The app stopped while this was rendering. Press Resume to run it again."
                self._save(j)
            self.jobs[j.id] = j
            self.order.append(j.id)
            if j.status == "queued":
                self.q.put(j.id)

    def resume(self, job_id: str) -> None:
        job = self.jobs[job_id]
        if job.status != "interrupted":
            raise ValueError("Only an interrupted job can be resumed")
        job.status, job.error, job.step, job.total = "queued", "", 0, 0
        job.cancel.clear()
        self._save(job)
        self.q.put(job.id)
        self._bump()

    # ---- notifications -------------------------------------------------------------------
    def _bump(self, force: bool = True) -> None:
        now = time.time()
        if not force and now - self._last_notify < 0.25:
            return
        self._last_notify = now
        with self.cond:
            self.version += 1
            self.cond.notify_all()

    def wait_change(self, seen: int, timeout: float = 15.0) -> int:
        with self.cond:
            self.cond.wait_for(lambda: self.version != seen, timeout)
            return self.version

    # ---- API -----------------------------------------------------------------------------
    def submit(self, spec: dict, mode: str, engine, estimate: dict, kind: str = "image") -> Job:
        job = Job(spec, mode, engine.name, estimate, kind)
        self.jobs[job.id] = job
        self.order.append(job.id)
        self._save(job)
        self.q.put(job.id)
        self._bump()
        return job

    def cancel(self, job_id: str) -> None:
        job = self.jobs[job_id]
        job.cancel.set()
        if job.status == "queued":
            job.status, job.finished = "cancelled", time.time()
            self._save(job)
        self._bump()

    def list(self) -> list[dict]:
        return [self.jobs[i].snapshot() for i in reversed(self.order)]

    def clear_finished(self) -> None:
        keep = ("queued", "running", "interrupted")
        for i in self.order:
            if self.jobs[i].status not in keep:
                shutil.rmtree(config.JOBS / i, ignore_errors=True)
        self.order = [i for i in self.order if self.jobs[i].status in keep]
        self.jobs = {i: self.jobs[i] for i in self.order}
        self._bump()

    # ---- worker --------------------------------------------------------------------------
    def _worker(self) -> None:
        while True:
            job = self.jobs.get(self.q.get())
            if job is None or job.status != "queued":
                continue
            try:
                self._run(job)
            except Exception as e:             # the worker must outlive any single job
                job.status, job.error, job.finished = "error", f"{type(e).__name__}: {e}", time.time()
                self._save(job)
                self._bump()

    def _render_images(self, job: Job, engine, ctx: JobContext):
        """Render, upscale, score the likeness, and retry with a new seed while the face looks wrong.
        Returns (processed, spec_used) where processed = [(image, seconds, likeness_scores)]."""
        spec, final = job.spec, job.mode != "draft"
        p = dict(spec.get("post", {}) or {})
        if spec.get("model") == "realistic":          # no face reference is used, so a likeness score (and retries on it) would be noise
            p["verify_likeness"] = False
        retries = int(p.get("auto_retry", 0)) if (final and spec["output"]["count"] == 1 and p.get("verify_likeness")) else 0
        best, attempts = None, []
        for attempt in range(retries + 1):
            used = {**spec, "sampling": {**spec["sampling"], "seed": spec["sampling"]["seed"] + SEED_STEP * attempt}}
            results = engine.render(used, job.mode, ctx)
            processed = []
            for img, secs in results:
                if final and p.get("upscale", "none") != "none":
                    ctx.stage("Upscaling")
                    img = post_mod.upscale(img, p["upscale"])
                scores = None
                if final and p.get("verify_likeness") and used["characters"]:
                    ctx.stage("Checking likeness")
                    scores = post_mod.likeness(img, used["characters"])
                processed.append((img, secs, scores))
            quality = min([min(s["score"] for s in sc) for _, _, sc in processed if sc] or [1.0])
            attempts.append((quality, processed, used))
            if best is None or quality > best[0]:
                best = (quality, processed, used)
            if all(post_mod.likeness_ok(sc) for _, _, sc in processed):
                break
            if attempt < retries:
                job.detail = f"Face matched only {quality:.0%}. Trying again ({attempt + 1}/{retries})"
                self._bump()
        if len(attempts) > 1:                       # show every try so the user can promote another one
            jdir = config.JOBS / job.id
            jdir.mkdir(parents=True, exist_ok=True)
            job.candidates = []
            for k, (q, proc, used) in enumerate(attempts):
                f = jdir / f"cand{k}.jpg"
                th = proc[0][0].copy()
                th.thumbnail((512, 512))
                th.convert("RGB").save(f, quality=85)
                job.candidates.append({"url": f"/files/jobs/{job.id}/{f.name}", "score": round(q, 3), "seed": used["sampling"]["seed"], "chosen": used is best[2]})
        return best[1], best[2]

    def _run(self, job: Job) -> None:
        job.status, job.started = "running", time.time()
        self._save(job)
        jdir = config.JOBS / job.id
        jdir.mkdir(parents=True, exist_ok=True)
        names = [s["name"] for s in job.stages]

        def on_stage(name: str, detail: str = "") -> None:
            if name in names:
                idx = names.index(name)
                for i, s in enumerate(job.stages):
                    if i < idx and s["state"] != "done":
                        s["state"] = "done"
                    elif i == idx:
                        s["state"] = "active"
                    elif s["state"] == "done" and i > idx:       # next image in a batch / retry: reset
                        s["state"] = "pending"
            job.stage, job.detail = name, detail
            if name in ("Preparing faces", "Preparing"):
                job.step = job.total = 0
            self._bump()

        def on_progress(step: int, total: int, preview: Image.Image | None) -> None:
            job.step, job.total = step, total
            if preview is not None:
                pv = preview.copy()
                pv.thumbnail((640, 640))
                pv.convert("RGB").save(jdir / "preview.jpg", quality=80)
                job.preview_v += 1
            self._bump(force=preview is not None)

        ctx = JobContext(on_stage, on_progress, job.cancel.is_set)
        try:
            engine = self.get_engine(job.engine_name)
            if job.kind == "video":
                for path, secs in engine.render(job.spec, job.mode, ctx):
                    ctx.check()
                    out = outputs.save_video(path, job.spec, engine.name, secs)
                    job.outputs.append({"url": url_for(out), "thumb": url_for(out.parent / "thumbs" / (out.stem + ".jpg")),
                                        "id": f"{out.parent.name}/{out.stem}", "video": True})
            else:
                processed, used = self._render_images(job, engine, ctx)
                ctx.check()
                for i, (img, secs, scores) in enumerate(processed):
                    path = outputs.save_image(img, used, job.mode, engine.name, i, secs, scores)
                    job.outputs.append({"url": url_for(path), "thumb": url_for(path.parent / "thumbs" / (path.stem + ".jpg")),
                                        "id": f"{path.parent.name}/{path.stem}", "likeness": scores})
            for s in job.stages:
                s["state"] = "done"
            job.status = "done"
        except Cancelled:
            job.status = "cancelled"
        except Exception as e:  # surface every failure to the UI, never die silently
            job.status, job.error = "error", f"{type(e).__name__}: {e}"
            (jdir / "error.log").write_text(traceback.format_exc())
        job.finished = time.time()
        self._save(job)
        self._bump()
