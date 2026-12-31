"""Claude Code hook (PreToolUse / PostToolUse, matcher AskUserQuestion|ExitPlanMode; Notification), global settings.json.

Hands the question claude is showing to the Launcher's message view, which renders it as
buttons. Needed because claude writes the AskUserQuestion call to its transcript only after
it has been answered, and the plan-approval dialog (ExitPlanMode) only ever shows on screen.
Pre writes <WEBTERM_STATUS_DIR>/<WEBTERM_SESSION>.ask, Post removes it.
Notification (permission_prompt / elicitation_dialog) writes <session>.wait: a terminal-only
dialog (permission to run/create, MCP input) that the message view cannot answer, so the view
sends the user to the Terminal view instead of typing into it (user, 2026-11-19).
Outside a Launcher web tab (no WEBTERM_* env) it does nothing. Always exit 0.

With --wait, in a tab whose Launcher knows it (WEBTERM_DIRECT=1), the hook answers AskUserQuestion itself:
it waits for the panel's answers (<session>.<question id>.ans, webterm.answer) and hands them to claude, so
the terminal dialog never opens. Keys typed into that dialog and its screen read back went wrong again and
again (user, 2026-12-30). {"term": true} = let the dialog open after all.
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

PLAN_MAX = 20000
WAIT_MAX = 12 * 3600 - 300      # under the hook's own timeout in settings.json: then the dialog opens
POLL = 0.25
WAIT_KINDS = ("permission_prompt", "elicitation_dialog")


def _plan_text(e: dict) -> str:
    """The plan claude asks to approve: tool_input.plan, else the last plan file it wrote."""
    inp = e.get("tool_input") or {}
    if isinstance(inp.get("plan"), str) and inp["plan"].strip():
        return inp["plan"][:PLAN_MAX]
    path = inp.get("planFilePath") or ""
    if not path:
        try:
            lines = Path(e.get("transcript_path") or "").read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            lines = []
        for raw in reversed(lines[-400:]):
            if "plans" not in raw:
                continue
            try:
                m = json.loads(raw).get("message") or {}
            except ValueError:
                continue
            for b in reversed(m.get("content") or [] if isinstance(m.get("content"), list) else []):
                fp = isinstance(b, dict) and b.get("type") == "tool_use" and (b.get("input") or {}).get("file_path") or ""
                if fp and Path(fp).parent.name == "plans" and fp.endswith(".md"):
                    path = fp
                    break
            if path:
                break
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace")[:PLAN_MAX] if path else ""
    except OSError:
        return ""


def project_slug(path: str) -> str:
    """Claude's ~/.claude/projects/<slug> name for a project folder (D:\\Projects\\X -> D--Projects-X)."""
    return re.sub(r"[^A-Za-z0-9]", "-", path.rstrip("\\/"))


def is_tab_claude(transcript: str) -> bool:
    """True when this claude is the tab's own, not one that inherited WEBTERM_SESSION from it
    (a window or claude started from inside the tab): its transcript sits in the tab project's
    folder. A Harness claude started from the tickets tab wrote tickets's .wait, and the
    tickets view refused every Enter as 'menu with no text box' (user, 2026-11-26)."""
    proj = os.environ.get("WEBTERM_PROJECT_DIR")
    if not proj or not transcript:
        return True
    return Path(transcript).parent.name.lower() == project_slug(proj).lower()


def _load(f: Path) -> list:
    """Open questions, the one on screen first: the file's own record, then its "next" list. Claude
    can ask several times in one message and shows the calls one by one, oldest first; keeping only
    the newest put the wrong set in the panel (app-a, 2026-12-29)."""
    try:
        top = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    rest = top.pop("next", [])
    return [top] + rest


