'use strict';
// Menu "การใช้คำสั่ง": the last dashboard at once, a fresh one when it is ready (usageboard.py, user 2026-12-31).
(() => {
  const $ = id => document.getElementById(id), box = $('ub');
  if (!box) return;
  const frame = $('ub-frame'), msg = $('ub-msg'), again = $('ub-again');
  let shown = 0, open = false, timer = 0;
  const say = (t, bad) => { msg.textContent = t; msg.classList.toggle('err', !!bad); };
  const ask = async post => {
    const r = await fetch('/api/usage', post ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' } : {});
    const d = await r.json().catch(() => ({ ok: false, error: r.status === 404 ? 'Launcher ที่รันอยู่ยังเป็นรุ่นเก่า กดปุ่ม Restart ก่อน' : 'HTTP ' + r.status }));
    if (!d.ok) throw new Error(d.error || 'HTTP ' + r.status);
    return d;
  };
  function show(d) {
    if (d.at && d.at !== shown) {
      shown = d.at; localStorage.setItem('usage-theme', document.documentElement.dataset.theme === 'light' ? 'light' : 'dark');        // opens in the Launcher's theme
      frame.src = '/usage/?t=' + d.at; }
    frame.hidden = !shown; again.disabled = d.running;
    if (d.running) say(shown ? 'กำลังอ่านข้อมูลล่าสุด ระหว่างนี้ดูข้อมูลเดิมได้' : 'กำลังสร้างหน้าครั้งแรก รอสักครู่');
    else say(d.error || '', !!d.error);
  }
  async function poll() {
    clearTimeout(timer);
    try { const d = await ask(); if (!open) return; show(d); if (d.running) timer = setTimeout(poll, 1500); }
    catch (e) { say(e.message, true); again.disabled = false; }
  }
  async function start() {
    box.hidden = false; open = true; again.disabled = true; $('ub-close').focus();
    try { await ask(true); } catch (e) { say(e.message, true); again.disabled = false; return; }
    poll();
  }
  const close = () => { box.hidden = true; open = false; clearTimeout(timer); $('ubBtn').focus(); };
  $('ubBtn').addEventListener('click', start); again.addEventListener('click', start); $('ub-close').addEventListener('click', close);
  document.addEventListener('keydown', e => { if (open && e.key === 'Escape') close(); });
})();
