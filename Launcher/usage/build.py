"""Makes the page "Command usage" of the Launcher: dashboard.html + data.json in <home>/state/usage.

    python build.py [--root P] [--state P] [--until ISO] [--out P]

The Launcher runs it when the menu is clicked (usageboard.py). It only reads: the transcripts Claude Code keeps on this PC
and the job files of /xsuperagent. Nothing leaves the PC, and no message text gets into the page: only times, counts and names.

a use      starts at a typed /xsuperagent, /xprojectmanager or /xresearch, or at the first answer of a session that works that
           way without typing (installer: "every tab"), and ends at the next use in the same session
TU         1 input token of Claude Opus 5.6; every other token is converted by its API price (tools/token_rate.py)
minutes    the time between the answers; a longer pause than 5 minutes counts as 5
program    the name the Launcher gives it (roots.py); a session somewhere else shows its folder
results    /xsuperagent: docs/super/jobs.jsonl of the program. /xprojectmanager: agents of the team that finished.
           /xresearch keeps none
"""
import argparse
import json
import os
import re
import sys
from bisect import bisect_left
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = HERE.parent.parent                     # the install: Launcher, tools, state
sys.path += [str(HERE.parent), str(HOME / "tools")]
import roots  # noqa: E402
import token_rate  # noqa: E402

TEAM = {"architect", "debugger", "programmer", "reviewer", "security", "tester"}     # the agents of /xprojectmanager
TEMPORARY = re.compile(r"(?i)-AppData-Local-Temp-|^[A-Z]--(?:Windows-)?Te?mp-")
COMMANDS = ("xsuperagent", "xprojectmanager", "xresearch")
TYPED = re.compile(r"<command-name>/(%s)</command-name>" % "|".join(COMMANDS))
GAP = 300                   # seconds: a longer pause between two answers counts as this much
RUNNING = 600               # seconds: a use whose last answer is nearer to `until` than this is still running
OLDEST, FAR = 1577836800, 4102444800     # 2020 and 2100: a record outside this is not a real one
TOKENS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
POOL_FROM = 50_000_000      # bytes: below this, starting worker processes costs more than it saves


def when(value, naive=timezone.utc):
    """Epoch seconds of an ISO text or a number, None when it is neither or no possible time."""
    try:
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            t = float(value)
        else:
            d = datetime.fromisoformat(value.replace("Z", "+00:00"))
            t = (d if d.tzinfo else d.replace(tzinfo=naive)).timestamp()
    except (AttributeError, TypeError, ValueError, OverflowError):
        return None
    return t if 0 <= t < FAR else None


def stamp(value, naive=timezone.utc):
    """Time of a record: an ISO text from 2020 on, else None."""
    t = when(value, naive) if isinstance(value, str) else None
    return t if t is not None and t >= OLDEST else None


def key(value, fallback):
    """Something hashable for an id of any type."""
    return value if isinstance(value, str) and value else json.dumps(value, sort_keys=True) if value else fallback


def label(value):
    """A short name that may be shown, "" for anything else."""
    return value if isinstance(value, str) and len(value) <= 80 and value.isprintable() and "@" not in value else ""


def answer_tu(usage, model):
    """(TU, priced); ValueError when a token count is not a possible one."""
    nested = usage.get("cache_creation") or {}
    if not isinstance(nested, dict) or not isinstance(model, (str, type(None))):
        raise ValueError
    for n in [usage.get(k) for k in TOKENS] + [nested.get("ephemeral_1h_input_tokens")]:
        if n is not None and (type(n) is not int or not 0 <= n < 10 ** 9):
            raise ValueError
    c = token_rate.convert(usage, model or "")
    return c["tu"], c["priced"]


def plain(path):
    """The name Claude Code gives the transcript folder of a path: all but letters and digits become "-"."""
    return re.sub(r"[^A-Za-z0-9]", "-", path)


@lru_cache(None)
def fits(cwd, folder):
    """Was a session of this transcript folder started here? Claude Code cuts a long name after 200 characters."""
    a, b = plain(cwd).lower(), folder.lower()
    return a == b or len(a) > 200 and b.startswith(a[:200])


@lru_cache(None)
def folders():
    return roots.everything()


_names = {}


