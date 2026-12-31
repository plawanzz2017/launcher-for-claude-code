"""x on a tab also stops what the program needs, unless something else uses it (user, 2026-12-28).

Order: the program's own server (docs\\stop.ps1), its containers, then Docker Desktop / PostgreSQL / Apache.
The dependency list of the cards is not enough (app-a uses PostgreSQL and is not in it), so "in use" is
read from what really runs: open tabs and Claude sessions, running programs, connections, containers.
When in doubt a service stays on. Nothing is deleted: containers are stopped, never removed.
L = the launcher module."""
import json
import os
import re
import subprocess
import threading
import time
from pathlib import Path

NO_WINDOW = 0x08000000
# other programs and the Launcher itself live on these: closing their tab never stops them
SHARED_PROGRAMS = {"aiagent", "xprojectmanager", "launcher"}
BROWSERS = {"chrome.exe", "msedge.exe", "firefox.exe", "msedgewebview2.exe"}
SCAN_NAMES = re.compile(r"^(?:\.env.*|(?:docker-)?compose.*\.ya?ml|package\.json|pyproject\.toml|requirements.*\.txt|.*\.csproj|"
                        r"directory\.packages\.props|appsettings.*\.json|go\.mod|start\.ps1)$", re.I)
SKIP_DIRS = {"node_modules", ".git", ".venv", "venv", "bin", "obj", "dist", "build", ".next", "logs", "work"}
USES = {"postgres": re.compile(r"postgres|npgsql|psycopg|asyncpg|jackc/pgx|\"pg\"\s*:|\bpg_ctl\b", re.I),
        "docker": re.compile(r"docker[- ]compose|\bdocker (?:run|build)\b|testcontainers", re.I)}
LABEL = {"docker": "Docker", "postgres": "PostgreSQL", "apache": "Apache"}
LOOKS, LOOK_GAP = 3, 2.0             # connections come and go: "nobody" must hold for every look
_lock = threading.Lock()
_runs: dict = {}                     # program key -> {at, running, steps}
_uses_cache: dict = {}


# ---------------------------------------------------------------- progress for the page
def state(key: str) -> dict:
    with _lock:
        r = _runs.get(key)
        return {"ok": True, "known": bool(r), **({**r, "steps": [dict(s) for s in r["steps"]]} if r else {})}


def _step(key: str, i: int, st: str, note: str = ""):
    with _lock:
        _runs[key]["steps"][i].update(state=st, note=note[:240])


def begin(key: str, path) -> None:
    """Called when the tab goes: the page can show the list before the first step is over."""
    names = ["หยุดงานที่แท็บนี้สั่งไว้", "หยุดเซิร์ฟเวอร์ของโปรแกรม"] + [LABEL[k] for k in services_of(path)]
    with _lock:
        _runs[key] = {"at": time.time(), "running": True, "took": None,
                      "steps": [{"name": n, "state": "run" if not i else "wait", "note": ""} for i, n in enumerate(names)]}


# ---------------------------------------------------------------- who uses what
def uses(folder, kind: str) -> bool:
    """The program's own config names the service. Too wide on purpose: a wrong yes keeps it running."""
    folder = Path(folder)
    hit = _uses_cache.get(folder)
    if not hit or time.time() - hit[0] > 600:
        text, n = [], 0
        for root, dirs, files in os.walk(folder):
            depth = len(Path(root).relative_to(folder).parts)
            dirs[:] = [] if depth >= 3 else [d for d in dirs if d.lower() not in SKIP_DIRS]
            for f in files:
                if n < 400 and SCAN_NAMES.match(f):
                    n += 1
                    try:
                        text.append((Path(root) / f).read_text(encoding="utf-8", errors="replace")[:200_000])
                    except OSError:
                        pass
        text = "\n".join(text)
        compose = any((folder / f).is_file() for f in ("docker-compose.yml", "docker-compose.yaml", "compose.yml", "deploy/compose.yml"))
        hit = _uses_cache[folder] = (time.time(), {k: bool(r.search(text)) for k, r in USES.items()} | ({"docker": True} if compose else {}))
    return hit[1].get(kind, False)


def _item(L, key: str):
    return next((p for p in L.discovered() if p["key"] == key), None)


def services_of(path, deps=()) -> list:
    kinds = {d["kind"] for d in deps if not d.get("remote")}
    return [k for k in ("docker", "postgres", "apache") if k in kinds or (k in USES and uses(path, k))]


def _inside(path, folder) -> bool:
    a, b = os.path.normcase(os.path.abspath(str(path))), os.path.normcase(os.path.abspath(str(folder)))
    return a == b or a.startswith(b + os.sep)


