"""What a program is made of, for the web-version info panel: language, frameworks, environment,
databases, servers it talks to, git and deploy state.

Read-only and secret-safe: .env values leave this module only for keys that cannot be secrets
(hosts, ports, names, modes), URLs lose their user:password part, everything else is masked.
"""
from __future__ import annotations

import json
import re
import subprocess
import threading
import time
from pathlib import Path
from urllib.parse import urlsplit

NO_WINDOW = 0x08000000
CACHE_S = 30
_cache: dict = {}

SECRET_RE = re.compile(r"PASS|PWD|SECRET|TOKEN|KEY|CREDENTIAL|PRIVATE|SALT|COOKIE|SESSION|AUTH|CERT", re.I)
SHOW_RE = re.compile(r"HOST|PORT|URL|URI|SERVER|DATABASE|DB_?NAME|_DB$|^DB_|SCHEMA|ENV|MODE|STAGE|"
                     r"INSTANCE|DRIVER|DIALECT|ORIGIN|BASE|DOMAIN|ENDPOINT|PROVIDER|LOG_LEVEL|TZ", re.I)
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "0.0.0.0", "host.docker.internal", ""}

DB_SCHEMES = {"postgres": "PostgreSQL", "postgresql": "PostgreSQL", "mysql": "MySQL", "mariadb": "MariaDB",
              "mssql": "SQL Server", "sqlserver": "SQL Server", "mongodb": "MongoDB", "mongodb+srv": "MongoDB",
              "redis": "Redis", "rediss": "Redis", "sqlite": "SQLite", "file": "SQLite", "db2": "Db2",
              "ibmdb": "Db2", "oracle": "Oracle", "hana": "SAP HANA", "amqp": "RabbitMQ"}
DB_HINTS = (("MSSQL", "SQL Server"), ("SQLSERVER", "SQL Server"), ("PG", "PostgreSQL"), ("POSTGRES", "PostgreSQL"),
            ("MYSQL", "MySQL"), ("MONGO", "MongoDB"), ("REDIS", "Redis"), ("DB2", "Db2"), ("HANA", "SAP HANA"),
            ("ORACLE", "Oracle"), ("SQLITE", "SQLite"))

NODE_FW = [("next", "Next.js"), ("react", "React"), ("vue", "Vue"), ("svelte", "Svelte"), ("@angular/core", "Angular"),
           ("vite", "Vite"), ("express", "Express"), ("@nestjs/core", "NestJS"), ("fastify", "Fastify"),
           ("electron", "Electron"), ("tailwindcss", "Tailwind"), ("prisma", "Prisma"), ("@prisma/client", "Prisma"),
           ("drizzle-orm", "Drizzle"), ("typeorm", "TypeORM"), ("mssql", "mssql driver"), ("pg", "pg driver"),
           ("mysql2", "mysql2"), ("socket.io", "Socket.IO"), ("playwright", "Playwright"), ("three", "three.js")]
PY_FW = [("fastapi", "FastAPI"), ("flask", "Flask"), ("django", "Django"), ("streamlit", "Streamlit"),
         ("uvicorn", "Uvicorn"), ("sqlalchemy", "SQLAlchemy"), ("pyodbc", "pyodbc"), ("psycopg", "psycopg"),
         ("pandas", "pandas"), ("openpyxl", "openpyxl"), ("torch", "PyTorch"), ("ultralytics", "YOLO"),
         ("opencv", "OpenCV"), ("pyside6", "PySide6"), ("pyqt", "PyQt"), ("ibm_db", "ibm_db"), ("pyrfc", "PyRFC")]


def _read(path: Path, limit: int = 400_000) -> str:
    try:
        return path.read_text(encoding="utf-8-sig", errors="replace")[:limit]
    except OSError:
        return ""


def _roots(folder: Path) -> list:
    """The folder plus one level of app sub-folders (apps/*, server, web, api, backend, frontend)."""
    out = [folder]
    for pat in ("apps/*", "packages/*", "server", "web", "api", "backend", "frontend", "src"):
        out.extend(p for p in folder.glob(pat) if p.is_dir() and "node_modules" not in p.parts)
    return out


