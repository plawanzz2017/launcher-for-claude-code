# -*- coding: utf-8 -*-
r"""Short commands ("x commands") usable from every terminal and every Claude session.

    python tools\x\x.py run <name> [args...]
    python tools\x\x.py list
    python tools\x\x.py add <name> --desc "..." --run "shell:git status"
    python tools\x\x.py sync         # regenerate all three front ends

Registry: registry.json in this folder. One entry = one command, three front ends:
    bin\<name>.cmd                     -> any terminal (PowerShell, cmd, Git Bash)
    x-profile.ps1                      -> PowerShell functions, dot-sourced from $PROFILE
    ~\.claude\commands\<name>.md       -> /<name> inside any Claude Code session

`run` kinds:
    builtin:<id>      pic-clipboard | text-clipboard | pic-screenshots
    shell:<command>   run through the shell, extra args appended
    python:<path>     run a python script, extra args appended

Clipboard output lands in %LOCALAPPDATA%\Temp\claude\clip with a timestamped name plus
latest.png / latest.txt. Files older than KEEP_DAYS are pruned on each run.

pic-screenshots reads the N most recent files straight from the Windows Screenshots
folder (no copy) - used by xshot <N>, separate from the clipboard-based xpcb.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
REGISTRY = HERE / "registry.json"
BIN = HERE / "bin"
PS_PROFILE_PART = HERE / "x-profile.ps1"
DOC = HERE / "COMMANDS.md"
CLAUDE_CMDS = HERE.parent.parent / "kit" / ".claude" / "commands"
CLIP = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "Temp" / "claude" / "clip"
WINPS = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
KEEP_DAYS = 7
SCREENSHOTS_DIR = Path(os.environ.get("USERPROFILE") or Path.home()) / "Pictures" / "Screenshots"
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp"}


def utf8_stdout():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def load_registry():
    try:
        return json.loads(REGISTRY.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_registry(reg):
    REGISTRY.write_text(json.dumps(reg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ clipboard builtins

def prune(folder):
    cutoff = time.time() - KEEP_DAYS * 86400
    try:
        for f in folder.iterdir():
            if f.is_file() and f.name.startswith("20") and f.stat().st_mtime < cutoff:
                f.unlink(missing_ok=True)
    except Exception:
        pass


def winps(script):
    """Windows PowerShell 5.1 in STA - the only reliable clipboard access on this box
    (pwsh 7 dropped Get-Clipboard -Format Image)."""
    try:
        r = subprocess.run([WINPS, "-sta", "-NoProfile", "-ExecutionPolicy", "Bypass",
                            "-Command", script],
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=30)
        return r.returncode, (r.stdout or "").strip(), (r.stderr or "").strip()
    except Exception as e:
        return 1, "", f"{type(e).__name__}: {e}"


def stamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def toast(title, message, icon="Information"):
    """Windows balloon tip - fires and detaches so it stays up after the console
    window that spawned it (double-click .cmd, no pause) has already closed."""
    esc = lambda s: s.replace("'", "''")
    script = (
        "Add-Type -AssemblyName System.Windows.Forms,System.Drawing;"
        "$ni=New-Object System.Windows.Forms.NotifyIcon;"
        f"$ni.Icon=[System.Drawing.SystemIcons]::{icon};"
        "$ni.Visible=$true;"
        f"$ni.BalloonTipTitle='{esc(title)}';"
        f"$ni.BalloonTipText='{esc(message)}';"
        "$ni.ShowBalloonTip(3000);"
        "Start-Sleep -Seconds 3;"
        "$ni.Dispose()"
    )
    try:
        subprocess.Popen(
            [WINPS, "-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden",
             "-Command", script],
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except Exception:
        pass


def builtin_pic_clipboard(args):
    CLIP.mkdir(parents=True, exist_ok=True)
    prune(CLIP)
    out = CLIP / f"{stamp()}.png"
    script = (
        "Add-Type -AssemblyName System.Windows.Forms,System.Drawing;"
        "$img=[System.Windows.Forms.Clipboard]::GetImage();"
        "if($img -ne $null){"
        f"  $img.Save('{out}',[System.Drawing.Imaging.ImageFormat]::Png); Write-Output 'IMAGE'; exit 0"
        "}"
        "$fd=[System.Windows.Forms.Clipboard]::GetFileDropList();"
        "if($fd -ne $null -and $fd.Count -gt 0){ Write-Output ('FILE|'+$fd[0]); exit 0 }"
        "exit 2"
    )
    rc, sout, serr = winps(script)
    if rc == 2:
        print("\u26a0\ufe0f  clipboard \u0e44\u0e21\u0e48\u0e21\u0e35\u0e23\u0e39\u0e1b\u0e2b\u0e23\u0e37\u0e2d\u0e44\u0e1f\u0e25\u0e4c")
        toast("xpcb", "\u26a0\ufe0f clipboard \u0e44\u0e21\u0e48\u0e21\u0e35\u0e23\u0e39\u0e1b\u0e2b\u0e23\u0e37\u0e2d\u0e44\u0e1f\u0e25\u0e4c", "Warning")
        return 2
    if rc != 0:
        print(f"\u274c \u0e2d\u0e48\u0e32\u0e19 clipboard \u0e44\u0e21\u0e48\u0e2a\u0e33\u0e40\u0e23\u0e47\u0e08: {serr[:200]}")
        toast("xpcb", f"\u274c \u0e2d\u0e48\u0e32\u0e19 clipboard \u0e44\u0e21\u0e48\u0e2a\u0e33\u0e40\u0e23\u0e47\u0e08: {serr[:150]}", "Error")
        return 1
    if sout.startswith("FILE|"):
        src = Path(sout.split("|", 1)[1])
        out = CLIP / f"{stamp()}{src.suffix or '.bin'}"
        try:
            shutil.copyfile(src, out)
        except Exception as e:
            print(f"\u274c \u0e04\u0e31\u0e14\u0e25\u0e2d\u0e01\u0e44\u0e1f\u0e25\u0e4c\u0e44\u0e21\u0e48\u0e44\u0e14\u0e49: {e}")
            toast("xpcb", f"\u274c \u0e04\u0e31\u0e14\u0e25\u0e2d\u0e01\u0e44\u0e1f\u0e25\u0e4c\u0e44\u0e21\u0e48\u0e44\u0e14\u0e49: {e}", "Error")
            return 1
    latest = CLIP / ("latest" + out.suffix)
    try:
        shutil.copyfile(out, latest)
    except Exception:
        latest = out
    size = out.stat().st_size
    print(str(out))
    print(f"   latest: {latest}")
    print(f"   {size/1024:.0f} KB")
    toast("xpcb", f"\u2705 \u0e04\u0e31\u0e14\u0e25\u0e2d\u0e01\u0e23\u0e39\u0e1b\u0e41\u0e25\u0e49\u0e27 \u2014 {size/1024:.0f} KB")
    return 0


def builtin_pic_screenshots(args):
    n = 1
    if args:
        try:
            n = max(1, min(20, int(args[0])))
        except ValueError:
            pass
    if not SCREENSHOTS_DIR.is_dir():
        print(f"❌ ไม่มีโฟลเดอร์: {SCREENSHOTS_DIR}")
        toast("xshot", f"❌ ไม่มีโฟลเดอร์: {SCREENSHOTS_DIR}", "Error")
        return 1
    files = [f for f in SCREENSHOTS_DIR.iterdir()
             if f.is_file() and f.suffix.lower() in IMAGE_EXTS]
    if not files:
        print("⚠️  ไม่มีรูปในโฟลเดอร์ Screenshots")
        toast("xshot", "⚠️ ไม่มีรูปในโฟลเดอร์ Screenshots", "Warning")
        return 2
    files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
    picked = files[:n]
    for f in picked:
        print(str(f))
    if len(picked) < n:
        print(f"   ({len(picked)} ไฟล์ — มีไม่พอตามขอ {n})")
    toast("xshot", f"✅ อ่าน {len(picked)} ไฟล์จาก Screenshots")
    return 0


def builtin_text_clipboard(args):
    CLIP.mkdir(parents=True, exist_ok=True)
    prune(CLIP)
    out = CLIP / f"{stamp()}.txt"
    script = (
        "Add-Type -AssemblyName System.Windows.Forms;"
        "$t=[System.Windows.Forms.Clipboard]::GetText();"
        "if([string]::IsNullOrEmpty($t)){exit 2};"
        f"[IO.File]::WriteAllText('{out}',$t,[System.Text.Encoding]::UTF8);"
        "Write-Output ($t.Length)"
    )
    rc, sout, serr = winps(script)
    if rc == 2:
        print("\u26a0\ufe0f  clipboard \u0e44\u0e21\u0e48\u0e21\u0e35\u0e02\u0e49\u0e2d\u0e04\u0e27\u0e32\u0e21")
        toast("xtcb", "\u26a0\ufe0f clipboard \u0e44\u0e21\u0e48\u0e21\u0e35\u0e02\u0e49\u0e2d\u0e04\u0e27\u0e32\u0e21", "Warning")
        return 2
    if rc != 0 or not out.exists():
        print(f"\u274c \u0e2d\u0e48\u0e32\u0e19 clipboard \u0e44\u0e21\u0e48\u0e2a\u0e33\u0e40\u0e23\u0e47\u0e08: {serr[:200]}")
        toast("xtcb", f"\u274c \u0e2d\u0e48\u0e32\u0e19 clipboard \u0e44\u0e21\u0e48\u0e2a\u0e33\u0e40\u0e23\u0e47\u0e08: {serr[:150]}", "Error")
        return 1
    latest = CLIP / "latest.txt"
    try:
        shutil.copyfile(out, latest)
    except Exception:
        latest = out
    text = out.read_text(encoding="utf-8", errors="replace")
    print(str(out))
    print(f"   latest: {latest}")
    print(f"   {len(text)} chars, {len(text.splitlines())} lines")
    toast("xtcb", f"\u2705 \u0e04\u0e31\u0e14\u0e25\u0e2d\u0e01\u0e02\u0e49\u0e2d\u0e04\u0e27\u0e32\u0e21\u0e41\u0e25\u0e49\u0e27 \u2014 {len(text)} chars")
    return 0


def builtin_edit_registry(args):
    """Open registry.json in an editor, wait, then regenerate every front end."""
    print(str(REGISTRY))
    if args and args[0] in ("--print", "-p"):
        return 0
    editor = os.environ.get("EDITOR") or ""
    cmd = None
    if editor:
        cmd = [editor, str(REGISTRY)]
    elif shutil.which("code"):
        cmd = ["code", "--wait", str(REGISTRY)]
    else:
        cmd = ["notepad.exe", str(REGISTRY)]
    try:
        subprocess.run(cmd, shell=(cmd[0] == "code"))
    except Exception as e:
        print(f"❌ เปิด editor ไม่ได้: {e} — แก้ไฟล์เองแล้วสั่ง x.py sync")
        return 1
    try:
        json.loads(REGISTRY.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"❌ registry.json พัง: {e}\n   ยังไม่ sync — แก้ JSON ให้ถูกแล้วสั่ง xedit หรือ x.py sync อีกครั้ง")
        return 1
    return cmd_sync(None)


BUILTINS = {"pic-clipboard": builtin_pic_clipboard, "text-clipboard": builtin_text_clipboard,
            "pic-screenshots": builtin_pic_screenshots, "edit-registry": builtin_edit_registry}


# ------------------------------------------------------------------ dispatch

def cmd_run(args):
    reg = load_registry()
    entry = reg.get(args.name)
    if not entry:
        print(f"\u274c \u0e44\u0e21\u0e48\u0e23\u0e39\u0e49\u0e08\u0e31\u0e01\u0e04\u0e33\u0e2a\u0e31\u0e48\u0e07 {args.name} \u2014 \u0e14\u0e39\u0e23\u0e32\u0e22\u0e0a\u0e37\u0e48\u0e2d\u0e14\u0e49\u0e27\u0e22 x list")
        return 1
    spec = entry.get("run", "")
    kind, _, target = spec.partition(":")
    extra = list(args.rest or [])
    if kind == "builtin":
        fn = BUILTINS.get(target)
        if not fn:
            print(f"\u274c builtin \u0e44\u0e21\u0e48\u0e21\u0e35\u0e08\u0e23\u0e34\u0e07: {target}")
            return 1
        return fn(extra)
    if kind == "shell":
        # list2cmdline keeps an arg with spaces as one arg (e.g. qwen --message "two words").
        return subprocess.run(target + (" " + subprocess.list2cmdline(extra) if extra else ""),
                              shell=True).returncode
    if kind == "python":
        return subprocess.run([sys.executable, target] + extra).returncode
    if kind == "claude":
        print(f"ℹ️  {args.name} เป็นคำสั่งสำหรับ Claude เท่านั้น — พิมพ์ /{args.name} ใน Claude Code")
        print(f"   {entry.get('desc','')}")
        return 0
    print(f"\u274c run kind \u0e44\u0e21\u0e48\u0e23\u0e2d\u0e07\u0e23\u0e31\u0e1a: {spec}")
    return 1


def cmd_list(args):
    reg = load_registry()
    if not reg:
        print("registry \u0e27\u0e48\u0e32\u0e07")
        return 0
    width = max(len(k) for k in reg)
    print(f"\U0001f4e6 x commands ({len(reg)})  \u2014  {REGISTRY}")
    for name, e in sorted(reg.items()):
        print(f"  {name:<{width}}  {e.get('desc','')}")
        print(f"  {'':<{width}}  \u2937 {e.get('run','')}")
    return 0


def cmd_add(args):
    reg = load_registry()
    if args.name in reg and not args.force:
        print(f"\u2139\ufe0f  \u0e21\u0e35 {args.name} \u0e2d\u0e22\u0e39\u0e48\u0e41\u0e25\u0e49\u0e27 \u2014 \u0e43\u0e0a\u0e49 --force \u0e40\u0e1e\u0e37\u0e48\u0e2d\u0e17\u0e31\u0e1a")
        return 1
    reg[args.name] = {"desc": args.desc or "", "run": args.run,
                      "reads_output": bool(args.reads_output)}
    save_registry(reg)
    print(f"\u2705 \u0e40\u0e1e\u0e34\u0e48\u0e21 {args.name}")
    return cmd_sync(args)


def cmd_remove(args):
    reg = load_registry()
    if args.name not in reg:
        print(f"\u274c \u0e44\u0e21\u0e48\u0e21\u0e35 {args.name}")
        return 1
    reg.pop(args.name)
    save_registry(reg)
    for p in (BIN / f"{args.name}.cmd", BIN / args.name, CLAUDE_CMDS / f"{args.name}.md"):
        try:
            p.unlink(missing_ok=True)
        except Exception:
            pass
    print(f"\u2705 \u0e25\u0e1a {args.name}")
    return cmd_sync(args)


# ------------------------------------------------------------------ front-end generation

SLASH_READ = """---
description: {desc}
---

