# -*- coding: utf-8 -*-
r"""Launcher tab "ตั้งค่า Harness": view and edit the Claude Code harness config (user 2026-11-19).

Only files on the allow-list below can be read or written - the browser never sends a path,
only an item id. Every save: validate -> conflict check (hash of what the editor loaded) ->
backup to Harness\docs\config-backups\<date>\ -> atomic write -> follow-up (x.py sync for
the x registry, gen_harness_map.py). Nothing is ever deleted; there is no delete endpoint.

Secrets: JSON keys that look like credentials (token, secret, password, api key, webhook) are
sent to the browser as MASK and put back from the file on save, so a token never leaves the PC
through this page.

Wired in launcher.py: GET /api/harness/items, GET /api/harness/file?id=, POST /api/harness/diff,
POST /api/harness/save, POST /api/harness/profile. POSTs need the X-Harness-Token header (handed
out by /api/harness/items, same-origin only) and a loopback Host/Origin.

Tests: python -m pytest Launcher\tests\test_harness_config.py
"""

from __future__ import annotations

import datetime
import difflib
import hashlib
import json
import os
import re
import secrets
import subprocess
import sys
from pathlib import Path

HOME = Path(os.environ.get("USERPROFILE") or Path.home())
CLAUDE = HOME / ".claude"
WORKSPACE = Path(__file__).resolve().parent.parent
TOOLS = WORKSPACE / "tools"
HARNESS = WORKSPACE / "Harness"
MEMORY = CLAUDE / "projects" / "D--Projects" / "memory"
BACKUPS = HARNESS / "docs" / "config-backups"

MASK = "•••• (เก็บค่าเดิม)"
SECRET_KEY = re.compile(r"(token(?!s)|secret|passw|api[_-]?key|webhook|bearer|cookie)", re.I)
CAP_LINES = 80
TOKEN = secrets.token_urlsafe(24)          # per Launcher process
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class ConfigError(Exception):
    pass


# --------------------------------------------------------------------------- allow-list

def items() -> list:
    """Every editable / viewable item: {id, group, title, path, kind, readonly}."""
    out = [
        _it("settings", "Settings & Hooks", "settings.json (hooks, permissions, env)", CLAUDE / "settings.json", "settings"),
        _it("claude-global", "กฎ CLAUDE.md", "Global ~\\.claude\\CLAUDE.md", CLAUDE / "CLAUDE.md", "md"),
        _it("claude-workspace", "กฎ CLAUDE.md", "Workspace D:\\Projects\\CLAUDE.md", WORKSPACE / "CLAUDE.md", "md"),
        _it("xreg", "x commands", "tools\\x\\registry.json", TOOLS / "x" / "registry.json", "json"),
        _it("notify", "Notify", "notify.json (Telegram/Discord)", CLAUDE / "notify.json", "json"),
        _it("profiles", "โปรแกรม & Ports", "Program profiles (personal ↔ company map)", HARNESS / "program_profiles.json", "profiles", True),
        _it("personal-ports", "โปรแกรม & Ports", "Personal ports 7000-7999", HARNESS / "personal_ports.json", "json", True),
        _it("skill-trust", "Skills", "Skill trust (แก้ผ่าน skill_gate.py)", WORKSPACE / "skill" / "state" / "skill_trust.json", "json", True),
    ]
    for d in sorted(_dirs(CLAUDE / "skills"), key=lambda p: p.name.casefold()):
        if (d / "SKILL.md").is_file():
            out.append(_it("skill:" + d.name, "Skills", d.name, d / "SKILL.md", "skill"))
    for f in sorted(_files(CLAUDE / "commands", "*.md"), key=lambda p: p.name.casefold()):
        out.append(_it("command:" + f.stem, "Slash commands", "/" + f.stem, f, "md"))
    for f in sorted(_files(MEMORY, "*.md"), key=lambda p: p.name.casefold()):
        out.append(_it("memory:" + f.stem, "Memory", f.name, f, "md"))
    return out


