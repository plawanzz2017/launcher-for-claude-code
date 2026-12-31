# -*- coding: utf-8 -*-
"""Claude Code hook: no deletion unless the user's own latest message holds their confirmation word.

The word is chosen in the installer (page "การลบ") and kept only as length + salted hash in
Launcher/launcher.config.json, so no file shows it. Two stages, wired in kit/settings.json:

    UserPromptSubmit              --stage prompt   remembers whether this message holds the word
    PreToolUse (Bash|PowerShell)  --stage pre      blocks a command that deletes when it does not

Approval never carries over to the next message. Limits: a deletion hidden inside a script file that the command
only runs is not seen. An internal error lets the command through, so a hook bug cannot stop all work.
"""
import argparse
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
CONFIG = HOME / "Launcher" / "launcher.config.json"
STATE = HOME / "state" / "delete_guard"
DECLINE = "ลบไม่ได้: ข้อความล่าสุดของผู้ใช้ไม่มีคำยืนยันการลบที่ตั้งไว้ตอนติดตั้ง (ห้ามเดาหรือบอกใบ้คำนั้น ให้แจ้งผู้ใช้ว่าต้องยืนยันเอง)"

# Segment start: beginning, or after a shell separator / block opener / `cmd /c`.
_SEG = r"(?:^|[;&|\n({]|\bcmd(?:\.exe)?\s+/[ck]\s+)\s*(?:sudo\s+)?"

DELETE_RULES = [
    ("shell delete", re.compile(
        _SEG + r"(?:rm|rmdir|del|erase|rd|ri|unlink|shred|Remove-Item|Clear-RecycleBin)(?=\s|$)",
        re.I)),
    ("code delete", re.compile(
        r"\bos\.(?:remove|unlink|rmdir|removedirs)\b|\bshutil\.rmtree\b|\.(?:unlink|rmdir)\("
        r"|\.(?:rmSync|unlinkSync|rmdirSync)\b|\bfs\.(?:rm|unlink|rmdir)\b|\brimraf\b", re.I)),
    ("robocopy purge", re.compile(r"\brobocopy\b.*\s/(?:MIR|PURGE)\b", re.I)),
    ("git destructive", re.compile(
        r"\bgit\b(?:\s+-C\s+\S+)?\s+(?:"
        r"rm\b|clean\b|filter-repo\b|filter-branch\b"
        r"|branch\s+.*(?:-D|-d|--delete)\b"
        r"|push\b.*(?:--delete|--force|--force-with-lease|--mirror|\s-f\b|\s\+\S|\s:\S)"
        r"|reset\s+.*--hard\b"
        r"|checkout\s+.*--\s"
        r"|restore\s+(?!--staged\s+\S+\s*$)"
        r"|stash\s+(?:drop|clear)\b"
        r"|worktree\s+remove\b"
        r"|tag\s+.*(?:-d|--delete)\b"
        r"|update-ref\s+-d\b)", re.I)),
    ("gh delete", re.compile(r"\bgh\s+(?:repo|release|secret|variable|gist)\s+delete\b", re.I)),
    ("docker delete", re.compile(
        r"\bdocker(?:-compose)?\b.*\s(?:rm|rmi|prune)\b"
        r"|\bdocker\s+compose\b.*\bdown\b.*(?:\s-v\b|--volumes|--rmi)", re.I)),
    ("sql delete", re.compile(
        r"\b(?:DROP\s+(?:TABLE|DATABASE|SCHEMA|VIEW|INDEX|USER|LOGIN)|TRUNCATE\s+TABLE|DELETE\s+FROM)\b",
        re.I)),
    ("cloud delete", re.compile(
        r"\b(?:aws|az|gcloud|kubectl|rclone)\b.*\b(?:delete|rm|purge|remove)\b", re.I)),
]


def config() -> dict:
    try:
        return json.loads(CONFIG.read_text(encoding="utf-8")).get("delete") or {}
    except (OSError, ValueError):
        return {}


def norm(text: str) -> str:
    return unicodedata.normalize("NFC", text).casefold()


def digest(word: str, salt: str) -> str:
    return hashlib.sha256((salt + norm(word)).encode("utf-8")).hexdigest()


def has_word(text: str, cfg: dict) -> bool:
    n, want, salt = cfg.get("len"), cfg.get("hash"), cfg.get("salt", "")
    text = norm(text)
    return bool(n and want) and any(digest(text[i:i + n], salt) == want for i in range(len(text) - n + 1))


def find_delete(command: str):
    return next((name for name, rx in DELETE_RULES if rx.search(command)), None)


def _file(session) -> Path:
    return STATE / (re.sub(r"[^A-Za-z0-9_.-]", "_", session or "unknown") + ".json")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("prompt", "pre"), required=True)
    stage = ap.parse_args().stage
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        d, cfg = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}"), config()
        f = _file(d.get("session_id"))
        if stage == "prompt":
            STATE.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps({"ok": has_word(d.get("prompt", ""), cfg)}), encoding="utf-8")
            return 0
        rule = find_delete((d.get("tool_input") or {}).get("command", ""))
        if rule is None or (f.is_file() and json.loads(f.read_text(encoding="utf-8")).get("ok")):
            return 0
        sys.stderr.write("BLOCKED (%s): %s\n" % (rule, DECLINE))
        return 2
    except Exception as e:                       # noqa: BLE001
        sys.stderr.write("delete_guard: %s: %s\n" % (type(e).__name__, e))
        return 0


if __name__ == "__main__":
    sys.exit(main())
