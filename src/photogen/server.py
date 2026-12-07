"""Local web server (standard library only, no installs needed). Binds to localhost by default."""
from __future__ import annotations

import json
import mimetypes
import re
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import config, files, outputs, refs, service
from . import engines as engines_mod
from .library import Library

MAX_BODY = 80 * 1024 * 1024
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
ROUTES: list[tuple[str, re.Pattern, str]] = []
JOBS = None  # set in serve()


def route(method: str, pattern: str):
    def deco(fn):
        ROUTES.append((method, re.compile("^" + pattern + "$"), fn.__name__))
        globals()[fn.__name__] = fn
        return fn
    return deco


class NotFound(Exception):
    pass


# ---- API -----------------------------------------------------------------------------------
@route("GET", "/api/state")
def api_state(h, q, body):
    return service.state(JOBS)


@route("POST", "/api/upload")
def api_upload(h, q, body):
    return files.save_upload(h.raw_body, q.get("name", ""))


@route("POST", "/api/faces/analyze")
def api_analyze(h, q, body):
    return {"photos": service.analyze_uploads(body["upload_ids"])}


@route("POST", "/api/faces/commit")
def api_commit(h, q, body):
    return service.commit_faces(body["assignments"])


@route("GET", "/api/characters")
def api_chars(h, q, body):
    return {"characters": Library().list()}


@route("POST", "/api/characters")
def api_char_create(h, q, body):
    return Library().create(body["name"])


@route("GET", "/api/characters/([a-z0-9-]+)")
def api_char_get(h, q, body, slug):
    lib = Library()
    c = lib.get(slug)
    c["face_list"] = [{**f, "url": lib.face_url(slug, f)} for f in c["faces"]]
    return c


@route("PATCH", "/api/characters/([a-z0-9-]+)")
def api_char_patch(h, q, body, slug):
    return Library().update(slug, body)


@route("POST", "/api/characters/([a-z0-9-]+)/describe")
def api_char_describe(h, q, body, slug):
    from . import describe, faces
    b = faces.get_backend()
    if b.name == "mock":
        raise ValueError("The real face model isn't available, so there is nothing to measure: " + (faces.backend_error or "run ./photogen models install --group tools"))
    r = describe.describe(Library(), slug, b, overwrite=bool((body or {}).get("overwrite")))
    return {**r, "character": api_char_get(h, q, {}, slug)}


@route("POST", "/api/characters/([a-z0-9-]+)/rescan")
def api_char_rescan(h, q, body, slug):
    from . import faces
    b = faces.get_backend()
    if b.name == "mock":
        raise ValueError("The real face model isn't available: " + (faces.backend_error or "run ./photogen models install --group tools"))
    return {**Library().redetect(slug, b), "character": api_char_get(h, q, {}, slug)}


@route("DELETE", "/api/characters/([a-z0-9-]+)")
def api_char_delete(h, q, body, slug):
    Library().delete(slug)
    return {"ok": True}


@route("POST", "/api/characters/([a-z0-9-]+)/merge")
def api_char_merge(h, q, body, slug):
    return Library().merge(slug, body["into"])


@route("DELETE", "/api/characters/([a-z0-9-]+)/faces/([A-Za-z0-9_-]+)")
def api_face_delete(h, q, body, slug, fid):
    return Library().remove_face(slug, fid)


@route("POST", "/api/refs")
def api_ref_add(h, q, body):
    return refs.add(h.raw_body, q.get("name", ""))


@route("PATCH", "/api/refs/([A-Za-z0-9_-]+)")
def api_ref_patch(h, q, body, rid):
    return refs.update(rid, body)


@route("DELETE", "/api/refs/([A-Za-z0-9_-]+)")
def api_ref_delete(h, q, body, rid):
    refs.delete(rid)
    return {"ok": True}


@route("GET", "/api/refs/([A-Za-z0-9_-]+)/skeleton")
def api_ref_skeleton(h, q, body, rid):
    import io
    w, hh = int(q.get("w", 256)), int(q.get("h", 384))
    buf = io.BytesIO()
    refs.pose_image(rid, w, hh, q.get("mirror") == "1").save(buf, "PNG")
    return ("image/png", buf.getvalue())


