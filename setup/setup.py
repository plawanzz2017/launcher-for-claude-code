# -*- coding: utf-8 -*-
"""Installer of the Launcher: a small page in the browser, also used later to change what is installed.

    setup.cmd                              first install, or run again to change the choices
    python setup/setup.py --home <folder>  change an install (the Launcher menu does this)
    python setup/setup.py --answers a.json --no-browser   without the page (tests, many PCs)

Everything lands in the folder the user picks; the only thing outside it is the Start Menu shortcut, when ticked.
Nothing is ever deleted: a changed kit replaces the old one, which moves to backup/, and a program file the user
changed is copied to backup/ before a newer version replaces it. The page is served on 127.0.0.1 with a one-time key,
only while the installer runs. Standard library only: it runs before anything exists.
"""
import argparse
import hashlib
import json
import os
import re
import secrets
import shutil
import string
import subprocess
import sys
import threading
import time
import unicodedata
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent                      # the unpacked download, or the install itself
MANIFEST = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
PARTS = ("Launcher", "tools", "setup", "kit-src", "library")
KEEP = {"launcher.config.json", ".env"}   # the user's own files inside those folders
NO_WINDOW = 0x08000000 if os.name == "nt" else 0
KEY = secrets.token_urlsafe(24)
job = {"steps": [], "done": False, "ok": False, "error": "", "home": ""}


# ------------------------------------------------------------------ what the PC has

def version(cmd: list) -> str:
    exe = shutil.which(cmd[0])
    if not exe:
        return ""
    try:
        p = subprocess.run([exe] + cmd[1:], capture_output=True, timeout=20, creationflags=NO_WINDOW)
        return (p.stdout or p.stderr).decode("utf-8", "replace").strip().splitlines()[0][:60]
    except (OSError, subprocess.TimeoutExpired, IndexError):
        return ""


