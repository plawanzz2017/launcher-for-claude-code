/* Pinch zoom off: a stray touchpad / touch pinch magnified the whole Launcher ~1.8x, and Chrome
   restores that scale on every F5, so it stayed big (user, 2026-12-24). Ctrl +/-/0 and Ctrl + wheel
   (the browser's own zoom) keep working. Loaded first, in <head>. */
(() => {
  'use strict';
  // a touchpad pinch arrives as a wheel event with ctrlKey set while no Ctrl key is down
  let ctrl = false;
  addEventListener('keydown', e => { if (e.key === 'Control') ctrl = true; }, true);
  addEventListener('keyup', e => { if (e.key === 'Control') ctrl = false; }, true);
  addEventListener('blur', () => { ctrl = false; });
  addEventListener('wheel', e => { if (e.ctrlKey && !ctrl) e.preventDefault(); }, { capture: true, passive: false });
  document.documentElement.style.touchAction = 'pan-x pan-y';

  // already magnified (restored by F5, or pinched inside the web pane's page): no script can set the
  // scale, but a fresh navigation starts at 1. Only on load, and once per 10 s, so it cannot loop.
  const KEY = 'launcher.unpinch', vv = window.visualViewport;
  if (new URLSearchParams(location.search).has('unpinch')) history.replaceState(null, '', location.pathname);
  function heal() {
    if (!vv || vv.scale <= 1.01) return;
    try {
      if (Date.now() - (+sessionStorage.getItem(KEY) || 0) < 10000) return;
      sessionStorage.setItem(KEY, String(Date.now()));
    } catch (e) { return; }
    location.replace(location.pathname + '?unpinch=' + Date.now());
  }
  addEventListener('load', () => { heal(); setTimeout(heal, 300); });
})();
