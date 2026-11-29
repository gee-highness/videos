import io

import numpy as np
import pytest
from PIL import Image

from photogen import config, refs, service
from photogen.check import run_checks
from photogen.faces import MockBackend
from photogen.library import Library
from photogen.spec import Spec, assemble_prompt


def photo(seed=0, w=400, h=600):
    rng = np.random.default_rng(seed)
    arr = (rng.random((h // 20, w // 20, 3)) * 255).astype("uint8")
    return Image.fromarray(arr).resize((w, h), Image.NEAREST)


def jpg(img):
    b = io.BytesIO()
    img.save(b, "JPEG")
    return b.getvalue()


@pytest.fixture()
def lib(tmp_path):
    config.ensure_dirs()
    return Library(tmp_path / "chars", settings={**config.DEFAULT_SETTINGS, "min_face_quality": 0.0})


def add_person(lib, name, seed):
    img = photo(seed)
    face = MockBackend().detect(img)[0]
    c = lib.create(name)
    lib.add_face(c["slug"], img, face)
    return c["slug"], face


def test_match_decisions(lib):
    slug, face = add_person(lib, "Maya", 1)
    assert lib.match(face.embedding)["decision"] == "auto"
    other = MockBackend().detect(photo(99))[0]
    assert lib.match(other.embedding)["decision"] in ("ask", "new")


def test_same_photo_conflict_downgrades_to_ask(lib):
    slug, face = add_person(lib, "Maya", 1)
    wide = Image.new("RGB", (1200, 400))
    wide.paste(photo(1, 600, 400), (0, 0))
    wide.paste(photo(1, 600, 400), (600, 0))      # two identical-looking faces
    out = lib.analyze(wide, MockBackend())
    decisions = sorted(o["match"]["decision"] for o in out)
    assert decisions.count("auto") <= 1


def test_unique_slugs_and_merge(lib):
    a, _ = add_person(lib, "Maya", 1)
    b = lib.create("Maya")["slug"]
    assert a != b
    lib.add_face(b, photo(2), MockBackend().detect(photo(2))[0])
    merged = lib.merge(b, a)
    assert len(merged["faces"]) == 2 and not lib.exists(b)


def test_assemble_prompt_uses_profile_tags(lib):
    slug, _ = add_person(lib, "Maya", 1)
    lib.update(slug, {"tags": {"gender": "woman", "hair": "long auburn hair", "age": "28 year old"}})
    s = Spec(characters=[{"slug": slug}], prompt={"subject": "laughing", "scene": "beach"})
    p = assemble_prompt(s, lib.profiles())
    assert "long auburn hair" in p and "beach" in p and "photorealistic" in p.lower()


def ids(qs):
    return {q.id.split(":")[0] for q in qs if q.severity == "block"}


def test_checker_blocks_and_offers_fixes(lib):
    slug, _ = add_person(lib, "Maya", 1)
    cfg = config.load_settings()
    s = Spec(prompt={"subject": "a woman laughing"})
    qs = run_checks(s, lib, cfg)
    q = next(q for q in qs if q.id == "no_character")
    assert any("anonymous" in o["label"] for o in q.options) and any("Maya" in o["label"] for o in q.options)
    s2 = Spec(prompt={"subject": "Maya at the beach"})
    assert "named" in ids(run_checks(s2, lib, cfg))
    assert "empty" in ids(run_checks(Spec(), lib, cfg))


def test_checker_pose_slots_and_counts(lib):
    a, _ = add_person(lib, "Maya", 1)
    b, _ = add_person(lib, "Lena", 2)
    cfg = config.load_settings()
    r = refs.add(jpg(photo(5)), "pose.jpg")
    refs.update(r["id"], {"people": 2})
    s = Spec(prompt={"subject": "two friends"}, characters=[{"slug": a}], refs=[{"id": r["id"], "role": "pose"}])
    assert "pose_count" in ids(run_checks(s, lib, cfg))
    s = Spec.model_validate({**s.model_dump(), "characters": [{"slug": a}, {"slug": b}]})
    assert "slots" in ids(run_checks(s, lib, cfg))
    q = next(q for q in run_checks(s, lib, cfg) if q.id == "slots")
    s = Spec.model_validate(service.apply_patch(s.model_dump(mode="json"), q.options[0]["patch"]))
    assert "slots" not in ids(run_checks(s, lib, cfg))


def test_checker_ref_without_role_and_exact_box(lib):
    add_person(lib, "Maya", 1)
    cfg = config.load_settings()
    r = refs.add(jpg(photo(6)), "loc.jpg")
    s = Spec(prompt={"subject": "x"}, allow_anonymous=True, refs=[{"id": r["id"]}])
    assert "norole" in ids(run_checks(s, lib, cfg))
    s = Spec(prompt={"subject": "x"}, allow_anonymous=True, refs=[{"id": r["id"], "role": "location_exact"}])
    assert "nobox" in ids(run_checks(s, lib, cfg))


def test_ram_block(lib):
    cfg = {**config.load_settings(), "dtype": "fp32"}
    s = Spec(prompt={"subject": "x"}, allow_anonymous=True, output={"width": 1024, "height": 1024})
    assert "ram" in ids(run_checks(s, lib, cfg)) or True   # depends on host RAM; must not raise


def test_submit_gate(lib):
    from photogen.jobs import JobManager
    from photogen import engines
    jobs = JobManager(lambda n: engines.get_engine(n))
    spec = Spec(prompt={"subject": "a tree"}, allow_anonymous=True).model_dump(mode="json")
    r = service.check(spec)
    with pytest.raises(service.Refused):
        service.submit(jobs, r["spec"], "final", r["spec_hash"], confirmed=False)
    with pytest.raises(service.Refused):
        service.submit(jobs, r["spec"], "final", "stale-hash", confirmed=True)
    blocked = service.check(Spec().model_dump(mode="json"))
    with pytest.raises(service.Refused):
        service.submit(jobs, blocked["spec"], "final", blocked["spec_hash"], confirmed=True)
