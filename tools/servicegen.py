# -*- coding: utf-8 -*-
r"""Generate docs\start.ps1 / stop.ps1 / restart.ps1 for a project.

    python tools\servicegen.py gen  --dir <project>     # write the three scripts
    python tools\servicegen.py scan [--write]           # every program in PORT_REGISTRY
    python tools\servicegen.py ports --dir <project>    # ports this project owns (used by stop.ps1)

Ports are never baked into the scripts. stop.ps1 resolves them at run time:
    -Port parameter  ->  PORT-ish keys in .env  ->  this script's `ports` command (reads the registry)

The start command is detected from the project: docker-compose, package.json scripts,
run.ps1, START.bat. Detection failure writes a script that says so and exits 1 - never a
script that silently does nothing.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

try:
    import openpyxl
except Exception:
    openpyxl = None

ROOT = Path(__file__).resolve().parent.parent
BOOK = ROOT / "PORT_REGISTRY.xlsx"
GEN = str(Path(__file__).resolve())
DOCS = "docs"
SCRIPTS = ("start.ps1", "stop.ps1", "restart.ps1")
DEAD = ("Retired",)


def utf8_stdout():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


# ------------------------------------------------------------------ registry

def registry_rows():
    if not (openpyxl and BOOK.exists()):
        return []
    ws = openpyxl.load_workbook(BOOK, data_only=True)["Ports"]
    out = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        port, block, proj, svc, role, status = r[0], r[1], r[2], r[3], r[4], r[5]
        if not port or not proj or role in ("Database", "Infra"):
            continue
        if block in (None, "", "-"):
            continue
        out.append({"port": int(port), "block": block, "project": str(proj),
                    "role": role, "status": status})
    return out


def programs():
    """block -> {dir, ports, project, live}"""
    by_block = {}
    for row in registry_rows():
        b = by_block.setdefault(row["block"], {"project": row["project"], "ports": [],
                                               "status": set()})
        b["ports"].append(row["port"])
        b["status"].add(row["status"])
    out = {}
    for block, b in by_block.items():
        rel = Path(*[part.strip() for part in b["project"].split("/") if part.strip()])
        out[block] = {"dir": ROOT / rel, "project": b["project"],
                      "ports": sorted(b["ports"]),
                      "live": not b["status"].issubset(set(DEAD))}
    return out


def ports_of(project_dir):
    project_dir = Path(project_dir).resolve()
    for info in programs().values():
        try:
            if info["dir"].resolve() == project_dir:
                return info["ports"]
        except Exception:
            continue
    return []


# ------------------------------------------------------------------ stack detection

def pkg_manager(d):
    if (d / "pnpm-lock.yaml").exists():
        return "pnpm"
    if (d / "yarn.lock").exists():
        return "yarn"
    return "npm"


ROOT_SCRIPTS = ("dev", "start", "serve")          # covers the whole app -> ignore sub-apps
PART_SCRIPTS = ("dev", "start:dev", "start", "serve", "api:dev", "api")
SUB_ORDER = ("api", "backend", "server", "web", "frontend", "client", "ui")
PY_ENTRY = ("serve.py", "main.py", "app.py", "run.py")   # fallback only, top level only


def scripts_of(d):
    try:
        return json.loads((d / "package.json").read_text(encoding="utf-8")).get("scripts", {}) or {}
    except Exception:
        return {}


def pick(scripts, names):
    return next((n for n in names if n in scripts), None)


def sub_apps(d, exclude):
    """(relative dir, command) for each runnable sub-app, api/backend before web/frontend."""
    cands = [p for p in d.iterdir() if p.is_dir() and p.name in SUB_ORDER]
    if (d / "apps").is_dir():
        cands += [p for p in (d / "apps").iterdir() if p.is_dir()]
    out = []
    for p in cands:
        if not (p / "package.json").exists():
            continue
        try:
            if p.resolve() in exclude:
                continue
        except Exception:
            pass
        name = pick(scripts_of(p), PART_SCRIPTS)
        if name:
            out.append((p.relative_to(d), f"{pkg_manager(p)} run {name}"))
    rank = {n: i for i, n in enumerate(SUB_ORDER)}
    out.sort(key=lambda t: rank.get(t[0].name, len(SUB_ORDER)))
    return out


def part_name(rel, cmd):
    """ชื่อสั้น ๆ ของ part - ใช้ตั้งชื่อไฟล์ log"""
    if str(rel) != ".":
        return rel.name
    m = re.match(r"^(?:npm|pnpm|yarn) run (\S+)$", cmd)
    if m:
        return m.group(1).replace(":", "-")
    if "run.ps1" in cmd:
        return "run"
    if "START.bat" in cmd:
        return "start-bat"
    m = re.match(r"^python (\S+)\.py$", cmd)
    if m:
        return m.group(1)
    return "app"


def unique(names):
    seen, out = {}, []
    for n in names:
        seen[n] = seen.get(n, 0) + 1
        out.append(n if seen[n] == 1 else f"{n}-{seen[n]}")
    return out


PG_BIN = r"""$pgVer = (Get-Content (Join-Path $proj '.pgdata\PG_VERSION') -TotalCount 1).Trim()
$pgCtl = Join-Path $env:ProgramFiles "PostgreSQL\$pgVer\bin\pg_ctl.exe"
"""
PG_START = PG_BIN + r"""if (-not (Test-Path $pgCtl)) { throw "pg_ctl not found: $pgCtl" }
& $pgCtl status -D "$proj\.pgdata" *> $null
if ($LASTEXITCODE -eq 0) { Write-Host '  postgres already running (.pgdata)' -ForegroundColor DarkGray }
else {
    # not -Wait: PowerShell 7 waits for the whole tree, and the postmaster never exits
    $pg = Start-Process -FilePath $pgCtl -WindowStyle Hidden -PassThru `
        -ArgumentList @('-D', "`"$proj\.pgdata`"", '-l', "`"$logs\pg.out.log`"", '-w', 'start')
    $null = $pg.WaitForExit(60000)
    & $pgCtl status -D "$proj\.pgdata" *> $null
    if ($LASTEXITCODE -ne 0) { throw "postgres did not start - see $logs\pg.out.log" }
    Write-Host "  postgres  .pgdata  docs\logs\pg.out.log" -ForegroundColor DarkGray
}"""
PG_STOP = PG_BIN + r"""if (Test-Path $pgCtl) {
    & $pgCtl status -D "$proj\.pgdata" *> $null
    if ($LASTEXITCODE -eq 0) {
        & $pgCtl stop -D "$proj\.pgdata" -m fast -w *> $null
        Write-Host '  หยุด postgres (.pgdata)' -ForegroundColor Yellow
    }
}"""

# Only these use Docker on this PC; every other program takes the shared Windows service
# postgresql-16 and never starts its compose file (user, 2026-12-28).
DOCKER_PROJECTS = {"app-m"}
NO_DOCKER = "Write-Host '  docker not installed - skipping docker compose' -ForegroundColor DarkYellow"


def detect(d, exclude=()):
    """-> (start lines, extra stop lines, label)"""
    inline, parts, stop, label = [], [], [], []
    if d.name.lower() in DOCKER_PROJECTS and any((d / f).exists() for f in ("docker-compose.yml", "docker-compose.yaml")):
        # A compose file does not mean this machine has Docker (dev PC lost it 2026-10-19);
        # without the guard the script dies on 'docker' before starting the app parts.
        inline.append(f"if (Get-Command docker -ErrorAction SilentlyContinue) {{ docker compose up -d }} "
                      f"else {{ {NO_DOCKER} }}")
        stop.append(f"if (Get-Command docker -ErrorAction SilentlyContinue) {{ docker compose down }} "
                    f"else {{ {NO_DOCKER} }}")
        label.append("docker-compose")

    if (d / ".pgdata" / "PG_VERSION").exists():
        # Project-local PostgreSQL cluster (app-n S3-135). pg_ctl must run via Start-Process -Hidden:
        # a pg_ctl tied to a shell can take the postmaster down with it. Start before the app parts.
        inline.append(PG_START)
        stop.append(PG_STOP)
        label.append(".pgdata")

    root_scripts = scripts_of(d)
    whole = pick(root_scripts, ROOT_SCRIPTS)
    if whole:
        parts.append((Path("."), f"{pkg_manager(d)} run {whole}"))
        label.append(f"{pkg_manager(d)} run {whole}")
    else:
        extra = pick(root_scripts, PART_SCRIPTS)
        if extra:
            parts.append((Path("."), f"{pkg_manager(d)} run {extra}"))
            label.append(f"{pkg_manager(d)} run {extra}")
        for rel, cmd in sub_apps(d, {Path(x).resolve() for x in exclude}):
            parts.append((rel, cmd))
            label.append(f"{rel}: {cmd}")

    if (d / "run.ps1").exists():
        parts.append((Path("."), '& ".\\run.ps1"'))
        label.append("run.ps1")
    elif (d / "START.bat").exists():
        parts.append((Path("."), '& ".\\START.bat"'))
        label.append("START.bat")

    if not parts:                                   # ไม่เจออย่างอื่นเลย ค่อยลอง entrypoint ของ python
        py = next((f for f in PY_ENTRY if (d / f).exists()), None)
        if py:
            parts.append((Path("."), f"python {py}"))
            label.append(f"python {py}")

    start = list(inline)
    names = unique([part_name(rel, cmd) for rel, cmd in parts])
    for name, (rel, cmd) in zip(names, parts):
        wd = "$proj" if str(rel) == "." else f"$proj\\{rel}"
        start.append(f"Start-Part '{name}' \"{wd}\" '{cmd}'")
    if parts:
        start.append('if ($Show) { Write-Host "  เปิด %d หน้าต่างให้แล้ว" -ForegroundColor DarkGray }'
                     % len(parts))
        start.append('else { Write-Host "  รัน %d ตัวแบบซ่อนหน้าต่าง - log: $logs" '
                     '-ForegroundColor DarkGray }' % len(parts))
    return start, stop, " + ".join(label)


# ------------------------------------------------------------------ templates

HEAD = """# Auto-generated by {gen}
# แก้ได้ แต่ถ้าสั่ง gen ใหม่จะถูกทับ (เขียน .bak ให้ก่อนเสมอ)
# โปรเจกต์: {name}{detected}
"""

START_TPL = HEAD + r"""
# ค่าปกติ: ซ่อนหน้าต่าง เขียน log ลง docs\logs\  -  ใส่ -Show เมื่ออยากเห็นหน้าต่างจริง
param([int[]]$Port, [switch]$Show)
$ErrorActionPreference = 'Stop'
$proj = Split-Path $PSScriptRoot -Parent
Set-Location $proj
$logs = Join-Path $PSScriptRoot 'logs'
New-Item -ItemType Directory -Force -Path $logs | Out-Null
$pidFile = Join-Path $logs 'pids.txt'
Remove-Item $pidFile -ErrorAction SilentlyContinue
Write-Host "> start {name}  ($proj)" -ForegroundColor Cyan

