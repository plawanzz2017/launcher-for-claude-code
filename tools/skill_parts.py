# -*- coding: utf-8 -*-
"""What the approval window lets the user change before a skill or an x command runs (user, 2026-12-29).

A text is shown as parts (its headings, or its list items when it has none). Each part can be left out, edited, or
joined by a new one; a team command (project manager, research) also shows its members. The answer reaches Claude as a
note next to the skill text. "Save" writes edited and new parts into the file, old text kept as a backup; the parts left
out are remembered as ticks, never cut from the file.

Used by the window of this PC and by the share edition: standard library only, no path of its own.
"""
import json
import os
import re
import time
from pathlib import Path

LINKED_MAX = 80_000
# Skills and members that run tests: the window says that the machine will be busy (user, 2026-12-30).
TESTS = {"tdd", "bgtest", "testplan", "prdgate", "bugfix-done", "engineering-core", "diagnose", "test-automation", "release-validation"}
TESTERS = {"programmer", "tester", "uat"}
NOT_MEMBERS = {"projectmanager", "orchestrator"}
FLOW = ["analyst", "architect", "uxui", "database", "debugger", "programmer", "reviewer", "security", "tester", "uat", "implementer"]

# ---------- run settings of a team command (user, 2026-12-30) ----------
# The value with an empty text is the default and is never told to Claude: the team's own file already says the same.
# value -> (label th, label en, what Claude is told)
AGENTS = ("agents", "Agent พร้อมกันไม่เกิน", "Agents at once, at most", {
    "1": ("1", "1", "AGENTS AT ONCE: at most 1 running at any moment."),
    "2": ("2", "2", ""),
    "3": ("3", "3", "AGENTS AT ONCE: at most 3 running at any moment."),
    "4": ("4", "4", "AGENTS AT ONCE: at most 4 running at any moment.")})
CAP = ("cap", "Agent รวมทั้งงานไม่เกิน", "Agents for the whole job, at most", {
    "auto": ("หัวหน้าทีมเลือก", "lead decides", ""),
    **{n: (n, n, "AGENTS FOR THE WHOLE JOB: at most %s started, restarts included. Plan the work to fit. When it does not fit, stop "
                 "before the next one, report what is done and what is left, and ask the user (unattended: park it)." % n) for n in ("5", "10", "20")}})
SETTINGS = {
    "program": [AGENTS, ("level", "ระดับงาน", "Effort", {
        "auto": ("หัวหน้าทีมเลือก", "lead decides", ""),
        "save": ("ประหยัด", "save tokens", "LEVEL save: take the shortest route the impact floor allows, do one-spot work yourself, join small tasks "
                 "that touch the same files into one slice, run the programmer on Sonnet up to P3, keep reports to 10 lines. Risky tasks keep their security run."),
        "full": ("ละเอียด", "thorough", "LEVEL thorough: programmer, reviewer and security on Opus, security on every task, tester after every task.")}), CAP],
    "research": [AGENTS, ("level", "ความลึก", "Depth", {
        "auto": ("ไม่ระบุ = เร็ว", "not set = quick", ""),
        "quick": ("เร็ว", "quick", "DEPTH: quick."),
        "normal": ("ปกติ", "normal", "DEPTH: normal."),
        "deep": ("ลึก", "deep", "DEPTH: deep.")}), CAP, ("gpt", "ถาม ChatGPT", "Ask ChatGPT", {
        "auto": ("ตามขั้นตอน", "as in the flow", ""),
        "off": ("ไม่ถาม", "no", "CHATGPT: do not use it. Skip the login and every `advisor.py ask`; the paper says no outside opinion was asked.")})],
}


def default(values):
    return next(v for v, words in values.items() if not words[2])


def settings_for(files):
    """Which settings the window offers, by the file the command follows."""
    if any(p.parent.name == "agents" and p.stem == "projectmanager" for p in files):
        return SETTINGS["program"]
    return SETTINGS["research"] if any((p.parent / "team").is_dir() for p in files) else []


# ---------- text -> parts ----------

