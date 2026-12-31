"""Finished research of one program for the Flow page: <program>\\docs\\research, read-only (user, 2026-12-28).

One topic = one folder (RQ-001-..., or a job of /xresearch) or one loose file. The text goes out as JSON, never
as a page of the Launcher's own address: a paper is HTML and must not run with the Launcher's rights."""
import os
import re
import time
from pathlib import Path

SUFFIX = {".md", ".html", ".txt"}
SKIP = {"code", "logs", "node_modules", "__pycache__"}
MAIN = [re.compile(p, re.I) for p in (r"^paper\.html$", r"^\d*-?synthesis\.md$", r"^(?:draft|report|summary)\b.*\.(?:md|html)$")]
MAX_FILES, MAX_BYTES = 80, 3_000_000


def _head(f: Path) -> str:
    try:
        with f.open(encoding="utf-8", errors="replace") as h:
            return h.read(6000)
    except OSError:
        return ""


def _title(f: Path) -> str:
    text = _head(f)
    m = re.search(r"<title[^>]*>(.*?)</title>", text, re.I | re.S) if f.suffix.lower() == ".html" else re.search(r"^#\s+(.+)$", text, re.M)
    return " ".join(re.sub(r"[*`]", "", m[1]).split())[:200] if m else ""


def _files(folder: Path) -> list:
    out = []
    for root, dirs, files in os.walk(folder):
        deep = len(Path(root).relative_to(folder).parts) >= 2
        dirs[:] = [] if deep else sorted(d for d in dirs if d.lower() not in SKIP and not d.startswith("."))
        out += [Path(root) / f for f in sorted(files) if Path(f).suffix.lower() in SUFFIX]
    return out[:MAX_FILES]


def topics(program) -> list:
    base = Path(program) / "docs" / "research"
    if not base.is_dir():
        return []
    out = []
    for e in base.iterdir():
        files = _files(e) if e.is_dir() and e.name.lower() not in SKIP else [e] if e.suffix.lower() in SUFFIX and e.is_file() else []
        if not files:
            continue
        main = next((f for p in MAIN for f in files if f.parent == e and p.match(f.name)), None) if e.is_dir() else e
        show = main or files[0]
        m = re.match(r"RQ-\d+", e.name, re.I)
        out.append({"id": m[0].upper() if m else "", "name": e.name, "title": _title(show) or e.stem, "folder": e.is_dir(), "done": bool(main),
                    "at": int(max(f.stat().st_mtime for f in ([main] if main else files)) * 1000),
                    "main": main.relative_to(base).as_posix() if main else "",
                    "files": [f.relative_to(base).as_posix() for f in files]})
    # research jobs first, then the loose notes; the highest RQ number, then the newest, on top
    return sorted(out, key=lambda t: (not t["folder"], -int(t["id"][3:] or 0), -t["at"]))


def read(program, rel: str) -> dict:
    base = (Path(program) / "docs" / "research").resolve()
    f = (base / rel).resolve()
    if base not in f.parents or f.suffix.lower() not in SUFFIX or not f.is_file():      # ..\, links out, other kinds
        return {"ok": False, "error": "ไม่พบไฟล์นี้ในงานค้นคว้า"}
    if f.stat().st_size > MAX_BYTES:
        return {"ok": False, "error": "ไฟล์ใหญ่เกินไป เปิดจากโฟลเดอร์แทน: %s" % f}
    return {"ok": True, "file": f.relative_to(base).as_posix(), "path": str(f), "html": f.suffix.lower() == ".html",
            "at": int(f.stat().st_mtime * 1000), "text": f.read_text(encoding="utf-8", errors="replace")}


_cache: dict = {}


def answer(program, rel: str = "") -> dict:
    if not program:
        return {"ok": False, "error": "ไม่รู้จักโปรแกรมนี้"}
    if rel:
        return read(program, rel)
    hit = _cache.get(str(program))
    if not hit or time.time() - hit[0] > 20:
        hit = _cache[str(program)] = (time.time(), topics(program))
    return {"ok": True, "topics": hit[1]}
