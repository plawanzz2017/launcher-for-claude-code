"""Web terminal sessions for the Launcher's "web version" mode.

Each session = one ConPTY (pywinpty) running pwsh in a project folder, usually with Claude Code.
Sessions live in this process, independent of each other and of any browser tab: closing or
reloading the page only detaches; the next page load replays the buffered output and goes on.
All sessions share ONE server-sent-events stream per page (browsers allow ~6 connections per host,
so one stream per tab would starve the rest of the UI).
"""
from __future__ import annotations

import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import unicodedata
from collections import deque
from datetime import datetime, timezone
from pathlib import Path

import roots

BUF_MAX = 400_000            # chars of output kept per session for replay after a page reload
KEEPALIVE_S = 5             # also how fast a closed page is noticed
NO_WINDOW = 0x08000000
SAMPLE_S = 2.0               # metrics sampling period
HISTORY = 300                # samples kept (= 10 min at 2 s)
_TEMP = Path(os.environ.get("TEMP") or os.environ.get("TMP") or ".")
# ~\.claude\statusline.ps1 writes <WEBTERM_STATUS_DIR>\<WEBTERM_SESSION>.json on every redraw
# (model, ctx %, cost, 5h/wk limits) and drops the limit bars from the line when both are set.
STATUS_DIR = _TEMP / "claude" / "launcherweb-status"
LIMIT_DIRS = (STATUS_DIR, _TEMP / "claude" / "wtgrid-status")   # limits are account-wide
# Files pasted / dropped into a tab's input box land here, one folder per session; the tab's
# close() removes its own folder (temp-file rule: the code that makes them removes them).
PASTE_DIR = _TEMP / "claude" / "launcherweb-paste"
UPLOAD_MAX = 200 * 1024 * 1024
# The web page is only an interface: F5 / reload never stops anything. When NO page has been
# connected for IDLE_TICKS one-second ticks (browser / Launcher tab closed), every tab is
# suspended: its terminal text goes to SCROLL_DIR, the tab set stays open=True, and the next
# page reopens it with that text replayed (claude --continue). Ticks, not wall time, so a PC
# waking from sleep does not count the sleep as idle. Closing a tab with x = clearing its data.
# 300, not 20: at 100 % CPU the page's stream stalls > 20 s while the browser is still open, and
# every tab's claude (with its background agents) was killed mid-run (app-a, 2026-12-13).
# A tab still working (turn open or background agents / shells on its footer) is never suspended:
# load problems are for the agents / xprojectmanager to handle, not for the Launcher (user, 2026-12-13).
IDLE_TICKS = 300
SCROLL_DIR = Path(os.environ.get("LOCALAPPDATA") or _TEMP) / "Launcher" / "scrollback"
SCROLL_FLUSH_TICKS = 30      # also flushed periodically: a hard Launcher kill loses <= 30 s
on_suspend = lambda: []      # noqa: E731 - launcher.py: stop programs the web pane started, return their keys
_clients = [0]
_watch = {"thread": None}
BUSY_S = 3.0                # snapshot rewritten this recently = claude is generating
on_closed = lambda s: None    # noqa: E731 - launcher.py: stop the program and its services once the tab is gone
app_pids = lambda key: []    # noqa: E731 - launcher.py plugs in "pids of this program's own server"
# Open tabs survive a Launcher restart: the tab set (project keys, in order) is saved on every
# open / close; the first page after a restart reopens it (claude --continue = same conversation).
# Saved only on user actions, never when a session dies, so stop.ps1 killing pwsh first keeps the set.
TABS_STATE = Path(os.environ.get("LOCALAPPDATA") or _TEMP) / "Launcher" / "webtabs.json"
_restored = [False]          # auto-restore runs once per Launcher process
# tabs the helper's launcher:watch found dead / stuck: key -> {reason, since, prompt, ran}; on disk
# so a restart keeps them. Shown black + blinking white until a turn ran and ended (user, 2026-11-18)
REPAIR_STATE = TABS_STATE.parent / "repair.json"
_repair_lock = threading.Lock()

_cond = threading.Condition()
_sessions: dict = {}         # id -> Session
_ids = itertools.count(1)
_version = [0]               # bumps whenever the session set or a session's liveness changes


class Session:
    def __init__(self, sid: str, key: str, path: str, proc):
        self.id, self.key, self.path, self.proc = sid, key, path, proc
        self.buf = ""
        self.base = 0            # offset of buf[0] in the session's whole output
        self.resume_seen = 0     # output offset up to which a "Resume this conversation?" is answered
        self.alive = True
        self.started = time.time()
        self.used = self.started     # last keystroke / paste from the user - "most recently used" for the wtgrid move
        self.snap = "lw%d-%s" % (os.getpid(), sid)     # unique across Launcher restarts

    @property
    def total(self) -> int:
        return self.base + len(self.buf)

    def info(self) -> dict:
        return {"id": self.id, "key": self.key, "path": self.path, "alive": self.alive,
                "started": self.started, "used": self.used}


def _bump():
    _version[0] += 1
    _cond.notify_all()


def proj_folder_name(path) -> str:
    """claude's transcript folder name for a project dir: every non-alphanumeric -> '-'
    ('app-d' -> 'codex-CRM-DEV'; replacing only the path separators missed the underscore)."""
    return re.sub(r"[^A-Za-z0-9]", "-", str(path))


def session_dir_exists(path: str, home: Path = None) -> bool:
    """Claude keeps a transcript folder per project dir; --continue without one fails
    ("No conversation found to continue") and drops the tab to a bare pwsh prompt, so only
    resume where a conversation (.jsonl) exists - a folder holding only memory/ is not one."""
    home = home or Path(os.environ.get("USERPROFILE") or Path.home())
    d = home / ".claude" / "projects" / proj_folder_name(path)
    return d.is_dir() and any(d.glob("*.jsonl"))


def shell_cmd(path: str, claude: bool = True, home: Path = None) -> list:
    if not claude:
        return ["pwsh", "-NoLogo", "-NoExit"]
    more = ["--continue"] if session_dir_exists(path, home) else []
    script = roots.claude_script()
    if script:                             # share edition: claude with the installed kit
        return ["pwsh", "-NoLogo", "-NoExit", "-ExecutionPolicy", "Bypass", "-File", script] + more
    # A plain claude: every session works as the super agent by default (user, 2026-12-31), which
    # tools\super_gate_hook.py sets at SessionStart, in a tab as in any other terminal. The project
    # manager and its team start with /xprojectmanager.
    # separate args, never one quoted "claude --continue": pwsh would just print that string
    cmd = ["claude"] + more
    return ["pwsh", "-NoLogo", "-NoExit", "-Command"] + cmd


SESSION_ENV = ("CLAUDECODE", "CLAUDE_PID", "CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_CHILD_SESSION",
               "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_CODE_SESSION_ATTENDED", "CLAUDE_CODE_EXECPATH")


def child_env(base: dict = None) -> dict:
    """The Launcher's env minus the identity of a Claude session that may have started it,
    so claude in a tab is a session of its own, not a nested child.
    Tabs never run claude's updater: a restore opens ~10 at once and they raced it on the
    locked claude.exe ("× Auto-update failed", 2026-11-18); the user's own sessions update it."""
    env = dict(os.environ if base is None else base)
    for k in list(env):
        if k.upper() in SESSION_ENV or k.upper().startswith("CLAUDE_CODE_MESSAGING_"):
            env.pop(k)
    env.setdefault("DISABLE_AUTOUPDATER", "1")
    # claude asks "Resume this conversation?" when a long conversation sat idle; in a tab nobody
    # sees that menu and the prompt the user sent waits behind it (app-d, many times up to
    # 2026-11-24). Push its threshold out of reach; answer_resume() covers any that still shows.
    env.setdefault("CLAUDE_CODE_RESUME_THRESHOLD_MINUTES", str(RESUME_NEVER_MIN))
    return env


RESUME_NEVER_MIN = 10 * 365 * 24 * 60
# the menu's own shape (selector before "1. Resume", then "2. Start a new", then its footer), so
# text that only talks about the menu - a reply quoting it - never gets an Enter
_RESUME_RE = re.compile(r"Resumethisconversation\?.{0,800}?[>❯]1\.Resume.{0,300}?2\.Startanew.{0,600}?Entertoconfirm", re.S)


def resume_menu_in(text: str) -> bool:
    """claude's idle "Resume this conversation?" menu, drawn whole in this raw output."""
    return bool(_RESUME_RE.search(re.sub(r"\s+", "", _ANSI_RE.sub("", text))))


def answer_resume(s: Session, delay: float = 0.5) -> bool:
    """The user already pressed send, so they want this conversation to go on: pick the default
    "1. Resume" (Enter) once per appearance. Only output drawn since the last answer counts,
    and never the restored scrollback, so an old menu in it is not answered again."""
    with _cond:
        since = max(s.resume_seen, s.base)
        text = s.buf[max(since - s.base, len(s.buf) - MENU_TAIL):]
        if not resume_menu_in(text):
            return False
        s.resume_seen = s.total
    _log_resume(s)

    def go():
        time.sleep(delay)                  # let claude finish drawing the menu first
        if s.alive:
            s.proc.write("\r")
    threading.Thread(target=go, daemon=True, name="webterm-resume-" + s.id).start()
    return True