def program(cwd, folder=""):
    """The Launcher's name of the program at this path. A place outside the project folders shows its path, a temporary one
    the name Claude Code gave it (the page makes that short). `folder` is all there is when the transcripts hold no path."""
    if cwd:
        p = Path(cwd)
        r = next((r for r in folders() if r["path"] in p.parents), None)
        name = roots.key(r, p.relative_to(r["path"]).as_posix()) if r else plain(cwd) if TEMPORARY.search(plain(cwd)) else str(p)
    else:
        heads = [(r, plain(os.path.join(r["path"], ""))) for r in folders()]
        name = next((roots.key(r, folder[len(h):]) for r, h in heads if folder.lower().startswith(h.lower())), folder)
    return _names.setdefault(name.casefold(), name)         # Windows: Shop and shop are one folder


def job_files(uses):
    """docs/super/jobs.jsonl of every program below the project folders, and of every place a counted session was in."""
    places = [Path(u["_cwd"]) for u in uses if u["_cwd"]]
    for r in folders():
        for deep in ("", "*/", "*/*/"):
            try:
                places += [p.parents[2] for p in r["path"].glob(deep + "docs/super/jobs.jsonl")]
            except OSError:                   # a folder this user may not open
                continue
    found = {os.path.normcase(p): p / "docs" / "super" / "jobs.jsonl" for p in reversed(places)}
    return [found[k] for k in sorted(found)]


def agent_note(path):
    """(role, finished) of an agent: Claude Code writes them next to its transcript."""
    try:
        d = json.loads(path.with_suffix(".meta.json").read_text(encoding="utf-8"))
        return label(d.get("agentType")), d.get("finished") is True
    except (OSError, ValueError, AttributeError):
        return "", False


def iso(t):
    """Local time of this PC."""
    return datetime.fromtimestamp(t).astimezone().isoformat(timespec="seconds")


def rows(path):
    """(records, number of broken lines) of a jsonl file; a missing or unreadable file has none."""
    good, bad = [], 0
    try:
        with open(path, "rb") as f:
            for line in f:
                if line.strip():
                    try:
                        r = json.loads(line)
                    except (ValueError, RecursionError):
                        r = None
                    if isinstance(r, dict):
                        good.append(r)
                    else:
                        bad += 1
    except OSError:
        pass
    return good, bad


def said(message):
    """What the message itself says; tool results may quote a command and do not count."""
    content = message.get("content")
    if isinstance(content, str):
        return content
    return "\n".join(b["text"] for b in (content if isinstance(content, list) else []) if isinstance(b, dict) and b.get("type") == "text" and isinstance(b.get("text"), str))


def keep(answers, mid, t, tu):
    old = answers.get(mid)
    answers[mid] = [min(t, old[0]), max(tu, old[1])] if old else [t, tu]


def scan(job):
    """One transcript, everything before `until`: answers {id: [first time, highest TU]}, typed commands, first time."""
    path, until = job
    folder = Path(path).parent.name
    out = {"answers": {}, "typed": [], "pm": False, "cwd": None, "first": None, "bad": 0, "odd": 0, "unpriced": set()}
    records, out["bad"] = rows(path)
    for i, r in enumerate(records):
        kind = r.get("type")
        if out["cwd"] is None and isinstance(r.get("cwd"), str) and fits(r["cwd"], folder):
            out["cwd"] = r["cwd"]
        if kind == "agent-setting" and r.get("agentSetting") == "projectmanager":
            out["pm"] = True
        t, m = stamp(r.get("timestamp")), r.get("message")
        if t is None:
            out["odd"] += kind in ("assistant", "user")
            continue
        if out["first"] is None:
            out["first"] = t
        if t >= until or not isinstance(m, dict):
            continue
        if kind == "assistant" and isinstance(m.get("usage"), dict) and m["usage"] and m.get("model") != "<synthetic>":
            try:
                tu, priced = answer_tu(m["usage"], m.get("model"))
            except (TypeError, ValueError, AttributeError):
                out["odd"] += 1
                continue
            if not priced:
                out["unpriced"].add(label(m.get("model")) or "ไม่ระบุรุ่น")
            keep(out["answers"], key(m.get("id"), key(r.get("uuid"), f"{path}:{i}")), t, tu)
        elif kind == "user" and not r.get("isSidechain"):
            hit = TYPED.search(said(m))
            if hit:
                out["typed"].append((t, key(r.get("uuid"), f"{path}:{i}"), hit[1]))
    return out


