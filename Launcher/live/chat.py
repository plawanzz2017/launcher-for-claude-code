# -*- coding: utf-8 -*-
r"""PM <-> agent conversation of a team session, for the dashboard's conversation panel.

Nothing is stored here: Claude Code already keeps every message (English) in the session and
subagent transcripts. This only reads what was appended
since the last pass, so a 4 s watch stays cheap.

    user <-> PM    typed prompts, PM text           (main transcript)
    PM -> agent    Agent prompt, SendMessage        (main transcript)
    agent -> PM    SubagentHandback, SendMessage    (subagent transcript)
    agent          what it says while it works      (subagent transcript)
Everything is shown as written.
"""
import json
import os
import re
from datetime import datetime

FIRST_READ = 6_000_000      # bytes of an existing transcript read on the first pass
KEEP_FILE = 200             # messages kept per transcript
MAX_SENTENCES = 400         # per message (popup = full text); the rest is counted in "more"
SHORT = 110                 # characters of the comic bubble text
RECENT_RUNS = 12            # only the most recently active runs can hold the newest messages
MAX_CHARS = 2000            # per sentence
KEEP_PROMPTS = 50           # times of user prompts per transcript (where the current job starts)
SECRET = [
    (re.compile(r"(?i)\b([\w-]*(?:password|passwd|pwd|secret|token|api[_-]?key))(\"?\s*[=:]\s*\"?)([^\s\"';,]{6,})"), r"\1\2[masked]"),
    (re.compile(r"(?i)\b(bearer\s+)[\w.~+/=-]{12,}"), r"\1[masked]"),
    (re.compile(r"\b(?:sk-[\w-]{16,}|gh[pousr]_\w{20,}|\d{8,}:[\w-]{30,})"), "[masked]"),
    (re.compile(r"(://[^\s:/@]+:)[^\s@/]+@"), r"\1[masked]@"),
]
NOISE = re.compile(r"```.*|[\s|:`~=_*─-]+")          # code fence, table rule, separator
# end of a sentence: . ! ? then a space and a new start; not after e.g. / i.e. / vs. / etc.
SPLIT = re.compile(r"(?<=[.!?])(?<!e\.g\.)(?<!i\.e\.)(?<!vs\.)(?<!etc\.)\s+(?=[A-Z\"'`(\[])")


def sentences(text):
    """Plain sentences of a markdown message (secrets masked)."""
    for rx, to in SECRET:
        text = rx.sub(to, text)
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line or NOISE.fullmatch(line):
            continue
        line = re.sub(r"^(?:#{1,6}|[-*+>])\s+", "", line).replace("**", "")
        out += [s[:MAX_CHARS] + ("…" if len(s) > MAX_CHARS else "") for s in SPLIT.split(line) if s.strip()]
    return out


def short(summary, s):
    """Bubble text: the sender's own summary, else the first sentences that say something."""
    text = (sentences(str(summary or "")) or [""])[0]
    for x in [] if text else s:
        text = f"{text} {x}".strip()
        if len(text) >= 40:
            break
    if len(text) <= SHORT:
        return text
    cut = text[:SHORT].rsplit(" ", 1)[0]                 # Thai has few spaces: keep the hard cut then
    return (cut if len(cut) > SHORT * 0.6 else text[:SHORT]).rstrip(",;: ") + "…"


def prompt_text(content):
    """What the user typed: "/cmd args" for a slash command, no injected blocks."""
    if isinstance(content, list):
        content = "\n".join(c.get("text") or "" for c in content if isinstance(c, dict) and c.get("type") == "text")
    text = re.sub(r"(?s)<system-reminder.*?</system-reminder[^>]*>", "", str(content or ""))
    name = re.search(r"<command-name>(.*?)</command-name>", text)
    if name:
        args = re.search(r"(?s)<command-args>(.*?)</command-args>", text)
        text = f"{name.group(1)} {args.group(1) if args else ''}"
    return re.sub(r"</?pasted_content[^>]*>", "", text).strip()


# ---- research jobs (/xresearch): which box an agent belongs to, and what kind of job a session runs
RESEARCH = ("scientist",)      # the agents /xresearch sends out: one box for all of them
ORDERS = {"/xresearch": "research", "/xprojectmanager": "program", "/xpcb": "", "/xsuperagent": "super"}      # "" = back to the session's own way
SUPER = ("super-pm", "super-business", "super-infra", "super-km")      # advisers of /xsuperagent; its worker is the session itself
KINDS = ("program", "research", "super")


def _readable(text):
    text = " ".join(str(text or "").split())[:40]
    return text[:1].upper() + text[1:]


def team_of(agent):
    """The team a box belongs to: one of KINDS."""
    return "research" if agent in RESEARCH else "super" if agent in SUPER else "program"


def foreign(agent, kind):
    """An agent of another team that a page of this kind does not show (a research page keeps the programmers)."""
    return team_of(agent) != kind and (kind == "super" or team_of(agent) != "program")


def role_of(agent_type, prompt, roles, desc=""):
    """(box key, readable name, does it show which team works) of a dispatched agent. An ordinary agent of Claude Code has no
    box of its own: /xresearch sends them out, and there they are drawn together under their type."""
    agent_type = str(agent_type or "general-purpose")
    if agent_type in SUPER or agent_type in roles:
        return agent_type, "", True
    return "scientist", _readable(agent_type.replace("-", " ")), False


def session_kind(orders, runs, default="program", since=0):
    """One of KINDS: default is how the session works without an order (orders before `since` ms are history); the newest of the user's orders and the team dispatches wins."""
    marks = list(orders) + [(r["start"], team_of(r["agent"]))
                            for r in runs if r.get("proof", True)]
    marks = [m for m in marks if m[0] >= since]
    return max(marks)[1] or default if marks else default