function Start-Part {
    param([string]$Name, [string]$Wd, [string]$Cmd)
    # -NoExit เฉพาะตอนโชว์ ถ้าซ่อนแล้วใส่ -NoExit จะเหลือ pwsh ค้างเป็น zombie
    $a = if ($Show) { @('-NoProfile', '-NoExit') } else { @('-NoProfile', '-NonInteractive') }
    $sp = @{ FilePath = 'pwsh'; WorkingDirectory = $Wd; ArgumentList = $a + @('-Command', $Cmd)
             PassThru = $true }
    if ($Show) {
        $sp.WindowStyle = 'Normal'
    } else {
        $sp.WindowStyle = 'Hidden'
        # stdout/stderr ต้องคนละไฟล์ - Start-Process redirect ไฟล์เดียวกันไม่ได้
        $sp.RedirectStandardOutput = Join-Path $logs "$Name.out.log"
        $sp.RedirectStandardError  = Join-Path $logs "$Name.err.log"
    }
    $p = Start-Process @sp
    # จด StartTime ไปด้วย - Windows เอา PID ไปใช้ซ้ำ ถ้าจดแต่ PID stop.ps1 อาจฆ่า process อื่น
    Add-Content -Path $pidFile -Value "$($p.Id) $($p.StartTime.Ticks) $Name"
    $where = if ($Show) { 'หน้าต่างใหม่' } else { "docs\logs\$Name.out.log" }
    Write-Host "  $Name  PID $($p.Id)  $where" -ForegroundColor DarkGray
}