def _log(text: str) -> None:
    try:
        with open(Path(__file__).resolve().parent / "docs" / "logs" / "actions.log", "a", encoding="utf-8") as f:
            f.write("[%s] webterm %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), text))
    except OSError:
        pass


def _log_resume(s: Session) -> None:
    _log("%s: answered claude's 'Resume this conversation?' -> 1. Resume" % s.key)


def _reader(s: Session):
    while True:
        try:
            data = s.proc.read(65536)
        except Exception:                # EOF / pty closed
            break
        if not data:
            if not s.proc.isalive():
                break
            time.sleep(0.02)
            continue
        with _cond:
            s.buf += data
            if len(s.buf) > BUF_MAX:
                cut = len(s.buf) - BUF_MAX
                s.buf = s.buf[cut:]
                s.base += cut
            _cond.notify_all()
        if "onfirm" in data or "Resume" in data:   # cheap pre-check; the menu's own words
            answer_resume(s)
    with _cond:
        s.alive = False
        _bump()


def open_session(key: str, path: str, claude: bool = True, cols: int = 120, rows: int = 32) -> dict:
    from winpty import PtyProcess        # lazy: the rest of the Launcher runs without pywinpty
    cmd = shell_cmd(path, claude)
    with _cond:
        sid = "t%d" % next(_ids)
    env = child_env()
    env["WEBTERM_SESSION"] = "lw%d-%s" % (os.getpid(), sid)
    env["WEBTERM_STATUS_DIR"] = str(STATUS_DIR)
    env["WEBTERM_DIRECT"] = "1"               # webterm_ask_hook.py --wait may answer questions itself
    # hook + statusline write the tab's files only for a claude whose transcript is in this
    # project's folder: a claude started from inside the tab inherits WEBTERM_SESSION too
    env["WEBTERM_PROJECT_DIR"] = str(path)
    proc =PtyProcess.spawn(subprocess.list2cmdline(cmd), cwd=path, env=env,
                            dimensions=(max(rows, 5), max(cols, 20)))
    _ensure_sampler()
    with _cond:
        s = Session(sid, key, path, proc)
        s.buf = load_scroll(key)             # terminal text kept when the browser was closed
        s.resume_seen = s.total              # a menu in the old scrollback is history, not live
        _sessions[sid] = s
        _bump()
    threading.Thread(target=_reader, args=(s,), daemon=True, name="webterm-" + sid).start()
    save_tabs()
    return {"ok": True, "session": s.info()}


def save_tabs(state_path: Path = None) -> None:
    """Remember the current tab set. With no tabs left the last set stays as keys for the
    Restore button, flagged open=False so a restart does not bring back tabs the user closed."""
    state_path = state_path or TABS_STATE
    with _cond:
        keys = list(dict.fromkeys(s.key for s in _sessions.values()))
    prev = load_tabs(state_path)
    if not keys:
        keys = prev["keys"] if prev else []
        is_open = False
    else:
        is_open = True
    _write_tabs({"keys": keys, "open": is_open, "apps": prev["apps"] if prev else [],
                 "savedAt": int(time.time())}, state_path)


def load_tabs(state_path: Path = None):
    """{'keys': [...], 'open': bool, 'apps': [...], 'savedAt': int} or None.
    apps = programs the web pane had started when the browser closed (restarted on reopen)."""
    try:
        raw = json.loads((state_path or TABS_STATE).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None
    keys = [str(k) for k in raw.get("keys") or [] if k]
    if not keys:
        return None
    return {"keys": keys, "open": bool(raw.get("open")), "apps": [str(a) for a in raw.get("apps") or [] if a],
            "savedAt": raw.get("savedAt")}


def repair_prompt(key: str, reason: str) -> str:
    """Sent to the stuck tab by the Launcher itself after an Esc (user, 2026-11-20: fix it, don't ask)."""
    return ("[Launcher] รอบที่แล้วของ %s ค้าง (%s) — Launcher กด Esc ให้แล้ว ตรวจว่าค้างเพราะอะไร "
            "แล้วทำงานต่อจากที่ค้างไว้ (อย่าลบข้อมูล)" % (key, reason))


STUCK_CPU = 2.0      # % of the machine: a tab whose claude tree uses more is running a long tool, not stuck


MENU_TAIL = 3000     # chars of raw output: a menu still open is the last thing claude drew
_ANSI_RE = re.compile(r"\x1b\[[0-9;?<>=]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[()][A-Z0-9]|\x1b.")
_MENU_RE = re.compile(r"Enterto(?:confirm|select)|Escto(?:cancel|close|goback)", re.I)   # 2.1.358: lower case


def menu_open(sid: str) -> bool:
    """A claude menu waits for a key: "Resume this conversation?" after a long idle, permission
    prompts... The prompt the user sent sits behind it, so the turn looks hung - but Esc + a
    repair paste only reopens the same menu (app-d, 3 repairs on 2026-11-23). Words in the raw
    stream are split by cursor moves, so whitespace is dropped before matching."""
    with _cond:
        s = _sessions.get(sid)
        tail = s.buf[-MENU_TAIL:] if s else ""
    return bool(_MENU_RE.search(re.sub(r"\s+", "", _ANSI_RE.sub("", tail))))


def stuck_verdict(sid: str) -> str:
    """'stuck' only when this claude's own turn is open and its process tree is idle; else why not."""
    turn, _ = session_turn(sid)
    if turn != "run":
        return "turn not open"                     # finished, or left open by a killed claude
    if menu_open(sid):
        return "menu open (waiting for the user)"
    if open_question(sid):                         # Esc would cancel it unanswered (app-a, 2026-12-25)
        return "question open (waiting for the user)"
    with _m_lock:
        cpu = (_m.get("latest") or {}).get("sess", {}).get(sid, {}).get("cpu")
    if isinstance(cpu, (int, float)) and cpu >= STUCK_CPU:
        return "working (cpu %.1f%%)" % cpu
    return "stuck"


def auto_repair(sid: str, prompt: str, delay: float = 2.0) -> None:
    """Esc (interrupt the hung turn), then the prompt as one paste + Enter - in the background."""
    def go():
        write(sid, "\x1b")
        time.sleep(delay)
        write(sid, "\x1b[200~" + prompt + "\x1b[201~")
        time.sleep(0.1)
        write(sid, "\r")
    threading.Thread(target=go, daemon=True, name="webterm-repair-" + sid).start()


def load_repairs() -> dict:
    try:
        raw = json.loads(REPAIR_STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {str(k): v for k, v in raw.items() if isinstance(v, dict)} if isinstance(raw, dict) else {}


def _save_repairs(d: dict) -> None:
    REPAIR_STATE.parent.mkdir(parents=True, exist_ok=True)
    tmp = REPAIR_STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, REPAIR_STATE)


def repair_set(key: str, reason: str, now: float = None) -> dict:
    """Mark a project's tab as being repaired; the same key again keeps the first 'since'."""
    with _repair_lock:
        d = load_repairs()
        e = d.get(key) or {"since": int(now if now is not None else time.time()), "ran": False}
        e.update(reason=reason, prompt=repair_prompt(key, reason))
        d[key] = e
        _save_repairs(d)
        return dict(e)


def repair_clear(key: str) -> bool:
    with _repair_lock:
        d = load_repairs()
        if key not in d:
            return False
        d.pop(key)
        _save_repairs(d)
        return True


def repair_step(key: str, turn: str):
    """Sampler hook per tab: a turn that ran after the mark and then ended clears it.
    Returns the live mark or None."""
    with _repair_lock:
        d = load_repairs()
        e = d.get(key)
        if e is None:
            return None
        if turn == "run" and not e.get("ran"):
            e["ran"] = True
            _save_repairs(d)
        elif turn == "idle" and e.get("ran"):
            d.pop(key)
            _save_repairs(d)
            return None
        return dict(e)


def restore_keys(auto: bool, state_path: Path = None) -> list:
    """Keys to reopen. auto=True (page load) gives them once per process, only when no tab
    exists and the set was still open when the Launcher stopped; auto=False = Restore button."""
    with _cond:
        if auto and (_restored[0] or _sessions):
            return []
        _restored[0] = True
    last = load_tabs(state_path)
    if not last or (auto and not last["open"]):
        return []
    return last["keys"]


def take_apps(state_path: Path = None) -> list:
    """Programs to start again after a browser-close suspend; handed out once."""
    last = load_tabs(state_path)
    if not last or not last["apps"]:
        return []
    _write_tabs(dict(last, apps=[]), state_path)
    return last["apps"]


def _get(sid: str):
    with _cond:
        return _sessions.get(sid)


def write(sid: str, data: str) -> dict:
    s = _get(sid)
    if s is None:
        return {"ok": False, "error": "unknown session"}
    if not s.alive:
        return {"ok": False, "error": "session ended"}
    s.proc.write(data)
    s.used = time.time()
    return {"ok": True}


def resize(sid: str, cols: int, rows: int) -> dict:
    s = _get(sid)
    if s is None:
        return {"ok": False, "error": "unknown session"}
    if s.alive:
        s.proc.setwinsize(max(int(rows), 5), max(int(cols), 20))
    return {"ok": True}


def close(sid: str) -> dict:
    """Kill the shell and everything it started (claude, node, dev servers) - the tab is gone."""
    with _cond:
        s = _sessions.pop(sid, None)
        if s is None:
            return {"ok": False, "error": "unknown session"}
        _bump()
    save_tabs()
    if s.alive:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(s.proc.pid)], creationflags=NO_WINDOW,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            s.proc.terminate(force=True)
        except Exception:
            pass
    threading.Thread(target=_stop_leftovers, args=(s,), daemon=True, name="webterm-left-" + sid).start()
    _drop_paste_dir(s)
    _scroll_file(s.key).unlink(missing_ok=True)      # x = the user cleared this tab
    return {"ok": True}


# x on a tab stops everything the tab started: tests, servers, overnight runs (user, 2026-12-28:
# hfab.sh of a closed app-a tab had kept the PC at 100 % CPU). taskkill /T only follows parent
# links, and a script whose starting shell already ended has none; every process of a tab inherits
# WEBTERM_SESSION, so the rest is found by that mark. A bash started by another bash hides its
# environment from Windows: it is reached from a marked process below it.
# Left alone: other tabs, the user's own desktop apps, Docker, databases, services of OTHER programs.
_BASH = ("bash.exe", "sh.exe")
_BROWSERS = ("chrome.exe", "msedge.exe", "msedgewebview2.exe", "firefox.exe")
_OURS = {"claude.exe", "conhost.exe", "openconsole.exe"}          # protected for proc_reaper, not here
_SHARED = {"docker desktop.exe", "com.docker.backend.exe", "com.docker.service.exe", "nssm.exe"}
_WINDOWS = {"", "system", "registry", "system idle process", "svchost.exe", "services.exe", "lsass.exe",
            "csrss.exe", "smss.exe", "wininit.exe", "msmpeng.exe", "runtimebroker.exe"}
_MARK_RE = re.compile(r"lw(\d+)-")
LEFT_ROUNDS, LEFT_WAIT_S = 6, 1.5      # something still starting, a loop caught between two jobs


def pick_leftovers(procs: dict, mark: str, project: str, keep: set, apps: set = frozenset()) -> list:
    """Pids to stop, starters before what they started, so a loop cannot start its next job.
    procs = pid -> (ppid, born, name, command line, WEBTERM_SESSION, WEBTERM_PROJECT_DIR).
    keep = pids left alone with all they started; apps = names left alone the same way (a browser
    only when it is not headless)."""
    kids = {}
    for pid, (ppid, born, *_) in procs.items():
        if ppid in procs and ppid != pid and procs[ppid][1] <= born:       # else ppid is a reused pid
            kids.setdefault(ppid, []).append(pid)
    up = {k: p for p, ks in kids.items() for k in ks}

    def spread(roots) -> dict:
        out, queue = {}, deque(roots)
        while queue:
            pid = queue.popleft()
            if pid not in out:
                out[pid] = True
                queue.extend(kids.get(pid, ()))
        return out

    def gone(m) -> bool:                                 # mark of a Launcher that no longer runs
        x = _MARK_RE.match(m)
        return bool(x) and not procs.get(int(x[1]), (0, 0, ""))[2].startswith("python")

    here = _norm_dir(project)
    roots = set()
    for pid, (_, _, name, cmd, m, d) in procs.items():
        run = _HL_DIR_RE.search(cmd) if name.startswith("python") else None
        if not (m and (m == mark or (d and _norm_dir(d) == here and gone(m)))
                or run and _norm_dir(run.group(1)) == here):
            continue
        roots.add(pid)
        pid = up.get(pid)
        while pid is not None and procs[pid][2] in _BASH and not procs[pid][4]:
            roots.add(pid)
            pid = up.get(pid)
    safe = spread([p for p, r in procs.items() if p in keep
                   or r[2] in apps and not (r[2] in _BROWSERS and "--headless" in r[3])])

    def depth(pid):
        n = 0
        while pid in up:
            pid, n = up[pid], n + 1
        return n

    return [p for p in spread(sorted(roots, key=depth)) if p not in safe]


def _proc_table() -> dict:
    import psutil
    ppids, out = psutil._psplatform.ppid_map(), {}
    for p in psutil.process_iter(["name"]):
        if (p.info["name"] or "").lower() in _WINDOWS:
            continue                                     # a third of all processes, slow to ask, never a tab's
        cmd, env = "", {}
        try:
            cmd, env = " ".join(p.cmdline()), p.environ()
        except (psutil.Error, OSError):
            pass                                         # a system process: name and time still count
        try:
            out[p.pid] = (ppids.get(p.pid, 0), p.create_time(), (p.info["name"] or "").lower(), cmd,
                          env.get("WEBTERM_SESSION", ""), env.get("WEBTERM_PROJECT_DIR", ""))
        except (psutil.Error, OSError):
            continue
    return out


def _tool(name: str):
    import importlib
    tools = str(Path(__file__).resolve().parents[1] / "tools")
    if tools not in sys.path:
        sys.path.append(tools)
    return importlib.import_module(name)


def _disarm(path: str) -> bool:
    """Continuous-work mode off, else the revive task starts the program's PM again in 10 minutes."""
    import argparse
    ah = _tool("autohandoff")
    if ah.key(path) not in ah.load()["projects"]:        # never a parent folder's entry
        return False
    ah.cmd_off(argparse.Namespace(dir=path))
    return True


def _shared_procs(project: str) -> tuple:
    """(pids, names) a closed tab must not take along."""
    import psutil
    pr = _tool("proc_reaper")
    keep = {os.getpid()}
    here = _norm_dir(project)
    for pattern in ("*/", "*/*/", "*/*/*/"):             # services docs\start.ps1 of other programs started
        for f in pr.WORKSPACE.glob(pattern + "docs/logs/pids.txt"):
            if _norm_dir(f.parents[2]) == here:
                continue
            for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
                tok = line.split()
                if tok and tok[0].isdigit():
                    keep.add(int(tok[0]))
    apps = {n.lower() for n in pr.load_config().protect_names} - _OURS | _SHARED
    return keep, apps


def _stop_leftovers(s: Session) -> None:
    """Stop all the closed tab started that its process tree no longer reached."""
    off, total = False, 0
    try:
        off = _disarm(s.path)
    except Exception as e:                    # noqa: BLE001 - still stop the processes
        _log("close %s: autohandoff off failed: %s: %s" % (s.id, type(e).__name__, e))
    try:
        import psutil
        keep, apps = _shared_procs(s.path)
        for i in range(LEFT_ROUNDS):
            if i:
                time.sleep(LEFT_WAIT_S)
            with _cond:                       # the same program opened again meanwhile: its own mark only
                again = any(o.key == s.key for o in _sessions.values())
            procs = _proc_table()
            for pid in pick_leftovers(procs, s.snap, "" if again else s.path, keep, apps):
                try:
                    p = psutil.Process(pid)
                    if p.create_time() == procs[pid][1]:
                        p.kill()
                        total += 1
                except psutil.Error:
                    pass
    except Exception as e:                    # noqa: BLE001 - the tab is closed either way
        _log("close %s: leftover check failed: %s: %s" % (s.id, type(e).__name__, e))
    if total or off:
        _log("close %s: stopped %d leftover processes of %s%s"
             % (s.id, total, s.key, ", continuous-work mode off" if off else ""))
    try:
        on_closed(s)
    except Exception as e:                    # noqa: BLE001
        _log("close %s: services: %s: %s" % (s.id, type(e).__name__, e))


def pick_recent(infos: list, active_key: str, n: int) -> tuple:
    """Web tabs -> (keep, drop) project keys for the move to wtgrid: live tabs only, the shown tab
    first, then by last use (newest first), one per project, at most n kept (user, 2026-11-27)."""
    live = [i for i in infos if i.get("alive")]
    live.sort(key=lambda i: (i.get("key") != active_key, -float(i.get("used") or i.get("started") or 0)))
    keys = list(dict.fromkeys(i["key"] for i in live))
    return keys[:n], keys[n:]


def close_all(state_path: Path = None) -> list:
    """Close every tab at once (the move to wtgrid). The whole set stays as the Restore list
    (open=False); scroll text and pasted files are kept - the conversation goes on in a pane and
    may still point at them. close() is the user's x and forgets the tab."""
    with _cond:
        gone = list(_sessions.values())
        _sessions.clear()
        _bump()
    save_tabs(state_path)
    for s in gone:
        _save_scroll(s)
        _kill(s)
    return [s.key for s in gone]


def _kill(s: Session) -> None:
    if s.alive:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(s.proc.pid)], creationflags=NO_WINDOW,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            s.proc.terminate(force=True)
        except Exception:
            pass


