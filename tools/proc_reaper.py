# -*- coding: utf-8 -*-
"""What closing a tab must leave running (webterm._shared_procs). Add process names here to protect them."""
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Launcher"))
import roots  # noqa: E402

PROTECT = ("explorer.exe", "code.exe", "cursor.exe", "devenv.exe", "docker desktop.exe", "com.docker.backend.exe",
           "postgres.exe", "mysqld.exe", "sqlservr.exe", "mongod.exe", "redis-server.exe", "msedge.exe", "chrome.exe",
           "firefox.exe", "windowsterminal.exe")


class _Folders:
    """The project folders that are switched on, seen as one."""

    def glob(self, pattern):
        for r in roots.active():
            yield from r["path"].glob(pattern)


WORKSPACE = _Folders()


def load_config():
    return SimpleNamespace(protect_names=PROTECT)
