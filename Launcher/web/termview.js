'use strict';
// Web-version workspace around the terminals (webterm.js):
//   left  = fixed sidebar: machine CPU/RAM, Claude limits, every tab's own resources, program info
//   right = Flow (default: where the program's work stands on the xprojectmanager plan, flowview.js)
//           or Web (the program's own local page, auto-started) — toggle in the pane header, resizable
// Reads app.js globals at call time: projects, gitSync, deploySync, toast, showLogs.

const TermView = (() => {
  const $ = id => document.getElementById(id);
  const wrap = $('termwrap');
  const sysEl = $('sideSys');
  const hdrEl = $('hdrSys');
  const infoEl = $('sideInfo');
  const webcol = $('webcol');
  const split = $('split');
  const webHead = $('webHead');
  const webBody = $('webBody');
  const appCard = document.createElement('div');      // right pane for programs without a web page
  appCard.className = 'boot appcard';
  appCard.hidden = true;
  webBody.append(appCard);
  const flowBox = document.createElement('div');      // right pane in Flow mode (flowview.js)
  flowBox.className = 'flowpane';
  flowBox.hidden = true;
  webBody.append(flowBox);
  // right pane mode, each program keeps its own (user, 2026-12-27): 'flow' (default, user 2026-12-13) | 'web'
  const MODE_KEY = 'launcher.rightpanes';
  let paneModes = {};                  // project key -> 'web'; no entry = flow
  try { paneModes = JSON.parse(localStorage.getItem(MODE_KEY) || '{}') || {}; } catch (e) { paneModes = {}; }
  const modeOf = key => (paneModes[key] === 'web' ? 'web' : 'flow');
  function setMode(key, m) {
    if (m === 'web') paneModes[key] = 'web'; else delete paneModes[key];
    try { localStorage.setItem(MODE_KEY, JSON.stringify(paneModes)); } catch (e) { /* ignore */ }
  }
  function switchTo(key, m) {
    if (modeOf(key) === m) return;
    setMode(key, m);
    webHead.dataset.sig = '';
    renderWeb();
    WebTerm.paneChanged();
  }
  function modeToggle(key) {
    const seg = document.createElement('span');
    seg.className = 'wmode';
    for (const [m, txt, tip] of [['flow', 'Flow', 'ขั้นตอนงานของโปรแกรมนี้ (checklist + xprojectmanager)'],
                                 ['web', 'เว็บ', 'หน้าเว็บของโปรแกรม (เริ่มโปรแกรมให้ถ้ายังไม่รัน)']]) {
      const b = document.createElement('button');
      b.textContent = txt; b.title = tip;
      if (m === modeOf(key)) b.className = 'on';
      b.onclick = () => switchTo(key, m);
      seg.append(b);
    }
    return seg;
  }
  FlowView.onHead = () => { if (modeOf(activeKey()) === 'flow') renderWeb(); };

  const COLORS = { cpu: '#36d67a', ram: '#4aa8ff', h5: '#ff9f43', wk: '#b388ff', ctx: '#ffd166', app: '#2ee6d6', mem: '#ff6fae' };
  const SVGNS = 'http://www.w3.org/2000/svg';
  let metrics = null;
  let timer = null;
  const infoCache = new Map();         // key -> {at, data}
  // a local program shown in the pane must sit on the same host as this page: localhost:4330
  // inside 127.0.0.1:4340 is a cross-site iframe, so SameSite=Lax login cookies are dropped and
  // the app bounces back to its login screen (app-n, 2026-11-14). Ports do not matter.
  const LOCAL = new Set(['localhost', '127.0.0.1', '[::1]', '0.0.0.0']);
  function sameSite(u) {
    if (!u) return u;
    try {
      const x = new URL(u);
      if (LOCAL.has(x.hostname) && LOCAL.has(location.hostname) && x.hostname !== location.hostname) {
        x.hostname = location.hostname;
        return x.href.replace(/\/$/, u.endsWith('/') ? '/' : '');
      }
    } catch (e) { /* not a URL: leave it */ }
    return u;
  }
  const frames = new Map();            // key -> {iframe, overlay, url, t0, phase}
  const autostart = new Set();         // keys opened from this page -> start their program once
  let lastActiveKey = null;

  // ---------- tiny DOM helpers
  function h(tag, cls, ...kids) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    for (const k of kids) if (k != null) e.append(k);
    return e;
  }
  const fmtPct = v => v == null ? '—' : (v >= 10 ? Math.round(v) : v.toFixed(1)) + '%';
  const fmtDur = s => s < 60 ? s + ' วิ' : s < 3600 ? Math.floor(s / 60) + ' นาที' : Math.floor(s / 3600) + ' ชม. ' + Math.floor(s % 3600 / 60) + ' น.';
  const leafOf = k => k.split('/').pop();

  // ---------- sparkline: area + line, autoscaled to max(floor, peak)
  let gid = 0;
  function spark(values, color, { w = 120, hgt = 28, floor = 10, max = null, sw = 1.6 } = {}) {
    const svg = document.createElementNS(SVGNS, 'svg');
    svg.setAttribute('viewBox', `0 0 ${w} ${hgt}`);
    svg.setAttribute('preserveAspectRatio', 'none');
    svg.classList.add('spark');
    const vals = (values || []).slice(-90);
    if (vals.length < 2) return svg;
    const top = max || Math.max(floor, ...vals) * 1.1;
    const step = w / (vals.length - 1);
    const pts = vals.map((v, i) => [i * step, hgt - 1 - Math.min(v, top) / top * (hgt - 3)]);
    const line = pts.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join(' ');
    const id = 'sg' + (++gid);
    svg.innerHTML =
      `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1">` +
      `<stop offset="0" stop-color="${color}" stop-opacity=".45"/><stop offset="1" stop-color="${color}" stop-opacity="0"/></linearGradient></defs>` +
      `<path d="${line} L${w} ${hgt} L0 ${hgt} Z" fill="url(#${id})" stroke="none"/>` +
      `<path d="${line}" fill="none" stroke="${color}" stroke-width="${sw}" vector-effect="non-scaling-stroke" stroke-linejoin="round"/>` +
      `<circle cx="${pts[pts.length - 1][0]}" cy="${pts[pts.length - 1][1]}" r="2.2" fill="${color}"/>`;
    return svg;
  }

  // ---------- machine + account values (same for every tab) -> compact chips in the top header;
  // the sidebar holds only the active tab's own numbers (user, 2026-11-19)
  function renderHeader(m) {
    const L = m.latest || {};
    // statusline look (user's reference, 2026-11-19): "CPU ░░▓▓ 12% │ RAM ▓▓▓░ 44% │ C: …" -
    // mono text, a dotted teal track with a solid fill, one colour; orange from 75 %, red from 90 %
    const item = (label, pct, tip) => {
      const v = Math.max(0, Math.min(100, pct || 0));
      const fill = h('i');
      fill.style.width = v + '%';
      // short label for a narrow window: 2 letters (CPU -> CP, RAM -> RA, C: -> C:)
      const short = label.length <= 2 ? label : label.endsWith(':') ? label : label.slice(0, 2);
      const c = h('div', 'hchip' + (v >= 90 ? ' hot' : v >= 75 ? ' warm' : ''),
        h('span', 'hl', label), h('span', 'hs', short), h('span', 'hbar', fill), h('b', '', fmtPct(pct)));
      c.dataset.lbl = label;
      c.title = label + ' · ' + tip;
      return c;
    };
    // Claude limits first: chips that do not fit drop out at the end, and 5h / wk are the ones
    // the user watches (wk vanished when the 🧪 button narrowed the bar, 2026-12-14)
    const kids = [];
    const lims = L.limits || [];
    for (const want of ['5h', 'wk']) {
      if (lims.some(l => l.lbl === want)) continue;
      const c = item(want, null, 'Claude limit ' + (want === '5h' ? '5 ชม.' : 'สัปดาห์') +
        ' — Claude Code ไม่ได้ส่งค่านี้มาใน statusline (rate_limits ไม่มี ' + (want === '5h' ? 'five_hour' : 'seven_day') + ') ดูด้วย /usage');
      c.classList.add('none');
      kids.push(c);
    }
    for (const l of lims) {
      const nowS = Date.now() / 1000;
      const left = l.resetsAt ? Math.max(0, l.resetsAt - nowS) : null;
      const age = l.at ? Math.max(0, Math.round(nowS - l.at)) : null;
      kids.push(item(l.lbl, l.pct, 'Claude limit ' + (l.lbl === '5h' ? '5 ชม.' : l.lbl === 'wk' ? 'สัปดาห์' : l.lbl) + ' (ทั้งบัญชี)' +
        (l.reset ? ' · รีเซ็ตแล้ว (เดิม ' + fmtPct(l.wasPct) + ') รอ statusline ส่งค่าใหม่'
          : left != null ? ' · รีเซ็ตใน ' + fmtDur(Math.round(left)) : '') +
        (age != null ? ' · ค่าจาก statusline เมื่อ ' + fmtDur(age) + ' ก่อน' : '')));
    }
    // CPU/RAM: mean of the last minute of 2 s samples - one 2 s sample per minute jumped
    // 20 % <-> 64 % and read as wrong (user, 2026-12-22)
    const avg = (arr, cur) => {
      const xs = (arr || []).slice(-30).filter(v => v != null);
      return xs.length ? xs.reduce((a, b) => a + b, 0) / xs.length : cur;
    };
    const cpuAvg = avg(m.cpu, L.cpu), ramAvg = avg(m.ram, L.ram);
    const order = { '5h': 0, wk: 1 };
    kids.sort((a, b) => (order[a.dataset.lbl] ?? 2) - (order[b.dataset.lbl] ?? 2));
    kids.push(
      item('CPU', cpuAvg, 'CPU ทั้งเครื่อง เฉลี่ย 1 นาที · ตอนนี้ ' + fmtPct(L.cpu) + ' · ' + (L.ncpu || '?') + ' cores'),
      item('RAM', ramAvg, 'RAM ทั้งเครื่อง เฉลี่ย 1 นาที · ' + (L.ramUsedGB ?? '?') + ' / ' + (L.ramTotalGB ?? '?') + ' GB'),
      ...(L.disks || []).map(d => item(d.name, d.pct, 'ดิสก์ ' + d.name + ' · ใช้ ' + d.usedGB + ' / ' + d.totalGB + ' GB · ว่าง ' + (d.totalGB - d.usedGB) + ' GB')));
    hdrEl.replaceChildren(...kids);
    fitHeader();
  }

  // full chips when they all fit, else the compact form (2-letter label, no bar) - a narrow
  // window showed only "5h —" and dropped everything else (user, 2026-12-14)
  function fitHeader() {
    hdrEl.classList.remove('compact');
    const dropped = () => {
      const box = hdrEl.getBoundingClientRect();
      return [...hdrEl.children].some(c => c.getBoundingClientRect().top >= box.bottom - 2);
    };
    if (hdrEl.children.length && dropped()) hdrEl.classList.add('compact');
  }
  if (typeof ResizeObserver !== 'undefined') {
    let fitT = 0;
    new ResizeObserver(() => { clearTimeout(fitT); fitT = setTimeout(fitHeader, 100); }).observe(hdrEl.parentNode);
  }

  // ---------- CPU of every open program + every core of the machine (user, 2026-12-28)
  // Windows does not say which core a program ran on, so a program shows how many cores' worth
  // it used; the % per core is the whole machine's.
  function coreRows(L) {
    const n = L.ncpu || 0;
    const rows = Object.entries(L.sess || {}).map(([id, v]) => ({ id, key: v.key,
      cores: v.coresUsed ?? ((v.cpu || 0) + (v.appCpu || 0)) * n / 100 }));   // older server: last sample
    return rows.map(r => ({ ...r, pct: n ? r.cores / n * 100 : 0 }));
  }
  // cores on top of the Launcher; the programs in a tab's left panel, or under the cores in the
  // program list, which has no left panel (user, 2026-12-28). A full row below the header, in even
  // columns: inside the header it wrapped raggedly and pushed the header up (user, 2026-12-31)
  const coreEl = $('coreBar');
  function renderCores(L) {
    coreEl.hidden = !L || !L.ncpu;
    if (coreEl.hidden) return;
    const cell = v => { const f = h('i'); f.style.width = v + '%'; return h('span', 'ccell', f); };
    const activeId = typeof WebTerm !== 'undefined' ? WebTerm.active : null;
    const kids = (L.cores || []).map((v, i) => {
      const c = h('div', 'ccore' + (v >= 90 ? ' hot' : v >= 75 ? ' warm' : ''), h('span', '', 'C' + (i + 1)), cell(v), h('b', '', Math.round(v) + '%'));
      c.title = 'core ' + (i + 1) + ' · ' + v + '% เฉลี่ย 30 วินาที (ทุกโปรแกรมรวมกัน)';
      return c;
    });
    const progs = wrap.hidden ? progRows(L, activeId, 'cprog') : [];
    coreEl.replaceChildren(h('div', 'cgrid', ...kids), ...(progs.length ? [h('div', 'pgrid', ...progs)] : []));
  }
  function progRows(L, activeId, cls) {
    return coreRows(L).map(r => {
      const c = h('div', cls + (r.id === activeId ? ' on' : ''), h('span', '', leafOf(r.key)),
        h('b', '', r.cores.toFixed(1) + ' core'), h('span', '', fmtPct(r.pct)));
      c.title = r.key + '\nใช้เทียบเท่า ' + r.cores.toFixed(2) + ' core จาก ' + L.ncpu + ' (' + fmtPct(r.pct) + ' ของเครื่อง) เฉลี่ย 30 วินาที' +
        '\nรวม claude, งานที่ claude สั่ง และตัวโปรแกรม · ไม่รวม PostgreSQL / Docker / Defender ที่ใช้ร่วมกัน';
      return c;
    });
  }
  async function pollCores() {                       // the program list; a tab has its own 2 s poll
    if (!wrap.hidden || document.hidden) return;
    try { renderCores((await fetch('/api/webterm/metrics').then(r => r.json())).latest); } catch (e) { /* next round */ }
  }
  setInterval(pollCores, 4000);
  pollCores();

  // ---------- the active tab's own resources (top of the sidebar)
  function renderTab(m) {
    const id = typeof WebTerm !== 'undefined' ? WebTerm.active : null;
    const s = m && m.latest && m.latest.sess && id ? m.latest.sess[id] : null;
    if (!s) { sysEl.replaceChildren(); return; }
    const hist = (m.sess || {})[id] || {};
    const card = (label, color, value, sub, series, opts) => {
      const c = h('div', 'mcard');
      c.style.setProperty('--c', color);
      c.append(h('div', 'mtop', h('span', 'mlbl', label), h('b', 'mval', value)), h('div', 'msub', sub));
      if (series) c.append(spark(series, color, opts));
      return c;
    };
    const kids = [h('div', 'shead tabhead', 'tab นี้')];
    kids.push(card('Claude', COLORS.cpu, fmtPct(s.cpu), s.mem + ' MB · ' + s.procs + ' process', hist.cpu, { floor: 5 }));
    if (s.appProcs) kids.push(card('โปรแกรม', COLORS.app, fmtPct(s.appCpu), s.appMem + ' MB · ' + s.appProcs + ' process', hist.app, { floor: 5 }));
    // context % is already in the box footer (user, 2026-11-19) -> session facts shown nowhere else
    const ses = card('Session', COLORS.mem, fmtDur(s.uptime || 0), (s.model || '—') +
      (s.txAge != null ? ' · ล่าสุด ' + (s.txAge < 60 ? 'เมื่อกี้' : fmtDur(s.txAge) + ' ก่อน') : ''), null);
    ses.title = 'เปิด tab มาแล้ว ' + fmtDur(s.uptime || 0) + ' · model ' + (s.model || '—') +
      (s.txAge != null ? '\nClaude เขียน transcript ครั้งล่าสุด ' + fmtDur(s.txAge) + ' ที่แล้ว' : '');
    kids.push(ses);
    if (typeof s.cost === 'number' || s.out) {
      const use = card('ใช้ไป', COLORS.ctx, typeof s.cost === 'number' ? '$' + s.cost.toFixed(2) : '—',
        'output ' + (s.out || '—') + ' tokens', null);
      use.title = 'ค่าใช้จ่ายโดยประมาณของ session นี้ (จาก statusline ของ claude) · output tokens ' + (s.out || '—');
      kids.push(use);
    }
    if (m.latest.ncpu) kids.push(h('div', 'ccard', h('div', 'chead', 'CPU แต่ละโปรแกรม'), ...progRows(m.latest, id, 'crow')));
    sysEl.replaceChildren(...kids);
  }

  // ---------- program info (bottom of the sidebar)
  function chip(text, cls) { return h('span', 'ichip' + (cls ? ' ' + cls : ''), text); }

  const DB_COLOR = { 'PostgreSQL': '#4aa8ff', 'SQL Server': '#ff6b6b', 'MySQL': '#ffb547', 'SQLite': '#9be37a',
    'MongoDB': '#36d67a', 'Redis': '#ff4a3d', 'Db2': '#5fb3ff', 'SAP HANA': '#ffd166', 'Oracle': '#ff7a45' };

  const DB_SHORT = { 'PostgreSQL': 'PG', 'SQL Server': 'MSSQL', 'MongoDB': 'Mongo', 'SAP HANA': 'HANA' };

  function renderInfo(key) {
    if (!key) { infoEl.replaceChildren(); return; }
    const hit = infoCache.get(key);
    if (!hit || Date.now() - hit.at > 30000) loadInfo(key);
    if (!hit || !hit.data) { infoEl.replaceChildren(h('div', 'muted small', 'กำลังอ่านข้อมูลโปรแกรม…')); return; }
    const d = hit.data;
    const p = (typeof projects !== 'undefined' && projects.find(x => x.key === key)) || {};
    // icons + short values, details in the tooltip, no scrolling (user, 2026-11-18)
    const st = p.state || d.state || 'stopped';
    const name = h('b', '', leafOf(key));
    name.title = d.path + (d.service ? '\n' + d.service : '');
    const tech = [...d.languages, ...d.frameworks].map(techBadge);
    const tiles = [];
    // full-width cards: big icon + what it is (label) + its value; details stay in the tooltip
    // (user, 2026-11-19 - replaces the icon-only pills that dropped their words to fit)
    const tile = (label, icon, text, color, tip, dot, opts) => {
      const t = h(opts && opts.href ? 'a' : 'div', 'itile' + (dot ? ' hasdot' : ''), h('span', 'ii', icon),
        h('span', 'itx', h('span', 'itl', label), h('span', 'itv', text || '—')));
      if (opts && opts.href) { t.href = opts.href; t.target = '_blank'; t.rel = 'noopener'; }
      t.style.setProperty('--c', color);
      if (dot) t.append(h('i', 'idot ' + dot));
      t.title = tip;
      tiles.push(t);
    };
    const mode = (d.mode || '').toLowerCase();
    const prd = /prd|prod/.test(mode);
    tile('Mode', prd ? '🚀' : '🛠️', prd ? 'prd' : /dev/.test(mode) ? 'dev' : (d.mode || '—'), '#3ecf6a', 'mode: ' + (d.mode || '—'));
    tile('Start', d.docker ? '🐳' : '▶️', d.hasStart ? (d.docker ? 'Docker' : 'start.ps1') : 'ไม่มี', '#3ecf6a',
      d.hasStart ? 'docs\\start.ps1' + (d.docker ? ' · Docker' : '') : 'ไม่มี docs\\start.ps1', d.hasStart ? 'good' : 'bad');
    const url = p.url || d.url || '';
    if (url) tile('เว็บ', '🌐', url.replace(/^https?:\/\//, '').replace(/\/$/, ''), '#5ad1e6', 'URL: ' + url + ' (คลิกเพื่อเปิด)', '', { href: url });
    for (const x of d.ports) {
      const live = (p.live_ports || []).includes(x.port);
      const role = (x.role || '').toLowerCase();
      tile('Port ' + (x.role || ''), /api/.test(role) ? '🔌' : /web/.test(role) ? '🖥️' : '🔢', ':' + x.port, '#3ecf6a',
        ':' + x.port + ' ' + (x.role || '') + ' · ' + (x.service || '') + ' · ' + (x.status || '') + (live ? ' · กำลังฟังอยู่' : ''), live ? 'good' : '');
    }
    if (d.databases.length) for (const db of d.databases) {
      tile('Database' + (db.remote ? ' · remote' : ''), db.remote ? '☁️' : '🛢️', (DB_SHORT[db.engine] || db.engine) + (db.name ? ' / ' + db.name : ''), DB_COLOR[db.engine] || '#ffb020',
        db.engine + ' · ' + db.where + (db.name ? ' / ' + db.name : '') + ' · ' + (db.remote ? 'remote' : 'local') + '\nจาก ' + db.via);
    } else tile('Database', '🛢️', 'ไม่มี', '#929c95', 'ไม่พบฐานข้อมูลใน .env');
    for (const x of (p.deps || d.deps || [])) {
      tile('Dependency', '🔗', x.label, '#ff6fb1', x.label + (x.port ? ' :' + x.port : '') + ' · ' + (x.up === false ? 'ไม่ทำงาน' : x.up ? 'ทำงาน' : (x.remote ? 'remote' : 'local')),
        x.up === false ? 'bad' : x.up ? 'good' : '');
    }
    for (const s of d.servers) tile('Server', s.remote ? '☁️' : '🔗', s.key, s.remote ? '#ff9f43' : '#ff6fb1', s.key + ': ' + s.url);
    const g = d.git || {};
    const gs = typeof gitSync !== 'undefined' ? gitSync[key] : null;
    const ds = typeof deploySync !== 'undefined' ? deploySync[key] : null;
    if (g.branch) tile('Branch' + (g.changed ? ' · แก้ค้าง ' + g.changed : ''), '🌿', g.branch, '#b388ff',
      'branch ' + g.branch + (g.changed ? ' · แก้ค้าง ' + g.changed + ' ไฟล์' : ' · สะอาด') +
      (g.last ? '\n' + g.last.hash + ' ' + g.last.subject + ' · ' + g.last.when : ''), g.changed ? 'warn' : 'good');
    else tile('Branch', '🌿', 'ไม่มี git', '#929c95', 'ไม่มี git');
    const GS = { synced: 'push ครบแล้ว', dirty: 'ยังไม่ push', none: 'ยังไม่มี repo' };
    if (gs) tile('GitHub', '🐙', GS[gs] || gs, '#b388ff', 'GitHub: ' + (GS[gs] || gs),
      gs === 'synced' ? 'good' : gs === 'dirty' ? 'warn' : '');
    if (ds || (d.deploy && d.deploy.app)) tile('DEV / PRD', '📦', ds ? (ds.dev ? ds.dev.s : '—') + ' / ' + (ds.prd ? ds.prd.s : '—') : (d.deploy.app || '—'), '#b388ff',
      'DEV / PRD: ' + (ds ? (ds.dev ? ds.dev.s : '—') + ' / ' + (ds.prd ? ds.prd.s : '—') : '—') + (d.deploy && d.deploy.app ? '\ndploy: ' + d.deploy.app + ' · ' + d.deploy.runtime : ''));
    if (d.env.length) tile('.env', '🔑', d.env.length + ' ค่า', '#ffb020',
      (d.envFiles.join(', ') || '.env') + ' (ค่าลับถูกซ่อน)\n' + d.env.map(e => e.key + ' = ' + (e.value || '""')).join('\n'));
    if (d.progress) tile('PROGRESS.md', '📝', d.progress.replace(/\s+/g, ' ').slice(0, 60), '#5ad1e6', 'PROGRESS: ' + d.progress);
    infoEl.replaceChildren(h('div', 'ihead', name, chip(STATE_TH[st] || st, 'st-' + st)),
      ...(tech.length ? [h('div', 'itech', ...tech)] : []), h('div', 'igrid', ...tiles));
  }
  // language / framework -> a small logo-like badge (glyph or 2-letter mark in the brand colour)
  const TECH = [
    [/^typescript/i, 'TS', '#3178c6'], [/^javascript/i, 'JS', '#f7df1e'], [/^python/i, '🐍', '#4b8bbe'],
    [/^react/i, '⚛', '#61dafb'], [/^vite/i, '⚡', '#a78bfa'], [/^next/i, '▲', '#e5e7eb'], [/^vue/i, 'V', '#42b883'],
    [/^node/i, '⬢', '#68a063'], [/^(express|fastify)/i, 'ex', '#9ca3af'], [/^(flask|fastapi|django)/i, '🐍', '#22c55e'],
    [/^php/i, '🐘', '#8892bf'], [/^laravel/i, 'L', '#ff2d20'], [/^(c#|\.net|asp)/i, '#', '#9b4f96'], [/^java\b/i, '☕', '#f89820'],
    [/^go\b/i, 'Go', '#00add8'], [/^rust/i, '🦀', '#dea584'], [/^kotlin/i, 'K', '#a97bff'], [/^(android|flutter)/i, '📱', '#3ddc84'],
    [/^electron/i, '⚛', '#9feaf9'], [/^tailwind/i, '≋', '#38bdf8'], [/^docker/i, '🐳', '#2496ed'], [/^powershell/i, '>_', '#5391fe'],
    [/^(html|css)/i, '</>', '#e34f26'], [/^(sql|t-sql)/i, '🛢', '#ffb020'], [/^abap|sap/i, 'S', '#0faaff'],
  ];
  function techBadge(name) {
    const hit = TECH.find(t => t[0].test(name));
    const mark = hit ? hit[1] : name.slice(0, 2);
    const b = h('span', 'tbadge', h('i', /^[\w<>/#_≋.-]+$/.test(mark) ? 'txt' : 'emo', mark), h('span', 'tn', name));
    b.style.setProperty('--c', hit ? hit[2] : '#929c95');
    b.title = name;
    return b;
  }
  const STATE_TH = { running: 'รันอยู่', stopped: 'หยุดอยู่', starting: 'กำลังเริ่ม', error: 'ผิดพลาด' };

  async function loadInfo(key) {
    const hit = infoCache.get(key);
    if (hit && hit.loading) return;
    infoCache.set(key, { ...(hit || { at: 0 }), loading: true });
    try {
      const r = await fetch('/api/webterm/info?project=' + encodeURIComponent(key)).then(x => x.json());
      if (r.ok) infoCache.set(key, { at: Date.now(), data: r });
      else infoCache.delete(key);
    } catch (e) { infoCache.delete(key); }
    if (activeKey() === key) renderInfo(key);
  }

  // ---------- the program's web page (right)
  function activeKey() {
    const t = WebTerm.sessions().find(s => s.id === WebTerm.active);
    return t ? t.key : null;
  }

  function projectOf(key) {
    return (typeof projects !== 'undefined' && projects.find(p => p.key === key)) || null;
  }

  const ZOOM_KEY = 'launcher.webzoom';
  let zooms = {};
  try { zooms = JSON.parse(localStorage.getItem(ZOOM_KEY) || '{}') || {}; } catch (e) { zooms = {}; }
  function zoomOf(key) { const z = +zooms[key]; return z >= 0.3 && z <= 3 ? z : 1; }
  function applyZoom(f, z) {
    // a cross-site page cannot be zoomed from outside, so the iframe is drawn 1/z the size and scaled by z
    const s = f.iframe.style;
    if (Math.abs(z - 1) < 0.01) { s.width = s.height = s.transform = s.transformOrigin = ''; return; }
    s.width = (100 / z) + '%'; s.height = (100 / z) + '%';
    s.transform = 'scale(' + z + ')'; s.transformOrigin = '0 0';
  }
  function setZoom(key, z) {
    z = Math.round(Math.min(3, Math.max(0.3, z)) * 10) / 10;
    if (z === 1) delete zooms[key]; else zooms[key] = z;
    try { localStorage.setItem(ZOOM_KEY, JSON.stringify(zooms)); } catch (e) { /* ignore */ }
    renderWeb();
  }

  // ---------- ◀ ▶ inside the program's page (user, 2026-11-21)
  // The page is cross-origin, so its own history is out of reach; but every navigation inside an
  // iframe is an entry of the top window's joint session history, so history.back()/forward() step
  // the iframe. The pane keeps its own model of which program each entry belongs to (history.length
  // grows = the visible program navigated; a page load we did not cause = new entry) and enables a
  // button only when the next step would move the program on screen, never a hidden one.
  // A sentinel entry keeps a stray "back" from leaving the Launcher itself.
  const nav = { log: [], pos: 0, len: 0, busyTo: 0 };
  try {
    history.replaceState({ launcher: 0 }, '');
    history.pushState({ launcher: 1 }, '');
  } catch (e) { /* ignore */ }
  nav.len = history.length;
  window.addEventListener('popstate', e => {
    if (e.state && e.state.launcher === 0) {      // went back past every page entry: stay in the Launcher
      try { history.pushState({ launcher: 1 }, ''); } catch (er) { /* ignore */ }
      nav.log = []; nav.pos = 0; nav.len = history.length;
      renderWeb();
    }
  });
  function navPush(key, n) {
    nav.log.length = nav.pos;
    for (let i = 0; i < n; i++) nav.log.push(key);
    nav.pos = nav.log.length;
  }
  function navPoll() {
    const L = history.length;
    if (L > nav.len) { const k = activeKey(); if (k) navPush(k, L - nav.len); }
    nav.len = L;
  }
  function navLoaded(key) {
    // a full page load we did not ask for while forward entries exist = a new entry replaced them
    if (Date.now() < nav.busyTo) return;
    if (history.length === nav.len && nav.pos < nav.log.length) navPush(key, 1);
  }
  const canBack = key => nav.pos > 0 && nav.log[nav.pos - 1] === key;
  const canFwd = key => nav.pos < nav.log.length && nav.log[nav.pos] === key;
  function navGo(key, d) {
    navPoll();
    if (d < 0 ? !canBack(key) : !canFwd(key)) return;
    nav.pos += d;
    nav.busyTo = Date.now() + 1500;
    if (d < 0) history.back(); else history.forward();
    renderWeb();
  }
  setInterval(() => { const before = nav.pos + ':' + nav.log.length; navPoll();
    if (before !== nav.pos + ':' + nav.log.length) renderWeb(); }, 400);

  // ---------- the page the program is on (user, 2026-11-21: "refresh stays on the page I'm on")
  // A cross-origin iframe's location is unreadable, so a program that wants this posts
  // {type:'launcher:page', href} on load and href '' on pagehide (app-d crm-topbar.js). Only a
  // message from that program's own frame and on the origin of its URL counts. Kept in localStorage
  // so the Launcher's own F5 reopens the same page; a page that does not post falls back to home.
  const PAGE_KEY = 'launcher.webpage';
  let pages = {};
  try { pages = JSON.parse(localStorage.getItem(PAGE_KEY) || '{}') || {}; } catch (e) { pages = {}; }
  let leaving = false;
  window.addEventListener('pagehide', () => { leaving = true; });
  const originOf = u => { try { return new URL(u).origin; } catch (e) { return ''; } };
  function savePages() { try { localStorage.setItem(PAGE_KEY, JSON.stringify(pages)); } catch (e) { /* ignore */ } }
  window.addEventListener('message', e => {
    const d = e.data;
    if (leaving || !d || d.type !== 'launcher:page' || typeof d.href !== 'string') return;
    for (const [k, f] of frames) {
      if (e.source !== f.iframe.contentWindow) continue;
      if (!f.url || e.origin !== originOf(f.url)) return;
      if (d.href && originOf(d.href) !== e.origin) return;
      if (d.href) pages[k] = d.href; else delete pages[k];
      savePages();
      return;
    }
  });
  // answers typed in the Flow page's lists (คำถาม / รอคุณ / Error) go to that program's own tab as one prompt
  // (user, 2026-12-28). Only from our own Flow frame, and only while it shows the tab on screen
  window.addEventListener('message', async e => {
    const d = e.data, f = flowBox.querySelector('iframe.xpm');
    if (!d || d.type !== 'flow:answer' || !f || e.source !== f.contentWindow || e.origin !== location.origin) return;
    const key = activeKey();
    let r = { ok: false, error: 'หน้า Flow ไม่ตรงกับ tab ที่เปิดอยู่' };
    if (key && f.dataset.src.endsWith('#' + d.project) && typeof d.text === 'string' && d.text.trim()) r = await WebTerm.sendText(WebTerm.active, d.text.slice(0, 20000));
    e.source.postMessage({ type: 'flow:answered', id: d.id, ok: !!r.ok, error: r.error || '' }, e.origin);
  });
  // where to (re)open: the remembered page if it is on the same server as home, else home
  function pageFor(key, home) {
    const p = pages[key];
    return p && originOf(p) === originOf(home) ? p : home;
  }

  function frameFor(key) {
    let f = frames.get(key);
    if (f) return f;
    const box = h('div', 'wframe');
    const iframe = document.createElement('iframe');
    iframe.setAttribute('referrerpolicy', 'no-referrer');
    iframe.hidden = true;
    const overlay = h('div', 'boot');
    const prog = h('div', 'wprog');                // thin top bar while ⟳ reloads the page
    box.append(iframe, overlay, prog);
    webBody.append(box);
    f = { box, iframe, overlay, prog, url: '', t0: Date.now(), phase: '' };
    iframe.addEventListener('load', () => {
      if (!iframe.src || iframe.src === 'about:blank') return;
      progDone(f);
      navPoll();
      navLoaded(key);
      f.phase = 'ready';
      overlay.classList.add('gone');
      iframe.hidden = false;
    });
    frames.set(key, f);
    return f;
  }

  // ⟳ progress: creeps to ~90 % while the page loads, jumps to 100 % and fades on the iframe's load
  // event (which also fires for an error page, so the bar never hangs); 30 s guard as a backstop.
  function progStart(f) {
    clearTimeout(f.progTo);
    f.prog.className = 'wprog';
    void f.prog.offsetWidth;                       // restart the transition from 0
    f.prog.className = 'wprog run';
    f.progTo = setTimeout(() => progDone(f), 30000);
  }
  function progDone(f) {
    if (!f.prog.classList.contains('run')) return;
    clearTimeout(f.progTo);
    f.prog.className = 'wprog done';
  }

  function bootScreen(f, p, phase) {
    if (f.phase === phase) {                 // keep the animation running; refresh only the live text
      if (f.timeEl) f.timeEl.textContent = Math.round((Date.now() - f.t0) / 1000) + ' วินาที';
      if (f.reasonEl) f.reasonEl.textContent = (p && p.reason) || '';
      return;
    }
    f.phase = phase;
    const name = leafOf(p ? p.key : '');
    // phases in order: starting (start.ps1 job) -> waitport (processes up, web port not yet) -> loading (iframe)
    const rank = { idle: 0, error: 0, starting: 1, waitport: 2, loading: 3 }[phase] || 0;
    const deps = (p && p.deps && p.deps.length) ? ' (' + p.deps.map(d => d.label).join(', ') + ')' : '';
    const steps = [
      ['สั่ง docs\\start.ps1', rank >= 1],
      ['process + dependency' + deps, rank >= 2],
      ['รอพอร์ตเว็บ ' + (p && p.web_port ? ':' + p.web_port : ''), rank >= 3],
      ['โหลดหน้าเว็บ', false],
    ];
    const secs = Math.round((Date.now() - f.t0) / 1000);
    const orb = h('div', 'orb', h('i', 'r1'), h('i', 'r2'), h('i', 'r3'), h('b', '', name.slice(0, 2).toUpperCase()));
    const title = { error: 'เริ่มไม่สำเร็จ', idle: 'ยังไม่ได้รัน', loading: 'กำลังโหลดหน้าเว็บ',
      waitport: 'โปรแกรมรันแล้ว รอหน้าเว็บ…' }[phase] || 'กำลังเริ่ม ' + name;
    const list = h('ol', 'bsteps', ...steps.map(([t, done], i) => {
      const cur = !done && (i === 0 || steps[i - 1][1]) && phase !== 'error' && phase !== 'idle';
      return h('li', done ? 'done' : cur ? 'cur' : '', t);
    }));
    f.reasonEl = h('div', 'breason', (p && p.reason) || '');
    f.timeEl = null;
    const kids = [orb, h('div', 'btitle', title), f.reasonEl];
    if (rank >= 1) {
      f.timeEl = h('div', 'btime', secs + ' วินาที');
      kids.push(h('div', 'bshim'), f.timeEl);
    }
    kids.push(list);
    if (phase === 'error' && p) {
      const b = h('button', 'gh-go', 'ดู log');
      b.onclick = () => showLogs(p);
      const again = h('button', 'ghost', 'ลองใหม่');
      again.onclick = () => startProgram(p.key, true);
      kids.push(h('div', 'bbtns', b, again));
    }
    if (phase === 'idle' && p && p.has_start) {
      const b = h('button', 'gh-go', '▶ Start');
      b.onclick = () => startProgram(p.key, true);
      kids.push(h('div', 'bbtns', b));
    }
    f.overlay.className = 'boot' + (phase === 'error' ? ' err' : phase === 'idle' ? ' idle' : '');
    f.overlay.replaceChildren(h('div', 'bcard', ...kids));
  }

  async function startProgram(key, manual) {
    const f = frameFor(key);
    f.t0 = Date.now();
    f.phase = '';
    try {
      const r = await fetch('/api/start', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ project: key, from: 'webpane' }) }).then(x => x.json());
      if (!r.ok) throw new Error(r.error || 'start failed');
      if (typeof pending !== 'undefined') pending.add(key);
    } catch (e) {
      if (manual) toast('Start ' + key + ': ' + e.message, true);
    }
    update();
  }

  function renderWeb() {
    const key = activeKey();
    const paneMode = modeOf(key);
    const p = key ? projectOf(key) : null;
    for (const [k, f] of frames) f.box.hidden = k !== key;
    const hasWeb = !!(p && (p.url || p.planned_url));
    wrap.classList.toggle('noweb', !key);
    // a program without a card (new, or no start command yet) must not leave the pane blank in either
    // mode: Flow needs only the tab's key (app-n, 2026-12-24), and Web without the toggle was a
    // dead end that F5 did not cure, the mode is remembered (user, 2026-12-31)
    const listed = typeof projects !== 'undefined' && projects.length > 0;
    appCard.hidden = !key || hasWeb || !(p || listed);
    if (!key) { webHead.dataset.sig = ''; webHead.replaceChildren(); flowBox.hidden = true; FlowView.hide(); return; }
    if (paneMode === 'flow') {     // no page load and no autostart: Flow only reads the checklist
      for (const f of frames.values()) f.box.hidden = true;
      appCard.hidden = true;
      flowBox.hidden = false;
      const hd = FlowView.header(key, null);
      const sig = 'flow\u0000' + key + '\u0000' + hd.sig;      // key: the toggle belongs to one program
      if (webHead.dataset.sig !== sig || !webHead.firstChild) {
        webHead.dataset.sig = sig;
        webHead.replaceChildren(...FlowView.header(key, modeToggle(key)).nodes);
      }
      FlowView.show(key);
      return;
    }
    flowBox.hidden = true;
    FlowView.hide();
    if (!hasWeb) {                 // not a web program: plain static card, nothing to load or start
      const name = leafOf(key);
      if (appCard.dataset.key !== key) {
        appCard.dataset.key = key;
        const toFlow = h('button', 'gh-go', '◀ กลับไปหน้า Flow');
        toFlow.onclick = () => switchTo(key, 'flow');
        appCard.replaceChildren(h('div', 'bcard',
          h('div', 'appicon', name.slice(0, 2).toUpperCase()),
          h('div', 'btitle', name),
          h('div', 'apptag', 'Application'),
          h('div', 'breason', 'โปรแกรมนี้ไม่มีหน้าเว็บ — ทำงานผ่าน terminal / หน้าต่างของตัวเอง'),
          h('div', 'bbtns', toFlow)));
      }
      if (webHead.dataset.sig !== 'app\u0000' + key) {      // rebuilt every poll, a click on the toggle got lost
        webHead.dataset.sig = 'app\u0000' + key;
        webHead.replaceChildren(modeToggle(key), h('span', 'wenv', 'APP'), h('span', 'wurl', key));
      }
      return;
    }
    const f = frameFor(key);
    f.box.hidden = false;
    const st = p.state;
    const url = sameSite(p.url || p.planned_url);
    // header: status · url · reload · open outside
    const dot = h('span', 'wdot st-' + (f.phase === 'ready' ? 'running' : st));
    const reload = h('button', 'iconbtn', '⟳');
    reload.title = 'โหลดหน้าใหม่';
    reload.onclick = () => { if (f.url) { progStart(f); f.iframe.src = pageFor(key, f.url); } };
    const ready = f.phase === 'ready';
    const bk = ready && canBack(key), fw = ready && canFwd(key);
    const back = h('button', 'iconbtn', '◀');
    back.title = 'ย้อนกลับ (หน้าก่อนหน้าในโปรแกรมนี้)'; back.disabled = !bk; back.onclick = () => navGo(key, -1);
    const fwd = h('button', 'iconbtn', '▶');
    fwd.title = 'ไปข้างหน้า'; fwd.disabled = !fw; fwd.onclick = () => navGo(key, 1);
    const ext = h('a', 'iconbtn', '↗');
    ext.href = url; ext.target = '_blank'; ext.rel = 'noopener'; ext.title = 'เปิดในแท็บใหม่ของ browser';
    const env = h('span', 'wenv', 'LOCAL');
    env.title = 'แสดงจากเครื่องนี้ (dev) — ไม่ใช่ PRD';
    // zoom of this program's page only (the iframe), remembered per program (user, 2026-11-19)
    const z = zoomOf(key);
    const zBtn = (txt, tip, fn) => { const b = h('button', 'iconbtn wz', txt); b.title = tip; b.onclick = fn; return b; };
    const zOut = zBtn('−', 'ย่อหน้าเว็บนี้', () => setZoom(key, z - 0.1));
    const zPct = zBtn(Math.round(z * 100) + '%', 'กลับเป็น 100%', () => setZoom(key, 1));
    zPct.classList.add('wzpct');
    const zIn = zBtn('+', 'ขยายหน้าเว็บนี้', () => setZoom(key, z + 0.1));
    const act = (path, txt, tip) => { const b = h('button', 'iconbtn wtxt', txt); b.title = tip;
      b.onclick = () => post(path, key).then(r => { if (r && r.ok === false) toast(r.error, true); }).catch(e => toast(e.message, true)); return b; };
    const docs = act('/api/revealdocs', '📁 docs', 'เปิดโฟลเดอร์ docs ของโปรแกรมนี้');
    const envB = act('/api/openenv', '.env', 'เปิดไฟล์ .env ของโปรแกรมนี้');
    applyZoom(f, z);
    // rebuild only when something shown changed: renderWeb runs several times a second and a
    // button replaced between mouse-down and mouse-up loses the click (↗ "did nothing", 2026-11-20)
    const sig = [key, url, dot.className, z, bk, fw].join('\u0000');
    if (webHead.dataset.sig !== sig || !webHead.firstChild) {
      webHead.dataset.sig = sig;
      webHead.replaceChildren(modeToggle(key), dot, env, back, fwd, h('span', 'wurl mono', url), zOut, zPct, zIn, docs, envB, reload, ext);
    }

    // once the page has loaded, the Launcher never reloads or blanks it on its own: the 2 s
    // status poll flickers (listener snapshot lag, probe timeouts) and used to re-set src.
    // Only the program itself (e.g. its own HMR) or the ⟳ button reloads it. (user, 2026-11-14)
    if (f.phase === 'ready' && f.url) return;

    // the Launcher's listener snapshot can lag a long way behind a server that is already up,
    // so the pane also knocks on the URL itself (no-cors: any HTTP answer counts, refused = not yet)
    if (!p.url && url && !f.probing && Date.now() - (f.probedAt || 0) > 1800) {
      f.probing = true;
      f.probedAt = Date.now();
      const ctl = new AbortController();
      const to = setTimeout(() => ctl.abort(), 2500);
      fetch(url, { mode: 'no-cors', cache: 'no-store', signal: ctl.signal })
        .then(() => { f.probeOk = url; }, () => { f.probeOk = null; })
        .finally(() => { clearTimeout(to); f.probing = false; if (activeKey() === key) renderWeb(); });
    }
    const live = (p.url && sameSite(p.url)) || (f.probeOk === url ? url : null);
    if (live) {                                          // something is answering -> show it
      if (f.url !== live) {
        f.url = live;
        bootScreen(f, p, 'loading');
        f.overlay.classList.remove('gone');
        f.iframe.src = pageFor(key, live);
      }
      return;
    }
    f.iframe.hidden = true;
    f.overlay.classList.remove('gone');
    if (f.url) { f.url = ''; f.iframe.src = 'about:blank'; }
    const starting = st === 'starting' || (typeof pending !== 'undefined' && pending.has(key));
    if (st === 'error') bootScreen(f, p, 'error');
    else if (p.running) bootScreen(f, p, 'waitport');
    else if (starting) bootScreen(f, p, 'starting');
    else if (autostart.has(key) && p.has_start && !p.start_placeholder) { autostart.delete(key); startProgram(key, false); bootScreen(f, p, 'starting'); }
    else bootScreen(f, p, 'idle');
  }

  // ---------- resizable split (web column = fraction of the space right of the sidebar)
  let frac = 0.6;
  try { frac = parseFloat(localStorage.getItem('launcher.webfrac')) || 0.6; } catch (e) { /* ignore */ }
  const applyFrac = () => wrap.style.setProperty('--wf', String(frac));
  applyFrac();
  split.addEventListener('pointerdown', e => {
    e.preventDefault();
    split.setPointerCapture(e.pointerId);
    wrap.classList.add('dragging');
    const box = wrap.getBoundingClientRect();
    const side = $('side').getBoundingClientRect().width;
    const move = ev => {
      const avail = box.width - side - split.offsetWidth;
      frac = Math.min(0.85, Math.max(0.15, (box.right - ev.clientX) / avail));
      applyFrac();
    };
    const up = () => {
      wrap.classList.remove('dragging');
      split.removeEventListener('pointermove', move);
      split.removeEventListener('pointerup', up);
      try { localStorage.setItem('launcher.webfrac', String(frac)); } catch (e2) { /* ignore */ }
    };
    split.addEventListener('pointermove', move);
    split.addEventListener('pointerup', up);
  });
  split.addEventListener('dblclick', () => { frac = 0.6; applyFrac(); try { localStorage.setItem('launcher.webfrac', '0.6'); } catch (e) { /* ignore */ } });

  // ---------- left sidebar width (user, 2026-11-14: default ~40% narrower, draggable)
  const SIDE_DEF = 180;
  const sideSplit = $('sideSplit');
  let sideW = SIDE_DEF;
  try { sideW = parseInt(localStorage.getItem('launcher.sidew'), 10) || SIDE_DEF; } catch (e) { /* ignore */ }
  const applySide = () => wrap.style.setProperty('--side', sideW + 'px');
  applySide();
  sideSplit.addEventListener('pointerdown', e => {
    e.preventDefault();
    sideSplit.setPointerCapture(e.pointerId);
    wrap.classList.add('dragging');
    const left = wrap.getBoundingClientRect().left;
    const move = ev => { sideW = Math.round(Math.min(560, Math.max(120, ev.clientX - left))); applySide(); };
    const up = () => {
      wrap.classList.remove('dragging');
      sideSplit.removeEventListener('pointermove', move);
      sideSplit.removeEventListener('pointerup', up);
      try { localStorage.setItem('launcher.sidew', String(sideW)); } catch (e2) { /* ignore */ }
    };
    sideSplit.addEventListener('pointermove', move);
    sideSplit.addEventListener('pointerup', up);
  });
  sideSplit.addEventListener('dblclick', () => {
    sideW = SIDE_DEF; applySide();
    try { localStorage.setItem('launcher.sidew', String(sideW)); } catch (e) { /* ignore */ }
  });

  // ---------- polling + public hooks
  const HDR_EVERY = 60000;
  let hdrAt = 0;
  async function poll() {
    if (wrap.hidden || document.hidden) return;
    try {
      metrics = await fetch('/api/webterm/metrics').then(r => r.json());
    } catch (e) { return; }
    // header CPU/RAM/5h/wk line: once a minute, same as the wtgrid bar (user, 2026-12-04);
    // the 2 s poll still feeds tab state, the info panel and the web pane
    if (!hdrAt || Date.now() - hdrAt >= HDR_EVERY) { hdrAt = Date.now(); renderHeader(metrics); }
    renderTab(metrics);
    renderCores(metrics.latest);
    hdrEl.hidden = false;
    if (typeof WebTerm !== 'undefined' && WebTerm.setMetrics) WebTerm.setMetrics(metrics);
    renderWeb();
  }

  function update() {
    hdrEl.hidden = wrap.hidden || !metrics;          // polled only while the terminal view is open
    hdrEl.parentNode.classList.toggle('withsys', !wrap.hidden);
    if (wrap.hidden) { clearInterval(timer); timer = null; return; }
    if (!timer) { timer = setInterval(poll, 2000); poll(); }
    const key = activeKey();
    if (key !== lastActiveKey) { lastActiveKey = key; infoEl.scrollTop = 0; if (metrics) renderTab(metrics); }
    renderInfo(key);
    renderWeb();
    // drop frames whose tab is gone
    const keys = new Set(WebTerm.sessions().map(s => s.key));
    for (const [k, f] of frames) if (!keys.has(k)) { f.box.remove(); frames.delete(k); }
  }

  return {
    update,
    // is the Flow page on screen for this program, wide enough to hold a question?
    flowShown: key => !wrap.hidden && key === activeKey() && modeOf(key) === 'flow' && webcol.clientWidth >= 360,
    autostart: keys => { for (const k of keys) autostart.add(k); },
  };
})();
