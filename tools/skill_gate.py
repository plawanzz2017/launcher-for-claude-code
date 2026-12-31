# -*- coding: utf-8 -*-
"""Claude Code hook: a skill runs only after the user approves it in a popup (PreToolUse on Skill and Read), and an
x command the user types opens the same window first (UserPromptSubmit). There the parts of the text, and the members of
a team command, can be left out, edited, added and saved as the default (skill_parts.py).

Passes without asking: anything that is not a skill, a skill ticked "ไม่ต้องถามอีก", and a project in continuous-work
mode (/xautohandoff - nobody is there to answer; logged as auto). Closing the window or no answer in 14 minutes = no.

    python skill_gate.py list               skills that no longer ask
    python skill_gate.py ask-again <name>   ask for this one again

An error in here lets the skill through, so a broken popup cannot stop all work.
State: state/skill_trust.json, state/skill_choices.json, state/skill_gate.log.jsonl in the install folder.
"""
import json
import os
import re
import sys
import time
from pathlib import Path

import skill_parts

HOME = Path(__file__).resolve().parent.parent
LIBRARY = HOME / "kit" / "library"
TRUST = HOME / "state" / "skill_trust.json"
LOG = HOME / "state" / "skill_gate.log.jsonl"
CHOICES = HOME / "state" / "skill_choices.json"
PREFS = HOME / "state" / "skill_window.json"
WAIT_S = 840                       # below the hook's own limit of 900 s
FONT = "Leelawadee UI"


def trusted() -> dict:
    try:
        return json.loads(TRUST.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_trust(d: dict):
    TRUST.parent.mkdir(parents=True, exist_ok=True)
    TRUST.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def log(decision: str, name: str, cwd: str):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"at": time.strftime("%Y-%m-%d %H:%M:%S"), "decision": decision, "skill": name, "cwd": cwd},
                           ensure_ascii=False) + "\n")


def skill_of(payload: dict):
    """(name, its file or None) of the skill this call would use; (None, None) when it is no skill."""
    a = payload.get("tool_input") or {}
    if payload.get("tool_name") == "Skill":
        name = str(a.get("skill") or "").lstrip("/")
        f = HOME / "kit" / ".claude" / "skills" / name / "SKILL.md"
        return (name, f if name and f.is_file() else None) if name else (None, None)
    p = Path(os.path.abspath(str(a.get("file_path") or "")))
    if p.name.casefold() == "skill.md":
        return p.parent.name, p
    if p.suffix.casefold() == ".md" and p.name not in ("REGISTRY.md", "GROUPS.md") \
            and str(p).casefold().startswith(str(LIBRARY).casefold() + os.sep):
        return p.stem, p
    return None, None


def about(f) -> str:
    """The description line of a skill file."""
    try:
        m = re.search(r"^description:\s*(.+)$", f.read_text(encoding="utf-8")[:4000], re.M) if f else None
    except OSError:
        m = None
    return m.group(1).strip().strip('"') if m else ""


def unattended(cwd: str) -> bool:
    import autohandoff
    return autohandoff.key(cwd) in autohandoff.load()["projects"]


def choice(name: str, f):
    return skill_parts.Choice(name, f, CHOICES)


def save_choice(picked):
    """"Save as default": also kept in state/skill-edits, where the installer finds it on a reinstall or an update."""
    edits, kit = HOME / "state" / "skill-edits", HOME / "kit"

    def follow(path, text):
        if path.parent == kit / ".claude" / "commands":
            if skill_parts.to_registry(HOME / "tools" / "x" / "registry.json", path.stem, text):
                reg = json.loads((HOME / "tools" / "x" / "registry.json").read_text(encoding="utf-8"))
                own = edits / "mine" / "commands.json"
                d = json.loads(own.read_text(encoding="utf-8")) if own.is_file() else {}
                skill_parts._write(own, json.dumps(dict(d, **{path.stem: reg[path.stem]["claude"]}), ensure_ascii=False, indent=1))
        elif kit in path.parents:
            skill_parts._write(edits / "mine" / path.relative_to(kit), text)
    picked.save(edits / "backup", follow)
    log("saved", picked.name, "")


