"""sd.cpp engine command building, post-processing, likeness retry, checker rules, video."""
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from photogen import config, models, outputs, post, service
from photogen.check import run_checks
from photogen.engines import sdcpp
from photogen.engines.base import JobContext, stages_for
from photogen.engines.video import ffmpeg_status, VideoEngine, VideoSpec, estimate_video, wan_frames
from photogen.library import Library
from photogen.spec import Spec
from test_core import add_person, photo


def test_pick_model_and_prompt(monkeypatch):
    monkeypatch.setattr(sdcpp, "recipe_ready", lambda n: (False, "x"))
    assert sdcpp.pick_model(Spec(characters=[{"slug": "a"}])) == "klein"
    assert sdcpp.pick_model(Spec(model="zimage")) == "zimage"
    s = Spec(prompt={"subject": "laughing", "scene": "beach", "camera": "35mm photo"})
    p = sdcpp.instruction_prompt(s, {}, ["The woman is the same person as in image 1."])
    assert "laughing" in p and "image 1" in p and p.startswith("A photorealistic photograph.")


def test_command_uses_refs_and_only_supported_flags(monkeypatch, tmp_path):
    monkeypatch.setattr(sdcpp, "binary", lambda: "/usr/bin/sd-cli")
    monkeypatch.setattr(sdcpp, "recipe_files", lambda n: {"diffusion": Path("/m/d.gguf"), "llm": Path("/m/l.gguf"), "vae": Path("/m/v.safetensors")})
    monkeypatch.setattr(sdcpp, "supports", lambda f: f == "--offload-to-cpu")
    cmd = sdcpp.SDCpp().command("klein", Spec(), "final", tmp_path / "o.png", [tmp_path / "a.png", tmp_path / "b.png"], "hello", 5, 512, 768)
    assert cmd.count("-r") == 2 and "--offload-to-cpu" in cmd and "--vae-tiling" not in cmd
    assert cmd[cmd.index("--steps") + 1] == "4" and cmd[cmd.index("-W") + 1] == "512"
    draft = sdcpp.SDCpp().command("klein", Spec(), "draft", tmp_path / "o.png", [], "hello", 5, 384, 576)
    assert draft[draft.index("--steps") + 1] == "3"


def test_build_refs_names_each_image(monkeypatch, tmp_path):
    lib = Library()
    a, _ = add_person(lib, "Maya", 1)
    b, _ = add_person(lib, "Lena", 2)
    lib.update(a, {"tags": {"gender": "woman"}})
    s = Spec(characters=[{"slug": a, "pose_slot": 1}, {"slug": b, "pose_slot": 0}])
    paths, notes = sdcpp.SDCpp().build_refs(s, False, tmp_path)
    assert len(paths) == 2 and all(p.exists() for p in paths)
    assert "image 1" in notes[0] and "first from the left" in notes[0] and "image 2" in notes[1]   # slot 0 (Lena) is image 1


def test_stage_lists_match_engines():
    s = {"post": {"upscale": "2x", "verify_likeness": True}, "characters": [{"slug": "a"}]}
    assert "Identity lock" in stages_for("final", "sdcpp", s) and "Upscaling" in stages_for("final", "sdcpp", s)
    assert "Identity lock" not in stages_for("final", "sdcpp", {**s, "post": {"identity_lock": False}})
    assert "Identity lock" in stages_for("final", "sd15_cpu", s) and "Checking likeness" in stages_for("final", "mock", s)
    assert stages_for("draft", "sdcpp", s) == ["Preparing faces", "Loading models", "Sampling", "Decoding", "Saving"]
    assert stages_for("final", "video", {"smooth": True}, "video") == ["Preparing", "Rendering", "Smoothing", "Saving"]


def test_upscale_fallback_sizes():
    img = Image.new("RGB", (256, 384), (90, 120, 150))
    assert post.upscale(img, "2x").size == (512, 768) and post.upscale(img, "1.5x").size == (384, 576) and post.upscale(img, "none").size == (256, 384)


def test_likeness_unavailable_without_real_face_model():
    assert post.likeness(photo(1), [{"slug": "x"}]) is None and post.likeness_ok(None)
    assert post.likeness_ok([{"score": 0.8}]) and not post.likeness_ok([{"score": 0.1}])