@route("POST", "/api/spec/check")
def api_check(h, q, body):
    return service.check(body["spec"])


@route("POST", "/api/spec/patch")
def api_patch(h, q, body):
    return service.apply_patch(body["spec"], body["patch"])


@route("POST", "/api/jobs")
def api_job_submit(h, q, body):
    return service.submit(JOBS, body["spec"], body["mode"], body.get("spec_hash", ""), bool(body.get("confirmed")))


@route("POST", "/api/video/check")
def api_video_check(h, q, body):
    return service.video_check(body["spec"])


@route("POST", "/api/video")
def api_video(h, q, body):
    return service.video_submit(JOBS, body["spec"], body.get("spec_hash", ""), bool(body.get("confirmed")))


@route("GET", "/api/jobs")
def api_jobs(h, q, body):
    return {"jobs": JOBS.list()}


@route("POST", "/api/jobs/([A-Za-z0-9_-]+)/cancel")
def api_job_cancel(h, q, body, jid):
    JOBS.cancel(jid)
    return {"ok": True}


@route("POST", "/api/jobs/([A-Za-z0-9_-]+)/resume")
def api_job_resume(h, q, body, jid):
    JOBS.resume(jid)
    return {"ok": True}


@route("POST", "/api/jobs/clear")
def api_jobs_clear(h, q, body):
    JOBS.clear_finished()
    return {"ok": True}


@route("GET", "/api/gallery")
def api_gallery(h, q, body):
    return {"items": outputs.gallery()}


@route("POST", "/api/gallery/favourite")
def api_fav(h, q, body):
    return outputs.set_favourite(body["id"], bool(body["value"]))


@route("POST", "/api/gallery/delete")
def api_gdelete(h, q, body):
    outputs.delete(body["id"])
    return {"ok": True}


@route("POST", "/api/gallery/restore")
def api_grestore(h, q, body):
    outputs.restore(body["id"])
    return {"ok": True}


@route("POST", "/api/settings")
def api_settings(h, q, body):
    s = config.save_settings(body)
    from . import faces
    faces.reset_backend()
    return s


