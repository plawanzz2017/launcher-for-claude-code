# -*- coding: utf-8 -*-
"""Port list of this PC (state/ports.json): one block of 10 per program, X0 = Web, X1 = API, X2-X9 same program.

    python port_registry.py list
    python port_registry.py claim --project <name> [--service "<text>"]    -> claimed: 7010=Web 7011=API
    python port_registry.py ports --project <name>

A number is taken from here, never from memory or a framework default. A block is skipped when it is in the list
or when anything listens on it right now.
"""
import argparse
import json
import os
import socket
import sys
from pathlib import Path

BOOK = Path(__file__).resolve().parent.parent / "state" / "ports.json"
FIRST, LAST = 7000, 7990


def load() -> dict:
    try:
        return json.loads(BOOK.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save(d: dict):
    BOOK.parent.mkdir(parents=True, exist_ok=True)
    tmp = BOOK.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, BOOK)


def busy(port: int) -> bool:
    with socket.socket() as s:
        s.settimeout(0.2)
        return s.connect_ex(("127.0.0.1", port)) == 0


def claim(project: str, service: str = "") -> int:
    d = load()
    if project in d:
        return d[project]["block"]
    taken = {v["block"] for v in d.values()}
    block = next((b for b in range(FIRST, LAST + 1, 10) if b not in taken and not busy(b) and not busy(b + 1)), None)
    if block is None:
        raise SystemExit("no free block left")
    d[project] = {"block": block, "service": service or project}
    save(d)
    return block


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("list", "claim", "ports"))
    ap.add_argument("--project")
    ap.add_argument("--service", default="")
    a, _ = ap.parse_known_args()                 # --kind / --source of the Launcher's call mean nothing here
    if a.cmd == "list":
        for name, v in sorted(load().items(), key=lambda kv: kv[1]["block"]):
            print("%d-%d  %s  %s" % (v["block"], v["block"] + 9, name, v["service"]))
        return 0
    if not a.project:
        ap.error("--project is required")
    b = claim(a.project, a.service) if a.cmd == "claim" else (load().get(a.project) or {}).get("block")
    if b is None:
        return 1
    print("claimed: %d=Web %d=API" % (b, b + 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
