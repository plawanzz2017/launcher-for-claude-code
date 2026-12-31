// ☰ เมนู -> โฟลเดอร์โปรเจกต์ (roots.py): several folders, each on or off at any time. Nothing here deletes a folder.
(() => {
  const $ = id => document.getElementById(id);
  const modal = $('rt'), list = $('rt-list'), say = $('rt-status'), path = $('rt-path'), dirs = $('rt-dirs');

  async function change(body) {
    say.textContent = 'กำลังบันทึก…'; say.className = 'gh-status';
    try {
      const r = await api('/api/roots', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
      draw(r.roots); say.textContent = 'บันทึกแล้ว'; say.className = 'gh-status ok';
      load(true);
      return true;
    } catch (e) { say.textContent = e.message; say.className = 'gh-status err'; }
  }

  function draw(roots) {
    list.replaceChildren(...roots.map(r => {
      const row = el('div', 'rt-row' + (r.on ? '' : ' off'));
      const lab = el('label', 'rt-on'), box = el('input');
      box.type = 'checkbox'; box.checked = r.on; box.disabled = r.main;
      box.onchange = async () => { if (!await change({ op: box.checked ? 'on' : 'off', name: r.name })) box.checked = !box.checked; };
      lab.append(box, el('b', '', r.name));
      const p = el('span', 'rt-p' + (r.exists ? '' : ' bad'), r.path + (r.exists ? '' : ' — ไม่พบโฟลเดอร์'));
      const act = el('span', 'rt-act');
      if (r.main) act.append(el('span', 'rt-main', 'โฟลเดอร์หลัก'));
      else {
        const m = el('button', 'ghost', 'ตั้งเป็นหลัก'); m.disabled = !r.on; m.onclick = () => change({ op: 'main', name: r.name });
        const x = el('button', 'ghost', 'เอาออกจากรายการ'); x.title = 'เอาออกจากรายการเท่านั้น ไฟล์ในโฟลเดอร์อยู่ครบ';
        x.onclick = () => change({ op: 'forget', name: r.name });
        act.append(m, x);
      }
      row.append(lab, p, act);
      return row;
    }));
  }

  async function browse(to) {
    try {
      const r = await api('/api/roots/browse?path=' + encodeURIComponent(to));
      path.value = r.path;
      const go = (label, dest) => { const b = el('button', 'rt-dir', label); b.onclick = () => browse(dest); return b; };
      dirs.replaceChildren(...(r.up === null ? [] : [go('↑ ขึ้นหนึ่งชั้น', r.up)]),
        ...r.dirs.map(d => go('📁 ' + d, r.path ? r.path.replace(/\\$/, '') + '\\' + d : d)));
      say.textContent = '';
    } catch (e) { say.textContent = e.message; say.className = 'gh-status err'; }
  }

  $('rtBtn').onclick = async () => {
    modal.hidden = false; say.textContent = '';
    try { draw((await api('/api/roots')).roots); } catch (e) { say.textContent = e.message; }
    browse('');
  };
  $('rt-close').onclick = () => { modal.hidden = true; };
  $('rt-go').onclick = () => browse(path.value.trim());
  path.onkeydown = e => { if (e.key === 'Enter') browse(path.value.trim()); };
  $('rt-add').onclick = async () => { if (await change({ op: 'add', path: path.value })) browse(''); };
})();

document.getElementById('suBtn').onclick = () => api('/api/setup', { method: 'POST', body: '{}' })
  .then(() => toast('กำลังเปิดตัวติดตั้งในหน้าใหม่')).catch(e => toast(e.message, true));
