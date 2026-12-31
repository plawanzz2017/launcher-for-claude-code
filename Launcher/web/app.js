'use strict';

const rowsEl = document.getElementById('rows');
const emptyMsg = document.getElementById('empty');
const qBox = document.getElementById('q');
const filtersEl = document.getElementById('filters');
const countEl = document.getElementById('count');
const wsEl = document.getElementById('workspace');
const logsModal = document.getElementById('logs');
const logsTitle = document.getElementById('logs-title');
const logsBody = document.getElementById('logs-body');

const STATE_TEXT = { running: 'เปิดอยู่', stopped: 'ปิดอยู่', starting: 'กำลังทำงาน', error: 'ผิดพลาด' };

let projects = [];
let pending = new Set();       // keys clicked but not yet reported back by the server

// ---- bottom bar: ticked rows open as in-page terminal tabs (webterm.js), the only way since 2026-12-30 (user)
const slotsEl = document.getElementById('slots');
const gridCount = document.getElementById('gridCount');
const gridApply = document.getElementById('gridApply');
const gridClear = document.getElementById('gridClear');
const gridRestore = document.getElementById('gridRestore');
let grid_ = { extras: [] };       // folders without docs\start.ps1, listed under the programs
let webSel = new Set();          // ticked, not opened yet

function pickBox(key) {
  const lab = el('label', 'pick');
  const box = document.createElement('input');
  box.type = 'checkbox';
  const isOpen = WebTerm.openKeys().has(key);
  box.checked = isOpen || webSel.has(key);
  box.disabled = isOpen;
  box.title = isOpen ? 'เปิดอยู่ใน web tab แล้ว' : 'เลือกเปิดเป็น web tab';
  box.onchange = () => { if (box.checked) webSel.add(key); else webSel.delete(key); render(); };
  lab.append(box);
  return lab;
}

const leaf = key => key.split(/[/:]/).pop();   // "Work:app/web": a program of another project folder
const ACT_TIP = { '': '', busy: ' — Claude กำลังทำงาน', bg: ' — มีงาน background ค้างอยู่', ask: ' — รอคุณตอบคำถาม', repair: ' — Launcher กำลังให้ Claude แก้ตัวเองที่ค้าง (กด Esc + สั่งทำต่อให้แล้ว)',
  quiet: ' — ยังทำงานอยู่ (รอบยังไม่จบ) แต่ไม่มี output มาพักใหญ่ — รอคำสั่งยาว / subagent',
  noclaude: ' — Claude ไม่ได้รัน เหลือแค่ PowerShell (ข้อความที่ส่งไม่ถึง Claude)',
  auto: ' — autohandoff run (headless) กำลังทำงาน', hdead: ' — autohandoff run ตายกลางคัน (ดู docs\\logs\\autohandoff-run*.out.log)' };

function renderBar() {
  const tabs = WebTerm.sessions();
  gridCount.textContent = String(tabs.length);
  // the bottom bar is the only tab strip (user, 2026-11-19): "ทั้งหมด" = program list,
  // then one chip per tab with its own × (two clicks, like before); no "+" (tick rows + เปิด web tab)
  const all = el('span', 'slot tab tall' + (WebTerm.active ? '' : ' on'), 'ทั้งหมด ');
  all.append(el('b', '', String(projects.length + grid_.extras.length)));
  all.title = 'รายการโปรแกรมทั้งหมด';
  all.onclick = () => WebTerm.activate('');
  const chips = tabs.map(t => {
    const c = el('span', 'slot tab ' + (t.id === WebTerm.active ? 'on' : t.alive ? 'open' : 'drop') + (t.act ? ' ' + t.act : ''), leaf(t.key));
    c.title = t.key + (t.alive ? '' : ' — จบแล้ว') + ACT_TIP[t.act || ''] + (t.act === 'auto' && t.hlDir ? ' ของ ' + t.hlDir + ' (สั่งจาก tab นี้)' : '');
    c.onclick = () => WebTerm.activate(t.id);
    const x = el('span', 'x' + (t.armed ? ' armed' : ''), t.armed ? 'ปิด? คลิกอีกครั้ง' : '×');
    x.title = 'ปิด tab นี้ (หยุด claude / shell ใน tab)';
    x.onclick = e => { e.stopPropagation(); WebTerm.close(t.id); };
    c.append(x);
    // still working (turn or background agents/shells) = blinking (user, 2026-11-18); the phase
    // comes from the wall clock so a rebuild of the bar does not restart the blink
    if (t.act === 'busy' || t.act === 'bg' || t.act === 'auto') c.style.animationDelay = '-' + (Date.now() % 1200) + 'ms';
    else if (t.act === 'ask') c.style.animationDelay = '-' + (Date.now() % 400) + 'ms';   // fast blink
    else if (t.act === 'repair') c.style.animationDelay = '-' + (Date.now() % 600) + 'ms';
    return c;
  });
  for (const k of webSel) { const c = el('span', 'slot add', leaf(k)); c.title = k + ' — จะเปิดเป็น tab'; chips.push(c); }
  if (!chips.length) chips.push(el('span', 'slot empty', 'ติ๊กแถวแล้วกดเปิด'));
  slotsEl.replaceChildren(all, ...chips);
  gridApply.textContent = 'เปิด web tab' + (webSel.size ? ' (' + webSel.size + ')' : '');
  gridApply.disabled = webSel.size === 0;
  gridClear.disabled = webSel.size === 0;
  const last = WebTerm.last;
  gridRestore.hidden = !(last && last.keys.length && tabs.length === 0);
  if (!gridRestore.hidden) {
    gridRestore.textContent = 'Restore ล่าสุด (' + last.keys.length + ')';
    gridRestore.title = 'เปิด web tab ชุดล่าสุด claude ต่อ session เดิม\n' + last.keys.join('\n');
    gridRestore.disabled = false;
  }
}

