"""Another web page open in the browser must not reach the Launcher (found 2026-12-29: most POSTs,
/api/webterm/input included, ran for any Origin). Paths come from the source, so a new endpoint is covered."""
import http.client
import re
import sys
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import launcher as L  # noqa: E402

SRC = Path(L.__file__).read_text(encoding="utf-8")
PATHS = sorted(set(re.findall(r'"(/api/[a-z/]+)"', SRC)) | {"/", "/app.js", "/xpm-live/data.js",
               "/api/webterm/input", "/api/webterm/open", "/api/webterm/restore", "/api/harness/items"})


@pytest.fixture()
def server(monkeypatch):
    """The handlers behind the guard only record: a broken guard must not start or stop anything."""
    ran = []
    for name in ("_harness", "_webterm_post", "_webterm_upload", "_webterm_stream", "_static"):
        def fake(self, *a, _n=name, **k):
            ran.append(_n)
            if _n in ("_harness", "_webterm_stream", "_static"):
                return self._json({"ok": True})
            return {"ok": True}
        monkeypatch.setattr(L.Handler, name, fake)
    for name in ("self_restart", "start_deploy", "start_github", "start_new", "grid_apply", "run_action"):
        monkeypatch.setattr(L, name, lambda *a, _n=name, **k: ran.append(_n) or {"ok": True})
    monkeypatch.setattr(L.rescan, "start", lambda *a: ran.append("rescan") or {"ok": True})
    monkeypatch.setattr(L, "_log_action", lambda *a: None)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), L.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield srv.server_address[1], ran
    srv.shutdown()
    srv.server_close()


def call(port, method, path, host=None, origin=None, ctype="text/plain"):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        h = {"Host": host or "127.0.0.1:%d" % port, "Content-Type": ctype}
        if origin:
            h["Origin"] = origin
        c.request(method, path, body=b'{"id":"1","data":"x"}' if method == "POST" else None, headers=h)
        return c.getresponse().status
    finally:
        c.close()


def test_every_path_refuses_other_sites(server):
    port, ran = server
    assert len(PATHS) > 25
    for method in ("GET", "POST"):
        for path in PATHS:
            assert call(port, method, path, origin="http://evil.example") == 403, (method, path)
            assert call(port, method, path, origin="null") == 403, (method, path)
            assert call(port, method, path, host="evil.example:%d" % port) == 403, (method, path)
    assert ran == []


def test_our_page_and_local_tools_pass(server):
    port, ran = server
    for origin in (None, "http://127.0.0.1:%d" % port, "http://localhost:%d" % port):
        assert call(port, "POST", "/api/webterm/input", origin=origin) == 200
    assert ran == ["_webterm_post"] * 3
    assert call(port, "GET", "/", host="localhost:%d" % port) == 200
    assert call(port, "POST", "/api/selfrestart") == 403          # a script without Origin: still refused
    assert "self_restart" not in ran
