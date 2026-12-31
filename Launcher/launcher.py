"""Launcher - one local page that lists every program in the workspace
and can start / stop / open it.

Bound to 127.0.0.1 only: this server runs docs\\start.ps1 on demand and must never
be reachable from another machine. Port comes from .env (LAUNCHER_PORT) - the only
place the literal is allowed to live.

Status comes from what is really running, not from what Launcher itself started:
a process whose exe/command line points inside a program folder belongs to that
program, so a program started by hand turns green on the next poll.
"""
from __future__ import annotations

import base64
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import harness_config
import projinfo
import rescan
import researchdocs
import roots
import skillbook
import tabservices
import tgbridge
import tokenrate
import usageboard
import webterm

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parent
WEB = HERE / "web"
REGISTRY = WORKSPACE / "PORT_REGISTRY.xlsx"

# folders that are never a program - edit this one line to change what is hidden
EXCLUDE = {"tools", "xampp", "python", "python314", "node_modules", "launcher"}
# folders never walked into while looking for nested programs
SKIP_DIRS = {"node_modules", "venv", "dist", "build", "vendor", "bower_components",
             "logs", "__pycache__", "site-packages"}
MAX_DEPTH = 3                                  # workspace/a/b/c - never deeper
# source files that make a folder a program rather than a place for documents
PROGRAM_EXT = {".py", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".vue", ".php", ".go", ".rs", ".cs", ".java",
               ".kt", ".dart", ".c", ".cpp", ".h", ".swift", ".html", ".ps1", ".bat", ".cmd", ".ipynb"}
PROGRAM_DEPTH = 5

# the line servicegen writes into a start.ps1 it could not fill (tools\servicegen.py START_TODO)
PLACEHOLDER = "ยังไม่ได้ตั้งคำสั่ง start"
CODE_MARKERS = ("package.json", "docker-compose.yml", "docker-compose.yaml", "pyproject.toml",
                "requirements.txt", "go.mod", "index.php", "composer.json")
CODE_GLOBS = ("*.sln", "*.csproj")

RUN_ROLES = {"web", "api", "spare", "worker"}  # registry roles that mean "this program is up"
DEP_ROLES = {"database", "infra"}              # shared services the program needs
DEP_STATUSES = {"active", "idle"}              # Planned/Free/External/Retired rows are not checked

# a process with one of these names only counts when it runs a script file of the project
SHELLS = {"pwsh.exe", "powershell.exe", "cmd.exe", "conhost.exe"}
NEVER_OWNER = {"claude.exe", "code.exe", "cursor.exe", "windowsterminal.exe", "openconsole.exe",
               "explorer.exe", "wt.exe"}
# editor / terminal helpers that mention a project path but are not the program
IGNORE_CMD = ("wtgrid-pane.ps1", "wtgrid-console.ps1", "tsserver", "language-server",
              "languageserver", "eslintserver", "\\docs\\start.ps1", "\\docs\\stop.ps1",
              "\\docs\\restart.ps1")

DOCKER_EXE = Path(r"C:\Program Files\Docker\Docker\Docker Desktop.exe")
PIPE_DIR = "\\\\.\\pipe\\"
DOCKER_PIPE_NAME = "docker_engine"
APACHE_EXE = Path(r"C:\xampp\apache\bin\httpd.exe")
DOCKER_WAIT = 120.0          # seconds for Docker Desktop to bring the engine up
APACHE_WAIT = 15.0
START_GRACE = 90.0           # after start.ps1 finished OK, how long "not up yet" is still yellow
STOP_GRACE = 30.0
TICKS_PER_SEC = 10_000_000   # .NET DateTime ticks

STATUS_TTL = 5.0             # seconds between background process snapshots (minimum)
SNAP_BACKOFF = 4.0           # ...or this many times the last snapshot's duration, if longer
SNAP_BACKOFF_MAX = 60.0
SNAP_MAX_AGE = 10.0          # a cached snapshot older than this wakes the refresher early
REFRESH_IDLE = 60.0          # stop refreshing when nobody polled for this long
SCAN_TTL = 60.0              # seconds a folder+registry discovery stays valid (a walk costs ~2-3 s CPU;
                             # "+ ใหม่" / registry edits reset it, so new rows still show on the next poll)
NO_WINDOW = 0x08000000       # CREATE_NO_WINDOW
CREATE_NEW_PROCESS_GROUP = 0x00000200
CREATE_NEW_CONSOLE = 0x00000010

_lock = threading.Lock()
_scan_cache: dict = {"at": 0.0, "data": None}
_snap_cache: dict = {"at": 0.0, "data": None}
_snap_flight = threading.Lock()   # one pwsh snapshot at a time
_snap_wake = threading.Event()    # a poll saw a stale snapshot -> refresher runs now
_jobs: dict = {}             # key -> {what, at, phase, rc, error, done_at}


# ---------------------------------------------------------------- port registry

def norm_key(text: str) -> str:
    """'suite / suite-lite' and 'suite\\suite-lite' -> one key."""
    return "/".join(p.strip() for p in re.split(r"[\\/]", str(text)) if p.strip()).casefold()


def read_registry() -> dict:
    """{relative_path_key: [{port, role, service, status}, ...]} from PORT_REGISTRY.

    The Project column is a path relative to the workspace ('suite / suite-lite'),
    so it is matched as one path - never split into separate project names."""
    out: dict = {}
    if not REGISTRY.exists():
        return out
    try:
        import openpyxl
        wb = openpyxl.load_workbook(REGISTRY, data_only=True, read_only=True)
        ws = wb["Ports"]
        for row in ws.iter_rows(min_row=2, values_only=True):
            port, _block, project, service, role, status = (list(row) + [None] * 6)[:6]
            if not isinstance(port, int) or not project:
                continue
            if str(status or "").strip().lower() == "retired":
                continue
            out.setdefault(norm_key(project), []).append({
                "port": port,
                "role": str(role or "").strip(),
                "service": str(service or "").strip(),
                "status": str(status or "").strip(),
            })
        wb.close()
    except Exception as exc:                                    # registry must never break the page
        print("[launcher] registry read failed: %s" % exc, file=sys.stderr, flush=True)
    return out


ENV_PORT_ROLES = (("WEB_PORT", "Web"), ("PORT", "Web"), ("API_PORT", "API"))


def env_port_rows(texts: list) -> list:
    """Registry-shaped rows from WEB_PORT / PORT / API_PORT in the project's root .env - used only
    when PORT_REGISTRY.xlsx (a mirror, synced by hand) has no row for the project yet. The
    root .env is where the rules put the one literal per port, so it names the same ports."""
    found = {}
    for text in texts:
        for line in text.splitlines():
            k, _, v = line.strip().partition("=")
            v = v.split("#", 1)[0].strip().strip('"\'')
            if v.isdigit():
                found.setdefault(k.strip().upper(), int(v))
    rows, seen = [], set()
    for key, role in ENV_PORT_ROLES:
        port = found.get(key)
        if port and port not in seen and 1 <= port <= 65535:
            seen.add(port)
            rows.append({"port": port, "role": role, "service": ".env %s" % key, "status": "env"})
    return rows


def run_rows(rows: list) -> list:
    return [r for r in rows if r["role"].lower() in RUN_ROLES]


# ---------------------------------------------------------------- discovery

def start_kind(folder: Path):
    """'real' | 'placeholder' | None for folder\\docs\\start.ps1."""
    path = folder / "docs" / "start.ps1"
    if not path.is_file():
        return None
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return None
    return "placeholder" if PLACEHOLDER in text else "real"


def has_code(folder: Path) -> bool:
    if any((folder / m).exists() for m in CODE_MARKERS):
        return True
    return any(next(folder.glob(g), None) for g in CODE_GLOBS)


def has_program(folder: Path, depth: int = PROGRAM_DEPTH) -> bool:
    """False for a folder that only holds documents. docs and .claude do not count: the
    SessionStart hook generates files there for every folder, program or not."""
    if has_code(folder):
        return True
    try:
        entries = list(folder.iterdir())
    except OSError:
        return False
    if any(e.suffix.casefold() in PROGRAM_EXT and e.is_file() for e in entries):
        return True
    if depth <= 1:
        return False
    return any(has_program(e, depth - 1) for e in entries if e.is_dir()
               and not e.name.startswith((".", "_"))
               and e.name.casefold() not in SKIP_DIRS and e.name.casefold() != "docs")


def discover(root: Path, registry: dict, max_depth: int = MAX_DEPTH) -> list:
    """Every folder under root (depth 1..max_depth) that holds a real program.

    A folder is a program when it has a real docs\\start.ps1, a run-role row in the registry,
    or a placeholder start.ps1 next to actual code. Programs may nest (suite ->
    suite-lite -> sales-dashboard); the walk goes on inside a program either way."""
    found = []

    def walk(folder: Path, depth: int, rel: str):
        try:
            children = sorted((c for c in folder.iterdir() if c.is_dir()),
                              key=lambda p: p.name.casefold())
        except OSError:
            return
        for child in children:
            name = child.name
            low = name.casefold()
            if name.startswith((".", "_")) or low in EXCLUDE or low in SKIP_DIRS:
                continue
            crel = name if not rel else rel + "/" + name
            kind = start_kind(child)
            in_registry = bool(run_rows(registry.get(norm_key(crel), [])))
            if kind == "real" or (in_registry and has_program(child)) \
                    or (kind == "placeholder" and has_code(child)):
                found.append({"key": crel, "path": child, "start": kind})
            if depth < max_depth and low != "docs":
                walk(child, depth + 1, crel)

    walk(root, 1, "")
    return found


# ---------------------------------------------------------------- live status

def _run(cmd: list, timeout: float = 15) -> str:
    try:
        p = subprocess.run(cmd, capture_output=True, timeout=timeout, creationflags=NO_WINDOW)
        return (p.stdout or b"").decode("utf-8", errors="replace")
    except Exception:
        return ""


SNAPSHOT_PS = r"""
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$p = Get-CimInstance Win32_Process | ForEach-Object {
  @{ id = $_.ProcessId; ppid = $_.ParentProcessId; name = $_.Name; exe = $_.ExecutablePath
     cmd = $_.CommandLine; ticks = if ($_.CreationDate) { $_.CreationDate.Ticks } else { 0 } } }
$l = Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue |
     ForEach-Object { @{ port = $_.LocalPort; pid = $_.OwningProcess } }
@{ procs = @($p); listen = @($l) } | ConvertTo-Json -Compress -Depth 3
"""


def _snapshot_fallback() -> dict:
    """netstat + tasklist: no command lines, no start times - ports and names only."""
    listen = []
    for line in _run(["netstat", "-ano"]).splitlines():
        parts = line.split()
        if len(parts) < 5 or parts[0].upper() != "TCP" or "LISTENING" not in line:
            continue
        m = re.search(r":(\d+)$", parts[1])
        if m and parts[-1].isdigit():
            listen.append({"port": int(m.group(1)), "pid": int(parts[-1])})
    procs = []
    for line in _run(["tasklist", "/FO", "CSV", "/NH"]).splitlines():
        f = line.strip().strip('"').split('","')
        if len(f) > 1 and f[1].isdigit():
            procs.append({"id": int(f[1]), "ppid": 0, "name": f[0], "exe": None, "cmd": None,
                          "ticks": 0})
    return {"procs": procs, "listen": listen}


def snapshot(max_age: float = SNAP_MAX_AGE) -> dict:
    """{procs, children, listen, names, docker} - the one the refresher keeps warm.

    A snapshot costs ~2 s (pwsh + CIM) and 10-20 s at 100 % CPU, so a page poll never takes
    one itself once any exists: it gets the cached one, and a stale one only wakes the refresher.
    (Each poll used to spawn its own pwsh when the cache was older than max_age; at full CPU
    that fed itself and /api/projects took 18 s - page showed "ขาดการติดต่อ", 2026-12-14.)"""
    with _lock:
        _snap_cache["asked"] = time.time()
        data, at = _snap_cache["data"], _snap_cache["at"]
    if data is None:
        return take_snapshot()
    if time.time() - at >= max_age:
        _snap_wake.set()
    return data


def refresh_interval(took: float) -> float:
    """Pause between background snapshots: STATUS_TTL, longer when the last one was slow."""
    return min(SNAP_BACKOFF_MAX, max(STATUS_TTL, SNAP_BACKOFF * took))


def _refresher():
    while True:
        with _lock:
            wanted = time.time() - _snap_cache.get("asked", 0.0) < REFRESH_IDLE
        if wanted:
            take_snapshot()
        with _lock:
            took = _snap_cache.get("took", 0.0)
        _snap_wake.wait(refresh_interval(took) if wanted else STATUS_TTL)
        _snap_wake.clear()


def take_snapshot() -> dict:
    """A new snapshot. Single-flight: a caller that had to wait for another thread's snapshot
    gets that one instead of spawning a second pwsh."""
    asked = time.perf_counter()             # time.time() ticks every ~16 ms on Windows: ties shared an older one
    with _snap_flight:
        with _lock:
            if _snap_cache["data"] is not None and _snap_cache.get("started", 0.0) >= asked:
                return _snap_cache["data"]
            _snap_cache["started"] = time.perf_counter()
        return _take_snapshot_now()


_DOTNET_EPOCH = datetime.datetime(1, 1, 1)
_psutil_warm = False    # psutil's first full process_iter in a process takes ~20 s (2026-12-23)


def _snapshot_psutil() -> dict:
    """Same shape as SNAPSHOT_PS, in-process: ~0.15 CPU-s vs ~3 CPU-s for pwsh + CIM (n=4-5,
    2026-12-23), and no WmiPrvSE load. ticks = local-time .NET ticks like CIM CreationDate."""
    import psutil
    procs = []
    for p in psutil.process_iter(["pid", "ppid", "name", "exe", "cmdline", "create_time"]):
        i = p.info
        ct = i.get("create_time")
        ticks = 0
        if ct:
            dt = datetime.datetime.fromtimestamp(ct) - _DOTNET_EPOCH
            ticks = dt // datetime.timedelta(microseconds=1) * 10
        procs.append({"id": i["pid"], "ppid": i.get("ppid") or 0, "name": i.get("name"),
                      "exe": i.get("exe"),
                      "cmd": subprocess.list2cmdline(i["cmdline"]) if i.get("cmdline") else None,
                      "ticks": ticks})
    listen = [{"port": c.laddr.port, "pid": c.pid or 0}
              for c in psutil.net_connections("tcp") if c.status == psutil.CONN_LISTEN]
    return {"procs": procs, "listen": listen}


def warm_psutil():
    """Pay psutil's slow first pass off the request path; until then snapshots use pwsh."""
    global _psutil_warm
    try:
        _snapshot_psutil()
        _psutil_warm = True
    except Exception as e:
        print("[snapshot] psutil unavailable, staying on pwsh: %s" % e, file=sys.stderr)