def test_auto_retry_picks_new_seed_until_good(monkeypatch):
    from photogen.jobs import Job, JobManager, SEED_STEP
    seeds, scores = [], iter([0.2, 0.3, 0.9])

    class Fake:
        name = "fake"
        def render(self, spec, mode, ctx):
            seeds.append(spec["sampling"]["seed"])
            return [(Image.new("RGB", (64, 64)), 1.0)]
    monkeypatch.setattr(post, "likeness", lambda img, chars: [{"slug": "a", "name": "A", "score": next(scores)}])
    jm = JobManager(lambda n: Fake())
    spec = Spec(characters=[{"slug": "a"}], sampling={"seed": 100}, post={"auto_retry": 2, "face_restore": "none"}).model_dump(mode="json")
    job = Job(spec, "final", "fake", {"seconds": 1})
    ctx = JobContext(lambda *a: None, lambda *a: None, lambda: False)
    processed, used = jm._render_images(job, Fake(), ctx)
    assert seeds == [100, 100 + SEED_STEP, 100 + 2 * SEED_STEP] and processed[0][2][0]["score"] == 0.9 and used["sampling"]["seed"] == 100 + 2 * SEED_STEP


def test_checker_model_rules():
    lib = Library()
    cfg = config.load_settings()
    slug, _ = add_person(lib, "Maya", 1)
    ids = lambda s: {q.id for q in run_checks(s, lib, cfg) if q.severity == "block"}
    assert "zimage_refs" in ids(Spec(model="zimage", characters=[{"slug": slug}], prompt={"subject": "x"}))
    assert "zimage_refs" not in ids(Spec(model="zimage", allow_anonymous=True, prompt={"subject": "a tree"}))


def test_models_manifest_and_find(tmp_path, monkeypatch):
    keys = [m.key for m in models.MANIFEST]
    assert len(keys) == len(set(keys)) and {"klein", "klein_llm", "klein_vae", "zimage", "wan_i2v"} <= set(keys)
    monkeypatch.setattr(config, "MODELS", tmp_path)
    (tmp_path / "klein_vae" / "split_files" / "vae").mkdir(parents=True)
    f = tmp_path / "klein_vae" / "split_files" / "vae" / "flux2-vae.safetensors"
    f.write_text("x")
    assert models.find("klein_vae", "flux2-vae.safetensors") == f and models.find("klein", "*.gguf") is None


def test_wan_frames_rule_and_estimates():
    assert wan_frames(2) % 4 == 1 and wan_frames(0.1) >= 5
    fast = estimate_video(VideoSpec(mode="pan_zoom", seconds=3))
    slow = estimate_video(VideoSpec(mode="wan_i2v", seconds=3, width=480, height=320))
    assert fast["minutes"] < 1 < slow["minutes"]


@pytest.mark.skipif(not ffmpeg_status()[0], reason="ffmpeg missing or broken on this machine")
def test_pan_zoom_video_end_to_end():
    """Real ffmpeg render of a camera move over a generated still, saved + listed in the gallery."""
    from photogen.jobs import JobManager
    from photogen import engines
    day = config.OUTPUTS / "2026-01-01"
    day.mkdir(parents=True, exist_ok=True)
    photo(3, 320, 480).save(day / "still.png")
    r = service.video_check({"source": "2026-01-01/still", "mode": "pan_zoom", "move": "push_in", "seconds": 1, "fps": 12})
    assert r["blocking"] == 0
    jm = JobManager(lambda n: engines.get_engine(n))
    with pytest.raises(service.Refused):
        service.video_submit(jm, r["spec"], r["spec_hash"], confirmed=False)
    snap = service.video_submit(jm, r["spec"], r["spec_hash"], confirmed=True)
    import time
    for _ in range(200):
        j = next(x for x in jm.list() if x["id"] == snap["id"])
        if j["status"] in ("done", "error"):
            break
        time.sleep(0.2)
    assert j["status"] == "done", j["error"]
    item = next(g for g in outputs.gallery() if g["kind"] == "video")
    assert item["url"].endswith(".mp4") and (config.OUTPUTS / item["id"].split("/")[0] / (item["id"].split("/")[1] + ".mp4")).stat().st_size > 1000
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames,width", "-of", "json",
                            str(config.OUTPUTS / item["id"].split("/")[0] / (item["id"].split("/")[1] + ".mp4"))], capture_output=True, text=True)
    assert int(json.loads(probe.stdout)["streams"][0]["nb_frames"]) == 12
    # the video entry carries its own source so it can be remade
    assert service.video_check({"mode": "pan_zoom"})["blocking"] >= 1       # no source: asks


def test_broken_ffmpeg_hint_reaches_the_user_without_blocking(monkeypatch):
    from photogen.engines import video
    monkeypatch.setattr(video, "_ff_cache", (None, "ffmpeg is installed but broken (x). Fix: sudo pacman -Syu"))
    r = service.video_check({"source": "2026-01-01/none", "mode": "pan_zoom"})
    assert "sudo pacman -Syu" in r["modes"]["pan_zoom"]["reason"] and r["modes"]["pan_zoom"]["ready"]
    assert [q["id"] for q in r["questions"]] == ["source_gone"]      # only the missing picture blocks


