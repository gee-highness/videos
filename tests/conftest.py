import os
import sys
import tempfile
from pathlib import Path

_tmp = tempfile.mkdtemp(prefix="photogen-test-")
os.environ["PHOTOGEN_ROOT"] = _tmp
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
(Path(_tmp) / "web").mkdir()
(Path(_tmp) / "web" / "index.html").write_text("<html>ok</html>")

import shutil

import pytest


@pytest.fixture(autouse=True)
def _clean_data():
    """Every test starts with an empty library / outputs (they share one temp data root)."""
    from photogen import config
    for d in (config.CHARS, config.REFS, config.OUTPUTS, config.INBOX, config.JOBS):
        shutil.rmtree(d, ignore_errors=True)
    config.ensure_dirs()
    yield