def _snapshot_pwsh():
    text = _run(["pwsh", "-NoProfile", "-NonInteractive", "-Command", SNAPSHOT_PS], timeout=20)
    try:
        return json.loads(text) if text.strip() else None
    except ValueError:
        return None


def _take_snapshot_now() -> dict:
    t0 = time.time()
    raw = None
    if _psutil_warm:
        try:
            raw = _snapshot_psutil()
        except Exception as e:
            print("[snapshot] psutil failed, using pwsh: %s" % e, file=sys.stderr)
    if not raw:
        raw = _snapshot_pwsh()
    if not raw:
        raw = _snapshot_fallback()
    data = build_snapshot(raw.get("procs") or [], raw.get("listen") or [])
    data["docker"] = docker_up()
    with _lock:
        _snap_cache.update({"at": time.time(), "data": data, "took": time.time() - t0})
    return data


def build_snapshot(procs: list, listen: list) -> dict:
    by_pid, children = {}, {}
    for p in procs:
        if not isinstance(p, dict) or p.get("id") is None:
            continue
        pid = int(p["id"])
        by_pid[pid] = p
        children.setdefault(int(p.get("ppid") or 0), []).append(pid)
    ports = {}
    for c in listen:
        if isinstance(c, dict) and c.get("port") is not None:
            ports.setdefault(int(c["port"]), int(c.get("pid") or 0))
    names = {str(p.get("name") or "").casefold() for p in by_pid.values()}
    return {"procs": by_pid, "children": children, "listen": ports, "names": names}


def _norm_path(text: str) -> str:
    return (text or "").replace("/", "\\").casefold()


def owner_of(proc: dict, folders: list):
    """The deepest program folder this process belongs to, or None.

    folders: [(key, normalized_path_without_trailing_backslash)] sorted deepest first."""
    name = str(proc.get("name") or "").casefold()
    if name in NEVER_OWNER:
        return None
    cmd = _norm_path(proc.get("cmd"))
    exe = _norm_path(proc.get("exe"))
    if any(tag in cmd for tag in IGNORE_CMD):
        return None
    if name in SHELLS:
        # an interactive shell sitting in a project is not the program; a shell running one
        # of the project's own scripts (-File x\run.ps1) is
        if "-noexit" in cmd or not re.search(r"-file\s", cmd):
            return None
        hay = cmd
    else:
        hay = exe + " " + cmd
    for key, folder in folders:
        if folder + "\\" in hay:
            return key
    return None


def tracked_pids(folder: Path) -> list:
    """[(pid, ticks)] this project's start.ps1 wrote to docs\\logs\\pids.txt."""
    out = []
    try:
        text = (folder / "docs" / "logs" / "pids.txt").read_text(encoding="utf-8-sig",
                                                                 errors="replace")
    except OSError:
        return out
    for line in text.splitlines():
        head = line.split()
        if head and head[0].isdigit():
            ticks = int(head[1]) if len(head) > 1 and head[1].isdigit() else 0
            out.append((int(head[0]), ticks))
    return out


def live_tracked(tracked: list, procs: dict) -> list:
    """PIDs from pids.txt that are still the same process. Windows reuses PIDs, so a PID alone
    proves nothing - the start time must match too (within a second)."""
    out = []
    for pid, ticks in tracked:
        p = procs.get(pid)
        if not p or not ticks:
            continue
        if abs(int(p.get("ticks") or 0) - ticks) <= TICKS_PER_SEC:
            out.append(pid)
    return out


def descendants(roots, children: dict) -> set:
    seen, stack = set(), list(roots)
    while stack:
        pid = stack.pop()
        if pid in seen:
            continue
        seen.add(pid)
        stack.extend(children.get(pid, []))
    return seen


# ---------------------------------------------------------------- dependencies

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "[::1]", "0.0.0.0", ""}
_PG_URL = re.compile(r"^\s*DATABASE_URL\s*=\s*[\"']?postgres(?:ql)?://(?:[^@\s]*@)?"
                     r"(\[[^\]]*\]|[^:/\s\"']*)(?::(\d+))?", re.I)
_PG_PORT = re.compile(r"^\s*POSTGRES_PORT\s*=\s*[\"']?(\d+)", re.I)


def env_files(folder: Path) -> list:
    out = [folder / ".env"]
    for pattern in ("*/.env", "apps/*/.env", "packages/*/.env"):
        out.extend(p for p in folder.glob(pattern) if "node_modules" not in p.parts)
    return [p for p in out if p.is_file()]


def postgres_from_env(texts: list) -> list:
    """[(host, port)] PostgreSQL endpoints named in .env text. Only host/port leave this
    function - never the credentials in the URL."""
    out = []
    for text in texts:
        for line in text.splitlines():
            m = _PG_URL.match(line)
            if m:
                out.append((m.group(1).strip("[]").casefold(), int(m.group(2) or 5432)))
                continue
            m = _PG_PORT.match(line)
            if m:
                out.append(("localhost", int(m.group(1))))
    seen, uniq = set(), []
    for item in out:
        if item not in seen:
            seen.add(item)
            uniq.append(item)
    return uniq


def detect_deps(folder: Path, rows: list, start_text: str, env_texts: list) -> list:
    """What this program needs besides its own processes.

    [{kind, label, port, remote, required}] - kind is docker / apache / postgres / port."""
    deps = []
    compose = any((folder / f).is_file() for f in ("docker-compose.yml", "docker-compose.yaml"))
    low = start_text.casefold()
    # what start.ps1 runs decides, not a compose file that lies there for the server: Start opened Docker
    # Desktop for programs that use the Windows PostgreSQL (only app-m uses Docker, user 2026-12-28)
    code = "\n".join(x for x in low.splitlines() if not x.lstrip().startswith("#"))
    docker = "docker compose" in code or "docker-compose" in code or (compose and not low.strip())
    if docker:
        # a start.ps1 that checks for docker itself (Get-Command docker) has a no-Docker path,
        # e.g. native PostgreSQL via pg_ctl: Docker is then nice to have, not a blocker
        deps.append({"kind": "docker", "label": "Docker", "port": None, "remote": False,
                     "required": "get-command docker" not in low})
    if ("httpd" in low or "apache" in low or (folder / "index.php").is_file()
            or (folder / "public" / "index.php").is_file()):
        deps.append({"kind": "apache", "label": "Apache", "port": None, "remote": False,
                     "required": True})
    ports_seen = set()
    for host, port in postgres_from_env(env_texts):
        remote = host not in LOCAL_HOSTS
        key = (remote, port)
        if key in ports_seen:
            continue
        ports_seen.add(key)
        deps.append({"kind": "postgres", "label": "PG", "port": port, "remote": remote,
                     "required": not remote, "via_docker": docker})
    for r in rows:
        if r["role"].lower() not in DEP_ROLES or r["status"].lower() not in DEP_STATUSES:
            continue
        if (False, r["port"]) in ports_seen:
            continue
        ports_seen.add((False, r["port"]))
        db = r["role"].lower() == "database"
        deps.append({"kind": "postgres" if db else "port", "label": "DB" if db else "Infra",
                     "port": r["port"], "remote": False, "required": db, "via_docker": docker,
                     "service": r["service"]})
    return deps


def dep_up(dep: dict, snap: dict):
    """True / False, or None when it is not checked (remote host)."""
    if dep.get("remote"):
        return None
    if dep["kind"] == "docker":
        return snap.get("docker", False)
    if dep["kind"] == "apache":
        return "httpd.exe" in snap["names"]
    return dep["port"] in snap["listen"]


# ---------------------------------------------------------------- Apache-served programs
# A PHP program under Apache (app-d, app-d2, app-n) has no process and no registry
# port of its own - Apache is shared. It is "running" when everything it needs is up, and its
# URL is Apache's Listen port + the Alias whose target sits inside the program folder.

_LISTEN_RE = re.compile(r"^\s*Listen\s+(?:[\d.]+:)?(\d+)", re.I | re.M)
_ALIAS_RE = re.compile(r'^\s*Alias\s+(/\S*)\s+"?([^"\r\n]+?)"?\s*$', re.I | re.M)


def parse_apache(texts: list) -> dict:
    """{port, aliases: [(url_path, normalized target dir)]} from httpd.conf + extra/*.conf."""
    port, aliases = None, []
    for text in texts:
        if port is None:
            m = _LISTEN_RE.search(text)
            if m:
                port = int(m.group(1))
        aliases += [(a.rstrip("/"), _norm_path(t).rstrip("\\")) for a, t in _ALIAS_RE.findall(text)]
    return {"port": port, "aliases": aliases}


