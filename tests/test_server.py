"""End to end over real HTTP using the demo engine."""
import io
import json
import threading
import time
import urllib.request

import pytest
from PIL import Image

from photogen import server


@pytest.fixture(scope="module")
def base():
    srv = server.make_server("127.0.0.1", 0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


def call(base, method, path, body=None, raw=None):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(base + path, data=data, method=method,
                                 headers={"Content-Type": "image/jpeg" if raw else "application/json"})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def jpg(w=600, h=400, seed=7):
    import numpy as np
    arr = (np.random.default_rng(seed).random((h // 20, w // 20, 3)) * 255).astype("uint8")
    b = io.BytesIO()
    Image.fromarray(arr).resize((w, h), Image.NEAREST).save(b, "JPEG", quality=95)
    return b.getvalue()


def test_full_workflow(base):
    assert call(base, "GET", "/api/state")[1]["engine"]["demo"] is True
    # upload + analyze + commit a new character
    _, up = call(base, "POST", "/api/upload?name=a.jpg", raw=jpg())
    _, an = call(base, "POST", "/api/faces/analyze", {"upload_ids": [up["id"]]})
    face = an["photos"][0]["faces"][0]
    assert face["match"]["decision"] == "new"
    _, res = call(base, "POST", "/api/faces/commit", {"assignments": [{"upload_id": up["id"], "index": 0, "new_name": "Maya"}]})
    assert res["created"] == ["maya"]
    # same photo again is recognised
    _, up2 = call(base, "POST", "/api/upload", raw=jpg())
    _, an2 = call(base, "POST", "/api/faces/analyze", {"upload_ids": [up2["id"]]})
    assert an2["photos"][0]["faces"][0]["match"]["decision"] == "auto"
    # spec with unresolved question cannot be submitted
    spec = {"prompt": {"subject": "a woman at the beach"}}
    _, r = call(base, "POST", "/api/spec/check", {"spec": spec})
    assert r["blocking"] >= 1
    code, err = call(base, "POST", "/api/jobs", {"spec": r["spec"], "mode": "draft", "spec_hash": r["spec_hash"], "confirmed": True})
    assert code == 409
    # answer the question with the first option (Use Maya)
    q = next(q for q in r["questions"] if q["id"] == "no_character")
    _, spec2 = call(base, "POST", "/api/spec/patch", {"spec": r["spec"], "patch": q["options"][0]["patch"]})
    _, r2 = call(base, "POST", "/api/spec/check", {"spec": spec2})
    assert "maya" in [c["slug"] for c in r2["spec"]["characters"]]
    assert [q["id"] for q in r2["questions"] if q["severity"] == "block"] == ["consent:maya"]   # no consent, no render
    call(base, "PATCH", "/api/characters/maya", {"consent": {"given": True, "scope": ["private"], "by": "Maya"}})
    _, r2 = call(base, "POST", "/api/spec/check", {"spec": spec2})
    assert r2["blocking"] == 0
    # confirmed draft renders
    code, job = call(base, "POST", "/api/jobs", {"spec": r2["spec"], "mode": "draft", "spec_hash": r2["spec_hash"], "confirmed": True})
    assert code == 200
    for _ in range(100):
        j = next(x for x in call(base, "GET", "/api/jobs")[1]["jobs"] if x["id"] == job["id"])
        if j["status"] in ("done", "error", "cancelled"):
            break
        time.sleep(0.2)
    assert j["status"] == "done", j
    # gallery has it, favourite + delete + restore
    items = call(base, "GET", "/api/gallery")[1]["items"]
    assert len(items) == 1
    iid = items[0]["id"]
    assert call(base, "POST", "/api/gallery/favourite", {"id": iid, "value": True})[1]["favourite"] is True
    call(base, "POST", "/api/gallery/delete", {"id": iid})
    assert call(base, "GET", "/api/gallery")[1]["items"] == []
    call(base, "POST", "/api/gallery/restore", {"id": iid})
    assert len(call(base, "GET", "/api/gallery")[1]["items"]) == 1


def test_cancel(base):
    _, r = call(base, "POST", "/api/spec/check", {"spec": {"prompt": {"subject": "a tree"}, "allow_anonymous": True, "sampling": {"steps": 60}}})
    _, job = call(base, "POST", "/api/jobs", {"spec": r["spec"], "mode": "final", "spec_hash": r["spec_hash"], "confirmed": True})
    time.sleep(1.0)
    call(base, "POST", f"/api/jobs/{job['id']}/cancel")
    for _ in range(50):
        j = next(x for x in call(base, "GET", "/api/jobs")[1]["jobs"] if x["id"] == job["id"])
        if j["status"] != "running" and j["status"] != "queued":
            break
        time.sleep(0.2)
    assert j["status"] == "cancelled"


def test_path_traversal_blocked(base):
    for p in ("/files/library/../../etc/passwd", "/files/outputs/%2e%2e/%2e%2e/etc/passwd", "/..%2f..%2fetc/passwd"):
        try:
            urllib.request.urlopen(base + p)
            assert False, p
        except urllib.error.HTTPError as e:
            assert e.code in (404, 400)
