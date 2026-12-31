"""Token burn rate for the header: how much plan limit the same amount of work costs.

Not how much was used (user, 2026-12-29): the same work must give about the same number every time, until
the program, the model or Anthropic's limits change. "Limits doubled" = the rate halves.

How: Claude reports each plan limit (5h, week) as a whole percent. The moment it steps, the tokens since the
previous step are exactly what those percent cost. note() logs the steps, the hourly run of
tools/token_rate.py counts the tokens between them (TU = API-price-weighted, so model and token kind do not
matter), and rate() sums the last RECENT percent against the ones before.
Until enough steps are logged, estimate() gives a number at once: all tokens since the week began / percent used.

Blind spots, shown in the tooltip: claude.ai / phone / another PC on the same account move the percent but
leave no transcript here (the rate looks worse than it is), and Anthropic does not publish its own weights.
"""
import json
import math
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

TOOL = Path(__file__).resolve().parent.parent / "tools" / "token_rate.py"
STEPS = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "Launcher" / "limit_steps.json"
SETTLE = 20          # seconds past the hour, so replies of the last second are on disk
RETRY = 300
FLAGS = 0x08000000 | 0x00004000   # CREATE_NO_WINDOW | BELOW_NORMAL_PRIORITY_CLASS
FRESH = 600          # a step counts only if the old percent was still seen this recently
SAME_WINDOW = 600    # resetsAt may wobble by seconds; further apart = another window or another account
RECENT = 8           # measurements in "now"
MIN_N = 4            # fewer measurements than this = no number yet (one sample is not a measurement)
KEEP = 400
MAX_SPAN = 3 * 86400
WEEK = 7 * 86400
EST_PCT = 3          # below this the whole-percent rounding is larger than the number

_state = {"ok": False, "error": "กำลังคำนวณ"}
_lock = threading.Lock()
_log = None          # {"open": [{lbl, reset, pct, seen, edge}], "done": [{lbl, from, to, pct, tu|None, models}]}


def _load() -> dict:
    global _log
    if _log is None:
        try:
            _log = json.loads(STEPS.read_text(encoding="utf-8"))
            _log["open"], _log["done"]
        except (OSError, ValueError, KeyError, TypeError):
            _log = {"open": [], "done": []}
    return _log


def _save():
    STEPS.parent.mkdir(parents=True, exist_ok=True)
    tmp = STEPS.with_suffix(".tmp")
    tmp.write_text(json.dumps(_log), encoding="utf-8")
    os.replace(tmp, STEPS)


def note(limits: list, now: float):
    """Called by the sampler every 2 s with the newest limits; writes the file only when something stepped."""
    with _lock:
        log, dirty = _load(), False
        for l in limits:
            lbl, pct, reset, at = l.get("lbl"), l.get("pct"), l.get("resetsAt"), l.get("at") or now
            if l.get("reset") or not lbl or pct is None or not reset:      # past the reset the pct is made up
                continue
            o = next((o for o in log["open"] if o["lbl"] == lbl and abs(o["reset"] - reset) <= SAME_WINDOW), None)
            if o is None:
                # the first sight of a window is somewhere inside a percent: wait for its first step
                log["open"] = [x for x in log["open"] if x["reset"] > now - 86400]
                log["open"].append({"lbl": lbl, "reset": reset, "pct": pct, "seen": at, "edge": None})
                dirty = True
                continue
            if pct <= o["pct"]:                  # a slower pane still reports the old number
                if pct == o["pct"]:
                    o["seen"] = max(o["seen"], at)
                continue
            clean = at - o["seen"] <= FRESH
            if clean and o["edge"] is not None and at - o["edge"] <= MAX_SPAN:
                log["done"] = (log["done"] + [{"lbl": lbl, "from": o["edge"], "to": at,
                                               "pct": pct - o["pct"], "tu": None}])[-KEEP:]
            o.update(pct=pct, seen=at, edge=at if clean else None)
            dirty = True
        if dirty:
            _save()


def _waiting(now: float) -> list:
    """Steps whose tokens are not counted yet and still within reach of one transcript read."""
    with _lock:
        return [d for d in _load()["done"] if d["tu"] is None and now - d["from"] <= 2 * MAX_SPAN]


def _fill(spans: list):
    with _lock:
        by = {(s["from"], s["to"]): s for s in spans}
        for d in _load()["done"]:
            s = by.get((d["from"], d["to"]))
            if s and d["tu"] is None:
                d.update(tu=s["tu"], models=s["models"], skip=bool(s["unpriced"]))
        if spans:
            _save()