\u0e23\u0e31\u0e19\u0e04\u0e33\u0e2a\u0e31\u0e48\u0e07\u0e19\u0e35\u0e49\u0e14\u0e49\u0e27\u0e22 Bash:

```
"{py}" "{x}" run {name}
```

\u0e08\u0e32\u0e01\u0e19\u0e31\u0e49\u0e19:
- exit 0 \u2192 \u0e1a\u0e23\u0e23\u0e17\u0e31\u0e14\u0e41\u0e23\u0e01\u0e02\u0e2d\u0e07 output \u0e04\u0e37\u0e2d path \u0e02\u0e2d\u0e07\u0e44\u0e1f\u0e25\u0e4c \u2014 \u0e40\u0e1b\u0e34\u0e14\u0e14\u0e49\u0e27\u0e22 Read \u0e17\u0e31\u0e19\u0e17\u0e35 \u0e41\u0e25\u0e49\u0e27\u0e17\u0e33\u0e07\u0e32\u0e19\u0e15\u0e48\u0e2d\u0e15\u0e32\u0e21\u0e17\u0e35\u0e48\u0e1c\u0e39\u0e49\u0e43\u0e0a\u0e49\u0e2a\u0e31\u0e48\u0e07
- exit 2 \u2192 clipboard \u0e27\u0e48\u0e32\u0e07 \u0e1a\u0e2d\u0e01\u0e2a\u0e31\u0e49\u0e19 \u0e46 \u0e2b\u0e49\u0e32\u0e21\u0e25\u0e2d\u0e07\u0e0b\u0e49\u0e33
- \u0e2d\u0e22\u0e48\u0e32\u0e2a\u0e23\u0e38\u0e1b output \u0e02\u0e2d\u0e07\u0e04\u0e33\u0e2a\u0e31\u0e48\u0e07\u0e43\u0e2b\u0e49\u0e1c\u0e39\u0e49\u0e43\u0e0a\u0e49\u0e1f\u0e31\u0e07 \u2014 \u0e40\u0e02\u0e49\u0e32\u0e40\u0e19\u0e37\u0e49\u0e2d\u0e07\u0e32\u0e19\u0e40\u0e25\u0e22

