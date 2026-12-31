'use strict';
// Two languages (user, 2026-12-29). The texts in the sources are Thai; with English chosen, the texts of web/en.js replace
// them in the page as they appear, server messages included. What people and Claude wrote is left alone (OWN).
(() => {
  const KEY = 'launcher.lang', TH = /[\u0e00-\u0e7f]/, root = document.documentElement;
  let lang = '';
  try { lang = localStorage.getItem(KEY) || ''; } catch (e) { /* private window */ }
  if (lang !== 'th' && lang !== 'en') lang = root.dataset.lang === 'auto' && !/^th/i.test(navigator.language || '') ? 'en' : 'th';
  root.lang = lang;
  window.LANG = lang;
  window.setLang = l => { try { localStorage.setItem(KEY, l); } catch (e) { /* ignore */ } location.reload(); };
  window.tr = s => s;
  const button = () => {
    const b = document.getElementById('langBtn');
    if (!b) return;
    b.querySelector('b').textContent = lang === 'en' ? 'ไทย' : 'EN';
    b.addEventListener('click', () => window.setLang(lang === 'en' ? 'th' : 'en'));
  };
  if (lang !== 'en') { document.addEventListener('DOMContentLoaded', button); return; }

  const OWN = '.xterm, .c-say, .c-user, .c-qq, .c-qh, .c-opt, .c-res, .c-tool, .c-sys, .c-plan, .c-pin pre, .modal pre, #langBtn, #sb-text, #sb-list small, [data-own]';
  const ATTR = ['title', 'placeholder', 'aria-label'];
  let re = null;
  const cache = new Map();
  window.tr = s => {
    if (!s || !TH.test(s) || !window.EN) return s;
    let out = cache.get(s);
    if (out !== undefined) return out;
    // longest first, and never inside a longer Thai word
    if (!re) re = new RegExp('(?<![\\u0e00-\\u0e7f])(?:' + Object.keys(window.EN).sort((a, b) => b.length - a.length)
      .map(k => k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|') + ')(?![\\u0e00-\\u0e7f])', 'g');
    out = s.replace(re, k => window.EN[k]);
    if (cache.size > 4000) cache.clear();
    cache.set(s, out);
    return out;
  };
  const set = n => { if (TH.test(n.data)) { const t = window.tr(n.data); if (t !== n.data) n.data = t; } };
  const attrs = e => { if (e.closest('[data-own]') || e.hasAttribute('data-ownt')) return; for (const a of ATTR) { const v = e.getAttribute(a); if (v && TH.test(v)) { const t = window.tr(v); if (t !== v) e.setAttribute(a, t); } } };
  function walk(n) {
    if (n.nodeType === 3) { const p = n.parentElement; if (p && !/^(SCRIPT|STYLE|TEXTAREA)$/.test(p.tagName) && !p.closest(OWN)) set(n); return; }
    if (n.nodeType !== 1 || /^(SCRIPT|STYLE)$/.test(n.tagName)) return;
    if (n.matches('[title], [placeholder], [aria-label]')) attrs(n);
    n.querySelectorAll('[title], [placeholder], [aria-label]').forEach(attrs);
    if (n.closest(OWN)) return;
    const w = document.createTreeWalker(n, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT,
      x => x.nodeType === 1 ? (x.matches(OWN) || /^(SCRIPT|STYLE|TEXTAREA)$/.test(x.tagName) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_SKIP) : NodeFilter.FILTER_ACCEPT);
    for (let t; (t = w.nextNode());) set(t);
  }
  document.addEventListener('DOMContentLoaded', () => {
    document.title = window.tr(document.title);
    button(); walk(document.body);
    new MutationObserver(list => {
      for (const m of list) {
        if (m.type === 'childList') m.addedNodes.forEach(walk);
        else if (m.type === 'attributes') attrs(m.target);
        else walk(m.target);
      }
    }).observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTR });
  });
})();
