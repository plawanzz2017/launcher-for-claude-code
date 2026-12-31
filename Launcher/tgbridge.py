"""Launcher side of the Telegram bridge: a tab switched on (📨 in the message view) gets its own
Telegram topic. claude's final reply at the end of each turn and every open question go out;
text typed in the topic comes back into the tab as if typed in the chat box (user, 2026-11-22).

The Launcher never talks to Telegram: it keeps an outbox that tools/telegram_router.py long-polls
(GET /api/tg/outbox) and takes the router's inbox (POST /api/tg/inbox). The bot token stays in
notify.json, read by the router only. Everything here is pure enough to test with fakes."""
from __future__ import annotations

import json
import os
import threading
import time
from collections import deque
from pathlib import Path

STATE = Path(os.environ.get("LOCALAPPDATA") or os.environ.get("TEMP") or ".") / "Launcher" / "tgbridge.json"
PART = 3500                    # Telegram caps a message at 4096 chars; leave room for the header
OUTBOX_MAX = 300
PLAN_OPTS = ["Yes, and use auto mode", "Yes, manually approve edits"]
PERM_OPTS = ["Yes", "Yes, and don't ask again", "No"]


def split_text(text: str, n: int = PART) -> list:
    """Parts of at most n chars, cut at a line break when one is near the end."""
    out, rest = [], text.strip()
    while len(rest) > n:
        cut = rest.rfind("\n", n // 2, n)
        cut = cut if cut > 0 else n
        out.append(rest[:cut].rstrip())
        rest = rest[cut:].lstrip("\n")
    if rest:
        out.append(rest)
    return out


def last_reply(items: list) -> tuple:
    """(text, ts) of claude's answer to the latest prompt: every 'say' after the last 'user'."""
    says = []
    for it in reversed(items or []):
        if it.get("type") == "user":
            break
        if it.get("type") == "say" and it.get("text", "").strip():
            says.append(it)
    if not says:
        return "", ""
    says.reverse()
    return "\n\n".join(s["text"].strip() for s in says), str(says[-1].get("ts") or "")


def _option_keys(q: dict, n: int) -> list:
    """Keystroke chunks that pick option n, the same ones the message view sends (qaPick)."""
    if q.get("pv"):                # preview layout: a digit does nothing - walk to the row, then Enter
        return ["\x1b[A" * (len(q.get("opts") or []) + 1) + "\x1b[B" * (n - 1), "\r"]
    return [str(n)]


def ask_messages(key: str, question, wait) -> list:
    """Outbox items for what claude is asking right now (None/None = nothing)."""
    if question and "plan" in question:
        text = "📋 Claude เขียนแผนเสร็จแล้ว — ดำเนินการตามแผนไหม?\n\n" + (question.get("plan") or "")
        parts = split_text(text)
        msgs = [{"kind": "ask", "key": key, "text": p, "buttons": []} for p in parts]
        msgs[-1]["buttons"] = [{"label": "%d. %s" % (i + 1, l), "keys": [str(i + 1)]} for i, l in enumerate(PLAN_OPTS)]
        return msgs
    if question and question.get("ask"):
        qs = question["ask"]
        msgs = []
        for qi, q in enumerate(qs):
            head = "❓ " + ("[%s] " % q["h"] if q.get("h") else "") + q.get("q", "")
            if len(qs) > 1:
                head = "(%d/%d) " % (qi + 1, len(qs)) + head
            body = "\n".join("%d. %s%s" % (i + 1, o["l"], " — " + o["d"] if o.get("d") else "")
                             for i, o in enumerate(q.get("opts") or []))
            if q.get("multi"):
                msgs.append({"kind": "ask", "key": key, "buttons": [],
                             "text": head + "\n" + body + "\n\n(เลือกได้หลายข้อ — ตอบที่ Launcher)"})
                continue
            msgs.append({"kind": "ask", "key": key, "text": head + "\n" + body,
                         "buttons": [{"label": "%d. %s" % (i + 1, o["l"]), "keys": _option_keys(q, i + 1)}
                                     for i, o in enumerate(q.get("opts") or [])]})
        if len(qs) > 1:                # claude ends a multi-question dialog on a review page: 1 = Submit
            msgs.append({"kind": "ask", "key": key, "text": "ตอบครบทุกข้อแล้ว กดส่งคำตอบ (ตอบตามลำดับข้อ)",
                         "buttons": [{"label": "✅ ส่งคำตอบ", "keys": ["1"]}]})
        return msgs
    if wait:
        msg = wait.get("msg") or "Claude รอคำตอบ"
        if wait.get("kind") == "permission_prompt" or "permission" in msg.lower():
            return [{"kind": "ask", "key": key, "text": "🔐 " + msg,
                     "buttons": [{"label": "%d. %s" % (i + 1, l), "keys": [str(i + 1)]} for i, l in enumerate(PERM_OPTS)]}]
        return [{"kind": "ask", "key": key, "text": "⌨️ " + msg + "\n\n(ตอบที่ Launcher)", "buttons": []}]
    return []


class Bridge:
    """deps: transcript(sid) -> items, question(sid), wait(sid), sessions() -> [{id,key,alive}],
    write(sid, data). sleep is injectable so tests do not wait."""

    def __init__(self, transcript, question, wait, sessions, write, state_path: Path = None, sleep=time.sleep,
                 release=None):
        self.release = release                          # (sid, question id): let claude's own dialog open
        self.transcript, self.question, self.wait = transcript, question, wait
        self.sessions, self.write, self.sleep = sessions, write, sleep
        self.path = state_path or STATE
        st = self._load()
        self.on = set(st.get("on") or [])
        self.sent = dict(st.get("sent") or {})          # key -> ts of the last reply sent (survives restarts)
        self.turn = {}                                  # sid -> last turn state seen
        self.asked = {}                                 # sid -> signature of the question last sent
        self.items = deque(maxlen=OUTBOX_MAX)
        self.next_id = 1
        self.boot = "%d-%d" % (os.getpid(), int(time.time()))
        self.cond = threading.Condition()

    # ---- state
    def _load(self) -> dict:
        try:
            d = json.loads(self.path.read_text(encoding="utf-8"))
            return d if isinstance(d, dict) else {}
        except (OSError, ValueError):
            return {}

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"on": sorted(self.on), "sent": self.sent}, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, self.path)

    def toggle(self, key: str, on: bool) -> dict:
        if not key:
            return {"ok": False, "error": "no tab key"}
        with self.cond:
            if on:
                self.on.add(key)
            else:
                self.on.discard(key)
            self._save()
        self.put({"kind": "info", "key": key,
                  "text": "📨 เชื่อม Telegram กับ %s แล้ว — พิมพ์ในห้องนี้ = พิมพ์ใน tab" % key if on
                  else "🔕 ปิดการเชื่อม Telegram กับ %s แล้ว" % key})
        return {"ok": True, "on": sorted(self.on)}

    # ---- outbox (the router is the only reader)
    def put(self, item: dict) -> None:
        with self.cond:
            item = dict(item, id=self.next_id)
            self.next_id += 1
            self.items.append(item)
            self.cond.notify_all()

    def outbox(self, after: int, wait: float = 0, boot: str = "") -> dict:
        """Items with id > after. A router that knew an older Launcher process (boot differs) starts
        from 0 again - ids restart at 1 after a restart and would otherwise be skipped."""
        if boot != self.boot:
            after = 0
        end = time.time() + max(0.0, wait)
        with self.cond:
            while self.items and self.items[0]["id"] <= after:      # acked by the router
                self.items.popleft()
            while not self.items and time.time() < end:
                self.cond.wait(end - time.time())
            return {"ok": True, "boot": self.boot, "items": list(self.items)}

    # ---- called by webterm's sampler every 2 s for each alive tab
    def on_sample(self, sid: str, key: str, turn: str) -> None:
        if key not in self.on:
            self.turn.pop(sid, None)
            self.asked.pop(sid, None)
            return
        prev = self.turn.get(sid)
        self.turn[sid] = turn
        q, w = self.question(sid), self.wait(sid)
        if q and q.get("direct") and self.release:       # the phone answers with keys: it needs the dialog
            self.release(sid, q["id"])
            return
        sig = json.dumps([q, w], sort_keys=True, ensure_ascii=False) if (q or w) else ""
        if sig and sig != self.asked.get(sid):
            for m in ask_messages(key, q, w):
                self.put(m)
        self.asked[sid] = sig
        if prev == "run" and turn == "idle":
            text, ts = last_reply(self.transcript(sid))
            if text and ts != self.sent.get(key):
                for i, part in enumerate(split_text(text)):
                    self.put({"kind": "reply", "key": key, "text": part, "buttons": []})
                with self.cond:
                    self.sent[key] = ts
                    self._save()

    # ---- from Telegram
    def inbox(self, key: str, text: str = None, keys=None) -> dict:
        live = [s for s in self.sessions() if s.get("key") == key and s.get("alive")]
        if not live:
            return {"ok": False, "error": "tab %s ปิดอยู่ — เปิดใน Launcher ก่อน" % key}
        if key not in self.on:
            return {"ok": False, "error": "tab %s ไม่ได้เปิดการเชื่อม Telegram" % key}
        sid = live[0]["id"]
        if keys:
            for i, chunk in enumerate(keys):
                if i:
                    self.sleep(0.06)
                self.write(sid, str(chunk))
            return {"ok": True}
        text = (text or "").strip()
        if not text:
            return {"ok": False, "error": "ข้อความว่าง"}
        if self.question(sid) or self.wait(sid):
            return {"ok": False, "error": "มีคำถามค้างอยู่ — กดปุ่มตอบก่อน"}
        # the chat box's way: bracketed paste keeps newlines as text, Enter a moment later submits
        self.write(sid, "\x1b[200~" + text.replace("\n", "\r") + "\x1b[201~")
        self.sleep(0.06)
        self.write(sid, "\r")
        return {"ok": True}


_default = None
_default_lock = threading.Lock()


def default() -> Bridge:
    """The Launcher's bridge, wired to webterm (imported lazily: webterm imports this module)."""
    global _default
    with _default_lock:
        if _default is None:
            import webterm as W
            _default = Bridge(lambda sid: W._transcript(sid).get("items") or [],
                              W.open_question, W.open_wait, W.list_sessions, W.write,
                              release=lambda sid, qid: W.answer(sid, qid, {"term": True}))
        return _default