def _scroll_file(key: str, root: Path = None) -> Path:
    return (root or SCROLL_DIR) / (safe_name(key.replace("/", "__")) + ".log")


def _save_scroll(s: Session, root: Path = None) -> None:
    try:
        f = _scroll_file(s.key, root)
        f.parent.mkdir(parents=True, exist_ok=True)
        with _cond:
            text = s.buf
        tmp = f.with_suffix(".tmp")
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, f)
        s.flushed = s.total
    except OSError:
        pass


def load_scroll(key: str, root: Path = None) -> str:
    try:
        old = _scroll_file(key, root).read_text(encoding="utf-8")
    except OSError:
        return ""
    if not old:
        return ""
    return old[-BUF_MAX // 2:] + RESTORED_MARK


RESTORED_MARK = "\x1b[0m\x1b[?25h\r\n\r\n\x1b[90m──── กู้คืนจากรอบก่อน (ข้อความด้านบน) ────\x1b[0m\r\n\r\n"


def suspend_all(reason: str = "no page connected") -> list:
    """Browser closed: keep every tab's data, stop its processes. Returns the suspended keys."""
    with _cond:
        victims = list(_sessions.values())
        _sessions.clear()
        _restored[0] = False                 # the next page reopens them
        _bump()
    for s in victims:
        _save_scroll(s)
        _kill(s)
    apps = []
    try:
        apps = list(on_suspend() or [])
    except Exception:                         # noqa: BLE001 - never let the hook kill the watcher
        pass
    last = load_tabs() or {"keys": [], "open": True}
    keys = list(dict.fromkeys([s.key for s in victims] + last["keys"])) if victims else last["keys"]
    _write_tabs({"keys": keys, "open": bool(keys), "apps": apps, "savedAt": int(time.time())})
    return [s.key for s in victims]


_ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[()][A-Za-z0-9]|\x1b.")
# claude's own-work signs: "· 1 shell still running", "Waiting for 2 background agents", the agent rows
# "● main ◯ programmer"; not prose like "ran 1 shell command", and not "← 2 agents", which counts the
# background sessions of the whole machine and shows in every tab (2026-12-24)
_BG_RE = re.compile(r"(?:^|[·↓]\s*|\bWaiting for\s+)\d+\s+(?:background\s+|local\s+)?"
                    r"(?:agents?|tasks?|shells?|bash(?:es)?)\b(?!\s+command)|[●◯○]\s*main\s+[●◯○]", re.I | re.M)
BG_TAIL = 4000
SUBAGENT_FRESH_S = 1800      # a subagent transcript written this recently = it may still run


def bg_in_tail(buf: str) -> bool:
    """Background agents / shells shown on the last screens of raw output. Cursor moves split the
    footer ("← 2" / "agents ·"), so escapes become spaces and whitespace collapses first. An old
    frame still in the tail only delays a suspend - the safe side."""
    text = _ANSI_RE.sub(" ", buf[-BG_TAIL:])
    return bool(_BG_RE.search(re.sub(r"\s+", " ", text)))


def subagent_fresh(sid: str) -> bool:
    """One of the tab's own subagents wrote its transcript lately. The agent rows are drawn once and
    then only their timers, so they scroll out of BG_TAIL while the agents still run."""
    path = transcript_file(sid)
    if not path:
        return False
    now = time.time()
    for f in (path.with_suffix("") / "subagents").glob("**/*.jsonl"):
        try:
            if now - f.stat().st_mtime < SUBAGENT_FRESH_S:
                return True
        except OSError:
            continue
    return False


def _agent_over(path) -> bool:
    """A subagent's transcript ends with its report: handed back to the caller, or a plain last reply."""
    try:
        with open(path, "rb") as f:
            f.seek(max(0, path.stat().st_size - 262144))
            lines = f.read().splitlines()
    except OSError:
        return True
    for raw in reversed(lines):
        try:
            e = json.loads(raw)
        except ValueError:                        # cut first line, or a line still being written
            continue
        if not isinstance(e, dict) or e.get("type") not in ("user", "assistant"):
            continue
        if e["type"] == "assistant":
            return (e.get("message") or {}).get("stop_reason") == "end_turn"
        r = e.get("toolUseResult")
        return isinstance(r, dict) and "delivered to your caller" in str(r.get("message"))
    return False


AGENTS_EVERY_S = 5.0         # a long session has 500+ subagent files
_agents_cache: dict = {}     # sid -> (checked at, count)


def agents_running(sid: str) -> int:
    """How many of the tab's own subagents still work, from their transcripts: the agent rows scroll
    off the screen, and the tab said "Waiting for command" while Flow showed 3 programmers
    (app-m, 2026-12-27)."""
    now = time.time()
    at, n = _agents_cache.get(sid, (0.0, 0))
    if now - at < AGENTS_EVERY_S:
        return n
    path, n = transcript_file(sid), 0
    for f in (path.with_suffix("") / "subagents").glob("**/agent-*.jsonl") if path else ():
        try:
            if now - f.stat().st_mtime < SUBAGENT_FRESH_S and not _agent_over(f):
                n += 1
        except OSError:
            continue
    _agents_cache[sid] = (now, n)
    return n


def working(s) -> bool:
    if not s.alive:
        return False
    try:
        if session_turn(s.id)[0] == "run" or subagent_fresh(s.id):
            return True
    except Exception:                         # noqa: BLE001 - a bad transcript must not decide a kill
        return True
    return bg_in_tail(s.buf)


def any_working() -> bool:
    with _cond:
        sessions = list(_sessions.values())
    return any(working(s) for s in sessions)


def _write_tabs(obj: dict, state_path: Path = None) -> None:
    state_path = state_path or TABS_STATE
    try:
        state_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = state_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, state_path)
    except OSError:
        pass


