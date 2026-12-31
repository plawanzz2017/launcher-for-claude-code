# -*- coding: utf-8 -*-
r"""The lock of /xsuperagent: a session under the gate changes nothing before its step is allowed.

SessionStart gives a session the rules and turns the lock on (installer option "every tab"); with --typed only sessions where
the user typed /xsuperagent. Not touched: claude -p / SDK runs, unattended loops, a session where the user types
/xprojectmanager or /xresearch, one started as the project manager. "/xsuperagent off" ends it for that session.

kit/settings.json calls it: PreToolUse of Write/Edit, Bash/PowerShell and Skill, UserPromptSubmit, SessionStart, and
SubagentStart, which gives an adviser its question, the goal and its own memory.
Every other session: one small file is read and nothing else happens. Reading is always free, so is gate.py itself.
It guards against forgetting to ask, not against someone hiding a command on purpose. Never blocks on its own error.
"""
import json
import os
import re
import shlex
import sys
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent / "super"
STATE = BASE.parent.parent / "state" / "super"
OTHER_WORK = re.compile(r"/(xprojectmanager|xresearch)\b")
# a command of the user has its own procedure and may do its work; these only bring input or keep on working
GATED = re.compile(r"/(xsuperagent|xpcb|xtcb|xshot|xautohandoff|xq2one)\b")
OFF = re.compile(r"/xsuperagent\s+(ปิด|off)\s*$", re.I)
# first words that only read; anything else needs an open step
READS = set("""ls dir cat head tail less more grep egrep rg ag find wc stat file diff cmp sort uniq cut tr awk pwd cd echo printf test [ true
    which where date sleep jq basename dirname realpath env type get-content gc get-childitem gci get-item select-string sls select-object
    where-object sort-object measure-object foreach-object format-table format-list out-string test-path resolve-path get-date get-command
    get-process get-nettcpconnection write-output write-host convertfrom-json convertto-json set-location
    du df tree nproc seq tac nl column od xxd md5sum sha256sum read [[""".split())
BEFORE = {"do", "then", "else", "elif", "if", "while", "until", "!", "time", "{"}                     # a command follows them
LOOP = {"for", "done", "fi", "}"}
GIT = {"status", "log", "diff", "show", "rev-parse", "ls-files", "blame", "grep", "add", "commit"}     # a checkpoint is always welcome
TOOLS = re.compile(r"(?i)(?:^|[\\/])(gate|worklog|token_rate|notify|autohandoff)\.py$")
X = re.compile(r"(?i)(?:^|[\\/])x\.py$")               # x.py run / list: the user's own short commands
OWN = re.compile(r"(?i)docs[\\/]super[\\/](?:job\.json|jobs\.jsonl)|state[\\/]+super\b")
OURS = "(?:" + OWN.pattern.removeprefix("(?i)") + ")"
# a command that writes one of those files; one that only names them (an argument, text put into a program) is fine
OWN_WRITE = re.compile(rf"""(?i)>\s*["']?[^\s"';|&<>]*{OURS}"""
                       rf"""|\b(?:rm|mv|cp|tee|touch|truncate|del|sed\s+-i\S*|(?:remove|set|add|clear|move|copy|new)-(?:item|content)|out-file)\b[^\n;|&]*{OURS}"""
                       rf"""|open\([^)\n]*{OURS}[^)\n]*,\s*["'][wax]|{OURS}[^\n;]*\)\.write""")
# Python that does more than look
ACTS = re.compile(r"""(?i)\bopen\([^)]*,\s*(?:mode\s*=\s*)?["']\w*[wax+]"""
                  r"""|(?<!stdout)\.(?:write\w*|touch|mkdir|unlink|rename|rmdir|chmod|execute\w*|commit)\("""
                  r"""|\bos\.(?:system|remove|unlink|rename|replace|makedirs|mkdir|rmdir|popen|kill|exec\w*|spawn\w*|startfile|truncate)\b"""
                  r"""|\b(?:subprocess|shutil|socket|ctypes|requests|httpx|urllib|importlib|winreg|asyncio)\b|\b(?:exec|eval|__import__)\(""")
HEREDOC = re.compile(r"<<-?[ \t]*(['\"]?)(\w+)\1([^\n]*)\n(.*?)(?:(?<=\n)|\n)[ \t]*\2[ \t]*(?=\n|$)", re.S)
SCRATCH = re.compile(r"(?i)^(?:\$\{?TE?MP\}?|[^$]*/Temp)/claude/(?!.*\.\.)")
FREE = re.compile(r"(?i)[\\/]Temp[\\/]claude[\\/]|[\\/]\.claude[\\/]plans[\\/]"
                  r"|[\\/]\.claude[\\/]projects[\\/][^\\/]+[\\/]memory[\\/]|(?:^|[\\/])PROGRESS\.md$|[\\/]docs[\\/]context[\\/]")      # notes, not the work


