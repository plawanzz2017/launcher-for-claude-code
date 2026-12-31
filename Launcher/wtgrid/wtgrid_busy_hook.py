"""Claude Code hook: mark this wtgrid pane busy for the whole turn (user 2026-11-11).

The pane watcher used to judge "working" only by statusline.ps1 rewriting <pane>.json, but Claude Code
redraws the statusline only when the conversation changes - during a long tool call, a subagent or a
compaction the file goes stale within 1.5 s and the pane fell back to the default colour while the
session was plainly working. A turn has exact edges instead:
  on  = UserPromptSubmit  -> touch %TEMP%\\wtgrid\\<pane>.busy
  off = Stop / SessionStart -> remove it
The watcher (wtgrid-lib.ps1 Start-WtPaneColorWatcher) reads the flag. Outside wtgrid: no-op, no output.
"""
import os
import sys
from pathlib import Path

pane = os.environ.get("WEBTERM_SESSION", "")
mode = sys.argv[1] if len(sys.argv) > 1 else ""
if pane.isdigit() and mode in ("on", "off") and os.environ.get("TEMP"):
    d = Path(os.environ["TEMP"]) / "wtgrid"
    if d.is_dir():
        flag = d / (pane + ".busy")
        try:
            if mode == "on":
                flag.touch()
            else:
                flag.unlink(missing_ok=True)
        except OSError:
            pass