def _it(id_, group, title, path, kind, readonly=False):
    return {"id": id_, "group": group, "title": title, "path": str(path), "kind": kind,
            "readonly": readonly, "exists": Path(path).is_file()}


def _dirs(p):
    try:
        return [d for d in Path(p).iterdir() if d.is_dir()]
    except OSError:
        return []


def _files(p, pattern):
    try:
        return [f for f in Path(p).glob(pattern) if f.is_file()]
    except OSError:
        return []


def find(item_id: str) -> dict:
    hit = next((i for i in items() if i["id"] == item_id), None)
    if not hit:
        raise ConfigError(f"unknown item {item_id!r}")
    return hit


# --------------------------------------------------------------------------- secrets

def mask(obj):
    if isinstance(obj, dict):
        return {k: (MASK if SECRET_KEY.search(k) and isinstance(v, (str, int)) and v != "" else mask(v))
                for k, v in obj.items()}
    if isinstance(obj, list):
        return [mask(v) for v in obj]
    return obj


def unmask(new, old):
    """Put the real values back wherever the browser returned MASK."""
    if new == MASK:
        return old
    if isinstance(new, dict):
        o = old if isinstance(old, dict) else {}
        return {k: unmask(v, o.get(k)) for k, v in new.items()}
    if isinstance(new, list):
        o = old if isinstance(old, list) else []
        return [unmask(v, o[i] if i < len(o) else None) for i, v in enumerate(new)]
    return new


def _is_json(kind):
    return kind in ("json", "settings", "profiles")


# --------------------------------------------------------------------------- read

def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def read(item_id: str) -> dict:
    it = find(item_id)
    path = Path(it["path"])
    raw = path.read_text(encoding="utf-8") if path.is_file() else ""
    shown = raw
    if _is_json(it["kind"]) and raw.strip():
        try:
            shown = json.dumps(mask(json.loads(raw)), ensure_ascii=False, indent=2)
        except ValueError:
            shown = raw
    res = {**it, "content": shown, "hash": digest(raw), "lines": raw.count("\n") + (1 if raw and not raw.endswith("\n") else 0)}
    if it["kind"] == "settings" and raw.strip():
        res["hooks"] = hook_rows(json.loads(raw))
    if it["kind"] in ("md",) and it["id"].startswith("claude-"):
        res["cap"] = CAP_LINES
    return res


SCRIPT_RE = re.compile(r"""["']?([A-Za-z]:[\\/][^"'|&;]+?\.(?:py|ps1|vbs|js|cmd|bat|mjs))["']?""", re.I)


def hook_rows(settings: dict) -> list:
    rows = []
    for event, groups in (settings.get("hooks") or {}).items():
        for g in groups or []:
            for h in g.get("hooks") or []:
                cmd = " ".join([h.get("command", ""), *(f'"{a}"' for a in h.get("args") or [])])   # exec form
                m = SCRIPT_RE.search(cmd)
                script = m.group(1) if m else ""
                rows.append({"event": event, "matcher": g.get("matcher", ""), "command": cmd,
                             "timeout": h.get("timeout"), "async": bool(h.get("async")),
                             "script": script, "script_ok": (not script) or Path(script).is_file()})
    return rows


# --------------------------------------------------------------------------- validate / diff

