import json
from pathlib import Path

import pytest
from PIL import Image

from photogen import config, vme

SCRIPT = {"version": 1, "meta": {"title": "t", "format": {"aspect": "9:16", "width": 1080, "height": 1920, "fps": 30}},
          "setup": {"scene": "apartment-default", "background": "kitchen", "lighting": "studioSoft", "camera": "closeup", "voice": {"rate": 1.0}},
          "cues": [{"do": "expression", "name": "happy", "weight": 0.6},
                   {"do": "gesture", "name": "wave"},
                   {"do": "say", "text": "Good evening everyone, welcome to the show tonight."},
                   {"do": "camera", "preset": "halfbody", "move": "dolly", "duration": 1},
                   {"do": "lighting", "value": "dramaticWarm"},
                   {"do": "say", "text": "Today we look at how a short film gets made from start to finish."},
                   {"do": "walkTo", "target": "spot-dining"},
                   {"do": "say", "text": "Thanks for watching."}]}


def _script(tmp_path):
    p = tmp_path / "demo.vme.json"
    p.write_text(json.dumps(SCRIPT))
    return p


def test_timeline_cursor(tmp_path):
    tl = vme.timeline(SCRIPT)
    say1 = next(e for e in tl if e["do"] == "say")
    assert say1["start"] == 0 and say1["end"] > 3            # non-blocking cues before it start together
    assert [e["start"] for e in tl[:3]] == [0, 0, 0]
    assert tl[3]["start"] == say1["end"]                      # camera cue comes after the line


def test_bad_script(tmp_path):
    p = tmp_path / "bad.json"
    p.write_text(json.dumps({"version": 2, "cues": []}))
    with pytest.raises(vme.ScriptError):
        vme.load_script(p)


def test_storyboard_and_refs(tmp_path):
    room = tmp_path / "kitchen.png"
    Image.effect_noise((200, 300), 60).convert("RGB").save(room)
    vme.import_refs([room], "room")
    m = vme.storyboard(_script(tmp_path), character=None, name="demo")
    assert len(m["shots"]) >= 3
    assert m["size"] == [512, 896]
    first = json.loads((config.SPECS / m["shots"][0]["spec"]).read_text())
    assert "kitchen" in first["prompt"]["scene"] and "smiling" in first["prompt"]["subject"] or "wave" in first["prompt"]["subject"]
    assert first["refs"] and first["refs"][0]["role"] == "location_inspiration"
    assert any(s["lighting"] == "dramaticWarm" for s in m["shots"])
    assert any(s["framing"] == "fullbody" for s in m["shots"])         # walking
    assert m["shots"][0]["spec"].endswith(".json") and "confirmed" not in first


def test_assemble_and_export(tmp_path):
    from photogen import outputs
    m = vme.storyboard(_script(tmp_path), name="demo", max_shots=3)
    for s in m["shots"]:
        img = Image.effect_noise((512, 896), 80).convert("RGB")
        outputs.save_image(img, {"id": s["id"]}, "final", "mock", 0)
    stills = vme.latest_stills(m)
    assert set(stills) == {s["id"] for s in m["shots"]}
    out = vme.assemble(m, stills, fps=6, fade=0.2)
    assert out.exists() and out.suffix in (".mp4", ".webp")
    repo = tmp_path / "videos"
    (repo / "projects" / "es99").mkdir(parents=True)
    done = vme.export_to_videos(list(stills.values())[:2], repo, "es99")
    assert [d.name for d in done] == ["01.jpg", "02.jpg"]
    assert "AI-generated pictures" in (repo / "projects/es99/image-credits.md").read_text()


def test_export_blocks_people(tmp_path):
    from photogen import outputs
    repo = tmp_path / "videos"
    (repo / "projects").mkdir(parents=True)
    p = outputs.save_image(Image.new("RGB", (64, 64)), {"id": "x", "characters": [{"slug": "ann"}]}, "final", "mock", 0)
    with pytest.raises(vme.ExportRefused):
        vme.export_to_videos([p], repo, "es99")
    with pytest.raises(vme.ExportRefused):                      # the old override flag no longer works
        vme.export_to_videos([p], repo, "es99", include_people=True)
    from photogen.library import Library
    lib = Library(); lib.create("Ann")
    lib.update("ann", {"consent": {"given": True, "scope": ["private"]}})
    with pytest.raises(vme.ExportRefused):                      # private consent is not publish consent
        vme.export_to_videos([p], repo, "es99")
    lib.update("ann", {"consent": {"given": True, "scope": ["publish"]}})
    assert vme.export_to_videos([p], repo, "es99")
    with pytest.raises(vme.ExportRefused):
        vme.export_to_videos([p], tmp_path / "nope", "es99")