# ---- HTTP plumbing -------------------------------------------------------------------------
class Handler(BaseHTTPRequestHandler):
    server_version = "PhotoGen"
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *a):   # quiet
        pass

    def _send(self, code: int, payload: bytes, ctype: str, extra: dict | None = None) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(payload)

    def _json(self, code: int, obj) -> None:
        self._send(code, json.dumps(obj).encode(), "application/json")

    def _host_ok(self) -> bool:
        """Refuse DNS-rebinding (Host not local) and cross-site writes (Origin not this page). The API has no login,
        so any website open in the browser could otherwise drive it."""
        if config.load_settings()["host"] not in LOCAL_HOSTS:
            return True                                    # the user deliberately exposed it on the network
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]").lower()
        if host not in LOCAL_HOSTS:
            return False
        origin = self.headers.get("Origin")
        if origin and origin != "null":
            oh = urllib.parse.urlparse(origin).hostname or ""
            if oh.lower() not in LOCAL_HOSTS:
                return False
        return True

    def _send_file(self, p: Path) -> None:
        """Whole file, or one byte range (browsers need ranges to seek inside videos)."""
        size = p.stat().st_size
        ctype = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
        m = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range") or "")
        if not m or not (m.group(1) or m.group(2)):
            return self._send(200, p.read_bytes(), ctype, {"Accept-Ranges": "bytes", "Cache-Control": "no-cache"})
        a, b = m.groups()
        start, end = (size - int(b), size - 1) if not a else (int(a), int(b) if b else size - 1)
        end = min(end, size - 1)
        if start > end or start >= size:
            return self._send(416, b"", ctype, {"Content-Range": f"bytes */{size}"})
        with open(p, "rb") as f:
            f.seek(start)
            data = f.read(end - start + 1)
        self._send(206, data, ctype, {"Content-Range": f"bytes {start}-{end}/{size}", "Accept-Ranges": "bytes"})

    def _dispatch(self, method: str) -> None:
        if not self._host_ok():
            self.close_connection = True
            return self._json(403, {"error": "forbidden: this app only answers requests from its own page"})
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        q = {k: v[0] for k, v in urllib.parse.parse_qs(parsed.query).items()}
        try:
            length = int(self.headers.get("Content-Length") or 0)
            if length > MAX_BODY:
                self.close_connection = True               # the body is unread: do not reuse this connection
                return self._json(413, {"error": "file too large"})
            self.raw_body = self.rfile.read(length) if length else b""
            if path.startswith("/api/"):
                if path == "/api/events" and method == "GET":
                    return self._events()
                body = {}
                if self.raw_body and "json" in (self.headers.get("Content-Type") or ""):
                    body = json.loads(self.raw_body)
                for m, pat, name in ROUTES:
                    mt = pat.match(path)
                    if m == method and mt:
                        res = globals()[name](self, q, body, *mt.groups())
                        if isinstance(res, tuple):
                            return self._send(200, res[1], res[0])
                        return self._json(200, res)
                return self._json(404, {"error": "no such endpoint"})
            if method != "GET":
                return self._json(405, {"error": "method not allowed"})
            if path.startswith("/files/"):
                _, _, key, rel = path.split("/", 3)
                p = files.resolve_url_path(key, urllib.parse.unquote(rel))
                if not p:
                    return self._json(404, {"error": "not found"})
                return self._send_file(p)
            rel = "index.html" if path in ("/", "") else path.lstrip("/")
            p = (config.WEB / rel).resolve()
            try:
                p.relative_to(config.WEB.resolve())
            except ValueError:
                return self._json(404, {"error": "not found"})
            if not p.is_file():
                return self._json(404, {"error": "not found"})
            return self._send(200, p.read_bytes(), (mimetypes.guess_type(p.name)[0] or "text/plain") + ("; charset=utf-8" if p.suffix in (".html", ".js", ".css", ".svg") else ""))
        except service.Refused as e:
            self._json(409, {"error": str(e), "refused": True})
        except (KeyError, FileNotFoundError) as e:
            self._json(404, {"error": f"not found: {e}"})
        except (ValueError, TypeError) as e:
            self._json(400, {"error": str(e)})
        except BrokenPipeError:
            pass
        except Exception as e:   # never crash the server on one bad request
            import traceback
            traceback.print_exc()
            self._json(500, {"error": f"{type(e).__name__}: {e}"})

    def _events(self) -> None:
        """Server-sent events: pushes the job list whenever anything changes."""
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Connection", "keep-alive")
        self.end_headers()
        seen = -1
        try:
            while True:
                v = JOBS.wait_change(seen)
                if v != seen:
                    seen = v
                    self.wfile.write(b"data: " + json.dumps({"jobs": JOBS.list()}).encode() + b"\n\n")
                else:
                    self.wfile.write(b": ping\n\n")
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, OSError):
            return

    def do_GET(self): self._dispatch("GET")
    def do_POST(self): self._dispatch("POST")
    def do_PATCH(self): self._dispatch("PATCH")
    def do_DELETE(self): self._dispatch("DELETE")


def make_server(host: str, port: int) -> ThreadingHTTPServer:
    global JOBS
    from .jobs import JobManager
    config.ensure_dirs()
    JOBS = JobManager(lambda name: engines_mod.get_engine(name))
    ThreadingHTTPServer.daemon_threads = True
    ThreadingHTTPServer.allow_reuse_address = True
    return ThreadingHTTPServer((host, port), Handler)


def serve(open_browser: bool = True) -> None:
    s = config.load_settings()
    srv = make_server(s["host"], s["port"])
    url = f"http://{s['host']}:{s['port']}"
    print(f"PhotoGen running at {url}   (Ctrl+C to stop)")
    if open_browser:
        threading.Timer(0.8, lambda: __import__("webbrowser").open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nbye")