def languages(folder: Path) -> tuple:
    langs, fws = [], []

    def add(lst, x):
        if x not in lst:
            lst.append(x)
    for root in _roots(folder):
        pkg = root / "package.json"
        if pkg.is_file():
            add(langs, "TypeScript" if (root / "tsconfig.json").is_file() else "JavaScript")
            try:
                data = json.loads(_read(pkg))
                deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
            except (ValueError, AttributeError):
                deps = {}
            for name, label in NODE_FW:
                if name in deps:
                    ver = str(deps[name]).lstrip("^~>=")
                    add(fws, "%s %s" % (label, ver.split(".")[0]) if ver[:1].isdigit() else label)
        py = "".join(_read(root / f) for f in ("requirements.txt", "pyproject.toml", "setup.py")).casefold()
        if py or any(root.glob("*.py")):
            add(langs, "Python")
            for name, label in PY_FW:
                if name in py:
                    add(fws, label)
        if any(root.glob("*.csproj")) or any(root.glob("*.sln")):
            add(langs, "C# / .NET")
        if (root / "go.mod").is_file():
            add(langs, "Go")
        if (root / "Cargo.toml").is_file():
            add(langs, "Rust")
        if (root / "pom.xml").is_file() or (root / "build.gradle").is_file():
            add(langs, "Java")
        if (root / "composer.json").is_file() or any(root.glob("*.php")):
            add(langs, "PHP")
        if (root / "pubspec.yaml").is_file():
            add(langs, "Dart / Flutter")
    if not langs and any(folder.glob("*.ps1")):
        langs.append("PowerShell")
    if not langs and any(folder.glob("*.html")):
        langs.append("HTML / JS")
    return langs, fws


def parse_env(text: str) -> list:
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip().removeprefix("export ").strip()
        v = v.split(" #", 1)[0].strip().strip('"').strip("'")
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", k):
            out.append((k, v))
    return out


def safe_url(v: str) -> str:
    """URL without user:password; '' if it is not a URL."""
    if "://" not in v:
        return ""
    try:
        u = urlsplit(v)
        host = u.hostname or ""
        if u.port:
            host += ":%d" % u.port
        return "%s://%s%s" % (u.scheme, host, u.path if u.path not in ("", "/") else "")
    except ValueError:
        return ""


def show_value(k: str, v: str) -> str:
    """The value as the panel may show it: plain, credential-free URL, or masked."""
    if not v:
        return ""
    url = safe_url(v)
    if url:
        return url
    if SECRET_RE.search(k) and not re.search(r"PORT|HOST$", k, re.I):
        return "••••"
    if SHOW_RE.search(k) and len(v) <= 80:
        return v
    return "••••"


def _engine_for(key: str) -> str:
    up = key.upper()
    for hint, engine in DB_HINTS:
        if hint in up:
            return engine
    return ""


def databases(pairs: list, folder: Path) -> list:
    """[{engine, where, name, remote, via}] from .env URLs / DB_* keys / prisma / sqlite files."""
    out = []
    env = dict(pairs)
    for k, v in pairs:
        if "://" not in v:
            continue
        try:
            u = urlsplit(v)
        except ValueError:
            continue
        engine = DB_SCHEMES.get(u.scheme.split("+")[0].casefold())
        if not engine:
            continue
        host = (u.hostname or "") + (":%d" % u.port if u.port else "")
        out.append({"engine": engine, "where": host or u.path, "name": u.path.strip("/").split("?")[0],
                    "remote": (u.hostname or "") not in LOCAL_HOSTS, "via": k})
    # split-key style: DB_HOST / DB_SERVER + DB_NAME / DB_DATABASE (+ optional engine hint)
    groups: dict = {}
    for k, v in pairs:
        m = re.match(r"(.*?)(HOST|SERVER|HOSTNAME)$", k, re.I)
        if m and v and ("DB" in k.upper() or _engine_for(k) or "SQL" in k.upper()):
            groups[m.group(1)] = v
    for prefix, host in groups.items():
        port = env.get(prefix + "PORT", "")
        name = env.get(prefix + "NAME") or env.get(prefix + "DATABASE") or env.get(prefix + "DB") or ""
        engine = _engine_for(prefix) or _engine_for(env.get(prefix + "DIALECT", "") + env.get(prefix + "DRIVER", "")) \
            or ("SQL Server" if "\\" in host or port == "1433" else "PostgreSQL" if port.startswith("54")
                else "MySQL" if port == "3306" else "Database")
        hostname = host.split("\\")[0].split(",")[0]
        out.append({"engine": engine, "where": host + (":" + port if port and ":" not in host else ""), "name": name,
                    "remote": hostname.casefold() not in LOCAL_HOSTS, "via": prefix + "HOST"})
    for schema in list(folder.glob("prisma/schema.prisma")) + list(folder.glob("*/prisma/schema.prisma")):
        m = re.search(r'provider\s*=\s*"(\w+)"', _read(schema).split("datasource", 1)[-1])
        if m and not out:
            out.append({"engine": DB_SCHEMES.get(m.group(1), m.group(1)), "where": "(prisma)", "name": "",
                        "remote": False, "via": "prisma/schema.prisma"})
    for f in list(folder.glob("*.db")) + list(folder.glob("data/*.db")) + list(folder.glob("*.sqlite")):
        out.append({"engine": "SQLite", "where": f.relative_to(folder).as_posix(), "name": "", "remote": False,
                    "via": "file"})
    seen, uniq = set(), []
    for d in out:
        sig = (d["engine"], d["where"], d["name"])
        if sig not in seen:
            seen.add(sig)
            uniq.append(d)
    return uniq[:6]