def scan_all(paths, until):
    jobs = [(str(p), until) for p in paths]
    if sum(os.path.getsize(p) for p, _ in jobs if os.path.exists(p)) < POOL_FROM:
        return [scan(j) for j in jobs]
    with ProcessPoolExecutor(min(8, os.cpu_count() or 1)) as pool:
        return list(pool.map(scan, jobs, chunksize=4))


def read_states(folder):
    out, bad = {}, 0
    for p in sorted(Path(folder).glob("*.json")):
        try:
            s = json.loads(p.read_text(encoding="utf-8-sig"))
        except (ValueError, OSError, RecursionError):
            s = None
        if isinstance(s, dict):
            out[p.stem] = s
        else:
            bad += 1
    return out, bad


def default_start(main, state):
    """(start, command) of a session that entered a mode without a typed command, or None."""
    times = sorted(t for t, _ in main["answers"].values())
    found = None
    if main["pm"]:
        found = (times[0], "xprojectmanager") if times else None
    elif state and state.get("default") is True and state.get("off") != "user":
        since = when(state.get("since"))
        since = when(state.get("at")) if since is None else since
        later = [t for t in times if since is not None and t >= since]
        found = (later[0], "xsuperagent") if later else None
    if found and any(t <= found[0] for t, _, _ in main["typed"]):
        return None
    return found


def collect(root, state, until):
    """(uses, project of every session, health). Keys with _ are dropped before writing."""
    paths = sorted(Path(root).glob("*/*.jsonl"), key=str)
    mains = scan_all(paths, until)
    states, bad_states = read_states(state)
    known = {p.parent: m["cwd"] for p, m in zip(paths, mains) if m["cwd"]}
    cwds = {p: m["cwd"] or known.get(p.parent) for p, m in zip(paths, mains)}
    where = {p: program(cwds[p], p.parent.name) for p in paths}
    seen, starts = set(), {}
    for p, m in zip(paths, mains):
        mine = []
        for t, uid, command in m["typed"]:
            if uid not in seen:
                seen.add(uid)
                mine.append((t, command, "typed"))
        d = default_start(m, states.get(p.stem))
        if d:
            mine.append((*d, "default"))
        if mine:
            starts[p] = sorted(mine)
    agent_paths = {p: sorted((p.with_suffix("") / "subagents").glob("agent-*.jsonl"), key=str) for p in starts}
    flat = [a for p in starts for a in agent_paths[p]]
    agents = dict(zip(flat, scan_all(flat, until)))
    uses = []
    for p, m in zip(paths, mains):
        if p not in starts:
            continue
        answers = {k: list(v) for k, v in m["answers"].items()}
        for a in agent_paths[p]:
            for mid, (t, tu) in agents[a]["answers"].items():
                keep(answers, mid, t, tu)
        line = sorted(answers.values())
        times = [t for t, _ in line]
        begun = [agents[a]["first"] for a in agent_paths[p] if agents[a]["first"] is not None]
        for i, (t0, command, how) in enumerate(starts[p]):
            t1 = starts[p][i + 1][0] if i + 1 < len(starts[p]) else until
            lo, hi = bisect_left(times, t0), bisect_left(times, t1)
            uses.append({"at": iso(t0), "command": command, "how": how, "session": p.stem, "project": where[p],
                         "tu": round(sum(tu for _, tu in line[lo:hi])),
                         "minutes": round(sum(min(GAP, b - a) for a, b in zip(times[lo:hi], times[lo + 1:hi])) / 60, 1),
                         "agents": sum(t0 <= t < t1 for t in begun), "answers": hi - lo,
                         "last_answer": iso(times[hi - 1]) if hi > lo else None,
                         "status": "running" if hi > lo and until - times[hi - 1] < RUNNING else "stopped", "outcome": None, "_from": t0, "_to": t1,
                         "_cwd": cwds[p], "_agents": [(agents[a]["first"], a) for a in agent_paths[p] if agents[a]["first"] is not None and t0 <= agents[a]["first"] < t1]})
    uses.sort(key=lambda u: (u["_from"], u["session"], u["command"]))
    scans = mains + list(agents.values())
    health = {"files": len(scans) + len(states), "bad_lines": sum(s["bad"] for s in scans) + bad_states,
              "bad_files": sum(s["bad"] > 0 for s in scans) + bad_states, "odd_records": sum(s["odd"] for s in scans), "unpriced": sorted(set().union(*(s["unpriced"] for s in scans)))}
    return uses, {p.stem: where[p] for p in paths}, health