def _save(f: Path, recs: list) -> None:
    if not recs:
        f.unlink(missing_ok=True)
        return
    tmp = f.with_name("%s.%d.tmp" % (f.name, os.getpid()))
    tmp.write_text(json.dumps(dict(recs[0], next=recs[1:]), ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, f)


def _answered(q: dict, tx: str) -> bool:
    """Cancelled with Esc: claude runs no PostToolUse, only the transcript has its result."""
    key = str(q.get("id") or "").encode("utf-8")
    try:
        with open(tx, "rb") as fh:
            fh.seek(max(0, os.path.getsize(tx) - 4_000_000))
            return any(key in ln and b"tool_result" in ln for ln in fh)
    except OSError:
        return True


def answer_file(folder, sess: str, qid: str) -> Path:
    return Path(folder) / ("%s.%s.ans" % (sess, re.sub(r"[^A-Za-z0-9_-]", "", qid)[:80]))


def _launcher_up(sess: str) -> bool:
    """The Launcher this tab belongs to still runs (its pid is in the session name: lw<pid>-<tab>)."""
    m = re.match(r"lw(\d+)-", sess)
    if not m or os.name != "nt":
        return True
    import ctypes
    k = ctypes.windll.kernel32
    k.OpenProcess.restype = ctypes.c_void_p
    h = k.OpenProcess(0x1000, False, int(m[1]))       # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return False
    h, code = ctypes.c_void_p(h), ctypes.c_ulong()
    k.GetExitCodeProcess(h, ctypes.byref(code))
    k.CloseHandle(h)
    return code.value == 259                           # STILL_ACTIVE


def _refused(raw: bytes) -> bool:
    """lang_guard runs next to this hook and refuses a question that is not in Thai: do not show it."""
    guard = Path(__file__).resolve().parent.parent / "tools" / "lang_guard.py"
    if not guard.is_file():
        return False
    try:
        return subprocess.run([sys.executable, str(guard), "--event", "ask"], input=raw, capture_output=True,
                              timeout=20, creationflags=0x08000000 if os.name == "nt" else 0).returncode == 2
    except (OSError, subprocess.SubprocessError):
        return False


def wait_answer(ans: Path, rec: dict, sess: str, limit: float = WAIT_MAX):
    """The panel's answer, or None = let claude's own dialog open (asked for, or nobody can answer any more).
    A used answer is renamed over <session>.last: one small file per tab, nothing piles up."""
    end, n = time.time() + limit, 0
    while time.time() < end:
        try:
            got = json.loads(ans.read_text(encoding="utf-8"))
            os.replace(ans, ans.with_name(sess + ".last"))
            return None if got.get("term") else got
        except (OSError, ValueError):
            pass
        n += 1
        if n % 20 == 0 and (not _launcher_up(sess) or _answered(rec, rec["tx"])):      # also: cancelled with Esc
            return None
        time.sleep(POLL)
    return None


def reply(inp: dict, got: dict) -> dict:
    out = {"hookEventName": "PreToolUse"}
    if got.get("cancel"):
        out.update(permissionDecision="deny", permissionDecisionReason="The user closed these questions without "
                   "answering. Do not ask them again now: stop and wait for the user's next message.")
    else:
        out.update(permissionDecision="allow", updatedInput=dict(inp, answers=got["answers"]))
    return {"hookSpecificOutput": out}


def main() -> None:
    sess, folder = os.environ.get("WEBTERM_SESSION"), os.environ.get("WEBTERM_STATUS_DIR")
    if not sess or not folder:
        return
    try:
        raw = sys.stdin.buffer.read()
        e = json.loads(raw.decode("utf-8", "replace"))
    except ValueError:
        return
    if not is_tab_claude(str(e.get("transcript_path") or "")):
        return
    if e.get("hook_event_name") == "Notification":
        kind = str(e.get("notification_type") or "")
        msg = str(e.get("message") or "")
        if kind in WAIT_KINDS or (not kind and "permission" in msg.lower()):
            w = Path(folder) / (sess + ".wait")
            tmp = w.with_name(w.name + ".tmp")
            tmp.write_text(json.dumps({"kind": kind, "msg": msg[:500], "tx": str(e.get("transcript_path") or "")},
                                      ensure_ascii=False), encoding="utf-8")
            os.replace(tmp, w)
        return
    tool = e.get("tool_name")
    if tool not in ("AskUserQuestion", "ExitPlanMode"):
        return
    f = Path(folder) / (sess + ".ask")
    if e.get("hook_event_name") == "PreToolUse":
        inp = e.get("tool_input") or {}
        qid = e.get("tool_use_id") or str(abs(hash(json.dumps(inp, sort_keys=True))))
        rec = {"id": qid, "plan": _plan_text(e)} if tool == "ExitPlanMode" else {"id": qid, "input": inp}
        rec["tx"] = tx = str(e.get("transcript_path") or "")
        direct = "--wait" in sys.argv and os.environ.get("WEBTERM_DIRECT") == "1" and tool == "AskUserQuestion"
        if direct and _refused(raw):
            return
        if direct:
            rec["direct"] = True
        _save(f, [q for q in _load(f) if q.get("id") != qid and q.get("tx") == tx and not _answered(q, tx)] + [rec])
        if not direct:
            return
        got = wait_answer(answer_file(folder, sess, qid), rec, sess)
        rest = _load(f)
        if got:
            _save(f, [q for q in rest if q.get("id") != qid])
            print(json.dumps(reply(inp, got)))          # ASCII: the console code page cannot spoil Thai
        else:                                          # claude's dialog opens now: the panel presses its keys as before
            _save(f, [{k: v for k, v in q.items() if k != "direct"} if q.get("id") == qid else q for q in rest])
    else:                                              # the next call of the same message is on screen now
        qid = e.get("tool_use_id")
        _save(f, [q for q in _load(f) if qid and q.get("id") != qid])


if __name__ == "__main__":
    try:
        main()
    except Exception:          # a hook failure must never get in claude's way
        pass
    sys.exit(0)