def fresh_path():
    """A program installed while this page is open is found without starting the installer again."""
    if os.name != "nt":
        return
    import winreg
    have = os.environ.get("PATH", "").split(os.pathsep)
    seen = {p.casefold().rstrip("\\") for p in have}
    for root, key in ((winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"), (winreg.HKEY_CURRENT_USER, "Environment")):
        try:
            with winreg.OpenKey(root, key) as k:
                paths = os.path.expandvars(winreg.QueryValueEx(k, "Path")[0]).split(os.pathsep)
        except OSError:
            continue
        for p in paths:
            if p and p.casefold().rstrip("\\") not in seen:
                seen.add(p.casefold().rstrip("\\"))
                have.append(p)
    own = Path.home() / ".local" / "bin"                 # Claude Code's own installer does not add its folder to PATH
    if (own / "claude.exe").is_file() and str(own).casefold() not in seen:
        have.append(str(own))
    os.environ["PATH"] = os.pathsep.join(have)


def checks() -> list:
    fresh_path()
    py = "%d.%d.%d" % sys.version_info[:3]
    return [
        {"name": "Python 3.10+", "found": py if sys.version_info >= (3, 10) else "", "need": True,
         "why": "ตัว Launcher เขียนด้วย Python", "how": "winget install --source winget Python.Python.3.12"},
        {"name": "PowerShell 7", "found": version(["pwsh", "--version"]), "need": True,
         "why": "ใช้เปิด/ปิดโปรแกรมและเป็น shell ของ tab", "how": "winget install --source winget Microsoft.PowerShell"},
        {"name": "Claude Code", "found": version(["claude", "--version"]), "need": True,
         "why": "ต้อง login ด้วยบัญชีของคุณเองก่อนใช้", "how": "irm https://claude.ai/install.ps1 | iex"},
        {"name": "Git", "found": version(["git", "--version"]), "need": False,
         "why": "เก็บประวัติโปรแกรมและรับรุ่นใหม่", "how": "winget install --source winget Git.Git"},
        {"name": "Windows Terminal", "found": "มี" if shutil.which("wt") else "", "need": False,
         "why": "ใช้เฉพาะตัวเลือกเปิดหลายช่อง", "how": "winget install --source winget Microsoft.WindowsTerminal"},
    ]


def browse(path: str) -> dict:
    if not path:
        return {"ok": True, "path": "", "up": None,
                "dirs": ["%s:\\" % c for c in string.ascii_uppercase if os.path.isdir("%s:\\" % c)]}
    p = Path(path)
    try:
        if not p.is_absolute():
            raise OSError("ไม่พบโฟลเดอร์นี้")
        dirs = sorted((d.name for d in os.scandir(p) if not d.name.startswith((".", "$")) and d.is_dir()), key=str.casefold)
    except OSError as e:
        return {"ok": False, "error": "เปิดโฟลเดอร์ไม่ได้: %s" % (e.strerror or e)}
    return {"ok": True, "path": str(p), "up": "" if p.parent == p else str(p.parent), "dirs": dirs}


# ------------------------------------------------------------------ choices

def read_json(p: Path) -> dict:
    try:
        return json.loads(p.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}


def write_json(p: Path, d: dict):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, p)


def previous(home: Path) -> dict:
    """What this folder was installed with; {} for a new one."""
    d = read_json(home / "install.json")
    if not d.get("at"):
        return {}
    cfg = read_json(home / "Launcher" / "launcher.config.json")
    return {"components": d.get("components", []), "commands": d.get("commands", []), "skills": d.get("skills", []),
            "roots": [r["path"] for r in cfg.get("roots", [])], "guard": bool((cfg.get("delete") or {}).get("hash")),
            "version": d.get("version", "")}


def norm(word: str) -> str:
    return unicodedata.normalize("NFC", word).casefold()


def inside(a: Path, b: Path) -> bool:
    a, b = str(a).casefold().rstrip("\\/"), str(b).casefold().rstrip("\\/")
    return a == b or a.startswith(b + os.sep)


def problems(a: dict) -> str:
    """'' when the answers can be installed."""
    home = Path(str(a.get("home") or ""))
    if not str(a.get("home") or "").strip() or not home.is_absolute():
        return "เลือกโฟลเดอร์ติดตั้งก่อน"
    if not Path(home.anchor).is_dir():
        return "ไม่มีไดรฟ์ %s" % home.anchor
    if inside(home, Path(os.environ.get("SystemRoot") or r"C:\Windows")) or home == Path(home.anchor):
        return "ติดตั้งในโฟลเดอร์นี้ไม่ได้ เลือกโฟลเดอร์ย่อย"
    if home.is_dir() and any(home.iterdir()) and not (home / "install.json").is_file() and home.resolve() != SOURCE:
        return "โฟลเดอร์ติดตั้งมีไฟล์อื่นอยู่แล้ว เลือกโฟลเดอร์ว่างหรือโฟลเดอร์ใหม่"
    paths = [Path(str(p)) for p in a.get("roots") or []]
    if not paths:
        return "เลือกโฟลเดอร์โปรเจกต์อย่างน้อย 1 ที่"
    for i, p in enumerate(paths):
        if not p.is_absolute() or not p.is_dir():
            return "ไม่พบโฟลเดอร์โปรเจกต์: %s" % p
        if inside(p, home):
            return "โฟลเดอร์โปรเจกต์ต้องไม่อยู่ในโฟลเดอร์ติดตั้ง: %s" % p
        for q in paths[:i]:
            if inside(p, q) or inside(q, p):
                return "โฟลเดอร์โปรเจกต์ซ้อนกัน: %s กับ %s" % (q, p)
    word = str(a.get("word") or "").strip()
    if a.get("guard") and not word and not previous(home).get("guard"):
        return "ตั้งคำยืนยันการลบ หรือปิดตัวกันลบ"
    if word and len(norm(word)) < 4:
        return "คำยืนยันการลบต้องยาวอย่างน้อย 4 ตัวอักษร"
    missing = [c["name"] for c in checks() if c["need"] and not c["found"]]
    if missing:
        return "ต้องลงก่อน: " + ", ".join(missing)
    return ""


# ------------------------------------------------------------------ install

def step(text: str):
    job["steps"].append(text)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def copy_source(home: Path) -> tuple:
    """Puts this version in place. A program file the user changed goes to backup/ first: (how many, that folder)."""
    if home.resolve() == SOURCE:
        return 0, ""
    was, now, kept = read_json(home / "install.json").get("source", {}), {}, 0
    safe = home / "backup" / time.strftime("source-%Y%m%d-%H%M%S")
    files = [f for part in PARTS for f in (SOURCE / part).rglob("*") if "__pycache__" not in f.parts and f.name not in KEEP]
    for f in files + [f for f in SOURCE.iterdir() if f.name != "install.json"]:
        if not f.is_file():
            continue
        rel, data = f.relative_to(SOURCE).as_posix(), f.read_bytes()
        to, now[rel] = home / rel, digest(data)
        old = to.read_bytes() if to.is_file() else None
        if old == data:
            continue
        if old is not None and digest(old) != was.get(rel):
            (safe / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(to, safe / rel)
            kept += 1
        to.parent.mkdir(parents=True, exist_ok=True)
        to.write_bytes(data)
    write_json(home / "install.json", dict(read_json(home / "install.json"), source=now))
    return kept, str(safe)


def run(cmd: list, what: str):
    p = subprocess.run(cmd, capture_output=True, timeout=900, creationflags=NO_WINDOW)
    if p.returncode:
        raise RuntimeError("%s ไม่สำเร็จ: %s" % (what, (p.stderr or p.stdout).decode("utf-8", "replace").strip()[-400:]))


def python_env(home: Path) -> Path:
    py = home / ".venv" / "Scripts" / "python.exe"
    if not py.is_file():
        run([sys.executable, "-m", "venv", str(home / ".venv")], "สร้างสภาพแวดล้อม Python")
    run([str(py), "-m", "pip", "install", "--disable-pip-version-check", "-q", "-r", str(home / "requirements.txt")],
        "ลงส่วนประกอบ Python")
    return py


def fill(text: str, home: Path, py: Path) -> str:
    return text.replace("{{HOME}}", str(home)).replace("{{PY}}", '"%s"' % py)


def settings(home: Path, py: Path, on: set, guard: bool) -> dict:
    def hook(script: str, args: str = "", timeout: int = 15) -> dict:
        # program + args, not one line for a shell: a PC without Git has no bash, and PowerShell reads a quoted path as text
        return {"type": "command", "command": py.as_posix(), "args": [(home / script).as_posix()] + args.split(), "timeout": timeout}
    ask = "Launcher/webterm_ask_hook.py"
    h = {"PreToolUse": [{"matcher": "AskUserQuestion|ExitPlanMode", "hooks": [hook(ask, "--wait", 43200)]}],
         "PostToolUse": [{"matcher": "AskUserQuestion|ExitPlanMode", "hooks": [hook(ask, timeout=5)]}],
         "Notification": [{"hooks": [hook(ask, timeout=5)]}], "SessionStart": [], "UserPromptSubmit": [], "Stop": []}
    if "checklist" in on:
        h["SessionStart"].append({"hooks": [hook("tools/worklog.py", "hook --event session-start", 30)]})
        h["Stop"].append({"hooks": [hook("tools/worklog.py", "hook --event stop", 30)]})
    if "continue" in on:
        h["SessionStart"].append({"matcher": "startup|resume|clear|compact",
                                  "hooks": [hook("tools/autohandoff.py", "hook --event session-start", 30)]})
        if "skillask" not in on:                 # else skill_gate.py calls it, after the user said yes
            h["UserPromptSubmit"].append({"hooks": [hook("tools/autohandoff.py", "hook --event prompt", 30)]})
    if "skillask" in on:                         # the popup itself gives up after 840 s
        h["PreToolUse"].append({"matcher": "Skill|Read", "hooks": [hook("tools/skill_gate.py", timeout=900)]})
        h["UserPromptSubmit"].append({"hooks": [hook("tools/skill_gate.py", timeout=900)]})      # typed x commands
    if "super" in on:
        gate = "tools/super_gate_hook.py"
        h["SessionStart"].append({"matcher": "startup|resume|clear|compact|fork",
                                  "hooks": [hook(gate, "" if "superdefault" in on else "--typed", 20)]})
        h["UserPromptSubmit"].append({"hooks": [hook(gate, timeout=20)]})
        h["PreToolUse"].append({"matcher": "Write|Edit|NotebookEdit|Bash|PowerShell|Skill", "hooks": [hook(gate, timeout=20)]})
        h["SubagentStart"] = [{"matcher": "super-pm|super-business|super-infra|super-km", "hooks": [hook(gate, timeout=20)]}]
    if guard:
        h["UserPromptSubmit"].append({"hooks": [hook("tools/delete_guard.py", "--stage prompt")]})
        h["PreToolUse"].append({"matcher": "Bash|PowerShell", "hooks": [hook("tools/delete_guard.py", "--stage pre")]})
    return {"hooks": {k: v for k, v in h.items() if v},
            "statusLine": {"type": "command", "command": 'pwsh -NoProfile -File "%s"' % (home / "kit" / "statusline.ps1").as_posix()}}


def make_kit(home: Path, py: Path, on: set, commands: list, skills: set, guard: bool) -> int:
    """kit/ from kit-src/ and library/ with the chosen parts. Files the user added to the old kit come along."""
    src, new, old = home / "kit-src", home / ("kit-new-%d" % time.time()), home / "kit"
    made = []
    mine_dir = home / "state" / "skill-edits" / "mine"          # versions the user wrote on the page "Skill ทั้งหมด"

    def own(rel: str, text: str) -> str:
        return (mine_dir / rel).read_text(encoding="utf-8") if (mine_dir / rel).is_file() else text

    def put(rel: str, text: str):
        p, text = new / rel, own(rel, text)
        p.parent.mkdir(parents=True, exist_ok=True)
        # Windows PowerShell 5.1 needs the BOM to read a script as UTF-8
        p.write_text(text, encoding="utf-8-sig" if p.suffix == ".ps1" else "utf-8")
        made.append(rel)

    for f in ("claude.ps1", "statusline.ps1"):
        put(f, (src / f).read_text(encoding="utf-8-sig"))
    want = {"worklog", "ports", "servicescripts"} | ({"xcmd"} if commands else set()) | ({"autohandoff"} if "continue" in on else set()) \
        | ({"testplan", "tableux"} if "goodskills" in on else set()) | ({"skill-library"} if skills else set())
    for name in sorted(want):
        put(".claude/skills/%s/SKILL.md" % name, fill((src / "skills" / name / "SKILL.md").read_text(encoding="utf-8"), home, py))
    if "team" in on:
        for f in (src / "agents").glob("*.md"):
            put(".claude/agents/" + f.name, fill(f.read_text(encoding="utf-8"), home, py))
        if "teamdefault" in on:
            put("team.on", "every claude of the Launcher starts as the team lead\n")
    if "super" in on:
        for f in (src / "super").glob("super-*.md"):
            put(".claude/agents/" + f.name, fill(f.read_text(encoding="utf-8"), home, py))
        # the hook reads the rules here; the typed command holds the same text
        (home / "tools" / "super" / "flow.md").write_text(fill((src / "super" / "flow.md").read_text(encoding="utf-8"), home, py), encoding="utf-8")
    reg, count, names = [], 0, []
    for g in MANIFEST["groups"]:
        n = 0
        for s in g["skills"]:
            if s["id"] in skills:
                put("library/" + s["file"], (home / "library" / s["file"]).read_text(encoding="utf-8"))
                desc = re.search(r"^description: *(.*)$", own("library/" + s["file"], ""), re.M)
                reg.append("%s | %s | %s | %s" % (s["file"], desc.group(1).strip().strip('"')[:300].replace("|", "/") if desc else s["desc"],
                                                  " ".join(s["th"]), " ".join(s["en"])))
                n += 1
        if n:
            names.append("- %s (%s): %d" % (g["name"], g["id"], n))
        count += n
    if count:
        put("library/REGISTRY.md", "# path | description | Thai terms | English terms\n" + "\n".join(reg) + "\n")
        put("library/GROUPS.md", "# Skill groups installed\n" + "\n".join(names) + "\n")
    put("settings.json", json.dumps(settings(home, py, on, guard), ensure_ascii=False, indent=1))

    # x commands: x.py writes the command files, so /xedit and the installer produce the same thing
    book = home / "tools" / "x" / "registry.json"
    ours = {c["id"] for c in MANIFEST["commands"]}
    mine = {k: v for k, v in read_json(book).items() if k not in ours}          # commands the user made
    for c in MANIFEST["commands"]:
        if c["id"] in commands:
            mine[c["id"]] = {k: fill(v, home, py) if isinstance(v, str) else v for k, v in c.items() if k != "id"}
            text = read_json(mine_dir / "commands.json").get(c["id"])                # saved in the approval window
            if text:
                mine[c["id"]]["claude"] = text
    write_json(book, mine)

    known = set(read_json(home / "install.json").get("kit_files", []))
    generated = {".claude/commands/%s.md" % n for n in ours | set(mine)}
    if old.is_dir():
        for f in old.rglob("*"):
            rel = f.relative_to(old).as_posix()
            if f.is_file() and rel not in known and rel not in generated and not (new / rel).exists():
                (new / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(f, new / rel)
        (home / "backup").mkdir(exist_ok=True)
        os.replace(old, home / "backup" / time.strftime("kit-%Y%m%d-%H%M%S"))
    os.replace(new, old)
    run([str(py), str(home / "tools" / "x" / "x.py"), "sync"], "สร้างคำสั่ง x")
    write_json(home / "install.json", dict(read_json(home / "install.json"), kit_files=sorted(made)))
    return count


def shortcut(home: Path):
    # paths go through the environment: a quote or $ in a folder name must not become PowerShell code
    script = ("$d=[Environment]::GetFolderPath('Programs'); $s=(New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $d 'Launcher.lnk'));"
              "$s.TargetPath='wscript.exe'; $s.Arguments='\"'+$env:LAUNCHER_VBS+'\"'; $s.WorkingDirectory=$env:LAUNCHER_DIR;"
              "$s.IconLocation=$env:LAUNCHER_ICO; $s.Save()")
    d = home / "Launcher"
    env = dict(os.environ, LAUNCHER_VBS=str(d / "docs" / "open.vbs"), LAUNCHER_DIR=str(d), LAUNCHER_ICO=str(d / "docs" / "launcher.ico"))
    subprocess.run(["pwsh", "-NoProfile", "-NonInteractive", "-Command", script], env=env, capture_output=True, timeout=60,
                   creationflags=NO_WINDOW, check=True)


def config(home: Path, py: Path, a: dict):
    p = home / "Launcher" / "launcher.config.json"
    cfg = read_json(p)
    old = {str(Path(r["path"])).casefold(): r for r in cfg.get("roots", [])}
    rows, names = [], set()
    for path in a["roots"]:
        path = Path(path).resolve()
        r = old.get(str(path).casefold())
        name = r["name"] if r else re.sub(r'[:/\\<>"|?*]+', "", path.name) or "Drive " + path.drive[:1]
        base, n = name, 2
        while name.casefold() in names:
            name, n = "%s %d" % (base, n), n + 1
        names.add(name.casefold())
        rows.append({"name": name, "path": path.as_posix(), "on": r.get("on", True) if r else True, "bare": bool(r and r.get("bare"))})
    if not cfg.get("roots"):
        rows[0]["bare"] = True              # its programs keep short names; never moves to another folder later
    main = cfg.get("main") if cfg.get("main") in [r["name"] for r in rows if r["on"]] else next((r["name"] for r in rows if r["on"]), None)
    if main is None:
        rows[0]["on"], main = True, rows[0]["name"]
    cfg.update(edition="share", roots=rows, main=main, claude=str(home / "kit" / "claude.ps1"))
    word = str(a.get("word") or "").strip()
    if not a.get("guard"):
        cfg["delete"] = {}
    elif word:
        salt = secrets.token_hex(16)
        cfg["delete"] = {"len": len(norm(word)), "salt": salt, "hash": hashlib.sha256((salt + norm(word)).encode("utf-8")).hexdigest()}
    write_json(p, cfg)
    env = home / "Launcher" / ".env"
    if not env.is_file():                   # same list as every program made with the Launcher
        out = subprocess.run([str(py), str(home / "tools" / "port_registry.py"), "claim", "--project", "Launcher"],
                             capture_output=True, timeout=120, creationflags=NO_WINDOW).stdout.decode("utf-8", "replace")
        m = re.search(r"claimed: (\d+)=Web", out)
        if not m:
            raise RuntimeError("หาพอร์ตว่างไม่ได้")
        env.write_text("# the only place with the Launcher's port\nLAUNCHER_PORT=%s\n" % m.group(1), encoding="utf-8")


def install(a: dict):
    try:
        home = Path(a["home"])
        job["home"] = str(home)
        home.mkdir(parents=True, exist_ok=True)
        home = home.resolve()
        need = {c["id"] for c in MANIFEST["components"] if c.get("need")}
        on = need | {c["id"] for c in MANIFEST["components"] if c["id"] in set(a.get("components") or [])}
        on -= {c["id"] for c in MANIFEST["components"] if c.get("parent") and c["parent"] not in on}
        tied = {c: comp["id"] for comp in MANIFEST["components"] for c in comp.get("commands", [])}
        picked, skills = set(a.get("commands") or []), set(a.get("skills") or [])
        commands = [c["id"] for c in MANIFEST["commands"] if (tied[c["id"]] in on if c["id"] in tied else c["id"] in picked)]
        # written first: a run that stops halfway can be repeated in the same folder
        write_json(home / "install.json", dict(read_json(home / "install.json"), version=MANIFEST["version"]))
        step("คัดลอกโปรแกรม")
        kept, safe = copy_source(home)
        if kept:
            step("ไฟล์โปรแกรมที่คุณแก้เองถูกแทนด้วยรุ่นนี้ ตัวเดิมเก็บไว้แล้ว %d ไฟล์: %s" % (kept, safe))
        step("เตรียม Python (ครั้งแรกใช้เวลาสักครู่)")
        py = python_env(home)
        step("บันทึกโฟลเดอร์โปรเจกต์และการลบ")
        config(home, py, a)
        step("ติดตั้ง skill และคำสั่ง x")
        n = make_kit(home, py, on, commands, skills, bool(a.get("guard")))
        write_json(home / "install.json", dict(read_json(home / "install.json"), at=time.strftime("%Y-%m-%d %H:%M"),
                                               components=sorted(on), commands=commands, skills=sorted(skills)))
        if "shortcut" in on:
            step("สร้างทางลัดใน Start Menu")
            shortcut(home)
        step("เสร็จแล้ว · skill %d · คำสั่ง x %d" % (n, len(commands)))
        job["ok"] = True
    except Exception as e:                       # noqa: BLE001 - shown on the page
        job["error"] = "%s" % (e if isinstance(e, RuntimeError) else "%s: %s" % (type(e).__name__, e))
    job["done"] = True


# ------------------------------------------------------------------ the page

class Page(BaseHTTPRequestHandler):
    start_home = ""

    def log_message(self, *a):
        pass

    def reply(self, body: bytes, ctype: str = "application/json; charset=utf-8", code: int = 200):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(body)

    def json(self, d, code: int = 200):
        self.reply(json.dumps(d, ensure_ascii=False).encode("utf-8"), code=code)

    def allowed(self) -> bool:
        """This page only: loopback Host, the one-time key, and our own Origin when the browser sends one."""
        host = "127.0.0.1:%d" % self.server.server_address[1]
        key = self.headers.get("X-Key") or parse_qs(urlparse(self.path).query).get("key", [""])[0]
        ok = self.headers.get("Host") == host and self.headers.get("Origin") in (None, "http://" + host) \
            and secrets.compare_digest(key.encode(), KEY.encode())
        if not ok:
            self.json({"ok": False, "error": "forbidden"}, 403)
        return ok

    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ("/i18n.js", "/en.js"):                   # the same texts and language button as Launcher; no key: nothing private
            self.reply((SOURCE / "Launcher" / "web" / u.path[1:]).read_bytes(), "text/javascript; charset=utf-8")
            return
        if u.path == "/":                                      # the empty page; everything it shows or does needs the key
            self.reply((HERE / "wizard.html").read_bytes(), "text/html; charset=utf-8")
            return
        if not self.allowed():
            return
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path == "/api/start":
            home = self.start_home or str(Path.home() / "Launcher")
            self.json({"ok": True, "manifest": MANIFEST, "checks": checks(), "home": home, "previous": previous(Path(home)),
                       "fixed": bool(self.start_home)})
        elif u.path == "/api/previous":
            self.json({"ok": True, "previous": previous(Path(q.get("home", "")))})
        elif u.path == "/api/browse":
            self.json(browse(q.get("path", "")))
        elif u.path == "/api/job":
            self.json(dict(job, ok=True, good=job["ok"]))
        else:
            self.json({"ok": False, "error": "not found"}, 404)

    def do_POST(self):
        if not self.allowed():
            return
        try:
            d = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 1 << 20)) or b"{}")
        except ValueError:
            d = {}
        path = urlparse(self.path).path
        if path == "/api/check":
            self.json({"ok": True, "problem": problems(d)})
        elif path == "/api/mkdir":
            p = Path(str(d.get("path") or ""))
            try:
                if not p.is_absolute():
                    raise OSError("ที่อยู่ไม่ถูกต้อง")
                p.mkdir(parents=True, exist_ok=True)
                self.json({"ok": True, "path": str(p)})
            except OSError as e:
                self.json({"ok": False, "error": "สร้างโฟลเดอร์ไม่ได้: %s" % (e.strerror or e)})
        elif path == "/api/install":
            err = "กำลังติดตั้งอยู่" if job["steps"] and not job["done"] else problems(d)
            if not err:
                job.update(steps=["เริ่ม"], done=False, ok=False, error="")
                threading.Thread(target=install, args=(d,), daemon=True).start()
            self.json({"ok": not err, "error": err})
        elif path == "/api/open" and job["ok"]:
            home = Path(job["home"])
            subprocess.Popen(["pwsh", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(home / "Launcher" / "docs" / "open.ps1")],
                             creationflags=NO_WINDOW, cwd=str(home))
            self.json({"ok": True})
            threading.Timer(2, self.server.shutdown).start()
        elif path == "/api/close":
            self.json({"ok": True})
            threading.Timer(0.5, self.server.shutdown).start()
        else:
            self.json({"ok": False, "error": "not found"}, 404)


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        if s:
            s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--home", default="")
    ap.add_argument("--answers", help="JSON file: home, roots, components, commands, skills, guard, word")
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args()
    if a.answers:
        d = read_json(Path(a.answers))
        err = problems(d)
        if not err:
            install(d)
        print("\n".join(job["steps"]))
        if err or job["error"]:
            print("ไม่สำเร็จ: " + (err or job["error"]))
            return 1
        return 0
    Page.start_home = a.home
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Page)
    srv.daemon_threads = True
    url = "http://127.0.0.1:%d/?key=%s" % (srv.server_address[1], KEY)
    print("เปิดหน้าติดตั้ง: " + url, flush=True)
    if not a.no_browser:
        webbrowser.open(url)
    srv.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
