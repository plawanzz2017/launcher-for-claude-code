'use strict';
// Menu "Skill ทั้งหมด": search, read and edit every skill claude can use (skillbook.py, user 2026-12-29).
(() => {
  const $ = id => document.getElementById(id), box = $('sb');
  if (!box) return;
  const list = $('sb-list'), q = $('sb-q'), sel = $('sb-group'), ta = $('sb-text'), msg = $('sb-msg');
  let all = [], cur = null, want = '';
  const dirty = () => !!cur && ta.value !== cur.text;
  const say = (t, bad) => { msg.textContent = t; msg.classList.toggle('err', !!bad); };
  const ask = async (path, body) => {
    const r = await fetch(path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {});
    const d = await r.json().catch(() => ({ ok: false, error: r.status === 404 ? 'Launcher ที่รันอยู่ยังเป็นรุ่นเก่า กดปุ่ม Restart ก่อน' : 'HTTP ' + r.status }));
    if (!d.ok) throw new Error(d.error || 'HTTP ' + r.status);
    return d;
  };
  const buttons = () => {
    $('sb-save').disabled = !dirty() || !!cur.locked; $('sb-undo').disabled = !dirty();
    $('sb-reset').hidden = !(cur && cur.changed && !dirty());
  };
  // leaving a changed text needs a second click on the same thing; no browser dialog
  let armed = '';
  const leave = what => { if (!dirty() || armed === what) { armed = ''; return true; } armed = what; say('ยังไม่ได้บันทึก กดอีกครั้งเพื่อทิ้งสิ่งที่แก้', true); return false; };

  function draw() {
    const words = q.value.toLowerCase().split(/\s+/).filter(Boolean), g = sel.value;
    const rows = all.filter(s => (!g || s.group === g) && words.every(w => (s.name + ' ' + s.desc + ' ' + s.words + ' ' + s.group).toLowerCase().includes(w)));
    $('sb-count').textContent = rows.length + ' / ' + all.length;
    list.replaceChildren(...rows.map(s => {
      const b = document.createElement('button'), n = document.createElement('b'), d = document.createElement('small');
      b.type = 'button'; n.textContent = s.name + (s.changed ? ' · แก้แล้ว' : ''); d.textContent = s.desc; b.title = s.group;
      if (cur && s.id === cur.id) b.setAttribute('aria-current', 'true');
      b.append(n, d); b.addEventListener('click', () => { if (leave(s.id)) open(s.id); });
      return b;
    }));
    if (!rows.length) { const p = document.createElement('p'); p.className = 'sb-none'; p.textContent = 'ไม่พบ skill ที่ตรงกับคำค้น'; list.append(p); }
  }
  function show(d) {
    cur = d; ta.value = d.text; ta.disabled = false; ta.readOnly = !!d.locked;
    $('sb-name').textContent = d.name; $('sb-path').textContent = d.path;
    say(d.locked || ''); buttons();
    const s = all.find(x => x.id === d.id);
    if (s) { s.changed = d.changed; const m = /^description: *"?(.*?)"?$/m.exec(d.text); if (m && !/^[>|]/.test(m[1])) s.desc = m[1]; }
    const y = list.scrollTop; draw(); list.scrollTop = y;
  }
  async function open(id) {
    want = id; say('กำลังเปิด…');
    try { const d = await ask('/api/skills/read?id=' + encodeURIComponent(id)); if (want === id) { show(d); ta.scrollTop = 0; } } catch (e) { say(e.message, true); }
  }
  async function send(verb) {
    say('กำลังบันทึก…'); $('sb-save').disabled = true;
    try { show(await ask('/api/skills/' + verb, { id: cur.id, hash: cur.hash, text: ta.value })); say(verb === 'save' ? 'บันทึกแล้ว Claude ใช้ฉบับนี้เมื่อเปิด tab ใหม่' : 'กลับเป็นฉบับเดิมแล้ว ฉบับที่แก้ยังสำรองไว้'); } catch (e) { buttons(); say(e.message, true); }
  }
  async function start() {
    box.hidden = false; q.focus(); say('');
    if (dirty()) return;
    try {
      all = (await ask('/api/skills')).skills;
      const names = [...new Set(all.map(s => s.group))], keep = sel.value;
      sel.replaceChildren(new Option('ทุกกลุ่ม', ''), ...names.map(n => new Option(n + ' (' + all.filter(s => s.group === n).length + ')', n)));
      sel.value = names.includes(keep) ? keep : '';
      draw(); if (!cur && all[0]) open(all[0].id);
    } catch (e) { say(e.message, true); }
  }
  const close = () => { if (leave('close')) { if (cur) { ta.value = cur.text; buttons(); } box.hidden = true; $('sbBtn').focus(); } };
  $('sbBtn').addEventListener('click', start);
  $('sb-close').addEventListener('click', close);
  $('sb-save').addEventListener('click', () => send('save'));
  $('sb-undo').addEventListener('click', () => { ta.value = cur.text; armed = ''; say(''); buttons(); });
  $('sb-reset').addEventListener('click', () => send('reset'));
  q.addEventListener('input', draw); sel.addEventListener('change', draw);
  ta.addEventListener('input', () => { armed = ''; buttons(); });
  box.addEventListener('keydown', e => {
    if (e.key === 'Escape') close();
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's') { e.preventDefault(); if (!$('sb-save').disabled) send('save'); }
  });
})();