def outcomes(state, uses, projects, until):
    """Results against the goal, one row per job (or per day of a team session). Free text of the sources is left out."""
    found, health = [], {"bad_lines": 0, "bad_files": 0, "odd_records": 0, "sources": {}}

    ends = [(re.split(r"[\\/:]", p)[-1].casefold(), p) for p in sorted(set(projects.values()))]
    names = {e: p if sum(e == x for x, _ in ends) == 1 else "" for e, p in ends}        # the method book knows the last part only

    def load(key, paths):
        out = []
        for p in paths:
            good, bad = rows(p)
            health["bad_lines"] += bad
            health["bad_files"] += bad > 0
            out += [(p, r) for r in good]
        health["sources"][key] = len(out)
        return out

    def link(command, t, test):
        # the last use of a session stays open until `until`: of several open ones the latest start is meant
        return next((u for u in reversed(uses) if u["command"] == command and u["_from"] <= t < u["_to"] and test(u)), None)

    def add(command, t, project, done, total, use, job=None, who=None):
        found.append({"at": iso(t), "command": command, "project": project, "session": use["session"] if use else None,
                      "job": job, "who": who, "done": done, "total": total, "linked": bool(use)})
        if use:
            o = use["outcome"] = use["outcome"] or {"done": 0, "total": 0}
            o["done"] += done
            o["total"] += total

    for p, r in load("jobs", job_files(uses)):
        t, end = when(r.get("start"), None), when(r.get("end"), None)
        if t is None or t < OLDEST or not isinstance(r.get("reached"), bool) or (end is not None and end < t):
            health["odd_records"] += 1
            continue
        if (end or t) >= until:
            continue
        project = program(str(p.parents[2]))
        add("xsuperagent", t, project, int(r["reached"]), 1, link("xsuperagent", t, lambda u: u["project"] == project), label(r.get("id")))

    team, count = {}, 0
    for use in uses:
        for t, path in use["_agents"] if use["command"] == "xprojectmanager" else []:
            role, finished = agent_note(path)
            if role not in TEAM:
                continue
            count += 1
            g = team.setdefault((iso(t)[:10], use["at"], use["session"]), [t, use["project"], 0, 0, use])
            g[2] += finished
            g[3] += 1
    health["sources"]["team"] = count
    for t, project, done, total, use in team.values():
        add("xprojectmanager", t, project, done, total, use)

    steps = []
    for _, r in load("methods", [Path(state) / "methods.jsonl"]):
        t, name = stamp(r.get("at"), None), label(r.get("project"))
        if t is None or not isinstance(r.get("ok"), bool):
            health["odd_records"] += 1
        elif t < until:
            steps.append({"at": iso(t), "project": names.get(name.casefold(), name), "ok": r["ok"]})
    found.sort(key=lambda o: (o["at"], o["command"], o["project"] or "", o["session"] or "", o["job"] or "", o["who"] or ""))
    return found, steps, health


def build(root, state, until, out):
    uses, projects, health = collect(root, Path(state) / "sessions", until)
    results, steps, more = outcomes(state, uses, projects, until)
    for k in ("bad_lines", "bad_files", "odd_records"):
        health[k] += more[k]
    health["sources"] = more["sources"]
    data = {"until": iso(until), "last_day": iso(until - 0.001)[:10], "commands": list(COMMANDS), "uses": [{k: v for k, v in u.items() if k[0] != "_"} for u in uses],
            "outcomes": results, "steps": steps, "health": health}
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    page = (HERE / "template.html").read_text(encoding="utf-8")
    inline = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    (out / "dashboard.html").write_text(page.replace("/*DATA*/", inline), encoding="utf-8", newline="\n")
    return data


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=token_rate.ROOT, help="transcripts of Claude Code")
    ap.add_argument("--state", default=HOME / "state" / "super", help="what the gate of /xsuperagent keeps")
    ap.add_argument("--until", help="ISO 8601; without an offset it is local time")
    ap.add_argument("--out", default=HOME / "state" / "usage")
    a = ap.parse_args(argv)
    until = when(a.until, None) if a.until else datetime.now().timestamp()
    if until is None or until < OLDEST:
        ap.error("--until is not a possible ISO 8601 time")
    d = build(a.root, a.state, until, a.out)
    print(f"{len(d['uses'])} uses, {len(d['outcomes'])} result rows, {d['health']['bad_lines']} broken lines, until {d['until']}")


if __name__ == "__main__":
    main()
