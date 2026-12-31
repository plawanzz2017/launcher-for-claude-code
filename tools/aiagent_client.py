# -*- coding: utf-8 -*-
"""Checklist reader of the Launcher page: the "งาน" column and the stages of a program.

The Launcher asks through run("checklist:progress" | "checklist:tasks", ...); here the workbook is read directly.
"""
from __future__ import annotations

import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

SUFFIX = "_Project_Checklist.xlsx"
FIRST_ROW, LAST_ROW = 5, 400
TASK_LIST_RE = re.compile(r"^02_Task_List(?:_(\d+))?$")
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
REL_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
PKG_REL = "{http://schemas.openxmlformats.org/package/2006/relationships}Relationship"
CELL_RE = re.compile(r"^([A-Z]+)(\d+)$")


def _shared_strings(z: zipfile.ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in z.namelist():
        return []
    root = ET.fromstring(z.read("xl/sharedStrings.xml"))
    return ["".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t"))
            for si in root.findall("m:si", NS)]


def _task_sheets(z: zipfile.ZipFile) -> list[str]:
    """Zip paths of 02_Task_List, 02_Task_List_2, ... in that order."""
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    target = {r.get("Id"): r.get("Target") for r in rels.iter(PKG_REL)}
    found = []
    for s in wb.iter(f"{{{NS['m']}}}sheet"):
        m = TASK_LIST_RE.match(s.get("name") or "")
        if m:
            t = target.get(s.get(REL_NS), "").lstrip("/")
            found.append((int(m.group(1) or 0), t if t.startswith("xl/") else "xl/" + t))
    return [p for _, p in sorted(found)]


def _cell_text(c: ET.Element, shared: list[str]) -> str:
    kind = c.get("t")
    if kind == "inlineStr":
        return "".join(t.text or "" for t in c.iter(f"{{{NS['m']}}}t"))
    v = c.find("m:v", NS)
    if v is None or v.text is None:
        return ""
    if kind == "s":
        i = int(v.text)
        return shared[i] if 0 <= i < len(shared) else ""
    return v.text


def _task_rows(path: Path, wanted: tuple[str, ...]):
    """Yield {column letter: text} for every task row (ID set, not a Milestone), in sheet order."""
    want = set(wanted) | {"A", "D"}
    with zipfile.ZipFile(path) as z:
        shared = _shared_strings(z)
        for sheet in _task_sheets(z):
            root = ET.fromstring(z.read(sheet))
            for row in root.iter(f"{{{NS['m']}}}row"):
                r = int(row.get("r") or 0)
                if r < FIRST_ROW or r > LAST_ROW:
                    continue
                cols = {}
                for c in row.findall("m:c", NS):
                    m = CELL_RE.match(c.get("r") or "")
                    if m and m.group(1) in want:
                        cols[m.group(1)] = _cell_text(c, shared)
                if not cols.get("A", "").strip() or cols.get("D") == "Milestone":
                    continue
                yield cols


def workbook_progress(path: Path) -> dict:
    done = prog = pend = block = 0
    for cols in _task_rows(path, ("F",)):
        st = cols.get("F", "")
        if "Done" in st:
            done += 1
        elif "Progress" in st:
            prog += 1
        elif "Blocked" in st:
            block += 1
        else:
            pend += 1
    total = done + prog + pend + block
    return {
        "workbook": path.name,
        "percent": round(done / total * 100, 1) if total else 0.0,
        "total": total, "done": done, "in_progress": prog, "pending": pend, "blocked": block,
        "mtime": path.stat().st_mtime,
    }


ARTIFACTS = ("spec.md", "design.md", "root-cause.md", "build.md", "review.md",
             "security.md", "test-report.md", "uat-report.md")
FRONT_KEYS = ("agent", "status", "verdict", "loop")
TEXT_MAX, NOTE_MAX = 200, 160


def _clip(s: str, n: int) -> str:
    s = " ".join((s or "").split())
    return s if len(s) <= n else s[: n - 1] + "…"


def _num(s: str) -> float | None:
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def _frontmatter(path: Path) -> dict:
    """agent/status/verdict/loop from the artifact's leading --- block (first 4 KB only)."""
    try:
        with path.open(encoding="utf-8", errors="replace") as f:
            head = f.read(4096)
    except OSError:
        return {}
    lines = head.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    out = {}
    for ln in lines[1:]:
        if ln.strip() == "---":
            break
        k, sep, v = ln.partition(":")
        if sep and k.strip() in FRONT_KEYS:
            out[k.strip()] = v.strip()
    return out


def workbook_tasks(path: Path) -> list[dict]:
    tasks = []
    for c in _task_rows(path, ("B", "C", "F", "G", "H", "I", "J", "K", "L", "M")):
        tasks.append({
            "id": c["A"].strip(), "step": c.get("B", ""), "task": _clip(c.get("C", ""), TEXT_MAX),
            "type": c.get("D", ""), "status": c.get("F", ""), "pct": _num(c.get("G", "")),
            "deliverable": _clip(c.get("H", ""), NOTE_MAX), "notes": _clip(c.get("I", ""), NOTE_MAX),
            "owner": c.get("J", ""), "est": _num(c.get("K", "")), "actual": _num(c.get("L", "")),
            "depends": c.get("M", ""),
        })
    return tasks


def work_artifacts(folder: Path, ids: set[str]) -> dict:
    """docs\\work\\<id>\\*.md frontmatter for the given task ids; plan.md presence."""
    work = folder / "docs" / "work"
    out = {"plan": None, "tasks": {}}
    if not work.is_dir():
        return out
    plan = work / "plan.md"
    if plan.is_file():
        out["plan"] = {"mtime": plan.stat().st_mtime}
    for d in work.iterdir():
        if d.name not in ids or not d.is_dir():
            continue
        arts = []
        for name in ARTIFACTS:
            p = d / name
            if p.is_file():
                arts.append({"file": name, "mtime": p.stat().st_mtime, **_frontmatter(p)})
        if arts:
            out["tasks"][d.name] = arts
    return out


def tasks_signature(folder: Path, workbook: Path) -> str:
    """Changes when the workbook or docs\\work (folder list, plan.md) changes."""
    parts = [workbook.stat().st_mtime]
    work = folder / "docs" / "work"
    for p in (work, work / "plan.md"):
        try:
            parts.append(p.stat().st_mtime)
        except OSError:
            parts.append(0)
    return "|".join(f"{x:.3f}" for x in parts)


def _book(folder: Path):
    hits = sorted(folder.glob("*" + SUFFIX)) if folder.is_dir() else []
    return hits[0] if hits else None


def _progress(paths: list) -> dict:
    out = {}
    for p in paths:
        book = _book(Path(p))
        try:
            out[p] = workbook_progress(book) if book else None
        except (OSError, KeyError, ValueError, zipfile.BadZipFile, ET.ParseError) as e:
            out[p] = {"error": "%s: %s" % (type(e).__name__, e)}
    return {"projects": out}


def _tasks(path: str, since: str = "") -> dict:
    folder = Path(path)
    book = _book(folder)
    if not book:
        return {"workbook": None, "signature": "", "tasks": [], "work": {"plan": None, "tasks": {}}}
    sig = tasks_signature(folder, book)
    if sig == since:
        return {"workbook": book.name, "signature": sig, "unchanged": True}
    tasks = workbook_tasks(book)
    return {"workbook": book.name, "signature": sig, "tasks": tasks,
            "work": work_artifacts(folder, {t["id"] for t in tasks})}


def run(command: str, args: dict | None = None, **_) -> dict:
    args = args or {}
    try:
        if command == "checklist:progress":
            out = _progress(args.get("paths") or [])
        elif command == "checklist:tasks":
            out = _tasks(args["path"], args.get("since") or "")
        else:
            return {"status": "FAILED", "steps": [{"error": "not available in this edition: " + command}]}
        return {"status": "SUCCEEDED", "steps": [{"output": out}]}
    except (OSError, KeyError, ValueError, zipfile.BadZipFile, ET.ParseError) as e:
        return {"status": "FAILED", "steps": [{"error": "%s: %s" % (type(e).__name__, e)}]}


def _step_output(finished: dict) -> dict:
    return next((s["output"] for s in reversed(finished.get("steps") or []) if s.get("output")), {})


def _run_error(finished: dict) -> str:
    return next((s["error"] for s in reversed(finished.get("steps") or []) if s.get("error")), finished.get("status", "?"))