SAY = {
    "th": {"skill": "claude ขอใช้ skill นี้", "typed": "คำสั่งที่คุณพิมพ์", "project": "โปรเจกต์: ", "again": "ไม่ต้องถามอีก (ใช้ค่าประจำที่บันทึกไว้)",
           "yes": "อนุมัติ", "no": "ไม่อนุมัติ", "start": "เริ่มงาน (Enter)", "cancel": "ยกเลิกคำสั่ง", "other": "EN", "none": "ไม่มีคำอธิบาย"},
    "en": {"skill": "claude asks to use this skill", "typed": "The command you typed", "project": "Project: ", "again": "Do not ask again (use my saved default)",
           "yes": "Approve", "no": "Refuse", "start": "Start (Enter)", "cancel": "Cancel command", "other": "ไทย", "none": "No description"},
}


def language(new: str = "") -> str:
    """The window's language: the one chosen last, else that of Windows."""
    if new:
        skill_parts._write(PREFS, json.dumps({"lang": new}))
        return new
    try:
        return json.loads(PREFS.read_text(encoding="utf-8"))["lang"]
    except (OSError, ValueError, KeyError):
        import ctypes
        return "th" if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x1E else "en"


def popup(name: str, desc: str, cwd: str, f=None, typed: bool = False, wait_s: int = WAIT_S, ready=None) -> tuple:
    """-> (approved, do not ask again, what claude is told). ready(root, widgets) lets a test press the buttons."""
    import tkinter as tk
    out, picked, lang = [False, False, ""], choice(name, f), [language()]
    root = tk.Tk()
    root.configure(padx=24, pady=16)
    root.attributes("-topmost", True)
    labels = []

    def text(size, color="#17211c", bold=False):
        w = tk.Label(root, font=(FONT, size, "bold" if bold else "normal"), fg=color, wraplength=900, justify="left", anchor="w")
        w.pack(fill="x", pady=(0, 4))
        labels.append(w)
    top = tk.Button(root, font=(FONT, 10), command=lambda: (lang.__setitem__(0, language("en" if lang[0] == "th" else "th")), render()))
    top.pack(anchor="e")
    text(11, "#56635c")
    text(16, bold=True)
    text(11)
    text(10, "#56635c")
    row = tk.Frame(root)
    row.pack(side="bottom", fill="x", pady=(10, 0))        # packed before the parts so the buttons never fall off
    again = tk.BooleanVar(root, False)
    box = tk.Checkbutton(row, variable=again, font=(FONT, 11), anchor="w")
    box.pack(side="left")
    pane = skill_parts.PartsPane(root, picked, lang[0], save_choice, FONT)
    pane.frame.pack(fill="both", expand=True, pady=(8, 0))

    def close(ok):
        if ok:
            pane.done()
        out[:] = [ok, ok and bool(again.get()), picked.note() if ok else ""]
        root.destroy()
    yes = tk.Button(row, font=(FONT, 11, "bold"), bg="#12704a", fg="white", activebackground="#0e5a3b",
                    activeforeground="white", relief="flat", padx=20, pady=6, command=lambda: close(True))
    no = tk.Button(row, font=(FONT, 11), relief="groove", padx=16, pady=6, command=lambda: close(False))
    yes.pack(side="right")
    no.pack(side="right", padx=(0, 10))

    def render():
        t = SAY[lang[0]]
        for w, x in zip(labels, (t["typed" if typed else "skill"], ("/" if typed else "") + name, desc[:300] or t["none"], t["project"] + cwd)):
            w.configure(text=x)
        root.title(t["typed" if typed else "skill"])
        top.configure(text=t["other"])
        box.configure(text=t["again"])
        yes.configure(text=t["start" if typed else "yes"])
        no.configure(text=t["cancel" if typed else "no"])
        if pane.lang != lang[0]:
            pane.set_lang(lang[0])
    render()
    root.bind("<Escape>", lambda _: close(False))
    if typed:                                            # a skill claude asks for has no Enter key: it must not start by accident
        pane.enter_starts(root, lambda: close(True))
    root.protocol("WM_DELETE_WINDOW", lambda: close(False))
    root.after(wait_s * 1000, lambda: close(typed))      # nobody answered: a typed command starts, a skill claude chose does not
    root.geometry(skill_parts.fit(skill_parts.work_area(root)))
    if ready:
        root.after(100, lambda: ready(root, {"yes": yes, "no": no, "again": box, "pane": pane, "lang": top}))
    root.mainloop()
    return tuple(out)


