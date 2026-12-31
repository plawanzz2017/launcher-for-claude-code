"""token_rate.py - how fast this PC burns Claude tokens: one number for all sessions together.

    python tools/token_rate.py                 last 60 minutes: per minute, per hour, by project and model
    python tools/token_rate.py --minutes 15    another window
    python tools/token_rate.py --hours 24      one row per clock hour
    python tools/token_rate.py --watch         repeat every 60 s
    python tools/token_rate.py --json

Reads the transcripts Claude Code already writes (~/.claude/projects/**/*.jsonl, subagents included).
No network, no LLM: it costs 0 tokens.

TU (token unit) = 1 uncached input token of Claude Opus 5.6. Every token kind of every model is converted by
its API price, so one session or ten, Opus or Haiku, all add up to one comparable number.
USD = what the same tokens cost on the API; on a Pro/Max plan it is a yardstick, not a bill.
How Anthropic weighs tokens against the 5h/weekly plan limits is not published, so TU is not limit %.
"""
import argparse
import json
import os
import sys
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"
# USD per million tokens: input, 5m cache write, 1h cache write, cache read, output
# https://platform.claude.com/docs/en/about-claude/pricing (read 2026-12-25)
PRICES = {
    "claude-fable-5-2": (8, 10, 16, 0.20, 40),
    "claude-fable-5-1": (10, 12.5, 20, 0.25, 50),
    "claude-fable-5": (10, 12.5, 20, 1, 50),
    "claude-opus-5-6": (4, 5, 8, 0.20, 20),
    "claude-opus-5-5": (4, 5, 8, 0.20, 20),
    "claude-opus-5": (5, 6.25, 10, 0.50, 25),
    "claude-sonnet-5-6": (2, 2.5, 4, 0.10, 10),
    "claude-sonnet-5-5": (2, 2.5, 4, 0.10, 10),
    "claude-sonnet-5": (2, 2.5, 4, 0.20, 10),
    "claude-haiku-5-5": (0.10, 0.125, 0.20, 0.01, 0.50),
    "claude-haiku-4-5": (1, 1.25, 2, 0.10, 5),
}
HAIKU_55_LONG = (0.50, 0.625, 1, 0.05, 2.50)  # prompts over 100,000 tokens
UNIT = 4.0  # USD per million Opus 5.6 input tokens = 1 TU
CHUNK = 1 << 20


def price_of(model, prompt):
    if model.startswith("claude-haiku-5-5") and prompt > 100_000:
        return HAIKU_55_LONG
    if model in PRICES:
        return PRICES[model]
    head, _, tail = model.rpartition("-")  # claude-haiku-4-5-20251001
    return PRICES.get(head) if len(tail) == 8 and tail.isdigit() else None


def tail_lines(path, since):
    """Whole lines from the end of the file back to the first block that starts before `since`."""
    with open(path, "rb") as f:
        size = f.seek(0, 2)
        back = CHUNK
        while True:
            start = max(0, size - back)
            f.seek(start)
            lines = f.read(size - start).split(b"\n")
            if start:
                lines = lines[1:]
            if not start or any(0 < stamp(l) < since for l in lines[:50]):
                return lines
            back *= 4


def stamp(line):
    i = line.rfind(b'"timestamp":"')
    if i < 0:
        return 0
    try:
        return datetime.fromisoformat(line[i + 13:line.index(b'"', i + 13)].decode().replace("Z", "+00:00")).timestamp()
    except ValueError:
        return 0


def read(since, until, root=ROOT):
    """One record per API reply. A reply is logged once per content block, all with the same message id."""
    best = {}
    for d, _, files in os.walk(root):
        for name in files:
            path = os.path.join(d, name)
            try:
                if not name.endswith(".jsonl") or os.path.getmtime(path) < since:
                    continue
                lines = tail_lines(path, since)
            except OSError:
                continue
            folder = Path(path).relative_to(root).parts[0]
            for line in lines:
                if b'"usage"' not in line or b'"assistant"' not in line:
                    continue
                try:
                    r = json.loads(line)
                    if r.get("type") != "assistant":
                        continue
                    m, t = r["message"], datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00")).timestamp()
                    u, model, mid = m["usage"], m["model"], m["id"]
                except (ValueError, KeyError, TypeError):
                    continue
                if model == "<synthetic>":
                    continue
                rec = convert(u, model)
                rec.update(t=t, model=model, session=r.get("sessionId"), project=project(folder))
                old = best.get(mid)
                if old:
                    rec["t"] = min(t, old["t"])
                    if old["output"] > rec["output"]:
                        rec = dict(old, t=rec["t"])
                best[mid] = rec
    return [r for r in best.values() if since <= r["t"] < until]


def project(folder):
    return folder[len("D--Projects-"):] if folder.lower().startswith("d--projects-") else folder


def convert(u, model):
    def n(d, k):
        return d.get(k) or 0
    cw = n(u, "cache_creation_input_tokens")
    w1h = n(u.get("cache_creation") or {}, "ephemeral_1h_input_tokens")
    kinds = (n(u, "input_tokens"), max(0, cw - w1h), w1h, n(u, "cache_read_input_tokens"), n(u, "output_tokens"))
    p = price_of(model, sum(kinds[:4]))
    usd = sum(a * b for a, b in zip(kinds, p)) / 1e6 if p else 0.0
    if u.get("speed") == "fast":
        usd *= 2
    if u.get("inference_geo") == "us":
        usd *= 1.1
    return {"input": kinds[0], "cache_write": cw, "cache_read": kinds[3], "output": kinds[4],
            "raw": sum(kinds), "usd": usd, "tu": usd / UNIT * 1e6, "priced": p is not None}