def _watcher():
    idle = flush = 0
    while True:
        time.sleep(1.0)
        with _cond:
            has = bool(_sessions)
            n = _clients[0]
        idle = idle + 1 if (has and n == 0) else 0
        if idle >= IDLE_TICKS:
            idle = 0
            if not any_working():            # someone is still working: look again in IDLE_TICKS
                suspend_all()
            continue
        flush += 1
        if flush >= SCROLL_FLUSH_TICKS:
            flush = 0
            with _cond:
                dirty = [s for s in _sessions.values() if getattr(s, "flushed", -1) != s.total]
            for s in dirty:
                _save_scroll(s)


def _ensure_watcher():
    if _watch["thread"] is None or not _watch["thread"].is_alive():
        _watch["thread"] = threading.Thread(target=_watcher, daemon=True, name="webterm-watch")
        _watch["thread"].start()


# ---- slash commands for the input box's autocomplete (what claude itself would offer)
BUILTIN_CMDS = [
    ("add-dir", "Add a new working directory"), ("agents", "Manage agent configurations"),
    ("bashes", "List and manage background tasks"), ("clear", "Clear conversation history and free up context"),
    ("code-review", "Review the current diff or a PR"), ("compact", "Clear history but keep a summary in context"),
    ("config", "Open config panel"), ("context", "Visualize current context usage"),
    ("copy", "Copy Claude's last response to clipboard"), ("cost", "Show the total cost and duration of the session"),
    ("doctor", "Diagnose and verify your Claude Code installation"), ("effort", "Set reasoning effort"),
    ("exit", "Exit the REPL"), ("export", "Export the conversation to a file or clipboard"),
    ("fast", "Toggle fast mode"), ("feedback", "Submit feedback about Claude Code"),
    ("help", "Show help and available commands"), ("hooks", "Manage hook configurations"),
    ("ide", "Manage IDE integrations"), ("init", "Initialize a new CLAUDE.md file"),
    ("login", "Sign in with your Anthropic account"), ("logout", "Sign out"),
    ("mcp", "Manage MCP servers"), ("memory", "Edit Claude memory files"), ("model", "Set the AI model"),
    ("permissions", "Manage allow & deny tool permission rules"), ("plan", "Enter plan mode"),
    ("plugin", "Manage plugins"), ("pr-comments", "Get comments from a GitHub pull request"),
    ("release-notes", "View release notes"), ("resume", "Resume a conversation"),
    ("rewind", "Restore the code and/or conversation to a previous point"),
    ("security-review", "Security review of the pending changes"), ("status", "Show Claude Code status"),
    ("statusline", "Set up the status line"), ("tasks", "List and manage background tasks"),
    ("terminal-setup", "Install Shift+Enter key binding"), ("theme", "Change the theme"),
    ("todos", "List current todo items"), ("upgrade", "Upgrade your plan"), ("usage", "Show plan usage limits"),
    ("vim", "Toggle Vim editing mode"),
]
_cmd_cache: dict = {}
CMD_CACHE_S = 30


def _front_desc(md: Path) -> str:
    """`description:` from a skill / command file's front matter, else its first text line."""
    try:
        with open(md, encoding="utf-8", errors="replace") as f:
            head = f.read(4000)
    except OSError:
        return ""
    lines = head.splitlines()
    if lines and lines[0].strip() == "---":
        end = len(lines)
        for i, ln in enumerate(lines[1:], 1):
            if ln.strip() == "---":
                end = i
                break
            if ln.lower().startswith("description:"):
                return ln.split(":", 1)[1].strip().strip("\"'")[:200]
        lines = lines[end + 1:]
    for ln in lines:
        if ln.strip() and not ln.startswith("#"):
            return ln.strip()[:200]
    return ""


def _scan_cmds(root: Path, src: str, out: dict) -> None:
    cdir, sdir = root / "commands", root / "skills"
    if cdir.is_dir():
        for md in cdir.rglob("*.md"):
            name = ":".join(md.relative_to(cdir).with_suffix("").parts)
            out.setdefault(name, (_front_desc(md), src))
    if sdir.is_dir():
        for d in sdir.iterdir():
            md = d / "SKILL.md"
            if md.is_file():
                out.setdefault(d.name, (_front_desc(md), src))


def slash_commands(path: str, home: Path | None = None) -> list[dict]:
    """Every /command claude would accept in this folder: project (and its parents) first,
    then the user's ~/.claude, the installed kit, then built-ins. Cached a little - the folders hold ~800 files."""
    home = home or Path.home()
    ck = (str(path), str(home))
    hit = _cmd_cache.get(ck)
    if hit and time.monotonic() - hit[0] < CMD_CACHE_S:
        return hit[1]
    found: dict = {}
    try:
        p = Path(path).resolve()
        for d in [p, *p.parents]:
            if d not in (home, Path.home()):         # ~/.claude is the user layer, below
                _scan_cmds(d / ".claude", "project", found)
    except OSError:
        pass
    _scan_cmds(home / ".claude", "user", found)
    script = roots.claude_script()
    if script:                             # share edition: the x commands and skills come with its kit, not from ~/.claude
        _scan_cmds(Path(script).parent / ".claude", "kit", found)
    for name, desc in BUILTIN_CMDS:
        found.setdefault(name, (desc, "built-in"))
    out = sorted(({"name": n, "desc": d, "src": s} for n, (d, s) in found.items()), key=lambda c: c["name"])
    _cmd_cache[ck] = (time.monotonic(), out)
    return out


