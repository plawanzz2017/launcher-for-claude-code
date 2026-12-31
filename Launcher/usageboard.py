"""Menu "การใช้คำสั่ง": how /xsuperagent, /xprojectmanager and /xresearch are used on this PC.

usage/build.py reads the transcripts and writes one dashboard.html to <home>/state/usage. A click shows the page that is there
at once and makes a new one in the background; nothing runs otherwise."""
import subprocess
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIMIT = 300                                     # seconds; the machine may be busy
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
_lock = threading.Lock()
_run = {"running": False, "error": "", "took": None}


DIR = HERE / "usage"                            # build.py + template.html
OUT = HERE.parent / "state" / "usage"           # what they make


def _page() -> Path:
    return OUT / "dashboard.html"


def state() -> dict:
    try:
        at = _page().stat().st_mtime
    except OSError:
        at = 0
    with _lock:
        return {"ok": True, "at": at, **_run}


def page():
    """The page as it is, or None when it was never made."""
    try:
        return _page().read_bytes()
    except OSError:
        return None


def start() -> dict:
    """One build at a time; a second click joins the running one."""
    with _lock:
        if _run["running"]:
            return {"ok": True}
        if not (DIR / "build.py").is_file():
            return {"ok": False, "error": "ไม่พบโปรแกรม " + DIR.name}
        _run.update(running=True, error="", took=None)
    threading.Thread(target=_build, daemon=True).start()
    return {"ok": True}


def _build():
    t0, error = time.time(), ""
    try:
        r = subprocess.run([sys.executable, "build.py", "--out", str(OUT)], cwd=DIR, stdin=subprocess.DEVNULL, capture_output=True, timeout=LIMIT, creationflags=NO_WINDOW)
        if r.returncode:
            error = (r.stderr.decode("utf-8", "replace").strip().splitlines() or ["exit %d" % r.returncode])[-1][:200]
    except subprocess.TimeoutExpired:
        error = "สร้างไม่เสร็จใน %d วินาที" % LIMIT
    except OSError as e:
        error = str(e)[:200]
    with _lock:
        _run.update(running=False, error=error, took=round(time.time() - t0, 1))
