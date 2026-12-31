r"""gate.py - the gate and the method book of /xsuperagent. A plain program: it calls no AI.

    goal "<goal>" --measure "<what is counted>" --target ">=95" [--stop-min 120] [--stop-tu 1500000]
    next [--ok|--fail --value V --note "..."]  --kind code --method slug --do "..." --how "..." --proof "..."
         --tu 60000 --min 8 [--touch money,db] [--alt "..."]      ends the running step and asks for the next one
    quick --do "..." --kind docs --method slug [--tu 10000]     one small change without a job; quick --ok|--fail ends it
    done [--ok|--fail --value V --note "..."] [--short "why the target is not met"]      asks for the review
    close | status | book [kind] | user "<decision>" | extend [--min N] [--tu N] | resume | off

One job = <project>\docs\super\job.json (+ goal.md, notes.md). Advisers never report through the worker: the gate reads
their verdict from the transcripts Claude Code writes, and measures tokens and minutes there too.
TU = 1 uncached Opus 5.6 input token (tools\token_rate.py). "own" TU leave out what the session had to re-read because
it was long before the step began, so a method costs the same in a new tab and in an old one.

Every session of the Launcher works this way when the installer's option for it is on (tools\super_gate_hook.py).
"""
import argparse
import json
import os
import re
import statistics
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import token_rate  # noqa: E402

STATE = HERE.parent.parent / "state" / "super"      # sessions, method book, diffs
MEMORY = STATE / "memory"                  # what the advisers learned here
ROLES = ("pm", "business", "infra", "km")
KINDS = ("read", "code", "db", "test", "ui", "docs", "config", "deploy", "data", "other")
TOUCH = {"money": "business", "qty": "business", "rule": "business", "report": "business", "approval": "business",
         "db": "infra", "auth": "infra", "secret": "infra", "port": "infra", "install": "infra", "deploy": "infra",
         "config": "infra", "heavy": "infra", "files": "infra", "scope": "pm"}
RISK = {"money", "approval", "auth", "secret", "deploy"}      # asked every time, also when the method is proven
USER = {"prod", "delete", "firewall"}                         # no adviser may allow these: the user decides
SMALL = 30_000                             # TU: below this a question costs more than it can save
PROVEN, PASS_RATE, CLOSE = 4, 0.75, 1.15   # uses, share that passed, "about the same price"
OVER = 2                                   # times the estimate = stop and ask again
MEM_BYTES, NOTE_LINES, DIFF_BYTES = 6000, 60, 60_000
SECRET = re.compile(r"(?i)((?:password|passwd|pwd|secret|token|api[_-]?key)[\"']?\s*[=:]\s*[\"']?)[^\s\"';,]{4,}|\b(?:sk-[\w-]{16,}|gh[pousr]_\w{20,})")
VERDICT = re.compile(r"(?m)^\W{0,4}(PASS|CHANGE|STOP)\b[ \t:*-]*(.*)$")


class GateError(ValueError):
    pass


# ---------- files ----------