def commands_for(sid: str) -> dict:
    s = _sessions.get(sid)
    if not s:
        return {"ok": False, "error": "unknown session"}
    return {"ok": True, "commands": slash_commands(s.path)}


def safe_name(name: str) -> str:
    """Basename only, no spaces or shell/path characters (the path is pasted into a prompt)."""
    base = re.split(r"[\\/]", str(name or ""))[-1]
    # \w misses combining marks (Thai vowels / tone marks are category M*), keep those too
    base = "".join(c if c.isalnum() or c in "_.-" or unicodedata.category(c).startswith("M") else " "
                   for c in base)
    base = re.sub(r"\s+", "_", base.strip()).strip("._") or "paste"
    stem, dot, ext = base.rpartition(".")
    if not dot:
        stem, ext = base, ""
    stem = stem[:80] or "paste"
    return stem + ("." + ext[:12] if ext else "")


def paste_dir(sid: str, root: Path = None):
    s = _get(sid)
    return None if s is None else (root or PASTE_DIR) / safe_name(s.key.replace("/", "__"))


def save_upload(sid: str, name: str, data: bytes, root: Path = None) -> dict:
    folder = paste_dir(sid, root)
    if folder is None:
        return {"ok": False, "error": "unknown session"}
    folder.mkdir(parents=True, exist_ok=True)
    fname = safe_name(name)
    stem, dot, ext = fname.rpartition(".")
    if not dot:
        stem, ext = fname, ""
    target, n = folder / fname, 1
    while target.exists():
        n += 1
        target = folder / ("%s-%d%s" % (stem, n, "." + ext if ext else ""))
    target.write_bytes(data)
    return {"ok": True, "path": str(target), "size": len(data)}


def _drop_paste_dir(s: Session, root: Path = None) -> None:
    folder = (root or PASTE_DIR) / safe_name(s.key.replace("/", "__"))
    if folder.is_dir():
        shutil.rmtree(folder, ignore_errors=True)


def list_sessions() -> list:
    with _cond:
        sess = list(_sessions.values())
    # asking: a question / approval is open in the tab (telegram_router's overview shows it)
    return [dict(s.info(), asking=bool(s.alive and ask_pending(s))) for s in sess]


def parse_offsets(text: str) -> dict:
    """'t1:120,t3:0' -> {'t1': 120, 't3': 0}; junk entries are skipped."""
    out = {}
    for part in (text or "").split(","):
        sid, _, off = part.partition(":")
        if sid and off.isdigit():
            out[sid] = int(off)
    return out


def stream(offsets: dict, emit, alive=lambda: True):
    """Push events to one page until emit() raises (client gone).
    emit(event, obj). Events: 'sessions' (whole list, on change), 'out' {id, off, data}."""
    with _cond:
        _clients[0] += 1
    _ensure_watcher()
    try:
        _stream(offsets, emit, alive)
    finally:
        with _cond:
            _clients[0] -= 1


def _stream(offsets: dict, emit, alive):
    seen_version = -1
    last_send = time.time()
    while alive():
        with _cond:
            chunks, sessions = [], None
            if seen_version != _version[0]:
                seen_version = _version[0]
                sessions = [s.info() for s in _sessions.values()]
            for s in _sessions.values():
                off = max(offsets.get(s.id, 0), s.base)
                if off < s.total:
                    chunks.append({"id": s.id, "off": off, "data": s.buf[off - s.base:]})
                    offsets[s.id] = s.total
            if sessions is None and not chunks:
                _cond.wait(timeout=KEEPALIVE_S)
                if time.time() - last_send < KEEPALIVE_S:
                    continue
        if sessions is not None:
            emit("sessions", sessions)
        for c in chunks:
            emit("out", c)
        if sessions is None and not chunks:
            emit(None, None)             # keepalive comment
        last_send = time.time()


# ---------------------------------------------------------------- metrics (sidebar)
# One sampler thread, alive while tabs exist or the sidebar asked within the last minute.
# Per tab: CPU / RAM of the tab's own tree (pwsh -> claude -> node ...) and of the program's
# server, plus claude's statusline snapshot. Machine-wide CPU / RAM and the 5h / wk limits once.

_m_lock = threading.Lock()
_m = {"thread": None, "asked": 0.0, "t": deque(maxlen=HISTORY), "cpu": deque(maxlen=HISTORY),
      "ram": deque(maxlen=HISTORY), "lim": {}, "sess": {}, "latest": {}}
_procs: dict = {}            # pid -> psutil.Process (cpu_percent needs the same object each round)


def _ensure_sampler():
    with _m_lock:
        _m["asked"] = time.time()
        if _m["thread"] is None or not _m["thread"].is_alive():
            _m["thread"] = threading.Thread(target=_sampler, daemon=True, name="webterm-metrics")
            _m["thread"].start()


def _kids_map() -> dict:
    """ppid -> [pid] for the whole machine, from ONE process scan. Process.children() rescans
    every process per call (~13 ms with 400 processes); the sampler walked 12+ trees every 2 s
    and that alone kept the Launcher at ~30% of a core (py-spy, 2026-11-17)."""
    import psutil
    kids = {}
    for pid, ppid in psutil._psplatform.ppid_map().items() if hasattr(psutil, "_psplatform") else []:
        if pid != ppid:
            kids.setdefault(ppid, []).append(pid)
    return kids


HEADLESS_TTL = 15.0           # process scan for headless runs, cached this long
HEADLESS_DEAD_S = 6 * 3600    # a dead run is reported only this long after its log stopped
_hl = {"at": 0.0, "runs": {}}
_HL_DIR_RE = re.compile(r"autohandoff\.py\b.*?\brun\b.*?--dir\s+(\"[^\"]+\"|\S+)", re.I)


def _norm_dir(p) -> str:
    return os.path.normcase(os.path.normpath(str(p).strip('"')))


def _headless_procs() -> dict:
    """normalized project dir -> (pid, started) of every live `autohandoff.py run --dir X`
    (the unattended loop a tab launches; its claude -p never shows in the tab, user 2026-11-18).
    Only python processes get their command line read; the scan is cached HEADLESS_TTL s."""
    now = time.time()
    if now - _hl["at"] < HEADLESS_TTL:
        return _hl["runs"]
    import psutil
    runs = {}
    for p in psutil.process_iter(["name"]):
        try:
            if not (p.info["name"] or "").lower().startswith("python"):
                continue
            m = _HL_DIR_RE.search(" ".join(p.cmdline()))
            if m:
                # launch time = the oldest python wrapper above it (docs/overnight_run.py starts
                # the run) - what a tab's launching tool call is dated against (_tx_launched)
                born = p.create_time()
                for a in p.parents():
                    if not (a.name() or "").lower().startswith("python"):
                        break
                    born = min(born, a.create_time())
                runs[_norm_dir(m.group(1))] = (p.pid, born)
        except (psutil.Error, OSError):
            continue
    _hl.update(at=now, runs=runs)
    return runs


LAUNCH_BEFORE_S = 120                  # launching tool call may precede the process by this much
LAUNCH_AFTER_S = 5
_TS_RE = re.compile(r'"timestamp":"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?)Z"')
_tx_calls: dict = {}                   # transcript path -> (size, [(epoch, folded tool_use line)])


def _fold(s: str) -> str:
    # JSON escapes backslashes; every spelling of a path -> lowercase, single forward slashes
    return s.lower().replace("\\\\", "/").replace("\\", "/")


def _tx_launched(tx, runs: dict) -> list:
    """Dirs of `runs` ({dir: (pid, born)}) that this transcript launched: a tool call dated
    within LAUNCH_BEFORE_S..LAUNCH_AFTER_S of the run's start names the run's folder. A tab that
    starts another project's run (app-d -> `Start-Process ... app-n\\docs\\overnight_run.py`,
    user 2026-11-23) shows it; a tab that merely reads that run's log later does not.
    Reads only the last TX_TAIL bytes, again only when the size changed."""
    if not tx or not runs:
        return []
    try:
        size = os.path.getsize(tx)
        hit = _tx_calls.get(str(tx))
        if not hit or hit[0] != size:
            calls = []
            with open(tx, "rb") as f:
                f.seek(max(0, size - TX_TAIL))
                for raw in f:
                    if b'"tool_use"' not in raw:
                        continue
                    line = raw.decode("utf-8", "replace")
                    m = _TS_RE.search(line)
                    if m:
                        t = datetime.fromisoformat(m.group(1)).replace(tzinfo=timezone.utc)
                        calls.append((t.timestamp(), _fold(line)))
            hit = (size, calls)
            _tx_calls[str(tx)] = hit
    except (OSError, ValueError):
        return []
    out = []
    for d, (_pid, born) in runs.items():
        key = _fold(d)
        if any(born - LAUNCH_BEFORE_S <= t <= born + LAUNCH_AFTER_S and key in line for t, line in hit[1]):
            out.append(d)
    return out