def validate(it: dict, text: str) -> list:
    errs = []
    if not text.strip():
        return ["ไฟล์ว่าง — ไม่บันทึกไฟล์ว่าง (หน้านี้ไม่มีการลบ)"]
    if _is_json(it["kind"]):
        try:
            doc = json.loads(text)
        except ValueError as e:
            return [f"JSON ไม่ถูกต้อง: {e}"]
        if it["kind"] == "settings":
            hooks = doc.get("hooks", {})
            if not isinstance(hooks, dict):
                errs.append("hooks ต้องเป็น object")
            else:
                for ev, groups in hooks.items():
                    if not isinstance(groups, list):
                        errs.append(f"hooks.{ev} ต้องเป็น list")
                        continue
                    for g in groups:
                        if not isinstance(g, dict) or not isinstance(g.get("hooks"), list):
                            errs.append(f"hooks.{ev}: ทุกกลุ่มต้องมี hooks: [...]")
                            continue
                        for h in g["hooks"]:
                            if h.get("type") == "command" and not str(h.get("command", "")).strip():
                                errs.append(f"hooks.{ev}: command ว่าง")
    elif it["kind"] == "skill":
        m = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.S)
        if not m:
            errs.append("SKILL.md ต้องขึ้นต้นด้วย frontmatter --- ... ---")
        else:
            fm = m.group(1)
            name = re.search(r"(?m)^name:\s*(.+)$", fm)
            if not name:
                errs.append("frontmatter ไม่มี name:")
            elif name.group(1).strip() != it["id"].split(":", 1)[1]:
                errs.append(f"name: ต้องตรงกับชื่อโฟลเดอร์ ({it['id'].split(':', 1)[1]})")
            if not re.search(r"(?m)^description:\s*\S", fm):
                errs.append("frontmatter ไม่มี description:")
    return errs


def warnings(it: dict, text: str) -> list:
    w = []
    if it["id"].startswith("claude-"):
        n = text.count("\n") + (0 if text.endswith("\n") else 1)
        if n > CAP_LINES:
            w.append(f"{n} บรรทัด — เกินเพดาน {CAP_LINES} บรรทัดของ CLAUDE.md (ตัดน้ำ)")
    if it["kind"] == "settings":
        try:
            bad = [r for r in hook_rows(json.loads(text)) if not r["script_ok"]]
        except ValueError:
            bad = []
        w += [f"hook {r['event']}/{r['matcher'] or '*'}: ไม่พบไฟล์ {r['script']}" for r in bad]
    return w


def _resolve(it: dict, text: str, current: str) -> str:
    """Browser text -> what would be written (secrets restored, JSON pretty-printed)."""
    if _is_json(it["kind"]):
        old = json.loads(current) if current.strip() else {}
        return json.dumps(unmask(json.loads(text), old), ensure_ascii=False, indent=2) + "\n"
    text = text.replace("\r\n", "\n")
    return text.replace("\n", "\r\n") if "\r\n" in current else text   # keep the file's line endings


def diff(item_id: str, text: str) -> dict:
    it = find(item_id)
    errs = validate(it, text)
    if errs:
        return {"ok": False, "errors": errs}
    path = Path(it["path"])
    current = path.read_text(encoding="utf-8") if path.is_file() else ""
    new = _resolve(it, text, current)
    shown_old = current
    shown_new = new
    if _is_json(it["kind"]):   # never diff real secrets into the browser
        shown_old = json.dumps(mask(json.loads(current)), ensure_ascii=False, indent=2) + "\n" if current.strip() else ""
        shown_new = json.dumps(mask(json.loads(new)), ensure_ascii=False, indent=2) + "\n"
    d = "".join(difflib.unified_diff(shown_old.splitlines(True), shown_new.splitlines(True),
                                     "ก่อน", "หลัง", n=2))
    return {"ok": True, "diff": d, "changed": new != current, "warnings": warnings(it, new)}


# --------------------------------------------------------------------------- save

def save(item_id: str, text: str, base_hash: str, runner=None) -> dict:
    it = find(item_id)
    if it["readonly"]:
        raise ConfigError("รายการนี้ดูได้อย่างเดียว")
    errs = validate(it, text)
    if errs:
        return {"ok": False, "errors": errs}
    path = Path(it["path"])
    current = path.read_text(encoding="utf-8") if path.is_file() else ""
    if digest(current) != base_hash:
        return {"ok": False, "errors": ["ไฟล์ถูกแก้จากที่อื่นหลังจากเปิดหน้านี้ — โหลดใหม่แล้วแก้อีกครั้ง"], "conflict": True}
    new = _resolve(it, text, current)
    if new == current:
        return {"ok": True, "unchanged": True}
    backup = backup_file(it, current) if current else ""
    tmp = path.with_name(path.name + ".tmp-harness")
    tmp.write_text(new, encoding="utf-8")
    os.replace(tmp, path)
    follow = after_save(it, runner)
    audit(f"save {item_id} ({len(current)} -> {len(new)} bytes) backup={backup or '-'}")
    return {"ok": True, "backup": backup, "follow": follow, "hash": digest(new), "warnings": warnings(it, new)}


