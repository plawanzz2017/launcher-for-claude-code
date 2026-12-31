'use strict';
// "?" in the header: short lessons played inside the page, and the manual (user, 2026-12-29).
// The clips are made by help-src/*.cjs from the real page; web/help/ holds clip, poster and manual.
(() => {
  const LESSONS = [
    ['1-install', 'ติดตั้งและปรับตัวเลือก', 'ตัวติดตั้งทั้ง 8 หน้า ตั้งแต่ตรวจเครื่องถึงเปิดโปรแกรม'],
    ['2-start', 'รู้จักหน้าจอ เปิดและปิดโปรแกรม', 'รายการโปรแกรม ปุ่ม Start/Stop ลิงก์ และ log'],
    ['3-new', 'สร้างโปรแกรมใหม่', 'ได้โฟลเดอร์ พอร์ต สคริปต์ และ checklist พร้อมใช้'],
    ['4-claude', 'คุยกับ Claude ใน tab', 'เปิด tab ส่งข้อความ ตอบคำถาม และดูหน้า Terminal'],
    ['5-commands', 'คำสั่ง x และเลือกแบบงาน', '/xpcb /xsuperagent /xprojectmanager /xresearch /xautohandoff'],
    ['7-flow', 'หน้า Flow และงานยาวๆ', 'สั่งงานยาวๆ ด้วยปุ่มเดียว ดูว่า agent ไหนทำอะไรอยู่ และนับการใช้คำสั่ง'],
    ['6-folders', 'โฟลเดอร์ แก้ไข Skill และ Restart', 'เพิ่มโฟลเดอร์โปรเจกต์ ดูและแก้ skill ทั้งหมด และเมื่อไรต้อง Restart'],
  ];
  const $ = id => document.getElementById(id), box = $('help'), v = $('help-video'), list = $('help-list');
  if (!box) return;
  const dir = window.LANG === 'en' ? '/help/en/' : '/help/';       // the English clips have their own page and voice
  if (window.LANG === 'en') $('help-man').href = '/help/en/manual.html';
  let at = -1, url = '';
  const key = 'launcher.help.seen';
  let seen = new Set();
  try { seen = new Set(JSON.parse(localStorage.getItem(key) || '[]')); } catch (e) { /* first visit */ }

  LESSONS.forEach(([id, title, desc], i) => {
    const b = document.createElement('button'), n = document.createElement('i'), t = document.createElement('b'), d = document.createElement('small');
    b.type = 'button'; n.textContent = i + 1; t.textContent = title; d.textContent = desc;
    b.append(n, t, d); b.addEventListener('click', () => play(i)); list.append(b);
  });
  const mark = () => [...list.children].forEach((b, i) => {
    b.classList.toggle('seen', seen.has(LESSONS[i][0]));
    if (i === at) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
  });

  // the whole clip is fetched first: this server sends no byte ranges, and without them a clip cannot be wound back
  async function play(i, start = true) {
    at = i; mark();
    const [id, title, desc] = LESSONS[i];
    $('help-name').textContent = title; $('help-desc').textContent = desc; $('help-msg').textContent = '';
    v.pause(); v.removeAttribute('src'); v.poster = dir + id + '.jpg';
    if (url) { URL.revokeObjectURL(url); url = ''; }
    try {
      const r = await fetch(dir + id + '.mp4');
      if (!r.ok) throw new Error('HTTP ' + r.status);
      const data = await r.arrayBuffer();
      if (at !== i || box.hidden) return;          // another lesson was picked meanwhile
      url = URL.createObjectURL(new Blob([data], { type: 'video/mp4' }));
      v.src = url;
      if (start) v.play().catch(() => {});
    } catch (e) { if (at === i) $('help-msg').textContent = 'เปิดวิดีโอไม่ได้ (' + e.message + ') อ่านเรื่องเดียวกันได้ในคู่มือ'; }
  }
  v.addEventListener('ended', () => {
    seen.add(LESSONS[at][0]); mark();
    try { localStorage.setItem(key, JSON.stringify([...seen])); } catch (e) { /* private window */ }
  });
  $('help-next').addEventListener('click', () => play((at + 1) % LESSONS.length));
  const open = () => { box.hidden = false; const i = LESSONS.findIndex(l => !seen.has(l[0])); play(at >= 0 ? at : Math.max(0, i), false); list.children[at].focus(); };
  const close = () => { box.hidden = true; v.pause(); $('helpBtn').focus(); };
  $('helpBtn').addEventListener('click', open);
  $('help-close').addEventListener('click', close);
  box.addEventListener('click', e => { if (e.target === box) close(); });
  document.addEventListener('keydown', e => { if (!box.hidden && e.key === 'Escape') close(); });
})();
