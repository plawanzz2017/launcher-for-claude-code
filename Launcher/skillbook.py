"""Every skill claude can use, for the page "Skill ทั้งหมด" in the menu: read, search, edit, put back (user, 2026-12-29).

Share edition: the installed kit (kit/.claude/skills, kit/.claude/agents, kit/library). A changed text is also kept in
state/skill-edits, where the installer finds it, so a reinstall or an update keeps the user's version.
This PC: ~/.claude/skills and the library of the skill catalog. Every save keeps the old text; nothing is removed.
"""
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
from pathlib import Path

import roots

HERE = Path(__file__).resolve().parent
MAX = 300_000
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
_lock = threading.Lock()
MAIN, TEAM = "ใช้ประจำ", "ทีม Agent"


class SkillError(Exception):
    """Shown on the page as it is."""


def _home() -> Path:
    return HERE.parent


def _library_root() -> Path:
    return _home() / "kit" / "library" if roots.shared() else _home() / "skill" / "subskills"


def _edits() -> Path:
    """Backups on this PC; in the share edition also the user's own versions."""
    if roots.shared():
        return _home() / "state" / "skill-edits"
    return Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "Launcher" / "skill-edits"


def front(text: str) -> dict:
    """The frontmatter fields this page and the registry need."""
    m = re.match(r"---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.S)
    out = {}
    for line in (m.group(1).splitlines() if m else []):
        k, sep, v = line.partition(":")
        if sep and re.fullmatch(r"[\w-]+", k):
            v = v.strip()
            out[k] = v[1:-1] if len(v) > 1 and v[0] == v[-1] and v[0] in "\"'" else v
    if out.get("description") in (">", "|", ">-", "|-", ">+", "|+"):          # text on the lines below
        out["description"] = " ".join(x.strip() for x in re.search(r"^description:.*\n((?:[ \t]+.*\n?)+)", m.group(1), re.M).group(1).splitlines()) \
            if re.search(r"^description:.*\n[ \t]+\S", m.group(1), re.M) else ""
    return out


def _books() -> dict:
    """id -> {name, group, desc, path}. The id is a key of this list, never a path from the page."""
    out = {}

    def add(kind, name, group, path, desc=None):
        if path.is_file():
            f = front(path.read_text(encoding="utf-8", errors="replace"))
            desc = f.get("description", "") if desc is None else desc
            words = " ".join(re.findall(r'"([^"]+)"', f.get("keywords_th", "") + f.get("keywords_en", "")))
            out["%s:%s" % (kind, name)] = {"id": "%s:%s" % (kind, name), "name": name, "group": group, "desc": desc[:400],
                                            "words": words, "path": path}

    base = _home() / "kit" / ".claude" if roots.shared() else Path.home() / ".claude"
    for d in sorted((base / "skills").glob("*/SKILL.md")):
        add("main", d.parent.name, MAIN, d)
    for f in sorted((base / "agents").glob("*.md")):
        add("agent", f.stem, TEAM, f)
    if roots.shared():
        try:
            man = json.loads((_home() / "setup" / "manifest.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            man = {}
        known = {s["file"]: g["name"] for g in man.get("groups", []) for s in g["skills"]}
        for f in sorted(_library_root().glob("*/*.md")):
            add("lib", f.stem, known.get(f.relative_to(_library_root()).as_posix(), f.parent.name), f)
        return out
    try:
        cat = json.loads((_home() / "skill" / "catalog" / "catalog.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return out

    def walk(g, top):
        for m in g.get("members", []):
            if m.get("kind") == "subskill" and m.get("p"):
                p = Path(m["p"])
                p = next((q for q in (p, _home() / "skill" / p, _library_root() / p) if q.is_file()), None)
                if p:
                    add("lib", m["n"], top, p, (m.get("d") or "").strip())
        for c in g.get("children", []):
            walk(c, top)
    for g in cat.get("groups", []):
        walk(g, g.get("th") or g["id"])
    return out


def _find(sid: str) -> dict:
    b = _books().get(sid)
    if not b:
        raise SkillError("ไม่พบ skill นี้")
    return b


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _text(p: Path) -> str:
    with open(p, encoding="utf-8", newline="") as f:
        return f.read().replace("\r\n", "\n")


def _first(sid: str) -> Path:
    return _edits() / "original" / (re.sub(r"[^\w.-]+", "_", sid) + ".md")


def _locked(text: str) -> str:
    m = re.search(r"<!-- generated from (.{1,120}?)(?: by .*?)?-->", text)
    return "ไฟล์นี้ถูกสร้างจาก %s ต้องแก้ที่ต้นทาง" % m.group(1).strip() if m else ""


def listing() -> list:
    return [{k: b[k] for k in ("id", "name", "group", "desc", "words")} | {"changed": _changed(b)} for b in _books().values()]


def _changed(b: dict) -> bool:
    f = _first(b["id"])
    return f.is_file() and _text(f) != _text(b["path"])


def read(sid: str) -> dict:
    b = _find(sid)
    t = _text(b["path"])
    return {"id": sid, "name": b["name"], "text": t, "hash": digest(t), "path": str(b["path"]), "locked": _locked(t), "changed": _changed(b)}


def problems(old: str, new: str) -> str:
    if len(new) > MAX:
        return "ยาวเกินไป"
    was, now = front(old), front(new)
    if was and not now:
        return "ส่วนหัวระหว่างเส้น --- หายไปหรือไม่ครบ"
    if was.get("name") != now.get("name"):
        return "ห้ามเปลี่ยนชื่อในบรรทัด name เพราะคำสั่งอื่นเรียกด้วยชื่อนี้"
    if was.get("description") and not now.get("description"):
        return "ต้องมี description เพราะ Claude ใช้เลือกว่าจะหยิบ skill ไหน"
    return ""


def _write(p: Path, text: str):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name("%s.%d.tmp" % (p.name, os.getpid()))
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, p)


def save(sid: str, text: str, base: str) -> dict:
    with _lock:
        b = _find(sid)
        old, new = _text(b["path"]), text.replace("\r\n", "\n")
        if digest(old) != base:
            raise SkillError("ไฟล์ถูกแก้จากที่อื่นหลังจากเปิดหน้านี้ เปิดใหม่ก่อนแล้วแก้อีกครั้ง")
        bad = _locked(old) or problems(old, new)
        if bad:
            raise SkillError(bad)
        if new != old:
            now = datetime.datetime.now()
            _write(_edits() / "backup" / now.strftime("%Y-%m-%d") / (now.strftime("%H%M%S-%f-") + _first(sid).name), old)
            if not _first(sid).is_file():
                _write(_first(sid), old)
            _write(b["path"], new)
            _follow(b, new)
        return read(sid)


def reset(sid: str, base: str) -> dict:
    f = _first(sid)
    if not f.is_file():
        raise SkillError("skill นี้ยังไม่เคยถูกแก้")
    return save(sid, _text(f), base)


def _follow(b: dict, text: str):
    """What has to know about the change: the installer (share edition) and the list claude searches."""
    if roots.shared():
        rel = b["path"].relative_to(_home() / "kit").as_posix()
        _write(_edits() / "mine" / rel, text)
        reg = _library_root() / "REGISTRY.md"
        if b["id"].startswith("lib:") and reg.is_file():
            head = rel.removeprefix("library/") + " |"
            _write(reg, "\n".join(registry_line(rel.removeprefix("library/"), text) if x.startswith(head) else x for x in _text(reg).split("\n")))
    elif b["id"].startswith("lib:") and (_library_root() / "build.py").is_file():
        subprocess.run([sys.executable, str(_library_root() / "build.py"), "registry"], capture_output=True, timeout=60, creationflags=NO_WINDOW)


def registry_line(rel: str, text: str) -> str:
    f = front(text)
    words = [" ".join(re.findall(r'"([^"]+)"', f.get(k, ""))) for k in ("keywords_th", "keywords_en")]
    return "%s | %s | %s | %s" % (rel, f.get("description", "")[:300].replace("|", "/"), *words)
