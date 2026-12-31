---
name: servicescripts
description: The start / stop / restart scripts in a project's docs folder, made by servicegen.py. Use when a program cannot be started from the Launcher or its start command changed.
---
# servicescripts
`{{PY}} "{{HOME}}\tools\servicegen.py" gen --dir <project>` writes `docs\start.ps1`, `stop.ps1`, `restart.ps1`.
- The Launcher shows a program as startable when `docs\start.ps1` is real. If the generator could not find the start command it leaves a TODO line: fill it in.
- Everything runs hidden, output in `docs\logs`; `start.ps1 -Show` opens windows for debugging.
- No port number in these scripts: they read `.env`.