async function openWebTabs() {
  const keys = [...webSel];
  webSel.clear();
  render();
  TermView.autostart(keys);                // each opened program starts itself and shows on the right
  const fails = await WebTerm.open(keys);
  if (fails.length) toast(fails.join(' · '), true);
}

// an extra drawn with the same row; what it lacks (start/stop/ports) comes out disabled
function extraData(x) {
  const cut = Math.max(x.key.lastIndexOf('/'), x.key.lastIndexOf(':'));
  return {
    key: x.key, name: x.name, parent: cut < 0 ? '' : x.key.slice(0, cut), path: x.path,
    state: 'stopped', reason: 'ไม่มี docs\\start.ps1', service: '',
    ports: [], live_ports: [], deps: [], url: null, planned_url: null,
    has_start: false, start_placeholder: false, has_stop: false,
  };
}

function toast(msg, isErr) {
  const t = document.createElement('div');
  t.className = 'toast' + (isErr ? ' err' : '');
  t.textContent = msg;
  document.body.appendChild(t);
  setTimeout(() => t.remove(), isErr ? 6000 : 2600);
}

async function api(path, opts) {
  const r = await fetch(path, opts);
  const data = await r.json().catch(() => ({ ok: false, error: 'bad response' }));
  if (!data.ok) throw new Error(data.error || 'request failed');
  return data;
}

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

function iconButton(cls, icon, title, disabled, onclick) {
  const b = el('button', cls, icon);
  b.title = title;
  b.disabled = disabled;
  if (!disabled && onclick) b.onclick = onclick;
  return b;
}

function depChip(d) {
  const state = d.up === true ? 'up' : d.up === false ? 'down' : 'remote';
  const c = el('span', 'dep ' + state, d.label + (d.port ? ':' + d.port : ''));
  const what = d.up === true ? 'ทำงานอยู่' : d.up === false ? 'ไม่ทำงาน' : 'เครื่องอื่น (ไม่ได้ตรวจ)';
  c.title = (d.service ? d.service + ' — ' : '') + what +
    (d.required && d.up === false && (d.kind === 'docker' || d.kind === 'apache') ? ' · กด Start แล้วจะเปิดให้เอง' : '');
  return c;
}

const ICON = {
  folder: '<svg viewBox="0 0 24 24"><path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>',
  logs: '<svg viewBox="0 0 24 24"><path d="M5 4h11l3 3v13H5z"/><path d="M8 10h8M8 14h8M8 18h5"/></svg>',
  github: '<svg viewBox="0 0 24 24"><path d="M12 19V6M6 12l6-6 6 6"/><path d="M5 21h14"/></svg>',
  deploy: '<svg viewBox="0 0 24 24"><path d="M12 3l7 7h-4v6H9v-6H5z"/><path d="M5 21h14"/></svg>',
};

function tool(cls, label, title, disabled, onclick, svg) {
  const b = iconButton('t ' + cls, svg ? '' : label, title, disabled, onclick);
  if (svg) b.innerHTML = ICON[svg];
  b.setAttribute('aria-label', title);
  return b;
}

function td(cls, ...kids) {
  const c = el('td', cls);
  c.append(...kids);
  return c;
}