def decide(payload: dict, ask=popup) -> str:
    """'' = go on, else why the skill may not run. What the user changed is left in payload["_note"]."""
    typed, cwd = payload.get("hook_event_name") == "UserPromptSubmit", payload.get("cwd") or os.getcwd()
    if typed:
        name = skill_parts.typed(payload.get("prompt"))
        f = None if skill_parts.nobody_there() else skill_parts.command_file(name, [HOME / "kit" / ".claude"])
        if not f:                                        # ordinary words, or a command built into claude
            return ""
    else:
        name, f = skill_of(payload)
    if not name:
        return ""
    if name in trusted():
        payload["_note"] = choice(name, f).note()
        if skill_parts.runs_tests(name):                 # no window: the line about tests goes to the terminal
            payload["_say"] = "%s - %s" % (name, skill_parts.busy(language()))
        return ""
    if unattended(cwd):
        log("auto", name, cwd)
        return ""
    ok, always, payload["_note"] = ask(name, about(f), cwd, f, typed)
    log("approve" if ok else "deny", name, cwd)
    if ok and always:
        save_trust(dict(trusted(), **{name: time.strftime("%Y-%m-%d %H:%M")}))
    if ok:
        return ""
    return "ยกเลิกคำสั่ง /%s แล้ว  Command cancelled" % name if typed else (
        "ผู้ใช้ไม่อนุมัติ skill %s ห้ามเรียกซ้ำหรืออ่านไฟล์ของมันด้วยวิธีอื่น ให้ทำงานต่อโดยไม่ใช้ skill นี้ หรือถามผู้ใช้" % name)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    if sys.argv[1:2] == ["list"]:
        print("\n".join("%s  (%s)" % kv for kv in sorted(trusted().items())) or "ทุก skill ยังถามก่อนใช้")
        return 0
    if sys.argv[1:2] == ["ask-again"] and len(sys.argv) == 3:
        save_trust({k: v for k, v in trusted().items() if k != sys.argv[2]})
        return 0
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
        why = decide(payload)
    except Exception as e:                       # noqa: BLE001
        print("skill_gate: %s: %s (allowed)" % (type(e).__name__, e), file=sys.stderr)
        return 0
    if why:
        print(why, file=sys.stderr)
        return 2
    if payload.get("hook_event_name") == "UserPromptSubmit":       # only here, so that a cancelled command starts no long run
        try:
            import autohandoff
            payload["_note"] = "\n\n".join(x for x in (payload.get("_note"), autohandoff.order(payload)) if x)
        except Exception as e:                   # noqa: BLE001
            print("skill_gate: %s: %s" % (type(e).__name__, e), file=sys.stderr)
    answer = {}
    if payload.get("_note"):
        answer["hookSpecificOutput"] = {"hookEventName": payload.get("hook_event_name") or "PreToolUse", "additionalContext": payload["_note"]}
    if payload.get("_say"):
        answer["systemMessage"] = payload["_say"]
    if answer:
        print(json.dumps(answer))
    return 0


if __name__ == "__main__":
    sys.exit(main())
