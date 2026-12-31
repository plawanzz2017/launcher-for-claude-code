#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""Freeze a session's conversation to a plain-text file before /clear.

Claude cannot read its own context window, so the source is the session
transcript that Claude Code writes as it goes:

    %USERPROFILE%\.claude\projects\<cwd with : and \ turned into ->\<session>.jsonl

Kept   : what the user asked, what Claude answered, questions, tables.
Dropped: thinking, tool calls, tool results, file diffs, long code blocks,
         skill/system injections - i.e. everything that only shows *how* the
         work was done.

The .txt lands in the project's own docs\context\ - one folder per project,
next to the code it describes.

    python context_backup.py                      # cwd project -> its docs\context
    python context_backup.py --dir D:\p\some-app  # another project
    python context_backup.py --stdout             # print instead of writing
"""

import argparse
import json
import os
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

OUT_SUBDIR = Path("docs") / "context"   # relative to the project directory
PROJECTS = Path(os.environ.get("USERPROFILE") or Path.home()) / ".claude" / "projects"
STAMP = "%y%m%d %H-%M-%S"          # ':' is illegal in a Windows filename
MAX_CODE_LINES = 5                 # longer fenced blocks are summarised away

DROP_TAGS = re.compile(
    r"<(system-reminder|command-name|command-message|command-args|"
    r"local-command-stdout|local-command-stderr)>.*?</\1>",
    re.S)
BARE_TAGS = re.compile(r"</?(system-reminder|local-command-stdout)>")
FENCE = re.compile(r"^\s*```(\S*)\s*$")


# --------------------------------------------------------------- transcript

def slug(path):
    return re.sub(r"[^A-Za-z0-9]", "-", str(Path(path).resolve()))


def transcript_for(project):
    """Newest .jsonl of that project - always the session running right now."""
    d = PROJECTS / slug(project)
    if not d.is_dir():
        return None
    files = sorted(d.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
    return files[0] if files else None


def read_rows(path):
    rows = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except Exception:
                continue
    return rows


def text_of(message):
    """Visible text of a message - thinking / tool_use / tool_result excluded."""
    content = message.get("content")
    if isinstance(content, str):
        return content
    out = []
    for block in content or []:
        if isinstance(block, dict) and block.get("type") == "text":
            out.append(block.get("text") or "")
    return "\n".join(out)


def turns(rows):
    """[(role, text, timestamp)] - real conversation only."""
    out = []
    for row in rows:
        role = row.get("type")
        if role not in ("user", "assistant") or row.get("isSidechain"):
            continue
        if role == "user" and row.get("isMeta"):
            continue                      # skill bodies, hook context, resumes
        body = clean(text_of(row.get("message") or {}))
        if not body:
            continue
        out.append((role, body, row.get("timestamp") or ""))
    return out


# ------------------------------------------------------------------ cleanup

def clean(text):
    text = DROP_TAGS.sub("", text or "")
    text = BARE_TAGS.sub("", text)
    return strip_code(text).strip()


def strip_code(text):
    """Keep short fenced blocks (they are usually commands); drop the rest."""
    lines = text.split("\n")
    out, buf, lang, inside = [], [], "", False
    for line in lines:
        hit = FENCE.match(line)
        if hit and not inside:
            inside, lang, buf = True, hit.group(1), []
            continue
        if hit and inside:
            if len(buf) <= MAX_CODE_LINES:
                out.append("```" + lang)
                out.extend(buf)
                out.append("```")
            else:
                out.append(f"    [{lang or 'code'} {len(buf)} บรรทัด - ตัดออก]")
            inside = False
            continue
        (buf if inside else out).append(line)
    if inside and buf:                     # unterminated fence
        out.append(f"    [{lang or 'code'} {len(buf)} บรรทัด - ตัดออก]")
    return "\n".join(out)


# ------------------------------------------------------------------- tables

def width(s):
    """Display width: wide CJK counts 2, Thai combining marks count 0."""
    n = 0
    for ch in s:
        if unicodedata.combining(ch) or unicodedata.category(ch) == "Mn":
            continue
        n += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return n


def pad(s, target):
    return s + " " * max(0, target - width(s))


def is_row(line):
    s = line.strip()
    return s.startswith("|") and s.count("|") >= 2


def is_rule(cells):
    return cells and all(re.fullmatch(r":?-{2,}:?", c.strip() or "-") for c in cells)


def cells_of(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def render_tables(text):
    """Markdown pipe tables -> aligned ASCII so a .txt still reads as a table."""
    lines, out, i = text.split("\n"), [], 0
    while i < len(lines):
        if not is_row(lines[i]):
            out.append(lines[i])
            i += 1
            continue
        block = []
        while i < len(lines) and is_row(lines[i]):
            block.append(cells_of(lines[i]))
            i += 1
        out.extend(draw(block))
    return "\n".join(out)


def draw(block):
    rows = [r for r in block if not is_rule(r)]
    if not rows:
        return []
    ncol = max(len(r) for r in rows)
    rows = [r + [""] * (ncol - len(r)) for r in rows]
    w = [max(width(r[c]) for r in rows) for c in range(ncol)]
    edge = "+" + "+".join("-" * (x + 2) for x in w) + "+"
    header_split = len(block) > 1 and is_rule(block[1])
    out = [edge]
    for idx, r in enumerate(rows):
        out.append("| " + " | ".join(pad(r[c], w[c]) for c in range(ncol)) + " |")
        if idx == 0 and header_split:
            out.append(edge)
    out.append(edge)
    return out


# -------------------------------------------------------------------- write

def build(project, path, rows):
    conv = turns(rows)
    when = datetime.now()
    head = [
        "=" * 78,
        f"CONTEXT BACKUP - {Path(project).name}",
        f"เขียนเมื่อ   : {when:%Y-%m-%d %H:%M:%S}",
        f"project     : {project}",
        f"session     : {Path(path).stem}",
        f"transcript  : {path}  ({Path(path).stat().st_size:,} bytes)",
        f"เก็บไว้      : บทสนทนา {len(conv)} ข้อความ (คำถามผู้ใช้ + คำตอบ/สรุปของ Claude)",
        "ไม่เก็บ       : thinking, tool call/result, diff, โค้ดบล็อกยาว",
        "=" * 78,
        "",
    ]
    body = []
    for role, text, ts in conv:
        stamp = ts[11:19] if len(ts) >= 19 else ""
        who = "USER" if role == "user" else "CLAUDE"
        body.append(f"--- {who} {stamp} ".ljust(78, "-"))
        body.append(render_tables(text))
        body.append("")
    return "\n".join(head + body).rstrip() + "\n"


def main():
    ap = argparse.ArgumentParser(description="Save this session's conversation as .txt")
    ap.add_argument("--dir", default=os.getcwd(), help="project directory (default: cwd)")
    ap.add_argument("--out-dir", help="where the .txt goes (default: <project>\\docs\\context)")
    ap.add_argument("--transcript", help="explicit .jsonl instead of auto-detect")
    ap.add_argument("--stdout", action="store_true", help="print, do not write a file")
    args = ap.parse_args()

    project = Path(args.dir).resolve()
    path = Path(args.transcript) if args.transcript else transcript_for(project)
    if not path or not Path(path).is_file():
        print(f"context_backup: ไม่พบ transcript ของ {project} ที่ {PROJECTS / slug(project)}",
              file=sys.stderr)
        return 1

    text = build(str(project), str(path), read_rows(path))
    if args.stdout:
        sys.stdout.write(text)
        return 0

    out_dir = Path(args.out_dir) if args.out_dir else project / OUT_SUBDIR
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / f"{project.name} {datetime.now():{STAMP}}.txt"
    dest.write_text(text, encoding="utf-8")
    print(f"context backup -> {dest}  ({dest.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    raise SystemExit(main())