function row(p) {
  const state = pending.has(p.key) ? 'starting' : p.state;
  const r = el('tr', 'r-' + state + (webSel.has(p.key) ? ' picked' : ''));
  const tip = [p.key + ' — ' + STATE_TEXT[state]];
  if (p.reason) tip.push(p.reason);
  if (p.service) tip.push(p.service);
  r.title = tip.join('\n');

  const st = el('span', 'st ' + state);
  st.append(el('i'), el('span', 'tx', STATE_TEXT[state]));

  const name = el('td', 'name');
  if (p.parent) name.append(el('span', 'par', p.parent + '/'));
  name.append(p.name);

  // URL ของโปรแกรม: คลิกได้เมื่อมีพอร์ตที่ listen อยู่ ถ้ายังไม่รันจะแสดง URL ที่คาดไว้แบบจาง ๆ
  let url;
  if (p.url) {
    url = el('a', 'url', p.url.replace(/^https?:\/\//, ''));
    url.href = p.url;
    url.target = '_blank';
    url.rel = 'noopener';
    url.title = 'เปิด ' + p.url;
  } else if (p.planned_url) {
    url = el('span', 'url', p.planned_url.replace(/^https?:\/\//, ''));
    url.title = 'ยังไม่ได้รัน — กด Start ก่อน';
  } else url = el('span', 'url', '—');

  const chips = el('div', 'chips');
  for (const pr of p.ports) {
    const chip = el('span', 'port' + (p.live_ports.includes(pr.port) ? ' live' : ''), String(pr.port));
    chip.title = [pr.role, pr.service, pr.status].filter(Boolean).join(' · ');
    chips.append(chip);
  }
  for (const port of p.live_ports) {             // listening but not in the registry (e.g. run by hand)
    if (p.ports.some(pr => pr.port === port)) continue;
    const chip = el('span', 'port live extra', String(port));
    chip.title = 'listen อยู่ แต่ไม่มีใน PORT_REGISTRY';
    chips.append(chip);
  }
  for (const d of p.deps) chips.append(depChip(d));

  // one labelled main action per row; the rest are quiet tools that light up on row hover
  const busy = state === 'starting';
  const needDeps = p.deps.some(d => d.required && d.up === false);
  let main;
  if (busy) main = iconButton('main-btn wait', '◌ รอ…', 'กำลังทำงาน', true);
  else if (p.running && p.has_stop) main = iconButton('main-btn stop', '■ Stop', 'Stop', false, () => act(p, 'stop'));
  else if (p.has_start) main = iconButton('main-btn start', '▶ Start', 'Start' + (needDeps ? ' (เปิด dependency ให้ก่อน)' : ''), false, () => act(p, 'start'));
  else main = iconButton('main-btn', 'ไม่มี start', p.start_placeholder
    ? 'ยังไม่ได้ตั้งคำสั่ง start — python tools\\servicegen.py gen --dir <project> --force' : 'ไม่มี docs\\start.ps1', true);
  const open = iconButton('open-btn' + (p.url ? '' : ' hide'), '↗ เปิด', p.url ? 'เปิด ' + p.url : '', !p.url,
    () => window.open(p.url, '_blank', 'noopener'));

  const gs = gitSync[p.key];
  const tools = el('div', 'tools');
  tools.append(
    tool('', '>_', 'เปิด Terminal ที่ ' + p.path, false, () => post('/api/terminal', p.key).catch(e => toast(e.message, true))),
    tool('cc', 'CC', 'เปิด Claude Code ที่ ' + p.path, false, () => post('/api/claude', p.key).catch(e => toast(e.message, true))),
    tool('', '', 'เปิดโฟลเดอร์ ' + p.path, false, () => post('/api/reveal', p.key).catch(e => toast(e.message, true)), 'folder'),
    tool('', '', 'ดู Logs', false, () => showLogs(p), 'logs'),
    tool(gs === 'dirty' ? 'dirty' : '', '', 'Update to GitHub (commit + push)', false, () => showGithub(p.key), 'github'),
    deployButton(p.key),
  );
  const act_ = el('div', 'act');
  act_.append(main, open, tools);

  const [dev, prd] = deployTags(p.key);
  r.append(td('', pickBox(p.key)), td('', st), name, td('c-url', url), td('c-chips', chips),
    td('c-prog', progTag(p.key)), td('c-tag', syncTag(p.key)), td('c-tag co', dev), td('c-tag co', prd), td('', act_));
  return r;
}

// ---- filters: top pills = status, tabs = top-level folder; both compose with search
let statusFilter = 'all';
const STATUS_TEST = {
  all: () => true,
  running: p => p.running,
  issue: p => p.state === 'starting' || p.state === 'error' || pending.has(p.key),
  grid: p => webSel.has(p.key) || WebTerm.openKeys().has(p.key),
  git: p => gitSync[p.key] === 'dirty',
};
// extras never run; they still match the tab / git filters
const extraStatus = x => statusFilter === 'all' || (statusFilter !== 'running' && statusFilter !== 'issue'
  && STATUS_TEST[statusFilter]({ key: x.key }));

function renderFilters() {
  for (const b of filtersEl.querySelectorAll('button[data-filter]')) {
    const f = b.dataset.filter;
    const n = projects.filter(STATUS_TEST[f]).length
      + (f === 'grid' || f === 'git' ? grid_.extras.filter(x => STATUS_TEST[f]({ key: x.key })).length : 0);
    b.classList.toggle('on', f === statusFilter);
    b.setAttribute('aria-pressed', String(f === statusFilter));
    if (f === 'issue') b.classList.toggle('alert', projects.some(p => p.state === 'error'));
    b.querySelector('b').textContent = n ? String(n) : '';
  }
}

// sections in the order the eye should hit them
const SECTIONS = [
  ['error', 'Error'], ['starting', 'กำลังเริ่ม'], ['running', 'รันอยู่'], ['stopped', 'หยุดอยู่'],
  ['extra', 'อื่น ๆ — ไม่มี docs\\start.ps1  (Start / Stop ใช้ไม่ได้ ที่เหลือใช้ได้ตามปกติ)'],
];
const sectionOf = p => {
  const s = pending.has(p.key) ? 'starting' : p.state;
  return s === 'running' || s === 'starting' || s === 'error' ? s : 'stopped';
};

function sectionRow(id, label, n) {
  const r = el('tr', 'sec ' + id);
  const c = el('td', '', label);
  c.colSpan = 9;
  c.append(el('b', '', String(n)));
  r.append(c);
  return r;
}

// ---- click a column header: descending, again = ascending (no icon); rows stay in their section
let sortCol = '', sortDir = -1;
const sortText = new Intl.Collator('en', { numeric: true, sensitivity: 'base' });   // Latin first, then Thai
const rank = (marks, s) => { const i = Object.keys(marks).indexOf(s); return i < 0 ? null : -i; };
function sortVal(p) {                                  // null = empty cell, always last
  const pg = progress[p.key], d = deploySync[p.key];
  switch (sortCol) {
    case 'name': return p.key;
    case 'url': return (p.url || p.planned_url || '').replace(/^https?:\/\//, '') || null;
    case 'ports': {
      const all = [...p.ports.map(x => x.port), ...p.live_ports].map(Number).filter(Boolean);
      return all.length ? Math.min(...all) : null;
    }
    case 'prog': return pg && !pg.error && pg.total ? pg.percent : null;
    case 'gh': return rank(SYNC_MARK, gitSync[p.key]);
    case 'dev': case 'prd': return d && d[sortCol] ? rank(DEPLOY_MARK, d[sortCol].s) : null;
  }
  return null;
}
function sortRows(items) {
  if (!sortCol || sortCol === 'state') return items;
  return items.map(p => [sortVal(p), p]).sort(([a], [b]) => {
    if (a === null || b === null) return (a === null) - (b === null);
    return sortDir * (typeof a === 'number' ? a - b : sortText.compare(a, b));
  }).map(x => x[1]);
}
document.querySelector('.list thead').addEventListener('click', e => {
  const th = e.target.closest('th[data-col]');
  if (!th) return;
  sortDir = sortCol === th.dataset.col ? -sortDir : -1;
  sortCol = th.dataset.col;
  render();
});

// every text a row shows, so search finds what the eye sees
const rowText = p => [p.key, p.service, STATE_TEXT[pending.has(p.key) ? 'starting' : p.state], p.url || p.planned_url,
  ...p.ports.map(x => x.port), ...p.live_ports, ...p.deps.map(d => d.label + (d.port ? ':' + d.port : ''))]
  .filter(Boolean).join(' ').toLowerCase();

function render() {
  const q = qBox.value.trim().toLowerCase();
  const list = projects.filter(p => {
    if (!STATUS_TEST[statusFilter](p)) return false;
    if (!q) return true;
    return rowText(p).includes(q);
  });
  const extras = grid_.extras.filter(x => extraStatus(x) && (!q || x.key.toLowerCase().includes(q)));

  const out = [];
  // one state per section, so sorting by state = the order of the sections
  const secs = sortCol === 'state' && sortDir > 0 ? [...SECTIONS].reverse() : SECTIONS;
  for (const [id, label] of secs) {
    const items = sortRows(id === 'extra' ? extras.map(extraData) : list.filter(p => sectionOf(p) === id)).map(row);
    if (!items.length) continue;
    out.push(sectionRow(id, label, items.length), ...items);
  }
  rowsEl.replaceChildren(...out);
  emptyMsg.hidden = out.length > 0;
  emptyMsg.textContent = projects.length || grid_.extras.length ? 'ไม่พบโปรแกรมที่ตรงกับตัวกรอง'
    : 'ยังไม่มีโปรแกรมในโฟลเดอร์นี้ กดปุ่ม โปรแกรมใหม่ เพื่อสร้างโปรแกรมแรก หรือปุ่ม โฟลเดอร์โปรเจกต์ เพื่อเพิ่มโฟลเดอร์อื่น';
  renderBar();
  renderFilters();
  TermView.update();

  const running = projects.filter(p => p.running).length;
  const errors = projects.filter(p => p.state === 'error').length;
  countEl.textContent = (list.length + extras.length) + ' แถว · รัน ' + running + (errors ? ' · error ' + errors : '');
}

async function load(fresh) {
  try {
    const [data, g, s, dsync, pg] = await Promise.all([
      api('/api/projects' + (fresh ? '?fresh=1' : '')),
      api('/api/wtgrid').catch(() => null),
      api('/api/gitsync').catch(() => null),
      api('/api/deploysync').catch(() => null),
      api('/api/progress').catch(() => null),
    ]);
    if (dsync) deploySync = dsync.deploy;
    projects = data.projects;
    if (g) { grid_ = g; }
    if (s) gitSync = s.sync;
    if (pg) { progress = pg.progress; progressErr = pg.error || ''; }
    wsEl.textContent = data.workspace;
    if (data.edition) document.documentElement.dataset.edition = data.edition;   // style.css hides the company parts
    pending.clear();
    render();
  } catch (e) {
    toast('โหลดรายการไม่สำเร็จ: ' + e.message, true);
  }
}

function post(path, project) {
  return api(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ project })
  });
}

async function act(p, what) {
  pending.add(p.key);
  render();
  try {
    await post('/api/' + what, p.key);
    toast((what === 'start' ? 'สั่ง start ' : 'สั่ง stop ') + p.key);
  } catch (e) {
    pending.delete(p.key);
    render();
    toast(p.key + ': ' + e.message, true);
  }
}

async function showLogs(p) {
  logsTitle.textContent = 'Logs — ' + p.key;
  logsBody.textContent = 'กำลังอ่าน…';
  logsModal.hidden = false;
  try {
    const data = await api('/api/logs?project=' + encodeURIComponent(p.key));
    logsBody.replaceChildren();
    if (!data.logs.length) {
      logsBody.textContent = 'ยังไม่มีไฟล์ใน docs\\logs\\';
      return;
    }
    for (const f of data.logs) {
      logsBody.append(el('h4', '', f.file), el('pre', '', f.lines.join('\n') || '(ว่าง)'));
    }
  } catch (e) {
    logsBody.textContent = 'อ่าน log ไม่ได้: ' + e.message;
  }
}

// ---- Update to GitHub: commit ทั้งหมด + push (ไม่มี remote = สร้าง private repo) — ทำงานฝั่ง launcher.py
const ghModal = document.getElementById('gh');
const ghInfo = document.getElementById('gh-info');
const ghRepoRow = document.getElementById('gh-repo-row');
const ghRepo = document.getElementById('gh-repo');
const ghMsg = document.getElementById('gh-msg');
const ghStatus = document.getElementById('gh-status');
const ghGo = document.getElementById('gh-go');
let ghKey = null;
let gitSync = {};                       // key -> none/synced/dirty (server caches ~60 วิ)
let ghTimer = null;

const GH_MODE = {
  own: 'repo ของตัวเอง',
  sub: 'อยู่ใน repo แม่ — ส่งเฉพาะโฟลเดอร์นี้ (subtree)',
  none: 'ยังไม่มี git — จะ git init ให้',
};

const SYNC_TEXT = {
  synced: 'GitHub: ขึ้นแล้ว ตรงกับในเครื่อง',
  none: 'GitHub: ยังไม่เคยเอาขึ้น',
  dirty: 'GitHub: มีของที่แก้แล้วยังไม่ได้เอาขึ้น',
  unknown: 'GitHub: อ่านสถานะ git ไม่ได้',
};

const SYNC_MARK = { synced: '✓', dirty: '⇡', none: '—', unknown: '?' };

// ---- checklist progress: helper checklist:progress reads *_Project_Checklist.xlsx (server caches ~60 วิ)
let progress = {};                      // key -> {percent,total,done,...} | null (no checklist) | {error}
let progressErr = '';

function progTag(key) {
  const v = progress[key];
  const b = el('span', 'prog');
  if (!(key in progress)) {
    b.classList.add('unknown');
    b.textContent = '…';
    b.title = progressErr || 'กำลังให้ helper อ่าน checklist…';
  } else if (v === null) {
    b.classList.add('none');
    b.textContent = 'none';
    b.title = 'ไม่มี *_Project_Checklist.xlsx';
  } else if (v.error) {
    b.classList.add('unknown');
    b.textContent = '?';
    b.title = 'อ่าน checklist ไม่ได้: ' + v.error;
  } else {
    const pct = Math.round(v.percent);
    b.classList.add(v.total && v.done === v.total ? 'full' : 'part');
    b.style.setProperty('--pct', (v.total ? v.percent : 0) + '%');
    b.textContent = v.total ? pct + '%' : '0 งาน';
    b.title = v.workbook + '\n' + v.done + '/' + v.total + ' เสร็จ · 🟡 ' + v.in_progress
      + ' กำลังทำ · ⏳ ' + v.pending + ' รอ · 🚫 ' + v.blocked + ' ติด';
  }
  return b;
}

function syncTag(key) {
  const st = gitSync[key];
  const b = el('span', 'tag ' + (st || 'unknown'), SYNC_MARK[st] || '…');
  b.title = st ? SYNC_TEXT[st] : 'GitHub: กำลังตรวจ…';
  return b;
}

function ghShowJob(job) {
  ghStatus.className = 'gh-status';
  ghStatus.replaceChildren();
  if (!job) return false;
  if (job.phase !== 'done') { ghStatus.textContent = job.note || 'กำลังส่ง…'; return true; }
  if (job.ok) {
    ghStatus.classList.add('ok');
    ghStatus.append('ส่งแล้ว ');
    if (job.url) {
      const a = el('a', '', job.url.replace(/^https:\/\/github\.com\//, ''));
      a.href = job.url; a.target = '_blank'; a.rel = 'noopener';
      ghStatus.append(a);
    }
  } else {
    ghStatus.classList.add('err');
    ghStatus.textContent = job.error || 'ไม่สำเร็จ';
  }
  return false;
}

async function ghRefresh(fillForm) {
  const key = ghKey;
  const data = await api('/api/git?project=' + encodeURIComponent(key));
  if (key !== ghKey) return;
  const g = data.git;
  ghInfo.replaceChildren(
    el('div', 'gh-path', data.path),
    el('div', '', GH_MODE[g.mode] + (g.prefix ? ' · ' + g.prefix : '')),
    el('div', '', g.remote ? 'remote: ' + g.remote : 'ยังไม่มี remote — จะสร้าง private repo ในบัญชี GitHub ที่ gh login อยู่'),
    el('div', g.empty ? 'gh-warn' : '', g.empty ? 'โฟลเดอร์ว่าง — ยังไม่มีไฟล์ให้ส่ง' : 'ไฟล์ที่เปลี่ยน: ' + g.changed),
  );
  ghRepoRow.hidden = !!g.remote;
  if (fillForm) {
    ghRepo.value = g.name;
    ghMsg.value = 'update ' + key.split('/').pop() + ' ' + new Date().toISOString().slice(0, 10);
  }
  const running = ghShowJob(data.job);
  ghGo.disabled = running || g.empty;
  clearTimeout(ghTimer);
  if (running) ghTimer = setTimeout(() => ghRefresh(false).catch(e => toast(e.message, true)), 1200);
}

async function showGithub(key) {
  ghKey = key;
  document.getElementById('gh-title').textContent = 'Update to GitHub — ' + key;
  ghInfo.textContent = 'กำลังอ่าน…';
  ghStatus.textContent = '';
  ghGo.disabled = true;
  ghModal.hidden = false;
  try { await ghRefresh(true); } catch (e) { ghInfo.textContent = e.message; }
}

function closeGithub() {
  ghModal.hidden = true;
  ghKey = null;
  clearTimeout(ghTimer);
}

ghGo.onclick = async () => {
  ghGo.disabled = true;
  try {
    await api('/api/github', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ project: ghKey, message: ghMsg.value, repo: ghRepoRow.hidden ? '' : ghRepo.value })
    });
    await ghRefresh(false);
  } catch (e) {
    ghGo.disabled = false;
    toast('GitHub: ' + e.message, true);
  }
};

// ---- Deploy: วงกลม DEV / PRD + ปุ่มสร้าง ticket ผ่าน deploy (PRD รออนุมัติ + TOTP บนเว็บ deploy)
let deploySync = {};                    // key -> {dev: {s, tip}, prd: {s, tip}}
const dpModal = document.getElementById('dp');
const dpInfo = document.getElementById('dp-info');
const dpTarget = document.getElementById('dp-target');
const dpVersion = document.getElementById('dp-version');
const dpStatus = document.getElementById('dp-status');
const dpGo = document.getElementById('dp-go');
let dpKey = null;
let dpTimer = null;

const DEPLOY_MARK = { synced: '●', dirty: '●', live: '◉', none: '—', outside: '·', unknown: '?' };

function deployTags(key) {
  const d = deploySync[key];
  return ['dev', 'prd'].map(t => {
    const st = d ? d[t] : null;
    const b = el('span', 'tag ' + (st ? st.s : 'unknown'), st ? DEPLOY_MARK[st.s] || '?' : '…');
    b.title = (t === 'dev' ? 'DEV server: ' : 'PRD: ') + (st ? st.tip : 'กำลังตรวจ…');
    return b;
  });
}

function deployButton(key) {
  const d = deploySync[key];
  const outside = d && d.dev.s === 'outside';
  return tool('co', '', outside ? d.dev.tip : 'Deploy ผ่าน deploy (DEV server / PRD)', !!outside, () => showDeploy(key), 'deploy');
}

function dpShowJob(job) {
  dpStatus.className = 'gh-status';
  dpStatus.replaceChildren();
  if (!job) return false;
  if (job.phase !== 'done') { dpStatus.textContent = job.note || 'กำลังส่ง…'; return true; }
  if (job.ok) {
    dpStatus.classList.add('ok');
    dpStatus.textContent = (job.ticket ? job.ticket + ' · ' : '') + (job.note || 'ส่งแล้ว');
  } else {
    dpStatus.classList.add('err');
    dpStatus.textContent = job.error || 'ไม่สำเร็จ';
  }
  return false;
}

async function dpRefresh(fillForm) {
  const key = dpKey;
  const data = await api('/api/deploy?project=' + encodeURIComponent(key));
  if (key !== dpKey) return;
  const lines = [el('div', 'gh-path', data.path)];
  if (data.app) lines.push(el('div', '', 'deploy app: ' + data.app + (data.bound ? ' · bound ' + data.bound : '')));
  for (const i of data.instances || []) lines.push(el('div', '', i.system + ': ' + (i.current_version || '-') + ' (' + i.status + ')'));
  if (data.sha) lines.push(el('div', '', 'ในเครื่อง: ' + data.sha.slice(0, 7) + (data.dirty ? ' + ไฟล์ยังไม่ commit' : '')));
  if (data.dirty) lines.push(el('div', 'gh-warn', 'มีไฟล์ยังไม่ commit — กด ⇡ GitHub ก่อน'));
  for (const b of data.blocked || []) lines.push(el('div', 'gh-path', 'ติด ' + b));
  if (data.error) lines.push(el('div', 'gh-warn', data.error));
  if (data.web) {
    const a = el('a', 'gh-path', 'เปิดเว็บ deploy');
    a.href = data.web; a.target = '_blank'; a.rel = 'noopener';
    lines.push(a);
  }
  dpInfo.replaceChildren(...lines);
  if (fillForm) {
    dpTarget.replaceChildren();
    const opt = (v, t) => { const o = el('option', '', t); o.value = v; dpTarget.append(o); };
    opt('DEV|', 'DEV (server) — ไหลไปเอง');
    for (const r of data.routes || []) opt('PRD|' + r, 'PRD ผ่าน ' + r + ' — รออนุมัติ + TOTP');
    dpVersion.value = data.version || '';
  }
  const running = dpShowJob(data.job);
  dpGo.disabled = running || !!data.error || data.dirty;
  clearTimeout(dpTimer);
  if (running) dpTimer = setTimeout(() => dpRefresh(false).catch(e => toast(e.message, true)), 1500);
}

async function showDeploy(key) {
  dpKey = key;
  document.getElementById('dp-title').textContent = 'Deploy — ' + key;
  dpInfo.textContent = 'กำลังอ่านจาก deploy…';
  dpStatus.textContent = '';
  dpGo.disabled = true;
  dpModal.hidden = false;
  try { await dpRefresh(true); } catch (e) { dpInfo.textContent = e.message; }
}

function closeDeploy() {
  dpModal.hidden = true;
  dpKey = null;
  clearTimeout(dpTimer);
}

dpGo.onclick = async () => {
  dpGo.disabled = true;
  const [target, route] = dpTarget.value.split('|');
  try {
    await api('/api/deploy', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ project: dpKey, target, route, version: dpVersion.value })
    });
    await dpRefresh(false);
  } catch (e) {
    dpGo.disabled = false;
    toast('Deploy: ' + e.message, true);
  }
};