def read_apache() -> dict:
    conf = APACHE_EXE.parent.parent / "conf"
    texts = []
    for f in [conf / "httpd.conf", *sorted((conf / "extra").glob("*.conf"))]:
        try:
            texts.append(f.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            pass
    return parse_apache(texts)


def served_url(folder: Path, apache: dict):
    """URL of the Alias that serves this folder (itself or a subfolder like public\\), else None."""
    root = _norm_path(str(folder)).rstrip("\\")
    hits = [(len(t), a) for a, t in apache["aliases"] if t == root or t.startswith(root + "\\")]
    if not hits:
        return None
    base = "http://localhost" + (":%d" % apache["port"] if apache["port"] else "")
    return base + min(hits)[1] + "/"


def served_running(deps: list) -> bool:
    """Apache-served program: up when every required local dependency is up."""
    need = [d for d in deps if d.get("required") and not d.get("remote")]
    return bool(need) and all(d.get("up") for d in need)


def docker_up() -> bool:
    # list the pipe namespace: os.path.exists() opens the pipe, and while the engine is busy
    # it answers "all instances busy" - measured 1 True in 8 calls with Docker running
    try:
        return DOCKER_PIPE_NAME in os.listdir(PIPE_DIR)
    except OSError:
        return False


# ---------------------------------------------------------------- state

def decide_state(running: bool, deps: list, job, now: float):
    """(state, reason). state: running / stopped / starting / error."""
    down = [d for d in deps if d.get("required") and d.get("up") is False]
    if job:
        age = now - job["at"]
        if job.get("error"):
            if running:
                return "running", ""
            return "error", job["error"]
        if job["what"] == "start":
            if job["phase"] != "done":
                return "starting", job.get("note") or "กำลังเริ่ม…"
            if not running:
                if job.get("rc") not in (0, None):
                    return "error", "start.ps1 จบด้วย exit %s — ดู Logs" % job["rc"]
                if now - job.get("done_at", job["at"]) < START_GRACE:
                    return "starting", "รอโปรแกรมขึ้น…"
                return "error", "สั่ง start แล้วแต่ไม่มี process หรือพอร์ตขึ้นเลย — ดู Logs"
        elif job["what"] == "stop" and running and age < STOP_GRACE:
            return "starting", "กำลังหยุด…"
    if running and down:
        return "error", "รันอยู่แต่ " + ", ".join(dep_text(d) for d in down) + " ไม่ทำงาน"
    return ("running", "") if running else ("stopped", "")


def dep_text(d: dict) -> str:
    return d["label"] + (" :%s" % d["port"] if d.get("port") else "")


# ---------------------------------------------------------------- scan

_scan_flight = threading.Lock()


def discover_all(registry: dict) -> list:
    """The programs of every project folder that is switched on (roots.py)."""
    found = []
    for r in roots.active():
        for d in discover(r["path"], registry if r["bare"] else {}):       # port rows are keyed by the first folder
            found.append({**d, "key": roots.key(r, d["key"])})
    return found


def extras_all(card_paths: set) -> list:
    return [{**x, "key": roots.key(r, x["key"])} for r in roots.active() for x in grid_extras(r["path"], card_paths)]


def discovered() -> list:
    """Cached discovery. One thread scans at a time; while it does, the others get the previous
    list instead of starting their own walk (several pollers each walked the whole workspace at
    once: the Launcher held ~1 core and the page lost its link at 100 % CPU, 2026-12-13)."""
    with _lock:
        data = _scan_cache["data"]
        if data is not None and time.time() - _scan_cache["at"] < SCAN_TTL:
            return data
    if data is not None:                      # stale: walk in the background, answer now (2026-12-14)
        refresh_in_background("discover", _discover_flight)
        return data
    return _discover_flight()                 # very first call: nothing to show yet, wait once


def _discover_flight() -> list:
    with _scan_flight:
        with _lock:
            if _scan_cache["data"] is not None and time.time() - _scan_cache["at"] < SCAN_TTL:
                return _scan_cache["data"]
        return _discover_now()


def _discover_now() -> list:
    registry = read_registry()
    apache = read_apache()
    items = []
    for d in discover_all(registry):
        folder = d["path"]
        rows = sorted(registry.get(norm_key(d["key"]), []), key=lambda r: r["port"])
        start_text = ""
        if d["start"]:
            try:
                start_text = (folder / "docs" / "start.ps1").read_text(encoding="utf-8-sig",
                                                                       errors="replace")
            except OSError:
                pass
        env_texts = []
        for f in env_files(folder):
            try:
                env_texts.append(f.read_text(encoding="utf-8-sig", errors="replace"))
            except OSError:
                pass
        if not rows:          # mirror not synced yet since the claim -> the project's own .env
            rows = env_port_rows(env_texts[:1] if (folder / ".env").is_file() else [])
        deps = detect_deps(folder, rows, start_text, env_texts)
        served = None
        if any(x["kind"] == "apache" for x in deps) and not run_rows(rows):
            served = served_url(folder, apache)
        items.append({**d, "rows": rows, "deps": deps, "served_url": served})
    with _lock:
        _scan_cache.update({"at": time.time(), "data": items})
    return items


SCAN_RESULT_TTL = 2.0          # cards reused while neither the snapshot nor the discovery changed
_scan_result = {"at": 0.0, "key": None, "data": None}
_scan_result_flight = threading.Lock()


def scan() -> list:
    """Cards with live state. Reused for SCAN_RESULT_TTL while the snapshot and the discovery are
    the same: the metrics sampler asked for it once per web tab every 2 s (app_pids -> scan_item)
    and each call walked every process x every program - 1/3 of Launcher's CPU (py-spy, 2026-12-14)."""
    progs = discovered()
    snap = snapshot()
    with _lock:
        r = dict(_scan_result)
    same = r["key"] is not None and r["key"][0] is progs and r["key"][1] is snap
    if r["data"] is not None and same and time.time() - r["at"] < SCAN_RESULT_TTL:
        return r["data"]
    if not _scan_result_flight.acquire(blocking=r["data"] is None):
        return r["data"]                                   # another thread is building it
    try:
        items = _scan_now(progs, snap)
        with _lock:
            _scan_result.update({"at": time.time(), "key": (progs, snap), "data": items})
        return items
    finally:
        _scan_result_flight.release()


def _scan_now(progs: list, snap: dict) -> list:
    now = time.time()

    folders = sorted(((p["key"], _norm_path(str(p["path"]))) for p in progs),
                     key=lambda kv: len(kv[1]), reverse=True)
    owned: dict = {}
    for pid, proc in snap["procs"].items():
        key = owner_of(proc, folders)
        if key:
            owned.setdefault(key, set()).add(pid)

    items = []
    for p in progs:
        key, folder, rows = p["key"], p["path"], p["rows"]
        mine = set(owned.get(key, ()))
        mine |= set(live_tracked(tracked_pids(folder), snap["procs"]))
        mine = descendants(mine, snap["children"]) if mine else mine
        run_ports = run_rows(rows)
        reg_live = [r["port"] for r in run_ports if r["port"] in snap["listen"]]
        own_live = sorted(port for port, pid in snap["listen"].items() if pid in mine)
        live = sorted(set(reg_live) | set(own_live))
        deps = [{**d, "up": dep_up(d, snap)} for d in p["deps"]]
        served = p.get("served_url")
        running = bool(mine or reg_live) or bool(served and served_running(deps))

        web =next((r["port"] for r in run_ports if r["role"].lower() == "web"), None)
        if web not in live:
            # the registry Web role is not always what answers (app-c serves web+API on the API
            # port unless start.ps1 got -Dev; a hand-run dev server may sit on its own port)
            web = next((r["port"] for r in run_ports if r["port"] in live), None) \
                or (live[0] if live else web)

        with _lock:
            job = _jobs.get(key)
        state, reason = decide_state(running, deps, job, now)
        if job and state in ("running", "stopped") and job.get("phase") == "done" \
                and not job.get("error"):
            with _lock:
                _jobs.pop(key, None)

        parent, name = (re.split(r"[/:](?=[^/:]*$)", key) + [""])[:2] if re.search("[/:]", key) else ("", key)
        items.append({
            "key": key,
            "name": name,
            "parent": parent,
            "service": next((r["service"] for r in run_ports if r["service"]), ""),
            "path": str(folder),
            "ports": run_ports,
            "live_ports": live,
            "web_port": web,
            "url": ("http://localhost:%d" % web) if web in live
                   else (served if served and running else None),
            "planned_url": served or (("http://localhost:%d" % web) if web else None),
            "running": running,
            "state": state,
            "reason": reason,
            "pids": sorted(mine)[:20],
            "deps": deps,
            "has_start": p["start"] == "real",
            "start_placeholder": p["start"] == "placeholder",
            "has_stop": (folder / "docs" / "stop.ps1").is_file(),
        })
    return items


def scan_item(key: str):
    """The live card (state, url, pids, has_start ...) from the cached scan, or None."""
    return next((it for it in scan() if it["key"] == key), None)


def find(key: str):
    """Resolve a project from the discovery result only - never from raw input."""
    for it in discovered():
        if it["key"] == key:
            return it
    return None


# ---------------------------------------------------------------- actions

ACTION_LOG = HERE / "docs" / "logs" / "actions.log"


def _log_action(text: str):
    try:
        ACTION_LOG.parent.mkdir(parents=True, exist_ok=True)
        with ACTION_LOG.open("a", encoding="utf-8") as fh:
            fh.write("[%s] %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), text))
    except OSError:
        pass


def client_diag_line(p: dict) -> str:
    """One actions.log line from the page's /api/webterm/diag report: a message view froze until
    F5 in Chrome (user, 2026-11-24) and nothing recorded why. Page text only, one line, capped."""
    def clean(v, n):
        return re.sub(r"\s+", " ", re.sub(r"\x1b\[[0-9;]*[A-Za-z]|[\x00-\x08\x0b-\x1f\x7f]", " ", str(v or ""))).strip()[:n]
    kind = re.sub(r"[^\w-]", "", str(p.get("kind") or ""))[:30] or "?"
    return "webterm diag %s [%s] %s" % (kind, clean(p.get("ua"), 20), clean(p.get("msg"), 300))


RESTART_LOG = HERE / "docs" / "logs" / "restart.log"


def _ps_quote(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


def self_restart_cmd(here: Path = HERE) -> list:
    """argv that restarts this Launcher via docs\\restart.ps1 from outside our own process tree.

    stop.ps1 kills the Launcher's whole tree, so restart.ps1 must not be our descendant: the
    outer pwsh only Start-Process'es a hidden inner pwsh and exits; the inner one waits until
    the outer is gone (orphaned = outside the tree) and the HTTP reply has left, then restarts."""
    inner = "Start-Sleep -Seconds 2; & %s *> %s" % (
        _ps_quote(str(here / "docs" / "restart.ps1")),
        _ps_quote(str(here / "docs" / "logs" / "restart.log")))
    enc = base64.b64encode(inner.encode("utf-16-le")).decode("ascii")
    outer = ("Start-Process pwsh -WindowStyle Hidden -ArgumentList "
             "'-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-EncodedCommand','%s'" % enc)
    return ["pwsh", "-NoProfile", "-NonInteractive", "-Command", outer]


def self_restart() -> dict:
    RESTART_LOG.parent.mkdir(parents=True, exist_ok=True)
    subprocess.Popen(self_restart_cmd(), cwd=str(HERE), creationflags=NO_WINDOW,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _log_action("restart Launcher (button)")
    return {"ok": True}


def _spawn_script(folder: Path, script: str):
    # ห้ามใช้ DETACHED_PROCESS: pwsh ที่ไม่มี console ทิ้ง Write-Host และ start.ps1 บางตัว
    # ไม่ทำงานเลยแบบเงียบ ๆ  start.ps1 detach ลูกของมันเองอยู่แล้ว ตัว wrapper จบเร็ว
    out = ACTION_LOG.open("a", encoding="utf-8", errors="replace")
    try:
        p = subprocess.Popen(
            ["pwsh", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
             "-File", str(folder / "docs" / script)],
            cwd=str(folder), creationflags=NO_WINDOW | CREATE_NEW_PROCESS_GROUP,
            stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT,
        )
    except Exception:
        out.close()
        raise
    return p, out


def _wait_for(check, timeout: float) -> bool:
    end = time.time() + timeout
    while time.time() < end:
        if check():
            return True
        time.sleep(1.0)
    return check()


def _ensure_dep(dep: dict, job: dict) -> str:
    """Bring a missing dependency up. Returns '' on success, else the reason it failed."""
    kind = dep["kind"]
    if kind == "docker":
        if docker_up():
            return ""
        if not DOCKER_EXE.is_file():
            if not dep.get("required", True):
                _log_action("dep docker -> not installed, start.ps1 runs without it")
                return ""
            return "ไม่พบ Docker Desktop (%s)" % DOCKER_EXE
        job["note"] = "กำลังเปิด Docker Desktop…"
        _log_action("dep docker -> launch Docker Desktop")
        subprocess.Popen([str(DOCKER_EXE)], creationflags=CREATE_NEW_PROCESS_GROUP)
        if not _wait_for(docker_up, DOCKER_WAIT):
            return "เปิด Docker Desktop แล้วแต่ engine ไม่ขึ้นใน %d วิ" % DOCKER_WAIT
        _log_action("dep docker -> up")
        return ""
    if kind == "apache":
        up = lambda: "httpd.exe" in _fresh_snapshot()["names"]
        if up():
            return ""
        if not APACHE_EXE.is_file():
            return "ไม่พบ Apache (%s)" % APACHE_EXE
        job["note"] = "กำลังเปิด Apache…"
        _log_action("dep apache -> launch httpd")
        subprocess.Popen([str(APACHE_EXE)], cwd=str(APACHE_EXE.parent),
                         creationflags=NO_WINDOW | CREATE_NEW_PROCESS_GROUP)
        if not _wait_for(up, APACHE_WAIT):
            return "เปิด Apache ไม่สำเร็จ — ดู C:\\xampp\\apache\\logs\\error.log"
        _log_action("dep apache -> up")
        return ""
    if kind == "postgres" and dep.get("required") and not dep.get("via_docker"):
        # a native PostgreSQL is a Windows service - starting it needs admin rights
        if dep["port"] not in _fresh_snapshot()["listen"]:
            return "PostgreSQL :%s ไม่ทำงาน — เปิด service ด้วยสิทธิ์ admin ก่อน" % dep["port"]
    return ""


def _fresh_snapshot() -> dict:
    return take_snapshot()


def _job_thread(item: dict, script: str, job: dict):
    key, folder = item["key"], item["path"]
    try:
        if script == "start.ps1":
            order = sorted(item["deps"], key=lambda d: {"docker": 0, "apache": 1}.get(d["kind"], 2))
            for dep in order:
                err = _ensure_dep(dep, job)
                if err:
                    _log_action("%s start -> blocked: %s" % (key, err))
                    job.update({"phase": "done", "error": err, "done_at": time.time()})
                    return
        job.update({"phase": "script", "note": "กำลังรัน %s…" % script})
        _log_action("%s %s -> spawn" % (key, script))
        proc, fh = _spawn_script(folder, script)
        try:
            rc = proc.wait(timeout=180)
        except subprocess.TimeoutExpired:
            rc = "timeout"
        finally:
            try:
                fh.close()
            except OSError:
                pass
        _log_action("%s %s -> exit %s" % (key, script, rc))
        job.update({"phase": "done", "rc": rc, "done_at": time.time()})
    except FileNotFoundError:
        job.update({"phase": "done", "error": "pwsh not found on PATH", "done_at": time.time()})
    except Exception as exc:
        job.update({"phase": "done", "error": str(exc), "done_at": time.time()})
    finally:
        take_snapshot()                                         # next poll sees the result


_web_started: set = set()   # programs the web pane started: stopped when the browser closes


def stop_web_started() -> list:
    """webterm.suspend_all hook: stop what the web pane started, return those keys."""
    with _lock:
        keys = sorted(_web_started)
        _web_started.clear()
    for key in keys:
        item = find(key)
        if item is not None:
            run_action(item, "stop.ps1")
    if keys:
        _log_action("browser closed -> stop %s" % ", ".join(keys))
    return keys


def run_action(item: dict, script: str) -> dict:
    folder = item["path"]
    if not (folder / "docs" / script).is_file():
        return {"ok": False, "error": "%s: docs\\%s not found" % (item["key"], script)}
    with _lock:
        cur = _jobs.get(item["key"])
        if cur and cur["phase"] != "done":
            return {"ok": False, "error": "กำลังทำงานอยู่ รอสักครู่"}
        job = {"what": "start" if script == "start.ps1" else "stop", "at": time.time(),
               "phase": "deps", "rc": None, "error": None}
        _jobs[item["key"]] = job
    threading.Thread(target=_job_thread, args=(item, script, job), daemon=True).start()
    return {"ok": True}


def tail_logs(folder: Path, lines: int = 200) -> dict:
    logs = folder / "docs" / "logs"
    out = []
    if logs.is_dir():
        files = sorted(logs.glob("*.log"), key=lambda p: p.stat().st_mtime, reverse=True)
        for f in files[:6]:
            try:
                text = f.read_text(encoding="utf-8", errors="replace").splitlines()[-lines:]
            except OSError as exc:
                text = ["(cannot read: %s)" % exc]
            out.append({"file": f.name, "lines": text})
    return {"ok": True, "logs": out}


# ---------------------------------------------------------------- wtgrid
# Launcher owns the list: tick up to MAX_GRID cards (or extras below), then wtgrid\wtgrid-apply.ps1
# makes the open Windows Terminal grid match - opens it, or closes/adds panes in place.

WTGRID_APPLY = HERE / "wtgrid" / "wtgrid-apply.ps1"
WT_MARKER_DIR = Path(os.environ.get("TEMP", str(HERE))) / "wtgrid"    # wtgrid-pane.ps1 writes <pid>.json
WT_STATE = Path(os.environ.get("LOCALAPPDATA", str(HERE))) / "wtgrid" / "last-session.json"
MAX_GRID = 8
# a folder with one of these is a project worth a pane even without a card (tools, demo, ...)
# .claude / PROGRESS.md / *_Project_Checklist.xlsx = Claude has worked there (SessionStart hook)
GRID_MARKERS = (".git", ".claude", "CLAUDE.md", "AGENTS.md", "PROGRESS.md", "package.json",
                "pyproject.toml", "requirements.txt", "docs/start.ps1")
GRID_GLOBS = ("*_Project_Checklist.xlsx",)
GRID_DEPTH = 3
GRID_NEVER = {"xampp", "python", "python314", "node_modules"}
# second-level names that are parts of one program, never a program of their own
GRID_SKIP_CHILD = {"src", "app", "apps", "web", "www", "public", "static", "assets", "server",
                   "client", "api", "scripts", "docs", "doc", "test", "tests", "config", "data",
                   "lib", "libs", "bin", "obj", "out", "temp", "tmp", "cache", "env", "target",
                   "release", "backend", "frontend", "packages"} | SKIP_DIRS
_grid_job: dict = {"proc": None, "fh": None}


def iso_ticks(text: str):
    """procStart from a pane marker ('o' format, local time) -> .NET ticks like CIM CreationDate."""
    m = re.match(r"^(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):(\d\d)(?:\.(\d{1,7}))?", text or "")
    if not m:
        return None
    from datetime import datetime
    y, mo, d, h, mi, s = (int(x) for x in m.groups()[:6])
    frac = int((m.group(7) or "0").ljust(7, "0"))
    secs = (datetime(y, mo, d, h, mi, s) - datetime(1, 1, 1)).total_seconds()
    return int(secs) * TICKS_PER_SEC + frac


def grid_last(by_path: dict, state_path: Path = None):
    """Last non-empty grid wtgrid saved (%LOCALAPPDATA%\\wtgrid\\last-session.json) as candidate keys,
    dropping folders that are no longer candidates. None when nothing to restore."""
    if state_path is None:
        state_path = WT_STATE
    try:
        raw = json.loads(state_path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None
    keys = []
    for p in raw.get("panes") or []:
        k = by_path.get(str(p.get("dir", "")).rstrip("\\").casefold())
        if k and k not in keys:
            keys.append(k)
    if not keys:
        return None
    return {"keys": keys[:MAX_GRID], "savedAt": raw.get("savedAt")}


def grid_sessions(procs: dict, marker_dir: Path = None) -> list:
    """Live wtgrid panes: marker pid still running AND started when the marker says -
    a bare pid is not enough, Windows hands pids out again within the day."""
    out = []
    folder = marker_dir or WT_MARKER_DIR
    try:
        files = sorted(folder.glob("*.json"))
    except OSError:
        return out
    for f in files:
        try:
            m = json.loads(f.read_text(encoding="utf-8-sig"))
            pid = int(m["pid"])
        except (OSError, ValueError, KeyError, TypeError):
            continue
        proc = procs.get(pid)
        want = iso_ticks(str(m.get("procStart") or ""))
        if not proc or want is None or abs(int(proc.get("ticks") or 0) - want) > TICKS_PER_SEC:
            continue
        out.append({"pid": pid, "dir": str(m.get("dir") or "")})
    return out


def _is_grid_project(folder: Path) -> bool:
    if any((folder / m).exists() for m in GRID_MARKERS):
        return True
    return any(next(folder.glob(g), None) for g in GRID_GLOBS)


def grid_extras(root: Path, card_paths: set) -> list:
    """Projects that have no card (no start.ps1, or hidden by EXCLUDE like tools) but can still
    get a pane. Depth 1 and 2 always (talk -> talk/spec); depth 3 only below a folder that is
    not a project itself (Android/launcher/x). card_paths = casefolded paths of the cards."""
    found = []

    def dirs(folder: Path):
        try:
            return sorted((c for c in folder.iterdir() if c.is_dir()), key=lambda p: p.name.casefold())
        except OSError:
            return []

    def walk(folder: Path, depth: int, rel: str):
        for d in dirs(folder):
            low = d.name.casefold()
            if d.name.startswith((".", "_")) or low in GRID_NEVER or low in SKIP_DIRS:
                continue
            if depth > 1 and low in GRID_SKIP_CHILD:
                continue
            crel = d.name if not rel else rel + "/" + d.name
            is_proj = _is_grid_project(d)
            # .git / .env come from "+ ใหม่", never from the SessionStart hook: a program with no code yet
            started = (d / ".git").exists() or (d / ".env").exists()
            if is_proj and (started or has_program(d)) and str(d).casefold() not in card_paths:
                found.append({"key": crel, "name": d.name, "path": str(d)})
            if depth == 1 or (depth < GRID_DEPTH and not is_proj):
                walk(d, depth + 1, crel)

    walk(root, 1, "")
    return sorted(found, key=lambda e: e["key"].casefold())


def grid_resolve(keys: list, candidates: dict):
    """Ticked keys -> folder paths, only from the candidate list (never raw input). (paths, error)"""
    paths = []
    for k in keys:
        path = candidates.get(str(k))
        if path is None:
            return [], "unknown project: %s" % k
        if path not in paths:
            paths.append(path)
    if len(paths) > MAX_GRID:
        return [], "เลือกได้สูงสุด %d ตัว" % MAX_GRID
    return paths, ""


def grid_state() -> dict:
    cards = discovered()
    card_paths = {str(c["path"]).casefold() for c in cards}
    with _lock:
        cached = _scan_cache.get("extras")
        stale = cached is not None and _scan_cache.get("extras_at", 0.0) != _scan_cache["at"]
        scan_at = _scan_cache["at"]

    def walk():
        extras = extras_all(card_paths)
        with _lock:
            _scan_cache["extras"], _scan_cache["extras_at"] = extras, scan_at
        return extras
    if cached is None:
        cached = walk()                                   # first call: wait once
    elif stale:
        refresh_in_background("grid-extras", walk)        # ~0.7 s walk, never on the request
    candidates = {c["key"]: str(c["path"]) for c in cards}
    candidates.update({e["key"]: e["path"] for e in cached})
    by_path = {p.casefold(): k for k, p in candidates.items()}
    sessions = grid_sessions(snapshot()["procs"])
    open_keys = [by_path.get(s["dir"].rstrip("\\").casefold()) for s in sessions]
    with _lock:
        busy = _grid_job["proc"] is not None and _grid_job["proc"].poll() is None
    return {"ok": True, "max": MAX_GRID, "extras": cached, "busy": busy,
            "open": [k for k in open_keys if k], "candidates": candidates,
            "last": grid_last(by_path)}


def grid_apply(keys: list, rebuild: bool, resume: bool = False) -> dict:
    st = grid_state()
    paths, err = grid_resolve(keys, st["candidates"])
    if err:
        return {"ok": False, "error": err}
    with _lock:
        if _grid_job["proc"] is not None and _grid_job["proc"].poll() is None:
            return {"ok": False, "error": "กำลังจัดกริดอยู่ รอสักครู่"}
        if _grid_job["fh"]:
            _grid_job["fh"].close()
        cmd = ["pwsh", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
               "-File", str(WTGRID_APPLY), "-Dirs", "|".join(paths)]
        if rebuild:
            cmd.append("-Rebuild")
        if resume:
            cmd.append("-Resume")
        _log_action("wtgrid %s%s%s" % (", ".join(paths) or "(none)", " rebuild" if rebuild else "",
                                       " resume" if resume else ""))
        fh = ACTION_LOG.open("a", encoding="utf-8", errors="replace")
        _grid_job["proc"] = subprocess.Popen(cmd, cwd=str(HERE), creationflags=NO_WINDOW,
                                             stdin=subprocess.DEVNULL, stdout=fh,
                                             stderr=subprocess.STDOUT)
        _grid_job["fh"] = fh
    return {"ok": True}


def web_to_grid(active_key: str) -> dict:
    """Web tabs -> wtgrid panes, same conversations (claude --continue) (user, 2026-11-27).
    At most MAX_GRID: the shown tab + most recently used win; every other web tab is closed too.
    Panes already open stay while there is room. Nothing is closed when the grid cannot take it."""
    infos = webterm.list_sessions()
    keep, drop = webterm.pick_recent(infos, active_key, MAX_GRID)
    if not keep:
        return {"ok": False, "error": "ไม่มี web tab ที่ทำงานอยู่"}
    st = grid_state()
    if st["busy"]:
        return {"ok": False, "error": "กำลังจัดกริดอยู่ รอสักครู่"}
    unknown = [k for k in keep if k not in st["candidates"]]
    keep = [k for k in keep if k in st["candidates"]]
    if not keep:
        return {"ok": False, "error": "ไม่มี tab ที่เปิดใน wtgrid ได้: " + ", ".join(unknown)}
    target = list(dict.fromkeys(keep + st["open"]))[:MAX_GRID]
    _paths, err = grid_resolve(target, st["candidates"])
    if err:
        return {"ok": False, "error": err}
    closed = webterm.close_all()      # claude must be gone before the pane's --continue takes the conversation
    res = grid_apply(target, False, resume=True)
    _log_action("webterm -> wtgrid moved=%s closed=%s grid=%s" % (
        ",".join(keep), ",".join(drop + unknown) or "-", ",".join(target)))
    if not res.get("ok"):
        return {"ok": False, "error": res.get("error", "wtgrid failed"), "closed": closed}
    return {"ok": True, "moved": keep, "dropped": drop + unknown, "grid": target}


# ---------------------------------------------------------------- github
# "Update to GitHub" = commit everything in the project + push. A project with its own repo pushes
# that repo. A project tracked inside a parent repo (most of them live in the D:\Projects repo)
# commits only its own path there and pushes `git subtree split` of it - never a nested git init.
# No remote yet -> a private repo is created with gh. Never force-push. Anything that looks like
# a secret anywhere in what would go up (history included) blocks the whole run.

SECRET_GLOBS = (".env*", "*.pem", "*.key", "*.pfx", "*.p12", "id_rsa*", "id_ed25519*",
                "credentials*.json", "*secret*", "notify.json")
ENV_SAFE = {".env.example", ".env.sample", ".env.template"}
MAX_HISTORY_VERSIONS = 20
_git_jobs: dict = {}         # key -> {phase, at, note, ok, error, url, done_at}


class GitError(Exception):
    pass


def _git(args: list, cwd, timeout: float = 60) -> subprocess.CompletedProcess:
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    return subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=timeout,
                          creationflags=NO_WINDOW, stdin=subprocess.DEVNULL, env=env)


def _git_out(args: list, cwd, timeout: float = 60) -> str:
    r = _git(args, cwd, timeout)
    if r.returncode != 0:
        raise GitError("git %s: %s" % (args[0], (r.stderr or r.stdout).strip()[-400:]))
    return r.stdout


def _gh(args: list) -> subprocess.CompletedProcess:
    exe = shutil.which("gh")
    if not exe:
        raise GitError("ไม่พบ gh (GitHub CLI) ใน PATH")
    return subprocess.run([exe, *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=120, creationflags=NO_WINDOW,
                          stdin=subprocess.DEVNULL)


def repo_slug(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-.") or "project"


def _env_port_only(text: str) -> bool:
    keys = [ln.split("=", 1)[0].strip() for ln in text.splitlines()
            if "=" in ln and not ln.lstrip().startswith("#")]
    return all(k.upper().endswith("PORT") for k in keys)


def secret_hits(paths, read) -> list:
    """Paths that look like secrets. read(path) -> every known text of that file, or None.
    A .env holding only *PORT keys is the workspace standard and goes through."""
    import fnmatch
    hits = []
    for p in paths:
        base = p.rsplit("/", 1)[-1].lower()
        if base in ENV_SAFE or not any(fnmatch.fnmatch(base, g) for g in SECRET_GLOBS):
            continue
        if base.startswith(".env"):
            text = read(p)
            if text is not None and _env_port_only(text):
                continue
        hits.append(p)
    return hits


def git_info(folder: Path) -> dict:
    folder = Path(folder)
    empty = not any(folder.iterdir())
    info = {"mode": "none", "top": "", "prefix": "", "remote": "", "remote_name": "origin",
            "changed": 0, "empty": empty, "name": repo_slug(folder.name)}
    r = _git(["rev-parse", "--show-toplevel", "--show-prefix"], folder)
    if r.returncode != 0:
        return info
    lines = r.stdout.splitlines()
    info["top"] = lines[0].strip()
    info["prefix"] = (lines[1].strip() if len(lines) > 1 else "").rstrip("/")
    if info["prefix"]:
        info["mode"] = "sub"
        info["remote_name"] = "gh-" + repo_slug(info["prefix"].replace("/", "-"))
        info["remote"] = _git(["config", "--get", "remote.%s.url" % info["remote_name"]], folder).stdout.strip()
    else:
        info["mode"] = "own"
        info["remote"] = _git(["remote", "get-url", "origin"], folder).stdout.strip()
    st = _git(["status", "--porcelain", "-uall", "--", "."], folder)
    info["changed"] = len([ln for ln in st.stdout.splitlines() if ln.strip()])
    info["sync"] = _sync_state(folder, info)
    return info


def _sync_state(folder: Path, info: dict) -> str:
    """none = never on GitHub · synced = what is here is what is up · dirty = something not pushed.
    Local refs only, no fetch: own repo compares HEAD with its upstream; a sub project compares the
    last parent-repo commit touching its prefix with the one recorded at its last push."""
    if not info["remote"]:
        return "none"
    if info["changed"]:
        return "dirty"
    if info["mode"] == "sub":
        last = _git(["log", "-1", "--format=%H", "--", "."], folder).stdout.strip()
        pushed = _git(["config", "--get", "launcher.%s.pushed" % info["remote_name"]], folder).stdout.strip()
        return "synced" if last and last == pushed else "dirty"
    ahead = _git(["rev-list", "--count", "@{u}..HEAD"], folder)
    return "synced" if ahead.returncode == 0 and ahead.stdout.strip() == "0" else "dirty"


def _file_texts(top: str, path: str):
    """Working copy + every committed version of path (capped), joined; None if none readable."""
    texts = []
    f = Path(top) / path
    if f.is_file():
        try:
            texts.append(f.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            pass
    log = _git(["log", "--all", "--format=%H", "--", path], top)
    for sha in log.stdout.split()[:MAX_HISTORY_VERSIONS]:
        r = _git(["show", "%s:%s" % (sha, path)], top)
        if r.returncode == 0:
            texts.append(r.stdout)
    return "\n".join(texts) if texts else None


def github_push(folder: Path, message: str, repo: str, job: dict = None) -> dict:
    def note(text):
        if job is not None:
            job["note"] = text

    folder = Path(folder)
    message = (message or "").strip()
    try:
        if not message:
            return {"ok": False, "error": "ข้อความ commit ว่าง"}
        info = git_info(folder)
        if info["empty"]:
            return {"ok": False, "error": "ยังไม่มีไฟล์ให้ส่ง"}
        if info["mode"] == "none":
            _git_out(["init", "-q", "-b", "main"], folder)
            info = git_info(folder)
        top, sub = info["top"], info["mode"] == "sub"
        spec = info["prefix"] + "/" if sub else "."

        note("ตรวจไฟล์ลับ…")
        paths = set(_git_out(["ls-files", "-co", "--exclude-standard", "--", spec], top).splitlines())
        if _git(["rev-parse", "-q", "--verify", "HEAD"], top).returncode == 0:
            paths |= set(_git_out(["log", "--all", "--format=", "--name-only", "--", spec], top,
                                  timeout=120).splitlines())
        hits = secret_hits(sorted(p for p in paths if p), lambda p: _file_texts(top, p))
        if hits:
            return {"ok": False, "error": "พบไฟล์ที่อาจเป็นความลับ ไม่ได้ส่งอะไรเลย: " + ", ".join(hits[:10])}

        note("commit…")
        _git_out(["add", "-A", "--", spec], top)
        if _git(["diff", "--cached", "--quiet", "--", spec], top).returncode != 0:
            _git_out(["commit", "-q", "-m", message, "--", spec], top, timeout=180)
        if _git(["rev-parse", "-q", "--verify", "HEAD"], top).returncode != 0:
            return {"ok": False, "error": "ยังไม่มี commit ให้ส่ง"}

        url = info["remote"]
        if not url:
            name = repo_slug(repo or info["name"])
            note("สร้าง private repo %s…" % name)
            if _gh(["repo", "view", name, "--json", "url"]).returncode == 0:
                return {"ok": False, "error": "มี repo ชื่อ %s บน GitHub อยู่แล้ว — ตั้งชื่อใหม่" % name}
            r = _gh(["repo", "create", name, "--private"])
            if r.returncode != 0:
                return {"ok": False, "error": "gh repo create: " + (r.stderr or r.stdout).strip()[-400:]}
            url = r.stdout.strip().splitlines()[-1].strip()
            _git_out(["remote", "add", info["remote_name"], url], top)
            _log_action("github %s -> created %s" % (folder, url))

        note("push…")
        if sub:
            sha = _git_out(["subtree", "split", "-q", "--prefix=" + info["prefix"]], top, timeout=600).strip()
            _git_out(["push", info["remote_name"], sha + ":refs/heads/main"], top, timeout=300)
            last = _git_out(["log", "-1", "--format=%H", "--", spec], top).strip()
            _git_out(["config", "launcher.%s.pushed" % info["remote_name"], last], top)
        else:
            _git_out(["push", "-u", info["remote_name"], "HEAD"], top, timeout=300)
        web = re.sub(r"\.git$", "", url)
        _log_action("github %s -> pushed %s" % (folder, web))
        return {"ok": True, "url": web if web.startswith("http") else ""}
    except (GitError, subprocess.TimeoutExpired, OSError) as exc:
        _log_action("github %s -> error %s" % (folder, exc))
        return {"ok": False, "error": str(exc)}


def find_any(key: str):
    """A card or a grid extra (new folders live there) -> path. Never raw input."""
    item = find(key)
    if item:
        return item["path"]
    path = grid_state()["candidates"].get(key)
    return Path(path) if path else None


def git_status(key: str) -> dict:
    folder = find_any(key)
    if folder is None:
        return {"ok": False, "error": "unknown project"}
    try:
        info = git_info(folder)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"ok": False, "error": str(exc)}
    with _lock:
        job = dict(_git_jobs.get(key) or {}) or None
    return {"ok": True, "key": key, "path": str(folder), "git": info, "job": job}


GIT_SYNC_TTL = 300.0       # git status of every card (~130 spawns); a git action resets it
_sync_cache: dict = {"at": 0.0, "data": {}, "busy": False}


def _sync_one(path) -> str:
    try:
        return git_info(Path(path))["sync"]
    except Exception:
        return "unknown"


def _sync_refresh():
    try:
        from concurrent.futures import ThreadPoolExecutor
        cands = grid_state()["candidates"]                      # cards + extras
        with ThreadPoolExecutor(max_workers=6) as ex:
            data = dict(zip(cands, ex.map(_sync_one, cands.values())))
        with _lock:
            _sync_cache.update({"data": data, "at": time.time()})
    finally:
        with _lock:
            _sync_cache["busy"] = False


def git_sync_map() -> dict:
    """key -> none/synced/dirty for the GitHub triangle. Stale data is served while a refresh runs."""
    with _lock:
        if time.time() - _sync_cache["at"] > GIT_SYNC_TTL and not _sync_cache["busy"]:
            _sync_cache["busy"] = True
            threading.Thread(target=_sync_refresh, daemon=True).start()
        return {"ok": True, "sync": dict(_sync_cache["data"])}


PROGRESS_TTL = 60.0
_progress_cache = {"data": {}, "at": 0.0, "busy": False, "error": ""}


def _aiagent():
    """tools\\aiagent_client.py — the workspace rule: checklist reading is the helper's job."""
    tools = str(HERE.parent / "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    import aiagent_client
    return aiagent_client


def progress_from_run(finished: dict, by_path: dict) -> dict:
    """the helper's finished checklist:progress run -> key -> {percent,total,done,...} | None (no
    checklist) | {"error"}. by_path maps the folder path sent back to the card key."""
    if finished.get("status") != "SUCCEEDED":
        raise RuntimeError(_aiagent()._run_error(finished))
    projects = _aiagent()._step_output(finished).get("projects") or {}
    return {by_path[p]: v for p, v in projects.items() if p in by_path}


def _progress_refresh():
    try:
        cands = grid_state()["candidates"]                      # cards + extras
        by_path = {str(v): k for k, v in cands.items()}
        fin = _aiagent().run("checklist:progress", {"paths": list(by_path)},
                             issuer="launcher:progress", wait=True, timeout=60)
        data = progress_from_run(fin, by_path)
        with _lock:
            _progress_cache.update({"data": data, "at": time.time(), "error": ""})
    except Exception as e:
        with _lock:   # keep the last good data; retry after the TTL
            _progress_cache.update({"at": time.time(), "error": "helper: %s" % e})
    finally:
        with _lock:
            _progress_cache["busy"] = False


def progress_map() -> dict:
    """key -> checklist % (via helper checklist:progress). Stale data is served while a refresh runs."""
    with _lock:
        if time.time() - _progress_cache["at"] > PROGRESS_TTL and not _progress_cache["busy"]:
            _progress_cache["busy"] = True
            threading.Thread(target=_progress_refresh, daemon=True).start()
        return {"ok": True, "progress": dict(_progress_cache["data"]),
                "error": _progress_cache["error"]}


# ---------------------------------------------------------------- flow pane (right of a web tab)
# The xprojectmanager plan, also followed by hand: 5 stages, each closed by its gates.
# Steps of any checklist (default 1 Setup..6 Deploy, PM 1 Spec..5 Release, custom bundles)
# are mapped onto them by keyword; anything unrecognised is Build work. (user, 2026-12-13)
FLOW_STAGES = [
    {"key": "spec", "name": "Spec", "th": "ขอบเขต / spec", "gates": [["G0", "user", "spec อนุมัติ"]],
     "agents": ["analyst"]},
    {"key": "design", "name": "Design", "th": "ออกแบบ + mockup",
     "gates": [["G1", "user", "design + mockup อนุมัติ"]], "agents": ["architect", "uxui", "database"]},
    {"key": "build", "name": "Build", "th": "เขียนโค้ดทีละ slice",
     "gates": [["G2", "review.md", "review ไม่มี important"], ["G4", "security.md", "ไม่มี high/critical (งานเสี่ยง)"]],
     "agents": ["programmer", "debugger", "reviewer", "security"]},
    {"key": "verify", "name": "Verify", "th": "ทดสอบทั้งชุด + UAT",
     "gates": [["G3", "test-report.md", "test ทั้งชุดผ่าน"], ["G5", "uat-report.md", "ทุก AC ผ่าน"]],
     "agents": ["tester", "uat"]},
    {"key": "release", "name": "Release", "th": "ส่งมอบ / deploy",
     "gates": [["G6", "user", "สั่ง deploy PRD"]], "agents": ["implementer"]},
]
FLOW_AGENTS = ["analyst", "architect", "uxui", "database", "programmer", "reviewer", "security",
               "tester", "uat", "implementer"]
# English words match at a word start ("ui" must not hit "build"); Thai has no word breaks
_STAGE_WORDS = [(k, re.compile(r"\b(?:%s)" % en + "|" + th, re.I)) for k, en, th in [
    ("verify", "test|verif|uat\\b|qa\\b|review|secur", "ทดสอบ|ตรวจ"),
    ("release", "deploy|release|docs?\\b|handover|go-?live|prd\\b", "ส่งมอบ|คู่มือ"),
    ("design", "design|mockup|ux\\b|ui\\b|architect", "ออกแบบ"),
    ("spec", "spec|setup|scope|require|analys|plan", "ขอบเขต|วิเคราะห์"),
]]
FLOW_TTL = 8.0
FLOW_DONE_SHOWN = 30
_flow_cache = {}            # key -> {"sig", "data", "at", "error"}


def stage_of(step: str, ttype: str = "") -> str:
    s = re.sub(r"^\s*\d+\s*", "", str(step or ""))
    for key, rx in _STAGE_WORDS:
        if rx.search(s):
            return key
    if ttype == "Design":
        return "design"
    if ttype == "Test":
        return "verify"
    return "build"


def _task_state(status: str) -> str:
    st = status or ""
    return ("done" if "Done" in st else "doing" if "Progress" in st
            else "blocked" if "Blocked" in st else "todo")


def build_flow(tasks: list, work: dict) -> dict:
    """checklist:tasks output -> what the Flow pane draws: stages with counts, gate verdicts,
    tasks per stage, the current/next task and the parked questions."""
    arts = (work or {}).get("tasks") or {}
    stages = {s["key"]: {**s, "tasks": [], "counts": {"done": 0, "doing": 0, "todo": 0, "blocked": 0},
                         "verdicts": {}} for s in FLOW_STAGES}
    questions, order = [], []
    for t in tasks:
        t = dict(t, state=_task_state(t.get("status")), artifacts=arts.get(t.get("id"), []))
        if str(t.get("id", "")).startswith("Q-"):
            questions.append(t)
            continue
        t["stage"] = stage_of(t.get("step"), t.get("type"))
        st = stages[t["stage"]]
        st["tasks"].append(t)
        st["counts"][t["state"]] += 1
        order.append(t)
        for a in t["artifacts"]:              # gate evidence: verdict counts per artifact kind
            v = (a.get("verdict") or a.get("status") or "").strip()
            if v and "|" not in v:            # an untouched template still says "PASS | FAIL"
                bucket = st["verdicts"].setdefault(a["file"], {})
                bucket[v] = bucket.get(v, 0) + 1
    current = next((t for t in order if t["state"] == "doing"), None) \
        or next((t for t in order if t["state"] == "todo"), None)
    nxt = None
    if current:
        i = order.index(current)
        nxt = next((t for t in order[i + 1:] if t["state"] == "todo"), None)
    out_stages = []
    for s in FLOW_STAGES:
        st = stages[s["key"]]
        c = st["counts"]
        total = sum(c.values())
        if not total:
            state = "empty"
        elif c["done"] == total:
            state = "done"
        elif current and current["stage"] == s["key"]:
            state = "active"
        elif c["blocked"] and not (c["todo"] or c["doing"]):
            state = "blocked"
        elif c["done"]:
            state = "partial"
        else:
            state = "todo"
        open_t = [t for t in st["tasks"] if t["state"] != "done"]
        done_t = [t for t in st["tasks"] if t["state"] == "done"]
        out_stages.append({k: st[k] for k in ("key", "name", "th", "gates", "agents", "counts", "verdicts")}
                          | {"state": state, "total": total, "open": open_t,
                             "done": done_t[-FLOW_DONE_SHOWN:], "done_hidden": max(0, len(done_t) - FLOW_DONE_SHOWN)})
    done = sum(1 for t in order if t["state"] == "done")
    return {
        "stages": out_stages, "agents": FLOW_AGENTS, "current": current, "next": nxt,
        "questions": [q for q in questions if q["state"] != "done"],
        "questions_answered": sum(1 for q in questions if q["state"] == "done"),
        "total": len(order), "done": done,
        "percent": round(done / len(order) * 100, 1) if order else 0.0,
        "plan": bool((work or {}).get("plan")),
    }


SHADOW_PY = WORKSPACE / "xprojectmanager" / "workwithagent" / "local" / "shadow.py"
SHADOW_TTL = 60.0
_shadow_cache = {"at": 0.0, "score": None, "rows": [], "error": ""}
_shadow_flight = threading.Lock()


def _shadow_cli(args: list):
    """xprojectmanager's shadow.py (read-only, UTF-8 JSON on stdout). Its schema, not ours."""
    p = subprocess.run([sys.executable, str(SHADOW_PY)] + args, capture_output=True, timeout=20,
                       creationflags=NO_WINDOW)
    if p.returncode != 0:
        raise RuntimeError((p.stderr or b"").decode("utf-8", "replace").strip()[-300:] or "exit %s" % p.returncode)
    return json.loads((p.stdout or b"").decode("utf-8"))


def shadow_data(force: bool = False) -> dict:
    """Claude vs agent-local comparison (🧪 modal, user 2026-12-14): score + all rows.
    60 s cache, single-flight; keeps the last good data when shadow.py fails."""
    with _lock:
        fresh = time.time() - _shadow_cache["at"] < SHADOW_TTL and _shadow_cache["score"] is not None
    if not (fresh and not force):
        if not SHADOW_PY.is_file():
            return {"ok": False, "error": "ไม่พบ %s" % SHADOW_PY}
        if _shadow_flight.acquire(blocking=_shadow_cache["score"] is None or force):
            try:
                score = _shadow_cli(["score", "--json"])
                rows = _shadow_cli(["rows", "--json"])      # whole file: backfill adds older t too
                with _lock:
                    _shadow_cache.update({"at": time.time(), "score": score,
                                          "rows": [r for r in rows if isinstance(r, dict)], "error": ""})
            except Exception as e:
                with _lock:
                    _shadow_cache.update({"at": time.time(), "error": "shadow.py: %s" % e})
            finally:
                _shadow_flight.release()
    with _lock:
        c = dict(_shadow_cache)
    return {"ok": c["score"] is not None, "score": c["score"] or {}, "rows": c["rows"],
            "error": c["error"], "at": c["at"]}


def shadow_artifact(path: str) -> dict:
    """Text of a review/security/test-report.md, but only one a shadow row names (no free path)."""
    with _lock:
        allowed = {str(r.get("artifact") or "").casefold() for r in _shadow_cache["rows"]}
    if not path or path.casefold() not in allowed:
        return {"ok": False, "error": "ไม่ใช่ artifact ในรายการ shadow"}
    try:
        return {"ok": True, "path": path, "text": Path(path).read_text(encoding="utf-8-sig", errors="replace")[:200_000]}
    except OSError as e:
        return {"ok": False, "error": str(e)}


XPM_LIVE = HERE / "live"                                     # index.html + its collector
XPM_DATA = HERE.parent / "state" / "live" / "data.js"        # what the collector writes
XPM_LIVE_FILES = {"index.html": "text/html; charset=utf-8", "data.js": "text/javascript; charset=utf-8"}
_xpm_ids = {"mtime": None, "ids": set(), "by_id": {}, "generated": 0, "teams": None}


def xpm_live_id(folder) -> str:
    """The same as live_id of live/collect.py: names that differ only in letters that are not a-z stay apart."""
    low = str(folder).lower()
    return re.sub(r"[^a-z0-9]+", "-", low).strip("-") + "-%08x" % zlib.crc32(low.encode("utf-8"))


def xpm_live_state():
    """(ids in data.js, data.js mtime or None). Parsed again only when the file changes."""
    f = XPM_DATA
    try:
        mtime = f.stat().st_mtime
    except OSError:
        return set(), None
    with _lock:
        if _xpm_ids["mtime"] == mtime:
            return _xpm_ids["ids"], mtime
    try:
        text = (xpm_live_read(f) or b"").decode("utf-8", errors="replace")
        data = json.loads(text[text.index("=") + 1:].strip().rstrip(";"))
        by_id = {p.get("id"): p for p in data.get("projects") or [] if isinstance(p, dict)}
    except ValueError:                                # locked or half-written: keep the copy we have
        with _lock:
            return _xpm_ids["ids"], mtime
    with _lock:
        _xpm_ids.update({"mtime": mtime, "ids": set(by_id), "by_id": by_id, "generated": data.get("generated") or 0, "teams": data.get("teams")})
    return set(by_id), mtime


def xpm_live_dir(pid: str):
    """The folder of a program on the Flow page, by its page id; only programs of this workspace."""
    xpm_live_state()
    with _lock:
        d = (_xpm_ids["by_id"].get(pid) or {}).get("dir")
    if not d:                                         # no checklist and no session lately: the collector does not list it
        d = next((p for p in grid_state()["candidates"].values() if xpm_live_id(p) == pid), None)
    return Path(d) if d and roots.holds(d) else None


def xpm_live_one(pid: str) -> bytes:
    """data.js holding one program: the Flow pane polls every 4 s and shows only its own.
    Unknown id = no program in it; the page then draws an unused (grey) one."""
    xpm_live_state()
    with _lock:
        p, gen, teams = _xpm_ids["by_id"].get(pid), _xpm_ids["generated"], _xpm_ids["teams"]
    return ("window.__LIVE=" + json.dumps({"generated": gen, "teams": teams, "projects": [p] if p else []}, ensure_ascii=False,
                                          separators=(",", ":")) + ";\n").encode("utf-8")


def xpm_live_read(f, tries: int = 5, pause: float = 0.05):
    """Bytes of a dashboard file, or None. collect.py --watch rewrites data.js every 4 s and
    Windows refuses a read during the replace (PermissionError broke the request, 2026-12-23)."""
    for i in range(tries):
        try:
            return f.read_bytes()
        except OSError:
            if i + 1 < tries:
                time.sleep(pause)
    return None


XPM_TRIES = 3                # starts per hour, so a collector that cannot run is not started forever
_xpm_proc = None


def xpm_start():
    """The collector of the Flow page: a hidden child of this process with a low priority. It ends by itself when we end."""
    XPM_DATA.parent.mkdir(parents=True, exist_ok=True)
    log = HERE / "docs" / "logs" / "live.err.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("w", encoding="utf-8") as err:
        return subprocess.Popen([sys.executable, str(XPM_LIVE / "collect.py"), "--watch", "4", "--parent", str(os.getpid())],
                                cwd=str(XPM_LIVE), creationflags=NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS,
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=err)


def xpm_keep_alive(tries: list, now: float) -> str:
    """Start the collector when it does not run. Returns "", "started" or "gave-up"."""
    global _xpm_proc
    if _xpm_proc and _xpm_proc.poll() is None:
        return ""
    tries[:] = [t for t in tries if now - t < 3600]
    if len(tries) >= XPM_TRIES:
        return "gave-up"
    tries.append(now)
    _xpm_proc = xpm_start()
    return "started"


def _xpm_watch():
    tries, last = [], ""
    while True:
        try:
            res = xpm_keep_alive(tries, time.time())
        except Exception as e:                       # the watch itself must outlive any one failure
            res = "error %s" % e
        if res and (res == "started" or res != last):
            _log_action("collector of the Flow page: %s" % res)
        last = res
        time.sleep(15)


def flow_payload(key: str) -> dict:
    """flow_data + pm: xprojectmanager ran here (it keeps docs\\work\\<task>\\*.md). The pane
    draws the full Spec..Release flow for pm programs, a plain task flow for the rest
    (user, 2026-12-14)."""
    out = flow_data(key)
    folder = find_any(key)
    out["pm"] = bool(folder and (folder / "docs" / "work").is_dir())
    # the xprojectmanager live dashboard replaces the Flow drawing where it covers the program
    # (user, 2026-12-14 "ให้เอาหน้านี้แทน flow เดิม"); live_age > 60 s = collector down.
    # Every program since 2026-12-24 (user): one never used is drawn grey by the page.
    if folder is not None:
        mtime = xpm_live_state()[1]
        if mtime is not None:
            out["live_id"], out["live_age"] = xpm_live_id(folder), round(time.time() - mtime, 1)
    return out


_bg_running: set = set()


def refresh_in_background(name: str, fn) -> bool:
    """Run fn() once in a daemon thread unless one named `name` is already running.
    Page requests use this instead of waiting: they answer from the cache they have and the
    next poll sees the new data - a page request never waits on helper / git / a walk
    (the rule since the 2026-12-14 link drops)."""
    with _lock:
        if name in _bg_running:
            return False
        _bg_running.add(name)

    def run():
        try:
            fn()
        except Exception as e:
            print("[bg %s] %s: %s" % (name, type(e).__name__, e), file=sys.stderr)
        finally:
            with _lock:
                _bg_running.discard(name)
    threading.Thread(target=run, daemon=True).start()
    return True


_flow_errors: dict = {}          # key -> why the first read failed (no cached copy to carry it)


def flow_data(key: str) -> dict:
    """Flow pane data for one card (via helper checklist:tasks, issuer launcher:flow).
    With a cached copy it never waits: a stale copy is served and refreshed in the background."""
    folder = find_any(key)
    if folder is None:
        return {"ok": False, "error": "unknown project"}
    with _lock:
        c = _flow_cache.get(key)
    if c:
        if time.time() - c["at"] >= FLOW_TTL:
            refresh_in_background("flow:" + key, lambda: _flow_fetch(key, folder))
        return {"ok": True, **c["data"], "error": c["error"]}
    # first view: never wait on helper either - with its queue stuck the pane had nothing to draw
    # for 30 s (2026-12-24). flow_payload adds live_id, so the dashboard shows at once.
    refresh_in_background("flow:" + key, lambda: _flow_fetch(key, folder))
    return {"ok": False, "pending": True, "error": _flow_errors.get(key, "")}


def _flow_fetch(key: str, folder) -> dict:
    with _lock:
        c = _flow_cache.get(key)
        since = c["sig"] if c else ""
    try:
        fin = _aiagent().run("checklist:tasks", {"path": str(folder), "since": since},
                             issuer="launcher:flow", wait=True, timeout=30)
        if fin.get("status") != "SUCCEEDED":
            raise RuntimeError(_aiagent()._run_error(fin))
        out = _aiagent()._step_output(fin)
        if out.get("unchanged") and c:
            data = c["data"]
        else:
            data = {"workbook": out.get("workbook"), **build_flow(out.get("tasks") or [], out.get("work") or {})}
        with _lock:
            _flow_cache[key] = {"sig": out.get("signature") or "", "data": data, "at": time.time(), "error": ""}
        return {"ok": True, **data, "error": ""}
    except Exception as e:
        err = "helper: %s" % e
        with _lock:
            if c:
                c.update({"at": time.time(), "error": err})
                return {"ok": True, **c["data"], "error": err}
            _flow_errors[key] = err
        return {"ok": False, "error": err}


def start_github(key: str, message: str, repo: str) -> dict:
    folder = find_any(key)
    if folder is None:
        return {"ok": False, "error": "unknown project"}
    with _lock:
        cur = _git_jobs.get(key)
        if cur and cur["phase"] != "done":
            return {"ok": False, "error": "กำลังส่งอยู่ รอสักครู่"}
        job = {"phase": "running", "at": time.time(), "note": "เริ่ม…"}
        _git_jobs[key] = job

    def run():
        res = github_push(folder, message, repo, job)
        job.update(res)
        job.update({"phase": "done", "done_at": time.time()})
        with _lock:
            _sync_cache["at"] = 0.0                             # badge turns green on next poll

    threading.Thread(target=run, daemon=True).start()
    return {"ok": True}


# ---------------------------------------------------------------- new program
# "+ ใหม่" scaffolds a whole program: port block first (a failed claim creates nothing), then the
# folder, .env (the only port literals), docs\ scripts (servicegen), checklist (worklog), git.
# A step failing after the folder exists is reported, never rolled back - nothing is deleted.

TOOLS = WORKSPACE / "tools"
NEW_NAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_-]{1,40}$")
NEW_GITIGNORE = "docs/logs/\nnode_modules/\n__pycache__/\n.env.local\n"
_new_jobs: dict = {}         # name -> {phase, at, steps: [{step, ok, note}], ok, error, block}


def _tool(cmd: list, cwd: Path) -> tuple:
    """-> (returncode, stdout+stderr). Never raises."""
    try:
        p = subprocess.run(cmd, cwd=str(cwd), capture_output=True, timeout=120,
                           creationflags=NO_WINDOW)
        out = (p.stdout or b"") + (p.stderr or b"")
        return p.returncode, out.decode("utf-8", errors="replace").strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, str(exc)


def new_name_error(name: str, root: Path, registry: dict, adopt: bool = False) -> str:
    """'' when name can become a program folder under root. adopt=True also accepts an existing
    folder that is not a program yet (no .env) - files already in it are never overwritten."""
    if not NEW_NAME_RE.match(name):
        return "ชื่อต้องขึ้นต้นด้วยตัวอักษร ใช้ได้ A-Z a-z 0-9 _ - ยาว 2-41 ตัว"
    low = name.casefold()
    if low in EXCLUDE or low in SKIP_DIRS or low == "docs":
        return "ชื่อนี้สงวนไว้"
    folder = root / name
    if folder.exists():
        if not adopt:
            return "มีโฟลเดอร์ชื่อนี้อยู่แล้ว — ติ๊ก 'ใช้โฟลเดอร์ที่มีอยู่' ถ้าจะรับโฟลเดอร์นี้"
        if not folder.is_dir():
            return "มีไฟล์ชื่อนี้อยู่แล้ว (ไม่ใช่โฟลเดอร์)"
        if (folder / ".env").exists():
            return "โฟลเดอร์นี้มี .env อยู่แล้ว — จองพอร์ตเองตามกฎ ports"
    if registry.get(norm_key(name)):
        return "ชื่อนี้มีใน PORT_REGISTRY อยู่แล้ว"
    return ""


def claim_error(out: str) -> str:
    """Why `port_registry.py claim` failed, in words the user can act on. The registry is
    central (deploy DEV server), so the usual cause is the network, not a locked workbook."""
    low = (out or "").lower()
    if "not reachable" in low or "company network" in low or "timed out" in low:
        return "จองพอร์ตไม่สำเร็จ: ติดต่อทะเบียนพอร์ตกลาง (server) ไม่ได้ — ต่อ LAN/Wi-Fi บริษัทหรือเปิด VPN แล้วกด สร้าง อีกครั้ง"
    if "token" in low or "401" in low or "403" in low:
        return "จองพอร์ตไม่สำเร็จ: token ของเครื่องนี้ใช้ไม่ได้ — สั่ง python tools\\port_registry.py login-token เองก่อน"
    last = [ln.strip() for ln in (out or "").splitlines() if ln.strip()]
    return "จองพอร์ตไม่สำเร็จ: " + (last[-1][:200] if last else "port_registry.py claim ล้มเหลว")


PROFILE_SIDES = ("personal", "company", "both")
PROFILE_ORIGINS = ("new", "existing")
PROFILE_MODES = ("design", "mockup", "dev")
PROFILE_PLATFORMS = ("web", "windows", "android", "ios", "macos", "linux", "cli", "service", "later")


def clean_profile(raw) -> dict:
    """The '+ ใหม่' answers (skill newprogram asks the same) -> validated dict, or {} if absent/bad."""
    if not isinstance(raw, dict):
        return {}
    side, origin, mode = (str(raw.get(k, "")) for k in ("side", "origin", "mode"))
    if side not in PROFILE_SIDES or origin not in PROFILE_ORIGINS or mode not in PROFILE_MODES:
        return {}
    plats = [p for p in (str(x).lower() for x in raw.get("platforms") or []) if p in PROFILE_PLATFORMS]
    lang = re.sub(r"[^A-Za-z0-9+#.,_ -]", "", str(raw.get("lang", "")))[:80]
    return {"side": side, "origin": origin, "mode": mode, "lang": lang,
            "platforms": plats or ["later"]}


def create_program(name: str, desc: str, use_git: bool, root: Path, registry: dict,
                   tool=_tool, job: dict = None, adopt: bool = False, ports: bool = True,
                   profile: dict = None) -> dict:
    """Scaffold root/name. adopt=True works inside an existing folder: only missing files are
    written and git commits only the scaffold, never what was already there.
    ports=False (the Launcher's default, user 2026-11-15) skips the central claim, so a program
    can be started without the company network; its .env says how to claim once it needs a port.
    profile (side/origin/mode/lang/platforms, user 2026-11-19) replaces the central claim with
    tools/program_profile.py init: personal -> 7000-7999 local block, company -> central,
    both -> two mapped blocks; it writes the .env port region itself.
    -> {ok, error?, block?, path?, steps}."""
    steps = job["steps"] if job is not None else []
    if profile:
        ports = False

    def step(label: str, ok: bool, note: str = ""):
        steps.append({"step": label, "ok": ok, "note": note[-400:]})
        return ok

    err = new_name_error(name, root, registry, adopt)
    if err:
        return {"ok": False, "error": err, "steps": steps}
    py = sys.executable
    service = desc.strip() or name
    claim = [py, str(TOOLS / "port_registry.py"), "claim", "--kind", "app",
             "--project", name, "--service", service, "--source", ".env"]
    web = api = None
    if ports:
        rc, out = tool(claim, TOOLS)
        m = re.search(r"claimed:\s*(\d+)=Web\s+(\d+)=API", out)
        if rc != 0 or not m:
            step("จองพอร์ต (PORT_REGISTRY)", False, out or "claim failed")
            return {"ok": False, "error": claim_error(out), "steps": steps}
        web, api = int(m.group(1)), int(m.group(2))
        step("จองพอร์ต (PORT_REGISTRY)", True, "%d Web · %d API" % (web, api))
    else:
        step("จองพอร์ต", True, "ยังไม่จอง — จองตอนโปรแกรมต้องใช้พอร์ตจริง (คำสั่งอยู่ใน .env)")

    folder = root / name
    existed = folder.exists()
    if profile:
        env = "# Ports: managed by tools\\program_profile.py (side %s) - generated region below.\n" % profile["side"]
        note = "Profile: side %s, origin %s, start mode %s (skill `newprogram`).\n" % (
            profile["side"], profile["origin"], profile["mode"])
    elif web:
        env = "WEB_PORT=%d\nAPI_PORT=%d\n" % (web, api)
        note = "Ports live only in `.env` (block %d, PORT_REGISTRY.xlsx).\n" % web
    else:
        how = subprocess.list2cmdline(["python", str(TOOLS / "port_registry.py")] + claim[2:])
        env = "# No port claimed yet. When the program first needs one (company network):\n#   %s\n" % how
        note = "No port claimed yet - see `.env` for the claim command (rule: skill `ports`).\n"
    files = {".env": env, ".gitignore": NEW_GITIGNORE,
             "README.md": "# %s\n\n%s\n\n%s" % (name, desc.strip() or "-", note)}
    kept = []
    try:
        if not existed:
            folder.mkdir(parents=False)
        for fn, text in files.items():
            if (folder / fn).exists():
                kept.append(fn)                                 # adopt: never overwrite
            else:
                (folder / fn).write_text(text, encoding="utf-8")
    except OSError as exc:
        step("สร้างโฟลเดอร์ + .env", False, str(exc))
        return {"ok": False, "error": "สร้างโฟลเดอร์ไม่สำเร็จ", "block": web, "steps": steps}
    step("ใช้โฟลเดอร์เดิม + .env" if existed else "สร้างโฟลเดอร์ + .env", True,
         str(folder) + ("  (คงไฟล์เดิม: %s)" % ", ".join(kept) if kept else ""))

    failed = []
    checklist = folder / ("%s_Project_Checklist.xlsx" % name)
    for label, cmd, cwd, have in (
            ("docs\\start/stop.ps1 (servicegen)", [py, str(TOOLS / "servicegen.py"), "gen",
                                                    "--dir", str(folder)], TOOLS,
             (folder / "docs" / "start.ps1").exists()),
            ("Checklist (worklog)", [py, str(TOOLS / "worklog.py"), "init",
                                     "--dir", str(folder)], folder, checklist.exists())):
        if have:
            step(label, True, "มีอยู่แล้ว — ไม่ทับ")
            continue
        rc, out = tool(cmd, cwd)
        if not step(label, rc == 0, out):
            failed.append(label)
    if profile:
        cmd = [py, str(TOOLS / "program_profile.py"), "init", "--dir", str(folder),
               "--side", profile["side"], "--origin", profile["origin"], "--mode", profile["mode"],
               "--lang", profile["lang"], "--platforms", ",".join(profile["platforms"]),
               "--service", service]
        rc, out = tool(cmd, TOOLS)
        if step("Profile + พอร์ต (program_profile)", rc == 0, out):
            m = re.search(r"(?:personal|company) block (\d+)", out or "")
            web = int(m.group(1)) if m else web
        else:
            failed.append("profile")
    if use_git and existed and (folder / ".git").exists():
        step("git init + commit แรก", True, "มี .git อยู่แล้ว — ไม่ commit ให้")
    elif use_git and not shutil.which("git"):                   # optional in the share edition
        step("ข้าม git เพราะเครื่องนี้ยังไม่มี Git", True, "winget install --source winget Git.Git")
    elif use_git:
        # adopt: stage only the scaffold so files that were already in the folder stay untracked
        add = (["git", "add", "-A"] if not existed else
               ["git", "add", "--"] + [p for p in (".env", ".gitignore", "README.md", "docs",
                                                   checklist.name) if (folder / p).exists()])
        ok = named = True
        rc, out = tool(["git", "init", "-q"], folder)
        if rc != 0:
            ok = False
        elif tool(["git", "config", "--get", "user.email"], folder)[0] != 0:
            # no global identity on this machine (it lives in the workspace repo's local config)
            # -> commit fails "Author identity unknown"; copy it into the new repo
            for key in ("user.name", "user.email"):
                rc, val = tool(["git", "config", "--get", key], root)
                if rc == 0 and val.strip():
                    tool(["git", "config", key, val.strip()], folder)
                else:
                    named = False
        if ok and not named:                                    # a fresh Git: nobody to sign the commit with
            step("git init แล้ว แต่ยังไม่ commit เพราะ Git ยังไม่มีชื่อของคุณ", True,
                 'git config --global user.name "..." ; git config --global user.email "..."')
        elif ok:
            for cmd in (add, ["git", "commit", "-q", "-m",
                              "chore(%s): scaffold from Launcher" % name]):
                rc, out = tool(cmd, folder)
                if rc != 0:
                    ok = False
                    break
        if named and not step("git init + commit แรก", ok, "" if ok else out):
            failed.append("git")
    with _lock:
        _scan_cache["at"] = 0.0                                 # new row on the next poll
    _log_action("new program %s block %s%s" % (name, web or "-",(" failed: " + ", ".join(failed))
                                               if failed else ""))
    res = {"ok": not failed, "block": web, "path": str(folder), "steps": steps}
    if failed:
        res["error"] = "สร้างแล้วแต่บางขั้นไม่ผ่าน: " + ", ".join(failed)
    return res


def start_new(name: str, desc: str, use_git: bool, claude: bool, adopt: bool = False,
              ports: bool = False, profile: dict = None) -> dict:
    name = name.strip()
    err = new_name_error(name, roots.main_path(), read_registry(), adopt)
    if err:
        return {"ok": False, "error": err}
    with _lock:
        cur = _new_jobs.get(name)
        if cur and cur["phase"] != "done":
            return {"ok": False, "error": "กำลังสร้างอยู่"}
        job = {"phase": "running", "at": time.time(), "steps": []}
        _new_jobs[name] = job

    def run():
        res = create_program(name, desc, use_git, roots.main_path(), read_registry(), job=job, adopt=adopt,
                             ports=ports, profile=profile)
        if res.get("path") and claude:
            wt = shutil.which("wt")
            subprocess.Popen(terminal_cmd(Path(res["path"]), True, wt), cwd=res["path"],
                             creationflags=NO_WINDOW if wt else CREATE_NEW_CONSOLE)
        with _lock:
            job.update(res)
            job.update({"phase": "done", "done_at": time.time()})

    threading.Thread(target=run, daemon=True).start()
    return {"ok": True}


def new_status(name: str) -> dict:
    with _lock:
        job = _new_jobs.get(name.strip())
        return {"ok": True, "job": json.loads(json.dumps(job)) if job else None}


def deploy_sync_map() -> dict:
    return {}


def deploy_status(key: str) -> dict:
    return {"ok": False, "error": "not in this edition"}


def start_deploy(key: str, target: str, version: str, route: str) -> dict:
    return {"ok": False, "error": "not in this edition"}


# ---------------------------------------------------------------- http

SLOW_REQ_S = 2.0
_inflight = [0]


class Handler(BaseHTTPRequestHandler):
    server_version = "Launcher"

    def log_message(self, fmt, *args):                          # keep the log file quiet
        pass

    def _send(self, code: int, body: bytes, ctype: str):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionAbortedError):
            pass

    def _json(self, obj, code: int = 200):
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"),
                   "application/json; charset=utf-8")

    def _static(self, rel: str):
        types = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
                 ".css": "text/css; charset=utf-8", ".ico": "image/x-icon",
                 ".svg": "image/svg+xml", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
                 ".png": "image/png", ".webp": "image/webp"}
        path = (WEB / rel).resolve()
        if not str(path).startswith(str(WEB.resolve())) or not path.is_file():
            self._send(404, b"not found", "text/plain; charset=utf-8")
            return
        self._send(200, path.read_bytes(), types.get(path.suffix, "application/octet-stream"))

    def _webterm_stream(self, offsets: dict):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

        def emit(event, obj):
            if event is None:
                # a real event, not an SSE comment: the page counts it as "Launcher answered" over
                # the stream it already holds, so a busy browser connection pool (6 per host) can no
                # longer make a healthy Launcher look lost (2026-12-14)
                msg = "event: ka\ndata: {}\n\n"
            else:
                msg = "event: %s\ndata: %s\n\n" % (event, json.dumps(obj, ensure_ascii=False))
            self.wfile.write(msg.encode("utf-8"))
            self.wfile.flush()

        try:
            webterm.stream(offsets, emit)
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError, OSError):
            pass                                                # page closed / reloaded

    def _webterm_open(self, key: str, claude: bool, cols: int, rows: int) -> dict:
        folder = find_any(key)                   # only known project folders, never raw paths
        if folder is None:
            return {"ok": False, "error": "unknown project"}
        try:
            res = webterm.open_session(key, str(folder), claude, cols, rows)
        except ImportError:
            return {"ok": False, "error": "ต้องติดตั้ง pywinpty: python -m pip install pywinpty"}
        except Exception as e:                                       # noqa: BLE001
            return {"ok": False, "error": "เปิด terminal ไม่ได้: %s" % e}
        _log_action("webterm open %s (%s)" % (key, res["session"]["id"]))
        threading.Thread(target=tabservices.on_open, args=(sys.modules[__name__], res["session"]["path"]), daemon=True).start()   # PostgreSQL back on
        return res

    def _webterm_upload(self, q: dict) -> dict:
        """A file pasted / dropped into a tab's input box -> saved in the tab's temp folder.
        The custom header forces a CORS preflight, which this server never grants, so other
        sites open in the browser cannot write files here."""
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = -1
        if self.headers.get("X-Launcher") != "1":
            self.close_connection = True
            return {"ok": False, "error": "forbidden"}
        if n < 0 or n > webterm.UPLOAD_MAX:
            self.close_connection = True
            return {"ok": False, "error": "ไฟล์ใหญ่เกิน %d MB" % (webterm.UPLOAD_MAX // 1048576)}
        data = self.rfile.read(n) if n else b""
        res = webterm.save_upload((q.get("id") or [""])[0], (q.get("name") or [""])[0], data)
        if res["ok"]:
            _log_action("webterm upload %s -> %s (%d bytes)" % ((q.get("id") or [""])[0], res["path"], len(data)))
        return res

    def _webterm_post(self, verb: str, payload: dict) -> dict:
        sid = str(payload.get("id", ""))
        if verb == "open":
            return self._webterm_open(str(payload.get("project", "")), bool(payload.get("claude", True)),
                                      int(payload.get("cols") or 120), int(payload.get("rows") or 32))
        if verb == "restore":                    # auto=True: page load after a Launcher restart
            keys = webterm.restore_keys(bool(payload.get("auto")))
            opened, fails = [], []
            for key in keys:
                res = self._webterm_open(key, True, int(payload.get("cols") or 120), int(payload.get("rows") or 32))
                (opened if res["ok"] else fails).append(key if res["ok"] else "%s: %s" % (key, res["error"]))
            started = []
            for key in webterm.take_apps():      # programs that were up when the browser closed
                item = find(key)
                if item is not None and run_action(item, "start.ps1").get("ok"):
                    with _lock:
                        _web_started.add(key)
                    started.append(key)
            if opened or started:
                _log_action("webterm restore tabs=%s apps=%s" % (",".join(opened), ",".join(started)))
            return {"ok": True, "opened": opened, "started": started, "fails": fails}
        if verb == "repair":                     # helper launcher:watch: mark a project's tab, open it if gone
            key = str(payload.get("project", ""))
            if payload.get("clear"):
                return {"ok": True, "cleared": webterm.repair_clear(key)}
            if find_any(key) is None:
                return {"ok": False, "error": "unknown project"}
            # the Launcher fixes it by itself, nothing lands in the input box (user, 2026-11-20):
            # gone -> reopen; really stuck -> Esc + a "check and carry on" prompt sent for the user;
            # anything else is a false alarm and is dropped
            reason = str(payload.get("reason") or "มีปัญหา")[:300]
            live = [x for x in webterm.list_sessions() if x["key"] == key and x["alive"]]
            if not live:
                res = self._webterm_open(key, True, 120, 32)
                opened = res["session"]["id"] if res.get("ok") else None
                _log_action("webterm repair %s: reopened (%s)" % (key, reason))
                return {"ok": True, "opened": opened}
            verdict = webterm.stuck_verdict(live[0]["id"])
            if verdict != "stuck":
                _log_action("webterm repair %s: ignored, %s (%s)" % (key, verdict, reason))
                return {"ok": True, "ignored": verdict}
            e = webterm.repair_set(key, reason)
            webterm.auto_repair(live[0]["id"], e["prompt"])
            _log_action("webterm repair %s: auto (%s)" % (key, reason))
            return {"ok": True, "repair": e}
        if verb == "input":
            return webterm.write(sid, str(payload.get("data", "")))
        if verb == "answer":                     # the question panel, handed to claude by webterm_ask_hook.py
            res = webterm.answer(sid, str(payload.get("ask", "")), payload)
            _log_action("webterm answer %s: %s" % (sid, "ok" if res["ok"] else res["error"]))
            return res
        if verb == "resize":
            try:
                return webterm.resize(sid, int(payload.get("cols")), int(payload.get("rows")))
            except (TypeError, ValueError):
                return {"ok": False, "error": "bad size"}
        if verb == "towtgrid":                   # web tabs -> Windows Terminal grid (max 8)
            return web_to_grid(str(payload.get("active", "")))
        if verb == "close":
            tab = next((x for x in webterm.list_sessions() if x["id"] == sid), None)
            if tab:
                tabservices.begin(tab["key"], tab["path"])
            res = webterm.close(sid)
            if res["ok"]:
                _log_action("webterm close %s" % sid)
            return res
        return {"ok": False, "error": "unknown endpoint"}

    def _refused(self) -> bool:
        """First line of every GET and POST (2026-12-29): answers 403 itself when the sender is not us."""
        if self._tg_ok():
            return False
        n = self.headers.get("Content-Length") or "0"
        if n.isdigit() and 0 < int(n) <= 65536:  # unread bytes make Windows reset the link before the 403
            self.rfile.read(int(n))
        self._json({"ok": False, "error": "forbidden (host/origin)"}, 403)
        return True

    def _tg_ok(self) -> bool:
        """Every request: a loopback Host (DNS rebinding) and, when a browser sends one, our own Origin -
        another site open in the browser must not type into a tab or read its replies. Local tools
        (helper, telegram_router) send no Origin and pass."""
        port = self.server.server_address[1]
        if not harness_config.host_ok(self.headers, port):
            return False
        origin = self.headers.get("Origin")
        return origin is None or origin in (f"http://127.0.0.1:{port}", f"http://localhost:{port}")

    def _skills(self, path: str, a: dict):
        """Menu "Skill ทั้งหมด" (skillbook.py). A save only comes from this page: the browser must send our Origin."""
        verb, sid, base = path.rsplit("/", 1)[1], str(a.get("id") or ""), str(a.get("hash") or "")
        if verb in ("save", "reset") and not self.headers.get("Origin"):
            self._json({"ok": False, "error": "forbidden"}, 403)
            return
        try:
            if verb == "skills":
                res = {"skills": skillbook.listing()}
            elif verb == "read":
                res = skillbook.read(sid)
            else:
                res = skillbook.save(sid, str(a.get("text") or ""), base) if verb == "save" else skillbook.reset(sid, base)
                _log_action("skill %s %s" % (verb, sid))
            self._json({"ok": True, **res})
        except skillbook.SkillError as e:
            self._json({"ok": False, "error": str(e)}, 400)
        except OSError as e:
            self._json({"ok": False, "error": "%s: %s" % (type(e).__name__, e)}, 500)

    def _harness(self, path: str, q: dict, payload: dict = None):
        """Tab ตั้งค่า Harness (harness_config.py). GET needs a loopback Host; POST also the token."""
        port = self.server.server_address[1]
        if not harness_config.host_ok(self.headers, port):
            self._json({"ok": False, "error": "forbidden host"}, 403)
            return
        if payload is not None and not harness_config.request_ok(self.headers, port):
            self._json({"ok": False, "error": "forbidden (token/origin)"}, 403)
            return
        verb = path.rsplit("/", 1)[1]
        try:
            if verb == "items" and payload is None:
                res = {"ok": True, "items": harness_config.items(), "token": harness_config.TOKEN}
            elif verb == "file" and payload is None:
                res = {"ok": True, **harness_config.read((q.get("id") or [""])[0])}
            elif verb == "diff" and payload is not None:
                res = harness_config.diff(str(payload.get("id", "")), str(payload.get("content", "")))
            elif verb == "save" and payload is not None:
                res = harness_config.save(str(payload.get("id", "")), str(payload.get("content", "")),
                                          str(payload.get("hash", "")))
                if res.get("ok") and not res.get("unchanged"):
                    _log_action("harness save %s" % payload.get("id"))
            elif verb == "profile" and payload is not None:
                pairs = payload.get("pairs") if isinstance(payload.get("pairs"), list) else []
                res = harness_config.profile_set(str(payload.get("dir", "")), pairs)
            else:
                res, code = {"ok": False, "error": "unknown endpoint"}, 404
                self._json(res, code)
                return
        except harness_config.ConfigError as e:
            self._json({"ok": False, "error": str(e)}, 400)
            return
        except (OSError, ValueError) as e:
            self._json({"ok": False, "error": "%s: %s" % (type(e).__name__, e)}, 500)
            return
        if not res.get("ok") and res.get("errors") and not res.get("error"):
            res["error"] = " · ".join(res["errors"])      # api() in app.js shows .error
        self._json(res)

    # the page drops its link when a request it waits on takes > 5 s; log every slow one with how
    # many were in flight, so the next drop names its cause (2026-12-13, link-down at 32 % CPU)
    def _timed(self, fn):
        # long-lived by design: the SSE stream, and the router's 25 s long-poll (~3.4k log lines/day)
        if self.path.startswith(("/api/webterm/stream", "/api/tg/outbox")):
            return fn()
        with _lock:
            _inflight[0] += 1
            n = _inflight[0]
        t0 = time.perf_counter()
        try:
            return fn()
        finally:
            dt = time.perf_counter() - t0
            with _lock:
                _inflight[0] -= 1
            if dt >= SLOW_REQ_S:
                _log_action("slow-req %s %s %.1f s (in flight %d)" % (self.command, self.path[:120], dt, n))

    def do_GET(self):
        self._timed(self._do_get)

    def do_POST(self):
        self._timed(self._do_post)

    def _do_get(self):
        if self._refused():
            return
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path.startswith("/api/harness/"):
            self._harness(u.path, q)
            return
        if u.path in ("/api/skills", "/api/skills/read"):
            self._skills(u.path, {"id": (q.get("id") or [""])[0]})
            return
        if u.path == "/api/projects":
            if "fresh" in q:
                with _lock:
                    _scan_cache["at"] = 0.0
                take_snapshot()                       # single-flight, shares one in flight
                _discover_flight()                    # scan() alone would answer with the old list
            items = scan()
            self._json({"ok": True, "workspace": str(roots.main_path()), "edition": "share" if roots.shared() else "",
                        "projects": items,
                        "running": sum(1 for i in items if i["running"]),
                        "total": len(items)})
        elif u.path == "/api/tg":
            self._json({"ok": True, "on": sorted(tgbridge.default().on)})
        elif u.path == "/api/tg/outbox":          # tools/telegram_router.py long-polls this
            try:
                after = int((q.get("after") or ["0"])[0])
                wait = min(float((q.get("wait") or ["0"])[0]), 30.0)
            except ValueError:
                after, wait = 0, 0.0
            self._json(tgbridge.default().outbox(after, wait, (q.get("boot") or [""])[0]))
        elif u.path == "/api/webterm":
            self._json({"ok": True, "sessions": webterm.list_sessions(), "last": webterm.load_tabs()})
        elif u.path == "/api/webterm/commands":
            self._json(webterm.commands_for((q.get("id") or [""])[0]))
        elif u.path == "/api/webterm/transcript":
            self._json(webterm.transcript((q.get("id") or [""])[0], (q.get("v") or [""])[0]))
        elif u.path == "/api/webterm/metrics":
            self._json(webterm.metrics())
        elif u.path == "/api/webterm/info":
            key = (q.get("project") or [""])[0]
            folder = find_any(key)
            self._json(projinfo.info(key, folder, scan_item(key)) if folder
                       else {"ok": False, "error": "unknown project"})
        elif u.path == "/api/webterm/stream":
            self._webterm_stream(webterm.parse_offsets((q.get("o") or [""])[0]))
        elif u.path == "/api/wtgrid":
            st = grid_state()
            st.pop("candidates")
            self._json(st)
        elif u.path == "/api/deploysync":
            self._json(deploy_sync_map())
        elif u.path == "/api/deploy":
            self._json(deploy_status((q.get("project") or [""])[0]))
        elif u.path == "/api/new":
            self._json(new_status((q.get("name") or [""])[0]))
        elif u.path == "/api/gitsync":
            self._json(git_sync_map())
        elif u.path == "/api/rescan":             # progress of the ⟳ click, and which Launcher answers
            self._json(rescan.state())
        elif u.path == "/api/closing":            # what the x on a tab has stopped so far
            self._json(tabservices.state((q.get("project") or [""])[0]))
        elif u.path == "/api/research":           # finished research of the program on the Flow page
            self._json(researchdocs.answer(xpm_live_dir((q.get("p") or [""])[0]), (q.get("f") or [""])[0]))
        elif u.path == "/api/roots":
            self._json({"ok": True, "roots": roots.state()})
        elif u.path == "/api/roots/browse":
            self._json(roots.browse((q.get("path") or [""])[0]))
        elif u.path == "/api/usage":              # menu "การใช้คำสั่ง": is the dashboard being made
            self._json(usageboard.state())
        elif u.path == "/usage/":
            body = usageboard.page()
            self._send(200 if body else 404, body or b"not made yet", "text/html; charset=utf-8" if body else "text/plain; charset=utf-8")
        elif u.path == "/api/tokenrate":
            self._json(tokenrate.payload())
        elif u.path == "/api/progress":
            self._json(progress_map())
        elif u.path == "/api/flow":
            self._json(flow_payload((q.get("project") or [""])[0]))
        elif u.path == "/api/git":
            self._json(git_status((q.get("project") or [""])[0]))
        elif u.path == "/api/logs":
            folder = find_any((q.get("project") or [""])[0])
            self._json(tail_logs(folder) if folder else {"ok": False, "error": "unknown project"})
        elif u.path.startswith("/xpm-live/"):         # read-only: the two dashboard files only
            name = u.path[len("/xpm-live/"):]
            f = XPM_DATA if name == "data.js" else XPM_LIVE / name
            if name in XPM_LIVE_FILES and f.is_file():
                pid = (q.get("p") or [""])[0] if name == "data.js" else ""
                body = xpm_live_one(pid) if pid else xpm_live_read(f)
                if body is None:                      # collect.py still replacing it: page polls again
                    self._send(503, b"busy", "text/plain; charset=utf-8")
                else:
                    self._send(200, body, XPM_LIVE_FILES[name])
            else:
                self._send(404, b"not found", "text/plain; charset=utf-8")
        elif u.path in ("/", "/index.html"):
            self._static("index.html")
        else:
            self._static(u.path.lstrip("/"))

    def _do_post(self):
        if self._refused():
            return
        u = urlparse(self.path)
        if u.path == "/api/webterm/upload":      # raw bytes, not JSON
            self._json(self._webterm_upload(parse_qs(u.query)))
            return
        try:
            n = int(self.headers.get("Content-Length") or 0)
            payload = json.loads(self.rfile.read(n) or b"{}")
        except Exception:
            payload = {}
        if u.path.startswith("/api/harness/"):
            self._harness(u.path, {}, payload if isinstance(payload, dict) else {})
            return
        if u.path in ("/api/skills/save", "/api/skills/reset"):
            self._skills(u.path, payload if isinstance(payload, dict) else {})
            return
        if u.path == "/api/wtgrid":
            keys = payload.get("projects")
            if not isinstance(keys, list):
                self._json({"ok": False, "error": "projects must be a list"}, 400)
                return
            self._json(grid_apply(keys, bool(payload.get("rebuild")), bool(payload.get("resume"))))
            return
        if u.path == "/api/usage":
            self._json(usageboard.start())
            return
        if u.path == "/api/rescan":               # header ⟳ "สแกนใหม่" (user, 2026-12-28)
            self._json(rescan.start(sys.modules[__name__]))
            return
        if u.path == "/api/selfrestart":          # header ⟳ button (user, 2026-11-24)
            if self.headers.get("Origin") is None:
                self._json({"ok": False, "error": "forbidden (host/origin)"}, 403)
                return
            self._json(self_restart())
            return
        if u.path == "/api/tg/toggle":
            self._json(tgbridge.default().toggle(str(payload.get("key", "")), bool(payload.get("on"))))
            return
        if u.path == "/api/tg/inbox":             # from tools/telegram_router.py (allowed chat only)
            keys = payload.get("keys")
            self._json(tgbridge.default().inbox(str(payload.get("key", "")), payload.get("text"),
                                                [str(k) for k in keys] if isinstance(keys, list) else None))
            return
        if u.path == "/api/webterm/diag":          # what the page saw (stream reconnects, JS errors)
            _log_action(client_diag_line(payload if isinstance(payload, dict) else {}))
            self._json({"ok": True})
            return
        if u.path.startswith("/api/webterm/"):
            self._json(self._webterm_post(u.path.rsplit("/", 1)[1], payload))
            return
        if u.path == "/api/deploy":
            self._json(start_deploy(str(payload.get("project", "")), str(payload.get("target", "")),
                                    str(payload.get("version", "")), str(payload.get("route", ""))))
            return
        if u.path == "/api/github":
            self._json(start_github(str(payload.get("project", "")), str(payload.get("message", "")),
                                    str(payload.get("repo", ""))))
            return
        if u.path == "/api/setup":                # share edition: change the installed options
            setup = HERE.parent / "setup" / "setup.py"
            if not setup.is_file():
                self._json({"ok": False, "error": "ไม่มีตัวติดตั้ง"}, 404)
                return
            subprocess.Popen([sys.executable, str(setup), "--home", str(HERE.parent)], cwd=str(HERE.parent),
                             creationflags=NO_WINDOW)
            self._json({"ok": True})
            return
        if u.path == "/api/roots":
            err = roots.change(str(payload.get("op", "")), str(payload.get("name", "")), str(payload.get("path", "")),
                               [s["key"] for s in webterm.list_sessions() if s["alive"]])
            if err:
                self._json({"ok": False, "error": err})
                return
            with _lock:                           # both caches belong to the old list
                _scan_cache["at"], _scan_cache["extras"] = 0.0, None
            _log_action("roots %s %s%s" % (payload.get("op"), payload.get("name", ""), payload.get("path", "")))
            self._json({"ok": True, "roots": roots.state()})
            return
        if u.path == "/api/new":
            self._json(start_new(str(payload.get("name", "")), str(payload.get("desc", "")),
                                 bool(payload.get("git", True)), bool(payload.get("claude")),
                                 bool(payload.get("adopt")), bool(payload.get("ports")),
                                 clean_profile(payload.get("profile"))))
            return
        key = str(payload.get("project", ""))
        if u.path in ("/api/start", "/api/stop"):
            item = find(key)                     # start/stop need a card (docs\start.ps1)
            if item is None:
                self._json({"ok": False, "error": "unknown project"}, 400)
                return
            res = run_action(item, "start.ps1" if u.path == "/api/start" else "stop.ps1")
            with _lock:                          # web pane started it -> stops with the browser
                if u.path == "/api/start" and payload.get("from") == "webpane" and res.get("ok"):
                    _web_started.add(key)
                elif u.path == "/api/stop":
                    _web_started.discard(key)
            self._json(res)
            return
        folder = find_any(key)                   # folder actions work for grid extras too
        if folder is None:
            self._json({"ok": False, "error": "unknown project"}, 400)
            return
        if u.path == "/api/reveal":
            subprocess.Popen(["explorer", str(folder)], creationflags=NO_WINDOW)
            self._json({"ok": True})
        elif u.path == "/api/revealdocs":      # web pane 📁 docs (user, 2026-11-19)
            docs = Path(folder) / "docs"
            if not docs.is_dir():
                self._json({"ok": False, "error": "ไม่มีโฟลเดอร์ docs"})
                return
            subprocess.Popen(["explorer", str(docs)], creationflags=NO_WINDOW)
            self._json({"ok": True})
        elif u.path == "/api/openenv":         # web pane .env: the project's own env file in an editor
            env = Path(folder) / ".env"
            if not env.is_file():
                self._json({"ok": False, "error": "ไม่มีไฟล์ .env ในโปรแกรมนี้"})
                return
            self._json(open_in_editor(env))
        elif u.path in ("/api/terminal", "/api/claude"):
            wt = shutil.which("wt")
            cmd = terminal_cmd(folder, u.path == "/api/claude", wt)
            # wt opens its own window; the pwsh fallback needs a console of its own
            subprocess.Popen(cmd, cwd=str(folder),
                             creationflags=NO_WINDOW if wt else CREATE_NEW_CONSOLE)
            self._json({"ok": True})
        else:
            self._json({"ok": False, "error": "unknown endpoint"}, 404)


def editor_cmd(path, code: str | None) -> list[str]:
    """VS Code when installed (reuses its window), else Notepad."""
    return [code, "-r", str(path)] if code else ["notepad.exe", str(path)]


def open_in_editor(path) -> dict:
    try:
        subprocess.Popen(editor_cmd(path, shutil.which("code")), creationflags=NO_WINDOW)
    except OSError as e:
        return {"ok": False, "error": str(e)}
    return {"ok": True}


def terminal_cmd(folder, claude: bool, wt: str | None) -> list[str]:
    """A visible terminal in the program folder - Windows Terminal when installed,
    else a plain pwsh console. claude=True runs Claude Code in it (shell stays open after)."""
    script = roots.claude_script()
    run = ["-ExecutionPolicy", "Bypass", "-File", script] if script else ["-Command", "claude"]
    shell = ["pwsh", "-NoExit"] + (run if claude else [])
    if wt:
        return [wt, "-w", "new", "-d", str(folder)] + shell
    return shell


def port_from_env() -> int:
    for line in (HERE / ".env").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("LAUNCHER_PORT="):
            return int(line.split("=", 1)[1].strip())
    raise SystemExit("LAUNCHER_PORT missing from Launcher\\.env")


def raise_priority():
    """Run above normal. Launched from a Claude session the process inherits BelowNormal
    (tools/cpu_priority.py), so at 100 % CPU every Normal process (browser, llama-server) went
    first and page requests took 7-18 s (2026-12-14). Children are not affected: Windows only
    passes Idle/BelowNormal on, so pwsh/claude in tabs start Normal and set their own."""
    try:
        import psutil
        psutil.Process().nice(psutil.ABOVE_NORMAL_PRIORITY_CLASS)
    except Exception as e:                      # never block start-up on this
        print("[priority] %s" % e, file=sys.stderr)


def main():
    raise_priority()
    roots.claude_on_path()
    port = port_from_env()
    webterm.app_pids = lambda key: (scan_item(key) or {}).get("pids") or []   # program's own server tree
    webterm.on_suspend = stop_web_started
    webterm.on_closed = lambda s: tabservices.finish(sys.modules[__name__], s.key, s.path)
    # the default listen backlog (5) overflows when a page asks for its scripts in parallel while
    # the pty readers hold the CPU: Windows then refuses the connection and the page loads without
    # webterm.js / app.js (seen 2026-11-15)
    ThreadingHTTPServer.request_queue_size = 128
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    _snap_cache["asked"] = time.time()                          # warm up before the first page load
    threading.Thread(target=_refresher, daemon=True).start()
    threading.Thread(target=warm_psutil, daemon=True).start()
    threading.Thread(target=discovered, daemon=True).start()
    threading.Thread(target=_xpm_watch, daemon=True).start()
    threading.Thread(target=tokenrate.watch, daemon=True).start()
    print("[launcher] http://127.0.0.1:%d  workspace=%s" % (port, WORKSPACE), flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