def active(L, key: str, path) -> dict:
    """Everything else in use now: name -> folder. Open tabs, Claude sessions anywhere, running programs."""
    import psutil
    out = {}
    for s in L.webterm.list_sessions():
        if s["alive"]:
            out[s["key"]] = Path(s["path"])
    for p in psutil.process_iter(["name"]):
        if (p.info["name"] or "").lower() != "claude.exe":
            continue
        try:
            cwd = Path(p.cwd())
        except (psutil.Error, OSError):
            continue
        if not L.roots.holds(cwd):
            continue                              # no program to read: what it really uses shows as a connection
        own = max((d for d in L.discovered() if _inside(cwd, d["path"])), key=lambda d: len(str(d["path"])), default=None)
        out[own["key"] if own else cwd.name] = Path(own["path"]) if own else cwd
    for c in L._scan_now(L.discovered(), L.take_snapshot()):
        if c["running"] and c["key"] != key:
            own = _item(L, c["key"])
            if own:
                out[c["key"]] = Path(own["path"])
    return out


def _clients(ports: set, ours: set) -> list:
    """Who is connected to these local ports: programs on this PC (no browser) and other machines."""
    import psutil
    found, local = {}, set()
    conns = [c for c in psutil.net_connections("tcp") if c.status == psutil.CONN_ESTABLISHED and c.raddr]
    for c in conns:
        if c.raddr.port in ports and c.pid and c.pid not in ours:
            local.add((c.laddr.ip, c.laddr.port))
            try:
                p = psutil.Process(c.pid)
                name = p.name()
                if name.lower() not in BROWSERS and c.pid != os.getpid():
                    try:
                        name += " (%s)" % Path(p.cwd()).name
                    except (psutil.Error, OSError):
                        pass
                    found[name] = 1
            except psutil.Error:
                pass
    for c in conns:                                             # inbound side: not one of this PC's own sockets
        ip = c.raddr.ip.replace("::ffff:", "")
        if c.laddr.port in ports and c.pid in ours and ip not in ("127.0.0.1", "::1") and (c.raddr.ip, c.raddr.port) not in local \
                and ip != c.laddr.ip.replace("::ffff:", ""):
            found["เครื่อง " + ip] = 1
    return list(found)


def _watched(look) -> list:
    """look() several times; the first names it gives win, [] only when every look was empty."""
    for i in range(LOOKS):
        if i:
            time.sleep(LOOK_GAP)
        names = look()
        if names:
            return names
    return []


def _names(xs) -> str:
    xs = list(dict.fromkeys(xs))
    return ", ".join(xs[:4]) + (" และอีก %d" % (len(xs) - 4) if len(xs) > 4 else "")


def _cmd(argv: list, timeout: float = 30):
    return subprocess.run(argv, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout,
                          creationflags=NO_WINDOW, stdin=subprocess.DEVNULL)


# ---------------------------------------------------------------- the steps: -> (state, note); state done / keep / error
def stop_program(L, key: str, path) -> tuple:
    if key.lower() in SHARED_PROGRAMS:
        return "keep", "เปิดไว้ — โปรแกรมอื่นและ Launcher ใช้อยู่"
    card = next((c for c in L._scan_now(L.discovered(), L.take_snapshot()) if c["key"] == key), None)
    if not card or not card["running"]:
        return "done", "ไม่ได้รันอยู่"
    ours = {int(p) for p in L.webterm.app_pids(key)}
    who = _watched(lambda: _clients({int(p) for p in card["live_ports"]}, ours))
    if who:
        return "keep", "เปิดไว้ — มีผู้ใช้อยู่: " + _names(who)
    r = L.run_action(_item(L, key), "stop.ps1")
    if not r["ok"]:
        return "error", r["error"]
    end = time.time() + 90
    while time.time() < end and (L._jobs.get(key) or {}).get("phase") != "done":
        time.sleep(0.5)
    card = next((c for c in L._scan_now(L.discovered(), L.take_snapshot()) if c["key"] == key), None)
    return ("error", "สั่ง stop แล้วแต่ยังรันอยู่ — ดู Logs") if card and card["running"] else ("done", "หยุดแล้ว")


def stop_docker(L, key: str, path, others: dict) -> tuple:
    if not L.docker_up():
        return "done", "ไม่ได้เปิดอยู่"
    r = _cmd(["docker", "ps", "--format", '{{.ID}}\t{{.Names}}\t{{.Label "com.docker.compose.project.working_dir"}}'])
    if r.returncode:
        return "error", "อ่านรายการ container ไม่ได้: " + r.stderr.strip()[:120]
    rows = [(x.split("\t") + ["", ""])[:3] for x in r.stdout.splitlines() if x.strip()]
    mine = [x for x in rows if x[2] and _inside(x[2], path)]
    rest = [x for x in rows if x not in mine]
    note = ""
    if mine:
        r = _cmd(["docker", "stop", *[x[0] for x in mine]], 120)
        if r.returncode:
            return "error", "หยุด container ไม่ได้: " + r.stderr.strip()[:120]
        note = "หยุด container ของโปรแกรมนี้ %d ตัว · " % len(mine)
    need = [k for k, p in others.items() for d in ((_item(L, k) or {}).get("deps") or []) if d["kind"] == "docker" and d.get("required")]
    if rest or need:
        return "keep", note + "เปิด Docker ไว้ — ใช้อยู่: " + _names([x[1] for x in rest] + need)
    import psutil
    if any((p.info["name"] or "").lower() in ("docker.exe", "docker-compose.exe", "docker-buildx.exe", "buildx.exe") for p in psutil.process_iter(["name"])):
        return "keep", note + "เปิด Docker ไว้ — มีคำสั่ง docker กำลังทำงาน"
    r = _cmd(["docker", "desktop", "stop"], 150)
    return ("error", note + "ปิด Docker Desktop ไม่ได้: " + (r.stderr or r.stdout).strip()[:120]) if r.returncode else ("done", note + "ปิด Docker Desktop แล้ว")


