'use strict';
// Header ☰ เมนู (user, 2026-12-14): the four action buttons live in one dropdown. The items keep
// their ids, so app.js / harness.js handlers stay as they are; this file only
// opens and closes the list (click, outside click, Escape, after an item ran).
(() => {
  const btn = document.getElementById('hmenuBtn');
  const pop = document.getElementById('hmenuPop');
  if (!btn || !pop) return;
  const set = open => {
    pop.hidden = !open; btn.setAttribute('aria-expanded', String(open));
    if (!open) return;
    pop.style.left = 'auto'; pop.style.right = '0';                 // on a narrow window the button moves to the left edge
    if (pop.getBoundingClientRect().left < 8) { pop.style.left = '0'; pop.style.right = 'auto'; }
  };
  btn.addEventListener('click', e => {
    e.stopPropagation();
    set(pop.hidden);
    if (!pop.hidden) { const first = pop.querySelector('button'); if (first) first.focus(); }
  });
  pop.addEventListener('click', e => { if (e.target.closest('button')) set(false); });
  document.addEventListener('click', e => { if (!pop.hidden && !e.target.closest('#hmenu')) set(false); });
  document.addEventListener('keydown', e => {
    if (pop.hidden) return;
    if (e.key === 'Escape') { set(false); btn.focus(); return; }
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      const items = [...pop.querySelectorAll('button')];
      const i = items.indexOf(document.activeElement);
      items[(i + (e.key === 'ArrowDown' ? 1 : items.length - 1)) % items.length].focus();
      e.preventDefault();
    }
  });
})();