def headless_state(project, now: float = None, procs: dict = None, tx=None) -> dict | None:
    """{'pid', 'since'} while the project's autohandoff run is alive - or a run of another
    project that this tab's transcript `tx` names (it launched it), plus 'dir'; {'dead': mtime,
    'log'} when the project's newest docs/logs/autohandoff-run*.out.log stopped without the
    closing "autohandoff <name>: ..." line (killed / crashed mid-iteration); else None."""
    now = now or time.time()
    procs = _headless_procs() if procs is None else procs
    hit = procs.get(_norm_dir(project))
    if hit:
        return {"pid": hit[0], "since": int(hit[1])}
    linked = _tx_launched(tx, procs)
    if linked:
        d = max(linked, key=lambda k: procs[k][1])          # newest run if several
        return {"pid": procs[d][0], "since": int(procs[d][1]), "dir": d}
    try:
        logs = [(e.stat().st_mtime, e.path) for e in os.scandir(Path(project) / "docs" / "logs")
                if e.name.startswith("autohandoff-run") and e.name.endswith(".out.log")]
    except OSError:
        return None
    if not logs:
        return None
    mtime, path = max(logs)
    if now - mtime > HEADLESS_DEAD_S:
        return None
    try:
        with open(path, "rb") as f:
            f.seek(max(0, os.path.getsize(path) - 4096))
            tail = [l for l in f.read().decode("utf-8", "replace").splitlines() if l.strip()]
    except OSError:
        return None
    if tail and tail[-1].startswith("autohandoff "):
        return None
    # the log is written only when an iteration starts; the run's claude -p kept writing its
    # transcript until it died, so the project's newest transcript dates the death
    home = Path(os.environ.get("USERPROFILE") or Path.home())
    folder = home / ".claude" / "projects" / proj_folder_name(project)
    try:
        mtime = max([mtime] + [e.stat().st_mtime for e in os.scandir(folder) if e.name.endswith(".jsonl")])
    except OSError:
        pass
    return {"dead": int(mtime), "log": os.path.basename(path)}


def _tree(pids, kids: dict = None) -> list:
    import psutil
    kids = _kids_map() if kids is None else kids
    out, seen = [], set()
    stack = []
    for pid in pids:
        try:
            stack.append(int(pid))
        except (ValueError, TypeError):
            continue
    while stack:
        pid = stack.pop()
        if pid in seen:
            continue
        seen.add(pid)
        try:
            out.append(psutil.Process(pid))
        except psutil.Error:
            continue
        stack.extend(kids.get(pid, ()))
    return out


def has_claude(procs: list) -> bool:
    """claude itself runs somewhere in the tab's process tree (not just the pwsh around it)."""
    for p in procs:
        try:
            if p.name().lower().startswith("claude"):
                return True
        except Exception:
            continue
    return False


def _usage(procs: list, ncpu: int, seen: dict = None) -> tuple:
    """(cpu % of the whole machine, RSS MB, process count) for a list of psutil.Process.
    seen (pid -> cpu %) is one sampling round: a process in two trees is read once, because a
    second cpu_percent() a few ms after the first returns noise."""
    import psutil
    cpu = mem = 0.0
    n = 0
    seen = {} if seen is None else seen
    for p in procs:
        cached = _procs.get(p.pid)
        try:
            if p.pid in seen and cached is not None:
                cpu += seen[p.pid]
            elif cached is None or cached.create_time() != p.create_time():
                cached = _procs[p.pid] = p
                cached.cpu_percent(None)              # first call primes the counter
                seen[p.pid] = 0.0
            else:
                seen[p.pid] = cached.cpu_percent(None)
                cpu += seen[p.pid]
            mem += cached.memory_info().rss
            n += 1
        except psutil.Error:
            _procs.pop(p.pid, None)
    return round(cpu / max(ncpu, 1), 1), round(mem / 1048576), n


def read_snapshot(path: Path, now: float = None) -> dict:
    try:
        st = path.stat()
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}
    data["busy"] = ((now or time.time()) - st.st_mtime) < BUSY_S
    return data


def newest_limits(dirs=LIMIT_DIRS, tries: int = 12, now: float = None) -> list:
    """Limits from the most recent snapshot that has any (a fresh session writes none at first).

    Each limit carries `at` (snapshot time, so the page can show its age). A snapshot is only
    rewritten when some statusline renders, so after `resetsAt` its pct is stale: report 0 with
    `reset` + `wasPct` instead of the old value (header showed wk 93 % past the reset, 2026-12-22)."""
    now = now or time.time()
    files = []
    for d in dirs:
        try:
            files += [(e.stat().st_mtime, e.path) for e in os.scandir(d) if e.name.endswith(".json")]
        except OSError:
            continue
    for mtime, path in sorted(files, reverse=True)[:tries]:
        lims = read_snapshot(Path(path)).get("limits")
        if lims:
            out = []
            for l in lims:
                l = dict(l, at=int(mtime))
                if l.get("resetsAt") and now >= l["resetsAt"] > mtime:
                    l.update(wasPct=l.get("pct"), pct=0, reset=True)
                out.append(l)
            return out
    return []


def _push(d: dict, key: str, value):
    if key not in d:
        d[key] = deque(maxlen=HISTORY)
    d[key].append(value)


_disk_cache = {"at": 0.0, "v": []}


def _disks(now: float) -> list:
    """Fixed local drives (C:, D: …) as [{name, pct, usedGB, totalGB}]; re-read every 30 s."""
    if now - _disk_cache["at"] < 30:
        return _disk_cache["v"]
    import psutil
    out = []
    try:
        parts = psutil.disk_partitions(all=False)
    except Exception:
        parts = []
    for p in sorted(parts, key=lambda x: x.mountpoint):
        if os.name == "nt" and "fixed" not in (p.opts or ""):
            continue                                   # skip CD/USB/network drives
        try:
            u = psutil.disk_usage(p.mountpoint)
        except Exception:
            continue
        out.append({"name": p.mountpoint.rstrip("\\/") or p.mountpoint, "pct": u.percent,
                    "usedGB": round(u.used / 2**30), "totalGB": round(u.total / 2**30)})
    _disk_cache.update(at=now, v=out)
    return out


CORE_AVG = 15                          # samples (30 s): one 2 s sample jumps too much to read


def _core_avg(rounds) -> list:
    """Mean % of every core over the kept rounds."""
    return [round(sum(c) / len(c), 1) for c in zip(*rounds)]


def _sampler():
    import psutil
    ncpu = psutil.cpu_count() or 1
    psutil.cpu_percent(None)
    psutil.cpu_percent(None, percpu=True)
    core_rounds = deque(maxlen=CORE_AVG)
    used = {}                                            # sid -> cores used per round
    while True:
        time.sleep(SAMPLE_S)
        with _cond:
            sessions = list(_sessions.values())
        with _m_lock:
            if not sessions and time.time() - _m["asked"] > 60:
                _m["thread"] = None
                return
        now = time.time()
        vm = psutil.virtual_memory()
        latest = {"cpu": psutil.cpu_percent(None), "ram": vm.percent,
                  "ramUsedGB": round(vm.used / 2**30, 1), "ramTotalGB": round(vm.total / 2**30, 1),
                  "ncpu": ncpu, "limits": newest_limits(), "disks": _disks(now), "sess": {}}
        core_rounds.append(psutil.cpu_percent(None, percpu=True))
        latest["cores"] = _core_avg(core_rounds)
        used = {s.id: used.get(s.id) or deque(maxlen=CORE_AVG) for s in sessions}
        kids = _kids_map() if sessions else {}
        seen: dict = {}
        for s in sessions:
            tree = _tree([s.proc.pid], kids) if s.alive else []
            app = _tree(app_pids(s.key), kids)
            tcpu, tmem, tn = _usage(tree, ncpu, seen)
            acpu, amem, an = _usage(app, ncpu, seen)
            used[s.id].append(sum(seen.get(pid, 0.0) for pid in {p.pid for p in tree + app}) / 100)
            snap = read_snapshot(STATUS_DIR / (s.snap + ".json"), now)
            turn, tx_age = session_turn(s.id) if s.alive else ("", None)
            rep = repair_step(s.key, turn)
            latest["sess"][s.id] = {"key": s.key, "alive": s.alive, "cpu": tcpu, "mem": tmem, "procs": tn,
                                    "claude": has_claude(tree), "repair": rep,
                                    "coresUsed": round(sum(used[s.id]) / len(used[s.id]), 2),
                                    "appCpu": acpu, "appMem": amem, "appProcs": an,
                                    "model": snap.get("model"), "ctx": snap.get("ctxPct"),
                                    "cost": snap.get("cost"), "out": snap.get("outTok"),
                                    "delta": snap.get("delta"), "busy": snap.get("busy", False),
                                    "turn": turn, "txAge": tx_age,
                                    "agents": agents_running(s.id) if s.alive else 0,
                                    "headless": headless_state(s.path, now, tx=transcript_file(s.id)),
                                    "ask": s.alive and turn != "idle" and ask_pending(s),
                                    "uptime": int(now - s.started)}
            if s.alive:
                try:                             # 📨 tabs: end-of-turn reply / open question -> Telegram outbox
                    import tgbridge
                    tgbridge.default().on_sample(s.id, s.key, turn)
                except Exception as e:           # never let the bridge stop the sampler
                    print("[tgbridge] %s: %s" % (type(e).__name__, e), file=sys.stderr)
        try:                                     # each 1 % step of a plan limit = one burn-rate measurement
            import tokenrate
            tokenrate.note(latest["limits"], now)
        except Exception as e:                   # never let the log stop the sampler
            print("[tokenrate] %s: %s" % (type(e).__name__, e), file=sys.stderr)
        live = {s.id for s in sessions}
        with _m_lock:
            _m["t"].append(int(now))
            _m["cpu"].append(latest["cpu"])
            _m["ram"].append(latest["ram"])
            for lim in latest["limits"]:
                _push(_m["lim"], str(lim.get("lbl")), lim.get("pct") or 0)
            for sid, v in latest["sess"].items():
                h = _m["sess"].setdefault(sid, {})
                _push(h, "cpu", v["cpu"])
                _push(h, "mem", v["mem"])
                _push(h, "app", v["appCpu"])
                _push(h, "ctx", v["ctx"] or 0)
            _m["sess"] = {sid: h for sid, h in _m["sess"].items() if sid in live}
            _m["latest"] = latest
        for pid in [p for p in _procs if not psutil.pid_exists(p)]:
            _procs.pop(pid, None)