$ARGUMENTS
"""

SLASH_PLAIN = """---
description: {desc}
---

\u0e23\u0e31\u0e19\u0e04\u0e33\u0e2a\u0e31\u0e48\u0e07\u0e19\u0e35\u0e49\u0e14\u0e49\u0e27\u0e22 Bash \u0e41\u0e25\u0e49\u0e27\u0e23\u0e32\u0e22\u0e07\u0e32\u0e19\u0e1c\u0e25\u0e2a\u0e31\u0e49\u0e19 \u0e46:

```
"{py}" "{x}" run {name}
```

$ARGUMENTS
"""


def cmd_sync(args):
    reg = load_registry()
    BIN.mkdir(parents=True, exist_ok=True)
    CLAUDE_CMDS.mkdir(parents=True, exist_ok=True)
    x = str(HERE / "x.py")

    # .cmd for cmd/PowerShell (PATHEXT), extensionless sh shim for Git Bash (no PATHEXT there)
    def shims(name, argv):
        # write_bytes, not write_text: text mode on Windows would turn every \r\n into \r\r\n
        (BIN / f"{name}.cmd").write_bytes(
            f'@echo off\r\n"{sys.executable}" "{x}" {argv} %*\r\n'.encode("utf-8"))
        sh = BIN / name
        sh.write_bytes(f'#!/bin/sh\nexec "{sys.executable}" "{x}" {argv} "$@"\n'.encode("utf-8"))
        try:
            sh.chmod(0o755)
        except Exception:
            pass

    for name in reg:
        shims(name, f"run {name}")
    shims("xlist", "list")

    lines = ["# Auto-generated by x.py sync - do not edit", ""]
    for name, e in sorted(reg.items()):
        desc = str(e.get("desc", "")).replace("'", "''")
        lines += [f"# {desc}",
                  f"function {name} {{ & '{sys.executable}' '{x}' run {name} @args }}", ""]
    lines += ["# list every x command",
              f"function xlist {{ & '{sys.executable}' '{x}' list }}", ""]
    PS_PROFILE_PART.write_text("\n".join(lines), encoding="utf-8")

    for name, e in sorted(reg.items()):
        custom = e.get("claude")
        if custom:
            text = "---\ndescription: {d}\n---\n\n{c}\n\n$ARGUMENTS\n".format(
                d=e.get("desc", ""), c=custom.replace("{x}", x))
        else:
            tpl = SLASH_READ if e.get("reads_output") else SLASH_PLAIN
            text = tpl.format(py=sys.executable, desc=e.get("desc", ""), x=x, name=name)
        (CLAUDE_CMDS / f"{name}.md").write_text(text, encoding="utf-8")

    doc = ["# x commands", "",
           f"Registry: `{REGISTRY}` - \u0e40\u0e1e\u0e34\u0e48\u0e21\u0e04\u0e33\u0e2a\u0e31\u0e48\u0e07\u0e41\u0e25\u0e49\u0e27\u0e2a\u0e31\u0e48\u0e07 `x.py sync`", "",
           "\u0e1e\u0e34\u0e21\u0e1e\u0e4c\u0e44\u0e14\u0e49 3 \u0e17\u0e35\u0e48: terminal (`xpcb`) | Claude prompt (`/xpcb`) | \u0e15\u0e23\u0e07 \u0e46 "
           "(`python x.py run xpcb`)", "",
           "| \u0e04\u0e33\u0e2a\u0e31\u0e48\u0e07 | \u0e17\u0e33\u0e2d\u0e30\u0e44\u0e23 | run |", "|---|---|---|"]
    for name, e in sorted(reg.items()):
        doc.append(f"| `{name}` | {e.get('desc','')} | `{e.get('run','')}` |")
    doc += ["| `xlist` | \u0e41\u0e2a\u0e14\u0e07\u0e04\u0e33\u0e2a\u0e31\u0e48\u0e07\u0e17\u0e31\u0e49\u0e07\u0e2b\u0e21\u0e14 | builtin |", "",
            "## \u0e40\u0e1e\u0e34\u0e48\u0e21\u0e04\u0e33\u0e2a\u0e31\u0e48\u0e07\u0e43\u0e2b\u0e21\u0e48", "",
            "```",
            'python tools\\x\\x.py add xgs --desc "git status" --run "shell:git status -sb"',
            "```", "",
            "`--run` \u0e23\u0e2d\u0e07\u0e23\u0e31\u0e1a `shell:<cmd>` | `python:<path>` | `builtin:<id>`  \u00b7  "
            "\u0e43\u0e2a\u0e48 `--reads-output` \u0e16\u0e49\u0e32\u0e15\u0e49\u0e2d\u0e07\u0e01\u0e32\u0e23\u0e43\u0e2b\u0e49 Claude \u0e2d\u0e48\u0e32\u0e19\u0e44\u0e1f\u0e25\u0e4c\u0e17\u0e35\u0e48\u0e04\u0e33\u0e2a\u0e31\u0e48\u0e07\u0e1e\u0e48\u0e19 path \u0e2d\u0e2d\u0e01\u0e21\u0e32", ""]
    DOC.write_text("\n".join(doc), encoding="utf-8")

    print(f"\u2705 sync: {len(reg)} \u0e04\u0e33\u0e2a\u0e31\u0e48\u0e07 \u2192 bin\\*.cmd, x-profile.ps1, ~\\.claude\\commands\\*.md, COMMANDS.md")
    return 0


def main():
    utf8_stdout()
    ap = argparse.ArgumentParser(prog="x", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")

    p = sub.add_parser("run")
    p.add_argument("name")
    p.add_argument("rest", nargs=argparse.REMAINDER)
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("list")
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("add")
    p.add_argument("name")
    p.add_argument("--desc")
    p.add_argument("--run", required=True, help="shell:<cmd> | python:<path> | builtin:<id>")
    p.add_argument("--reads-output", action="store_true", dest="reads_output")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("remove")
    p.add_argument("name")
    p.set_defaults(func=cmd_remove)

    p = sub.add_parser("sync")
    p.set_defaults(func=cmd_sync)

    args = ap.parse_args()
    if not getattr(args, "func", None):
        ap.print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main() or 0)