def _ms(ts):
    try:
        return int(datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp() * 1000)
    except (AttributeError, ValueError):
        return None


def parse(rec, role, roles_by_id, roles):
    """Messages in one transcript record. role = whose transcript it is."""
    content = (rec.get("message") or {}).get("content")
    t = _ms(rec.get("timestamp"))
    if rec.get("type") == "user" and role == "projectmanager" and (rec.get("origin") or {}).get("kind") == "human":
        s = sentences(prompt_text(content))
        return [{"t": t, "from": "user", "to": role, "short": short("", s), "s": s[:MAX_SENTENCES],
                 "more": max(0, len(s) - MAX_SENTENCES)}] if s and t is not None else []
    if rec.get("type") != "assistant":
        return []
    if not isinstance(content, list) or t is None:
        return []
    out = []

    def add(to, text, summary="", to_name=""):
        s = sentences(str(text or ""))
        if s:
            out.append({"t": t, "from": role, "to": to, "short": short(summary, s), "s": s[:MAX_SENTENCES], "more": max(0, len(s) - MAX_SENTENCES),
                        **({"to_name": to_name} if to_name else {})})

    for c in content:
        if not isinstance(c, dict):
            continue
        if c.get("type") == "text":
            add("user" if role == "projectmanager" else "", c.get("text"))
        elif c.get("type") == "tool_use":
            inp = c.get("input") or {}
            if c.get("name") == "Agent":
                to, name, _ = role_of(inp.get("subagent_type"), inp.get("prompt"), roles, inp.get("description"))
                if to:
                    add(to, inp.get("prompt"), inp.get("description"), name)
            elif c.get("name") == "SubagentHandback":
                add("projectmanager", inp.get("message"))
            elif c.get("name") == "SendMessage":
                to = roles_by_id.get(str(inp.get("to") or "")) or ("projectmanager" if role != "projectmanager" else "")
                if to:                                  # PM writing to another session is not team talk
                    add(to, inp.get("message"), inp.get("summary"), roles_by_id.get("name:" + str(inp.get("to") or ""), ""))
    return out


_files = {}                 # path -> {"pos": bytes consumed, "msgs": [...], "cut": started mid-file}


def read(path, role, roles_by_id, roles):
    """Messages of a transcript; only complete lines appended since the last call are parsed."""
    key = str(path)
    try:
        size = os.path.getsize(path)
    except OSError:
        return []
    st = _files.get(key)
    if st is None or size < st["pos"]:
        st = _files[key] = {"pos": max(0, size - FIRST_READ), "msgs": [], "prompts": [], "orders": [],
                            "cut": size > FIRST_READ}
    if size > st["pos"]:
        try:
            with open(path, "rb") as f:
                f.seek(st["pos"])
                data = f.read(size - st["pos"])
        except OSError:
            return st["msgs"]
        end = data.rfind(b"\n") + 1                     # a half-written last line waits for the next pass
        lines = data[:end].splitlines()
        if end and st["cut"]:
            lines, st["cut"] = lines[1:], False         # the first line is incomplete
        for line in lines:
            if b'"assistant"' not in line and b'"human"' not in line:
                continue
            try:
                rec = json.loads(line)
                got = parse(rec, role, roles_by_id, roles)
                if role == "projectmanager":
                    st["orders"] += [(m["t"], ORDERS[m["s"][0].split()[0]]) for m in got
                                     if m["from"] == "user" and m["s"][0].split()[0] in ORDERS]
                st["msgs"] += got
                st["prompts"] += [m["t"] for m in got if m["from"] == "user"]
            except (ValueError, AttributeError, TypeError):
                continue
        st["pos"] += end
        st["msgs"], st["prompts"] = st["msgs"][-KEEP_FILE:], st["prompts"][-KEEP_PROMPTS:]
        st["orders"] = st["orders"][-KEEP_PROMPTS:]
    return st["msgs"]


def prompts(main):
    """Times (ms) of the user's prompts in a session already read by session_chat."""
    return list((_files.get(str(main)) or {}).get("prompts") or [])


def orders(main):
    """(time, kind) of the /x orders of a session already read."""
    return list((_files.get(str(main)) or {}).get("orders") or [])


def ids(runs):
    """What read() needs to name the receiver of a SendMessage."""
    return {**{r["id"]: r["agent"] for r in runs}, **{"name:" + r["id"]: r["name"] for r in runs if r.get("name")}}


def job_start(times, runs):
    """Start of the current job: the newest user prompt sent while no agent was running.
    A question typed in the middle of a job does not hide the team working on it."""
    for t in sorted(times, reverse=True):
        if not any(r["start"] < t < (r["end"] or r["last"] + 1) for r in runs):
            return t
    return min(times, default=0)


def session_chat(main, runs, roles, since, limit=10, kind="program"):
    """Newest `limit` messages of a session after `since` (ms), oldest first.
    Agents of another team are left out."""
    by_id = ids(runs)
    msgs = list(read(main, "projectmanager", by_id, roles))
    for r in sorted(runs, key=lambda r: -r["last"])[:RECENT_RUNS]:
        if r["last"] >= since:
            path = main.with_suffix("") / "subagents" / f"agent-{r['id']}.jsonl"
            extra = {"task": r["task"], **({"from_name": r["name"]} if r.get("name") else {})}
            msgs += [dict(m, **extra) for m in read(path, r["agent"], by_id, roles)]
    msgs = [m for m in msgs if not any(w not in ("user", "projectmanager", "", None) and foreign(w, kind) for w in (m["from"], m["to"]))]
    return sorted((m for m in msgs if m["t"] >= since), key=lambda m: m["t"])[-limit:]