{body}
"""

START_TODO = """Write-Warning "ยังไม่ได้ตั้งคำสั่ง start ของโปรเจกต์นี้"
Write-Host "  แก้ไฟล์นี้แล้วใส่คำสั่งจริง หรือรัน: python `"{gen}`" gen --dir `"$proj`" --force" -ForegroundColor Yellow
exit 1"""

STOP_TPL = HEAD + r"""
param([int[]]$Port)
$proj = Split-Path $PSScriptRoot -Parent
Set-Location $proj
Write-Host "> stop {name}  ($proj)" -ForegroundColor Cyan
$ErrorActionPreference = 'Continue'    # restart.ps1 runs under 'Stop': a warning from one kill must not abort the stop
{extra}
# --- PID ที่ start.ps1 จดไว้ (ฆ่าทั้ง tree - pwsh ที่ซ่อนอยู่มีลูกเป็น node/python) ---
$killedPids = 0
$pidFile = Join-Path $PSScriptRoot 'logs\pids.txt'
if (Test-Path $pidFile) {
    foreach ($line in Get-Content $pidFile) {
        $f = $line.Trim() -split '\s+'
        $procId = 0; $ticks = 0
        if ($f.Count -lt 2) { continue }
        if (-not [int]::TryParse($f[0], [ref]$procId)) { continue }
        if (-not [long]::TryParse($f[1], [ref]$ticks)) { continue }
        if ($procId -le 4) { continue }
        $p = Get-Process -Id $procId -ErrorAction SilentlyContinue
        if (-not $p) { continue }
        # PID ตรงแต่ StartTime ไม่ตรง = PID ถูกใช้ซ้ำหลังรีบูต ห้ามฆ่า
        if ($p.StartTime.Ticks -ne $ticks) {
            Write-Host "  ข้าม PID $procId - เป็นคนละ process แล้ว ($($p.ProcessName))" -ForegroundColor DarkGray
            continue
        }
        # taskkill /T gives up on the whole tree when one child refuses (seen 2026-11-15:
        # the Launcher stayed up); stop what is left ourselves, children first
        try { & taskkill /PID $procId /T /F *> $null } catch { }
        if (Get-Process -Id $procId -ErrorAction SilentlyContinue) {
            $tree = @($procId); $i = 0
            while ($i -lt $tree.Count) {
                $tree += @(Get-CimInstance Win32_Process -Filter "ParentProcessId=$($tree[$i])" -ErrorAction SilentlyContinue |
                           Select-Object -ExpandProperty ProcessId)
                $i++
            }
            [array]::Reverse($tree)
            foreach ($t in $tree) { Stop-Process -Id $t -Force -ErrorAction SilentlyContinue }
        }
        Write-Host "  หยุด $($f[2]) PID $procId (ทั้ง tree)" -ForegroundColor Yellow
        $killedPids++
    }
    Remove-Item $pidFile -ErrorAction SilentlyContinue
}

