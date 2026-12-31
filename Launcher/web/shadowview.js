'use strict';
// 🧪 Agent local (user, 2026-12-14): Claude vs agent-local shadow verdicts across every project.
// Data: GET /api/shadow (xprojectmanager shadow.py score + rows, 60 s cache). Opened from the top
// bar or from a PM project's Flow header (filtered to that project). Fetches only while open.
// Tables follow tableux: header click sorts desc -> asc (no icon), search box, TOTAL row first.
// Promotion is the user's decision: "พร้อม" is display only.

const ShadowView = (() => {
  const $ = id => document.getElementById(id);
  const REFRESH_MS = 60000;
  let data = null, timer = null, dir = '', q = '', onlyDiff = true;
  const sorts = { role: { col: null, desc: true }, rows: { col: 't', desc: true } };

  function h(tag, cls, ...kids) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    for (const k of kids) if (k != null && k !== false) e.append(k);
    return e;
  }
  const NA = 'ยังวัดไม่ได้';
  const pct = v => v == null ? '—' : Math.round(v * 100) + '%';
  const num = (v, d = 2) => v == null ? '—' : (+v).toFixed(d);
  const int = v => v == null ? '—' : Math.round(v).toLocaleString();
  const leaf = p => String(p || '').split(/[\\/]/).pop();

  function rowsFor() {
    let rs = (data && data.rows) || [];
    if (dir) rs = rs.filter(r => (r.project_dir || '').toLowerCase() === dir.toLowerCase());
    return rs;
  }

  // per role from rows: Claude minutes / cost units, local seconds (what the score lacks)
  function costs(rs) {
    const out = {};
    for (const r of rs) {
      const k = r.agent + ' ' + r.prompt_version;
      const c = out[k] || (out[k] = { min: 0, cost: 0, local: 0 });
      if (r.claude) { c.min += r.claude.minutes || 0; c.cost += r.claude.cost_units || 0; }
      if (r.local && r.local.latency_s) c.local += r.local.latency_s;
    }
    return out;
  }

  // ---------- sortable table (TOTAL row stays first)
  function table(which, cols, rows, total) {
    const st = sorts[which];
    if (st.col) {
      const c = cols.find(x => x.k === st.col);
      if (c) rows = rows.slice().sort((a, b) => {
        const x = c.v(a), y = c.v(b);
        const r = x == null ? 1 : y == null ? -1 : typeof x === 'number' ? x - y : String(x).localeCompare(String(y));
        return x == null || y == null ? r : (st.desc ? -r : r);
      });
    }
    const head = h('tr', '', ...cols.map(c => {
      const th = h('th', c.num ? 'n' : '', c.t);
      th.title = c.tip || 'คลิกเพื่อเรียง (มาก→น้อย แล้ว น้อย→มาก)';
      th.onclick = () => { if (st.col === c.k) st.desc = !st.desc; else { st.col = c.k; st.desc = true; } draw(); };
      return th;
    }));
    const tr = (r, cls) => h('tr', cls || '', ...cols.map(c => {
      const td = h('td', c.num ? 'n' : '');
      const x = c.show ? c.show(r) : c.v(r);
      td.append(x == null ? '—' : x);
      return td;
    }));
    return h('div', 'sh-scroll', h('table', 'sh-tbl', h('thead', '', head),
      h('tbody', '', total ? tr(total, 'total') : null, ...rows.map(r => tr(r)))));
  }

  function roleTable(rs) {
    const cost = costs(rs);
    const score = (data && data.score) || {};
    const ql = q.toLowerCase();
    const rows = Object.entries(score).filter(([k]) => !ql || k.toLowerCase().includes(ql))
      .map(([k, s]) => Object.assign({ key: k }, s, cost[k] || { min: 0, cost: 0, local: 0 }));
    const nOk = rows.reduce((a, r) => a + (r.n || 0), 0);
    const total = { key: 'TOTAL', n: nOk, agree: nOk ? rows.reduce((a, r) => a + (r.agree || 0) * (r.n || 0), 0) / nOk : null,
      unavailable: rows.reduce((a, r) => a + (r.unavailable || 0), 0), no_input: rows.reduce((a, r) => a + (r.no_input || 0), 0),
      bad_reply: rows.reduce((a, r) => a + (r.bad_reply || 0), 0), min: rows.reduce((a, r) => a + r.min, 0),
      cost: rows.reduce((a, r) => a + r.cost, 0), local: rows.reduce((a, r) => a + r.local, 0), total: true };
    const meas = r => r.total ? '' : r.measurable === false ? NA : null;
    const cols = [
      { k: 'key', t: 'Agent', v: r => r.key },
      { k: 'n', t: 'n', num: 1, v: r => r.n, tip: 'คู่ที่วัดได้ (status ok)' },
      { k: 'agree', t: 'ตรงกัน', num: 1, v: r => r.agree,
        show: r => r.agree == null || !r.n ? '—' : pct(r.agree) + (r.agree_ci ? ' (' + pct(r.agree_ci[0]) + '–' + pct(r.agree_ci[1]) + ')' : '') },
      { k: 'kappa', t: 'kappa', num: 1, v: r => r.kappa, show: r => meas(r) ?? num(r.kappa) },
      { k: 'recall_back', t: 'recall ส่งกลับ', num: 1, v: r => r.recall_back, show: r => meas(r) ?? pct(r.recall_back) },
      { k: 'precision_back', t: 'precision ส่งกลับ', num: 1, v: r => r.precision_back, show: r => r.total ? '' : pct(r.precision_back) },
      { k: 'claude_back_rate', t: 'Claude ส่งกลับ', num: 1, v: r => r.claude_back_rate, show: r => r.total ? '' : pct(r.claude_back_rate) },
      { k: 'unavailable', t: 'ไม่ว่าง', num: 1, v: r => r.unavailable },
      { k: 'no_input', t: 'ไม่มี input', num: 1, v: r => r.no_input },
      { k: 'bad_reply', t: 'ตอบเพี้ยน', num: 1, v: r => r.bad_reply },
      { k: 'latency_median_s', t: 'local (median s)', num: 1, v: r => r.latency_median_s, show: r => r.total ? '' : num(r.latency_median_s, 1) },
      { k: 'local', t: 'local รวม s', num: 1, v: r => r.local, show: r => int(r.local) },
      { k: 'min', t: 'Claude นาที', num: 1, v: r => r.min, show: r => int(r.min) },
      { k: 'cost', t: 'Claude cost units', num: 1, v: r => r.cost, show: r => int(r.cost),
        tip: 'input-token-equivalent (in 1 · cache_write 1.25 · cache_read 0.1 · out 5) — ไม่ใช่เงิน; local = 0 token' },
      { k: 'ready', t: 'พร้อม', v: r => r.total ? null : (r.ready ? 1 : 0),
        show: r => r.total ? '' : h('span', 'sh-chip ' + (r.ready ? 'ok' : 'no'), r.ready ? 'พร้อม' : 'ยัง'),
        tip: 'เกณฑ์ n≥30 · recall ส่งกลับ≥0.9 · kappa≥0.6 — แสดงอย่างเดียว ผู้ใช้เป็นคนตัดสิน promote' },
    ];
    return table('role', cols, rows, rows.length ? total : null);
  }

  // cumulative agreement per agent over time (status ok rows)
  function trend(rs) {
    const by = {};
    for (const r of rs) if (r.status === 'ok' && r.agree != null) (by[r.agent] = by[r.agent] || []).push(r);
    const NS = 'http://www.w3.org/2000/svg';
    return h('div', 'sh-trend', ...Object.entries(by).map(([agent, list]) => {
      list.sort((a, b) => a.t.localeCompare(b.t));
      let ok = 0;
      const pts = list.map((r, i) => { ok += r.agree ? 1 : 0; return ok / (i + 1); });
      const W = 220, H = 48;
      const svg = document.createElementNS(NS, 'svg');
      svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.setAttribute('class', 'sh-spark');
      const line = document.createElementNS(NS, 'polyline');
      line.setAttribute('points', pts.map((v, i) => `${pts.length > 1 ? i / (pts.length - 1) * W : W / 2},${H - 4 - v * (H - 8)}`).join(' '));
      svg.append(line);
      const box = h('div', 'sh-tcard', h('div', 'sh-tname', agent), svg,
        h('div', 'fl-dim', `ตรงกันสะสม ${pct(pts[pts.length - 1])} · n=${pts.length} · ${list[0].t.slice(0, 10)} → ${list[list.length - 1].t.slice(0, 10)}`));
      box.title = 'สัดส่วนที่ Claude กับ local ตัดสินตรงกัน สะสมตามเวลา';
      return box;
    }));
  }

  function rowTable(rs) {
    const ql = q.toLowerCase();
    let rows = rs.filter(r => !onlyDiff || r.agree === false)
      .filter(r => !ql || [r.project, r.task, r.agent, r.status, r.claude_verdict, r.local_verdict, r.error]
        .join(' ').toLowerCase().includes(ql));
    const sum = f => rows.reduce((a, r) => a + (f(r) || 0), 0);
    const total = { t: 'TOTAL', project: rows.length + ' แถว', total: true,
      min: sum(r => r.claude && r.claude.minutes), cost: sum(r => r.claude && r.claude.cost_units),
      local: sum(r => r.local && r.local.latency_s) };
    const vcell = v => v == null ? '—' : h('span', 'sh-v ' + (/PASS/.test(v) ? 'ok' : 'bad'), v);
    const cols = [
      { k: 't', t: 'เวลา (UTC)', v: r => r.t, show: r => r.total ? 'TOTAL' : r.t.replace('T', ' ').replace('Z', '') },
      { k: 'project', t: 'Project', v: r => r.project, show: r => { if (r.total) return r.project; const s = h('span', '', r.project || '—'); s.title = r.project_dir || 'หา folder ไม่ได้'; return s; } },
      { k: 'task', t: 'Task', v: r => r.task },
      { k: 'agent', t: 'Agent', v: r => r.agent, show: r => r.total ? '' : r.agent + (r.loop ? ' ·loop ' + r.loop : '') },
      { k: 'status', t: 'สถานะ', v: r => r.status, show: r => { if (r.total) return ''; const s = h('span', '', r.status); if (r.error) s.title = r.error; return s; } },
      { k: 'claude_verdict', t: 'Claude', v: r => r.claude_verdict, show: r => r.total ? '' : vcell(r.claude_verdict) },
      { k: 'local_verdict', t: 'local', v: r => r.local_verdict, show: r => r.total ? '' : vcell(r.local_verdict) },
      { k: 'min', t: 'Claude นาที', num: 1, v: r => r.total ? r.min : r.claude && r.claude.minutes, show: r => r.total ? int(r.min) : (r.claude ? num(r.claude.minutes, 1) : '—') },
      { k: 'cost', t: 'Claude cost units', num: 1, v: r => r.total ? r.cost : r.claude && r.claude.cost_units, show: r => int(r.total ? r.cost : r.claude && r.claude.cost_units) },
      { k: 'local', t: 'local s', num: 1, v: r => r.total ? r.local : r.local && r.local.latency_s, show: r => r.total ? int(r.local) : num(r.local && r.local.latency_s, 1) },
      { k: 'artifact', t: 'หลักฐาน', v: r => r.artifact, show: r => {
        if (r.total || !r.artifact) return '';
        const b = h('button', 'linkbtn', leaf(r.artifact));
        b.title = r.artifact; b.onclick = () => showArtifact(r.artifact);
        return b;
      } },
    ];
    return table('rows', cols, rows, total);
  }

  async function showArtifact(path) {
    const box = $('sh-art');
    box.hidden = false;
    box.replaceChildren(h('div', 'fl-dim', 'กำลังอ่าน ' + path + '…'));
    try {
      const r = await fetch('/api/shadow/artifact?path=' + encodeURIComponent(path)).then(x => x.json());
      const close = h('button', 'ghost', 'ปิด'); close.onclick = () => { box.hidden = true; };
      box.replaceChildren(h('div', 'sh-arthead', h('b', 'mono', path), close),
        r.ok ? h('pre', '', r.text) : h('div', 'fl-warn', r.error));
    } catch (e) { box.replaceChildren(h('div', 'fl-warn', e.message)); }
  }

  function draw() {
    const body = $('sh-body');
    if (!body) return;
    const head = $('sh-filter');
    head.replaceChildren();
    if (dir) {
      const clr = h('button', 'ghost', '× ทุก project');
      clr.onclick = () => { dir = ''; draw(); };
      head.append(h('span', 'sh-chip', 'เฉพาะ ' + leaf(dir)), clr);
    }
    if (!data) { body.replaceChildren(h('div', 'fl-empty', 'กำลังอ่าน shadow.py…')); return; }
    if (!data.ok) { body.replaceChildren(h('div', 'fl-empty', h('b', '', 'อ่านข้อมูลไม่ได้'), h('div', 'fl-dim', data.error || ''))); return; }
    const rs = rowsFor();
    const keepScroll = body.scrollTop;
    const focused = document.activeElement && document.activeElement.id === 'sh-q';
    const search = h('input', 'fl-search'); search.id = 'sh-q';
    search.type = 'search'; search.placeholder = 'ค้นหา agent / project / task / verdict'; search.value = q;
    search.oninput = () => { q = search.value; draw(); };
    const only = h('label', 'sh-only', Object.assign(document.createElement('input'), { type: 'checkbox', checked: onlyDiff }), ' เฉพาะที่ตัดสินไม่ตรงกัน');
    only.firstChild.onchange = e => { onlyDiff = e.target.checked; draw(); };
    const nDiff = rs.filter(r => r.agree === false).length;
    body.replaceChildren(...[
      data.error ? h('div', 'fl-warn', '⚠️ ' + data.error + ' — แสดงข้อมูลล่าสุดที่อ่านได้') : null,
      h('div', 'fl-tools', search),
      h('h4', '', 'ผลต่อ agent' + (dir ? ' (คะแนนรวมทุก project — shadow.py score ไม่แยก project)' : '')),
      roleTable(rs),
      h('h4', '', 'แนวโน้ม'),
      trend(rs),
      h('h4', '', `รายการ (${rs.length} แถว · ไม่ตรงกัน ${nDiff})`, ' ', only),
      rowTable(rs),
      h('div', 'fl-dim sh-foot', 'ข้อมูลจาก xprojectmanager\\workwithagent\\local\\shadow.py · อ่านเมื่อ ' + new Date(data.at * 1000).toLocaleTimeString()),
    ].filter(Boolean));
    body.scrollTop = keepScroll;
    if (focused) { const i = $('sh-q'); i.focus(); i.setSelectionRange(i.value.length, i.value.length); }
  }

  async function load(force) {
    try {
      data = await fetch('/api/shadow' + (force ? '?fresh=1' : '')).then(r => r.json());
    } catch (e) {
      data = Object.assign({}, data || { ok: false }, { error: 'Launcher: ' + e.message });
    }
    draw();
  }

  function open(projectDir) {
    dir = projectDir || '';
    $('sh').hidden = false;
    $('sh-art').hidden = true;
    draw();
    load(false);
    clearInterval(timer);
    timer = setInterval(() => load(false), REFRESH_MS);
  }
  function close() {
    $('sh').hidden = true;
    clearInterval(timer); timer = null;
  }

  function init() {
    $('shBtn').onclick = () => open('');
    $('sh-close').onclick = close;
    $('sh-reload').onclick = () => load(true);
    $('sh').onclick = e => { if (e.target === $('sh')) close(); };
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();

  return {
    open,
    // from a Flow header: the card's key -> its folder
    openFor(key) {
      const p = typeof projects !== 'undefined' ? projects.find(x => x.key === key) : null;
      open(p ? p.path : '');
    },
  };
})();