// ---- + ใหม่: สร้างโปรแกรมใหม่ (จองพอร์ต → โฟลเดอร์ + .env → servicegen → worklog → git)
const npModal = document.getElementById('np');
const npName = document.getElementById('np-name');
const npDesc = document.getElementById('np-desc');
const npSteps = document.getElementById('np-steps');
const npStatus = document.getElementById('np-status');
const npGo = document.getElementById('np-go');
const NP_NAME_RE = /^[A-Za-z][A-Za-z0-9_-]{1,40}$/;
let npTimer = null;
const npPlats = document.getElementById('np-plats');
// skill newprogram asks the same three choices; the button stays off until all are answered
function npProfile() {
  const v = id => document.getElementById(id).value;
  return { side: v('np-side'), origin: v('np-origin'), mode: v('np-mode'), lang: v('np-lang').trim(),
           platforms: [...npPlats.querySelectorAll('input:checked')].map(c => c.value) };
}
function npCheck() {
  const v = npName.value.trim();
  const bad = v && !NP_NAME_RE.test(v);
  const p = npProfile();
  if (document.documentElement.dataset.edition === 'share' && !p.side) p.side = document.getElementById('np-side').value = 'personal';
  const missing = !p.side || !p.origin || !p.mode;
  npStatus.textContent = bad ? 'ขึ้นต้นด้วยตัวอักษร ใช้ได้ A-Z 0-9 _ - (2-41 ตัว)'
    : (v && missing ? 'เลือก ฝั่ง · ที่มา · โหมดเริ่ม ให้ครบก่อน' : '');
  npGo.disabled = !v || bad || missing;
}
for (const id of ['np-side', 'np-origin', 'np-mode']) document.getElementById(id).onchange = npCheck;

