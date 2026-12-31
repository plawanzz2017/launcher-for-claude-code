"""Header ⟳ "สแกนใหม่": reads everything the program list shows again, now, step by step.

The old click (?fresh=1) answered with the previous program list and never touched GitHub, checklist or
DEV/PRD (2026-12-28). One run at a time; the page polls state() and draws the progress bar.
L = the launcher module: its caches and readers are used as they are."""
import threading
import time
import uuid

BOOT = uuid.uuid4().hex                 # a new one after every Launcher start: the page sees a restart happen
STEPS = [("snap", "โปรแกรมที่รันอยู่และพอร์ต"), ("disk", "โฟลเดอร์โปรแกรมและทะเบียนพอร์ต"),
         ("git", "สถานะ GitHub"), ("check", "ความคืบหน้างานใน checklist"), ("deploy", "สถานะ DEV / PRD")]
BUSY_WAIT = 90.0                        # a refresh already running is waited for, then read again
_lock = threading.Lock()
_state = {"running": False, "at": 0.0, "took": None, "steps": []}


def state() -> dict:
    with _lock:
        return {"ok": True, "boot": BOOT, **_state, "steps": [dict(s) for s in _state["steps"]]}


def _set(key: str, **kw):
    with _lock:
        next(s for s in _state["steps"] if s["key"] == key).update(kw)


def _step(key: str, fn):
    t0 = time.time()
    _set(key, state="run")
    try:
        note, bad = fn()
    except Exception as e:                                      # one broken source does not stop the rest
        note, bad = "%s: %s" % (type(e).__name__, e), True
    _set(key, state="error" if bad else "done", note=str(note)[:200], sec=round(time.time() - t0, 1))


def _claim(L, cache: dict):
    """The cache's own single-flight flag, so the page's background refresh does not run alongside."""
    end = time.time() + BUSY_WAIT
    while time.time() < end:
        with L._lock:
            if not cache["busy"]:
                cache["busy"] = True
                return
        time.sleep(0.2)
    raise TimeoutError("ตัวอ่านเดิมยังไม่จบใน %d วินาที" % BUSY_WAIT)


def _snap(L):
    s = L.take_snapshot()
    return "%d process · %d พอร์ต" % (len(s["procs"]), len(s["listen"])), False


def _disk(L):
    with L._lock:
        before = {p["key"] for p in L._scan_cache["data"] or []}
        L._scan_cache["at"] = 0.0
    now = {p["key"] for p in L._discover_flight()}
    extras = L.extras_all({str(p["path"]).casefold() for p in L._scan_cache["data"]})
    with L._lock:
        L._scan_cache["extras"], L._scan_cache["extras_at"] = extras, L._scan_cache["at"]
    note = "%d โปรแกรม" % (len(now) + len(extras))
    if before:
        for word, keys in (("ใหม่", now - before), ("หายไป", before - now)):
            if keys:
                note += " · %s %d: %s" % (word, len(keys), ", ".join(sorted(keys)[:4]))
    return note, False


def _git(L):
    _claim(L, L._sync_cache)
    L._sync_refresh()
    vals = [v.get("state") if isinstance(v, dict) else v for v in L._sync_cache["data"].values()]
    return "ตรวจ %d โปรแกรม · มีของใหม่ยังไม่ push %d" % (len(vals), vals.count("dirty")), False


def _check(L):
    _claim(L, L._progress_cache)
    L._progress_refresh()
    err = L._progress_cache["error"]
    return (err, True) if err else ("อ่าน %d โปรแกรม" % len(L._progress_cache["data"]), False)


def _deploy(L):
    _claim(L, L._deploy_cache)
    L._deploy_refresh()
    return "ตรวจ %d โปรแกรม" % len(L._deploy_cache["data"]), False


FNS = {"snap": _snap, "disk": _disk, "git": _git, "check": _check, "deploy": _deploy}


def _run(L):
    t0 = time.time()
    try:
        _step("snap", lambda: FNS["snap"](L))
        _step("disk", lambda: FNS["disk"](L))                   # the three below work on this list
        rest = [threading.Thread(target=_step, args=(k, lambda k=k: FNS[k](L)), daemon=True)
                for k in ("git", "check", "deploy")]
        for t in rest:
            t.start()
        for t in rest:
            t.join()
    finally:
        with _lock:
            _state.update({"running": False, "took": round(time.time() - t0, 1)})


def start(L) -> dict:
    """Start a run, or join the one already going."""
    with _lock:
        if not _state["running"]:
            _state.update({"running": True, "at": time.time(), "took": None,
                           "steps": [{"key": k, "name": n, "state": "wait", "note": "", "sec": None} for k, n in STEPS]})
            threading.Thread(target=_run, args=(L,), daemon=True, name="rescan").start()
    return state()
