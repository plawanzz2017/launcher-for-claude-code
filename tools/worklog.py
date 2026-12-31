# -*- coding: utf-8 -*-
r"""Per-project work log + task checklist workbook. Modelled on
D:\Projects\app-e_Project_Checklist.xlsx

    python tools\worklog.py init [--dir <path>] [--steps "1 Setup,2 Build"]
    python tools\worklog.py hook --event session-start|stop      # Claude Code hooks (stdin JSON)
    python tools\worklog.py start <ID>                           # -> In Progress 50%
    python tools\worklog.py done  <ID> -n "note" -a 3.5          # -> Done 100% + Actual hours
    python tools\worklog.py block <ID> -n "reason"
    python tools\worklog.py add   --step "2 Build" --task "..." [--est 3] [--dod "..."]
    python tools\worklog.py status                               # outstanding work + hours
    python tools\worklog.py adopt [--dir <path>] [--force]       # add 05_Work_Log to an existing checklist

Workbook: <Project>_Project_Checklist.xlsx in the project root.
    01_Dashboard  02_Task_List (edit here)  03_Progress_Visual  04_Next_Actions
    05_Work_Log   <- appended automatically by the Stop hook, one row per session
    06_Meta       <- hidden marker; the hook refuses to touch a workbook without it

Design rules (same as notify.py):
  * every hook path exits 0 and stays quiet - a logger must never wedge a session
  * Excel holding the file open must not lose data -> rows queue in .worklog-pending.jsonl
  * .bak written before every mutation
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

try:
    import openpyxl
    from openpyxl.formatting.rule import CellIsRule
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation
except Exception:                                    # openpyxl missing -> stay silent in hooks
    openpyxl = None

HOME = Path(__file__).resolve().parent.parent
CONFIG = HOME / "state" / "worklog.json"


def project_roots():
    try:
        cfg = json.loads((HOME / "Launcher" / "launcher.config.json").read_text(encoding="utf-8"))
        return [r["path"] for r in cfg["roots"] if r.get("on")]
    except Exception:
        return []

SUFFIX = "_Project_Checklist.xlsx"
PENDING = ".worklog-pending.jsonl"
VERSION = "1"

DEFAULTS = {
    "enabled": True,
    "roots": project_roots(),        # auto-create only for a direct child of these
    "skip_projects": [],
    "auto_create": True,                 # SessionStart builds the workbook for a new project
    "min_seconds": 60,                   # a turn shorter than this is not logged
    "owner": "",
    "steps": ["1 Setup", "2 Design", "3 Build", "4 Test", "5 Docs", "6 Deploy"],
}

NAVY = "FF1F3864"
GREY = "FFF2F2F2"
FONT = "TH Sarabun New"
STATUSES = ["\u2705 Done", "\U0001f7e1 In Progress", "\u23f3 Pending", "\U0001f6ab Blocked"]
TYPES = ["Build", "Design", "Test", "Doc", "Milestone"]
LAST_ROW = 400                           # formulas cover each task-list sheet's rows 5..400
TASK_ID = re.compile(r"\bS\d{1,2}-\d{1,3}\b")
TASK_LIST_RE = re.compile(r"^02_Task_List(?:_(\d+))?$")


def task_list_sheets(wb):
    """02_Task_List, then 02_Task_List_2, _3, ... in that order -- overflow sheets created
    once a sheet fills past LAST_ROW (worklog.py add/ask)."""
    found = [ws for ws in wb.worksheets if TASK_LIST_RE.match(ws.title)]
    return sorted(found, key=lambda ws: int(TASK_LIST_RE.match(ws.title).group(1) or 0))

WL_HEADERS = ["Date", "Start", "End", "Hours", "Turns", "Session", "Goal",
              "Last Result", "Files Touched", "Commits", "Task IDs", "Branch"]
WL_WIDTHS = [11, 8, 8, 8, 7, 12, 52, 60, 40, 26, 14, 16]


def utf8_stdout():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def load_config():
    cfg = json.loads(json.dumps(DEFAULTS))
    try:
        disk = json.loads(CONFIG.read_text(encoding="utf-8"))
    except Exception:
        return cfg
    for k, v in disk.items():
        cfg[k] = v
    return cfg


def clip(s, n):
    s = " ".join(str(s or "").split())
    return s if len(s) <= n else s[: n - 1] + "\u2026"


# ------------------------------------------------------------------ project resolution

def workbook_path(project_dir, create_name=None):
    """Existing *_Project_Checklist.xlsx in the dir, else the canonical name for it."""
    hits = sorted(project_dir.glob("*" + SUFFIX))
    if hits:
        return hits[0]
    return project_dir / ((create_name or project_dir.name) + SUFFIX)


def is_managed_project(project_dir, cfg):
    """True only for a direct child of a configured root that is not skipped."""
    if not cfg.get("enabled"):
        return False
    if project_dir.name in (cfg.get("skip_projects") or []):
        return False
    for root in cfg.get("roots") or []:
        try:
            if project_dir.parent.resolve() == Path(root).resolve():
                return True
        except Exception:
            continue
    return False


def is_managed_workbook(path):
    """Our marker sheet - the hook never writes to a workbook it did not build."""
    try:
        wb = openpyxl.load_workbook(path, read_only=True)
        ok = "06_Meta" in wb.sheetnames
        wb.close()
        return ok
    except Exception:
        return False


# ------------------------------------------------------------------ styling helpers

def title_block(ws, title, subtitle, width):
    ws["A1"] = title
    ws["A1"].font = Font(name=FONT, size=16, bold=True, color=NAVY)
    ws["A2"] = subtitle
    ws["A2"].font = Font(name=FONT, size=10, color="FF808080")
    ws.sheet_view.showGridLines = False
    for i, w in enumerate(width, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def header_row(ws, row, labels):
    for i, label in enumerate(labels, start=1):
        c = ws.cell(row=row, column=i, value=label)
        c.font = Font(name=FONT, size=11, bold=True, color="FFFFFFFF")
        c.fill = PatternFill("solid", fgColor=NAVY)
        c.alignment = Alignment(horizontal="center", vertical="center")


def body(ws, first_row, last_row, first_col, last_col):
    for r in range(first_row, last_row + 1):
        for c in range(first_col, last_col + 1):
            ws.cell(row=r, column=c).font = Font(name=FONT, size=11)


# ------------------------------------------------------------------ workbook builder

def build_workbook(path, project, steps, owner=""):
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    sheet_instructions(wb, project, steps)
    sheet_dashboard(wb, project, steps)
    sheet_task_list(wb, project, steps, owner)
    sheet_progress(wb, steps)
    sheet_next_actions(wb, steps)
    sheet_work_log(wb, project)
    sheet_meta(wb, project, steps)
    wb._sheets.sort(key=lambda s: s.title)
    wb.active = 1
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    return path


def sheet_instructions(wb, project, steps):
    ws = wb.create_sheet("00_Instructions")
    ws.column_dimensions["A"].width = 118
    ws.sheet_view.showGridLines = False
    lines = [
        (f"\U0001f4d6 {project} \u2014 Project Checklist (How to Use)", True, 16, NAVY),
        ("\u0e44\u0e1f\u0e25\u0e4c\u0e19\u0e35\u0e49\u0e2a\u0e23\u0e49\u0e32\u0e07/\u0e2d\u0e31\u0e1b\u0e40\u0e14\u0e15\u0e42\u0e14\u0e22 tools\\worklog.py \u2014 \u0e2d\u0e22\u0e48\u0e32\u0e41\u0e17\u0e23\u0e01/\u0e25\u0e1a\u0e04\u0e2d\u0e25\u0e31\u0e21\u0e19\u0e4c \u0e41\u0e25\u0e30\u0e2d\u0e22\u0e48\u0e32\u0e25\u0e1a\u0e0a\u0e35\u0e15 06_Meta", False, 10, "FF808080"),
        ("", False, 11, None),
        ("\U0001f5c2\ufe0f \u0e0a\u0e35\u0e15 / Sheets", True, 12, NAVY),
        ("01_Dashboard       : \u2b50 \u0e20\u0e32\u0e1e\u0e23\u0e27\u0e21 \u0e04\u0e33\u0e19\u0e27\u0e13\u0e2d\u0e31\u0e15\u0e42\u0e19\u0e21\u0e31\u0e15\u0e34\u0e08\u0e32\u0e01 02_Task_List + 05_Work_Log", False, 11, None),
        ("02_Task_List       : \u270f\ufe0f \u0e23\u0e32\u0e22\u0e01\u0e32\u0e23 task \u2014 \u0e41\u0e01\u0e49\u0e17\u0e35\u0e48\u0e19\u0e35\u0e48\u0e17\u0e35\u0e48\u0e40\u0e14\u0e35\u0e22\u0e27 / Single source of truth", False, 11, None),
        ("03_Progress_Visual : \u0e41\u0e16\u0e1a progress \u0e23\u0e32\u0e22 Step", False, 11, None),
        ("04_Next_Actions    : \u0e25\u0e33\u0e14\u0e31\u0e1a Prompt \u0e17\u0e35\u0e48\u0e08\u0e30\u0e2a\u0e31\u0e48\u0e07 AI", False, 11, None),
        ("05_Work_Log        : \U0001f916 \u0e1a\u0e31\u0e19\u0e17\u0e36\u0e01\u0e2d\u0e31\u0e15\u0e42\u0e19\u0e21\u0e31\u0e15\u0e34 1 \u0e41\u0e16\u0e27/session \u2014 \u0e2b\u0e49\u0e32\u0e21\u0e41\u0e01\u0e49\u0e14\u0e49\u0e27\u0e22\u0e21\u0e37\u0e2d", False, 11, None),
        ("", False, 11, None),
        ("\U0001f916 \u0e01\u0e32\u0e23\u0e1a\u0e31\u0e19\u0e17\u0e36\u0e01\u0e2d\u0e31\u0e15\u0e42\u0e19\u0e21\u0e31\u0e15\u0e34 / Auto work log", True, 12, NAVY),
        ("Stop hook \u0e02\u0e2d\u0e07 Claude Code \u0e40\u0e02\u0e35\u0e22\u0e19\u0e25\u0e07 05_Work_Log \u0e17\u0e38\u0e01\u0e04\u0e23\u0e31\u0e49\u0e07\u0e17\u0e35\u0e48\u0e08\u0e1a\u0e40\u0e17\u0e34\u0e23\u0e4c\u0e19 \u2014 1 session = 1 \u0e41\u0e16\u0e27 \u0e2d\u0e31\u0e1b\u0e40\u0e14\u0e15\u0e0a\u0e31\u0e48\u0e27\u0e42\u0e21\u0e07/\u0e44\u0e1f\u0e25\u0e4c/commit \u0e2a\u0e30\u0e2a\u0e21", False, 11, None),
        ("\u0e40\u0e17\u0e34\u0e23\u0e4c\u0e19\u0e17\u0e35\u0e48\u0e2a\u0e31\u0e49\u0e19\u0e01\u0e27\u0e48\u0e32 min_seconds (\u0e04\u0e48\u0e32\u0e15\u0e31\u0e49\u0e07 60 \u0e27\u0e34) \u0e44\u0e21\u0e48\u0e16\u0e39\u0e01\u0e1a\u0e31\u0e19\u0e17\u0e36\u0e01 | \u0e15\u0e31\u0e49\u0e07\u0e04\u0e48\u0e32: ~\\.claude\\worklog.json", False, 11, None),
        ("\u0e16\u0e49\u0e32 Excel \u0e40\u0e1b\u0e34\u0e14\u0e44\u0e1f\u0e25\u0e4c\u0e04\u0e49\u0e32\u0e07\u0e44\u0e27\u0e49 \u0e41\u0e16\u0e27\u0e08\u0e30\u0e40\u0e02\u0e49\u0e32\u0e04\u0e34\u0e27\u0e17\u0e35\u0e48 .worklog-pending.jsonl \u0e41\u0e25\u0e30 flush \u0e43\u0e2b\u0e49\u0e40\u0e2d\u0e07\u0e23\u0e2d\u0e1a\u0e16\u0e31\u0e14\u0e44\u0e1b \u2014 \u0e44\u0e21\u0e48\u0e21\u0e35\u0e02\u0e49\u0e2d\u0e21\u0e39\u0e25\u0e2b\u0e32\u0e22", False, 11, None),
        ("", False, 11, None),
        ("\u270f\ufe0f \u0e2d\u0e31\u0e1b\u0e40\u0e14\u0e15 task \u2014 \u0e41\u0e01\u0e49\u0e21\u0e37\u0e2d\u0e17\u0e35\u0e48 F/G/L \u0e2b\u0e23\u0e37\u0e2d\u0e43\u0e0a\u0e49 CLI", True, 12, NAVY),
        ("python tools\\worklog.py start S1-3", False, 11, None),
        ("python tools\\worklog.py done  S1-3 -n \"\u0e2b\u0e21\u0e32\u0e22\u0e40\u0e2b\u0e15\u0e38\" -a 3.5", False, 11, None),
        ("python tools\\worklog.py add   --step \"3 Build\" --task \"...\" --est 3 --dod \"...\"", False, 11, None),
        ("python tools\\worklog.py status", False, 11, None),
        ("", False, 11, None),
        ("\U0001f3a8 Status \u2014 \u0e43\u0e0a\u0e49\u0e04\u0e48\u0e32\u0e40\u0e2b\u0e25\u0e48\u0e32\u0e19\u0e35\u0e49\u0e40\u0e17\u0e48\u0e32\u0e19\u0e31\u0e49\u0e19 (\u0e04\u0e2d\u0e25\u0e31\u0e21\u0e19\u0e4c F)", True, 12, NAVY),
        ("\u2705 Done = \u0e40\u0e2a\u0e23\u0e47\u0e08 \u2192 % Done 100 | \U0001f7e1 In Progress = \u0e01\u0e33\u0e25\u0e31\u0e07\u0e17\u0e33 | \u23f3 Pending = \u0e22\u0e31\u0e07\u0e44\u0e21\u0e48\u0e40\u0e23\u0e34\u0e48\u0e21 | \U0001f6ab Blocked = \u0e15\u0e34\u0e14 dependency", False, 11, None),
        ("", False, 11, None),
        ("\u26a0\ufe0f \u0e02\u0e49\u0e2d\u0e04\u0e27\u0e23\u0e23\u0e30\u0e27\u0e31\u0e07", True, 12, NAVY),
        ("\u2022 \u0e2b\u0e49\u0e32\u0e21\u0e41\u0e17\u0e23\u0e01/\u0e25\u0e1a\u0e04\u0e2d\u0e25\u0e31\u0e21\u0e19\u0e4c A-I \u0e43\u0e19 02_Task_List \u2014 \u0e2a\u0e39\u0e15\u0e23\u0e43\u0e19 01_Dashboard \u0e2d\u0e49\u0e32\u0e07\u0e15\u0e33\u0e41\u0e2b\u0e19\u0e48\u0e07\u0e44\u0e27\u0e49 (\u0e40\u0e1e\u0e34\u0e48\u0e21\u0e44\u0e14\u0e49\u0e15\u0e31\u0e49\u0e07\u0e41\u0e15\u0e48 J)", False, 11, None),
        (f"• เพิ่ม task ได้ต่อเนื่อง — เต็มแต่ละชีตที่ {LAST_ROW} — ระบบสร้าง 02_Task_List_2/_3/... ให้อัตโนมัติ และ 01_Dashboard นับรวมทุกชีตเอง", False, 11, None),
        ("\u2022 \u0e04\u0e48\u0e32\u0e43\u0e19 B (Step) \u0e15\u0e49\u0e2d\u0e07\u0e15\u0e23\u0e07\u0e01\u0e31\u0e1a\u0e23\u0e32\u0e22\u0e0a\u0e37\u0e48\u0e2d\u0e43\u0e19 01_Dashboard \u0e40\u0e1b\u0e4a\u0e30 \u0e44\u0e21\u0e48\u0e07\u0e31\u0e49\u0e19\u0e44\u0e21\u0e48\u0e16\u0e39\u0e01\u0e19\u0e31\u0e1a", False, 11, None),
        ("\u2022 Milestone \u0e16\u0e39\u0e01\u0e01\u0e31\u0e19\u0e2d\u0e2d\u0e01\u0e08\u0e32\u0e01\u0e17\u0e38\u0e01\u0e2a\u0e39\u0e15\u0e23 (D:D,\"<>Milestone\") \u2014 % \u0e2a\u0e30\u0e17\u0e49\u0e2d\u0e19\u0e07\u0e32\u0e19\u0e08\u0e23\u0e34\u0e07\u0e40\u0e17\u0e48\u0e32\u0e19\u0e31\u0e49\u0e19", False, 11, None),
        ("\u2022 \u0e25\u0e1a\u0e0a\u0e35\u0e15 06_Meta = hook \u0e40\u0e25\u0e34\u0e01\u0e1a\u0e31\u0e19\u0e17\u0e36\u0e01\u0e44\u0e1f\u0e25\u0e4c\u0e19\u0e35\u0e49\u0e17\u0e31\u0e19\u0e17\u0e35", False, 11, None),
        ("", False, 11, None),
        ("Steps \u0e02\u0e2d\u0e07\u0e42\u0e04\u0e23\u0e07\u0e01\u0e32\u0e23\u0e19\u0e35\u0e49: " + " | ".join(steps), False, 11, "FF808080"),
    ]
    for i, (text, bold, size, color) in enumerate(lines, start=1):
        c = ws.cell(row=i, column=1, value=text)
        c.font = Font(name=FONT, size=size, bold=bold, color=color)
    return ws


def _task_list_ranges(title):
    return {k: f"'{title}'!${col}$5:${col}${LAST_ROW}"
            for k, col in (("B", "B"), ("D", "D"), ("F", "F"), ("G", "G"), ("K", "K"), ("L", "L"))}


def _sum_across(titles, term_fn):
    """term_fn(ranges-dict-for-one-sheet) -> one formula term; join every task-list sheet's
    term with '+' so a KPI stays correct once 02_Task_List_2/_3/... exist (worklog.py add/ask)."""
    return "+".join(term_fn(_task_list_ranges(t)) for t in titles)


def _kpi_formulas(titles):
    def countifs(status):
        return _sum_across(titles, lambda r: f'COUNTIFS({r["D"]},"<>Milestone",{r["F"]},"*{status}*")')
    est = _sum_across(titles, lambda r: f'SUMIFS({r["K"]},{r["D"]},"<>Milestone")')
    actual = _sum_across(titles, lambda r: f'SUMIFS({r["L"]},{r["D"]},"<>Milestone")')
    est_done = _sum_across(titles, lambda r: f'SUMIFS({r["K"]},{r["D"]},"<>Milestone",{r["F"]},"*Done*")')
    pct_num = _sum_across(titles, lambda r: f'SUMIF({r["D"]},"<>Milestone",{r["G"]})')
    pct_den = _sum_across(titles, lambda r: f'COUNTIF({r["D"]},"<>Milestone")')
    return {
        "A6": f"={countifs('Done')}",
        "C6": f"={countifs('Progress')}",
        "E6": f"={countifs('Pending')}",
        "G6": f"=IFERROR(({pct_num})/({pct_den}),0)",
        "A9": f"={countifs('Blocked')}",
        "C9": f"={est}",
        "E9": f"={actual}",
        "G9": f'=IFERROR(E9/({est_done})-1,"\u2014")',
    }


def _step_row_formulas(titles, step, row):
    def term(status=None):
        return _sum_across(titles, lambda r: f'COUNTIFS({r["B"]},"{step}",{r["D"]},"<>Milestone"'
                                              + (f',{r["F"]},"*{status}*"' if status else "") + ")")
    tasks, done, prog, pend = term(), term("Done"), term("Progress"), term("Pending")
    return {
        f"B{row}": f"={tasks}", f"C{row}": f"={done}", f"D{row}": f"={prog}", f"E{row}": f"={pend}",
        f"F{row}": f"=IFERROR(({done})/({tasks}),0)",
        f"G{row}": f'=IF(F{row}=1,"\u2705 Done",IF(F{row}=0,"\u23f3 Pending","\U0001f7e1 In Progress"))',
    }


def sync_dashboard_formulas(wb):
    """Rewrite 01_Dashboard's formula cells from the current task_list_sheets(wb) -- called after
    cmd_add/cmd_ask, idempotent when the sheet count hasn't changed. Labels/fonts/layout untouched,
    only .value on the cells _kpi_formulas/_step_row_formulas own."""
    if "01_Dashboard" not in wb.sheetnames:
        return
    ws = wb["01_Dashboard"]
    titles = [t.title for t in task_list_sheets(wb)]
    if not titles:
        return
    for cell, formula in _kpi_formulas(titles).items():
        ws[cell] = formula
    head = 17
    r = head + 1
    while ws.cell(row=r, column=1).value:
        step = ws.cell(row=r, column=1).value
        for cell, formula in _step_row_formulas(titles, step, r).items():
            ws[cell] = formula
        r += 1


def sheet_dashboard(wb, project, steps):
    ws = wb.create_sheet("01_Dashboard")
    title_block(ws, f"\U0001f4ca Project Dashboard \u2014 {project}",
                "\u0e04\u0e33\u0e19\u0e27\u0e13\u0e2d\u0e31\u0e15\u0e42\u0e19\u0e21\u0e31\u0e15\u0e34\u0e08\u0e32\u0e01 02_Task_List + 05_Work_Log \u2014 \u0e2b\u0e49\u0e32\u0e21\u0e1e\u0e34\u0e21\u0e1e\u0e4c\u0e17\u0e31\u0e1a\u0e0a\u0e35\u0e15\u0e19\u0e35\u0e49",
                [18, 10, 12, 10, 11, 12, 14])
    kpi_formulas = _kpi_formulas(["02_Task_List"])

    ws["A4"] = "\U0001f3af Overall Progress"
    ws["A4"].font = Font(name=FONT, size=12, bold=True, color=NAVY)
    kpi = [
        ("A6", kpi_formulas["A6"], "A7", "Tasks Done", "General"),
        ("C6", kpi_formulas["C6"], "C7", "In Progress", "General"),
        ("E6", kpi_formulas["E6"], "E7", "Pending", "General"),
        ("G6", kpi_formulas["G6"], "G7", "Overall %", "0%"),
        ("A9", kpi_formulas["A9"], "A10", "\U0001f6ab Blocked", "General"),
        ("C9", kpi_formulas["C9"], "C10", "Est (h)", "0.0"),
        ("E9", kpi_formulas["E9"], "E10", "Actual (h)", "0.0"),
        ("G9", kpi_formulas["G9"],
         "G10", "Variance (\u0e08\u0e23\u0e34\u0e07 vs \u0e1b\u0e23\u0e30\u0e21\u0e32\u0e13 \u0e40\u0e09\u0e1e\u0e32\u0e30 Done)", "0%"),
    ]
    for vcell, formula, lcell, label, fmt in kpi:
        c = ws[vcell]
        c.value = formula
        c.font = Font(name=FONT, size=18, bold=True, color=NAVY)
        c.number_format = fmt
        lab = ws[lcell]
        lab.value = label
        lab.font = Font(name=FONT, size=10, color="FF808080")

    ws["A12"] = "\U0001f916 Work Log (\u0e1a\u0e31\u0e19\u0e17\u0e36\u0e01\u0e2d\u0e31\u0e15\u0e42\u0e19\u0e21\u0e31\u0e15\u0e34)"
    ws["A12"].font = Font(name=FONT, size=12, bold=True, color=NAVY)
    wl = [
        ("A14", "=COUNTA('05_Work_Log'!$F$5:$F$5000)", "A15", "Sessions", "General"),
        ("C14", "=SUM('05_Work_Log'!$D$5:$D$5000)", "C15", "Logged (h)", "0.0"),
        ("E14", "=SUM('05_Work_Log'!$E$5:$E$5000)", "E15", "Turns", "General"),
        ("G14", '=IFERROR(TEXT(MAX(\'05_Work_Log\'!$A$5:$A$5000),"dd/mm/yyyy"),"\u2014")',
         "G15", "Last session", "General"),
    ]
    for vcell, formula, lcell, label, fmt in wl:
        c = ws[vcell]
        c.value = formula
        c.font = Font(name=FONT, size=16, bold=True, color=NAVY)
        c.number_format = fmt
        lab = ws[lcell]
        lab.value = label
        lab.font = Font(name=FONT, size=10, color="FF808080")

    head = 17
    header_row(ws, head, ["Step", "Tasks", "Done", "In Prog", "Pending", "Progress %", "Status"])
    for i, step in enumerate(steps):
        r = head + 1 + i
        ws.cell(row=r, column=1, value=step)
        for cell, formula in _step_row_formulas(["02_Task_List"], step, r).items():
            ws[cell] = formula
        ws[f"F{r}"].number_format = "0%"
    body(ws, head + 1, head + len(steps), 1, 7)
    return ws


def _build_task_list_sheet(wb, sheet_name, display_title, subtitle, index=None):
    ws = wb.create_sheet(sheet_name, index)
    title_block(ws, f"\U0001f4cb {display_title}", subtitle,
                [8, 16, 58, 11, 10, 15, 9, 24, 46, 10, 8, 10, 13, 56, 11, 11])
    header_row(ws, 4, ["ID", "Step", "Task", "Type", "Sprint", "Status", "% Done", "Deliverable",
                       "Notes", "Owner", "Est (h)", "Actual (h)", "Depends On",
                       "Definition of Done", "Start", "Due"])
    ws.freeze_panes = "C5"

    dv_type = DataValidation(type="list", formula1='"' + ",".join(TYPES) + '"', allow_blank=True)
    dv_status = DataValidation(type="list", formula1='"' + ",".join(STATUSES) + '"', allow_blank=True)
    ws.add_data_validation(dv_type)
    ws.add_data_validation(dv_status)
    dv_type.add(f"D5:D{LAST_ROW}")
    dv_status.add(f"F5:F{LAST_ROW}")

    rng = f"F5:F{LAST_ROW}"
    for needle, color in (("Done", "FFC6EFCE"), ("Progress", "FFFFEB9C"),
                          ("Pending", "FFF2F2F2"), ("Blocked", "FFFFC7CE")):
        ws.conditional_formatting.add(rng, CellIsRule(
            operator="containsText", formula=[f'NOT(ISERROR(SEARCH("{needle}",F5)))'],
            fill=PatternFill("solid", bgColor=color)))
    return ws


def _add_task_list_overflow_sheet(wb, project):
    """02_Task_List is full past LAST_ROW -- create the next 02_Task_List_N (worklog.py add/ask),
    positioned right after the current last task-list sheet, same layout, no seed rows."""
    existing = task_list_sheets(wb)
    n = len(existing) + 1
    sheet_name = f"02_Task_List_{n}"
    index = wb.worksheets.index(existing[-1]) + 1
    ws = _build_task_list_sheet(
        wb, sheet_name, f"{project} \u2014 Project Checklist ({n})",
        "\u0e15\u0e48\u0e2d\u0e08\u0e32\u0e01 02_Task_List \u2014 \u0e41\u0e01\u0e49 F (Status) / G (% Done) / L (Actual)",
        index=index)
    for r in range(5, LAST_ROW + 1):
        ws.cell(row=r, column=7).number_format = "0%"
        ws.cell(row=r, column=15).number_format = "dd/mm/yyyy"
        ws.cell(row=r, column=16).number_format = "dd/mm/yyyy"
        for col in (3, 9, 14):
            ws.cell(row=r, column=col).alignment = Alignment(wrap_text=True, vertical="top")
    return ws


def sheet_task_list(wb, project, steps, owner):
    ws = _build_task_list_sheet(
        wb, "02_Task_List", f"{project} \u2014 Project Checklist",
        "\u270f\ufe0f \u0e41\u0e01\u0e49 F (Status) / G (% Done) / L (Actual) \u2014 \u0e0a\u0e35\u0e15\u0e2d\u0e37\u0e48\u0e19\u0e04\u0e33\u0e19\u0e27\u0e13\u0e15\u0e48\u0e2d\u0e40\u0e2d\u0e07")

    # one seeded row per step so the dashboard has something to count from day one
    for i, step in enumerate(steps):
        r = 5 + i
        n = step.split()[0]
        ws.cell(row=r, column=1, value=f"S{n}-1")
        ws.cell(row=r, column=2, value=step)
        ws.cell(row=r, column=3, value=f"\u0e27\u0e32\u0e07\u0e02\u0e2d\u0e1a\u0e40\u0e02\u0e15 {step} \u0e41\u0e25\u0e30\u0e41\u0e15\u0e01\u0e40\u0e1b\u0e47\u0e19 task \u0e22\u0e48\u0e2d\u0e22")
        ws.cell(row=r, column=4, value="Build")
        ws.cell(row=r, column=6, value=STATUSES[2])
        g = ws.cell(row=r, column=7, value=0)
        g.number_format = "0%"
        ws.cell(row=r, column=10, value=owner)
    for r in range(5 + len(steps), LAST_ROW + 1):
        ws.cell(row=r, column=7).number_format = "0%"
    for r in range(5, LAST_ROW + 1):
        ws.cell(row=r, column=15).number_format = "dd/mm/yyyy"
        ws.cell(row=r, column=16).number_format = "dd/mm/yyyy"
        for col in (3, 9, 14):
            ws.cell(row=r, column=col).alignment = Alignment(wrap_text=True, vertical="top")
    body(ws, 5, 5 + len(steps) - 1, 1, 16)
    return ws


def sheet_progress(wb, steps):
    ws = wb.create_sheet("03_Progress_Visual")
    title_block(ws, "\U0001f4ca Progress Visual (by Step)",
                "\u0e41\u0e16\u0e1a\u0e40\u0e15\u0e47\u0e21 = \u0e40\u0e2a\u0e23\u0e47\u0e08 \u2014 \u0e04\u0e33\u0e19\u0e27\u0e13\u0e08\u0e32\u0e01 01_Dashboard",
                [22, 12, 12, 46])
    header_row(ws, 4, ["Step", "Progress %", "Bar", "Status"])
    for i, step in enumerate(steps):
        r, d = 5 + i, 18 + i          # dashboard step rows start at 18
        ws.cell(row=r, column=1, value=step)
        c = ws.cell(row=r, column=2, value=f"='01_Dashboard'!F{d}")
        c.number_format = "0%"
        ws.cell(row=r, column=3,
                value=f'=REPT("\u2588",ROUND(B{r}*20,0))&REPT("\u2591",20-ROUND(B{r}*20,0))')
        ws.cell(row=r, column=4, value=f"='01_Dashboard'!G{d}")
    body(ws, 5, 4 + len(steps), 1, 4)
    return ws


def sheet_next_actions(wb, steps):
    ws = wb.create_sheet("04_Next_Actions")
    title_block(ws, "\U0001f3af Next Actions \u2014 \u0e25\u0e33\u0e14\u0e31\u0e1a\u0e01\u0e32\u0e23\u0e2a\u0e31\u0e48\u0e07 AI",
                "\u0e2a\u0e31\u0e48\u0e07\u0e17\u0e35\u0e25\u0e30\u0e02\u0e31\u0e49\u0e19 \u2014 \u0e2a\u0e16\u0e32\u0e19\u0e30\u0e14\u0e36\u0e07\u0e08\u0e32\u0e01 01_Dashboard \u0e2d\u0e31\u0e15\u0e42\u0e19\u0e21\u0e31\u0e15\u0e34",
                [8, 62, 18, 16, 12])
    header_row(ws, 4, ["\u0e25\u0e33\u0e14\u0e31\u0e1a", "Prompt \u0e17\u0e35\u0e48\u0e08\u0e30\u0e2a\u0e31\u0e48\u0e07", "Step", "\u0e2a\u0e16\u0e32\u0e19\u0e30", "Progress %"])
    for i, step in enumerate(steps):
        r, d = 5 + i, 18 + i
        ws.cell(row=r, column=1, value=i + 1)
        ws.cell(row=r, column=2, value=f"\u2014 \u0e40\u0e02\u0e35\u0e22\u0e19 prompt \u0e02\u0e2d\u0e07 {step} \u0e17\u0e35\u0e48\u0e19\u0e35\u0e48 \u2014")
        ws.cell(row=r, column=3, value=step)
        ws.cell(row=r, column=4, value=f"='01_Dashboard'!G{d}")
        c = ws.cell(row=r, column=5, value=f"='01_Dashboard'!F{d}")
        c.number_format = "0%"
    body(ws, 5, 4 + len(steps), 1, 5)
    return ws


def sheet_work_log(wb, project):
    ws = wb.create_sheet("05_Work_Log")
    title_block(ws, f"\U0001f916 Work Log \u2014 {project}",
                "\u0e40\u0e02\u0e35\u0e22\u0e19\u0e42\u0e14\u0e22 Stop hook \u0e2d\u0e31\u0e15\u0e42\u0e19\u0e21\u0e31\u0e15\u0e34 \u2014 1 session = 1 \u0e41\u0e16\u0e27 \u2014 \u0e2b\u0e49\u0e32\u0e21\u0e41\u0e01\u0e49\u0e14\u0e49\u0e27\u0e22\u0e21\u0e37\u0e2d",
                WL_WIDTHS)
    header_row(ws, 4, WL_HEADERS)
    ws.freeze_panes = "A5"
    for r in range(5, 5001):
        ws.cell(row=r, column=1).number_format = "dd/mm/yyyy"
        ws.cell(row=r, column=4).number_format = "0.00"
        for col in (7, 8, 9):
            ws.cell(row=r, column=col).alignment = Alignment(wrap_text=True, vertical="top")
    return ws


def sheet_meta(wb, project, steps):
    ws = wb.create_sheet("06_Meta")
    rows = [("worklog_version", VERSION), ("project", project),
            ("created", datetime.now().strftime("%Y-%m-%d %H:%M")), ("steps", "|".join(steps))]
    for i, (k, v) in enumerate(rows, start=1):
        ws.cell(row=i, column=1, value=k)
        ws.cell(row=i, column=2, value=v)
    ws.column_dimensions["A"].width = 18
    ws.column_dimensions["B"].width = 60
    ws.sheet_state = "hidden"
    return ws


# ------------------------------------------------------------------ safe save

def _valid_zip(path):
    """True only for a zip whose members all pass their CRC check.

    2026-12-08: Document's checklist had a bad CRC inside an otherwise valid zip directory;
    is_zipfile() said yes and the broken file nearly replaced the good .bak."""
    import zipfile
    try:
        with zipfile.ZipFile(path) as z:
            return z.testzip() is None
    except Exception:
        return False


def save(wb, path):
    """Backup then save atomically. Returns False when Excel holds the file open.

    2026-12-01: a direct wb.save(path) cut short left app-n's checklist half written
    (BadZipFile) and the overnight loop died on it; the next mutation would also have copied
    the broken file over the good .bak. So: write a sibling temp file, os.replace it in,
    and never back up a file that is not a valid workbook."""
    tmp = path.with_name(path.name + ".tmp")            # same folder -> os.replace is atomic
    try:
        if path.exists() and _valid_zip(path):
            bak = path.with_suffix(path.suffix + ".bak")
            bak.write_bytes(path.read_bytes())
        wb.save(tmp)
        os.replace(tmp, path)
        return True
    except Exception:                                   # PermissionError = Excel has it open
        return False
    finally:
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass


def queue_pending(project_dir, record):
    try:
        with (project_dir / PENDING).open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except Exception:
        pass


def drain_pending(project_dir):
    p = project_dir / PENDING
    if not p.exists():
        return []
    out = []
    try:
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if line.startswith("{"):
                try:
                    out.append(json.loads(line))
                except Exception:
                    pass
    except Exception:
        return []
    return out


# ------------------------------------------------------------------ transcript reading

def read_transcript(path):
    try:
        raw = Path(path).read_text(encoding="utf-8", errors="replace")
    except Exception:
        return []
    out = []
    for line in raw.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                out.append(json.loads(line))
            except Exception:
                pass
    return out


def ts_of(entry):
    t = entry.get("timestamp")
    if not t:
        return None
    try:
        return datetime.fromisoformat(str(t).replace("Z", "+00:00")).astimezone()
    except Exception:
        return None


def is_real_prompt(o):
    if o.get("type") != "user" or o.get("isMeta"):
        return False
    content = (o.get("message") or {}).get("content")
    if not isinstance(content, str) or not content.strip():
        return False
    if "promptSource" not in o and "origin" not in o:
        return False
    return not content.lstrip().startswith("<")


def assistant_text(o):
    blocks = (o.get("message") or {}).get("content")
    if not isinstance(blocks, list):
        return ""
    return "\n".join(b.get("text", "") for b in blocks
                     if isinstance(b, dict) and b.get("type") == "text").strip()


def edited_files(entries):
    names = []
    for o in entries:
        blocks = (o.get("message") or {}).get("content")
        if not isinstance(blocks, list):
            continue
        for b in blocks:
            if not isinstance(b, dict) or b.get("type") != "tool_use":
                continue
            if b.get("name") not in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
                continue
            fp = (b.get("input") or {}).get("file_path") or (b.get("input") or {}).get("notebook_path")
            if fp:
                name = Path(str(fp)).name
                if name not in names:
                    names.append(name)
    return names


def session_summary(entries):
    """(first_prompt, last_reply, first_ts, last_ts, turns, files, task_ids)"""
    prompts = [o for o in entries if is_real_prompt(o)]
    first_prompt = prompts[0]["message"]["content"] if prompts else ""
    reply, last_ts, first_ts = "", None, None
    for o in entries:
        t = ts_of(o)
        if t:
            first_ts = t if (first_ts is None or t < first_ts) else first_ts
            last_ts = t if (last_ts is None or t > last_ts) else last_ts
        if o.get("type") == "assistant":
            text = assistant_text(o)
            if text:
                reply = text
    ids = []
    for text in [p["message"]["content"] for p in prompts] + [reply]:
        for m in TASK_ID.findall(text or ""):
            if m not in ids:
                ids.append(m)
    return first_prompt, reply, first_ts, last_ts, len(prompts), edited_files(entries), ids


# Turns not started by a typed prompt: `! cmd` input/output and background-task
# notifications. Without them a turn is timed from the last typed prompt, so every
# such turn re-adds the whole idle gap since then.
TURN_TAGS = ("<bash-input>", "<bash-stdout>", "<bash-stderr>", "<task-notification>", "<command-name>")


def is_turn_start(o):
    if is_real_prompt(o):
        return True
    if o.get("type") != "user" or o.get("isMeta"):
        return False
    content = (o.get("message") or {}).get("content")
    return isinstance(content, str) and content.lstrip().startswith(TURN_TAGS)


def turn_elapsed(entries):
    """Last turn start -> last activity of any kind. A turn that ends on a tool call
    (no closing text block) still has a duration."""
    p_ts = None
    for o in entries:
        if is_turn_start(o):
            p_ts = ts_of(o) or p_ts
    if not p_ts:
        return 0.0
    last = None
    for o in entries:
        t = ts_of(o)
        if t and t > p_ts and (last is None or t > last):
            last = t
    return (last - p_ts).total_seconds() if last else 0.0


def git_info(cwd):
    def run(*args):
        try:
            r = subprocess.run(["git", "-C", str(cwd)] + list(args), capture_output=True,
                               text=True, timeout=5, encoding="utf-8", errors="replace")
            return r.stdout.strip() if r.returncode == 0 else ""
        except Exception:
            return ""
    return run("rev-parse", "--abbrev-ref", "HEAD"), run("log", "-1", "--format=%h")


# ------------------------------------------------------------------ work-log writing

def merge_cell_list(existing, new_items, limit=40):
    have = [x for x in str(existing or "").split(", ") if x]
    for item in new_items:
        if item and item not in have:
            have.append(item)
    return ", ".join(have[:limit])


def apply_record(ws, rec):
    """Insert or update the row for rec['session']."""
    row = None
    for r in range(5, ws.max_row + 2):
        v = ws.cell(row=r, column=6).value
        if v == rec["session"]:
            row = r
            break
        if v in (None, ""):
            row = r
            break
    if row is None:
        row = ws.max_row + 1

    fresh = ws.cell(row=row, column=6).value in (None, "")
    if fresh:
        ws.cell(row=row, column=1, value=datetime.strptime(rec["date"], "%Y-%m-%d")).number_format = "dd/mm/yyyy"
        ws.cell(row=row, column=2, value=rec["start"])
        ws.cell(row=row, column=6, value=rec["session"])
        ws.cell(row=row, column=7, value=rec["goal"])
        hours = 0.0
        turns = 0
    else:
        hours = float(ws.cell(row=row, column=4).value or 0)
        turns = int(ws.cell(row=row, column=5).value or 0)

    ws.cell(row=row, column=3, value=rec["end"])
    ws.cell(row=row, column=4, value=round(hours + rec["hours"], 2)).number_format = "0.00"
    ws.cell(row=row, column=5, value=turns + rec["turns"])
    ws.cell(row=row, column=8, value=rec["result"])
    ws.cell(row=row, column=9,
            value=merge_cell_list(ws.cell(row=row, column=9).value, rec["files"]))
    ws.cell(row=row, column=10,
            value=merge_cell_list(ws.cell(row=row, column=10).value, rec["commits"], limit=12))
    ws.cell(row=row, column=11,
            value=merge_cell_list(ws.cell(row=row, column=11).value, rec["tasks"], limit=12))
    ws.cell(row=row, column=12, value=rec["branch"])
    for col in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12):
        ws.cell(row=row, column=col).font = Font(name=FONT, size=11)
    for col in (7, 8, 9):
        ws.cell(row=row, column=col).alignment = Alignment(wrap_text=True, vertical="top")


def write_records(path, records):
    wb = openpyxl.load_workbook(path)
    if "05_Work_Log" not in wb.sheetnames:
        sheet_work_log(wb, path.stem.replace(SUFFIX.replace(".xlsx", ""), ""))
    ws = wb["05_Work_Log"]
    for rec in records:
        apply_record(ws, rec)
    return save(wb, path)


# ------------------------------------------------------------------ task list access

def find_task(wb, task_id):
    """Row for task_id. A duplicated id resolves to the first row not yet Done,
    so an open duplicate stays reachable by start/done/block."""
    first = (None, None)
    for ws in task_list_sheets(wb):
        for r in range(5, LAST_ROW + 1):
            if str(ws.cell(row=r, column=1).value or "").strip().upper() == task_id.upper():
                if "Done" not in str(ws.cell(row=r, column=6).value or ""):
                    return ws, r
                if first[0] is None:
                    first = (ws, r)
    return first


def open_project(args):
    project_dir = Path(getattr(args, "dir", None) or Path.cwd()).resolve()
    path = workbook_path(project_dir)
    if not path.exists():
        print(f"\u274c \u0e44\u0e21\u0e48\u0e1e\u0e1a {path.name} \u2014 \u0e2a\u0e31\u0e48\u0e07 worklog.py init \u0e01\u0e48\u0e2d\u0e19")
        return None, None
    return project_dir, path


# ------------------------------------------------------------------ commands

def cmd_init(args, cfg):
    project_dir = Path(args.dir or Path.cwd()).resolve()
    project = args.project or project_dir.name
    steps = [s.strip() for s in args.steps.split(",")] if args.steps else list(cfg["steps"])
    path = workbook_path(project_dir, project)
    if path.exists() and not args.force:
        print(f"\u2139\ufe0f  \u0e21\u0e35\u0e2d\u0e22\u0e39\u0e48\u0e41\u0e25\u0e49\u0e27: {path}")
        return 0
    build_workbook(path, project, steps, args.owner or cfg.get("owner", ""))
    print(f"\u2705 \u0e2a\u0e23\u0e49\u0e32\u0e07 {path}")
    print("   steps: " + " | ".join(steps))
    return 0


def cmd_adopt(args, cfg):
    project_dir, path = open_project(args)
    if not path:
        return 1
    wb = openpyxl.load_workbook(path)
    risky = []
    for ws in wb.worksheets:
        if getattr(ws, "_charts", None) or getattr(ws, "_images", None):
            risky.append(ws.title)
    if risky and not args.force:
        print("\u26a0\ufe0f  \u0e0a\u0e35\u0e15\u0e15\u0e48\u0e2d\u0e44\u0e1b\u0e19\u0e35\u0e49\u0e21\u0e35 chart/\u0e23\u0e39\u0e1b: " + ", ".join(risky))
        print("   openpyxl \u0e08\u0e30\u0e17\u0e33\u0e2b\u0e32\u0e22\u0e15\u0e2d\u0e19 save \u2014 \u0e43\u0e0a\u0e49 --force \u0e16\u0e49\u0e32\u0e22\u0e2d\u0e21\u0e23\u0e31\u0e1a (\u0e21\u0e35 .bak \u0e43\u0e2b\u0e49)")
        return 1
    project = path.stem.replace("_Project_Checklist", "")
    if "05_Work_Log" not in wb.sheetnames:
        sheet_work_log(wb, project)
    if "06_Meta" not in wb.sheetnames:
        steps = []
        if "02_Task_List" in wb.sheetnames:
            tl = wb["02_Task_List"]
            for r in range(5, LAST_ROW + 1):
                v = tl.cell(row=r, column=2).value
                if v and v not in steps:
                    steps.append(str(v))
        sheet_meta(wb, project, steps or cfg["steps"])
    if not save(wb, path):
        print("\u274c \u0e40\u0e02\u0e35\u0e22\u0e19\u0e44\u0e21\u0e48\u0e44\u0e14\u0e49 \u2014 \u0e1b\u0e34\u0e14 Excel \u0e01\u0e48\u0e2d\u0e19")
        return 1
    print(f"\u2705 {path.name} \u0e23\u0e31\u0e1a log \u0e2d\u0e31\u0e15\u0e42\u0e19\u0e21\u0e31\u0e15\u0e34\u0e41\u0e25\u0e49\u0e27 (\u0e40\u0e1e\u0e34\u0e48\u0e21 05_Work_Log + 06_Meta)")
    return 0


def _set_status(args, cfg, status, pct):
    project_dir, path = open_project(args)
    if not path:
        return 1
    wb = openpyxl.load_workbook(path)
    ws, r = find_task(wb, args.id)
    if not r:
        print(f"\u274c \u0e44\u0e21\u0e48\u0e1e\u0e1a task {args.id}")
        return 1
    ws.cell(row=r, column=6, value=status)
    g = ws.cell(row=r, column=7, value=pct)
    g.number_format = "0%"
    if getattr(args, "note", None):
        old = ws.cell(row=r, column=9).value
        ws.cell(row=r, column=9, value=(f"{old} | " if old else "") + args.note)
    if getattr(args, "actual", None) is not None:
        ws.cell(row=r, column=12, value=args.actual)
    today = datetime.now()
    if pct >= 0.5 and not ws.cell(row=r, column=15).value:
        ws.cell(row=r, column=15, value=today).number_format = "dd/mm/yyyy"
    if pct == 1:
        ws.cell(row=r, column=16, value=today).number_format = "dd/mm/yyyy"
    if not save(wb, path):
        print("\u274c \u0e40\u0e02\u0e35\u0e22\u0e19\u0e44\u0e21\u0e48\u0e44\u0e14\u0e49 \u2014 \u0e1b\u0e34\u0e14 Excel \u0e01\u0e48\u0e2d\u0e19")
        return 1
    print(f"\u2705 {args.id} \u2192 {status} ({int(pct*100)}%)")
    return 0


def cmd_start(args, cfg):
    return _set_status(args, cfg, STATUSES[1], 0.5)


def cmd_done(args, cfg):
    return _set_status(args, cfg, STATUSES[0], 1.0)


def cmd_block(args, cfg):
    return _set_status(args, cfg, STATUSES[3], 0.0)


def _open_row_for_write(wb, project):
    """First free row 5..LAST_ROW across every 02_Task_List* sheet -- creates the next
    02_Task_List_N (PROGRESS.md 2026-08-26: "เพิ่ม sheet ใหม่" over raising LAST_ROW)
    the moment every existing one is full. Returns (ws, row, just_created)."""
    for ws in task_list_sheets(wb):
        row = 5
        while row <= LAST_ROW and ws.cell(row=row, column=1).value not in (None, ""):
            row += 1
        if row <= LAST_ROW:
            return ws, row, False
    return _add_task_list_overflow_sheet(wb, project), 5, True


def _count_id_prefix(wb, prefix):
    return sum(1 for ws in task_list_sheets(wb) for r in range(5, LAST_ROW + 1)
               if str(ws.cell(row=r, column=1).value or "").startswith(prefix))


def cmd_add(args, cfg):
    project_dir, path = open_project(args)
    if not path:
        return 1
    wb = openpyxl.load_workbook(path)
    project = path.stem.replace("_Project_Checklist", "")
    ws, row, created = _open_row_for_write(wb, project)
    prefix = args.step.split()[0]
    n = 1 + _count_id_prefix(wb, f"S{prefix}-")
    task_id = args.id or f"S{prefix}-{n}"
    if find_task(wb, task_id)[0] is not None:
        print(f"❌ {task_id} มีอยู่แล้ว — ใช้ --id อื่น (เช่น S{prefix}-...)")
        return 1
    values = {1: task_id, 2: args.step, 3: args.task, 4: args.type, 6: STATUSES[2], 7: 0,
              8: args.deliverable or "", 10: args.owner or cfg.get("owner", ""),
              11: args.est, 13: args.depends or "", 14: args.dod or ""}
    for col, val in values.items():
        ws.cell(row=row, column=col, value=val).font = Font(name=FONT, size=11)
    ws.cell(row=row, column=7).number_format = "0%"
    sync_dashboard_formulas(wb)
    if not save(wb, path):
        print("❌ เขียนไม่ได้ — ปิด Excel ก่อน")
        return 1
    if created:
        print(f"ℹ️  02_Task_List เต็ม — สร้าง {ws.title} ให้แล้ว")
    print(f"✅ เพิ่ม {task_id} — {args.task}")
    return 0


QSTEP = "❓ Questions"


def cmd_ask(args, cfg):
    """Park a question in the workbook instead of stopping to ask."""
    project_dir, path = open_project(args)
    if not path:
        return 1
    wb = openpyxl.load_workbook(path)
    project = path.stem.replace("_Project_Checklist", "")
    ws, row, created = _open_row_for_write(wb, project)
    n = 1 + _count_id_prefix(wb, "Q-")
    qid = f"Q-{n}"
    note = f"ถามเมื่อ {datetime.now():%d/%m/%Y %H:%M}"
    if args.context:
        note += f" | {args.context}"
    opts = [" ".join(o.replace("|", "/").split()) for o in args.option or [] if o.strip()]
    if opts:                                 # the Flow page turns these lines into buttons
        note += f"\nตัวเลือก ({'หลายข้อ' if args.multi else 'ข้อเดียว'}):" + "".join(f"\n{i}) {o}" for i, o in enumerate(opts, 1))
    values = {1: qid, 2: QSTEP, 3: args.question, 4: "Doc", 6: STATUSES[3], 7: 0,
              9: note, 10: args.owner or cfg.get("owner", ""), 14: args.assumed or ""}
    for col, val in values.items():
        ws.cell(row=row, column=col, value=val).font = Font(name=FONT, size=11)
    ws.cell(row=row, column=7).number_format = "0%"
    for col in (3, 9, 14):
        ws.cell(row=row, column=col).alignment = Alignment(wrap_text=True, vertical="top")
    sync_dashboard_formulas(wb)
    if not save(wb, path):
        queue = project_dir / "QUESTIONS.md"
        with queue.open("a", encoding="utf-8") as f:
            f.write(f"- [{datetime.now():%Y-%m-%d %H:%M}] {args.question}\n")
        print(f"⚠️  Excel เปิดค้าง — เก็บคำถามไว้ที่ {queue}")
        return 0
    if created:
        print(f"ℹ️  02_Task_List เต็ม — สร้าง {ws.title} ให้แล้ว")
    print(f"✅ {qid} บันทึกคำถามไว้แล้ว ({path.name})")
    if len(opts) < 2:
        print("⚠️  คำถามนี้ไม่มีตัวเลือกให้ผู้ใช้กด — ครั้งต่อไปใส่ --option \"...\" 2-4 ข้อ (เลือกได้หลายข้อ: --multi)")
    return 0


def cmd_questions(args, cfg):
    project_dir, path = open_project(args)
    if not path:
        return 1
    wb = openpyxl.load_workbook(path, data_only=True)
    rows = []
    for ws in task_list_sheets(wb):
        for r in range(5, LAST_ROW + 1):
            tid = str(ws.cell(row=r, column=1).value or "")
            if not tid.startswith("Q-"):
                continue
            st = str(ws.cell(row=r, column=6).value or "")
            if args.all or "Done" not in st:
                rows.append((tid, st, ws.cell(row=r, column=3).value,
                             ws.cell(row=r, column=14).value, ws.cell(row=r, column=9).value))
    if not rows:
        print("✅ ไม่มีคำถามค้าง")
        return 0
    print(f"❓ คำถามค้าง {len(rows)} ข้อ — {path.name}")
    for tid, st, q, assumed, note in rows:
        print(f"  {tid:<6} {clip(q, 100)}")
        if assumed:
            print(f"         ↳ ทำไปก่อนโดยสมมติว่า: {clip(assumed, 90)}")
        if note:
            print(f"         ↳ {clip(note, 90)}")
    return 0


def cmd_answered(args, cfg):
    args.note = args.answer
    args.actual = None
    return _set_status(args, cfg, STATUSES[0], 1.0)


def cmd_status(args, cfg):
    project_dir, path = open_project(args)
    if not path:
        return 1
    wb = openpyxl.load_workbook(path, data_only=True)
    done = prog = pend = block = 0
    est = act = 0.0
    open_rows = []
    for ws in task_list_sheets(wb):
        for r in range(5, LAST_ROW + 1):
            tid = ws.cell(row=r, column=1).value
            if not tid:
                continue
            if ws.cell(row=r, column=4).value == "Milestone":
                continue
            st = str(ws.cell(row=r, column=6).value or "")
            est += float(ws.cell(row=r, column=11).value or 0)
            act += float(ws.cell(row=r, column=12).value or 0)
            if "Done" in st:
                done += 1
            elif "Progress" in st:
                prog += 1
                open_rows.append((tid, ws.cell(row=r, column=3).value, st))
            elif "Blocked" in st:
                block += 1
                open_rows.append((tid, ws.cell(row=r, column=3).value, st))
            else:
                pend += 1
                open_rows.append((tid, ws.cell(row=r, column=3).value, st))
    total = done + prog + pend + block
    pct = (done / total * 100) if total else 0
    if getattr(args, "json", False):
        # actionable = what an autonomous run can still move: open rows that are not
        # parked questions (Q-n) and not already blocked
        actionable = [t for t, _, s in open_rows
                      if not str(t).startswith("Q-") and "Blocked" not in s]
        print(json.dumps({
            "workbook": path.name, "percent": round(pct, 1), "total": total,
            "done": done, "in_progress": prog, "pending": pend, "blocked": block,
            "actionable": len(actionable), "actionable_ids": actionable,
            "open_ids": [str(t) for t, _, _ in open_rows],
        }, ensure_ascii=False))
        return 0
    print(f"\U0001f4ca {path.stem}  \u2014  {pct:.0f}%  ({done}/{total} done)")
    print(f"   \U0001f7e1 {prog} in progress | \u23f3 {pend} pending | \U0001f6ab {block} blocked")
    print(f"   Est {est:.1f} h | Actual {act:.1f} h")
    if "05_Work_Log" in wb.sheetnames:
        wl = wb["05_Work_Log"]
        sessions = hours = 0
        last = None
        for r in range(5, wl.max_row + 1):
            if wl.cell(row=r, column=6).value:
                sessions += 1
                hours += float(wl.cell(row=r, column=4).value or 0)
                last = wl.cell(row=r, column=1).value or last
        when = last.strftime("%d/%m/%Y") if isinstance(last, datetime) else "\u2014"
        print(f"   \U0001f916 work log: {sessions} sessions | {hours:.1f} h | \u0e25\u0e48\u0e32\u0e2a\u0e38\u0e14 {when}")
    print("   \u0e04\u0e07\u0e04\u0e49\u0e32\u0e07:")
    for tid, task, st in open_rows[:12]:
        print(f"     {st[:2]} {tid:<8} {clip(task, 70)}")
    if len(open_rows) > 12:
        print(f"     \u2026 \u0e2d\u0e35\u0e01 {len(open_rows)-12} task")
    return 0


SERVICEGEN = Path(__file__).resolve().parent / "servicegen.py"


def ensure_service_scripts(project_dir):
    """docs\\start.ps1 / stop.ps1 / restart.ps1 for every project - generated once."""
    docs = project_dir / "docs"
    if all((docs / n).exists() for n in ("start.ps1", "stop.ps1", "restart.ps1")):
        return
    if not SERVICEGEN.exists():
        return
    try:
        r = subprocess.run([sys.executable, str(SERVICEGEN), "gen", "--dir", str(project_dir)],
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=60)
        if r.returncode == 0:
            print("\U0001f527 สร้าง docs\\start.ps1 / stop.ps1 / restart.ps1 ให้แล้ว "
                  "— ถ้ายังไม่รู้คำสั่ง start จะขึ้นเตือนในไฟล์ ให้แก้แล้วใช้ได้เลย")
    except Exception:
        pass


def cmd_hook(args, cfg):
    if openpyxl is None or not cfg.get("enabled"):
        return 0
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0
    project_dir = Path(payload.get("cwd") or Path.cwd()).resolve()
    path = workbook_path(project_dir)

    if args.event == "session-start":
        if not is_managed_project(project_dir, cfg):
            return 0
        if cfg.get("auto_create") and not path.exists():
            try:
                build_workbook(path, project_dir.name, list(cfg["steps"]), cfg.get("owner", ""))
                print(f"\U0001f4d2 \u0e2a\u0e23\u0e49\u0e32\u0e07 {path.name} \u2014 work log \u0e02\u0e2d\u0e07\u0e42\u0e1b\u0e23\u0e40\u0e08\u0e01\u0e15\u0e4c\u0e19\u0e35\u0e49\u0e08\u0e30\u0e16\u0e39\u0e01\u0e1a\u0e31\u0e19\u0e17\u0e36\u0e01\u0e2d\u0e31\u0e15\u0e42\u0e19\u0e21\u0e31\u0e15\u0e34")
            except Exception:
                pass
        if cfg.get("service_scripts", True):
            ensure_service_scripts(project_dir)
        return 0

    # stop
    if project_dir.name in (cfg.get("skip_projects") or []):
        return 0
    if not path.exists() or not is_managed_workbook(path):
        return 0
    entries = read_transcript(payload.get("transcript_path"))
    if not entries:
        return 0
    elapsed = turn_elapsed(entries)
    if elapsed < cfg.get("min_seconds", 60):
        return 0
    goal, reply, first_ts, last_ts, turns, files, tasks = session_summary(entries)
    branch, commit = git_info(project_dir)
    now = datetime.now()
    rec = {
        "session": str(payload.get("session_id") or "")[:8] or now.strftime("%H%M%S"),
        "date": (first_ts or now).strftime("%Y-%m-%d"),
        "start": (first_ts or now).strftime("%H:%M"),
        "end": (last_ts or now).strftime("%H:%M"),
        "hours": round(elapsed / 3600, 2),
        "turns": 1,
        "goal": clip(goal, 300),
        "result": clip(reply, 500),
        "files": files[:40],
        "commits": [commit] if commit else [],
        "tasks": tasks,
        "branch": branch,
    }
    records = drain_pending(project_dir) + [rec]
    try:
        ok = write_records(path, records)
    except Exception:
        ok = False
    if ok:
        try:
            (project_dir / PENDING).unlink(missing_ok=True)
        except Exception:
            pass
    else:
        queue_pending(project_dir, rec)
    return 0


# ------------------------------------------------------------------ cli

def main():
    utf8_stdout()
    cfg = load_config()
    ap = argparse.ArgumentParser(prog="worklog", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")

    p = sub.add_parser("init", help="create the checklist workbook")
    p.add_argument("--dir")
    p.add_argument("--project")
    p.add_argument("--steps", help='comma separated, e.g. "1 Setup,2 Build,3 Test"')
    p.add_argument("--owner")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("adopt", help="add 05_Work_Log + 06_Meta to an existing checklist")
    p.add_argument("--dir")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_adopt)

    for name, fn, help_ in (("start", cmd_start, "mark In Progress (50 percent)"),
                            ("done", cmd_done, "mark Done (100 percent)"),
                            ("block", cmd_block, "mark Blocked")):
        p = sub.add_parser(name, help=help_)
        p.add_argument("id")
        p.add_argument("-n", "--note")
        p.add_argument("-a", "--actual", type=float)
        p.add_argument("--dir")
        p.set_defaults(func=fn)

    p = sub.add_parser("add", help="append a task")
    p.add_argument("--step", required=True)
    p.add_argument("--task", required=True)
    p.add_argument("--type", default="Build", choices=TYPES)
    p.add_argument("--est", type=float, default=2)
    p.add_argument("--deliverable")
    p.add_argument("--dod")
    p.add_argument("--depends")
    p.add_argument("--owner")
    p.add_argument("--id")
    p.add_argument("--dir")
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("ask", help="park a question in the workbook instead of blocking")
    p.add_argument("question")
    p.add_argument("--option", action="append", help="a choice the user can press, in Thai; repeat 2-4 times")
    p.add_argument("--multi", action="store_true", help="the user may pick several options")
    p.add_argument("--assumed", help="what you assumed and kept working with")
    p.add_argument("--context", help="where it came from (file, task id)")
    p.add_argument("--owner")
    p.add_argument("--dir")
    p.set_defaults(func=cmd_ask)

    p = sub.add_parser("questions", help="list parked questions")
    p.add_argument("--all", action="store_true", help="include answered ones")
    p.add_argument("--dir")
    p.set_defaults(func=cmd_questions)

    p = sub.add_parser("answered", help="close a parked question")
    p.add_argument("id")
    p.add_argument("answer")
    p.add_argument("--dir")
    p.set_defaults(func=cmd_answered)

    p = sub.add_parser("status", help="outstanding work + logged hours")
    p.add_argument("--dir")
    p.add_argument("--json", action="store_true",
                   help="machine-readable counts (used by tools\\autorun.ps1)")
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("hook", help="Claude Code hook entry point (stdin JSON)")
    p.add_argument("--event", required=True, choices=["session-start", "stop"])
    p.set_defaults(func=cmd_hook)

    args = ap.parse_args()
    if not getattr(args, "func", None):
        ap.print_help()
        return 0
    if openpyxl is None:
        print("\u274c \u0e15\u0e49\u0e2d\u0e07\u0e15\u0e34\u0e14\u0e15\u0e31\u0e49\u0e07 openpyxl: pip install openpyxl")
        return 1
    return args.func(args, cfg)


if __name__ == "__main__":
    try:
        sys.exit(main() or 0)
    except SystemExit:
        raise
    except Exception as e:
        if len(sys.argv) > 1 and sys.argv[1] == "hook":
            sys.exit(0)                  # a logger must never wedge a session
        print(f"❌ worklog {sys.argv[1] if len(sys.argv) > 1 else ''}: "
              f"{type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(1)                      # CLI: a silent exit 0 hid a corrupt checklist (Q-37)