function openNew() {
  document.getElementById('np-root').textContent = document.getElementById('workspace').textContent.trim() || 'workspace';
  npName.value = '';
  npDesc.value = '';
  document.getElementById('np-adopt').checked = false;
  for (const id of ['np-side', 'np-origin', 'np-mode']) document.getElementById(id).value = '';
  document.getElementById('np-lang').value = '';
  for (const c of npPlats.querySelectorAll('input')) c.checked = false;
  npSteps.replaceChildren();
  npStatus.textContent = '';
  npStatus.className = 'gh-status';
  npName.disabled = npDesc.disabled = false;
  npGo.disabled = true;
  npModal.hidden = false;
  npName.focus();
}

function closeNew() {
  npModal.hidden = true;
  clearTimeout(npTimer);
}

npName.oninput = npCheck;

function npShow(job) {
  npSteps.replaceChildren(...(job.steps || []).map(s => {
    const li = el('li', s.ok ? 'ok' : 'bad', (s.ok ? '✓ ' : '✗ ') + s.step);
    if (s.note) li.title = s.note;
    return li;
  }));
}

async function npPoll(name) {
  let job = null;
  try { job = (await api('/api/new?name=' + encodeURIComponent(name))).job; } catch (e) { /* retry */ }
  if (job) npShow(job);
  if (!job || job.phase !== 'done') { npTimer = setTimeout(() => npPoll(name), 1000); return; }
  if (job.ok) {
    npStatus.textContent = job.block ? 'สร้างแล้ว — block ' + job.block : 'สร้างแล้ว — ยังไม่จองพอร์ต';
    npStatus.className = 'gh-status ok';
  } else {
    npStatus.textContent = job.error || 'ไม่สำเร็จ';
    npStatus.className = 'gh-status err';
    if (!job.path) { npName.disabled = npDesc.disabled = false; npGo.disabled = false; }
  }
  load(true);
}

