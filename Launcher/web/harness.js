// ---- ⚙ ตั้งค่า Harness (harness_config.py): list -> edit -> diff -> save. No delete anywhere.
(() => {
  const $ = id => document.getElementById(id);
  const modal = $('hc'), list = $('hc-list'), text = $('hc-text'), diffBox = $('hc-diff');
  const status = $('hc-status'), saveBtn = $('hc-save'), diffBtn = $('hc-diffbtn');
  let token = '', cur = null, loaded = '', items = [];

  const post = (path, body) => api(path, {
    method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Harness-Token': token },
    body: JSON.stringify(body) });

  function say(msg, cls) { status.textContent = msg; status.className = 'gh-status' + (cls ? ' ' + cls : ''); }
  function dirty() { return cur && !cur.readonly && text.value !== loaded; }

  async function open() {
    modal.hidden = false;
    say('กำลังโหลด…');
    try {
      const r = await api('/api/harness/items');
      token = r.token; items = r.items;
      renderList();
      say('');
    } catch (e) { say(e.message, 'err'); }
  }

  // filter box on top of the list (1000+ items); typing keeps focus because only the rows are redrawn
  const find = el('input', 'hc-find');
  find.type = 'search'; find.placeholder = 'ค้นหา… (ชื่อ / path)'; find.spellcheck = false;
  find.oninput = () => renderList();
  function renderList() {
    const q = find.value.trim().toLowerCase();
    const groups = {};
    for (const it of items) {
      if (q && !(it.title + ' ' + it.path + ' ' + it.group).toLowerCase().includes(q)) continue;
      (groups[it.group] = groups[it.group] || []).push(it);
    }
    for (const n of [...list.children]) if (n !== find) n.remove();
    if (!list.contains(find)) list.prepend(find);
    list.append(...Object.entries(groups).flatMap(([g, its]) => [
      el('div', 'hc-group', g + ' · ' + its.length),
      ...its.map(it => {
        const b = el('button', 'hc-item' + (cur && cur.id === it.id ? ' on' : '') + (it.exists ? '' : ' missing'),
                     it.title + (it.readonly ? ' 🔒' : ''));
        b.title = it.path;
        b.onclick = () => pick(it.id);
        return b;
      })]));
  }

  async function pick(id) {
    if (dirty() && !window.confirm(tr('ยังไม่ได้บันทึก — ทิ้งการแก้ไข?'))) return;
    try {
      const r = await api('/api/harness/file?id=' + encodeURIComponent(id));
      cur = r;
      text.value = r.content;
      loaded = text.value;          // the textarea normalizes CRLF -> LF; compare against what it holds
      text.disabled = !!r.readonly;
      $('hc-path').textContent = r.path + (r.cap ? '  ·  ' + r.lines + '/' + r.cap + ' บรรทัด' : '');
      diffBox.hidden = true;
      saveBtn.disabled = diffBtn.disabled = true;
      renderHooks(r.hooks);
      renderProfile(r);
      say(r.readonly ? 'ดูได้อย่างเดียว' : '');
      renderList();
    } catch (e) { say(e.message, 'err'); }
  }

  function renderHooks(rows) {
    const box = $('hc-hooks');
    box.hidden = !rows;
    if (!rows) return;
    const t = el('table', 'hc-table');
    const head = el('tr');
    for (const h of ['Event', 'Matcher', 'Command', 'Timeout', 'ไฟล์']) head.append(el('th', '', h));
    t.append(head);
    for (const r of rows) {
      const tr = el('tr', r.script_ok ? '' : 'bad');
      tr.append(el('td', '', r.event), el('td', '', r.matcher || '*'), el('td', 'mono', r.command),
                el('td', '', r.timeout == null ? '-' : String(r.timeout) + (r.async ? ' async' : '')),
                el('td', '', r.script ? (r.script_ok ? '✓' : '✗ ไม่พบ') : '-'));
      t.append(tr);
    }
    box.replaceChildren(el('div', 'hc-sub', 'Hooks ' + rows.length + ' ตัว (แก้ใน JSON ด้านล่าง)'), t);
  }

  function renderProfile(r) {
    const box = $('hc-profile');
    box.hidden = r.id !== 'profiles';
    if (box.hidden) return;
    let profs = {};
    try { profs = JSON.parse(r.content || '{}'); } catch (e) { /* shown raw */ }
    $('hc-pdir').replaceChildren(...Object.keys(profs).sort().map(k => {
      const o = el('option', '', k + ' · ' + profs[k].side);
      o.value = k;
      return o;
    }));
  }

  $('hc-pset').onclick = async () => {
    const dir = $('hc-pdir').value, pair = $('hc-pair').value.trim();
    if (!dir || !pair) { say('เลือกโปรแกรมและพิมพ์ key=value', 'err'); return; }
    try {
      await post('/api/harness/profile', { dir, pairs: pair.split(/\s+/) });
      $('hc-pair').value = '';
      say('ตั้งค่า profile แล้ว', 'ok');
      pick('profiles');
    } catch (e) { say(e.message, 'err'); }
  };

  text.addEventListener('input', () => {
    saveBtn.disabled = diffBtn.disabled = !dirty();
    diffBox.hidden = true;
  });

  async function showDiff() {
    const r = await post('/api/harness/diff', { id: cur.id, content: text.value }).catch(e => ({ ok: false, errors: [e.message] }));
    if (!r.ok) { say((r.errors || []).join(' · '), 'err'); return null; }
    diffBox.hidden = false;
    diffBox.replaceChildren(...(r.diff || 'ไม่มีการเปลี่ยนแปลง').split('\n').map(line => {
      const cls = line.startsWith('+') && !line.startsWith('+++') ? 'add'
        : line.startsWith('-') && !line.startsWith('---') ? 'del' : line.startsWith('@@') ? 'hunk' : '';
      return el('div', cls, line || ' ');
    }));
    say((r.warnings || []).length ? '⚠ ' + r.warnings.join(' · ') : (r.changed ? 'ตรวจแล้ว — กดบันทึกได้' : 'ไม่มีการเปลี่ยนแปลง'),
        (r.warnings || []).length ? 'warn' : '');
    return r;
  }
  diffBtn.onclick = showDiff;

  saveBtn.onclick = async () => {
    if (diffBox.hidden) { const d = await showDiff(); if (!d || !d.changed) return; }
    saveBtn.disabled = true;
    try {
      const r = await post('/api/harness/save', { id: cur.id, content: text.value, hash: cur.hash });
      if (!r.ok) { say((r.errors || []).join(' · '), 'err'); saveBtn.disabled = false; return; }
      loaded = text.value;          // saved: no longer dirty, reload without the discard prompt
      say('บันทึกแล้ว' + (r.backup ? ' · backup: ' + r.backup : '') + ((r.follow || []).length ? ' · ' + r.follow.join(' · ') : ''), 'ok');
      await pick(cur.id);
    } catch (e) {
      say(e.message, 'err');
      saveBtn.disabled = false;
    }
  };

  $('hc-reload').onclick = () => cur && pick(cur.id);
  function close() {
    if (dirty() && !window.confirm(tr('ยังไม่ได้บันทึก — ปิดเลย?'))) return;
    modal.hidden = true;
  }
  $('hc-close').onclick = close;
  $('hcBtn').onclick = open;
  modal.onclick = e => { if (e.target === modal) close(); };
})();
