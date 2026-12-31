import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import launcher as L  # noqa: E402


@pytest.fixture(autouse=True)
def private_action_log(tmp_path, monkeypatch):
    """Tests must not write into the real docs\\logs\\actions.log (fake pushes/tickets showed up there)."""
    monkeypatch.setattr(L, "ACTION_LOG", tmp_path / "actions.log")


@pytest.fixture(autouse=True)
def private_limit_steps(tmp_path, monkeypatch):
    """A test that runs the metrics sampler must not add steps to the real burn-rate log."""
    import tokenrate
    monkeypatch.setattr(tokenrate, "STEPS", tmp_path / "limit_steps.json")
    monkeypatch.setattr(tokenrate, "_log", None)


@pytest.fixture(autouse=True)
def no_tab_env(monkeypatch):
    """A claude running inside a Launcher tab has WEBTERM_* set; hook subprocesses the tests start
    inherited them and refused to write (WEBTERM_PROJECT_DIR != the test transcript, 2026-12-17)."""
    for k in ("WEBTERM_PROJECT_DIR", "WEBTERM_STATUS_DIR", "WEBTERM_SESSION"):
        monkeypatch.delenv(k, raising=False)