npGo.onclick = async () => {
  const name = npName.value.trim();
  npGo.disabled = true;
  npName.disabled = npDesc.disabled = true;
  npStatus.textContent = 'กำลังสร้าง…';
  npStatus.className = 'gh-status';
  try {
    await api('/api/new', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, desc: npDesc.value, git: document.getElementById('np-git').checked,
                             claude: document.getElementById('np-claude').checked,
                             adopt: document.getElementById('np-adopt').checked,
                             profile: npProfile() })
    });
    npPoll(name);
  } catch (e) {
    npStatus.textContent = e.message;
    npStatus.className = 'gh-status err';
    npName.disabled = npDesc.disabled = false;
    npGo.disabled = false;
  }
};
npName.onkeydown = npDesc.onkeydown = e => { if (e.key === 'Enter' && !npGo.disabled) npGo.click(); };
document.getElementById('newBtn').onclick = openNew;
document.getElementById('np-close').onclick = closeNew;
npModal.onclick = e => { if (e.target === npModal) closeNew(); };

document.getElementById('dp-close').onclick = closeDeploy;
dpModal.onclick = e => { if (e.target === dpModal) closeDeploy(); };
document.getElementById('gh-close').onclick = closeGithub;
ghModal.onclick = e => { if (e.target === ghModal) closeGithub(); };
document.getElementById('logs-close').onclick = () => { logsModal.hidden = true; };
logsModal.onclick = e => { if (e.target === logsModal) logsModal.hidden = true; };
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') { logsModal.hidden = true; closeGithub(); closeDeploy(); closeNew(); }
  if (e.target.closest && e.target.closest('#termwrap')) return;      // keys belong to the terminal
  if (e.key === '/' && !(e.target.closest && e.target.closest('input, textarea, select'))) {   // typing a "/" stays typing
    e.preventDefault(); qBox.focus(); }
});
qBox.addEventListener('input', render);
filtersEl.addEventListener('click', e => {
  const b = e.target.closest('button[data-filter]');
  if (!b) return;
  statusFilter = statusFilter === b.dataset.filter ? 'all' : b.dataset.filter;   // the lit one again = every program
  render();
});

