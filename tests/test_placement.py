from PIL import Image
import numpy as np
from photogen import placement, parallax


def test_box_phrase_and_composite():
    assert "left third" in placement.box_phrase([0.0, 0.5, 0.3, 0.4])
    res = Image.new("RGB", (100, 100), (255, 0, 0))
    loc = Image.new("RGB", (100, 100), (0, 0, 255))
    out = placement.composite_into_location(res, loc, [0.4, 0.4, 0.2, 0.2])
    assert out.getpixel((0, 0)) == (0, 0, 255)          # outside the box: untouched location
    assert out.getpixel((50, 50))[0] > 150               # inside: render dominates


def test_parallax_frames():
    img = Image.effect_noise((64, 48), 40).convert("RGB")
    fr = list(parallax.frames(img, 4))
    assert len(fr) == 4 and fr[0].shape == (48, 64, 3)
    assert np.abs(fr[0].astype(int) - fr[2]).sum() > 0
