'use strict';
// Flow pane: right side of a web tab (user, 2026-12-13 — replaces the program's web page as the
// default). Shows where the program's work stands on the xprojectmanager plan, whether the team
// or a person runs it: Spec → Design → Build → Verify → Release with gates G0–G6, the task in
// progress, who owns it and its gate evidence (docs\work\<id>\*.md). Data: GET /api/flow
// (helper checklist:tasks + launcher.build_flow). Redraws only when the data changed so a click
// or a scroll position survives the 2 s status poll.

const FlowView = (() => {
  const REFRESH_MS = 15000;
  const byKey = new Map();          // key -> {data, at, busy, stage, q, open: Set, sig}
  let shownKey = null;

  function h(tag, cls, ...kids) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    for (const k of kids) if (k != null && k !== false) e.append(k);
    return e;
  }
  const leaf = k => k.split('/').pop();
  const ICON = { done: '✅', doing: '🟡', todo: '⏳', blocked: '🚫' };
  const STATE_TH = { done: 'เสร็จ', active: 'กำลังทำ', partial: 'ทำไปบางส่วน', todo: 'ยังไม่เริ่ม',
    blocked: 'ติด', empty: 'ไม่มีงาน' };

  function stateOf(key) {
    let s = byKey.get(key);
    if (!s) { s = { data: null, at: 0, busy: false, stage: null, q: '', open: new Set(), sig: '' }; byKey.set(key, s); }
    return s;
  }

  async function load(key, force) {
    const s = stateOf(key);
    if (s.busy || (!force && Date.now() - s.at < (s.data && s.data.pending && !s.data.error ? 3000 : REFRESH_MS))) return;
    s.busy = true;
    try {
      s.data = await fetch('/api/flow?project=' + encodeURIComponent(key)).then(r => r.json());
    } catch (e) {
      s.data = Object.assign({}, s.data || {}, { ok: !!(s.data && s.data.stages), error: 'Launcher: ' + e.message });
    } finally {
      s.at = Date.now();
      s.busy = false;
    }
    if (shownKey === key) draw(key, true);
  }

  // ---------- pieces
  function verdictClass(v) {
    v = String(v || '').toUpperCase();
    if (/PASS|APPROVED|DONE|ปลอดภัย$/.test(v) && !/ไม่/.test(v)) return 'ok';
    if (/FAIL|CHANGES|ไม่ปลอดภัย|BLOCKED/.test(v)) return 'bad';
    return 'mid';
  }

  function artChips(arts) {
    if (!arts || !arts.length) return null;
    return h('div', 'fl-arts', ...arts.map(a => {
      const v = a.verdict && !a.verdict.includes('|') ? a.verdict : (a.status && !a.status.includes('|') ? a.status : '');
      const c = h('span', 'fl-art ' + (v ? verdictClass(v) : 'mid'), a.file.replace(/\.md$/, ''),
        v ? h('b', '', ' ' + v) : null, a.loop && a.loop !== '1' ? h('i', '', ' ·loop ' + a.loop) : null);
      c.title = (a.agent ? a.agent + ' · ' : '') + a.file + (v ? ' · ' + v : '');
      return c;
    }));
  }

  function gateChip(stage, g) {
    const [id, src, tip] = g;
    let cls = 'mid', mark = '·';
    if (src === 'user') {
      if (stage.state === 'done') { cls = 'ok'; mark = '✓'; }
      else if (stage.state === 'active' || stage.state === 'partial') { cls = 'wait'; mark = '…'; }
    } else {
      const v = stage.verdicts[src] || {};
      const bad = Object.entries(v).filter(([k]) => verdictClass(k) === 'bad').reduce((a, [, n]) => a + n, 0);
      const ok = Object.entries(v).filter(([k]) => verdictClass(k) === 'ok').reduce((a, [, n]) => a + n, 0);
      if (bad) { cls = 'bad'; mark = '✗' + bad; }
      if (ok) { cls = bad ? 'wait' : 'ok'; mark = (bad ? mark + ' ' : '') + '✓' + ok; }
    }
    const c = h('span', 'fl-gate ' + cls, id, h('b', '', mark));
    c.title = id + ' — ' + tip + (src === 'user' ? ' (ผู้ใช้ตัดสิน)' : ' (หลักฐาน: ' + src + ')');
    return c;
  }

  function stepper(key, d, s) {
    const row = h('div', 'fl-steps');
    d.stages.forEach((st, i) => {
      const c = st.counts;
      const node = h('button', 'fl-step st-' + st.state + (s.stage === st.key ? ' sel' : ''),
        h('span', 'fl-num', st.state === 'done' ? '✓' : String(i + 1)),
        h('span', 'fl-sname', st.name),
        h('span', 'fl-sth', st.th),
        h('span', 'fl-scount', st.total ? (c.done + '/' + st.total) : '—'),
        h('span', 'fl-gates', ...st.gates.map(g => gateChip(st, g))));
      node.title = st.name + ' · ' + STATE_TH[st.state] + (st.total ? ` · เสร็จ ${c.done} · กำลังทำ ${c.doing} · รอ ${c.todo} · ติด ${c.blocked}` : '');
      node.onclick = () => { s.stage = st.key; draw(key, true); };
      row.append(node);
      if (i < d.stages.length - 1) row.append(h('span', 'fl-arrow' + (st.state === 'done' ? ' done' : ''), '→'));
    });
    return row;
  }

  function meta(t) {
    const bits = [];
    if (t.owner) bits.push(h('span', 'fl-owner', '👤 ' + t.owner));
    if (t.est != null) bits.push(h('span', '', 'ประมาณ ' + t.est + ' ชม.' + (t.actual ? ' · ใช้ ' + t.actual : '')));
    if (t.depends) bits.push(h('span', '', 'ต่อจาก ' + t.depends));
    if (t.step) bits.push(h('span', 'fl-dim', t.step));
    return bits.length ? h('div', 'fl-meta', ...bits) : null;
  }

  function nowCard(d) {
    const t = d.current;
    if (!t) {
      const all = d.total && d.done === d.total;
      return h('div', 'fl-now ' + (all ? 'alldone' : 'idle'),
        h('div', 'fl-label', all ? 'งานในแผนเสร็จครบแล้ว' : 'ยังไม่มีงานที่ทำต่อได้'),
        h('div', 'fl-dim', all ? 'เพิ่ม task ใหม่ใน checklist เมื่อมีงานรอบถัดไป'
          : (d.questions.length ? 'งานที่เหลือติดคำถาม — ดูด้านล่าง' : 'ยังไม่มี task ใน checklist')));
    }
    const stage = d.stages.find(s => s.key === t.stage);
    return h('div', 'fl-now ' + t.state,
      h('div', 'fl-label', (t.state === 'doing' ? 'กำลังทำ' : 'ถัดไป') + ' · ' + (stage ? stage.name : '')),
      h('div', 'fl-ttl', h('span', 'fl-id', t.id), ' ', t.task),
      meta(t),
      t.deliverable ? h('div', 'fl-dim', '📦 ' + t.deliverable) : null,
      t.notes ? h('div', 'fl-dim', '📝 ' + t.notes) : null,
      artChips(t.artifacts),
      d.next ? h('div', 'fl-next', 'ต่อไป: ', h('span', 'fl-id', d.next.id), ' ', d.next.task) : null);
  }

  function agentRow(d) {
    const t = d.current;
    const owner = t && t.owner ? t.owner.toLowerCase() : '';
    const stage = t ? d.stages.find(s => s.key === t.stage) : null;
    const done = new Set(t ? (t.artifacts || []).map(a => (a.agent || '').toLowerCase()) : []);
    return h('div', 'fl-agents', ...d.agents.map(a => {
      const cls = a === owner ? 'cur' : done.has(a) ? 'did' : stage && stage.agents.includes(a) ? 'near' : '';
      const e = h('span', 'fl-agent ' + cls, a);
      e.title = a === owner ? 'เจ้าของงานตอนนี้' : done.has(a) ? 'ส่งงานของ task นี้แล้ว' : 'agent ในทีม xprojectmanager';
      return e;
    }));
  }

  function taskLine(t) {
    return h('li', 'fl-task ' + t.state,
      h('span', 'fl-ic', String(t.id).startsWith('Q-') ? '❓' : ICON[t.state] || '·'),
      h('span', 'fl-id', t.id),
      h('span', 'fl-txt', t.task, t.notes && t.state === 'blocked' ? h('span', 'fl-dim', ' — ' + t.notes) : null),
      t.owner ? h('span', 'fl-owner', t.owner) : null,
      artChips(t.artifacts));
  }

  function stageList(key, d, s) {
    const st = d.stages.find(x => x.key === s.stage) || d.stages[0];
    const q = s.q.trim().toLowerCase();
    const hit = t => !q || (t.id + ' ' + t.task + ' ' + (t.owner || '') + ' ' + (t.notes || '')).toLowerCase().includes(q);
    const open = st.open.filter(hit), done = st.done.filter(hit);
    const box = h('div', 'fl-list');
    box.append(h('div', 'fl-lhead', h('b', '', st.name + ' — ' + st.th),
      h('span', 'fl-dim', ` เสร็จ ${st.counts.done}/${st.total || 0}`)));
    if (!st.total) box.append(h('div', 'fl-dim fl-pad', 'ขั้นนี้ยังไม่มี task'));
    if (open.length) box.append(h('ul', 'fl-tasks', ...open.map(taskLine)));
    else if (st.total) box.append(h('div', 'fl-dim fl-pad', q ? 'ไม่พบ task ที่ค้นหา' : 'ไม่มีงานค้างในขั้นนี้'));
    if (done.length) {
      const det = h('details', 'fl-done');
      det.open = s.open.has(st.key);
      det.ontoggle = () => { det.open ? s.open.add(st.key) : s.open.delete(st.key); };
      det.append(h('summary', '', `เสร็จแล้ว ${st.counts.done}` + (st.done_hidden ? ` (แสดงล่าสุด ${st.done.length})` : '')),
        h('ul', 'fl-tasks', ...done.slice().reverse().map(taskLine)));
      box.append(det);
    }
    return box;
  }

  function questions(d) {
    if (!d.questions.length) return null;
    return h('div', 'fl-list fl-qs',
      h('div', 'fl-lhead', h('b', '', '❓ คำถามที่พักไว้ ' + d.questions.length),
        h('span', 'fl-dim', d.questions_answered ? ' · ตอบแล้ว ' + d.questions_answered : '')),
      h('ul', 'fl-tasks', ...d.questions.slice(0, 20).map(taskLine)),
      d.questions.length > 20 ? h('div', 'fl-dim fl-pad', 'อีก ' + (d.questions.length - 20) + ' ข้อ — worklog.py questions') : null);
  }

  // ---------- header + body
  function header(key, d, s, toggle) {
    const pct = d && d.ok && d.total ? d.percent : null;
    const bar = h('span', 'fl-bar', h('i'));
    bar.firstChild.style.width = (pct || 0) + '%';
    const reload = h('button', 'iconbtn', '⟳');
    reload.title = 'อ่าน checklist ใหม่';
    reload.onclick = () => load(key, true);
    return [toggle, h('span', 'wurl', leaf(key)),
      pct != null ? h('span', 'fl-pct', bar, h('b', '', Math.round(pct) + '%'), h('span', 'fl-dim', ` ${d.done}/${d.total}`)) : null,
      d && d.plan ? h('span', 'wenv', 'PM') : null, staleTag(d), reload].filter(Boolean);
  }

  function staleTag(d) {
    if (!d || !d.live_id) return null;
    if (d.live_age == null || d.live_age <= 60) return h('span', 'wenv', 'LIVE');
    const m = Math.round(d.live_age / 60);
    const t = h('span', 'fl-stale', '⚠ ข้อมูลเก่า ' + (m >= 1 ? m + ' นาที' : Math.round(d.live_age) + ' วิ'));
    t.title = 'ตัวเก็บข้อมูลของหน้า Flow หยุดอยู่ Launcher จะเปิดให้เอง ถ้ายังไม่หายให้ปิดแล้วเปิด Launcher ใหม่';
    return t;
  }

  // ---------- plain task flow: programs xprojectmanager never ran in (d.pm false, user 2026-12-14)
  const PLAIN = [['todo', 'To do', 'รอทำ'], ['doing', 'Doing', 'กำลังทำ'], ['blocked', 'Blocked', 'ติด'],
    ['done', 'Done', 'เสร็จ']];

  function plainCounts(d) {
    const n = { todo: 0, doing: 0, blocked: 0, done: 0 };
    for (const st of d.stages) for (const k in n) n[k] += st.counts[k] || 0;
    return n;
  }

  function plainStepper(key, d, s, n) {
    const row = h('div', 'fl-steps');
    PLAIN.forEach(([k, name, th], i) => {
      const cls = !n[k] ? 'empty' : k === 'done' ? 'done' : k === 'doing' ? 'active' : k === 'blocked' ? 'blocked' : 'todo';
      const node = h('button', 'fl-step st-' + cls + (s.plain === k ? ' sel' : ''),
        h('span', 'fl-num', ICON[k]), h('span', 'fl-sname', name), h('span', 'fl-sth', th),
        h('span', 'fl-scount', String(n[k])));
      node.onclick = () => { s.plain = k; draw(key, true); };
      row.append(node);
      if (i < PLAIN.length - 1) row.append(h('span', 'fl-arrow', '→'));
    });
    return row;
  }

  function plainList(key, d, s, n) {
    const [, name, th] = PLAIN.find(p => p[0] === s.plain);
    const q = s.q.trim().toLowerCase();
    const hit = t => !q || (t.id + ' ' + t.task + ' ' + (t.owner || '') + ' ' + (t.notes || '')).toLowerCase().includes(q);
    let rows = d.stages.flatMap(st => st.open.concat(st.done)).filter(t => t.state === s.plain && hit(t));
    if (s.plain === 'done') rows = rows.reverse();
    const shown = s.plain === 'done' ? rows.length : n[s.plain];
    return h('div', 'fl-list',
      h('div', 'fl-lhead', h('b', '', name + ' — ' + th),
        h('span', 'fl-dim', ` ${n[s.plain]} งาน` + (s.plain === 'done' && shown < n.done ? ` (แสดงล่าสุด ${shown})` : ''))),
      rows.length ? h('ul', 'fl-tasks', ...rows.map(taskLine))
        : h('div', 'fl-dim fl-pad', q ? 'ไม่พบ task ที่ค้นหา' : 'ไม่มีงานในสถานะนี้'));
  }

  function plainBody(key, d, s) {
    const n = plainCounts(d);
    if (!s.plain || !PLAIN.some(p => p[0] === s.plain)) {
      s.plain = n.doing ? 'doing' : n.todo ? 'todo' : n.blocked ? 'blocked' : 'done';
    }
    const t = d.current;
    const now = t ? h('div', 'fl-now ' + t.state,
      h('div', 'fl-label', t.state === 'doing' ? 'กำลังทำ' : 'ถัดไป'),
      h('div', 'fl-ttl', h('span', 'fl-id', t.id), ' ', t.task), meta(t),
      d.next ? h('div', 'fl-next', 'ต่อไป: ', h('span', 'fl-id', d.next.id), ' ', d.next.task) : null)
      : nowCard(d);
    const search = h('input', 'fl-search');
    search.type = 'search'; search.placeholder = 'ค้นหา task / owner'; search.value = s.q;
    search.oninput = () => { s.q = search.value; const l = search.closest('.flowpane').querySelector('.fl-list'); if (l) l.replaceWith(plainList(key, d, s, n)); };
    return [
      d.error ? h('div', 'fl-warn', '⚠️ ' + d.error + ' — แสดงข้อมูลล่าสุดที่อ่านได้') : null,
      plainStepper(key, d, s, n),
      now,
      h('div', 'fl-tools', search),
      plainList(key, d, s, n),
      questions(d),
    ].filter(Boolean);
  }

  function body(key, d, s) {
    if (!d || (d.pending && !d.error)) return [h('div', 'fl-empty', 'กำลังอ่าน checklist…')];
    if (!d.ok) return [h('div', 'fl-empty', h('b', '', 'อ่าน flow ไม่ได้'), h('div', 'fl-dim', d.error || ''))];
    if (!d.workbook) return [h('div', 'fl-empty', h('b', '', 'โปรแกรมนี้ยังไม่มี checklist'),
      h('div', 'fl-dim', 'สร้างด้วย worklog.py init หรือสั่ง /xprojectmanager — flow จะแสดงที่นี่'))];
    if (!d.pm) return plainBody(key, d, s);
    if (!s.stage || !d.stages.some(x => x.key === s.stage)) {
      const act = d.stages.find(x => x.state === 'active') || d.stages.find(x => x.state !== 'done' && x.state !== 'empty');
      const last = d.stages.filter(x => x.state !== 'empty').pop();
      s.stage = (act || last || d.stages[0]).key;
    }
    const search = h('input', 'fl-search');
    search.type = 'search'; search.placeholder = 'ค้นหา task / owner'; search.value = s.q;
    search.oninput = () => { s.q = search.value; const l = search.closest('.flowpane').querySelector('.fl-list'); if (l) l.replaceWith(stageList(key, d, s)); };
    return [
      d.error ? h('div', 'fl-warn', '⚠️ ' + d.error + ' — แสดงข้อมูลล่าสุดที่อ่านได้') : null,
      stepper(key, d, s),
      nowCard(d),
      agentRow(d),
      h('div', 'fl-tools', search),
      stageList(key, d, s),
      questions(d),
    ].filter(Boolean);
  }

  // force: data or selection changed -> redraw even if the signature matches
  // the dashboard follows Launcher's dark/light (user, 2026-12-14): its own #theme button keeps
  // its label and its localStorage 'liveTheme' in step
  const launcherTheme = () => document.documentElement.dataset.theme === 'light' ? 'light' : 'dark';
  function syncTheme(f) {
    try {
      const doc = f && f.contentDocument;
      if (!doc || !doc.documentElement) return;
      const want = launcherTheme();
      if ((doc.documentElement.dataset.theme || 'light') !== want) {
        const b = doc.getElementById('theme');
        if (b) b.click(); else doc.documentElement.dataset.theme = want;
      }
    } catch (e) { /* not loaded yet */ }
  }

  // xprojectmanager live dashboard (user, 2026-12-14 "ให้เอาหน้านี้แทน flow เดิม"): one iframe,
  // reloaded only when the program changes; the page polls its own data.js every 4 s
  function liveFrame(el, key, d) {
    // embed=1: the dashboard hides its own project tabs/title/theme -> only this program (user, 2026-12-14)
    const src = '/xpm-live/index.html?embed=1&p=' + encodeURIComponent(d.live_id) + '&n=' + encodeURIComponent(leaf(key)) + '#' + d.live_id;
    let f = el.querySelector('iframe.xpm');
    if (!f) {
      el.replaceChildren();
      f = h('iframe', 'xpm');
      f.title = 'xprojectmanager live';
      el.append(f);
    }
    if (f.dataset.src !== src) {
      try { localStorage.setItem('liveTheme', launcherTheme()); } catch (e) { /* ignore */ }   // same origin
      f.dataset.src = src; f.src = src;
      f.onload = () => syncTheme(f);
    }
    el.classList.add('live');
    el.dataset.sig = 'live';
    el.dataset.key = key;
  }

  function draw(key, force) {
    const el = document.querySelector('.flowpane');
    if (!el) return;
    const s = stateOf(key);
    if (s.data && s.data.live_id) {       // also when helper failed (ok: false): the dashboard does not need it
      const changed = el.dataset.sig !== 'live' || el.dataset.key !== key || force;
      liveFrame(el, key, s.data);
      if (changed && FlowView.onHead) FlowView.onHead();      // only on a change: onHead -> show -> draw
      return;
    }
    el.classList.remove('live');
    const sig = key + '\u0000' + (s.data ? JSON.stringify(s.data) : '') + '\u0000' + s.stage + '\u0000' + s.plain;
    if (!force && el.dataset.sig === sig) return;
    const keep = el.dataset.key === key ? el.scrollTop : 0;
    const focused = document.activeElement && document.activeElement.classList.contains('fl-search');
    el.dataset.sig = sig;
    el.dataset.key = key;
    el.replaceChildren(...body(key, s.data, s));
    el.scrollTop = keep;
    if (focused) { const i = el.querySelector('.fl-search'); if (i) { i.focus(); i.setSelectionRange(i.value.length, i.value.length); } }
    if (FlowView.onHead) FlowView.onHead();
  }

  return {
    onHead: null,
    // called by TermView.renderWeb for the active tab; cheap when nothing changed
    show(key) {
      const changed = shownKey !== key;
      shownKey = key;
      load(key, false);
      draw(key, changed);
    },
    retheme() { syncTheme(document.querySelector('.flowpane iframe.xpm')); },
    hide() {
      shownKey = null;
      const f = document.querySelector('.flowpane iframe.xpm');      // stop its 4 s polling
      if (f) { f.remove(); const el = document.querySelector('.flowpane'); if (el) { el.dataset.sig = ''; el.classList.remove('live'); } }
    },
    header(key, toggle) {
      const s = stateOf(key);
      const d = s.data;
      return { sig: [key, d && d.percent, d && d.done, d && d.total, d && d.plan, d && d.pm, d && d.live_id, d && d.live_age > 60 ? Math.round(d.live_age / 60) : 0].join('|'), nodes: header(key, d, s, toggle) };
    },
  };
})();