def _mean(rows: list):
    """(TU per 1 %, its relative standard error) of steps weighted by their percent."""
    pct = sum(r["pct"] for r in rows)
    m = sum(r["tu"] for r in rows) / pct
    n = len(rows)
    var = sum(r["pct"] * (r["tu"] / r["pct"] / m - 1) ** 2 for r in rows) / pct * n / (n - 1)
    return m, math.sqrt(var / n)


def rate(done: list, lbl: str) -> dict:
    """The burn rate of one limit. x = 1 is the earlier normal, 0.5 = the same work costs half as much limit."""
    rows = [d for d in done if d["lbl"] == lbl and d.get("tu") and not d.get("skip")]
    out = {"lbl": lbl, "n": len(rows), "need": MIN_N, "x": None, "changed": False}
    if len(rows) < MIN_N:
        return out
    new, old = rows[-RECENT:], rows[:-RECENT]
    m, se = _mean(new)
    out.update(tu_pct=m, spread=se, pct10=1e7 / m, since=new[0]["from"], till=new[-1]["to"])
    if len(old) >= MIN_N:
        b, bse = _mean(old)
        out.update(x=b / m, base_tu_pct=b, base_n=len(old),
                   changed=abs(math.log(b / m)) > max(2 * math.hypot(se, bse), 0.15))
    return out


def _limits() -> list:
    import webterm
    return webterm.newest_limits()


def _week():
    """The running week as a span, from its start to the last time its percent was seen; None = too early."""
    with _lock:
        o = max((o for o in _load()["open"] if o["lbl"] == "wk"), key=lambda o: o["seen"], default=None)
        if o and o["pct"] >= EST_PCT:
            return {"from": o["reset"] - WEEK, "to": o["seen"], "pct": o["pct"]}


def _estimate(week, spans: list):
    """Keep the newest estimate in the log: early in a week, last week's number still stands."""
    s = next((s for s in spans if week and (s["from"], s["to"]) == (week["from"], week["to"])), None)
    if s and s["tu"] and not s["unpriced"]:
        with _lock:
            _load()["est"] = {"tu_pct": s["tu"] / week["pct"], "pct10": 1e7 * week["pct"] / s["tu"],
                              "spread": 1 / week["pct"], "pct": week["pct"], "from": week["from"], "to": week["to"]}
            _save()


def fetch(spans: list) -> dict:
    arg = ",".join("%r:%r" % (float(d["from"]), float(d["to"])) for d in spans)
    p = subprocess.run([sys.executable, str(TOOL), "--hours", "25", "--json", "--spans", arg], capture_output=True,
                       timeout=300, creationflags=FLAGS)
    if p.returncode:
        raise RuntimeError(p.stderr.decode("utf-8", "replace").strip()[-200:] or "exit %d" % p.returncode)
    return json.loads(p.stdout.decode("utf-8", "replace"))


def build(rows: list, now: float) -> dict:
    """The amount used (tooltip only). rows = clock hours, oldest first; the last one is still running."""
    full = rows[:-1]
    h = full[-1]
    used = [r["tu"] for r in full if r["tu"] > 0]         # hours the PC slept say nothing
    return {"ok": True, "at": now, "start": h["start"], "tu_hour": h["tu"], "usd": h["usd"], "sessions": h["sessions"],
            "avg_tu_hour": sum(used) / len(used) if used else 0, "used_hours": len(used),
            "projects": [{"name": k, "tu": v["tu"]} for k, v in list(h["projects"].items())[:5]],
            "unpriced": h["unpriced"]}


def refresh(now=None) -> float:
    """Update the cache; seconds until the next run. A failure keeps the old number and says so."""
    global _state
    now = now or time.time()
    try:
        note(_limits(), now)                     # right after a start the sampler has seen nothing yet
        week = _week()
        d = fetch(_waiting(now) + ([week] if week else []))
        _fill(d["spans"])
        _estimate(week, d["spans"])
        _state = build(d["hours"], now)
    except Exception as e:
        _state = dict(_state, error=str(e)[:200])
        return RETRY
    return 3600 - now % 3600 + SETTLE


def payload() -> dict:
    with _lock:
        done, est = list(_load()["done"]), _load().get("est")
        rates = [rate(done, lbl) for lbl in ("wk", "5h")]
    return dict(_state, rates=rates, est=est, waiting=sum(d["tu"] is None for d in done))


def watch():
    while True:
        time.sleep(refresh())