# --- servers this project left behind (not in pids.txt; listener not seen by Get-NetTCPConnection) ---
# Match by command line: an app runtime whose command line names this project folder.
# Never test runners (pytest/playwright), harness tools (tools\autohandoff.py run --dir <proj> is the
# unattended driver: killing it ended two overnight runs, 2026-11-18/19), or this script's own launcher
# chain (the chain breaks when a detached launcher's parent has exited, so it cannot be relied on).
$self = @($PID); $q = $PID
while ($q) {
    $q = (Get-CimInstance Win32_Process -Filter "ProcessId=$q" -ErrorAction SilentlyContinue).ParentProcessId
    if ($q -and $q -notin $self) { $self += $q } else { break }
}
$projPat = [regex]::Escape($proj.TrimEnd('\'))
$strays = @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object {
    $_.ProcessId -notin $self -and
    $_.Name -match '^(python|pythonw|node|uvicorn|dotnet|java|php)(\.exe)?$' -and
    $_.CommandLine -match $projPat -and
    $_.CommandLine -notmatch '(?i)pytest|playwright|\\tools\\'
})
foreach ($s in $strays) {
    try { & taskkill /PID $s.ProcessId /T /F *> $null } catch { }
    Stop-Process -Id $s.ProcessId -Force -ErrorAction SilentlyContinue
    Write-Host "  หยุด $($s.Name) PID $($s.ProcessId) (ค้างจากรอบก่อน - เจอจาก command line)" -ForegroundColor Yellow
    $killedPids++
}

# --- ports: -Port -> .env -> ทะเบียนพอร์ตกลาง ---
$ports = @()
if ($Port) { $ports = $Port }
else {
    $envFile = Join-Path $proj '.env'
    if (Test-Path $envFile) {
        $ports += (Select-String -Path $envFile -Pattern '^\s*[A-Z0-9_]*PORT\s*=\s*(\d+)' |
                   ForEach-Object { [int]$_.Matches[0].Groups[1].Value })
    }
    $ports += (& python "{gen}" ports --dir $proj | ForEach-Object { [int]$_ })
    # DB ports are often shared instances (e.g. one PostgreSQL for many projects) - never kill them
    $ports = $ports | Where-Object { ($_ -lt 5437 -or $_ -gt 5599) -and $_ -notin 1433, 3306, 5432 }
}
$ports = $ports | Sort-Object -Unique
if (-not $ports) {
    if ($killedPids) { exit 0 }
    Write-Warning "ไม่รู้ว่าต้องปิดพอร์ตไหน - ระบุ -Port <n>"; exit 1
}

foreach ($p in $ports) {
    $pids = Get-NetTCPConnection -LocalPort $p -State Listen -ErrorAction SilentlyContinue |
            Select-Object -ExpandProperty OwningProcess -Unique | Where-Object { $_ -gt 4 }
    # a venv child server (orphaned after its launcher died) names neither the project nor shows
    # its listener; it still carries the port it was started with
    $pids = @($pids) + @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object {
        $_.ProcessId -notin $self -and
        $_.Name -match '^(python|pythonw|node|uvicorn|dotnet|java|php)(\.exe)?$' -and
        $_.CommandLine -match "--port[= ]$p(\D|$)"
    } | Select-Object -ExpandProperty ProcessId) | Where-Object { $_ } | Sort-Object -Unique
    if (-not $pids) { Write-Host "  :$p ไม่มีอะไรฟังอยู่" -ForegroundColor DarkGray; continue }
    foreach ($procId in $pids) {
        $name = (Get-Process -Id $procId -ErrorAction SilentlyContinue).ProcessName
        if ($name -in 'postgres', 'pg_ctl') { Write-Host "  :$p PostgreSQL ใช้ร่วมกันหลายโปรแกรม - ไม่ปิด" -ForegroundColor DarkGray; continue }
        Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
        Write-Host "  :$p หยุด $name (PID $procId)" -ForegroundColor Yellow
    }
}
"""

RESTART_TPL = HEAD + """
param([int[]]$Port, [switch]$Show)
$ErrorActionPreference = 'Stop'
# stop.ps1 ไม่มี -Show - ส่งเฉพาะ -Port ให้มัน
if ($Port) { & "$PSScriptRoot\\stop.ps1" -Port $Port } else { & "$PSScriptRoot\\stop.ps1" }
Start-Sleep -Seconds 2
$a = @{}
if ($Port) { $a.Port = $Port }
if ($Show) { $a.Show = $true }
& "$PSScriptRoot\\start.ps1" @a
"""


MARKER = "# Auto-generated by"


def hand_written(path):
    """ไฟล์ที่ไม่มีหัว Auto-generated = คนเขียนเอง ห้ามทับแม้สั่ง --force"""
    try:
        return MARKER not in path.read_text(encoding="utf-8-sig", errors="replace")[:400]
    except Exception:
        return True          # อ่านไม่ได้ = ไม่แตะ


def write(path, text, force):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if not force:
            return "skip"
        if hand_written(path):
            return "hand-written"
        path.with_suffix(path.suffix + ".bak").write_bytes(path.read_bytes())
    # utf-8-sig, not utf-8: Windows PowerShell 5.1 reads a BOM-less file as ANSI, so the Thai
    # text in these scripts becomes mojibake - and a "<n>" inside a mangled string is a parse
    # error ("The '<' operator is reserved"), not merely ugly output. pwsh 7 does not care.
    with path.open("w", encoding="utf-8-sig", newline="") as f:  # newline="" or Python doubles the CR
        f.write(text.replace("\r\n", "\n").replace("\n", "\r\n"))
    return "write"


def generate(d, force=False, exclude=None):
    d = Path(d).resolve()   # "--dir ." has an empty .name
    name = d.name
    if exclude is None:
        exclude = [i["dir"] for i in programs().values() if Path(i["dir"]).resolve() != d.resolve()]
    start_lines, stop_lines, label = detect(d, exclude)
    detected = f"\n# ตรวจพบ: {label}" if label else ""
    body = "\n".join(start_lines) if start_lines else START_TODO.format(gen=GEN)
    extra = "\n".join(stop_lines)
    docs = d / DOCS
    res = {}
    # .replace ไม่ใช่ .format - template มี { } ของ PowerShell อยู่เต็มไปหมด
    res["start.ps1"] = write(docs / "start.ps1",
                             START_TPL.replace("{gen}", GEN).replace("{name}", name)
                             .replace("{detected}", detected).replace("{body}", body),
                             force)
    res["stop.ps1"] = write(docs / "stop.ps1",
                            STOP_TPL.replace("{extra}", extra).replace("{name}", name)
                            .replace("{gen}", GEN).replace("{detected}", detected),
                            force)
    res["restart.ps1"] = write(docs / "restart.ps1",
                               RESTART_TPL.replace("{gen}", GEN).replace("{name}", name)
                               .replace("{detected}", detected),
                               force)
    return res, label


# ------------------------------------------------------------------ commands

def cmd_ports(args):
    for p in ports_of(args.dir or Path.cwd()):
        print(p)
    return 0


def cmd_gen(args):
    d = Path(args.dir or Path.cwd())
    if not d.exists():
        print(f"❌ ไม่พบโฟลเดอร์ {d}")
        return 1
    res, label = generate(d, args.force)
    done = ", ".join(f"{k} {v}" for k, v in res.items())
    print(f"✅ {d.name}: {done}" + (f"  [{label}]" if label else "  [ต้องใส่คำสั่ง start เอง]"))
    return 0


def cmd_scan(args):
    progs = programs()
    missing, ok, gone = [], [], []
    for block, info in sorted(progs.items()):
        d = info["dir"]
        if not d.exists():
            gone.append((block, d))
            continue
        have = [s for s in SCRIPTS if (d / DOCS / s).exists()]
        complete = len(have) == len(SCRIPTS) and not (args.write and args.force)
        (ok if complete else missing).append((block, info, have))
    print(f"📋 โปรแกรมในทะเบียน {len(progs)} · ครบแล้ว {len(ok)} · ขาด {len(missing)} · หาโฟลเดอร์ไม่เจอ {len(gone)}")
    for block, d in gone:
        print(f"  ⚠️  [{block}] ไม่พบ {d}")
    for block, info, have in missing:
        state = "" if info["live"] else " (Retired)"
        if args.write and (info["live"] or args.include_retired):
            res, label = generate(info["dir"], args.force)
            print(f"  ✅ [{block}] {info['project']}{state} → " +
                  ", ".join(f"{k}:{v}" for k, v in res.items()) +
                  (f"  [{label}]" if label else "  [ต้องใส่คำสั่ง start เอง]"))
        else:
            print(f"  ❌ [{block}] {info['project']}{state} ขาด " +
                  ", ".join(s for s in SCRIPTS if s not in have))
    for block, info, _ in ok:
        print(f"  ✓  [{block}] {info['project']}")
    return 0


def main():
    utf8_stdout()
    ap = argparse.ArgumentParser(prog="servicegen", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")

    p = sub.add_parser("gen")
    p.add_argument("--dir")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_gen)

    p = sub.add_parser("ports")
    p.add_argument("--dir")
    p.set_defaults(func=cmd_ports)

    p = sub.add_parser("scan")
    p.add_argument("--write", action="store_true")
    p.add_argument("--force", action="store_true")
    p.add_argument("--include-retired", action="store_true")
    p.set_defaults(func=cmd_scan)

    args = ap.parse_args()
    if not getattr(args, "func", None):
        ap.print_help()
        return 0
    if openpyxl is None:
        print("❌ ต้องติดตั้ง openpyxl: pip install openpyxl")
        return 1
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main() or 0)
