"""Header burn rate: plan limit per unit of work, measured between the steps of the limit percentage."""
import json
import threading
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

import launcher as L
import tokenrate as T

HOUR = 1_800_000_000
RESET = HOUR + 6 * 86400


@pytest.fixture(autouse=True)
def clean(monkeypatch, tmp_path):
    monkeypatch.setattr(T, "_state", {"ok": False, "error": "x"})
    monkeypatch.setattr(T, "_log", None)
    monkeypatch.setattr(T, "_limits", lambda: [])
    monkeypatch.setattr(T, "STEPS", tmp_path / "steps.json")


def row(i, tu):
    return {"start": HOUR + i * 3600, "tu": tu, "usd": tu * 4 / 1e6, "sessions": 2, "unpriced": [],
            "projects": {"a": {"tu": tu}}}


def see(t, pct, lbl="wk", resets=RESET, **k):
    T.note([dict({"lbl": lbl, "pct": pct, "resetsAt": resets, "at": HOUR + t}, **k)], HOUR + t)


def done():
    return [(d["from"] - HOUR, d["to"] - HOUR, d["pct"]) for d in T._load()["done"]]


def steps(*tus, lbl="wk"):
    return [{"lbl": lbl, "from": i, "to": i + 1, "pct": 1, "tu": tu} for i, tu in enumerate(tus)]


def test_a_measurement_runs_from_step_to_step():
    for t, p in ((0, 3), (100, 3), (200, 4), (300, 4), (500, 5), (510, 4), (700, 7)):
        see(t, p)
    assert done() == [(200, 500, 1), (500, 700, 2)]    # 3 was joined midway; the late "4" of a slow pane is ignored


def test_a_step_nobody_watched_is_not_measured():
    for t, p in ((0, 3), (10, 4), (5000, 6), (5100, 7), (5200, 8)):      # Launcher was off between 10 and 5000
        see(t, p)
    assert done() == [(5100, 5200, 1)]


def test_reset_other_window_and_missing_values_do_not_count():
    see(0, 90)
    see(10, 91)
    see(20, 0, reset=True, wasPct=91)
    see(30, 92, resets=RESET + 7 * 86400)              # next week, or the second account
    T.note([{"lbl": "wk", "pct": None, "resetsAt": 1}, {"lbl": "wk", "pct": 5}], HOUR + 40)
    assert done() == []
    see(50, 92)                                        # the first window goes on
    assert done() == [(10, 50, 1)]


def test_steps_survive_a_restart(monkeypatch):
    see(0, 3)
    see(10, 4)
    monkeypatch.setattr(T, "_log", None)
    see(20, 5)
    assert done() == [(10, 20, 1)]


def test_same_work_same_rate_whatever_the_amount_used():
    r = T.rate(steps(5e6, 5.3e6, 4.8e6, 5.1e6, 4.9e6, 5.2e6, 5e6, 5e6, 4.9e6, 5.1e6, 5.2e6, 4.8e6), "wk")
    assert r["x"] == pytest.approx(1, abs=0.03) and not r["changed"]
    assert r["tu_pct"] == pytest.approx(5e6, rel=0.03)


def test_limits_doubled_halves_the_rate():
    r = T.rate(steps(*[5e6, 5.2e6, 4.8e6, 5e6] * 2, *[10e6, 10.4e6, 9.6e6, 10e6] * 2), "wk")
    assert r["x"] == pytest.approx(0.5, abs=0.02) and r["changed"]


def test_noise_is_not_called_a_change_and_few_samples_give_no_number():
    assert not T.rate(steps(*[2e6, 9e6, 4e6, 7e6] * 2, *[3e6, 11e6, 4e6, 9e6] * 2), "wk")["changed"]
    r = T.rate(steps(5e6, 5e6, 5e6), "wk")
    assert (r["n"], r["x"], "tu_pct" in r) == (3, None, False)
    assert T.rate(steps(5e6, 5e6, 5e6, 5e6, lbl="5h"), "wk")["n"] == 0


def test_hourly_run_counts_the_waiting_steps_once(monkeypatch):
    for t, p in ((0, 3), (10, 4), (20, 5)):
        see(t, p)
    asked = []

    def fetch(spans):
        asked.append(len(spans))
        return {"hours": [row(0, 0), row(1, 3e6), row(2, 6e6), row(3, 999)],
                "spans": [{"from": s["from"], "to": s["to"], "tu": 5e6, "models": {"m": 5e6}, "unpriced": []}
                          for s in spans]}
    monkeypatch.setattr(T, "fetch", fetch)
    now = HOUR + 3 * 3600 + 600
    assert T.payload()["waiting"] == 1
    assert T.refresh(now) == 3000 + T.SETTLE and T.refresh(now) == 3000 + T.SETTLE
    d = T.payload()
    assert asked == [2, 1] and d["waiting"] == 0 and d["rates"][0]["n"] == 1
    assert (d["start"], d["tu_hour"], d["avg_tu_hour"], d["used_hours"]) == (HOUR + 7200, 6e6, 4.5e6, 2)


def test_failure_keeps_the_old_number_and_retries_soon(monkeypatch):
    monkeypatch.setattr(T, "fetch", lambda s: {"hours": [row(0, 1e6), row(1, 2e6), row(2, 5)], "spans": []})
    T.refresh(HOUR + 7300)
    monkeypatch.setattr(T, "fetch", lambda s: 1 / 0)
    assert T.refresh(HOUR + 10900) == T.RETRY
    assert T.payload()["tu_hour"] == 2e6 and "division" in T.payload()["error"]


def test_endpoint_serves_the_cache_only(monkeypatch):
    monkeypatch.setattr(T, "fetch", lambda s: pytest.fail("a page request must not count tokens"))
    srv = ThreadingHTTPServer(("127.0.0.1", 0), L.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/api/tokenrate" % srv.server_address[1], timeout=10) as r:
            d = json.loads(r.read())
            assert (d["ok"], d["error"], [x["lbl"] for x in d["rates"]]) == (False, "x", ["wk", "5h"])
    finally:
        srv.shutdown()


def test_a_number_from_the_first_count_and_it_outlives_the_week(monkeypatch):
    lim = {"lbl": "wk", "pct": 8, "resetsAt": RESET, "at": HOUR + 50}
    monkeypatch.setattr(T, "_limits", lambda: [lim])
    monkeypatch.setattr(T, "fetch", lambda spans: {
        "hours": [row(0, 1e6), row(1, 2e6), row(2, 5)],
        "spans": [dict(s, tu=84e6, models={}, unpriced=[]) for s in spans]})
    T.refresh(HOUR + 100)
    e = T.payload()["est"]
    assert (e["from"], e["to"], e["tu_pct"], e["spread"]) == (RESET - T.WEEK, HOUR + 50, 10.5e6, 1 / 8)
    assert e["pct10"] == pytest.approx(0.952, abs=0.001)
    lim.update(pct=1, resetsAt=RESET + T.WEEK, at=RESET + 60)        # new week: too early to estimate again
    monkeypatch.setattr(T, "_log", None)
    T.refresh(RESET + 100)
    assert T.payload()["est"] == e
