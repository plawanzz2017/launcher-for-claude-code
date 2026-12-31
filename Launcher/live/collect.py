# -*- coding: utf-8 -*-
r"""Live state of the programs in your project folders -> <home>/state/live/data.js, read by index.html next to this file.

    python collect.py                          once
    python collect.py --watch 4 --parent PID   every 4 s until the process PID (the Launcher, which starts this) has ended

It only reads, and only what belongs to the folders switched on in the Launcher (launcher.config.json):
Claude Code's transcripts <claude>/projects/<folder>/<session>.jsonl + <session>/subagents (who runs, since when, what it
was asked, a question waiting for you), <program>/*_Project_Checklist.xlsx (tasks, times, parked questions),
<program>/docs/super + <home>/state/super (goal and method book of /xsuperagent), <program>/docs/research (documents of
/xresearch). Nothing leaves this PC.
"""
import argparse
import json
import os
import re
import sys
import time
import zlib
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import chat  # noqa: E402
import roots  # noqa: E402 - the Launcher's own list of project folders

HOME = HERE.parents[1]                       # the install: Launcher, tools, state
PROJECTS = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"
SUPER = HOME / "state" / "super"             # what the gate of /xsuperagent writes
OUT = HOME / "state" / "live" / "data.js"
ROLES = ["projectmanager", "architect", "programmer", "debugger", "reviewer", "security", "tester"]
CHAT_MAX = 10               # messages per project: the popup shows 10, the comic the last 4
SESSION_HOURS = 24          # a team session idle longer than this is history
RUNNING_QUIET_MIN = 30      # unfinished subagent silent this long = stalled, not running
OPTS_RE = re.compile(r"ตัวเลือก \((ข้อเดียว|หลายข้อ)\):((?:\n\d+\) [^\n]+)+)")   # worklog.py ask --option


def question_opts(note):
    m = OPTS_RE.search(str(note or "").replace("\r", "").replace("_x000D_", ""))
    if not m:
        return {"opts": [], "multi": False}
    return {"opts": [re.sub(r"^\d+\) ", "", s).split(" | ")[0].strip() for s in m[2].strip().split("\n")], "multi": m[1] == "หลายข้อ"}


TASK_RE = re.compile(r"\b([A-Z]{1,4}\d{1,3}-\d{1,3}|RQ-\d{1,4})\b")   # RQ-001 = research question
LOCAL = datetime.now().astimezone().tzinfo
def iso_ms(ts):
    try:
        return int(datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp() * 1000)
    except Exception:
        return None


_ht = {}


def head_tail(path, tail=65536):
    """First and last complete JSON lines of a jsonl file, cheaply (cached by size)."""
    try:
        sig = (str(path), os.path.getsize(path), tail)
    except OSError:
        return None, None
    if sig in _ht:
        return _ht[sig]
    res = _head_tail(path, tail)
    _ht[sig] = res
    return res


def _head_tail(path, tail):
    first = last = None
    try:
        with open(path, "rb") as f:
            for line in f:
                try:
                    first = json.loads(line)
                    if first.get("timestamp"):
                        break
                except Exception:
                    continue
            f.seek(0, 2)
            size = f.tell()
            f.seek(max(0, size - tail))
            lines = f.read().splitlines()
        for line in reversed(lines):
            try:
                rec = json.loads(line)
            except Exception:
                continue
            if rec.get("timestamp"):
                last = rec
                break
    except OSError:
        pass
    return first, last


_dispatch = {}


def dispatch_record(path):
    """First `type: user` record of a subagent transcript: its prompt, stamped with the dispatch (the lines
    before it can be attachments stamped with the session start). Never changes, so read once."""
    key = str(path)
    if key not in _dispatch:
        try:
            with open(path, "rb") as f:
                for line, _ in zip(f, range(40)):
                    try:
                        rec = json.loads(line) if b'"user"' in line else {}
                    except ValueError:
                        continue
                    if rec.get("type") == "user" and rec.get("timestamp"):
                        _dispatch[key] = rec
                        break
        except OSError:
            pass
    return _dispatch.get(key)


def tail_records(path, tail=400000):
    try:
        with open(path, "rb") as f:
            f.seek(0, 2)
            start = max(0, f.tell() - tail)
            f.seek(start)
            lines = f.read().splitlines()[1 if start else 0:]   # mid-file: the first line is cut
    except OSError:
        return []
    out = []
    for line in lines:
        try:
            out.append(json.loads(line))
        except Exception:
            pass
    return out