def test_pan_zoom_falls_back_to_animated_webp_when_ffmpeg_is_broken(monkeypatch):
    """Always runs: ffmpeg unavailable => same camera move rendered with Pillow."""
    from photogen.jobs import JobManager
    from photogen import engines
    from photogen.engines import video
    import time
    monkeypatch.setattr(video, "_ff_cache", (None, "ffmpeg is installed but broken. Fix: sudo pacman -Syu"))
    day = config.OUTPUTS / "2026-01-02"
    day.mkdir(parents=True, exist_ok=True)
    photo(4, 256, 384).save(day / "still.png")
    r = service.video_check({"source": "2026-01-02/still", "mode": "pan_zoom", "move": "pan_right", "seconds": 1, "fps": 10})
    assert r["blocking"] == 0 and r["modes"]["pan_zoom"]["ready"]
    jm = JobManager(lambda n: engines.get_engine(n))
    snap = service.video_submit(jm, r["spec"], r["spec_hash"], confirmed=True)
    for _ in range(200):
        j = next(x for x in jm.list() if x["id"] == snap["id"])
        if j["status"] in ("done", "error"):
            break
        time.sleep(0.1)
    assert j["status"] == "done", j["error"]
    item = next(g for g in outputs.gallery() if g["kind"] == "video")
    assert item["url"].endswith(".webp")
    webp = config.OUTPUTS / item["id"].split("/")[0] / (item["id"].split("/")[1] + ".webp")
    with Image.open(webp) as im:
        assert im.n_frames == 10 and im.size == (256, 384)
    outputs.delete(item["id"])
    assert not [g for g in outputs.gallery() if g["kind"] == "video"]
    outputs.restore(item["id"])
    assert [g for g in outputs.gallery() if g["kind"] == "video"]


def test_ramguard_and_worst_case():
    from photogen import ramguard
    ok, _ = ramguard.check(2.0, {"total_gb": 5.7, "available_gb": 3.0, "swap_free_gb": 8})
    assert ok
    ok, msg = ramguard.check(3.0, {"total_gb": 5.7, "available_gb": 1.0, "swap_free_gb": 1})
    assert not ok and "free" in msg
    ok, msg = ramguard.check(4.5, {"total_gb": 16, "available_gb": 12, "swap_free_gb": 0})
    assert not ok and "limit" in msg


def test_queue_survives_restart_and_never_auto_reruns():
    import json
    from photogen import config
    from photogen.jobs import Job, JobManager
    j = Job({"id": "x", "output": {"count": 1}, "characters": []}, "final", "mock", {"seconds": 5})
    j.status = "running"
    (config.JOBS / j.id).mkdir(parents=True)
    (config.JOBS / j.id / "job.json").write_text(json.dumps(j.record()))
    m = JobManager(lambda n: None)
    assert m.jobs[j.id].status == "interrupted"            # not restarted behind the user's back
    m.resume(j.id)
    assert m.jobs[j.id].status in ("queued", "running", "error")


def test_draft_and_final_differ_only_in_size_and_steps(monkeypatch, tmp_path):
    from pathlib import Path
    from photogen.engines import sdcpp
    from photogen.spec import Spec
    monkeypatch.setattr(sdcpp, "binary", lambda: "sd-cli")
    monkeypatch.setattr(sdcpp, "supports", lambda f: False)
    f = {k: Path("/m/" + k) for k in ("diffusion", "llm", "vae")}
    monkeypatch.setattr(sdcpp, "recipe_files", lambda n: f)
    s = Spec.model_validate({"prompt": {"subject": "x"}, "allow_anonymous": True, "model": "klein", "sampling": {"seed": 5}})
    e = sdcpp.SDCpp()
    a = e.command("klein", s, "draft", tmp_path / "o.png", [], "p", 5, 384, 640)
    b = e.command("klein", s, "final", tmp_path / "o.png", [], "p", 5, 512, 832)
    diff = {x for x in range(len(a)) if a[x] != b[x]}
    assert {a[i - 1] for i in diff} <= {"--steps", "-W", "-H"}      # same seed, prompt, models, refs


def test_require_free_blocks_low_ram():
    from photogen import ramguard
    ok, msg = ramguard.require_free(2.7, "FLUX", {"total_gb": 5.7, "available_gb": 0.7, "swap_free_gb": 8})
    assert not ok and "0.7 GB" in msg and "Close" in msg
    assert ramguard.require_free(2.7, "FLUX", {"total_gb": 5.7, "available_gb": 3.1})[0]
    assert ramguard.require_free(2.7, "FLUX", {"total_gb": 0})[0]          # unreadable meminfo never blocks