def load(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def save(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".%d.tmp" % os.getpid())
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    for i in range(6):                         # Windows refuses it while another hook reads the file
        try:
            return os.replace(tmp, path)
        except PermissionError:
            if i == 5:
                raise
            time.sleep(0.05)


def append(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(text)


def clean(text, size=300):
    return SECRET.sub(lambda m: (m.group(1) or "") + "[masked]", " ".join(str(text or "").split()))[:size]


def session(sid):
    """What the gate knows of a session, {} = it never saw it. One file each: many sessions run side by side."""
    return load(STATE / "sessions" / f"{sid}.json", {}) if sid else {}


def put(sid, **change):
    save(STATE / "sessions" / f"{sid}.json",
         {"job": None, "quick": None, "off": "", "default": False, "since": time.time(), **session(sid), "at": time.time(), **change})


def arm(sid, cwd, job=None, **more):
    """This session works under the gate from now on; job None = only a goal or a quick change may be asked for."""
    put(sid, cwd=str(cwd), job=str(job) if job else None, quick=None, off="", **more)


def disarm(sid, why=""):
    """The job is over. A default session stays under the gate, free to wrap up until the user's next order.
    why "team" / "user" = what the user ordered instead: the gate stays away, also after a compact or a resume."""
    rec = session(sid)
    if rec:
        put(sid, job=None, off=why or ("" if rec.get("default") else "closed"), quick=None if why else free_pass())


def free_pass():
    return {"wrap": True, "asked": time.time() + 3}            # +3 s: the order that caused it is written a moment later


def touched_file(sid):
    return STATE / "files" / f"{sid}.txt"


# ---------- what Claude Code wrote down: tokens, verdicts, the user's answers ----------

def transcript(sid):
    return next(token_rate.ROOT.glob(f"*/{sid}.jsonl"), None)


def agent_files(sid, since):
    main = transcript(sid)
    folder = main.with_suffix("") / "subagents" if main else None
    if not folder or not folder.is_dir():
        return []
    return [p for p in folder.glob("agent-*.jsonl") if p.stat().st_mtime >= since]


def carried(u, model, base):
    """TU of a reply paid only for reading again the first `base` tokens of the prompt."""
    def n(key):
        return u.get(key) or 0
    cr, cw = n("cache_read_input_tokens"), n("cache_creation_input_tokens")
    p = token_rate.price_of(model, n("input_tokens") + cr + cw)
    if not p:
        return 0
    long = (u.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0
    old = min(cr, base)
    written = min(cw, base - old) / cw * ((cw - long) * p[1] + long * p[2]) if cw else 0      # the cache had expired
    return (old * p[3] + written) / token_rate.UNIT


def spent(sid, since, until=None):
    """(TU of the worker, TU of its agents, own TU of the worker) since a moment."""
    until, main, out, replies = until or time.time() + 60, transcript(sid), [], {}
    for paths in ([main] if main else [], agent_files(sid, since)):
        best = {}
        for path in paths:
            for line in token_rate.tail_lines(path, since):
                if b'"usage"' not in line or b'"assistant"' not in line:
                    continue
                try:
                    r = json.loads(line)
                    m = r["message"]
                    if r.get("type") == "assistant" and m["model"] != "<synthetic>" and since <= token_rate.stamp(line) < until:
                        best[m["id"]] = max(best.get(m["id"], 0), token_rate.convert(m["usage"], m["model"])["tu"])
                        if path == main:
                            replies.setdefault(m["id"], (m["usage"], m["model"]))
                except (ValueError, KeyError, TypeError):
                    continue
        out.append(sum(best.values()))
    first = next(iter(replies.values()), ({}, ""))[0]          # what the first reply had to read was there before
    base = sum(first.get(x) or 0 for x in ("cache_read_input_tokens", "cache_creation_input_tokens"))
    return out[0], out[1], max(0, out[0] - sum(carried(u, m, base) for u, m in replies.values()))


def records(path):
    for line in Path(path).read_bytes().splitlines():
        try:
            yield json.loads(line)
        except ValueError:
            continue


def blocks(rec):
    c = (rec.get("message") or {}).get("content")
    return [b for b in c if isinstance(b, dict)] if isinstance(c, list) else []


def report_of(path):
    """(the agent's report or "", it has ended). A report goes out through SubagentHandback, or as its last text."""
    text, ended = "", bool(load(str(path)[:-6] + ".meta.json", {}).get("finished"))
    for r in records(path):
        if r.get("type") != "assistant":
            continue
        uses = [b for b in blocks(r) if b.get("type") == "tool_use"]
        back = [b for b in uses if b.get("name") == "SubagentHandback"]
        if back:
            return str((back[-1].get("input") or {}).get("message") or ""), True
        said = "\n".join(b.get("text") or "" for b in blocks(r) if b.get("type") == "text")
        text = "" if uses else said or text
    return (text, True) if ended or VERDICT.search(text) else ("", False)


def verdicts(sid, asked, roles):
    """{role: {"v": PASS|CHANGE|STOP|"?", "text", "all"}} of the advisers that answered this question."""
    out = {}
    for path in sorted(agent_files(sid, asked), key=lambda p: p.stat().st_mtime):
        role = str(load(str(path)[:-6] + ".meta.json", {}).get("agentType") or "").removeprefix("super-")
        if role not in roles:
            continue
        with open(path, "rb") as f:
            started = next((t for t in map(token_rate.stamp, f) if t), 0)
        if started < asked - 2:
            continue
        text, ended = report_of(path)
        if ended:
            found = VERDICT.findall(text)                      # several lines: the strictest one counts
            v = next((x for x in ("STOP", "CHANGE", "PASS") if x in [f[0] for f in found]), "?")
            out[role] = {"v": v, "text": clean(" | ".join(f[1] for f in found if f[0] == v) or text, 600), "all": text}
        else:
            out.setdefault(role, {"v": "", "text": "", "all": ""})
    return out


def user_spoke(sid, since, answers=True):
    """The user typed something (or answered a question) after `since`."""
    main = transcript(sid)
    for line in token_rate.tail_lines(main, since) if main else ():
        if b'"answers"' not in line and b'"human"' not in line or token_rate.stamp(line) < since:
            continue
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("type") != "user":
            continue
        said = r.get("toolUseResult")
        if (r.get("origin") or {}).get("kind") == "human" or answers and isinstance(said, dict) and said.get("answers"):
            return True
    return False


# ---------- the method book ----------

def book():
    out = {}
    try:
        lines = (STATE / "methods.jsonl").read_text(encoding="utf-8").splitlines()
    except OSError:
        return out
    for line in lines:
        try:
            r = json.loads(line)
            out.setdefault((r["kind"], r["method"]), []).append(r)
        except (ValueError, KeyError):
            continue
    return out


def grade(uses):
    """What the book knows of one method."""
    ok = [u for u in uses if u["ok"]]
    tu = [u["tu"] for u in ok] or [u["tu"] for u in uses]
    failing = len(uses) > 1 and not uses[-1]["ok"] and not uses[-2]["ok"]
    state = "retired" if failing else "proven" if len(uses) >= PROVEN and len(ok) / len(uses) >= PASS_RATE else "trial"
    return {"n": len(uses), "ok": len(ok), "tu": statistics.mean(tu), "sd": statistics.stdev(tu) if len(tu) > 1 else 0,
            "min": statistics.mean([u["min"] for u in ok or uses]), "state": state, "how": uses[-1].get("how", "")}


def best(kind, known):
    """The proven method that uses the fewest tokens; among about equal ones the fastest."""
    c = [(m, grade(u)) for (k, m), u in known.items() if k == kind]
    c = [x for x in c if x[1]["state"] == "proven"]
    if not c:
        return None
    low = min(g["tu"] for _, g in c)
    return min((x for x in c if x[1]["tu"] <= low * CLOSE), key=lambda x: x[1]["min"])


# ---------- the goal ----------

def number(value):
    m = re.search(r"-?\d[\d,]*\.?\d*", str(value or ""))
    return float(m.group().replace(",", "")) if m else None


def met(value, target):
    m = re.match(r"\s*(>=|<=|=|>|<)\s*(.+)", target)
    if not m:
        return clean(value).lower() == clean(target).lower()
    a, b = number(value), number(m.group(2))
    if a is None or b is None:
        return False
    return {">=": a >= b, "<=": a <= b, "=": a == b, ">": a > b, "<": a < b}[m.group(1)]


def distance(value, target):
    """How far a value is from the target, 0 = reached; None = not a number."""
    a, b = number(value), number(target)
    if a is None or b is None:
        return None
    return 0 if met(value, target) else abs(a - b)


def closed(job):
    return [s for s in job["steps"] if s.get("ok") is not None]


def drift(job):
    """(why the job left its course, the user must decide) - ("", False) = on course."""
    steps = closed(job)
    if not steps:
        return "", False
    last, fails = steps[-1], 0
    for s in reversed(steps):
        if s["ok"]:
            break
        fails += 1
    if fails >= 3:
        return f"{fails} steps failed in a row", True
    if fails:
        return "last step failed: " + (last.get("note") or "no reason given"), False
    far = [d for d in (distance(s.get("value"), job["target"]) for s in steps if s.get("value")) if d is not None]
    if last.get("value") and len(far) > 1 and far[-1] > min(far[:-1]):
        return f"the measure got worse ({last['value']}): undo that step first (git revert, no deletion)", False
    if last.get("value") and len(far) > 2 and far[-1] and min(far[-2:]) >= far[-3]:
        return f"2 steps without progress on the measure ({last['value']}, target {job['target']})", False
    if last.get("own", last["tu"]) > OVER * max(last["est_tu"], SMALL):
        return f"last step used {k(last.get('own', last['tu']))} TU, estimate was {k(last['est_tu'])}", False
    return "", False


def used(job):
    return sum(s.get("tu") or 0 for s in job["steps"]), sum(s.get("min") or 0 for s in job["steps"])


def limit(job):
    tu, minutes = used(job)
    if tu >= job["stop_tu"]:
        return f"{k(tu)} of {k(job['stop_tu'])} TU used"
    if minutes >= job["stop_min"]:
        return f"{minutes:.0f} of {job['stop_min']:.0f} minutes used"
    return ""


def k(n):
    return f"{n / 1000:.0f}k" if n >= 1000 else f"{n:.0f}"


# ---------- who is asked ----------

def decide(job, step, known):
    """Fills status, roles and by of a new step: the book first, an adviser only when the book cannot answer."""
    touch, uses = set(step["touch"]), known.get((step["kind"], step["method"]))
    g = grade(uses) if uses else None
    why, hard = drift(job)
    if touch & USER or hard:
        return step.update(status="stop", by="user", why=why if hard else "only the user may allow: " + ", ".join(sorted(touch & USER)))
    roles, proven = {TOUCH[t] for t in touch & RISK}, bool(g and g["state"] == "proven")
    if not proven and step["est_tu"] > SMALL:
        roles |= {TOUCH[t] for t in touch} or {"pm"}
    if why:
        roles.add("pm")
    if roles:
        return step.update(status="ask", by="advisers", roles=[r for r in ROLES if r in roles], why=why or ("" if proven else "new method" if not g else g["state"]))
    step.update(status="go", by="book" if proven else "small", why="")


def resolve(job, sid):
    """Status of what is waiting (a step or the review) after reading the advisers' verdicts. Changes `it` in place."""
    it = job.get("review") or (job["steps"][-1] if job["steps"] else None)
    if not it or it["status"] != "ask":
        return it
    got = verdicts(sid, it["asked"], it["roles"])
    it["answers"] = {r: {"v": a["v"], "text": a["text"]} for r, a in got.items()}
    it["_all"] = {r: a["all"] for r, a in got.items()}
    need = [r for r in it["roles"] if r != "km"]
    v = [it["answers"].get(r, {}).get("v", "") for r in need]
    if not all(v):
        return it                                              # someone has not answered yet
    if "STOP" in v:
        it["status"], it["why"] = "stop", next(a["text"] for a in it["answers"].values() if a["v"] == "STOP")
    elif "?" in v and (set(it.get("touch", [])) & RISK or job.get("review")):
        it["unclear"] = [r for r in need if it["answers"][r]["v"] == "?"]
    elif "CHANGE" in v and job.get("review"):
        it["status"] = "change"
    else:
        it["status"] = "go"
        for a in it["answers"].values():
            if a["v"] == "CHANGE":
                m = re.match(r"([a-z][a-z0-9-]{2,40})\s*:\s*(.+)", a["text"])
                if m:
                    it["method"] = m.group(1)
                it["how"] = clean(m.group(2) if m else a["text"])
    return it


def waiting(it):
    left = [r for r in it["roles"] if r != "km" and not it.get("answers", {}).get(r, {}).get("v")]
    if it.get("unclear"):
        return "no clear verdict, call again: " + ", ".join("super-" + r for r in it["unclear"])
    return "waiting for " + ", ".join("super-" + r for r in left)


def calls(it):
    risky = bool(set(it.get("touch", [])) & RISK)
    return "\n".join(f'CALL Agent super-{r}{" model=opus" if risky and r in ("pm", "infra") else ""} prompt="{"review" if it.get("review") else "step %d" % it["n"]}"'
                     for r in it["roles"])


# ---------- what an adviser reads (put in its context by the SubagentStart hook) ----------

def memory_file(role):
    return MEMORY / f"super-{role}" / "MEMORY.md"


def context(sid, agent_type):
    role = agent_type.removeprefix("super-")
    rec = session(sid)
    job = load(rec.get("job"), None) if rec.get("job") else None
    if role not in ROLES or not job:
        return ""
    try:
        own = memory_file(role).read_text(encoding="utf-8").strip()
    except OSError:
        own = "(empty)"
    tu, minutes = used(job)
    last = (closed(job) or [{}])[-1].get("value")
    out = [f"## Your memory\n{own}", f"## Goal\n{job['goal']}\nmeasure: {job['measure']} | target {job['target']} | now {last or 'not measured yet'}",
           f"used {k(tu)}/{k(job['stop_tu'])} TU, {minutes:.0f}/{job['stop_min']:.0f} min | project folder {job['dir']}"]
    done = [f"{s['n']}. {'ok' if s['ok'] else 'FAILED'} {s['kind']}/{s['method']}: {s['do']} | {k(s['tu'])} TU {s['min']:.0f} min"
            f"{' | ' + s['value'] if s.get('value') else ''}{' | ' + s['note'] if s.get('note') else ''}" for s in closed(job)]
    rv = job.get("review")
    if rv:
        out += ["## REVIEW of the finished job", "\n".join(done), "files:\n" + "\n".join(job["files"][:40]),
                f"diff: {rv['diff']}" if rv.get("diff") else "diff: none"]
        if rv.get("short"):
            out.append("worker says the target is not met: " + rv["short"])
        return "\n\n".join(out)
    s = job["steps"][-1]
    if done:
        out.append("## Last steps\n" + "\n".join(done[-3:]))
    known = [f"{m} {k(g['tu'])} TU {g['min']:.0f} min, {g['ok']}/{g['n']} ok, {g['state']}" for (kd, m), g in
             ((key, grade(u)) for key, u in book().items()) if kd == s["kind"]]
    out.append("## Method book, kind " + s["kind"] + "\n" + ("\n".join(known[:8]) or "(nothing yet)"))
    out.append(f"## STEP {s['n']} - is this way right, good, fast and cheap?\nwhat: {s['do']}\nhow ({s['method']}): {s['how']}\n"
               f"other way: {s.get('alt') or '-'}\ntouches: {', '.join(s['touch']) or '-'}\nestimate: {k(s['est_tu'])} TU, {s['est_min']:.0f} min\nproof: {s['proof']}"
               + (f"\nWHY YOU ARE ASKED: {s['why']}" if s.get("why") else ""))
    return "\n\n".join(out)


# ---------- notes and memories ----------

def remember(role, text, project):
    text, path = clean(text, 200), memory_file(role)
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        lines = []
    if not text or any(text in x for x in lines):
        return
    lines.append(f"- {text} ({project} {datetime.now():%y%m%d})")
    old = []
    while len("\n".join(lines).encode()) > MEM_BYTES and len(lines) > 1:
        old.append(lines.pop(0))
    if old:
        append(path.with_name("MEMORY.archive.md"), "\n".join(old) + "\n")     # moved, never lost
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def note(folder, head, text):
    """One line under # DECISIONS, # TRIED or # OPEN of notes.md."""
    path, heads = folder / "notes.md", ("DECISIONS", "TRIED", "OPEN")
    parts, cur = {h: [] for h in heads}, None
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                cur = line[2:].strip()
            elif line.strip() and cur in parts:
                parts[cur].append(line)
    except OSError:
        pass
    line = "- " + clean(text)
    if line in parts[head]:
        return
    parts[head].append(line)
    while sum(map(len, parts.values())) > NOTE_LINES:
        h = max(parts, key=lambda x: len(parts[x]))
        append(folder / "notes-archive.md", f"{h}: {parts[h].pop(0)}\n")
    folder.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(f"# {h}\n" + "\n".join(parts[h]) + "\n" for h in heads), encoding="utf-8")


def learn(job, it):
    """MEM / DECISION / TRIED / OPEN lines of the advisers go to their files. Advisers themselves cannot write."""
    for role, text in (it.pop("_all", None) or {}).items():
        n = 0
        for m in re.finditer(r"(?m)^\W{0,3}(MEM(?:\s+(pm|business|infra|km))?|DECISION|TRIED|OPEN):\s*(.+)$", text):
            n += 1
            if n > 8:
                break
            if m.group(1).startswith("MEM"):
                remember(m.group(2) if role == "km" and m.group(2) else role, m.group(3), job["project"])
            else:
                note(Path(job["folder"]), {"DECISION": "DECISIONS"}.get(m.group(1), m.group(1)), m.group(3))


# ---------- the job ----------

def git(project, *args):
    try:
        r = subprocess.run(["git", "-C", str(project), *args], capture_output=True, timeout=30)
        return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def write_job(job):
    for it in job["steps"] + ([job["review"]] if job.get("review") else []):
        it.pop("_all", None)
    save(Path(job["folder"]) / "job.json", job)
    tu, minutes = used(job)
    rows = "".join(f"| {s['n']} | {s['do']} | {'ผ่าน' if s['ok'] else 'ไม่ผ่าน'} | {s.get('value') or '-'} | {k(s['tu'])} | {s['min']:.0f} |\n" for s in closed(job))
    (Path(job["folder"]) / "goal.md").write_text(
        f"# เป้าหมาย\n{job['goal']}\n\nตัววัด: {job['measure']}\nเป้า: {job['target']}\nจุดหยุด: {job['stop_min']:.0f} นาที หรือ {k(job['stop_tu'])} TU\n"
        f"ใช้ไปแล้ว: {minutes:.0f} นาที, {k(tu)} TU\n\n| ขั้น | งาน | ผล | ค่าที่วัดได้ | TU | นาที |\n|---|---|---|---|---|---|\n{rows}", encoding="utf-8")


def current(sid):
    rec = session(sid)
    job = load(rec["job"], None) if rec.get("job") else None
    if not job:
        raise GateError('no job open: gate.py goal "<goal>" --measure ... --target ...')
    return job


def end_step(job, sid, a):
    """The measured result of the running step goes to the job and into the book."""
    s = job["steps"][-1] if job["steps"] else None
    if not s or s["status"] in ("done", "dropped"):
        return
    if s["status"] != "go":                                     # asked but never started
        s["status"] = "dropped"
        return
    if a.ok == a.fail:
        raise GateError(f"step {s['n']} is running: add --ok or --fail (with --value, --note) to end it")
    if a.fail and not a.note:
        raise GateError("--fail needs --note: what went wrong, one line")
    main, agents, own = spent(sid, s["asked"])
    files = []
    try:
        for line in touched_file(sid).read_text(encoding="utf-8").splitlines():
            t, _, name = line.partition("\t")
            if float(t) >= s["asked"] and name not in files:
                files.append(name)
    except (OSError, ValueError):
        pass
    s.update(status="done", ok=bool(a.ok), note=clean(a.note), value=clean(a.value, 40), tu=round(main + agents), ask_tu=round(agents), own=round(own),
             min=round((time.time() - s["asked"]) / 60, 1), end=time.time())
    job["files"] += [f for f in files if f not in job["files"]]
    write_book(job["project"], s, own)
    if not s["ok"]:
        note(Path(job["folder"]), "TRIED", f"{s['method']}: {s['do']} -> {s['note']}")


def write_book(project, s, own):
    append(STATE / "methods.jsonl", json.dumps({"at": datetime.now().isoformat(timespec="minutes"), "project": project, "kind": s["kind"],
           "method": s["method"], "how": s["how"], "tu": round(own), "min": s["min"], "ok": s["ok"]}, ensure_ascii=False) + "\n")


def check_touch(touch):
    bad = [t for t in touch if t not in TOUCH and t not in USER]
    if bad:
        raise GateError(f"--touch: {', '.join(bad)}? use " + ",".join([*TOUCH, *sorted(USER)]))


def cmd_quick(a, sid):
    """One small, safe change without a goal, an adviser or a review: asking would cost more than it can save."""
    rec = session(sid)
    if rec.get("job"):
        raise GateError("a job is open: gate.py next")
    q, fails = rec.get("quick"), rec.get("fails", 0)
    if q and not q.get("wrap") and (a.ok or a.fail):
        fails = 0 if a.ok else fails + 1
        if not user_spoke(sid, q["asked"], answers=False):     # otherwise other talk is in the numbers
            write_book(Path(rec["cwd"]).name, dict(q, ok=bool(a.ok), min=round((time.time() - q["asked"]) / 60, 1)), spent(sid, q["asked"])[2])
        put(sid, quick=None, fails=fails)
    if not a.do:
        if not (a.ok or a.fail):
            raise GateError("--do, --kind and --method are needed")
        return "OK"
    if not (a.kind and a.method):
        raise GateError("--kind and --method are needed")
    check_touch(a.touch)
    why = ("it touches " + ", ".join(sorted(set(a.touch) & (RISK | USER))) if set(a.touch) & (RISK | USER) else
           f"over {k(SMALL)} TU" if a.tu > SMALL else "it failed twice, do not force it" if fails >= 2 else "")
    if why:
        raise GateError(f"not a quick change ({why}): gate.py goal ...")
    if not rec:
        arm(sid, os.getcwd())
    put(sid, fails=fails, quick={"do": clean(a.do), "how": clean(a.how or a.do), "kind": a.kind, "method": a.method, "est_tu": a.tu, "asked": time.time()})
    return "GO quick" + hint(a.kind, a.method, a.tu, book())


def hint(kind, method, tu, known):
    top = best(kind, known)
    if not top or top[0] == method or top[1]["tu"] >= tu / CLOSE:
        return ""
    return f"\nBOOK: {top[0]} did this kind for {k(top[1]['tu'])} TU, {top[1]['min']:.0f} min ({top[1]['ok']}/{top[1]['n']} ok): {top[1]['how']}"


def cmd_goal(a, sid):
    project = Path(a.dir or os.getcwd()).resolve()
    folder = project / "docs" / "super"
    old = load(folder / "job.json", None)
    if old and old["status"] != "closed":
        raise GateError(f"a job is open here: {old['goal']} -> gate.py resume, or gate.py off")
    if a.stop_min <= 0 or a.stop_tu <= 0:
        raise GateError("--stop-min and --stop-tu must be above 0")
    job = {"id": f"{datetime.now():%y%m%d-%H%M}", "project": project.name, "dir": str(project), "folder": str(folder), "session": sid, "status": "open",
           "goal": clean(a.goal), "measure": clean(a.measure, 120), "target": clean(a.target, 60), "stop_min": a.stop_min, "stop_tu": a.stop_tu,
           "start": time.time(), "base": git(project, "rev-parse", "HEAD").strip(), "steps": [], "files": [], "review": None}
    write_job(job)
    arm(sid, project, folder / "job.json")
    return f"OK job {job['id']}. stop at {a.stop_min:.0f} min or {k(a.stop_tu)} TU. Now: gate.py next"


def cmd_straight(a, sid):
    """The order itself says how the result is accepted: goal and only step in one call, nobody asked before, one review of the code after.
    Measured 2026-12-31 (docs\\cmddash-compare): on such an order, asking before cost twice the tokens and found nothing more."""
    check_touch(a.touch)
    asks = set(a.touch) & (RISK | USER | {"db"})
    if asks:
        raise GateError(f"not straight, it touches {', '.join(sorted(asks))}: gate.py goal, then gate.py next, so that the right adviser is asked first")
    text = cmd_goal(a, sid).split(" Now:")[0]
    job = current(sid)
    job["straight"] = True
    job["steps"].append({"n": 1, "kind": a.kind, "method": a.method, "do": job["goal"], "how": clean(a.how), "alt": "", "proof": job["measure"], "touch": a.touch,
                         "est_tu": a.tu, "est_min": a.min, "asked": time.time(), "ok": None, "roles": [], "answers": {}, "status": "go", "by": "order", "why": ""})
    write_job(job)
    return text + " GO, all of it in one go. Then: gate.py done --ok --value ..."


def cmd_next(a, sid):
    job = current(sid)
    rv = job.get("review")
    if rv:
        resolve(job, sid)
        if rv["status"] == "ask":
            raise GateError("the review is not finished: " + waiting(rv))
        learn(job, rv)
        job.setdefault("reviews", []).append(rv)
        job["review"], job["status"] = None, "open"
    elif job["steps"]:
        learn(job, resolve(job, sid))
        end_step(job, sid, a)
    write_job(job)                                             # the measured end counts even when the new step is refused
    if limit(job):
        raise GateError(f"STOP POINT: {limit(job)}. gate.py done --short \"...\", or ask the user and then gate.py extend")
    check_touch(a.touch)
    past = [s for s in closed(job) if (s["kind"], s["method"]) == (a.kind, a.method)][-2:]
    if len(past) == 2 and not any(s["ok"] for s in past):
        raise GateError(f"{a.method} failed twice in this job. Do not force it: take another method")
    step = {"n": len(job["steps"]) + 1, "kind": a.kind, "method": a.method, "do": clean(a.do), "how": clean(a.how), "alt": clean(a.alt), "proof": clean(a.proof),
            "touch": a.touch, "est_tu": a.tu, "est_min": a.min, "asked": time.time(), "ok": None, "roles": [], "answers": {}}
    known = book()
    decide(job, step, known)
    job["steps"].append(step)
    write_job(job)
    cheaper = hint(a.kind, a.method, a.tu, known)
    if step["status"] == "stop":
        return f"STOP step {step['n']}: {step['why']}. Ask the user, then: gate.py user \"<decision>\""
    if step["status"] == "go":
        return f"GO step {step['n']} ({step['by']})" + cheaper
    return f"ASK step {step['n']}{': ' + step['why'] if step['why'] else ''}\n{calls(step)}" + cheaper


def cmd_done(a, sid):
    job = current(sid)
    if job.get("review"):
        raise GateError("the review is already asked: " + waiting(job["review"]))
    if not job["steps"]:
        raise GateError("nothing was done yet")
    learn(job, resolve(job, sid))
    end_step(job, sid, a)
    write_job(job)
    value = next((s["value"] for s in reversed(closed(job)) if s.get("value")), "")
    if not met(value, job["target"]) and not a.short:
        raise GateError(f"target {job['target']} not met (now {value or 'not measured'}): go on with next, or done --short \"why\"")
    touch = {t for s in closed(job) for t in s["touch"]}
    news = any(not s["ok"] or s["by"] == "advisers" for s in closed(job))
    roles = ["pm"] + (["infra"] if touch & RISK or "db" in touch else []) + (["km"] if news else [])
    diff = ""
    for name in git(job["dir"], "diff", "--name-only", "--relative", job["base"]).splitlines() if job["base"] else []:   # changed by a shell command
        path = Path(job["dir"]) / name.strip('"')
        if path.exists() and path.stat().st_mtime >= job["start"] and str(path) not in job["files"]:
            job["files"].append(str(path))
    names = [f for f in job["files"] if not re.search(r"(?i)(^|[\\/])\.env|secret|\.pem$|\.key$", f)]
    if job["base"] and names:
        text = SECRET.sub(lambda m: (m.group(1) or "") + "[masked]", git(job["dir"], "diff", job["base"], "--", *names))
        if text:
            path = STATE / "diff" / f"{job['project']}.patch"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text[:DIFF_BYTES] + ("\n... cut, read the files themselves" if len(text) > DIFF_BYTES else ""), encoding="utf-8")
            diff = str(path)
    job["status"] = "review"
    job["review"] = {"review": True, "status": "ask", "roles": roles, "asked": time.time(), "touch": sorted(touch), "diff": diff, "value": value,
                     "short": clean(a.short), "answers": {}}
    write_job(job)
    return "REVIEW\n" + calls(job["review"]) + "\nthen: gate.py close"


def cmd_close(a, sid):
    job = current(sid)
    rv = job.get("review")
    if not rv:
        raise GateError("run gate.py done first")
    resolve(job, sid)
    if rv["status"] == "ask":
        raise GateError(waiting(rv))
    if "km" in rv["roles"] and not rv["answers"].get("km", {}).get("v"):
        raise GateError("waiting for super-km")
    if a.fixed and job.get("straight") and rv["status"] == "change":      # small findings: the worker fixes and measures again, no second round
        if not met(a.value, job["target"]):
            raise GateError(f"measure again after the fix: --value (target {job['target']}, now {a.value or 'not measured'})")
        rv.update(status="go", fixed=clean(a.fixed), value=clean(a.value, 40))
    if rv["status"] != "go":
        asked = [r for r in job.get("reviews", []) if r["status"] == "change"]
        said = " | ".join(f"{r}: {x['text']}" for r, x in rv["answers"].items() if x["v"] in ("CHANGE", "STOP"))
        if rv["status"] == "stop" or len(asked) >= 2:
            raise GateError(f"the user decides ({said}). Ask, then: gate.py user \"<decision>\"")
        raise GateError(f"NOT DONE, fix {'it, prove it, then: gate.py close --fixed <what> --value <measured again>' if job.get('straight') else 'with gate.py next'}: {said}")
    learn(job, rv)
    main, agents, _ = spent(sid, rv["asked"])
    job.update(status="closed", end=time.time(), review_tu=round(main + agents), review_ask_tu=round(agents),
               reached=met(rv["value"], job["target"]))
    write_job(job)
    append(Path(job["folder"]) / "jobs.jsonl", json.dumps({key: job[key] for key in ("id", "goal", "measure", "target", "reached", "start", "end")}
           | {"value": rv["value"], "tu": used(job)[0] + job["review_tu"], "steps": len(closed(job))}, ensure_ascii=False) + "\n")
    disarm(sid)
    return report(job)


def report(job):
    steps, (tu, minutes) = closed(job), used(job)
    extra = job.get("review_tu") or 0
    ask = sum(s["ask_tu"] for s in steps) + (job.get("review_ask_tu") or 0)
    value = next((s["value"] for s in reversed(steps) if s.get("value")), "ยังไม่ได้วัด")
    by = {b: sum(s["by"] == b for s in steps) for b in ("book", "small", "order", "advisers", "user")}
    est, own = sum(s["est_tu"] for s in steps) or 1, sum(s.get("own", s["tu"]) for s in steps)
    known = book()
    new = sorted({f"{s['method']} ({grade(known[(s['kind'], s['method'])])['n']} ครั้ง)" for s in steps if (s["kind"], s["method"]) in known})
    return "\n".join([
        f"งาน: {job['goal']}",
        f"เป้าหมาย: {'ถึงเป้า' if met(value, job['target']) else 'ยังไม่ถึงเป้า'} | {job['measure']} = {value} (เป้า {job['target']})",
        f"ใช้: {minutes:.0f} นาที, {k(tu + extra)} TU (ผู้คุมใช้ {k(ask)} = {100 * ask / ((tu + extra) or 1):.0f}%) | งานล้วน {k(own)} TU = {own / est:.1f} เท่าของที่คาด",
        f"ขั้น: {len(steps)} (ผ่าน {sum(s['ok'] for s in steps)}) | ตำราตอบ {by['book']}, งานเล็ก {by['small']}, ถามผู้คุม {by['advisers']}, ผู้ใช้ตัดสิน {by['user']}",
        "ตำราวิธี: " + (", ".join(new) or "ไม่มี")])


def cmd_status(a, sid):
    job = current(sid)
    it, (tu, minutes) = resolve(job, sid), used(job)
    head = f"{job['goal']} | target {job['target']} | {k(tu)}/{k(job['stop_tu'])} TU {minutes:.0f}/{job['stop_min']:.0f} min | {len(closed(job))} steps done"
    if not it:
        return head + "\nno step yet: gate.py next"
    name = "review" if it.get("review") else f"step {it['n']}"
    return f"{head}\n{name}: {it['status']}" + (" - " + waiting(it) if it["status"] == "ask" else f" - how: {it['how']}" if it["status"] == "go" and it.get("how") else "")


def cmd_book(a, sid):
    rows = sorted(((kd, m, grade(u)) for (kd, m), u in book().items() if not a.which or kd == a.which), key=lambda r: (r[0], r[2]["tu"]))
    return "\n".join(f"{kd:7} {m:28} {g['n']:3}x ok {g['ok']:3}  {k(g['tu']):>6} TU (sd {k(g['sd'])}) {g['min']:5.1f} min  {g['state']}" for kd, m, g in rows) or "the book is empty"


def cmd_user(a, sid):
    """The user decided something no adviser may decide."""
    job = current(sid)
    it = resolve(job, sid)
    if not it or it["status"] not in ("stop", "change"):
        raise GateError("nothing is waiting for the user")
    if not user_spoke(sid, it["asked"]):
        raise GateError("the user has not answered since this question. Ask with AskUserQuestion first")
    learn(job, it)
    it.update(status="go", by="user", user=clean(a.decision))
    if not it.get("review"):
        it["asked"] = time.time()                              # waiting for the user is not work time
    write_job(job)
    note(Path(job["folder"]), "DECISIONS", "ผู้ใช้: " + a.decision)
    return "GO" + (": gate.py close" if it.get("review") else f" step {it['n']}")


def cmd_extend(a, sid):
    job = current(sid)
    since = max([s.get("end") or 0 for s in job["steps"]] or [job["start"]])
    if not (a.min or a.tu):
        raise GateError("--min or --tu")
    if not user_spoke(sid, since):
        raise GateError("the user has not agreed yet. Ask with AskUserQuestion first")
    job["stop_min"] += a.min
    job["stop_tu"] += a.tu
    write_job(job)
    return f"OK stop at {job['stop_min']:.0f} min or {k(job['stop_tu'])} TU"


def cmd_resume(a, sid):
    path = Path(a.dir or os.getcwd()).resolve() / "docs" / "super" / "job.json"
    job = load(path, None)
    if not job or job["status"] == "closed":
        raise GateError("no open job in this project")
    s = job["steps"][-1] if job["steps"] else None
    if s and s["status"] in ("go", "ask", "stop") and not job.get("review"):
        s["status"] = "dropped"                                # its tokens belong to another session: ask again
    if job.get("review"):
        job["review"], job["status"] = None, "open"
    job["session"] = sid
    write_job(job)
    arm(sid, job["dir"], path)
    return cmd_status(a, sid)


def cmd_off(a, sid):
    rec = session(sid)
    job = load(rec["job"], None) if rec.get("job") else None
    if job and job["status"] != "closed":
        if closed(job) and not user_spoke(sid, max([job["start"]] + [s["asked"] for s in job["steps"]])):
            raise GateError("a job is open: only the user can drop it. gate.py done --short \"...\" ends it in order")
        job.update(status="closed", end=time.time(), reached=False, dropped=True)
        write_job(job)
    disarm(sid)
    return "OK the job is dropped" + (". This session stays in the default mode: the user can type /xsuperagent ปิด" if rec.get("default") else ", the gate is off")


# ---------- for the hook ----------

def lock(sid):
    """"" = the running step may change things; else why not."""
    rec = session(sid)
    if not rec or rec.get("off"):
        return ""
    job = load(rec["job"], None) if rec.get("job") else None
    if not job:
        q = rec.get("quick")
        if not q or user_spoke(sid, q["asked"], answers=False):
            return ('ask before you change anything. One small safe change: gate.py quick --kind docs --method slug --do "...". '
                    'Anything else: gate.py goal "<goal>" --measure ... --target ...')
        own = 0 if q.get("wrap") else spent(sid, q["asked"])[2]
        return f"{k(own)} TU is no small change any more: gate.py goal ..." if own > OVER * SMALL else ""
    it = resolve(job, sid)
    if not it or it["status"] in ("done", "dropped"):
        return "no step is open: gate.py next ... (ask before you do)"
    if it.get("review"):
        if job.get("straight") and it["status"] == "change":
            return ""                                          # what the review found is fixed right away
        return "the job is in review: gate.py close, or gate.py next to fix what the review says"
    if it["status"] == "ask":
        return waiting(it)
    if it["status"] == "stop":
        return f"stopped: {it['why']}. Ask the user, then gate.py user"
    tu = spent(sid, it["asked"])[2]
    if tu > OVER * max(it["est_tu"], SMALL):
        return f"step {it['n']} used {k(tu)} TU, {OVER}x its estimate. Do not force it: end it with gate.py next --ok/--fail and a better way"
    return ""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def result(p):
        p.add_argument("--ok", action="store_true")
        p.add_argument("--fail", action="store_true")
        p.add_argument("--value", default="")
        p.add_argument("--note", default="")
    g = sub.add_parser("goal")
    t = sub.add_parser("straight")
    for p in (g, t):
        p.add_argument("goal")
        p.add_argument("--measure", required=True)
        p.add_argument("--target", required=True)
        p.add_argument("--stop-min", type=float, default=120)
        p.add_argument("--stop-tu", type=float, default=1_500_000)
        p.add_argument("--dir")
    t.add_argument("--kind", choices=KINDS, default="code")
    t.add_argument("--method", default="straight")
    t.add_argument("--how", default="")
    t.add_argument("--tu", type=float, required=True)
    t.add_argument("--min", type=float, required=True)
    t.add_argument("--touch", type=lambda s: [x.strip().lower() for x in s.split(",") if x.strip()], default=[])
    n, q = sub.add_parser("next"), sub.add_parser("quick")
    for p, must in ((n, True), (q, False)):
        result(p)
        p.add_argument("--do", required=must, default="")
        p.add_argument("--how", required=must, default="")
        p.add_argument("--kind", choices=KINDS, required=must)
        p.add_argument("--method", type=lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or ap.error("--method: a short English slug"), required=must)
        p.add_argument("--tu", type=float, required=must, default=10_000)
        p.add_argument("--touch", type=lambda s: [t.strip().lower() for t in s.split(",") if t.strip()], default=[])
    n.add_argument("--proof", required=True)
    n.add_argument("--min", type=float, required=True)
    n.add_argument("--alt", default="")
    d = sub.add_parser("done")
    result(d)
    d.add_argument("--short", default="")
    c = sub.add_parser("close")
    c.add_argument("--fixed", default="")
    c.add_argument("--value", default="")
    sub.add_parser("status")
    sub.add_parser("book").add_argument("which", nargs="?", choices=KINDS)
    sub.add_parser("user").add_argument("decision")
    e = sub.add_parser("extend")
    e.add_argument("--min", type=float, default=0)
    e.add_argument("--tu", type=float, default=0)
    sub.add_parser("resume").add_argument("--dir")
    sub.add_parser("off")
    a = ap.parse_args(argv)
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID") or ""
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    try:
        if not sid:
            raise GateError("run this from Claude Code (no session id)")
        print(globals()["cmd_" + a.cmd](a, sid))
        return 0
    except GateError as err:
        print(err, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
