"""SessionStart hook (matcher "clear"): tell this wtgrid pane that /clear just ran.

Claude Code's /clear leaves the Windows Terminal scrollback intact (user 2026-10-22: scroll up after
/clear and everything old is still there). A hook cannot write to the pane's console itself (its stdio
are pipes to claude), so it drops %TEMP%\\wtgrid\\<pane>.cleared and the pane's watcher thread
(wtgrid-lib.ps1 Start-WtPaneColorWatcher, same console) sends ESC[3J. Outside wtgrid: no-op, no output.
"""
import os
from pathlib import Path

pane = os.environ.get("WEBTERM_SESSION", "")
if pane.isdigit() and os.environ.get("TEMP"):
    d = Path(os.environ["TEMP"]) / "wtgrid"
    if d.is_dir():
        (d / (pane + ".cleared")).touch()