def _title(line):
    line = re.sub(r"^\s*(#{1,6}\s+|[-*]\s+)", "", line).strip()
    line = re.sub(r"[*`]", "", line)
    return line if len(line) <= 90 else line[:89].rstrip() + "…"


def split(text):
    """[{title, text, locked}]; the texts joined give the input back exactly."""
    head = re.match(r"---\n.*?\n---\n?", text, re.S)
    body = text[head.end():] if head else text
    out = [{"title": "", "text": head.group(0), "locked": True}] if head else []
    lines, fence, marks = body.splitlines(True), False, []
    for i, line in enumerate(lines):
        if re.match(r"\s*(```|~~~)", line):
            fence = not fence
        elif not fence:
            marks.append((i, line))
    starts = [i for i, s in marks if re.match(r"#{2,3}\s+\S", s)]
    if len(starts) < 2:                               # no real headings: every top-level list item or paragraph
        prev_blank, starts = True, []
        quiet = {i for i, _ in marks}
        for i, line in enumerate(lines):
            if i in quiet and line.strip():
                if re.match(r"(\d+(\.\d+)*[.)]?|[-*])\s+\S", line) or (prev_blank and not line[0].isspace()):
                    starts.append(i)
            prev_blank = not line.strip()
    starts = sorted(set(starts))
    if not starts or starts[0] != 0:
        starts.insert(0, 0)
    for a, b in zip(starts, starts[1:] + [len(lines)]):
        t = "".join(lines[a:b])
        if not t:
            continue
        first = next((x for x in t.splitlines() if x.strip()), "")
        # an empty lead or the place where the user's own words go in is not a choice
        out.append({"title": _title(first), "text": t, "locked": not first or t.strip() == "$ARGUMENTS"})
    return out


def linked(text, limit=3):
    """Files the text tells Claude to read and follow (`Read` `C:\\...\\flow.md`): their parts can be chosen too."""
    out = []
    for m in re.finditer(r"`((?:[A-Za-z]:[\\/]|/)[^`\n]+\.md)`", text):
        p = Path(m.group(1))
        if p not in out and p.is_file() and p.stat().st_size <= LINKED_MAX:
            out.append(p)
    return out[:limit]


def runs_tests(name):
    """Does this skill run tests? The last part of a dotted name counts: xagent.testing.unit-testing."""
    last = re.split(r"[.:]", name or "")[-1].lower()
    return last in TESTS or (last.endswith("-testing") and last != "usability-testing")


def busy(lang="th", team=False):
    """What the user reads before tests start, so that a full CPU is no surprise."""
    return WORDS[lang]["busy"] + (" " + WORDS[lang]["busyteam"] if team else "")


def roster(files):
    """Members a team command can use: [{id, label, desc}], from the folder next to the file it follows."""
    out, seen = [], set()
    for p in files:
        if p.parent in seen:                             # a command can follow two files of one folder (/xresearch: quick.md, flow.md)
            continue
        seen.add(p.parent)
        if p.parent.name == "agents":
            for f in sorted(p.parent.glob("*.md"), key=lambda f: (FLOW.index(f.stem) if f.stem in FLOW else len(FLOW), f.stem)):
                if f.stem not in NOT_MEMBERS and not f.stem.startswith("super-"):       # advisers of /xsuperagent, in no team
                    m = re.search(r"^description:\s*(.+)$", _read(f)[:4000], re.M)
                    out.append({"id": f.stem, "label": f.stem, "desc": m.group(1).strip().strip('"') if m else ""})
        for f in sorted((p.parent / "team").glob("*/_group.md")):
            m = re.search(r"\(([^()]+)\)\s*$", next(iter(_read(f).splitlines()), ""))
            who = [x.stem.split("-", 2)[-1].replace("-", " ") for x in sorted(f.parent.glob("*.md")) if x.name != "_group.md"]
            out.append({"id": f.parent.name, "label": "%s %s" % (f.parent.name, m.group(1) if m else ""), "desc": ", ".join(who)})
    return out


def _read(p):
    with open(p, encoding="utf-8-sig", errors="replace", newline="") as f:
        return f.read().replace("\r\n", "\n")


# ---------- the user's choice ----------