# ------------------------------------------------------------------ projects
_folders = [None, []]
_cand = [0.0, {}]
CAND_TTL = 120              # programs are looked for this often; a big folder that takes long to read less often
SKIP_DIRS = {"node_modules", "worktrees", "backup", "backups"}
IDLE_TTL = 60               # a program nobody works on is re-read this often
IDLE_BUDGET = 1.5           # seconds per pass for those: many checklists must not delay the live ones
_idle = {}                  # low path -> (time, view)


def folders():
    """The project folders switched on in the Launcher; read again when its config file changed."""
    try:
        at = roots.CONFIG.stat().st_mtime_ns
    except OSError:
        at = 0
    if at != _folders[0] and (not at or roots.config()):        # {} = the file is being replaced: next pass
        _folders[:] = [at, [r["path"] for r in roots.active()]]
        _cand[0] = 0.0
    return _folders[1]


def candidate_projects():
    """Every program: a folder with a checklist, at most 3 levels below a project folder."""
    level = folders()
    if time.time() < _cand[0]:
        return _cand[1]
    began, found = time.time(), {}
    for depth in range(4):                       # 0 = the project folders themselves: no program
        below = []
        for folder in level:
            try:
                with os.scandir(folder) as entries:
                    for e in entries:
                        if e.name.endswith("_Project_Checklist.xlsx"):
                            if depth and not e.name.startswith("~$"):
                                found[str(folder).lower()] = Path(folder)
                        elif depth < 3 and not e.name.startswith((".", "_", "$")) and e.name.lower() not in SKIP_DIRS and e.is_dir(follow_symlinks=False):
                            below.append(e.path)
            except OSError:
                continue
        level = below
    now = time.time()
    _cand[:] = [now + max(CAND_TTL, 60 * (now - began)), found]
    return found


def cwd_project(cwd, projects):
    """Program a session belongs to = where it was opened: the known folder holding its cwd, else the cwd."""
    if not cwd:
        return None
    p = Path(cwd)
    top = next((r for r in folders() if r in p.parents), None)
    if top is None:
        return None                              # a project folder itself or outside: no program
    for q in (p, *p.parents):
        if q == top:
            break
        if str(q).lower() in projects:
            return projects[str(q).lower()]
    return p if p.is_dir() else None


def live_id(folder):
    """Name of a program on the page, the same as xpm_live_id of launcher.py. The number keeps folders apart whose names differ
    only in letters that are not a-z."""
    low = str(folder).lower()
    return re.sub(r"[^a-z0-9]+", "-", low).strip("-") + "-%08x" % zlib.crc32(low.encode("utf-8"))


def transcript_folders():
    """Claude's transcript folders of the project folders (it names them after the path); the others are not opened."""
    want = tuple(re.sub(r"[^A-Za-z0-9]", lambda m: "-" * (1 + (ord(m[0]) > 0xFFFF)), str(r).rstrip("\\/") + "/").lower() for r in folders())
    try:
        with os.scandir(PROJECTS) as entries:
            return [Path(e.path) for e in entries if want and e.name.lower().startswith(want)]
    except OSError:
        return []


COMMANDS = {"xsuperagent": "super", "xprojectmanager": "program", "xresearch": "research"}
_teams = [None, list(COMMANDS.values())]


def teams():
    """The ways of working this install has, first the one a tab uses when you order nothing (install.json)."""
    try:
        at = (HOME / "install.json").stat().st_mtime_ns
        if at != _teams[0]:
            d = json.loads((HOME / "install.json").read_text(encoding="utf-8"))
            have, on = [k for c, k in COMMANDS.items() if c in d.get("commands", [])], d.get("components", [])
            if not {"super", "program"} & set(have):
                have.insert(0, "program")
            first = "super" if "superdefault" in on and "teamdefault" not in on else "program"
            _teams[:] = [at, sorted(have, key=lambda k: k != first)]
    except (OSError, ValueError, AttributeError, TypeError):
        pass                                     # no installer ran here, or it writes the file right now
    return _teams[1]


_cwds = {}


