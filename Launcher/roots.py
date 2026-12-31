"""Project folders of the Launcher (☰ เมนู -> โฟลเดอร์โปรเจกต์): several, each switched on or off at any time.

launcher.config.json next to this file (git-ignored; the share edition's installer writes it):
    {"roots": [{"name": "Work", "path": "D:/Work", "on": true, "bare": true}, ...], "main": "Work"}
No file = the one folder above the Launcher, as always.

A program's key is its path below its folder ("app/web"). Only the first folder ("bare") keeps that form, so
the keys already saved in tabs, logs and checklists stay valid; the others are "Name:app/web" - Windows does not
allow ":" in a folder name, so two folders can never produce the same key. Removing a folder from the list only
edits this file, never the disk.
"""
import json
import os
import re
import shutil
import string
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG = HERE / "launcher.config.json"
_lock = threading.RLock()


def config() -> dict:
    try:
        d = json.loads(CONFIG.read_text(encoding="utf-8-sig"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def save(cfg: dict):
    tmp = CONFIG.with_suffix(".tmp")
    tmp.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, CONFIG)


def shared() -> bool:
    """The edition given to other people: no company functions."""
    return config().get("edition") == "share"


def claude_script() -> str:
    """Share edition: the script that starts claude with the installed skills, x commands and hooks (kit folder),
    leaving the user's own ~/.claude as it is. '' = plain claude."""
    p = config().get("claude")
    return str(p) if p and Path(p).is_file() else ""


def claude_on_path():
    """Claude Code's own installer leaves its folder out of PATH; tabs, the terminal button and autohandoff start "claude"."""
    own = Path.home() / ".local" / "bin"
    if (own / "claude.exe").is_file() and not shutil.which("claude"):
        os.environ["PATH"] = os.environ.get("PATH", "") + os.pathsep + str(own)


def everything() -> list:
    """Every folder in the list, on or off: [{name, path: Path, on, bare, main}]."""
    cfg = config()
    rows = [r for r in cfg.get("roots") or [] if isinstance(r, dict) and r.get("name") and r.get("path")]
    if not rows:
        rows = [{"name": HERE.parent.name, "path": str(HERE.parent), "on": True, "bare": True}]
    names = [r["name"] for r in rows]
    main = cfg.get("main") if cfg.get("main") in names else names[0]
    return [{"name": r["name"], "path": Path(r["path"]), "on": bool(r.get("on", True)), "bare": bool(r.get("bare")),
             "main": r["name"] == main} for r in rows]


def active() -> list:
    return [r for r in everything() if r["on"]]


def main_path() -> Path:
    """Where "+ ใหม่" creates programs."""
    return next(r["path"] for r in everything() if r["main"])


def key(root: dict, rel: str) -> str:
    return rel if root["bare"] else root["name"] + ":" + rel


def holds(path) -> bool:
    """Is this path inside (not equal to) one of the folders switched on?"""
    p = Path(path)
    return any(r["path"] in p.parents for r in active())


def _inside(a: Path, b: Path) -> bool:
    a, b = str(a).casefold().rstrip("\\/"), str(b).casefold().rstrip("\\/")
    return a == b or a.startswith(b + os.sep)


def change(op: str, name: str = "", path: str = "", busy=()) -> str:
    """add / on / off / main / forget. '' = done, else why not. busy = keys of the tabs that are open."""
    with _lock:
        cfg, rows = config(), everything()
        cur = next((r for r in rows if r["name"] == name), None)
        if op == "add":
            p = Path(path.strip().strip('"'))
            if not path.strip() or not p.is_absolute() or not p.is_dir():
                return "ไม่พบโฟลเดอร์นี้"
            p = p.resolve()
            for r in rows:
                if _inside(p, r["path"]) or _inside(r["path"], p):
                    return "ซ้อนกับโฟลเดอร์ที่มีอยู่แล้ว: %s" % r["path"]
            base = re.sub(r'[:/\\<>"|?*]+', "", p.name) or "Drive " + p.drive[:1]
            taken, new, n = {r["name"].casefold() for r in rows}, base, 2
            while new.casefold() in taken:
                new, n = "%s %d" % (base, n), n + 1
            rows.append({"name": new, "path": p, "on": True, "bare": False, "main": False})
        elif cur is None:
            return "ไม่มีโฟลเดอร์นี้ในรายการ"
        elif op == "main":
            if not cur["on"]:
                return "เปิดใช้โฟลเดอร์นี้ก่อน"
            for r in rows:
                r["main"] = r is cur
        elif op == "on":
            cur["on"] = True
        elif op in ("off", "forget"):
            if cur["main"]:
                return "โฟลเดอร์หลักปิดไม่ได้ ตั้งโฟลเดอร์อื่นเป็นหลักก่อน"
            mine = [k for k in busy if (":" not in k) == cur["bare"] and (cur["bare"] or k.startswith(name + ":"))]
            if mine:
                return "ยังเปิด tab อยู่: %s — ปิด tab ก่อน" % ", ".join(mine)
            if op == "off":
                cur["on"] = False
            else:
                rows = [r for r in rows if r is not cur]
        else:
            return "ไม่รู้จักคำสั่งนี้"
        cfg["roots"] = [{"name": r["name"], "path": r["path"].as_posix(), "on": r["on"], "bare": r["bare"]} for r in rows]
        cfg["main"] = next(r["name"] for r in rows if r["main"])
        save(cfg)
        return ""


def state() -> list:
    return [{"name": r["name"], "path": str(r["path"]), "on": r["on"], "main": r["main"], "exists": r["path"].is_dir()}
            for r in everything()]


def browse(path: str) -> dict:
    """Folder names for the picker in the page: the drives when path is empty."""
    if not path:
        drives = ["%s:\\" % c for c in string.ascii_uppercase if os.path.isdir("%s:\\" % c)]
        return {"ok": True, "path": "", "up": None, "dirs": drives}
    p = Path(path)
    if not p.is_absolute():
        return {"ok": False, "error": "ไม่พบโฟลเดอร์นี้"}
    try:
        dirs = sorted((d.name for d in os.scandir(p) if not d.name.startswith((".", "$")) and d.is_dir()), key=str.casefold)
    except OSError as e:
        return {"ok": False, "error": "เปิดโฟลเดอร์ไม่ได้: %s" % (e.strerror or e)}
    return {"ok": True, "path": str(p), "up": "" if p.parent == p else str(p.parent), "dirs": dirs}
