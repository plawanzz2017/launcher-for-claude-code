'use strict';
// Web terminals for the Launcher's "web version" mode (backend: webterm.py).
// One xterm per server session; every session runs on its own, only one is shown at a time.
// All output comes through ONE event stream (browsers cap connections per host at ~6).

const WebTerm = (() => {
  const wrap = document.getElementById('termwrap');
  const col = document.getElementById('termcol');    // terminals live in the middle column
  const list = document.querySelector('main.list');
  const terms = new Map();        // id -> {info, term, fit, el, off, cols, rows, queue}
  let active = '';                // '' = program list
  let es = null;
  let retry = null;
  let onChange = () => {};
  let termFont = 15;              // + the page's A- / A+ step
  let last = null;                // tab set saved on the server, for the Restore button
  let checked = false;            // auto-restore asked once per page
  const ACTIVE_KEY = 'launcher.webterm.active';
  // the tab shown before a reload / restart, by project key (session ids change on restart)
  let want = '';
  try { want = localStorage.getItem(ACTIVE_KEY) || ''; } catch (e) { /* ignore */ }

  const cssVar = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  const theme = () => ({
    background: cssVar('--bg') || '#0a0b0a', foreground: cssVar('--text') || '#ecefec',
    cursor: cssVar('--green') || '#3ecf6a', selectionBackground: '#3a4a3f',
  });

  // claude paints for a black screen: on the light one xterm darkens what would be too pale to read
  const contrast = () => document.documentElement.dataset.theme === 'light' ? 4.5 : 1;

  // every request has a deadline: one POST that never answered held t.queue for good, so every
  // later key / prompt of that tab went nowhere until F5 (user, 2026-11-22 + 2026-12-04)
  function post(verb, body) {
    return fetch('/api/webterm/' + verb, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
      signal: AbortSignal.timeout(verb === 'input' || verb === 'resize' ? 8000 : 60000),
    }).then(r => { seen(); return r.json(); });
  }
  // ---- link health: the last moment the Launcher answered anything (request or stream event).
  // Silent for LINK_BAD -> a red banner in the message view, never a page that looks alive
  // while nothing moves (user, 2026-12-04)
  const LINK_BAD = 15000;
  let okAt = Date.now(), linkDown = false;
  function seen() { okAt = Date.now(); }

  // Windows' console gives every Thai vowel / tone mark a cell of its own, xterm gives it none: rows of Thai text
  // then end elsewhere, everything after them lands on the wrong row, and the tick of a taken answer was painted
  // under the old strip and never seen (app-a, 2026-12-30). Same for a letter cut in two where one read ends:
  // it arrives as 2-3 U+FFFD in place of one letter. A cell is (state << 3) | (width << 1) | join, as xterm packs it
  function consoleWidth(term) {
    const u = term._core.unicodeService, base = u._activeProvider, CUT = 0xfffd;
    const thai = c => c >= 0x0e31 && c <= 0x0e4e && base.wcwidth(c) === 0;
    term.unicode.register({
      version: 'console',
      wcwidth: c => thai(c) ? 1 : base.wcwidth(c),
      charProperties: (c, prev) => c === CUT ? (CUT << 3) | (1 << 1) | (prev >> 3 === CUT ? 1 : 0)
        : thai(c) ? 1 << 1 : base.charProperties(c, prev >> 3 === CUT ? 0 : prev),
    });
    term.unicode.activeVersion = 'console';
  }

  function make(info) {
    const el = document.createElement('div');
    el.className = 'term';
    el.hidden = true;
    col.appendChild(el);
    const term = new Terminal({
      fontFamily: '"Cascadia Mono", Consolas, "Courier New", monospace', fontSize: termFont,
      cursorBlink: true, scrollback: 10000, allowProposedApi: true, theme: theme(), minimumContrastRatio: contrast(),
    });
    const fit = new FitAddon.FitAddon();
    term.loadAddon(fit);
    try { term.loadAddon(new Unicode11Addon.Unicode11Addon()); term.unicode.activeVersion = '11'; consoleWidth(term); } catch (e) { diag('width-fail', String(e)); }
    term.open(el);
    const t = { info, term, fit, el, off: 0, cols: 0, rows: 0, queue: Promise.resolve(), keys: '' };
    // keystrokes go out in order, batched per tick. Own field: t.pend is the chat's pending-bubble
    // array - sharing it left the batch truthy forever after a chat prompt, so no key was sent again
    term.onData(d => {
      if (!t.keys) setTimeout(() => {
        const data = t.keys; t.keys = '';
        t.queue = t.queue.then(() => post('input', { id: info.id, data })).catch(() => {});
      }, 0);
      t.keys += d;
    });
    // Ctrl+C with a selection = copy (without one it stays ^C for claude/pwsh)
    term.attachCustomKeyEventHandler(e => {
      if (e.type === 'keydown' && e.ctrlKey && !e.shiftKey && e.key === 'c' && term.hasSelection()) {
        navigator.clipboard.writeText(term.getSelection()).catch(() => {});
        term.clearSelection();
        return false;
      }
      return true;
    });
    // select with the mouse = copied when the button is released (selection stays visible)
    el.addEventListener('mouseup', () => setTimeout(() => {
      if (!term.hasSelection()) return;
      const sel = term.getSelection();
      if (!sel) return;
      navigator.clipboard.writeText(sel).then(
        () => status('คัดลอกแล้ว ' + sel.length + ' ตัวอักษร', 'ok'),
        () => status('คัดลอกไม่ได้ (browser ไม่อนุญาต clipboard)', 'err'));
    }, 0));
    // clean message view over the terminal (default); the xterm keeps its size underneath
    const chat = document.createElement('div');
    chat.className = 'chat';
    chat.hidden = true;
    // claude's question lies over the Flow page, wide enough to read (user, 2026-12-28); same buttons as in the chat
    const over = document.createElement('div');
    over.className = 'chat askover';
    over.hidden = true;
    document.getElementById('webBody').appendChild(over);
    for (const c of [chat, over]) c.addEventListener('mouseup', () => setTimeout(() => {
      const sel = String(window.getSelection() || '');
      t.selAt = Date.now();
      if (sel) navigator.clipboard.writeText(sel).then(() => status('คัดลอกแล้ว ' + sel.length + ' ตัวอักษร', 'ok'), () => {});
    }, 0));
    // right-click = paste into the input box (pasteClip); inside a question's note field the
    // browser's own menu stays
    const onCtx = e => {
      if (e.target.closest && e.target.closest('textarea, input')) return;
      e.preventDefault();
      pasteClip();
    };
    el.addEventListener('contextmenu', onCtx);
    for (const c of [chat, over]) c.addEventListener('contextmenu', onCtx);
    for (const c of [chat, over]) c.addEventListener('input', e => {
      const n = e.target.closest('.c-qnote');
      if (n && n.classList.contains('c-sayans') && t.say) {
        t.noteAt = Date.now();
        t.say.note[+n.dataset.qi] = n.value;
        n.style.height = 'auto'; n.style.height = n.scrollHeight + 'px';
        return;
      }
      if (!n || !t.qaItem) return;
      t.noteAt = Date.now();
      qaState(t, t.qaItem).note[+n.dataset.qi] = n.value;
      n.style.height = 'auto'; n.style.height = n.scrollHeight + 'px';
    });
    for (const c of [chat, over]) c.addEventListener('click', e => {
      if (e.target.closest('.c-ovtog')) {         // see the Flow behind / bring the question back over it
        t.overOff = t.overOff ? '' : t.overId;
        renderChat(t, true); box.focus();
        return;
      }
      const so = e.target.closest('.c-sayo, .c-saymb');
      if (so && t.say) {                          // a choice, or the one / several switch
        const qi = +so.dataset.qi;
        if (so.dataset.m) { t.say.many[qi] = so.dataset.m === '1'; if (!t.say.many[qi] && t.say.got[qi].size > 1) t.say.got[qi].clear(); }
        else sayPick(t.say, qi, +so.dataset.n);
        renderChat(t, true);
        return;
      }
      if (e.target.closest('.c-sayx') && t.say) {
        sayDrop(t.say.id);
        renderChat(t, true); box.focus();
        status('ปิดคำถามแล้ว ไม่ได้ส่งอะไรให้ Claude', 'ok');
        return;
      }
      const sq = e.target.closest('.c-sayb');
      if (sq) {                                   // claude's question written as plain text, or left behind by a closed claude
        const text = t.say ? sayText(t.say) : '', why = blocked(t.info.id);
        if (!text) { status(t.say && t.say.s.ask.length > 1 ? 'เลือกหรือพิมพ์คำตอบให้ครบทุกข้อก่อน' : 'เลือกคำตอบ หรือพิมพ์คำตอบก่อน', 'err'); return; }
        if (why) { status('❌ ยังไม่ได้ส่ง: ' + why, 'err'); return; }
        deliver(t, text); status('ส่งคำตอบแล้ว', 'ok'); box.focus();
        return;
      }
      if (t.qaItem && t.qaItem.direct && dClick(t, e)) return;
      const qs = e.target.closest('.c-qsend');
      if (qs) { qaReady(t, () => qaSubmit(t, qs.dataset.a)); box.focus(); return; }
      if (e.target.closest('.c-repx')) {
        post('repair', { project: t.info.key, clear: true }).catch(() => {});
        t.repair = null;
        status('ปิดสถานะซ่อมแล้ว', 'ok');
        renderChat(t, true);
        return;
      }
      const qo = e.target.closest('.c-qownb');
      if (qo) { qaReady(t, () => qaNoteAnswer(t, +qo.dataset.qi)); return; }
      const qn = e.target.closest('.c-qnext');
      if (qn) { qaReady(t, () => qaNext(t, +qn.dataset.qi)); box.focus(); return; }
      const px = e.target.closest('.c-pendx');
      if (px) { (t.pend || []).splice(+px.dataset.i, 1); pendSave(t); renderChat(t, true); return; }
      if (e.target.closest('.c-reload')) { location.reload(); return; }
      const ky = e.target.closest('.c-key');
      if (ky) { const k = TERM_KEYS[+ky.dataset.key]; if (k) { send(t, k[1]); status('ส่งปุ่ม ' + k[0], 'ok'); } box.focus(); return; }
      if (e.target.closest('.c-nocl')) {        // claude is not running: start it in this tab's shell
        t.pend = []; pendSave(t);
        send(t, 'claude' + String.fromCharCode(13));   // + Enter
        status('สั่ง claude แล้ว — รอสักครู่', 'ok');
        box.focus();
        return;
      }
      const o = e.target.closest('.c-opt');
      if (o && o.dataset.qi !== undefined) { qaReady(t, () => qaPick(t, +o.dataset.qi, +o.dataset.n)); box.focus(); return; }
      if (o && o.dataset.l !== undefined) { menuPick(t, o.dataset.l); box.focus(); return; }
      if (o) { send(t, o.dataset.n); status('เลือกข้อ ' + o.dataset.n, 'ok'); box.focus(); return; }
      const pl = e.target.closest('.c-plan > summary');
      if (pl) { e.preventDefault(); const k = pl.parentNode.dataset.k; open1.has(k) ? open1.delete(k) : open1.add(k); renderChat(t, true); return; }
      const r = e.target.closest('.c-res');
      if (r && !String(window.getSelection() || '')) { const k = r.dataset.k; open1.has(k) ? open1.delete(k) : open1.add(k); renderChat(t, true); }
    });
    // follow the newest message until the reader scrolls up. A once-only "was at the end" check lost
    // the bottom when the transcript or a width change grew the page after the jump: the tab opened
    // on a message from an hour ago and looked hung (user, 2026-11-20)
    // Only a scroll above where the page itself last put it counts as the reader leaving the end:
    // a late scroll event after the box shrank must not unpin it.
    t.stick = true;
    t.autoTop = 0;
    chat.addEventListener('scroll', () => {
      if (chat.hidden || !chat.clientHeight) return;
      if (chat.scrollHeight - chat.scrollTop - chat.clientHeight < 40) t.stick = true;
      else if (chat.scrollTop < t.autoTop - 2) t.stick = false;
    });
    col.appendChild(chat);
    t.chat = chat;
    t.over = over;
    t.dirty = true;
    t.pend = pendLoad(info.key);                    // bubbles sent before an F5 / Launcher restart
    terms.set(info.id, t);
    return t;
  }

  // ---- message view: read claude's screen + scrollback off the xterm buffer, keep only what a
  // person needs (your prompts, claude's replies, one line per tool call, open questions, busy)
  const VIEW_KEY = 'launcher.webterm.view';
  let view = 'chat';
  try { view = localStorage.getItem(VIEW_KEY) || 'chat'; } catch (e) { /* ignore */ }
  const open1 = new Set();                         // tool results the user expanded
  function bufLines(t) {
    const b = t.term.buffer.active, out = [];
    for (let y = 0; y < b.length; y++) {
      const l = b.getLine(y);
      if (!l) continue;
      const s = l.translateToString(true);
      // a menu row padded with spaces to the full width marks the next row as wrapped: two choices
      // became one button (claude 2.1.358, 2026-12-25). Wrapped text does not end in a run of spaces
      if (l.isWrapped && out.length && !/\s{3}$/.test(out[out.length - 1])) out[out.length - 1] += s; else out.push(s);
    }
    while (out.length && !out[out.length - 1].trim()) out.pop();
    return out;
  }
  const C_RULE = /^[─━═]{20,}/;                    // claude's input-box rules: full width, column 0 (the input row may wrap onto it)
  const C_HEAD = /^\s+[─━═]{6,}\s*$/;              // an underline inside a reply = heading above it
  const C_DOT = /^[●⏺]\s?(.*)$/;
  const C_USER = /^[>❯]\s(.*)$/;
  const C_RES = /^\s*⎿\s*(.*)$/;
  const C_BOX = /^\s*[╭╰│┌└╯╮]/;
  const C_DONE = /^[✻✶✳✢✽*·]\s+\S+(?: for \d|…)/;    // "✻ Cogitated for 3m" / spinner
  const C_TOOL = /^[A-Z][\w-]*(?:\s[\w-]+)?\(|\(ctrl\+o to expand\)|^(?:Read|Searched|Listed|Wrote|Updated|Ran|Fetched)\b.*\d/;
  const C_ASK = /❯\s*\d+\.|^\s*\d+\.\s+(?:Yes|No)\b|Do you want|Would you like|[Ee]sc to cancel|[Ee]nter to confirm/;
  // claude 2.1.358 writes its footers in lower case and dropped the "Ready to submit" line (2026-12-25)
  const C_DLG = /[Ee]nter to select|[Ee]sc to cancel|Ready to submit your answers/;
  const C_REVIEW = /Ready to submit your answers|[❯>]\s*1\.\s+Submit answers/;
  // any claude menu: its key help is the last thing on the screen ("enter to confirm · esc to cancel",
  // "esc to close", "esc to go back"...), where the input box and the mode line are otherwise. Checked on every
  // menu of claude 2.1.358 (2026-12-25, tests/fixtures/menus). A narrow screen wraps it: last 3 rows joined
  const C_FOOT = /\besc to (?:cancel|close|go back|exit|dismiss)\b|\benter to (?:confirm|select|save|view|continue)\b/i;
  function menuFoot(lines) {
    const last = lines.filter(s => s.trim()).slice(-3);
    return !last.some(s => C_RULE.test(s)) && C_FOOT.test(last.map(s => s.trim()).join(' '));
  }
  // a box claude opens by itself ABOVE its input box, which stays on the screen ("Teach auto mode about your
  // environment?" after the first turn in auto mode, 2026-12-31): the keys go to the box, so a prompt typed
  // then was lost and Enter picked "Yes". -> [first, last + 1] row of the box, or null. Its frame = a full-width
  // rule above, the key help as the last row on top of the input box, and one choice with the cursor on it
  function boxAbove(lines, rules) {
    if (rules.length < 3) return null;
    const top = rules[rules.length - 3], end = rules[rules.length - 2];
    if (!/^[❯>](?:\s|$)/.test(lines[end + 1] || '')) return null;
    const box = lines.slice(top + 1, end).filter(x => x.trim());
    if (box.length < 3 || box.some(x => /^\S/.test(x)) || !box.some(x => /^\s+❯\s+\S/.test(x))) return null;
    return C_FOOT.test(box.slice(-2).map(x => x.trim()).join(' ')) ? [top, end] : null;
  }
  // choices without numbers ("❯ No, exit" / "  Yes, I trust this folder"): the rows level with the one the
  // cursor is on. Only when Enter picks and the cursor is unmistakable; -> { cur, items: [{ row, l }] } or null
  function menuOpts(ask) {
    if (!ask || ask.some(s => /^\s*[❯>]?\s*\d+\.\s/.test(s))) return null;
    if (!/\benter to (?:confirm|select|view|continue)\b|\bthen Enter\b/i.test(ask.slice(-7).map(s => s.trim()).join(' '))) return null;
    const at = ask.map((s, i) => /^\s*❯\s+\S/.test(s) ? i : -1).filter(i => i >= 0);
    if (at.length !== 1) return null;
    const col = /^\s*❯\s+/.exec(ask[at[0]])[0].length;
    const items = [];
    ask.forEach((s, i) => {
      if (i !== at[0] && (s.search(/\S/) !== col || /^\s*[↑↓]\s*\d+ more/.test(s) || C_FOOT.test(s))) return;
      items.push({ row: i, l: s.slice(col).trim() });
    });
    if (items.length < 2 || new Set(items.map(o => o.l)).size !== items.length) return null;
    return { cur: items.findIndex(o => o.row === at[0]), items };
  }
  function parseChat(lines) {
    // the live bottom (input box, footer, or a question replacing the box) sits after the
    // second-to-last full-width rule near the end
    const rules = [];
    for (let i = Math.max(0, lines.length - 40); i < lines.length; i++) if (C_RULE.test(lines[i])) rules.push(i);
    const above = boxAbove(lines, rules), foot = !!above || menuFoot(lines);
    const cut = above ? above[0] : foot ? (rules.length ? rules[rules.length - 1] : Math.max(0, lines.length - 20)) : rules.length >= 2 ? rules[rules.length - 2] : rules.length ? rules[0] : lines.length;
    const bottom = lines.slice(cut, above ? above[1] : lines.length).filter(s => s.trim() && !C_RULE.test(s));
    const blocks = [];
    let cur = null, busy = '';
    const push = (type, text) => { cur = { type, lines: [text], res: null }; blocks.push(cur); };
    let marked = false;
    for (let i = 0; i < cut; i++) {
      const s = lines[i];
      if (!s.trim()) { if (cur && !cur.res) cur.lines.push(''); continue; }
      if (BUSY_RE.test(s.trim()) && i > cut - 12) { busy = s.trim(); continue; }
      if (C_DONE.test(s) || C_RULE.test(s)) { cur = null; continue; }
      let m;
      if ((m = C_USER.exec(s))) { push('user', m[1]); marked = true; continue; }
      if ((m = C_DOT.exec(s))) { push(C_TOOL.test(m[1]) ? 'tool' : 'say', m[1]); marked = true; continue; }
      if ((m = C_RES.exec(s))) {
        if (/^Tip:/.test(m[1])) continue;
        if (cur) { cur.res = cur.res || []; cur.res.push(m[1]); }
        continue;
      }
      if (C_BOX.test(s) && !(cur && /^\s/.test(s) && !/^\s*[╭╰│]/.test(s))) { cur = null; continue; }
      if (C_HEAD.test(s)) { if (cur && cur.lines.length) cur.lines[cur.lines.length - 1] = '\u0001' + cur.lines[cur.lines.length - 1]; continue; }
      if (/^\s{12,}\S/.test(s) && i > cut - 4) continue;     // right-aligned hints above the box ("◐ medium · /effort")
      if (/^\s/.test(s)) {
        if (!cur) push('say', s.replace(/^\s{1,2}/, ''));     // a reply whose ● line scrolled off
        else if (cur.res) cur.res.push(s.replace(/^\s{1,5}/, ''));
        else cur.lines.push(s.replace(/^\s{1,2}/, ''));
        continue;
      }
      push('sys', s);
    }
    for (const b of blocks) while (b.lines.length && !b.lines[b.lines.length - 1].trim()) b.lines.pop();
    // a restore / resize can print the same block twice in a row
    const out = [];
    for (const b of blocks) {
      const p = out[out.length - 1], k = b.type + '\u0000' + b.lines.join('\n');
      if (p && p.k === k) continue;
      b.k = k; out.push(b);
    }
    // a spinner still running in the bottom region = claude is working, not asking: claude's
    // dialogs replace the spinner. Without this a redraw remnant matching C_ASK below the
    // spinner kept app-n pink and showed screen junk as a question (2026-11-18)
    const spin = !foot && bottom.find(s => BUSY_RE.test(s.trim()));
    if (spin && !busy) busy = spin.trim();
    const ask = foot || (!spin && bottom.some(s => C_ASK.test(s))) ? bottom.map(s => s.replace(/\s+$/, '')) : null;
    // a question dialog's footer, whatever the rules above it did (a tall dialog scrolls its top off)
    const dialog = foot || lines.slice(-12).some(s => C_DLG.test(s));
    const review = lines.slice(-15).some(s => C_REVIEW.test(s));
    return { blocks: marked ? out.filter(b => b.type !== 'sys') : out, busy, ask, dialog, review, marked, foot };
  }
  const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  function paint(line) {
    if (line.startsWith('\u0001')) return '<span class="c-h">' + esc(line.slice(1).replace(/\*\*/g, '')) + '</span>';
    let h = esc(line);
    h = h.replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>')
      .replace(/`([^`]+)`/g, '<span class="c-code">$1</span>')
      .replace(/((?:[A-Za-z]:)?[\w.\-\\/]+\.(?:py|js|ts|tsx|ps1|md|json|html|css|yml|xlsx|log|txt)(?::\d+)?)/g, '<span class="c-path">$1</span>')
      .replace(/(https?:\/\/[^\s<]+)/g, '<span class="c-url">$1</span>');
    const cls = /❌|\b(?:error|failed|fail)\b|ผิดพลาด|ล้มเหลว/i.test(line) ? ' c-bad'
      : /⚠️|\bwarn/i.test(line) ? ' c-warn'
      : /✅|\bpass(?:ed)?\b|สำเร็จ|เสร็จ/i.test(line) ? ' c-ok'
      : /^\s*(?:Step \d|🗺️|🔵|📋)/.test(line) ? ' c-h' : '';
    return cls ? '<span class="' + cls.trim() + '">' + h + '</span>' : h;
  }
  // ---- AskUserQuestion answered from the message view. Keys checked on a live claude TUI
  // (2026-11-15): digit = pick (single-select then moves to the next question), digit = toggle
  // (multi-select), → / ← = next / previous question, "Type something" = digit, text, Enter.
  // The last step is claude's "Ready to submit your answers?" menu, shown by the screen panel.
  // claude can ask several times in one message: it shows the calls one after the other, oldest first,
  // while the hook's file held the newest. The panel showed set 2 with set 1 on claude's screen: every
  // click answered the wrong set and "ส่งคำตอบ" never went out (app-a, 2026-12-29)
  function openAsks(t) {                           // unanswered calls at the end of the transcript, oldest first
    const out = [];
    for (let i = (t.tx || []).length - 1; i >= 0; i--) {
      const it = t.tx[i];
      if (it.type === 'user') break;
      if (it.type !== 'tool') continue;
      if (!it.ask || !it.ask.length || it.res) break;
      out.unshift(it);
    }
    return out;
  }
  const shownAsk = (t, list) => (list.length > 1 && list.find(q => askStrip(t, q))) || list[0] || null;
  function pendingAsk(t) {
    if (!t.info.alive) return null;
    const list = openAsks(t), a = t.askHook;
    if (a && a.direct) return a;
    if (a && !list.some(q => q.id === a.id)) return a;   // claude may write the call to the transcript only once answered
    return shownAsk(t, list);
  }
  // the hook's question without the screen's word for it: the xterm copy can garble the dialog
  // footer (Thai width / redraw diffs left only "────to cancel", 2026-11-16) and the panel never
  // showed. Trusted only while the transcript has that call with no result and nothing after it,
  // so a cancelled or killed claude (no PostToolUse, .ask left behind) does not keep it up.
  function hookAsk(t) {
    const a = t.askHook;
    if (a && a.direct && t.info.alive) return a;
    if (!a || !t.info.alive || !t.tx) return null;
    const list = openAsks(t);
    if (list.some(q => q.id === a.id)) return shownAsk(t, list);
    for (let i = t.tx.length - 1; i >= 0; i--) {
      const it = t.tx[i];
      // a server older than cb99a45+1 sends no id on non-AskUserQuestion tools: match a plan by name
      if (it.type === 'tool' && (it.id === a.id || (!it.id && a.plan !== undefined && it.name === 'ExitPlanMode'))) return it.res ? null : a;
      if (it.type === 'user' || it.type === 'tool') return null;
    }
    return null;
  }
  // ExitPlanMode's approve menu ("Would you like to proceed?") as a one-question ask. Option
  // labels come from the screen when they can be read (they differ by permission mode), else
  // claude's auto-mode menu. "Tell Claude what to change" is a text row: its digit, the text, Enter.
  const PLAN_TELL = /Tell Claude what to change/i;
  const PLAN_DEF = ['Yes, and use auto mode', 'Yes, manually approve edits', 'Tell Claude what to change'];
  function planQa(t, a, lines) {
    let from = -1;
    for (let i = Math.max(0, lines.length - 40); i < lines.length; i++) if (/Would you like to proceed|Ready to code\?/.test(lines[i])) from = i;
    const got = [];
    if (from >= 0) for (const s of lines.slice(from + 1)) {
      const m = /^\s*(?:[❯>›]\s*)?(\d)\.\s+(.+?)\s*$/.exec(s);
      if (m && +m[1] === got.length + 1) got.push(m[2]);
    }
    const labels = got.length >= 2 && /^Yes\b/.test(got[0]) ? got : PLAN_DEF;
    const ti = labels.findIndex(l => PLAN_TELL.test(l));
    const opts = (ti === labels.length - 1 ? labels.slice(0, ti) : labels).map(l => ({ l, d: '' }));
    return { id: a.id, plan: a.plan, textN: ti === labels.length - 1 ? ti + 1 : 0,
      ask: [{ q: 'Claude เขียนแผนเสร็จแล้ว — ดำเนินการตามแผนไหม?', h: 'อนุมัติแผน', multi: false, opts }] };
  }
  function qaState(t, qa) {
    if (!t.qa || t.qa.id !== qa.id) t.qa = { id: qa.id, step: 0, picked: {}, note: {}, noteSent: {} };
    return t.qa;
  }
  const flat = s => s.replace(/\s*\n\s*/g, ' ').trim();
  // every question's 💬 note (user, 2026-11-17). claude's dialogs carry no separate note, so it
  // rides the free-text row: single-select = "Type something" with "<choice> — <note>";
  // multi-select = one extra "Type something" entry before moving on; plan = the feedback row
  // approved with shift+tab ("shift+tab to approve with this feedback").
  // Keys checked on claude v2.1.327 (2026-11-18). Single-select: the row's digit, the text, Enter.
  // Multi-select is different: a digit only toggles (the cursor stays on row 1), the cursor sitting
  // on the "Type something" row turns every key into text (digits and → too: the "1 1 1" a stuck
  // ส่งคำตอบ left in the box), typing there ticks the row by itself and Enter UN-ticks it. So:
  // Down x opts onto the row, ctrl+e + the text (appended to any text already there), Up x opts back to
  // row 1, where →/← move between questions again.
  function qaOwn(t, s, qi, q, text) {
    qaGoto(t, s, qi);
    const n = q.opts.length;
    if (!q.multi) {
      send(t, String(n + 1));
      send(t, flat(text));
      send(t, '\r');
      return;
    }
    const had = (s.picked[qi] || new Set()).has(n + 1);
    for (let i = 0; i < n; i++) send(t, '\x1b[B');
    if (had) send(t, '\x05');                      // ctrl+e: the caret comes back at 0, append instead
    send(t, (had ? ' · ' : '') + flat(text));
    for (let i = 0; i < n; i++) send(t, '\x1b[A');
  }
  function qaGoto(t, s, qi) {                     // move claude's dialog to question qi
    // a question with previews ignores ← / →: it switches on Tab (back: shift+Tab)
    const qa = t.qaItem;
    while (s.step !== qi) {
      const fwd = qi > s.step, cur = qa && qa.ask[s.step];
      send(t, cur && cur.pv ? (fwd ? '\t' : '\x1b[Z') : (fwd ? '\x1b[C' : '\x1b[D'));
      s.step += fwd ? 1 : -1;
    }
    qaTouched(t, s);
  }
  // the panel's own idea of the dialog is checked against claude's screen (askStrip), but not
  // right after a key was sent: the screen needs a moment to catch up
  const QA_SETTLE = 1500;
  function qaTouched(t, s) {
    s.at = Date.now();
    setTimeout(() => { t.dirty = true; }, QA_SETTLE + 100);
  }
  // claude's tab strip above a multi-question dialog: "←  ☒ ขอบเขต  ☐ รูปแบบ  ☐ เริ่มยังไง  ✓ Submit  →"
  // ☒ = answered, the highlighted tab = where claude is now. -> { done: [bool], step } or null
  // when it cannot be read (no strip, a header cut short). The panel once showed "ตอบครบแล้ว"
  // while claude still sat on question 2 (2026-11-21).
  // claude 2.1.358: "Ask  ขอบเขต ✔   รูปแบบ   Submit" - the tick comes after the name, no arrows, and a
  // narrow screen wraps the strip over several rows, even inside a name: compared without spaces
  function askStrip(t, qa) {
    if (!t.term || qa.ask.length < 2) return null;
    const b = t.term.buffer.active, bottom = b.baseY + t.term.rows - 1;
    const rowText = y => { const l = y >= 0 && b.getLine(y); return l ? l.translateToString(true) : ''; };
    for (let y = bottom; y >= Math.max(0, bottom - 60); y--) {
      const raw = rowText(y);
      if (!raw.includes('Submit')) continue;
      const old = raw.includes('←');
      let top = y;
      if (!old) {
        while (top > y - 5 && !/^[\s─]*Ask\s/.test(rowText(top))) top--;
        if (top <= y - 5) continue;
      }
      let text = '';
      const hl = [];
      for (let r = top; r <= y; r++) {
        const line = b.getLine(r);
        for (let x = 0; line && x < line.length; x++) {
          const c = line.getCell(x);
          if (!c || !c.getWidth()) continue;
          const ch = c.getChars().replace(/\s/g, '');
          const on = !!(c.isInverse() || !c.isBgDefault());
          for (let k = 0; k < ch.length; k++) hl.push(on);
          text += ch;
        }
      }
      const at = [];
      let from = text.indexOf(old ? '←' : 'Ask') + (old ? 1 : 3), step = -1;
      const first = from;
      for (const q of qa.ask) {
        const h = (q.h || '').replace(/\s/g, ''), pos = h ? text.indexOf(h, from) : -1;
        if (pos < 0) return null;
        if (hl[pos]) step = at.length;
        from = pos + h.length;
        at.push([pos, from]);
      }
      const sub = text.indexOf('Submit', from);
      if (sub < 0) return null;
      if (hl[sub]) step = qa.ask.length;
      // the tick is "✔" or "√" depending on the console (app-a, 2026-12-28: every taken answer was called
      // lost), so any sign between two names counts
      const done = at.map(([pos, end], i) => old ? /[☒✔■]/.test(text.slice(i ? at[i - 1][1] : first, pos))
        : /[^\p{L}\p{N}\p{M}\s☐□]/u.test(text.slice(end, i + 1 < at.length ? at[i + 1][0] : sub)));
      return { done, step };
    }
    return null;
  }
  // may an answer key be sent now? (app-b, 2026-12-27) rows = claude's screen, bottom first
  //  'gone'    claude took the answer and works on, but its PostToolUse hooks still run (2 min on a busy PC),
  //            so the question looks open: keys pressed now land in claude's own input box ("> 1111")
  //  'blocked' claude 2.1.358 ignores the choices while its input box holds text ("Send or clear your message
  //            to answer"), and for a moment after it was cleared ("You can answer in a moment")
  function qaGate(rows) {
    const all = rows.join('\n');
    if (/Send or clear your|You can answer in a/i.test(all)) return 'blocked';
    if (/Type something|enter to select|Ready to submit|Submit answers|Would you like to proceed/i.test(all)) return 'open';
    return rows.slice(0, 14).some(r => BUSY_RE.test(r)) ? 'gone' : 'open';
  }
  function inputRow(rows) {                        // text in claude's input box: "> 1111" between its two rules
    const i = rows.findIndex(r => /^[>❯](\s|$)/.test(r) && !/^[>❯]\s*\d+\.\s/.test(r));
    return i < 0 ? '' : rows[i].slice(1).trim();
  }
  // answer clicks run one at a time: the next waits until claude's screen shows the last one was taken.
  // Digits sent close together reach a busy claude as one key and are ignored (app-b, 2026-12-27)
  function qaReady(t, go) {
    const id = t.qaItem && t.qaItem.id;
    if (t.qaN) status('รอ Claude จำข้อก่อนหน้าก่อน…', 'busy');
    t.qaN = (t.qaN || 0) + 1;
    t.qaJobs = (t.qaJobs || Promise.resolve()).then(() => {
      if (!t.qaItem || t.qaItem.id !== id) return;
      return new Promise(done => qaOpen(t, go, done));
    }).catch(e => { t.qaWait = false; diag('ask-error', t.info.key + ': ' + e); }).then(() => { t.qaN--; t.dirty = true; });
    return t.qaJobs;
  }
  // a picked single-select answer must get its tick on claude's strip; never sent twice by itself: a late
  // first digit would make the second one answer the next question. No strip to read (one question, preview) = nothing to check
  function qaTicked(t, qi, done) {
    const qa = t.qaItem;
    let n = 0;
    const look = () => {
      if (t.qaItem !== qa && (!t.qaItem || t.qaItem.id !== qa.id)) { done(); return; }
      const st = askStrip(t, qa);
      if (!st || st.done[qi]) { done(); return; }
      if (++n >= 80) {
        const s = qaState(t, qa);
        delete s.picked[qi]; if (st.step >= 0) s.step = st.step;
        diag('ask-untaken', t.info.key + ': ' + (qi + 1));
        status('❌ Claude ไม่ได้จำคำตอบข้อ ' + (qi + 1) + ' — กดข้อนี้อีกครั้ง', 'err');
        renderChat(t, true); done(); return;
      }
      setTimeout(look, 250);
    };
    setTimeout(look, 250);
  }
  // claude's cursor on the "Type something" row turns answer digits into text ("4. 111", app-a 2026-12-29)
  function qaOnText(rows, qa, step) {
    const q = qa.plan === undefined && qa.ask[step];
    // the cursor row may start in the middle of a row on a narrow screen
    const at = rows.flatMap(r => [...r.matchAll(/(?:^|\s)[>❯›]\s*(\d+)\.\s/g)].map(m => +m[1]));
    return !!q && at.length > 0 && at.every(n => n === q.opts.length + 1);
  }
  // is this question set the one on claude's screen? An answer key goes out only then: a key for another
  // set is taken as an answer to the wrong question (user, 2026-12-29)
  function qaSeen(t, qa, rows) {
    if (qa.plan !== undefined || askStrip(t, qa)) return true;
    const all = rows.slice().reverse().join('').replace(/\s/g, ''), flat1 = x => (x || '').replace(/\s/g, '');
    if (qa.ask.length > 1) return qaReview(rows) !== '' && qa.ask.every(q => all.includes(flat1(q.h)));
    const q = qa.ask[0], hit = q.opts.filter(o => all.includes(flat1(o.l).slice(0, 14))).length;
    return hit * 2 >= q.opts.length;               // one question has no strip: at least half of its choices
  }
  function qaOpen(t, go0, done) {
    let tries = 0;
    const run = () => { t.qaDone = null; go0(); const w = t.qaDone; t.qaDone = null; if (w) w(done); else done(); };
    const go = () => {
      const qa = t.qaItem;
      if (qa && !qaSeen(t, qa, screenRows(t, t.term.rows))) {
        if (!t.info.alive || ++tries > 12) {         // 3 s: a redraw is over by then
          diag('ask-locked', t.info.key + ': ' + qa.ask.map(q => q.h).join(' / ').slice(0, 150));
          setView('term');
          status('⚠️ แผงคำถามไม่ตรงกับจอของ Claude จึงยังไม่ส่งอะไร — ตอบในหน้า Terminal นี้ได้เลย', 'err');
          done(); return;
        }
        status('กำลังตรวจว่าตรงกับจอของ Claude…', 'busy');
        setTimeout(() => { if (t.qaItem && t.qaItem.id === qa.id) go(); else done(); }, 250);
        return;
      }
      const st = qa && askStrip(t, qa), step = st && st.step >= 0 ? st.step : qa ? qaState(t, qa).step : 0;
      if (!qa || !qaOnText(screenRows(t, t.term.rows), qa, step)) { run(); return; }
      if (!qa.ask[step].multi) send(t, '\x15');     // ctrl+u; a multi-select row may hold your own words
      send(t, '\x1b[A');                           // up, off the text row (checked on claude, 2026-12-29)
      setTimeout(() => { if (t.qaItem && t.qaItem.id === qa.id) run(); else done(); }, 500);
    };
    const rows = () => screenRows(t, t.term.rows), id = t.qaItem.id;
    const g = qaGate(rows());
    if (g === 'open') { go(); return; }
    if (g === 'gone') { status('✔ Claude รับคำตอบแล้ว กำลังทำต่อ — ไม่ต้องกดซ้ำ', 'ok'); done(); return; }
    const kept = inputRow(rows());
    if (kept && !/^[\d\s]+$/.test(kept) && !box.value) { box.value = kept; grow(); }   // your own words come back to this box
    status('กำลังล้างช่องพิมพ์ของ Claude ก่อนส่งคำตอบ…', 'busy');
    t.qaWait = true;
    let n = 0;
    const step = () => {
      const all = rows(), now = qaGate(all);
      if (!t.info.alive || !t.qaItem || t.qaItem.id !== id) { t.qaWait = false; done(); return; }
      if (now !== 'blocked') { t.qaWait = false; if (now === 'open') go(); else done(); return; }
      if (n >= 40) {
        t.qaWait = false;
        diag('ask-blocked', t.info.key);
        status('❌ ช่องพิมพ์ของ Claude ยังมีข้อความค้าง — เปิดหน้า Terminal แล้วกด Ctrl+U', 'err');
        done(); return;
      }
      if (n % 5 === 0 && /Send or clear your/i.test(all.join('\n'))) send(t, '\x15');     // ctrl+u: one line each time
      n++;
      setTimeout(step, 250);
    };
    step();
  }
  // ---- a direct question (askHook.direct): webterm_ask_hook.py holds it and hands claude the answers, so there
  // is no dialog, no key and no screen to read. Clicks change the panel only; the send button sends all at once
  function dPick(t, qi, n) {
    const qa = t.qaItem, s = qaState(t, qa), q = qa.ask[qi];
    if (!q || !q.opts[n - 1]) return;
    const set = s.picked[qi] || (s.picked[qi] = new Set());
    if (q.multi) { if (!set.delete(n)) set.add(n); }
    else { set.clear(); set.add(n); s.step = qi + 1; }
    renderChat(t, true);
  }
  function dOwn(t, qi, text) {                    // your own words as the answer
    const qa = t.qaItem, s = qaState(t, qa), q = qa.ask[qi];
    if (!q || !text.trim()) { status('พิมพ์ข้อความในช่อง 💬 ก่อน แล้วค่อยกดปุ่มนี้', 'err'); return false; }
    const set = s.picked[qi] || (s.picked[qi] = new Set());
    if (!q.multi) set.clear();
    set.add(q.opts.length + 1);
    (s.own = s.own || {})[qi] = text.trim(); s.note[qi] = '';
    s.step = qi + 1;
    renderChat(t, true);
    return true;
  }
  function dAnswers(qa, s) {                      // {question: answer}, or the number of the first one still open
    const out = {};
    for (let i = 0; i < qa.ask.length; i++) {
      const q = qa.ask[i], set = s.picked[i] || new Set(), note = (s.note[i] || '').trim();
      const got = q.opts.filter((o, k) => set.has(k + 1)).map(o => o.l);
      if (set.has(q.opts.length + 1) && s.own && s.own[i]) got.push(s.own[i]);
      if (!got.length && !note) return i + 1;
      out[q.q] = got.join(', ') + (note ? (got.length ? ' — ' : '') + note : '');
    }
    return out;
  }
  async function dSend(t, body) {
    const qa = t.qaItem;
    if (!qa || t.dBusy) return;
    if (!body.cancel && !body.term) {
      const a = dAnswers(qa, qaState(t, qa));
      if (typeof a === 'number') { status('ยังไม่ได้ตอบข้อ ' + a, 'err'); return; }
      body = { answers: a };
    }
    t.dBusy = true;
    status(body.cancel ? 'กำลังยกเลิกคำถาม…' : body.term ? 'กำลังเปิดคำถามในหน้า Terminal…' : 'กำลังส่งคำตอบ…', 'busy');
    let why = '';
    try {
      const r = await post('answer', Object.assign({ id: t.info.id, ask: qa.id }, body));
      if (!r.ok) why = r.error || 'rejected';
      // taken = the hook closed the question; said only then
      for (let i = 0; !why; i++) {
        const h = t.askHook;
        if (!h || h.id !== qa.id || !h.direct) break;
        if (i >= 80) { why = 'Claude ยังไม่รับคำตอบ'; break; }
        await new Promise(ok => setTimeout(ok, 250));
      }
    } catch (e) { why = String(e && e.message || e); }
    t.dBusy = false;
    if (why) {
      diag('answer-fail', t.info.key + ': ' + why);
      status('❌ ยังไม่ได้ส่ง: ' + why + ' — กดส่งอีกครั้ง หรือกด ตอบในหน้า Terminal', 'err');
    } else {
      status(body.cancel ? 'ยกเลิกคำถามแล้ว' : body.term ? 'ตอบในหน้า Terminal ได้เลย' : 'ส่งคำตอบแล้ว', 'ok');
      if (body.term) setView('term');
    }
    t.dirty = true;
  }
  function dClick(t, e) {                         // true = the click was the panel's
    const at = c => e.target.closest(c), s = qaState(t, t.qaItem);
    let b;
    if ((b = at('.c-qsend'))) dSend(t, b.dataset.a === '2' ? { cancel: true } : {});
    else if (at('.c-qterm')) dSend(t, { term: true });
    else if ((b = at('.c-qownb'))) dOwn(t, +b.dataset.qi, s.note[+b.dataset.qi] || '');
    else if ((b = at('.c-qnext'))) { s.step = +b.dataset.qi + 1; renderChat(t, true); }
    else if ((b = at('.c-qopt'))) dPick(t, +b.dataset.qi, +b.dataset.n);
    else return false;
    return true;
  }
  function qaPick(t, qi, n) {
    const qa = t.qaItem;
    if (!qa || !qa.ask[qi]) return;
    const s = qaState(t, qa), q = qa.ask[qi];
    const note = flat(s.note[qi] || ''), label = (q.opts[n - 1] || {}).l || String(n);
    const set = s.picked[qi] || (s.picked[qi] = new Set());
    if (note && qa.plan !== undefined && qa.textN) {           // approve the plan with the note as feedback
      qaGoto(t, s, qi);
      send(t, String(qa.textN));
      send(t, note);
      send(t, '\x1b[Z');
      set.clear(); set.add(n); s.step = qi + 1;
      status('อนุมัติแผนพร้อมหมายเหตุ', 'ok');
      renderChat(t, true);
      return;
    }
    if (note && !q.multi && qa.plan === undefined) {          // the choice + note as one typed answer
      qaOwn(t, s, qi, q, label + ' — ' + note);
      t.qaDone = done => qaTicked(t, qi, done);
      set.clear(); set.add(n); s.step = qi + 1;
      status((q.h || 'ข้อ ' + (qi + 1)) + ': เลือก ' + label + ' + หมายเหตุ', 'ok');
      renderChat(t, true);
      return;
    }
    qaGoto(t, s, qi);
    if (q.pv && !q.multi) {                        // preview layout: a digit does nothing - walk to the row, Enter
      send(t, '\x1b[A'.repeat(q.opts.length + 1) + '\x1b[B'.repeat(n - 1));
      setTimeout(() => send(t, '\r'), 60);
    } else {
      send(t, String(n));
      if (!q.multi && qa.plan === undefined) t.qaDone = done => qaTicked(t, qi, done);
    }
    if (q.multi) { set.has(n) ? set.delete(n) : set.add(n); }
    else { set.clear(); set.add(n); s.step = qi + 1; }
    status((q.h || 'ข้อ ' + (qi + 1)) + ': ' + (q.multi ? 'สลับ ' : 'เลือก ') + label, 'ok');
    renderChat(t, true);
  }
  function qaNext(t, qi) {
    const qa = t.qaItem, s = qaState(t, qa), q = qa.ask[qi];
    const note = flat(s.note[qi] || '');
    if (note && q && q.multi && s.noteSent[qi] !== note) {   // the note as one more entry, then move on
      qaOwn(t, s, qi, q, note);
      s.noteSent[qi] = note;
      (s.picked[qi] || (s.picked[qi] = new Set())).add(q.opts.length + 1);
    }
    qaGoto(t, s, qi);
    send(t, '\x1b[C');
    s.step = qi + 1;
    renderChat(t, true);
  }
  function qaNoteAnswer(t, qi) {                  // the 💬 note sent as the answer itself, no option picked
    const qa = t.qaItem;
    if (!qa || !qa.ask[qi]) return;
    const s = qaState(t, qa), q = qa.ask[qi];
    const note = flat(s.note[qi] || '');
    if (!note) { status('พิมพ์ข้อความในช่อง 💬 ก่อน แล้วค่อยกดปุ่มนี้', 'err'); return; }
    const set = s.picked[qi] || (s.picked[qi] = new Set());
    if (qa.plan !== undefined) {                  // "Tell Claude what to change": its digit, the text, Enter
      qaGoto(t, s, qi);
      send(t, String(qa.textN));
      send(t, note);
      send(t, '\r');
      set.clear(); set.add(qa.textN); s.step = qi + 1;
    } else {
      qaOwn(t, s, qi, q, note);
      if (q.multi) s.noteSent[qi] = note;
      else { set.clear(); s.step = qi + 1; t.qaDone = done => qaTicked(t, qi, done); }
      set.add(q.opts.length + 1);
    }
    s.note[qi] = '';
    status((q.h || 'ข้อ ' + (qi + 1)) + ': ส่งข้อความเป็นคำตอบ', 'ok');
    renderChat(t, true);
  }
  function qaText(t, text) {                      // the box's text = "Type something" on the current question
    const qa = t.qaItem, s = qaState(t, qa);
    const qi = Math.min(s.step, qa.ask.length - 1), q = qa.ask[qi];
    if (qa.plan !== undefined && !qa.textN) { status('เมนูนี้ไม่มีช่องพิมพ์ — กดตัวเลือกด้านบน', 'err'); return false; }
    if (q.multi) qaOwn(t, s, qi, q, text);
    else {
      qaGoto(t, s, qi);
      send(t, String(qa.textN || q.opts.length + 1));
      send(t, flat(text));
      send(t, '\r');
      if (qa.plan === undefined) t.qaDone = done => qaTicked(t, qi, done);
    }
    (s.picked[qi] || (s.picked[qi] = new Set())).add(q.opts.length + 1);
    if (!q.multi) s.step = qi + 1;
    status((q.h || 'ข้อ ' + (qi + 1)) + ': ตอบเอง', 'ok');
    return true;
  }
  // the screen wins over the panel's memory: a single-select answer claude did not take is
  // un-ticked, one it took is ticked, and the panel follows the question claude is on
  function qaSync(t, qa) {
    const s = qaState(t, qa);
    if (t.qaN || Date.now() - (s.at || 0) < QA_SETTLE) return;
    const st = askStrip(t, qa);
    t.qaScreen = st;
    if (!st) {
      // still unreadable after a while = a claude update changed the menu again: leave a trace
      if (qa.ask.length > 1) {
        s.blind = s.blind || Date.now();
        if (Date.now() - s.blind > 20000) diag('ask-unreadable', t.info.key + ': ' + screenTail(t, 45).split('\n').filter(l => /Submit/.test(l)).join(' / ').slice(0, 200));
      }
      return;
    }
    s.blind = 0;
    qa.ask.forEach((q, qi) => {
      if (q.multi) return;                         // ticks there are the panel's until "ถัดไป"
      const got = s.picked[qi];
      if (!st.done[qi]) {
        if (got && got.size) {
          delete s.picked[qi];
          status('⚠️ Claude ยังไม่ได้รับคำตอบข้อ ' + (qi + 1) + ' — ตอบข้อนี้ใหม่', 'err');
        }
      }
      else if (!got || !got.size) s.picked[qi] = new Set([0]);
    });
    if (st.step >= 0) s.step = st.step;
  }
  function qaPanel(t, qa) {
    const s = qaState(t, qa), many = qa.ask.length > 1, plan = qa.plan !== undefined;
    const st = !plan && t.qaScreen;
    const left = st ? qa.ask.map((q, qi) => st.done[qi] ? '' : (qi + 1) + ' ' + (q.h || '')).filter(Boolean) : [];
    const out = ['<div class="c-ask"><div class="c-askh">' + (plan
      ? '📋 รออนุมัติแผน — กดตัวเลือก' + (qa.textN ? ' หรือพิมพ์สิ่งที่อยากให้แก้ในช่องด้านล่างแล้วกด ส่ง' : '')
      : '❓ Claude ถามคุณ — ตอบ 2 ขั้น: ① กดเลือกคำตอบ (หรือพิมพ์เองในช่องด้านล่าง) ② กดปุ่ม ✔ ส่งคำตอบ ที่โผล่ท้ายกล่องนี้ — ยังไม่กด ② Claude ยังไม่ได้รับ') + '</div>'];
    // what claude itself is still waiting for, read off its screen
    if (left.length) out.push('<div class="c-qwait">⏳ Claude ยังรอคำตอบข้อ: <b>' + esc(left.join(' · ')) + '</b></div>');
    if (plan && qa.plan.trim()) {
      const k = 'plan:' + qa.id;
      out.push('<details class="c-plan"' + (open1.has(k) ? ' open' : '') + ' data-k="' + esc(k) + '"><summary>ดูแผน</summary><pre>' +
        qa.plan.split('\n').map(s => { const h = /^\s*#{1,6}\s+(.*)$/.exec(s); return h ? paint('\u0001' + h[1]) : paint(s); }).join('\n') + '</pre></details>');
    }
    qa.ask.forEach((q, qi) => {
      const got = s.picked[qi] || new Set();
      out.push('<div class="c-q' + (qi === s.step ? ' cur' : '') + (got.size ? ' done' : '') + '">');
      out.push('<div class="c-qh">' + (many ? (qi + 1) + '/' + qa.ask.length + ' · ' : '') + esc(q.h || '') + (q.multi ? ' <i>☑ เลือกได้หลายข้อ — ติ๊กให้ครบแล้วกด ' + (qi === qa.ask.length - 1 ? 'เสร็จ' : 'ถัดไป') + '</i>' : '') + '</div>');
      out.push('<div class="c-qq">' + esc(q.q) + '</div>');
      if (!plan || qa.textN) {
        out.push('<textarea class="c-qnote" rows="1" data-qi="' + qi + '" placeholder="💬 หมายเหตุเพิ่มเติม (ไม่บังคับ) — พิมพ์ก่อน แล้วกด' +
          (q.multi ? ' ถัดไป / เสร็จ' : 'ตัวเลือก') + ' หมายเหตุจะส่งไปด้วย">' + esc(s.note[qi] || '') + '</textarea>' +
          // no option fits: the note alone is the answer (user, 2026-11-18)
          '<button class="c-qownb" data-qi="' + qi + '">✎ ' + (plan ? 'ส่งข้อความนี้ให้ Claude แก้แผน' : 'ไม่เลือกข้อไหน — ส่งข้อความนี้เป็นคำตอบ') + '</button>');
      }
      q.opts.forEach((o, k) => {
        const n = k + 1;
        // multi-select = checkbox rows; a number badge read as "pick one" (user, 2026-12-22)
        out.push('<button class="c-opt c-qopt' + (q.multi ? ' chk' : '') + (got.has(n) ? ' on' : '') + '" data-qi="' + qi + '" data-n="' + n + '"' +
          (q.multi ? ' role="checkbox" aria-checked="' + got.has(n) + '"' : '') + '><b>' + (q.multi ? (got.has(n) ? '✔' : '') : n) + '</b> ' + esc(o.l) +
          (o.d && o.d !== o.l ? '<small>' + esc(o.d) + '</small>' : '') + '</button>');
      });
      if (got.has(q.opts.length + 1)) out.push('<div class="c-qown">✎ ตอบเองแล้ว' + (s.own && s.own[qi] ? ': ' + esc(s.own[qi]) : '') + '</div>');
      if (q.multi) out.push('<button class="c-qnext" data-qi="' + qi + '">' + (qi === qa.ask.length - 1 ? 'เสร็จ ▸ ไปหน้ายืนยัน' : 'ถัดไป ▸') + '</button>');
      out.push('</div>');
    });
    // every question answered -> claude waits on its "Ready to submit your answers?" page
    const all = qa.ask.every((q, qi) => (s.picked[qi] || new Set()).size);
    if (!plan && (all || s.step >= qa.ask.length)) {
      out.push('<div class="c-qsub"><span>② ตอบครบแล้ว — กด ✔ ส่งคำตอบ เพื่อยืนยัน (ยังไม่กด = Claude ยังไม่ได้รับ)</span><button class="c-qsend" data-a="1">✔ ส่งคำตอบ</button>' +
        '<button class="c-qsend no" data-a="2">ยกเลิก</button></div>');
    }
    if (qa.direct) out.push('<div class="c-qalt"><button class="c-qterm">ตอบในหน้า Terminal แทน</button></div>');
    out.push('</div>');
    return out.join('');
  }
  function qaSubmit(t, a) {                       // on the review page: 1 = Submit answers, 2 = Cancel
    const qa = t.qaItem;
    if (!qa) return;
    const s = qaState(t, qa);
    if (a !== '1' || qa.ask.length < 2) { qaGoto(t, s, qa.ask.length); send(t, a); qaSent(t, qa, a); return; }
    const st0 = askStrip(t, qa);
    if (st0 && st0.step >= 0) s.step = st0.step;   // where claude really is, not where the panel thinks
    qaGoto(t, s, qa.ask.length);
    status('กำลังตรวจว่า Claude จำครบทุกข้อ…', 'busy');
    t.qaDone = done => {
      let n = 0;
      const look = () => {
        if (!t.qaItem || t.qaItem.id !== qa.id) { done(); return; }
        const tick = askStrip(t, qa);
        let pg = qaReview(screenRows(t, t.term.rows));
        if (pg === 'ok' && tick && tick.done.includes(false)) pg = 'missing';
        const other = pg === 'ok' ? qaOther(screenRows(t, t.term.rows), qa, s) : [];
        if (other.length) {                        // a key went to another question: never confirm what you did not pick
          diag('ask-other', t.info.key + ': ' + other.map(i => i + 1).join(','));
          for (const i of other) delete s.picked[i];
          qaGoto(t, s, other[0]);
          status('⚠️ ยังไม่ส่ง: Claude จำคำตอบข้อ ' + other.map(i => i + 1).join(', ') + ' ไม่ตรงกับที่คุณกด — กดเลือกข้อนี้อีกครั้ง', 'err');
          renderChat(t, true); done(); return;
        }
        if (pg === 'ok') { send(t, '1'); qaSent(t, qa, '1'); done(); return; }
        if (pg === 'missing' || ++n >= 40) {
          // sent anyway, claude would go on with no answer at all ("Not answered", app-b 2026-12-27)
          const st = askStrip(t, qa), left = [];
          qa.ask.forEach((q, qi) => { if (st && !st.done[qi]) { left.push(qi + 1); delete s.picked[qi]; } });
          diag('ask-missing', t.info.key + ': ' + pg + ' ' + left.join(','));
          if (left.length) qaGoto(t, s, left[0] - 1);
          status(left.length ? '⚠️ ยังไม่ส่ง: Claude ยังไม่ได้จำคำตอบข้อ ' + left.join(', ') + ' — กดเลือกข้อนี้อีกครั้ง'
            : '⚠️ ยังไม่ส่ง: อ่านหน้ายืนยันของ Claude ไม่ได้ — เปิดหน้า Terminal ตรวจแล้วส่งเอง', 'err');
          renderChat(t, true); done(); return;
        }
        setTimeout(look, 250);
      };
      setTimeout(look, 250);
    };
  }
  // claude's review page: 'ok' = every question has its answer, 'missing' = one says "Not answered", '' = not on it
  function qaReview(rows) {
    // a narrow screen breaks a row inside a word ("Submit a" / "nswers", app-a 2026-12-29): read without spaces
    const all = rows.slice().reverse().join('').replace(/\s/g, '');
    if (!/1\.Submitanswers/i.test(all)) return '';
    return /Notanswered/i.test(all) ? 'missing' : 'ok';
  }
  // questions whose answer on the review page is another choice than the one you clicked. Only when that other
  // choice is really read there: Thai text loses letters on claude's screen, so "not found" proves nothing
  function qaOther(rows, qa, s) {
    const f = x => (x || '').replace(/[\s\u0e31\u0e34-\u0e3a\u0e47-\u0e4e]/g, ''), key = x => f(x).slice(0, 8);
    let all = f(rows.slice().reverse().join(''));
    all = all.slice(0, all.lastIndexOf('1.Submitanswers'));
    const at = [];
    let end = all.length;
    for (let i = qa.ask.length - 1; i >= 0; i--) {
      const p = all.lastIndexOf(f(qa.ask[i].h).slice(0, 6), end - 1);
      if (p < 0) return [];
      at[i] = all.slice(p, end); end = p;
    }
    return qa.ask.flatMap((q, i) => {
      const n = [...(s.picked[i] || [])], mine = n.length === 1 && q.opts[n[0] - 1];
      if (q.multi || !mine || at[i].includes(key(mine.l))) return [];
      return q.opts.some(o => o !== mine && key(o.l).length > 1 && at[i].includes(key(o.l))) ? [i] : [];
    });
  }
  function qaSent(t, qa, a) {
    const s = qaState(t, qa);
    qaTouched(t, s);
    status(a === '1' ? 'กำลังส่งคำตอบ…' : 'กำลังยกเลิกคำถาม…', 'busy');
    // said only once claude closed the question: "ส่งคำตอบแล้ว" used to show while it had taken nothing
    let n = 0;
    const check = () => {
      const h = pendingAsk(t);
      if (!h || h.id !== qa.id || qaGate(screenRows(t, t.term.rows)) === 'gone') { status(a === '1' ? 'ส่งคำตอบแล้ว' : 'ยกเลิกคำถามแล้ว', 'ok'); return; }
      if (++n < 16) { setTimeout(check, 500); return; }
      diag('ask-stuck', t.info.key + ': ' + a);
      status('❌ Claude ยังไม่รับคำตอบ — ดูข้อที่ยังไม่ติ๊ก หรือเปิดหน้า Terminal', 'err');
      renderChat(t, true);
    };
    setTimeout(check, 500);
  }
  // LINE / Telegram style chat (user, 2026-11-18): time under each bubble, and under claude's
  // last reply of a command how long that command took (transcript turn_duration)
  const fmtMs = ms => {
    const s = Math.round(ms / 1000);
    return s < 60 ? s + 's' : s < 3600 ? Math.floor(s / 60) + 'm ' + (s % 60) + 's' : Math.floor(s / 3600) + 'h ' + Math.floor(s % 3600 / 60) + 'm';
  };
  function meta(b) {
    const d = b.ts ? new Date(b.ts) : null;
    const hm = d && !isNaN(d) ? String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0') : '';
    const dur = b.dur ? '⏱ ' + fmtMs(b.dur) : '';
    // sent while claude was busy: it took the prompt mid-turn (no new turn starts for it)
    const qd = b.queued ? '📥 Claude รับระหว่างทำงาน' : '';
    return hm || dur || qd ? '<div class="c-meta">' + [hm, dur, qd].filter(Boolean).join(' · ') + '</div>' : '';
  }
  // sent-but-not-yet-seen prompts: each one is dropped once a user block with the same text (or
  // the same opening, for pasted images / long text) shows up at or after its send time.
  // Never dropped on a timer (user, 2026-11-25: "หายไปหลายครั้งแล้ว"): a 30 min cap and the page's
  // memory made a prompt claude took in a form this page did not know vanish without a trace.
  // Kept per project in localStorage (survives F5 / restart); one claude never shows = a warning
  // on the bubble + "webterm diag pend-unmatched" in actions.log, and only the user's ✕ removes it.
  const PEND_KEY = 'launcher.webterm.pend.';
  const PEND_KEEP = 7 * 24 * 3600 * 1000, PEND_CAP = 30;
  const TX_FRESH = 5000;                           // the open tab's transcript is checked every 1.5 s
  const PEND_LOST = 3 * 60 * 1000;                 // claude idle this long after the send without it
  // claude opens these as a dialog on its own screen and never writes them to the transcript, so
  // there is nothing to wait for. Only commands seen to behave so: any other one keeps its warning.
  const LOCAL_CMD = /^\/usage$/;
  const TX_ITEMS = 300;                            // = webterm.py TX_ITEMS (items the server sends)
  function pendLoad(key) {
    try {
      const a = JSON.parse(localStorage.getItem(PEND_KEY + key) || '[]');
      return Array.isArray(a) ? a.filter(q => q && typeof q.text === 'string' && Date.now() - q.at < PEND_KEEP) : [];
    } catch (e) { return []; }
  }
  function pendSave(t) {
    try {
      const k = PEND_KEY + t.info.key;
      if (t.pend && t.pend.length) localStorage.setItem(k, JSON.stringify(t.pend.slice(-PEND_CAP)));
      else localStorage.removeItem(k);
    } catch (e) { /* storage full / blocked: the bubbles still live in this page */ }
  }
  function pendAdd(t, q) {
    (t.pend = t.pend || []).push(q);
    pendSave(t);
  }
  const normTx = s => String(s).replace(/\s+/g, ' ').trim();
  function pendingOf(t, blocks) {
    if (!t.pend || !t.pend.length) return [];
    const now = Date.now(), before = t.pend.length;
    const users = blocks.filter(b => b.type === 'user').map(b => ({ s: normTx(b.lines.join('\n')), at: Date.parse(b.ts) || 0 }));
    const used = new Set();
    // the oldest moment the page still has from the transcript (it holds only the last items): a
    // bubble sent before it cannot be checked any more, and claude has long gone on past it
    // (only when the server cut the list: a fresh or /clear-ed transcript is whole, so an older
    // bubble missing from it really is lost and stays)
    // cut = the item cap or the server's 4 MB tail (190 items, app-m 2026-12-26). Claude's own
    // replies count too: a long unattended run leaves no user prompt in the list at all
    const cut = t.tx && (t.txCut || t.tx.length >= TX_ITEMS);
    const first = cut && t.tx.find(it => it.type !== 'tool' && Date.parse(it.ts));
    const since = first ? Date.parse(first.ts) : 0;
    t.pend = t.pend.filter(q => {
      if (!q.ans && LOCAL_CMD.test(q.text.trim())) return false;
      if (now - q.at > PEND_KEEP || (since && q.at < since - 5000)) return false;
      // an answer typed into claude's question: done once that call has its result (a plan's
      // "tell Claude what to change" never becomes a user block, so text matching alone kept it 30 min)
      if (q.ans && t.tx && t.tx.some(it => it.type === 'tool' && it.id === q.ans && it.res)) return false;
      const n = normTx(q.text), head = n.slice(0, 30);
      const i = users.findIndex((u, k) => !used.has(k) && (!u.at || u.at >= q.at - 5000) &&
        (u.s === n || (head.length >= 8 && u.s.includes(head)) || (u.s.length >= 8 && n.includes(u.s.slice(0, 30)))));
      if (i < 0) {
        // claude idle well after the send and the transcript still lacks it: say so, keep it.
        // Only on a copy just checked: it is re-read for the open tab alone, so coming back to a tab
        // judged minutes-old text and warned about prompts claude had (app-n, 2026-12-23)
        if (!q.lost && t.tx && now - (t.txAt || 0) < TX_FRESH && t.act !== 'busy' && !t.asking && now - q.at > PEND_LOST) {
          q.lost = true; pendSave(t);
          diag('pend-unmatched', t.info.key + ': ' + normTx(q.text).slice(0, 80));
        }
        return true;
      }
      used.add(i);
      return false;
    });
    if (t.pend.length !== before) pendSave(t);
    return t.pend;
  }
  const HOLD = 10000;
  function renderChat(t, force) {
    if (!t.chat || t.chat.hidden) return;
    if (!force && !t.dirty) return;
    const sel = window.getSelection();
    // don't wipe a fresh selection (it is already copied on mouseup) or a note being typed - but
    // only for HOLD ms: a selection or focused note left behind froze the view for good, showing
    // a question / "working" long after claude had finished (app-n 2026-11-20, app-n 2026-11-21)
    const now = Date.now();
    if (!force && sel && !sel.isCollapsed && (t.chat.contains(sel.anchorNode) || t.over.contains(sel.anchorNode)) && now - (t.selAt || 0) < HOLD) return;
    const ae = document.activeElement;
    if (!force && ae && ae.classList.contains('c-qnote') && (t.chat.contains(ae) || t.over.contains(ae)) && now - (t.noteAt || 0) < HOLD) return;
    t.dirty = false;
    const lines = bufLines(t), p = parseChat(lines);
    if (t.tx) p.blocks = txBlocks(t.tx);           // claude's transcript: exact text; the screen only gives busy / questions
    else p.blocks = p.blocks.filter(b => b.type !== 'tool');
    const html = [];
    // latest prompt pinned on top; while claude works its turn stays hidden (the live redraw is
    // noisy and nobody reads it) and shows in one piece once the turn is done
    // AskUserQuestion still open: exact text from the transcript, while the screen shows its dialog
    let qa = p.dialog ? pendingAsk(t) : hookAsk(t);
    if (qa && qa.plan !== undefined) qa = planQa(t, qa, lines);
    if (qa && !qa.direct && p.review) qaState(t, qa).step = qa.ask.length;      // claude's "Ready to submit" page is up
    else if (qa && qa.direct) t.qaScreen = null;
    else if (qa && qa.plan === undefined) qaSync(t, qa);
    const asking = !!(p.ask || qa);
    // t.act already weighs the transcript's turn state over the screen copy (activityOf)
    const busy = t.act === 'busy' && !asking;     // waiting on you = the turn so far is readable
    let lastU = -1;
    p.blocks.forEach((b, i) => { if (b.type === 'user') lastU = i; });
    if (lastU >= 0) html.push('<div class="c-pin" title="คำถามล่าสุด"><span>คำถามล่าสุด</span><pre>' + esc(p.blocks[lastU].lines.join('\n')) + '</pre></div>');
    // the prompt also stays in the flow (right-aligned bubble) so the reader can find their place
    // (user, 2026-11-18); while busy only claude's live turn after it is held back
    const shown = busy && lastU >= 0 ? p.blocks.slice(0, lastU + 1) : p.blocks;
    let n = 0;
    for (const b of shown.slice(-400)) {
      n++;
      const body = b.lines.map(paint).join('\n');
      if (b.type === 'user') html.push('<div class="c-row me' + (b.ans ? ' ans' : '') + '"><div class="c-bub">' +
        (b.ans ? '<div class="c-anstag">↩ ตอบคำถามของ Claude</div>' : '') + '<div class="c-user"><pre>' +
        esc(b.lines.join('\n')) + '</pre></div>' + meta(b) + '</div></div>');
      else if (b.type === 'tool') {
        const l0 = b.lines[0].replace(/\s*\(ctrl\+o to expand\)/, '');
        const m = /^([\w-]+(?:\s[\w-]+)?)\((.*)$/.exec(l0);
        const head = m ? '<b>' + esc(m[1]) + '</b> <span class="c-arg">' + esc(m[2].replace(/\)$/, '')) + '</span>'
          : '<b>' + esc(l0) + '</b>';
        let res = '';
        if (b.res && b.res.length) {
          const k = t.info.key + ':' + n + ':' + b.lines[0].slice(0, 40);
          const opened = open1.has(k);
          const more = b.res.length > 1 ? ' <span class="c-more">' + (opened ? '▴ ย่อ' : '▾ +' + (b.res.length - 1) + ' บรรทัด') + '</span>' : '';
          res = '<div class="c-res" data-k="' + esc(k) + '"><pre>' + (opened ? b.res.map(paint).join('\n') : paint(b.res[0])) + '</pre>' + more + '</div>';
        }
        html.push('<div class="c-tool"><div class="c-tl">' + head + '</div>' + res + '</div>');
      } else if (b.type === 'say') html.push('<div class="c-row bot"><i class="c-av" title="Claude">✻</i><div class="c-bub"><div class="c-say"><pre>' +
        body + '</pre></div>' + meta(b) + '</div></div>');
      else html.push('<div class="c-sys"><pre>' + body + '</pre></div>');
    }
    // typed + Enter but not in claude's transcript yet (busy -> claude queues it): show it right away
    // so several queued commands stay visible (user, 2026-11-19)
    const nocl = t.act === 'noclaude';
    pendingOf(t, p.blocks).forEach((q, qi) => {
      const d = new Date(q.at);
      html.push('<div class="c-row me pend' + (q.ans ? ' ans' : '') + '"><div class="c-bub">' +
        (q.ans ? '<div class="c-anstag">↩ ตอบคำถามของ Claude</div>' : '') + '<div class="c-user"><pre>' + esc(q.text) +
        '</pre></div><div class="c-meta">' + String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0') +
        (t.sendFail && t.sendFail >= q.at ? ' · ❌ ส่งไม่ถึง Claude — ดูหน้า Terminal แล้วส่งใหม่' : q.lost ? ' · ⚠️ ยังไม่เห็นใน transcript ของ Claude — ดูหน้า Terminal หรือส่งซ้ำ' : q.ans ? ' · ⏳ ส่งเป็นคำตอบคำถามของ Claude — ตอบให้ครบทุกข้อแล้ว Claude จึงได้รับ' : nocl ? ' · ❌ ไม่มี Claude รับ — ข้อความเข้า PowerShell' : ' · ⏳ ส่งแล้ว รอ Claude รับ') +
        ' <button class="c-pendx" data-i="' + qi + '" title="เอา bubble นี้ออก (ไม่กระทบ Claude)">✕</button></div></div></div>');
    });
    if (!html.length) html.push('<div class="c-empty">' + (t.info.alive ? 'ยังไม่มีข้อความ' : 'จบการทำงานแล้ว — ปิด tab นี้ได้') + '</div>');
    t.asking = asking;
    t.qaItem = qa;
    const say = !asking && !t.termOnly && (!t.act || t.act === 'bg') ? sayOpen(sayAsk(t)) : null;   // asked as plain text
    t.overId = qa ? qa.id : say ? say.id : '';
    const canOver = !!t.overId && flowShown(t);
    const over = canOver && t.overOff !== t.overId;
    drawOver(t, over ? '<div class="c-ovbar"><button class="c-ovtog">ดู Flow ข้างหลัง</button></div>' + (qa ? qaPanel(t, qa) : sayPanel(t, say)) : '',
      qa ? qa.id + ':' + qaState(t, qa).step : t.overId);
    if (over) html.push('<div class="c-ask c-asknote">❓ <b>Claude ถามคุณ' + (qa && qa.ask.length > 1 ? ' ' + qa.ask.length + ' ข้อ' : '') + '</b> — ตอบที่กล่องด้านขวา ▸</div>');
    else if (qa) html.push((canOver ? '<button class="c-ovtog">ตอบบนหน้า Flow ▸</button>' : '') + qaPanel(t, qa));
    else if (say) html.push((canOver ? '<button class="c-ovtog">ตอบบนหน้า Flow ▸</button>' : '') + sayPanel(t, say, true));
    else if (p.ask || t.termOnly) {
      // claude's own menus (permission prompt, MCP input, trust...) answered here too: the view
      // no longer flips to Terminal (user, 2026-11-20 / 2026-11-22 / 2026-12-04)
      let nOpt = 0;
      const free = menuOpts(p.ask);
      const rows = (p.ask || []).map((s, i) => {
        const it = free && free.items.find(o => o.row === i);
        if (it) {
          nOpt++;
          return '<button class="c-opt' + (free.items[free.cur] === it ? ' cur' : '') + '" data-l="' + esc(it.l) + '"><b>▸</b> ' + esc(it.l) + '</button>';
        }
        const m = /^\s*([❯>])?\s*(\d+)\.\s+(.*)$/.exec(s);
        if (m) nOpt++;
        return m ? '<button class="c-opt' + (m[1] ? ' cur' : '') + '" data-n="' + m[2] + '"><b>' + m[2] + '</b> ' + esc(m[3]) + '</button>'
          : '<pre>' + esc(s) + '</pre>';
      });
      t.askOpts = nOpt;
      // no readable choices (the Notification hook saw a dialog the screen copy cannot parse):
      // show claude's screen as it is, the keys below answer it
      const scr = nOpt || p.foot ? '' : '<pre class="c-scr">' + esc(screenTail(t, 16)) + '</pre>';
      const head = nOpt ? '❓ รอคุณตอบ — กดตัวเลือก หรือพิมพ์เลขแล้วกด ส่ง'
        : '❓ Claude รอคำตอบในเมนูนี้ — ใช้ปุ่มด้านล่าง หรือพิมพ์ข้อความแล้วกด ส่ง';
      const keys = TERM_KEYS.map(([lb, , tip], i) => '<button class="c-key" data-key="' + i + '" title="' + esc(tip) + '">' + lb + '</button>').join('');
      html.push('<div class="c-ask"><div class="c-askh">' + head + '</div>' + rows.join('') + scr + '<div class="c-keys">' + keys + '</div></div>');
    } else t.askOpts = 0;
    // the page lost the Launcher: said here, not a view that only looks alive (user, 2026-12-04)
    if (linkDown) html.push('<div class="c-link">❌ <b>ขาดการติดต่อ Launcher มา ' + Math.round((Date.now() - okAt) / 1000) +
      ' วินาที</b> — ข้อความและสถานะในหน้านี้ไม่อัปเดต สิ่งที่พิมพ์อาจไม่ถึง Claude (Claude ยังทำงานต่อใน tab ได้)' +
      '<button class="c-reload">⟳ โหลดหน้าใหม่</button></div>');
    // claude is not in this tab (e.g. --continue failed, /exit): the screen is a bare PowerShell
    // prompt that the message view cannot show - the user waited 19 min for a reply (2026-11-21)
    if (nocl) html.push('<div class="c-nocl-box">⚠️ <b>Claude ไม่ได้รันอยู่ใน tab นี้</b> — ตอนนี้เป็น PowerShell เปล่า ' +
      'ข้อความที่ส่งจะไปเข้า PowerShell ไม่ถึง Claude<button class="c-nocl">▶ เริ่ม claude</button></div>');
    if (busy) {
      const d = ((/\(([^)]*)\)/.exec(p.busy) || ['', ''])[1]).replace(/\s*·?\s*esc to interrupt/, '') + ' · สรุปจะขึ้นเมื่อเสร็จ';
      // animated clock; the phase comes from the wall clock so a redraw does not snap the hands back
      const now = Date.now();
      html.push('<div class="c-busy"><i class="c-clock" style="--m:-' + (now % 3000) + 'ms;--h:-' + (now % 36000) + 'ms"><b></b><em></em></i>' + esc(p.busy.replace(/\s*\(.*$/, '').replace(/^[^\w฀-๿]+\s*/, '').replace(/esc to interrupt/, '') || 'กำลังทำงาน') + '<span>' + esc(d) + '</span></div>');
    }
    t.chat.innerHTML = html.join('');
    if (force === 'end') t.stick = true;
    if (t.stick) toEnd(t);
  }
  const flowShown = t => typeof TermView !== 'undefined' && TermView.flowShown(t.info.key);
  // the turn ended on a question written in the reply itself (app-m, 2026-12-28: "ให้ผมเพิ่มงาน…ไหม?"):
  // no menu to pick from, but it waits for you just the same. One of the last 3 lines ends as a question
  const ASK_END = /(?:[?？]|ไหม|มั้ย|หรือไม่|หรือเปล่า|หรือยัง)(?:\s*(?:ครับ|คะ|ค่ะ|นะ))*[?？]?[\s*_`"'”’)\]]*$/;
  const ASK_PICK = /เลือก|แบบไหน|แบบใด|ข้อไหน|ข้อใด|อันไหน|ตัวไหน|ทางไหน|อย่างไร|ยังไง|อะไร|หรือ|option|which|choose|pick/i;
  const ASK_MANY = /หลายข้อ|หลายอย่าง|มากกว่า\s*(?:1|หนึ่ง)|ข้อไหนบ้าง|ข้อใดบ้าง|อะไรบ้าง|อันไหนบ้าง|ตัวไหนบ้าง|select all|one or more/i;
  const ASK_ITEM = /^(?:[-*•]|\(?(?:\d{1,2}|[A-Ha-hก-ฉ])[.)])\s+(\S.*)$/;
  const plainMd = s => s.replace(/\*\*|`/g, '').trim();
  // the choices written in the reply: the last list, when the line before it or the question asks you to choose
  function sayOpts(lines, q) {
    let e = lines.length - 1;
    while (e >= 0 && !ASK_ITEM.test(lines[e].replace(/^\*\*(?=[(\dA-Hก-ฉ])/, ''))) e--;
    const got = [];
    let i = e;
    for (; i >= 0; i--) {
      const m = ASK_ITEM.exec(lines[i].replace(/^\*\*(?=[(\dA-Hก-ฉ])/, ''));
      if (!m) break;
      const p = /^(.{2,80}?)\s*(?::|—|–| - )\s*(\S.*)$/.exec(plainMd(m[1]));
      got.unshift(p ? { l: p[1], d: p[2] } : { l: plainMd(m[1]), d: '' });
    }
    if (got.length < 2 || got.length > 9) return [];
    const head = i >= 0 ? lines[i] : '';
    return ASK_END.test(head) || /เลือก|ตัวเลือก|option/i.test(head) || ASK_PICK.test(q.replace(/หรือ(?:ไม่|เปล่า|ยัง)/g, '')) ? got : [];
  }
  // questions the user closed without an answer (user, 2026-12-31): one left behind by a closed claude came
  // back with every tab that continued its conversation. Claude hears nothing of it; the text stays in the chat
  const SAYOFF_KEY = 'launcher.webterm.sayoff';
  let sayOff = [];
  try { sayOff = JSON.parse(localStorage.getItem(SAYOFF_KEY) || '[]') || []; } catch (e) { sayOff = []; }
  function sayDrop(id) {
    sayOff = [...sayOff.filter(x => x !== id), id].slice(-200);
    try { localStorage.setItem(SAYOFF_KEY, JSON.stringify(sayOff)); } catch (e) { /* until the page is closed */ }
  }
  const sayOpen = s => s && !sayOff.includes(s.id) ? s : null;
  function sayAsk(t) {
    const tx = (t.tx || []).filter(it => it.type !== 'say' || (it.text || '').trim());
    const last = tx[tx.length - 1];
    // a question with choices whose claude was closed before you answered: after a restart it is only
    // in the transcript, never on the screen again (app-b, 2026-12-28: open since 17:02, nobody saw it).
    // 4 s without its menu, so one that is just opening or just answered does not flash here
    if (last && last.type === 'tool' && last.ask && last.ask.length && !last.res) {
      if (!t.lost || t.lost.id !== last.id) { t.lost = { id: last.id, at: Date.now() }; setTimeout(() => { t.dirty = true; }, 4200); }
      if (Date.now() - t.lost.at < 4000 || (t.pend || []).some(q => !q.lost && q.at > t.lost.at)) return null;
      return { id: 'lost:' + last.id, lost: true, text: '', ask: last.ask };
    }
    t.lost = null;
    if (!last || last.type !== 'say') return null;
    const at = Date.parse(last.ts) || 0;
    if ((t.pend || []).some(q => q.at > at)) return null;         // answered, the transcript is not there yet
    const lines = last.text.replace(/```[\s\S]*?(?:```|$)/g, '').split('\n').map(s => s.trim()).filter(s => s && !s.startsWith('⌨'));
    let end = lines.length;                                       // the question may stand above its list of choices
    while (end > 0 && ASK_ITEM.test(lines[end - 1])) end--;
    const q = lines.slice(-3).filter(s => ASK_END.test(s)).pop() || (end && lines.length - end > 1 && ASK_END.test(lines[end - 1].replace(/:$/, '')) ? lines[end - 1] : '');
    if (!q) return null;
    const opts = sayOpts(lines, q);
    return { id: 'say:' + (last.ts || last.text.length), q: q.replace(/^[#>\-*\s]+|\*\*/g, ''), text: last.text,
      ask: [{ q: q.replace(/^[#>\-*\s]+|\*\*/g, ''), h: '', multi: opts.length > 0 && ASK_MANY.test(q), free: opts.length > 0,
        opts: opts.length ? opts : [{ l: 'ใช่ ทำเลย', d: '' }, { l: 'ยังไม่ต้องทำ', d: '' }] }] };
  }
  function sayState(t, s) {
    if (!t.say || t.say.id !== s.id) t.say = { id: s.id, s, got: s.ask.map(() => new Set()), many: s.ask.map(q => !!q.multi), note: s.ask.map(() => '') };
    t.say.s = s;
    return t.say;
  }
  function sayPick(st, qi, n) {
    const g = st.got[qi], had = g.has(n);
    if (!st.many[qi]) g.clear();
    if (had) g.delete(n); else g.add(n);
  }
  // what claude gets: your choices by name, never a key press - its menu is not open
  function sayText(st) {
    const ans = st.s.ask.map((q, qi) => [[...st.got[qi]].sort((x, y) => x - y).map(n => q.opts[n].l).join(', '), st.note[qi].trim()].filter(Boolean).join(' — '));
    if (ans.some(x => !x)) return '';
    if (!st.s.lost) return ans[0];
    return 'คำตอบของคำถามที่ค้างอยู่:\n' + st.s.ask.map((q, qi) => '- ' + flat(q.q) + '\n  คำตอบ: ' + ans[qi]).join('\n') + '\nทำต่อตามคำตอบนี้';
  }
  function sayPanel(t, s, inChat) {
    const st = sayState(t, s), many = s.ask.length > 1;
    return '<div class="c-ask"><div class="c-askh">❓ ' + (s.lost ? 'Claude ถามไว้ แต่ถูกปิดก่อนได้คำตอบ — ตอบที่นี่ได้เลย' : 'Claude ถามคุณ') + ' — เลือกคำตอบ แล้วกด ✔ ส่งคำตอบ</div>' +
      s.ask.map((q, qi) => '<div class="c-q' + (qi ? '' : ' cur') + '">' +
        (many || q.h ? '<div class="c-qh">' + (many ? (qi + 1) + '/' + s.ask.length + ' · ' : '') + esc(q.h || '') + '</div>' : '') +
        '<div class="c-qq">' + esc(q.q) + '</div>' +
        (q.free ? '<div class="c-saym"><button class="c-saymb' + (st.many[qi] ? '' : ' on') + '" data-qi="' + qi + '" data-m="0">เลือกข้อเดียว</button><button class="c-saymb' + (st.many[qi] ? ' on' : '') + '" data-qi="' + qi + '" data-m="1">เลือกหลายข้อ</button></div>'
          : st.many[qi] ? '<div class="c-qh"><i>☑ เลือกได้หลายข้อ</i></div>' : '') +
        q.opts.map((o, n) => '<button class="c-opt c-sayo' + (st.many[qi] ? ' chk' : '') + (st.got[qi].has(n) ? ' on' : '') + '" role="' + (st.many[qi] ? 'checkbox' : 'radio') + '" aria-checked="' + st.got[qi].has(n) +
          '" data-qi="' + qi + '" data-n="' + n + '"><b>' + (st.many[qi] ? (st.got[qi].has(n) ? '✔' : '') : n + 1) + '</b> ' + esc(o.l) + (o.d && o.d !== o.l ? '<small>' + esc(o.d) + '</small>' : '') + '</button>').join('') +
        '<textarea class="c-qnote c-sayans" rows="1" data-qi="' + qi + '" placeholder="พิมพ์เพิ่มเติม หรือพิมพ์คำตอบเองโดยไม่เลือกข้อไหน">' + (inChat ? esc(st.note[qi]) : '') + '</textarea></div>').join('') +
      '<div class="c-sayr"><button class="c-sayx" title="ปิดกล่องนี้ถาวร ไม่ส่งอะไรให้ Claude">ไม่ตอบแล้ว ปิดคำถามนี้</button><button class="c-qsend c-sayb">✔ ส่งคำตอบ</button></div>' +
      (s.text && !inChat ? '<div class="c-sayt"><b>ข้อความเต็มของ Claude</b><pre>' + s.text.split('\n').map(paint).join('\n') + '</pre></div>' : '') + '</div>';
  }
  function drawOver(t, h, at) {
    t.over.hidden = !h || t.info.id !== active;
    if (t.overHtml === h) return;                  // untouched panel: keeps the scroll place and a button being pressed
    t.overHtml = h;
    t.over.innerHTML = h;
    if (t.say) t.over.querySelectorAll('.c-sayans').forEach(n => { n.value = t.say.note[+n.dataset.qi] || ''; });   // not in the html: typing must not redraw it
    t.over.querySelectorAll('.c-qnote').forEach(n => { if (n.value) n.style.height = n.scrollHeight + 'px'; });
    if (!h) at = '';
    if (at === t.overAt) return;
    t.overAt = at;                                 // the question claude is on now, else the send button
    const cur = t.over.querySelector('.c-q.cur') || t.over.querySelector('.c-qsub');
    if (cur) cur.scrollIntoView({ block: 'nearest' });
  }
  function toEnd(t) {
    t.chat.scrollTop = t.chat.scrollHeight;
    t.autoTop = t.chat.scrollTop;                  // clamped value: where the page put it
  }
  function keepEnd(t) {                            // the page grew or the box shrank without a re-render
    const c = t.chat;
    if (t.stick && c && !c.hidden && c.scrollHeight - c.scrollTop - c.clientHeight > 2) toEnd(t);
  }
  // keys the message view sends into claude's menu: [label, bytes, tooltip]
  const TERM_KEYS = [['↑', '\x1b[A', 'ขึ้น'], ['↓', '\x1b[B', 'ลง'], ['Enter ⏎', '\r', 'ยืนยันข้อที่เลือก'],
    ['←', '\x1b[D', 'ซ้าย / แท็บก่อนหน้า'], ['→', '\x1b[C', 'ขวา / แท็บถัดไป'], ['Space', ' ', 'ติ๊ก / เปลี่ยนค่า'],
    ['Tab', '\t', 'สลับช่อง'], ['Esc', '\x1b', 'ยกเลิก / ปิดเมนู']];
  // a choice without a number: walk claude's cursor to it, reading its screen after every key, and
  // press Enter only once the cursor is seen on that very row (a wrong Enter would pick another one)
  async function menuPick(t, label) {
    if (t.picking) return;
    t.picking = true;
    const look = () => { const m = menuOpts(parseChat(bufLines(t)).ask); return m && { m, at: m.items[m.cur].l }; };
    try {
      let now = look();
      // no cursor on the menu yet: claude takes no key in the first moment ("add this directory?", 2026-12-29)
      for (let k = 0; !now && k < 30; k++) { await new Promise(ok => setTimeout(ok, 100)); now = look(); }
      let still = 0;
      for (let i = 0; now && i < 40; i++) {
        if (now.at === label) { send(t, '\r'); status('เลือก ' + label, 'ok'); return; }
        const to = now.m.items.findIndex(o => o.l === label);
        if (to < 0) break;
        const was = now.at;
        send(t, to > now.m.cur ? '\x1b[B' : '\x1b[A');
        for (let k = 0; k < 20; k++) {
          await new Promise(ok => setTimeout(ok, 100));
          const n = look();                          // null = the menu is being drawn again
          if (n) now = n;
          if (n && n.at !== was) break;
        }
        // the first arrow may only wake the menu (claude redraws its hint, cursor back on the same row):
        // press again, and give up after three arrows that moved nothing
        if (now && now.at === was) { if (++still >= 3) break; } else still = 0;
      }
      status('❌ เลือกข้อนี้ไม่ได้ — ใช้ปุ่ม ↑ ↓ แล้วกด Enter ใต้เมนู', 'err');
    } finally { t.picking = false; }
  }
  function screenTail(t, n) {                       // claude's screen, last n lines with text
    const ls = bufLines(t);
    let end = ls.length;
    while (end > 0 && !ls[end - 1].trim()) end--;
    return ls.slice(Math.max(0, end - n), end).join('\n');
  }
  // ---- a dialog that is not AskUserQuestion / plan approval: permission prompt ("create folder…?"),
  // MCP input, folder trust. Typing text + Enter into such a menu hung claude (user, 2026-11-19);
  // it used to flip the view to Terminal, now the message view shows its choices + keys and only
  // lets free text through when the dialog has no choices to hit by mistake.
  function termOnly(t) {
    if (!t.info.alive) return false;
    const p = parseChat(bufLines(t));
    const qa = p.dialog ? pendingAsk(t) : hookAsk(t);
    if (qa) return false;                          // the message view's own answer panel handles it
    // "Resume this conversation?" (long idle) marks its choice with '>' not '❯' (app-d, 2026-11-24)
    const resume = p.ask && p.ask.some(s => /Enter to confirm/i.test(s)) && p.ask.some(s => /^\s+>\s*\d+\.\s/.test(s));
    return !!t.waitHook || p.foot || !!(p.ask && (resume || p.ask.some(s => /❯\s*\d+\./.test(s))));
  }
  function watchTermOnly(t) {
    const on = termOnly(t);
    if (on === !!t.termOnly) return;
    t.termOnly = on;
    t.dirty = true;
    if (on) status('❓ Claude รอคำตอบ — ตอบได้ในหน้าข้อความนี้เลย', 'ok');
    else if (t.autoTerm) {                          // a page from before this change had flipped it
      t.autoTerm = false;
      if (view === 'term') setView('chat');
    }
  }
  setInterval(() => {
    const t = terms.get(active);
    if (t) { safe('termonly', () => watchTermOnly(t)); safe('render', () => renderChat(t)); safe('scroll', () => keepEnd(t)); }
  }, 300);
  // transcript items -> the same blocks the screen parser makes
  // only what a person reads: their own prompts and claude's explanations / summaries.
  // No tool calls, no code blocks, no messages the harness injects as "user" (user, 2026-11-15)
  const HARNESS_MSG = /^\s*<([\w-]+)>[\s\S]*<\/\1>\s*$/;     // <task-notification>…</task-notification> etc.
  function txBlocks(items) {
    const out = [];
    for (const it of items) {
      // an answered AskUserQuestion = the user's own words (typed text answers the open question
      // and vanished from this view, user 2026-11-25): shown as their bubble, marked as an answer
      if (it.type === 'tool' && it.ans && it.ans.length) {
        const lines = it.ans.length === 1 ? [it.ans[0][1]]
          : it.ans.map(([q, a]) => (q.length > 40 ? q.slice(0, 40) + '…' : q) + ' → ' + a);
        out.push({ type: 'user', ans: true, lines, res: null, ts: it.ts || '', dur: 0 });
        continue;
      }
      if (it.type === 'tool') continue;
      if (it.type === 'user' && HARNESS_MSG.test(it.text)) continue;
      const text = it.type === 'say' ? it.text.replace(/```[\s\S]*?(?:```|$)/g, '').replace(/\n{3,}/g, '\n\n').trim() : it.text;
      const last = out[out.length - 1];
      if (!text) { if (it.dur && last && last.type === 'say') last.dur = it.dur; continue; }
      const lines = [];
      for (const s of text.split('\n')) {
        if (/^\s*[─━═]{6,}\s*$/.test(s)) { if (lines.length) lines[lines.length - 1] = '\u0001' + lines[lines.length - 1].replace(/^\u0001/, ''); continue; }
        const h = /^\s*#{1,6}\s+(.*)$/.exec(s);
        lines.push(h ? '\u0001' + h[1] : s);
      }
      const prev = out[out.length - 1];
      if (prev && prev.type === 'say' && it.type === 'say') {     // tool calls between them are gone
        prev.lines.push('', ...lines);
        if (it.dur) prev.dur = it.dur;
      } else out.push({ type: it.type, lines, res: null, ts: it.ts || '', dur: it.dur || 0, queued: !!it.queued });
    }
    return out;
  }
  // the active tab's transcript, re-read only when the file changed
  let txBusy = false;
  setInterval(async () => {
    const t = terms.get(active);
    if (!t || (view !== 'chat' && !t.autoTerm && !readOn(t)) || txBusy) return;
    txBusy = true;
    try {
      // a request that never answers must not hold txBusy for good (the view would freeze)
      const r = await fetch('/api/webterm/transcript?id=' + encodeURIComponent(t.info.id) + '&v=' + encodeURIComponent(t.txv || ''),
        { signal: AbortSignal.timeout(10000) }).then(x => { seen(); return x.json(); });
      if (r.ok && !r.same) { t.tx = r.items; t.txv = r.v; t.txCut = !!r.cut; t.dirty = true; }
      else if (!r.ok && t.tx) { t.tx = null; t.txv = ''; t.txCut = false; t.dirty = true; }
      if (r.ok) {
        t.txAt = Date.now();
        if ((t.pend || []).some(q => !q.lost && t.txAt - q.at > PEND_LOST)) t.dirty = true;   // judge it on this copy
      }
      const ask = r.ask || null;                   // open question from webterm_ask_hook.py
      if (JSON.stringify(ask) !== JSON.stringify(t.askHook || null)) { t.askHook = ask; t.dirty = true; }
      t.waitHook = r.wait || null;                 // terminal-only dialog seen by the Notification hook
    } catch (e) { diag('tx-fail', String(e && (e.name + ' ' + e.message) || e)); }   // server restarting: keep what we have
    txBusy = false;
  }, 1500);
  function setView(v) {
    view = v;
    try { localStorage.setItem(VIEW_KEY, v); } catch (e) { /* ignore */ }
    col.classList.toggle('chatmode', v === 'chat');
    viewBtns.forEach(b => b.classList.toggle('on', b.dataset.v === v));
    for (const [k, t] of terms) {
      t.chat.hidden = k !== active || v !== 'chat';
      if (t.chat.hidden) t.over.hidden = true;
    }
    const t = terms.get(active);
    if (t && v === 'chat') { layout(); renderChat(t, 'end'); }
    if (t && v === 'term') requestAnimationFrame(() => { layout(); t.term.scrollToBottom(); });
  }

  function sendSize(t) {
    if (!t.info.alive || (t.cols === t.term.cols && t.rows === t.term.rows)) return;
    t.cols = t.term.cols; t.rows = t.term.rows;
    post('resize', { id: t.info.id, cols: t.cols, rows: t.rows }).catch(() => {});
  }

  function layout() {
    const t = terms.get(active);
    if (!t) return;
    // the message view covers the terminal, so claude gets a screen of a useful size whatever the column on the page:
    // on a small one it broke words ("Submit a/nswers") and hid the choices of a menu (user, 2026-12-29)
    try {
      const d = t.fit.proposeDimensions(), chat = view === 'chat';
      if (!d || !d.cols || !d.rows) return;
      const cols = chat ? Math.max(d.cols, 100) : d.cols, rows = chat ? Math.max(d.rows, 36) : d.rows;
      if (cols !== t.term.cols || rows !== t.term.rows) t.term.resize(cols, rows);
    } catch (e) { return; }
    sendSize(t);
  }

  // ---- input box under the terminal: type / paste in a normal textarea (Thai IME, editing),
  // Enter sends it to the active tab as one paste + Enter. Draft kept per tab.
  const bar = document.createElement('div');
  bar.className = 'tinput';
  const box = document.createElement('textarea');
  box.rows = 10;                  // user: taller box, quick buttons capped at 2 rows above it
  box.placeholder = 'พิมพ์ตรงนี้ · Enter ส่ง · Shift+Enter ขึ้นบรรทัดใหม่ · Ctrl+V / ลากวาง รูปหรือไฟล์ได้หลายไฟล์';
  box.title = 'ตอนช่องว่าง: ↑ ↓ Esc Tab ส่งตรงเข้า terminal (เลือกเมนู · หยุด claude)';
  box.spellcheck = false;
  const stat = document.createElement('span');
  stat.className = 'tstat';
  const clearBtn = document.createElement('button');
  clearBtn.className = 'tclear';
  clearBtn.textContent = 'ล้าง';
  clearBtn.title = 'ล้างข้อความในช่องพิมพ์ (ไม่แตะ terminal)';
  const sendBtn = document.createElement('button');
  sendBtn.className = 'tsend';
  sendBtn.textContent = 'ส่ง';
  const viewSw = document.createElement('div');
  viewSw.className = 'tview';
  const viewBtns = [['chat', 'ข้อความ', 'แสดงเฉพาะข้อความที่จำเป็น (ค่าเริ่มต้น)'], ['term', 'Terminal', 'จอ terminal เต็ม (เมนู, สีเดิม, พิมพ์ตรง)']].map(([v, label, tip]) => {
    const b = document.createElement('button');
    b.dataset.v = v; b.textContent = label; b.title = tip;
    b.onclick = () => { setView(v); box.focus(); };
    viewSw.appendChild(b);
    return b;
  });
  const ctxEl = document.createElement('span');     // active tab's claude context use, from the statusline snapshot
  ctxEl.className = 'tctx';
  ctxEl.title = 'context ที่ใช้ไปของ claude ใน tab นี้ (จาก statusline)';
  const foot = document.createElement('div');
  foot.className = 'tfoot';
  // 📨 = this tab's messages go to its own Telegram topic and text typed there comes back here
  // (tgbridge.py + tools/telegram_router.py; per tab, off by default)
  const tgBtn = document.createElement('button');
  tgBtn.className = 'ttg co';
  tgBtn.textContent = '📨';
  let tgOn = new Set();
  const tgLoad = () => fetch('/api/tg').then(r => r.json()).then(r => { tgOn = new Set(r.on || []); drawTg(); }).catch(() => {});
  function drawTg() {
    const t = terms.get(active);
    tgBtn.hidden = !t;
    const on = !!t && tgOn.has(t.info.key);
    tgBtn.classList.toggle('on', on);
    tgBtn.title = on ? 'เชื่อม Telegram อยู่: คำตอบสุดท้าย + คำถามของ tab นี้ส่งไป topic ของโปรแกรม พิมพ์ที่นั่นได้ — กดเพื่อปิด'
      : 'ส่งข้อความของ tab นี้ไป Telegram (topic ของโปรแกรม) และพิมพ์ตอบจาก Telegram ได้ — กดเพื่อเปิด';
  }
  tgBtn.onclick = async () => {
    const t = terms.get(active);
    if (!t) return;
    const on = !tgOn.has(t.info.key);
    const r = await fetch('/api/tg/toggle', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ key: t.info.key, on }) }).then(x => x.json()).catch(() => null);
    if (r && r.ok) { tgOn = new Set(r.on); status(on ? '📨 เชื่อม Telegram แล้ว' : 'ปิดการเชื่อม Telegram แล้ว', 'ok'); }
    else status('❌ เปลี่ยนการเชื่อม Telegram ไม่ได้', 'err');
    drawTg();
  };
  tgLoad();
  foot.append(viewSw, ctxEl, tgBtn, stat, clearBtn, sendBtn);
  let lastMetrics = null;
  function drawCtx() {
    drawTg();
    const s = lastMetrics && lastMetrics.latest && lastMetrics.latest.sess && lastMetrics.latest.sess[active];
    const pct = s && typeof s.ctx === 'number' ? Math.round(s.ctx) : null;
    ctxEl.hidden = pct === null;
    if (pct === null) return;
    ctxEl.className = 'tctx' + (pct >= 80 ? ' hi' : pct >= 60 ? ' mid' : '');
    ctxEl.innerHTML = '<i style="width:' + Math.min(pct, 100) + '%"></i><span>context ' + pct + '%</span>';
  }
  bar.append(box, foot);
  col.appendChild(bar);
  // unsent text per tab, by project key in localStorage: survives F5, browser close, restart;
  // gone only on ล้าง / send / closing the tab with x
  const DRAFT_KEY = 'launcher.webterm.drafts';
  let draftData = {};
  try { draftData = JSON.parse(localStorage.getItem(DRAFT_KEY) || '{}') || {}; } catch (e) { draftData = {}; }
  // the old watch put its repair prompt here; the Launcher now repairs by itself (user, 2026-11-20)
  for (const k of Object.keys(draftData)) if (/^\[Launcher watch\]/.test(draftData[k])) delete draftData[k];
  const keyOf = id => { const t = terms.get(id); return t ? t.info.key : ''; };
  const saveDrafts = () => { try { localStorage.setItem(DRAFT_KEY, JSON.stringify(draftData)); } catch (e) { /* ignore */ } };
  const drafts = {
    get: id => draftData[keyOf(id)] || '',
    set: (id, v) => { const k = keyOf(id); if (!k) return; if (v) draftData[k] = v; else delete draftData[k]; saveDrafts(); },
    delete: id => { const k = keyOf(id); if (k && k in draftData) { delete draftData[k]; saveDrafts(); } },
  };

  // status row under the box: last thing that happened; falls back to the tab's state
  let statTimer = null;
  function idleStatus() {
    const t = terms.get(active);
    stat.className = 'tstat';
    stat.textContent = !t ? '' : t.info.alive ? 'พร้อม · ' + t.info.key + ' · ลากเลือก = copy · คลิกขวา = วาง'
      : 'tab นี้จบการทำงานแล้ว — ส่งไม่ได้';
  }
  // one throw in a timer callback skipped the rest of that callback on every tick (tab states,
  // message view) and nothing showed why: catch it, keep going, say it once per message
  // what this page saw goes to the Launcher's actions.log ("webterm diag ..."), so a frozen view
  // can be explained afterwards; the same kind+text at most once a minute
  const UA = /Edg\//.test(navigator.userAgent) ? 'Edge' : /Chrome\//.test(navigator.userAgent) ? 'Chrome' : 'other';
  const diagAt = new Map();
  function diag(kind, msg) {
    const k = kind + '|' + msg, now = Date.now();
    if (now - (diagAt.get(k) || 0) < 60000) return;
    diagAt.set(k, now);
    fetch('/api/webterm/diag', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ kind, msg, ua: UA }) }).catch(() => {});
  }
  const errSeen = new Set();
  function safe(where, fn) {
    try { return fn(); } catch (e) {
      const msg = where + ': ' + (e && e.message || e);
      console.error('[webterm]', msg, e);
      diag('js-error', msg + ' @ ' + String(e && e.stack || '').split('\n')[1]);
      if (!errSeen.has(msg)) { errSeen.add(msg); status('⚠️ หน้าเว็บผิดพลาด (' + msg + ') — แจ้ง Claude ได้', 'err'); }
    }
  }
  function status(msg, kind) {
    clearTimeout(statTimer);
    stat.className = 'tstat' + (kind ? ' ' + kind : '');
    stat.textContent = msg;
    if (kind !== 'busy') statTimer = setTimeout(idleStatus, kind === 'err' ? 8000 : 4000);
  }

  function send(t, data) {
    // a failed or timed-out key is said out loud, and the chain goes on with the next one
    t.queue = t.queue.then(() => post('input', { id: t.info.id, data })).then(r => {
      if (r && r.ok === false) throw new Error(r.error || 'rejected');
    }).catch(e => {
      const why = String(e && (e.name === 'TimeoutError' ? 'Launcher ไม่ตอบใน 8 วินาที' : e.message) || e);
      diag('send-fail', t.info.key + ': ' + why);
      status('❌ ส่งไม่ถึง Claude (' + why + ') — ตรวจหน้า Terminal แล้วส่งใหม่', 'err');
      t.sendFail = Date.now(); t.dirty = true;
    });
    return t.queue;
  }

  function grow() {
    if (!box.offsetParent) return;                 // hidden: nothing to measure yet
    col.style.setProperty('--inh', bar.offsetHeight + 'px');
  }

  function submit() {
    job.close(false);
    const t = terms.get(active);
    if (!t || !t.info.alive) { status('tab นี้จบการทำงานแล้ว — ส่งไม่ได้', 'err'); return; }
    const text = box.value.replace(/\r\n?/g, '\n');
    if (t.qaItem && text.trim()) {                     // claude's question open: a digit picks, text = own answer
      const qa = t.qaItem, s = qaState(t, qa), qi = Math.min(s.step, qa.ask.length - 1);
      if (qa.direct) {
        const n = /^\d$/.test(text.trim()) ? +text.trim() : 0;
        if (n && n <= qa.ask[qi].opts.length) dPick(t, qi, n); else dOwn(t, qi, text);
        box.value = ''; drafts.set(t.info.id, ''); grow();
        return;
      }
      qaReady(t, () => {
        if (/^\d$/.test(text.trim()) && +text.trim() <= qa.ask[qi].opts.length) qaPick(t, qi, +text.trim());
        else if (qaText(t, text)) {                  // own text: a bubble at once, gone when the transcript has the answer
          pendAdd(t, { text: flat(text), at: Date.now(), ans: qa.id || true });
          t.dirty = true;
        }
        if (terms.get(active) === t) box.value = '';
        drafts.delete(t.info.id); grow();
      });
      return;
    }
    if (t.act === 'noclaude' && view === 'chat' && text.trim()) {   // a prompt for claude would go to pwsh
      status('❌ Claude ไม่ได้รันอยู่ — กด ▶ เริ่ม claude ก่อน (คำสั่ง PowerShell พิมพ์ที่หน้า Terminal) ข้อความยังอยู่ในช่อง', 'err');
      t.dirty = true; renderChat(t, 'end');
      return;
    }
    if (!t.termOnly && text.trim()) watchTermOnly(t);   // a box that opened a moment ago must not swallow the prompt
    if (t.termOnly && text.trim() && !/^\d$/.test(text.trim())) {
      // a menu of choices: text + Enter would hit a choice by accident and hang claude (2026-11-19)
      const pm = parseChat(bufLines(t)), foot = pm.foot;
      // a menu with a search box or a text row ("> name"): type only, Enter is the user's (it could pick a row)
      if (foot && !t.waitHook && !/^\s*[❯>]\s*\d+\./m.test(pm.ask.join('\n')) && /⌕|^\s*> /m.test(pm.ask.join('\n'))) {
        send(t, flat(text));
        status('พิมพ์ลงช่องของเมนูแล้ว — กดปุ่ม Enter ใต้เมนูเพื่อยืนยัน', 'ok');
        box.value = ''; drafts.delete(active); grow();
        return;
      }
      const menu = t.askOpts > 0 || (foot && !t.waitHook) || /❯\s*\d+\.|Enter to select/i.test(screenTail(t, 16));
      if (menu) {
        status('⚠️ เมนูนี้เลือกได้อย่างเดียว — กดปุ่มตัวเลือกหรือเลข แล้วค่อยพิมพ์ข้อความ (ข้อความยังอยู่ในช่อง)', 'err');
        return;
      }
      send(t, flat(text));                           // a dialog with a text field (MCP input, folder name...)
      setTimeout(() => send(t, '\r'), 60);
      status('ส่งคำตอบเข้าเมนูของ Claude แล้ว', 'ok');
      box.value = ''; drafts.delete(active); grow();
      return;
    }
    if ((t.asking || t.termOnly) && /^\d$/.test(text.trim())) {         // answering a claude menu: the digit is a keypress
      send(t, text.trim());
      status('เลือกข้อ ' + text.trim(), 'ok');
      box.value = ''; drafts.delete(active); grow();
      return;
    }
    const used = /^\/([\w:.-]+)/.exec(text.trim());
    if (used) countCmd(used[1]);
    const local = LOCAL_CMD.test(text.trim());
    status(local ? text.trim() + ' เปิดแล้ว — กดปุ่ม Esc ใต้เมนูก่อนส่งข้อความต่อ'
      : text ? 'ส่งแล้ว ' + text.length + ' ตัวอักษร' : 'ส่ง Enter', 'ok');
    box.value = '';
    drafts.delete(active);
    hideMenu();
    grow();
    deliver(t, text);
  }
  // type a prompt into claude + Enter; resolves true once the Launcher took both
  function deliver(t, text) {
    const at = Date.now();
    // bracketed paste = claude / pwsh take the whole block as typed text, newlines included;
    // Enter goes separately a moment later so it submits instead of landing inside the paste
    if (text) send(t, '\x1b[200~' + text.replace(/\n/g, '\r') + '\x1b[201~');
    const done = new Promise(ok => setTimeout(() => send(t, '\r').then(() => ok(!(t.sendFail >= at))), text ? 60 : 0));
    if (text.trim() && !LOCAL_CMD.test(text.trim())) {   // bubble shows now, not when the transcript catches up
      pendAdd(t, { text: text.trim(), at });
      renderChat(t, 'end');
    }
    return done;
  }
  // why a prompt sent to this tab now would not reach claude as a prompt ('' = it would)
  function blocked(id) {
    const t = terms.get(id);
    if (!t || !t.info.alive) return 'จบการทำงานแล้ว';
    if (t.act === 'noclaude') return 'Claude ไม่ได้รัน';
    if (t.act === 'repair') return 'Launcher กำลังแก้ tab ที่ค้าง';
    // text + Enter would answer the question / pick a menu entry, not start a prompt
    if (t.act === 'ask' || termOnly(t) || C_DLG.test(screenRows(t, 8).join('\n'))) return 'รอคุณตอบคำถาม / มีเมนูเปิดอยู่';
    return '';
  }
  // broadcast.js queue: the tab's state worked out now, on the metrics just fetched
  function probe(id) {
    const t = terms.get(id);
    if (!t || !t.info.alive) return { gone: true };
    t.act = activityOf(t);
    return { act: t.act, why: blocked(id), spin: screenRows(t, 14).some(r => BUSY_RE.test(r)) };
  }
  async function sendText(id, raw) {                   // broadcast.js: one text to many tabs
    const why = blocked(id), text = String(raw).replace(/\r\n?/g, '\n');
    if (why) return { ok: false, error: why };
    return await deliver(terms.get(id), text) ? { ok: true } : { ok: false, error: 'ส่งไม่ถึง Launcher' };
  }

  // ---- quick "/" buttons above the box: the user's most-sent commands (counted per browser),
  // topped up with defaults. Click = send "/cmd" + whatever is in the box as its arguments.
  const QUICK_KEY = 'launcher.webterm.quick';
  const QUICK_DEF = ['xpcb', 'xshot', 'xtcb', 'handoff', 'compact', 'context', 'xautohandoff', 'xstophandoff', 'clear'];
  const QUICK_MAX = 10;
  const ARMED = new Set(['clear']);               // second click within 3 s (wipes the conversation)
  let quickUse = {};
  try { quickUse = JSON.parse(localStorage.getItem(QUICK_KEY) || '{}') || {}; } catch (e) { quickUse = {}; }
  // the quick "/" row is gone from the bar (user, 2026-11-18: chat like LINE / Telegram); commands
  // still come from typing "/" (autocomplete below). Its place: add image / add file + the state line.
  const quick = document.createElement('div');
  const tools = document.createElement('div');
  tools.className = 'ttools';
  const pickBtn = (icon, label, accept) => {
    const inp = document.createElement('input');
    inp.type = 'file'; inp.multiple = true; inp.hidden = true;
    if (accept) inp.accept = accept;
    inp.onchange = () => { const f = [...inp.files]; inp.value = ''; if (f.length) attach(f); };
    const b = document.createElement('button');
    b.className = 'tpick'; b.type = 'button';
    b.innerHTML = '<span>' + icon + '</span>' + label;
    b.title = label + ' — ไฟล์จะถูกแนบเป็น path ในช่องพิมพ์ (เหมือนวาง/ลากวาง)';
    b.onclick = () => inp.click();
    tools.append(b, inp);
  };
  pickBtn('🖼️', 'Image', 'image/*');
  pickBtn('📎', 'File', '');
  const stateEl = document.createElement('span');
  stateEl.className = 'tstate';
  tools.appendChild(stateEl);
  bar.insertBefore(tools, box);
  // what claude in the active tab is doing, in English, and for how long (user, 2026-11-18)
  const STATE_EN = { '': ['idle', 'Waiting for command'], busy: ['busy', 'Working · foreground'],
    bg: ['bg', 'Working · background'], ask: ['ask', 'Waiting for your answer'], noclaude: ['noclaude', 'Claude not running · PowerShell only'], repair: ['repair', 'Repairing'],
    quiet: ['quiet', 'Working · no output for a while'], auto: ['auto', 'Working · headless run'], hdead: ['hdead', 'Headless run died'] };
  function drawState() {
    const t = terms.get(active);
    if (!t) { stateEl.hidden = true; return; }
    stateEl.hidden = false;
    let [cls, text] = !t.info.alive ? ['dead', 'Session ended'] : STATE_EN[t.act || ''] || STATE_EN[''];
    if (cls === 'auto' && hlDirOf(t)) text += ' · ' + hlDirOf(t);
    const na = cls === 'bg' && (((lastMetrics && lastMetrics.latest && lastMetrics.latest.sess) || {})[t.info.id] || {}).agents;
    if (na) text += ' · ' + na + (na > 1 ? ' agents' : ' agent');
    const s = Math.max(0, Math.round((Date.now() - (t.actSince || Date.now())) / 1000));
    const el = s < 60 ? s + 's' : s < 3600 ? Math.floor(s / 60) + 'm ' + String(s % 60).padStart(2, '0') + 's'
      : Math.floor(s / 3600) + 'h ' + String(Math.floor(s % 3600 / 60)).padStart(2, '0') + 'm';
    stateEl.className = 'tstate st-' + cls;
    stateEl.innerHTML = '<i></i>' + text + '<b>' + el + '</b>';
    stateEl.title = 'สถานะของ claude ใน tab นี้ และเวลาที่อยู่ในสถานะนี้มาแล้ว';
  }
  // ---- voice (user, 2026-11-24; web/voice.js): 🎤 = speak into the box, edit, Enter sends;
  // 🗣️ สนทนา = hands-free: heard text is sent, the reply is read aloud, then it listens again;
  // 🔊 = read claude's finished replies aloud (per project, kept in this browser)
  const VREAD_KEY = 'launcher.webterm.voiceread';
  let vRead = new Set();
  try { vRead = new Set(JSON.parse(localStorage.getItem(VREAD_KEY) || '[]')); } catch (e) { vRead = new Set(); }
  let talkId = '';                 // tab in conversation mode ('' = off); only the shown tab can talk
  let talkMiss = 0;                // listens in a row that heard nothing
  let dictating = false;
  const vBtn = (icon, label, tip) => {
    const b = document.createElement('button');
    b.className = 'tpick tvoice'; b.type = 'button';
    b.innerHTML = '<span>' + icon + '</span>' + label;
    b.title = tip;
    tools.insertBefore(b, stateEl);
    return b;
  };
  const micBtn = vBtn('🎤', 'พูด', 'กดแล้วพูด (ไทย) ข้อความขึ้นในช่องพิมพ์ แก้ได้ แล้วกด Enter ส่ง — กดอีกครั้งเพื่อหยุดฟัง');
  const talkBtn = vBtn('🗣️', 'สนทนา', 'คุยต่อเนื่อง: พูดจบส่งให้ claude เลย อ่านคำตอบออกเสียง แล้วฟังต่อ — กดอีกครั้งเพื่อหยุด');
  const readBtn = vBtn('🔊', '', 'อ่านคำตอบของ claude ใน tab นี้ออกเสียง (ข้ามโค้ด/ตาราง/path) — กดขณะกำลังอ่าน = หยุดอ่าน');
  // 🧭 แบบงาน (user, 2026-12-31; web/jobpick.js): code or research, the command and its choices, written into the box
  const job = JobPick.mount({ bar, box, tools, before: tools.firstChild, active: () => active, commandsOf: id => commandsOf(id),
    changed: () => { if (active) drafts.set(active, box.value); hideMenu(); grow(); } });
  // the shortcut buttons on the Flow page (an iframe of the same origin; user, 2026-12-31)
  window.JobWays = { have: async () => active ? (await commandsOf(active)).map(c => c.name) : [], run: way => job.quick(way) };
  const readOn = t => !!t && (vRead.has(t.info.key) || talkId === t.info.id);
  function drawVoice() {
    const t = terms.get(active);
    for (const b of [micBtn, talkBtn, readBtn]) b.hidden = !t;
    if (!t) return;
    micBtn.hidden = talkBtn.hidden = !Voice.supported;
    readBtn.hidden = !Voice.canSpeak;
    micBtn.classList.toggle('on', dictating);
    talkBtn.classList.toggle('on', talkId === t.info.id);
    readBtn.classList.toggle('on', readOn(t));
  }
  const micErr = e => status(e === 'not-allowed' || e === 'service-not-allowed'
    ? '❌ ไม่ได้รับอนุญาตใช้ไมโครโฟน — กดรูปกุญแจที่แถบที่อยู่ แล้วอนุญาต Microphone'
    : e === 'network' ? '❌ ระบบฟังเสียงต่อเน็ตไม่ได้ (Edge ใช้ cloud ของ Microsoft)'
    : e === 'unsupported' ? '❌ browser นี้ฟังเสียงไม่ได้ — ใช้ Microsoft Edge' : '❌ ฟังเสียงไม่ได้: ' + e, 'err');
  micBtn.onclick = () => {
    if (dictating) { Voice.stopListening(false); return; }
    if (talkId) talkOff('');
    const t = terms.get(active);
    if (!t) return;
    const base = box.value && !/\s$/.test(box.value) ? box.value + ' ' : box.value;
    dictating = true; drawVoice();
    status('🎤 กำลังฟัง… พูดได้เลย', 'ok');
    const ok = Voice.listen({
      onText: s => { if (active === t.info.id) { box.value = base + s; grow(); } },
      onEnd: (s, err) => {
        dictating = false; drawVoice();
        if (active !== t.info.id) return;
        if (s) { box.value = base + s; drafts.set(active, box.value); grow(); status('🎤 ได้ข้อความแล้ว — แก้ได้ แล้วกด Enter ส่ง', 'ok'); }
        else if (!err || err === 'no-speech') status('🎤 ไม่ได้ยินเสียง', 'err');
        box.focus();
      },
      onError: micErr,
    });
    if (!ok) { dictating = false; drawVoice(); }
  };
  function talkOff(msg) {
    talkId = ''; talkMiss = 0;
    Voice.stopListening(true);
    Voice.stopSpeaking();
    drawVoice();
    if (msg) status(msg, 'ok');
  }
  function talkListen() {
    const t = terms.get(talkId);
    if (!t || active !== talkId) { talkOff(''); return; }
    status('🗣️ กำลังฟัง… พูดได้เลย (กด สนทนา เพื่อหยุด)', 'ok');
    Voice.listen({
      onText: s => { if (active === t.info.id) { box.value = s; grow(); } },
      onEnd: (s, err) => {
        if (talkId !== t.info.id) return;
        if (err === 'aborted') return;
        if (!s) {
          if (++talkMiss >= 3) { talkOff('🗣️ ไม่ได้ยินเสียง 3 ครั้ง — หยุดโหมดสนทนาแล้ว'); return; }
          talkListen();
          return;
        }
        talkMiss = 0;
        const d = (t.qaItem || t.asking || t.termOnly) ? Voice.digitOf(s) : '';
        box.value = d || s;
        t.talkWait = true;
        submit();
        status('🗣️ ส่งแล้ว — รอ claude ตอบ…', 'ok');
      },
      onError: e => { micErr(e); talkOff(''); },
    });
  }
  talkBtn.onclick = () => {
    const t = terms.get(active);
    if (!t) return;
    if (talkId === t.info.id) { talkOff('🗣️ หยุดโหมดสนทนาแล้ว'); return; }
    if (dictating) Voice.stopListening(true);
    talkId = t.info.id; talkMiss = 0;
    voiceBase(t);                                    // only replies from now on are read
    drawVoice();
    if (t.act === 'busy' || t.act === 'bg' || t.act === 'quiet') { t.talkWait = true; status('🗣️ claude ทำงานอยู่ — จะอ่านคำตอบเมื่อเสร็จ แล้วฟังต่อ', 'ok'); }
    else talkListen();
  };
  readBtn.onclick = () => {
    const t = terms.get(active);
    if (!t) return;
    if (Voice.speaking()) { Voice.stopSpeaking(); status('🔊 หยุดอ่านแล้ว', 'ok'); return; }
    if (vRead.has(t.info.key)) vRead.delete(t.info.key); else { vRead.add(t.info.key); voiceBase(t); }
    try { localStorage.setItem(VREAD_KEY, JSON.stringify([...vRead])); } catch (e) { /* ignore */ }
    status(vRead.has(t.info.key) ? '🔊 จะอ่านคำตอบของ tab นี้ออกเสียง' : '🔇 ปิดการอ่านออกเสียงแล้ว', 'ok');
    drawVoice();
  };
  // claude's last finished reply in the transcript: [key, text]
  function lastReply(t) {
    const b = txBlocks(t.tx || []);
    const last = b[b.length - 1];
    if (!last || last.type !== 'say') return [String(b.length), ''];
    const text = last.lines.join('\n');
    return [b.length + ':' + text.length, text];
  }
  function voiceBase(t) { if (t.tx) t.vSeen = lastReply(t)[0]; }
  // every second (metrics loop): read a newly finished reply of the shown tab
  function voiceTick() {
    const t = terms.get(active);
    if (!t || !readOn(t) || !t.tx) return;
    if (t.vSeen === undefined) { voiceBase(t); return; }        // never read old history
    if (t.act === 'busy' || t.act === 'bg' || t.act === 'quiet' || t.act === 'repair' || t.act === 'auto') {
      if (t.talkWait) t.talkBusy = true;
      return;
    }
    const [k, text] = lastReply(t);
    if (k === t.vSeen) { t.vCand = ''; return; }
    // metrics can say "idle" before the transcript poll has the final reply: act only on a last
    // block that stayed the same for 2.5 s (else a half reply is read, or it listens too early)
    if (k !== t.vCand) { t.vCand = k; t.vCandAt = Date.now(); return; }
    if (Date.now() - t.vCandAt < 2500) return;
    t.vSeen = k; t.vCand = '';
    const talking0 = talkId === t.info.id;
    if (!text) {                                   // turn ended with no text (tools only): listen again
      if (talking0 && t.talkWait && t.talkBusy) { t.talkWait = t.talkBusy = false; talkListen(); }
      return;
    }
    t.talkBusy = false;
    const talking = talkId === t.info.id;
    const tail = t.act === 'ask' ? '\nมีคำถามรอตอบบนจอ' + (talking ? ' พูดเลขข้อได้เลย' : '') : '';
    t.talkWait = false;
    status('🔊 กำลังอ่านคำตอบ…', 'ok');
    Voice.speak(text + tail, () => {
      if (talkId === t.info.id && active === t.info.id) talkListen();
      else idleStatus();
    });
  }

  function countCmd(name) {
    quickUse[name] = (quickUse[name] || 0) + 1;
    try { localStorage.setItem(QUICK_KEY, JSON.stringify(quickUse)); } catch (e) { /* ignore */ }
    drawQuick();
  }
  function drawQuick() {
    const names = [...new Set([...Object.keys(quickUse), ...QUICK_DEF])];
    names.sort((a, b) => (quickUse[b] || 0) - (quickUse[a] || 0) || QUICK_DEF.indexOf(a) - QUICK_DEF.indexOf(b));
    quick.replaceChildren(...names.slice(0, QUICK_MAX).map(name => {
      const b = document.createElement('button');
      b.textContent = '/' + name;
      b.className = ARMED.has(name) ? 'warn' : '';
      b.title = (ARMED.has(name) ? 'กด 2 ครั้งเพื่อยืนยัน · ' : '') + 'ส่ง /' + name + ' (ข้อความในช่องพิมพ์ = ต่อท้ายเป็นรายละเอียด)' + (quickUse[name] ? ' · ใช้แล้ว ' + quickUse[name] + ' ครั้ง' : '');
      b.onclick = () => {
        if (ARMED.has(name) && !(b.armed && Date.now() - b.armed < 3000)) {
          b.armed = Date.now(); b.classList.add('armed'); status('กด /' + name + ' อีกครั้งเพื่อยืนยัน', 'err');
          setTimeout(() => { b.armed = 0; b.classList.remove('armed'); }, 3000);
          return;
        }
        const rest = box.value.trim();
        box.value = '/' + name + (rest ? ' ' + rest : '');
        submit();
      };
      return b;
    }));
  }
  drawQuick();

  // ---- "/" autocomplete: the commands claude accepts in this tab's folder (built-ins, skills,
  // ~/.claude + project commands). Up/Down pick, Tab fills in the full name, Enter fills in and
  // sends, Esc hides.
  const menu = document.createElement('div');
  menu.className = 'tmenu';
  menu.hidden = true;
  bar.appendChild(menu);
  const cmdCache = new Map();      // session id -> Promise<[{name, desc, src}]>
  let shown = [], pick = 0, menuOff = '';   // menuOff = text the user dismissed the menu on
  const SRC = { project: 'project', user: 'user', 'built-in': '' };
  function commandsOf(id) {
    if (!cmdCache.has(id)) {
      cmdCache.set(id, fetch('/api/webterm/commands?id=' + encodeURIComponent(id)).then(r => r.json())
        .then(r => r.ok ? r.commands : []).catch(() => { cmdCache.delete(id); return []; }));
    }
    return cmdCache.get(id);
  }
  function hideMenu() { menu.hidden = true; shown = []; }
  function drawMenu() {
    menu.replaceChildren();
    if (!shown.length) {
      const n = document.createElement('div');
      n.className = 'none';
      n.textContent = 'ไม่พบคำสั่ง';
      menu.appendChild(n);
    }
    shown.forEach((c, i) => {
      const row = document.createElement('div');
      row.className = 'mi' + (i === pick ? ' on' : '');
      const b = document.createElement('b'); b.textContent = '/' + c.name;
      const s = document.createElement('span'); s.textContent = c.desc || '';
      const k = document.createElement('i'); k.textContent = SRC[c.src] || '';
      row.append(b, s, k);
      row.onmousedown = ev => { ev.preventDefault(); pick = i; complete(); };
      menu.appendChild(row);
    });
    // sit on top of the box just under the first line, never taller than the box
    const lh = parseFloat(getComputedStyle(box).lineHeight) || 23;
    const top = box.offsetTop + 8 + lh;
    menu.style.top = top + 'px';
    menu.style.maxHeight = Math.max(60, box.offsetTop + box.offsetHeight - top - 6) + 'px';
    menu.hidden = false;
    const on = menu.children[pick];
    if (on && on.scrollIntoView) on.scrollIntoView({ block: 'nearest' });
  }
  async function updateMenu() {
    const v = box.value;
    const m = /^\/(\S*)$/.exec(v);
    if (!m || box.selectionStart !== v.length || v === menuOff || !active) { hideMenu(); return; }
    const id = active;
    const all = await commandsOf(id);
    if (box.value !== v || active !== id) return;             // typed on while loading
    shown = matchCmds(all, m[1]);
    pick = 0;
    drawMenu();
  }
  function matchCmds(all, typed) {                     // name starts with it, contains it, then the description
    const q = typed.toLowerCase();
    const a = [], b = [], c = [];
    for (const cmd of all) {
      const n = cmd.name.toLowerCase();
      if (n.startsWith(q)) a.push(cmd);
      else if (n.includes(q)) b.push(cmd);
      else if (q.length > 1 && (cmd.desc || '').toLowerCase().includes(q)) c.push(cmd);
    }
    return [...a, ...b, ...c].slice(0, 200);
  }
  function complete() {
    const c = shown[pick];
    if (!c) return;
    box.value = '/' + c.name + ' ';
    box.selectionStart = box.selectionEnd = box.value.length;
    hideMenu();
    if (active) drafts.set(active, box.value);
    status('/' + c.name + (c.desc ? ' · ' + c.desc : ''), 'ok');
  }
  box.addEventListener('blur', () => setTimeout(hideMenu, 100));
  box.addEventListener('click', updateMenu);

  const PASS = { ArrowUp: '\x1b[A', ArrowDown: '\x1b[B', Escape: '\x1b', Tab: '\t' };
  box.addEventListener('keydown', e => {
    if (e.isComposing || e.keyCode === 229) return;              // Thai IME still composing
    if (!menu.hidden && shown.length && !e.ctrlKey && !e.altKey) {
      const n = shown.length;
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        pick = (pick + (e.key === 'ArrowDown' ? 1 : n - 1)) % n;
        drawMenu();
        return;
      }
      if (e.key === 'Tab' || (e.key === 'Enter' && !e.shiftKey)) {
        e.preventDefault();
        // Tab fills the picked name in (to add arguments); Enter fills it in and sends at once,
        // even on a part-typed name - one Enter, not two (user, 2026-11-24)
        complete();
        if (e.key === 'Enter') { box.value = box.value.trimEnd(); submit(); }
        return;
      }
    }
    if (!menu.hidden && e.key === 'Escape') { e.preventDefault(); menuOff = box.value; hideMenu(); return; }
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); hideMenu(); submit(); return; }
    const t = terms.get(active);
    if (t && !box.value && PASS[e.key] && !e.ctrlKey && !e.altKey) {   // empty box: menus / interrupt
      e.preventDefault();
      send(t, PASS[e.key]);
    }
  });
  // Ctrl+V of files (Explorer copy, screenshots) or drag-drop: upload each into the tab's temp
  // folder and put the saved paths into the box; claude attaches images from pasted paths.
  async function attach(files) {
    const t = terms.get(active);
    if (!t || !files.length) return;
    const id = t.info.id, paths = [], fails = [];
    bar.classList.add('busy');
    let i = 0;
    for (const f of files) {
      status('กำลังอัปโหลด ' + (++i) + '/' + files.length + ' · ' + (f.name || 'รูป'), 'busy');
      const name = f.name && f.name !== 'image.png' ? f.name
        : 'paste-' + new Date().toISOString().replace(/\D/g, '').slice(0, 14) + '.' + ((f.type.split('/')[1] || 'bin').replace('jpeg', 'jpg'));
      const r = await fetch('/api/webterm/upload?id=' + encodeURIComponent(id) + '&name=' + encodeURIComponent(name), {
        method: 'POST', headers: { 'X-Launcher': '1', 'Content-Type': 'application/octet-stream' }, body: f,
      }).then(x => x.json()).catch(e => ({ ok: false, error: e.message }));
      if (r.ok) paths.push(r.path); else fails.push(name + ': ' + r.error);
    }
    bar.classList.remove('busy');
    if (paths.length) {
      const ins = paths.join(' ') + ' ';
      const a = box.selectionStart, b = box.selectionEnd, v = box.value;
      const pre = a && !/\s$/.test(v.slice(0, a)) ? ' ' : '';
      if (active === id) {
        box.value = v.slice(0, a) + pre + ins + v.slice(b);
        box.selectionStart = box.selectionEnd = a + pre.length + ins.length;
        drafts.set(id, box.value);
        box.focus();
      } else drafts.set(id, (drafts.get(id) || '') + ' ' + ins);
    }
    if (fails.length) { status('แนบไม่สำเร็จ ' + fails.length + ' ไฟล์: ' + fails.join(' · '), 'err'); onFail(fails); }
    else status('แนบแล้ว ' + paths.length + ' ไฟล์', 'ok');
  }
  // right-click on the terminal / message view = paste (Windows Terminal habit, user 2026-11-21):
  // the clipboard goes into the input box at the caret, never straight to claude, so nothing is
  // sent by accident; an image on the clipboard is attached like Ctrl+V
  async function pasteClip() {
    if (!terms.get(active)) return;
    try {
      if (navigator.clipboard.read) {
        const items = await navigator.clipboard.read();
        const imgs = [];
        for (const it of items) {
          const ty = it.types.find(x => x.startsWith('image/'));
          if (ty) imgs.push(new File([await it.getType(ty)], 'image.png', { type: ty }));
        }
        if (imgs.length) { attach(imgs); return; }
      }
      const text = (await navigator.clipboard.readText()).replace(/\r\n?/g, '\n');
      if (!text) { status('clipboard ว่าง', 'err'); return; }
      const a = box.selectionStart, b = box.selectionEnd, v = box.value;
      box.value = v.slice(0, a) + text + v.slice(b);
      box.selectionStart = box.selectionEnd = a + text.length;
      drafts.set(active, box.value);
      grow();
      box.focus();
      status('วางแล้ว ' + text.length + ' ตัวอักษร — กด ส่ง เมื่อพร้อม', 'ok');
    } catch (err) {
      status('วางไม่ได้ — browser ไม่อนุญาตอ่าน clipboard (กด อนุญาต ที่ไอคอนแม่กุญแจข้าง URL) หรือใช้ Ctrl+V ในช่องพิมพ์', 'err');
    }
  }
  // files from a paste: .files first, else .items of kind 'file' (some sources fill only items)
  function clipFiles(cd) {
    if (!cd) return [];
    const files = [...(cd.files || [])];
    if (files.length) return files;
    return [...(cd.items || [])].filter(it => it.kind === 'file').map(it => it.getAsFile()).filter(Boolean);
  }
  box.addEventListener('paste', e => {
    const files = clipFiles(e.clipboardData);
    if (!files.length) {                                         // plain text: normal paste
      const cd = e.clipboardData;
      if (cd && ![...(cd.types || [])].some(x => x === 'text/plain' || x === 'text/html'))
        status('วางไม่ได้ — clipboard ไม่มีข้อความหรือรูปที่ browser อ่านได้ (' + ([...(cd.types || [])].join(', ') || 'ว่าง') + ')', 'err');
      return;
    }
    e.preventDefault();
    attach(files);
  });
  // Ctrl+V with focus outside the input box (message view, terminal): a pasted image/file still
  // goes to the active tab's box instead of being dropped silently (user 2026-11-21)
  document.addEventListener('paste', e => {
    if (e.target === box || !terms.get(active) || bar.offsetParent === null) return;
    const tg = e.target.closest ? e.target : null;               // xterm's own helper textarea counts as terminal
    if (tg && tg.closest('textarea, input, [contenteditable]') && !tg.closest('.xterm')) return;
    const files = clipFiles(e.clipboardData);
    if (!files.length) return;
    e.preventDefault();
    e.stopPropagation();
    box.focus();
    attach(files);
  }, true);
  bar.addEventListener('dragover', e => { e.preventDefault(); bar.classList.add('drop'); });
  bar.addEventListener('dragleave', () => bar.classList.remove('drop'));
  bar.addEventListener('drop', e => {
    e.preventDefault();
    bar.classList.remove('drop');
    attach([...(e.dataTransfer && e.dataTransfer.files || [])]);
  });
  box.addEventListener('input', () => { if (active) drafts.set(active, box.value); grow(); updateMenu(); });
  sendBtn.onclick = () => { submit(); box.focus(); };
  clearBtn.onclick = () => {
    box.value = '';
    hideMenu();
    if (active) drafts.delete(active);
    status('ล้างแล้ว', 'ok');
    box.focus();
  };
  new ResizeObserver(() => col.style.setProperty('--inh', bar.offsetHeight + 'px')).observe(bar);

  function activate(id) {
    if (id && !terms.has(id)) id = '';
    if (talkId && talkId !== id) talkOff('');      // conversation belongs to the tab on screen
    if (dictating) Voice.stopListening(true);
    active = id;
    hideMenu();
    box.value = drafts.get(id) || '';
    grow();
    idleStatus();
    drawCtx();
    want = '';
    try { localStorage.setItem(ACTIVE_KEY, id ? terms.get(id).info.key : ''); } catch (e) { /* ignore */ }
    list.hidden = !!id;
    wrap.hidden = !id;
    for (const [k, t] of terms) t.el.hidden = k !== id;
    setView(view);
    if (id) {
      const t = terms.get(id);
      requestAnimationFrame(() => { layout(); box.focus(); });
    }
    drawVoice();
    onChange();
  }

  function onSessions(listInfo) {
    const ids = new Set(listInfo.map(s => s.id));
    for (const [id, t] of terms) {
      if (ids.has(id)) continue;
      t.term.dispose(); t.el.remove(); t.chat.remove(); t.over.remove(); terms.delete(id);
    }
    for (const info of listInfo) {
      const t = terms.get(info.id) || make(info);
      if (t.info.alive && !info.alive) t.term.write('\r\n\x1b[90m[' + tr('จบการทำงานแล้ว — ปิด tab นี้ได้') + ']\x1b[0m\r\n');
      const ended = t.info.alive && !info.alive;
      t.info = info;
      if (ended && info.id === active) idleStatus();
    }
    const back = want && [...terms.values()].find(t => t.info.key === want);
    if (back) activate(back.info.id);
    else if (active && !terms.has(active)) activate('');
    else onChange();
    if (!checked) { checked = true; autoRestore(listInfo.length); }
  }

  // first page after a Launcher restart: reopen the tabs that were open when it stopped
  async function autoRestore(n) {
    const r = await fetch('/api/webterm').then(x => x.json()).catch(() => null);
    last = r && r.last;
    if (!n && last && last.open) await restore(true);
    onChange();
  }

  async function restore(auto) {
    const r = await post('restore', { auto: !!auto, cols: 120, rows: 32 }).catch(e => ({ ok: false, fails: [e.message] }));
    if (r.fails && r.fails.length) onFail(r.fails);
    return r;
  }
  let onFail = () => {};
  let onClosed = () => {};

  function onOut(c) {
    const t = terms.get(c.id);
    if (!t) return;
    let data = c.data;
    if (c.off < t.off) data = data.slice(t.off - c.off);      // overlap after a reconnect
    if (!data) return;
    t.term.write(data, () => { t.dirty = true; });   // xterm parses later: redraw once the buffer holds it
    t.dirty = true;
    t.off = c.off + c.data.length;
  }

  // a stream that went silent without an error (Chrome after a tab freeze / sleep / network
  // change: the socket is half-open, EventSource stays OPEN) froze the message view until F5
  // (user, 2026-11-24). Keepalives are SSE comments the page cannot see, so after STREAM_QUIET
  // with no event the page reconnects itself; offsets make that lossless.
  const STREAM_QUIET = 45000;
  let esAt = 0;
  function connect() {
    if (es) return;
    const o = [...terms].map(([id, t]) => id + ':' + t.off).join(',');
    es = new EventSource('/api/webterm/stream?o=' + encodeURIComponent(o));
    esAt = Date.now();
    es.addEventListener('sessions', e => { esAt = Date.now(); seen(); safe('sessions', () => onSessions(JSON.parse(e.data))); });
    es.addEventListener('out', e => { esAt = Date.now(); seen(); safe('out', () => onOut(JSON.parse(e.data))); });
    es.addEventListener('ka', () => { esAt = Date.now(); seen(); });      // server heartbeat every 5 s
    es.onerror = () => {                   // reconnect ourselves so the offsets are current
      diag('stream-error', 'readyState=' + (es && es.readyState) + ', online=' + navigator.onLine);
      disconnect();
      retry = setTimeout(connect, 1500);
    };
  }

  function disconnect() {
    clearTimeout(retry);
    if (es) { es.close(); es = null; }
  }
  function reconnectIfQuiet(ms) {
    if (!es || Date.now() - esAt < ms) return;
    diag(ms === STREAM_QUIET ? 'stream-quiet' : 'stream-wake', 'no event for ' + Math.round((Date.now() - esAt) / 1000) +
      ' s, readyState=' + es.readyState + ', hidden=' + document.hidden);
    disconnect();
    connect();
    for (const t of terms.values()) t.dirty = true;
  }
  setInterval(() => reconnectIfQuiet(STREAM_QUIET), 5000);
  // nothing heard for 5 s (claude idle = no stream events) -> ask the Launcher directly
  let pinging = false;
  setInterval(() => {
    const now = Date.now();
    if (!pinging && !document.hidden && now - okAt > 5000) {
      pinging = true;
      fetch('/api/webterm', { cache: 'no-store', signal: AbortSignal.timeout(5000) })
        .then(r => { if (r.ok) seen(); }, () => {}).finally(() => { pinging = false; });
    }
    const down = Date.now() - okAt > LINK_BAD;
    if (down !== linkDown) {
      // redraw on both edges: on link-up nothing else marked the views dirty, so the red
      // "ขาดการติดต่อ … 0 วินาที" box stayed on screen after the link was back (2026-12-14)
      for (const t of terms.values()) t.dirty = true;
      linkDown = down;
      if (down) {
        diag('link-down', 'no answer for ' + Math.round((Date.now() - okAt) / 1000) + ' s, online=' + navigator.onLine);
        status('❌ ขาดการติดต่อ Launcher — หน้านี้ไม่อัปเดต', 'err');
      } else {
        diag('link-up', 'back');
        status('✅ ติดต่อ Launcher ได้แล้ว — อัปเดตต่อ', 'ok');
        disconnect(); connect();                    // the stream may have died with it: offsets make this lossless
      }
    }
    if (linkDown || down) for (const t of terms.values()) t.dirty = true;   // the banner's seconds count up
  }, 1000);
  // back from a frozen / hidden tab or a network change: don't wait out the full quiet period
  const wake = () => { if (document.visibilityState !== 'hidden') reconnectIfQuiet(8000); };
  document.addEventListener('visibilitychange', wake);
  document.addEventListener('resume', wake);
  window.addEventListener('pageshow', wake);
  window.addEventListener('online', wake);

  async function open(keys) {
    const fails = [];
    let last = '';
    for (const key of keys) {
      const r = await post('open', { project: key, cols: 120, rows: 32 }).catch(e => ({ ok: false, error: e.message }));
      if (r.ok) {
        last = r.session.id;
        if (!terms.has(last)) make(r.session);
      } else fails.push(key + ': ' + r.error);
    }
    if (last) activate(last);
    return fails;
  }

  async function close(id) {
    const t = terms.get(id);
    if (t && t.info.alive && !confirmClose(t)) return;
    const key = t && t.info.key;
    await post('close', { id }).then(() => { if (key) onClosed(key); }).catch(() => {});
    drafts.delete(id);                                 // x = clear this tab's data
    if (t) { t.term.dispose(); t.el.remove(); t.chat.remove(); t.over.remove(); terms.delete(id); }
    if (active === id) activate(''); else onChange();
  }

  // the close button already sits on the tab; a running claude asks once via an inline state
  function confirmClose(t) {
    if (t.armed && Date.now() - t.armed < 4000) return true;
    t.armed = Date.now();
    onChange();
    setTimeout(() => { t.armed = 0; onChange(); }, 4000);
    return false;
  }

  // ---- what claude is doing in each tab, read off the bottom of its screen once a second:
  // 'busy' = working on a turn (spinner line "… (12s · esc to interrupt)"),
  // 'bg'   = turn finished but background agents / shells / tasks still run (footer "· 1 agent")
  // spinner = "<glyph> <Verb>… (12s · …)"; the finished line "✻ Cogitated for 3m" has no "…"
  const BUSY_RE = /esc to interrupt|…\s*\(\s*\d+\s*[smh]|^[^\w\s]{0,2}\s*[A-Z][A-Za-z-]+…/;
  // footer counters only ("· 1 shell"), not prose like "ran 1 shell command". "← 2 agents" is NOT
  // this tab's: it counts the background sessions of the whole machine (`claude agents`), the same in
  // every tab (app-n idle since 08:37 but "Working · background", 2026-12-24). The tab's own
  // agents are the rows under the footer: "● main" / "◯ programmer 1h 37m".
  const BG_RE = /(?:^|[·↓]\s*)\d+\s+(?:background\s+)?(?:agents?|tasks?|shells?|bash(?:es)?)\b(?!\s+command)|[●◯○]\s*main\s+[●◯○]/i;
  // everything under the input line, top to bottom, as one string: status lines push the counter
  // past the bottom 4 rows and narrow tabs wrap it ("← 2" / "agents ·") - the tab showed green
  // "Waiting for command" while 2 agents ran (app-a, 2026-12-13)
  function footerOf(rows) {
    const i = rows.findIndex(r => /^[>❯](\s|$)/.test(r));
    return (i > 0 ? rows.slice(0, i) : rows.slice(0, 6)).reverse().join(' ');
  }
  function screenRows(t, n) {
    const b = t.term.buffer.active, out = [];
    for (let y = b.baseY + t.term.rows - 1; y >= b.baseY && out.length < n; y--) {
      const line = b.getLine(y);
      const s = line ? line.translateToString(true).trim() : '';
      if (s) out.push(s);
    }
    return out;                                    // bottom first
  }
  // claude's transcript says whether the turn is open (metrics 'turn', webterm.py turn_state);
  // the screen copy only decides when the transcript has nothing to say. A 'run' with no write
  // for TURN_STALE s and no spinner on screen is taken as over (crash / kill mid-turn).
  const TURN_STALE = 600;
  function activityOf(t) {
    const m0 = lastMetrics && lastMetrics.latest && lastMetrics.latest.sess && lastMetrics.latest.sess[t.info.id];
    if (!(m0 && m0.repair)) t.repair = null;
    if (!t.info.alive) return m0 && m0.repair ? 'repair' : '';
    const rows = screenRows(t, 14);
    const m = lastMetrics && lastMetrics.latest && lastMetrics.latest.sess && lastMetrics.latest.sess[t.info.id];
    const spin = rows.some(r => BUSY_RE.test(r));
    // the Launcher is repairing a stuck tab by itself (Esc + prompt sent for you): black until that turn ends
    if (m && m.repair) { t.repair = m.repair; return 'repair'; }
    // the tab's process tree has no claude (only pwsh): a few seconds' grace while it starts
    if (m && m.claude === false && (m.uptime ?? 99) > 8 && !spin) return 'noclaude';
    // waiting on your answer: pink until claude gets it - the hook's .ask file (every tab), or the
    // question panel this page last drew (works before a server restart; an idle turn clears it)
    if ((m && m.ask) || (t.asking && !(m && m.turn === 'idle'))) return 'ask';
    if (m && m.turn === 'run' && (spin || (m.txAge ?? 0) < TURN_STALE)) return 'busy';
    if (!(m && m.turn) && spin) return 'busy';
    if ((m && m.agents) || BG_RE.test(footerOf(rows))) return 'bg';   // agents: from their transcripts, the rows scroll away
    const h = headlessOf(m);
    if (h) return h;
    // the turn is still open (no reply yet) but no spinner and no transcript write for a while:
    // a long tool / subagent wait. Not idle - blue, so green only ever means "waiting for you" (user, 2026-11-19)
    if (m && m.turn === 'run') return 'quiet';
    return '';
  }
  // the project's unattended `autohandoff.py run` (claude -p, never on this screen): cyan while
  // it lives; red outline when it died without its closing line, until this tab is used again
  // a run of ANOTHER project that this tab launched (webterm.headless_state 'dir'): its folder name
  function hlDirOf(t) {
    const m = lastMetrics && lastMetrics.latest && lastMetrics.latest.sess && lastMetrics.latest.sess[t.info.id];
    const d = m && m.headless && m.headless.pid && m.headless.dir;
    return d ? d.split(/[\\/]/).pop() : '';
  }
  function headlessOf(m) {
    const hl = m && m.headless;
    if (!hl) return '';
    if (hl.pid) return 'auto';
    const usedAt = m.txAge != null ? Date.now() / 1000 - m.txAge : 0;
    return hl.dead && usedAt < hl.dead - 5 ? 'hdead' : '';    // 5 s: both dates are whole seconds
  }
  setInterval(() => {
    let changed = false;
    for (const t of terms.values()) safe('state', () => {
      const a = activityOf(t);
      // dirty too: the message view hides the turn while busy, and once claude finishes no more
      // output arrives to redraw it - the finished reply stayed hidden until the next prompt
      if (a !== (t.act || '')) { t.act = a; t.actSince = Date.now(); t.dirty = true; changed = true; }
      if (!t.actSince) t.actSince = Date.now();
    });
    if (changed) safe('change', onChange);
    safe('draw', drawState);
    safe('voice', drawVoice);
    safe('job', job.tick);
    safe('voice', voiceTick);
  }, 1000);

  window.addEventListener('resize', layout);
  let layoutTimer = null;                            // dragging the splitter fires this a lot
  new ResizeObserver(() => { clearTimeout(layoutTimer); layoutTimer = setTimeout(layout, 60); }).observe(col);

  return {
    connect, disconnect, open, close, activate,
    blocked, probe, sendText, commandsOf, matchCmds,   // broadcast.js
    restore: () => restore(false),
    get last() { return last; },
    set onFail(fn) { onFail = fn; },
    set onClosed(fn) { onClosed = fn; },               // key: its program and services are being stopped
    get active() { return active; },
    setMetrics: m => { lastMetrics = m; drawCtx(); },   // fed by termview.js's metrics poll
    sessions: () => [...terms.values()].map(t => ({ ...t.info, armed: !!t.armed, act: t.act || '', hlDir: hlDirOf(t) })),
    openKeys: () => new Set([...terms.values()].filter(t => t.info.alive).map(t => t.info.key)),
    set onChange(fn) { onChange = fn; },
    setFont: px => {
      termFont = px;
      for (const t of terms.values()) t.term.options.fontSize = px;
      requestAnimationFrame(layout);
    },
    retheme: () => { for (const t of terms.values()) { t.term.options.theme = theme(); t.term.options.minimumContrastRatio = contrast(); } },
    _parseLines: lines => parseChat(lines),
    // tests: write into this page's xterm copy only (never reaches the session)
    _feed: (id, text) => { const t = terms.get(id); if (t) { t.term.reset(); t.term.write(text, () => { t.dirty = true; renderChat(t, 'end'); }); } },
    _parse: id => { const t = terms.get(id); return t ? { lines: bufLines(t), parsed: parseChat(bufLines(t)) } : null; },
    paneChanged: () => { const t = terms.get(active); if (t) renderChat(t, true); },   // Flow <-> เว็บ in the right pane
    get view() { return view; },
  };
})();
