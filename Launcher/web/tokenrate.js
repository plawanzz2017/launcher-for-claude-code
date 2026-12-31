// header: Claude burn rate = how much plan limit the same work costs (user, 2026-12-29). 1.00× = as before,
// 0.50× = the limit lasts twice as long. The amount used is in the tooltip only. Server: tokenrate.py.
(() => {
  const el = document.getElementById('tokRate');
  const short = n => n >= 1e9 ? (n / 1e9).toFixed(1) + 'B' : n >= 1e6 ? (n / 1e6).toFixed(1) + 'M'
    : n >= 1e3 ? Math.round(n / 1e3) + 'k' : String(Math.round(n));
  const hm = t => new Date(t * 1000).toTimeString().slice(0, 5);
  const day = t => new Date(t * 1000).toLocaleString(window.LANG === 'en' ? 'en-GB' : 'th-TH', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
  const span = (cls, text) => { const e = document.createElement('span'); e.className = cls; e.textContent = text; return e; };
  const NAME = { wk: 'สัปดาห์', '5h': '5 ชม.' };

  function line(r) {
    if (r.tu_pct == null) return `limit ${NAME[r.lbl]}: กำลังวัด ${r.n}/${r.need} ครั้ง (นับทุกครั้งที่ % ขยับ)`;
    return `limit ${NAME[r.lbl]}: 1% ≈ ${short(r.tu_pct)} หน่วย ±${Math.round(100 * r.spread)}% · วัด ${Math.min(r.n, 8)} ครั้ง ${day(r.since)} – ${day(r.till)}`
      + (r.x == null ? ' · ยังไม่มีค่าเดิมให้เทียบ'
        : `\n   เทียบค่าเดิม 1% ≈ ${short(r.base_tu_pct)} (${r.base_n} ครั้ง) = ${r.x.toFixed(2)}×`
          + (r.changed ? (r.x < 1 ? ' → ประหยัดขึ้นจริง' : ' → เปลืองขึ้นจริง') : ' → ต่างไม่เกินความคลาดเคลื่อน ถือว่าเท่าเดิม'));
  }

  function draw(d) {
    const rates = d.rates || [];
    // the 5h limit steps far more often, so it settles first when Claude reports it
    const r = rates.find(x => x.x != null) || rates.find(x => x.tu_pct != null) || rates.find(x => x.n) || rates[0];
    const known = r && r.tu_pct != null;
    const est = known ? null : d.est;             // until enough steps are measured: the week so far
    el.hidden = false;
    el.className = 'tokrate' + (known || est ? '' : ' none');
    el.replaceChildren(span('tl', 'สิ้นเปลือง'));
    if (est) el.append(span('tv', '≈' + est.pct10.toFixed(2) + '%'), span('tm', 'ต่อ 10M'));
    else if (!d.rates) el.append(span('tv', 'รอ Restart'));   // the page is newer than the running server
    else if (!known) el.append(span('tv', r ? `วัด ${r.n}/${r.need}` : '—'));
    else {
      el.append(span('tv', r.x == null ? r.pct10.toFixed(2) + '%' : (r.changed ? r.x : 1).toFixed(2) + '×'),
        span('tm', r.x == null ? 'ต่อ 10M' : '1%≈' + short(r.tu_pct)));
      if (r.changed) el.append(span('td ' + (r.x > 1 ? 'up' : 'down'), r.x > 1 ? '▲เปลืองขึ้น' : '▼ประหยัดขึ้น'));
    }
    el.title = [
      'อัตราสิ้นเปลือง: งานเท่าเดิมกินโควตาเท่าไร · 1.00× = เท่าเดิม · 0.50× = ใช้ได้นานขึ้น 2 เท่า',
      ...(d.rates ? [] : ['Launcher ที่เปิดอยู่เป็นรุ่นเก่า กด Restart แล้วตัวเลขจะขึ้น']),
      ...(d.est ? [`ค่าประมาณจากทั้งสัปดาห์: 1% ≈ ${short(d.est.tu_pct)} หน่วย ±${Math.round(100 * d.est.spread)}% · ใช้ไป ${d.est.pct}% ${day(d.est.from)} – ${day(d.est.to)}`] : []),
      ...rates.map(line),
      ...(d.waiting ? [`รอนับ token อีก ${d.waiting} ช่วง (นับทุกต้นชั่วโมง)`] : []),
      'ถ้าใช้บัญชีเดียวกันที่อื่น (claude.ai มือถือ เครื่องอื่น) ค่าจะดูเปลืองเกินจริง',
      '────────',
      ...(d.ok ? [
        `ปริมาณที่ใช้ ${hm(d.start)}–${hm(d.start + 3600)}: ${short(d.tu_hour)} หน่วย · ${d.sessions} session · เฉลี่ย ${short(d.avg_tu_hour)}/ชม.`,
        `เทียบราคา API $${d.usd.toFixed(2)} (ไม่ใช่บิลจริงของแพ็กเกจ)`,
        ...d.projects.map(p => `  ${p.name}  ${short(p.tu)}  ${d.tu_hour ? Math.round(100 * p.tu / d.tu_hour) : 0}%`),
        ...(d.unpriced.length ? ['ไม่ได้นับ (ไม่มีราคา): ' + d.unpriced.join(', ')] : [])] : []),
      'หน่วย: 1 = 1 input token ของ Opus 5.6 (ถ่วงทุกชนิดตามราคา API)',
      ...(d.error ? ['คำนวณล่าสุดไม่สำเร็จ: ' + d.error] : []),
    ].join('\n');
  }

  async function poll() {
    try {
      const r = await fetch('/api/tokenrate');
      if (r.ok) draw(await r.json());
    } catch (e) { /* link down: the page already says so, keep the last number */ }
  }
  poll();
  setTimeout(poll, 15000);                        // just after a restart the first count is still running
  setInterval(() => { if (!document.hidden) poll(); }, 60000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) poll(); });
})();
