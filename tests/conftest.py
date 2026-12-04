import importlib.util
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "plugins" / "my-github-ontology" / "scripts" / "mgo.py"
FIXTURE = ROOT / "tests" / "fixtures" / "ontology"


def _load():
    spec = importlib.util.spec_from_file_location("mgo", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["mgo"] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="session")
def mgo():
    return _load()


@pytest.fixture
def onto_dir(tmp_path, monkeypatch):
    """A fresh copy of the fixture ontology, with the cache dir isolated."""
    d = tmp_path / "ontology"
    shutil.copytree(FIXTURE, d)
    monkeypatch.setenv("CLAUDE_PLUGIN_DATA", str(tmp_path / "data"))
    return d