def metrics() -> dict:
    _ensure_sampler()
    with _m_lock:
        return {"ok": True, "period": SAMPLE_S, "t": list(_m["t"]), "cpu": list(_m["cpu"]),
                "ram": list(_m["ram"]), "lim": {k: list(v) for k, v in _m["lim"].items()},
                "sess": {sid: {k: list(v) for k, v in h.items()} for sid, h in _m["sess"].items()},
                "latest": _m["latest"]}


# ---- clean conversation for the message view: Claude's own transcript (.jsonl), not the
# screen. The xterm copy garbles Thai and overlapping redraws; the transcript is exact.
TX_TAIL = 4 << 20                      # read at most the last 4 MB of a transcript
TX_ITEMS = 300
_tx_cache: dict = {}                   # path -> (version, items, cut)


def transcript_file(sid: str, home: Path = None) -> Path | None:
    """The tab's transcript: the path claude hands its statusline (snapshot), else the newest
    .jsonl in the project's transcript folder."""
    with _cond:
        s = _sessions.get(sid)
    if not s:
        return None
    p = read_snapshot(STATUS_DIR / (s.snap + ".json")).get("transcript")
    if p and Path(p).is_file():
        return Path(p)
    home = home or Path(os.environ.get("USERPROFILE") or Path.home())
    folder = home / ".claude" / "projects" / proj_folder_name(s.path)
    try:
        files = [(e.stat().st_mtime, e.path) for e in os.scandir(folder) if e.name.endswith(".jsonl")]
    except OSError:
        return None
    return Path(max(files)[1]) if files else None


_PASTE_RE = re.compile(r"</?pasted_content(?:\s+id=\"[^\"]*\")?>\n?")
_TAG_RE = re.compile(r"<(system-reminder|local-command-caveat|local-command-stdout|local-command-stderr)>.*?</\1>", re.S)
_ARG_KEYS = ("command", "file_path", "path", "pattern", "url", "query", "skill", "description", "prompt", "subagent_type")


def _tool_arg(inp) -> str:
    if not isinstance(inp, dict):
        return ""
    for k in _ARG_KEYS:
        v = inp.get(k)
        if isinstance(v, str) and v.strip():
            return " ".join(v.split())[:200]
    return ""


def _result_text(c) -> str:
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "\n".join(b.get("text", "") if b.get("type") == "text" else "[" + str(b.get("type")) + "]"
                         for b in c if isinstance(b, dict))
    return ""


def _user_text(c) -> str:
    """What the person typed; slash commands as "/name args"; harness noise dropped."""
    if not isinstance(c, str):
        return ""
    m = re.search(r"<command-name>(.*?)</command-name>", c, re.S)
    if m:
        a = re.search(r"<command-args>(.*?)</command-args>", c, re.S)
        name = m.group(1).strip()
        return (("/" + name.lstrip("/")) + (" " + a.group(1).strip() if a and a.group(1).strip() else ""))
    m = re.search(r"<bash-input>(.*?)</bash-input>", c, re.S)
    if m:
        return "! " + m.group(1).strip()
    if c.lstrip().startswith(("<bash-stdout>", "<bash-stderr>", "Caveat:")):
        return ""
    # a long paste reaches the transcript wrapped as <pasted_content id="x">…</pasted_content id="x">:
    # show what was typed, so the chat bubble / pin read normally and the pending bubble can match it
    c = _PASTE_RE.sub("", c)
    return _TAG_RE.sub("", c).strip()


def _ask_questions(inp) -> list:
    out = []
    for q in (inp or {}).get("questions") or []:
        if not isinstance(q, dict):
            continue
        opts = [{"l": str(o.get("label", "")), "d": str(o.get("description", ""))}
                for o in q.get("options") or [] if isinstance(o, dict)]
        # pv: options carry a preview - claude draws a side-by-side layout whose keys differ
        # (Enter selects, ↑/↓ move, Tab switches questions; a digit / ← → did nothing, 2026-11-21)
        pv = any(isinstance(o, dict) and o.get("preview") for o in q.get("options") or [])
        out.append({"q": str(q.get("question", "")), "h": str(q.get("header", "")),
                    "multi": bool(q.get("multiSelect")), "opts": opts, "pv": pv})
    return out


_ANS_RE = re.compile(r'"((?:[^"\\]|\\.)*)"="((?:[^"\\]|\\.)*)"')


def _ask_answers(tur, text: str) -> list:
    """[[question, answer], ...] of an answered AskUserQuestion: toolUseResult.answers, else the
    result text's "q"="a" pairs (older claude / a missing toolUseResult)."""
    ans = tur.get("answers") if isinstance(tur, dict) else None
    if isinstance(ans, dict) and ans:
        return [[str(q), str(a)] for q, a in ans.items()]
    return [[q, a] for q, a in _ANS_RE.findall(text or "")]


_LOCAL_USER = ("<command-name>", "<bash-input>", "<bash-stdout>", "<bash-stderr>", "<local-command-")


def _ts(e) -> float:
    try:
        return datetime.fromisoformat(str(e.get("timestamp")).replace("Z", "+00:00")).timestamp()
    except (TypeError, ValueError):
        return 0.0


def turn_state(lines, since: float = None) -> str:
    """'run' while claude's turn is open, 'idle' once it ended, '' if the tail shows neither.
    claude writes {"type":"system","subtype":"turn_duration"} at every turn end, an interrupt
    writes a "[Request interrupted…" user line. Open = an assistant entry after the last end.
    Local commands (/clear, !cmd) write user lines but no assistant entry, so they stay idle.
    The screen copy guessed this before and stuck on 'busy' when Thai text garbled it (2026-11-17)."""
    state, last = "", 0.0
    for raw in lines:
        if ('"turn_duration"' not in raw and '"assistant"' not in raw and '"user"' not in raw
                and '"local_command"' not in raw and '"api-request"' not in raw):
            continue
        try:
            e = json.loads(raw)
        except ValueError:
            continue
        if not isinstance(e, dict) or e.get("isSidechain") or e.get("isCompactSummary"):
            continue                             # compact summary: not a prompt (idle compaction, 2026-12-17)
        t = e.get("type")
        last = _ts(e) or last
        if t == "system" and e.get("subtype") in ("turn_duration", "local_command"):
            state = "idle"                       # local_command: /clear etc. ran between turns
        elif t == "assistant":
            state = "run"
        elif t == "user":
            c = (e.get("message") or {}).get("content")
            txt = c if isinstance(c, str) else " ".join(
                b.get("text", "") for b in c or [] if isinstance(b, dict) and b.get("type") == "text")
            if txt.lstrip().startswith("[Request interrupted"):
                state = "idle"
            elif txt.strip() and not txt.lstrip().startswith(_LOCAL_USER):
                state = "run"                    # a prompt opens the turn: long thinking writes no assistant line yet
        elif t == "api-request" and e.get("querySource") == "repl_main_thread":
            state = "run"                        # the request for this turn is out (2026-11-20, app-n stuck green)
    # a turn still open in a transcript older than this claude process: the claude that ran it was
    # killed (Launcher restart) and --continue never closes it - it stayed 'run' forever and
    # launcher:watch flagged 4 tabs "stuck" at once (2026-11-20)
    if state == "run" and since and last and last < since - 2:
        return "idle"
    return state


TURN_TAIL = 256 << 10
_turn_cache = {}


def session_turn(sid: str) -> tuple:
    """(turn_state, seconds since the transcript was written) for the metrics sample of every
    tab; reads only the last 256 KB, re-read only when the file changed."""
    path = transcript_file(sid)
    if not path:
        return "", None
    try:
        st = path.stat()
    except OSError:
        return "", None
    ver = (st.st_mtime_ns, st.st_size)
    hit = _turn_cache.get(str(path))
    if not hit or hit[0] != ver:
        try:
            with open(path, "rb") as f:
                if st.st_size > TURN_TAIL:
                    f.seek(st.st_size - TURN_TAIL)
                    f.readline()
                lines = f.read().decode("utf-8", "replace").splitlines()
        except OSError:
            return "", None
        hit = _turn_cache[str(path)] = (ver, lines, {})      # {claude start time: state}
    with _cond:
        s = _sessions.get(sid)
    since = float(getattr(s, "started", 0) or 0)
    if since not in hit[2]:
        hit[2][since] = turn_state(hit[1], since)
    return hit[2][since], int(time.time() - st.st_mtime)