def total(recs):
    out = {k: sum(r[k] for r in recs) for k in ("input", "cache_write", "cache_read", "output", "raw", "usd", "tu")}
    out.update(replies=len(recs), sessions=len({r["session"] for r in recs}))
    return out


def group(recs, key):
    g = defaultdict(list)
    for r in recs:
        g[r[key]].append(r)
    return dict(sorted(((k, total(v)) for k, v in g.items()), key=lambda kv: -kv[1]["tu"]))


def summary(minutes, now=None, root=ROOT):
    now = now or time.time()
    recs = read(now - minutes * 60, now, root)
    per = [0.0] * minutes
    for r in recs:
        per[min(minutes - 1, int((now - r["t"]) // 60))] += r["tu"]
    t = total(recs)
    last = min(5, minutes)
    return {"minutes": minutes, "total": t, "tu_per_min": t["tu"] / minutes, "tu_per_hour": t["tu"] / minutes * 60,
            "usd_per_hour": t["usd"] / minutes * 60, "raw_per_min": t["raw"] / minutes,
            "tu_per_min_last5": sum(per[:last]) / last, "tu_peak_min": max(per),
            "tu_per_min_per_session": t["tu"] / minutes / max(1, t["sessions"]),
            "projects": group(recs, "project"), "models": group(recs, "model"),
            "unpriced": sorted({r["model"] for r in recs if not r["priced"]})}


def with_spans(hours, spans, now=None, root=ROOT):
    """The hourly rows plus the total of each (from, to) span, reading the transcripts once."""
    now = now or time.time()
    recs = read(min([now - now % 3600 - (hours - 1) * 3600] + [a for a, _ in spans]), now, root)
    out = []
    for a, b in spans:
        part = [r for r in recs if a <= r["t"] < b]
        out.append({"from": a, "to": b, "tu": sum(r["tu"] for r in part),
                    "models": {k: v["tu"] for k, v in group(part, "model").items()},
                    "unpriced": sorted({r["model"] for r in part if not r["priced"]})})
    return {"hours": hourly(hours, now, root, recs), "spans": out}


def hourly(hours, now=None, root=ROOT, recs=None):
    now = now or time.time()
    first = now - now % 3600 - (hours - 1) * 3600
    recs = read(first, now, root) if recs is None else recs
    out = []
    for h in (first + i * 3600 for i in range(hours)):
        part = [r for r in recs if h <= r["t"] < h + 3600]
        out.append(dict(total(part), start=h, minutes=min(60, (now - h) / 60), projects=group(part, "project"),
                        unpriced=sorted({r["model"] for r in part if not r["priced"]})))
    return out


def short(n):
    for div, unit in ((1e9, "B"), (1e6, "M"), (1e3, "k")):
        if n >= div:
            return f"{n / div:.1f}{unit}"
    return f"{n:.0f}"


def show(s):
    print(f"Token rate - {datetime.now():%Y-%m-%d %H:%M} - last {s['minutes']} min, "
          f"{s['total']['sessions']} sessions together")
    print(f"  now (last 5 min) {short(s['tu_per_min_last5']):>8} TU/min")
    print(f"  average          {short(s['tu_per_min']):>8} TU/min  = {short(s['tu_per_hour'])} TU/hour"
          f"  ~ ${s['usd_per_hour']:.2f}/hour at API prices")
    print(f"  busiest minute   {short(s['tu_peak_min']):>8} TU")
    print(f"  per session      {short(s['tu_per_min_per_session']):>8} TU/min")
    t = s["total"]
    print(f"  raw tokens       {short(s['raw_per_min']):>8} /min  (cache read {short(t['cache_read'])}, "
          f"cache write {short(t['cache_write'])}, input {short(t['input'])}, output {short(t['output'])})")
    for title in ("projects", "models"):
        print(f"\n{title[:-1]:<34}{'TU/min':>9}{'share':>7}{'sessions':>10}{'replies':>9}")
        for k, v in s[title].items():
            print(f"{k[:33]:<34}{short(v['tu'] / s['minutes']):>9}{100 * v['tu'] / (t['tu'] or 1):>6.0f}%"
                  f"{v['sessions']:>10}{v['replies']:>9}")
    if s["unpriced"]:
        print("\nNOT counted in TU/USD, no price in PRICES: " + ", ".join(s["unpriced"]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--minutes", type=int, default=60)
    ap.add_argument("--hours", type=int)
    ap.add_argument("--watch", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--spans", help="FROM:TO[,FROM:TO...] in epoch seconds: totals per span next to --hours, as JSON")
    a = ap.parse_args(argv)
    if a.minutes < 1 or (a.hours is not None and a.hours < 1):
        ap.error("--minutes and --hours must be 1 or more")
    if a.spans is not None:
        spans = [tuple(float(x) for x in s.split(":")) for s in a.spans.split(",") if s]
        print(json.dumps(with_spans(a.hours or 25, spans), ensure_ascii=False))
        return 0
    while True:
        data = hourly(a.hours) if a.hours else summary(a.minutes)
        if a.json:
            print(json.dumps(data, ensure_ascii=False), flush=True)
        elif a.hours:
            print(f"{'hour':<13}{'TU/min':>9}{'TU/hour':>10}{'USD':>9}{'raw':>9}{'sessions':>10}")
            for h in data:
                print(f"{datetime.fromtimestamp(h['start']):%m-%d %H:00}  {short(h['tu'] / max(1, h['minutes'])):>9}"
                      f"{short(h['tu']):>10}{h['usd']:>9.2f}{short(h['raw']):>9}{h['sessions']:>10}")
        else:
            show(data)
        if not a.watch:
            return 0
        sys.stdout.flush()
        time.sleep(60)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        pass