// ---- Light / Dark (per-viewer convenience; storage may be blocked)
// dark is the default; only 'light' is stored as a deviation
function setTheme(t) {
  if (t === 'light') document.documentElement.dataset.theme = 'light';
  else delete document.documentElement.dataset.theme;
  try { localStorage.setItem('launcher.ui-theme', t); } catch (e) { /* ignore */ }
  themeName();
}
function themeName() { document.getElementById('themeName').textContent = document.documentElement.dataset.theme === 'light' ? 'ธีมมืด' : 'ธีมสว่าง'; }   // the button names what it switches to
themeName();
// A- / A+ : every text size and the terminals move 1px per step; remembered per browser
let fontStep = 0;
try { fontStep = parseInt(localStorage.getItem('launcher.fontstep'), 10) || 0; } catch (e) { /* ignore */ }
function setFontStep(n) {
  fontStep = Math.max(-5, Math.min(10, n));
  document.documentElement.style.setProperty('--fs', fontStep + 'px');
  WebTerm.setFont(15 + fontStep);
  try { localStorage.setItem('launcher.fontstep', String(fontStep)); } catch (e) { /* ignore */ }
  document.getElementById('fsDown').title = 'ตัวหนังสือเล็กลง (ตอนนี้ ' + (fontStep > 0 ? '+' : '') + fontStep + ')';
  document.getElementById('fsUp').title = 'ตัวหนังสือใหญ่ขึ้น (ตอนนี้ ' + (fontStep > 0 ? '+' : '') + fontStep + ')';
}
document.getElementById('fsDown').onclick = () => setFontStep(fontStep - 1);
document.getElementById('fsUp').onclick = () => setFontStep(fontStep + 1);
setFontStep(fontStep);
document.getElementById('themeBtn').onclick = () => {
  setTheme(document.documentElement.dataset.theme === 'light' ? 'dark' : 'light');
  WebTerm.retheme();
  if (typeof FlowView !== 'undefined') FlowView.retheme();
};
// ---- ⟳ สแกนใหม่ and Restart: one panel with a bar and a line per step (user, 2026-12-28)
const Steps = (() => {
  const ICON = { wait: '○', run: '◐', done: '✔', keep: '▣', error: '✖' };
  let box = null, hideT = 0;
  function show(title, steps, end) {              // steps: [{name, state, note, sec}]; end: '' while it runs
    clearTimeout(hideT);
    if (!box) { box = el('div', 'steps'); box.setAttribute('role', 'status'); document.body.append(box); }
    const over = steps.filter(s => s.state !== 'wait' && s.state !== 'run').length;
    const bad = steps.some(s => s.state === 'error');
    const head = el('div', 'sthead', title), x = el('button', 'stx', '✕');
    x.title = 'ซ่อน (งานทำต่อจนจบ)'; x.onclick = hide;
    head.append(el('b', '', Math.round(100 * over / steps.length) + '%'), x);
    const bar = el('div', 'stbar'), fill = el('i'); fill.style.width = 100 * over / steps.length + '%'; bar.append(fill);
    box.className = 'steps' + (end ? bad ? ' bad' : ' ok' : '');
    box.replaceChildren(head, bar, ...steps.map(s => {
      const r = el('div', 'strow ' + s.state, ICON[s.state] + ' ' + s.name + (s.sec != null ? ' · ' + s.sec + ' วิ' : ''));
      if (s.note) r.append(el('small', '', s.note));
      return r;
    }), el('div', 'stend', end || 'กำลังทำ…'));
    if (end && !bad) hideT = setTimeout(hide, 12000);
  }
  function hide() { if (box) { box.remove(); box = null; } }
  return { show, hide, get open() { return !!box; } };
})();
const rescanState = opts => fetch('/api/rescan', { cache: 'no-store', signal: AbortSignal.timeout(8000), ...opts }).then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); });
const pause = ms => new Promise(r => setTimeout(r, ms));
let rescanning = false;
document.getElementById('refresh').onclick = async ev => {
  if (rescanning) return;
  rescanning = true;
  const btn = ev.currentTarget; btn.classList.add('spin');
  const draw = s => Steps.show('สแกนใหม่', s.steps, s.running ? '' : (s.steps.some(x => x.state === 'error') ? '⚠️ เสร็จ แต่บางขั้นอ่านไม่ได้' : '✅ สแกนเสร็จ') + ' ใช้เวลา ' + s.took + ' วินาที');
  try {
    let s = await rescanState({ method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' }), lost = 0;
    draw(s);
    while (s.running) {
      await pause(300);
      try { s = await rescanState(); lost = 0; } catch (e) { if (++lost > 10) throw e; continue; }
      if (Steps.open) draw(s);                    // hidden by its ✕ = stays hidden until the end
    }
    await load();
    draw(s);
  } catch (e) {
    Steps.hide();
    toast('สแกนไม่สำเร็จ: ' + e.message, true);
  }
  btn.classList.remove('spin'); rescanning = false;
};
// × on a tab: what was stopped and what stays on because something else uses it (user, 2026-12-28)
WebTerm.onClosed = async key => {
  const mine = watchClosed.now = {};              // the newest close owns the panel
  for (let lost = 0; watchClosed.now === mine;) {
    let s = null;
    try { s = await fetch('/api/closing?project=' + encodeURIComponent(key), { cache: 'no-store', signal: AbortSignal.timeout(8000) }).then(r => r.json()); } catch (e) { /* busy */ }
    if (!s || !s.known) { if (++lost > 10) return; await pause(500); continue; }
    const kept = s.steps.some(x => x.state === 'keep'), bad = s.steps.some(x => x.state === 'error');
    Steps.show('ปิด ' + leaf(key), s.steps, s.running ? '' : bad ? '⚠️ ปิดแท็บแล้ว แต่บางอย่างปิดไม่ได้' : kept ? '✅ ปิดแล้ว · ▣ = เปิดไว้เพราะยังมีผู้ใช้' : '✅ ปิดครบทุกอย่างแล้ว');
    if (!s.running) { load(); return; }
    await pause(700);
  }
};
const watchClosed = { now: null };
const RESTARTED = 'launcher.restarted';
document.getElementById('selfRestart').onclick = async (ev) => {
  if (!window.confirm(tr('Restart Launcher?\nclaude ทุก tab จะถูกปิดแล้วเปิดใหม่ (งานที่กำลังทำอยู่จะหยุด)'))) return;
  const btn = ev.currentTarget, tabs = WebTerm.openKeys().size, t0 = Date.now();
  const steps = ['ส่งคำสั่ง restart', 'ปิด Launcher ตัวเดิม', 'เปิด Launcher ตัวใหม่', 'โหลดหน้าใหม่และเปิดแท็บเดิม'].map(name => ({ name, state: 'wait' }));
  const at = (i, note) => { steps.forEach((s, k) => { s.state = k < i ? 'done' : k === i ? 'run' : 'wait'; }); if (note) steps[i].note = note; Steps.show('Restart Launcher', steps, ''); };
  const fail = (i, why) => { steps[i].state = 'error'; steps[i].note = why; Steps.show('Restart Launcher', steps, '❌ Restart ไม่สำเร็จ'); btn.disabled = false; };
  btn.disabled = true;
  at(0);
  let boot = '';
  try { boot = (await rescanState()).boot || ''; } catch (e) { /* an older server: no boot id */ }
  try {
    await api('/api/selfrestart', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
  } catch (e) { fail(0, e.message); return; }
  at(1);
  let step = 1;
  while (Date.now() - t0 < 120000) {
    await pause(500);
    try {
      const s = await rescanState();
      if (s.boot && s.boot !== boot) {            // another process answers: it really restarted
        at(3);
        try { sessionStorage.setItem(RESTARTED, JSON.stringify({ t0, tabs })); } catch (e) { /* ignore */ }
        location.reload(); return;
      }
    } catch (e) { if (step === 1) { step = 2; at(2); } }
  }
  fail(step, step === 1 ? 'ตัวเดิมยังไม่ปิด' : 'ตัวใหม่ยังไม่ตอบใน 2 นาที — ดู docs\\logs\\restart.log');
};
(async () => {                                    // the page after a restart: did the tabs come back?
  let r = null;
  try { r = JSON.parse(sessionStorage.getItem(RESTARTED)); sessionStorage.removeItem(RESTARTED); } catch (e) { /* ignore */ }
  if (!r) return;
  const steps = ['ปิด Launcher ตัวเดิม', 'เปิด Launcher ตัวใหม่', 'เปิดแท็บเดิม'].map(name => ({ name, state: 'done' })), tab = steps[2];
  tab.state = 'run';
  for (let i = 0; ; i++) {
    const n = WebTerm.openKeys().size;
    tab.note = n + ' / ' + r.tabs + ' แท็บ';
    if (n >= r.tabs) { tab.state = 'done'; break; }
    if (i >= 60) { tab.state = 'error'; break; }
    Steps.show('Restart Launcher', steps, '');
    await pause(500);
  }
  const sec = Math.round((Date.now() - r.t0) / 1000);
  Steps.show('Restart Launcher', steps, tab.state === 'done' ? '✅ Restart สำเร็จ ใช้เวลา ' + sec + ' วินาที' : '⚠️ Launcher กลับมาแล้ว แต่แท็บกลับมาไม่ครบ');
})();
gridApply.onclick = openWebTabs;
gridRestore.onclick = () => { gridRestore.disabled = true; WebTerm.restore(); };
gridClear.onclick = () => { webSel.clear(); render(); };

WebTerm.onChange = render;
WebTerm.onFail = fails => toast('ไม่สำเร็จ: ' + fails.join(' · '), true);
WebTerm.connect();

load();
setInterval(() => { if (!document.hidden) load(); }, 3000);