class Choice:
    """The state behind the window. store = JSON file with the remembered ticks of every skill."""

    def __init__(self, name, path, store):
        self.name, self.store = name, Path(store)
        self.files = []
        if path and Path(path).is_file():
            text = _read(path)
            self.files = [Path(path)] + [p for p in linked(text) if p != Path(path)]
        self.base = {p: _read(p) for p in self.files}
        self.parts = [dict(x, file=p, on=True, new="", was=x["text"]) for p in self.files for x in split(self.base[p])]
        self.team = [dict(m, on=True, must=False, new=False) for m in roster(self.files[1:])]      # on, not must = the lead decides
        self.settings = settings_for(self.files[1:])
        self.set = {key: default(values) for key, _, _, values in self.settings}
        self._recall()

    def _all(self):
        try:
            d = json.loads(self.store.read_text(encoding="utf-8"))
            return d if isinstance(d, dict) else {}
        except (OSError, ValueError):
            return {}

    def _recall(self):
        d = self._all().get(self.name) or {}
        off, away = {tuple(x) for x in d.get("off", [])}, set(d.get("team_off", []))
        for p in self.parts:
            p["on"] = p["locked"] or (p["file"].name, p["title"]) not in off
        for m in self.team:
            m["on"], m["must"] = m["id"] not in away, m["id"] in d.get("team_must", [])
        for key, _, _, values in self.settings:
            if (d.get("set") or {}).get(key) in values:
                self.set[key] = d["set"][key]
        for t in d.get("team_add", []):
            self.add_member(t)

    def remember(self):
        """The ticks become the default of this skill; nothing left out = no entry."""
        d = {"off": [[p["file"].name, p["title"]] for p in self.parts if not p["on"]],
             "team_off": [m["id"] for m in self.team if not m["on"] and not m["new"]],
             "team_must": [m["id"] for m in self.team if m["on"] and m["must"] and not m["new"]],
             "set": self.moved(),
             "team_add": [m["label"] for m in self.team if m["new"] and m["on"]]}
        book = self._all()
        book.pop(self.name, None)
        if any(d.values()):
            book[self.name] = d
        _write(self.store, json.dumps(book, ensure_ascii=False, indent=1))

    def add_part(self, text, file=None):
        text = text.strip()
        if not text or not self.files:
            return None
        file = file or self.files[0]
        p = {"title": _title(text.splitlines()[0]), "text": text + "\n", "was": "", "locked": False, "file": file, "on": True, "new": "yes"}
        at = [i for i, x in enumerate(self.parts) if x["file"] == file]
        end = at[-1] + 1
        while end - 1 in at and self.parts[end - 1]["text"].strip() == "$ARGUMENTS":
            end -= 1                                     # the user's own words stay last
        self.parts.insert(end, p)
        return p

    def add_member(self, text):
        text = " ".join(text.split())
        if text and text not in [m["label"] for m in self.team]:
            self.team.append({"id": text, "label": text, "desc": "", "on": True, "must": True, "new": True})

    def moved(self):
        """The settings that differ from their default."""
        return {key: self.set[key] for key, _, _, values in self.settings if self.set[key] != default(values)}

    @staticmethod
    def turn(m):
        """One click on a member: the lead decides -> use -> do not use -> the lead decides."""
        m["on"], m["must"] = (True, True) if m["on"] and not m["must"] else (False, False) if m["on"] else (True, False)

    def tests(self):
        """Will this run tests, with the members chosen so far?"""
        return runs_tests(self.name) or any(m["on"] and m["id"] in TESTERS for m in self.team)

    def edited(self):
        return [p for p in self.parts if p["text"] != p["was"]]

    def changed(self):
        return bool(self.edited() or [1 for p in self.parts if not p["on"]] or [1 for m in self.team if m["must"] or not m["on"]] or self.moved())

    def text(self, file, chosen=False):
        """The file with edits and new parts; chosen = without the parts left out."""
        out = ""
        for p in self.parts:
            if p["file"] == file and (p["on"] or not chosen):
                t = p["text"]
                out += ("\n" if p["new"] and out and not out.endswith("\n\n") else "") + (t if t.endswith("\n") or p["text"] == p["was"] else t + "\n")
        return out

    def note(self):
        """What Claude is told; '' when the user changed nothing."""
        if not self.changed():
            return ""
        def where(p):
            return "" if p["file"] == self.files[0] else " (in %s)" % p["file"].name
        off = [p for p in self.parts if not p["on"]]
        now = [p for p in self.edited() if p["on"]]
        out = ["The user chose in the approval window how `%s` runs this time. This choice overrides the skill or command text "
               "and every file it tells you to follow. Do not ask about it again." % self.name]
        if off:
            out.append("LEFT OUT - do not follow or perform these parts:\n" + "\n".join("- %s%s" % (p["title"], where(p)) for p in off))
        use, no = [m["label"] for m in self.team if m["on"]], [m["label"] for m in self.team if not m["on"]]
        must = [m["label"] for m in self.team if m["on"] and m["must"]]
        team = []
        if no:
            only = "TEAM - use only: %s\n" % (", ".join(use) or "nobody (do the work yourself)") if len(use) <= 6 else "TEAM - "
            team.append(only + "Do not use: " + ", ".join(no))
        if must:
            team.append("TEAM - must take part: %s" % ", ".join(must))
        if team and len(use) > len(must):
            team.append("You decide about the others as usual.")
        team += [values[self.set[key]][2] for key, _, _, values in self.settings if key in self.moved()]
        if team:
            out.append("\n".join(team) + "\nCopy these team lines into the job's plan.md under `Run settings`, so that a later session keeps them. "
                       "Name in the report every gate that was not run because of them.")
        if now:
            body = "\n\n".join("### %s%s%s\n%s" % ("ADDED: " if p["new"] else "REPLACES THE PART: ",
                                                   p["title"] if p["new"] else _title(next((x for x in p["was"].splitlines() if x.strip()), "")),
                                                   where(p), p["text"].strip()) for p in now)
            out.append(body)
        return "\n\n".join(out)

    def problem(self):
        """Why the edited files cannot be saved, or ''."""
        for f in {p["file"] for p in self.edited()}:
            made = re.search(r"<!-- generated (?:from|by) (.{1,120}?)(?:[ ,;(].*?)?-->", self.base[f])
            if made:
                return "generated:" + made.group(1).strip()
            if _read(f) != self.base[f]:
                return "stale:" + f.name
        return ""

    def save(self, backup, writer=None):
        """Edited and new parts go into their files, the ticks are remembered. -> files written"""
        bad = self.problem()
        if bad:
            raise ValueError(bad)
        done = []
        for f in dict.fromkeys(p["file"] for p in self.edited()):
            new = self.text(f)
            _write(Path(backup) / time.strftime("%Y-%m-%d") / ("%s-%s-%s" % (time.strftime("%H%M%S"), self.name.replace(":", "_"), f.name)), self.base[f])
            _write(f, new)
            if writer:
                writer(f, new)
            self.base[f] = new
            done.append(f)
        for p in self.parts:
            p["was"], p["new"] = p["text"], ""
        self.remember()
        return done