def session_cwd(main):
    """cwd of a session (first record that has one)."""
    key = str(main)
    if key not in _cwds:
        cwd = ""
        try:
            with open(main, "rb") as f:
                for line, _ in zip(f, range(60)):
                    if b'"cwd"' in line:
                        try:
                            cwd = json.loads(line).get("cwd") or ""
                        except ValueError:
                            continue
                        if cwd:
                            break
        except OSError:
            return ""
        if not cwd:
            return ""                            # just created: look again next pass
        _cwds[key] = cwd
    return _cwds[key]


def plain_sessions(skip):
    """Recent sessions that dispatched no team agent: the user talking with the PM."""
    horizon = time.time() - SESSION_HOURS * 3600
    for main in (f for d in transcript_folders() for f in d.glob("*.jsonl")):
        try:
            if main not in skip and main.stat().st_mtime >= horizon:
                yield main, session_cwd(main)
        except OSError:
            continue


def team_sessions(now_ms):
    """(main jsonl, cwd, [subagent runs]) for every session that sent out agents."""
    out = []
    horizon = time.time() - SESSION_HOURS * 3600
    for sub in (s for d in transcript_folders() for s in d.glob("*/subagents")):
        main = sub.parent.with_suffix(".jsonl")
        try:
            if not main.exists() or main.stat().st_mtime < horizon:
                continue
        except OSError:
            continue
        runs = []
        for meta_p in sub.glob("agent-*.meta.json"):
            try:
                meta = json.loads(meta_p.read_text(encoding="utf-8"))
            except Exception:
                continue
            kind_of_agent = str(meta.get("agentType") or "")
            jl = meta_p.with_name(meta_p.name.replace(".meta.json", ".jsonl"))
            first, last = head_tail(jl)
            first = dispatch_record(jl) or first
            desc = meta.get("description") or ""
            prompt = chat.prompt_text(((first or {}).get("message") or {}).get("content"))
            role, name, proof = chat.role_of(kind_of_agent, prompt, ROLES, desc)
            start = iso_ms((first or {}).get("timestamp", "")) or int(meta_p.stat().st_mtime * 1000)
            end = iso_ms((last or {}).get("timestamp", "")) or start
            finished = bool(meta.get("finished"))
            quiet_min = (now_ms - end) / 60000
            state = "done" if finished else ("run" if quiet_min < RUNNING_QUIET_MIN else "stall")
            m = TASK_RE.search(desc)
            runs.append({"id": meta_p.name[len("agent-"):-len(".meta.json")], "agent": role, "task": m.group(1) if m else "", "desc": desc[:90],
                         "start": start, "end": None if state == "run" else end,
                         "last": end, "state": state, "model": (meta.get("model") or "")[7:13],
                         **({"name": name, "proof": proof} if role in chat.RESEARCH else {}),
                         **({"gp": True} if role in chat.RESEARCH else {})})
        if runs:
            # an unfinished agent of a session that went quiet was cut off, not stalled
            try:
                main_last = main.stat().st_mtime * 1000
            except OSError:
                main_last = 0
            for r in runs:
                if r["state"] == "stall" and (now_ms - main_last > RUNNING_QUIET_MIN * 60000
                                              or now_ms - r["last"] > 2 * 3600_000):
                    r["state"], r["end"] = "lost", r["last"]
            first, _ = head_tail(main, tail=4096)
            out.append((main, (first or {}).get("cwd") or "", runs))
    return out


# ------------------------------------------------------------------ PM session
_pm = {}


def pm_state(main, now_ms):
    try:
        sig = (str(main), os.path.getsize(main))
    except OSError:
        sig = None
    if sig in _pm:
        st = dict(_pm[sig])
        if st["state"] != "ask":
            st["state"] = _work_state(st["last"], st.get("doing"), now_ms)
        return st
    st = _pm_state(main, now_ms)
    _pm[sig] = st
    return st


