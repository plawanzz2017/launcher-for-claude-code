# -*- coding: utf-8 -*-
"""What the Launcher's "+ ใหม่" window was told about a program -> docs/profile.json, and its ports -> .env.

    python program_profile.py init --dir <folder> --origin new|existing --mode design|mockup|dev
                                   [--lang ts,python] [--platforms web,windows] [--service "<text>"]
"""
import argparse
import json
import sys
from pathlib import Path

import port_registry


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("init",))
    for k in ("dir", "side", "origin", "mode", "lang", "platforms", "service"):
        ap.add_argument("--" + k, default="")
    a = ap.parse_args()
    folder = Path(a.dir).resolve()
    block = port_registry.claim(folder.name, a.service)
    env = folder / ".env"
    old = env.read_text(encoding="utf-8-sig") if env.is_file() else ""
    if "WEB_PORT=" not in old:
        env.write_text(old.rstrip("\n") + ("\n" if old else "") + "WEB_PORT=%d\nAPI_PORT=%d\n" % (block, block + 1),
                       encoding="utf-8")
    docs = folder / "docs"
    docs.mkdir(exist_ok=True)
    (docs / "profile.json").write_text(json.dumps(
        {"origin": a.origin, "mode": a.mode, "lang": a.lang, "platforms": [p for p in a.platforms.split(",") if p]},
        ensure_ascii=False, indent=1), encoding="utf-8")
    print("personal block %d" % block)
    return 0


if __name__ == "__main__":
    sys.exit(main())