def backup_file(it: dict, current: str) -> str:
    now = datetime.datetime.now()
    d = BACKUPS / now.strftime("%Y-%m-%d")
    d.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", it["id"])
    dest = d / f"{now.strftime('%H%M%S')}-{safe}{Path(it['path']).suffix}"
    dest.write_text(current, encoding="utf-8")
    return str(dest)


def after_save(it: dict, runner=None) -> list:
    runner = runner or _run
    out = []
    if it["id"] == "xreg":
        rc, msg = runner([sys.executable, str(TOOLS / "x" / "x.py"), "sync"], TOOLS / "x")
        out.append(("x.py sync: ok" if rc == 0 else "x.py sync ล้มเหลว: " + msg[-200:]))
    gen = HARNESS / "gen_harness_map.py"
    if gen.is_file():
        rc, msg = runner([sys.executable, str(gen), "--hook"], HARNESS)
        out.append("harness map: " + ("updated" if rc == 0 else "failed " + msg[-120:]))
    if it["kind"] == "settings" or it["id"].startswith("claude-"):
        out.append("มีผลกับ session ใหม่ (/clear หรือเปิด Claude Code ใหม่)")
    return out


def _run(cmd, cwd):
    try:
        p = subprocess.run(cmd, cwd=str(cwd), capture_output=True, timeout=120, creationflags=NO_WINDOW)
        return p.returncode, ((p.stdout or b"") + (p.stderr or b"")).decode("utf-8", "replace")
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)


def audit(line: str):
    try:
        BACKUPS.mkdir(parents=True, exist_ok=True)
        with (BACKUPS / "audit.log").open("a", encoding="utf-8") as f:
            f.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} {line}\n")
    except OSError:
        pass


# --------------------------------------------------------------------------- program profiles

def profile_set(dir_key: str, pairs: list) -> dict:
    sys.path.insert(0, str(TOOLS))
    import program_profile
    prof = next((p for p in program_profile.load().values() if p["dir"] == dir_key), None)
    if not prof:
        raise ConfigError(f"ไม่มี profile ของ {dir_key}")
    ok_pairs = [str(p) for p in pairs if re.match(r"^(lang|platforms|mode|origin|service)=[^\r\n]{0,120}$", str(p))]
    if not ok_pairs:
        raise ConfigError("ใช้ได้: lang= platforms= mode= origin= service=")
    try:
        res = program_profile.set_fields(program_profile.ROOT / dir_key, ok_pairs)
    except program_profile.ProfileError as e:
        raise ConfigError(str(e))
    audit(f"profile {dir_key} {' '.join(ok_pairs)}")
    return {"ok": True, "profile": res}


# --------------------------------------------------------------------------- request guard

def request_ok(headers, port: int) -> bool:
    """POST guard: our token + a loopback Host (DNS rebinding) + same-origin Origin if sent."""
    if not secrets.compare_digest(str(headers.get("X-Harness-Token") or ""), TOKEN):
        return False
    allowed = {f"127.0.0.1:{port}", f"localhost:{port}"}
    if (headers.get("Host") or "") not in allowed:
        return False
    origin = headers.get("Origin")
    return origin is None or origin in {"http://" + a for a in allowed}


def host_ok(headers, port: int) -> bool:
    return (headers.get("Host") or "") in {f"127.0.0.1:{port}", f"localhost:{port}"}