def _pm_state(main, now_ms):
    recs = [r for r in tail_records(main) if r.get("type") in ("user", "assistant")]
    last_ms = iso_ms(recs[-1]["timestamp"]) if recs else None
    pending, tools = {}, {}
    for r in recs:
        content = (r.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for c in content:
            if c.get("type") == "tool_use" and c.get("name") == "AskUserQuestion":
                pending[c.get("id")] = (r.get("timestamp"), [
                    {"q": q.get("question", ""), "opts": [o.get("label", "") for o in q.get("options", [])]}
                    for q in (c.get("input") or {}).get("questions", [])])
            elif c.get("type") == "tool_use" and c.get("name") not in ("Agent", "Task"):
                inp = c.get("input") or {}
                what = inp.get("description") or inp.get("subagent_type") or inp.get("command") or inp.get("file_path") or ""
                tools[c.get("id")] = {"tool": str(c.get("name") or ""), "what": str(what)[:160],
                                      "since": iso_ms(r.get("timestamp"))}
            elif c.get("type") == "tool_result":
                pending.pop(c.get("tool_use_id"), None)
                tools.pop(c.get("tool_use_id"), None)
    if pending:
        ts, qs = list(pending.values())[-1]
        return {"state": "ask", "since": iso_ms(ts), "last": last_ms, "questions": qs}
    # a tool the PM runs itself (long Bash: tests, build) writes nothing until it ends: still work
    doing = list(tools.values())[-1] if tools else None
    return {"state": _work_state(last_ms, doing, now_ms), "since": None, "last": last_ms,
            "questions": [], "doing": doing}


PM_TOOL_MAX_MIN = 120       # a tool "open" longer than this = the session died mid-call


def _work_state(last_ms, doing, now_ms):
    if doing and (now_ms - (doing["since"] or 0)) / 60000 < PM_TOOL_MAX_MIN:
        return "work"
    idle = (now_ms - last_ms) / 60000 if last_ms else 1e9
    return "work" if idle < 3 else "idle" if idle < 30 else "off"


# ------------------------------------------------------------------ checklist
_wb_cache = {}


def checklist(proj):
    files = sorted(proj.glob("*_Project_Checklist.xlsx"))
    if not files:
        return None
    path = files[0]
    try:
        mt = path.stat().st_mtime
    except OSError:
        return None
    hit = _wb_cache.get(str(path))
    if hit and hit[0] == mt:
        return hit[1]
    try:
        import openpyxl
        wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    except Exception:
        return hit[1] if hit else None
    tasks, questions = [], []
    for ws in wb.worksheets:
        if not re.match(r"^02_Task_List(?:_\d+)?$", ws.title):
            continue
        for row in ws.iter_rows(min_row=5, max_row=400, max_col=14, values_only=True):
            tid = row[0]
            if not tid:
                continue
            tid = str(tid)
            status = str(row[5] or "")
            if tid.startswith("Q-"):
                if "Done" not in status:
                    questions.append({"id": tid, "q": str(row[2] or ""), "assumed": str(row[13] or ""), **question_opts(row[8])})
                continue
            if row[3] == "Milestone":
                continue
            st = ("done" if "Done" in status else "prog" if "Progress" in status
                  else "block" if "Blocked" in status else "todo")
            def num(v):
                try:
                    return float(v or 0)
                except (TypeError, ValueError):
                    return 0.0
            full = 4000 if st == "block" else 0          # read by the user in the "รอคุณ" list; its newest line is last
            tasks.append({"id": tid, "step": str(row[1] or ""), "task": str(row[2] or "")[:full or 120],
                          "status": st, "note": str(row[8] or "")[:full or 160], "owner": str(row[9] or ""),
                          "est": num(row[10]), "act": num(row[11])})
    wb.close()
    res = {"file": path.name, "tasks": tasks, "questions": questions}
    _wb_cache[str(path)] = (mt, res)
    return res


# ------------------------------------------------------------------ artifacts
FM_RE = re.compile(r"\A---\s*\n(.*?)\n---", re.S)


def artifacts(proj):
    out = []
    work = proj / "docs" / "work"
    if not work.exists():
        return out
    for md in work.glob("*/*.md"):
        if re.search(r"\.loop\d+\.md$", md.name):
            continue                                  # frozen copy of an earlier loop
        try:
            head = md.read_text(encoding="utf-8", errors="replace")[:1500]
        except OSError:
            continue
        m = FM_RE.match(head)
        if not m:
            continue
        fm = {}
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                fm[k.strip()] = v.strip()
        out.append({"task": md.parent.name, "file": md.name, "agent": fm.get("agent", md.stem),
                    "status": fm.get("status", ""), "verdict": fm.get("verdict", ""),
                    "loop": fm.get("loop", ""), "important": fm.get("important", ""),
                    "high": fm.get("high", ""), "critical": fm.get("critical", ""),
                    "failed": fm.get("failed", ""), "mtime": int(md.stat().st_mtime * 1000)})
    return out


def _bad(a):
    def n(k):
        try:
            return int(str(a.get(k) or "0").split()[0])
        except ValueError:
            return 0
    if a["status"] in ("failed", "blocked", "partial"):
        return f"{a['agent']} {a['status']}"
    if n("critical") or n("high"):
        return f"security high/critical {n('critical') + n('high')}"
    if n("important"):
        return f"review important {n('important')}"
    if n("failed"):
        return f"test failed {n('failed')}"
    v = a["verdict"].lower()
    if v and any(w in v for w in ("ไม่ปลอดภัย", "fail", "reject", "ไม่ผ่าน")):
        return f"{a['agent']}: {a['verdict']}"
    return ""


# ------------------------------------------------------------------ assemble
def paper(proj, since):
    """The newest document in docs/research written after `since` (ms), or None. /xresearch puts its result there."""
    try:
        with os.scandir(proj / "docs" / "research") as entries:
            docs = [(int(e.stat().st_mtime * 1000), e.name) for e in entries if e.name.lower().endswith((".html", ".md")) and e.is_file()]
    except OSError:
        return None
    at, name = max(docs, default=(0, ""))
    return {"at": at, "name": name} if at and at >= since else None


def research_extra(proj, sessions, runs, job, now_ms):
    """(start of the job, what the research boxes show)."""
    extra = {}
    # a research job starts at /xresearch: the user's answers on the way do not empty the team
    asked = [t for s in sessions for t, k in s["orders"] if k == "research"]
    job = max(asked) if asked else min((r["start"] for r in runs if r["agent"] in chat.RESEARCH), default=job)
    this_job = [r for r in runs if r["state"] == "run" or r["start"] >= job]
    # the current research question: the newest run of the job that names one, whatever its role
    extra["question"] = next((r["task"] for r in reversed(this_job) if r["task"].startswith("RQ-")), "")
    chosen = {}
    for r in runs:
        # numbered ones stay for a day (a new order keeps the earlier questions' team); others per job
        stays = r in this_job or r["task"].startswith("RQ-") and (r["end"] or now_ms) > now_ms - 24 * 3600_000
        if r["agent"] == "scientist" and stays:
            chosen[r["id"]] = {"name": r["desc"] or r["name"], "task": r["task"],
                                 "state": {"run": "run", "done": "done"}.get(r["state"], "bad")}
    extra["scientists"] = list(chosen.values())
    extra["paper"] = paper(proj, job)
    return job, extra


def own_way(sid):
    """(how a session works when the user orders nothing, since when in ms)."""
    try:
        rec = json.loads((SUPER / "sessions" / f"{sid}.json").read_text(encoding="utf-8"))
        if rec.get("default") and not rec.get("off"):
            return "super", int((rec.get("since") or rec.get("at") or 0) * 1000)
    except (OSError, ValueError, AttributeError, TypeError):
        pass
    return "program" if "program" in teams() else teams()[0], 0


_book = [None, []]


def method_book():
    """The method book of /xsuperagent (every program together), read again only when it changed."""
    try:
        at = (SUPER / "methods.jsonl").stat().st_mtime
        if at != _book[0]:
            if str(HOME / "tools" / "super") not in sys.path:
                sys.path.append(str(HOME / "tools" / "super"))
            import gate
            _book[:] = [at, [{"kind": k, "method": m, **{x: g[x] for x in ("n", "ok", "state", "how")}, "tu": round(g["tu"]), "min": round(g["min"], 1)}
                             for (k, m), g in ((key, gate.grade(uses)) for key, uses in gate.book().items())]]
    except Exception:                         # no book yet, or a half-written line: the page shows none
        return _book[1]
    return _book[1]


def super_extra(proj, sessions, job):
    """(start of the job, what the boxes of /xsuperagent show) from docs/super of the program."""
    folder = proj / "docs" / "super"
    try:
        j = json.loads((folder / "job.json").read_text(encoding="utf-8"))
        steps = [s for s in j["steps"] if s.get("ok") is not None]
        last = j.get("review") or (j["steps"][-1] if j["steps"] else {})
        now = {"goal": j["goal"], "measure": j["measure"], "target": j["target"], "status": j["status"], "reached": j.get("reached"),
               "value": next((s["value"] for s in reversed(steps) if s.get("value")), ""), "start": int(j["start"] * 1000),
               "tu": sum(s["tu"] for s in steps), "min": round(sum(s["min"] for s in steps)), "stop_tu": j["stop_tu"], "stop_min": j["stop_min"],
               "by": {b: sum(s.get("by") == b for s in steps) for b in ("book", "small", "order", "advisers", "user")},
               "fails": sum(not s["ok"] for s in steps), "steps": len(steps),
               "step": {"n": last.get("n"), "do": last.get("do", ""), "status": last.get("status", ""), "why": last.get("why", ""),
                        "review": bool(last.get("review")), "roles": last.get("roles", [])}}
    except (OSError, ValueError, KeyError, TypeError):
        now = None
    past = []
    try:
        for line in (folder / "jobs.jsonl").read_text(encoding="utf-8").splitlines()[-20:]:
            r = json.loads(line)
            past.append({**{k: r.get(k) for k in ("id", "goal", "measure", "target", "value", "reached", "steps")}, "tu": round(r["tu"]),
                         "at": int(r["end"] * 1000), "min": round((r["end"] - r["start"]) / 60)})
    except (OSError, ValueError, KeyError, TypeError):
        pass
    asked = [t for s in sessions for t, k in s["orders"] if k == "super"]
    return max(asked, default=now["start"] if now else job), {"super": now, "jobs": past, "book": method_book()}


def other_team(kind, sessions, now_ms, proj=None):
    """A team the page is NOT drawing, for its switch: runs, chat and lead of the last day; None = it did nothing."""
    res = kind == "research"
    runs = sorted((r for s in sessions for r in s["runs"] if chat.team_of(r["agent"]) == kind and (res or not r.get("gp"))), key=lambda r: r["start"])
    own = [s for s in sessions if s["kind"] == kind]
    sup = super_extra(proj, sessions, 0) if kind == "super" and proj else None
    if not runs and not own and not (sup and (sup[1]["super"] or sup[1]["jobs"])):
        return None
    pm = max((s["pm"] for s in own), key=lambda p: p["last"] or 0, default={"state": "off", "since": None, "last": None, "questions": []})
    msgs = [m for s in own for m in s["chat"]] + [m for s in sessions if s["kind"] != kind for m in s["chat"] + s.get("aside", [])
                                                  if any(w not in ("user", "projectmanager", "") and chat.team_of(w) == kind for w in (m["from"], m["to"] or ""))]
    job, extra = chat.job_start([t for s in own for t in s["prompts"]], runs), {}
    if sup:
        job, extra = sup
    if res:
        job, extra = research_extra(proj, sessions, runs, job, now_ms)
    return {**extra, "kind": kind, "job": job, "pm": pm, "runs": [r for r in runs if (r["end"] or now_ms) > now_ms - 24 * 3600_000],
            "chat": sorted(msgs, key=lambda m: m["t"])[-CHAT_MAX:]}


def project_view(proj, sessions, now_ms):
    runs = [r for s in sessions for r in s["runs"]]
    runs.sort(key=lambda r: r["start"])
    # several sessions in one program: the most recently active one decides which team is drawn
    newest = max(sessions, default=None, key=lambda s: max([s["pm"]["last"] or 0] + [r["last"] for r in s["runs"]]))
    kind = newest["kind"] if newest else teams()[0]          # nothing ran yet: the default way
    runs = [r for r in runs if not chat.foreign(r["agent"], kind)]
    pm = {"state": "off", "since": None, "last": None, "questions": []}
    for s in sessions:                       # the most recently active PM session wins
        st = s["pm"]
        if st["state"] == "ask" or (st["last"] or 0) > (pm["last"] or 0) and pm["state"] != "ask":
            pm = st
    cl = checklist(proj) or {"file": "", "tasks": [], "questions": []}
    tasks = cl["tasks"]
    done = [t for t in tasks if t["status"] == "done"]
    open_ = [t for t in tasks if t["status"] in ("todo", "prog")]
    est_d = sum(t["est"] for t in done if t["est"] and t["act"])
    act_d = sum(t["act"] for t in done if t["est"] and t["act"])
    ratio = min(3.0, max(0.3, act_d / est_d)) if est_d else 1.0
    remain_h = sum(t["est"] for t in open_) * ratio
    # parallelism = agent-minutes per wall minute over the last 3 h of this project
    since = now_ms - 3 * 3600_000
    busy = sum(min(r["end"] or now_ms, now_ms) - max(r["start"], since)
               for r in runs if (r["end"] or now_ms) > since)
    par = max(1.0, busy / (3 * 3600_000)) if busy else 1.0
    finish = now_ms + int(remain_h / par * 3600_000) if remain_h else None
    arts = artifacts(proj)
    latest = {}
    for a in sorted(arts, key=lambda a: a["mtime"]):
        latest[(a["task"], a["agent"])] = a
    open_ids = {t["id"] for t in tasks if t["status"] != "done"}
    errors, waiting = [], []
    # a blocked task is parked for the user by the PM rules (gate, 3-loop dispute, a human-only
    # step): it waits on the user, it is not a failure nobody handles
    for t in tasks:
        if t["status"] == "block":
            qs = [q for q in cl["questions"] if t["id"] in q["q"] or t["id"] in q["assumed"]]
            waiting.append({"task": t["id"], "title": t["task"], "text": t["note"] or t["task"],
                            "question": (qs[0]["id"] + " " + qs[0]["q"]) if qs else "",
                            "opts": qs[0].get("opts", []) if qs else [], "multi": bool(qs and qs[0].get("multi"))})
    for (task, agent), a in latest.items():
        why = _bad(a)
        if why and task in open_ids:
            errors.append({"kind": "gate", "task": task, "text": why, "at": a["mtime"]})
    done_ids = {t["id"] for t in tasks if t["status"] == "done"}
    for r in runs:
        if r["state"] == "stall" and r["task"] in done_ids:
            r["state"], r["end"] = "lost", r["last"]      # its task closed anyway: a leftover
    for r in runs:
        if r["state"] == "stall":
            errors.append({"kind": "stall", "task": r["task"],
                           "text": f"{r.get('name') or r['agent']} เงียบไป {int((now_ms - r['last']) / 60000)} นาที (ยังไม่จบ)"})
    active = pm["state"] != "off" or any(r["state"] == "run" for r in runs)
    events = []
    for r in runs:
        ev = {"agent": r["agent"], "task": r["task"], "desc": r["desc"], **({"name": r["name"]} if r.get("name") else {})}
        events.append({"t": r["start"], "what": "start", **ev})
        if r["end"] and r["state"] == "done":
            events.append({"t": r["end"], "what": "done", **ev})
    events.sort(key=lambda e: -e["t"])
    n = len(tasks)
    job = chat.job_start([t for s in sessions for t in s["prompts"]], runs)
    extra = {"kind": kind}
    if kind == "research":
        job, more = research_extra(proj, sessions, runs, job, now_ms)
        extra.update(more)
    if kind == "super":
        job, more = super_extra(proj, sessions, job)
        extra.update(more)
    extra["others"] = {k: o for k in chat.KINDS if k != kind and (o := other_team(k, sessions, now_ms, proj))}
    return {
        **extra,
        "id": live_id(proj),
        "name": proj.name, "dir": str(proj),
        "active": active, "finished": bool(tasks) and len(done) == len(tasks), "team": bool(sessions),
        "job": job,
        "pm": pm,
        "progress": {"total": n, "done": len(done), "prog": sum(t["status"] == "prog" for t in tasks),
                     "block": sum(t["status"] == "block" for t in tasks),
                     "todo": sum(t["status"] == "todo" for t in tasks),
                     "pct": round(100 * len(done) / n, 1) if n else 0},
        "eta": {"remain_h": round(remain_h, 1), "ratio": round(ratio, 2), "par": round(par, 1), "finish": finish},
        "tasks": tasks, "questions": cl["questions"], "errors": errors[:30], "waiting": waiting,
        "runs": [r for r in runs if (r["end"] or now_ms) > now_ms - 24 * 3600_000],
        "chat": sorted((m for s in sessions for m in s["chat"]), key=lambda m: m["t"])[-CHAT_MAX:],
        "events": events[:40], "workbook": cl["file"],
    }


def collect():
    now_ms = int(time.time() * 1000)
    for c in (_ht, _dispatch, _pm, chat._files):           # keyed by file size: old keys pile up in a long watch
        if len(c) > 5000:
            c.clear()
    projects = candidate_projects()
    by_proj = {}
    team = team_sessions(now_ms)
    found = []
    for main, cwd, runs in team:
        proj = cwd_project(session_cwd(main) or cwd, projects)
        found.append((main, runs, proj))
    found += [(main, [], cwd_project(cwd, projects)) for main, cwd in plain_sessions({t[0] for t in team})]
    for main, runs, proj in found:
        if proj is None:
            continue
        chat.read(main, "projectmanager", chat.ids(runs), ROLES)
        orders = chat.orders(main)
        # an ordinary agent is shown only when it was sent out for /xresearch
        runs = [r for r in runs if not r.get("gp") or max((o for o in orders if o[0] <= r["start"]), default=(0, ""))[1] == "research"]
        kind = chat.session_kind(orders, runs, *own_way(main.stem))
        by_proj.setdefault(str(proj).lower(), (proj, []))[1].append(
            {"runs": runs, "pm": pm_state(main, now_ms), "kind": kind,
             "chat": chat.session_chat(main, runs, ROLES, now_ms - SESSION_HOURS * 3600_000, CHAT_MAX, kind),
             # what other teams said earlier in this session, for their side of the switch
             "aside": [m for k in {chat.team_of(r["agent"]) for r in runs} - {kind, "program"}
                       for m in chat.session_chat(main, runs, ROLES, now_ms - SESSION_HOURS * 3600_000, 200, k)],
             "prompts": chat.prompts(main), "orders": orders})
    views = [project_view(p, s, now_ms) for p, s in by_proj.values()]
    # every other program: the Launcher shows this page for all of them
    idle = {low: proj for low, proj in projects.items() if low not in by_proj}
    until = time.time() + IDLE_BUDGET
    for low in sorted(idle, key=lambda k: _idle.get(k, (0,))[0]):
        if time.time() > until or time.time() - _idle.get(low, (0,))[0] < IDLE_TTL:
            break
        _idle[low] = (time.time(), project_view(idle[low], [], now_ms))
    views += [_idle[low][1] for low in idle if low in _idle]
    rank = {"ask": 0, "work": 1, "idle": 2, "off": 3}
    views.sort(key=lambda v: (not any(r["state"] == "run" for r in v["runs"]) and rank[v["pm"]["state"]] > 1,
                              rank[v["pm"]["state"]], v["name"]))
    return {"generated": now_ms, "teams": teams(), "projects": views}


def write(data):
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text("window.__LIVE=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n",
                   encoding="utf-8")
    for i in range(5):                    # Windows refuses the replace while a page is reading data.js
        try:
            return os.replace(tmp, OUT)
        except PermissionError:
            if i == 4:
                raise
            time.sleep(0.05)


def waiter(pid):
    """wait(seconds) -> True when the process that started this one has ended. It holds that process open, so its number
    given to another program later cannot be mistaken for it."""
    if not pid:
        return lambda seconds: time.sleep(seconds)
    import ctypes
    k = ctypes.WinDLL("kernel32")
    k.OpenProcess.restype, k.WaitForSingleObject.argtypes = ctypes.c_void_p, (ctypes.c_void_p, ctypes.c_uint32)
    handle = k.OpenProcess(0x00100000, False, pid)                       # SYNCHRONIZE: may wait for it, nothing else
    return lambda seconds: not handle or k.WaitForSingleObject(handle, int(seconds * 1000)) == 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--watch", type=float, default=0, help="seconds between refreshes (0 = once)")
    ap.add_argument("--parent", type=int, default=0, help="end when this process has ended")
    args = ap.parse_args(argv)
    wait, said = waiter(args.parent), ""
    while True:
        try:
            write(collect())
        except Exception as exc:              # a half-written transcript must not kill the loop
            if repr(exc) != said:             # the same trouble every 4 s must not fill the log
                said = repr(exc)
                print(f"{datetime.now():%Y-%m-%d %H:%M:%S} collect failed: {said}", file=sys.stderr, flush=True)
            if not args.watch:
                raise
        if not args.watch:
            return 0
        if wait(args.watch):
            return 0


if __name__ == "__main__":
    sys.exit(main())
