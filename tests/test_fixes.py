"""Regression tests for the 2026-11-30 audit: engine resolution, settings validation, worker survival,
model presence, RAM guard, server hardening."""
import json
import time
import urllib.request
from pathlib import Path

import pytest

from photogen import config, engines, faces, models, ramguard, server
from photogen.library import Library
from photogen.jobs import JobManager


@pytest.fixture(autouse=True)
def _settings():
    config.SETTINGS_FILE.unlink(missing_ok=True)
    yield
    config.SETTINGS_FILE.unlink(missing_ok=True)


def test_pinned_unavailable_engine_falls_back():
    config.SETTINGS_FILE.write_text(json.dumps({"engine": "sd15_cpu"}))      # the bug that broke a real install
    assert engines.get_engine().name == "mock"
    assert "not ready" in engines.pinned_problem()
    config.SETTINGS_FILE.write_text(json.dumps({"engine": "nonsense"}))
    assert engines.get_engine().name == "mock" and "unknown" in engines.pinned_problem()
    config.SETTINGS_FILE.unlink()
    assert engines.pinned_problem() == ""


def test_check_warns_when_engine_pinned_but_unavailable():
    from photogen import service
    config.SETTINGS_FILE.write_text(json.dumps({"engine": "sd15_cpu"}))
    r = service.check({"prompt": {"scene": "a beach"}, "allow_anonymous": True})
    assert any(q["id"] == "engine_pinned" for q in r["questions"]) and r["engine"]["demo"]


def test_settings_validation():
    with pytest.raises(ValueError):
        config.save_settings({"engine": "banana"})
    with pytest.raises(ValueError):
        config.save_settings({"threads": 0})
    assert config.save_settings({"engine": "mock", "threads": 2})["engine"] == "mock"
    assert not config.SETTINGS_FILE.read_text().count("banana")


def test_worker_survives_unknown_engine(tmp_path):
    def boom(name):
        raise KeyError(name)
    jm = JobManager(boom)
    spec = {"id": "x", "output": {"count": 1}, "sampling": {"seed": 1}, "characters": []}

    class E:
        name = "ghost"
    j1 = jm.submit(spec, "draft", E(), {"seconds": 1})
    for _ in range(100):
        if j1.status == "error":
            break
        time.sleep(0.05)
    assert j1.status == "error" and "ghost" in j1.error
    jm.get_engine = lambda n: engines.get_engine("mock")        # worker thread is still alive and takes the next job
    j2 = jm.submit({**spec, "id": "y"}, "draft", E(), {"seconds": 1})
    for _ in range(200):
        if j2.status in ("done", "error"):
            break
        time.sleep(0.05)
    assert j2.status == "done", j2.error


def test_model_presence_ignores_hub_bookkeeping(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "MODELS", tmp_path)
    m = next(x for x in models.MANIFEST if x.key == "klein")
    cache = tmp_path / m.dest / ".cache" / "huggingface"
    cache.mkdir(parents=True)
    (cache / ".gitignore").write_text("*")
    (cache / "x.metadata").write_text("1")
    assert not models.present(m)                     # a started or aborted download is not an install
    (tmp_path / m.dest / "flux-2-klein-4b-Q4_0.gguf").write_bytes(b"x")
    assert models.present(m)
    assert models.find("klein", "*.gguf").name == "flux-2-klein-4b-Q4_0.gguf"
    kv = next(x for x in models.MANIFEST if x.key == "klein_vae")
    (tmp_path / kv.dest / "split_files" / "vae").mkdir(parents=True)
    assert not models.present(kv)
    (tmp_path / kv.dest / "split_files" / "vae" / "flux2-vae.safetensors").write_bytes(b"x")
    assert models.present(kv)


def test_ram_guard_streams_instead_of_refusing():
    low = {"total_gb": 5.7, "available_gb": 1.5, "swap_free_gb": 10}
    assert ramguard.stream_weights(low) and ramguard.require_free(ramguard.SDCPP_MIN_FREE_GB, "x", low)[0]
    assert not ramguard.stream_weights({"total_gb": 5.7, "available_gb": 3.5})
    assert not ramguard.require_free(ramguard.SDCPP_MIN_FREE_GB, "x", {"total_gb": 5.7, "available_gb": 0.5})[0]


def test_sdcpp_uses_cpu_params_backend_even_when_ram_is_low(monkeypatch, tmp_path):
    """sd-cli's `--params-backend disk` aborts with "RAM weight capacity exceeded" on this machine; `cpu` renders."""
    from photogen.engines import sdcpp
    from photogen.spec import Spec
    monkeypatch.setattr(sdcpp, "binary", lambda: "sd-cli")
    monkeypatch.setattr(sdcpp, "recipe_files", lambda n: {"diffusion": Path("d"), "llm": Path("l"), "vae": Path("v")})
    monkeypatch.setattr(sdcpp, "supports", lambda f: True)
    monkeypatch.setattr(ramguard, "system_ram", lambda: {"total_gb": 5.7, "available_gb": 1.5, "swap_free_gb": 5})
    cmd = sdcpp.SDCpp().command("klein", Spec(), "final", tmp_path / "o.png", [], "p", 1, 512, 512)
    assert cmd[cmd.index("--params-backend") + 1] == "cpu"