def reads_only(command):
    """Every part of the command only looks (or is one of our own tools)."""
    docs = []

    def cut(m):
        docs.append((bool(m.group(1)), m.group(4)))
        return f" __doc{len(docs) - 1}__ {m.group(3)}\n"
    text = HEREDOC.sub(cut, command)
    if "<<" in text or any(not quoted and re.search(r"`|\$\(", body) for quoted, body in docs):
        return False
    text = re.sub(r"\d?>\s*(?:/dev/null|\$null|&\d)|2>&1", " ", text).replace("\\", "/").replace("\n", " ; ")
    if "`" in text:
        return False
    try:
        lex = shlex.shlex(text, posix=True, punctuation_chars=";|&<>()")
        lex.whitespace_split = True
        lex.commenters = ""
        words = list(lex)
    except ValueError:
        return False
    parts, cur, names = [], [], {}
    for w in words:
        if set(w) <= set(";|&()"):
            parts.append(cur)
            cur = []
        else:
            cur.append(w)
    for p in [x for x in parts + [cur] if x]:
        while p and re.match(r"^\w+=", p[0]):
            key, _, value = p[0].partition("=")
            names[key], p = value.split(), p[1:]
        if p and re.fullmatch(r"\$\{?\w+\}?", p[0]):               # G="python .../gate.py"; $G next ...
            p = names.get(p[0].strip("${}"), p[:1]) + p[1:]
        while p and p[0] in BEFORE:
            p = p[1:]
        if not p or p[0] in LOOP:
            continue
        if any(not reads_only(inner) for w in p for inner in re.findall(r"\$\(([^()]*)\)", w)):       # "$(...)" inside quotes
            return False
        p = [re.sub(r"\$\{?(\w+)\}?", lambda m: " ".join(names.get(m.group(1), [m.group(0)])), w) for w in p]
        head = p[0].lower()
        name = head.rsplit("/", 1)[-1].removesuffix(".exe")
        if any(">" in w and set(w) <= set("<>") and not SCRATCH.match((p + [""])[i + 1]) for i, w in enumerate(p)):
            return False                                             # it may write to Claude's own scratch folder only
        if p[1:] in (["--version"], ["-V"], ["-v"]) or name == "mkdir" and all(w == "-p" or SCRATCH.match(w) for w in p[1:]):
            continue
        if name == "git":
            verb = next((w for i, w in enumerate(p[1:], 1) if not w.startswith("-") and p[i - 1] not in ("-C", "-c")), "")
            if verb not in GIT:
                return False
        elif re.fullmatch(r"python[\d.]*w?|py", name):
            script = next((w for w in p[1:] if not w.startswith("-")), "")
            code = p[2] if p[1:2] == ["-c"] and len(p) > 2 else "\n".join(docs[int(w[5:-2])][1] for w in p if re.fullmatch(r"__doc\d+__", w))
            if code and (p[1] in ("-c", "-") or script.startswith("__doc")) and not ACTS.search(code):
                continue
            if X.search(script) and p[p.index(script) + 1:p.index(script) + 2] in (["run"], ["list"]):
                continue
            if not TOOLS.search(script) or any(w in ("-c", "-m") for w in p[1:p.index(script)] if script):
                return False
        elif name == "sed":
            if any(re.match(r"-[a-zA-Z]*i|--in-place", w) for w in p[1:]):
                return False
        elif name == "find":
            if any(w in ("-delete", "-exec", "-execdir", "-ok", "-fprint") for w in p):
                return False
        elif name not in READS:
            return False
    return True


def check(payload, gate):
    """None = go on, else the reason to refuse."""
    sid, tool, ti = payload.get("session_id"), payload.get("tool_name"), payload.get("tool_input") or {}
    path = str(ti.get("file_path") or "")
    command = str(ti.get("command") or "")
    if tool in ("Bash", "PowerShell"):
        if reads_only(command):
            return None
        if OWN_WRITE.search(HEREDOC.sub(lambda m: f" {m.group(3)}\n" + (m.group(4) if re.search(r"\bpy(?:thon)?\b", command[:m.start()].rsplit("\n", 1)[-1]) else ""), command)):
            return "/xsuperagent: the gate writes its own files, use gate.py"
    elif OWN.search(path):
        return "/xsuperagent: the gate writes its own files, use gate.py"
    elif FREE.search(path):
        return None
    why = gate.lock(sid)
    if why:
        return "/xsuperagent gate: " + why
    if path:
        gate.append(gate.touched_file(sid), f"{time.time():.3f}\t{path}\n")
    return None


def rules():
    """flow.md without its head: the same text the typed command gives."""
    return (BASE / "flow.md").read_text(encoding="utf-8").split("---\n", 2)[2].split("\n\n", 1)[1].strip()


