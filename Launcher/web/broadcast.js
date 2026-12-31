'use strict';
// ☰ เมนู → 📣 ส่งคำสั่ง (user, 2026-12-23): one text to every open web tab, or only the ticked ones.
// "/" lists the commands of the ticked programs; Enter or Tab fills the full name in (never sends),
// Enter with the list closed sends. Tabs that cannot take a prompt now say why and are skipped.
// Several commands (every line that starts with "/command" begins a new one) go one at a time per
// tab: the next leaves only when claude has finished the one before. The queue lives in this page.
const Broadcast = (() => {
  // wipes or ends a conversation in many tabs at once: asks a second time
  const RISKY = /^\/(clear|new|reset|exit|quit|logout)\b/i;
  const ACT = { busy: 'กำลังทำงาน — เข้าคิวรอ', quiet: 'กำลังทำงาน — เข้าคิวรอ', bg: 'มีงาน background', auto: 'autohandoff ทำงานอยู่' };

  // commands of several programs as one list; n = how many of them have it
  function mergeCmds(lists) {
    const by = new Map();
    for (const list of lists) for (const c of list) {
      const m = by.get(c.name);
      if (m) m.n++; else by.set(c.name, { name: c.name, desc: c.desc, n: 1 });
    }
    return [...by.values()].sort((a, b) => a.name < b.name ? -1 : 1);
  }

  // "/handoff\n/clear" -> two commands; other lines belong to the command above them
  function splitCmds(text) {
    const out = [];
    for (const line of text.replace(/\r\n?/g, '\n').split('\n')) {
      if (!out.length || /^\/[\w:.-]+(\s|$)/.test(line)) out.push(line); else out[out.length - 1] += '\n' + line;
    }
    return out.map(s => s.trim()).filter(Boolean);
  }

  const SETTLE = 5000;             // idle this long after a turn = finished (a queued prompt starts at once)
  const UNSEEN = 20000;            // never seen working: a local command (/model...) or a very short turn
  const HOOKS = 120000;            // spinner on screen but no turn in the transcript yet (slow hooks)
  // what a tab's queue does now: 'send' its next command, 'wait' for the tab, 'run' = the last one still works
  function nextMove(q, s, now) {
    if (s.gone) return 'gone';
    if (q.hold) return 'hold';
    const working = !!s.why || ['busy', 'quiet', 'ask', 'repair'].includes(s.act);
    if (!q.sentAt) return working ? 'wait' : 'send';
    if (working) { q.seen = true; q.idleAt = 0; return 'run'; }
    if (!q.seen && s.spin && now - q.sentAt < HOOKS) return 'run';
    if (!q.idleAt) q.idleAt = now;
    return (q.seen ? now - q.idleAt >= SETTLE : now - q.sentAt >= UNSEEN) ? 'send' : 'run';
  }
  // before a command that wipes the conversation: did the one before really end with a reply?
  function finishedWell(items, prev, sentAt) {
    const norm = s => String(s).replace(/\s+/g, ' ').trim();
    const last = items[items.length - 1], user = items.filter(i => i.type === 'user').pop();
    return !!user && norm(user.text).includes(norm(prev).slice(0, 30)) && (Date.parse(user.ts) || 0) >= sentAt - 5000 &&
      last.type === 'say' && !/^(API Error|You've hit your|Claude (AI )?usage limit|Prompt is too long|Credit balance)/mi.test(last.text);
  }

  const $ = id => document.getElementById(id);
  const dlg = $('bc'), box = $('bc-text'), menu = $('bc-menu'), listEl = $('bc-list'), all = $('bc-all');
  const go = $('bc-go'), stat = $('bc-status'), pill = $('bc-pill');
  const queues = new Map();        // session id -> {key, steps (not sent yet), prev, sentAt, seen, idleAt, hold}
  let off = new Set();             // unticked session ids (a tab opened meanwhile starts ticked)
  let cmds = new Map();            // session id -> commands
  let shown = [], pick = 0, dismissed = '', armed = '', busy = false, timer = null, sig = '', run = 0;

  const usable = () => WebTerm.sessions().filter(s => !WebTerm.blocked(s.id));
  const targets = () => usable().filter(s => !off.has(s.id));

  function say(msg, kind) { stat.className = 'gh-status' + (kind ? ' ' + kind : ''); stat.textContent = msg; }

  // ---- one command at a time per tab
  const short = s => s.length > 40 ? s.slice(0, 40) + '…' : s;
  function queueNote(q) {
    const left = q.steps.map(short).join(' → ');
    if (q.hold) return '⏸ ' + q.hold + ' · ค้าง: ' + left;
    return q.sentAt ? '⏳ รอ ' + short(q.prev) + ' จบ → ' + left : '⏳ รอโปรแกรมว่าง → ' + left;
  }
  function enqueue(s, steps) {
    const q = queues.get(s.id);
    if (q) q.steps.push(...steps);
    else queues.set(s.id, { key: s.key, steps: [...steps], prev: '', sentAt: 0, seen: false, idleAt: 0, hold: '' });
  }
  function drawPill() {
    const n = [...queues.values()].reduce((a, q) => a + q.steps.length, 0);
    const held = [...queues.values()].some(q => q.hold);
    pill.hidden = !n;
    pill.classList.toggle('held', held);
    pill.textContent = (held ? '⏸ คำสั่งหยุดรอคุณ ' : '📣 รอส่งอีก ') + n + ' คำสั่ง';
    pill.title = [...queues.values()].map(q => q.key + ': ' + queueNote(q)).join('\n');
    if (!dlg.hidden) drawList(false);
  }
  async function step(id, q) {
    const mv = nextMove(q, WebTerm.probe(id), Date.now());
    if (mv === 'gone') {
      queues.delete(id);
      toast(q.key + ': tab ปิดแล้ว — ไม่ได้ส่ง ' + q.steps.map(short).join(', '), true);
      return;
    }
    if (mv !== 'send') return;
    const text = q.steps[0];
    if (q.sentAt && !q.sure && RISKY.test(text)) {
      const r = await fetch('/api/webterm/transcript?id=' + encodeURIComponent(id), { signal: AbortSignal.timeout(10000) })
        .then(x => x.json()).catch(() => null);
      if (!queues.has(id)) return;                              // cancelled meanwhile
      if (!r || !r.ok || !finishedWell(r.items || [], q.prev, q.sentAt)) {
        q.hold = 'ไม่แน่ใจว่า ' + short(q.prev) + ' ทำสำเร็จ — ตรวจ tab ก่อน';
        toast(q.key + ': ' + q.hold, true);
        return;
      }
    }
    const r = await WebTerm.sendText(id, text);
    if (!r.ok) { q.hold = 'ส่งไม่สำเร็จ (' + r.error + ')'; return; }
    q.steps.shift();
    Object.assign(q, { prev: text, sentAt: Date.now(), seen: false, idleAt: 0, sure: false });
    if (!q.steps.length) { queues.delete(id); toast(q.key + ': ส่งครบทุกคำสั่งแล้ว'); }
  }
  let ticking = false;
  async function tick() {
    if (!queues.size || ticking) return;
    ticking = true;
    try {
      // own fetch: the page's metrics poll stops while the window or the terminal view is hidden, and
      // an old "idle" would let the next command go too early
      const m = await fetch('/api/webterm/metrics', { signal: AbortSignal.timeout(8000) }).then(r => r.json());
      WebTerm.setMetrics(m);
      await Promise.all([...queues].map(([id, q]) => step(id, q)));
    } catch (e) { /* Launcher did not answer: nothing is sent, asked again on the next tick */ }
    ticking = false;
    drawPill();
  }
  setInterval(tick, 2000);
  window.addEventListener('beforeunload', e => { if (queues.size) e.preventDefault(); });

  function drawGo() {
    const n = targets().length, k = splitCmds(box.value).length;
    go.textContent = armed ? 'ยืนยัน ส่ง ' + armed + ' ไป ' + n + ' โปรแกรม' : 'ส่ง' + (k > 1 ? ' ' + k + ' คำสั่ง' : '') + 'ไป ' + n + ' โปรแกรม';
    go.classList.toggle('danger', !!armed);
    go.disabled = busy || !n || !box.value.trim();
  }
  function disarm() { if (armed) { armed = ''; say(''); } }

  function drawList(force) {
    const ss = WebTerm.sessions().map(s => ({ ...s, why: WebTerm.blocked(s.id) }));
    const now = JSON.stringify([ss.map(s => [s.id, s.key, s.act, s.why, queues.has(s.id) ? queueNote(queues.get(s.id)) : '']), [...off]]);
    if (!force && now === sig) return;          // a rebuild would drop the keyboard focus
    sig = now;
    const focus = document.activeElement && document.activeElement.dataset ? document.activeElement.dataset.sid : '';
    listEl.replaceChildren(...ss.map(s => {
      const lab = el('label', 'bc-item' + (s.why ? ' off' : ''));
      const cb = el('input');
      cb.type = 'checkbox';
      cb.dataset.sid = s.id;
      cb.disabled = !!s.why;
      cb.checked = !s.why && !off.has(s.id);
      cb.onchange = () => { if (cb.checked) off.delete(s.id); else off.add(s.id); disarm(); drawList(true); updateMenu(); };
      const note = s.why ? 'ข้าม: ' + s.why : ACT[s.act] || 'ว่าง';
      const q = queues.get(s.id);
      lab.append(cb, el('b', '', s.key), el('span', q ? 'q' : '', q ? queueNote(q) : note));
      const act = (txt, tip, fn) => {
        const b = el('button', 'ghost', txt);
        b.title = tip;
        b.onclick = e => { e.preventDefault(); fn(); drawPill(); drawList(true); };
        lab.append(b);
      };
      if (q && q.hold) act('ส่งต่อ', 'ส่งคำสั่งที่เหลือต่อ', () => { q.hold = ''; q.sure = true; });
      if (q) act('ยกเลิก', 'ไม่ส่งคำสั่งที่เหลือของโปรแกรมนี้', () => queues.delete(s.id));
      lab.title = s.path || s.key;
      return lab;
    }));
    if (!ss.length) listEl.append(el('div', 'gh-warn', 'ไม่มี web tab เปิดอยู่ — ติ๊ก "web" ที่แถบล่าง แล้วเปิดโปรแกรมเป็น tab ก่อน'));
    if (focus) { const f = listEl.querySelector('[data-sid="' + focus + '"]'); if (f) f.focus(); }
    const u = ss.filter(s => !s.why), on = u.filter(s => !off.has(s.id)).length;
    all.disabled = !u.length;
    all.checked = on > 0 && on === u.length;
    all.indeterminate = on > 0 && on < u.length;
    drawGo();
  }

  // ---- "/" list
  function hideMenu() { menu.hidden = true; shown = []; }
  function drawMenu(total) {
    menu.replaceChildren(...shown.map((c, i) => {
      const row = el('div', 'mi' + (i === pick ? ' on' : ''));
      row.append(el('b', '', '/' + c.name), el('span', '', c.desc || ''), el('i', '', c.n < total ? 'มีใน ' + c.n + '/' + total : ''));
      row.onmousedown = e => { e.preventDefault(); pick = i; complete(); };
      return row;
    }));
    if (!shown.length) menu.append(el('div', 'none', cmds.size ? 'ไม่พบคำสั่ง' : 'กำลังอ่านรายการคำสั่ง…'));
    menu.hidden = false;
    const on = menu.children[pick];
    if (on) on.scrollIntoView({ block: 'nearest' });
  }
  // the line the cursor is on: every line can start with its own "/command"
  function lineAt() {
    const v = box.value, at = box.selectionStart, a = v.lastIndexOf('\n', at - 1) + 1, z = v.indexOf('\n', at);
    return { a, z: z < 0 ? v.length : z, at };
  }
  function updateMenu(keep) {
    const v = box.value, l = lineAt(), m = /^\/(\S*)$/.exec(v.slice(l.a, l.z));
    if (dlg.hidden || !m || v === dismissed || l.at !== l.z) { hideMenu(); return; }
    const old = keep && shown[pick] ? shown[pick].name : '';
    const lists = targets().map(s => cmds.get(s.id)).filter(Boolean);
    shown = WebTerm.matchCmds(mergeCmds(lists), m[1]);
    pick = Math.max(0, shown.findIndex(c => c.name === old));
    drawMenu(lists.length);
  }
  function complete() {
    const c = shown[pick];
    if (!c) return;
    const l = lineAt(), v = box.value, name = '/' + c.name + ' ';
    box.value = v.slice(0, l.a) + name + v.slice(l.z);
    box.selectionStart = box.selectionEnd = l.a + name.length;
    hideMenu();
    disarm();
    drawGo();
    box.focus();
  }

  async function submit() {
    const text = box.value.trim(), to = targets();
    if (busy || !text || !to.length) return;
    const steps = splitCmds(text), risky = steps.map(s => RISKY.exec(s)).find(Boolean);
    if (risky && !armed) {
      armed = risky[0];
      say('⚠️ ' + risky[0] + ' มีผลกับบทสนทนาของทั้ง ' + to.length + ' โปรแกรม — กดอีกครั้งเพื่อยืนยัน', 'err');
      drawGo();
      return;
    }
    armed = '';
    // several commands, or a tab that still has some waiting: through the queue, in order
    if (steps.length > 1 || to.some(s => queues.has(s.id))) {
      for (const s of to) enqueue(s, steps);
      box.value = '';
      close();
      toast('จะส่งทีละคำสั่งไป ' + to.length + ' โปรแกรม: ' + steps.map(short).join(' → '));
      drawPill();
      tick();
      return;
    }
    busy = true;
    say('กำลังส่ง…');
    drawGo();
    const res = await Promise.all(to.map(async s => ({ s, r: await WebTerm.sendText(s.id, text) })));
    busy = false;
    const bad = res.filter(x => !x.r.ok);
    if (!bad.length) {
      box.value = '';
      close();
      toast('ส่งแล้ว ' + res.length + ' โปรแกรม: ' + (text.length > 60 ? text.slice(0, 60) + '…' : text));
      return;
    }
    // what got through is unticked, so pressing send again only retries the failed ones
    for (const x of res) if (x.r.ok) off.add(x.s.id);
    say('ส่งแล้ว ' + (res.length - bad.length) + '/' + res.length + ' · ไม่สำเร็จ: ' + bad.map(x => x.s.key + ' (' + x.r.error + ')').join(', '), 'err');
    drawList(true);
  }

  async function loadCmds() {
    const me = ++run;
    for (const s of usable()) {                  // one by one: each reads a few hundred files on the server
      const list = await WebTerm.commandsOf(s.id);
      if (me !== run || dlg.hidden) return;
      cmds.set(s.id, list);
      updateMenu(true);
    }
  }
  function open() {
    off = new Set(); cmds = new Map(); sig = ''; armed = ''; dismissed = '';
    say('');
    dlg.hidden = false;
    drawList(true);
    hideMenu();
    box.focus();
    loadCmds();
    clearInterval(timer);
    timer = setInterval(() => drawList(false), 1000);
  }
  function close() { dlg.hidden = true; clearInterval(timer); hideMenu(); }

  box.addEventListener('input', () => { dismissed = ''; disarm(); updateMenu(); drawGo(); });
  box.addEventListener('click', () => updateMenu(true));
  box.addEventListener('blur', () => setTimeout(hideMenu, 100));
  box.addEventListener('keydown', e => {
    if (e.isComposing || e.keyCode === 229) return;              // Thai IME still composing
    if (!menu.hidden && shown.length && !e.ctrlKey && !e.altKey) {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        pick = (pick + (e.key === 'ArrowDown' ? 1 : shown.length - 1)) % shown.length;
        [...menu.children].forEach((r, i) => r.classList.toggle('on', i === pick));
        menu.children[pick].scrollIntoView({ block: 'nearest' });
        return;
      }
      if ((e.key === 'Tab' || e.key === 'Enter') && !e.shiftKey) { e.preventDefault(); complete(); return; }
    }
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); if (!e.repeat) submit(); }
  });
  dlg.addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    e.stopPropagation();
    if (!menu.hidden) { dismissed = box.value; hideMenu(); } else close();
  });
  all.onchange = () => {
    off = all.checked ? new Set() : new Set(usable().map(s => s.id));
    disarm();
    drawList(true);
    updateMenu();
  };
  go.onclick = submit;
  $('bc-close').onclick = close;
  dlg.addEventListener('mousedown', e => { if (e.target === dlg) close(); });
  $('bcBtn').onclick = pill.onclick = open;
  return { open, close };
})();