def _write(p, text):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name("%s.%d.tmp" % (p.name, os.getpid()))
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, p)


def to_registry(registry, name, text):
    """x commands are written from their registry: put an edited command there too, or the next sync undoes it."""
    try:
        reg = json.loads(Path(registry).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    if name not in reg:
        return False
    head = re.match(r"---\n(.*?)\n---\n?", text, re.S)
    body = (text[head.end():] if head else text).strip()
    if body.endswith("$ARGUMENTS"):
        body = body[:-len("$ARGUMENTS")].rstrip()       # the sync adds this line itself
    reg[name]["claude"] = body
    d = re.search(r"^description:\s*(.*)$", head.group(1), re.M) if head else None
    if d:
        reg[name]["desc"] = d.group(1).strip()
    _write(registry, json.dumps(reg, indent=2, ensure_ascii=False) + "\n")
    return True


# ---------- typed commands ----------

def typed(prompt):
    """Name of the command a prompt starts with, or None."""
    m = re.match(r"\s*/([\w.:-]+)(?:\s|$)", prompt or "")
    return m.group(1) if m else None


def command_file(name, folders):
    """The text behind /name: a command file or a skill. None = built into Claude, or a path that is no command."""
    if not name or ".." in name:
        return None
    for d in map(Path, folders):
        for f in (d / "commands" / (name.replace(":", "/") + ".md"), d / "skills" / name / "SKILL.md"):
            if f.is_file():
                return f
    return None


def nobody_there():
    """claude -p and the SDK: no person typed this prompt."""
    return os.environ.get("CLAUDE_CODE_ENTRYPOINT", "").startswith("sdk")


# ---------- window ----------

WORDS = {
    "th": {"parts": "เลือกส่วนที่จะใช้", "team": "ทีม", "all": "เลือกทั้งหมด", "none": "ไม่เลือกเลย", "add": "+ เพิ่มส่วน", "who": "+ เพิ่มคนในทีม",
           "lead": "คลิกที่ชื่อ: ○ หัวหน้าทีมเลือกเอง → ✔ ใช้ → ✖ ไม่ใช้  (ไม่คลิก = หัวหน้าทีมเลือก)",
           "undo": "คืนข้อความเดิม", "save": "บันทึกเป็นค่าประจำ", "fixed": "ส่วนนี้ต้องมีเสมอ", "head": "ส่วนหัว", "new": "ใหม่", "edit": "แก้แล้ว",
           "hint": "คลิก ☑ เพื่อเอาหรือไม่เอา · คลิกชื่อแล้วแก้ข้อความทางขวาได้", "typenew": "พิมพ์รายละเอียดของส่วนใหม่ตรงนี้",
           "typewho": "พิมพ์ชื่อหรือความเชี่ยวชาญ แล้วกด Enter", "saved": "บันทึกแล้ว ใช้ค่านี้ทุกครั้ง ฉบับเดิมสำรองไว้",
           "generated": "ไฟล์นี้สร้างจาก {x} บันทึกตรงนี้ไม่ได้ แต่ใช้ครั้งนี้ได้", "stale": "{x} ถูกแก้จากที่อื่นหลังเปิดหน้าต่างนี้ จึงไม่บันทึกทับ",
           "failed": "บันทึกไม่ได้: {x}", "count": "ใช้ {a} จาก {b} ส่วน", "nofile": "ไม่พบไฟล์ของ Skill นี้",
           "busy": "⚡ มีการรัน test: CPU อาจขึ้นถึง 100% และเครื่องช้าลงชั่วคราว ปกติหลายนาที ชุดใหญ่อาจเป็นชั่วโมง ไม่ใช่เครื่องเสีย",
           "busyteam": "(⚡ = สมาชิกที่รัน test)"},
    "en": {"parts": "Choose the parts to use", "team": "Team", "all": "Select all", "none": "Select none", "add": "+ Add a part", "who": "+ Add a member",
           "lead": "Click a name: ○ the lead decides → ✔ use → ✖ do not use  (no click = the lead decides)",
           "undo": "Undo my edit", "save": "Save as default", "fixed": "This part always stays", "head": "Header", "new": "new", "edit": "edited",
           "hint": "Click ☑ to use a part or not · click a name to edit its text on the right", "typenew": "Type the new part here",
           "typewho": "Type a name or a field, then press Enter", "saved": "Saved. Used every time from now on; the old text is backed up",
           "generated": "This file is made from {x}: it cannot be saved here, but this run uses it", "stale": "{x} was changed elsewhere after this window opened, so it was not overwritten",
           "failed": "Could not save: {x}", "count": "{a} of {b} parts in use", "nofile": "This skill's file was not found",
           "busy": "⚡ This runs tests: the CPU may reach 100% and the PC may be slow for some minutes, a large suite for hours. That is normal.",
           "busyteam": "(⚡ = members that run tests)"},
}


def sentence(text):
    """The first sentence of a member's description, for the line under the list."""
    return re.split(r"(?<=[.!?])\s", text or "", maxsplit=1)[0][:150]


SIZE = (960, 740)                 # of the approval window; smaller and near the top, never past the screen edge (user, 2026-12-31)
FRAME = 40                        # title bar and border, which Tk leaves out of the size
TOP = 16


def fit(work, size=SIZE):
    """Tk geometry for a window inside work = (left, top, right, bottom): in the middle, near the top."""
    x0, y0, x1, y1 = work
    w, h = min(size[0], x1 - x0 - 16), min(size[1], y1 - y0 - TOP - FRAME)
    return "%dx%d+%d+%d" % (w, h, x0 + (x1 - x0 - w) // 2, y0 + TOP)


def work_area(root):
    """The main screen without the taskbar."""
    try:
        import ctypes
        from ctypes import wintypes
        r = wintypes.RECT()
        if ctypes.windll.user32.SystemParametersInfoW(0x30, 0, ctypes.byref(r), 0) and r.right > r.left:      # SPI_GETWORKAREA
            return r.left, r.top, r.right, r.bottom
    except (AttributeError, OSError):
        pass
    return 0, 0, root.winfo_screenwidth(), root.winfo_screenheight() - 60


class PartsPane:
    """Ticks on the left, the text of the chosen part on the right, Save below. save() is given by the window that holds it."""

    def __init__(self, parent, choice, lang, save, font="Leelawadee UI"):
        import tkinter as tk
        from tkinter import ttk
        self.tk, self.choice, self.lang, self.do_save = tk, choice, lang, save
        self.rows, self.at, self.adding = {}, None, False
        self.frame = tk.Frame(parent)
        self.font, self.chips, self.picks = font, [], {}
        self.busy = tk.Label(self.frame, font=(font, 10, "bold"), bg="#fff3cd", fg="#7a4b00", anchor="w", justify="left", padx=8, pady=5, wraplength=SIZE[0] - 60)
        self.crew = tk.Frame(self.frame)                    # settings and members of a team command, above its text
        if choice.settings or choice.team:
            self.crew.pack(fill="x", pady=(0, 6))
        bar = tk.Frame(self.frame)
        bar.pack(fill="x")
        self.title = tk.Label(bar, font=(font, 11, "bold"))
        self.title.pack(side="left")
        self.count = tk.Label(bar, font=(font, 10), fg="#666")
        self.count.pack(side="left", padx=10)
        self.hint = tk.Label(self.frame, font=(font, 9), fg="#666", anchor="w")
        self.hint.pack(fill="x")
        low = tk.Frame(self.frame)
        low.pack(side="bottom", fill="x", pady=(6, 0))
        self.buttons = {}
        for k, cmd, side in (("all", lambda: self.tick_all(True), "left"), ("none", lambda: self.tick_all(False), "left"), ("add", self.new_part, "left"),
                             ("who", self.new_member, "left"), ("save", self.save, "right"), ("undo", self.undo, "right")):
            b = self.buttons[k] = tk.Button(low, command=cmd, font=(font, 10))
            b.pack(side=side, padx=(0, 6) if side == "left" else (6, 0))
        self.say = tk.Label(self.frame, font=(font, 10), anchor="w")
        self.say.pack(side="bottom", fill="x")
        panes = tk.PanedWindow(self.frame, orient="horizontal", sashwidth=6)
        panes.pack(fill="both", expand=True)
        left = tk.Frame(panes)
        ttk.Style(left).configure("Parts.Treeview", font=(font, 10), rowheight=26)
        self.tree = ttk.Treeview(left, show="tree", style="Parts.Treeview", selectmode="browse", height=4)
        roll = tk.Scrollbar(left, command=self.tree.yview)
        self.tree.configure(yscrollcommand=roll.set)
        roll.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)
        self.tree.tag_configure("off", foreground="#999")
        self.tree.tag_configure("file", font=(font, 10, "bold"))
        right = tk.Frame(panes)
        self.text = tk.Text(right, wrap="word", undo=True, font=("Consolas", 10), padx=8, pady=6, width=44, height=4)
        roll2 = tk.Scrollbar(right, command=self.text.yview)
        self.text.configure(yscrollcommand=roll2.set)
        roll2.pack(side="right", fill="y")
        self.text.pack(fill="both", expand=True)
        panes.add(left, stretch="always", minsize=300)
        panes.add(right, stretch="always", minsize=300)
        self.tree.bind("<Button-1>", self._click)
        self.tree.bind("<space>", lambda _e: (self.flip(self.tree.focus()), "break")[1])
        self.tree.bind("<<TreeviewSelect>>", lambda _e: self.show(self.tree.focus()))
        self.text.bind("<KeyRelease>", lambda _e: self.take())
        self.text.bind("<Return>", self._enter)
        self.fill()

    def t(self, k, **a):
        return WORDS[self.lang][k].format(**a)

    def set_lang(self, lang):
        self.take()
        self.lang = lang
        self.fill()

    def _label(self, x):
        mark = "☑ " if x["on"] else "☐ "
        if x["locked"]:
            return "🔒 " + (x["title"] or self.t("head"))
        return mark + x["title"] + (" (%s)" % self.t("new") if x["new"] else " (%s)" % self.t("edit") if x["text"] != x["was"] else "")

    def fill(self):
        for k, b in self.buttons.items():
            b.configure(text=self.t(k))
        self.title.configure(text=self.t("parts"))
        self.hint.configure(text=self.t("hint") if self.choice.files else self.t("nofile"))
        keep = self.at
        self.tree.delete(*self.tree.get_children())
        self.rows = {}
        self.fill_crew()
        self.warn()
        for f in self.choice.files:
            g = self.tree.insert("", "end", text=f.name if f.name != "SKILL.md" else self.choice.name, open=True, tags=("file",))
            for p in self.choice.parts:
                if p["file"] == f and (p["title"] or p["text"].strip()):
                    self.rows[self.tree.insert(g, "end")] = p
        if not self.choice.team:
            self.buttons["who"].pack_forget()
        if not self.choice.files:
            for b in self.buttons.values():
                b.configure(state="disabled")
        self.paint()
        for i, x in self.rows.items():
            if x is keep or (keep is None and not x.get("locked")):
                self.tree.selection_set(i)
                self.tree.focus(i)
                self.tree.see(i)
                break
        else:
            self.show("")

    def fill_crew(self):
        tk, en = self.tk, self.lang == "en"
        for w in self.crew.winfo_children():
            w.destroy()
        self.chips, self.picks = [], {}
        box = tk.Frame(self.crew)
        box.pack(fill="x")
        for n, (key, th, eng, values) in enumerate(self.choice.settings):
            cell = tk.Frame(box)
            cell.grid(row=n // 2, column=n % 2, sticky="w", padx=(0, 28), pady=2)
            tk.Label(cell, text=eng if en else th, font=(self.font, 10, "bold")).pack(side="left", padx=(0, 6))
            for v, words in values.items():
                b = tk.Button(cell, text=words[1 if en else 0], font=(self.font, 10), padx=8, command=lambda k=key, v=v: self.pick(k, v))
                b.pack(side="left", padx=1)
                self.picks[key, v] = b
        if self.choice.team:
            tk.Label(self.crew, text=self.t("lead"), font=(self.font, 9), fg="#666", anchor="w").pack(fill="x", pady=(4, 0))
            grid, many = tk.Frame(self.crew), len(self.choice.team) > 16
            grid.pack(fill="x")
            for n, m in enumerate(self.choice.team):
                b = tk.Button(grid, font=(self.font, 9), anchor="w", padx=4, pady=0 if many else 2, command=lambda m=m: self.turn(m))
                b.grid(row=n // 5, column=n % 5, sticky="ew", padx=1, pady=0 if many else 1)
                b.bind("<Enter>", lambda _e, m=m: self.tell(sentence(m["desc"])))
                b.bind("<Leave>", lambda _e: self.tell(""))
                self.chips.append((b, m))
            for c in range(5):
                grid.columnconfigure(c, weight=1, uniform="who")
        self.paint_crew()

    def warn(self):
        """The line about tests, on top; gone when every member that runs tests is left out."""
        if self.choice.tests():
            self.busy.configure(text=busy(self.lang, bool(self.choice.team)))
            if not self.busy.winfo_manager():
                self.busy.pack(fill="x", pady=(0, 6), before=self.frame.pack_slaves()[0])
        else:
            self.busy.pack_forget()

    def paint_crew(self):
        for (key, v), b in self.picks.items():
            on = self.choice.set[key] == v
            b.configure(bg="#12704a" if on else "#f0f0f0", fg="white" if on else "#222", relief="sunken" if on else "groove")
        for b, m in self.chips:
            mark, bg, fg = ("✖", "#f3d6d3", "#8a1f11") if not m["on"] else ("✔", "#cfe9d9", "#0e5a3b") if m["must"] else ("○", "#f0f0f0", "#222")
            b.configure(text="%s %s%s" % (mark, m["label"], " ⚡" if m["id"] in TESTERS else ""), bg=bg, fg=fg, relief="groove")

    def pick(self, key, value):
        self.choice.set[key] = value
        self.paint_crew()

    def turn(self, m):
        self.choice.turn(m)
        self.paint_crew()
        self.warn()

    def enter_starts(self, root, start, after_ms=700):
        """Enter = start, but not while a text is typed, and not from the Enter that sent the command."""
        def go(_e):
            if root.focus_get() is not self.text or str(self.text.cget("state")) == "disabled":
                start()
        root.after(after_ms, lambda: root.bind("<Return>", go))

    def paint(self):
        for i, x in self.rows.items():
            self.tree.item(i, text=self._label(x), tags=() if x["on"] else ("off",))
        every = [x for x in self.rows.values() if not x.get("locked")]
        self.count.configure(text=self.t("count", a=sum(x["on"] for x in every), b=len(every)) if every else "")

    def _click(self, e):
        i = self.tree.identify_row(e.y)
        if i in self.rows and e.x < self.tree.bbox(i, "#0")[0] + 40:         # on the tick, not on the name
            self.flip(i)

    def flip(self, i):
        x = self.rows.get(i)
        if x and not x.get("locked"):
            x["on"] = not x["on"]
            self.paint()

    def tick_all(self, on):
        for x in self.rows.values():
            if not x.get("locked"):
                x["on"] = on
        self.paint()

    def show(self, i):
        self.take()
        self.adding = False
        x = self.at = self.rows.get(i)
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        if x is not None:
            self.text.insert("1.0", x["text"])
        if x is None or x["locked"]:
            self.text.configure(state="disabled")
        self.text.edit_reset()

    def take(self):
        """The editor's text into the part it shows."""
        x = self.at
        if self.adding or x is None or x["locked"]:
            return
        now = self.text.get("1.0", "end-1c")
        if now != x["text"]:
            x["text"] = now
            self.paint()

    def _blank(self, what):
        self.take()
        self.adding, self.at = what, None
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.focus_set()
        self.tell(self.t("typenew" if what == "part" else "typewho"))

    def new_part(self):
        if self.adding == "part" and self._take_new():
            return
        self._blank("part")

    def new_member(self):
        self._blank("member")

    def _enter(self, _e):
        if self.adding == "member":
            self._take_new()
            return "break"
        return None

    def _take_new(self):
        text, what = self.text.get("1.0", "end-1c"), self.adding
        if not what or not text.strip():
            return False
        self.adding = False
        if what == "part":
            self.at = self.choice.add_part(text)
        else:
            self.choice.add_member(text)
            self.at = None
        self.tell("")
        self.fill()
        return True

    def undo(self):
        x = self.at
        if x is not None and not x["locked"]:
            if x["new"]:
                self.choice.parts.remove(x)
                self.at = None
            else:
                x["text"] = x["was"]
            self.text.configure(state="normal")
            self.text.delete("1.0", "end")
            self.text.insert("1.0", "" if x["new"] else x["text"])
            self.fill()

    def done(self):
        """Everything typed counts, also a new part whose button was not pressed again."""
        self._take_new()
        self.take()

    def save(self):
        self.done()
        try:
            self.do_save(self.choice)
            self.tell(self.t("saved"), "#12704a")
        except ValueError as e:
            k, _, x = str(e).partition(":")
            self.tell(self.t(k, x=x) if k in ("generated", "stale") else self.t("failed", x=e), "#b3261e")
        except OSError as e:
            self.tell(self.t("failed", x=e), "#b3261e")
        self.fill()

    def tell(self, text, color="#666"):
        self.say.configure(text=text, fg=color)
