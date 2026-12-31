'use strict';
// 🧭 แบบงาน (user, 2026-12-31): first the kind of work, code or research, then the command for it and that command's own
// choices. A choice only rewrites the start of the text in the input box, so what is sent is always what the box shows.
// The first way of a kind and the first option of a row are the defaults.
const JobPick = (() => {
  const KINDS = [
    { id: 'code', icon: '💻', name: 'เขียนโปรแกรม', ways: [
      { id: 'xsuperagent', name: 'ทำคนเดียว มีผู้ตรวจตอนจบ', fit: 'งานที่บอกได้ว่าเสร็จแล้วต้องได้อะไร และจบในรอบเดียว',
        cost: 'ถูกและเร็วที่สุด', rows: [
          { id: 'act', name: 'เริ่มจาก', opts: [['new', 'งานใหม่', 'พิมพ์งานต่อท้ายคำสั่ง'], ['go', 'ทำงานที่ค้างต่อ', 'ทำงานเดิมที่ยังไม่จบ']] }] },
      { id: 'plain', without: 'xsuperagent', name: 'สั่ง Claude ตรง ๆ', fit: 'งานที่บอกได้ว่าเสร็จแล้วต้องได้อะไร', cost: 'ถูกที่สุด', rows: [] },
      { id: 'xprojectmanager', name: 'ทีมโปรแกรม', fit: 'โปรแกรมที่คนอื่นใช้ รับไฟล์จากคนอื่น งานหลายส่วน หรือแตะเงิน สิทธิ์ ฐานข้อมูล',
        cost: 'ใช้ token และเวลามากกว่า เพราะมีหลาย agent ช่วยกันตรวจ', rows: [
          { id: 'stage', name: 'ให้ทีมทำ', opts: [['', 'ทั้งงาน', 'หัวหน้าทีมเลือกทางเอง: งานเล็กใช้ทางเบา งานเสี่ยงใช้ทีมเต็ม'], ['debug', 'หาสาเหตุ bug', 'หาสาเหตุก่อน ยังไม่แก้'],
            ['test', 'เขียนและรัน test', 'เฉพาะส่วนที่ระบุ'], ['testbug', 'test แล้วหาสาเหตุ', 'test ที่ไม่ผ่านจะถูกหาสาเหตุต่อ'], ['review', 'ตรวจโค้ด', 'อ่านโค้ดหาข้อผิด ไม่แก้ให้'],
            ['security', 'ตรวจความปลอดภัย', 'รหัสผ่าน สิทธิ์ และช่องโหว่']] }] }] },
    { id: 'research', icon: '🔎', name: 'ค้นคว้า', ways: [
      { id: 'xresearch', name: 'ทีมค้นคว้า มีคนตรวจแหล่งซ้ำ', fit: 'คำตอบที่จะส่งต่อ หรือต้องย้อนดูได้ว่ามาจากหน้าไหน',
        cost: 'แพงกว่าถามตรง ๆ แต่ทุกข้อย้อนถึงแหล่งได้', rows: [
          { id: 'act', name: 'เริ่มจาก', opts: [['new', 'เรื่องใหม่', ''], ['go', 'ทำเรื่องที่ค้างต่อ', 'พิมพ์ชื่อเรื่องต่อท้าย ใช้ความลึกเดิมของเรื่องนั้น']] },
          { id: 'depth', name: 'ความลึก', opts: [['เร็ว', 'เร็ว', 'คำถามย่อยน้อย ได้คำตอบเร็ว'], ['ปกติ', 'ปกติ', 'คำถามย่อยมากขึ้น ใช้กับเงินก้อนใหญ่ สัญญา หรือกฎหมาย'],
            ['ลึก', 'ลึก', 'ตรวจทุกข้อที่ใช้กับแหล่งจริง']] },
          { id: 'team', name: 'ผู้เชี่ยวชาญ', opts: [['เลือกให้', 'เลือกให้เลย', 'เริ่มทันที ไม่ถาม'], ['', 'ให้ฉันเลือก', 'ถามก่อนเริ่ม 1 ครั้ง']] }] },
      { id: 'ask', name: 'ถาม Claude ตรง ๆ', fit: 'คำตอบที่ใช้เองวันนี้ หรือมีเอกสารทางการชัด', cost: 'ถูกที่สุด แต่ไม่มีคนตรวจซ้ำ', rows: [] }] }];

  // the words before "|" in English, for the edition whose commands know both (share/src/kit/commands/xresearch.md)
  const ENGLISH = { 'เร็ว': 'quick', 'ปกติ': 'normal', 'ลึก': 'deep', 'เลือกให้': 'auto', 'ต่อ': 'continue', 'ยาวๆ': 'nonstop' };
  const THAI = Object.fromEntries(Object.entries(ENGLISH).map(([th, en]) => [en, th]));
  const share = () => typeof document !== 'undefined' && document.documentElement.dataset.edition === 'share';
  const say = w => share() && window.LANG === 'en' && ENGLISH[w] || w;

  const kindOf = id => KINDS.find(k => k.id === id);
  const wayOf = (kind, id) => kindOf(kind).ways.find(w => w.id === id);
  // the ways this tab can use: a command that is not installed (share edition) is not offered
  const waysFor = (kind, have) => kindOf(kind).ways.filter(w => w.without ? !have.has(w.without) : w.id[0] !== 'x' || have.has(w.id));
  const fresh = (kind, have, id) => {
    const w = id ? wayOf(kind, id) : waysFor(kind, have)[0];
    return { kind, way: w.id, set: Object.fromEntries(w.rows.map(r => [r.id, r.opts[0][0]])) };
  };

  // "ยาวๆ" right after the command (user, 2026-12-31): the job runs to its end without stopping to ask, and goes on by itself
  // after the context was compacted. tools/autohandoff.py reads the same words at the prompt.
  const LONG = /^(?:ยาว\s?ๆ|nonstop(?![\w-]))\s*/i;

  // text of the box -> {pick, body}; pick = null for text without one of the commands here
  function read(text) {
    const m = /^\s*\/(xsuperagent|xprojectmanager|xresearch)(?![\w-])\s*/.exec(text);
    if (!m) {
      const other = /^\s*\/[\w:.-]+(?:\s+|$)/.exec(text);          // another command: its words are the work
      return { pick: null, body: other ? text.slice(other[0].length) : text };
    }
    const all = new Set(['xsuperagent', 'xprojectmanager', 'xresearch']);
    const pick = fresh(m[1] === 'xresearch' ? 'research' : 'code', all, m[1]);
    let body = text.slice(m[0].length);
    const take = re => { const x = re.exec(body); if (x) body = body.slice(x[0].length); return x; };
    if (m[1] !== 'xprojectmanager' && take(/^(?:ต่อ|continue)(?:\s+|$)/i)) pick.set.act = 'go';
    if (m[1] === 'xprojectmanager') {
      const s = take(/^(testbug|test|debug|review|security|uat|mockup)(?:\s+|$)/);
      if (s) pick.set.stage = s[1];
    } else if (m[1] === 'xresearch' && pick.set.act === 'new') {
      pick.set.team = '';
      for (let i = 0; i < 2; i++) {
        const d = take(/^(เร็ว|ปกติ|ลึก|quick|normal|deep)\s*\|\s*/i), t = take(/^(เลือกให้|auto|(?:ทีม|team)\s*:[^|]*?)\s*\|\s*/i);
        if (d) pick.set.depth = THAI[d[1].toLowerCase()] || d[1];
        if (t) pick.set.team = THAI[t[1].toLowerCase()] || t[1];                               // names the user typed stay
      }
    }
    if (take(LONG)) pick.long = true;
    return { pick, body };
  }

  // led = this tab follows a team now, so a plain message would go to its lead
  function write(pick, body, led) {
    const s = pick.set;
    if (pick.long && pick.way[0] === 'x') body = say('ยาวๆ') + ' ' + body;
    if (pick.way === 'xsuperagent') return s.act === 'go' ? '/xsuperagent ' + say('ต่อ') + ' ' + body : (led || share() || pick.long ? '/xsuperagent ' : '') + body;
    if (pick.way === 'xprojectmanager') return '/xprojectmanager ' + (s.stage ? s.stage + ' ' : '') + body;
    if (pick.way === 'xresearch') return s.act === 'go' ? '/xresearch ' + say('ต่อ') + ' ' + body : '/xresearch ' + (s.team ? say(s.team) + ' | ' : '') + say(s.depth) + ' | ' + body;
    return body;
  }

  // the team a tab follows: the newest of its commands decides
  function ledBy(items) {
    for (let i = items.length - 1; i >= 0; i--) {
      const m = items[i].type === 'user' && /^\/(xprojectmanager|xresearch|xsuperagent|clear|new|reset)(?![\w-])/.exec(String(items[i].text).trim());
      if (m) return m[1] === 'xprojectmanager' || m[1] === 'xresearch' ? m[1] : '';
    }
    return '';
  }

  // o: {bar, box, tools, before, active(), commandsOf(id), changed()}
  function mount(o) {
    const make = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };
    const btn = make('button', 'tpick tjob'), panel = make('div', 'jobp');
    btn.type = 'button';
    btn.innerHTML = '<span>🧭</span>แบบงาน';
    btn.title = 'เลือกว่าเป็นงานเขียนโปรแกรมหรือค้นคว้า แล้วใส่คำสั่งที่เหมาะให้ในช่องพิมพ์';
    btn.setAttribute('aria-expanded', 'false');
    panel.hidden = true;
    panel.setAttribute('role', 'dialog');
    panel.setAttribute('aria-label', 'แบบงาน');
    o.tools.insertBefore(btn, o.before || null);
    o.bar.appendChild(panel);
    let pick = null, have = new Set(), led = '', tab = '';

    function apply(next) {
      const { body } = read(o.box.value);
      pick = next;
      o.box.value = write(pick, body, led);
      o.box.selectionStart = o.box.selectionEnd = o.box.value.length;
      o.changed();
      if (!panel.hidden) draw();
    }
    // one press on the Flow page: this way, as a long run; choices already in the box and the user's words stay
    async function quick(way) {
      const id = o.active();
      if (!id) return false;
      have = new Set((await o.commandsOf(id)).map(c => c.name));
      if (o.active() !== id || !have.has(way)) return false;
      const now = read(o.box.value).pick;
      apply({ ...(now && now.way === way ? now : fresh(way === 'xresearch' ? 'research' : 'code', have, way)), long: true });
      close(false);
      o.box.focus();
      return true;
    }
    const choice = (cls, on, onclick) => {
      const b = make('button', cls + (on ? ' on' : ''));
      b.type = 'button';
      b.setAttribute('aria-pressed', String(on));
      b.onclick = onclick;
      return b;
    };
    // never taller than the room above the input bar: the first row must stay reachable on a small screen
    const fit = () => { panel.style.maxHeight = Math.max(160, Math.min(620, o.bar.getBoundingClientRect().top - 14)) + 'px'; };
    function draw() {
      const focus = document.activeElement && panel.contains(document.activeElement) ? document.activeElement.dataset.f : '';
      const head = make('div', 'jp-head'), seg = make('div', 'jp-seg'), shut = make('button', 'jp-x', '×');
      shut.type = 'button';
      shut.title = 'ปิด';
      shut.setAttribute('aria-label', 'ปิด');
      shut.onclick = () => close(true);
      for (const k of KINDS) {
        const b = choice('', pick.kind === k.id, () => { if (pick.kind !== k.id) apply({ ...fresh(k.id, have), long: pick.long }); });
        b.dataset.f = k.id;
        b.textContent = k.icon + ' ' + k.name;
        seg.appendChild(b);
      }
      head.append(seg, shut);
      const list = make('div', 'jp-ways'), ways = waysFor(pick.kind, have);
      ways.forEach((w, i) => {
        const on = pick.way === w.id, cell = make('div', 'jp-way' + (on ? ' on' : ''));
        const b = choice('jp-pick', on, () => { if (!on) apply({ ...fresh(pick.kind, have, w.id), long: pick.long }); });
        b.dataset.f = w.id;
        const top = make('span', 'jp-name');
        top.append(make('b', '', w.name));
        if (w.id[0] === 'x') top.append(make('code', '', '/' + w.id));
        if (i === 0 && ways.length > 1) top.append(make('i', '', 'แนะนำ'));
        b.append(top, make('span', 'jp-fit', w.fit), make('span', 'jp-cost', w.cost));
        cell.appendChild(b);
        if (on) for (const r of w.rows) {
          if (pick.set.act === 'go' && r.id !== 'act') continue;                    // an old topic keeps its own depth and team
          const row = make('div', 'jp-row'), opts = make('div', 'jp-opts'), now = pick.set[r.id];
          const all = r.opts.some(x => x[0] === now) ? r.opts : [...r.opts, [now, now, '']];      // a team the user named
          for (const [v, name] of all) {
            const c = choice('', v === now, () => apply({ ...pick, set: { ...pick.set, [r.id]: v } }));
            c.dataset.f = w.id + '.' + r.id + '.' + v;
            c.textContent = name;
            opts.appendChild(c);
          }
          const hint = (all.find(x => x[0] === now) || [])[2];
          row.append(make('span', 'jp-lab', r.name), opts);
          if (hint) row.append(make('span', 'jp-hint', hint));
          cell.appendChild(row);
        }
        if (on && w.id[0] === 'x' && have.has('xautohandoff')) {              // the share edition may be without that mode
          const row = make('div', 'jp-row'), opts = make('div', 'jp-opts');
          for (const [v, name] of [[false, 'ถามได้ระหว่างทาง'], [true, 'ยาวๆ จนจบ']]) {
            const c = choice('', !!pick.long === v, () => apply({ ...pick, long: v }));
            c.dataset.f = w.id + '.long.' + v;
            c.textContent = name;
            opts.appendChild(c);
          }
          row.append(make('span', 'jp-lab', 'ทำแบบ'), opts);
          if (pick.long) row.append(make('span', 'jp-hint', 'ไม่หยุดถาม คำถามจดไว้ให้ตอบทีหลัง บทสนทนายาวเกินระบบย่อแล้วทำต่อเอง'));
          cell.appendChild(row);
        }
        list.appendChild(cell);
      });
      const foot = make('div', 'jp-foot', 'ดูคำสั่งได้ในช่องพิมพ์ พิมพ์งานต่อท้ายแล้วกด Enter ค่าเริ่มต้นมาจากผลทดลอง 31 ธ.ค. 2026');
      panel.replaceChildren(head, list, foot);
      if (focus) { const f = [...panel.querySelectorAll('[data-f]')].find(e => e.dataset.f === focus); if (f) f.focus(); }
    }
    async function open() {
      const id = tab = o.active();
      if (!id) return;
      const [cmds, tr] = await Promise.all([o.commandsOf(id),
        fetch('/api/webterm/transcript?id=' + encodeURIComponent(id), { signal: AbortSignal.timeout(5000) }).then(r => r.json()).catch(() => null)]);
      if (o.active() !== id) return;
      have = new Set(cmds.map(c => c.name));
      led = ledBy((tr && tr.items) || []);
      const now = read(o.box.value).pick;
      pick = now && have.has(now.way) ? now : fresh('code', have);
      panel.hidden = false;
      fit();
      btn.classList.add('on');
      btn.setAttribute('aria-expanded', 'true');
      draw();
    }
    function close(back) {
      if (panel.hidden) return;
      panel.hidden = true;
      btn.classList.remove('on');
      btn.setAttribute('aria-expanded', 'false');
      if (back) o.box.focus();
    }
    window.addEventListener('resize', () => { if (!panel.hidden) fit(); });
    btn.onclick = () => { if (panel.hidden) open(); else close(true); };
    // the user types a command by hand while the window is open: the window follows
    o.box.addEventListener('input', () => {
      if (panel.hidden) return;
      const now = read(o.box.value).pick;
      if (now && have.has(now.way)) { pick = now; draw(); }
    });
    document.addEventListener('mousedown', e => { if (!panel.hidden && !o.bar.contains(e.target)) close(false); });
    document.addEventListener('keydown', e => {
      if (panel.hidden || e.key !== 'Escape') return;
      e.preventDefault();
      e.stopPropagation();                      // an Esc for this window must not stop claude
      close(true);
    }, true);
    return { btn, close, quick, tick: () => { btn.hidden = !o.active(); if (!panel.hidden && o.active() !== tab) close(false); } };
  }

  return { KINDS, waysFor, fresh, read, write, ledBy, mount };
})();
if (typeof module !== 'undefined') module.exports = JobPick;