def parse_transcript(lines) -> list:
    items, tools, queued = [], {}, set()
    for raw in lines:
        try:
            e = json.loads(raw)
        except ValueError:
            continue
        if not isinstance(e, dict) or e.get("isSidechain") or e.get("isMeta") or e.get("isCompactSummary"):
            continue
        msg = e.get("message") or {}
        content = msg.get("content")
        ts = e.get("timestamp") or ""
        if e.get("type") == "system" and e.get("subtype") == "turn_duration":
            # how long the command took, shown under claude's last reply (chat view, user 2026-11-18)
            for it in reversed(items):
                if it["type"] == "user":
                    break
                if it["type"] == "say":
                    it["dur"] = e.get("durationMs")
                    break
            continue
        att = e.get("attachment")
        if e.get("type") == "attachment" and isinstance(att, dict) and att.get("type") == "queued_command":
            # a prompt sent while claude was busy reaches it mid-turn as this attachment, not as a
            # user message: the view left it "waiting" and dropped it after 30 min (user, 2026-11-25)
            if att.get("commandMode") == "prompt":
                p = att.get("prompt")
                if isinstance(p, list):
                    p = "\n".join(b.get("text", "") if b.get("type") == "text" else "[รูป]" if b.get("type") == "image" else ""
                                  for b in p if isinstance(b, dict))
                t = _user_text(p if isinstance(p, str) else "")
                if t:
                    items.append({"type": "user", "text": t, "ts": att.get("timestamp") or ts, "queued": True})
                    queued.add(" ".join(t.split()))
            continue
        if e.get("type") == "user":
            if isinstance(content, str):
                t = _user_text(content)
                n = " ".join(t.split())
                if n in queued:                      # the same queued prompt, also written as a message
                    queued.discard(n)
                elif t:
                    items.append({"type": "user", "text": t, "ts": ts})
                continue
            texts = []
            for b in content or []:
                if not isinstance(b, dict):
                    continue
                if b.get("type") == "tool_result":
                    it = tools.get(b.get("tool_use_id"))
                    if it is not None:
                        body = [ln for ln in _result_text(b.get("content")).splitlines() if ln.strip()]
                        it["res"] = body[:40]
                        it["more"] = max(0, len(body) - 40)
                        it["err"] = bool(b.get("is_error"))
                        if it["name"] == "AskUserQuestion":
                            # the user's answers as a chat bubble: text typed while a question was
                            # open answers it and looked lost (user, 2026-11-25)
                            it["ans"] = _ask_answers(e.get("toolUseResult"), _result_text(b.get("content")))
                            it["ts"] = ts
                elif b.get("type") == "text":
                    t = _user_text(b.get("text", ""))
                    if t:
                        texts.append(t)
                elif b.get("type") == "image":
                    texts.append("[รูป]")
            n = " ".join("\n".join(texts).split())
            if n in queued:
                queued.discard(n)
            elif texts:
                items.append({"type": "user", "text": "\n".join(texts), "ts": ts})
        elif e.get("type") == "assistant":
            for b in content or []:
                if not isinstance(b, dict):
                    continue
                if b.get("type") == "text" and b.get("text", "").strip():
                    if items and items[-1]["type"] == "say":
                        items[-1]["text"] += "\n\n" + b["text"].strip()
                    else:
                        items.append({"type": "say", "text": b["text"].strip(), "ts": ts})
                elif b.get("type") == "tool_use":
                    # id: the view matches the hook's open AskUserQuestion / ExitPlanMode to this call
                    it = {"type": "tool", "name": b.get("name", ""), "arg": _tool_arg(b.get("input")), "id": b.get("id", "")}
                    if it["name"] == "AskUserQuestion":       # exact question text for the message view's answer panel
                        it["ask"] = _ask_questions(b.get("input"))
                    tools[b.get("id")] = it
                    items.append(it)
    return items[-TX_ITEMS:]


_ask_scan: dict = {}                   # question id -> transcript bytes already searched, -1 = it is over


def _ask_over(qid: str, tx: str) -> bool:
    """The transcript holds this question's result: answered, or cancelled with Esc. Claude runs no
    PostToolUse for a cancelled one, so its .ask file stays behind and kept two tabs pink for 14 h
    while their background agents worked (app-a / app-m, 2026-12-26)."""
    at = _ask_scan.get(qid, 0)
    if at < 0:
        return True
    if not qid or not tx:
        return False
    key = qid.encode("utf-8")
    try:
        with open(tx, "rb") as f:
            f.seek(at)
            for raw in f:
                if not raw.endswith(b"\n"):        # still being written: read it again next time
                    break
                at += len(raw)
                if key not in raw or b"tool_result" not in raw:
                    continue
                try:
                    e = json.loads(raw)
                except ValueError:
                    continue
                c = (e.get("message") or {}).get("content") if e.get("type") == "user" else None
                if isinstance(c, list) and any(isinstance(b, dict) and b.get("tool_use_id") == qid for b in c):
                    at = -1
                    break
    except OSError:
        return False
    _ask_scan[qid] = at
    return at < 0


def _ask_of(snap: str):
    """The question/plan approval on screen (webterm_ask_hook.py's .ask file: Pre writes it, Post
    removes it once answered), or None."""
    try:
        e = json.loads((STATUS_DIR / (snap + ".ask")).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    tx = read_snapshot(STATUS_DIR / (snap + ".json")).get("transcript")
    return None if _ask_over(str(e.get("id") or ""), str(tx or "")) else e


def ask_pending(s) -> bool:
    """A question, plan approval or terminal-only dialog is on screen for this tab."""
    snap = getattr(s, "snap", "")
    return bool(snap) and (_ask_of(snap) is not None or _wait_of(snap) is not None)


def _wait_of(snap: str):
    """The terminal-only dialog (permission prompt, MCP input) webterm_ask_hook.py saw open, or None.
    Answered = claude wrote to its transcript after the dialog came up, so no cleanup hook is needed."""
    f = STATUS_DIR / (snap + ".wait")
    try:
        at = f.stat().st_mtime
        e = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    tx = str(e.get("tx") or "")
    try:
        if tx and Path(tx).stat().st_mtime > at + 1.0:
            return None
    except OSError:
        pass
    return {"kind": str(e.get("kind") or ""), "msg": str(e.get("msg") or "")}


def open_wait(sid: str):
    s = _sessions.get(sid)
    snap = getattr(s, "snap", "") if s is not None else ""
    return _wait_of(snap) if snap else None


def open_question(sid: str):
    """The AskUserQuestion claude is showing right now, written by webterm_ask_hook.py
    (claude only writes the question to its transcript after it is answered)."""
    s = _sessions.get(sid)
    if s is None or not getattr(s, "snap", ""):
        return None
    e = _ask_of(s.snap)
    if e is None:
        return None
    if "plan" in e:                                   # ExitPlanMode: the view builds the approve menu
        return {"id": str(e.get("id", "")), "plan": str(e.get("plan") or ""), "ask": []}
    ask = _ask_questions(e.get("input"))
    if not ask:
        return None
    return dict({"id": str(e.get("id", "")), "ask": ask}, **({"direct": True} if e.get("direct") else {}))


ANSWER_MAX = 20000


def answer(sid: str, qid: str, payload: dict) -> dict:
    """The panel's answers for a question webterm_ask_hook.py is holding: written to the file it waits for.
    payload: answers {question text: answer} | cancel | term (let claude's own dialog open)."""
    from webterm_ask_hook import answer_file
    s = _sessions.get(sid)
    snap = getattr(s, "snap", "") if s is not None else ""
    top = _ask_of(snap) if snap else None
    e = next((q for q in [top] + list(top.get("next") or []) if str(q.get("id")) == qid), None) if top else None
    if e is None or not e.get("direct"):
        return {"ok": False, "error": "คำถามนี้ปิดไปแล้ว"}
    if payload.get("term") or payload.get("cancel"):
        out = {"term": True} if payload.get("term") else {"cancel": True}
    else:
        got = payload.get("answers")
        want = [q["q"] for q in _ask_questions(e.get("input"))]
        if not isinstance(got, dict) or any(not isinstance(got.get(q), str) or not got[q].strip() for q in want):
            return {"ok": False, "error": "ยังตอบไม่ครบทุกข้อ"}
        out = {"answers": {q: got[q][:ANSWER_MAX] for q in want}}
    f = answer_file(STATUS_DIR, snap, qid)
    tmp = f.with_name(f.name + ".tmp")
    tmp.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, f)
    return {"ok": True}


def transcript(sid: str, v: str = "") -> dict:
    r = _transcript(sid, v)
    r["ask"] = open_question(sid)
    r["wait"] = open_wait(sid)
    return r


def _transcript(sid: str, v: str = "") -> dict:
    path = transcript_file(sid)
    if not path:
        return {"ok": False, "error": "no transcript"}
    try:
        st = path.stat()
    except OSError:
        return {"ok": False, "error": "no transcript"}
    ver = "%s:%d:%d" % (path.name, st.st_mtime_ns, st.st_size)
    if v == ver:
        return {"ok": True, "same": True, "v": ver}
    hit = _tx_cache.get(str(path))
    if hit and hit[0] == ver:
        return {"ok": True, "v": ver, "items": hit[1], "cut": hit[2]}
    # cut: older prompts exist but are not in items, so the page must not call them lost
    cut = st.st_size > TX_TAIL
    with open(path, "rb") as f:
        if cut:
            f.seek(st.st_size - TX_TAIL)
            f.readline()                       # drop the cut line
        data = f.read().decode("utf-8", "replace")
    items = parse_transcript(data.splitlines())
    cut = cut or len(items) >= TX_ITEMS
    _tx_cache[str(path)] = (ver, items, cut)
    return {"ok": True, "v": ver, "items": items, "cut": cut}