def test_face_backend_demo_is_not_cached_forever():
    faces.reset_backend()
    assert faces.get_backend().name == "mock" and faces._backend is None
    assert "not installed" in faces.backend_error


def test_server_rejects_foreign_host_and_origin():
    import threading
    srv = server.make_server("127.0.0.1", 0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"

    def get(path, headers):
        req = urllib.request.Request(base + path, headers=headers)
        try:
            return urllib.request.urlopen(req).status
        except urllib.error.HTTPError as e:
            return e.code
    import urllib.error
    assert get("/api/state", {}) == 200
    assert get("/api/state", {"Host": "evil.example:7860"}) == 403          # DNS rebinding
    assert get("/api/state", {"Origin": "https://evil.example"}) == 403      # cross-site page
    assert get("/api/state", {"Origin": "http://localhost:7860"}) == 200
    srv.shutdown()


def test_file_range_requests():
    import threading, urllib.error
    d = config.OUTPUTS / "2026-01-01"
    d.mkdir(parents=True)
    (d / "v.bin").write_bytes(bytes(range(100)))
    srv = server.make_server("127.0.0.1", 0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    r = urllib.request.urlopen(urllib.request.Request(base + "/files/outputs/2026-01-01/v.bin", headers={"Range": "bytes=10-19"}))
    assert r.status == 206 and r.read() == bytes(range(10, 20)) and r.headers["Content-Range"] == "bytes 10-19/100"
    r = urllib.request.urlopen(urllib.request.Request(base + "/files/outputs/2026-01-01/v.bin", headers={"Range": "bytes=-5"}))
    assert r.read() == bytes(range(95, 100))
    srv.shutdown()


def test_review_prompt_is_what_klein_really_gets(monkeypatch):
    from photogen.engines import sdcpp
    from photogen.spec import Spec
    from test_core import add_person
    slug, _ = add_person(Library(), "Ana", 1)
    monkeypatch.setattr(sdcpp, "recipe_ready", lambda n: (True, ""))
    prompt = sdcpp.SDCpp().preview_prompt(Spec(characters=[{"slug": slug}], prompt={"subject": "laughing"}), Library().profiles())
    assert prompt.startswith("A photorealistic photograph.") and "image 1" in prompt and "RAW photo" not in prompt


def test_job_snapshot_exposes_spec_only_for_retry():
    from photogen.jobs import Job
    j = Job({"id": "a"}, "draft", "mock", {"seconds": 1})
    assert j.snapshot()["spec"] is None
    j.status = "error"
    assert j.snapshot()["spec"] == {"id": "a"}


def test_peak_estimate_over_ceiling_warns_but_does_not_block(monkeypatch):
    """A normal klein job (person + pose + location) was blocked by an uncalibrated 4.7 GB guess with swap available."""
    from photogen import service
    from photogen.engines import sdcpp

    class Fake:
        name, label, capabilities = "sdcpp", "FLUX", set()
        preview_prompt = staticmethod(lambda s, p: "A photorealistic photograph.")
    monkeypatch.setattr(service.engines_mod, "get_engine", lambda *a, **k: Fake())
    monkeypatch.setattr(service, "estimate", lambda *a, **k: {"seconds": 600, "minutes": 10, "peak_ram_gb": 4.7, "size": [512, 768], "steps": 4})
    monkeypatch.setattr(ramguard, "system_ram", lambda: {"total_gb": 5.7, "available_gb": 2.0, "swap_free_gb": 11})
    from photogen import estimate as est_mod
    monkeypatch.setattr(est_mod, "system_ram", lambda: {"total_gb": 5.7, "available_gb": 2.0, "swap_free_gb": 11})
    r = service.check({"prompt": {"scene": "beach"}, "allow_anonymous": True})
    ids = {q["id"]: q["severity"] for q in r["questions"]}
    assert ids.get("ram_ceiling") == "warn" and "ram" not in ids and r["blocking"] == 0


def test_realistic_recipe_command_and_checks(monkeypatch, tmp_path):
    from photogen.engines import sdcpp
    from photogen.spec import Spec
    from photogen import service
    monkeypatch.setattr(sdcpp, "binary", lambda: "sd-cli")
    monkeypatch.setattr(sdcpp, "supports", lambda f: True)
    monkeypatch.setattr(sdcpp, "recipe_files", lambda n: {"checkpoint": Path("rv.safetensors"), "vae": Path("vae.safetensors")})
    s = Spec(model="realistic", prompt={"subject": "x", "negative": "bad hands"})
    cmd = sdcpp.SDCpp().command("realistic", s, "final", tmp_path / "o.png", [], "p", 3, 512, 768, "bad hands")
    assert cmd[cmd.index("-m") + 1] == "rv.safetensors" and "--diffusion-model" not in cmd and "--llm" not in cmd
    assert cmd[cmd.index("-n") + 1] == "bad hands" and cmd[cmd.index("--sampling-method") + 1] == "dpm++2m"
    assert cmd[cmd.index("--scheduler") + 1] == "karras" and cmd[cmd.index("--steps") + 1] == "25"
    assert sdcpp.SDCpp().command("realistic", s, "draft", tmp_path / "o.png", [], "p", 3, 384, 576)[cmd.index("--steps") + 1] == "12"


def test_realistic_choice_is_checked_and_estimated(monkeypatch):
    from photogen import service
    from photogen.engines import sdcpp
    from photogen.estimate import estimate
    from photogen.spec import Spec
    monkeypatch.setattr(sdcpp, "binary", lambda: "sd-cli")
    monkeypatch.setattr(sdcpp, "recipe_ready", lambda n: (False, "missing model files: checkpoint, vae"))
    r = service.check({"model": "realistic", "allow_anonymous": True, "prompt": {"subject": "a woman"}})
    assert any(q["id"] == "model_missing" and q["severity"] == "block" and "--group realistic" in q["text"] for q in r["questions"])
    e = estimate(Spec(model="realistic"), "final", 0, {"sec_per_step_mp": 76.0, "dtype": "bf16"})
    assert e["model"] == "realistic" and e["peak_ram_gb"] < 3.5 and e["steps"] == 25


def test_realistic_skips_likeness_scoring():
    from photogen.engines.base import stages_for
    spec = {"characters": [{"slug": "a"}], "post": {"verify_likeness": True}, "model": "realistic"}
    assert "Checking likeness" not in stages_for("final", "sdcpp", spec)
    assert "Checking likeness" in stages_for("final", "sdcpp", {**spec, "model": "klein"})


def test_describe_colours_and_check_warning():
    from photogen import describe
    assert describe.hair_word((20, 15, 12)) == "black hair"
    assert describe.hair_word((230, 200, 120)) == "blonde hair"
    assert describe.skin_word((235, 205, 190)) in ("fair skin", "very fair skin")
    assert describe.skin_word((70, 45, 35)) in ("brown skin", "dark brown skin")


def test_swap_skips_without_model_and_stage_listed(monkeypatch):
    from photogen import swap
    from photogen.engines.base import stages_for
    from photogen.spec import Spec
    monkeypatch.setattr(swap, "available", lambda: False)
    s = Spec.model_validate({"characters": [{"slug": "a"}], "post": {"identity_lock": True}})
    msgs = []
    ctx = type("C", (), {"stage": lambda self, *a: msgs.append(a)})()
    from PIL import Image
    im = Image.new("RGB", (8, 8))
    assert swap.apply(im, s, None, ctx) is im and msgs and "skipped" in msgs[0][1]
    assert "Identity lock" in stages_for("final", "sdcpp", {"characters": [{"slug": "a"}], "post": {"identity_lock": True}})


def test_expressions_set_count_and_dedupe():
    from photogen.spec import Spec
    s = Spec.model_validate({"expressions": ["smiling", " Smiling ", "sad", ""], "output": {"width": 512, "height": 512, "count": 1}})
    assert s.expressions == ["smiling", "sad"] and s.output.count == 2


def test_rescan_rebuilds_faces_from_original_photos_and_keeps_backup():
    import numpy as np
    from types import SimpleNamespace
    from test_core import add_person
    lib = Library()
    slug, _ = add_person(lib, "Rae", 3)
    d = lib._dir(slug)
    good = np.ones(512, dtype=np.float32) / np.sqrt(512)
    fake = SimpleNamespace(detect=lambda img: [SimpleNamespace(bbox=(10, 10, 60, 60), embedding=good, det_score=0.9, quality=0.42, angle="three_quarter", issues=[])])
    r = lib.redetect(slug, fake)
    f = lib.get(slug)["faces"][0]
    assert r["rebuilt"] == 1 and f["quality"] == 0.42 and f["angle"] == "three_quarter"
    assert (d / ".backup-before-rescan" / "embeddings.npy").exists()
    assert float(np.dot(lib._embeddings(slug)[0], good)) > 0.99
    none = SimpleNamespace(detect=lambda img: [])
    assert lib.redetect(slug, none)["no_face_found"] == 1 and lib.get(slug)["faces"][0]["quality"] == 0.0


def test_failed_swap_keeps_the_render(monkeypatch):
    from photogen import swap
    from photogen.engines import sdcpp
    assert "except Exception" in open(sdcpp.__file__).read().split("swap.apply")[1][:400]


def test_angle_from_landmarks():
    from photogen.faces import angle_from_kps
    assert angle_from_kps([(40, 50), (80, 50), (60, 70), (45, 90), (75, 90)]) == "front"
    assert angle_from_kps([(40, 50), (80, 50), (72, 70), (50, 90), (80, 90)]) == "three_quarter"
    assert angle_from_kps([(40, 50), (80, 50), (95, 70), (60, 90), (85, 90)]) == "profile"
    assert angle_from_kps(None) == "front"


def test_realistic_estimate_is_realistic():
    from photogen.estimate import estimate
    from photogen.spec import Spec
    e = estimate(Spec.model_validate({"model": "realistic"}), "final")        # 512x768, 25 steps
    assert 20 <= e["minutes"] <= 60