def pg_service():
    """The PostgreSQL Windows service, or None."""
    import psutil
    try:
        return next((s for s in psutil.win_service_iter() if s.name().lower().startswith("postgresql")), None)
    except (psutil.Error, OSError):
        return None


def _pg_family(svc) -> tuple:
    import psutil
    try:
        root = psutil.Process(svc.pid())
        pids = {root.pid} | {c.pid for c in root.children(recursive=True)}
    except (psutil.Error, OSError, TypeError):
        return set(), set()
    return pids, {c.laddr.port for c in psutil.net_connections("tcp") if c.status == psutil.CONN_LISTEN and c.pid in pids}


def _sc(verb: str, name: str) -> str:
    """'' when the order was taken, else why not."""
    r = _cmd(["sc.exe", verb, name])
    if r.returncode == 5:
        return "ยังไม่มีสิทธิ์สั่ง service %s — รัน tools\\allow_pg_service.ps1 แบบ admin ครั้งเดียว" % name
    return "" if r.returncode in (0, 1056, 1062) else "sc %s: %s" % (verb, " ".join(r.stdout.split())[-120:])      # 1056/1062 = already so


def stop_postgres(L, key: str, path, others: dict) -> tuple:
    svc = pg_service()
    if not svc or svc.status() != "running":
        return "done", "ไม่ได้เปิดอยู่"
    need = [k for k, p in others.items() if uses(p, "postgres")]
    if need:
        return "keep", "เปิดไว้ — ใช้อยู่: " + _names(need)
    pids, ports = _pg_family(svc)
    if not ports:
        return "keep", "เปิดไว้ — ตรวจไม่ได้ว่ามีใครเชื่อมต่ออยู่ไหม"
    who = _watched(lambda: _clients(ports, pids))
    if who:
        return "keep", "เปิดไว้ — กำลังเชื่อมต่ออยู่: " + _names(who)
    err = _sc("stop", svc.name())
    if err:
        return "error", err
    ok = L._wait_for(lambda: svc.status() == "stopped", 60)
    return ("done", "ปิดแล้ว · จะเปิดให้เองเมื่อเปิดแท็บโปรแกรมที่ใช้") if ok else ("error", "สั่งปิดแล้วแต่ยังไม่หยุดใน 60 วินาที")


def stop_apache(L, key: str, path, others: dict) -> tuple:
    if "httpd.exe" not in L.take_snapshot()["names"]:
        return "done", "ไม่ได้เปิดอยู่"
    need = [k for k in others if any(d["kind"] == "apache" for d in (_item(L, k) or {}).get("deps") or [])]
    # XAMPP also serves sites outside this workspace, which nothing here can see
    return "keep", "เปิดไว้ — " + ("ใช้อยู่: " + _names(need) if need else "มีเว็บนอก Projects ใช้ร่วมด้วย ตรวจให้ไม่ได้")


STOP = {"docker": stop_docker, "postgres": stop_postgres, "apache": stop_apache}


def finish(L, key: str, path) -> None:
    """The tab's own processes are gone: now the program and its services, one after the other."""
    kinds = services_of(path)
    t0 = time.time()
    try:
        _step(key, 0, "done")
        others = active(L, key, path)
        if key in others or any(_inside(p, path) for p in others.values()):
            for i in range(1, 2 + len(kinds)):
                _step(key, i, "keep", "เปิดไว้ — โปรแกรมนี้ยังเปิดอยู่ในอีกหน้าต่าง")
            return
        for i, (name, fn) in enumerate([("โปรแกรม", lambda: stop_program(L, key, path))]
                                       + [(LABEL[k], lambda k=k: STOP[k](L, key, path, active(L, key, path))) for k in kinds], 1):
            _step(key, i, "run")
            try:
                st, note = fn()
            except Exception as e:                    # noqa: BLE001 - one service must not hold up the next
                st, note = "error", "%s: %s" % (type(e).__name__, e)
            _step(key, i, st, note)
            L._log_action("close tab %s: %s -> %s %s" % (key, name, st, note))
    finally:
        with _lock:
            _runs[key].update(running=False, took=round(time.time() - t0, 1))


def on_open(L, path) -> None:
    """A tab opens: PostgreSQL back on when its program uses it (in the background, never holds the tab up)."""
    try:
        if uses(path, "postgres"):
            svc = pg_service()
            if svc and svc.status() == "stopped":
                L._log_action("open tab: start %s -> %s" % (svc.name(), _sc("start", svc.name()) or "ok"))
    except Exception as e:                            # noqa: BLE001
        L._log_action("open tab: PostgreSQL check failed: %s" % e)