def servers(pairs: list) -> list:
    """Other HTTP services this program calls ([{key, url, remote}]) - .env URLs that are not DBs."""
    out = []
    for k, v in pairs:
        url = safe_url(v)
        if not url or not url.startswith(("http://", "https://", "ws://", "wss://")):
            continue
        host = urlsplit(url).hostname or ""
        if all(o["url"] != url for o in out):
            out.append({"key": k, "url": url, "remote": host not in LOCAL_HOSTS})
    return out[:8]


def _git(args: list, cwd: Path) -> str:
    try:
        r = subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True, timeout=8,
                           encoding="utf-8", errors="replace", creationflags=NO_WINDOW)
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def git_summary(folder: Path) -> dict:
    branch = _git(["rev-parse", "--abbrev-ref", "HEAD"], folder)
    if not branch:
        return {}
    last = _git(["log", "-1", "--format=%h%x1f%s%x1f%cr", "--", "."], folder).split("\x1f")
    changed = len([x for x in _git(["status", "--porcelain", "--", "."], folder).splitlines() if x.strip()])
    return {"branch": branch, "changed": changed,
            "last": {"hash": last[0], "subject": last[1][:90], "when": last[2]} if len(last) == 3 else None}


def dploy_summary(folder: Path) -> dict:
    text = _read(folder / "deploy.yml")
    if not text:
        return {}
    app = re.search(r"^app:\s*(\S+)", text, re.M)
    rt = re.search(r"^runtime:\s*(\S+)", text, re.M)
    return {"app": app.group(1) if app else "", "runtime": rt.group(1) if rt else ""}


def progress_updated(folder: Path) -> str:
    m = re.search(r"^Updated:\s*(.+)$", _read(folder / "PROGRESS.md", 4000), re.M)
    return m.group(1).strip() if m else ""


def build(folder: Path, item: dict | None) -> dict:
    folder = Path(folder)
    texts = [(p, _read(p)) for p in [folder / ".env", *folder.glob("*/.env"), *folder.glob("apps/*/.env")]
             if p.is_file()]
    pairs = [kv for _, t in texts for kv in parse_env(t)]
    langs, fws = languages(folder)
    env_rows, seen = [], set()
    for k, v in pairs:
        if k in seen:
            continue
        seen.add(k)
        env_rows.append({"key": k, "value": show_value(k, v)})
    dbs = databases(pairs, folder)
    driver = " ".join(fws).casefold()
    guess = ("SQL Server" if "mssql" in driver or "pyodbc" in driver else
             "PostgreSQL" if "pg driver" in driver or "psycopg" in driver else
             "MySQL" if "mysql" in driver else "Db2" if "ibm_db" in driver else "")
    for d in dbs:
        if d["engine"] == "Database" and guess:
            d["engine"] = guess
    mode = next((v for k, v in pairs if k.upper() in ("NODE_ENV", "APP_ENV", "ENV", "ENVIRONMENT", "STAGE")), "")
    item = item or {}
    return {
        "ok": True, "path": str(folder), "languages": langs, "frameworks": fws[:10],
        "mode": mode or "development (local)",
        "service": item.get("service", ""),
        "url": item.get("url") or item.get("planned_url") or "",
        "ports": item.get("ports", []),
        "deps": item.get("deps", []),
        "envFiles": [p.relative_to(folder).as_posix() for p, _ in texts],
        "env": env_rows[:30],
        "databases": dbs,
        "servers": servers(pairs),
        "git": git_summary(folder),
        "deploy": dploy_summary(folder),
        "docker": any((folder / f).is_file() for f in ("docker-compose.yml", "docker-compose.yaml", "Dockerfile")),
        "progress": progress_updated(folder),
        "hasStart": bool(item.get("has_start")),
    }


_building: set = set()
_build_lock = threading.Lock()


def _rebuild(key: str, folder: Path, item):
    try:
        _cache[key] = (time.time(), build(folder, item))
    except Exception:
        pass
    finally:
        with _build_lock:
            _building.discard(key)


def info(key: str, folder: Path, item: dict | None) -> dict:
    """Card details. A stale copy is served and rebuilt in the background (git/deploy reads took
    2-3 s at full CPU on the request, 2026-12-14); only the first call per card waits."""
    hit = _cache.get(key)
    if hit:
        res = dict(hit[1])
        if time.time() - hit[0] >= CACHE_S:
            with _build_lock:
                start = key not in _building
                _building.add(key)
            if start:
                threading.Thread(target=_rebuild, args=(key, folder, item), daemon=True).start()
    else:
        res = build(folder, item)
        _cache[key] = (time.time(), res)
    if item:                                    # live bits always fresh
        res["state"] = item.get("state")
        res["running"] = item.get("running")
        res["url"] = item.get("url") or item.get("planned_url") or res.get("url", "")
        res["deps"] = item.get("deps", [])
        res["hasStart"] = bool(item.get("has_start"))
        res["ports"] = item.get("ports", res.get("ports", []))
    return res
