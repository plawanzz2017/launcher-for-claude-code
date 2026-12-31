---
name: xcmd
description: The x short commands (/xpcb, /xtcb, /xshot, ...). Use when adding, changing or repairing one.
---
# xcmd
Registry: `{{HOME}}\tools\x\registry.json`, one entry per command. After any change run `{{PY}} "{{HOME}}\tools\x\x.py" sync`;
it rewrites `kit\.claude\commands\*.md` and `tools\x\bin`. Do not edit those generated files.
`x.py add <name> --desc "..." --run "shell:<cmd>" | "python:<path>"`, `x.py list`.