def at_start(payload, gate):
    """What a session is told when it starts, resumes or was compacted; turns the lock on."""
    sid, source, agent = payload.get("session_id") or "", payload.get("source"), payload.get("agent_type") or ""
    cwd = Path(payload.get("cwd") or os.getcwd())
    if (not sid or os.environ.get("CLAUDE_CODE_ENTRYPOINT", "").startswith("sdk") or os.environ.get("AUTOHANDOFF_DRIVER")
            or os.environ.get("SUPER_DEFAULT") == "off"                 # one plain session, e.g. to compare
            or agent not in ("", "projectmanager")):
        return ""
    rec = gate.session(sid)
    if rec.get("off") in ("team", "user") or not rec and (source == "compact" or "--typed" in sys.argv):
        return ""
    if agent and source == "startup":                                 # started as the project manager on purpose
        return ""
    head = ("[Default mode] The user made the super agent the default way of working, whether or not /xsuperagent is typed. "
            "The rules below are yours in this whole session; /xprojectmanager or /xresearch typed by the user replaces them. ")
    if agent and source != "clear":
        return (head + "This conversation began as the projectmanager: bring what the team is already working on to its end as before, "
                "and do every NEW order of the user yourself by the rules below.\n\n" + rules())
    gate.arm(sid, cwd, rec.get("job"), default=True)
    return head + "\n\n" + rules()


def typed(prompt, payload, gate):
    """The user's own command decides how this session works."""
    sid = payload.get("session_id") or ""
    rec = gate.session(sid)
    if OFF.match(prompt):
        gate.arm(sid, payload.get("cwd") or os.getcwd())
        gate.disarm(sid, "user")
    elif re.match(r"/xsuperagent\b", prompt):
        if not rec or rec.get("off") or not rec.get("job"):
            gate.arm(sid, payload.get("cwd") or os.getcwd())
    elif not rec or rec.get("off"):
        return
    elif OTHER_WORK.match(prompt):
        gate.disarm(sid, "team")
    elif prompt.startswith("/") and not GATED.match(prompt) and not rec.get("job"):
        gate.put(sid, quick=gate.free_pass())


def last_order(transcript):
    """The newest text the user sent, from the end of the transcript."""
    try:
        with open(transcript, "rb") as f:
            f.seek(max(0, os.path.getsize(transcript) - 400_000))
            lines = f.read().decode("utf-8", "replace").splitlines()
    except (OSError, TypeError):
        return ""
    for line in reversed(lines):
        try:
            row = json.loads(line)
        except ValueError:
            continue
        said = (row.get("message") or {}).get("content") if row.get("type") == "user" and not row.get("isMeta") else None
        if isinstance(said, list) and not any(b.get("type") == "tool_result" for b in said):
            said = "\n".join(b.get("text") or "" for b in said)
        if isinstance(said, str) and said.strip():
            return said
    return ""


def skill_started(name, payload):
    """A long /xresearch or /xprojectmanager order arrives as pasted text: no typed command, Claude starts it through the
    Skill tool. Same effect as typing it, when the user's
    last message really holds the command and no job of the super agent is open."""
    if not re.fullmatch("xprojectmanager|xresearch", name or "") or not re.search(rf"(?m)^\s*/{name}\b", last_order(payload.get("transcript_path"))):
        return
    if str(BASE) not in sys.path:
        sys.path.insert(0, str(BASE))
    import gate
    rec = gate.session(payload.get("session_id") or "")
    if rec and not rec.get("off") and not rec.get("job"):
        gate.disarm(payload["session_id"], "team")


def main():
    try:
        payload = json.load(sys.stdin)
        event, sid = payload.get("hook_event_name"), payload.get("session_id") or ""
        prompt = str(payload.get("prompt") or "").lstrip() if event == "UserPromptSubmit" else ""
        state = STATE / "sessions" / f"{sid}.json"
        if event != "SessionStart" and not prompt.startswith("/xsuperagent"):
            if not state.exists() or json.loads(state.read_text(encoding="utf-8")).get("off"):
                return 0
        sys.path.insert(0, str(BASE))
        import gate
        if event == "UserPromptSubmit":
            typed(prompt, payload, gate)
            return 0
        if event in ("SubagentStart", "SessionStart"):
            text = gate.context(sid, str(payload.get("agent_type") or "")) if event == "SubagentStart" else at_start(payload, gate)
            if text:
                print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}))
            return 0
        if payload.get("tool_name") == "Skill":
            skill_started(str((payload.get("tool_input") or {}).get("skill") or ""), payload)
            return 0
        reason = check(payload, gate)
    except Exception as exc:                       # a broken gate never stops work
        print(f"super_gate_hook error (allowed): {exc!r}", file=sys.stderr)
        return 0
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
