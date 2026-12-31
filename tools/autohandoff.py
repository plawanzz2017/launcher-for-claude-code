# -*- coding: utf-8 -*-
"""Continuous-work mode: /xautohandoff keeps working through the project checklist, also after /clear.

    python autohandoff.py on|off|status [--dir <project>]
    python autohandoff.py hook --event session-start      (Claude Code hook, JSON on stdin)
    python autohandoff.py hook --event prompt             (the same; not used when skill_gate.py asks first and calls order())

on = the next session in that project gets the instructions of the mode again by itself. A forgotten mode
ends after TTL_HOURS. State: state/autohandoff.json in the install folder.

A long run in one of the three ways: "/xsuperagent ยาวๆ <work>", "/xprojectmanager ยาวๆ <work>", "/xresearch เร็ว | ยาวๆ <topic>"
("nonstop" is the same word). The three buttons on the Flow page write exactly this. The mode is on from that prompt, and after
every compaction the session gets the rules of its way back.
"""
import argparse
import json
import mmap
import os
import re
import sys
import time
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
STATE = HOME / "state" / "autohandoff.json"
COMMAND = HOME / "kit" / ".claude" / "commands" / "xautohandoff.md"
TTL_HOURS = 24
# the word stands right after the command and its choices; anywhere else it is a word of the order
LONG_ORDER = re.compile(r"\s*(?:<pasted_content[^>]*>\s*)?/(xsuperagent|xprojectmanager|xresearch)\s+(?:[^|\n]{1,200}\|\s*){0,2}"
                        r"(?:(?:ต่อ|continue|testbug|test|debug|review|security|uat|mockup)\s+)?(?:ยาว\s?ๆ|nonstop\b)\s*(.*)", re.S | re.I)
# typed by the user, or started by claude from a pasted order; the same words quoted in a tool result have \\" there
TYPED = re.compile(rb'"(?:content|text)":"<command-message>[^<]*</command-message>\\n<command-name>/(xsuperagent|xprojectmanager|xresearch)</'
                   rb'|"name":"Skill","input":\{"skill":"(xsuperagent|xprojectmanager|xresearch)"')
WAYS = {
    "xsuperagent": "One job per task, by the rules of /xsuperagent.\n",
    "xprojectmanager": "Lead the team by the rules of /xprojectmanager; what you would ask the user is written down, not asked.\n",
    "xresearch": "One topic is one task, no checklist needed. Take the sub-questions you would recommend. The finished draft waits for the "
                 "user: say so and never approve it yourself.\n",
}
NO_ORDER = "No work was named: do the open tasks of the checklist. If there are none, say so in one line and turn the mode off.\n"


def key(path) -> str:
    return str(Path(path).resolve()).casefold()


def load() -> dict:
    try:
        d = json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        d = {}
    now = time.time()
    return {"projects": {k: v for k, v in (d.get("projects") or {}).items() if now - v.get("at", 0) < TTL_HOURS * 3600}}


def save(d: dict):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(d, indent=1), encoding="utf-8")


def cmd_on(args) -> int:
    d = load()
    had = d["projects"].get(key(args.dir)) or {}
    # the way the user chose outlives a second `on` by the session itself
    d["projects"][key(args.dir)] = {"at": time.time(), **({"by": had["by"]} if had.get("by") else {})}
    save(d)
    print("AUTOHANDOFF ON  %s (%d h)" % (Path(args.dir).resolve(), TTL_HOURS))
    return 0


def cmd_off(args) -> int:
    d = load()
    had = d["projects"].pop(key(args.dir), None)
    save(d)
    print("AUTOHANDOFF OFF" if had else "AUTOHANDOFF was not on")
    return 0


def cmd_status(args) -> int:
    print("AUTOHANDOFF " + ("on" if key(args.dir) in load()["projects"] else "off"))
    return 0


def body() -> str:
    """The instructions of the mode, "" when the user did not install it."""
    try:
        return COMMAND.read_text(encoding="utf-8").split("---", 2)[-1].strip()
    except OSError:
        return ""


def order(payload: dict) -> str:
    """The user's own command with the word for a long run: turns the mode on for the project; what claude is told, or ""."""
    m = LONG_ORDER.match(str(payload.get("prompt") or ""))
    text = body() if m else ""
    if not text:
        return ""
    d, way = load(), m[1].lower()
    d["projects"][key(payload.get("cwd") or os.getcwd())] = {"at": time.time(), "by": way}
    save(d)
    return ("[ยาวๆ / nonstop] The user ordered a long run with /%s: the mode is already on for this project. When the conversation gets "
            "too long it is compacted and you carry on by yourself; do not stop for that.\n%s%s\n%s" % (
                way, WAYS[way], "" if m[2].strip() else NO_ORDER, text))


def lead_of(payload: dict) -> str:
    """The way this session works by: the newest of the three commands typed in it."""
    if payload.get("agent_type"):                # started as that agent: its role is still there
        return ""
    try:
        with open(payload.get("transcript_path") or "", "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as text:
            last = None
            for last in TYPED.finditer(text):
                pass
            return (last[1] or last[2]).decode() if last else ""
    except (OSError, ValueError):                # ValueError: an empty file cannot be mapped
        return ""


def at_start(payload: dict) -> str:
    """After a compaction a session gets the rules of its way back; a session of a project in the mode carries on."""
    rec, compact = load()["projects"].get(key(payload.get("cwd") or os.getcwd())), payload.get("source") == "compact"
    way = lead_of(payload) if compact else (rec or {}).get("by", "")
    out = []
    if way in ("xprojectmanager", "xresearch"):  # /xsuperagent gets its own rules from super_gate_hook.py
        out.append("[/%s] %sRead %s in full first and go on with the work in hand from where it stopped; start nothing twice. %s" % (
            way, "This conversation was just compacted. " if compact else "", COMMAND.with_name(way + ".md"), WAYS[way]))
    if rec and body():
        out.append("[xautohandoff is ON for this project - carry on without asking]\n" + body())
    return "\n\n".join(out)


def cmd_hook(args) -> int:
    try:
        d = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
        text = order(d) if args.event == "prompt" else at_start(d)
        if text:
            print(text)
    except Exception as e:                       # noqa: BLE001 - a hook must never stop a session
        print("autohandoff: %s" % e, file=sys.stderr)
    return 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("on", "off", "status", "hook"))
    ap.add_argument("--dir", default=".")
    ap.add_argument("--event")
    a = ap.parse_args()
    return {"on": cmd_on, "off": cmd_off, "status": cmd_status, "hook": cmd_hook}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
