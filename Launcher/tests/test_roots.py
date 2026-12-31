"""Several project folders: on / off at any time, keys never collide, nothing on disk is touched."""
import json
import os
import sys
import threading
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import launcher as L  # noqa: E402
import roots as R  # noqa: E402


def program(root, name):
    (root / name / "docs").mkdir(parents=True)
    (root / name / "docs" / "start.ps1").write_text("python app.py\n", encoding="utf-8")
    (root / name / "app.py").write_text("print(1)\n", encoding="utf-8")


@pytest.fixture()
def two(tmp_path, monkeypatch):
    home, work = tmp_path / "home", tmp_path / "Work"
    for r in (home, work):
        program(r, "app")
    program(work, "suite/web")
    monkeypatch.setattr(R, "CONFIG", tmp_path / "launcher.config.json")
    R.save({"edition": "x", "roots": [{"name": "home", "path": str(home), "on": True, "bare": True}], "main": "home"})
    return home, work


def test_without_a_config_nothing_changes(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "CONFIG", tmp_path / "none.json")
    assert [(r["path"], r["bare"], r["main"]) for r in R.active()] == [(R.HERE.parent, True, True)]
    assert R.main_path() == L.WORKSPACE and not R.shared()


def test_second_folder_gets_its_own_keys_and_can_be_switched_off(two):
    home, work = two
    assert R.change("add", path=str(work)) == ""
    assert sorted(d["key"] for d in L.discover_all({})) == ["Work:app", "Work:suite/web", "app"]
    assert R.holds(work / "app") and not R.holds(work)
    assert R.change("off", "Work") == ""
    assert [d["key"] for d in L.discover_all({})] == ["app"] and not R.holds(work / "app")
    assert R.change("on", "Work") == "" and R.change("forget", "Work") == ""
    assert (work / "suite" / "web" / "app.py").is_file() and len(R.everything()) == 1
    assert R.config()["edition"] == "x"                       # the rest of the file is kept


def test_claude_is_found_where_its_own_installer_puts_it(tmp_path, monkeypatch):
    own = tmp_path / ".local" / "bin"
    own.mkdir(parents=True)
    (own / "claude.exe").write_bytes(b"MZ")
    monkeypatch.setattr(R.Path, "home", lambda: tmp_path)
    monkeypatch.setenv("PATH", str(tmp_path))
    R.claude_on_path()
    R.claude_on_path()                                        # once is enough
    assert os.environ["PATH"].split(os.pathsep) == [str(tmp_path), str(own)]


def test_refusals(two, tmp_path):
    home, work = two
    assert "ซ้อน" in R.change("add", path=str(home / "app")) and "ซ้อน" in R.change("add", path=str(tmp_path))
    assert R.change("add", path="") and R.change("add", path="rel") and R.change("add", path=str(tmp_path / "no"))
    assert R.change("off", "home") and R.change("forget", "home")             # the main folder stays
    R.change("add", path=str(work))
    assert "Work:app" in R.change("off", "Work", busy=["app", "Work:app"])
    assert R.change("off", "Work", busy=["app", "Workshop:app"]) == ""
    assert R.change("main", "Work")                                           # off: cannot be the main one


def test_main_folder_decides_where_new_programs_go(two):
    home, work = two
    R.change("add", path=str(work))
    assert R.change("main", "Work") == "" and R.main_path() == work.resolve()
    assert "app" in [d["key"] for d in L.discover_all({})]                    # keys of the first folder never change
    assert "home" not in R.change("off", "home", busy=["Work:app"]) and [r["name"] for r in R.active()] == ["Work"]


def test_same_name_twice_and_the_picker(two, tmp_path):
    other = tmp_path / "x" / "Work"
    other.mkdir(parents=True)
    R.change("add", path=str(two[1]))
    R.change("add", path=str(other))
    assert [r["name"] for r in R.everything()] == ["home", "Work", "Work 2"]
    d = R.browse(str(tmp_path))
    assert {"home", "Work", "x"} <= set(d["dirs"]) and d["up"] == str(tmp_path.parent)
    assert R.browse("")["dirs"] and not R.browse("rel")["ok"] and not R.browse(str(tmp_path / "no"))["ok"]


def test_endpoint(two, monkeypatch):
    monkeypatch.setattr(L.webterm, "list_sessions", lambda: [])
    srv = ThreadingHTTPServer(("127.0.0.1", 0), L.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = "http://127.0.0.1:%d/api/roots" % srv.server_address[1]

    def post(**b):
        return json.load(urllib.request.urlopen(urllib.request.Request(url, json.dumps(b).encode()), timeout=10))
    try:
        assert [r["name"] for r in post(op="add", path=str(two[1]))["roots"]] == ["home", "Work"]
        assert post(op="off", name="home")["ok"] is False
        assert len(json.load(urllib.request.urlopen(url, timeout=10))["roots"]) == 2
    finally:
        srv.shutdown()
